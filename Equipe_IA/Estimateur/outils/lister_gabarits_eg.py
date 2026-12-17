r"""Lecture SEULE, en ligne, de la LISTE des gabarits du Métré d'Entrepreneur Général (GET seulement), au jeton d'Eve
qu'acces_base.py lit lui-même : le jeton ne s'affiche jamais, rien n'est écrit dans la base, et seuls l'id, le nom, la
date et le nombre de groupes et de calques de chaque gabarit s'affichent. Pour savoir quel est le dernier gabarit avant
de le lire par lire_gabarit_eg.py.

Usage, depuis le dossier de Mathieu : python -B -X utf8 outils/lister_gabarits_eg.py
acces_base.py se trouve depuis l'emplacement de ce fichier (Equipe_IA\Estimateur\outils → Equipe_IA\scripts).
"""
import json
import os
import sys
import urllib.error
import urllib.request

sys.dont_write_bytecode = True
if any(a in ("-h", "--help") for a in sys.argv[1:]):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(__doc__)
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


class SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):  # une redirection renverrait l'en-tête Authorization ailleurs
        return None


OUVREUR = urllib.request.build_opener(SansRedirection)
cle = acces_base.jeton()
cle = cle[0] if isinstance(cle, tuple) else cle
if not (isinstance(cle, str) and cle.startswith("eg_")):
    sys.exit("jeton introuvable ou de forme inattendue (rien n'est affiché)")
ENTETES = {"Authorization": "Bearer " + cle, "Accept": "application/json",
           "User-Agent": "lister_gabarits_eg.py (Estimateur)"}
del cle

req = urllib.request.Request(SITE + "/metre/api/metre/layer-templates", headers=ENTETES, method="GET")
try:
    with OUVREUR.open(req, timeout=60) as r:
        statut, donnees = r.status, json.loads(r.read().decode("utf-8"))
except urllib.error.HTTPError as e:
    sys.exit("GET layer-templates : %s" % e.code)
print("GET layer-templates :", statut)
liste = donnees if isinstance(donnees, list) else (donnees.get("items") or donnees.get("templates") or [])
if not liste:
    print("  aucune liste lisible ; clés :", list(donnees.keys())[:15] if isinstance(donnees, dict) else type(donnees).__name__)


def compte(g, *noms):
    for n in noms:
        v = g.get(n)
        if isinstance(v, list):
            return len(v)
        if isinstance(v, int):
            return v
    return "?"


for g in sorted(liste, key=lambda g: g.get("id") or 0):
    print("  nº %-4s %-22s créé %-26s groupes %-4s calques %s" % (
        g.get("id"), str(g.get("name") or g.get("nom"))[:22], str(g.get("created_at") or g.get("createdAt") or "")[:25],
        compte(g, "groups", "groupes", "group_count"), compte(g, "layers", "calques", "layer_count")))
