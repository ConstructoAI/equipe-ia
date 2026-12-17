"""nettoyer_dossiers_vides.py — Retirer les dossiers vides laissés par un classement.

Quand on range un dossier de chantier, les dossiers d'origine se vident. Windows refuse
souvent de les supprimer dans la foulée : OneDrive les tient ouverts le temps de
propager les déplacements vers le nuage, et renvoie « Accès refusé » sur un dossier
pourtant vide. Le verrou tombe une fois la synchronisation finie — d'où cet outil, à
relancer plus tard.

    python scripts/nettoyer_dossiers_vides.py                 # tous les chantiers
    python scripts/nettoyer_dossiers_vides.py "101. Client Exemple (123 rue Exemple, Ville)"
    python scripts/nettoyer_dossiers_vides.py --voir          # sans rien supprimer

Ne touche QU'AUX DOSSIERS VIDES, et jamais aux dossiers de l'arborescence type :
un `06. Échéancier sous-traitant` vide attend ses pièces, il reste en place.
"""
import argparse
import os
import stat
import sys
import time

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER_CLIENTS = os.path.join(os.path.dirname(RACINE), "Dossier Clients")

# Les étapes de l'arborescence type : elles ont le droit d'être vides.
PROTEGES = ("01.", "02.", "03.", "04.", "05.", "06.", "07.", "08.", "SECTION ")

ESSAIS = 6
PAUSE = 1.0


def protege(rel):
    """Un dossier de l'arborescence type, ou l'un de ses sous-dossiers."""
    return any(part.startswith(PROTEGES) for part in rel.split(os.sep))


def vides_de(racine):
    """Les dossiers vides sous `racine`, les plus profonds d'abord."""
    trouves = []
    for dossier, _, _ in os.walk(racine, topdown=False):
        if dossier == racine:
            continue
        rel = os.path.relpath(dossier, racine)
        if protege(rel):
            continue
        try:
            if not os.listdir(dossier):
                trouves.append(dossier)
        except OSError:
            pass
    return trouves


def nettoyer(racine, faire):
    """Retourne (retirés, bloqués). Plusieurs passes : retirer un dossier
    peut en vider un autre, celui qui le contenait.
    """
    retires, bloques = [], []
    for _ in range(ESSAIS):
        lot = [d for d in vides_de(racine) if d not in retires]
        if not lot:
            break
        progres = False
        for d in lot:
            if not faire:
                retires.append(d)
                progres = True
                continue
            try:
                os.rmdir(d)
                retires.append(d)
                progres = True
            except OSError:
                # « Accès refusé » sur un dossier pourtant vide vient presque
                # toujours de l'attribut LECTURE SEULE que OneDrive pose sur ses
                # dossiers (lecture seule + point d'analyse). On le retire et on
                # réessaie ; ce n'est pas une question de patience, attendre ne
                # sert à rien.
                try:
                    os.chmod(d, stat.S_IWRITE)
                    os.rmdir(d)
                    retires.append(d)
                    progres = True
                except OSError:
                    pass
        if not faire:
            break
        if not progres:
            time.sleep(PAUSE)
    bloques = [d for d in vides_de(racine) if d not in retires]
    return retires, bloques


def main():
    p = argparse.ArgumentParser(
        description="Retirer les dossiers vides laissés par un classement.")
    p.add_argument("chantier", nargs="?",
                   help="nom d'un dossier client ; tous par défaut")
    p.add_argument("--voir", action="store_true",
                   help="montrer sans rien supprimer")
    a = p.parse_args()

    if not os.path.isdir(DOSSIER_CLIENTS):
        sys.exit(f"dossier introuvable : {DOSSIER_CLIENTS}")

    if a.chantier:
        cibles = [os.path.join(DOSSIER_CLIENTS, a.chantier)]
        if not os.path.isdir(cibles[0]):
            sys.exit(f"chantier introuvable : {cibles[0]}")
    else:
        cibles = [os.path.join(DOSSIER_CLIENTS, d)
                  for d in sorted(os.listdir(DOSSIER_CLIENTS))
                  if os.path.isdir(os.path.join(DOSSIER_CLIENTS, d))]

    total_r, total_b = 0, 0
    for racine in cibles:
        retires, bloques = nettoyer(racine, faire=not a.voir)
        if not retires and not bloques:
            continue
        nom = os.path.basename(racine)
        verbe = "à retirer" if a.voir else "retiré(s)"
        print(f"{nom}")
        if retires:
            print(f"  {len(retires)} dossier(s) vide(s) {verbe} :")
            for d in retires[:12]:
                print(f"        {os.path.relpath(d, racine)}")
            if len(retires) > 12:
                print(f"        … et {len(retires) - 12} autre(s)")
        if bloques:
            print(f"  {len(bloques)} bloqué(s) par Windows — "
                  f"OneDrive synchronise encore, relancer plus tard :")
            for d in bloques[:12]:
                print(f"        {os.path.relpath(d, racine)}")
        total_r += len(retires)
        total_b += len(bloques)

    if not total_r and not total_b:
        print("Aucun dossier vide à retirer.")
    else:
        print(f"\n{total_r} retiré(s), {total_b} encore bloqué(s).")


if __name__ == "__main__":
    main()
