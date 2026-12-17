#!/usr/bin/env python3
"""Contrôles automatiques d'une feuille DXF.

1. Texte posé sur un trait : aucun trait VISIBLE ne s'approche de l'encre d'un texte (le contour réel de ses lettres,
   accents et cédilles compris) à moins de 12 % de sa hauteur, quel que soit son calque : lignes, polylignes, arcs,
   cercles, lignes des cotes et des blocs, lignes des motifs de hachure (béton, isolant, remblai), contours des aplats
   foncés (pointes de flèche). Les traits de sa propre cote ou de son propre bloc ne comptent que s'ils touchent l'encre.
   De 12 à 25 % de sa hauteur, le trait est signalé « à la limite » : il paraît coller au texte à l'impression.
   Un trait est caché, et ne compte pas, là où un masque blanc (HATCH plein blanc) tracé APRÈS lui et AVANT le texte le
   recouvre : c'est l'ordre de tracé du rendu (ordre des entités, sans table de tri).
2. Texte caché : un masque blanc tracé APRÈS un texte, qui en couvre une partie.
3. Rappels : une flèche de rappel (trait dont un bout porte une pointe pleine) ne croise ni une cote (ligne de cote,
   attaches, traits obliques), ni un autre rappel. Aucun autre trait des notes et des repères (calques C-COMPOSITIONS,
   A-REPERES, A-TEXTE : rappel terminé par un point, épaulement, hexagone, repère de coupe) ne croise une cote. Un rappel
   qui traverse un texte est déjà compté au point 1.
4. Cotes : la valeur mesurée de chaque DIMENSION, comparée au texte forcé en pieds-pouces (tolérance 1/8").
5. Textes qui se chevauchent entre eux (encres à moins de 3 % de la plus petite hauteur ; « à la limite » sous 10 %).
Le code de sortie est non nul au moindre défaut (points 1 à 5) ; les cas « à la limite » s'affichent sans le changer.
Usage : python3 controles.py fichier.dxf [...]
"""
import re, sys
import ezdxf
import feuille  # enregistre la police locale : sans elle, les boîtes de texte seraient fausses
from ezdxf import disassemble
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union
from shapely.strtree import STRtree

NON_TRACE = {"A-IMAGES", "FENETRES-PRES"}      # images et cadres de présentation : ni trait, ni texte
COUCHES_NOTES = {"C-COMPOSITIONS", "A-REPERES", "A-TEXTE"}   # notes, rappels et repères : aucun trait n'y croise une cote
TOL = 0.05                                      # longueur visible minimale d'un trait sous un texte (unités)
SEUIL, LIMITE = 0.12, 0.25                      # écart à l'encre, en hauteurs de texte : défaut, puis « à la limite »
SEUIL_TT, LIMITE_TT = 0.03, 0.10                # écart entre deux encres, en hauteurs de texte


def _encre(e):
    """Contour réel des lettres d'un texte (police enregistrée par feuille.py), en lignes ; None si indisponible."""
    try:
        from ezdxf.addons import text2path
        if e.dxftype() == "MTEXT":                 # text2path ne lit que TEXT : un TEXT équivalent (texte d'une ligne)
            from ezdxf.entities import Text
            from ezdxf.enums import TextEntityAlignment as TA
            al = {1: TA.TOP_LEFT, 2: TA.TOP_CENTER, 3: TA.TOP_RIGHT, 4: TA.MIDDLE_LEFT, 5: TA.MIDDLE_CENTER,
                  6: TA.MIDDLE_RIGHT, 7: TA.BOTTOM_LEFT, 8: TA.BOTTOM_CENTER, 9: TA.BOTTOM_RIGHT}
            t = Text.new(doc=e.doc, dxfattribs={"text": e.plain_text().replace("\n", " "),
                                                "height": e.dxf.get("char_height", 1.0),
                                                "style": e.dxf.get("style", "Standard"),
                                                "rotation": e.dxf.get("rotation", 0.0)})
            t.set_placement(e.dxf.insert, align=al.get(e.dxf.get("attachment_point", 1), TA.TOP_LEFT))
            e = t
        lignes = []
        for p in text2path.make_paths_from_entity(e):
            for sp in p.sub_paths():
                pts = [(v.x, v.y) for v in sp.flattening(0.05)]
                if len(pts) >= 2:
                    lignes.append(LineString(pts))
        return MultiLineString(lignes) if lignes else None
    except Exception:
        return None


def _blanc(h):
    try:
        if h.has_solid_fill and h.rgb is not None and tuple(h.rgb) == (255, 255, 255):
            return True
    except Exception:
        pass
    return False


def _fonce(h):
    """Aplat plein foncé (pointe de flèche, trait oblique, flèche du nord) : son contour compte comme un trait.
    Un poché gris clair n'en est pas un."""
    try:
        if not h.has_solid_fill:
            return False
        c = h.rgb
        if c is None:
            return True
        return (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) < 128
    except Exception:
        return False


def _anneaux(h):
    """Contours d'une hachure, en listes de points (x, y), sans le point de fermeture répété."""
    out = []
    try:
        from ezdxf import path as _path
        for p in _path.from_hatch(h):
            pts = [(v.x, v.y) for v in p.flattening(0.5)]
            if len(pts) > 1 and abs(pts[0][0] - pts[-1][0]) + abs(pts[0][1] - pts[-1][1]) < 1e-6:
                pts = pts[:-1]
            if len(pts) >= 3:
                out.append(pts)
    except Exception:
        pass
    return out


def _sommet(tri):
    """Sommet le plus aigu d'un triangle : la pointe d'une flèche."""
    import math
    best, amin = None, 9.0
    for k in range(3):
        p, q, r = tri[k], tri[(k + 1) % 3], tri[(k + 2) % 3]
        v1 = (q[0] - p[0], q[1] - p[1])
        v2 = (r[0] - p[0], r[1] - p[1])
        n1, n2 = math.hypot(*v1), math.hypot(*v2)
        if n1 == 0 or n2 == 0:
            continue
        a = math.acos(max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2))))
        if a < amin:
            best, amin = p, a
    return best


def _poly_hachure(h):
    rings = _anneaux(h)
    if not rings:
        return None
    try:
        g = unary_union([Polygon(r).buffer(0) for r in rings])
        return g if not g.is_empty else None
    except Exception:
        return None


class Feuille_:
    """Ce que le rendu trace, dans l'ordre : traits, textes, masques, rappels."""

    def __init__(self, msp):
        self.segs = []      # (géométrie, calque, tag, ordre, genre)  genre : "cote", "motif", "aplat" ou None
        self.txts = []      # (polygone, chaîne, calque, tag, ordre)
        self.masques = []   # (polygone, ordre)
        self.pointes = []   # (sommet, ordre) : pointe pleine d'un rappel (1er sommet du triangle)
        self.lignes = []    # (LineString, calque, ordre) : traits simples hors cotes, candidats rappels
        for i, e in enumerate(msp):
            t = e.dxftype()
            if t in ("DIMENSION", "INSERT"):
                genre = "cote" if t == "DIMENSION" else "bloc"
                tag = e.dxf.handle
                try:
                    for v in e.virtual_entities():
                        if v.dxftype() == "INSERT":
                            for w in v.virtual_entities():
                                self._entite(w, tag, i, genre)
                        else:
                            self._entite(v, tag, i, genre)
                except Exception:
                    pass
            else:
                self._entite(e, None, i, None)

    def _entite(self, e, tag, ordre, genre):
        t = e.dxftype()
        lay = e.dxf.get("layer", "0")
        if lay in NON_TRACE:
            return
        if t == "LINE":
            g = LineString([(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)])
            if g.length > 0:
                self.segs.append((g, lay, tag, ordre, genre))
                if genre is None:
                    self.lignes.append((g, lay, ordre))
        elif t in ("LWPOLYLINE", "POLYLINE", "ARC", "CIRCLE", "ELLIPSE", "SPLINE"):
            try:
                pts = [(v.x, v.y) for v in disassemble.make_primitive(e, max_flattening_distance=0.5).vertices()]
            except Exception:
                return
            if len(pts) > 1:
                self.segs.append((LineString(pts), lay, tag, ordre, genre))
        elif t == "HATCH":
            if _blanc(e):
                g = _poly_hachure(e)
                if g is not None:
                    self.masques.append((g, ordre))
            elif e.has_pattern_fill:
                try:
                    from ezdxf.render import hatching
                    for a, b in hatching.hatch_entity(e):
                        g = Point(a.x, a.y) if (abs(a.x - b.x) + abs(a.y - b.y)) < 1e-6 else LineString([(a.x, a.y), (b.x, b.y)])
                        self.segs.append((g, lay, tag, ordre, "motif"))
                except Exception:
                    pass
            elif _fonce(e):
                for r in _anneaux(e):
                    self.segs.append((LineString(r + [r[0]]), lay, tag, ordre, "aplat"))
                    if len(r) == 3 and genre is None:
                        p = _sommet(r)
                        if p is not None:
                            self.pointes.append((p, ordre))
        elif t in ("TEXT", "MTEXT"):
            try:
                pts = [(v.x, v.y) for v in disassemble.make_primitive(e).vertices()]
            except Exception:
                return
            if len(pts) < 4:
                return
            poly = Polygon(pts)
            if not poly.is_valid or poly.area <= 0:
                return
            h = e.dxf.get("height", 1.0) if t == "TEXT" else e.dxf.get("char_height", 1.0)
            s = e.dxf.text if t == "TEXT" else e.plain_text()
            self.txts.append((poly.buffer(-0.12 * h, join_style=2), s, lay, tag, ordre, _encre(e), h))


def _visible(part, ordre_trait, ordre_texte, masques, arbre_m):
    """Longueur visible du morceau de trait `part`, après les masques tracés entre le trait et le texte."""
    if part.is_empty:
        return 0.0
    caches = [masques[j][0] for j in arbre_m.query(part) if ordre_trait < masques[j][1] < ordre_texte]
    reste = part.difference(unary_union(caches).buffer(0.02)) if caches else part
    if reste.is_empty:
        return 0.0
    return reste.length if reste.length > 0 else 1.0          # un point (motif de béton) visible compte


def analyse(msp):
    f = Feuille_(msp)
    arbre_s = STRtree([s[0] for s in f.segs]) if f.segs else None
    arbre_m = STRtree([m[0] for m in f.masques]) if f.masques else None
    sur_trait, caches, limites = [], [], []
    for (poly, s, lay, tag, ot, encre, h) in f.txts:
        if poly.is_empty:
            continue
        ou = tuple(round(c) for c in poly.centroid.coords[0])
        if arbre_s is not None:
            z_def = encre.buffer(SEUIL * h) if encre is not None else poly
            z_lim = encre.buffer(LIMITE * h) if encre is not None else poly
            z_pro = encre.buffer(0.02 * h) if encre is not None else poly
            trouve, proche = None, None
            for i in arbre_s.query(z_lim):
                g, l2, tag2, os_, genre = f.segs[i]
                meme = tag is not None and tag2 == tag          # sa propre cote, son propre bloc : contact seulement
                essais = ((z_pro, "trait"),) if meme else ((z_def, "trait"), (z_lim, "limite"))
                for (zone, quoi) in essais:
                    if not g.intersects(zone):
                        continue
                    part = g.intersection(zone)
                    if arbre_m is not None:
                        vis = _visible(part, os_, ot, f.masques, arbre_m)
                    else:
                        vis = part.length if part.length > 0 else 1.0
                    if vis > TOL:
                        cas = (s, lay, l2 + (" (motif)" if genre == "motif" else ""), ou)
                        if quoi == "trait":
                            trouve = cas
                        elif proche is None:
                            proche = cas
                        break
                if trouve:
                    break
            if trouve:
                sur_trait.append(trouve)
            elif proche:
                limites.append(proche)
        if arbre_m is not None:
            for j in arbre_m.query(poly):
                m, om = f.masques[j]
                if om > ot and m.intersection(poly).area > 0.02 * poly.area:
                    caches.append((s, lay, ou))
                    break
    f.limites = limites
    # rappels : trait simple dont un bout est le sommet d'une pointe pleine
    rappels = []
    for (g, lay, o) in f.lignes:
        a, b = g.coords[0], g.coords[-1]
        for (p, op) in f.pointes:
            if abs(op - o) <= 3 and (Point(a).distance(Point(p)) < 0.3 or Point(b).distance(Point(p)) < 0.3):
                rappels.append((g, lay, p))
                break
    cotes_l = [s for s in f.segs if s[4] == "cote"]
    arbre_c = STRtree([s[0] for s in cotes_l]) if cotes_l else None
    croises = []
    # contre les cotes : les rappels à pointe, et tout trait des notes et des repères (rappel terminé par un point,
    # épaulement d'une note, hexagone, repère de coupe), qui n'a jamais à croiser une cote
    vus = set()
    candidats = [(g, lay, Point(p).buffer(1.0)) for (g, lay, p) in rappels]
    for (g, lay, tag, o, genre) in f.segs:
        if genre is None and lay in COUCHES_NOTES:
            candidats.append((g, lay, None))
    for (g, lay, zone) in candidats:
        if id(g) in vus or arbre_c is None:
            continue
        vus.add(id(g))
        for i in arbre_c.query(g):
            c = cotes_l[i][0]
            if g.intersects(c) and (zone is None or not g.intersection(c).within(zone)):
                croises.append(("cote", lay, tuple(round(v) for v in g.interpolate(0.5, normalized=True).coords[0])))
                break
    for k, (g, lay, p) in enumerate(rappels):
        zone = Point(p).buffer(1.0)
        for k2, (g2, lay2, p2) in enumerate(rappels):
            if k2 > k and g.intersects(g2):
                x = g.intersection(g2)
                if not (x.within(zone) or x.within(Point(p2).buffer(1.0))):
                    croises.append(("rappel", lay, tuple(round(v) for v in g.interpolate(0.5, normalized=True).coords[0])))
    return f, sur_trait, caches, croises


def texte_sur_trait(msp):
    return analyse(msp)[1]


def textes_superposes(msp, f=None):
    """Paires de textes qui se touchent (encres à moins de SEUIL_TT de la plus petite hauteur) ; les paires « à la
    limite » (sous LIMITE_TT) vont dans f.limites_tt."""
    f = f or Feuille_(msp)
    txts = f.txts
    boites = [t[0].buffer(0.5 * t[6]) if not t[0].is_empty else t[0] for t in txts]
    if not boites:
        f.limites_tt = []
        return []
    arbre = STRtree(boites)
    res, lim = set(), set()
    for i, p in enumerate(boites):
        if p.is_empty:
            continue
        for j in arbre.query(p):
            if j <= i or boites[j].is_empty or not p.intersects(boites[j]):
                continue
            a, b = txts[i], txts[j]
            hmin = min(a[6], b[6])
            if a[5] is not None and b[5] is not None:
                d = a[5].distance(b[5])
            else:
                d = 0.0 if a[0].intersects(b[0]) else 1e9
            if d < SEUIL_TT * hmin:
                res.add((a[1], b[1], tuple(round(c) for c in a[0].centroid.coords[0])))
            elif d < LIMITE_TT * hmin:
                lim.add((a[1], b[1], tuple(round(c) for c in a[0].centroid.coords[0])))
    f.limites_tt = sorted(lim)
    return sorted(res)


def lire_pi_po(s):
    s = s.replace("\\P", " ").strip()
    m = re.fullmatch(r"(-?\d+)'-(\d+)(?:[- ](\d+)/(\d+))?\"", s)
    if not m:
        m2 = re.fullmatch(r"(\d+)(?:[- ](\d+)/(\d+))?\"", s)
        if not m2:
            return None
        v = float(m2.group(1)) + (float(m2.group(2)) / float(m2.group(3)) if m2.group(2) else 0)
        return v
    v = float(m.group(1)) * 12 + float(m.group(2))
    if m.group(3):
        v += float(m.group(3)) / float(m.group(4))
    return v


def cotes(msp, echelle_par_cote=None):
    """Retourne (nombre de cotes vérifiées, liste des écarts). La mesure est divisée par g (échelle locale) si connue."""
    n, ecarts = 0, []
    for d in msp.query("DIMENSION"):
        txt = d.dxf.get("text", "")
        v = lire_pi_po(txt)
        if v is None:
            continue
        mes = d.get_measurement()
        g = None
        for gg in (1.0, 2.0, 4.0 / 3.0, 8.0 / 3.0, 2.0 / 3.0, 4.0, 16.0 / 3.0, 0.5):
            if abs(mes / gg - v) <= 0.13:
                g = gg
                break
        n += 1
        if g is None:
            ecarts.append((txt, round(mes, 3)))
    return n, ecarts


if __name__ == "__main__":
    defauts = 0
    for chemin in sys.argv[1:]:
        doc = ezdxf.readfile(chemin)
        msp = doc.modelspace()
        f, tst, cach, crx = analyse(msp)
        sup = textes_superposes(msp, f)
        n, ec = cotes(msp)
        print(f"{chemin.replace(chr(92), '/').split('/')[-1]} : {len(tst)} texte(s) sur un trait, {len(cach)} texte(s) caché(s), "
              f"{len(crx)} rappel(s) croisé(s), {len(sup)} chevauchement(s) de textes, {n} cotes vérifiées, {len(ec)} écart(s)")
        for r in tst:
            print("   trait  :", r)
        for r in cach:
            print("   caché  :", r)
        for r in crx:
            print("   rappel :", r)
        for r in sup:
            print("   textes :", r)
        for r in ec:
            print("   cote   :", r)
        lim = getattr(f, "limites", []) + [("/".join(t[:2]),) + t[2:] for t in getattr(f, "limites_tt", [])]
        if lim:
            print(f"   ({len(lim)} à la limite, sans défaut)")
            for r in lim:
                print("   limite :", r)
        defauts += len(tst) + len(cach) + len(crx) + len(sup) + len(ec)
    sys.exit(1 if defauts else 0)
