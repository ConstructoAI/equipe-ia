# Lecture SEULE, en ligne : les échelles des métrés d'Entrepreneur Général sont-elles cohérentes ?
#
#   python -B -X utf8 outils/echelles_eg.py          (depuis le dossier de Mathieu)
#
# Pour chaque mesure de longueur (polyline, distance, perimeter) d'une page calibrée, l'échelle de calibration qui a
# servi à sa valeur : (valeur ÷ (longueur de ses points × scale_factor)) × son pdf_base_scale. Sur une page cohérente,
# elle est la même pour toutes ses mesures (à 0,5 % près). Elle varie quand la page a été recalibrée, ou vue à un
# autre zoom, sans que les valeurs d'avant soient recalculées : c'est le cas d'une calibration qui n'a pas gardé son
# pdf_base_scale. Sortie : une ligne par document qui a des mesures, et les pages où l'échelle
# varie (l'écart max, en %). Aucun nom de client n'est affiché : le numéro du projet et du document seulement. Des GET
# seulement, au jeton d'Eve qu'acces_base.py lit lui-même : le jeton ne s'affiche jamais, une redirection est refusée
# (elle renverrait l'en-tête Authorization ailleurs), et rien n'est écrit dans la base. Code de sortie : 0 si tout est
# cohérent, 1 si un document ne l'est pas.
import json
import math
import os
import sys
import urllib.request
from collections import defaultdict

sys.dont_write_bytecode = True
if any(a in ("-h", "--help") for a in sys.argv[1:]):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("echelles_eg.py : lecture seule, en ligne. Les échelles des métrés d'Entrepreneur Général sont-elles "
          "cohérentes ?\nUsage, depuis le dossier de Mathieu : python -B -X utf8 outils/echelles_eg.py\n"
          "Des GET seulement, au jeton d'Eve (acces_base.py) ; code 0 si tout est cohérent, 1 sinon.")
    sys.exit(0)
# Equipe_IA\scripts (acces_base.py) : deux niveaux au-dessus de ce fichier (Equipe_IA\Estimateur\outils\x.py), jamais
# d'après le dossier courant.
SCRIPTS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts")
sys.path.insert(0, SCRIPTS)
import acces_base  # noqa: E402

if hasattr(acces_base, "site"):
    SITE = acces_base.site()
else:  # l'adresse du logiciel, au profil de l'entreprise : jamais en dur
    import entreprise  # noqa: E402
    SITE = entreprise.SITE
if getattr(acces_base, "en_essai", lambda: False)():
    print("SITE D'ESSAI : " + SITE, file=sys.stderr)
B = SITE + "/metre/api/metre"
TOL = 0.005


class SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):  # une redirection renverrait l'en-tête Authorization ailleurs
        return None


OUVREUR = urllib.request.build_opener(SansRedirection)
cle = acces_base.jeton()
cle = cle[0] if isinstance(cle, tuple) else cle
if not (isinstance(cle, str) and cle.startswith("eg_")):
    sys.exit("jeton d'Eve introuvable ou de forme inattendue (rien n'est affiché)")
ENTETES = {"Authorization": "Bearer " + cle, "Accept": "application/json", "User-Agent": "echelles_eg.py (Estimateur)"}
del cle


def get(chemin):
    with OUVREUR.open(urllib.request.Request(B + chemin, headers=ENTETES), timeout=180) as r:
        return json.load(r)


def liste(v, *cles):
    if isinstance(v, list):
        return v
    for k in cles:
        if isinstance(v, dict) and isinstance(v.get(k), list):
            return v[k]
    return []


def longueur(p, fermee):
    s = sum(math.hypot(p[i + 1]["x"] - p[i]["x"], p[i + 1]["y"] - p[i]["y"]) for i in range(len(p) - 1))
    if fermee and len(p) > 2:
        s += math.hypot(p[0]["x"] - p[-1]["x"], p[0]["y"] - p[-1]["y"])
    return s


def echelle_de(meta):
    if isinstance(meta, str):
        try:
            meta = json.loads(meta or "{}")
        except ValueError:
            return None
    if not isinstance(meta, dict):
        return None
    for k in ("pdfBaseScale", "pdf_base_scale"):
        x = meta.get(k)
        if isinstance(x, (int, float)) and x > 0:
            return float(x)
    return None


projets = liste(get("/projects"), "projects", "items")
touches = []
for pr in sorted(projets, key=lambda x: x.get("id") or 0):
    for d in liste(get(f"/projects/{pr['id']}/documents"), "documents", "items"):
        ms = liste(get(f"/documents/{d['id']}/measurements"), "measurements", "items")
        if not ms:
            continue
        cal = {c.get("page_number"): c for c in liste(get(f"/documents/{d['id']}/calibrations"), "calibrations", "items")}
        par_page = defaultdict(list)
        sans_echelle = 0
        importe = 0
        for m in ms:
            meta = m.get("metadata_json") if "metadata_json" in m else m.get("metadata")
            if isinstance(meta, dict) and meta.get("passerelle"):
                importe += 1
            t = m.get("type") or m.get("measurement_type")
            c = cal.get(m.get("page_number"))
            if t not in ("polyline", "distance", "perimeter") or not c or not c.get("scale_factor") or not m.get("value"):
                continue
            bs = echelle_de(meta)
            if bs is None:
                sans_echelle += 1
                continue
            p = m.get("points") or []
            if isinstance(p, str):
                p = json.loads(p)
            if len(p) < 2 or not isinstance(p[0], dict):
                continue
            L = longueur(p if t != "distance" else p[:2], t == "perimeter")
            if L <= 0:
                continue
            par_page[m.get("page_number")].append(float(m["value"]) / (L * float(c["scale_factor"])) * bs)
        pages = []
        for page, ech in sorted(par_page.items()):
            ref = sorted(ech)[len(ech) // 2]
            ecart = max(abs(e - ref) / ref for e in ech)
            if ecart > TOL:
                pages.append(f"F{page} ({len(ech)} mesures, écart max {ecart * 100:.0f} %)")
        cal_sans = sum(1 for c in cal.values() if not c.get("pdf_base_scale"))
        etat = "INCOHÉRENT : " + ", ".join(pages) if pages else "cohérent"
        print(f"projet nº {pr['id']}, document nº {d['id']} : {len(ms)} mesures ({importe} importées), "
              f"{len(cal)} calibrations dont {cal_sans} sans pdf_base_scale ; {etat}" + (f" ; {sans_echelle} sans échelle" if sans_echelle else ""))
        if pages:
            touches.append((pr["id"], d["id"]))
print("documents incohérents :", touches or "aucun")
sys.exit(1 if touches else 0)
