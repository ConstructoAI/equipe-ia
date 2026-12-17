#!/usr/bin/env python3
"""Contrôles automatiques d'une feuille DXF.

1. Texte posé sur un trait : la boîte orientée de chaque texte (police réelle), réduite de 12 % de sa hauteur, ne doit
   couper aucun trait (lignes, polylignes, arcs, cercles), lignes des cotes et des blocs comprises.
2. Cotes : la valeur mesurée de chaque DIMENSION, comparée au texte forcé en pieds-pouces (tolérance 1/8").
3. Textes qui se chevauchent entre eux.
Usage : python3 controles.py fichier.dxf [...]
"""
import re, sys
import ezdxf
import feuille  # enregistre la police locale
from ezdxf import disassemble
from shapely.geometry import Polygon, LineString
from shapely.strtree import STRtree

IGNORER = {"S-FERMES", "E-REMPLISSAGE", "A-IMAGES", "E-DETAIL", "C-ISOLANT", "S-BETON", "C-REMBLAI"}


def _segments(e, out, tag):
    t = e.dxftype()
    lay = e.dxf.get("layer", "0")
    if lay in IGNORER:
        return
    if t == "LINE":
        out.append((LineString([(e.dxf.start.x, e.dxf.start.y), (e.dxf.end.x, e.dxf.end.y)]), lay, tag))
    elif t in ("LWPOLYLINE", "POLYLINE", "ARC", "CIRCLE", "ELLIPSE", "SPLINE"):
        try:
            pts = [(v.x, v.y) for v in disassemble.make_primitive(e, max_flattening_distance=0.5).vertices()]
        except Exception:
            return
        if len(pts) > 1:
            out.append((LineString(pts), lay, tag))


def _texte(e, out, tag):
    if e.dxftype() not in ("TEXT", "MTEXT") or e.dxf.get("layer", "0") in IGNORER:
        return
    try:
        pts = [(v.x, v.y) for v in disassemble.make_primitive(e).vertices()]
    except Exception:
        return
    if len(pts) < 4:
        return
    poly = Polygon(pts)
    if not poly.is_valid or poly.area <= 0:
        return
    h = e.dxf.get("height", 1.0) if e.dxftype() == "TEXT" else e.dxf.get("char_height", 1.0)
    s = e.dxf.text if e.dxftype() == "TEXT" else e.plain_text()
    out.append((poly.buffer(-0.12 * h, join_style=2), s, e.dxf.get("layer", "0"), tag))


def collecte(msp):
    segs, txts = [], []
    for e in msp:
        t = e.dxftype()
        if t in ("DIMENSION", "INSERT"):
            tag = e.dxf.handle
            try:
                for v in e.virtual_entities():
                    if v.dxftype() == "INSERT":
                        for w in v.virtual_entities():
                            _segments(w, segs, tag); _texte(w, txts, tag)
                    else:
                        _segments(v, segs, tag); _texte(v, txts, tag)
            except Exception:
                pass
        else:
            _segments(e, segs, None)
            _texte(e, txts, None)
    return segs, txts


def texte_sur_trait(msp):
    segs, txts = collecte(msp)
    arbre = STRtree([s[0] for s in segs])
    res = []
    for (poly, s, lay, tag) in txts:
        if poly.is_empty:
            continue
        for i in arbre.query(poly):
            g, l2, tag2 = segs[i]
            if g.intersects(poly):
                res.append((s, lay, l2, tuple(round(c) for c in poly.centroid.coords[0])))
                break
    return res


def textes_superposes(msp):
    _, txts = collecte(msp)
    polys = [t[0] for t in txts]
    arbre = STRtree(polys)
    res = set()
    for i, p in enumerate(polys):
        if p.is_empty:
            continue
        for j in arbre.query(p):
            if j > i and not polys[j].is_empty and p.intersects(polys[j]) and p.intersection(polys[j]).area > 0.05 * min(p.area, polys[j].area):
                res.add((txts[i][1], txts[j][1], tuple(round(c) for c in p.centroid.coords[0])))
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
    for chemin in sys.argv[1:]:
        doc = ezdxf.readfile(chemin)
        msp = doc.modelspace()
        tst = texte_sur_trait(msp)
        sup = textes_superposes(msp)
        n, ec = cotes(msp)
        print(f"{chemin.replace(chr(92), '/').split('/')[-1]} : {len(tst)} texte(s) sur un trait, {len(sup)} chevauchement(s) de textes, "
              f"{n} cotes vérifiées, {len(ec)} écart(s)")
        for r in tst:
            print("   trait  :", r)
        for r in sup:
            print("   textes :", r)
        for r in ec:
            print("   cote   :", r)
