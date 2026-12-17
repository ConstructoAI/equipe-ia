# Lecture SEULE, en ligne : ce qui a changé dans un document du Métré d'Entrepreneur Général depuis l'import d'un
# métré de l'IA — les mesures ajoutées, retirées et corrigées dans la page. « Avant », c'est l'échange gardé sur le
# poste ; « après », ce que le serveur a aujourd'hui. La boucle d'apprentissage de l'Estimateur : chaque vraie
# correction a une cause, qui devient une leçon.
#
#   python -B -X utf8 outils/corrections_eg.py <document_id> "<echange.json>" [<sortie.json>]   (depuis le dossier de
#   Mathieu ; des barres obliques, pour que la commande marche dans Bash comme dans PowerShell)
#
# Comment il apparie : l'import marque chaque mesure qu'il écrit de metadata.passerelle = {signature, cle}, où `cle` est
# la clé de la mesure dans l'échange (« m001 ») et `signature`, l'empreinte de l'échange (16 chiffres : le sha256 de
# {source: {projet, empreinte, gel}, projet: projet.nom, document: document.nom}, trié et serré, comme le serveur). Une
# mesure du serveur sans cette marque, ou avec une autre signature, a été ajoutée dans la page ; une clé de l'échange
# qui n'est plus au serveur a été retirée ; une mesure marquée dont la géométrie, le calque, la page, le type,
# l'étiquette ou l'unité diffère a été corrigée. La valeur est dite à part : l'interface la recalcule au premier geste,
# une petite différence seule n'est pas une correction.
#
# Des GET seulement, au jeton d'Eve qu'acces_base.py lit lui-même : le jeton ne s'affiche jamais. Rien n'est écrit.
# Code de sortie : 0, le rapport fait ; 2, une erreur (réseau, 429, réponse inattendue, échange illisible).
# Les essais, hors ligne : essais_corrections_eg.py, à côté.
import hashlib
import json
import math
import os
import re
import sys
import urllib.error
import urllib.request
from collections import Counter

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
if len(sys.argv) < 3 or not sys.argv[1].isdigit():
    sys.exit("usage : corrections_eg.py <document_id> <echange.json> [<sortie.json>]")
DOC, ECHANGE = int(sys.argv[1]), sys.argv[2]
SORTIE = sys.argv[3] if len(sys.argv) > 3 else None
TOLERANCE_VALEUR = 0.005  # 0,5 % : en deçà, une valeur recalculée n'est pas une correction


class SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):  # une redirection renverrait l'en-tête Authorization ailleurs
        return None


OUVREUR = urllib.request.build_opener(SansRedirection)
cle = acces_base.jeton()
cle = cle[0] if isinstance(cle, tuple) else cle
if not (isinstance(cle, str) and cle.startswith("eg_")):
    sys.exit("jeton d'Eve introuvable ou de forme inattendue (rien n'est affiché)")
ENTETES = {"Authorization": "Bearer " + cle, "Accept": "application/json",
           "User-Agent": "corrections_eg.py (Estimateur)"}
del cle


def get(route):
    req = urllib.request.Request(SITE + route, headers=ENTETES, method="GET")
    try:
        with OUVREUR.open(req, timeout=120) as r:
            return r.status, json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("429 : trop d'essais. Attendre 15 minutes, sans réessayer.", file=sys.stderr)
            sys.exit(2)
        return e.code, e.read().decode("utf-8", "replace")[:300]
    except (urllib.error.URLError, TimeoutError) as e:
        print("le serveur ne répond pas :", e, file=sys.stderr)
        sys.exit(2)


def liste(v, *cles):
    if isinstance(v, list):
        return v
    if isinstance(v, dict):
        for k in cles + ("items",):
            if isinstance(v.get(k), list):
                return v[k]
    return None


def dict_de(v):
    """metadata_json, qu'il vienne en objet ou en texte JSON."""
    if isinstance(v, dict):
        return v
    if isinstance(v, str):
        try:
            v = json.loads(v)
        except ValueError:
            return {}
        return v if isinstance(v, dict) else {}
    return {}


def points(v):
    """Les points, en couples (x, y) : [[x, y], …] ou [{x, y}, …], ou leur texte JSON."""
    if isinstance(v, str):
        try:
            v = json.loads(v)
        except ValueError:
            return []
    out = []
    for p in v or []:
        if isinstance(p, dict):
            x, y = p.get("x"), p.get("y")
        elif isinstance(p, (list, tuple)) and len(p) >= 2:
            x, y = p[0], p[1]
        else:
            continue
        try:
            out.append((float(x), float(y)))
        except (TypeError, ValueError):
            pass
    return out


def memes_points(a, b, tol):
    return len(a) == len(b) and all(abs(p[0] - q[0]) <= tol and abs(p[1] - q[1]) <= tol for p, q in zip(a, b))


def nombre(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


# L'échange, et sa signature (la même règle que l'import).
try:
    e = json.load(open(ECHANGE, encoding="utf-8"))
except (OSError, ValueError) as x:
    print("l'échange ne se lit pas :", x, file=sys.stderr)
    sys.exit(2)
if not isinstance(e, dict) or e.get("format") != "metre_echange":
    print("ce n'est pas un « metre_echange »", file=sys.stderr)
    sys.exit(2)
src = e.get("source") or {}
ident = {"source": {"projet": src.get("projet"), "empreinte": src.get("empreinte"), "gel": src.get("gel")},
         "projet": (e.get("projet") or {}).get("nom"), "document": (e.get("document") or {}).get("nom")}
signature = hashlib.sha256(json.dumps(ident, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
                           .encode("utf-8")).hexdigest()[:16]
dec = src.get("decimales_points")
tol = 0.5 * 10 ** -int(dec) if isinstance(dec, int) and 0 <= dec <= 8 else 1e-3
calques_e = {c.get("cle"): c.get("nom") for c in e.get("calques") or [] if isinstance(c, dict)}
mesures_e = {m.get("cle"): m for m in e.get("mesures") or [] if isinstance(m, dict) and m.get("cle")}

# Le serveur : les calques (pour leur nom) et les mesures du document.
s, v = get(f"/metre/api/metre/documents/{DOC}/layers")
calques_s = liste(v, "layers") if s == 200 else None
s2, w = get(f"/metre/api/metre/documents/{DOC}/measurements")
mesures_s = liste(w, "measurements") if s2 == 200 else None
if calques_s is None or mesures_s is None:
    print(f"le document nº {DOC} : réponses {s} et {s2} inattendues", file=sys.stderr)
    sys.exit(2)
nom_calque = {c.get("id"): c.get("name") for c in calques_s if isinstance(c, dict)}
# Le catalogue : un calque ne compte au bordereau que lié à un composite du catalogue, et une saisie n'agit que sur une
# variable que ce composite déclare (comme au serveur) ; voir « sans effet », plus bas.
s3, x3 = get("/metre/api/metre/products")
produits_s = liste(x3, "products") if s3 == 200 else None
if produits_s is None:
    print(f"le catalogue du Métré : réponse {s3} inattendue", file=sys.stderr)
    sys.exit(2)

marques = Counter()
apparies, ajoutees = {}, []
for m in mesures_s:
    p = dict_de(m.get("metadata_json")).get("passerelle") or {}
    if isinstance(p, dict) and p.get("cle"):
        marques[p.get("signature")] += 1
    if isinstance(p, dict) and p.get("signature") == signature and p.get("cle") in mesures_e:
        apparies[p["cle"]] = m
    else:
        ajoutees.append(m)
if not apparies and marques:
    print(f"⚠ aucune mesure du document ne porte la signature de cet échange ({signature}) ; signatures vues : "
          f"{dict(marques)}. Est-ce le bon échange ?", file=sys.stderr)


def resume_s(m):
    return {"id": m.get("id"), "calque": nom_calque.get(m.get("layer_id"), m.get("layer_id")), "page": m.get("page_number"),
            "type": m.get("type"), "label": m.get("label"), "valeur": m.get("value"), "unite": m.get("unit"),
            "points": len(points(m.get("points"))), "maj": m.get("updated_at")}


def resume_e(m):
    return {"cle": m.get("cle"), "calque": calques_e.get(m.get("calque_cle"), m.get("calque_cle")), "page": m.get("page"),
            "type": m.get("type"), "label": m.get("label"), "valeur": m.get("value"), "unite": m.get("unit"),
            "points": len(points(m.get("points")))}


def echelle(md):
    """L'échelle des points d'une mesure : `pdf_base_scale` (la page) ou `pdfBaseScale` (l'échange)."""
    for cle in ("pdf_base_scale", "pdfBaseScale"):
        x = nombre(md.get(cle)) if isinstance(md, dict) else None
        if x and x > 0:
            return x
    return None


def comparer(me, ms):
    """(les champs changés, la valeur changée ?, rééchelonnée ?) — les points de l'échange comparés à ceux du serveur, et,
    si les deux échelles diffèrent, après la mise à l'échelle de la page (la page remet une mesure dans SES coordonnées au
    premier geste, `pdf_base_scale`, sans en changer la forme).
    """
    champs = []
    if calques_e.get(me.get("calque_cle"), me.get("calque_cle")) != nom_calque.get(ms.get("layer_id"), ms.get("layer_id")):
        champs.append("calque")
    for ce, cs in (("page", "page_number"), ("type", "type"), ("label", "label"), ("unit", "unit")):
        if (me.get(ce) or None) != (ms.get(cs) or None):
            champs.append(ce)
    pe, ps = points(me.get("points")), points(ms.get("points"))
    reechelonnee = False
    if not memes_points(pe, ps, tol):
        ee, es = echelle(me.get("metadata") or {}), echelle(dict_de(ms.get("metadata_json")))
        k = es / ee if ee and es else None
        if k and abs(k - 1) > 1e-9 and memes_points([(x * k, y * k) for x, y in pe], ps, tol * max(1.0, k)):
            reechelonnee = True
        else:
            champs.append("points")
    ve, vs = nombre(me.get("value")), nombre(ms.get("value"))
    ecart_valeur = ve is not None and vs is not None and abs(vs - ve) > TOLERANCE_VALEUR * max(abs(ve), 1e-9)
    return champs, ecart_valeur, reechelonnee


corrigees, valeurs, reechelonnees, inchangees = [], [], [], 0
for k, me in mesures_e.items():
    ms = apparies.get(k)
    if ms is None:
        continue
    champs, ecart_valeur, reech = comparer(me, ms)
    if champs:
        corrigees.append({"cle": k, "champs": champs + (["valeur"] if ecart_valeur else []), "avant": resume_e(me),
                          "apres": resume_s(ms)})
    elif ecart_valeur:
        valeurs.append({"cle": k, "avant": me.get("value"), "apres": ms.get("value"), "unite": ms.get("unit")})
    elif reech:
        reechelonnees.append({"cle": k, "id": ms.get("id"), "marque": True})
    else:
        inchangees += 1

# Une mesure qui a perdu sa marque (la page la retire parfois en la réenregistrant) : rapprochée de celle de l'échange
# restée sans pareille, par la page, le type, l'étiquette et le calque, puis comparée comme les autres.
cle_du = lambda me: (me.get("page"), me.get("type"), me.get("label"), calques_e.get(me.get("calque_cle"), me.get("calque_cle")))
cle_ds = lambda ms: (ms.get("page_number"), ms.get("type"), ms.get("label"), nom_calque.get(ms.get("layer_id"), ms.get("layer_id")))
orphelines = {k: me for k, me in mesures_e.items() if k not in apparies}
restent = []
for ms in ajoutees:
    pareilles = [k for k, me in orphelines.items() if cle_du(me) == cle_ds(ms)]
    if len(pareilles) != 1:
        restent.append(ms)
        continue
    k = pareilles[0]
    me = orphelines.pop(k)
    champs, ecart_valeur, reech = comparer(me, ms)
    if champs or ecart_valeur:
        corrigees.append({"cle": k, "champs": champs + (["valeur"] if ecart_valeur else []), "avant": resume_e(me),
                          "apres": resume_s(ms), "marque_perdue": True})
    else:
        reechelonnees.append({"cle": k, "id": ms.get("id"), "marque": False, "meme_geometrie": True,
                              "reechelonnee": reech})
ajoutees = restent
retirees = [resume_e(me) for me in orphelines.values()]


# Une mesure ajoutée dans la page qui ne compte pas (des points tracés dans un calque dont la saisie porte déjà le
# compte) : son étiquette est une saisie de son calque (`composite_inputs`), et une saisie finie gagne toujours au
# bordereau (au serveur, la saisie du calque passe avant les mesures). Classée à part, avec la saisie et sa valeur :
# celui qui lit la boucle voit tout de suite que la correction n'a rien changé au bordereau.
# La règle, la même qu'au serveur et que l'avis de la page du Métré :
#   - le calque est lié à un composite TROUVÉ au catalogue (sinon le serveur ne le calcule pas) ;
#   - la variable est DÉCLARÉE par ce composite (`bom_inputs`), et ce n'est pas une dérivée (`_perimetre`,
#     `_nb_points`, un palier `_nb_v8`) : pour une dérivée, le serveur apparie l'étiquette de la base, jamais son nom ;
#   - la saisie est finie : un NOMBRE fini, booléen exclu, 0 compris ; une chaîne, même « 5 », n'en est pas un ;
#   - l'étiquette du tracé se compare sans ses blancs, à la façon de Python (`str.strip()`, comme le serveur).
def fini(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


PALIER = re.compile(r"[^\n]+_nb_[vhc][1-9][0-9]*\n?\Z")  # un palier, comme le serveur le reconnaît


def derivee(nom):
    return nom.endswith("_perimetre") or nom.endswith("_nb_points") or PALIER.match(nom) is not None


def declarees(p):
    bi = p.get("bom_inputs")
    if isinstance(bi, str):
        try:
            bi = json.loads(bi)
        except ValueError:
            bi = None
    if not isinstance(bi, list):
        return set()
    return {i.get("name") for i in bi if isinstance(i, dict) and isinstance(i.get("name"), str) and i.get("name")}


declare_par = {str(p.get("id")): declarees(p) for p in produits_s if isinstance(p, dict) and p.get("id") is not None}
calque_s_de = {c.get("id"): c for c in calques_s if isinstance(c, dict)}
saisies_du = {c.get("id"): dict_de(c.get("composite_inputs")) for c in calques_s if isinstance(c, dict)}
sans_effet, restent = [], []
for ms in ajoutees:
    c_ = calque_s_de.get(ms.get("layer_id")) or {}
    decl = declare_par.get(str(c_.get("composite_id"))) if c_.get("composite_id") is not None else None
    s_ = saisies_du.get(ms.get("layer_id")) or {}
    lab = ms.get("label")
    nom = lab.strip() if isinstance(lab, str) else ""
    if decl and nom in decl and not derivee(nom) and nom in s_ and fini(s_[nom]):
        sans_effet.append({**resume_s(ms), "raison": "la saisie gagne", "saisie": nom, "valeur_saisie": s_[nom]})
    else:
        restent.append(ms)
ajoutees = restent


# Une mesure ajoutée SANS étiquette (par exemple dans un calque dont la variable cible n'est plus déclarée par son
# composite) : le serveur la compte dans la SEULE variable de son type (« l'auto-alimentation passe avant
# l'étiquette »), et une cible non déclarée est ignorée (son avertissement « cible IGNOREE, les quantites retombent au
# defaut ») :
#   - une surface (type `area`) va à la seule variable `surface_…` retenue du composite ; une ligne (`distance`,
#     `polyline`, `perimeter`), à la seule `longueur_…` ou `perimetre_…` retenue ; un compte, ou un autre type, ne va
#     nulle part ;
#   - la cible du calque (`bom_var_target`), si le composite la déclare et qu'une formule la retient, prend la place de
#     celle de sa classe : par son nom, sinon par son unité (pi2, m2, vg2 : une surface ; pi, m : une ligne) ;
#   - retenue : une formule d'un élément du composite la cite, ou cite sa dérivée (`_perimetre`, `_nb_points`, un
#     palier) ; si aucune formule ne cite de variable, toutes le sont (`retenue`, `variables_de`).
# Elle est sans effet si elle ne tombe dans aucune variable, ou si la variable où elle tombe ET ses dérivées déclarées
# (`_perimetre` et `_nb_points` d'une surface, `_nb_points` d'une ligne) ont chacune une saisie finie au calque : la
# saisie gagne. Sinon elle compte : elle reste « ajoutée », et le rapport dit où (`comptent`). Hors de cette règle, et
# donc « ajoutée » comme avant : un calque dont le composite n'est pas au catalogue, ou n'en est pas un (le serveur ne
# le calcule pas). Les surcharges globales (les `variables` d'un appel du bordereau) ne se voient pas d'ici ; une
# variable que nulle formule ne cite est comptée comme si elle servait (dans le doute, « compte »).
FONCTIONS = {"IF", "MIN", "MAX", "ROUND", "SUM", "ABS", "CEIL", "FLOOR"}  # les fonctions des formules du serveur
LIGNES = ("distance", "polyline", "perimeter")  # les mesures linéaires, pour le serveur
UNITES = {"pi": "ligne", "m": "ligne", "pi2": "surface", "m2": "surface", "vg2": "surface"}  # les unités du serveur


def variables_de(formule):
    """Les variables d'une formule, comme le serveur les lit : les noms, sans les fonctions ni un nom suivi de « ( ».
    Un caractère inconnu, ou un nombre à deux points : le serveur ne découpe pas, et la formule ne cite rien.
    """
    if formule is None:
        formule = ""
    if not isinstance(formule, str):
        return []
    jetons, i, n = [], 0, len(formule)
    while i < n:
        ch = formule[i]
        if ch.isspace():
            i += 1
        elif ch.isdigit() or ch == ".":
            j = i
            while j < n and (formule[j].isdigit() or formule[j] == "."):
                j += 1
            if formule[i:j].count(".") > 1:
                return []
            jetons.append(("nombre", formule[i:j]))
            i = j
        elif ch.isalpha() or ch == "_":
            j = i
            while j < n and (formule[j].isalnum() or formule[j] == "_"):
                j += 1
            jetons.append(("nom", formule[i:j]))
            i = j
        elif ch in "()+-*/<>=!,":
            jetons.append((ch, ch))
            i += 1
        else:
            return []
    out = []
    for k, (sorte, v) in enumerate(jetons):
        if sorte == "nom" and v.upper() not in FONCTIONS and v not in out \
                and not (k + 1 < len(jetons) and jetons[k + 1][0] == "("):
            out.append(v)
    return out


PALIER_BASE = re.compile(r"([^\n]+)_nb_[vhc][1-9][0-9]*\n?\Z")  # un palier, et sa variable de base (le groupe 1)


def base_de(nom):
    """La variable de base d'une dérivée, comme le serveur la cherche ; le nom tel quel sinon."""
    for suffixe in ("_nb_points", "_perimetre"):
        if nom.endswith(suffixe):
            return nom[: -len(suffixe)]
    m = PALIER_BASE.match(nom)
    return m.group(1) if m else nom


def retenue(nom, citees):
    if not citees:
        return True
    if nom in citees or nom + "_perimetre" in citees or nom + "_nb_points" in citees:
        return True
    return any(PALIER_BASE.match(x) and base_de(x) == nom for x in citees)


def classe_de(nom, unites):
    """La classe d'une variable cible, comme au serveur : une dérivée n'en a pas ; sinon le nom, puis l'unité déclarée."""
    if derivee(nom):
        return None
    if nom.startswith("surface_"):
        return "surface"
    if nom.startswith("longueur_") or nom.startswith("perimetre_"):
        return "ligne"
    u = unites.get(nom)
    return UNITES.get(u) if isinstance(u, str) else None


def json_ou(v):
    if isinstance(v, str):
        try:
            return json.loads(v)
        except ValueError:
            return None
    return v


def ou_tombe(sorte, p, cible):
    """(la variable où le serveur compte une mesure sans étiquette, ses dérivées déclarées, le pourquoi si aucune)."""
    bi = json_ou(p.get("bom_inputs"))
    entrees = [i for i in bi if isinstance(i, dict)] if isinstance(bi, list) else []
    noms = [i["name"] for i in entrees if isinstance(i.get("name"), str) and i["name"]]  # un doublon compte deux fois
    unites = {}
    for i in entrees:
        if isinstance(i.get("name"), str):
            unites.setdefault(i["name"], i.get("unit"))
    composants = json_ou(p.get("components"))
    citees = set()
    for c in composants if isinstance(composants, list) else []:
        if isinstance(c, dict):
            citees.update(variables_de(c.get("formula")))
    par_classe = {"surface": [n for n in noms if classe_de(n, {}) == "surface" and retenue(n, citees)],
                  "ligne": [n for n in noms if classe_de(n, {}) == "ligne" and retenue(n, citees)]}
    seule = {k: (l[0] if len(l) == 1 else None) for k, l in par_classe.items()}
    if isinstance(cible, str) and cible and cible in noms and retenue(cible, citees):
        k = classe_de(cible, unites)
        if k in seule:
            seule[k] = cible
    if sorte == "area":
        k = "surface"
    elif sorte in LIGNES:
        k = "ligne"
    else:
        return None, [], f"un tracé « {sorte} » sans étiquette ne va nulle part (seules une surface et une ligne se comptent seules)"
    v = seule[k]
    if v is None:
        quoi = "« surface_… »" if k == "surface" else "« longueur_… » ou « perimetre_… »"
        nb = len(par_classe[k])
        return None, [], (f"le composite n'a aucune variable {quoi} retenue" if nb == 0
                          else f"le composite a {nb} variables {quoi} retenues : aucune n'est seule")
    suffixes = ("_perimetre", "_nb_points") if k == "surface" else ("_nb_points",)
    return v, [v + s for s in suffixes if v + s in noms], None


produit_de = {str(p.get("id")): p for p in produits_s if isinstance(p, dict) and p.get("id") is not None}
comptent, restent = [], []
for ms in ajoutees:
    lab = ms.get("label")
    c_ = calque_s_de.get(ms.get("layer_id")) or {}
    p = produit_de.get(str(c_.get("composite_id"))) if c_.get("composite_id") is not None else None
    if (lab.strip() if isinstance(lab, str) else "") or not (isinstance(p, dict) and p.get("is_composite") is True):
        restent.append(ms)
        continue
    v_, derivees_, pourquoi = ou_tombe(ms.get("type"), p, c_.get("bom_var_target"))
    s_ = saisies_du.get(ms.get("layer_id")) or {}
    if v_ is None:
        sans_effet.append({**resume_s(ms), "raison": "aucune variable", "sans_etiquette": True, "detail": pourquoi,
                           "saisie": None, "valeur_saisie": None})
    elif all(n in s_ and fini(s_[n]) for n in [v_] + derivees_):
        sans_effet.append({**resume_s(ms), "raison": "la saisie gagne", "sans_etiquette": True, "saisie": v_,
                           "valeur_saisie": s_[v_], "saisies": {n: s_[n] for n in [v_] + derivees_}})
    else:
        comptent.append({**resume_s(ms), "compte_dans": v_, "derivees": derivees_})
        restent.append(ms)
ajoutees = restent

rapport = {
    "document": DOC, "echange": ECHANGE, "signature": signature, "signatures_vues": dict(marques),
    "compte": {"echange": len(mesures_e), "serveur": len(mesures_s), "inchangees": inchangees,
               "reechelonnees": len(reechelonnees), "corrigees": len(corrigees), "valeur_seule": len(valeurs),
               "ajoutees": len(ajoutees), "sans_effet": len(sans_effet), "retirees": len(retirees)},
    "reechelonnees": reechelonnees, "corrigees": corrigees, "valeur_seule": valeurs,
    "ajoutees": [resume_s(m) for m in ajoutees], "sans_effet": sans_effet, "retirees": retirees,
    "comptent": comptent,
}
if SORTIE:
    with open(SORTIE, "w", encoding="utf-8") as f:
        json.dump(rapport, f, ensure_ascii=False, indent=1)
c = rapport["compte"]
print(f"Document nº {DOC}, échange {signature} : {c['echange']} mesures à l'import, {c['serveur']} au serveur aujourd'hui.")
print(f"  inchangées {c['inchangees']} · rééchelonnées (même géométrie) {c['reechelonnees']} · corrigées {c['corrigees']} · "
      f"valeur seule {c['valeur_seule']} · ajoutées {c['ajoutees']} · ajoutées sans effet {c['sans_effet']} · "
      f"retirées {c['retirees']}")
for x in reechelonnees:
    print(f"  rééchelonnée : {x['cle']} (id {x['id']}){'' if x.get('marque') else ', marque perdue'}")
def ids(l):
    return f"{', '.join(str(y['id']) for y in l[:10])}{' …' if len(l) > 10 else ''}"


par_saisie, sans_var, sans_etiq_saisie, par_compte = {}, {}, {}, {}
for x in sans_effet:
    if x.get("raison") == "aucune variable":
        sans_var.setdefault((x["calque"], x["detail"]), []).append(x)
    elif x.get("sans_etiquette"):
        sans_etiq_saisie.setdefault((x["calque"], x["saisie"], str(x["valeur_saisie"])), []).append(x)
    else:
        par_saisie.setdefault((x["calque"], x["saisie"]), []).append(x)
for (calque, saisie), l in sorted(par_saisie.items(), key=str):
    print(f"  ajoutée(s) sans effet (la saisie gagne) : {len(l)} mesure(s) « {saisie} » au calque « {calque} », où la "
          f"saisie vaut {l[0]['valeur_saisie']} : rien ne change au bordereau (ids {ids(l)})")
for (calque, saisie, valeur), l in sorted(sans_etiq_saisie.items(), key=str):
    print(f"  ajoutée(s) sans effet (sans étiquette, elle tombe dans « {saisie} », où la saisie vaut {valeur}) : "
          f"{len(l)} mesure(s) au calque « {calque} » : rien ne change au bordereau (ids {ids(l)})")
for (calque, detail), l in sorted(sans_var.items(), key=str):
    print(f"  ajoutée(s) sans effet (sans étiquette, elle ne tombe dans aucune variable) : {len(l)} mesure(s) au calque "
          f"« {calque} » : {detail} (ids {ids(l)})")
for x in comptent:
    par_compte.setdefault((x["calque"], x["compte_dans"]), []).append(x)
for (calque, v), l in sorted(par_compte.items(), key=str):
    print(f"  ajoutée(s) sans étiquette qui compte(nt) : {len(l)} mesure(s) au calque « {calque} », dans « {v} » "
          f"(ids {ids(l)})")
par_calque = Counter(x["apres"]["calque"] for x in corrigees) + Counter(resume_s(m)["calque"] for m in ajoutees) \
    + Counter(x["calque"] for x in sans_effet) \
    + Counter(x["calque"] for x in retirees)
for calque, n in par_calque.most_common(15):
    print(f"  {n:4d}  {calque}")
if SORTIE:
    print("  le détail, avant → après :", SORTIE)
