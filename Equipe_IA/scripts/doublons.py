"""doublons.py — Trouver les fichiers en double dans un dossier de chantier.

Un même document finit souvent enregistré deux fois, sous deux noms : une pièce jointe
ouverte deux fois, un scan refait, une copie de travail. Ce script compare le CONTENU,
jamais les noms — deux fichiers ne sont dits identiques que si leurs octets le sont.

    python scripts/doublons.py                      # tous les chantiers
    python scripts/doublons.py "101. Client Exemple"
    python scripts/doublons.py "101. Client Exemple" --supprimer

Sans `--supprimer`, rien n'est touché : le script se contente de montrer. Avec, il garde
un exemplaire et envoie les autres à la **corbeille** — jamais de suppression
définitive.

**Il ne compare jamais deux chantiers entre eux.** Un même fichier présent chez deux
clients n'est pas un doublon : c'est le plus souvent une facture que le fournisseur a
émise pour deux chantiers à la fois, et sa présence dans les deux dossiers est voulue.
"""
import argparse
import hashlib
import os
import re
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER_CLIENTS = os.path.join(os.path.dirname(RACINE), "Dossier Clients")

# Les fichiers de mise en forme d'une page web sauvegardée se répètent légitimement d'un
# dossier « _files » à l'autre.
IGNORER = ("_files",)


def empreinte(chemin):
    h = hashlib.md5()
    try:
        with open(chemin, "rb") as f:
            for bloc in iter(lambda: f.read(1 << 20), b""):
                h.update(bloc)
    except OSError:
        return None
    return h.hexdigest()


def a_ignorer(chemin, racine):
    rel = os.path.relpath(chemin, racine)
    return any(marque in rel for marque in IGNORER)


def groupes(racine):
    """Les lots de fichiers identiques sous `racine`, plus d'un exemplaire."""
    par_empreinte = {}
    for dossier, _, fichiers in os.walk(racine):
        for nom in fichiers:
            chemin = os.path.join(dossier, nom)
            if a_ignorer(chemin, racine):
                continue
            e = empreinte(chemin)
            if e:
                par_empreinte.setdefault(e, []).append(chemin)
    return [sorted(v) for v in par_empreinte.values() if len(v) > 1]


# Un identifiant dans le nom : un numéro à préfixe (« D-0001 », « F-0001 »), un numéro collé à ses lettres
# (« FC0000001 »), ou toute suite d'au moins quatre chiffres.
IDENTIFIANT = re.compile(r"([A-Z]{1,4}-\d{3,}|[A-Z]{2,4}\d{5,}|\b\d{4,}\b)", re.IGNORECASE)


def a_garder(lot):
    """L'exemplaire dont le nom sera le plus utile dans deux ans.

    L'ordre des critères compte. On écarte d'abord ce qui s'annonce comme un rebut
    (« - Copie », « 2e exemplaire »). On préfère ensuite le nom qui PORTE UN
    IDENTIFIANT — « DEVIS D-0001 » se retrouve à la recherche, « devis fenetre
    avec ajout moulure » non. À égalité seulement, le nom le plus long, qui en dit
    généralement davantage.
    """
    def score(c):
        nom = os.path.basename(c)
        bas = nom.lower()
        # « (5) » que Windows ajoute au 5e téléchargement du même fichier, comme « -
        # Copie » : la marque d'un exemplaire de trop.
        rebut = (any(m in bas for m in ("copie", "copy", "exemplaire"))
                 or bool(re.search(r"\(\d+\)\s*(\.[a-z0-9]+)?$", bas)))
        return (rebut, not bool(IDENTIFIANT.search(nom)), -len(nom), c)
    return sorted(lot, key=score)[0]


def corbeille(chemin):
    """Supprime en passant par la corbeille, jamais définitivement."""
    try:
        from win32com.shell import shell, shellcon
    except ImportError:
        return False, "pywin32 absent"
    try:
        shell.SHFileOperation((0, shellcon.FO_DELETE, chemin, None,
                               shellcon.FOF_ALLOWUNDO | shellcon.FOF_NOCONFIRMATION
                               | shellcon.FOF_SILENT, None, None))
        return not os.path.exists(chemin), ""
    except Exception as e:
        return False, str(e)[:60]


def main():
    p = argparse.ArgumentParser(description="Fichiers en double dans un chantier.")
    p.add_argument("chantier", nargs="?", help="nom d'un dossier client")
    p.add_argument("--supprimer", action="store_true",
                   help="envoyer les doublons à la corbeille")
    a = p.parse_args()

    if a.chantier:
        cibles = [os.path.join(DOSSIER_CLIENTS, a.chantier)]
        if not os.path.isdir(cibles[0]):
            sys.exit(f"chantier introuvable : {cibles[0]}")
    else:
        cibles = [os.path.join(DOSSIER_CLIENTS, d)
                  for d in sorted(os.listdir(DOSSIER_CLIENTS))
                  if os.path.isdir(os.path.join(DOSSIER_CLIENTS, d))
                  and d != "Template"]

    total_lots, total_sup, octets = 0, 0, 0
    for racine in cibles:
        lots = groupes(racine)
        if not lots:
            continue
        print(f"\n{os.path.basename(racine)}")
        for lot in lots:
            garde = a_garder(lot)
            total_lots += 1
            print(f"  {len(lot)} exemplaires identiques :")
            for c in lot:
                marque = "GARDÉ  " if c == garde else "doublon"
                print(f"      [{marque}] {os.path.relpath(c, racine)}")
            if not a.supprimer:
                continue
            for c in lot:
                if c == garde:
                    continue
                taille = os.path.getsize(c)
                ok, err = corbeille(c)
                if ok:
                    total_sup += 1
                    octets += taille
                else:
                    print(f"      [!] non supprimé : {err}")

    if not total_lots:
        print("Aucun doublon.")
        return
    print(f"\n{total_lots} lot(s) de doublons.")
    if a.supprimer:
        print(f"{total_sup} fichier(s) envoyé(s) à la corbeille, "
              f"{octets / 1024 / 1024:.1f} Mo libérés.")
    else:
        print("Rien n'a été supprimé — ajouter --supprimer pour le faire.")


if __name__ == "__main__":
    main()
