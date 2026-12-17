# -*- coding: utf-8 -*-
"""chemins.py — où vit chaque dossier de l'équipe : la seule source.

Tout part de l'emplacement de ce fichier : aucun lecteur ni chemin de poste n'est écrit en dur, ce qui vaut sur tous
les postes.

    <Partage>\\                    le dossier partagé de l'entreprise (OneDrive ou SharePoint)
        Equipe_IA\\                la trousse : Eve à la racine ; dessous, Clara, Estimateur, Dessinateur, Eric,
                                   Ingenieur, Avocat, Notaire, Fichiers vivants, GCR - Fiches techniques, modeles,
                                   scripts
        Dossier Clients\\          un dossier par chantier
        Scan\\, Inventaire\\, Logo\\

    import chemins
    chemins.dossier("Clara")              # …\\Equipe_IA\\Clara
    chemins.vivants("Ordis")              # …\\Equipe_IA\\Fichiers vivants\\Ordis
    chemins.clara("qui_fait_quoi.md")     # …\\Equipe_IA\\Clara\\qui_fait_quoi.md
    python scripts/chemins.py             # dit où est chaque dossier, sur ce poste

Rien n'est créé ici.
"""
import os
import sys

SCRIPTS = os.path.dirname(os.path.abspath(__file__))   # …\Equipe_IA\scripts
GESTION = os.path.dirname(SCRIPTS)                     # …\Equipe_IA
GENERAL = os.path.dirname(GESTION)                     # le dossier partagé : Dossier Clients, Inventaire, Scan, Logo


def _dossiers_des_membres():
    """Les dossiers des membres de l'équipe sous Equipe_IA, d'après entreprise.MEMBRES (Eve vit à la racine)."""
    try:
        if SCRIPTS not in sys.path:
            sys.path.insert(0, SCRIPTS)
        import entreprise
        return tuple(m["dossier"] for m in entreprise.MEMBRES.values() if m.get("dossier"))
    except Exception:  # un entreprise.py illisible ne fait jamais tomber chemins.py
        return ("Clara", "Estimateur", "Dessinateur", "Eric", "Ingenieur", "Avocat", "Notaire")


# Les dossiers de l'équipe, sous Equipe_IA.
EQUIPE = _dossiers_des_membres() + ("Fichiers vivants", "GCR - Fiches techniques")

# La partie de Jessica propre à chaque poste (son environnement Python, son atelier, ses réglages) : jamais dans le
# dossier partagé.
DESSINATEUR_LOCAL = r"C:\Dev\Dessinateur"


def dossier(nom):
    """Le dossier « nom » de l'équipe, sous Equipe_IA. Ne crée rien : l'appelant vérifie qu'il existe."""
    return os.path.join(GESTION, nom)


def vivants(*parties):
    """Un chemin sous Fichiers vivants."""
    return os.path.join(dossier("Fichiers vivants"), *parties)


def clara(*parties):
    """Un chemin sous le dossier de Clara (le fil, les journaux, qui_fait_quoi.md, les savoirs)."""
    return os.path.join(dossier("Clara"), *parties)


def lanceur_jessica():
    """Le lanceur de Jessica, dans sa trousse ; None si l'atelier du poste (C:\\Dev\\Dessinateur, avec son CLAUDE.md)
    n'existe pas : Jessica n'est pas installée ici. Le lanceur, partagé, existe sur tous les postes ; c'est l'atelier
    qui dit si elle peut tourner : le même test que _Jessica.bat et Equipe IA.bat (son environnement, _ENV, elle le
    bâtit elle-même à sa première séance)."""
    if not os.path.isfile(os.path.join(DESSINATEUR_LOCAL, "CLAUDE.md")):
        return None
    return os.path.join(GESTION, "Dessinateur", "_Jessica.bat")


def _etat():
    print("Equipe_IA          :", GESTION)
    print("Le dossier partagé :", GENERAL)
    for nom in EQUIPE:
        p = dossier(nom)
        print("  %-24s %s" % (nom, "présent" if os.path.isdir(p) else "INTROUVABLE"))
    for nom in ("Dossier Clients", "Scan", "Inventaire", "Logo"):
        p = os.path.join(GENERAL, nom)
        print("  %-24s %s" % (nom, "présent" if os.path.isdir(p) else "absent du dossier partagé"))
    print("  %-24s %s" % ("lanceur de Jessica", lanceur_jessica() or "— pas installée sur ce poste (pas d'atelier)"))


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) > 1 and sys.argv[1] in ("-h", "--help", "/?"):
        print(__doc__)
        sys.exit(0)
    _etat()
