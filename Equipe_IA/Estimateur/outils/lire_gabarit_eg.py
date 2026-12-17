# Lecture SEULE, en ligne, du gabarit et du catalogue du Métré d'Entrepreneur Général (GET seulement), au jeton
# d'Eve qu'acces_base.py lit lui-même : le jeton ne s'affiche jamais. Rien n'est écrit dans la base.
#   python -B -X utf8 outils/lire_gabarit_eg.py <gabarit_no> <dossier_sortie> [--composants | --sans-catalogue]
#   (depuis le dossier de Mathieu ; le dernier gabarit : lister_gabarits_eg.py)
# --sans-catalogue : le gabarit seul, sans produits.json (la relecture d'un gabarit n'écrit pas une copie du catalogue
# de plus ; un fichier en trop ne s'efface pas : « jamais une suppression »).
import json
import os
import sys
import time
import urllib.error
import urllib.request

sys.dont_write_bytecode = True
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
USAGE = "Lecture SEULE, en ligne, du gabarit et du catalogue du Métré d'Entrepreneur Général (GET seulement), au jeton\nd'Eve qu'acces_base.py lit lui-même : le jeton ne s'affiche jamais. Rien n'est écrit dans la base.\npython -B -X utf8 outils/lire_gabarit_eg.py <gabarit_no> <dossier_sortie> [--composants | --sans-catalogue]\n(depuis le dossier de Mathieu ; le dernier gabarit : lister_gabarits_eg.py)\n--sans-catalogue : le gabarit seul, sans produits.json (la relecture d'un gabarit n'écrit pas une copie du catalogue\nde plus ; un fichier en trop ne s'efface pas : « jamais une suppression »)."
if len(sys.argv) < 3 or sys.argv[1] in ("-h", "--help"):  # l'aide, sans rien lire
    print(USAGE)
    sys.exit(0 if sys.argv[1:2] in (["-h"], ["--help"]) else 2)
NO, SORTIE = sys.argv[1], sys.argv[2]
AVEC_COMPOSANTS = "--composants" in sys.argv
SANS_CATALOGUE = "--sans-catalogue" in sys.argv
if AVEC_COMPOSANTS and SANS_CATALOGUE:
    sys.exit("--composants ou --sans-catalogue : l'un ou l'autre (rien n'est lu)")
os.makedirs(SORTIE, exist_ok=True)


class SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):  # une redirection renverrait l'en-tête Authorization ailleurs
        return None


OUVREUR = urllib.request.build_opener(SansRedirection)
cle = acces_base.jeton()
cle = cle[0] if isinstance(cle, tuple) else cle
if not (isinstance(cle, str) and cle.startswith("eg_")):
    sys.exit("jeton d'Eve introuvable ou de forme inattendue (rien n'est affiché)")
ENTETES = {"Authorization": "Bearer " + cle, "Accept": "application/json",
           "User-Agent": "lire_gabarit_eg.py (Estimateur)"}
del cle


def get(route):
    req = urllib.request.Request(SITE + route, headers=ENTETES, method="GET")
    try:
        with OUVREUR.open(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 429:
            sys.exit("429 : trop d'essais. Attendre 15 minutes, sans réessayer.")
        return e.code, e.read().decode("utf-8", "replace")[:300]


def garder(nom, donnees):
    with open(os.path.join(SORTIE, nom), "w", encoding="utf-8") as f:
        json.dump(donnees, f, ensure_ascii=False, indent=1)


s, gab = get(f"/metre/api/metre/layer-templates/{NO}")
print("gabarit", NO, ":", s)
if s != 200:
    sys.exit(str(gab))
garder(f"gabarit_{NO}.json", gab)
print("  clés :", list(gab.keys())[:15] if isinstance(gab, dict) else type(gab).__name__)
if SANS_CATALOGUE:
    print("--sans-catalogue : le gabarit seul ; aucun produits.json")
    sys.exit(0)

s, prod = get("/metre/api/metre/products")
print("produits :", s)
if s != 200:
    sys.exit(str(prod))
garder("produits.json", prod)
liste = prod if isinstance(prod, list) else prod.get("items") or prod.get("products") or []
print("  nombre :", len(liste), "; clés d'un produit :", list(liste[0].keys())[:20] if liste else "—")

if AVEC_COMPOSANTS:
    composites = [p for p in liste if p.get("is_composite") or p.get("isComposite") or p.get("type") == "composite"]
    print("  composites :", len(composites))
    comp = {}
    for i, p in enumerate(composites, 1):
        s, c = get(f"/metre/api/metre/products/{p['id']}/components")
        if s != 200:
            sys.exit(f"composants du produit {p['id']} : {s} {c}")
        comp[str(p["id"])] = c
        time.sleep(0.4)
    garder("composants.json", comp)
    print("  composants lus :", len(comp))
