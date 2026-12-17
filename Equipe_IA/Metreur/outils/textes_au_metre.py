# -*- coding: utf-8 -*-
r"""Chaque texte écrit au plan est-il dit quelque part au métré ?

Pourquoi : deux « 2-2"X8" ENCAST. » écrits au bout des trémies d'escalier n'étaient ni au bordereau, ni à la main, ni à
valider, version après version ; la contre-vérification les a vus en lisant la feuille. Ce contrôle part des textes du plan :
  - il relève chaque ligne de texte de chaque feuille (les cotes seules à part) ;
  - il la cherche dans tout ce que le métré dit : les sources des mesures, les notes et les raisons des calques, les postes à la
    main, les points à valider, les hypothèses, les équivalences, et les documents donnés en plus ;
  - il liste ce qui n'est dit NULLE PART, les pièces à compter d'abord (une poutre, un poteau, un 2x8, un isolant, une porte).
« Pas dit » n'est pas « pas compté » : un texte peut être compté sous d'autres mots. Chaque ligne se juge sur la feuille. Un texte
dit une fois peut être écrit à trois endroits : le nombre et les feuilles sont donnés. Rien n'est écrit ; aucun prix.

Usage : python -B -X utf8 textes_au_metre.py --plan PLAN.pdf --echange ECHANGE.json [--documents a.md b.md …] [--pages 3,4,5]
            [--tout]        les textes « dits » aussi
            [--sauf mots]   des morceaux de textes à écarter, séparés par des barres | (le cartouche, l'adresse) : leur nombre se dit
            [--feuilles D]  un plan de Jessica, dont le PDF n'a pas de texte : les feuilles sorties du .dwg par lire_dxf.py
            [--avant D]     avec --feuilles : les seuls textes NEUFS depuis les feuilles de la révision d'avant
Code de sortie : 0, tout est dit ; 1, au moins un texte de pièce n'est dit nulle part ; 2, une erreur d'emploi, ou aucun texte lu.
Sa limite : un plan dont les lettres sont des traits (SHX, image) n'a pas de texte : il le dit, et la feuille se lit à l'œil.
"""
import argparse
import json
import re
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

import fitz

PIECES = re.compile(
    r"\b(\d+-)?\d+\"?X\d|LVL|LINT|POUTR|POTEAU|COLONNE|SOLIVE|FERME|CHEVRON|LAMBOURDE|SEMELLE|LISSE|SABLIERE|ENCAST|ASSISE|PIEU|"
    r"ANCRAGE|BOULON|ETRIER|PLAQUE|ACIER|ARMATURE|TREILLIS|BETON|DALLE|MURET|MUR |CLOISON|ISOLANT|LAINE|CELLULOSE|POLY|URETHANE|"
    r"PARE-|GYPSE|GYPROC|CONTREPLAQUE|OSB|ASPENITE|PANNEAU|FOURRURE|BARDEAU|TOLE|SOLIN|FASCIA|SOFFITE|REVETEMENT|PAREMENT|MOULURE|"
    r"PIERRE|GRAVIER|DRAIN|PORTE|FENETRE|P\.\d|PATIO|TRAPPE|GARDE-CORPS|MAIN COURANTE|ESCALIER|LIMON|MARCHE|PALIER|BALCON|GALERIE|"
    r"MEMBRANE|DEFLECTEUR|VENTIL|SCELLANT|CALFEUTR")
COTE = re.compile(r"^[\d\s'\"/.,+\-±=XØ°()]*$")


def net(s):
    """Majuscules, sans accent, les guillemets de pouces réunis, les espaces réduits."""
    s = unicodedata.normalize("NFKD", s.replace("œ", "oe").replace("Œ", "OE"))
    s = "".join(c for c in s if not unicodedata.combining(c)).upper()
    for a, b in (("″", '"'), ("”", '"'), ("“", '"'), ("''", '"'), ("’", "'"), ("′", "'"), ("×", "X"), ("–", "-"), ("—", "-"),
                 (" ", " "), (" ", " ")):
        s = s.replace(a, b)
    s = re.sub(r"(?<=[\d\"'])\s*X\s*(?=[\d\"'])", "X", s)
    return re.sub(r"\s+", " ", s).strip()


def serre(s):
    """Pour chercher : sans espace ni ponctuation, la cote en pouces gardée."""
    return re.sub(r"[^A-Z0-9/]", "", net(s))


def textes(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for k, v in o.items():
            if k not in ("catalogue", "points", "attendu"):
                yield from textes(v)
    elif isinstance(o, list):
        for v in o:
            yield from textes(v)


def des_feuilles(dossier):
    """{page: [(texte, (x, y))]} des feuilles de lire_dxf.py (en points de la page du PDF)."""
    out = {}
    for f in sorted(Path(dossier).glob("A-*.json")):
        j = json.loads(f.read_text(encoding="utf-8"))
        out[j["page"]] = [(x[1], (round(x[2]), round(x[3]))) for x in j["textes"] if x[1].strip()]
    return out


def du_pdf(plan):
    """{page: [(texte, (x, y))]} du texte du PDF, ligne par ligne."""
    out = {}
    for n, page in enumerate(fitz.open(plan), 1):
        out[n] = [(" ".join(s["text"] for s in ln["spans"]), (round((ln["bbox"][0] + ln["bbox"][2]) / 2),
                                                              round((ln["bbox"][1] + ln["bbox"][3]) / 2)))
                  for b in page.get_text("dict")["blocks"] for ln in b.get("lines", [])]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan")
    ap.add_argument("--feuilles")
    ap.add_argument("--avant")
    ap.add_argument("--echange", required=True)
    ap.add_argument("--documents", nargs="*", default=[])
    ap.add_argument("--pages", default="")
    ap.add_argument("--sauf", default="")
    ap.add_argument("--tout", action="store_true")
    a = ap.parse_args()
    if bool(a.plan) == bool(a.feuilles) or (a.avant and not a.feuilles):
        print("--plan PLAN.pdf, ou --feuilles DOSSIER (et --avant DOSSIER)")
        return 2
    e = json.loads(Path(a.echange).read_text(encoding="utf-8"))
    dit = "\n".join(serre(x) for x in textes(e)) + "\n" + "\n".join(
        serre(x) for d in a.documents for x in re.split(r"[\n|]", Path(d).read_text(encoding="utf-8")))
    lu = des_feuilles(a.feuilles) if a.feuilles else du_pdf(a.plan)
    vieux = {net(t) for x in des_feuilles(a.avant).values() for t, _ in x} if a.avant else set()
    pages = [int(v) for v in a.pages.split(",") if v] or sorted(lu)
    sauf = [net(v) for v in a.sauf.split("|") if v.strip()]
    ou, cotes, ecartes, deja = defaultdict(lambda: defaultdict(list)), 0, 0, 0
    muettes = [n for n in pages if len(lu[n]) < 5]
    if muettes:
        print("moins de 5 lignes de texte aux f. %s — des lettres en traits ou une image : --feuilles, ou à lire à l'œil" % (
            ", ".join(map(str, muettes))))
    if not any(lu[n] for n in pages):
        print("AUCUN TEXTE LU : ce contrôle ne dit rien de ce plan")
        return 2
    for n in pages:
        for t, r in lu[n]:
            t = net(t)
            if not t:
                continue
            if t in vieux:
                deja += 1
                continue
            if COTE.match(t) and not re.search(r"\d\"?X\d", t):
                cotes += 1
            elif any(s in t for s in sauf):
                ecartes += 1
            else:
                ou[t][n].append(r)
    pas, oui = [], []
    for t, f in ou.items():
        (oui if len(serre(t)) >= 2 and serre(t) in dit else pas).append((t, f))
    print("%d textes différents%s (%d cotes seules à part%s) : %d dits au métré, %d dits nulle part" % (
        len(ou), " et NEUFS (%d lignes déjà à la révision d'avant)" % deja if a.avant else "", cotes,
        ", %d lignes écartées par --sauf" % ecartes if ecartes else "", len(oui), len(pas)))
    pieces = [x for x in pas if PIECES.search(x[0])]
    for titre, liste in (("DES PIÈCES DITES NULLE PART", pieces), ("les autres textes dits nulle part", [x for x in pas if x not in pieces]),
                         ("les textes dits", oui if a.tout else [])):
        if liste:
            print("\n%s : %d" % (titre, len(liste)))
        for t, f in sorted(liste, key=lambda x: (min(x[1]), x[0])):
            print("  %-58s %s" % (t[:58], " ; ".join("f. %d%s à %s" % (n, " ×%d" % len(p) if len(p) > 1 else "", "(%d ; %d)" % p[0])
                                                   for n, p in sorted(f.items()))))
    return 1 if pieces else 0


if __name__ == "__main__":
    sys.exit(main())
