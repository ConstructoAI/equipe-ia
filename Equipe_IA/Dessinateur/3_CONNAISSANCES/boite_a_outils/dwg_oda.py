r"""Le DWG d'une feuille par l'ODA File Converter (la 2D par l'ODA).

Ce que fait ce module, dans l'ordre :
  1. il trouve l'ODA sur le poste (la variable ODA_CONVERTER, puis son installation sous C:\Program Files\ODA\) ;
     sans lui, rien ne se fait ;
  2. la garde des textes justifiés : AutoCAD dessine un TEXT justifié depuis son point d'insertion (code 10), ezdxf depuis son point
     d'alignement (code 11). La trousse pose des TEXT justifiés (centrés par défaut, feuille.py) avec les deux codes
     égaux ; un DWG tiré tel quel s'afficherait décalé dans AutoCAD. Tant que le code 10 n'est pas calculé (la largeur
     d'avance de la police), le module S'ARRÊTE au premier texte justifié ; --forcer ne sert qu'aux essais ;
  3. la conversion en AutoCAD 2018 (R2018), SANS l'audit de l'ODA (le standard, § 6 : il change des entités) ;
  4. jamais par-dessus un fichier qui existe, sauf --remplacer <sha256 attendu de l'existant> : on compare d'abord ce
     qui est sur le disque, le destinataire a pu l'enregistrer ;
  5. la relecture du DWG par l'ODA, comparée à la source : le nombre d'entités par présentation et par type ; un écart
     arrête. Le DWG se juge relu par l'ODA (le standard, § 6).
Une révision d'un DWG existant ne passe PAS par ici : l'aller-retour de l'ODA, en DXF binaire, et seules les valeurs
changées greffées, au bit, contre un aller-retour à vide (jamais un DWG réécrit en entier par ezdxf).

Usage : python dwg_oda.py <source.dxf> <sortie.dwg> [--forcer] [--remplacer <sha256>]
Code de sortie : 0, écrit et relu sans écart ; 1, arrêté (la garde, un écart, un fichier existant) ; 2, l'ODA manque.
"""
import collections
import glob
import hashlib
import os
import sys

import ezdxf
from ezdxf.addons import odafc

CHEMINS_ODA = []               # des chemins de plus, propres à un poste ; d'office, ODA_CONVERTER, puis C:\Program Files\ODA\
JUSTIFIE_H = {1, 2, 4}        # CENTER, RIGHT, MIDDLE ; 0 LEFT, 3 ALIGNED et 5 FIT ont leurs propres règles


def sha256(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def chemin_oda():
    """Le chemin de ODAFileConverter.exe sur ce poste, ou None. Le fichier nommé, jamais un dossier."""
    candidats = [os.environ.get("ODA_CONVERTER", "")] + CHEMINS_ODA
    candidats += sorted(glob.glob(r"C:\Program Files\ODA\ODAFileConverter*\ODAFileConverter.exe"), reverse=True)
    for c in candidats:
        if c and os.path.isfile(c):
            return c
    return None


def textes_justifies(doc):
    """Les TEXT et ATTRIB justifiés (halign 1, 2 ou 4, ou valign non nul), partout : présentations et blocs."""
    trouves = []
    for bloc in doc.blocks:                   # les présentations sont aussi des blocs (*Model_Space, *Paper_Space…)
        for e in bloc:
            if e.dxftype() in ("TEXT", "ATTRIB", "ATTDEF"):
                h, v = e.dxf.get("halign", 0), e.dxf.get("valign", 0)
                if h in JUSTIFIE_H or (v != 0 and h not in (3, 5)):
                    trouves.append((bloc.name, e.dxf.handle, h, v, e.dxf.get("text", "")[:40]))
    return trouves


def compter(doc):
    """Le nombre d'entités par présentation et par type (les poignées exclues)."""
    c = collections.Counter()
    for lay in doc.layouts:
        for e in lay:
            c[(lay.name, e.dxftype())] += 1
    return c


def vers_dwg(source, sortie, forcer=False, remplacer=None):
    """Rend (ok, lignes)."""
    lignes = []
    oda = chemin_oda()
    if not oda:
        return None, ["ODA ABSENT : aucun ODAFileConverter.exe (ni ODA_CONVERTER, ni C:\\Program Files\\ODA\\ODAFileConverter*, ni "
                                   + (", ".join(CHEMINS_ODA) or "autre chemin") + ")"]
    ezdxf.options.set("odafc-addon", "win_exec_path", oda)
    lignes.append(f"ODA : {oda}")
    if not os.path.isfile(source):
        return False, lignes + [f"SOURCE ABSENTE : {source}"]
    doc = ezdxf.readfile(source)
    just = textes_justifies(doc)
    if just:
        lignes.append(f"GARDE DES TEXTES JUSTIFIÉS : {len(just)} texte(s) justifié(s), le code 10 non calculé ; "
                      f"le premier : bloc {just[0][0]}, poignée {just[0][1]}, halign {just[0][2]}, valign {just[0][3]}, "
                      f"« {just[0][4]} »")
        if not forcer:
            return False, lignes + ["ARRÊT : ce DWG s'afficherait décalé dans AutoCAD ; ne le livre pas"]
        lignes.append("--forcer : essai seulement, ce DWG ne se livre pas")
    if os.path.exists(sortie):
        disque = sha256(sortie)
        if remplacer != disque:
            return False, lignes + [f"EXISTE : {sortie} (sha256 {disque}) ; rien n'est écrit par-dessus "
                                    f"(--remplacer <ce sha256>, après l'avoir comparé à la livraison)"]
        lignes.append(f"remplace {sortie}, le sha256 du disque vérifié")
    odafc.convert(source, sortie, version="R2018", audit=False, replace=True)
    relu = odafc.readfile(sortie)
    avant, apres = compter(doc), compter(relu)
    ecarts = {k: (avant.get(k, 0), apres.get(k, 0)) for k in set(avant) | set(apres) if avant.get(k, 0) != apres.get(k, 0)}
    lignes.append(f"DWG : {sortie} ; {os.path.getsize(sortie)} octets ; sha256 {sha256(sortie)}")
    lignes.append(f"relu par l'ODA : {sum(apres.values())} entités dans {len(relu.layouts)} présentation(s), "
                  f"contre {sum(avant.values())} à la source")
    if ecarts:
        for (lay, typ), (a, b) in sorted(ecarts.items()):
            lignes.append(f"ÉCART : {lay}, {typ} : {a} à la source, {b} au DWG relu")
        return False, lignes + ["ARRÊT : le DWG relu diffère de la source"]
    return True, lignes + ["PASSE : le DWG relu a les mêmes entités, présentation par présentation, type par type"]


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 2 or a[0] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    forcer = "--forcer" in a
    remp = a[a.index("--remplacer") + 1] if "--remplacer" in a else None
    ok, sortie = vers_dwg(a[0], a[1], forcer=forcer, remplacer=remp)
    print("\n".join(sortie))
    sys.exit(2 if ok is None else (0 if ok else 1))
