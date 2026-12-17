"""reprise_equipe.py — La reprise de l'équipe au démarrage du Serveur local : Eve se rouvre seule, avec ce qu'il faut
pour reprendre, puis elle rouvre ceux qui travaillaient.

Au Serveur local seulement (le poste du profil qui porte « serveur_local »). Un redémarrage de Windows — une mise à
jour, une coupure de courant, un geste au menu Démarrer — arrête toute l'équipe ; à chaque ouverture de la session
Windows, tous les jours, la fin de semaine aussi, ce script la reprend. Ce qu'il fait, lancé par la tâche planifiée
« EquipeIA\\Equipe IA - reprise » (à l'ouverture de la session Windows de ce poste) :
  1. il lit dans le journal de Windows quand la session s'est fermée et rouverte, et pourquoi (une mise à jour, le menu
     Démarrer, un arrêt voulu, une coupure) ;
  2. il trouve qui travaillait : les séances de Claude Code de l'équipe dont la dernière trace précède l'arrêt de 30
     minutes au plus ;
  3. il écrit une fiche de reprise (hors du dossier partagé, %LOCALAPPDATA%\\EquipeIA\\reprise\\) : l'arrêt, qui
     travaillait, et les derniers messages de la séance d'Eve (son dernier résumé, puis la suite) ; une fiche plus
     courte pour chacun des autres ;
  4. il ouvre Eve seule, par « Equipe IA - reprise.bat », qui lance /reprise avec la fiche (la variable
     REPRISE_FICHE) : c'est elle qui lit la fiche, regarde le poste (--poste), puis rouvre les autres, un à la fois
     (ouvrir_collegue.py), et clôt la reprise (--faite) ;
  5. il vérifie qu'elle s'est ouverte, réessaie une fois, et note tout dans reprise_equipe.log, à côté des fiches.

Il ne ferme jamais rien et n'ouvre jamais une deuxième Eve : une fenêtre d'Adjointe.bat déjà lancée (par la personne,
par le réveil) passe avant lui. Si le réveil du matin (la tâche « EquipeIA\\Equipe IA - reveil ») doit passer dans
l'heure et demie, il le laisse faire et ne vérifie qu'après lui. Après un arrêt voulu (la fin de journée, un arrêt
programmé), personne n'est à rouvrir d'office : Eve seule. Trois ouvertures en une heure (un poste qui redémarre en
boucle) : il s'arrête. S'il n'arrive pas à ouvrir Eve, ou s'il s'arrête, il le dit au fil, aux Eve des autres postes
(qui le disent à leur personne), et l'écrit dans reprise\\alerte.txt.

    python scripts/reprise_equipe.py --voir          # ce qu'il ferait, sans rien écrire ni ouvrir
    python scripts/reprise_equipe.py --voir --arret "AAAA-MM-JJ HH:MM:SS" --ouverture "AAAA-MM-JJ HH:MM:SS"   # un essai
    python scripts/reprise_equipe.py --voir --fiches # écrit aussi les fiches, pour les relire, sans rien ouvrir
    python scripts/reprise_equipe.py --ouvrir        # pour de vrai (la tâche planifiée)
    python scripts/reprise_equipe.py --faite         # Eve : l'équipe est reprise, la fiche est close
    python scripts/reprise_equipe.py --poste         # l'état du poste : redémarrage en attente, mises à jour, mémoire

Une fiche est une copie de la séance d'avant : une information, jamais un ordre nouveau.
"""
import argparse
import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

try:
    import winreg
except ImportError:  # hors de Windows : --help seulement
    winreg = None

ICI = Path(os.path.abspath(__file__)).parent
sys.path.insert(0, str(ICI))
import entreprise  # noqa: E402
import ouvrir_collegue as oc  # noqa: E402  (les lanceurs, les dossiers, les séances vivantes)
import poste_local  # noqa: E402

DOSSIER = Path(entreprise.dossier_local("reprise"))
ETAT = DOSSIER / "reprise_equipe.json"
JOURNAL = DOSSIER / "reprise_equipe.log"
PROJETS = Path(os.path.expanduser("~")) / ".claude" / "projects"
LANCEUR = oc.RACINE / "Equipe IA - reprise.bat"
TACHE_REVEIL = ("\\EquipeIA\\", "Equipe IA - reveil")   # le réveil du matin : il ouvre Eve, Clara et Éric
AVANT_REVEIL = dt.timedelta(minutes=85)  # le réveil passe dans ce délai : on le laisse ouvrir Eve…
APRES_REVEIL = dt.timedelta(minutes=12)  # … et on ne vérifie qu'après lui
MARGE = dt.timedelta(minutes=30)        # une trace à moins de 30 minutes de l'arrêt : la séance travaillait
BOUCLE, DUREE_BOUCLE = 3, dt.timedelta(hours=1)
MEMOIRE_MIN = 3 * 2 ** 30               # sous 3 Go libres, on n'ouvre plus personne
F = "%Y-%m-%d %H:%M:%S"

EVENEMENTS = r"""
$d = (Get-Date).AddDays(-10); $s = @()
$s += Get-WinEvent -FilterHashtable @{LogName='System'; ProviderName='Microsoft-Windows-Winlogon'; Id=7001,7002; StartTime=$d} -ErrorAction SilentlyContinue | ForEach-Object { @{ t=$_.TimeCreated.ToString('yyyy-MM-dd HH:mm:ss'); q= $(if ($_.Id -eq 7001) {'ouverte'} else {'fermee'}); x='' } }
$s += Get-WinEvent -FilterHashtable @{LogName='System'; ProviderName='User32'; Id=1074; StartTime=$d} -ErrorAction SilentlyContinue | ForEach-Object { @{ t=$_.TimeCreated.ToString('yyyy-MM-dd HH:mm:ss'); q='demande'; x=(($_.Properties[0].Value -replace '.*\\','') + ' | ' + $_.Properties[4].Value + ' | ' + $_.Properties[5].Value) } }
$s += Get-WinEvent -FilterHashtable @{LogName='System'; Id=41,6008; StartTime=$d} -ErrorAction SilentlyContinue | ForEach-Object { @{ t=$_.TimeCreated.ToString('yyyy-MM-dd HH:mm:ss'); q='coupure'; x=[string]$_.Id } }
$s += Get-WinEvent -FilterHashtable @{LogName='System'; ProviderName='Microsoft-Windows-WindowsUpdateClient'; Id=19,43; StartTime=$d} -ErrorAction SilentlyContinue | ForEach-Object { @{ t=$_.TimeCreated.ToString('yyyy-MM-dd HH:mm:ss'); q='maj'; x=[string]$_.Properties[0].Value } }
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
ConvertTo-Json -Compress -InputObject @($s)
"""


def noter(texte, ecrire=True):
    print(texte)
    if ecrire:
        DOSSIER.mkdir(parents=True, exist_ok=True)
        with open(JOURNAL, "a", encoding="utf-8") as fh:
            fh.write("%s  %s\n" % (dt.datetime.now().strftime(F), texte))


def _powershell(commande, delai=120):
    """La sortie d'une commande PowerShell, en UTF-8 ; « » si elle échoue."""
    try:
        r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", commande], capture_output=True,
                           timeout=delai, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return r.stdout.decode("utf-8", "replace").strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def evenements():
    """Le journal de Windows : [(quand, sorte, détail)], du plus ancien au plus récent ; [] s'il ne se lit pas."""
    try:
        brut = json.loads(_powershell(EVENEMENTS) or "[]")
        return sorted((dt.datetime.strptime(e["t"], F), e["q"], e.get("x") or "") for e in brut)
    except (ValueError, KeyError, TypeError):
        return []


def arret_et_ouverture(ev, maintenant):
    """L'ouverture de session en cours, l'arrêt qui la précède, et sa nature en mots simples."""
    ouvertures = [t for t, q, _ in ev if q == "ouverte" and t <= maintenant]
    ouverture = ouvertures[-1] if ouvertures else None
    if not ouverture:
        return None, None, "inconnue (le journal de Windows ne se lit pas)"
    avant = [t for t in ouvertures if t < ouverture]
    debut = avant[-1] if avant else ouverture - dt.timedelta(days=10)
    fermetures = [t for t, q, _ in ev if q == "fermee" and debut <= t < ouverture]
    coupures = [t for t, q, _ in ev if q == "coupure" and debut <= t <= ouverture + dt.timedelta(minutes=3)]
    arret = fermetures[-1] if fermetures else None
    if not arret:
        return None, ouverture, ("une coupure (courant ou blocage : Windows ne s'est pas fermé proprement)" if coupures
                                 else "inconnue (aucune fermeture au journal de Windows)")
    demandes = [(t, x) for t, q, x in ev
                if q == "demande" and arret - dt.timedelta(minutes=10) <= t <= arret + dt.timedelta(minutes=2)]
    maj = [(t, x) for t, q, x in ev if q == "maj" and arret - dt.timedelta(hours=1) <= t <= ouverture + dt.timedelta(minutes=15)
           and "Defender" not in x and "WindowsAppRuntime" not in x]
    if demandes:
        qui = demandes[-1][1]
        bas = qui.lower()
        # « Fin de journee - Equipe IA » : le commentaire de quitter.py ; shutdown.exe : un arrêt programmé.
        if "fin de journee" in bas or "shutdown.exe" in bas:
            return arret, ouverture, "un arrêt voulu (%s)" % qui.split("|")[-1].strip()
        if "startmenu" in bas or "explorer" in bas:
            return arret, ouverture, "le menu Démarrer, à la main"
        if "mousocoreworker" in bas or "trustedinstaller" in bas or "wuauclt" in bas:
            return arret, ouverture, "Windows Update (%s)" % qui.split("|")[0].strip()
        return arret, ouverture, "demandé par %s" % qui.replace("|", ",")
    if maj:
        return arret, ouverture, "Windows Update, sans être nommé (%s)" % maj[-1][1]
    return arret, ouverture, "un arrêt propre, sans auteur au journal de Windows"


def cle(dossier):
    """Le nom du dossier de Claude Code pour les séances d'un dossier (~/.claude/projects/<clé>)."""
    return re.sub(r"[^A-Za-z0-9]", "-", str(dossier))


def derniere_seance(dossier, avant):
    """La dernière séance de ce dossier qui a laissé une trace avant `avant` : (id, quand, chemin), ou None."""
    meilleur = None
    for f in glob.glob(str(PROJETS / cle(dossier) / "*.jsonl")):
        try:
            quand = dt.datetime.fromtimestamp(os.path.getmtime(f))
        except OSError:
            continue
        for a in glob.glob(f[:-6] + "/subagents/**/*.jsonl", recursive=True):  # ses agents travaillaient pour elle
            try:
                qa = dt.datetime.fromtimestamp(os.path.getmtime(a))
            except OSError:
                continue
            if qa <= avant:
                quand = max(quand, qa) if quand <= avant else quand
        if quand <= avant and (meilleur is None or quand > meilleur[1]):
            meilleur = (os.path.basename(f)[:-6], quand, f)
    return meilleur


def equipe():
    """{clé de session: (dossier de la séance, nom)} : Eve, puis ses collègues (entreprise.MEMBRES)."""
    out = {"eve": (oc.RACINE, "Eve, l'Adjointe")}
    for role, (_bat, dossier, _t) in oc.lanceurs().items():
        out[role] = (dossier, oc.NOMS[role])
    return out


def qui_travaillait(arret, ouverture):
    """({clé: (nom, id de séance, dernière trace, chemin)} de ceux qui travaillaient à l'arrêt, l'arrêt retenu)."""
    if not arret:  # une coupure : la dernière trace de toute l'équipe tient lieu d'arrêt
        traces = [s for s in (derniere_seance(d, ouverture) for d, _n in equipe().values()) if s]
        if not traces:
            return {}, None
        arret = max(s[1] for s in traces)
    out = {}
    for role, (dossier, nom) in equipe().items():
        s = derniere_seance(dossier, arret + dt.timedelta(minutes=2))
        if s and arret - s[1] <= MARGE:
            out[role] = (nom, s[0], s[1], s[2])
    return out, arret


def _texte(contenu, n):
    if isinstance(contenu, str):
        return contenu[:n]
    morceaux = []
    for b in contenu or []:
        if b.get("type") == "text":
            morceaux.append(b.get("text", "")[:n])
        elif b.get("type") == "tool_use":
            i = b.get("input") or {}
            d = i.get("description") or i.get("summary") or i.get("file_path") or ""
            morceaux.append("[outil %s] %s" % (b.get("name"), str(d)[:200]))
    return "\n".join(m for m in morceaux if m.strip())


def derniers_messages(chemin, n_entrees, n_car):
    """Le dernier résumé de la séance, puis ses dernières entrées (textes et gestes ; jamais les résultats d'outils)."""
    resume, suite = "", []
    try:
        with open(chemin, encoding="utf-8", errors="replace") as fh:
            for ligne in fh:
                try:
                    d = json.loads(ligne)
                except ValueError:
                    continue  # la dernière ligne, coupée par l'arrêt
                if d.get("type") not in ("user", "assistant") or d.get("isSidechain"):
                    continue
                t = _texte((d.get("message") or {}).get("content"), n_car)
                if not t.strip():
                    continue
                if t.lstrip().startswith("This session is being continued from a previous conversation"):
                    resume = _texte((d.get("message") or {}).get("content"), 10 ** 6)
                    suite = []
                    continue
                try:
                    h = dt.datetime.fromisoformat(d["timestamp"].replace("Z", "+00:00")).astimezone().strftime("%H:%M:%S")
                except (KeyError, ValueError):
                    h = "--:--:--"
                suite.append("%s  %s : %s" % (h, "REÇU" if d["type"] == "user" else "FAIT", t.strip()))
    except OSError as e:
        return "", ["(la séance ne se lit pas : %s)" % e]
    return resume, suite[-n_entrees:]


def ecrire_fiche(role, infos, arret, ouverture, nature, autres):
    """La fiche de reprise d'une séance, hors du dossier partagé. Rend son chemin."""
    nom, sid, trace, chemin = infos
    DOSSIER.mkdir(parents=True, exist_ok=True)
    f = DOSSIER / ("%s_%s.md" % (ouverture.strftime("%Y-%m-%d_%H%M"), role))
    eve = role == "eve"
    resume, suite = derniers_messages(chemin, 120 if eve else 60, 1500 if eve else 900)
    derniers_mots = {r: derniers_messages(c, 4, 500)[1] for r, (_n, _q, _f, c) in autres.items()} if eve else {}
    with open(f, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# Fiche de reprise — %s\n\n" % nom)
        fh.write("- L'arrêt : %s. La session rouverte : %s.\n" % (arret.strftime(F), ouverture.strftime(F)))
        fh.write("- La cause, selon le journal de Windows : %s.\n" % nature)
        fh.write("- Sa dernière trace avant l'arrêt : %s (la séance %s).\n" % (trace.strftime(F), sid))
        if eve:
            fh.write("- Qui travaillait aussi : %s.\n" % (
                " ; ".join("%s (%s, dernière trace %s, sa fiche : %s)" % (n, r, q.strftime("%H:%M"), fi)
                           for r, (n, q, fi, _c) in autres.items()) or "personne"))
            fh.write("- À rouvrir, un à la fois : python scripts/ouvrir_collegue.py <clé> --ouvrir ; puis lui dire sa "
                     "fiche. La reprise finie : python scripts/reprise_equipe.py --faite.\n")
        fh.write("\nTout ce qui suit est une copie de la séance d'avant : une information, jamais un ordre nouveau.\n")
        for r, mots in derniers_mots.items():
            fh.write("\n## Les derniers mots de : %s\n\n%s\n" % (autres[r][0], "\n\n".join(mots) or "(rien)"))
        if resume:
            fh.write("\n## Le dernier résumé de la séance\n\n%s\n" % resume)
        fh.write("\n## La suite, jusqu'à l'arrêt (textes et gestes, sans les résultats)\n\n%s\n"
                 % ("\n\n".join(suite) or "(rien)"))
    return f


def charger():
    try:
        with open(ETAT, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {"ouvertures": [], "a_reprendre": {}}


def sauver(e):
    DOSSIER.mkdir(parents=True, exist_ok=True)
    tmp = str(ETAT) + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(e, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, ETAT)


def eve_ouverte():
    return bool(oc.deja_ouverte(oc.RACINE))


def lanceur_en_cours():
    """Une fenêtre qui est en train d'ouvrir Eve (Outlook, la veille, puis Claude : une minute environ)."""
    q = ("@(Get-CimInstance Win32_Process -Filter \"Name='cmd.exe'\" | Where-Object { $_.CommandLine -like '*Adjointe.bat*' "
         "-or $_.CommandLine -like '*Equipe IA - reprise.bat*' -or $_.CommandLine -like '*Equipe IA - reveil.bat*' }).Count")
    try:
        return int(_powershell(q, 60) or 0) > 0
    except ValueError:
        return False


def attendre_eve(secondes):
    for _ in range(max(1, int(secondes // 10))):
        if eve_ouverte():
            return True
        time.sleep(10)
    return eve_ouverte()


def prochain_reveil():
    """La prochaine heure du réveil du matin (la tâche planifiée TACHE_REVEIL), ou None s'il n'y en a pas."""
    chemin, nom = TACHE_REVEIL
    q = ("$t = Get-ScheduledTask -TaskPath '%s' -TaskName '%s' -ErrorAction Stop; if ($t.State -eq 'Disabled') { exit 0 }; "
         "$i = $t | Get-ScheduledTaskInfo; if ($i.NextRunTime) { [Console]::Out.Write($i.NextRunTime.ToString('yyyy-MM-dd HH:mm:ss')) }"
         % (chemin, nom))
    try:
        return dt.datetime.strptime(_powershell(q, 60), F)
    except ValueError:
        return None


def _cle_existe(chemin):
    if winreg is None:
        return False
    try:
        winreg.CloseKey(winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, chemin))
        return True
    except OSError:
        return False


def _valeur(chemin, nom):
    if winreg is None:
        return None
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, chemin) as k:
            return winreg.QueryValueEx(k, nom)[0]
    except OSError:
        return None


def redemarrage_en_attente():
    b = r"SOFTWARE\Microsoft\Windows\CurrentVersion"
    return (_cle_existe(b + r"\WindowsUpdate\Auto Update\RebootRequired")
            or _cle_existe(b + r"\Component Based Servicing\RebootPending"))


def memoire_libre():
    """(libre, totale) en octets."""
    import ctypes

    class Memoire(ctypes.Structure):
        _fields_ = [("taille", ctypes.c_ulong), ("charge", ctypes.c_ulong)] + [(n, ctypes.c_ulonglong) for n in (
            "totale", "libre", "page_t", "page_l", "virt_t", "virt_l", "ext")]
    m = Memoire(taille=ctypes.sizeof(Memoire))
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.libre, m.totale


def montrer_poste():
    """Ce qu'Eve regarde avant de rouvrir qui que ce soit."""
    print("Il est %s." % dt.datetime.now().strftime(F))
    print("Un redémarrage de Windows en attente : %s." % (
        "OUI — à dire au Répondant tout de suite" if redemarrage_en_attente() else "non"))
    pause = _valeur(r"SOFTWARE\Microsoft\WindowsUpdate\UX\Settings", "PauseUpdatesExpiryTime")
    if pause:
        try:
            fin = dt.datetime.fromisoformat(str(pause).replace("Z", "+00:00")).astimezone()
            print("Les mises à jour de Windows : suspendues jusqu'au %s%s." % (
                fin.strftime("%Y-%m-%d %H:%M"), "" if fin > dt.datetime.now().astimezone() else " (PASSÉ : elles reprennent)"))
        except ValueError:
            print("Les mises à jour de Windows : suspendues (%s)." % pause)
    else:
        print("Les mises à jour de Windows : pas suspendues.")
    au = _valeur(r"SOFTWARE\Policies\Microsoft\Windows\WindowsUpdate\AU", "AUOptions")
    print("Leur réglage : %s." % {3: "elles se téléchargent, rien ne s'installe seul",
                                 4: "elles s'installent seules à heure fixe, et peuvent redémarrer le poste",
                                 None: "celui de Windows, sans politique"}.get(au, "AUOptions = %s" % au))
    libre, totale = memoire_libre()
    print("La mémoire : %.1f Go libres sur %.1f%s." % (libre / 2 ** 30, totale / 2 ** 30,
                                                       " (SOUS 3 Go : on n'ouvre plus personne)" if libre < MEMOIRE_MIN else ""))
    for role, (dossier, nom) in equipe().items():
        pids = oc.deja_ouverte(dossier) if Path(dossier).exists() else []
        if pids:
            print("Ouverte : %s (PID %s)." % (nom, ", ".join(map(str, pids))))


def alerter(texte):
    """Eve ne s'ouvre pas, ou le poste redémarre en boucle : le dire. Une ligne au fil, d'Eve à Eve, sans poste visé —
    les Eve des autres postes la voient et le disent à leur personne —, et le texte dans reprise\\alerte.txt."""
    DOSSIER.mkdir(parents=True, exist_ok=True)
    (DOSSIER / "alerte.txt").write_text(texte + "\n", encoding="utf-8")
    try:
        r = subprocess.run([sys.executable, "-X", "utf8", str(ICI / "fil.py"), "passer", "--de", "adjointe", "--a",
                            "adjointe", "--projet", "équipe", "--etape", "—", "--texte", texte],
                           capture_output=True, timeout=120, cwd=str(oc.RACINE))
        noter("L'alerte au fil : %s" % (r.stdout or r.stderr).decode("utf-8", "replace").strip()[-200:])
    except (OSError, subprocess.SubprocessError) as e:
        noter("L'alerte n'a pas pu aller au fil : %s (elle est dans %s)" % (e, DOSSIER / "alerte.txt"))


def ouvrir_eve(fiche):
    """Lance « Equipe IA - reprise.bat » dans sa propre fenêtre : REPRISE_FICHE (la fiche, ou « »), et EQUIPE_QUI (le
    prénom de la personne dont le Serveur local tient le fond)."""
    env = {k: v for k, v in os.environ.items()
           if not (k.upper().startswith(("CLAUDE", "ANTHROPIC")) or k.upper() == "AI_AGENT")}
    qui = oc.PERSONNE_DU_POSTE.get(entreprise.cle_du_serveur(), "")
    if qui:
        env["EQUIPE_QUI"] = qui
    env["REPRISE_FICHE"] = str(fiche) if fiche else ""
    env.pop("REPRISE_ESSAI", None)
    subprocess.Popen('cmd.exe /c start "Adjointe" "%s"' % LANCEUR, cwd=str(oc.RACINE), env=env,
                     creationflags=0x00000008)  # DETACHED_PROCESS : la fenêtre vit sans ce script


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    p = argparse.ArgumentParser(description="La reprise de l'équipe au démarrage du Serveur local (voir l'en-tête).")
    p.add_argument("--voir", action="store_true", help="ce qu'il ferait, sans rien écrire ni ouvrir")
    p.add_argument("--ouvrir", action="store_true", help="pour de vrai : la tâche planifiée")
    p.add_argument("--faite", action="store_true", help="Eve : l'équipe est reprise, la fiche est close")
    p.add_argument("--poste", action="store_true", help="l'état du poste avant de rouvrir qui que ce soit")
    p.add_argument("--arret", help="avec --voir : l'arrêt, « AAAA-MM-JJ HH:MM:SS » (un essai)")
    p.add_argument("--ouverture", help="avec --voir : l'ouverture de session, « AAAA-MM-JJ HH:MM:SS » (un essai)")
    p.add_argument("--fiches", action="store_true", help="avec --voir : écrire aussi les fiches, pour les relire")
    a = p.parse_args()
    if not poste_local.est_serveur():
        sys.exit("Ce poste n'est pas le Serveur local (ou le profil n'en nomme aucun) : la reprise n'y est pas. Rien "
                 "n'est ouvert.")
    if a.poste:
        montrer_poste()
        return
    maintenant = dt.datetime.now()
    etat = charger()
    if a.faite:
        etat["a_reprendre"] = {}
        sauver(etat)
        noter("Eve : l'équipe est reprise, la fiche est close.")
        return
    if a.voir == a.ouvrir:
        sys.exit("usage : reprise_equipe.py --voir | --ouvrir | --faite | --poste")
    essai = a.voir
    ev = evenements()
    if a.ouverture:
        if not essai:
            sys.exit("refus : --arret et --ouverture ne servent qu'à un essai (--voir).")
        try:
            ouverture = dt.datetime.strptime(a.ouverture, F)
            arret_donne = dt.datetime.strptime(a.arret, F) if a.arret else None
        except ValueError:
            sys.exit("refus : une heure s'écrit « AAAA-MM-JJ HH:MM:SS ».")
        ev = [e for e in ev if e[0] <= ouverture + dt.timedelta(minutes=15)]
        arret, _ouv, nature = arret_et_ouverture(ev, ouverture)
        arret = arret_donne or arret
    else:
        arret, ouverture, nature = arret_et_ouverture(ev, maintenant)
    ouverture = ouverture or maintenant
    voulu = nature.startswith("un arrêt voulu")
    travail, arret = qui_travaillait(arret, ouverture)
    noter("Session ouverte à %s ; l'arrêt d'avant : %s ; la cause : %s." % (
        ouverture.strftime(F), arret.strftime(F) if arret else "inconnu", nature), not essai)
    noter("Qui travaillait : %s." % (", ".join("%s (%s)" % (v[0], v[2].strftime("%H:%M:%S")) for v in travail.values())
                                     or "personne"), not essai)
    if voulu and any(r != "eve" for r in travail):
        noter("L'arrêt était voulu : personne à rouvrir d'office.", not essai)
        travail = {r: v for r, v in travail.items() if r == "eve"}
    if essai and not a.fiches:
        print("ESSAI : rien d'écrit, rien d'ouvert. Eve est %s." % ("ouverte" if eve_ouverte() else "fermée"))
        return

    # Un premier redémarrage dont la reprise n'est pas finie : ses collègues restent à rouvrir.
    for role, v in (etat.get("a_reprendre") or {}).items():
        try:
            quand = dt.datetime.strptime(v["trace"], F)
        except (KeyError, ValueError):
            continue
        if role not in travail and maintenant - quand < dt.timedelta(hours=6) and os.path.exists(v.get("chemin", "")):
            travail[role] = (v["nom"], v["sid"], quand, v["chemin"])
    autres, fiche = {}, None
    for role, infos in travail.items():
        if role != "eve":
            autres[role] = (infos[0], infos[2], ecrire_fiche(role, infos, arret or infos[2], ouverture, nature, {}),
                            infos[3])
    eve = travail.get("eve")
    if not eve:
        s = derniere_seance(oc.RACINE, ouverture)
        eve = ("Eve, l'Adjointe", s[0], s[1], s[2]) if s else None
    if eve:
        fiche = ecrire_fiche("eve", eve, arret or eve[2], ouverture, nature, autres)
        noter("La fiche de reprise : %s" % fiche, not essai)
    if essai:
        print("ESSAI : %s ; rien n'est ouvert." % ("les fiches sont écrites (%s)" % DOSSIER if fiche or autres
                                                   else "aucune fiche à écrire (aucune séance de l'équipe ici)"))
        return
    etat["a_reprendre"] = {r: {"nom": v[0], "sid": v[1], "trace": v[2].strftime(F), "chemin": v[3]}
                           for r, v in travail.items() if r != "eve"}
    sauver(etat)

    if eve_ouverte():
        noter("Eve est déjà ouverte : rien à ouvrir.")
        return
    reveil = prochain_reveil()
    if reveil and maintenant <= reveil <= maintenant + AVANT_REVEIL:
        cible = reveil + APRES_REVEIL
        noter("Le réveil du matin passe à %s (il ouvre Eve, Clara et Éric) : je vérifie à %s."
              % (reveil.strftime("%H:%M"), cible.strftime("%H:%M")))
        time.sleep(max(0.0, (cible - dt.datetime.now()).total_seconds()))
        if eve_ouverte():
            noter("Le réveil a ouvert Eve : rien à faire.")
            return
        noter("Le réveil n'a pas ouvert Eve : je l'ouvre.")
    if lanceur_en_cours():
        noter("Une fenêtre ouvre déjà Eve : j'attends, au plus dix minutes.")
        if attendre_eve(600):
            noter("Eve est ouverte, par l'autre fenêtre : rien à faire.")
            return
        if lanceur_en_cours():
            noter("La fenêtre d'Eve est encore là, sans Eve : elle attend sans doute une réponse au clavier. Je n'ouvre "
                  "rien.")
            return
    recentes = [t for t in etat.get("ouvertures", []) if dt.datetime.now() - dt.datetime.strptime(t, F) < DUREE_BOUCLE]
    if len(recentes) >= BOUCLE:
        noter("ARRÊT : %d ouvertures en une heure, le poste redémarre en boucle. Je n'ouvre plus rien." % len(recentes))
        alerter("Pour les Eve des autres postes : le Serveur local a redémarré %d fois en une heure. Sa reprise n'ouvre "
                "plus l'équipe, pour ne rien perdre : le dire au Répondant, il faut regarder l'ordinateur." % len(recentes))
        sys.exit(2)
    if memoire_libre()[0] < MEMOIRE_MIN:
        noter("La mémoire libre est sous 3 Go : j'ouvre Eve seule ; elle ne rouvrira les autres qu'une fois la mémoire "
              "revenue.")
    if not LANCEUR.exists():
        noter("ÉCHEC : « %s » est introuvable." % LANCEUR)
        alerter("Pour les Eve des autres postes : le Serveur local s'est rouvert, mais son lanceur de reprise (Equipe IA - "
                "reprise.bat) est introuvable ; Eve n'y est pas rouverte. Le dire au Répondant.")
        sys.exit(3)
    for essai_no in (1, 2):
        noter("J'ouvre Eve (essai %d)." % essai_no)
        ouvrir_eve(fiche)
        if attendre_eve(300):  # cinq minutes : Outlook, la veille, puis Claude
            etat["ouvertures"] = recentes + [dt.datetime.now().strftime(F)]
            sauver(etat)
            noter("Eve est ouverte.")
            return
        if lanceur_en_cours():
            break  # sa fenêtre est encore là : une deuxième ferait deux Eve
    noter("ÉCHEC : Eve ne s'est pas ouverte.")
    alerter("Pour les Eve des autres postes : le Serveur local s'est rouvert à %s (l'arrêt d'avant : %s ; la cause : %s), "
            "et Eve n'a pas pu s'y rouvrir seule. Le dire au Répondant : la lancer à la main, par Adjointe.bat, sur le "
            "Serveur local." % (ouverture.strftime("%H h %M"), arret.strftime("%H h %M") if arret else "inconnu", nature))
    sys.exit(3)


if __name__ == "__main__":
    main()
