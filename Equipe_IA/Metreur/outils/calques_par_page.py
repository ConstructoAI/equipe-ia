r"""Les calques d'un échange « metre_echange v1 », page par page : chaque calque, le nombre de mesures, leur type et leur
somme, et où sont ses mesures sur la feuille (la boîte, en pouces depuis le coin haut gauche). Pour ma part de la revue
d'impact : quelle feuille alimente quel calque (le savoir, § 2 et § 6). UN MODÈLE. Lecture seule ; n'imprime ni le catalogue ni rien de la source (aucun prix possible à l'écran).
Usage : python -I -B -X utf8 outils/calques_par_page.py <echange.json>
"""
import collections
import json
import sys

if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):  # l'aide, sans rien lire
    print(__doc__)
    sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
e = json.load(open(sys.argv[1], encoding="utf-8"))
noms = {c["cle"]: c["nom"] for c in e["calques"]}
H = e["document"]["hauteur_pt"]
print("document :", e["document"]["nom"], "; pages mesurées :", [p["page"] for p in e["pages"]])
par = collections.defaultdict(lambda: collections.defaultdict(list))
for m in e["mesures"]:
    par[m["page"]][m["calque_cle"]].append(m)
for page in sorted(par):
    print(f"\n== page {page}")
    for cle, ms in sorted(par[page].items(), key=lambda kv: noms.get(kv[0], "")):
        types = collections.Counter(m["type"] for m in ms)
        unites = collections.Counter(m.get("unit") or "" for m in ms)
        tot = sum(float(m.get("value") or 0) for m in ms)
        xs, ys = [], []
        for m in ms:
            for p in m.get("points") or []:
                if isinstance(p, dict):
                    xs.append(p.get("x")), ys.append(p.get("y"))
                elif isinstance(p, (list, tuple)) and len(p) >= 2:
                    xs.append(p[0]), ys.append(p[1])
        xs = [x for x in xs if isinstance(x, (int, float))]
        ys = [y for y in ys if isinstance(y, (int, float))]
        boite = ""
        if xs and ys:
            boite = f" ; x {min(xs) / 72:.1f}-{max(xs) / 72:.1f} po, y {min(ys) / 72:.1f}-{max(ys) / 72:.1f} po"
        print(f"  {noms.get(cle, cle)[:60]:60s} {len(ms):3d} × {dict(types)} = {tot:.1f} {'/'.join(u for u in unites if u)}{boite}")
