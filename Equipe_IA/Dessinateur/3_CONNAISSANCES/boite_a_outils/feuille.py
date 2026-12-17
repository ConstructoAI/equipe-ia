#!/usr/bin/env python3
"""Outils communs aux feuilles : document DXF, calques, styles, cotation, cadre, cartouche et légendes.

Style « feuille de permis » : dessin entièrement noir au trait, lettrage technique (Share Tech, licence OFL), murs en
double trait, béton pointillé, cotes à texte inséré dans la ligne, cartouche en colonne à droite.
Les feuilles sont dessinées en pouces réels : feuille de 22 x 17 po à 3/16" = 1'-0" (1:64) = 1408 x 1088 unités.
Une vue à une autre échelle utilise Feuille(g=...) : g = 64 / dénominateur (ex. 3/8" = 1'-0" → g = 2).
"""
import math
from pathlib import Path
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA
from ezdxf.fonts import fonts as _fonts

S = 64.0
K = S / 50.0
W, H = 22 * S, 17 * S
MARGE = 14 * K
LARG_CART = 150 * K
ECART = 6 * K
CX0 = W - MARGE - LARG_CART          # bord gauche du cartouche
DX1 = CX0 - ECART                    # bord droit de la zone de dessin
POLICE = "ShareTech.ttf"
for _d in (Path(__file__).resolve().parent / "polices", Path(__file__).resolve().parent):
    if _d.is_dir():
        _fonts.font_manager.scan_folder(_d)
if _fonts.find_font_face(POLICE).filename != POLICE:
    print(f"ATTENTION : {POLICE} introuvable, repli sur {_fonts.find_font_face(POLICE).filename} : les largeurs de texte seront fausses "
          "(le fichier doit porter exactement ce nom, dans polices/ ou à côté de feuille.py)")

PROJET = ["MARIE TREMBLAY", "JEAN GAGNON", "123 RUE DES ÉRABLES", "VILLE-EXEMPLE (QC)"]
DESSINATEUR = ("ENTREPRISE EXEMPLE", "SITE WEB À INDIQUER", "CONCEPTION · DESSIN · ESTIMATION")
DATE = "4 NOVEMBRE 2026"
REVISIONS = [("0", "ÉMISSION INITIALE (EXEMPLE)", "2026-11-04")]
INDEX_FEUILLES = [("1", "A-000", "PAGE DE GARDE ET PERSPECTIVES"), ("2", "A-101", "PLAN DU REZ-DE-CHAUSSÉE"),
                  ("3", "A-102", "PLAN DES FONDATIONS"), ("4", "A-103", "PLAN DE TOITURE ET DE CHARPENTE"),
                  ("5", "A-201", "ÉLÉVATIONS SUD ET NORD"), ("6", "A-202", "ÉLÉVATIONS OUEST ET EST"),
                  ("7", "A-301", "COUPES DE BÂTIMENT"), ("8", "A-302", "DÉTAILS DE CONSTRUCTION"),
                  ("9", "A-401", "TABLEAUX ET NOMENCLATURES")]
MENTION = ["DONNÉES FICTIVES : PLANS", "D'EXEMPLE, NON VALIDES POUR", "PERMIS NI POUR CHANTIER"]
SCEAU = ["AUCUN SCEAU", "DOCUMENT NON SCELLÉ : À VALIDER", "ET À SCELLER PAR UN PROFESSIONNEL"]

NOIR = (0, 0, 0)
# couleur : n° ACI (7 = noir sur papier, blanc sur fond sombre) ou RVB « écran CAO » ; le papier est imprimé en noir
LAY = {   # nom : (RVB, épaisseur en 1/100 mm, description)
    "A-MURS-EXT": (7, 60, "Murs extérieurs (double trait)"),
    "A-MURS-INT": ((200, 200, 200), 35, "Cloisons intérieures (double trait)"),
    "A-FENETRES": ((40, 210, 110), 25, "Fenêtres et portes-patio"),
    "A-PORTES": ((120, 230, 150), 25, "Portes et battants"),
    "A-MOBILIER": ((225, 90, 225), 18, "Armoires, appareils, mobilier simplifié"),
    "A-ESCALIER": ((215, 215, 215), 25, "Escaliers"),
    "A-EXTERIEUR": ((175, 175, 175), 25, "Perron, terrasse, poteaux, cheminée, garde-corps"),
    "A-TOIT-PROJ": ((255, 150, 40), 18, "Projection des toitures, fermes (traits mixtes)"),
    "A-COTES": ((40, 215, 230), 18, "Cotation associative"),
    "A-TEXTE": (7, 25, "Repères et notes"),
    "A-TITRES": ((255, 214, 10), 35, "Titres et noms de locaux"),
    "A-CADRE": (7, 140, "Cadre de la feuille"),
    "A-CARTOUCHE": (7, 50, "Cartouche"),
    "A-CARTOUCHE-FIN": ((170, 170, 170), 25, "Cartouche : filets fins"),
    "A-REPERES": (7, 35, "Repères de coupe et de niveau"),
    "S-FONDATION": (7, 60, "Murs de fondation en béton"),
    "S-BETON": ((150, 150, 150), 13, "Béton (pointillé)"),
    "S-SEMELLES": ((175, 175, 175), 25, "Semelles (tirets)"),
    "S-PIEUX": ((200, 200, 200), 25, "Pieux de béton coulés et semelles isolées"),
    "S-POUTRES": ((255, 140, 30), 50, "Poutres et colonnes"),
    "C-COUPE": (7, 50, "Éléments coupés"),
    "C-BOIS": ((230, 190, 120), 25, "Bois de charpente coupé"),
    "C-VU": ((150, 150, 150), 18, "Éléments vus au-delà du plan de coupe"),
    "C-ISOLANT": ((255, 130, 170), 13, "Isolants (hachures)"),
    "C-SOL": ((205, 170, 110), 70, "Ligne de sol"),
    "C-REMBLAI": ((140, 120, 90), 13, "Remblai, pierre concassée"),
    "C-NIVEAUX": ((40, 215, 230), 18, "Repères de niveaux"),
    "C-COMPOSITIONS": ((240, 200, 60), 18, "Compositions et renvois"),
    "E-CONTOUR": (7, 35, "Élévations : contours"),
    "E-DETAIL": ((140, 140, 140), 13, "Élévations : planches, pierre, couverture"),
    "E-REMPLISSAGE": ((255, 255, 255), 0, "Élévations : masques blancs (algorithme du peintre)"),
    "E-CACHE": ((150, 150, 150), 18, "Élévations : fondation sous le sol (tirets)"),
    "A-IMAGES": (7, 0, "Perspectives (images du modèle 3D)"),
    "A-AXES": (7, 18, "Grille d'axes et bulles"),
    "A-TOIT": (7, 35, "Plan de toiture : rives, faîtage, toits plats"),
    "S-FERMES": ((255, 150, 40), 13, "Fermes et solives de toit"),
}


def empreinte():
    """Empreinte commune au 2D et au 3D : sha256 (12 car.) du modèle paramétrique."""
    import hashlib, os
    return hashlib.sha256(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "modele.py"), "rb").read()).hexdigest()[:12]


def nouveau():
    doc = ezdxf.new("R2010", setup=True)
    doc.units = 1
    doc.header["$INSUNITS"] = 1             # pouces
    doc.header["$LUNITS"] = 4               # unités architecturales (pieds-pouces)
    doc.header["$LUPREC"] = 4               # précision 1/16"
    doc.header["$AUNITS"] = 0
    doc.header.custom_vars.append("EMPREINTE_MODELE", empreinte())
    doc.header.custom_vars.append("PROJET", "Chalet contemporain — données fictives")
    doc._obstacles = []                     # lignes (coord. de feuille) que le texte des cotes doit éviter
    doc._cotes = []                         # cotes différées : posées à l'enregistrement, textes décalés hors des attaches
    doc.header["$LTSCALE"] = 12
    doc.header["$LWDISPLAY"] = 1
    doc.header["$MEASUREMENT"] = 0          # motifs de hachure impériaux (acad.pat)
    doc.styles.add("PLAN", font=POLICE)
    for n, (coul, lw, desc) in LAY.items():
        l = doc.layers.add(n)
        if isinstance(coul, int):
            l.color = coul
        else:
            l.rgb = coul
        l.dxf.lineweight = lw
        l.description = desc
    doc.linetypes.add("TRAITMIXTE", pattern=[1.6, 0.9, -0.3, 0.1, -0.3], description="Trait mixte")
    doc.linetypes.add("TIRETS", pattern=[0.55, 0.35, -0.2], description="Tirets")
    doc.linetypes.add("TIRETSFINS", pattern=[0.3, 0.2, -0.1], description="Tirets fins")
    ds = doc.dimstyles.new("COTE64", dxfattribs={"dimtxsty": "PLAN"})
    for k_, v in dict(dimtxt=6.0 * K, dimtsz=0.0, dimasz=3.0 * K, dimexe=3.0 * K, dimexo=2.0 * K, dimgap=1.6 * K,
                      dimtad=0, dimjust=0, dimtih=0, dimtoh=0, dimclrd=4, dimclre=4, dimclrt=4, dimdec=0, dimlfac=1.0,
                      dimlwd=18, dimlwe=13).items():
        setattr(ds.dxf, k_, v)
    ds.set_arrows(blk=ezdxf.ARROWS.architectural_tick)      # traits obliques d'architecte (bloc normalisé)
    doc.header["$DIMSTYLE"] = "COTE64"
    return doc


class Feuille:
    def __init__(self, doc, ox=0.0, oy=0.0, g=1.0):
        self.doc, self.msp, self.ox, self.oy, self.g = doc, doc.modelspace(), ox, oy, g

    def P(self, x, y):
        return (self.ox + x * self.g, self.oy + y * self.g)

    def poly(self, pts, layer, close=True, **kw):
        return self.msp.add_lwpolyline([self.P(*p) for p in pts], close=close, dxfattribs={"layer": layer, **kw})

    def rect(self, x0, x1, y0, y1, layer, **kw):
        return self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], layer, True, **kw)

    def line(self, a, b, layer, **kw):
        return self.msp.add_line(self.P(*a), self.P(*b), dxfattribs={"layer": layer, **kw})

    def hatch(self, pts, layer, rgb=NOIR, holes=()):
        h = self.msp.add_hatch(dxfattribs={"layer": layer})
        h.rgb = rgb
        h.set_solid_fill()
        h.paths.add_polyline_path([self.P(*p) for p in pts], is_closed=True)
        for r in holes:
            h.paths.add_polyline_path([self.P(*p) for p in r], is_closed=True)
        return h

    def motif(self, pts, layer, pattern="ANSI31", scale=1.0, angle=0.0, holes=()):
        h = self.msp.add_hatch(dxfattribs={"layer": layer})
        h.set_pattern_fill(pattern, scale=scale, angle=angle)
        h.paths.add_polyline_path([self.P(*p) for p in pts], is_closed=True)
        for r in holes:
            h.paths.add_polyline_path([self.P(*p) for p in r], is_closed=True)
        return h

    def beton(self, pts, holes=(), sc=0.7):
        """Pointillé de béton (motif AR-CONC)."""
        return self.motif(pts, "S-BETON", "AR-CONC", sc * self.g, 0, holes)

    def bois(self, x0, x1, y0, y1, layer="C-BOIS"):
        """Pièce de bois coupée : rectangle et croix."""
        self.rect(x0, x1, y0, y1, layer)
        self.line((x0, y0), (x1, y1), layer); self.line((x0, y1), (x1, y0), layer)

    def masque(self, s, x, y, h, rot=0, align=TA.MIDDLE_CENTER, marge=0.35):
        """Masque blanc (plein, calque E-REMPLISSAGE) sous un texte : coupe les traits de revêtement ou de toit."""
        w = _largeur(s.upper(), h) / self.g
        hh = h / self.g
        m = marge * hh
        nom = getattr(align, "name", str(align))
        dx = -w / 2 if "CENTER" in nom or "MIDDLE" == nom else (-w if "RIGHT" in nom else 0.0)
        if nom.startswith("MIDDLE"):              # l'encre : accents jusqu'à 1,25 h, cédilles et virgules à -0,25 h
            y0_, y1_ = -0.75 * hh, 0.75 * hh
        elif nom.startswith("TOP"):
            y0_, y1_ = -1.25 * hh, 0.25 * hh
        else:
            y0_, y1_ = -0.25 * hh, 1.25 * hh
        pts = [(dx - m, y0_ - m), (dx + w + m, y0_ - m), (dx + w + m, y1_ + m), (dx - m, y1_ + m)]
        c, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        self.hatch([(x + px * c - py * s_, y + px * s_ + py * c) for (px, py) in pts], "E-REMPLISSAGE", (255, 255, 255))

    def text(self, s, x, y, h, layer="A-TEXTE", rot=0, align=TA.MIDDLE_CENTER, masque=False):
        if masque:
            self.masque(s, x, y, h, rot, align)
        t = self.msp.add_text(s.upper(), height=h, dxfattribs={"layer": layer, "style": "PLAN", "rotation": rot})
        t.set_placement(self.P(x, y), align=align)
        return t

    def titre_local(self, nom, x, y, h=5.0 * K):
        self.text(nom, x, y, h, layer="A-TITRES")
        w = len(nom) * h * 0.5 / self.g
        self.line((x - w / 2, y - h * 1.05 / self.g), (x + w / 2, y - h * 1.05 / self.g), "A-TITRES")   # sous les cédilles

    def titre_vue(self, titre, ech, x, y, h=9 * K):
        """Titre de vue souligné et échelle, aligné à gauche en (x, y) (coordonnées de feuille)."""
        m = self.msp
        t = m.add_text(titre.upper(), height=h, dxfattribs={"layer": "A-TITRES", "style": "PLAN"})
        t.set_placement((x, y), align=TA.LEFT)
        w = _largeur(titre.upper(), h)                       # la largeur réelle de la police (essai du 2026-11-16)
        m.add_line((x, y - 0.55 * h), (x + w, y - 0.55 * h), dxfattribs={"layer": "A-TITRES", "lineweight": 50})  # sous les
        if ech:                                                                                                 # cédilles
            t = m.add_text(ech.upper(), height=4.6 * K, dxfattribs={"layer": "A-TITRES", "style": "PLAN"})
            t.set_placement((x, y - 12 * K), align=TA.LEFT)

    def porte(self, hx, hy, cx, cy, ox_, oy_, layer="A-PORTES", etiquette=None):
        """Battant : charnière (hx, hy), extrémité fermée (cx, cy), extrémité ouverte (ox_, oy_). Arc plein fin."""
        r = math.hypot(cx - hx, cy - hy)
        ux, uy = (ox_ - hx) / r, (oy_ - hy) / r
        nx, ny = -uy, ux
        sgn = 1 if ((cx - hx) * nx + (cy - hy) * ny) > 0 else -1
        e = 1.4 * sgn
        self.poly([(hx, hy), (ox_, oy_), (ox_ + nx * e, oy_ + ny * e), (hx + nx * e, hy + ny * e)], layer)
        a0 = math.degrees(math.atan2(cy - hy, cx - hx))
        a1 = math.degrees(math.atan2(oy_ - hy, ox_ - hx))
        d = (a1 - a0 + 540) % 360 - 180
        s, e2 = (a0, a1) if d > 0 else (a1, a0)
        self.msp.add_arc(self.P(hx, hy), r * self.g, s, e2, dxfattribs={"layer": layer, "lineweight": 13})
        if etiquette:
            tx = cx + (ox_ - hx) * 0.22 + (cx - hx) * 0.05
            ty = cy + (oy_ - hy) * 0.22 + (cy - hy) * 0.05
            self.text(etiquette, tx, ty, 3.2 * K)

    def cote(self, a, b, base, vertical=False, att=None, txt=None):
        """Cote linéaire associative ; le texte donne la valeur réelle en pieds-pouces. Posée à l'enregistrement."""
        def at(v):
            return att(v) if callable(att) else (att if att is not None else 0.0)
        val = txt if txt is not None else fmt(b - a)
        if vertical:
            rec = (self.P(base, (a + b) / 2), self.P(at(a), a), self.P(at(b), b), 90)
        else:
            rec = (self.P((a + b) / 2, base), self.P(a, at(a)), self.P(b, at(b)), 0)
        self.doc._cotes.append(rec + (val,))

    def chaine(self, pts, base, vertical=False, att=None):
        for a, b in zip(pts, pts[1:]):
            self.cote(a, b, base, vertical, att)

    def niveau(self, x0, x1, z, label, cote_txt=None, cote_x=None):
        """Repère de niveau à la façon des élévations de permis : trait mixte et libellé au-dessus."""
        self.line((x0, z), (x1, z), "C-NIVEAUX", linetype="TRAITMIXTE")
        self.text(label, x0 + 2 / self.g, z + 3.6 * K / self.g, 3.3 * K, layer="C-NIVEAUX", align=TA.LEFT)
        if cote_txt:
            self.text(cote_txt, (cote_x if cote_x is not None else x1), z + 3.6 * K / self.g, 3.2 * K, layer="C-NIVEAUX",
                      align=TA.RIGHT)

    def renvoi(self, cible, x, y, lignes, h=3.3 * K, cote="d", pile="auto", masque=False):
        """Note avec ligne de rappel et pointe pleine (style des renvois de permis) ; (x, y) = début du texte."""
        sx = 1 if cote == "d" else -1
        self.line(cible, (x, y), "C-COMPOSITIONS")
        ang = math.atan2(cible[1] - y, cible[0] - x)
        L = 4.5 * K / self.g
        p1 = (cible[0] - L * math.cos(ang - 0.28), cible[1] - L * math.sin(ang - 0.28))
        p2 = (cible[0] - L * math.cos(ang + 0.28), cible[1] - L * math.sin(ang + 0.28))
        self.hatch([cible, p1, p2], "C-COMPOSITIONS")
        al = TA.LEFT if sx > 0 else TA.RIGHT
        w = max(len(s) for s in lignes) * h * 0.5 / self.g
        self.line((x, y), (x + sx * (w + 3 / self.g), y), "C-COMPOSITIONS")
        n = len(lignes)
        dessous = cible[1] < y                     # rappel venant du bas : toutes les lignes au-dessus du trait
        poses = []
        for i, s in enumerate(lignes):
            if pile == "classique":                # 1re ligne au-dessus du trait, les suivantes dessous
                yy = y + h * 0.85 / self.g if i == 0 else y - (h * 1.5 + (i - 1) * h * 1.45) / self.g
            elif dessous:                            # rappel venant du bas : lignes au-dessus du trait
                yy = y + (h * 1.05 + (n - 1 - i) * h * 1.45) / self.g
            else:                                  # rappel venant du haut : lignes sous le trait
                yy = y - (h * 1.5 + i * h * 1.45) / self.g      # accents à 1,2 h : la 1re ligne à 1,5 h sous le trait
            poses.append((s, yy))
        if masque:                                 # tous les masques avant les textes : le masque d'une ligne ne cache
            for (s, yy) in poses:                  # jamais le bas de la ligne du dessus
                self.masque(s, x + sx * 1.5 / self.g, yy, h, 0, al)
        for (s, yy) in poses:
            self.text(s, x + sx * 1.5 / self.g, yy, h, layer="C-COMPOSITIONS", align=al)

    def pente(self, x, y, monte=10, course=12, sens=1, masque=False):
        """Symbole de pente (triangle) : course horizontale, montée verticale. masque=True : un masque blanc sous les deux
        chiffres, pour un symbole posé sur des fermes ou un revêtement tracés avant lui."""
        L = 16 * K / self.g
        self.line((x, y), (x + sens * L, y), "C-COMPOSITIONS")
        self.line((x + sens * L, y), (x + sens * L, y + L * monte / course), "C-COMPOSITIONS")
        self.text(str(course), x + sens * L / 2, y + 3.6 * K / self.g, 3.8 * K, layer="C-COMPOSITIONS", masque=masque)
        self.text(str(monte), x + sens * (L + 4.5 * K / self.g), y + L * monte / course / 2, 3.8 * K, layer="C-COMPOSITIONS",
                  masque=masque)

    def marqueur_coupe(self, x, y, num, feuille_ref, direction=0.0, r=8 * K, vers=None):
        """Repère de coupe : cercle partagé (numéro au-dessus, feuille au-dessous), flèche pleine qui SORT du cercle dans
        le sens du regard (degrés), sans recouvrir le texte, et court trait de coupe épais vers le bâtiment (vers, degrés)."""
        from shapely.geometry import Polygon as _Pg, Point as _Pt
        rr = r / self.g
        a = math.radians(direction)
        tri = _Pg([(x + 1.85 * rr * math.cos(a), y + 1.85 * rr * math.sin(a)),
                   (x + rr * math.cos(a + 1.05), y + rr * math.sin(a + 1.05)),
                   (x + rr * math.cos(a - 1.05), y + rr * math.sin(a - 1.05))])
        fleche_ = tri.difference(_Pt(x, y).buffer(rr, 64))
        if hasattr(fleche_, "geoms"):
            fleche_ = max(fleche_.geoms, key=lambda g: g.area)
        if not fleche_.is_empty:
            pts = list(fleche_.exterior.coords)[:-1]
            self.hatch(pts, "A-REPERES")
            self.poly(pts, "A-REPERES")
        if vers is not None:                                   # trait de coupe (trait fort) depuis le bord du cercle
            v = math.radians(vers)
            L = 16 * K / self.g
            self.line((x + rr * math.cos(v), y + rr * math.sin(v)), (x + (rr + L) * math.cos(v), y + (rr + L) * math.sin(v)),
                      "A-REPERES", lineweight=70)
        self.msp.add_circle(self.P(x, y), r, dxfattribs={"layer": "A-REPERES", "lineweight": 35})
        self.line((x - rr, y), (x + rr, y), "A-REPERES")
        self.text(str(num), x, y + rr * 0.48, min(4.6 * K, 0.56 * r), layer="A-REPERES")
        self.text(feuille_ref, x, y - rr * 0.47, min(2.9 * K, 0.34 * r), layer="A-REPERES")

    def coupe(self, p1, p2, num, feuille_ref, direction):
        """Les deux repères d'une même coupe, chacun avec son trait de coupe tourné vers l'autre."""
        ang = math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0]))
        self.marqueur_coupe(p1[0], p1[1], num, feuille_ref, direction, vers=ang)
        self.marqueur_coupe(p2[0], p2[1], num, feuille_ref, direction, vers=ang + 180)

    def axe(self, x0, y0, x1, y1, nom, r=6.4 * K):
        """Axe de la grille : trait mixte fin depuis (x0, y0) jusqu'à la bulle centrée en (x1, y1)."""
        from shapely.geometry import LineString
        L = math.hypot(x1 - x0, y1 - y0)
        rr = r / self.g
        xe, ye = x1 - (x1 - x0) / L * rr, y1 - (y1 - y0) / L * rr
        self.line((x0, y0), (xe, ye), "A-AXES", linetype="TRAITMIXTE")
        self.msp.add_circle(self.P(x1, y1), r, dxfattribs={"layer": "A-AXES", "lineweight": 35})
        self.text(nom, x1, y1, 4.6 * K, layer="A-AXES")
        self.doc._obstacles.append(LineString([self.P(x0, y0), self.P(xe, ye)]))

    def grille(self, axes_x, axes_y, xmin, xmax, ymin, ymax, bx=(), by=()):
        """Grille d'axes en plan : bulles aux deux bouts (bx = ordonnées des bulles des axes x, by = abscisses des bulles
        des axes y). Les traits vont de la bulle à la face du bâtiment."""
        for (nom, x) in axes_x:
            for yb in bx:
                self.axe(x, ymax if yb > ymax else ymin, x, yb, nom)
        for (nom, y) in axes_y:
            for xb in by:
                self.axe(xmax if xb > xmax else xmin, y, xb, y, nom)

    def repere(self, x, y, tag, h=3.0 * K, layer="A-TEXTE", masque=False):
        """Repère d'ouverture encadré (renvoie au tableau des ouvertures)."""
        w = (_largeur(tag, h) / 2 + 1.4 * K) / self.g
        hh = (h / 2 + 1.3 * K) / self.g
        if masque:
            self.hatch([(x - w, y - hh), (x + w, y - hh), (x + w, y + hh), (x - w, y + hh)], "E-REMPLISSAGE", (255, 255, 255))
        self.rect(x - w, x + w, y - hh, y + hh, layer)
        self.text(tag, x, y, h, layer=layer)

    def hexagone(self, x, y, tag, r=5.6 * K):
        """Étiquette de type de mur (hexagone) renvoyant aux compositions."""
        rr = r / self.g
        self.poly([(x + rr * math.cos(math.radians(30 + 60 * i)), y + rr * math.sin(math.radians(30 + 60 * i))) for i in range(6)],
                  "A-REPERES")
        self.text(tag, x, y, 3.4 * K, layer="A-REPERES")

    def detecteur(self, x, y):
        self.msp.add_circle(self.P(x, y), 3.0 * K, dxfattribs={"layer": "A-MOBILIER"})
        d = 1.1 * K / self.g
        self.hatch([(x - d, y - d), (x + d, y - d), (x + d, y + d), (x - d, y + d)], "A-MOBILIER")
        self.text("DÉTECT.", x, y + 9.5 * K / self.g, 2.8 * K)
        self.text("FUMÉE/CO", x, y + 5.6 * K / self.g, 2.8 * K)


def fmt(v):
    """Pieds-pouces au 1/16" près, fraction réduite : 11'-0 3/4"."""
    from fractions import Fraction
    n16 = int(round(abs(v) * 16))
    pi, r = divmod(n16, 192)
    po, f16 = divmod(r, 16)
    fr = f" {Fraction(f16, 16).numerator}/{Fraction(f16, 16).denominator}" if f16 else ""
    return f"{pi}'-{po}{fr}\""


def fmt_z(z):
    return ("+" if z >= 0 else "-") + fmt(z)


# ====================================================================== cartouche et blocs
def _T(msp, s, x, y, h, layer="A-CARTOUCHE", al=TA.LEFT):
    t = msp.add_text(s.upper(), height=h, dxfattribs={"layer": layer, "style": "PLAN"})
    t.set_placement((x, y), align=al)


def _L(msp, a, b, layer="A-CARTOUCHE-FIN", **kw):
    msp.add_line(a, b, dxfattribs={"layer": layer, **kw})


def _B(msp, x0, y0, x1, y1, layer="A-CARTOUCHE-FIN"):
    msp.add_lwpolyline([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], close=True, dxfattribs={"layer": layer})


def bloc_superficies(lignes):
    def dessin(msp, x0, x1, y):
        h = (14 + 10 * len(lignes)) * K
        _B(msp, x0, y - h, x1, y, "A-CARTOUCHE")
        _T(msp, "SUPERFICIES", (x0 + x1) / 2, y - 7 * K, 4.6 * K, al=TA.MIDDLE_CENTER)
        _L(msp, (x0, y - 12 * K), (x1, y - 12 * K))
        for i, (a, b) in enumerate(lignes):
            _T(msp, a, x0 + 4 * K, y - 20 * K - 10 * K * i, 4.2 * K)
            _T(msp, b, x1 - 4 * K, y - 20 * K - 10 * K * i, 4.2 * K, al=TA.RIGHT)
        return y - h
    return dessin


def bloc_notes(lignes, titre=None, h=3.5 * K, encadre=False):
    def dessin(msp, x0, x1, y):
        hh = (8 + (10 if titre else 0)) * K + len(lignes) * h * 1.6
        if encadre:
            _B(msp, x0 + 6 * K, y - hh, x1 - 6 * K, y)
        yy = y - 7 * K
        if titre:
            _T(msp, titre, x0 + 8 * K, yy - 1 * K, 4.2 * K)
            yy -= 11 * K
        for s in lignes:
            _T(msp, s, x0 + 8 * K, yy, h)
            yy -= h * 1.6
        return y - hh
    return dessin


def bloc_legende_structure():
    def dessin(msp, x0, x1, y):
        h = 76 * K
        bx0, bx1 = x0 + 6 * K, x1 - 6 * K
        _B(msp, bx0, y - h, bx1, y)
        _T(msp, "LÉGENDE DE STRUCTURE", (bx0 + bx1) / 2, y - 6 * K, 4.0 * K, al=TA.MIDDLE_CENTER)
        _L(msp, (bx0, y - 10.5 * K), (bx1, y - 10.5 * K))
        xs = bx0 + 26 * K
        _L(msp, (xs, y - 10.5 * K), (xs, y - h))
        _T(msp, "SYMBOLE", bx0 + 13 * K, y - 15 * K, 2.9 * K, al=TA.MIDDLE_CENTER)
        _T(msp, "DÉSIGNATION", xs + 4 * K, y - 15 * K, 2.9 * K)
        _L(msp, (bx0, y - 19 * K), (bx1, y - 19 * K))
        cx = bx0 + 13 * K
        yy = y - 34 * K
        pts = [(cx - 2.6 * K, yy - 8 * K), (cx + 2.6 * K, yy - 8 * K), (cx + 2.6 * K, yy + 8 * K), (cx - 2.6 * K, yy + 8 * K)]
        msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "A-CARTOUCHE-FIN"})
        hh = msp.add_hatch(dxfattribs={"layer": "A-CARTOUCHE-FIN"}); hh.set_pattern_fill("ANSI37", scale=9)
        hh.paths.add_polyline_path(pts, is_closed=True)
        _T(msp, "MUR PORTEUR", xs + 4 * K, yy + 3 * K, 3.3 * K); _T(msp, "2\"X6\" @ 16\" C/C", xs + 4 * K, yy - 3.5 * K, 3.3 * K)
        yy = y - 53 * K
        _L(msp, (cx - 2.6 * K, yy - 7 * K), (cx - 2.6 * K, yy + 7 * K), "A-CARTOUCHE"); _L(msp, (cx + 2.6 * K, yy - 7 * K), (cx + 2.6 * K, yy + 7 * K), "A-CARTOUCHE")
        hh = msp.add_hatch(dxfattribs={"layer": "A-CARTOUCHE"}); hh.set_solid_fill()
        hh.paths.add_polyline_path([(cx - 2.6 * K, yy - 1.8 * K), (cx + 2.6 * K, yy - 1.8 * K), (cx + 2.6 * K, yy + 1.8 * K), (cx - 2.6 * K, yy + 1.8 * K)], is_closed=True)
        _T(msp, "POTEAU DANS", xs + 4 * K, yy + 3 * K, 3.3 * K); _T(msp, "LE MUR", xs + 4 * K, yy - 3.5 * K, 3.3 * K)
        yy = y - 68 * K
        msp.add_line((cx, yy - 6 * K), (cx, yy + 6 * K), dxfattribs={"layer": "S-POUTRES", "linetype": "TRAITMIXTE"})
        _T(msp, "POUTRE", xs + 4 * K, yy + 3 * K, 3.3 * K); _T(msp, "STRUCTURALE", xs + 4 * K, yy - 3.5 * K, 3.3 * K)
        return y - h
    return dessin


def bloc_diagramme_coupes():
    def dessin(msp, x0, x1, y):
        h = 38 * K
        bx0, bx1 = x0 + 6 * K, x1 - 6 * K
        _B(msp, bx0, y - h, bx1, y)
        _T(msp, "DIAGRAMME DES COUPES", (bx0 + bx1) / 2, y - 5.5 * K, 3.3 * K, al=TA.MIDDLE_CENTER)
        _L(msp, (bx0, y - 9.5 * K), (bx1, y - 9.5 * K))
        f = Feuille(msp.doc)
        f.marqueur_coupe(bx0 + 15 * K, y - 24 * K, "1", "A-301", 90, r=6.5 * K)
        for i, s in enumerate(["FLÈCHE : SENS DU REGARD", "HAUT : NUMÉRO DE COUPE", "BAS : FEUILLE OÙ LA", "COUPE SE TROUVE"]):
            _T(msp, s, bx0 + 29 * K, y - 15.5 * K - 6.2 * K * i, 2.9 * K)
        return y - h
    return dessin


def bloc_legende_niveaux(lignes):
    """lignes : (texte du niveau, (motif, échelle) ou None)."""
    def dessin(msp, x0, x1, y):
        h = (20 + 12 * len(lignes)) * K
        bx0, bx1 = x0 + 6 * K, x1 - 6 * K
        _B(msp, bx0, y - h, bx1, y)
        _T(msp, "LÉGENDE DES NIVEAUX", (bx0 + bx1) / 2, y - 6 * K, 3.8 * K, al=TA.MIDDLE_CENTER)
        _L(msp, (bx0, y - 10.5 * K), (bx1, y - 10.5 * K))
        xm = (bx0 + bx1) / 2 + 12 * K
        _L(msp, (xm, y - 10.5 * K), (xm, y - h))
        _T(msp, "NIVEAU", bx0 + 3 * K, y - 16 * K, 2.9 * K); _T(msp, "SYMBOLE", xm + 3 * K, y - 16 * K, 2.9 * K)
        for i, (t, pat) in enumerate(lignes):
            y0 = y - 20 * K - 12 * K * i
            _L(msp, (bx0, y0), (bx1, y0))
            _T(msp, t, bx0 + 3 * K, y0 - 7.5 * K, 3.3 * K)
            if pat:
                pts = [(xm + 1 * K, y0 - 11 * K), (bx1 - 1 * K, y0 - 11 * K), (bx1 - 1 * K, y0 - 1 * K), (xm + 1 * K, y0 - 1 * K)]
                hh = msp.add_hatch(dxfattribs={"layer": "S-BETON"}); hh.set_pattern_fill(pat[0], scale=pat[1])
                hh.paths.add_polyline_path(pts, is_closed=True)
        return y - h
    return dessin


def cadre(f, dessin, numero, feuille, echelle, blocs=()):
    """Cadre épais de la zone de dessin et cartouche en colonne (blocs de légende placés du haut vers le bas)."""
    msp = f.msp
    msp.add_lwpolyline([(MARGE, MARGE), (DX1, MARGE), (DX1, H - MARGE), (MARGE, H - MARGE)], close=True,
                       dxfattribs={"layer": "A-CADRE"})
    msp.add_lwpolyline([(CX0, MARGE), (W - MARGE, MARGE), (W - MARGE, H - MARGE), (CX0, H - MARGE)], close=True,
                       dxfattribs={"layer": "A-CADRE"})
    x0, x1 = CX0, W - MARGE
    y = MARGE
    hb = 30 * K                                            # échelle | feuille
    _L(msp, (x0, y + hb), (x1, y + hb), "A-CARTOUCHE")
    xm = x0 + (x1 - x0) * 0.55
    _L(msp, (xm, y), (xm, y + hb), "A-CARTOUCHE")
    _T(msp, "ÉCHELLE :", x0 + 3 * K, y + hb - 6 * K, 3.1 * K)
    for i, s in enumerate(echelle.split("|")):
        _T(msp, s, x0 + 5 * K, y + 12 * K - 7 * K * i, 4.4 * K)
    _T(msp, "FEUILLE :", xm + 3 * K, y + hb - 6 * K, 3.1 * K)
    _T(msp, numero, x1 - 4 * K, y + 9 * K, 9.5 * K, al=TA.RIGHT)
    _T(msp, feuille, xm + 3 * K, y + 3 * K, 2.8 * K)
    y += hb
    hd = 16 * K                                            # date
    _L(msp, (x0, y + hd), (x1, y + hd), "A-CARTOUCHE")
    _T(msp, "DATE :", x0 + 3 * K, y + hd - 5.5 * K, 3.1 * K)
    _T(msp, DATE, x0 + 22 * K, y + 4 * K, 4.8 * K)
    y += hd
    hs = 26 * K                                            # dessin
    _L(msp, (x0, y + hs), (x1, y + hs), "A-CARTOUCHE")
    _T(msp, "DESSIN :", x0 + 3 * K, y + hs - 5.5 * K, 3.1 * K)
    for i, s in enumerate(dessin):
        _T(msp, s, x0 + 6 * K, y + hs - 14 * K - 7.5 * K * i, 6.0 * K if len(dessin) == 1 else 5.2 * K)
    y += hs
    hr = 34 * K                                            # révisions
    rows = 4
    for i in range(rows + 1):
        _L(msp, (x0, y + hr * i / rows), (x1, y + hr * i / rows), "A-CARTOUCHE" if i in (0, rows) else "A-CARTOUCHE-FIN")
    xa, xb = x0 + 92 * K, x0 + 106 * K
    _L(msp, (xa, y), (xa, y + hr)); _L(msp, (xb, y), (xb, y + hr))
    _T(msp, "RÉVISION", x0 + 3 * K, y + hr - 6 * K, 3.0 * K); _T(msp, "NO", xa + 3 * K, y + hr - 6 * K, 3.0 * K)
    _T(msp, "DATE", xb + 3 * K, y + hr - 6 * K, 3.0 * K)
    for j, (no, txt, dt) in enumerate(REVISIONS):
        yy = y + hr - hr / rows * (j + 1) - 6 * K
        _T(msp, txt, x0 + 3 * K, yy, 3.1 * K); _T(msp, no, xa + 5 * K, yy, 3.1 * K); _T(msp, dt, xb + 2 * K, yy, 2.9 * K)
    y += hr
    hp = 48 * K                                            # projet
    _L(msp, (x0, y + hp), (x1, y + hp), "A-CARTOUCHE")
    _T(msp, "PROJET :", x0 + 3 * K, y + hp - 5.5 * K, 3.1 * K)
    for i, s in enumerate(PROJET):
        _T(msp, s, x0 + 8 * K, y + hp - 14 * K - 8 * K * i, 5.0 * K)
    y += hp
    hm = 24 * K                                            # mention
    _L(msp, (x0, y + hm), (x1, y + hm), "A-CARTOUCHE")
    for i, s in enumerate(MENTION):
        _T(msp, s, x0 + 5 * K, y + hm - 7 * K - 6 * K * i, 3.5 * K)
    y += hm
    hc = 24 * K                                            # sceau : aucun (document non scellé)
    _L(msp, (x0, y + hc), (x1, y + hc), "A-CARTOUCHE")
    _T(msp, "SCEAU :", x0 + 3 * K, y + hc - 5.5 * K, 3.1 * K)
    _T(msp, SCEAU[0], (x0 + x1) / 2, y + hc - 8 * K, 5.4 * K, al=TA.MIDDLE_CENTER)
    for i, s in enumerate(SCEAU[1:]):
        _T(msp, s, (x0 + x1) / 2, y + hc - 15 * K - 4.6 * K * i, 2.9 * K, al=TA.MIDDLE_CENTER)
    y += hc
    hn = 46 * K                                            # dessiné par
    _L(msp, (x0, y + hn), (x1, y + hn), "A-CARTOUCHE")
    _T(msp, "DESSINÉ PAR :", x0 + 3 * K, y + hn - 5.5 * K, 3.1 * K)
    _T(msp, DESSINATEUR[0], (x0 + x1) / 2, y + hn - 21 * K, 8.6 * K, al=TA.MIDDLE_CENTER)
    _L(msp, (x0 + 10 * K, y + hn - 27.5 * K), (x1 - 10 * K, y + hn - 27.5 * K), "A-CARTOUCHE")
    _T(msp, DESSINATEUR[1], (x0 + x1) / 2, y + hn - 34 * K, 4.4 * K, al=TA.MIDDLE_CENTER)
    _T(msp, DESSINATEUR[2], (x0 + x1) / 2, y + hn - 41 * K, 2.9 * K, al=TA.MIDDLE_CENTER)
    y += hn
    yt = H - MARGE
    for i, b in enumerate(blocs):
        yt = b(msp, x0, x1, yt) - (6 * K if i < len(blocs) - 1 else 0)
    return y, yt


def echelle_graphique(f, x, y, pieds=(0, 4, 8, 16), g=1.0):
    """Échelle graphique en pieds, posée en coordonnées de feuille (x, y = coin gauche), pour une vue à l'échelle g."""
    m = f.msp
    hh = 2.2 * K
    for i, (a, b) in enumerate(zip(pieds, pieds[1:])):
        x0, x1 = x + a * 12 * g, x + b * 12 * g
        m.add_lwpolyline([(x0, y), (x1, y), (x1, y + hh), (x0, y + hh)], close=True, dxfattribs={"layer": "A-TITRES"})
        if i % 2 == 0:
            hz = m.add_hatch(dxfattribs={"layer": "A-TITRES"}); hz.set_solid_fill(); hz.rgb = NOIR
            hz.paths.add_polyline_path([(x0, y), (x1, y), (x1, y + hh), (x0, y + hh)], is_closed=True)
    for p in pieds:
        t = m.add_text(f"{p}'" if p else "0", height=2.8 * K, dxfattribs={"layer": "A-TITRES", "style": "PLAN"})
        t.set_placement((x + p * 12 * g, y + hh + 2.2 * K), align=TA.BOTTOM_CENTER)


def nord(f, x, y):
    m = f.msp
    m.add_circle((x, y), 16 * K, dxfattribs={"layer": "A-TITRES"})
    pts = [(x, y + 22 * K), (x - 6.5 * K, y - 9 * K), (x, y - 3.5 * K), (x + 6.5 * K, y - 9 * K)]
    m.add_lwpolyline(pts, close=True, dxfattribs={"layer": "A-TITRES"})
    h = m.add_hatch(dxfattribs={"layer": "A-TITRES"}); h.set_solid_fill(); h.rgb = NOIR
    h.paths.add_polyline_path(pts[:3], is_closed=True)
    t = m.add_text("N", height=7.5 * K, dxfattribs={"layer": "A-TITRES", "style": "PLAN"})
    t.set_placement((x, y + 29 * K), align=TA.MIDDLE_CENTER)


def fleche(f, a, b, layer="A-TOIT-PROJ"):
    f.line(a, b, layer)
    for (p_, q_) in ((a, b), (b, a)):
        ang = math.atan2(q_[1] - p_[1], q_[0] - p_[0])
        L = 7 * K / f.g
        l1 = (p_[0] + L * math.cos(ang + 0.22), p_[1] + L * math.sin(ang + 0.22))
        l2 = (p_[0] + L * math.cos(ang - 0.22), p_[1] + L * math.sin(ang - 0.22))
        f.hatch([p_, l1, l2], layer)


def _largeur(s, h):
    from ezdxf.fonts import fonts
    try:
        return fonts.make_font(POLICE, cap_height=h).text_width(s)
    except Exception:
        return len(s) * h * 0.62


def _traits_feuille(msp, durs=None):
    """Traits et textes déjà tracés sur la feuille (hors masques, images et cadres de présentation) : les obstacles
    que le texte d'une cote doit éviter. Les motifs de hachure (béton, remblai, isolant) en font partie."""
    from shapely.geometry import LineString, Point, Polygon
    from ezdxf import disassemble
    out = []

    def une(e):
        t = e.dxftype()
        if e.dxf.get("layer", "0") in ("E-REMPLISSAGE", "A-IMAGES", "FENETRES-PRES"):
            return
        try:
            if t == "LINE":
                g = LineString([(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)])
                if g.length > 0:
                    out.append(g)
            elif t in ("LWPOLYLINE", "POLYLINE", "ARC", "CIRCLE", "ELLIPSE", "SPLINE"):
                pts = [(v.x, v.y) for v in disassemble.make_primitive(e, max_flattening_distance=0.5).vertices()]
                if len(pts) > 1:
                    out.append(LineString(pts))
                    if durs is not None and t == "CIRCLE":
                        durs.append(Polygon(pts).buffer(0.5) if len(pts) > 2 else LineString(pts))
            elif t == "HATCH" and e.has_pattern_fill:
                from ezdxf.render import hatching
                for a, b in hatching.hatch_entity(e):
                    if abs(a.x - b.x) + abs(a.y - b.y) > 1e-6:
                        out.append(LineString([(a.x, a.y), (b.x, b.y)]))
                    else:
                        out.append(Point(a.x, a.y))
            elif t in ("TEXT", "MTEXT"):
                pts = [(v.x, v.y) for v in disassemble.make_primitive(e).vertices()]
                if len(pts) >= 4:
                    p = Polygon(pts)
                    if p.is_valid and p.area > 0:
                        out.append(p)
                        if durs is not None:
                            durs.append(p.buffer(0.5))
        except Exception:
            pass

    for e in msp:
        if e.dxftype() == "INSERT":
            try:
                for v in e.virtual_entities():
                    une(v)
            except Exception:
                pass
        elif e.dxftype() != "DIMENSION":
            une(e)
    return out


def poser_cotes(doc):
    """Pose les cotes différées. Le texte d'une cote reste au milieu de sa ligne s'il n'y touche rien. Sinon, il glisse
    le long de sa ligne, entre ses attaches ; une cote trop courte le met dehors, sur sa ligne, d'un côté ou de l'autre ;
    à défaut, au-dessus ou au-dessous de sa ligne, hors de ses attaches. Il évite les attaches et les lignes des autres
    cotes, les axes, les textes des cotes déjà posées, et tout ce qui est tracé sur la feuille (traits, motifs, textes)."""
    from shapely.geometry import LineString, box as sbox
    from shapely.strtree import STRtree
    recs = getattr(doc, "_cotes", [])
    if not recs:
        return
    msp = doc.modelspace()
    h, gap, exe, asz = 6.0 * K, 1.6 * K, 3.0 * K, 3.0 * K      # dimtxt, dimgap, dimexe, dimasz de COTE64
    durs = []                                          # textes et cercles : jamais sous un masque de cote
    dessin = _traits_feuille(msp, durs)
    arbre = STRtree(dessin) if dessin else None
    attaches = []                                      # attaches des cotes : jamais sous un texte, même masqué
    reperes = list(getattr(doc, "_obstacles", []))     # axes, lignes de niveau : évités, sinon coupés par un masque
    lignes = []
    for (b, p1, p2, ang, _v) in recs:
        for p in (p1, p2):
            if ang == 0:
                s_ = 1 if b[1] >= p[1] else -1
                attaches.append(LineString([(p[0], p[1]), (p[0], b[1] + s_ * exe)]))
            else:
                s_ = 1 if b[0] >= p[0] else -1
                attaches.append(LineString([(p[0], p[1]), (b[0] + s_ * exe, p[1])]))
        if ang == 0:
            lignes.append(LineString([(p1[0], b[1]), (p2[0], b[1])]))
        else:
            lignes.append(LineString([(b[0], p1[1]), (b[0], p2[1])]))
    poses = []
    for i, (b, p1, p2, ang, val) in enumerate(recs):
        w = _largeur(val, h) / 2 + gap
        if ang == 0:
            lo, hi, yb = min(p1[0], p2[0]), max(p1[0], p2[0]), b[1]
            s_ext = 1 if b[1] >= p1[1] else -1
            boite = lambda c, dz=0.0: sbox(c - w, yb + dz - h / 2 - gap / 2, c + w, yb + dz + h / 2 + gap / 2)
        else:
            lo, hi, yb = min(p1[1], p2[1]), max(p1[1], p2[1]), b[0]
            s_ext = 1 if b[0] >= p1[0] else -1
            boite = lambda c, dz=0.0: sbox(yb + dz - h / 2 - gap / 2, c - w, yb + dz + h / 2 + gap / 2, c + w)
        mid = (lo + hi) / 2
        propres = {(round(p1[0], 3), round(p1[1], 3)), (round(p2[0], 3), round(p2[1], 3))}
        autres = [g for g in attaches if (round(g.coords[0][0], 3), round(g.coords[0][1], 3)) not in propres]
        autres_r = [g for g in reperes if (round(g.coords[0][0], 3), round(g.coords[0][1], 3)) not in propres]
        voisines = [g for j, g in enumerate(lignes) if j != i]

        def libre(bx, avec_propres=False, dessin_aussi=True):
            for g in (attaches if avec_propres else autres):
                if g.intersects(bx):
                    return False
            if dessin_aussi and any(g.intersects(bx) for g in (reperes if avec_propres else autres_r)):
                return False
            if any(g.intersects(bx) for g in voisines) or any(g.intersects(bx) for g in poses):
                return False
            if dessin_aussi and arbre is not None and any(dessin[k].intersects(bx) for k in arbre.query(bx)):
                return False
            if not dessin_aussi and any(g.intersects(bx) for g in durs):
                return False
            return True

        def voisine_au_bout(cote_):
            """Une autre cote sur la même ligne touche-t-elle ce bout (« lo » ou « hi ») ou chevauche-t-elle la cote ?"""
            for j, (bj, q1, q2, angj, _vj) in enumerate(recs):
                if j == i or angj != ang:
                    continue
                if ang == 0:
                    if abs(bj[1] - yb) > 0.01:
                        continue
                    lj, hj = min(q1[0], q2[0]), max(q1[0], q2[0])
                else:
                    if abs(bj[0] - yb) > 0.01:
                        continue
                    lj, hj = min(q1[1], q2[1]), max(q1[1], q2[1])
                if (cote_ == "lo" and lj < lo + 0.01 and hj > lo - 0.01) or (cote_ == "hi" and hj > hi - 0.01 and lj < hi + 0.01):
                    return True
            return False

        choix, dz = None, 0.0
        # ezdxf juge un texte « large » à len(texte) x hauteur + 2 flèches, et le déplace alors lui-même au-dessus de la
        # ligne, sans voir ce qui s'y trouve. Un texte qui tient vraiment (largeur réelle de la police, écarts et traits
        # obliques compris) reçoit donc sa position explicite.
        large_ezdxf = len(val) * h + 2 * asz > (hi - lo)
        tient = hi - lo >= 2 * w + asz
        if tient and libre(boite(mid)):
            choix = mid
        if choix is None and tient:                   # glisser le long de la ligne, entre ses attaches
            pas = 0.5 * K
            for k in range(1, 200):
                for c in (mid + k * pas, mid - k * pas):
                    if lo + w + asz / 2 <= c <= hi - w - asz / 2 and libre(boite(c)):
                        choix = c
                        break
                if choix is not None or k * pas > (hi - lo) / 2:
                    break
        pas = 0.5 * K

        def dehors(k_min, k_max):
            """Dehors, sur sa ligne, au bout LIBRE de sa chaîne (au bout d'une voisine, le texte se lirait pour elle)."""
            for cote_ in ("hi", "lo"):
                if voisine_au_bout(cote_):
                    continue
                for k in range(k_min, k_max + 1):
                    c = hi + w + 1.5 * K + k * pas if cote_ == "hi" else lo - w - 1.5 * K - k * pas
                    if libre(boite(c)):
                        return c
            return None

        if choix is None:                             # cote trop courte : dehors, tout près de son bout libre
            choix = dehors(0, int(0.5 * w / pas))
        dd = exe + h / 2 + gap + 1.0                  # à côté de sa ligne, hors de ses attaches
        if choix is None:                             # au-dessus ou au-dessous, sans s'éloigner de son segment
            for sgn in (s_ext, -s_ext):
                for k in range(0, int(0.5 * w / pas) + 1):
                    for c in ((mid,) if k == 0 else (mid + k * pas, mid - k * pas)):
                        if libre(boite(c, sgn * dd), avec_propres=True):
                            choix, dz = c, sgn * dd
                            break
                    if choix is not None:
                        break
                if choix is not None:
                    break
        masque = False
        if choix is None:                             # rien de libre près de son segment : un masque blanc sous le texte
            for sgn in (s_ext, -s_ext):               # (il ne cache que le dessin, jamais une autre cote)
                for k in range(0, int(0.5 * w / pas) + 1):
                    for c in ((mid,) if k == 0 else (mid + k * pas, mid - k * pas)):
                        if libre(boite(c, sgn * dd).buffer(1.5, join_style=2), avec_propres=True, dessin_aussi=False):
                            choix, dz, masque = c, sgn * dd, True
                            break
                    if choix is not None:
                        break
                if choix is not None:
                    break
        if choix is None:                             # sinon, dehors un peu plus loin sur sa ligne
            choix = dehors(int(0.5 * w / pas) + 1, int(2 * w / pas))
        if choix is None:                             # rien de possible : le milieu, que le contrôle signalera
            choix = mid
        poses.append(boite(choix, dz))
        if masque:
            bx = boite(choix, dz).buffer(1.5, join_style=2)       # le dessin s'arrête à distance du texte
            x0_, y0_, x1_, y1_ = bx.bounds
            hm = msp.add_hatch(dxfattribs={"layer": "E-REMPLISSAGE"})
            hm.rgb = (255, 255, 255)
            hm.set_solid_fill()
            hm.paths.add_polyline_path([(x0_, y0_), (x1_, y0_), (x1_, y1_), (x0_, y1_)], is_closed=True)
        if choix == mid and dz == 0.0 and not large_ezdxf:
            loc = None
        else:
            loc = (choix, yb + dz) if ang == 0 else (yb + dz, choix)
        d = msp.add_linear_dim(base=b, p1=p1, p2=p2, angle=ang, location=loc, text=val, dimstyle="COTE64",
                               dxfattribs={"layer": "A-COTES"})
        d.render()
    doc._cotes = []


def presentation(doc, nom):
    """Présentation (espace papier) 22 x 17 po : une fenêtre verrouillée à l'échelle exacte 1:64 (3/16" = 1'-0") sur la
    feuille dessinée en espace objet, posée sur le calque FENETRES-PRES (non imprimé). On imprime à 1:1 depuis l'onglet."""
    import os
    if "FENETRES-PRES" not in doc.layers:
        l = doc.layers.add("FENETRES-PRES")
        l.color = 8
        l.dxf.plot = 0
        l.description = "Cadres des fenêtres de présentation (non imprimés)"
    lay = doc.layouts.new(nom)
    lay.page_setup(size=(22, 17), margins=(0, 0, 0, 0), units="inch")
    vp = lay.add_viewport(center=(11, 8.5), size=(22, 17), view_center_point=(W / 2, H / 2), view_height=H,
                          dxfattribs={"layer": "FENETRES-PRES"})
    vp.dxf.flags = (vp.dxf.get("flags", 0) | 0x4000 | 0x8000) & ~0x20000     # verrouillée, toujours active
    if "Layout1" in doc.layouts.names():
        doc.layouts.delete("Layout1")
    doc.header["$TILEMODE"] = 0
    doc.header["$PSLTSCALE"] = 0


def sauver(doc, chemin):
    import os
    poser_cotes(doc)
    msp = doc.modelspace()
    doc.header["$EXTMIN"] = (0, 0, 0)
    doc.header["$EXTMAX"] = (W, H, 0)
    try:
        presentation(doc, os.path.basename(chemin)[:5])
    except Exception as e:
        print("présentation non créée :", e)
    doc.saveas(chemin)
    aud = ezdxf.readfile(chemin).audit()
    return len(aud.errors), len(aud.fixes)


def _config():
    from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy, LineweightPolicy
    return Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.COLOR,
                         lineweight_policy=LineweightPolicy.ABSOLUTE, lineweight_scaling=0.9, min_lineweight=0.12)


def rendu(chemin_dxf, png=None, pdf=None, svg=None, dpi=110):
    """Rendu de la feuille : PNG et PDF par Matplotlib, SVG par le moteur SVG d'ezdxf."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from ezdxf.addons.drawing import RenderContext, Frontend
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    import os
    chemin_dxf, png, pdf, svg = [os.path.abspath(p) if p else p for p in (chemin_dxf, png, pdf, svg)]
    cwd = os.getcwd()
    os.chdir(os.path.dirname(chemin_dxf))          # les images (IMAGEDEF) sont référencées par nom de fichier relatif
    doc = ezdxf.readfile(chemin_dxf)
    msp = doc.modelspace()
    try:
        _rendu(doc, msp, png, pdf, svg, dpi, plt=None)
    finally:
        os.chdir(cwd)


def papier(doc):
    """Tracé « papier » : tous les calques en noir (ACI 7), sauf les masques blancs des élévations."""
    for l in doc.layers:
        if l.dxf.name != "E-REMPLISSAGE":
            l.color = 7
            try:
                del l.rgb
            except Exception:
                l.dxf.discard("true_color")
    for b in doc.blocks:                      # cotes (ACI 4 à l'écran) : noires sur papier
        if b.name.upper().startswith("*D"):
            for e in b:
                e.dxf.color = 7
                e.dxf.discard("true_color")


def _rendu(doc, msp, png, pdf, svg, dpi, plt=None):
    if svg:                                    # écran : couleurs des calques (la page web bascule papier / écran CAO)
        from ezdxf.addons.drawing import svg as svgb, layout, RenderContext as _RC, Frontend as _FE
        be = svgb.SVGBackend()
        _FE(_RC(doc), be, config=_config()).draw_layout(msp)
        page = layout.Page(22 * 50, 17 * 50, layout.Units.mm, margins=layout.Margins.all(0))
        open(svg, "w", encoding="utf-8").write(be.get_string(page, settings=layout.Settings(fit_page=True)))
        svg = None
    papier(doc)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from ezdxf.addons.drawing import RenderContext, Frontend
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    if png or pdf:
        fig = plt.figure(figsize=(22, 17))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_axis_off()
        Frontend(RenderContext(doc), MatplotlibBackend(ax), config=_config()).draw_layout(msp, finalize=True)
        ax.set_xlim(0, W); ax.set_ylim(0, H); ax.set_aspect("equal")
        fig.set_size_inches(22, 17)
        if png:
            fig.savefig(png, dpi=dpi, facecolor="white")
        if pdf:
            fig.savefig(pdf, facecolor="white")
        plt.close(fig)
    if svg:
        from ezdxf.addons.drawing import svg as svgb, layout
        be = svgb.SVGBackend()
        Frontend(RenderContext(doc), be, config=_config()).draw_layout(msp)
        page = layout.Page(22 * 50, 17 * 50, layout.Units.mm, margins=layout.Margins.all(0))
        s = be.get_string(page, settings=layout.Settings(fit_page=True))
        open(svg, "w", encoding="utf-8").write(s)
