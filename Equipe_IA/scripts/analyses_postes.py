r"""analyses_postes.py — Chaque poste du module Extras au tableau de son analyse « poste par poste », et aucun poste
modifié après elle. Un des contrôles d'Éric sur le module Extras, chantier par chantier : un poste absent du tableau, ou
modifié après l'analyse, se relit au tableau, et l'analyse se refait.
LECTURE SEULE ; aucun montant affiché. Aucune donnée dans ce fichier. Il lit le module par
Clara\scripts\extras_base.py.

    python -X utf8 -B scripts/analyses_postes.py 101 102 …
"""
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..", "Clara", "scripts")))


def nos_du_tableau(corps):
    nos = set()
    for l in corps.split("\n"):
        m = re.match(r"^\|\s*([^|]+?)\s*\|", l)
        if not m or m.group(1).lower().startswith(("poste", "---")):
            continue
        cell = m.group(1)
        for a, b in re.findall(r"(\d+)\s*à\s*(\d+)", cell):
            nos.update("%02d" % k for k in range(int(a), int(b) + 1))
        for t in re.findall(r"\d+[a-z]?", cell):
            nos.add(t if len(re.sub(r"[a-z]", "", t)) > 1 else "0" + t)
    return nos


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    aide = "-h" in sys.argv or "--help" in sys.argv
    voulus = [a for a in sys.argv[1:] if not a.startswith("-")]
    if aide or not voulus:
        print(__doc__)
        return 0 if aide else 2
    import extras_base as eb  # noqa: E402 — Clara\scripts : l'accès au module Extras, au jeton d'Eve
    sv = eb.sb.Serveur(eb.sb.SITE)
    for c in eb.donnees(sv)["chantiers"]:
        nom = c.get("nom") or ""
        if nom.split(".", 1)[0].strip() not in voulus:  # le code entier : « 101-A » n'est pas « 101 »
            continue
        st, r = eb.appel(sv, "GET", "/api/donnees?chantier=" + c["id"])
        ch = [x for x in r["chantiers"] if x.get("id") == c["id"]][0]
        P = [p for p in ch.get("postes") or [] if p and p.get("id") and not p.get("retire")]
        an = [a for a in ch.get("analyses") or [] if "poste par poste" in (a.get("titre") or "").lower() and not a.get("retire")]
        if not an:
            print(nom.split(".", 1)[0].strip(), "—", len(P), "poste(s) ;", "aucune analyse « poste par poste »" + (" : À FAIRE" if P else ""))
            continue
        a = an[-1]
        nos = nos_du_tableau(a.get("corps") or "")
        manque = [p["no"] for p in P if p["no"] not in nos]
        apres = [p["no"] for p in P if str(p.get("maj")) > str(a.get("maj"))]
        print(nom.split(".", 1)[0].strip(), "— analyse nº", a["id"], "(", str(a.get("maj"))[:16], ") ;", len(P), "postes ; absents du tableau :",
              manque or "aucun", "; modifiés après elle :", apres or "aucun")
    return 0


if __name__ == "__main__":
    sys.exit(main())
