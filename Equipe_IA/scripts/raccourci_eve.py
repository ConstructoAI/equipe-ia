#!/usr/bin/env python3
"""raccourci_eve.py — Les raccourcis de l'équipe IA sur le Bureau de CE poste.

Un raccourci Windows porte le chemin ABSOLU de sa cible, et ce chemin n'est pas le même d'un poste à l'autre (le dossier
partagé n'a pas la même racine partout) : les raccourcis du Bureau se posent donc **sur chaque poste, par ce poste**. Ce
script le fait ; `check_setup.py --lancer`, que lance `Adjointe.bat`, l'appelle pour les deux de base : ils apparaissent
la prochaine fois que la personne ouvre Eve.

    python scripts/raccourci_eve.py                        pose « Menu Équipe IA », « Eve » et « Équipe IA » s'ils manquent
    python scripts/raccourci_eve.py --voir                 dit ce qui serait fait, n'écrit rien
    python scripts/raccourci_eve.py --refaire              les pose ou les refait, même retirés par la personne
    python scripts/raccourci_eve.py --membres              aussi un raccourci par membre installé sur ce poste
    python scripts/raccourci_eve.py --membres clara eric   aussi ceux-là seulement (les clés de entreprise.MEMBRES)

Ce qu'il pose, sur le Bureau réel de la personne (celui que Windows donne, redirigé sous OneDrive s'il l'est) :
  - « Menu Équipe IA.lnk » → Menu Equipe IA.bat : le menu d'entrée de l'équipe, avec l'icône de la trousse
    (scripts\\menu_equipe.ico) ;
  - « Eve.lnk »        → Adjointe.bat : Eve, l'Adjointe, qui mène l'équipe ;
  - « Équipe IA.lnk »  → Equipe IA.bat : l'équipe de ce poste ;
  - avec --membres, « Clara - Chargée de projet.lnk », « Mathieu - Estimateur.lnk »… → le lanceur de chacun, seulement
    s'il est installé sur ce poste (le même test que ouvrir_collegue.py : Jessica et Mathieu, leur atelier). Paul,
    Hélène et Gabriel s'ouvrent sur demande : un raccourci leur va aussi, si la personne le veut.
Chacun vise son lanceur par son chemin RÉEL, en fenêtre normale, avec une icône de Windows (imageres.dll : aucune
icône n'est livrée avec la trousse ; l'image peut changer d'une version de Windows à l'autre, rien d'autre). Il ne
touche à aucun autre fichier du poste que ces raccourcis et leur marque (%LOCALAPPDATA%\\EquipeIA\\raccourcis.json, qui
dit lesquels il a posés : une personne qui retire un raccourci ne le voit pas revenir, sauf --refaire). Un raccourci
du même nom qui mène ailleurs reste tel quel.

Pour les essais : RACCOURCI_BUREAU nomme un autre dossier que le Bureau, RACCOURCI_MARQUE une autre marque.
"""
import argparse
import ctypes
import datetime
import io
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True  # rien de compilé dans le dossier partagé
ICI = os.path.dirname(os.path.realpath(os.path.abspath(__file__)))
RACINE = os.path.dirname(ICI)  # …\Equipe_IA, par son chemin réel (un lecteur raccourci se résout en son vrai chemin)
sys.path.insert(0, ICI)
import entreprise  # noqa: E402

MARQUE = os.environ.get("RACCOURCI_MARQUE") or entreprise.dossier_local("raccourcis.json")
FENETRE_NORMALE = 1
# Les icônes de Windows, par leur rang dans imageres.dll : une personne, deux personnes, une personne et sa mallette.
IMAGERES = os.path.join(os.environ.get("SystemRoot") or r"C:\Windows", "System32", "imageres.dll")
ICONES = {"eve": 83, "equipe": 320, "membre": 124}
ICONE_MENU = os.path.join(ICI, "menu_equipe.ico")  # l'icône du menu, livrée avec la trousse
BASE = ("menu", "eve", "equipe")                    # les raccourcis de base, posés par check_setup.py --lancer
# La fonction de chaque membre, courte, pour le nom de son raccourci.
FONCTIONS = {"clara": "Chargée de projet", "estimateur": "Estimateur", "dessinateur": "Dessinatrice",
             "eric": "Comptable", "ingenieur": "Ingénieur", "avocat": "Avocate", "notaire": "Notaire"}


# ------------------------------------------------------------------ ce qu'on pose
def raccourcis(membres=None):
    """[(clé, nom du .lnk, cible, description, icône)] : Eve et l'équipe ; avec `membres` (une liste, vide = tous),
    aussi les membres installés sur ce poste."""
    nom = entreprise.NOM
    out = [("menu", "Menu Équipe IA.lnk", os.path.join(RACINE, "Menu Equipe IA.bat"),
            "Le menu d'entrée de l'équipe IA — %s" % nom, "menu"),
           ("eve", "Eve.lnk", os.path.join(RACINE, "Adjointe.bat"),
            "Eve, l'Adjointe — l'équipe IA de %s" % nom, "eve"),
           ("equipe", "Équipe IA.lnk", os.path.join(RACINE, "Equipe IA.bat"),
            "L'équipe IA de ce poste — %s" % nom, "equipe")]
    if membres is None:
        return out
    import ouvrir_collegue as oc
    table = oc.lanceurs()
    for cle in oc.COLLEGUES:
        if membres and cle not in membres:
            continue
        bat, _dossier, _titre = table[cle]
        if oc.absente(cle, bat):
            continue
        m = entreprise.MEMBRES[cle]
        out.append((cle, "%s - %s.lnk" % (m["prenom"], FONCTIONS.get(cle, m["titre"])), str(bat),
                    "%s, %s — l'équipe IA de %s" % (m["prenom"], m["titre"], nom), "membre"))
    return out


# ------------------------------------------------------------------ le Bureau, la marque, l'icône
def bureau():
    """Le Bureau réel de la personne, tel que Windows le donne (redirigé sous OneDrive s'il l'est)."""
    autre = os.environ.get("RACCOURCI_BUREAU")
    if autre:
        return autre
    tampon = ctypes.create_unicode_buffer(1024)
    if ctypes.windll.shell32.SHGetFolderPathW(None, 0x0010, None, 0, tampon) == 0 and tampon.value:  # CSIDL_DESKTOPDIRECTORY
        return tampon.value
    return os.path.join(os.path.expanduser("~"), "Desktop")


def lire_marques():
    try:
        with io.open(MARQUE, encoding="utf-8") as fh:
            m = json.load(fh)
        return m if isinstance(m, dict) else {}
    except (OSError, ValueError):
        return {}


def ecrire_marque(nom, lnk, cible):
    marques = lire_marques()
    try:
        st = os.stat(lnk)
        marques[nom] = {"pose": datetime.date.today().isoformat(), "cible": cible, "lnk": lnk, "taille": st.st_size,
                        "mtime": int(st.st_mtime)}
        os.makedirs(os.path.dirname(MARQUE), exist_ok=True)
        with io.open(MARQUE, "w", encoding="utf-8") as fh:
            json.dump(marques, fh, ensure_ascii=False, indent=1)
    except OSError:
        pass


def icone(sorte):
    """« <imageres.dll>,<rang> », ou « » si la bibliothèque manque : le raccourci prend alors l'icône de sa cible."""
    if sorte == "menu":
        return ("%s,0" % ICONE_MENU) if os.path.isfile(ICONE_MENU) else ""
    return "%s,%d" % (IMAGERES, ICONES[sorte]) if os.path.isfile(IMAGERES) and sorte in ICONES else ""


def style_du_raccourci(chemin):
    """La fenêtre qu'un raccourci demande (1 normale, 3 agrandie, 7 réduite) : le champ ShowCommand de son en-tête, à
    l'octet 60."""
    try:
        with io.open(chemin, "rb") as fh:
            tete = fh.read(76)
        if len(tete) >= 64 and tete[:4] == b"L\x00\x00\x00":
            return int.from_bytes(tete[60:64], "little")
    except OSError:
        pass
    return None


# ------------------------------------------------------------------ le raccourci, par PowerShell (WScript.Shell)
def powershell(commande, **variables):
    """(code, sortie) d'une commande PowerShell ; ce qu'elle doit savoir lui passe par des variables d'environnement
    RE_… — ni guillemets ni accents à échapper. Sa sortie est lue en UTF-8 sans BOM."""
    env = dict(os.environ)
    env.update({"RE_" + k.upper(): str(v) for k, v in variables.items()})
    entete = "[Console]::OutputEncoding = New-Object System.Text.UTF8Encoding($false); "
    r = subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command",
                        entete + commande], capture_output=True, env=env, timeout=45,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return r.returncode, r.stdout.decode("utf-8", "replace").strip()


def cible_du_raccourci(lnk):
    code, sortie = powershell("$s = (New-Object -ComObject WScript.Shell).CreateShortcut($env:RE_LNK); "
                              "[Console]::Out.Write($s.TargetPath)", lnk=lnk)
    return sortie if code == 0 else ""


def poser_le_raccourci(lnk, cible, style, description, icone_):
    code, sortie = powershell(
        "$s = (New-Object -ComObject WScript.Shell).CreateShortcut($env:RE_LNK); $s.TargetPath = $env:RE_CIBLE; "
        "$s.WorkingDirectory = $env:RE_DOSSIER; $s.WindowStyle = [int]$env:RE_STYLE; $s.Description = $env:RE_DESCRIPTION; "
        "if ($env:RE_ICONE) { $s.IconLocation = $env:RE_ICONE }; $s.Save()",
        lnk=lnk, cible=cible, dossier=os.path.dirname(cible), style=style, description=description, icone=icone_)
    return code == 0 and os.path.isfile(lnk), sortie


def meme_chemin(a, b):
    return os.path.normcase(os.path.normpath(a or "")) == os.path.normcase(os.path.normpath(b or ""))


# ------------------------------------------------------------------ ce que fait le script
def assurer(cle="eve", poser=True, refaire=False):
    """Pose (ou répare) UN raccourci du Bureau de ce poste — « menu », « eve », « equipe », ou la clé d'un membre ; rend une
    phrase qui dit ce qui s'est passé. Rien ne l'arrête : un échec est une phrase. `poser=False` : dit seulement ce qui
    serait fait."""
    choix = [r for r in raccourcis(None if cle in BASE else [cle]) if r[0] == cle]
    if not choix:
        return "raccourci « %s » : pas de lanceur installé pour lui sur ce poste" % cle
    _cle, nom, cible, description, sorte = choix[0]
    etiquette = "raccourci « %s » sur le Bureau" % nom[:-4]
    if os.name != "nt":
        return "%s : sans objet hors de Windows" % etiquette
    if not os.path.isfile(cible):
        return "%s : %s est introuvable" % (etiquette, cible)
    try:
        dossier = bureau()
        lnk = os.path.join(dossier, nom)
        marque = lire_marques().get(nom) or {}
        if os.path.isfile(lnk):
            st = os.stat(lnk)
            # Le raccourci que cette marque a posé, intact depuis : rien à lire, rien à lancer (le cas de tous les jours).
            if (not refaire and marque.get("lnk") == lnk and meme_chemin(marque.get("cible"), cible)
                    and marque.get("taille") == st.st_size and marque.get("mtime") == int(st.st_mtime)):
                return "%s : déjà là (%s)" % (etiquette, lnk)
            actuelle = cible_du_raccourci(lnk)
            if meme_chemin(actuelle, cible) and not refaire:
                if poser:
                    ecrire_marque(nom, lnk, cible)
                return "%s : déjà là (%s)" % (etiquette, lnk)
            if actuelle and os.path.exists(actuelle) and not meme_chemin(actuelle, cible) and not refaire:
                return "%s : %s existe déjà et mène ailleurs (%s) — laissé tel quel" % (etiquette, nom, actuelle)
            verbe = "refait" if refaire else "refait (il visait %s, qui n'existe pas ici)" % (actuelle or "rien")
            style = style_du_raccourci(lnk) or FENETRE_NORMALE
        else:
            if marque.get("lnk") == lnk and meme_chemin(marque.get("cible"), cible) and not refaire:
                return ("%s : retiré par la personne, pas remis (python scripts/raccourci_eve.py --refaire le remet)"
                        % etiquette)
            verbe, style = "posé", FENETRE_NORMALE
        if not poser:
            return "%s : serait %s (%s)" % (etiquette, verbe, lnk)
        os.makedirs(dossier, exist_ok=True)
        ok, erreur = poser_le_raccourci(lnk, cible, style, description, icone(sorte))
        if not ok:
            return "%s : IMPOSSIBLE à poser (%s) — %s" % (etiquette, lnk, erreur or "PowerShell n'a rien dit")
        ecrire_marque(nom, lnk, cible)
        return "%s : %s (%s)" % (etiquette, verbe.upper() if verbe == "posé" else verbe, lnk)
    except (OSError, subprocess.SubprocessError) as x:
        return "%s : impossible (%s)" % (etiquette, str(x) or type(x).__name__)


def assurer_tous(poser=True, refaire=False, membres=None):
    """Les raccourcis du menu, d'Eve et de l'équipe (et des membres, avec `membres`) : une phrase par raccourci."""
    return [assurer(r[0], poser=poser, refaire=refaire) for r in raccourcis(membres)]


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description="Pose les raccourcis de l'équipe IA sur le Bureau de ce poste : le menu, "
                                            "Eve et Équipe IA, et, avec --membres, un par membre.")
    p.add_argument("--voir", action="store_true", help="dit ce qui serait fait, n'écrit rien")
    p.add_argument("--refaire", action="store_true", help="les pose ou les refait, même retirés par la personne")
    p.add_argument("--membres", nargs="*", metavar="CLÉ",
                   help="aussi un raccourci par membre installé sur ce poste ; sans clé, tous (%s)"
                        % ", ".join(k for k in entreprise.SESSIONS if k != "eve"))
    a = p.parse_args()
    membres = None
    if a.membres is not None:
        membres = [entreprise.membre(m).get("cle", m.lower()) for m in a.membres]
        inconnus = [m for m in membres if m not in entreprise.MEMBRES or m == "eve"]
        if inconnus:
            p.error("membre inconnu : %s" % ", ".join(inconnus))
    messages = assurer_tous(poser=not a.voir, refaire=a.refaire, membres=membres)
    for m in messages:
        print(m)
    return 1 if any("IMPOSSIBLE" in m or "impossible" in m for m in messages) else 0


if __name__ == "__main__":
    sys.exit(main())
