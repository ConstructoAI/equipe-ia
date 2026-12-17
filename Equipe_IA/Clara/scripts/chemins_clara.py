"""chemins_clara.py — où sont les dossiers communs, vus d'un script de Clara : la seule source de ses scripts.

On remonte depuis le dossier du script (jamais depuis le dossier courant) jusqu'à trouver :
- les scripts communs d'Eve : un dossier « scripts » qui contient fil.py, acces_base.py et calendrier_en_ligne.py
  (Equipe_IA\\scripts). Le dossier scripts de Clara n'a pas ces trois fichiers : il n'est jamais pris pour eux ;
- Dossier Clients : celui du dossier partagé, à côté d'Equipe_IA ; à défaut, le premier ancêtre qui en a un.

Depuis Equipe_IA\\Clara\\scripts, on voit donc Equipe_IA\\Clara\\scripts, Equipe_IA\\Clara, Equipe_IA (ses scripts), puis
le dossier partagé (Dossier Clients). Aucun lecteur ni chemin de poste n'est écrit en dur : les mêmes règles valent sur
chaque poste, quelle que soit sa racine.

    import chemins_clara as chemins
    chemins.scripts_communs()        # …\\Equipe_IA\\scripts
    chemins.gestion()                # …\\Equipe_IA
    chemins.dossier_clients()        # …\\Dossier Clients
    python scripts\\chemins_clara.py [départ]      # où sont ces dossiers, vus de ce départ (le dossier du script)

Rien n'est créé ici.
"""
import os

ICI = os.path.dirname(os.path.realpath(os.path.abspath(__file__)))
MARQUES = ("fil.py", "acces_base.py", "calendrier_en_ligne.py")


def _ancetres(depart):
    d = os.path.abspath(depart)
    while True:
        yield d
        parent = os.path.dirname(d)
        if parent == d:
            return
        d = parent


def scripts_communs(depart=ICI):
    """Le dossier des scripts communs d'Eve (Equipe_IA\\scripts)."""
    for d in _ancetres(depart):
        for cand in (os.path.join(d, "scripts"), os.path.join(d, "Equipe_IA", "scripts")):
            if all(os.path.isfile(os.path.join(cand, m)) for m in MARQUES):
                return cand
    raise FileNotFoundError("scripts communs introuvables en remontant depuis %s (attendu : Equipe_IA\\scripts, "
                            "avec %s)" % (depart, ", ".join(MARQUES)))


def gestion(depart=ICI):
    """Le dossier Equipe_IA : celui qui porte les scripts communs."""
    return os.path.dirname(scripts_communs(depart))


def dossier_clients(depart=ICI):
    """Le Dossier Clients du dossier partagé, à côté d'Equipe_IA (comme chemins.GENERAL des scripts communs).

    On prend d'abord celui du dossier partagé (le parent d'Equipe_IA), et la remontée ne prend jamais un Dossier
    Clients rangé dans Equipe_IA : une copie qu'OneDrive y apporterait serait plus proche, et ce ne serait pas la bonne.
    """
    try:
        gestion_ = gestion(depart)
    except FileNotFoundError:
        gestion_ = None
    if gestion_:
        cand = os.path.join(os.path.dirname(gestion_), "Dossier Clients")
        if os.path.isdir(cand):
            return cand
    for d in _ancetres(depart):
        if gestion_ and os.path.normcase(d) == os.path.normcase(gestion_):
            continue
        cand = os.path.join(d, "Dossier Clients")
        if os.path.isdir(cand):
            return cand
    raise FileNotFoundError("Dossier Clients introuvable en remontant depuis %s" % depart)


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    depart = sys.argv[1] if len(sys.argv) > 1 else ICI
    print("départ          :", depart)
    for nom, f in (("scripts communs", scripts_communs), ("Equipe_IA      ", gestion), ("Dossier Clients", dossier_clients)):
        try:
            print("%s : %s" % (nom, f(depart)))
        except FileNotFoundError as ex:
            print("%s : introuvable (%s)" % (nom, ex))
