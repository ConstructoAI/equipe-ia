#!/usr/bin/env python3
"""A-401 — Tableaux et nomenclatures, générés depuis modele.py (via nomenclature.py) :
tableau des ouvertures, récapitulatif par façade, tableau des pièces, types de murs, index des feuilles."""
import sys
from collections import Counter
from feuille import *
from feuille import TA
from modele import *
from nomenclature import ouvertures, pieces, TYPES_MURS

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
doc = nouveau()
f = Feuille(doc)
msp = f.msp
H_TXT = 3.8 * K
RANG = 8.2 * K
Z = 1.3


def T(s, x, y, h=H_TXT, layer="A-TEXTE", al=TA.MIDDLE_LEFT):
    t = msp.add_text(s.upper(), height=h, dxfattribs={"layer": layer, "style": "PLAN"})
    t.set_placement((x, y), align=al)


def tableau(titre, x0, ytop, cols, lignes, note=None):
    """cols : [(intitulé, largeur, alignement 'g'|'c')] ; renvoie le bas du tableau."""
    T(titre, x0, ytop + 9 * K, 5.6 * K, "A-TITRES", TA.LEFT)
    cols = [(n, w * Z, a) for (n, w, a) in cols]
    larg = sum(c[1] for c in cols)
    y = ytop
    msp.add_lwpolyline([(x0, y), (x0 + larg, y), (x0 + larg, y - RANG * 1.3), (x0, y - RANG * 1.3)], close=True,
                       dxfattribs={"layer": "A-CARTOUCHE"})
    xx = x0
    for (nom, w, al) in cols:
        T(nom, xx + (w / 2 if al == "c" else 2.2 * K), y - RANG * 0.65, 3.4 * K, "A-TITRES", TA.MIDDLE_CENTER if al == "c" else TA.MIDDLE_LEFT)
        xx += w
    y -= RANG * 1.3
    for i, row in enumerate(lignes):
        xx = x0
        for (val, (nom, w, al)) in zip(row, cols):
            T(str(val), xx + (w / 2 if al == "c" else 2.2 * K), y - RANG / 2, H_TXT, "A-TEXTE",
              TA.MIDDLE_CENTER if al == "c" else TA.MIDDLE_LEFT)
            xx += w
        y -= RANG
        msp.add_line((x0, y), (x0 + larg, y), dxfattribs={"layer": "A-CARTOUCHE-FIN"})
    xx = x0
    for (_, w, _) in cols:
        msp.add_line((xx, ytop), (xx, y), dxfattribs={"layer": "A-CARTOUCHE-FIN"})
        xx += w
    msp.add_lwpolyline([(x0, ytop), (x0 + larg, ytop), (x0 + larg, y), (x0, y)], close=True, dxfattribs={"layer": "A-CARTOUCHE"})
    if note:
        for j, s in enumerate(note):
            T(s, x0, y - 7 * K - 6.0 * K * j, 3.4 * K, "A-TEXTE", TA.MIDDLE_LEFT)
        y -= 7 * K + 6.0 * K * len(note)
    return y


# ---------------------------------------------------------------- tableau des ouvertures
OUV = ouvertures()
NIV = {"SOUS-SOL": "S.-SOL", "REZ-DE-CHAUSSÉE": "RDC", "ÉTAGE": "ÉTAGE"}
rows = []
for o in OUV:
    rows.append((o["rep"], o["genre"], fmt(o["larg"]), fmt(o["haut"]), fmt(o["allege"]) if o["allege"] else "S.O.",
                 fmt(o["tete"]), NIV[o["niveau"]], o["facade"], "1"))
cols = [("REP.", 15 * K, "c"), ("GENRE", 82 * K, "g"), ("LARG.", 25 * K, "c"), ("HAUT.", 22 * K, "c"),
        ("ALLÈGE", 22 * K, "c"), ("TÊTE", 22 * K, "c"), ("NIV.", 19 * K, "c"), ("FAÇADE / LOCAL", 50 * K, "g"), ("QTÉ", 12 * K, "c")]
x_g = MARGE + 18 * K
y_bas = tableau("TABLEAU DES OUVERTURES", x_g, H - MARGE - 24 * K, cols, rows, note=[
    "DIMENSIONS NOMINALES DES OUVERTURES BRUTES À CONFIRMER SELON LE FABRICANT RETENU.",
    "ALLÈGE ET TÊTE : DEPUIS LE DESSUS DU PLANCHER DU NIVEAU (DALLE AU SOUS-SOL).",
    "FENÊTRES DES CHAMBRES : OUVERTURE LIBRE D'ÉVACUATION DE 0,35 M² MIN. (CCQ 9.9.10) À VÉRIFIER.",
    "PORTES EXTÉRIEURES ET FENÊTRES : GAMME ÉCONOMIQUE (PVC, DOUBLE VITRAGE BAS-ÉMISSIF), CADRES NOIRS."])

# ---------------------------------------------------------------- récapitulatif par façade (contrôle de concordance)
cpt = Counter((o["facade"], o["genre"].split(" ")[0]) for o in OUV if o["facade"] in ("SUD", "NORD", "OUEST", "EST"))
rec = []
for fac in ("OUEST", "EST", "SUD", "NORD"):
    rec.append((fac, cpt.get((fac, "FENÊTRE"), 0), cpt.get((fac, "PORTE"), 0) + cpt.get((fac, "PORTE-PATIO"), 0),
                sum(1 for o in OUV if o["facade"] == fac and o["niveau"] == "SOUS-SOL")))
tableau("OUVERTURES PAR FAÇADE", x_g, y_bas - 19 * K,
        [("FAÇADE", 30 * K, "g"), ("FENÊTRES (TOUTES)", 42 * K, "c"), ("PORTES EXT.", 32 * K, "c"), ("DONT SOUS-SOL", 34 * K, "c")],
        rec, note=["COMPTES RECOUPÉS AVEC LES ÉLÉVATIONS (A-201, A-202) ET LE MODÈLE 3D."])

# ---------------------------------------------------------------- tableau des pièces
x_d = MARGE + 395 * K
rows = []
tots = {}
for niv, lab in (("RDC", "RDC"), ("E2", "ÉTAGE")):
    tots[niv] = 0.0
    for p in pieces(niv):
        nom = " / ".join(n for n, *_ in p["noms"])
        rows.append((lab, nom, f"{fmt(p['dims'][0])} X {fmt(p['dims'][1])}" if nom != "CORRIDOR" else "EN PLUSIEURS BRANCHES", f"{p['aire']:.1f}", p["fini"],
                     fmt(round(p["plafond"])) if p["plafond"] else "EN PENTE"))
        tots[niv] += p["aire"]
    rows.append((lab, "TOTAL (AIRE NETTE INTÉRIEURE)", "", f"{tots[niv]:.1f}", "", ""))
y2 = tableau("TABLEAU DES PIÈCES", x_d, H - MARGE - 24 * K,
             [("NIV.", 15 * K, "c"), ("LOCAL", 72 * K, "g"), ("DIMENSIONS INT.", 44 * K, "c"), ("AIRE PI²", 17 * K, "c"), ("FINI DE PLANCHER", 37 * K, "g"),
              ("PLAFOND", 18 * K, "c")], rows,
             note=["AIRES CALCULÉES SUR LA GÉOMÉTRIE DU MODÈLE (ESPACE LIBRE ENTRE LES MURS, PORTES FERMÉES). DIMENSIONS HORS TOUT DE LA PIÈCE.",
                   f"AIRES BRUTES AUX FACES EXTÉRIEURES : RDC {SUP_RDC:.0f} PI², ÉTAGE {SUP_ETAGE:.0f} PI². FINIS : HYPOTHÈSES DE GAMME ÉCONOMIQUE,",
                   "À CONFIRMER PAR LE PROPRIÉTAIRE. SOUS-SOL NON FINI : DALLE DE BÉTON. ÉTAGE : PLAFONDS EN PENTE DEPUIS LES MURS NAINS DE 5'-0\"."])

# ---------------------------------------------------------------- types de murs
y3 = tableau("TYPES DE MURS", x_d, y2 - 17 * K, [("TYPE", 16 * K, "c"), ("COMPOSITION / RENVOI", 204 * K, "g")],
             [(t, d) for t, d in TYPES_MURS])

# ---------------------------------------------------------------- index des feuilles
y4 = tableau("INDEX DES FEUILLES", x_d, y3 - 21 * K, [("NO", 12 * K, "c"), ("FEUILLE", 22 * K, "c"), ("TITRE", 90 * K, "g")],
             [(n, c, d) for (n, c, d) in INDEX_FEUILLES])

# ---------------------------------------------------------------- légende des symboles
yl = y4 - 18 * K
T("LÉGENDE DES SYMBOLES", x_d, yl, 5.6 * K, "A-TITRES", TA.LEFT)
SYMB = [(lambda x, y: f.repere(x, y, "F01"), "REPÈRE D'OUVERTURE : RENVOIE AU TABLEAU DES OUVERTURES"),
        (lambda x, y: f.hexagone(x, y, "M1"), "TYPE DE MUR : COMPOSITION SUR A-301"),
        (lambda x, y: f.marqueur_coupe(x, y, "1", "A-301", 180, vers=0), "REPÈRE DE COUPE : NUMÉRO / FEUILLE ; FLÈCHE = SENS DU REGARD"),
        (lambda x, y: f.detecteur(x, y - 3 * K), "DÉTECTEUR DE FUMÉE ET DE CO RELIÉS (CCQ 9.10.19 ET 9.32.3.9)"),
        (lambda x, y: echelle_graphique(f, x - 18 * K, y - 1 * K, pieds=(0, 2, 4)), "ÉCHELLE GRAPHIQUE (VUES AU 3/16\" = 1'-0\")")]
for i, (dessin, txt) in enumerate(SYMB):
    yy = yl - 19 * K - 19 * K * i
    dessin(x_d + 22 * K, yy)
    T(txt, x_d + 56 * K, yy, 3.8 * K, "A-TEXTE", TA.MIDDLE_LEFT)

n_, fo_ = folio("A-401")
cadre(f, ["TABLEAUX ET", "NOMENCLATURES"], n_, fo_, "SANS ÉCHELLE",
      blocs=[bloc_notes(["TABLEAUX GÉNÉRÉS DU MODÈLE", "PARAMÉTRIQUE : TOUTE MODIFICATION", "DU MODÈLE LES MET À JOUR.", "",
                         "CONCEPTION SCHÉMATIQUE : À FAIRE", "VALIDER PAR UN PROFESSIONNEL", "AVANT TOUT PERMIS OU CHANTIER."],
                        titre="NOTES :")])
print("A-401 audit:", sauver(doc, f"{OUT}/A-401_tableaux.dxf"), len(msp))
