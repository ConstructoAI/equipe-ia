"""Le poste de cette machine : la clé que les scripts donnent à leurs tables (fil.py, journal_ajout.py, la veille…).

La clé d'un poste est celle de son bloc dans `profil_entreprise.json` (« postes »). Elle se trouve ainsi, dans l'ordre :
POSTE_SESSION (pour un essai), sinon la première ligne de %LOCALAPPDATA%\\EquipeIA\\poste.txt (hors du dossier partagé :
propre à la machine), sinon le poste du profil dont « session_windows » est la session ouverte, sinon la session Windows
elle-même, en minuscules.

Le Serveur local, s'il y en a un, est le poste du profil qui porte « serveur_local » : l'ordinateur où l'équipe complète
reste ouverte. Il se reconnaît à son poste.txt, et à lui seul : deux ordinateurs peuvent ouvrir la même session Windows.
La seule façon d'écrire poste.txt (ASCII, sans BOM ni espace) : `python scripts/poste_local.py --poser <clé du poste>`
(« serveur » pour le Serveur local du profil d'exemple). Le fichier se lit quand même s'il a un BOM, s'il est en
UTF-16, s'il porte des espaces ou des majuscules : un poste.txt mal écrit ne fait jamais planter un script.

LE POSTE QUI MÈNE. Ce qu'un seul poste écrit ou surveille pour toute l'équipe — le tableau du fil, JOURNAL.md, la carte
STRUCTURE.md, les dossiers des nouveaux projets, le dossier Scan, les dépôts et les commentaires d'EG — revient au
Serveur local s'il y en a un, sinon au poste du Répondant, sinon au premier poste du profil (`poste_qui_mene()`). Deux
postes qui écriraient le même fichier feraient naître des copies en conflit.

    python scripts/poste_local.py              # imprime la clé du poste
    python scripts/poste_local.py --qui-mene   # imprime la clé du poste qui mène (code 1 sans profil)
    python scripts/poste_local.py --poser serveur
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entreprise  # noqa: E402

SERVEUR = entreprise.cle_du_serveur()      # la clé du Serveur local au profil ; « » s'il n'y en a pas
FICHIER = entreprise.dossier_local("poste.txt")


def session():
    """La clé du poste de cette machine (voir l'en-tête)."""
    return entreprise.cle_du_poste_de_la_session()


def est_serveur():
    """Vrai sur le Serveur local : le profil en nomme un, et c'est ce poste."""
    return bool(entreprise.cle_du_serveur()) and session() == entreprise.cle_du_serveur()


def est_poste_de_travail():
    """Vrai sur le poste de travail de la personne dont le Serveur local tient le fond : même personne que le serveur,
    mais pas le serveur. Sur ce poste, Eve fait ce qu'on lui demande dans sa console ; la veille, les surveillances et
    l'équipe tournent au Serveur local."""
    serveur = entreprise.poste(entreprise.cle_du_serveur())
    ici = entreprise.poste(session())
    if not serveur or not ici or est_serveur():
        return False
    return (ici.get("personne") or "") == (serveur.get("personne") or "") != ""


def poste_qui_mene():
    """La clé du poste qui mène (voir l'en-tête) : le Serveur local, sinon le poste du Répondant, sinon le premier poste
    du profil ; « » sans poste au profil."""
    if entreprise.cle_du_serveur():
        return entreprise.cle_du_serveur()
    for p in entreprise.postes():
        if entreprise.personne(p.get("personne", "")).get("role") == "repondant":
            return p["cle"].lower()
    postes = entreprise.postes()
    return postes[0]["cle"].lower() if postes else ""


def est_poste_qui_mene():
    """Vrai sur le poste qui mène."""
    mene = poste_qui_mene()
    return bool(mene) and session() == mene


# Les mêmes, sous leur autre nom.
poste_du_fond = poste_qui_mene
est_poste_du_fond = est_poste_qui_mene


def poste_txt_manque_au_serveur():
    """Toujours faux : rien d'autre que poste.txt ne dit qu'une machine est le Serveur local. S'il manque, le poste
    se prend pour celui de sa session Windows ; le recréer avec `--poser`."""
    return False


def libelle():
    """Pour un humain : le nom du poste au profil (« Serveur local », « poste du Dirigeant »…), sinon la session."""
    return entreprise.poste(session()).get("nom") or (os.environ.get("USERNAME") or "?")


def _main(argv):
    if argv and argv[0] in ("-h", "--help", "/?"):
        print(__doc__)
        return 0
    if argv and argv[0] == "--qui-mene":
        print(poste_qui_mene())
        return 0 if poste_qui_mene() else 1
    if len(argv) >= 2 and argv[0] == "--poser":
        valeur = argv[1].strip().lower()
        if not valeur.isascii() or not valeur.isalnum():
            sys.exit("refus : une clé en lettres et chiffres ASCII seulement")
        os.makedirs(os.path.dirname(FICHIER), exist_ok=True)
        with open(FICHIER, "w", encoding="ascii", newline="\n") as f:
            f.write(valeur + "\n")
        print("poste.txt : %s (%s)" % (valeur, FICHIER))
        if not entreprise.poste(valeur):
            print("⚠️ le profil de l'entreprise ne connaît pas de poste « %s » : l'y ajouter (profil_entreprise.json)" % valeur)
        return 0
    print(session())
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(_main(sys.argv[1:]))
