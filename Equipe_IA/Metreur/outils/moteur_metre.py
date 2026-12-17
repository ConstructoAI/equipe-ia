# -*- coding: utf-8 -*-
r"""Moteur local du bordereau du Métré : les formules des composites et la résolution des variables d'un calque.

Un modèle : on le COPIE dans <dossier de travail>\metre\ ; le contrôle de l'échange (controler_echange.py, copié dans
metre\outils\) l'y cherche. Il reproduit, sans les importer, les règles du module Métré du serveur d'Entrepreneur
Général :
  - le langage des formules (CEIL, FLOOR, ROUND, MIN, MAX, SUM, ABS, IF, comparaisons 1/0) ;
  - la résolution des variables d'un calque et le déroulé des composants d'une recette.
Une seule différence voulue : CEIL tolère un dépassement de moins d'un milliardième au-dessus d'un entier (une erreur
d'arrondi des flottants ; CEIL_TOLERANCE ci-dessous), comme un programme Métré local. Le serveur ne l'a pas : les
deux ne diffèrent que dans ce cas-là.

Règles reproduites (vérifiées contre le serveur) :
  - ROUND est « half-up » comme JavaScript (ROUND(0,5) = 1), ROUND(x, n) passe par 10 ** n en flottant ;
  - une division par zéro, une variable absente ou une valeur illisible donnent NaN ; CEIL/FLOOR/ROUND laissent passer
    NaN ; MIN et MAX rendent NaN si un argument l'est ; IF évalue ses deux branches (arguments « empressés ») et prend
    la branche « sinon » si la condition vaut 0 ou NaN ; une comparaison avec NaN vaut 0 (sauf != qui vaut 1) ;
  - un composant sans formule prend sa quantité par unité ; une quantité nulle n'apparaît pas au bordereau ;
    une quantité négative est écartée (et signalée) ;
  - priorités de résolution d'une variable : saisie du calque, puis dérivées de palier, puis dérivées _nb_points /
    _perimetre, puis auto-alimentation (variable géométrique unique ou variable cible du calque), puis étiquette,
    puis défaut ; les variables de ratio nulles reprennent leur défaut (ou 1).

Aucune dépendance hors de la bibliothèque standard. Aucun accès réseau ni base de données.
"""
from __future__ import annotations

import math
import re

__all__ = ["evaluer_formule", "variables_formule", "valider_formule", "resoudre_variables", "evaluer_recette",
           "longueur_polyligne", "aire_polygone"]

# ======================================================================================================== formules
_FONCTIONS = {"IF": (3, 3), "ABS": (1, 1), "CEIL": (1, 1), "FLOOR": (1, 1), "ROUND": (1, 2),
              "MIN": (1, None), "MAX": (1, None), "SUM": (1, None)}
_CARACTERES = re.compile(r"^[a-zA-Z0-9_+\-*/()., <>=!\s]+$")
_COMPARAISONS = (">", "<", ">=", "<=", "==", "!=", "=", "<>")
_NAN = float("nan")
CEIL_TOLERANCE = 1e-9  # un dépassement de moins d'un milliardième au-dessus d'un entier ne fait pas monter CEIL


def _jetons(src):
    out, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if c.isspace():
            i += 1
        elif c.isdigit() or c == ".":
            j = i
            while j < n and (src[j].isdigit() or src[j] == "."):
                j += 1
            txt = src[i:j]
            if txt.count(".") > 1:
                raise ValueError("nombre invalide : %s" % txt)
            out.append(("n", txt))
            i = j
        elif c.isalpha() or c == "_":
            j = i
            while j < n and (src[j].isalnum() or src[j] == "_"):
                j += 1
            out.append(("id", src[i:j]))
            i = j
        elif c in "(),":
            out.append((c, c))
            i += 1
        elif src[i:i + 2] in (">=", "<=", "==", "!=", "<>"):
            out.append(("op", src[i:i + 2]))
            i += 2
        elif c in "+-*/<>=!":
            out.append(("op", c))
            i += 1
        else:
            raise ValueError("caractère inattendu : %s" % c)
    return out


class _Analyseur:
    """Descente récursive : comparaison < addition < multiplication < unaire < primaire."""

    def __init__(self, jetons):
        self.j, self.k, self.prof = jetons, 0, 0
        self.appels, self.variables = [], set()

    def _voir(self):
        return self.j[self.k] if self.k < len(self.j) else None

    def _prendre(self):
        t = self._voir()
        if t is None:
            raise ValueError("fin de formule prématurée")
        self.k += 1
        return t

    def expression(self):
        self.prof += 1
        if self.prof > 32:
            raise ValueError("formule trop imbriquée")
        try:
            g = self._somme()
            while True:
                t = self._voir()
                if t and t[0] == "op" and t[1] in _COMPARAISONS:
                    self._prendre()
                    g = ("op", t[1], g, self._somme())
                else:
                    return g
        finally:
            self.prof -= 1

    def _somme(self):
        g = self._produit()
        while True:
            t = self._voir()
            if t and t[0] == "op" and t[1] in "+-" and len(t[1]) == 1:
                self._prendre()
                g = ("op", t[1], g, self._produit())
            else:
                return g

    def _produit(self):
        g = self._unaire()
        while True:
            t = self._voir()
            if t and t[0] == "op" and t[1] in ("*", "/"):
                self._prendre()
                g = ("op", t[1], g, self._unaire())
            else:
                return g

    def _unaire(self):
        t = self._voir()
        if t and t[0] == "op" and t[1] in ("-", "+"):
            self._prendre()
            return ("neg" if t[1] == "-" else "pos", self._unaire())
        return self._primaire()

    def _primaire(self):
        t = self._prendre()
        if t[0] == "n":
            v = float(t[1])  # « . » seul lève ValueError, comme le serveur
            if not math.isfinite(v):
                raise ValueError("nombre hors limites : %s" % t[1])
            return ("n", v)
        if t[0] == "(":
            g = self.expression()
            if self._prendre()[0] != ")":
                raise ValueError("parenthèse fermante attendue")
            return g
        if t[0] == "id":
            s = self._voir()
            if s and s[0] == "(":
                self._prendre()
                nom = t[1].upper()
                args = []
                if self._voir() and self._voir()[0] != ")":
                    args.append(self.expression())
                    while self._voir() and self._voir()[0] == ",":
                        self._prendre()
                        args.append(self.expression())
                if self._prendre()[0] != ")":
                    raise ValueError("parenthèse fermante attendue")
                self.appels.append((nom, len(args)))
                return ("f", nom, args)
            self.variables.add(t[1])
            return ("v", t[1])
        raise ValueError("expression inattendue : %r" % (t[1],))


def _arrondi_js(x):
    """Math.round de JavaScript : demi vers +infini, NaN et infinis laissés passer."""
    if not math.isfinite(x):
        return x
    p = math.floor(x)
    return float(p + 1) if x - p >= 0.5 else float(p)


def _calcul(g, val):
    k = g[0]
    if k == "n":
        return g[1]
    if k == "v":
        v = val.get(g[1])
        if v is None:
            return _NAN
        try:
            return float(v)
        except (TypeError, ValueError):
            return _NAN
    if k == "neg":
        return -_calcul(g[1], val)
    if k == "pos":
        return _calcul(g[1], val)
    if k == "op":
        a, b = _calcul(g[2], val), _calcul(g[3], val)
        o = g[1]
        if o == "+":
            return a + b
        if o == "-":
            return a - b
        if o == "*":
            return a * b
        if o == "/":
            return _NAN if b == 0 else a / b
        if o == ">":
            return 1.0 if a > b else 0.0
        if o == "<":
            return 1.0 if a < b else 0.0
        if o == ">=":
            return 1.0 if a >= b else 0.0
        if o == "<=":
            return 1.0 if a <= b else 0.0
        if o in ("==", "="):
            return 1.0 if a == b else 0.0
        if o in ("!=", "<>"):
            return 1.0 if a != b else 0.0
        return _NAN
    if k == "f":
        nom, args = g[1], [_calcul(x, val) for x in g[2]]
        if nom == "IF":
            return args[1] if (args[0] != 0 and not math.isnan(args[0])) else args[2]
        if nom in ("MIN", "MAX"):
            if any(math.isnan(x) for x in args):
                return _NAN
            return min(args) if nom == "MIN" else max(args)
        if nom == "SUM":
            s = 0.0
            for x in args:  # somme naïve, comme reduce() en JavaScript
                s = s + x
            return s
        if nom == "ABS":
            return abs(args[0])
        if nom == "CEIL":
            # Le serveur n'a pas cette tolérance : il ne diffère d'ici que pour un dépassement de moins d'un milliardième
            # au-dessus d'un entier.
            return _NAN if math.isnan(args[0]) else float(math.ceil(args[0] - CEIL_TOLERANCE))
        if nom == "FLOOR":
            return _NAN if math.isnan(args[0]) else float(math.floor(args[0]))
        if nom == "ROUND":
            if len(args) == 1:
                return _arrondi_js(args[0])
            f = 10.0 ** args[1]
            return _arrondi_js(args[0] * f) / f
        return _NAN
    return _NAN


def _analyser(formule):
    j = _jetons(formule)
    a = _Analyseur(j)
    arbre = a.expression()
    if a.k < len(j):
        raise ValueError("jetons en trop : %r" % (j[a.k][1],))
    return arbre, a


def valider_formule(formule, declarees):
    """(ok, message) : caractères permis, grammaire, fonctions et arité, variables déclarées."""
    if formule is None or not str(formule).strip():
        return False, "formule vide"
    f = str(formule).strip()
    if len(f) > 500:
        return False, "formule trop longue"
    if not _CARACTERES.match(f):
        return False, "caractère non autorisé"
    try:
        _arbre, a = _analyser(f)
    except ValueError as e:
        return False, "formule mal formée (%s)" % e
    for nom, n in a.appels:
        if nom not in _FONCTIONS:
            return False, "fonction inconnue : %s" % nom
        lo, hi = _FONCTIONS[nom]
        if n < lo or (hi is not None and n > hi):
            return False, "%s : nombre d'arguments %d" % (nom, n)
    manquantes = sorted(v for v in a.variables if v not in declarees)
    if manquantes:
        return False, "variables non déclarées : " + ", ".join(manquantes)
    return True, "OK"


def evaluer_formule(formule, valeurs):
    """(valeur, None) ou (None, erreur). Même comportement que l'évaluation des formules du serveur."""
    try:
        arbre, _a = _analyser(formule)
        v = _calcul(arbre, valeurs)
    except Exception as e:
        return None, str(e)
    if not math.isfinite(v):
        return None, "résultat non fini (NaN/Infini)"
    return v, None


def variables_formule(formule):
    """Identifiants non suivis de « ( » et hors fonctions (lecture par jetons seulement, robuste)."""
    try:
        j = _jetons(formule or "")
    except Exception:
        return set()
    out = set()
    for i, t in enumerate(j):
        if t[0] == "id" and t[1].upper() not in _FONCTIONS:
            s = j[i + 1] if i + 1 < len(j) else None
            if not (s and s[0] == "("):
                out.add(t[1])
    return out


# ============================================================================================ géométrie des tracés
def longueur_polyligne(pts):
    return sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(len(pts) - 1))


def aire_polygone(pts):
    s = 0.0
    for i in range(len(pts)):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % len(pts)]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def _perimetre_ferme(pts):
    n = len(pts)
    if n < 2:
        return 0.0
    p = longueur_polyligne(pts)
    return p + (math.hypot(pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]) if n > 2 else 0.0)


# ====================================================================================== résolution des variables
_EN_METRES = {"mm": 0.001, "cm": 0.01, "m": 1.0, "ft": 0.3048, "in": 0.0254, "yd": 0.9144}
_UNITE_PRIX = {"pi": ("linear", "ft"), "m": ("linear", "m"), "pi2": ("area", "ft"), "m2": ("area", "m"),
               "vg2": ("area", "yd"), "m3": ("volume", None), "un": ("count", None), "feuille": ("count", None),
               "sac": ("count", None), "bte": ("count", None), "h": ("other", None)}
_LINEAIRES = {"distance", "polyline", "perimeter"}
_PALIER = re.compile(r"^(.+)_nb_([vhc])([1-9][0-9]*)$")
_MAX_EMPILAGE = 5000


def _conv(v, de, a):
    if de == a:
        return v
    f, t = _EN_METRES.get(de), _EN_METRES.get(a)
    return v if f is None or t is None else v * f / t


def _dim_mesure(t):
    if t in ("distance", "perimeter", "polyline", "dimension", "mur"):
        return "linear"
    if t in ("area", "rectangle", "circle", "cloud"):
        return "area"
    return "count" if t == "count" else "none"


def _facteur_unite(t, unite_mesure, unite_cible):
    if not unite_cible:
        return 1.0
    md = _dim_mesure(t)
    dim, base = _UNITE_PRIX.get(unite_cible, ("other", None))
    if md in ("count", "none") or dim in ("count", "other"):
        return 1.0
    if md == "linear" and dim == "linear" and base:
        f = _conv(1.0, unite_mesure, base)
        return f if math.isfinite(f) else 1.0
    if md == "area" and dim == "area" and base:
        lin = _conv(1.0, unite_mesure, base)
        return lin * lin if math.isfinite(lin * lin) else 1.0
    return 1.0


def _fini(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return False
    try:
        return math.isfinite(float(v))
    except (OverflowError, ValueError):
        return False


def _num(v):
    return v if isinstance(v, (int, float)) and math.isfinite(v) else 0.0


def _borne_zero(v, signaux, nom):
    if not _fini(v):
        return 0.0
    if v < 0:
        signaux.append(nom)
        return 0.0
    return v


def _derivee(nom):
    return nom.endswith("_perimetre") or nom.endswith("_nb_points") or _PALIER.match(nom) is not None


def _var_aire(nom):
    return nom.startswith("surface_") and not _derivee(nom)


def _var_longueur(nom):
    return (nom.startswith("longueur_") or nom.startswith("perimetre_")) and not _derivee(nom)


def _base(nom):
    if nom.endswith("_nb_points"):
        return nom[:-len("_nb_points")]
    if nom.endswith("_perimetre"):
        return nom[:-len("_perimetre")]
    m = _PALIER.match(nom)
    return m.group(1) if m else nom


def _classe(nom, variables):
    if nom.endswith("_perimetre") or nom.endswith("_nb_points") or _PALIER.match(nom):
        return None
    if _var_aire(nom):
        return "area"
    if _var_longueur(nom):
        return "length"
    for i in variables:
        if i.get("name") == nom:
            dim = _UNITE_PRIX.get(i.get("unit"), ("other", None))[0]
            return "area" if dim == "area" else ("length" if dim == "linear" else None)
    return None


def _coins(pts):
    """Coins d'une polyligne : le point de fermeture ressaisi à la souris ne compte qu'une fois."""
    n = len(pts)
    if n < 2:
        return n
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    diag = math.hypot(max(xs) - min(xs), max(ys) - min(ys))
    seg = min((math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(n - 1)), default=0.0)
    tol = max(min(diag * 0.005, seg * 0.25), 1e-9)
    return n - 1 if math.hypot(pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]) <= tol else n


def _sens(points):
    if not isinstance(points, (list, tuple)) or len(points) < 2:
        return None
    xs, ys = [], []
    for p in points:
        if isinstance(p, dict):
            x, y = p.get("x"), p.get("y")
        elif isinstance(p, (list, tuple)) and len(p) >= 2:
            x, y = p[0], p[1]
        else:
            return None
        if isinstance(x, bool) or isinstance(y, bool) or not isinstance(x, (int, float)) \
                or not isinstance(y, (int, float)):
            return None
        x, y = float(x), float(y)
        if not (math.isfinite(x) and math.isfinite(y)):
            return None
        xs.append(x)
        ys.append(y)
    dx, dy = max(xs) - min(xs), max(ys) - min(ys)
    return "horizontal" if dx > dy else ("vertical" if dy > dx else None)


def _madriers(longueurs, formats):
    achat = {}
    if not formats:
        return achat
    cap = formats[-1]

    def acheter(u):
        f = next((x for x in formats if x >= u - 1e-9), None)
        if f is not None:
            achat[f] = achat.get(f, 0) + 1

    pieces = sorted((l for l in longueurs if 0 < l <= cap + 1e-9), reverse=True)
    madriers = []
    for i, p in enumerate(pieces):
        if i >= _MAX_EMPILAGE:
            acheter(p)
            continue
        for j, u in enumerate(madriers):
            if u + p <= cap + 1e-9:
                madriers[j] = u + p
                break
        else:
            madriers.append(p)
    for u in madriers:
        acheter(u)
    return achat


def _borne_palier(nom, v):
    if _PALIER.match(nom) is None:
        return v
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v or v in (float("inf"), float("-inf")):
        return 0
    return max(0, int(math.floor(v)))


def _paliers(base, sens, variables):
    out = []
    for i in variables:
        m = _PALIER.match(i.get("name") or "")
        if m and m.group(1) == base and m.group(2) == sens:
            out.append(int(m.group(3)))
    return sorted(out)


def _auto(inp, variables, mesures, signaux, utilisees, cible):
    """Auto-alimentation d'une variable par les tracés du calque (variable géométrique unique ou cible)."""
    nom, unite = inp["name"], inp.get("unit")

    def retenue(n):
        if not utilisees:
            return True
        return (n in utilisees or n + "_perimetre" in utilisees or n + "_nb_points" in utilisees
                or any(_base(u) == n and _PALIER.match(u) for u in utilisees))

    aires = [i["name"] for i in variables if i.get("name") and _var_aire(i["name"]) and retenue(i["name"])]
    longs = [i["name"] for i in variables if i.get("name") and _var_longueur(i["name"]) and retenue(i["name"])]
    seule_aire = aires[0] if len(aires) == 1 else None
    seule_long = longs[0] if len(longs) == 1 else None
    if cible and any(i.get("name") == cible for i in variables) and retenue(cible):
        c = _classe(cible, variables)
        if c == "area":
            seule_aire = cible
        elif c == "length":
            seule_long = cible
    soi = _base(nom)
    autres = {i["name"] for i in variables if i.get("name") and i["name"] != soi
              and _classe(i["name"], variables) is not None}
    if autres:
        mesures = [m for m in mesures if (m["label"] or "").strip() not in autres]
    m_aire = [m for m in mesures if m["type"] == "area"]
    m_lin = [m for m in mesures if m["type"] in _LINEAIRES]
    if nom.endswith("_nb_points"):
        b = nom[:-len("_nb_points")]
        if b == seule_aire and m_aire:
            return sum(len(m["points"]) for m in m_aire if not m["isDeduction"]
                       and isinstance(m["points"], (list, tuple)))
        if b == seule_long and m_lin:
            lin = [m for m in m_lin if not m["isDeduction"] and isinstance(m["points"], (list, tuple))]
            if len(lin) != 1:
                return None
            n = _coins(lin[0]["points"])
            return n if n > 0 else None
        return None
    if nom.endswith("_perimetre"):
        if nom[:-len("_perimetre")] != seule_aire or not m_aire:
            return None
        tot = 0.0
        for m in m_aire:
            if m["isDeduction"] or len(m["points"]) < 3:
                continue
            a_px, a_reel = aire_polygone(m["points"]), _num(m["value"])
            if a_px <= 0 or a_reel <= 0:
                continue
            p = _perimetre_ferme(m["points"]) * math.sqrt(a_reel / a_px) \
                * _facteur_unite("perimeter", m["unit"], unite)
            if math.isfinite(p):
                tot += p
        return tot
    if nom == seule_aire and m_aire:
        s = 0.0
        for m in m_aire:
            brut = m["quantity"] if m["quantity"] is not None else m["value"]
            v = _num(brut) * _facteur_unite("area", m["unit"], unite)
            s += -v if m["isDeduction"] else v
        return _borne_zero(s, signaux, nom)
    if nom == seule_long and m_lin:
        s = 0.0
        for m in m_lin:
            brut = m["quantity"] if m["quantity"] is not None else m["value"]
            v = _num(brut) * _facteur_unite("distance", m["unit"], unite)
            s += -v if m["isDeduction"] else v
        return _borne_zero(s, signaux, nom)
    return None


def resoudre_variables(variables, mesures, saisies=None, globales=None, utilisees=None, cible=None):
    """Valeur de chaque variable d'une recette pour un calque. Rend (valeurs, messages, signaux_sous_zero).

    variables : liste de dicts {name, unit, default} (bom_inputs) ;
    mesures   : liste de dicts {type, unit, label, value, quantity, points [(x, y)], isDeduction} ;
    saisies   : composite_inputs du calque ; globales : surcharges globales ; utilisees : variables citées par les
    formules ; cible : bom_var_target du calque.
    """
    out, messages, signaux = {}, [], []
    sa = saisies if isinstance(saisies, dict) else {}
    gl = globales if isinstance(globales, dict) else {}
    for inp in variables:
        if not isinstance(inp, dict) or not inp.get("name"):
            continue
        nom = inp["name"]
        if _fini(sa.get(nom)):
            out[nom] = _borne_palier(nom, sa[nom])
            continue
        if _fini(gl.get(nom)):
            out[nom] = _borne_palier(nom, gl[nom])
            continue
        unite = inp.get("unit")
        defaut = inp.get("default") if _fini(inp.get("default")) else 0
        mp = _PALIER.match(nom)
        if mp:
            base, famille, visee = mp.group(1), mp.group(2), int(mp.group(3))
            lot = _paliers(base, "c", variables)
            seuil = lot[0] if lot else 0
            pieces = []
            for m in mesures:
                if (m["label"] or "").strip() != base or m["type"] not in _LINEAIRES or m["isDeduction"]:
                    continue
                brut = m["quantity"] if m.get("quantity") is not None else m.get("value")
                pieces.append((_sens(m.get("points")), _num(brut) * _facteur_unite("distance", m["unit"], "pi")))
            if famille == "c":
                courtes = [lg for _s, lg in pieces if 0 < lg < seuil - 1e-9]
                out[nom] = _madriers(courtes, lot).get(visee, 0)
                continue
            vise = "vertical" if famille == "v" else "horizontal"
            echelle = _paliers(base, famille, variables)
            echelle_autre = _paliers(base, "h" if famille == "v" else "v", variables)
            n = 0
            for s, lg in pieces:
                if 0 < lg < seuil - 1e-9:
                    continue
                if s is None:
                    if famille == "v" and echelle and visee == echelle[-1]:
                        messages.append("« %s » : un tracé n'est ni horizontal ni vertical — compté nulle part." % base)
                    continue
                if s != vise:
                    if not echelle_autre and echelle and visee == echelle[-1]:
                        messages.append("« %s » : pièce %s sans format déclaré — comptée nulle part." % (base, s))
                    continue
                if lg <= 0:
                    continue
                choix = next((p for p in echelle if lg <= p), None)
                if choix is None:
                    if echelle and visee == echelle[-1]:
                        messages.append("« %s » : pièce de %.4f pi au-delà du plus grand format (%d pi)."
                                        % (base, lg, echelle[-1]))
                    continue
                if choix == visee:
                    n += 1
            out[nom] = n
            continue
        if nom.endswith("_nb_points"):
            base = nom[:-len("_nb_points")]
            a = _auto(inp, variables, mesures, signaux, utilisees, cible)
            if a is not None:
                out[nom] = a
                continue
            m_ = [m for m in mesures if (m["label"] or "").strip() == base]
            if m_:
                out[nom] = sum(len(m["points"]) for m in m_ if not m["isDeduction"])
                continue
            out[nom] = defaut
            continue
        if nom.endswith("_perimetre"):
            base = nom[:-len("_perimetre")]
            a = _auto(inp, variables, mesures, signaux, utilisees, cible)
            if a is not None:
                out[nom] = a
                continue
            m_ = [m for m in mesures if (m["label"] or "").strip() == base]
            if m_:
                tot = 0.0
                for m in m_:
                    if m["isDeduction"] or len(m["points"]) < 3:
                        continue
                    a_px, a_reel = aire_polygone(m["points"]), _num(m["value"])
                    if a_px <= 0 or a_reel <= 0:
                        continue
                    p = _perimetre_ferme(m["points"]) * math.sqrt(a_reel / a_px) \
                        * _facteur_unite("perimeter", m["unit"], unite)
                    if math.isfinite(p):
                        tot += p
                out[nom] = tot
                continue
            out[nom] = defaut
            continue
        a = _auto(inp, variables, mesures, signaux, utilisees, cible)
        if a is not None:
            out[nom] = a
            continue
        m_ = [m for m in mesures if (m["label"] or "").strip() == nom]
        if m_:
            s = 0.0
            for m in m_:
                brut = m["quantity"] if m["quantity"] is not None else m["value"]
                v = _num(brut) * _facteur_unite(m["type"], m["unit"], unite)
                s += -v if m["isDeduction"] else v
            out[nom] = _borne_zero(s, signaux, nom)
            continue
        out[nom] = defaut
    for inp in variables:  # une variable de ratio nulle reprend son défaut (ou 1)
        if isinstance(inp, dict) and inp.get("unit") == "ratio":
            v = out.get(inp.get("name"))
            if not (isinstance(v, (int, float)) and v > 0):
                d = inp.get("default")
                out[inp["name"]] = d if _fini(d) and d > 0 else 1
    return out, messages, signaux


def evaluer_recette(recette, mesures, saisies=None, cible=None):
    """Déroule une recette (composite) pour un jeu de mesures. Rend (valeurs, lignes, avertissements).

    recette : {"variables": [...bom_inputs], "composants": [{"produit", "unite", "formule", "qpu"}]}.
    lignes  : [{"produit", "unite", "formule", "quantite"}] ; les quantités nulles sont omises, comme au bordereau.
    """
    variables = recette["variables"]
    declarees = {i["name"] for i in variables if isinstance(i, dict) and i.get("name")}
    utilisees = set()
    for c in recette["composants"]:
        utilisees |= variables_formule(c.get("formule"))
    valeurs, messages, signaux = resoudre_variables(variables, mesures, saisies, None, utilisees, cible)
    avert = list(dict.fromkeys(messages))
    for v in dict.fromkeys(signaux):
        avert.append("déductions supérieures au support pour « %s » : ramené à 0" % v)
    if cible and cible not in declarees:
        avert.append("variable cible « %s » non déclarée par la recette : ignorée" % cible)
    lignes = []
    for c in recette["composants"]:
        f = (c.get("formule") or "").strip()
        if f:
            ok, msg = valider_formule(f, declarees)
            if not ok:
                avert.append("%s : formule invalide (%s)" % (c["produit"], msg))
                continue
            q, err = evaluer_formule(f, valeurs)
            if err is not None or q is None:
                avert.append("%s : %s" % (c["produit"], err or "non calculable"))
                continue
        else:
            q = float(c["qpu"]) if c.get("qpu") is not None else 0.0
        if not math.isfinite(q) or q == 0:
            continue
        if q < 0:
            avert.append("%s : quantité négative (%.2f) écartée" % (c["produit"], q))
            continue
        lignes.append({"produit": c["produit"], "unite": c.get("unite") or "un", "formule": f or "qpu",
                       "quantite": q})
    return valeurs, lignes, avert
