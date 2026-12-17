# -*- coding: utf-8 -*-
"""Les nombres cités dans les textes d'un échange (notes des calques, à valider, à la main, hypothèses, corrections à la
commande) contre les valeurs d'aujourd'hui : chaque nombre à décimale, ou suivi d'une unité, se cherche parmi les mesures,
leurs sommes par calque et par étiquette, les saisies et les quantités du bordereau. Ce qui ne s'y trouve pas sort, à relire
à la main (une cote du plan, un calcul, ou un nombre périmé). Aucun prix.
Usage : python -X utf8 -s -B nombres_perimes.py <échange.json> [--bordereau <classeur.xlsx>] [--tol 0.06] [--tout]
"""
import argparse
import json
import re
from collections import defaultdict

ap = argparse.ArgumentParser()
ap.add_argument("echange")
ap.add_argument("--bordereau")
ap.add_argument("--tol", type=float, default=0.06)
ap.add_argument("--tout", action="store_true", help="montrer aussi les nombres retrouvés")
a = ap.parse_args()
E = json.load(open(a.echange, encoding="utf-8"))
ded = lambda m: bool((m.get("metadata") or {}).get("isDeduction"))  # noqa: E731
val = defaultdict(set)
som, par_lab, par_page = defaultdict(float), defaultdict(float), defaultdict(float)
for m in E["mesures"]:
    s = -m["value"] if ded(m) else m["value"]
    val[round(m["value"], 2)].add(m["cle"])
    som[(m["calque_cle"], m["label"])] += s
    par_lab[m["label"]] += s
    par_page[(m["calque_cle"], m["label"], m["page"])] += s
for d, n in ((som, "somme"), (par_lab, "étiquette"), (par_page, "page")):
    for k, v in d.items():
        val[round(v, 2)].add("%s %s" % (n, k))
for c in E["calques"]:
    for k, v in (c.get("composite_inputs") or {}).items():
        if isinstance(v, (int, float)):
            val[round(float(v), 2)].add("saisie %s %s" % (c["cle"], k))
for l in E["attendu"]["bordereau"]:
    val[round(l["quantite"], 2)].add("bordereau %s" % l["produit"])
for p in E.get("a_la_main", []):
    q = p.get("quantite")
    if isinstance(q, (int, float)):
        val[round(q, 2)].add("à la main %s" % p.get("code"))

textes = []


def pousser(qui, x):
    if isinstance(x, str) and x.strip():
        textes.append((qui, x))
    elif isinstance(x, dict):
        for k, v in x.items():
            pousser("%s.%s" % (qui, k), v)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            n = v.get("code") if isinstance(v, dict) and v.get("code") else i
            pousser("%s[%s]" % (qui, n), v)


for c in E["calques"]:
    for k in ("notes", "raison"):
        pousser("%s.%s" % (c["cle"], k), c.get(k))
for k in ("a_la_main", "a_valider", "hypotheses"):
    pousser(k, E.get(k))
if a.bordereau:
    import openpyxl
    w = openpyxl.load_workbook(a.bordereau, data_only=True)
    for n in w.sheetnames:
        if n in ("Corrections à la commande", "Équivalences", "Dalles"):
            for i, r in enumerate(w[n].iter_rows(values_only=True), 1):
                for x in r:
                    if isinstance(x, str) and i > 1:
                        textes.append(("%s l.%d" % (n, i), x))
NB = re.compile(r"(?<![\d'/.,-])(\d{1,3}(?:[   ]\d{3})*(?:,\d+)?|\d+(?:,\d+)?)(?:\s*(pi²|pi\b|m³|m2|t\b|un\b))?(?![\d'\"/])")
vus, manque = 0, []
cles = sorted(val)
import bisect  # noqa: E402


def proche(x):
    i = bisect.bisect_left(cles, x - a.tol)
    r = []
    while i < len(cles) and cles[i] <= x + a.tol:
        r += sorted(val[cles[i]])
        i += 1
    return r


for qui, t in textes:
    for m in NB.finditer(t):
        s, u = m.group(1), m.group(2)
        if "," not in s and not u:
            continue
        x = float(re.sub(r"[   ]", "", s).replace(",", "."))
        vus += 1
        r = proche(x)
        if not r:
            manque.append((qui, m.group(0).strip(), t[max(0, m.start() - 60):m.end() + 40].replace("\n", " ")))
        elif a.tout:
            print("  ok  %-28s %-12s %s" % (qui[:28], m.group(0).strip(), r[0]))
print("%d nombres lus ; %d sans valeur d'aujourd'hui :" % (vus, len(manque)))
for q, s, c in manque:
    print("  %-30s %-12s … %s …" % (q[:30], s, c))
