r"""Les essais de corrections_eg.py, sans réseau : l'outil lancé tel quel (runpy), avec un faux serveur du Métré (un faux
ouvreur d'urllib) et un faux module acces_base, dont le jeton n'est pas un vrai. Les données sont inventées.

    python -I -B -X utf8 outils/essais_corrections_eg.py        (depuis le dossier de Mathieu)

Ce qu'ils éprouvent : la classe « ajoutée sans effet (la saisie gagne) » — des mesures tracées dans la page dont
l'étiquette est une saisie finie de leur calque, que le bordereau ignore —, la règle du serveur (le catalogue, la
variable déclarée, une saisie finie, l'étiquette sans ses blancs), et les mesures ajoutées SANS étiquette.
"""
import contextlib
import hashlib
import io
import json
import os
import runpy
import shutil
import sys
import tempfile
import types
import unittest
import urllib.error
import urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
OUTIL = os.path.join(ICI, "corrections_eg.py")


def echange():
    return {"format": "metre_echange", "version": 1,
            "source": {"projet": "ESSAI", "empreinte": "e-1", "gel": "g1", "decimales_points": 3},
            "projet": {"nom": "ESSAI"}, "document": {"nom": "essai"},
            "calques": [{"cle": "c1", "nom": "3.01.01 Pieux"}, {"cle": "c2", "nom": "3.02.01 Fondation"}],
            "mesures": [{"cle": "m1", "calque_cle": "c1", "page": 1, "type": "count", "label": "nb_pieux",
                         "value": 1, "unit": "un", "points": [[10, 10]], "metadata": {"pdfBaseScale": 1.0}}]}


def signature(e):
    src = e.get("source") or {}
    ident = {"source": {"projet": src.get("projet"), "empreinte": src.get("empreinte"), "gel": src.get("gel")},
             "projet": (e.get("projet") or {}).get("nom"), "document": (e.get("document") or {}).get("nom")}
    return hashlib.sha256(json.dumps(ident, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
                          .encode("utf-8")).hexdigest()[:16]


def mesure(ident, calque, label, x, marque=None):
    md = {"pdf_base_scale": 1.0}
    if marque:
        md["passerelle"] = {"signature": marque, "cle": "m1"}
    return {"id": ident, "layer_id": calque, "page_number": 1, "type": "count", "label": label, "value": 1,
            "unit": "un", "points": [{"x": x, "y": 10}], "metadata_json": md, "updated_at": "t", "created_at": "t"}


class Refus:
    def __init__(self, code):
        self.code = code


# Le catalogue du faux serveur : le composite 100 déclare ces variables (son `bom_inputs`, ici en texte JSON).
PRODUITS = [{"id": 100, "name": "Pieux", "bom_inputs": json.dumps(
    [{"name": "nb_pieux"}, {"name": "drapeau"}, {"name": "autre"}, {"name": "texte"}, {"name": "x_perimetre"},
     {"name": "x_nb_v8"}, {"name": ""}, "pas un objet"])}]


class FauxOuvreur:
    def __init__(self, routes):
        self.routes = routes

    def open(self, req, timeout=None):
        v = self.routes["/" + req.full_url.split("://", 1)[1].split("/", 1)[1]]  # la route, sans l'adresse
        if isinstance(v, Refus):
            raise urllib.error.HTTPError(req.full_url, v.code, "refus", {}, io.BytesIO(b"refus"))
        return _Reponse(json.dumps(v).encode("utf-8"))


class _Reponse(io.BytesIO):
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class LaSaisieGagne(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="essais_corrections_")
        self.chemin = os.path.join(self.tmp, "echange.json")
        e = echange()
        with open(self.chemin, "w", encoding="utf-8") as f:
            json.dump(e, f)
        self.sig = signature(e)
        self.sortie = os.path.join(self.tmp, "rapport.json")
        self.anciens = (urllib.request.build_opener, sys.argv, sys.modules.get("acces_base"))
        faux = types.ModuleType("acces_base")
        faux.jeton = lambda: "eg_essai_jamais_reel"
        faux.site = lambda: "https://eg.essai.invalid"
        sys.modules["acces_base"] = faux

    def tearDown(self):
        urllib.request.build_opener, sys.argv = self.anciens[0], self.anciens[1]
        if self.anciens[2] is None:
            sys.modules.pop("acces_base", None)
        else:
            sys.modules["acces_base"] = self.anciens[2]
        shutil.rmtree(self.tmp, ignore_errors=True)

    def lancer(self, calques, mesures, produits=None):
        routes = {"/metre/api/metre/documents/7/layers": calques, "/metre/api/metre/documents/7/measurements": mesures,
                  "/metre/api/metre/products": PRODUITS if produits is None else produits}
        urllib.request.build_opener = lambda *a: FauxOuvreur(routes)
        sys.argv = [OUTIL, "7", self.chemin, self.sortie]
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            runpy.run_path(OUTIL, run_name="__main__")
        with open(self.sortie, encoding="utf-8") as f:
            return json.load(f), out.getvalue()

    def test_l_ajoutee_sans_effet_et_les_autres(self):
        calques = [{"id": 10, "name": "3.01.01 Pieux", "composite_id": 100,
                    "composite_inputs": {"nb_pieux": 0, "drapeau": True}},
                   {"id": 11, "name": "3.02.01 Fondation", "composite_id": 100, "composite_inputs": None},
                   {"id": 12, "name": "3.03 Autre", "composite_id": 100,
                    "composite_inputs": json.dumps({"nb_pieux": None})}]
        mesures = [mesure(1, 10, "nb_pieux", 10, marque=self.sig),  # la m1 de l'import, inchangée
                   mesure(2, 10, "nb_pieux", 50),  # ajoutée, son étiquette est une saisie finie (0) : sans effet
                   mesure(3, 10, "nb_pieux", 60),  # la même : sans effet
                   mesure(4, 10, "autre", 70),  # une autre étiquette : ajoutée
                   mesure(5, 10, "drapeau", 75),  # une saisie booléenne : pas un nombre fini, ajoutée
                   mesure(6, 11, "nb_pieux", 80),  # un calque sans saisie : ajoutée
                   mesure(7, 12, "nb_pieux", 90)]  # une saisie vide (null, en texte JSON) : ajoutée
        r, ecran = self.lancer(calques, mesures)
        self.assertEqual(r["compte"]["inchangees"], 1)
        self.assertEqual((r["compte"]["sans_effet"], r["compte"]["ajoutees"]), (2, 4))
        self.assertEqual(sorted(x["id"] for x in r["sans_effet"]), [2, 3])
        self.assertEqual({(x["saisie"], x["valeur_saisie"], x["calque"]) for x in r["sans_effet"]},
                         {("nb_pieux", 0, "3.01.01 Pieux")})
        self.assertIn("ajoutées sans effet 2", ecran)
        self.assertIn("2 mesure(s) « nb_pieux » au calque « 3.01.01 Pieux », où la saisie vaut 0 : rien ne change au "
                      "bordereau (ids 2, 3)", ecran)

    def test_sans_aucune_saisie(self):
        calques = [{"id": 10, "name": "3.01.01 Pieux", "composite_id": 100, "composite_inputs": None}]
        r, ecran = self.lancer(calques, [mesure(1, 10, "nb_pieux", 10, marque=self.sig), mesure(2, 10, "nb_pieux", 50)])
        self.assertEqual((r["compte"]["sans_effet"], r["compte"]["ajoutees"]), (0, 1))
        self.assertNotIn("sans effet (la saisie gagne) :", ecran)

    def test_la_regle_du_serveur(self):
        # La règle du serveur : un composite du catalogue, une variable déclarée et non dérivée, une saisie finie,
        # l'étiquette sans ses blancs (`str.strip()`).
        calques = [{"id": 10, "name": "3.01.01 Pieux", "composite_id": 100,
                    "composite_inputs": {"nb_pieux": 12, "texte": "5", "non_declaree": 3, "x_perimetre": 4,
                                         "x_nb_v8": 2, "drapeau": True}},
                   {"id": 13, "name": "3.04 Hors catalogue", "composite_id": 999,
                    "composite_inputs": {"nb_pieux": 12}},
                   {"id": 14, "name": "3.05 Sans composite", "composite_id": None,
                    "composite_inputs": {"nb_pieux": 12}}]
        mesures = [mesure(1, 10, "nb_pieux", 10, marque=self.sig),
                   mesure(2, 10, "  nb_pieux \t", 50),  # les blancs retirés : sans effet
                   mesure(3, 10, "texte", 55),  # une saisie « 5 », du texte : pas un nombre, ajoutée
                   mesure(4, 10, "non_declaree", 60),  # saisie finie, mais le composite ne la déclare pas
                   mesure(5, 10, "x_perimetre", 65),  # une dérivée : le serveur n'apparie jamais son nom
                   mesure(6, 10, "x_nb_v8", 70),  # un palier : une dérivée aussi
                   mesure(7, 13, "nb_pieux", 75),  # un composite absent du catalogue : calque pas calculé
                   mesure(8, 14, "nb_pieux", 80),  # un calque sans composite
                   mesure(9, 10, "nb_pieux\u00a0", 85)]  # l'espace insécable : un blanc de Python, sans effet
        r, ecran = self.lancer(calques, mesures)
        self.assertEqual(sorted(x["id"] for x in r["sans_effet"]), [2, 9])
        self.assertEqual({x["saisie"] for x in r["sans_effet"]}, {"nb_pieux"})
        self.assertEqual({x["valeur_saisie"] for x in r["sans_effet"]}, {12})
        self.assertEqual((r["compte"]["sans_effet"], r["compte"]["ajoutees"]), (2, 6))

    def test_le_catalogue_illisible_arrete_l_outil(self):
        calques = [{"id": 10, "name": "3.01.01 Pieux", "composite_id": 100, "composite_inputs": {"nb_pieux": 0}}]
        with self.assertRaises(SystemExit) as fin:
            self.lancer(calques, [mesure(1, 10, "nb_pieux", 10, marque=self.sig)], produits=Refus(403))
        self.assertEqual(fin.exception.code, 2)


# Une mesure ajoutée SANS étiquette. Un composite de coffrage inventé : quatre variables, leurs unités, et des formules
# qui les citent toutes.
COFFRAGE = {"id": 200, "name": "Coffrage ESSAI", "is_composite": True,
            "bom_inputs": [{"name": "hauteur_coffrage_po", "unit": "po"}, {"name": "perimetre_balcon_libre", "unit": "pi"},
                           {"name": "surface_coffrage", "unit": "pi2"}, {"name": "largeur_escalier", "unit": "pi"}],
            "components": [{"formula": "CEIL(surface_coffrage / 32)"}, {"formula": "perimetre_balcon_libre * 2"},
                           {"formula": "CEIL(hauteur_coffrage_po / 7) * largeur_escalier"}]}


def trace(ident, calque, sorte, label=None, x=10):
    return {"id": ident, "layer_id": calque, "page_number": 1, "type": sorte, "label": label, "value": 1, "unit": "ft",
            "points": [{"x": x, "y": 10}, {"x": x + 5, "y": 10}, {"x": x + 5, "y": 15}],
            "metadata_json": {"pdf_base_scale": 1.0}, "updated_at": "t", "created_at": "t"}


def composite(ident, entrees, formules, **autres):
    return {"id": ident, "name": f"composite {ident}", "is_composite": True, "bom_inputs": entrees,
            "components": [{"formula": f} for f in formules], **autres}


class SansEtiquette(unittest.TestCase):
    setUp = LaSaisieGagne.setUp
    tearDown = LaSaisieGagne.tearDown
    lancer = LaSaisieGagne.lancer

    def couche(self, ident, cible, saisies, compo=200):
        return {"id": ident, "name": f"3.15.01 Coffrage ({ident})", "composite_id": compo, "bom_var_target": cible,
                "composite_inputs": saisies}

    def pieux(self):
        return {"id": 10, "name": "3.01.01 Pieux", "composite_id": 100, "composite_inputs": None}

    def test_une_cible_qui_n_est_plus_declaree(self):
        # La cible « largeur_galerie » n'est plus déclarée par le composite : ignorée, les quantités retombent au défaut.
        calques = [self.pieux(), self.couche(20, "largeur_galerie",
                                             {"largeur_escalier": 13.416666666666666, "hauteur_coffrage_po": 42})]
        mesures = [mesure(1, 10, "nb_pieux", 10, marque=self.sig),
                   trace(2, 20, "area"),  # sans étiquette : à surface_coffrage, elle compte
                   trace(3, 20, "polyline", "  "),  # que des blancs : à perimetre_balcon_libre, elle compte
                   trace(4, 20, "count"),  # un compte ne va nulle part : sans effet
                   trace(5, 20, "polyline", "largeur_escalier")]  # étiquetée, la saisie gagne (la classe d'avant)
        r, ecran = self.lancer(calques, mesures, produits=PRODUITS + [COFFRAGE])
        self.assertEqual({x["id"]: x["compte_dans"] for x in r["comptent"]},
                         {2: "surface_coffrage", 3: "perimetre_balcon_libre"})
        self.assertEqual(sorted(x["id"] for x in r["ajoutees"]), [2, 3])
        self.assertEqual({x["id"]: x["raison"] for x in r["sans_effet"]}, {4: "aucune variable", 5: "la saisie gagne"})
        self.assertEqual((r["compte"]["sans_effet"], r["compte"]["ajoutees"]), (2, 2))
        self.assertIn("ajoutée(s) sans étiquette qui compte(nt) : 1 mesure(s) au calque « 3.15.01 Coffrage (20) », dans "
                      "« surface_coffrage » (ids 2)", ecran)
        self.assertIn("ne tombe dans aucune variable) : 1 mesure(s) au calque « 3.15.01 Coffrage (20) » : un tracé "
                      "« count » sans étiquette ne va nulle part", ecran)

    def test_la_saisie_gagne_sans_etiquette(self):
        calques = [self.pieux(), self.couche(20, None, {"surface_coffrage": 50, "perimetre_balcon_libre": "12"})]
        mesures = [mesure(1, 10, "nb_pieux", 10, marque=self.sig), trace(2, 20, "area"), trace(3, 20, "distance")]
        r, ecran = self.lancer(calques, mesures, produits=PRODUITS + [COFFRAGE])
        self.assertEqual([(x["id"], x["saisie"], x["valeur_saisie"]) for x in r["sans_effet"]],
                         [(2, "surface_coffrage", 50)])
        # La saisie « 12 » de perimetre_balcon_libre est du texte : elle ne gagne pas, et la ligne compte.
        self.assertEqual([(x["id"], x["compte_dans"]) for x in r["comptent"]], [(3, "perimetre_balcon_libre")])
        self.assertIn("(sans étiquette, elle tombe dans « surface_coffrage », où la saisie vaut 50) : 1 mesure(s)", ecran)

    def test_une_derivee_declaree_sans_saisie_compte(self):
        c = composite(300, [{"name": "surface_dalle", "unit": "pi2"}, {"name": "surface_dalle_perimetre", "unit": "pi"}],
                      ["surface_dalle * 2", "surface_dalle_perimetre"])
        calques = [self.pieux(), self.couche(20, None, {"surface_dalle": 10}, compo=300),
                   self.couche(21, None, {"surface_dalle": 10, "surface_dalle_perimetre": 0}, compo=300)]
        mesures = [mesure(1, 10, "nb_pieux", 10, marque=self.sig), trace(2, 20, "area"), trace(3, 21, "area")]
        r, _ = self.lancer(calques, mesures, produits=PRODUITS + [c])
        self.assertEqual([(x["id"], x["compte_dans"], x["derivees"]) for x in r["comptent"]],
                         [(2, "surface_dalle", ["surface_dalle_perimetre"])])
        self.assertEqual([x["id"] for x in r["sans_effet"]], [3])

    def test_la_cible_largeur_escalier_prend_les_lignes(self):
        # Le piège : une cible « largeur_escalier » (unité pi) devient la seule « ligne » ; les lignes sans étiquette
        # y vont, où la saisie gagne, et perimetre_balcon_libre les perd.
        calques = [self.pieux(), self.couche(20, "largeur_escalier", {"largeur_escalier": 13.4}),
                   self.couche(21, "largeur_escalier", None)]
        mesures = [mesure(1, 10, "nb_pieux", 10, marque=self.sig), trace(2, 20, "polyline"), trace(3, 21, "polyline"),
                   trace(4, 20, "area")]
        r, _ = self.lancer(calques, mesures, produits=PRODUITS + [COFFRAGE])
        self.assertEqual([(x["id"], x["saisie"]) for x in r["sans_effet"]], [(2, "largeur_escalier")])
        self.assertEqual({x["id"]: x["compte_dans"] for x in r["comptent"]}, {3: "largeur_escalier", 4: "surface_coffrage"})

    def test_deux_surfaces_et_la_retenue(self):
        deux = composite(301, [{"name": "surface_a", "unit": "pi2"}, {"name": "surface_b", "unit": "pi2"}],
                         ["surface_a + surface_b"])
        une_citee = composite(302, [{"name": "surface_a", "unit": "pi2"}, {"name": "surface_b", "unit": "pi2"}],
                              ["ROUND(surface_a)", "surface_b(2)"])  # « surface_b( » : un appel, pas une variable
        aucune = composite(303, [{"name": "surface_a"}, {"name": "surface_b"}], ["surface_a ^ 2", "3"])  # rien de cité
        en_texte = composite(304, json.dumps([{"name": "surface_a", "unit": "pi2"}, {"name": "surface_b"}]),
                             ["surface_a"])
        en_texte["components"] = json.dumps(en_texte["components"])  # le catalogue en texte JSON
        calques = [self.pieux(), self.couche(20, None, None, compo=301), self.couche(21, "surface_b", None, compo=301),
                   self.couche(22, None, None, compo=302), self.couche(23, None, None, compo=303),
                   self.couche(24, None, None, compo=304)]
        mesures = [mesure(1, 10, "nb_pieux", 10, marque=self.sig)] + [trace(i, 18 + i, "area") for i in range(2, 7)]
        r, _ = self.lancer(calques, mesures, produits=PRODUITS + [deux, une_citee, aucune, en_texte])
        self.assertEqual({x["id"]: x["compte_dans"] for x in r["comptent"]},
                         {3: "surface_b", 4: "surface_a", 6: "surface_a"})
        self.assertEqual({x["id"]: x["detail"] for x in r["sans_effet"]},
                         {2: "le composite a 2 variables « surface_… » retenues : aucune n'est seule",
                          5: "le composite a 2 variables « surface_… » retenues : aucune n'est seule"})

    def test_hors_de_la_regle(self):
        pas_composite = composite(305, [{"name": "surface_a", "unit": "pi2"}], ["surface_a"], is_composite=False)
        calques = [self.pieux(), self.couche(20, None, {"surface_a": 1}, compo=305),
                   self.couche(21, None, {"surface_a": 1}, compo=999)]
        mesures = [mesure(1, 10, "nb_pieux", 10, marque=self.sig), trace(2, 20, "area"), trace(3, 21, "area")]
        r, _ = self.lancer(calques, mesures, produits=PRODUITS + [pas_composite])
        self.assertEqual((r["sans_effet"], r["comptent"]), ([], []))
        self.assertEqual(sorted(x["id"] for x in r["ajoutees"]), [2, 3])

    def test_variables_de_comme_le_serveur(self):
        calques = [self.pieux()]
        urllib.request.build_opener = lambda *a: FauxOuvreur({
            "/metre/api/metre/documents/7/layers": calques,
            "/metre/api/metre/documents/7/measurements": [mesure(1, 10, "nb_pieux", 10, marque=self.sig)],
            "/metre/api/metre/products": PRODUITS})
        sys.argv = [OUTIL, "7", self.chemin, self.sortie]
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            g = runpy.run_path(OUTIL, run_name="__main__")
        v = g["variables_de"]
        self.assertEqual(v("CEIL(surface_x / 32) + IF(a > 2, b, 0) + max(c, 1)"), ["surface_x", "a", "b", "c"])
        self.assertEqual(v("f (x)"), ["x"])  # un nom suivi de « ( », blancs compris : un appel
        self.assertEqual(v("1.2.3 + a"), [])  # un nombre à deux points : rien
        self.assertEqual(v("a % b"), [])  # un caractère inconnu : rien
        self.assertEqual(v(None), [])
        self.assertEqual(v(12), [])
        self.assertEqual(v("a + a2 + _b"), ["a", "a2", "_b"])
        self.assertEqual(g["base_de"]("longueur_x_nb_v8"), "longueur_x")
        self.assertTrue(g["retenue"]("longueur_x", {"longueur_x_nb_h12"}))
        self.assertFalse(g["retenue"]("longueur_x", {"autre"}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
