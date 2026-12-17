"""ouvrir_collegue.py — Ouvrir une collègue de l'équipe sur CE poste, au besoin.

L'Eve du poste lance le lanceur de la collègue dans sa propre fenêtre, au oui de sa personne — Jessica si elle
travaille sur un plan, Clara pour un dossier de projet, Paul pour une question de structure, Hélène pour une question de
droit de la construction, Gabriel pour une question de notaire. La collègue s'ouvre sans la question « Qui est devant
le poste ? » : EQUIPE_QUI, que les lanceurs connaissent (scripts\\qui.bat), lui donne le prénom de la personne du poste
— celui de l'environnement s'il y est déjà (le réveil, la reprise), sinon celui du profil de l'entreprise. Elle ne
reçoit ni le jeton d'Eve (EG_JETON) ni la configuration des bases d'Eve : environnement_propre().

    python scripts/ouvrir_collegue.py <clé>             # dit ce qui serait fait, n'ouvre rien
    python scripts/ouvrir_collegue.py <clé> --ouvrir    # ouvre la fenêtre
    python scripts/ouvrir_collegue.py --voir            # qui est ouverte sur ce poste

Les clés (entreprise.MEMBRES) :
  - les sessions de base — clara, dessinateur (Jessica), estimateur (Mathieu), eric : sur un poste qui les ouvre
    (entreprise.sessions_du_poste() : la clé « sessions » du poste au profil, sinon toutes les quatre) ; Mathieu et
    Jessica seulement là où leur atelier existe (C:\\Dev\\Metres, C:\\Dev\\Dessinateur avec son CLAUDE.md) ;
  - les sessions sur demande — ingenieur (Paul), avocat (Hélène), notaire (Gabriel) : sur n'importe quel poste, quand
    la personne du poste le demande.
Eve elle-même s'ouvre par Adjointe.bat. Le nom au fil d'une collègue sert aussi de clé (ce sont les mêmes) ; un ancien
nom (entreprise.ANCIENS_NOMS) vaut le nouveau.

Une seule session de chacune à la fois (CLAUDE.md, règle 10) : le script refuse d'ouvrir une collègue déjà ouverte sur
ce poste. Il le lit dans les fiches des sessions vivantes de Claude Code (%USERPROFILE%\\.claude\\sessions\\*.json :
le dossier de la session et son PID, vérifié vivant). `deja_ouverte(dossier)` sert aussi au réveil et à la reprise :
`deja_ouverte(RACINE)` dit si Eve est ouverte.

Il refuse aussi sur le poste de travail dont le Serveur local tient le fond : l'équipe tourne au Serveur local, et ce
qui est pour elle passe par l'Eve du Serveur local.
"""
import ctypes
import ctypes.wintypes as wt
import glob
import json
import os
import re
import subprocess
import sys
from pathlib import Path

# abspath, et non resolve() : la collègue s'ouvre par le même chemin que son raccourci (un lecteur raccourci, par
# exemple) ; resolve() rendrait le long chemin OneDrive, une autre clé de projet pour Claude Code.
ICI = Path(os.path.abspath(__file__)).parent  # …\Equipe_IA\scripts
RACINE = ICI.parent  # …\Equipe_IA
GENERAL = RACINE.parent  # …\<Partage>
sys.path.insert(0, str(ICI))
import chemins  # noqa: E402
import entreprise  # noqa: E402
# Les postes du profil de l'entreprise : clé -> son nom, pour l'affichage (« poste du Dirigeant », « Serveur local »…).
POSTES = {p["cle"].lower(): (p.get("nom") or p["cle"]) for p in entreprise.postes()}
# Ce que reçoit EQUIPE_QUI : le prénom de la personne du poste, en ASCII (lettres, chiffres, traits d'union), comme
# le menu de scripts\qui.bat le donne ; au Serveur local, la personne dont il tient le fond. Sans prénom, rien n'est
# posé, et le lanceur pose lui-même la question.
PERSONNE_DU_POSTE = {cle: re.sub(r"[^A-Za-z0-9\-]", "",
                                 entreprise.sans_accent(entreprise.personne_du_poste(cle).get("prenom", "")))
                     for cle in POSTES}
# Les collègues qu'Eve peut ouvrir : tout le monde sauf elle, dans l'ordre de entreprise.SESSIONS.
COLLEGUES = tuple(k for k in entreprise.SESSIONS if k != "eve")
NOMS = {k: "%s, %s" % (entreprise.MEMBRES[k]["prenom"], entreprise.MEMBRES[k]["titre"]) for k in COLLEGUES}
# Le titre de la fenêtre : en ASCII, sans guillemets.
TITRES = {k: entreprise.sans_accent(entreprise.MEMBRES[k]["prenom"]) for k in COLLEGUES}
ESTIMATEUR_LOCAL = r"C:\Dev\Metres"  # l'atelier de Mathieu, propre au poste


def lanceurs():
    """{clé: (lanceur, dossier de la séance, titre de la fenêtre)} — un lanceur qui n'existe pas veut dire « pas
    installée sur ce poste »."""
    table = {}
    for k in COLLEGUES:
        m = entreprise.MEMBRES[k]
        table[k] = (RACINE / m["lanceur"], RACINE / m["dossier"], TITRES[k])
    # Clara : le nom de son lanceur porte un accent ; on le cherche tel qu'il est sur le disque.
    clara = next(iter(sorted(RACINE.glob("Charg* de projet.bat"))), RACINE / entreprise.MEMBRES["clara"]["lanceur"])
    table["clara"] = (clara, Path(chemins.dossier(entreprise.MEMBRES["clara"]["dossier"])), TITRES["clara"])
    # Jessica : son lanceur vit avec sa trousse, mais sa séance s'ouvre dans l'atelier du poste ; sans atelier, un
    # lanceur qui n'existe pas, et le script dit « pas installée » au lieu de l'ouvrir.
    jessica = Path(chemins.lanceur_jessica() or os.path.join(chemins.DESSINATEUR_LOCAL, "_ENV", "_Jessica.bat"))
    table["dessinateur"] = (jessica, Path(chemins.DESSINATEUR_LOCAL), TITRES["dessinateur"])
    return table


def absente(role, bat):
    """Pourquoi la session ne peut pas s'ouvrir sur ce poste (« » : elle le peut) : son lanceur manque, ou l'atelier
    de Mathieu (le même test qu'Equipe IA.bat)."""
    if not bat.exists():
        return "%s introuvable" % bat
    if role == "estimateur" and not os.path.isdir(ESTIMATEUR_LOCAL):
        return "son atelier, %s, n'existe pas sur ce poste" % ESTIMATEUR_LOCAL
    return ""


def _vivant(pid):
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x1000, False, int(pid))  # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return False
    try:
        code = wt.DWORD()
        if not k.GetExitCodeProcess(h, ctypes.byref(code)) or code.value != 259:  # STILL_ACTIVE
            return False
        taille = wt.DWORD(1024)
        nom = ctypes.create_unicode_buffer(1024)
        if k.QueryFullProcessImageNameW(h, 0, nom, ctypes.byref(taille)):
            # « claude.exe.old.<n> » après un `claude update` : la séance vit toujours.
            return os.path.basename(nom.value).lower().startswith("claude.exe")
        return True
    finally:
        k.CloseHandle(h)


def _meme_dossier(a, b):
    """Deux chemins désignent-ils le même dossier ? (un lecteur raccourci et …\\<Partage>\\Equipe_IA\\Clara, par
    exemple)."""
    try:
        return os.path.samefile(a, b)
    except OSError:
        return os.path.normcase(os.path.abspath(a)).rstrip("\\") == os.path.normcase(os.path.abspath(b)).rstrip("\\")


def ouvertes():
    """Les sessions de Claude Code vivantes sur ce poste : [(pid, dossier)]."""
    out = []
    for f in glob.glob(os.path.join(os.path.expanduser("~"), ".claude", "sessions", "*.json")):
        try:
            with open(f, encoding="utf-8") as fh:
                d = json.load(fh)
        except (OSError, ValueError):
            continue
        if d.get("pid") and d.get("cwd") and _vivant(d["pid"]):
            out.append((d["pid"], d["cwd"]))
    return out


def deja_ouverte(dossier):
    """Les PID des sessions vivantes de Claude Code ouvertes dans ce dossier ([] : aucune)."""
    return [pid for pid, cwd in ouvertes() if _meme_dossier(cwd, dossier)]


# Ce que le lanceur d'Eve (Adjointe.bat, la reprise) pose pour SA seule séance, et qui ne passe jamais à une collègue :
# le jeton d'Eve, et la configuration de ses bases (le connecteur de Constructo AI est pour Eve seule).
PROPRES_A_EVE = ("EG_JETON", "JETONMCP", "SANSMCP", "MCPCAI", "URLCAI")


def environnement_propre(source=None):
    """L'environnement d'une collègue : celui-ci, sans les variables de la séance d'Eve (CLAUDECODE,
    CLAUDE_CODE_CHILD_SESSION, son identifiant, sa prise de messages…) — héritées, elles feraient de la collègue une
    séance « enfant » d'Eve, absente du registre des séances (pas de nom « estimateur-… » dans ListAgents) —, ni ce que
    le lanceur d'Eve pose pour sa seule séance (PROPRES_A_EVE)."""
    source = os.environ if source is None else source
    return {k: v for k, v in source.items()
            if not (k.upper().startswith(("CLAUDE", "ANTHROPIC")) or k.upper() in ("AI_AGENT",) + PROPRES_A_EVE)}


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    if any(a in ("-h", "--help", "/?") for a in sys.argv[1:]):
        print(__doc__)
        return
    args = [x.lower() for x in sys.argv[1:] if not x.startswith("--")]
    import poste_local
    cle = poste_local.session()
    poste = POSTES.get(cle)
    if not poste:
        sys.exit("refus : poste inconnu (session « %s ») ; les postes du profil de l'entreprise : %s"
                 % (cle, ", ".join(POSTES) or "aucun — remplir profil_entreprise.json"))
    table = lanceurs()
    if "--voir" in sys.argv:
        for role, (bat, dossier, _t) in table.items():
            pids = deja_ouverte(dossier) if dossier.exists() else []
            etat = ("ouverte (PID %s)" % ", ".join(map(str, pids))) if pids else (
                "fermée" if not absente(role, bat) else "pas installée sur ce poste")
            if not pids and role in entreprise.SESSIONS_SUR_DEMANDE and not absente(role, bat):
                etat += " — sur demande"
            print("  %-46s %s" % (NOMS[role], etat))
        return
    usage = "usage : ouvrir_collegue.py %s [--ouvrir] | --voir" % "|".join(COLLEGUES)
    if len(args) != 1:
        sys.exit(usage)
    role = entreprise.membre(args[0]).get("cle", args[0])
    if role == "eve":
        sys.exit("refus : Eve s'ouvre par Adjointe.bat (ou le réveil, ou la reprise du Serveur local), pas par ce script.")
    if role not in table:
        sys.exit(usage)
    bat, dossier, titre = table[role]
    if poste_local.est_poste_de_travail():
        sys.exit("refus : sur ce poste, l'équipe tourne sur le Serveur local ; ce qui est pour %s passe par l'Eve du "
                 "Serveur local, qui l'ouvre là-bas." % NOMS[role])
    if role not in entreprise.SESSIONS_SUR_DEMANDE and role not in entreprise.sessions_du_poste():
        sys.exit("refus : la session de %s n'est pas ouverte sur ce poste (la clé « sessions » du poste « %s », au "
                 "profil de l'entreprise, ne la nomme pas) ; ce qui est pour elle passe par Eve." % (NOMS[role], cle))
    if absente(role, bat):
        sys.exit("refus : la session de %s n'est pas installée sur ce poste (%s). La mise en place : "
                 "Fichiers vivants\\Ordis\\Équipe IA sur chaque poste.md." % (NOMS[role], absente(role, bat)))
    pids = deja_ouverte(dossier)
    if pids:
        print("La session de %s est déjà ouverte sur ce poste (PID %s) : rien à faire. Lui écrire par SendMessage." % (
            NOMS[role], ", ".join(map(str, pids))))
        return
    if "--ouvrir" not in sys.argv:
        print("SIMULATION : ouvrirait la session de %s (%s), sur ce poste (%s), sans la question « Qui est devant le "
              "poste ? ». --ouvrir pour de vrai." % (NOMS[role], bat, poste))
        return
    env = environnement_propre()
    qui = re.sub(r"[^A-Za-z0-9\-]", "", env.get("EQUIPE_QUI") or "") or PERSONNE_DU_POSTE.get(cle)
    if qui:
        env["EQUIPE_QUI"] = qui
    # Le titre TOUJOURS entre guillemets : sans eux, « start Dessinatrice … » prend le titre pour le programme
    # (« Windows ne trouve pas 'Dessinatrice' »). Une ligne de commande écrite à la main, pas une liste : subprocess ne
    # citerait pas un mot seul.
    subprocess.Popen('cmd.exe /c start "%s" "%s"' % (titre, bat), cwd=str(bat.parent), env=env,
                     creationflags=0x00000008)  # DETACHED_PROCESS : la fenêtre vit sans cette session
    print("OUVERTE : la session de %s, dans sa fenêtre (« %s »), sur ce poste (%s)." % (NOMS[role], titre, poste))


if __name__ == "__main__":
    main()
