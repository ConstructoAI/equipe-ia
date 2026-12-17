# -*- coding: utf-8 -*-
r"""Le métré posé sur le plan ORIGINAL, en calques PDF : l'outil commun du rendu des métrés de l'entreprise.

Pourquoi : celui qui vérifie un métré le regarde sur le plan lui-même, une couleur par calque, chaque calque allumé ou
caché dans son lecteur de PDF (PDF-XChange, Acrobat…), avec la légende de ses calques à côté du plan.

Ce qu'il fait :
- le rendu est le plan lui-même : toutes ses pages, dans leur ordre (la page N du rendu est la page N du plan),
  vectorielles, avec leur cartouche ; une page sans mesure reste telle quelle ;
- chaque calque du métré qui a des mesures devient un calque PDF (un OCG) nommé par son nom, le même sur toutes ses
  pages, allumé à l'ouverture, groupé par famille dans le volet « Calques » (/OCProperties/D/Order) ; /PageMode /UseOC ;
- une couleur par calque, distincte dans sa famille et d'un calque à l'autre sur un même tracé ; le gypse (3.25) aux
  couleurs du savoir (§ 3), par sorte, lue dans l'étiquette de chaque mesure (chaque calque de gypse reste son propre OCG) ;
- sur chaque mesure, une étiquette « code · valeur unité », dans son calque, sans chevauchement ;
- à droite de chaque page mesurée, telle qu'elle s'AFFICHE, une bande de légende ajoutée (set_mediabox), hors du
  plan : l'en-tête, les calques de la page par famille avec leurs totaux par étiquette (déductions retranchées), le
  pied ; en 1, 2 ou 3 colonnes (4 ou 5 pour une feuille basse et chargée) ; l'outil s'arrête si elle ne
  tient pas dans la hauteur de la feuille ;
- les pages droites (0°) et tournées de 270° : les tracés en coordonnées de l'échange (la page NON
  tournée) ; la légende, les étiquettes et les marqueurs droits à l'affichage ; une autre rotation arrête l'outil ; les
  corrections ne se posent pas encore sur une page tournée ;
- un calque hors des familles de l'outil va au groupe de l'échange, et la ligne « LES CALQUES HORS DES FAMILLES » le
  nomme ; l'outil s'arrête si un calque du plan porte le nom d'un calque du métré ;
- un signet par page ; en option, des corrections numérotées, en rouge, dans leur propre calque ; une correction à
  plusieurs cercles sur une page : son texte une fois à la bande (le premier), ses cercles tous ;
- ses contrôles, imprimés (et écrits dans le dossier --controle) : 1) les sha256 du plan et de l'échange, avant et
  après ; 2) chaque mesure tracée une fois ; 2b) les étiquettes relues dans le PDF, dans leur calque ; 2c) les styles ;
  3) tous les calques cachés, chaque page identique au plan, pixel pour pixel ; 4) les totaux des bandes contre
  l'échange ; 4b) les tracés à leur place, relus dans le PDF ; 5) aucun prix (signes_prix.py) ; 6) les images.
  Le code de sortie : 0 si tous sont bons, 1 sinon.
Il lit seulement l'échange et le plan, et n'écrit que la sortie et le dossier --controle. Des quantités, aucun prix.

Usage :
  python -I -B -X utf8 rendu_calques.py --echange <échange.json> --plan <plan.pdf> --sortie <rendu.pdf>
         --titre "<projet — version>" [--feuilles <json {page: nom}>] [--corrections <json>]
         [--nom-corrections <nom>] [--mitoyen <json>] [--controle <dossier>]
  --corrections : [{"n", "titre", "texte", "page", "x", "y"}], les points en points PDF de la page NON tournée (origine
                  en haut à gauche), comme ceux de l'échange
  --mitoyen : [{"page", "calque", "x_min", ["x_max"], "sens": "vertical" | "horizontal", "source"}] : les segments des
              murs de gypse du garage qui sont le mitoyen, côté garage, tracés en orange
"""
import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import time
from collections import Counter, defaultdict

import fitz

AR, ARB = "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/arialbd.ttf"
F_AR, F_ARB = fitz.Font(fontfile=AR), fitz.Font(fontfile=ARB)
# Les deux polices de l'outil, sous des noms qui ne se confondent avec aucune police du plan (« EIar », « EIarb ») ;
# chaque texte passe par ecrire(), qui note ses caractères, pour récrire la ToUnicode (le savoir, § 6 : sans elle, le
# texte ajouté ne se relit pas dans le PDF).
POLICE = {False: ("EIar", AR, F_AR), True: ("EIarb", ARB, F_ARB)}
CARS = {"EIar": set(), "EIarb": set()}
SIGNES_PRIX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "signes_prix.py")   # à côté
UNITE = {"area": "pi²", "polyline": "pi", "count": "un"}
G, D = "« ", " »"
BANDES = {1: 780.0, 2: 1300.0, 3: 1800.0, 4: 2300.0, 5: 2800.0}   # la bande de la légende selon ses colonnes
# 4 et 5 colonnes : seulement quand 3 colonnes à x0,6 débordent (une feuille basse et chargée, 792 pt)
GOUTTIERE = 36.0
ESSAIS_LEGENDE = [(1, 1.0), (2, 1.0), (3, 1.0), (3, 0.9), (3, 0.8), (3, 0.7), (3, 0.6), (4, 0.7), (4, 0.6), (5, 0.6)]
# à 0,8, la plus petite police vaut 12 pt ; 0,7 et 0,6 (10,5 et 9 pt) servent aux feuilles moins hautes (1 296 pt)
FS_ETIQ = 9.5                                       # l'étiquette d'une mesure, sur le plan (celle de l'essai)
GRIS_DED = (60, 60, 60)                             # les déductions : tirets gris foncé
ROUGE = (205, 0, 0)                                 # les corrections
NOIR = (0, 0, 0)

# Les familles du volet et de la légende (FAMILLES), plus le gypse (3.25), plus les
# Mesures ; (les codes, le libellé, la couleur de départ). Un calque qu'aucune ne prend va sous le groupe de l'échange.
FAMILLES = [
    (("3.01", "3.02"), "pierre, pieux, drain, fondation (3.01, 3.02)", "brun"),
    (("3.03", "3.04"), "murs porteurs et murs nains (3.03, 3.04)", "rouille"),
    (("3.05",), "planchers et rangées de liens (3.05)", "turquoise"),
    (("3.06",), "murs extérieurs, linteaux, portes et fenêtres par mur (3.06)", "bleu"),
    (("3.08",), "murs de pignon (3.08)", "magenta"),
    (("3.09", "3.10", "3.12"), "toits : versants, égouts, rives, toit plat (3.09, 3.10, 3.12)", "ardoise"),
    (("3.11",), "coffre de la cheminée (3.11)", "ocre"),
    (("3.13",), "bardeaux : versants, noues, faîtes, solins, ventilateurs (3.13)", "violet"),
    (("3.14", "3.32"), "plafonds et isolation, uréthane, cellulose (3.14, 3.32)", "marine"),
    (("3.15", "3.16", "3.17"), "perron, terrasse, spa, plateforme, remplissages (3.15, 3.16, 3.17)", "prune"),
    (("3.18",), "balcon : lames de terrasse (3.18)", "rouille"),
    (("3.19", "3.20"), "cloisons (3.19, 3.20)", "marine"),
    (("3.21", "3.22", "3.24"), "paliers, ouvertures en points, salle mécanique (3.21, 3.22, 3.24)", "turquoise"),
    (("3.25",), "gypse, par sorte (3.25)", None),
    (("3.27.01",), "revêtement : surfaces, coins, J, départ (3.27.01)", "cyan"),
    (("3.27.02",), "revêtement : surfaces, coins, J (3.27.02)", "violet"),
    (("3.28",), "soffite, fascia, départ (3.28)", "olive"),
    (("3.31",), "pruche : colonnes, poutres et fermes décoratives (3.31)", "brun"),
    (("Mesures",), "Mesures, sans compter au bordereau", "ardoise"),
]

# La palette : (le nom, le trait, l'aplat). Des traits foncés, lisibles sur le plan (aucun jaune pâle en trait fin) ;
# le rouge est gardé aux corrections, le gris moyen au drain et le gris foncé aux déductions.
# L'orange n'y est plus : il reste au seul mitoyen, dans la légende du gypse (un calque orange hors du gypse se
# confondait avec le mitoyen).
COULEURS = [
    ("bleu", (0, 80, 215), (95, 155, 255)), ("vert", (0, 120, 50), (110, 200, 130)),
    ("violet", (125, 35, 180), (190, 140, 230)),
    ("turquoise", (0, 130, 130), (95, 215, 205)), ("magenta", (200, 0, 120), (245, 130, 200)),
    ("brun", (120, 75, 25), (200, 160, 110)), ("marine", (25, 35, 130), (120, 135, 215)),
    ("olive", (105, 115, 0), (190, 200, 90)), ("bordeaux", (140, 0, 45), (225, 120, 150)),
    ("cyan", (0, 145, 210), (120, 205, 245)), ("ocre", (175, 125, 0), (240, 200, 90)),
    ("rouille", (175, 60, 15), (235, 145, 100)), ("ardoise", (70, 85, 105), (160, 175, 195)),
    ("prune", (110, 40, 110), (195, 140, 195)), ("lime", (70, 140, 0), (160, 215, 100)),
]
NOM_COULEUR = {rgb: n for n, rgb, _a in COULEURS}

# Les couleurs approuvées, gardées telles quelles, et le drain (§ 2 du savoir : gris, tirets épais).
NOTE_LARGE = "un trait large ; un trait fin d'un autre calque peut le suivre, sur le même mur"
FIXES = {
    "3.14.01": dict(nom_couleur="jaune", trait=(190, 140, 0), aplat=(255, 215, 0), aire="pente", ligne="large",
                    note="hachuré dans le sens de la pente"),
    "3.14.02": dict(nom_couleur="bleu", trait=(0, 80, 215), aplat=(95, 155, 255), aire="plein", ligne="trait"),
    "3.14.03": dict(nom_couleur="turquoise", trait=(0, 130, 130), aplat=(95, 215, 205), aire="plein", ligne="trait"),
    "3.14.05": dict(nom_couleur="violet", trait=(125, 35, 180), aplat=None, aire="contour", ligne="large",
                    note=NOTE_LARGE),
    "3.14.06": dict(nom_couleur="magenta", trait=(200, 0, 120), aplat=None, aire="contour", ligne="large",
                    note=NOTE_LARGE),
    "3.32.01": dict(nom_couleur="vert", trait=(0, 120, 50), aplat=None, aire="croisillons", ligne="trait",
                    note="en croisillons, par-dessus l'aplat du plafond ; l'uréthane de la solive de rive, en trait fin"),
}
DRAIN = dict(nom_couleur="gris moyen", trait=(128, 128, 128), aplat=None, aire="contour", ligne="tirets_epais",
             note="gris moyen, à tirets épais")

# Le gypse, la légende PAR SORTE (SAVOIR_ESTIMATEUR, § 3, « Les couleurs ») : chaque
# sorte a ses nuances, pour que deux calques de gypse d'une même feuille ne se confondent pas.
SORTES = {
    "murs": dict(nom="murs extérieurs, une face", desc="bleu, trait simple", ligne="trait",
                 trait=[(0, 90, 230), (0, 45, 150), (40, 150, 255), (85, 60, 215)]),
    "cloisons": dict(nom="cloisons, deux faces", desc="brun, trait double", ligne="double",
                     trait=[(150, 95, 40), (100, 55, 15), (190, 130, 70), (125, 85, 60)]),
    "wr_murs": dict(nom="WR (hydrofuge), murs", desc="vert", ligne="trait",
                    trait=[(0, 150, 60), (0, 100, 40), (60, 185, 90), (30, 125, 95)]),
    "wr_plafond": dict(nom="WR (hydrofuge), plafond", desc="vert pâle, hachuré s'il est en pente", aire="plein",
                       trait=[(0, 130, 55), (0, 95, 40), (50, 165, 80), (30, 115, 90)],
                       aplat=[(150, 220, 150), (120, 200, 125), (185, 235, 175), (140, 205, 175)]),
    "plafond": dict(nom="plafonds plats", desc="aplat bleu pâle, sans contour", aire="plein",
                    trait=[(40, 110, 200), (20, 70, 160), (70, 140, 220), (60, 90, 180)],
                    aplat=[(150, 195, 255), (110, 160, 240), (185, 215, 255), (135, 175, 225)]),
    "cathedrale": dict(nom="plafonds cathédrale et rampants", desc="aplat jaune vif, hachuré dans le sens de la pente",
                       aire="pente", trait=[(205, 150, 0), (170, 115, 0), (230, 175, 0), (190, 130, 30)],
                       aplat=[(255, 215, 0), (255, 195, 30), (255, 230, 80), (250, 205, 60)]),
    "garage_murs": dict(nom="garage, murs", desc="violet", ligne="trait",
                        trait=[(128, 0, 160), (90, 0, 120), (165, 60, 200), (110, 40, 140)]),
    "garage_plafond": dict(nom="garage, plafond", desc="violet pâle", aire="plein",
                           trait=[(128, 0, 160), (90, 0, 120), (165, 60, 200), (110, 40, 140)],
                           aplat=[(205, 175, 235), (185, 150, 225), (222, 200, 242), (195, 165, 215)]),
    "mitoyen": dict(nom="mur mitoyen, côté garage", desc="orange", ligne="trait", trait=[(255, 140, 0)] * 4),
    "type_x_murs": dict(nom="type X (coupe-feu), murs", desc="rouge, en tirets", ligne="tirets",
                        trait=[(205, 0, 0), (150, 0, 0), (230, 60, 60), (180, 30, 30)]),
    "type_x_plafond": dict(nom="type X (coupe-feu), plafond", desc="rouge, hachuré", aire="hachures",
                           trait=[(205, 0, 0), (150, 0, 0), (230, 60, 60), (180, 30, 30)],
                           aplat=[(255, 180, 180)] * 4),
}
ORDRE_SORTES = ["murs", "cloisons", "wr_murs", "wr_plafond", "plafond", "cathedrale", "garage_murs", "garage_plafond",
                "mitoyen", "type_x_murs", "type_x_plafond"]
POINTS = ["cercle", "carre", "losange", "triangle"]
DESSUS = ["hachures", "hachures_inv", "croisillons"]
MOT = {"plein": "aplat", "pente": "hachuré dans le sens de la pente", "hachures": "hachures",
       "hachures_inv": "hachures inversées", "croisillons": "croisillons", "contour": "contour",
       "trait": "trait", "large": "trait large", "double": "trait double", "tirets": "tirets",
       "tirets_epais": "tirets épais", "cercle": "un cercle par point", "carre": "un carré par point",
       "losange": "un losange par point", "triangle": "un triangle par point"}
SEUIL = 120.0                                        # deux couleurs « distinctes » : leur écart, au moins


def arret(msg):
    raise SystemExit("ARRÊT : " + msg)


def c01(rgb):
    return tuple(v / 255 for v in rgb) if rgb else None


def ecrire(sh, pt, txt, gras, fs, couleur, oc=0):
    """Tout le texte de l'outil passe ici : sa police (EIar ou EIarb) et ses caractères, notés pour la ToUnicode."""
    nom, fichier, _f = POLICE[bool(gras)]
    CARS[nom].update(txt)
    sh.insert_text(pt, txt, fontname=nom, fontfile=fichier, fontsize=fs, color=couleur, oc=oc)


def cmap_unicode(F, caracteres):
    """La ToUnicode d'une police de l'outil : chaque glyphe employé vers SON caractère, l'espace ordinaire d'abord
    (Arial : le glyphe 3 sert à U+0020 et à U+00A0, le 257 à « · » et à « ꞏ » ; MuPDF prend le code le plus haut)."""
    gid = {}
    for ch in sorted(caracteres, key=lambda c: (c != " ", c)):
        g = F.has_glyph(ord(ch))
        if g and g not in gid:
            gid[g] = ch
    items = sorted(gid.items())
    corps = "".join("%d beginbfchar\n" % len(items[i:i + 100]) + "".join(
        "<%04X> <%s>\n" % (g, c.encode("utf-16-be").hex().upper()) for g, c in items[i:i + 100]) + "endbfchar\n"
        for i in range(0, len(items), 100))
    return ("/CIDInit /ProcSet findresource begin\n12 dict begin\nbegincmap\n/CIDSystemInfo <</Registry(Adobe)"
            "/Ordering(UCS)/Supplement 0>> def\n/CMapName /Adobe-Identity-UCS def\n/CMapType 2 def\n"
            "1 begincodespacerange\n<0000> <FFFF>\nendcodespacerange\n" + corps
            + "endcmap\nCMapName currentdict /CMap defineresource pop\nend\nend\n")


def reecrire_tounicode(doc):
    """Après subset_fonts(), avant save() : la ToUnicode des polices de l'outil, récrite. Rend le nombre de flux
    récrits (une police partagée entre les pages ne se récrit qu'une fois)."""
    cmaps = {nom: cmap_unicode(F, CARS[nom]).encode("ascii") for nom, _fi, F in POLICE.values() if CARS[nom]}
    faits = set()
    for page in doc:
        for f in page.get_fonts(full=True):
            if f[4] in cmaps and f[0] not in faits:
                tu = doc.xref_get_key(f[0], "ToUnicode")
                if tu[0] == "xref":
                    doc.update_stream(int(tu[1].split()[0]), cmaps[f[4]])
                    faits.add(f[0])
    return len(faits)


def normal(s):
    """Le texte relu, par prudence : les insécables et « ꞏ » ramenés à l'espace et à « · »."""
    return s.replace("\xa0", " ").replace("ꞏ", "·")


def ecart(a, b):
    """L'écart entre deux couleurs (la formule « redmean », proche de l'œil)."""
    r = (a[0] + b[0]) / 2
    dr, dg, db = a[0] - b[0], a[1] - b[1], a[2] - b[2]
    return math.sqrt((2 + r / 256) * dr * dr + 4 * dg * dg + (2 + (255 - r) / 256) * db * db)


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def grouper(ent):
    g = []
    while len(ent) > 3:
        g.insert(0, ent[-3:])
        ent = ent[:-3]
    g.insert(0, ent)
    return " ".join(g)


def fr(v, d=2):
    """Les totaux (comme l'essai) : deux décimales au plus, la virgule, les milliers espacés."""
    s = ("%." + str(d) + "f") % v
    ent, _, dec = s.partition(".")
    neg, ent = ent.startswith("-"), ent.lstrip("-")
    dec = dec.rstrip("0")
    s = ("-" if neg else "") + grouper(ent) + ("," + dec if dec else "")
    return "0" if s == "-0" else s


def fr1(v):
    """L'étiquette d'une mesure : une décimale, la virgule."""
    s = "%.1f" % v
    ent, _, dec = s.partition(".")
    neg, ent = ent.startswith("-"), ent.lstrip("-")
    return ("-" if neg else "") + grouper(ent) + "," + dec


def lire_nombre(s):
    return float(s.replace("\u202f", "").replace("\xa0", "").replace(" ", "").replace(",", "."))


def ded(m):
    return bool((m.get("metadata") or {}).get("isDeduction"))


def code_de(nom):
    return nom.split()[0] if nom.split() else nom


def cle_code(s):
    mo = re.match(r"\s*(\d+(?:\.\d+)*)", s or "")
    return tuple(int(x) for x in mo.group(1).split(".")) if mo else (999,)


def points(m):
    return [(float(p["x"]), float(p["y"])) for p in m["points"]]


# ---------------------------------------------------------------------------------------------------- la géométrie
def signature(m, pas=0.5):
    """Un tracé, indépendamment de son point de départ et de son sens : pour trouver deux calques sur le même tracé."""
    pts = [(round(x / pas), round(y / pas)) for x, y in points(m)]
    if m["type"] == "area":
        if len(pts) > 1 and pts[0] == pts[-1]:
            pts = pts[:-1]
        cands = []
        for q in (pts, list(reversed(pts))):
            i = q.index(min(q))
            cands.append(tuple(q[i:] + q[:i]))
        pts = min(cands)
    elif m["type"] == "polyline":
        pts = min(tuple(pts), tuple(reversed(pts)))
    else:
        pts = tuple(sorted(pts))
    return m["page"], m["type"], pts


def balayage(anneaux, angle, pas, phase=0.5):
    """Les segments des droites parallèles (à l'angle donné, en degrés ; 0 = horizontales) à l'intérieur des anneaux,
    pair-impair : les trous des déductions restent vides."""
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    rot = [[(x * ca + y * sa, -x * sa + y * ca) for x, y in r] for r in anneaux if len(r) >= 3]
    if not rot:
        return []
    ys = [p[1] for r in rot for p in r]
    lo, hi = min(ys), max(ys)
    segs, k = [], lo + pas * phase
    while k < hi:
        xs = []
        for r in rot:
            n = len(r)
            for i in range(n):
                p, q = r[i], r[(i + 1) % n]
                if (p[1] <= k < q[1]) or (q[1] <= k < p[1]):
                    t = (k - p[1]) / (q[1] - p[1])
                    xs.append(p[0] + t * (q[0] - p[0]))
        xs.sort()
        for u, v in zip(xs[0::2], xs[1::2]):
            segs.append(((u * ca - k * sa, u * sa + k * ca), (v * ca - k * sa, v * sa + k * ca)))
        k += pas
    return segs


def dedans(pt, anneaux):
    x, y = pt
    c = False
    for r in anneaux:
        n = len(r)
        for i in range(n):
            (x1, y1), (x2, y2) = r[i], r[(i + 1) % n]
            if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
                c = not c
    return c


def point_interieur(anneaux):
    """Où poser l'étiquette d'une aire : son centre de gravité s'il est dedans, sinon le milieu du plus long segment
    intérieur de sa ligne médiane."""
    r = anneaux[0]
    a = cx = cy = 0.0
    n = len(r)
    for i in range(n):
        (x1, y1), (x2, y2) = r[i], r[(i + 1) % n]
        f = x1 * y2 - x2 * y1
        a += f
        cx += (x1 + x2) * f
        cy += (y1 + y2) * f
    if abs(a) > 1e-6:
        g = (cx / (3 * a), cy / (3 * a))
        if dedans(g, anneaux):
            return g
    ys = [p[1] for p in r]
    for frac in (0.5, 0.35, 0.65, 0.2, 0.8):
        y = min(ys) + frac * (max(ys) - min(ys))
        segs = balayage([[(px, py - y) for px, py in q] for q in anneaux], 0, 1e9, 0.0)
        segs = [((u[0], u[1] + y), (v[0], v[1] + y)) for u, v in segs]
        if segs:
            u, v = max(segs, key=lambda s: abs(s[1][0] - s[0][0]))
            return (u[0] + v[0]) / 2, y
    xs = [p[0] for p in r]
    return (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2


def decalee(pts, d):
    """La polyligne décalée de d (à gauche), à joints en onglet bornés : le trait double, sans couvrir le milieu."""
    q = [pts[0]]
    for p in pts[1:]:
        if abs(p[0] - q[-1][0]) > 1e-6 or abs(p[1] - q[-1][1]) > 1e-6:
            q.append(p)
    if len(q) < 2:
        return q
    ferme = len(q) > 2 and abs(q[0][0] - q[-1][0]) < 1e-6 and abs(q[0][1] - q[-1][1]) < 1e-6
    ns = []
    for a, b in zip(q, q[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        ns.append((-(b[1] - a[1]) / L, (b[0] - a[0]) / L))
    out = []
    for i in range(len(q)):
        if ferme and i in (0, len(q) - 1):
            n1, n2 = ns[-1], ns[0]
        else:
            n1, n2 = ns[max(i - 1, 0)], ns[min(i, len(ns) - 1)]
        bx, by = n1[0] + n2[0], n1[1] + n2[1]
        L = math.hypot(bx, by)
        if L < 1e-9:
            bx, by, k = n2[0], n2[1], d
        else:
            bx, by = bx / L, by / L
            k = d / max(bx * n2[0] + by * n2[1], 0.35)
        out.append((q[i][0] + bx * k, q[i][1] + by * k))
    return out


# ------------------------------------------------------------------- les pages tournées de 270°
# L'essai à blanc : sur une page /Rotate 270, le Shape trace en coordonnées
# NON tournées (celles de l'échange) ; insert_text(..., rotate=page.rotation) écrit droit à l'affichage ; get_text et
# get_texttrace rendent des bbox non tournées, get_textbox prend un rect non tourné ; get_pixmap(clip=) prend un rect
# AFFICHÉ. Les tracés restent donc tels quels ; la légende, les étiquettes et les marqueurs se placent en coordonnées
# AFFICHÉES et passent par la matrice « affichée → non tournée » (page.derotation_matrix). À 0°, rien ne change.
RNS = {}          # par page : (le rect NON tourné de la page du plan, la matrice affichée → non tournée)


def vers(p, M, rot):
    """Le point p passé par la matrice M ; à 0°, inchangé, au bit près."""
    if not rot:
        return (p[0], p[1])
    q = fitz.Point(p[0], p[1]) * M
    return (q.x, q.y)


class Vue:
    """Un Shape nourri en coordonnées AFFICHÉES : chaque point passe par M (affichée → non tournée), et le texte reçoit
    rotate=rot, droit à l'affichage. Une méthode absente lève une erreur : rien ne se trace sans passer par M."""

    def __init__(self, sh, M, rot):
        self.sh, self.M, self.rot = sh, M, rot

    def draw_line(self, a, b):
        return self.sh.draw_line(vers(a, self.M, self.rot), vers(b, self.M, self.rot))

    def draw_polyline(self, pts):
        return self.sh.draw_polyline([vers(p, self.M, self.rot) for p in pts])

    def draw_rect(self, r):
        return self.sh.draw_rect(fitz.Rect(r) * self.M if self.rot else r)

    def draw_circle(self, c, r):
        return self.sh.draw_circle(vers(c, self.M, self.rot), r)

    def insert_text(self, pt, txt, **kw):
        if self.rot:
            kw["rotate"] = self.rot
        return self.sh.insert_text(vers(pt, self.M, self.rot), txt, **kw)

    def finish(self, **kw):
        return self.sh.finish(**kw)

    def commit(self, *a, **kw):
        return self.sh.commit(*a, **kw)


def marqueur(sh, x, y, forme, r):
    if forme == "carre":
        sh.draw_rect(fitz.Rect(x - r * 0.82, y - r * 0.82, x + r * 0.82, y + r * 0.82))
    elif forme == "losange":
        sh.draw_polyline([(x, y - r), (x + r, y), (x, y + r), (x - r, y), (x, y - r)])
    elif forme == "triangle":
        sh.draw_polyline([(x, y - r), (x + r * 0.95, y + r * 0.7), (x - r * 0.95, y + r * 0.7), (x, y - r)])
    else:
        sh.draw_circle((x, y), r)


# ---------------------------------------------------------------------------------------------------- le gypse
def en_pente(nom):
    n = nom.lower()
    return any(k in n for k in ("cathédrale", "cathedrale", "rampant"))


def sorte_gypse(nom, lab, typ):
    n, l = nom.lower(), lab.lower()
    # le type X : « type X », « coupe-feu », ou « fc » (une recette du gabarit, perimetre_fc_garage : « Mur Fire Cord
    # garage (5/8 Type X, separation coupe-feu maison/garage) », la note de sa recette)
    if re.search(r"type[ _-]?x\b|coupe[ -]?feu|fire ?co|(?:^|_)fc(?:_|$)", l + " " + n):
        return "type_x_plafond" if typ == "area" else "type_x_murs"
    if "sdb" in l:
        return "wr_plafond" if typ == "area" else "wr_murs"
    if "mitoyen" in n and typ != "area":
        return "mitoyen"          # un calque nommé « mur mitoyen » (un 3.25.07b, par exemple) : l'orange du mitoyen
    if "garage" in n:
        return "garage_plafond" if typ == "area" else "garage_murs"
    if typ == "area":
        return "cathedrale" if en_pente(nom) else "plafond"
    if l.startswith("longueur_div"):
        return "cloisons"
    return "murs"


def est_gypse(nom):
    return nom.startswith("3.25")


def est_drain(nom):
    return nom.startswith("3.01") and "drain" in nom.lower()


# ---------------------------------------------------------------------------------------------------- la légende
def couper(s, font, fs, largeur):
    lignes, cur = [], ""
    for mot in s.split(" "):
        t = (cur + " " + mot) if cur else mot
        if cur and font.text_length(t, fontsize=fs) > largeur:
            lignes.append(cur)
            cur = mot
        else:
            cur = t
    lignes.append(cur)
    return lignes


def pastille(sh, r, sp):
    """Une pastille de la légende : la couleur et le motif d'une sorte de tracé (aire, ligne ou point)."""
    tr, ap = c01(sp["trait"]), c01(sp.get("aplat"))
    if sp["kind"] == "area":
        motif = sp["aire"]
        if ap and motif in ("plein", "pente"):
            sh.draw_rect(r)
            sh.finish(color=None, fill=ap, fill_opacity=sp.get("opac", 0.30))
        lignes = []
        if motif == "pente":
            lignes = [((r.x0 + k * r.width / 8, r.y0), (r.x0 + k * r.width / 8, r.y1)) for k in range(1, 8)]
        elif motif in ("hachures", "hachures_inv", "croisillons"):
            ang = {"hachures": 45, "hachures_inv": 135}.get(motif)
            anneau = [(r.x0, r.y0), (r.x1, r.y0), (r.x1, r.y1), (r.x0, r.y1)]
            pas = max(r.height / 3.2, 3.0)
            if ang is None:
                lignes = balayage([anneau], 0, pas) + balayage([anneau], 90, pas)
            else:
                lignes = balayage([anneau], ang, pas)
        for a, b in lignes:
            sh.draw_line(a, b)
        if lignes:
            sh.finish(color=tr, width=1.1)
        sh.draw_rect(r)
        if sp.get("contour", True):
            sh.finish(color=tr, width=1.8)
        else:
            sh.finish(color=(0.62, 0.62, 0.62), width=0.5)
    elif sp["kind"] == "polyline":
        y = (r.y0 + r.y1) / 2
        motif = sp["ligne"]
        if motif == "double":
            for dy in (-3.0, 3.0):
                sh.draw_line((r.x0, y + dy), (r.x1, y + dy))
            sh.finish(color=tr, width=1.6)
        else:
            w = {"large": 6.0, "tirets_epais": 6.5}.get(motif, 3.0)
            sh.draw_line((r.x0, y), (r.x1, y))
            dashes = {"tirets": "[9 5] 0", "tirets_epais": "[14 8] 0"}.get(motif)
            sh.finish(color=tr, width=min(w, r.height * 0.8), dashes=dashes)
        if sp.get("mitoyen"):
            sh.draw_line((r.x0 + r.width * 0.55, y), (r.x1, y))
            sh.finish(color=c01(SORTES["mitoyen"]["trait"][0]), width=3.0)
    else:
        marqueur(sh, (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2, sp.get("point", "cercle"), min(r.height / 2 - 1.5, 9))
        sh.finish(color=tr, width=2.0)


class Legende:
    """Les éléments de la bande, mesurés puis posés : ("txt", texte, taille, gras, couleur, retrait), ("esp", h),
    ("regle",), ("calque", pastilles, nom, couleur, note), ("total", pastille, texte, clé de contrôle)."""

    def __init__(self, e):
        self.e = e

    def hauteur(self, el, larg):
        e, k = self.e, el[0]
        if k == "txt":
            _k, s, fs, gras, _c, ret = el
            return len(couper(s, F_ARB if gras else F_AR, fs * e, larg - ret * e)) * fs * e * 1.38
        if k == "esp":
            return el[1] * e
        if k == "regle":
            return 9 * e
        if k == "calque":
            _k, _p, nom, _c, note = el
            h = 12 * e + len(couper(nom, F_ARB, 19 * e, larg - 82 * e)) * 19 * e * 1.38
            if note:
                h += len(couper("(%s)" % note, F_AR, 15 * e, larg - 82 * e)) * 15 * e * 1.38
            return max(h, 12 * e + 19 * e * 1.38 + 10 * e)
        if k == "total":
            return len(couper(el[2], F_AR, 17 * e, larg - 116 * e)) * 17 * e * 1.38
        raise ValueError(k)

    def poser(self, sh, el, x, y, larg, controle):
        """Pose l'élément à (x, y), le haut ; rend le nouveau y."""
        e, k = self.e, el[0]
        if k == "esp":
            return y + el[1] * e
        if k == "regle":
            sh.draw_line((x, y + 4 * e), (x + larg, y + 4 * e))
            sh.finish(color=(0.6, 0.6, 0.6), width=0.8)
            return y + 9 * e
        if k == "txt":
            _k, s, fs, gras, coul, ret = el
            for ligne in couper(s, F_ARB if gras else F_AR, fs * e, larg - ret * e):
                y += fs * e * 1.38
                ecrire(sh, (x + ret * e, y), ligne, gras, fs * e, c01(coul))
            return y
        if k == "calque":
            _k, pas_, nom, coul, note = el
            y += 12 * e
            base = y + 19 * e * 1.38
            r = fitz.Rect(x, base - 22 * e, x + 64 * e, base + 8 * e)
            n = len(pas_)
            for i, sp in enumerate(pas_):
                w = (r.width - 3 * e * (n - 1)) / n
                pastille(sh, fitz.Rect(r.x0 + i * (w + 3 * e), r.y0, r.x0 + i * (w + 3 * e) + w, r.y1), sp)
            y0 = y
            for ligne in couper(nom, F_ARB, 19 * e, larg - 82 * e):
                y += 19 * e * 1.38
                ecrire(sh, (x + 82 * e, y), ligne, True, 19 * e, c01(coul))
            if note:
                for ligne in couper("(%s)" % note, F_AR, 15 * e, larg - 82 * e):
                    y += 15 * e * 1.38
                    ecrire(sh, (x + 82 * e, y), ligne, False, 15 * e, (0.35, 0.35, 0.35))
            return max(y, y0 + 19 * e * 1.38 + 10 * e)
        if k == "total":
            _k, sp, s, cle = el
            lignes = couper(s, F_AR, 17 * e, larg - 116 * e)
            base = y + 17 * e * 1.38
            if sp:
                pastille(sh, fitz.Rect(x + 82 * e, base - 12 * e, x + 108 * e, base + 1.5 * e), sp)
            for ligne in lignes:
                y += 17 * e * 1.38
                ecrire(sh, (x + 116 * e, y), ligne, False, 17 * e, (0, 0, 0))
            if cle is not None:
                # le rectangle du contrôle 4 : du haut de la 1re ligne (sa ligne de base - 0,75 fs) au bas de la
                # dernière (+ 0,15 fs), pour ne rien prendre des lignes voisines
                controle.append((cle, fitz.Rect(x + 116 * e - 1, base - 0.75 * 17 * e, x + larg + 2,
                                                y + 0.15 * 17 * e)))
            return y
        raise ValueError(k)


def composer(entete, blocs, W0, H0, ncol, e):
    """La bande en colonnes : l'en-tête sur toute sa largeur, puis les blocs, chacun entier dans une colonne."""
    bande = BANDES[ncol]
    lg = Legende(e)
    larg_tout = bande - 60
    cw = (bande - 60 - (ncol - 1) * GOUTTIERE) / ncol
    h_ent = sum(lg.hauteur(el, larg_tout) for el in entete)
    y0 = 30 + h_ent + 6 * e
    ymax = H0 - 26
    col, y, places, bas = 0, y0, [], y0
    for b in blocs:
        h = sum(lg.hauteur(el, cw) for el in b)
        if y + h > ymax:
            col, y = col + 1, y0
            if col >= ncol or y + h > ymax:
                return None
        places.append((b, W0 + 30 + col * (cw + GOUTTIERE), y, cw))
        y += h
        bas = max(bas, y)
    return dict(bande=bande, ncol=ncol, e=e, cw=cw, larg_tout=larg_tout, places=places, bas=bas, ymax=ymax)


# ---------------------------------------------------------------------------------------------------- les étiquettes
DEPLACEMENTS = sorted({(dx * 26.0, dy * 15.0) for dx in range(-12, 13) for dy in range(-30, 31)},
                      key=lambda o: (math.hypot(o[0], o[1]), abs(o[0]), o[1]))


class Etiquettes:
    """Les étiquettes posées sans se chevaucher (comme l'essai, mais au plus près de leur mesure), toutes dans la
    feuille ; une étiquette éloignée de sa mesure y est reliée par un trait fin."""

    def __init__(self, W0, H0):
        self.W0, self.H0, self.C = W0, H0, 64.0
        self.grille = defaultdict(list)
        self.toutes = []
        self.forcees = 0

    def _cases(self, r):
        for i in range(int(r.x0 // self.C), int(r.x1 // self.C) + 1):
            for j in range(int(r.y0 // self.C), int(r.y1 // self.C) + 1):
                yield i, j

    def libre(self, r):
        if r.x0 < 3 or r.y0 < 3 or r.x1 > self.W0 - 3 or r.y1 > self.H0 - 3:
            return False
        for k in self._cases(r):
            for q in self.grille[k]:
                if r.x0 < q.x1 + 1 and q.x0 < r.x1 + 1 and r.y0 < q.y1 + 1 and q.y0 < r.y1 + 1:
                    return False
        return True

    def prendre(self, r):
        for k in self._cases(r):
            self.grille[k].append(r)
        self.toutes.append(r)

    def bloquer(self, r):
        """Un obstacle (le marqueur d'un point) : aucune étiquette ne se pose dessus ; il ne compte pas aux
        chevauchements des étiquettes."""
        for k in self._cases(r):
            self.grille[k].append(r)

    def placer(self, x, y, w, h):
        for dx, dy in DEPLACEMENTS:
            r = fitz.Rect(x + dx - w / 2, y + dy - h / 2, x + dx + w / 2, y + dy + h / 2)
            if self.libre(r):
                self.prendre(r)
                return r
        self.forcees += 1
        x = min(max(x, w / 2 + 4), self.W0 - w / 2 - 4)
        y = min(max(y, h / 2 + 4), self.H0 - h / 2 - 4)
        r = fitz.Rect(x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        self.prendre(r)
        return r

    def chevauchements(self):
        n = 0
        rs = sorted(self.toutes, key=lambda r: r.x0)
        for i, a in enumerate(rs):
            for b in rs[i + 1:]:
                if b.x0 >= a.x1:
                    break
                if a.y0 < b.y1 and b.y0 < a.y1 and a.x0 < b.x1:
                    n += 1
        return n


def plus_proche(r, x, y):
    return min(max(x, r.x0), r.x1), min(max(y, r.y0), r.y1)


# ---------------------------------------------------------------------------------------------------- les styles
def styles_des_calques(fams, mes_par_calque, pages_de, voisins_trace, dessous, ordre):
    """La couleur et les motifs de chaque calque : les fixes (l'essai, le drain), le gypse par sorte (une nuance par
    calque), puis les autres, couleur par couleur, sans reprendre celle d'un voisin (sa famille, ou son tracé)."""
    st = {}
    # 1) les fixes et le drain
    for f in fams:
        for nom in f["calques"]:
            code = code_de(nom)
            if code in FIXES:
                st[nom] = dict(FIXES[code], fixe=True, gypse=False, point="cercle")
            elif est_drain(nom):
                st[nom] = dict(DRAIN, fixe=True, gypse=False, point="cercle")
    # 2) le gypse : la sorte de chaque mesure, et une nuance par calque, distincte sur une même feuille
    sortes_de = {}
    for f in fams:
        for nom in f["calques"]:
            if est_gypse(nom):
                sortes_de[nom] = {sorte_gypse(nom, m["label"], m["type"]) for m in mes_par_calque[nom] if not ded(m)}
    for f in fams:
        for nom in f["calques"]:
            if nom not in sortes_de:
                continue
            pris = {st[o]["nuance"] for o in st if st[o].get("gypse") and pages_de[o] & pages_de[nom]
                    and sortes_de[o] & sortes_de[nom]}
            nu = next(i for i in range(99) if i not in pris)
            prin = next((s for s in ORDRE_SORTES if s in sortes_de[nom]), "murs")
            st[nom] = dict(gypse=True, fixe=True, nuance=nu, sortes=sortes_de[nom], pente=en_pente(nom),
                           trait=SORTES[prin]["trait"][nu % 4], nom_couleur="la légende du gypse",
                           couleurs={SORTES[s]["trait"][nu % 4] for s in sortes_de[nom]},
                           aplat=None, aire="plein", ligne="trait")
    # 3) les autres : la couleur de départ de la famille, puis la palette, sans reprendre celle d'un voisin
    noms_pal = [n for n, _t, _a in COULEURS]
    for f in fams:
        idx_famille = 0
        n_dessus = 0
        for nom in f["calques"]:
            if nom in st:
                continue
            voisins = set(f["calques"]) | voisins_trace.get(nom, set())
            voisins.discard(nom)
            dures = [c for o in voisins if o in st for c in (st[o].get("couleurs") or {st[o]["trait"]})]
            molles = [st[o]["trait"] for o in st if o != nom and not st[o].get("gypse") and pages_de[o] & pages_de[nom]]
            dep = noms_pal.index(f["pref"]) if f["pref"] in noms_pal else 0
            cands = [COULEURS[(dep + i) % len(COULEURS)] for i in range(len(COULEURS))]
            choix = None
            for regle in (lambda t: all(ecart(t, d) >= SEUIL for d in dures) and t not in molles,
                          lambda t: all(ecart(t, d) >= SEUIL for d in dures)):
                choix = next((c for c in cands if regle(c[1])), None)
                if choix:
                    break
            if choix is None:
                choix = max(cands, key=lambda c: min([ecart(c[1], d) for d in dures] or [999]))
            types = {m["type"] for m in mes_par_calque[nom]}
            aire = "plein"
            if nom in dessous:
                aire = DESSUS[n_dessus % len(DESSUS)]
                n_dessus += 1
            ligne = "large" if f["codes"][0] == "3.14" and "polyline" in types else "trait"
            st[nom] = dict(nom_couleur=choix[0], trait=choix[1], aplat=choix[2], aire=aire, ligne=ligne,
                           point=POINTS[idx_famille % len(POINTS)], fixe=False, gypse=False)
            idx_famille += 1
    for nom, s in st.items():
        s.setdefault("point", "cercle")
        s["ordre"] = ordre[nom]
    return st


def note_de(nom, s, types, dessous_de, mitoyen):
    if s.get("gypse"):
        t = "par sorte, à la légende du gypse ; chaque total a sa pastille"
        return t + (" ; le mitoyen, côté garage, en orange" if mitoyen else "")
    if s.get("note"):
        return s["note"]
    parts = []
    if "area" in types:
        t = MOT[s["aire"]]
        if dessous_de:
            t += ", par-dessus " + ", ".join(sorted(dessous_de))
        parts.append(t)
    if "polyline" in types:
        parts.append(MOT[s["ligne"]])
    if "count" in types:
        parts.append(MOT[s["point"]])
    t = " ; ".join(parts)
    if nom.startswith("Mesures"):
        t += " ; montré, sans compter au bordereau"
    return t


def spec(s, kind, sorte=None, mitoyen=False):
    """La pastille d'une sorte de tracé d'un calque."""
    if sorte:
        S = SORTES[sorte]
        nu = s["nuance"] % 4
        aire = "pente" if sorte == "cathedrale" or (sorte == "wr_plafond" and s.get("pente")) else S.get("aire", "plein")
        return dict(kind=kind, trait=S["trait"][nu], aplat=(S.get("aplat") or [None] * 4)[nu], aire=aire,
                    ligne=S.get("ligne", "trait"), point="cercle", contour=False, opac=0.35,
                    mitoyen=mitoyen and sorte == "garage_murs")
    aire = s["aire"]
    return dict(kind=kind, trait=s["trait"], aplat=s.get("aplat") if aire in ("plein", "pente") else None, aire=aire,
                ligne=s["ligne"], point=s["point"], contour=True, opac=0.30 if aire == "plein" else 0.22)


# ---------------------------------------------------------------------------------------------------- le rendu
def main():
    t0 = time.perf_counter()
    ap = argparse.ArgumentParser(description="Le métré posé sur le plan original, en calques PDF. Aucun prix.")
    ap.add_argument("--echange", required=True)
    ap.add_argument("--plan", required=True)
    ap.add_argument("--sortie", required=True)
    ap.add_argument("--titre", required=True)
    ap.add_argument("--feuilles")
    ap.add_argument("--corrections")
    ap.add_argument("--nom-corrections", default="Corrections")
    ap.add_argument("--mitoyen")
    ap.add_argument("--controle")
    ap.add_argument("--autre-plan", action="store_true",
                    help="accepter un plan dont le sha256 n'est pas celui que l'échange nomme (à dire au LISEZMOI)")
    a = ap.parse_args()
    ech, plan, sortie = (os.path.abspath(x) for x in (a.echange, a.plan, a.sortie))
    if os.path.normcase(sortie) in (os.path.normcase(ech), os.path.normcase(plan)):
        arret("la sortie ne peut être ni le plan ni l'échange")
    journal = []

    def dire(*x):
        s = " ".join(str(v) for v in x)
        print(s, flush=True)
        journal.append(s)

    sha_plan0, sha_ech0 = sha(plan), sha(ech)
    e = json.loads(open(ech, encoding="utf-8").read())
    if e.get("format") != "metre_echange":
        arret("l'échange n'est pas un « metre_echange »")
    if e.get("version") != 1:
        dire("ATTENTION : l'échange est en version", e.get("version"), "(l'outil est écrit pour la v1)")
    info = e.get("document") or {}
    if info.get("sha256") and info["sha256"].lower() != sha_plan0:
        if not a.autre_plan:
            arret("le plan (%s…) n'est pas celui de l'échange (%s…) : les mesures n'y tomberaient pas à leur place"
                  % (sha_plan0[:16], info["sha256"][:16]))
        dire("ATTENTION : le plan n'est pas celui que l'échange nomme (--autre-plan)")
    nom_plan = info.get("nom") if info.get("sha256", "").lower() == sha_plan0 and info.get("nom") else \
        os.path.basename(plan)
    src = fitz.open(plan)
    N = src.page_count
    for p in src:
        if p.rotation not in (0, 270):
            arret("la page %d du plan est tournée (%d°) : les points de l'échange sont ceux de la page non tournée ; "
                  "l'outil ne sait pas encore tracer sur une page tournée" % (p.number + 1, p.rotation))
    feuilles = {int(k): v for k, v in json.loads(open(a.feuilles, encoding="utf-8").read()).items()} \
        if a.feuilles else {}
    corrections = json.loads(open(a.corrections, encoding="utf-8").read()) if a.corrections else []
    mitoyens = json.loads(open(a.mitoyen, encoding="utf-8").read()) if a.mitoyen else []
    for c in corrections:
        if not all(k in c for k in ("n", "titre", "texte", "page", "x", "y")) or not 1 <= int(c["page"]) <= N:
            arret("une correction est incomplète ou hors des pages du plan : %s" % json.dumps(c, ensure_ascii=False))

    calques = {c["cle"]: c for c in e["calques"]}
    groupes = {g["cle"]: g for g in e.get("groupes") or []}
    mesures = e["mesures"]
    cles = Counter(m["cle"] for m in mesures)
    if any(n > 1 for n in cles.values()):
        arret("des clés de mesure en double dans l'échange : %s" % [k for k, n in cles.items() if n > 1][:5])
    hors = [m["cle"] for m in mesures if not 1 <= int(m["page"]) <= N]
    if hors:
        arret("%d mesures hors des pages du plan (1 à %d) : %s" % (len(hors), N, hors[:10]))
    inconnus = {m["calque_cle"] for m in mesures} - set(calques)
    if inconnus:
        arret("des mesures sans calque connu : %s" % sorted(inconnus))
    # le nom de chaque calque (son OCG) : unique
    nom_de, vus = {}, Counter(calques[k]["nom"] for k in {m["calque_cle"] for m in mesures})
    for k in {m["calque_cle"] for m in mesures}:
        n = calques[k]["nom"]
        nom_de[k] = n if vus[n] == 1 else "%s (%s)" % (n, k)
    mes_par_calque = defaultdict(list)
    for m in mesures:
        mes_par_calque[nom_de[m["calque_cle"]]].append(m)
    pages_de = {n: {m["page"] for m in ms} for n, ms in mes_par_calque.items()}

    # ---- les familles du volet
    fams = {}
    for nom in mes_par_calque:
        f = None
        for i, (codes, lib, pref) in enumerate(FAMILLES):
            if nom.startswith(codes):
                f = dict(cle="F%02d" % i, libelle=lib, pref=pref, codes=codes,
                         rang=(999,) if codes[0] == "Mesures" else cle_code(codes[0]))
                break
        if f is None:
            g = groupes.get(calques[[k for k, v in nom_de.items() if v == nom][0]].get("groupe_cle")) or {}
            lib = g.get("nom") or "autres calques"
            f = dict(cle="G:" + lib, libelle=lib, pref="bleu", codes=(lib,), rang=cle_code(lib))
        fams.setdefault(f["cle"], dict(f, calques=[]))["calques"].append(nom)
    fams = sorted(fams.values(), key=lambda f: (f["rang"], f["cle"]))
    for f in fams:
        f["calques"].sort()
    ordre = {n: i for i, n in enumerate(n for f in fams for n in f["calques"])}
    fam_de = {n: f for f in fams for n in f["calques"]}

    # ---- les tracés communs (deux calques sur le même tracé)
    groupes_trace = defaultdict(list)
    for m in mesures:
        if not ded(m):
            groupes_trace[signature(m)].append(m)
    voisins_trace = defaultdict(set)
    rang = {}             # pour une ligne ou un point : (son rang, le nombre de calques sur ce tracé)
    n_aires = Counter(nom_de[m["calque_cle"]] for m in mesures if m["type"] == "area" and not ded(m))
    dessous = defaultdict(set)   # calque -> les codes des calques sous lui (ses aires sont par-dessus les leurs)
    for sig, ms in groupes_trace.items():
        noms = sorted({nom_de[m["calque_cle"]] for m in ms}, key=lambda n: ordre[n])
        if len(noms) < 2:
            continue
        for x in noms:
            voisins_trace[x] |= set(noms) - {x}
        if sig[1] == "area":
            base = sorted(noms, key=lambda n: (-n_aires[n], ordre[n]))
            for n in base[1:]:
                if code_de(n) not in FIXES and not est_gypse(n):
                    dessous[n].add(code_de(base[0]))
    st = styles_des_calques(fams, mes_par_calque, pages_de, voisins_trace, dessous, ordre)
    groupe_de = {m["cle"]: sig for sig, ms in groupes_trace.items() for m in ms}
    for sig, ms in groupes_trace.items():
        noms = sorted({nom_de[m["calque_cle"]] for m in ms}, key=lambda n: ordre[n])
        pleins = [n for n in noms if not (st[n].get("gypse") and any(
            sorte_gypse(n, m["label"], m["type"]) == "cloisons" for m in ms if nom_de[m["calque_cle"]] == n))]
        for m in ms:
            n = nom_de[m["calque_cle"]]
            rang[m["cle"]] = (pleins.index(n) if n in pleins else -1, len(pleins), len(noms))

    # ---- la palette, calque par calque (pour le rapport) : la couleur, son RVB, les motifs des aires, des lignes et
    # des points ; pour le gypse, la nuance et chaque sorte
    dire("LA PALETTE, calque par calque (%d calques, %d familles) :" % (len(st), len(fams)))
    for f in fams:
        dire("  [%s]" % f["libelle"])
        for nom in f["calques"]:
            s = st[nom]
            types = [t for t in ("area", "polyline", "count") if any(m["type"] == t for m in mes_par_calque[nom])]
            if s.get("gypse"):
                parts = []
                for so in ORDRE_SORTES:
                    if so in s["sortes"]:
                        S, nu = SORTES[so], s["nuance"] % 4
                        parts.append("%s : trait RVB%s%s (%s)" % (S["nom"], S["trait"][nu], (", aplat RVB%s" % (
                            S["aplat"][nu],)) if S.get("aplat") else "", S["desc"]))
                if any(nom.startswith(r["calque"]) for r in mitoyens):
                    parts.append("le mitoyen (--mitoyen) : trait RVB%s (orange)" % (SORTES["mitoyen"]["trait"][0],))
                dire("    %s — gypse, nuance %d : %s" % (nom, s["nuance"], " ; ".join(parts)))
            else:
                motifs = []
                if "area" in types:
                    motifs.append("aires : %s%s" % (MOT[s["aire"]], (", aplat RVB%s" % (s["aplat"],))
                                                     if s.get("aplat") and s["aire"] in ("plein", "pente") else ""))
                if "polyline" in types:
                    motifs.append("lignes : %s" % MOT[s["ligne"]])
                if "count" in types:
                    motifs.append("points : %s" % MOT[s["point"]])
                dire("    %s — %s, trait RVB%s ; %s%s" % (nom, s["nom_couleur"], s["trait"], " ; ".join(motifs),
                                                       " (fixe)" if s.get("fixe") else ""))

    hors_familles = [(n, f["libelle"]) for f in fams if f["cle"].startswith("G:") for n in f["calques"]]
    dire("LES CALQUES HORS DES FAMILLES DE L'OUTIL, au groupe de l'échange : %d%s" % (
        len(hors_familles), (" — " + " ; ".join("%s (%s)" % x for x in hors_familles)) if hors_familles else ""))
    noms_plan = {v["name"] for v in fitz.open(plan).get_ocgs().values()}
    if noms_plan & set(mes_par_calque):
        arret("des calques du plan portent le nom d'un calque du métré : %s" % sorted(noms_plan & set(mes_par_calque)))

    # ---- le document : le plan lui-même, ouvert en lecture ; il n'est jamais écrit (la sortie est un autre fichier)
    doc = fitz.open(plan)
    cat = doc.pdf_catalog()
    ordre_avant = doc.xref_get_key(cat, "OCProperties/D/Order")
    ocgs_plan = {x: v for x, v in doc.get_ocgs().items()}
    ocg = {}
    for f in fams:
        for nom in f["calques"]:
            ocg[nom] = doc.add_ocg(nom, on=True)
    ocg_corr = doc.add_ocg(a.nom_corrections, on=True) if corrections else None

    # ---- le contrôle des styles : deux calques d'une même famille, sur une même feuille, jamais la même couleur et le
    # même motif ; deux calques sur un même tracé, deux couleurs distinctes
    conflits = []
    for p in range(1, N + 1):
        for f in fams:
            ici = [n for n in f["calques"] if p in pages_de[n]]
            for i, x in enumerate(ici):
                for y in ici[i + 1:]:
                    sx, sy = st[x], st[y]
                    if sx.get("gypse") and sy.get("gypse"):
                        if sx["nuance"] == sy["nuance"] and sx["sortes"] & sy["sortes"]:
                            conflits.append((p, x, y))
                    elif (sx["trait"], sx.get("aire"), sx.get("ligne"), sx.get("point")) == \
                            (sy["trait"], sy.get("aire"), sy.get("ligne"), sy.get("point")):
                        conflits.append((p, x, y))
    proches = [(x, y) for x in voisins_trace for y in voisins_trace[x] if ordre[x] < ordre[y]
               and not (st[x].get("gypse") and st[y].get("gypse"))
               and min(ecart(cx, cy) for cx in (st[x].get("couleurs") or {st[x]["trait"]})
                       for cy in (st[y].get("couleurs") or {st[y]["trait"]})) < 60]

    # ---- les pages
    traces = Counter()
    controle_totaux = []          # ((page, calque, étiquette, type), le rectangle du texte dans la bande)
    etiq_attendues = Counter()    # (page, code) -> le nombre d'étiquettes posées
    bilan_pages = []
    W0s = {}
    mes_page = defaultdict(list)
    for m in mesures:
        mes_page[m["page"]].append(m)
    hors_feuille = []
    for pno in range(1, N + 1):
        page = doc[pno - 1]
        W0, H0 = page.rect.width, page.rect.height           # la page AFFICHÉE (à 270° : 1 224 x 792, par exemple)
        W0s[pno] = (W0, H0)
        rot = page.rotation                                   # 0 ou 270 (l'arrêt plus haut refuse 90 et 180)
        RM, DM = page.rotation_matrix, page.derotation_matrix  # non tournée → affichée ; affichée → non tournée
        RN = page.rect * DM                                   # la page NON tournée : celle des points de l'échange
        RNS[pno] = (RN, DM)
        ms = mes_page.get(pno, [])
        corr = [c for c in corrections if int(c["page"]) == pno]
        if not ms and not corr:
            continue
        for m in ms:
            if any(not (RN.x0 - 0.5 <= x <= RN.x1 + 0.5 and RN.y0 - 0.5 <= y <= RN.y1 + 0.5) for x, y in points(m)):
                hors_feuille.append(m["cle"])
        enfants = defaultdict(list)
        par_cle = {m["cle"]: m for m in ms}
        orphelines = []
        for m in ms:
            if ded(m) and m["type"] == "area":
                par = (m.get("metadata") or {}).get("parentMeasurementId")
                if par in par_cle and par_cle[par]["calque_cle"] == m["calque_cle"] and par_cle[par]["type"] == "area":
                    enfants[par].append(m)
                else:
                    orphelines.append(m["cle"])
        mit = [r for r in mitoyens if int(r["page"]) == pno]

        def est_mitoyen(nom, a_, b_):
            for r in mit:
                if not nom.startswith(r["calque"]):
                    continue
                xs_ok = all(r.get("x_min", -1e9) <= p[0] <= r.get("x_max", 1e9) and
                            r.get("y_min", -1e9) <= p[1] <= r.get("y_max", 1e9) for p in (a_, b_))
                sens = r.get("sens", "vertical")
                if xs_ok and ((sens == "vertical" and abs(a_[0] - b_[0]) < 1) or
                              (sens == "horizontal" and abs(a_[1] - b_[1]) < 1)):
                    return True
            return False

        # -- la légende de cette page : ses éléments, puis sa mise en colonnes (avant de toucher à la page)
        par_nom = defaultdict(list)
        for m in ms:
            par_nom[nom_de[m["calque_cle"]]].append(m)
        noms_ici = sorted(par_nom, key=lambda n: ordre[n])
        mitoyen_ici = {n for n in noms_ici if any(est_mitoyen(n, a_, b_) for m in par_nom[n] if m["type"] == "polyline"
                                                  for a_, b_ in zip(points(m), points(m)[1:]))}
        nom_feuille = feuilles.get(pno) or "page %d" % pno
        entete = [
            ("txt", a.titre, 30, True, NOIR, 0),
            ("txt", "Le métré sur le plan original, en calques PDF", 21, True, (40, 40, 40), 0),
            ("esp", 8),
            ("txt", "Le plan, tel quel : %s%s%s, page %d de %d (%s) ; sha256 %s…"
             % (G, nom_plan, D, pno, N, nom_feuille, sha_plan0[:16]), 17, False, NOIR, 0),
            ("txt", "L'échange : %s%s%s (metre_echange v%s), sha256 %s…%s"
             % (G, os.path.basename(ech), D, e.get("version"), sha_ech0[:16],
                ((" ; %s" if str(e["source"]["gel"]).lower().startswith("gel") else " ; gel du %s") % e["source"]["gel"])
                if (e.get("source") or {}).get("gel") else ""),
             17, False, NOIR, 0),
            ("txt", "Aucun trait du plan n'est retouché : le métré est posé par-dessus, un calque PDF par calque du "
                    "métré. Dans PDF-XChange, le volet %sCalques%s allume ou cache chacun d'eux." % (G, D),
             17, False, NOIR, 0),
            ("esp", 10),
            ("txt", "Les calques de cette feuille : %d calque%s, %d mesure%s"
             % (len(noms_ici), "s" if len(noms_ici) > 1 else "", len(ms), "s" if len(ms) > 1 else ""),
             20, True, NOIR, 0),
        ]
        blocs = []
        for f in fams:
            ici = [n for n in f["calques"] if n in par_nom]
            if not ici:
                continue
            tete = [("esp", 10), ("txt", f["libelle"], 18, True, (30, 30, 30), 0), ("regle",)]
            if f["codes"][0] == "3.25":
                vues = set()
                for n in ici:
                    for m in par_nom[n]:
                        vues.add(sorte_gypse(n, m["label"], m["type"]) if not ded(m) else "deduction")
                    if n in mitoyen_ici:
                        vues.add("mitoyen")
                for s in ORDRE_SORTES:
                    if s in vues:
                        S = SORTES[s]
                        kind = "area" if "aire" in S else "polyline"
                        sp = dict(kind=kind, trait=S["trait"][0], aplat=(S.get("aplat") or [None])[0],
                                  aire="pente" if s == "cathedrale" else S.get("aire", "plein"),
                                  ligne=S.get("ligne", "trait"), contour=False, opac=0.35)
                        tete.append(("total", sp, "%s : %s" % (S["nom"], S["desc"]), None))
                if "deduction" in vues:
                    tete.append(("total", dict(kind="polyline", trait=GRIS_DED, ligne="tirets"),
                                 "déductions : tirets gris foncé", None))
            for i, nom in enumerate(ici):
                s = st[nom]
                types = [t for t in ("area", "polyline", "count") if any(m["type"] == t for m in par_nom[nom])]
                if s.get("gypse"):
                    sortes = [x for x in ORDRE_SORTES if any(sorte_gypse(nom, m["label"], m["type"]) == x
                                                             for m in par_nom[nom] if not ded(m))]
                    pas_ = [spec(s, "area" if "aire" in SORTES[x] else "polyline", x, nom in mitoyen_ici)
                            for x in sortes[:3]] or [spec(s, types[0])]
                else:
                    pas_ = [spec(s, t) for t in types]
                bloc = [("calque", pas_, nom, s["trait"], note_de(nom, s, types, dessous.get(nom), nom in mitoyen_ici))]
                sommes, nb, nd = defaultdict(float), Counter(), Counter()
                for m in par_nom[nom]:
                    k = (m["label"], m["type"])
                    sommes[k] += -m["value"] if ded(m) else m["value"]
                    nb[k] += 1
                    nd[k] += ded(m)
                for (lab, typ), v in sorted(sommes.items()):
                    n, d_ = nb[(lab, typ)], nd[(lab, typ)]
                    if s.get("gypse"):
                        sorte = next((sorte_gypse(nom, m["label"], m["type"]) for m in par_nom[nom]
                                      if m["label"] == lab and m["type"] == typ and not ded(m)), None)
                        sp = spec(s, typ, sorte, nom in mitoyen_ici) if sorte else \
                            dict(kind="polyline", trait=GRIS_DED, ligne="tirets")
                    else:
                        sp = spec(s, typ)
                    t = "%s : %s %s (%d mesure%s%s)" % (lab, fr(v), UNITE[typ], n, "s" if n > 1 else "",
                                                       ", dont %d déduction%s" % (d_, "s" if d_ > 1 else "") if d_ else "")
                    bloc.append(("total", sp, t, (pno, nom, lab, typ)))
                blocs.append(tete + bloc if i == 0 else bloc)
        pied = [("esp", 16)]
        if corr:
            pied += [("txt", a.nom_corrections, 19, True, ROUGE, 0)]
            vus_ = set()
            for c in sorted(corr, key=lambda c: (int(c["n"]) if str(c["n"]).isdigit() else 0, str(c["n"]))):
                # une correction à plusieurs cercles sur la page : son texte UNE fois, le premier ; ses cercles restent
                # tous (sinon, « 6. Drain français — … » s'écrivait deux fois)
                if (str(c["n"]), c["titre"], c["texte"]) in vus_:
                    continue
                vus_.add((str(c["n"]), c["titre"], c["texte"]))
                pied.append(("txt", "%s. %s — %s" % (c["n"], c["titre"], c["texte"]), 17, False, ROUGE, 0))
            pied.append(("esp", 10))
        pied += [
            ("txt", "Les déductions (une trémie, une ouverture) : en tirets gris foncé, leur valeur en négatif, en gris ; "
                    "elles sont retranchées des totaux.", 17, False, NOIR, 0),
            ("txt", "Deux calques sur un même tracé : un trait large sous un trait fin, ou un aplat sous des hachures.",
             17, False, NOIR, 0),
            ("txt", "Sur le plan, chaque mesure porte son calque et sa valeur. Les totaux sont ceux de l'échange (cette "
                    "feuille seulement) ; les quantités du bordereau en sortent par les recettes du gabarit. Aucun prix.",
             17, False, NOIR, 0),
        ]
        blocs.append(pied)
        lay = None
        for ncol, ech_ in ESSAIS_LEGENDE:
            lay = composer(entete, blocs, W0, H0, ncol, ech_)
            if lay:
                break
        if lay is None:
            arret("la légende de la page %d (%s) déborde de la feuille, même au dernier essai (%d colonnes, police x%.1f)"
                  % (pno, nom_feuille, ESSAIS_LEGENDE[-1][0], ESSAIS_LEGENDE[-1][1]))

        # -- la page : la bande ajoutée à droite de la page AFFICHÉE (set_mediabox remet le CropBox à la MediaBox), puis
        # les tracés ; à 270°, la droite affichée est le bas de la page non tournée : la MediaBox s'allonge vers le bas
        # (en coordonnées PDF, y0 − la bande), le contenu immobile (l'essai à blanc, Q4)
        mb = page.mediabox
        if rot != 270:
            page.set_mediabox(fitz.Rect(mb.x0, mb.y0, mb.x1 + lay["bande"], mb.y1))
        # à 270°, la MediaBox ne s'allonge qu'APRÈS les tracés et la légende (plus bas) : sur une MediaBox dont y0 n'est
        # pas 0, PyMuPDF trace ses chemins décalés de y0, alors que son texte tombe juste (les
        # pastilles de la légende sur le plan, vues au contrôle 3 ; les tracés hors de la feuille)
        for _nom, _fi, _F in POLICE.values():
            page.insert_font(fontname=_nom, fontfile=_fi)
        sh_aplat, sh_motif, sh_ligne, sh_contour, sh_ded, sh_point = (page.new_shape() for _ in range(6))
        etiquettes = []           # (la mesure, l'ancre, le texte, la couleur, l'OCG, son ordre de pose)

        def style_mesure(nom, m):
            s = st[nom]
            if ded(m):
                return dict(trait=GRIS_DED, aplat=None, aire="contour", ligne="tirets", point="cercle", contour=False,
                            opac=0.0, phase=0.5, sorte=None, largeur=2.0)
            if s.get("gypse"):
                sorte = sorte_gypse(nom, m["label"], m["type"])
                S, nu = SORTES[sorte], s["nuance"] % 4
                aire = "pente" if sorte == "cathedrale" or (sorte == "wr_plafond" and s["pente"]) else S.get("aire",
                                                                                                         "plein")
                return dict(trait=S["trait"][nu], aplat=(S.get("aplat") or [None] * 4)[nu], aire=aire,
                            ligne=S.get("ligne", "trait"), point="cercle", contour=False, opac=0.35, phase=0.0,
                            sorte=sorte, largeur=3.0)
            return dict(trait=s["trait"], aplat=s.get("aplat"), aire=s["aire"], ligne=s["ligne"], point=s["point"],
                        contour=True, opac=0.30 if s["aire"] == "plein" else 0.22, phase=0.5, sorte=None,
                        largeur={"large": 6.0, "tirets_epais": 6.5}.get(s["ligne"], 2.6))

        def largeur_ligne(m, sm):
            r_, k_, _n = rang.get(m["cle"], (0, 1, 1))
            if sm["ligne"] == "double" or k_ <= 1 or r_ < 0:
                return sm["largeur"]
            return 2.4 + 3.6 * (k_ - 1 - r_)

        def rayon_point(m):
            r_, k_, _n = rang.get(m["cle"], (0, 1, 1))
            return 7.0 + 3.5 * (k_ - 1 - r_) if k_ > 1 and r_ >= 0 else 7.0

        def cle_tri(m):
            nom = nom_de[m["calque_cle"]]
            sm = style_mesure(nom, m)
            w = largeur_ligne(m, sm) if m["type"] == "polyline" else 0
            return ({"area": 0, "polyline": 1, "count": 2}[m["type"]], sm["ligne"] == "double", -w, ordre[nom])

        for m in sorted(ms, key=cle_tri):
            nom = nom_de[m["calque_cle"]]
            oc = ocg[nom]
            sm = style_mesure(nom, m)
            tr = c01(sm["trait"])
            pts = points(m)
            typ = m["type"]
            traces[m["cle"]] += 1
            if ded(m):
                if typ == "area" and len(pts) >= 3:
                    sh_ded.draw_polyline(pts + [pts[0]])
                else:
                    sh_ded.draw_polyline(pts if len(pts) > 1 else pts * 2)
                sh_ded.finish(color=c01(GRIS_DED), width=2.0, dashes="[7 5] 0", closePath=False, oc=oc)
            elif typ == "area" and len(pts) >= 3:
                anneaux = [pts] + [points(x) for x in enfants.get(m["cle"], []) if len(x["points"]) >= 3]
                if sm["aplat"] and sm["aire"] in ("plein", "pente"):
                    for r_ in anneaux:
                        sh_aplat.draw_polyline(r_ + [r_[0]])
                    sh_aplat.finish(color=None, fill=c01(sm["aplat"]), fill_opacity=sm["opac"], even_odd=True,
                                    closePath=True, oc=oc)
                if sm["aire"] in ("pente", "hachures", "hachures_inv", "croisillons"):
                    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
                    if sm["aire"] == "pente":   # dans le sens de la pente : parallèles au petit côté (la course)
                        segs = balayage(anneaux, 0 if (max(xs) - min(xs)) <= (max(ys) - min(ys)) else 90, 13.5,
                                        sm["phase"])
                    elif sm["aire"] == "croisillons":
                        segs = balayage(anneaux, 0, 18.0) + balayage(anneaux, 90, 18.0)
                    else:
                        segs = balayage(anneaux, 45 if sm["aire"] == "hachures" else 135, 12.0)
                    for p_, q_ in segs:
                        sh_motif.draw_line(p_, q_)
                    if segs:
                        sh_motif.finish(color=tr, width=1.3, stroke_opacity=0.9, closePath=False, oc=oc)
                if sm["contour"]:
                    sh_contour.draw_polyline(pts + [pts[0]])
                    sh_contour.finish(color=tr, width=1.4 if nom in dessous else 1.8, closePath=False, oc=oc)
            elif typ == "count":
                for x, y in pts:      # le marqueur, droit à l'affichage (un triangle pointe vers le haut de la feuille)
                    marqueur(Vue(sh_point, DM, rot), *vers((x, y), RM, rot), sm["point"], rayon_point(m))
                sh_point.finish(color=tr, width=2.2, oc=oc)
            else:
                lp = pts if len(pts) > 1 else [pts[0], (pts[0][0] + 0.01, pts[0][1])]
                w = largeur_ligne(m, sm)
                if sm["ligne"] == "double":
                    # le trait double encadre les traits pleins du même tracé (il ne les couvre pas)
                    autres = [o for o in groupes_trace.get(groupe_de.get(m["cle"]), []) if o is not m]
                    wmax = max([largeur_ligne(o, style_mesure(nom_de[o["calque_cle"]], o)) for o in autres
                                if style_mesure(nom_de[o["calque_cle"]], o)["ligne"] != "double"] or [0.0])
                    off = max(2.8, wmax / 2 + 1.8)
                    for dd in (-off, off):
                        sh_ligne.draw_polyline(decalee(lp, dd))
                    sh_ligne.finish(color=tr, width=1.6, closePath=False, lineJoin=1, oc=oc)
                else:
                    dashes = {"tirets": "[9 5] 0", "tirets_epais": "[16 9] 0"}.get(sm["ligne"])
                    if sm["sorte"] == "garage_murs" and mit:
                        # le mitoyen, côté garage, en orange ; les autres segments, en violet
                        runs, cur, cur_m = [], [lp[0]], None
                        for p_, q_ in zip(lp, lp[1:]):
                            mm = est_mitoyen(nom, p_, q_)
                            if cur_m is None or mm == cur_m:
                                cur.append(q_)
                            else:
                                runs.append((cur_m, cur))
                                cur = [p_, q_]
                            cur_m = mm
                        runs.append((cur_m, cur))
                        for mm, run in runs:
                            sh_ligne.draw_polyline(run)
                            sh_ligne.finish(color=c01(SORTES["mitoyen"]["trait"][0]) if mm else tr, width=w,
                                            closePath=False, lineJoin=1, lineCap=1, oc=oc)
                    else:
                        sh_ligne.draw_polyline(lp)
                        sh_ligne.finish(color=tr, width=w, dashes=dashes, closePath=False,
                                        lineJoin=1 if not dashes else 0, lineCap=1 if not dashes else 0, oc=oc)
            # l'étiquette : son ancre, en coordonnées AFFICHÉES (à 0°, les mêmes)
            if typ == "area" and len(pts) >= 3:
                anc = vers(point_interieur([pts] + [points(x) for x in enfants.get(m["cle"], [])]), RM, rot)
                prio = 3 if ded(m) else 2
            elif typ == "polyline" and len(pts) > 1:
                a_, b_ = max(zip(pts, pts[1:]), key=lambda s_: (s_[1][0] - s_[0][0]) ** 2 + (s_[1][1] - s_[0][1]) ** 2)
                anc = vers(((a_[0] + b_[0]) / 2, (a_[1] + b_[1]) / 2), RM, rot)
                prio = 1
            else:
                xa_, ya_ = vers(pts[0], RM, rot)
                anc = (xa_, ya_ - (rayon_point(m) + 8 if typ == "count" else 14))
                prio = 0
            v = -m["value"] if ded(m) else m["value"]
            val = (("%d" % round(v)) if typ == "count" and abs(v - round(v)) < 1e-9 else fr1(v))
            txt = "%s · %s %s" % (code_de(nom), val, UNITE[typ])
            coul = GRIS_DED if ded(m) else sm["trait"]
            etiquettes.append((prio, ordre[nom], m, anc, txt, coul, oc, (pts[0] if typ == "count" else None)))

        for s_ in (sh_aplat, sh_motif, sh_ligne, sh_contour, sh_ded, sh_point):
            s_.commit()
        # les étiquettes : les points d'abord, puis les lignes, les aires et les déductions ; sans se chevaucher ; placées
        # sur la page AFFICHÉE (droites à l'écran), puis tracées par Vue ; une feuille basse (792 pt) les réduit
        if corr and rot:
            arret("p. %d : les corrections ne se posent pas encore sur une page tournée" % pno)
        ke = 1.0 if H0 >= 1296 else max(0.6, H0 / 1296.0)
        fs_et = FS_ETIQ * ke
        place = Etiquettes(W0, H0)
        for m in ms:                  # les marqueurs des points : des obstacles, pour qu'aucune étiquette ne les couvre
            if m["type"] == "count":
                rp = rayon_point(m) + 1.0
                for x, y in points(m):
                    x, y = vers((x, y), RM, rot)
                    place.bloquer(fitz.Rect(x - rp, y - rp, x + rp, y + rp))
        for c in corr:                # les cercles des corrections (rayon 17, trait 3,2) : des obstacles aussi
            place.bloquer(fitz.Rect(float(c["x"]) - 19, float(c["y"]) - 19, float(c["x"]) + 19, float(c["y"]) + 19))
        sh_et = Vue(page.new_shape(), DM, rot)
        posees = []
        for prio, _o, m, anc, txt, coul, oc, _p in sorted(etiquettes, key=lambda t: (t[0], t[1], t[2]["cle"])):
            w, h = F_ARB.text_length(txt, fontsize=fs_et) + 6 * ke, fs_et + 4 * ke
            r = place.placer(anc[0], anc[1], w, h)
            cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
            if math.hypot(cx - anc[0], cy - anc[1]) > 22:
                bx, by = plus_proche(r, anc[0], anc[1])
                sh_et.draw_line((anc[0], anc[1]), (bx, by))
                sh_et.finish(color=c01(coul), width=0.7, stroke_opacity=0.85, closePath=False, oc=oc)
                sh_et.draw_circle(anc, 1.8)
                sh_et.finish(color=None, fill=c01(coul), oc=oc)
            sh_et.draw_rect(r)
            sh_et.finish(color=c01(coul), fill=(1, 1, 1), fill_opacity=0.85, width=0.8, oc=oc)
            ecrire(sh_et, (r.x0 + 3 * ke, r.y1 - 3.2 * ke), txt, True, fs_et, c01(coul), oc=oc)
            etiq_attendues[(pno, code_de(nom_de[m["calque_cle"]]))] += 1
            posees.append(r)
        sh_et.commit()
        # les corrections : un cercle rouge numéroté, dans leur calque
        if corr:
            sh_c = page.new_shape()
            for c in corr:
                x, y = float(c["x"]), float(c["y"])
                sh_c.draw_circle((x, y), 17)
                sh_c.finish(color=c01(ROUGE), fill=(1, 1, 1), fill_opacity=0.92, width=3.2, oc=ocg_corr)
                s = str(c["n"])
                tw = F_ARB.text_length(s, fontsize=19)
                ecrire(sh_c, (x - tw / 2, y + 6.8), s, True, 19, c01(ROUGE), oc=ocg_corr)
            sh_c.commit()
        # la bande de la légende, toujours visible (hors des calques) ; à droite de la page AFFICHÉE, son texte droit
        sh_l = Vue(page.new_shape(), DM, rot)
        sh_l.draw_line((W0 + 6, 0), (W0 + 6, H0))
        sh_l.finish(color=(0.55, 0.55, 0.55), width=1.2)
        lg = Legende(lay["e"])
        y = 30.0
        for el in entete:
            y = lg.poser(sh_l, el, W0 + 30, y, lay["larg_tout"], controle_totaux)
        for b, x, y, cw in lay["places"]:
            for el in b:
                y = lg.poser(sh_l, el, x, y, cw, controle_totaux)
        sh_l.commit()
        if rot == 270:      # la bande, maintenant : la droite affichée est le bas de la page non tournée (y0 − la bande)
            page.set_mediabox(fitz.Rect(mb.x0, mb.y0 - lay["bande"], mb.x1, mb.y1))
        bilan_pages.append(dict(page=pno, nom=nom_feuille, mesures=len(ms), calques=len(noms_ici), bande=lay["bande"],
                                ncol=lay["ncol"], e=lay["e"], bas=lay["bas"], H0=H0, forcees=place.forcees,
                                chev=place.chevauchements(), orphelines=orphelines, corrections=len(corr)))

    # ---- le volet : les calques groupés par famille ; le volet ouvert à l'ouverture ; un signet par page
    parts = []
    if ordre_avant[0] == "array":
        parts.append(ordre_avant[1].strip()[1:-1])
    for f in fams:
        lab = "<FEFF" + f["libelle"].encode("utf-16-be").hex().upper() + ">"
        parts.append("[%s %s]" % (lab, " ".join("%d 0 R" % ocg[n] for n in f["calques"])))
    if ocg_corr:
        parts.append("%d 0 R" % ocg_corr)
    doc.xref_set_key(cat, "OCProperties/D/Order", "[%s]" % " ".join(parts))
    doc.xref_set_key(cat, "PageMode", "/UseOC")
    toc = [[1, "p. %d — %s" % (p, feuilles.get(p) or ("page %d" % p if mes_page.get(p) else "sans mesure")), p]
           for p in range(1, N + 1)]
    doc.set_toc(toc + [[max(1, lvl), t, pg] for lvl, t, pg, *_r in src.get_toc(simple=False)])
    t_avant_sauve = time.perf_counter()
    try:
        doc.subset_fonts()
    except Exception as x:  # noqa: BLE001
        dire("le sous-ensemble des polices : non fait (%s)" % x)
    n_tu = reecrire_tounicode(doc)       # après subset_fonts(), avant save() (le savoir, § 6)
    doc.save(sortie, garbage=3, deflate=True)
    doc.close()
    t_sauve = time.perf_counter() - t_avant_sauve

    # =========================================================================================== les contrôles
    dire("=" * 100)
    dire("LE RENDU :", sortie, "— %.1f Mo, %d pages" % (os.path.getsize(sortie) / 1e6, N))
    dire("Les pages mesurées et leur bande :")
    for b in bilan_pages:
        dire("  p. %-2d %-38s %3d mesures, %2d calques : bande %4d pt, %d colonne%s, police x%.1f ; la légende finit à "
             "%4.0f pt sur %4.0f ; étiquettes forcées : %d ; chevauchements : %d%s%s"
             % (b["page"], b["nom"][:38], b["mesures"], b["calques"], b["bande"], b["ncol"],
                "s" if b["ncol"] > 1 else "", b["e"], b["bas"], b["H0"], b["forcees"], b["chev"],
                " ; déductions sans parent : %s" % b["orphelines"] if b["orphelines"] else "",
                " ; corrections : %d" % b["corrections"] if b["corrections"] else ""))
    # 1) le plan et l'échange intacts
    ok1 = sha(plan) == sha_plan0 and sha(ech) == sha_ech0
    dire("1) le plan et l'échange intacts : %s — plan %s… avant et après ; échange %s… avant et après"
         % ("OUI" if ok1 else "NON", sha_plan0[:16], sha_ech0[:16]))
    # 2) chaque mesure tracée une fois
    une = sum(1 for m in mesures if traces[m["cle"]] == 1)
    dire("2) chaque mesure tracée une fois, par sa clé : %d sur %d ; tracées plus d'une fois : %d ; hors des pages du "
         "plan : %d ; un point hors de la feuille : %d"
         % (une, len(mesures), sum(1 for k in traces if traces[k] > 1), len(hors), len(hors_feuille)))
    d2 = fitz.open(sortie)
    attendu = Counter((m["page"], code_de(nom_de[m["calque_cle"]])) for m in mesures)
    ocg_du_code = defaultdict(set)
    for nom in ocg:
        ocg_du_code[code_de(nom)].add(nom)
    lu, hors_calque, hors_plan, mal_relus = Counter(), 0, 0, 0
    motif_et = re.compile(r"^(\S+) · (-?[\d ]+(?:,\d)?) (pi²|pi|un)$")
    for pno in sorted(mes_page):
        W0, H0 = W0s[pno]
        for sp in d2[pno - 1].get_texttrace():       # le texte tel qu'il est écrit, avec son calque PDF
            brut = "".join(chr(ch[0]) for ch in sp["chars"]).strip()
            mo = motif_et.match(normal(brut))
            if mo:
                lu[(pno, mo.group(1))] += 1
                mal_relus += brut != normal(brut)    # la preuve du correctif : 0 insécable et 0 « ꞏ » relus
                hors_calque += sp.get("layer") not in ocg_du_code.get(mo.group(1), set())
                b = sp["bbox"]
                rn_ = RNS[pno][0]     # la page NON tournée du plan : les bbox du texte le sont aussi
                hors_plan += not (b[0] >= rn_.x0 and b[1] >= rn_.y0 and b[2] <= rn_.x1 and b[3] <= rn_.y1)
    ecarts_et = sorted(set(attendu.items()) ^ set(lu.items()))
    dire("   les étiquettes relues dans le PDF : %d sur %d ; écarts par page et par calque : %s ; hors de leur calque : "
         "%d ; hors de la feuille : %d ; relues avec une insécable ou un %sꞏ%s (avant la normalisation) : %d ; "
         "ToUnicode récrites : %d" % (sum(lu.values()), len(mesures), ecarts_et or "aucun", hors_calque, hors_plan,
                                      G, D, mal_relus, n_tu))
    dire("   les styles : deux calques d'une même famille, sur une même feuille, avec la même couleur et le même motif : "
         "%d%s ; deux calques sur un même tracé de couleurs proches (écart redmean < 60, pour information) : %d%s"
         % (len(conflits), (" (%s)" % conflits[:5]) if conflits else "", len(proches),
            (" : %s" % " ; ".join("%s (%s) / %s (%s), écart %.0f" % (
                code_de(x), st[x].get("nom_couleur"), code_de(y), st[y].get("nom_couleur"),
                min(ecart(cx, cy) for cx in (st[x].get("couleurs") or {st[x]["trait"]})
                    for cy in (st[y].get("couleurs") or {st[y]["trait"]}))) for x, y in proches)) if proches else ""))
    # 3) tous les calques cachés, chaque page identique au plan, pixel pour pixel
    nos_noms = set(ocg) | ({a.nom_corrections} if ocg_corr else set())
    mes_x = [x for x, v in d2.get_ocgs().items() if v["name"] in nos_noms]
    plan_on = [x for x, v in d2.get_ocgs().items() if v["name"] not in nos_noms and v["on"]]
    plan_off = [x for x, v in d2.get_ocgs().items() if v["name"] not in nos_noms and not v["on"]]
    d2.set_layer(-1, on=plan_on, off=mes_x + plan_off)
    d3 = fitz.open("pdf", d2.tobytes())          # l'état des calques ne vaut au rendu qu'une fois le fichier relu
    d2.close()
    ref = fitz.open(plan)
    egales, diff = 0, []
    for i in range(N):
        W0, H0 = W0s[i + 1]
        pa = d3[i].get_pixmap(dpi=30, clip=fitz.Rect(0, 0, W0, H0))
        pb = ref[i].get_pixmap(dpi=30, clip=fitz.Rect(0, 0, W0, H0))
        if (pa.width, pa.height) == (pb.width, pb.height) and pa.samples == pb.samples:
            egales += 1
        else:
            diff.append(i + 1)
    d3.close()
    dire("3) tous les calques cachés (%d), chaque page identique au plan, pixel pour pixel, à 30 ppp, sur sa surface "
         "d'origine : %d pages sur %d%s" % (len(mes_x), egales, N, (" ; différentes : %s" % diff) if diff else ""))
    # 4) les totaux des bandes, relus dans le PDF, contre les sommes de l'échange relu
    e2 = json.loads(open(ech, encoding="utf-8").read())
    n2 = {c["cle"]: c["nom"] for c in e2["calques"]}
    vrai = defaultdict(float)
    for m in e2["mesures"]:
        nom = n2[m["calque_cle"]]
        nom = nom if vus[nom] == 1 else "%s (%s)" % (nom, m["calque_cle"])
        vrai[(m["page"], nom, m["label"], m["type"])] += -m["value"] if ded(m) else m["value"]
    d4 = fitz.open(sortie)
    bons, mauvais, ecart_max = 0, [], 0.0
    vus_tot = set()
    motif_tot = re.compile(r":\s*(-?[\d ]+(?:,\d+)?)\s*(pi²|pi|un)\b")
    mal_tot = 0
    for cle, r in controle_totaux:
        brut = d4[cle[0] - 1].get_textbox(r * RNS[cle[0]][1] if d4[cle[0] - 1].rotation else r)   # un rect non tourné
        mal_tot += brut != normal(brut)
        t = " ".join(normal(brut).split())
        mo = motif_tot.search(t)
        if not mo or not t.startswith(cle[2] + " "):
            mauvais.append((cle, t[:80]))
            continue
        dv = abs(lire_nombre(mo.group(1)) - vrai[cle])
        ecart_max = max(ecart_max, dv)
        if dv <= 0.01 and mo.group(2) == UNITE[cle[3]]:
            bons += 1
        else:
            mauvais.append((cle, t[:80]))
        vus_tot.add(cle)
    manquants = [k for k in vrai if k not in vus_tot]
    dire("4) les totaux des bandes contre l'échange, par page, calque et étiquette : %d sur %d égaux à 0,01 près "
         "(écart max %.4f) ; manquants : %d ; relus avec une insécable ou un %sꞏ%s : %d%s"
         % (bons, len(vrai), ecart_max, len(manquants), G, D, mal_tot,
            (" ; faux : %s" % mauvais[:5]) if mauvais else ""))
    # 4b) les tracés à leur place, relus dans le PDF : chaque point de l'échange touche un tracé de son calque
    #     (get_drawings, en coordonnées NON tournées, à 12 pt près : un trait double, un marqueur). La leçon d'une page tournée :
    #     sur une MediaBox dont y0 n'est pas 0, PyMuPDF trace décalé, et aucun des autres contrôles ne le voyait.
    rects_de = {}
    for pno in sorted(mes_page):
        par_calque = defaultdict(list)
        for dr in d4[pno - 1].get_drawings():
            if dr.get("layer"):
                par_calque[dr["layer"]].append(dr["rect"])
        rects_de[pno] = par_calque
    loin = []
    for m in mesures:
        rs = rects_de.get(m["page"], {}).get(nom_de[m["calque_cle"]], [])
        if any(not any(r.x0 - 12 <= x <= r.x1 + 12 and r.y0 - 12 <= y <= r.y1 + 12 for r in rs) for x, y in points(m)):
            loin.append(str(m["cle"]))
    ok4b = not loin
    dire("4b) les tracés à leur place, relus dans le PDF : %d mesures sur %d touchent, à chacun de leurs points, un "
         "tracé de leur calque (à 12 pt près)%s" % (len(mesures) - len(loin), len(mesures),
                                                    (" ; loin : %s" % ", ".join(loin[:12])) if loin else ""))
    # 5) aucun prix
    if a.controle:
        os.makedirs(a.controle, exist_ok=True)
        txt = os.path.join(a.controle, os.path.splitext(os.path.basename(sortie))[0] + "_texte.txt")
        with open(txt, "w", encoding="utf-8") as f:
            for i, pg in enumerate(d4):
                f.write("=== page %d\n" % (i + 1))
                f.write(pg.get_text())
        if os.path.exists(SIGNES_PRIX):
            r = subprocess.run([sys.executable, "-I", "-B", "-X", "utf8", SIGNES_PRIX, txt], capture_output=True,
                               text=True, encoding="utf-8")
            sortie_sp = (r.stdout or r.stderr).strip()
        else:
            t = open(txt, encoding="utf-8").read()
            sortie_sp = "(signes_prix.py absent) %d montant(s)" % len(re.findall(r"\d\s*\$|\$\s*\d", t))
        mo = re.search(r"(\d+) montant", sortie_sp)
        ok5 = bool(mo and mo.group(1) == "0")
        dire("5) aucun prix : %s — %s" % ("OUI" if ok5 else "À VOIR", sortie_sp))
        # 6) les images de contrôle
        for pno in sorted(set(mes_page) | {int(c["page"]) for c in corrections}):
            pg = d4[pno - 1]
            pg.get_pixmap(dpi=28).save(os.path.join(a.controle, "p%02d.png" % pno))
            W0, H0 = W0s[pno]
            pg.get_pixmap(dpi=60, clip=fitz.Rect(W0, 0, pg.rect.width, H0)).save(
                os.path.join(a.controle, "p%02d_legende.png" % pno))
        dire("6) les images de contrôle : %s (chaque page mesurée à 28 ppp, sa bande à 60 ppp) — à regarder"
             % a.controle)
    else:
        dire("5) et 6) : sans --controle, ni le texte, ni signes_prix, ni les images")
    d4.close()
    dire("La durée : %.0f s (dont le sous-ensemble des polices et la sauvegarde %.0f s)"
         % (time.perf_counter() - t0, t_sauve))
    ok_ajoutes = (sum(lu.values()) == len(mesures) and not ecarts_et and hors_calque == 0 and hors_plan == 0
                  and mal_relus == 0 and mal_tot == 0 and not conflits and ok4b)
    tous = (ok1 and une == len(mesures) and egales == N and bons == len(vrai) and not mauvais and not manquants
            and ok_ajoutes and (ok5 if a.controle else True))
    dire("CONTRÔLES : %s" % ("tous bons" if tous else "au moins un n'est pas bon (voir plus haut)"))
    if a.controle:
        with open(os.path.join(a.controle, os.path.splitext(os.path.basename(sortie))[0] + "_controles.txt"), "w",
                  encoding="utf-8") as f:
            f.write("\n".join(journal) + "\n")
    if not tous:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
