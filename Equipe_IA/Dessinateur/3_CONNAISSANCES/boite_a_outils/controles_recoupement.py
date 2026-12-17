#!/usr/bin/env python3
"""Recoupement automatique d'un jeu complet (règle 5 du profil) : à lancer après batch.py, avant livrer.py.

Compare modèle, nomenclature, DXF 2D et GLB, puis signale les défauts de conception que l'œil laisse passer :
ouvertures, superficies, empreinte, numérotation, mentions, police, textes hors cadre, porte sans perron, fenêtre masquée.
Usage : python controles_recoupement.py [dossier_de_sortie]. Code de sortie : 0 sans écart, 1 sinon.
Ces contrôles ne valent pas validation au Code : ils repèrent des incohérences, un professionnel doit valider le jeu.
"""
import glob, inspect, json, os, sys
from collections import Counter
from pathlib import Path
import ezdxf
from ezdxf.fonts import fonts
from fontTools.ttLib import TTFont
import modele as m
import feuille as fe
from nomenclature import ouvertures, pieces

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
ecarts = []


def verif(cond, msg):
    print(("  OK    " if cond else "  ÉCART ") + msg)
    if not cond:
        ecarts.append(msg)


# ---------------------------------------------------------------- feuilles : tirées de l'index, une seule source
INDEX = fe.INDEX_FEUILLES
TOTAL = len(INDEX)
textes = {}
fichiers = {}
for ch in sorted(glob.glob(f"{OUT}/A-*.dxf")):
    code = os.path.basename(ch)[:5]
    fichiers[code] = ch
    textes[code] = Counter(e.dxf.text.strip() for e in ezdxf.readfile(ch).modelspace().query("TEXT"))


def feuille_de(mot):
    """Feuille dont le titre contient ce mot (ex. « FONDATIONS », « SUD »)."""
    for (_n, c, t) in INDEX:
        if mot in t.upper():
            return c
    return None


OUV = ouvertures()
reps = [o["rep"] for o in OUV]

print("1. Police")
face = fonts.find_font_face(fe.POLICE)
verif(face.filename == fe.POLICE, f"{fe.POLICE} : police utilisée {face.filename} (un repli fausse les largeurs de texte)")
ici = Path(fe.__file__).resolve().parent
ttf = next((p for p in (ici / "polices" / fe.POLICE, ici / fe.POLICE) if p.exists()), None)
if ttf:
    glyphes = TTFont(ttf).getBestCmap()
    absents = sorted({ch for t in textes.values() for s in t for ch in s if ord(ch) not in glyphes and not ch.isspace()})
    verif(not absents, f"caractères absents de la police (ils s'imprimeraient en carré vide) : {absents or 'aucun'}")

print("2. Ouvertures")
verif(len(reps) == len(set(reps)), f"{len(reps)} repères, tous uniques")
meta = json.load(open(f"{OUT}/meta3d.json", encoding="utf-8"))
nb_fen = sum(1 for o in OUV if o["genre"].startswith("FEN"))
nb_ext = sum(1 for o in OUV if o["genre"] in ("PORTE-PATIO COULISSANTE", "PORTE EXTÉRIEURE ISOLÉE"))
verif(meta["fen"] == nb_fen, f"fenêtres : tableau {nb_fen}, 3D {meta['fen']}")
verif(meta["portes"] == nb_ext, f"portes extérieures et patio : tableau {nb_ext}, 3D {meta['portes']}")
for niveau, mot in (("REZ-DE-CHAUSSÉE", "REZ-DE-CHAUSSÉE"), ("ÉTAGE", "ÉTAGE"), ("SOUS-SOL", "FONDATIONS")):
    attendus = [o["rep"] for o in OUV if o["niveau"] == niveau]
    c = feuille_de(mot)
    if attendus and c in textes:
        manque = [r for r in attendus if textes[c][r] < 1]
        verif(not manque, f"{c} : {len(attendus)} repères attendus, manquants : {manque or 'aucun'}")
for facade in ("OUEST", "EST", "SUD", "NORD"):
    attendus = [o["rep"] for o in OUV if o["facade"] == facade]
    c = feuille_de(facade)
    if attendus and c in textes:
        manque = [r for r in attendus if textes[c][r] < 1]
        verif(not manque, f"{c}, façade {facade.lower()} : {len(attendus)} repères attendus, manquants : {manque or 'aucun'}")
c = feuille_de("TABLEAUX")
if c in textes:
    manque = [r for r in reps if textes[c][r] < 1]
    verif(not manque, f"{c} : les {len(reps)} repères figurent au tableau, manquants : {manque or 'aucun'}")

print("3. Superficies")
listes = [pieces(n) for n in ("RDC", "E2")] if inspect.signature(pieces).parameters else [pieces()]
for pcs, brut, lab in zip(listes, (m.SUP_RDC, getattr(m, "SUP_ETAGE", None)), ("rez-de-chaussée", "étage")):
    verif(not [p for p in pcs if p["noms"][0][0].startswith("(")], f"{lab} : {len(pcs)} locaux, tous nommés")
    net = sum(p["aire"] for p in pcs)
    verif(0.75 < net / brut < 0.97, f"{lab} : aire nette {net:.0f} sur {brut:.0f} pi² bruts ({net / brut:.0%})")
if hasattr(m, "enveloppe"):
    verif(abs(m.SUP_RDC - m.enveloppe("RDC").area / 144) < 0.01, "aire brute du RDC : formule et géométrie concordent")

print("4. Empreinte, numérotation, mentions, cadre")
emp = fe.empreinte()
for ch in list(fichiers.values()) + glob.glob(f"{OUT}/*_3d.dxf"):
    v = dict(ezdxf.readfile(ch).header.custom_vars.properties).get("EMPREINTE_MODELE")
    if v != emp:
        verif(False, f"empreinte de {os.path.basename(ch)} : {v} au lieu de {emp} (fichier d'une version antérieure du modèle)")
verif(True, f"empreinte du modèle contrôlée : {emp}")
verif(set(fichiers) == {c for (_n, c, _t) in INDEX}, f"{len(fichiers)} feuilles DXF pour {TOTAL} à l'index")
for (n, c, _t) in INDEX:
    if c not in textes:
        continue
    t = textes[c]
    verif(t[f"{c} · {n} DE {TOTAL}"] >= 1, f"{c} : mention {n} DE {TOTAL}")
    verif(t[fe.SCEAU[0]] >= 1 and t[fe.MENTION[-1]] >= 1, f"{c} : mentions du sceau et des données fictives")
    hors = []
    for e in ezdxf.readfile(fichiers[c]).modelspace().query("TEXT"):
        x, y = e.dxf.insert.x, e.dxf.insert.y
        if not (fe.MARGE <= x <= fe.W - fe.MARGE and fe.MARGE <= y <= fe.H - fe.MARGE):
            hors.append(e.dxf.text[:24])
    verif(not hors, f"{c} : textes hors du cadre : {hors[:4] or 'aucun'}")

print("5. Conception (à valider par un professionnel)")
z_sol = getattr(m, "z_sol", lambda y: 0.0)
paliers = [getattr(m, k) for k in ("PERRON", "TERRASSE", "PERRON_E") if hasattr(m, k)]


def sur_palier(x, y):
    return any(p["x0"] - 1 <= x <= p["x1"] + 1 and p["y0"] - 1 <= y <= p["y1"] + 1 for p in paliers)


for spec in m.MURS_EXT:
    ix, iy = spec.get("ins", (0, 0))
    if not ix and not iy:
        continue
    axe, (a0, a1) = spec["axe"], spec["a"]
    ext = a0 if (ix == 1 or iy == 1) else a1
    sens = -1 if (ix == 1 or iy == 1) else 1
    for (o0, o1, sill, _h, kind, tag) in spec["ouv"]:
        if kind not in ("porte", "patio"):
            continue
        um = (o0 + o1) / 2
        x, y = (um, ext + sens * 6) if axe == "x" else (ext + sens * 6, um)
        chute = spec.get("zref", m.Z_PLANCHER) + sill - z_sol(y)
        verif(chute <= 8 or sur_palier(x, y), f"porte {tag or kind} du mur {spec['id']} : {chute:.0f}\" au-dessus du sol, palier ou perron : {'oui' if sur_palier(x, y) else 'NON'}")
for fs in m.FENETRES_SS:
    mur, u0, u1 = fs[:3]
    z0 = fs[3] if len(fs) > 3 else getattr(m, "Z_FEN_SS", (8.0, 26.0))[0]
    um = (u0 + u1) / 2
    x_e = getattr(m, "X_A1", getattr(m, "X_ANN1", None))
    y_n = getattr(m, "Y_P1", getattr(m, "PROF", None))
    x, y = {"S": (um, -6), "N": (um, y_n + 6), "O": (-6, um), "E": (x_e + 6, um)}[mur]
    verif(not sur_palier(x, y), f"fenêtre de sous-sol {mur} {u0:.0f}-{u1:.0f} : non masquée par une terrasse ou un perron")
    verif(z0 >= z_sol(y) + 2, f"fenêtre de sous-sol {mur} {u0:.0f}-{u1:.0f} : allège {z0:.0f}\", sol {z_sol(y):.0f}\"")
if hasattr(m, "ESC"):
    e = m.ESC
    hautes, giron, larg, pal = [e["h_haut"], e["h_bas"]], m.GIRON, m.LARG_VOLEE, e["y_n"] - e["y_pal"]
elif hasattr(m, "ESC_SS"):
    e = m.ESC_SS
    hautes, giron, larg = [(m.Z_PLANCHER - m.Z_DALLE) / e["n_cm"]], e["giron"], e["largeur"]
    pal = e["palier"]["y1"] - e["palier"]["y0"]
else:
    hautes = None
if hautes:
    verif(max(hautes) <= 7.87, f"contremarches {max(hautes):.2f}\" : 200 mm (7,87\") max.")
    verif(giron >= 8.25, f"giron {giron}\" : 210 mm (8,25\") min.")
    verif(larg >= 33.86, f"largeur de volée {larg}\" : 860 mm (33,9\") min.")
    verif(pal >= larg, f"palier {pal}\" : au moins la largeur de l'escalier ({larg}\")")

print(f"\nBILAN : {len(ecarts)} écart(s)")
for e_ in ecarts:
    print(" -", e_)
sys.exit(1 if ecarts else 0)
