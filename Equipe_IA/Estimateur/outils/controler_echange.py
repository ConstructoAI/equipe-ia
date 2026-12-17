# -*- coding: utf-8 -*-
r"""Contrôle un fichier d'échange « metre_echange » v1 AVANT de le geler et de le passer à l'import d'EG.

Contrôles (tout écart est une ERREUR, sauf les AVERTISSEMENTS signalés) :
 1. format et version ;
 2. clés uniques (groupes, calques, mesures) ; noms uniques (groupes, calques ; composites et produits par nom et
    catégorie) ;
 3. parents existants : groupe et composite de chaque calque, produits de chaque composite, calque de chaque mesure,
    mesure parente de chaque déduction (même calque, même étiquette, même page, même type, elle-même non déduite) ;
 4. pages valides : page calibrée, dans le PDF (1 à pages_total), points dans la page NON tournée, calibration
    cohérente (scale_factor = reference_length / pixel_length ; pdf_base_scale = 1 partout) ;
 5. valeurs contre géométrie : polyligne = longueur × échelle ; aire = aire × échelle² ; compte = nombre de points
    (tolérance : 1e-6 relatif, ou l'erreur d'arrondi des points si source.decimales_points est donné) ;
 6. étiquettes dans les bom_inputs de la recette du calque (sinon le moteur les ignore : AVERTISSEMENT) ; saisies
    déclarées ; variable cible déclarée (sinon AVERTISSEMENT : le moteur l'ignore et le dit) ;
 6b. une saisie qui passe avant des tracés (AVERTISSEMENT seulement) : une saisie de composite_inputs gagne dès qu'elle
    est un nombre fini, 0 compris (comme au serveur d'EG ; moteur_metre.py). D'où deux cas : une saisie qui porte le
    nom d'une étiquette tracée dans son calque (ses tracés ne comptent pas) ; une saisie à 0 d'une variable traçable (un
    compte, une longueur, une aire : préfixe nb_, perimetre_, longueur_, surface_, aire_ ; sauf si la description de la
    recette dit que 0 est voulu, « DEFAUT 0 » ou « LAISSER A 0 »), qui ferait ignorer un tracé ajouté plus tard dans la
    page. La règle : la laisser absente ;
 7. attendu : chaque ligne du bordereau rattachée à un calque et à un produit de SA recette ; sommes par calque
    recalculées depuis les mesures ;
 8. rejeu : le moteur, nourri SEULEMENT de ce fichier (catalogue, calques, saisies, mesures en points PDF),
    redonne-t-il le bordereau attendu ligne à ligne, et les variables attendues ? metre\moteur_metre.py (la
    reproduction locale du serveur), dans le dossier parent de ce contrôle ; et, si on le lui donne (--programme, ou la
    variable BM_RACINE), metre_core.metre_bordereau d'un programme Métré local (importé en LECTURE, sans __pycache__) ;
 9. repère (si un instantané des mesures de l'entreprise est fourni : --instantane) : pour chaque sommet, le sommet de
    même étiquette le plus proche dans ses mesures (même page) ; part des sommets concordants (8 pt ou moins),
    décalage médian, contre un témoin faux (la page affichée prise pour la page non tournée) ;
10. soffite au périmètre ET à l'aire (AVERTISSEMENT seulement) : dans un calque dont la recette déclare
    perimetre_soffite et surface_soffite (la recette du soffite), une aire surface_soffite recouverte, sur SA page, par
    une polyligne perimetre_soffite (et longueur_facia, si la description de la recette l'interdit aussi) : plus de
    2 × SOFFITE_TOL_PT de la polyligne dans l'aire ou à SOFFITE_TOL_PT de son bord. En indice, une bande de débord
    (rectangle de 3 pi de large au plus) sans recouvrement sur sa page, dont le long côté × un facteur de pente du barème
    redonne à 0,1 % une polyligne d'une AUTRE page (la rive tracée en vraie grandeur à l'élévation).

Un modèle : on le COPIE dans <dossier de travail>\metre\outils\ (et le moteur dans <dossier de travail>\metre\) ; il
ne se lance jamais depuis Equipe_IA\Estimateur\outils\.
    python controler_echange.py <echange.json> [--instantane instantane.json | --sans-instantane] [--sans-rejeu]
                                [--programme dossier_backend]
L'échange se nomme toujours : il n'y en a pas par défaut.
Code de sortie : 0 si aucune ERREUR.
"""
import argparse
import collections
import importlib
import json
import math
import os
import statistics
import sys
import unicodedata

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
METRE = os.path.dirname(ICI)
# Aucun échange par défaut : on le nomme. Aucun instantané de l'entreprise par défaut (métré à l'aveugle : le point 9
# ne s'applique pas). Le programme Métré local, facultatif : --programme, ou la variable BM_RACINE (jamais de chemin en
# dur) ; sans lui, le seul moteur local rejoue l'échange.
INSTANTANE = None
PROGRAMME = os.path.join(os.environ["BM_RACINE"], "Metre", "backend") if os.environ.get("BM_RACINE") else None
TYPES = {"area", "polyline", "distance", "perimeter", "count"}
LINEAIRES = {"polyline", "distance", "perimeter"}
TOL = 1e-6
CONCORDANT_PT = 8.0
NOTES_CALQUE_MAX = 1000
# 10. soffite au périmètre ET à l'aire (en points PDF de la page non tournée) : la tolérance du bord et la part
#     notable
SOFFITE_TOL_PT = 3.0  # deux tracés du même trait, posés de part et d'autre d'un trait épais ; < 1/3 du plus
                             # étroit débord usuel (1'-0" = 9 pt au 1/8") : un débord voisin n'est pas pris
SOFFITE_MIN_PT = 2.0 * SOFFITE_TOL_PT  # plus qu'un simple contact au bout ou au coin (≤ 2 × la tolérance)
SOFFITE_PAS_PT = 0.25  # le pas d'échantillonnage d'un segment
PENTES_BAREME = (3, 4, 5, 6, 6.5, 7, 8, 9, 10, 11, 12)  # le barème des pentes des recettes du catalogue (x/12)
SOFFITE_INDICE_REL = 0.001  # l'indice d'une autre page : 0,1 % entre la polyligne et le long côté × √(p² + 144) / 12
SOFFITE_BANDE_PI = 3.0  # une bande de débord : 3 pi de large au plus, et au moins 3 fois plus longue que large


class Rapport:
    def __init__(self):
        self.erreurs, self.avertissements, self.faits = [], [], []

    def erreur(self, s):
        self.erreurs.append(s)

    def avert(self, s):
        self.avertissements.append(s)

    def fait(self, s):
        self.faits.append(s)


def _xy(p):
    return float(p["x"]), float(p["y"])


def longueur(pts, fermer=False):
    s = sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1))
    return s + (math.dist(pts[-1], pts[0]) if fermer and len(pts) > 2 else 0.0)


def aire(pts):
    return abs(sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1]
                   for i in range(len(pts)))) / 2.0


def proche(a, b):
    return abs(a - b) <= TOL * max(1.0, abs(a), abs(b))


def doublons(valeurs):
    return [k for k, n in collections.Counter(valeurs).items() if n > 1]


# ============================================================================================== contrôles 1 à 7
def controler(d, R):
    # 1. format
    if d.get("format") != "metre_echange" or d.get("version") != 1:
        R.erreur("format « %s » version %s (attendu metre_echange v1)" % (d.get("format"), d.get("version")))
    for s in ("source", "projet", "document", "pages", "catalogue", "groupes", "calques", "mesures", "attendu"):
        if s not in d:
            R.erreur("section « %s » absente" % s)
    if R.erreurs:
        return None

    # 2. clés et noms uniques
    grp, cal, mes = d["groupes"], d["calques"], d["mesures"]
    comps, prods = d["catalogue"]["composites"], d["catalogue"]["produits"]
    for nom, vals in (("groupes.cle", [g["cle"] for g in grp]), ("groupes.nom", [g["nom"] for g in grp]),
                      ("calques.cle", [c["cle"] for c in cal]), ("calques.nom", [c["nom"] for c in cal]),
                      ("mesures.cle", [m["cle"] for m in mes]),
                      ("composites (nom, catégorie)", [(c["nom"], c["categorie"]) for c in comps]),
                      ("produits (nom, catégorie)", [(p["nom"], p["categorie"]) for p in prods]),
                      ("calques.ordre", [c["ordre"] for c in cal])):
        dbl = doublons(vals)
        if dbl:
            R.erreur("%s en double : %s" % (nom, dbl[:5]))
    R.fait("clés uniques : %d groupes, %d calques, %d mesures ; %d composites et %d produits uniques par nom et "
           "catégorie" % (len(grp), len(cal), len(mes), len(comps), len(prods)))
    # 2b. la note d'un calque : 1 000 caractères au plus (la borne de l'import d'EG, qui répond 422 « String should have
    #     at most 1000 characters (body.notes) »)
    trop = [(c["nom"], len(c.get("notes") or "")) for c in cal if len(c.get("notes") or "") > NOTES_CALQUE_MAX]
    for nom, n in trop:
        R.erreur("calque « %s » : note de %d caractères, au-delà de %d (la borne d'EG : l'import la refuse, 422)"
                 % (nom, n, NOTES_CALQUE_MAX))
    if not trop:
        lg = max((len(c.get("notes") or ""), c["nom"]) for c in cal) if cal else (0, "—")
        R.fait("notes des calques : %d caractères au plus (« %s ») ; borne d'EG %d" % (lg[0], lg[1], NOTES_CALQUE_MAX))

    # 3. parents
    G = {g["cle"]: g for g in grp}
    C = {c["cle"]: c for c in cal}
    CN = {c["nom"]: c for c in cal}
    K = {(c["nom"], c["categorie"]): c for c in comps}
    PR = {(p["nom"], p["categorie"]): p for p in prods}
    M = {m["cle"]: m for m in mes}
    n_ref = 0
    for c in cal:
        if c.get("groupe_cle") is not None and c["groupe_cle"] not in G:
            R.erreur("calque %s : groupe %s inexistant" % (c["cle"], c["groupe_cle"]))
        if c.get("composite") is not None:
            n_ref += 1
            if (c["composite"]["nom"], c["composite"]["categorie"]) not in K:
                R.erreur("calque %s : composite « %s » (%s) absent du catalogue" % (
                    c["cle"], c["composite"]["nom"], c["composite"]["categorie"]))
    for k in comps:
        ordres = [x["ordre"] for x in k["composants"]]
        if doublons(ordres):
            R.avert("composite « %s » : ordres de composants en double %s" % (k["nom"], doublons(ordres)))
        for x in k["composants"]:
            if (x["enfant_nom"], x["enfant_categorie"]) not in PR:
                R.erreur("composite « %s » : produit « %s » (%s) absent du catalogue" % (
                    k["nom"], x["enfant_nom"], x["enfant_categorie"]))
    n_ded = 0
    for m in mes:
        if m["calque_cle"] not in C:
            R.erreur("mesure %s : calque %s inexistant" % (m["cle"], m["calque_cle"]))
            continue
        md = m.get("metadata") or {}
        par = md.get("parentMeasurementId")
        if md.get("isDeduction"):
            n_ded += 1
            p = M.get(par)
            if p is None:
                R.erreur("déduction %s : parent %s inexistant" % (m["cle"], par))
            elif (p["calque_cle"], p["label"], p["page"], p["type"]) != (m["calque_cle"], m["label"], m["page"],
                                                                          m["type"]):
                R.erreur("déduction %s : parent %s d'un autre calque, étiquette, page ou type" % (m["cle"], par))
            elif (p.get("metadata") or {}).get("isDeduction"):
                R.erreur("déduction %s : son parent %s est lui-même une déduction" % (m["cle"], par))
        elif par is not None:
            R.avert("mesure %s : parentMeasurementId sans isDeduction" % m["cle"])
    R.fait("parents : %d calques rattachés à un composite existant, %d composants rattachés à un produit existant, %d "
           "déductions dont le parent existe (même calque, étiquette, page et type)" % (
               n_ref, sum(len(k["composants"]) for k in comps), n_ded))

    # 4. pages
    doc = d["document"]
    total = doc.get("pages_total")
    larg, haut = float(doc.get("largeur_pt", 612.0)), float(doc.get("hauteur_pt", 792.0))
    try:
        import fitz
        if os.path.isfile(doc["pdf"]):
            pdf = fitz.open(doc["pdf"])
            if total is not None and pdf.page_count != total:
                R.erreur("document : pages_total %s, mais le PDF a %d pages" % (total, pdf.page_count))
            total = pdf.page_count
            dims = {(pg.mediabox.width, pg.mediabox.height) for pg in pdf}
            if dims != {(larg, haut)}:
                R.erreur("document : pages de %s pt, déclarées %s × %s" % (dims, larg, haut))
            R.fait("PDF relu par PyMuPDF : %d pages de %g × %g pt (non tournées), rotation %s" % (
                pdf.page_count, larg, haut, sorted({pg.rotation for pg in pdf})))
        else:
            R.avert("PDF introuvable : %s" % doc["pdf"])
    except ImportError:
        R.avert("PyMuPDF absent : pages contrôlées contre pages_total déclaré seulement")
    PG = {}
    for p in d["pages"]:
        cb = p["calibration"]
        if p["page"] in PG:
            R.erreur("page %s calibrée deux fois" % p["page"])
        PG[p["page"]] = cb
        if not (isinstance(p["page"], int) and 1 <= p["page"] <= (total or 10 ** 9)):
            R.erreur("page %s hors du document (1 à %s)" % (p["page"], total))
        if not proche(cb["scale_factor"], cb["reference_length"] / cb["pixel_length"]):
            R.erreur("page %s : scale_factor %s ≠ %s / %s" % (p["page"], cb["scale_factor"], cb["reference_length"],
                                                             cb["pixel_length"]))
        if cb.get("pdf_base_scale") != 1.0 or cb.get("unit") != "ft":
            R.erreur("page %s : pdf_base_scale %s, unité %s (attendu 1 et ft)" % (p["page"], cb.get("pdf_base_scale"),
                                                                                 cb.get("unit")))
    hors = 0
    for m in mes:
        if m["page"] not in PG:
            R.erreur("mesure %s : page %s sans calibration" % (m["cle"], m["page"]))
        if (m.get("metadata") or {}).get("pdfBaseScale") != 1.0:
            R.erreur("mesure %s : metadata.pdfBaseScale ≠ 1" % m["cle"])
        for q in m["points"]:
            x, y = _xy(q)
            if not (0.0 <= x <= larg and 0.0 <= y <= haut):
                hors += 1
    if hors:
        R.erreur("%d sommets hors de la page non tournée (%g × %g pt)" % (hors, larg, haut))
    R.fait("pages : %s calibrées, toutes dans le PDF ; %d sommets, tous dans la page ; mesures par page %s" % (
        sorted(PG), sum(len(m["points"]) for m in mes), dict(sorted(collections.Counter(m["page"] for m in mes)
                                                                    .items()))))

    # 5. valeurs contre géométrie (tolérance : 1e-6 relatif, ou l'erreur d'arrondi déclarée des points)
    dec = (d.get("source") or {}).get("decimales_points")
    e = 0.5 * 10.0 ** -dec if isinstance(dec, int) else 0.0  # erreur maximale d'une coordonnée, en pt
    pire = collections.defaultdict(float)
    for m in mes:
        if m["type"] not in TYPES:
            R.erreur("mesure %s : type « %s » inconnu" % (m["cle"], m["type"]))
            continue
        if m.get("unit") != "ft":
            R.erreur("mesure %s : unité « %s » (attendu ft)" % (m["cle"], m.get("unit")))
        pts = [_xy(q) for q in m["points"]]
        sf = PG.get(m["page"], {}).get("scale_factor")
        if sf is None:
            continue
        if m["type"] == "count":
            calc, mini, borne = float(len(pts)), 1, 0.0
        elif m["type"] == "area":
            calc, mini = aire(pts) * sf * sf, 3
            borne = 2.0 * math.sqrt(2.0) * e * longueur(pts, fermer=True) * sf * sf
        else:
            calc, mini = longueur(pts, fermer=(m["type"] == "perimeter")) * sf, 2
            borne = 2.0 * math.sqrt(2.0) * e * max(1, len(pts) - 1) * sf
        if len(pts) < mini:
            R.erreur("mesure %s : %d points pour un type %s" % (m["cle"], len(pts), m["type"]))
        v = float(m["value"])
        tol = max(TOL * max(1.0, abs(v)), borne)
        pire[m["type"]] = max(pire[m["type"]], abs(calc - v) / tol if tol else 0.0)
        if abs(calc - v) > tol:
            R.erreur("mesure %s (%s) : valeur %.6f, géométrie × échelle %.6f" % (m["cle"], m["type"], v, calc))
    R.fait("valeurs contre géométrie : %d mesures ; plus grand écart / tolérance : %s (tolérance = max(1e-6 relatif, "
           "arrondi des points à %s décimales))" % (len(mes), {k: round(v, 3) for k, v in sorted(pire.items())}, dec))

    # 6. étiquettes, saisies, cible
    hors_rec = collections.Counter()
    for c in cal:
        k = K.get((c["composite"]["nom"], c["composite"]["categorie"])) if c.get("composite") else None
        noms = {i["name"] for i in (k["bom_inputs"] if k else []) if isinstance(i, dict) and i.get("name")}
        for v in (c.get("composite_inputs") or {}):
            if v not in noms:
                R.erreur("calque %s : saisie « %s » absente de la recette" % (c["nom"], v))
        if c.get("bom_var_target") and c["bom_var_target"] not in noms:
            R.avert("calque %s : variable cible « %s » non déclarée par sa recette (le moteur l'ignore et le dit ; "
                    "tel quel dans la structure d'origine)" % (c["nom"], c["bom_var_target"]))
        for m in mes:
            if m["calque_cle"] == c["cle"] and m["label"] not in noms:
                hors_rec[(c["nom"], m["label"])] += 1
    for (cn, lb), n in sorted(hors_rec.items()):
        R.avert("étiquette hors recette : « %s » au calque %s (%d mesure(s), ignorée(s) par le moteur)" % (lb, cn, n))
    types_lbl = collections.defaultdict(set)
    for m in mes:
        types_lbl[(m["calque_cle"], m["label"])].add("lineaire" if m["type"] in LINEAIRES else m["type"])
    for (cc, lb), ts in types_lbl.items():
        if len(ts) > 1:
            R.avert("calque %s : étiquette « %s » de plusieurs types %s" % (cc, lb, sorted(ts)))
    R.fait("étiquettes : %d mesures sur %d dans la recette de leur calque ; %d saisies, toutes déclarées" % (
        len(mes) - sum(hors_rec.values()), len(mes), sum(len(c.get("composite_inputs") or {}) for c in cal)))

    # 6b. une saisie qui passe avant des tracés (une saisie finie, 0 compris, gagne). Traçable : un nom en nb_,
    # perimetre_, longueur_, surface_ ou aire_, sauf si la description de la recette dit que 0 est sa valeur voulue
    # (« DEFAUT 0 », « LAISSER A 0 »). Un choix (type_…) ne se trace pas.
    prefixes = ("nb_", "perimetre_", "longueur_", "surface_", "aire_")

    def _sans_accents(s):
        return "".join(ch for ch in unicodedata.normalize("NFD", s or "") if unicodedata.category(ch) != "Mn").upper()

    n6b = 0
    for c in cal:
        k = K.get((c["composite"]["nom"], c["composite"]["categorie"])) if c.get("composite") else None
        descr = {i["name"]: _sans_accents(i.get("description")) for i in (k["bom_inputs"] if k else [])
                 if isinstance(i, dict) and i.get("name")}
        traces = collections.Counter(m["label"] for m in mes if m["calque_cle"] == c["cle"])
        for v, val in (c.get("composite_inputs") or {}).items():
            if isinstance(val, bool) or not isinstance(val, (int, float)) or not math.isfinite(val):
                continue
            zero_voulu = "DEFAUT 0" in descr.get(v, "") or "LAISSER A 0" in descr.get(v, "")
            if traces.get(v):
                n6b += 1
                R.avert("calque %s : saisie « %s » = %g ET %d tracé(s) étiqueté(s) « %s » : la saisie passe avant les "
                        "tracés, qui ne comptent pas" % (c["nom"], v, val, traces[v], v))
            elif val == 0 and v.startswith(prefixes) and not v.endswith("_nb_points") and not zero_voulu:
                n6b += 1
                R.avert("calque %s : saisie « %s » = 0 d'une variable traçable : un tracé ajouté dans la page ne "
                        "compterait pas (la saisie gagne, 0 compris) ; la laisser absente" % (c["nom"], v))
    R.fait("6b. saisies qui passent avant des tracés : %d avertissement(s)" % n6b)

    # 7. attendu
    att = d["attendu"]
    bl = att["bordereau"]
    if att.get("lignes") is not None and att["lignes"] != len(bl):
        R.erreur("attendu : %d lignes, déclarées %s" % (len(bl), att["lignes"]))
    for i, ln in enumerate(bl, 1):
        c = C.get(ln.get("calque_cle")) or CN.get(ln["calque"])
        if c is None or c["nom"] != ln["calque"]:
            R.erreur("attendu, ligne %d : calque « %s » (%s) introuvable" % (i, ln["calque"], ln.get("calque_cle")))
            continue
        p = PR.get((ln["produit"], ln["categorie"]))
        if p is None:
            R.erreur("attendu, ligne %d : produit « %s » (%s) absent du catalogue" % (i, ln["produit"],
                                                                                  ln["categorie"]))
            continue
        k = K.get((c["composite"]["nom"], c["composite"]["categorie"])) if c.get("composite") else None
        if not k or not any((x["enfant_nom"], x["enfant_categorie"]) == (ln["produit"], ln["categorie"])
                            for x in k["composants"]):
            R.erreur("attendu, ligne %d : « %s » n'est pas dans la recette du calque %s" % (i, ln["produit"],
                                                                                         c["nom"]))
        if ln["unite"] != p["unite"]:
            R.erreur("attendu, ligne %d : unité %s, produit en %s" % (i, ln["unite"], p["unite"]))
        if not (isinstance(ln["quantite"], (int, float)) and math.isfinite(ln["quantite"]) and ln["quantite"] > 0):
            R.erreur("attendu, ligne %d : quantité %s" % (i, ln["quantite"]))
    som = collections.defaultdict(lambda: collections.defaultdict(float))
    for m in mes:
        som[C[m["calque_cle"]]["nom"]][m["label"]] += (-1 if (m.get("metadata") or {}).get("isDeduction") else 1) \
            * float(m["value"])
    ec_som = 0
    decl = att.get("sommes_par_calque") or {}
    for cn in set(som) | set(decl):
        for lb in set(som.get(cn, {})) | set(decl.get(cn, {})):
            if not proche(som.get(cn, {}).get(lb, 0.0), decl.get(cn, {}).get(lb, 0.0)):
                ec_som += 1
                R.erreur("sommes_par_calque : %s / %s = %s déclaré, %s recalculé" % (
                    cn, lb, decl.get(cn, {}).get(lb), som.get(cn, {}).get(lb)))
    R.fait("attendu : %d lignes, chacune rattachée à son calque et à un produit de sa recette ; sommes par calque : %d "
           "étiquettes recalculées depuis les mesures, %d écart" % (len(bl), sum(len(v) for v in som.values()),
                                                                     ec_som))
    return dict(G=G, C=C, K=K, PR=PR, M=M, PG=PG)


# ============================================================================================== 8. rejeu
def _recette(k, PR):
    return {"variables": [{"name": i["name"], "unit": i.get("unit"), "default": i.get("default")}
                          for i in k["bom_inputs"] if isinstance(i, dict) and i.get("name")],
            "composants": [{"produit": y["enfant_nom"],
                            "unite": PR[(y["enfant_nom"], y["enfant_categorie"])]["unite"] or "un",
                            "formule": y["formule"], "qpu": y["quantite_par_unite"]}
                           for y in sorted(k["composants"], key=lambda y: y["ordre"])]}


def _moteur_local():
    if not os.path.isfile(os.path.join(METRE, "moteur_metre.py")):
        return None
    sys.path.insert(0, METRE)
    MM = importlib.import_module("moteur_metre")

    def evaluer(k, PR, mesures, entrees, cible):
        ms = [{"type": m["type"], "unit": m["unit"], "label": m["label"], "value": m["value"], "quantity": None,
               "points": [_xy(q) for q in m["points"]],
               "isDeduction": bool((m.get("metadata") or {}).get("isDeduction"))} for m in mesures]
        v, lignes, _av = MM.evaluer_recette(_recette(k, PR), ms, entrees, cible)
        return v, [(ln["produit"], ln["quantite"]) for ln in lignes]
    return evaluer


def _moteur_programme(dossier):
    """metre_core.metre_bordereau d'un programme Métré local, s'il est donné, rejoué comme dans son calculer() (sans
    base de données) ; None sans dossier, ou s'il n'y est pas."""
    if not dossier or not os.path.isfile(os.path.join(dossier, "metre_core", "metre_bordereau.py")):
        return None
    sys.path.insert(0, dossier)
    BORD = importlib.import_module("metre_core.metre_bordereau")

    def evaluer(k, PR, mesures, entrees, cible):
        scoped = [{"type": m["type"], "unit": m["unit"], "label": m["label"],
                   "value": float(m["value"]) if m["value"] is not None else None, "quantity": None,
                   "points": BORD._bom_points(m["points"]),
                   "isDeduction": bool((m.get("metadata") or {}).get("isDeduction"))} for m in mesures]
        used = set()
        for y in k["composants"]:
            used |= BORD._metre_extract_vars(y["formule"])
        inputs = BORD._bom_compute_inputs(k["bom_inputs"], scoped, entrees, {}, [], used, cible, [])
        declarees = BORD._metre_declared_vars(k["bom_inputs"])
        lignes = []
        for y in sorted(k["composants"], key=lambda y: y["ordre"]):
            f = (y["formule"] or "").strip()
            if f:
                ok, _msg = BORD._metre_validate_formula(f, declarees)
                if not ok:
                    continue
                q, err = BORD._metre_eval_formula(f, inputs)
                if err is not None or q is None or not math.isfinite(q):
                    continue
            else:
                q = float(y["quantite_par_unite"]) if y["quantite_par_unite"] is not None else 0.0
            if not math.isfinite(q) or q <= 0:
                continue
            lignes.append((y["enfant_nom"], q))
        return inputs, lignes
    return evaluer


def rejouer(d, R, x, nom_moteur, evaluer):
    par_calque = collections.defaultdict(list)
    for m in d["mesures"]:
        par_calque[m["calque_cle"]].append(m)
    obtenu, variables = {}, {}
    for c in d["calques"]:
        if not c.get("composite"):
            continue
        k = x["K"][(c["composite"]["nom"], c["composite"]["categorie"])]
        v, lignes = evaluer(k, x["PR"], par_calque.get(c["cle"], []), c.get("composite_inputs") or {},
                            c.get("bom_var_target"))
        variables[c["nom"]], obtenu[c["cle"]] = v, lignes
    attendu = collections.defaultdict(list)
    for ln in d["attendu"]["bordereau"]:
        attendu[ln["calque_cle"]].append((ln["produit"], ln["quantite"]))
    ecarts, arrondis = 0, []
    for cc in sorted(set(obtenu) | set(attendu)):
        a, o = sorted(attendu.get(cc, [])), sorted(obtenu.get(cc, []))
        if len(a) != len(o) or any(pa != po or abs(qa - qo) > 0.005 for (pa, qa), (po, qo) in zip(a, o)):
            ecarts += 1
            R.erreur("rejeu (%s) : calque %s : attendu seulement %s ; obtenu seulement %s" % (
                nom_moteur, cc, [z for z in a if z not in o], [z for z in o if z not in a]))
            continue
        # un attendu RECALCULÉ par le programme porte ses lignes arrondies à 2 décimales : admis, et dit
        arrondis += ["%s / %s : %s attendu, %s obtenu" % (cc, pa, qa, qo) for (pa, qa), (_po, qo) in zip(a, o)
                     if not proche(qa, qo)]
    if arrondis:
        R.avert("rejeu (%s) : %d ligne(s) à l'arrondi de 2 décimales du programme : %s" % (
            nom_moteur, len(arrondis), " ; ".join(arrondis)))
    n_var, ec_var = 0, 0
    for cn, vals in (d["attendu"].get("variables_resolues") or {}).items():
        for nom, val in vals.items():
            n_var += 1
            w = variables.get(cn, {}).get(nom)
            if w is None or not proche(float(val), float(w)):
                ec_var += 1
                R.erreur("rejeu (%s) : %s / %s = %s attendu, %s obtenu" % (nom_moteur, cn, nom, val, w))
    R.fait("rejeu par %s, nourri du seul fichier d'échange : %d lignes obtenues pour %d attendues, %d calque en écart ; "
           "%d variables comparées, %d écart" % (nom_moteur, sum(len(v) for v in obtenu.values()),
                                                len(d["attendu"]["bordereau"]), ecarts, n_var, ec_var))


# ============================================================================================== 9. repère
def repere(d, R, chemin):
    s = json.load(open(chemin, encoding="utf-8"))
    ref = collections.defaultdict(list)  # (page, étiquette) -> [(x, y)] ramenés à pdf_base_scale 1
    for m in s["mesures"]:
        e = (m.get("metadata") or {}).get("pdf_base_scale") or 1.0
        for q in m.get("points_pdf") or []:
            ref[(m["page_number"], m["label"])].append((q["x"] / e, q["y"] / e))
    larg = float(d["document"].get("largeur_pt", 612.0))
    for page in sorted({m["page"] for m in d["mesures"]}):
        vrai, faux, dxs, dys, n = [], [], [], [], 0
        for m in d["mesures"]:
            refs = ref.get((page, m["label"])) if m["page"] == page else None
            if not refs:
                continue
            for q in m["points"]:
                x, y = _xy(q)
                n += 1
                a, b = min(refs, key=lambda r: math.hypot(x - r[0], y - r[1]))
                dist = math.hypot(x - a, y - b)
                vrai.append(dist)
                if dist <= CONCORDANT_PT:
                    dxs.append(x - a)
                    dys.append(y - b)
                xa, ya = y, larg - x  # témoin FAUX : la page affichée prise pour la page non tournée
                faux.append(min(math.hypot(xa - r[0], ya - r[1]) for r in refs))
        if not n:
            continue
        part = sum(1 for v in vrai if v <= CONCORDANT_PT) / n
        part_faux = sum(1 for v in faux if v <= CONCORDANT_PT) / n
        dx = statistics.median(dxs) if dxs else float("nan")
        dy = statistics.median(dys) if dys else float("nan")
        med = statistics.median([v for v in vrai if v <= CONCORDANT_PT]) if dxs else float("nan")
        R.fait("repère, page %d : %d sommets ayant une mesure de même étiquette chez l'entreprise ; %d %% concordants "
               "(%g pt ou moins ; médiane %.2f pt ; décalage médian dx %+.2f, dy %+.2f pt) ; témoin faux : %d %%" % (
                   page, n, round(100 * part), CONCORDANT_PT, med, dx, dy, round(100 * part_faux)))
        if not dxs or abs(dx) > 1.0 or abs(dy) > 1.0 or part < 0.25 or part < 2 * part_faux:
            R.erreur("repère douteux à la page %d (concordants %d %%, témoin %d %%, décalage %.2f / %.2f pt)" % (
                page, round(100 * part), round(100 * part_faux), dx, dy))


# ============================================================================================== 10. soffite
def _sans_accents(s):
    return "".join(ch for ch in unicodedata.normalize("NFD", s) if not unicodedata.combining(ch)).lower()


def _dans_poly(x, y, poly):
    dedans, j = False, len(poly) - 1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i], poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            dedans = not dedans
        j = i
    return dedans


def _dist_seg(px, py, a, b):
    (ax, ay), (bx, by) = a, b
    dx, dy = bx - ax, by - ay
    t = ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy) if (dx or dy) else 0.0
    t = min(1.0, max(0.0, t))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def _dist_bord(x, y, poly):
    return min(_dist_seg(x, y, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly)))


def _dans_aire(x, y, poly, trous, tol):
    """Dans l'aire (moins ses déductions) ou à tol de son bord."""
    if not (_dans_poly(x, y, poly) or _dist_bord(x, y, poly) <= tol):
        return False
    return not any(_dans_poly(x, y, t) and _dist_bord(x, y, t) > tol for t in trous)


def _longueur_dans(pts, ferme, poly, trous, tol):
    """Longueur de la polyligne (en pt) dans l'aire ou à tol de son bord, par segments de SOFFITE_PAS_PT au plus."""
    segs = list(zip(pts, pts[1:])) + ([(pts[-1], pts[0])] if ferme and len(pts) > 2 else [])
    total = 0.0
    for (ax, ay), (bx, by) in segs:
        lg = math.hypot(bx - ax, by - ay)
        n = max(1, int(math.ceil(lg / SOFFITE_PAS_PT)))
        for i in range(n):
            t = (i + 0.5) / n
            if _dans_aire(ax + t * (bx - ax), ay + t * (by - ay), poly, trous, tol):
                total += lg / n
    return total


def _boites_proches(p, q, tol):
    return not (max(x for x, _ in p) + tol < min(x for x, _ in q) or max(x for x, _ in q) + tol < min(x for x, _ in p)
                or max(y for _, y in p) + tol < min(y for _, y in q) or max(y for _, y in q) + tol < min(y for _, y in p))


def _bande(poly, sf):
    """(long côté, largeur) en pi si l'aire est une bande de débord : un rectangle de SOFFITE_BANDE_PI de large au plus,
    au moins 3 fois plus long que large ; sinon None.
    """
    if len(poly) != 4 or not sf:
        return None
    c = [math.dist(poly[i], poly[(i + 1) % 4]) * sf for i in range(4)]
    if min(c) <= 0 or abs(c[0] - c[2]) > 0.01 * max(c[0], c[2]) or abs(c[1] - c[3]) > 0.01 * max(c[1], c[3]):
        return None
    lg, la = max(c[0], c[1]), min(c[0], c[1])
    if abs(aire(poly) * sf * sf - lg * la) > 0.01 * lg * la or la > SOFFITE_BANDE_PI or lg < 3.0 * la:
        return None
    return lg, la


def soffite(d, R, x):
    """10. Une portion de soffite se compte au périmètre OU à l'aire, jamais les deux (les descriptions de la recette
    du soffite : « Une portion calculée en SUPERFICIE ne doit pas être couverte aussi par le facia », « Laisser a 0 si
    tu calcules ce soffite-la au perimetre »). AVERTISSEMENTS seulement : l'estimateur tranche.
    """
    K, PG = x["K"], x["PG"]
    n_cal, n_aires, n_lignes, n_av, n_ind, avec_facia = 0, 0, 0, 0, 0, []
    for c in d["calques"]:
        k = K.get((c["composite"]["nom"], c["composite"]["categorie"])) if c.get("composite") else None
        if not k:
            continue
        decl = {i["name"]: i for i in k["bom_inputs"] if isinstance(i, dict) and i.get("name")}
        if not ("perimetre_soffite" in decl and "surface_soffite" in decl):
            continue
        n_cal += 1
        lin = {"perimetre_soffite"}
        if "longueur_facia" in decl and any("couverte aussi par le facia" in _sans_accents(decl[v].get("description") or "")
                                            for v in ("perimetre_soffite", "surface_soffite", "longueur_facia")
                                            if v in decl):
            lin.add("longueur_facia")
            avec_facia.append(c["nom"])
        mc = [m for m in d["mesures"] if m["calque_cle"] == c["cle"]]
        trous = collections.defaultdict(list)
        for m in mc:
            md = m.get("metadata") or {}
            if md.get("isDeduction") and m["type"] == "area" and md.get("parentMeasurementId") is not None:
                trous[md["parentMeasurementId"]].append([_xy(q) for q in m["points"]])
        aires = [m for m in mc if m["label"] == "surface_soffite" and m["type"] == "area" and len(m["points"]) >= 3
                 and not (m.get("metadata") or {}).get("isDeduction")]
        lignes = [m for m in mc if m["label"] in lin and m["type"] in LINEAIRES and len(m["points"]) >= 2
                  and not (m.get("metadata") or {}).get("isDeduction")]
        n_aires += len(aires)
        n_lignes += len(lignes)
        for a in aires:
            poly = [_xy(q) for q in a["points"]]
            sf = PG.get(a["page"], {}).get("scale_factor") or 0.0
            touches = []
            for ln in lignes:
                if ln["page"] != a["page"]:
                    continue
                pts = [_xy(q) for q in ln["points"]]
                if not _boites_proches(poly, pts, SOFFITE_TOL_PT):
                    continue
                ferme = ln["type"] == "perimeter"
                dans = _longueur_dans(pts, ferme, poly, trous.get(a["cle"], []), SOFFITE_TOL_PT)
                if dans > SOFFITE_MIN_PT:
                    tot = longueur(pts, fermer=ferme)
                    touches.append("%s %s sur %.1f pt, soit %.2f pi (%d %% de la polyligne)" % (
                        ln["label"], ln["cle"], dans, dans * sf, round(100.0 * dans / tot) if tot else 0))
            if touches:
                n_av += 1
                R.avert("soffite au périmètre ET à l'aire (contrôle 10) : calque %s, page %s : l'aire surface_soffite %s "
                        "(%.3f pi²) est recouverte par %s ; la recette veut l'un OU l'autre (« Laisser a 0 si tu "
                        "calcules ce soffite-la au perimetre »)" % (c["nom"], a["page"], a["cle"], float(a["value"]),
                                                                     " ; ".join(touches)))
                continue
            b = _bande(poly, sf)
            if b is None:
                continue
            ind = []
            for ln in lignes:
                sfl = PG.get(ln["page"], {}).get("scale_factor")
                if ln["page"] == a["page"] or not sfl:
                    continue
                vl = longueur([_xy(q) for q in ln["points"]], fermer=(ln["type"] == "perimeter")) * sfl
                for p in PENTES_BAREME:
                    f = math.sqrt(p * p + 144.0) / 12.0
                    if abs(vl - b[0] * f) <= SOFFITE_INDICE_REL * vl:
                        ind.append("%s %s (p. %s, %.3f pi) = %.3f pi × %.4f (pente %g/12)" % (
                            ln["label"], ln["cle"], ln["page"], vl, b[0], f, p))
                        break
            if ind:
                n_ind += 1
                R.avert("soffite au périmètre ET à l'aire ? (contrôle 10, indice d'une autre page) : calque %s, page %s : "
                        "la bande surface_soffite %s (%.2f × %.2f pi, %.3f pi²) n'a aucun tracé au périmètre sur sa page, "
                        "mais %s : la même rive, en plan et en vraie grandeur ? À revoir" % (
                            c["nom"], a["page"], a["cle"], b[0], b[1], float(a["value"]), " ; ".join(ind)))
    if n_cal:
        R.fait("soffite au périmètre ou à l'aire (contrôle 10) : %d calque(s) dont la recette déclare perimetre_soffite et "
               "surface_soffite ; %d aire(s), %d polyligne(s) (%s) ; tolérance du bord %g pt, part notable plus de %g pt ; "
               "%d aire(s) recouverte(s) sur leur page, %d indice(s) d'une autre page" % (
                   n_cal, n_aires, n_lignes, "perimetre_soffite et longueur_facia" if avec_facia else
                   "perimetre_soffite", SOFFITE_TOL_PT, SOFFITE_MIN_PT, n_av, n_ind))


# ============================================================================================== principal
def executer(fichier, instantane=INSTANTANE, rejeu=True, programme=PROGRAMME):
    d = json.load(open(fichier, encoding="utf-8"))
    R = Rapport()
    x = controler(d, R)
    if x is not None:
        soffite(d, R, x)
    if x is not None and rejeu:
        moteurs = [("moteur_metre.py (reproduction locale du serveur)", lambda: _moteur_local())]
        if programme:  # le programme Métré local, seulement s'il est donné
            moteurs.append(("le moteur du programme Métré local (metre_core.metre_bordereau)",
                            lambda: _moteur_programme(programme)))
        for nom, fab in moteurs:
            ev = fab()
            if ev is None:
                R.avert("rejeu impossible : %s introuvable" % nom)
            else:
                rejouer(d, R, x, nom, ev)
    if x is not None and instantane:
        if os.path.isfile(instantane):
            repere(d, R, instantane)
        else:
            R.avert("instantané des mesures de l'entreprise introuvable : repère non recoupé")
    return R


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("fichier", help="l'échange « metre_echange » v1 à contrôler (il n'y en a pas par défaut)")
    ap.add_argument("--instantane", default=INSTANTANE, help="l'instantané des mesures de l'entreprise (le point 9)")
    ap.add_argument("--sans-instantane", action="store_true", help="sans le point 9, même si --instantane est donné")
    ap.add_argument("--sans-rejeu", action="store_true")
    ap.add_argument("--programme", default=PROGRAMME, help="le dossier backend d'un programme Métré local (facultatif)")
    a = ap.parse_args()
    R = executer(a.fichier, None if a.sans_instantane else a.instantane, not a.sans_rejeu, a.programme)
    src = json.load(open(a.fichier, encoding="utf-8")).get("source", {})
    print("Contrôle de %s (empreinte %s, gel %s)" % (a.fichier, src.get("empreinte"), src.get("gel")))
    for s in R.faits:
        print("  OK   " + s)
    for s in R.avertissements:
        print("  AVERTISSEMENT  " + s)
    for s in R.erreurs:
        print("  ERREUR  " + s)
    print("Bilan : %d erreur(s), %d avertissement(s)" % (len(R.erreurs), len(R.avertissements)))
    return 1 if R.erreurs else 0


if __name__ == "__main__":
    sys.exit(main())
