# -*- coding: utf-8 -*-
"""Les essais de envoyer_metre_eg.py, hors ligne, sur des données inventées :

    python -I -X utf8 outils/essais_envoyer_metre_eg.py        (depuis le dossier de Mathieu)

Un faux Métré d'EG tourne dans un fil d'exécution (http.server, sur 127.0.0.1). Il imite la route de l'import telle que
le serveur la rend :
  - l'essai qui fait tout, puis annule tout ;
  - la garde du « remplacer », avec ?forcer= et le registre ;
  - le bordereau du moteur comparé à l'attendu, les arrondis admis ;
  - la géométrie, à 0,5 % ;
  - les codes 200, 201, 404, 409, 422 et 503.
Il imite aussi les lectures du document (le document, ses mesures, ses calques, le catalogue). Le jeton et les prix
sont faux. Aucune requête ne part vers le vrai serveur : l'outil est pointé sur le faux, et acces_base n'est jamais
chargé. Les rapports vont dans un dossier temporaire, hors de OneDrive.
"""
import contextlib
import copy
import hashlib
import http.server
import io
import json
import math
import os
import re
import shutil
import sys
import tempfile
import threading
import unittest
import urllib.parse
from collections import defaultdict

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.dont_write_bytecode = True  # aucun __pycache__ dans OneDrive
os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1,localhost"
import envoyer_metre_eg as E  # noqa: E402

JETON = "eg_" + "FAUX" * 11  # un faux jeton, bâti ici : il n'a jamais servi ailleurs
PRIX_UNITAIRE, COUT = 7123.45, 98765.43  # des prix inventés, qui ne doivent jamais paraître à l'écran
PDF = b"%PDF-1.4\n% un plan d'essai, invente pour envoyer_metre_eg.py\n%%EOF\n"
PDF_SHA = hashlib.sha256(PDF).hexdigest()
AUTRE_PDF = b"%PDF-1.4\n% un autre plan d'essai\n%%EOF\n"
MSG_OCCUPE = "Le projet est occupé (un script, un autre import ou un bordereau) : réessayez dans un instant."
MSG_ECRIT = "Le métré est importé."
MSG_ESSAI = "Essai : tout a été fait et vérifié, puis annulé. Rien n'est écrit."
MSG_ECART = "Le bordereau d'EG ne retombe pas sur l'attendu : rien n'est écrit."
MSG_INVALIDE = "L'échange est refusé : rien n'est écrit."
TYPES = ("area", "perimeter", "polyline", "distance", "count")


# ---------- Le faux Métré d'EG : ce que l'import du serveur fait, en Python

def signature_faux(e):
    """La signature d'un import, comme le serveur la calcule : les 16 premiers chiffres du sha256."""
    s = e.get("source") if isinstance(e.get("source"), dict) else {}
    ident = {"source": {"projet": s.get("projet"), "empreinte": s.get("empreinte"), "gel": s.get("gel")},
             "projet": (e.get("projet") or {}).get("nom"), "document": (e.get("document") or {}).get("nom")}
    t = json.dumps(ident, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(t.encode("utf-8")).hexdigest()[:16]


def points_faux(v):
    out = []
    for p in v or []:
        out.append((float(p["x"]), float(p["y"])) if isinstance(p, dict) else (float(p[0]), float(p[1])))
    return out


def aire(pts):
    n = len(pts)
    return 0.0 if n < 3 else abs(sum(pts[(i + n - 1) % n][0] * pts[i][1] - pts[i][0] * pts[(i + n - 1) % n][1]
                                     for i in range(n))) / 2.0


def longueur(pts, fermee):
    n = len(pts)
    if n < 2:
        return 0.0
    s = sum(math.hypot(pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]) for i in range(n - 1))
    return s + (math.hypot(pts[0][0] - pts[-1][0], pts[0][1] - pts[-1][1]) if fermee and n > 2 else 0.0)


def valeur_geometrique(t, pts, f):
    return {"area": lambda: aire(pts) * f * f, "perimeter": lambda: longueur(pts, True) * f,
            "polyline": lambda: longueur(pts, False) * f, "distance": lambda: longueur(pts[:2], False) * f,
            "count": lambda: float(len(pts))}[t]()


def controle_geometrie(e):
    """Le contrôle de la géométrie du serveur : (contrôlées, écarts)."""
    cal = {p["page"]: p["calibration"] for p in e["pages"] if isinstance(p.get("calibration"), dict)}
    n, ecarts = 0, []
    for m in e["mesures"]:
        c = cal.get(m.get("page"))
        if not c or m.get("type") not in TYPES:
            continue
        bs = (m.get("metadata") or {}).get("pdfBaseScale") or 1.0
        r = (c.get("pdf_base_scale") or 1.0) / bs
        geo = valeur_geometrique(m["type"], [(x * r, y * r) for x, y in points_faux(m.get("points"))], c["scale_factor"])
        n += 1
        v = float(m.get("value") or 0.0)
        rel = abs(geo - v) / max(abs(geo), abs(v), 1e-9)
        if rel > 0.005 and abs(geo - v) > 1e-6:
            ecarts.append({"cle": m["cle"], "declaree": v, "geometrique": geo, "ecart_relatif": rel})
    return n, ecarts


def quantites_egales(qp, qa, tol):
    """L'égalité des quantités au serveur : (égales, à l'arrondi du moteur près)."""
    ecart = abs(qp - qa)
    if ecart <= tol + 1e-12:
        return True, False
    if ecart <= 0.005 + tol and abs(qp - round(qp, 2)) < 1e-9 and abs(round(qa, 2) - qp) <= tol + 1e-12:
        return True, True
    return False, False


def comparer_bordereau(attendu, sections, cle_vers_nom, tol=0.001):
    """La comparaison du bordereau au serveur, dans sa forme « par calque »."""
    rap = {"conforme": None, "forme": "par calque", "attendues": len(attendu), "moteur": 0, "identiques": 0,
           "arrondis": [], "ecarts": [], "manquantes": [], "en_trop": [], "erreurs_formule": []}
    prog, att = [], []
    for s in sections:
        for l in s["lignes"]:
            if "erreur" in l:
                rap["erreurs_formule"].append(f"calque « {s['calque']} » / « {l.get('materiau')} » : {l['erreur']}")
            else:
                prog.append(((s["calque"], l["materiau"]), l["quantite"], l["unite"]))
    for l in attendu:
        att.append(((cle_vers_nom.get(l["calque"], l["calque"]), l.get("produit")), l.get("quantite"), l.get("unite")))
    rap["moteur"] = len(prog)
    gp, ga = defaultdict(list), defaultdict(list)
    for k, q, u in prog:
        gp[k].append((q, u))
    for k, q, u in att:
        ga[k].append((q, u))
    nom = lambda k: f"calque « {k[0]} » / « {k[1]} »"
    for k in sorted(set(gp) | set(ga)):
        lp, la = sorted(gp.get(k, [])), sorted(ga.get(k, []))
        for i in range(max(len(lp), len(la))):
            if i >= len(lp):
                rap["manquantes"].append(f"{nom(k)} : attendu {la[i][0]} {la[i][1]}, absente du bordereau d'EG")
            elif i >= len(la):
                rap["en_trop"].append(f"{nom(k)} : {lp[i][0]} {lp[i][1]} dans le bordereau d'EG, non attendue")
            elif la[i][1] != lp[i][1]:
                rap["ecarts"].append(f"{nom(k)} : unité attendue {la[i][1]}, EG {lp[i][1]}")
            else:
                egal, arrondi = quantites_egales(lp[i][0], la[i][0], tol)
                if egal:
                    rap["identiques"] += 1
                    if arrondi:
                        rap["arrondis"].append(f"{nom(k)} : attendu {la[i][0]}, EG {lp[i][0]} (arrondi du moteur à 2 décimales)")
                else:
                    rap["ecarts"].append(f"{nom(k)} : attendu {la[i][0]}, EG {lp[i][0]} (écart {lp[i][0] - la[i][0]:+.4f})")
    rap["conforme"] = not (rap["ecarts"] or rap["manquantes"] or rap["en_trop"] or rap["erreurs_formule"])
    return rap


def moteur_par_defaut(e):
    """Le moteur d'EG des essais : il retombe sur l'attendu, chaque quantité arrondie à 2 décimales comme le vrai."""
    par = {}
    for l in e["attendu"]["bordereau"]:
        par.setdefault(l["calque"], []).append({"materiau": l["produit"], "quantite": round(float(l["quantite"]), 2),
                                                "unite": l["unite"]})
    return [{"calque": c, "composite": "(recette d'essai)", "lignes": l} for c, l in par.items()]


def mesures_a_forcer(s):
    """?forcer=, lu comme le serveur le lit."""
    l = []
    for x in s.split(","):
        x = x.strip()
        if not x.isdigit() or x.startswith("+") or not 1 <= int(x) <= 2_147_483_647:
            return None
        if int(x) not in l:
            l.append(int(x))
    return l if 0 < len(l) <= 50 else None


class Document:
    def __init__(self, id_, projet=900, pdf=PDF, pages=1, avec_pdf=True):
        self.id, self.projet, self.pdf, self.pages, self.avec_pdf = id_, projet, pdf, pages, avec_pdf
        self.calibrations, self.groupes, self.calques, self.mesures, self.registre = {}, [], [], [], []

    def json(self):
        return {"id": self.id, "project_id": self.projet, "filename": f"plan-{self.id}.pdf",
                "original_filename": f"plan-{self.id}.pdf", "page_count": self.pages, "file_size_bytes": len(self.pdf),
                "uploaded_at": "AAAA-MM-JJ 09:00:00", "mime_type": "application/pdf", "has_file_data": self.avec_pdf}


class FauxEG:
    def __init__(self):
        self.verrou = threading.RLock()
        self.documents = {901: Document(901), 902: Document(902, pdf=AUTRE_PDF), 903: Document(903, avec_pdf=False)}
        self.produits = [
            {"id": 501, "name": "Montant ESSAI", "category": "Bois ESSAI", "price": PRIX_UNITAIRE, "is_composite": False},
            {"id": 502, "name": "Mur ESSAI", "category": "Recettes ESSAI", "price": 0.0, "is_composite": True},
            {"id": 503, "name": "Gypse ESSAI", "category": "Recettes ESSAI", "price": 0.0, "is_composite": True},
            {"id": 504, "name": "Panneau ESSAI", "category": "Gypse ESSAI", "price": PRIX_UNITAIRE, "is_composite": False},
            {"id": 505, "name": "Mur 2x6 ESSAI", "category": "Recettes ESSAI", "price": 0.0, "is_composite": True},
        ]
        for p in self.produits:
            p.update(price_override=None, components=[], unit="un")
        self.prochain, self.horloge = 4000, 0
        self.requetes = []
        # Les pannes voulues.
        self.occupe = {"essai": 0, "import": 0}  # tant que > 0 : 503, sans rien faire
        self.perdre_reponse = 0  # > 0 : l'import s'écrit, puis sa réponse se perd (un 503)
        self.redirection = None  # une adresse : tout répond 302 vers elle
        self.rediriger_post = None  # une adresse : l'import seul répond 302 vers elle
        self.trop = False  # 429
        self.moteur = None  # une fonction (sections) -> sections : un moteur qui ne retombe pas
        self.retoucher = None  # une fonction (rapport) : une réponse qui ne retombe pas sur l'échange
        self.apres_essai = None  # une fonction (faux) : ce que la page change entre l'essai et l'import
        self.ecrire_en_retard = False  # l'import répond 503, et s'écrit au POST suivant (le serveur travaillait encore)
        self.en_suspens = None

    def nouvel_id(self):
        self.prochain += 1
        return self.prochain

    def maintenant(self):
        """Une heure inventée, qui avance d'une seconde à chaque appel (le jour ne compte pas : seul l'ordre compte)."""
        self.horloge += 1
        return f"AAAA-MM-JJT10:{self.horloge // 60:02d}:{self.horloge % 60:02d}"

    def posts(self):
        return [r for r in self.requetes if r[0] == "POST"]

    def traiter(self, methode, chemin, q, corps, auth):
        j = "application/json"
        with self.verrou:
            self.requetes.append((methode, chemin, {k: v[-1] for k, v in q.items()}, auth))
            if methode == "POST" and self.en_suspens:
                doc, copie = self.en_suspens  # la transaction d'avant finit de s'écrire
                self.documents[doc], self.en_suspens = copie, None
            if self.redirection:
                return 302, {"detail": "ailleurs"}, j, [("Location", self.redirection + chemin)]
            if self.rediriger_post and methode == "POST":
                return 307, {"detail": "ailleurs"}, j, [("Location", self.rediriger_post + chemin)]
            if self.trop:
                return 429, {"detail": "Trop de requêtes"}, j, []
            if not auth:
                return 401, {"detail": "Non authentifié"}, j, []
            if methode == "GET" and chemin == "/metre/api/metre/products":
                return 200, self.produits, j, []
            m = re.fullmatch(r"/metre/api/metre/documents/(\d+)(/[a-z-]+)?", chemin)
            if m:
                doc, sous = int(m.group(1)), m.group(2) or ""
                if methode == "POST" and sous == "/import":
                    s, r = self.importer(doc, q, corps)
                    return s, r, j, []
                d = self.documents.get(doc)
                if methode == "GET" and d is None:
                    return 404, {"detail": "Document non trouvé"}, j, []
                if methode == "GET":
                    if sous == "":
                        return 200, d.json(), j, []
                    if sous == "/file":
                        return 200, d.pdf, "application/pdf", []
                    if sous == "/measurements":
                        return 200, d.mesures, j, []
                    if sous == "/layers":
                        return 200, d.calques, j, []
                    if sous == "/layer-groups":
                        return 200, d.groupes, j, []
                    if sous == "/calibrations":
                        return 200, sorted(d.calibrations.values(), key=lambda c: c["page_number"]), j, []
            return 404, {"detail": "Not Found"}, j, []

    # POST /metre/documents/{id}/import, la route de l'import.
    def importer(self, doc, q, corps):
        essai = q.get("essai", ["false"])[-1].lower() in ("1", "true", "yes", "on")
        remplacer = q.get("remplacer", [None])[-1]
        if remplacer is not None and not re.fullmatch(r"[0-9a-f]{16}", remplacer):
            return 422, {"detail": MSG_INVALIDE, "erreurs": [
                "?remplacer= : la signature de l'import d'avant, 16 chiffres hexadécimaux en minuscules"]}
        forcer = []
        if "forcer" in q:
            l = mesures_a_forcer(q["forcer"][-1])
            if l is None or remplacer is None:
                return 422, {"detail": MSG_INVALIDE, "erreurs": [
                    "?forcer= : des numéros de mesures, séparés par des virgules (50 au plus)" if l is None
                    else "?forcer= : seulement avec ?remplacer="]}
            forcer = l
        try:
            e = json.loads(corps)
        except ValueError:
            return 422, {"detail": [{"type": "json_invalid", "loc": ["body", 0], "msg": "JSON decode error"}]}
        err = []
        if e.get("format") != "metre_echange":
            err.append(f"format = « {e.get('format')} », attendu « metre_echange »")
        if e.get("version") != 1:
            err.append(f"version = {e.get('version')}, attendue 1")
        cles_c = {c["cle"] for c in e.get("calques") or []}
        for m in e.get("mesures") or []:
            if m.get("calque_cle") is not None and m["calque_cle"] not in cles_c:
                err.append(f"mesure « {m['cle']} » : calque_cle « {m['calque_cle']} » inconnu")
            if not (m.get("metadata") or {}).get("pdfBaseScale"):
                err.append(f"mesure « {m['cle']} » : metadata.pdfBaseScale (l'ancre des points) exigé")
        if err:
            return 422, {"detail": MSG_INVALIDE, "erreurs": err}
        quoi = "essai" if essai else "import"
        if self.occupe[quoi] > 0:
            self.occupe[quoi] -= 1
            return 503, {"detail": MSG_OCCUPE}
        d = self.documents.get(doc)
        if d is None:
            return 404, {"detail": "Document non trouvé"}
        copie = copy.deepcopy(d)  # la transaction : validée en remplaçant le document, annulée en l'oubliant
        r = self.verser(copie, e, essai, remplacer, forcer)
        if r[0] != "rapport":
            return r
        _, rapport, conforme = r
        if essai:
            rapport.update(ecrit=False, detail=MSG_ESSAI)
            if self.apres_essai:
                f, self.apres_essai = self.apres_essai, None
                f(self)
            return 200, rapport
        if conforme and self.ecrire_en_retard:
            self.ecrire_en_retard, self.en_suspens = False, (doc, copie)
            return 503, {"detail": "Service Unavailable"}
        if conforme:
            self.documents[doc] = copie
            rapport.update(ecrit=True, detail=MSG_ECRIT)
            if self.perdre_reponse > 0:
                self.perdre_reponse -= 1
                return 503, {"detail": "Service Unavailable"}
            return 201, rapport
        rapport["ecrit"] = False
        return 422, {"detail": MSG_ECART, "rapport": rapport}

    def garde(self, d, ancienne, gkm, forcer):
        """La garde du remplacement au serveur : ce qui a été touché, en phrases ; [] : il peut se retirer."""
        g, k, m = gkm
        ids = {x["id"] for x in d.mesures}
        if forcer and sum(1 for i in forcer if i in ids) != len(forcer):
            return [f"?forcer= : {len(forcer) - sum(1 for i in forcer if i in ids)} mesure(s) nommée(s) ne sont pas au document"]
        marquees = [x for x in d.mesures if (x["metadata_json"].get("passerelle") or {}).get("signature") == ancienne]
        if not marquees:
            return [f"aucune mesure du document ne porte la signature {ancienne} : ce n'est pas l'import d'avant"]
        t = min(x["created_at"] for x in marquees)
        touche = []
        n = sum(1 for x in d.mesures if x["id"] not in forcer
                and (x["metadata_json"].get("passerelle") or {}).get("signature") != ancienne)
        if n:
            touche.append(f"{n} mesure(s) sans la marque de l'import {ancienne} : ajoutées dans la page")
        n = sum(1 for x in d.mesures if x["id"] not in forcer and x["updated_at"] != x["created_at"])
        if n:
            touche.append(f"{n} mesure(s) modifiée(s) dans la page depuis l'import")
        for quoi, l in (("calque(s)", d.calques), ("groupe(s)", d.groupes)):
            n = sum(1 for x in l if x["created_at"] != t)
            if n:
                touche.append(f"{n} {quoi} ajouté(s) dans la page depuis l'import")
        reg = [r for r in d.registre if r[0] == ancienne]
        if reg:
            _, rm, rk, rg = reg[-1]
            for a, av, quoi in ((m, rm, "mesure(s)"), (k, rk, "calque(s)"), (g, rg, "groupe(s)")):
                if a < av:
                    touche.append(f"{av - a} {quoi} retirée(s) dans la page : {a} sur {av} à l'import")
        return touche

    def verser(self, d, e, essai, remplacer, forcer):
        """Le versement de l'import au serveur : tout ce qui se fait dans la transaction."""
        g, k, m = len(d.groupes), len(d.calques), len(d.mesures)
        signature = signature_faux(e)
        remplace = None
        if remplacer and g + k + m > 0:
            touche = self.garde(d, remplacer, (g, k, m), forcer)
            if touche:
                return 409, {"detail": f"Le document #{d.id} a changé depuis l'import {remplacer} : rien n'est remplacé.",
                             "erreurs": touche}
            d.mesures, d.calques, d.groupes = [], [], []
            remplace = {"signature": remplacer, "groupes": g, "calques": k, "mesures": m, "forcees": forcer}
        elif g + k + m > 0:
            deja = any((x["metadata_json"].get("passerelle") or {}).get("signature") == signature for x in d.mesures)
            return 409, {"detail": f"Le document #{d.id} a déjà un métré ({g} groupe(s), {k} calque(s), {m} mesure(s)) : "
                                   "l'import ne remplace rien sans ?remplacer=<la signature de l'import d'avant>."
                                   + (" C'est ce même échange (sa signature) : il est déjà importé." if deja else "")}
        if not d.avec_pdf:
            return 409, {"detail": f"Le document #{d.id} n'a pas de PDF : l'import se fait sur son plan."}
        sha = (e.get("document") or {}).get("sha256")
        if sha is not None and sha.strip().lower() != hashlib.sha256(d.pdf).hexdigest():
            return 409, {"detail": f"document.sha256 n'est pas celui du PDF du document #{d.id} : ce n'est pas le même plan."}
        err = [f"page {p['page']} : le PDF du document n'a que {d.pages} page(s)" for p in e["pages"] if p["page"] > d.pages]
        err += [f"mesure « {x['cle']} » : page {x['page']} > {d.pages} page(s) du PDF" for x in e["mesures"] if x["page"] > d.pages]
        if err:
            return 422, {"detail": MSG_INVALIDE, "erreurs": err}
        cat = defaultdict(list)
        for p in self.produits:
            cat[(p["name"], p["category"] or "")].append(p)
        composites = {}
        for c in e["calques"]:
            if c.get("composite"):
                cle = (c["composite"]["nom"], c["composite"].get("categorie") or "")
                l = cat.get(cle, [])
                if not l:
                    err.append(f"calque « {c['nom']} » : « {cle[0]} » ({cle[1]}) n'est pas au catalogue d'EG")
                elif not l[0]["is_composite"]:
                    err.append(f"calque « {c['nom']} » : « {cle[0]} » ({cle[1]}) est au catalogue, mais ce n'est pas une recette")
                else:
                    composites[c["cle"]] = l[0]["id"]
        if err:
            return 422, {"detail": "Le catalogue d'EG n'a pas tout ce que l'échange demande : rien n'est écrit.", "erreurs": err}
        avert = []
        if e.get("catalogue") is not None:
            avert.append("Le bloc « catalogue » de l'échange n'est pas lu : l'import se sert du catalogue d'EG, et le "
                         "bordereau dit s'il retombe.")
        t = self.maintenant()
        if d.calibrations and e["pages"]:
            avert.append(f"Le document avait {len(d.calibrations)} calibration(s) : celles de l'échange les remplacent, page par page.")
        n_cal = 0
        for p in e["pages"]:
            c = p.get("calibration")
            if not isinstance(c, dict):
                continue
            n_cal += 1
            a = d.calibrations.get(p["page"])
            d.calibrations[p["page"]] = {
                "id": a["id"] if a else self.nouvel_id(), "document_id": d.id, "page_number": p["page"],
                "scale_factor": float(c["scale_factor"]), "unit": c.get("unit") or "m",
                "reference_length": float(c["reference_length"]), "pixel_length": float(c["pixel_length"]),
                "pdf_base_scale": float(c.get("pdf_base_scale") or 1.0), "created_at": a["created_at"] if a else t,
                "updated_at": t}
        ids_g, ids_c, ids_m = {}, {}, {}
        for gr in sorted(e["groupes"], key=lambda x: x.get("ordre") or 0):
            ids_g[gr["cle"]] = i = self.nouvel_id()
            d.groupes.append({"id": i, "document_id": d.id, "name": gr["nom"], "sort_order": gr.get("ordre") or 0,
                              "collapsed": False, "created_at": t})
        for c in e["calques"]:
            n = c.get("notes")
            if isinstance(n, str) and len(n) > 1000:  # le modèle de la route : le premier refus arrête tout
                return 422, {"detail": MSG_INVALIDE, "erreurs": [
                    f"calque « {c['nom']} » : String should have at most 1000 characters (body.notes)"]}
            ids_c[c["cle"]] = i = self.nouvel_id()
            d.calques.append({"id": i, "document_id": d.id, "name": c["nom"], "color": (c.get("couleur") or "#0000FF")[:7],
                              "visible": True, "locked": False, "composite_id": composites.get(c["cle"]),
                              "composite_inputs": copy.deepcopy(c.get("composite_inputs")),
                              "group_id": ids_g.get(c.get("groupe_cle")), "sort_order": c.get("ordre") or 0,
                              "bom_var_target": c.get("bom_var_target"),
                              "notes": n if isinstance(n, str) and n.strip() else None, "created_at": t})
        parents = {x["cle"]: x["metadata"]["parentMeasurementId"] for x in e["mesures"]
                   if (x.get("metadata") or {}).get("parentMeasurementId")}
        # La couleur d'une mesure, comme l'import la pose : la sienne, sinon celle de son calque (« #0000FF » sans
        # couleur), sinon « #FF0000 » ; la transparence retirée.
        couleurs = {c["cle"]: (c.get("couleur") or "#0000FF")[:7] for c in e["calques"]}
        deductions = 0
        for x in [x for x in e["mesures"] if x["cle"] not in parents] + [x for x in e["mesures"] if x["cle"] in parents]:
            md = copy.deepcopy(x.get("metadata") or {})
            if x["cle"] in parents:
                md["parentMeasurementId"] = str(ids_m[parents[x["cle"]]])
            if md.get("isDeduction") is True:
                deductions += 1
            md["passerelle"] = {"signature": signature, "cle": x["cle"]}
            ids_m[x["cle"]] = i = self.nouvel_id()
            d.mesures.append({"id": i, "document_id": d.id, "page_number": x["page"], "type": x["type"],
                              "label": x.get("label"), "value": float(x["value"]), "unit": x.get("unit") or "m",
                              "points": [{"x": px, "y": py} for px, py in points_faux(x.get("points"))],
                              "color": (x.get("couleur") or "")[:7] or couleurs.get(x.get("calque_cle")) or "#FF0000",
                              "layer_id": ids_c.get(x.get("calque_cle")),
                              "product_id": None, "quantity": x.get("quantity"), "metadata_json": md,
                              "created_at": t, "updated_at": t})
        sections = moteur_par_defaut(e)
        if self.moteur:
            sections = self.moteur(sections)
        b = comparer_bordereau(e["attendu"]["bordereau"], sections, {c["cle"]: c["nom"] for c in e["calques"]})
        n_geo, ecarts_geo = controle_geometrie(e)
        if ecarts_geo:
            avert.append(f"{len(ecarts_geo)} mesure(s) dont la valeur s'écarte de sa géométrie de plus de 0,5 % : "
                         "l'interface la recalculera au premier geste.")
        moteur = {"document": f"plan-{d.id}.pdf", "calques_calcules": len(sections),
                  "bordereau_agrege": [{"materiau": l["materiau"], "unite": l["unite"], "quantite": l["quantite"],
                                        "prix_unitaire": PRIX_UNITAIRE, "cout": COUT}
                                       for s in sections for l in s["lignes"] if "erreur" not in l],
                  "cout_total": COUT, "note": None, "portee": "Composites lies a un calque", "sections": sections,
                  "avertissements": ["TOTAL PARTIEL : 1 composite(s) alimente(s) par des mesures etiquetees ne sont lies a "
                                     "AUCUN calque : « Rampe ESSAI »."]}
        rapport = {"essai": essai, "document_id": d.id, "project_id": d.projet, "signature": signature,
                   "comptes": {"calibrations": n_cal, "groupes": len(ids_g), "calques": len(ids_c), "mesures": len(ids_m),
                               "deductions": deductions},
                   "bordereau": b, "moteur": moteur, "geometrie": {"controlees": n_geo, "ecarts": ecarts_geo},
                   "avertissements": avert}
        if remplace:
            rapport["remplace"] = remplace
        if not essai:
            if b["conforme"]:
                d.registre.append((signature, len(ids_m), len(ids_c), len(ids_g)))
            rapport["ids"] = {"groupes": ids_g, "calques": ids_c, "mesures": ids_m}
        if self.retoucher:
            self.retoucher(rapport)
        return "rapport", rapport, b["conforme"]


class Gestionnaire(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _traiter(self, methode):
        u = urllib.parse.urlsplit(self.path)
        corps = self.rfile.read(int(self.headers.get("Content-Length") or 0)) if methode == "POST" else b""
        s, rep, type_, entetes = self.server.faux.traiter(
            methode, u.path, urllib.parse.parse_qs(u.query, keep_blank_values=True), corps,
            self.headers.get("Authorization") == "Bearer " + JETON)
        b = rep if isinstance(rep, bytes) else json.dumps(rep, ensure_ascii=False).encode("utf-8")
        self.send_response(s)
        self.send_header("Content-Type", type_)
        self.send_header("Content-Length", str(len(b)))
        for k, v in entetes:
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        self._traiter("GET")

    def do_POST(self):
        self._traiter("POST")


class Piege(http.server.BaseHTTPRequestHandler):
    """Là où mènent les redirections : il note tout ce qui y arrive (il ne doit rien recevoir)."""

    def log_message(self, *a):
        pass

    def _noter(self):
        self.server.recus.append((self.command, self.path, self.headers.get("Authorization")))
        self.send_response(200)
        self.send_header("Content-Length", "2")
        self.end_headers()
        self.wfile.write(b"{}")

    do_GET = do_POST = _noter


def demarrer(gestionnaire, **attributs):
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), gestionnaire)
    for k, v in attributs.items():
        setattr(srv, k, v)
    threading.Thread(target=srv.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()
    return srv


# ---------- Les échanges inventés

def echange_essai(gel="t1", pdf=PDF_SHA):
    """Un petit métré d'essai, comme ceux des essais du serveur : une page, un groupe, deux calques, trois mesures dont
    une déduction ; son attendu est ce que le faux moteur rend.
    """
    return {
        "format": "metre_echange", "version": 1,
        "source": {"projet": "ESSAI", "empreinte": "e-" + gel, "gel": gel, "outil": "essais_envoyer_metre_eg.py",
                   "decimales_points": 3, "prix": "aucun"},
        "projet": {"nom": "ESSAI Métré (t1)"},
        "document": {"nom": "essai_passerelle", "sha256": pdf, "pages_total": 1},
        "pages": [{"page": 1, "calibration": {"scale_factor": 10 / 180, "unit": "ft", "reference_length": 10.0,
                                              "pixel_length": 180.0, "pdf_base_scale": 1.0}}],
        "catalogue": {"composites": [], "produits": [{"nom": "Montant ESSAI", "categorie": "Bois ESSAI", "prix": None}]},
        "groupes": [{"cle": "g1", "nom": "Murs", "ordre": 0}],
        "calques": [
            {"cle": "c1", "nom": "Murs ext", "groupe_cle": "g1", "composite": {"nom": "Mur ESSAI", "categorie": "Recettes ESSAI"},
             "composite_inputs": {"hauteur": 8}, "bom_var_target": None, "couleur": "#AA000080", "ordre": 0,
             "notes": "tracé par l'IA"},
            {"cle": "c2", "nom": "Gypse", "groupe_cle": "g1", "composite": {"nom": "Gypse ESSAI", "categorie": "Recettes ESSAI"},
             "ordre": 1},
        ],
        "mesures": [
            {"cle": "m1", "calque_cle": "c1", "page": 1, "type": "polyline", "label": "longueur_mur", "value": 25.0,
             "unit": "ft", "points": [{"x": 100, "y": 100}, {"x": 460, "y": 100}, {"x": 460, "y": 190}],
             "couleur": "#AA0000", "metadata": {"pdfBaseScale": 1.0, "isDeduction": False}},
            {"cle": "m2", "calque_cle": "c2", "page": 1, "type": "area", "label": "surface_mur", "value": 96.0, "unit": "ft",
             "points": [[100, 300], [316, 300], [316, 444], [100, 444]], "metadata": {"pdfBaseScale": 1.0}},
            {"cle": "m4", "calque_cle": "c2", "page": 1, "type": "area", "label": "surface_mur", "value": 12.0, "unit": "ft",
             "points": [[150, 330], [204, 330], [204, 402], [150, 402]],
             "metadata": {"pdfBaseScale": 1.0, "isDeduction": True, "parentMeasurementId": "m2"}},
        ],
        "attendu": {"lignes": 2, "bordereau": [
            {"calque": "Murs ext", "calque_cle": "c1", "produit": "Montant ESSAI", "categorie": "Bois ESSAI",
             "quantite": 20, "unite": "un"},
            {"calque": "Gypse", "calque_cle": "c2", "produit": "Panneau ESSAI", "categorie": "Gypse ESSAI",
             "quantite": 2.3333, "unite": "un"},
        ]},
    }


def echange_v2():
    """La version suivante : un autre gel (une autre signature), une mesure de plus."""
    e = echange_essai(gel="t2")
    e["mesures"].append({"cle": "m5", "calque_cle": "c1", "page": 1, "type": "polyline", "label": "longueur_mur",
                         "value": 10.0, "unit": "ft", "points": [{"x": 100, "y": 500}, {"x": 280, "y": 500}],
                         "metadata": {"pdfBaseScale": 1.0}})
    e["attendu"]["bordereau"][0]["quantite"] = 28
    return e


class Banc(unittest.TestCase):
    """Un faux Métré d'EG neuf et un dossier temporaire pour chaque essai ; l'outil pointé sur eux."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="essais_envoyer_metre_")
        self.faux = FauxEG()
        self.srv = demarrer(Gestionnaire, faux=self.faux)
        self.piege = demarrer(Piege, recus=[])
        self.rapports = os.path.join(self.tmp, "rapports")
        self.anciens = {k: getattr(E, k) for k in ("SITE", "lire_jeton", "ATTENTES_ESSAI", "ATTENTE_IMPORT",
                                                    "RACINE_METRES", "MAX_VALEURS_JSON")}
        E.SITE = "http://127.0.0.1:%d" % self.srv.server_address[1]
        E.lire_jeton = lambda: JETON
        E.ATTENTES_ESSAI, E.ATTENTE_IMPORT = (0, 0), 0
        E.RACINE_METRES = os.path.join(self.tmp, "Metres")

    def tearDown(self):
        for k, v in self.anciens.items():
            setattr(E, k, v)
        for s in (self.srv, self.piege):
            s.shutdown()
            s.server_close()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def fichier(self, e, nom="echange.json", dossier=None):
        dossier = dossier or self.tmp
        os.makedirs(dossier, exist_ok=True)
        chemin = os.path.join(dossier, nom)
        octets = json.dumps(e, ensure_ascii=False, indent=1).encode("utf-8")
        with open(chemin, "wb") as f:
            f.write(octets)
        return chemin, hashlib.sha256(octets).hexdigest()

    def lancer(self, *args, echange=None, sha=None, document=901, pdf=PDF_SHA, rapport=True):
        if echange is None:
            echange, sha_ = self.fichier(echange_essai())
            sha = sha or sha_
        argv = ["--echange", echange, "--sha256", sha, "--document", str(document), "--pdf", pdf]
        if rapport:
            argv += ["--rapport", self.rapports]
        argv += list(args)
        sortie, erreurs = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(sortie), contextlib.redirect_stderr(erreurs):
            code = E.main(argv)
        self.sortie, self.erreurs = sortie.getvalue(), erreurs.getvalue()
        self.verifier_ecran()
        return code

    def verifier_ecran(self):
        """L'écran ne montre jamais un coût, ni le jeton (et aucun rapport ne porte le jeton)."""
        tout = self.sortie + self.erreurs
        for x in ("7123", "98765", "prix_unitaire", "cout_total", JETON):
            self.assertNotIn(x, tout)
        self.assertNotRegex(tout, r"\d\s*\$")
        for f in self.fichiers_rapport():
            with open(f, encoding="utf-8") as h:
                self.assertNotIn(JETON, h.read())

    def fichiers_rapport(self, dossier=None):
        dossier = dossier or self.rapports
        return sorted(os.path.join(dossier, f) for f in os.listdir(dossier)) if os.path.isdir(dossier) else []

    def rapport(self, prefixe, dossier=None):
        l = [f for f in self.fichiers_rapport(dossier) if os.path.basename(f).startswith(prefixe + "_2")]
        self.assertTrue(l, f"aucun rapport {prefixe} : {self.fichiers_rapport(dossier)}")
        with open(l[-1], encoding="utf-8") as h:
            return json.load(h)

    def importer_dans_le_faux(self, e, doc=901):
        """Le métré d'avant, importé directement dans le faux serveur (sans l'outil)."""
        s, r = self.faux.importer(doc, {}, json.dumps(e).encode("utf-8"))
        self.assertEqual(s, 201, r)
        return r

    def mesure(self, cle, doc=901):
        return next(m for m in self.faux.documents[doc].mesures if m["metadata_json"]["passerelle"]["cle"] == cle)

    def toucher(self, m):
        m["updated_at"] = self.faux.maintenant()

    def sans_post(self):
        self.assertEqual(self.faux.posts(), [], "aucun POST ne devait partir")


# ---------- Les fonctions de l'outil, seules

class LesFonctions(unittest.TestCase):
    def test_la_signature_est_celle_du_serveur(self):
        # La signature de l'échange d'essai de la passerelle, la même que dans les essais du serveur.
        e = {"source": {"projet": "ESSAI", "empreinte": "t1", "gel": "t1"}, "projet": {"nom": "ESSAI Métré (t1)"},
             "document": {"nom": "essai_passerelle"}}
        self.assertEqual(E.signature_de(e), "5adfe24fbe23d81c")
        self.assertEqual(signature_faux(e), "5adfe24fbe23d81c")
        self.assertEqual(E.signature_de(echange_essai()), signature_faux(echange_essai()))
        self.assertNotEqual(E.signature_de(echange_essai()), E.signature_de(echange_v2()))

    def test_forcer_se_lit_comme_au_serveur(self):
        # ?forcer=, comme le serveur le lit
        self.assertEqual(E.lire_forcer("9001"), [9001])
        self.assertEqual(E.lire_forcer("9001, 12,7,12"), [9001, 12, 7])
        for mauvaise in ["", " ", "0", "-1", "+5", "abc", "9001,", "9001;12", "2147483648"]:
            self.assertIsNone(E.lire_forcer(mauvaise), mauvaise)
        self.assertEqual(len(E.lire_forcer(",".join(str(n) for n in range(1, 51)))), 50)
        self.assertIsNone(E.lire_forcer(",".join(str(n) for n in range(1, 52))))

    def test_onedrive_et_dossier_clients(self):
        vrai = E.lecteur_du_partage
        E.lecteur_du_partage = lambda: "Q"  # un lecteur court inventé (« lecteur_partage » au profil de l'entreprise)
        try:
            for refuse in [r"Q:\Estimateur\rapports", "q:/x", r"Q:\Dossier Clients\101. X\import",
                           r"C:\Users\<nom>\OneDrive (Exemple)\rapports", r"D:\OneDrive\x",
                           r"C:\Temp\Dossier Clients\x", os.path.join(E.PARTAGE, "Equipe_IA", "rapports")]:
                self.assertIsNotNone(E.raison_onedrive(refuse), refuse)
            for permis in [r"C:\Dev\Metres\101-essai\import", tempfile.gettempdir()]:
                self.assertIsNone(E.raison_onedrive(permis), permis)
        finally:
            E.lecteur_du_partage = vrai

    def test_compter_les_valeurs_comme_le_serveur(self):
        # Comme le serveur compte : {"a": [1, "x", null], "b": {"c": true}} = 1 objet, 2 clés, 1 liste, 3 valeurs,
        # 1 objet, 1 clé, 1 valeur.
        self.assertEqual(E.compter_valeurs(json.loads('{"a": [1, "x", null], "b": {"c": true}}')), 10)

    def test_les_corrections_d_un_import_tout_neuf(self):
        faux = FauxEG()
        e = echange_essai()
        self.assertEqual(faux.importer(901, {}, json.dumps(e).encode())[0], 201)
        d = faux.documents[901]
        etat = {"mesures": d.mesures, "calques": d.calques, "groupes": d.groupes,
                "calibrations": list(d.calibrations.values())}
        produits = {p["id"]: (p["name"], p["category"]) for p in faux.produits}
        c = E.comparer_document(e, etat, produits)
        self.assertEqual(c["compte"]["inchangees"], 3, c)
        self.assertEqual(E.bloquants(c), [])
        self.assertEqual(c["touchees_sans_ecart"], [])


# ---------- Les gardes d'avant tout envoi

class LesGardesDAvant(Banc):
    def test_le_sha256_de_l_echange(self):
        self.assertEqual(self.lancer(sha="0" * 64), 1)
        self.assertIn("n'a plus le sha256 du relais", self.erreurs)
        self.assertEqual(self.faux.requetes, [], "aucune requête")

    def test_le_plan_de_l_echange_n_est_pas_le_pdf_du_relais(self):
        chemin, sha = self.fichier(echange_essai(pdf="a" * 64))
        self.assertEqual(self.lancer(echange=chemin, sha=sha), 1)
        self.assertIn("n'est pas le --pdf du relais", self.erreurs)
        self.assertEqual(self.faux.requetes, [])

    def test_le_85_pour_cent(self):
        """Le seuil ne vaut que pour l'écriture (--importer), un remplacement compris."""
        self.assertEqual(self.lancer("--importer", "--certitude", "80"), 1)
        self.assertIn("au Répondant par Eve", self.erreurs)
        avant, sha = self.fichier(echange_essai(), "avant.json")
        self.assertEqual(self.lancer("--remplacer", E.signature_de(echange_essai()), "--avant", avant, "--importer",
                                     "--certitude", "84.9"), 1)
        self.assertIn("au Répondant par Eve", self.erreurs)
        self.assertEqual(self.faux.requetes, [])
        self.assertEqual(self.lancer("--importer"), 2, "--certitude exigée pour écrire")
        self.assertIn("--importer exige --certitude", self.erreurs)
        self.assertEqual(self.faux.requetes, [])

    def test_les_entrees(self):
        self.assertEqual(self.lancer("--forcer", "12"), 2)
        self.assertIn("--forcer ne sert qu'avec --remplacer", self.erreurs)
        self.assertEqual(self.lancer("--remplacer", "0123456789abcdef", "--certitude", "90"), 2)
        self.assertIn("--avant", self.erreurs)
        self.assertEqual(self.lancer("--remplacer", "pas-une-sig", "--avant", "x", "--certitude", "90"), 2)
        self.assertEqual(self.lancer(pdf="12"), 2)
        self.assertEqual(self.faux.requetes, [])

    def test_le_dossier_des_rapports(self):
        dans_od = os.path.join(self.tmp, "FauxOneDrive")
        os.environ["OneDriveConsumer"] = dans_od
        try:
            self.assertEqual(self.lancer(rapport=False, *["--rapport", os.path.join(dans_od, "r")]), 1)
            self.assertIn("dans OneDrive (OneDriveConsumer)", self.erreurs)
        finally:
            del os.environ["OneDriveConsumer"]
        dc = os.path.join(self.tmp, "Dossier Clients", "101. X", "import")
        self.assertEqual(self.lancer(rapport=False, *["--rapport", dc]), 1)
        self.assertIn("sous « Dossier Clients »", self.erreurs)
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "Dossier Clients")), "rien n'est créé")
        self.assertFalse(os.path.exists(dans_od))
        # Le lecteur du dossier partagé (inventé), le dossier partagé lui-même et un OneDrive : la garde parle d'abord ;
        # le sha256 faux empêcherait de toute façon toute écriture.
        vrai = E.lecteur_du_partage
        E.lecteur_du_partage = lambda: "Q"
        try:
            for chemin in (r"Q:\__essai_envoyer_metre__\import", r"Q:\Dossier Clients\__essai_envoyer_metre__",
                           os.path.join(E.PARTAGE, "__essai_envoyer_metre__", "import"),
                           os.path.join(self.tmp, "OneDrive (Exemple)", "__essai_envoyer_metre__")):
                self.assertEqual(self.lancer(rapport=False, sha="0" * 64, *["--rapport", chemin]), 1)
                self.assertIn("OneDrive", self.erreurs)
                self.assertNotIn("sha256 du relais", self.erreurs)
                self.assertFalse(os.path.exists(chemin), chemin)
        finally:
            E.lecteur_du_partage = vrai
        self.assertEqual(self.faux.requetes, [])

    def test_le_dossier_par_defaut(self):
        chemin, sha = self.fichier(echange_essai(), dossier=os.path.join(self.tmp, "Metres", "101-essai", "metre", "gel_v1"))
        self.assertEqual(self.lancer(echange=chemin, sha=sha, rapport=False), 0, self.erreurs)
        attendu = os.path.join(os.path.realpath(E.RACINE_METRES), "101-essai", "import")
        self.assertTrue(self.rapport("rapport_essai", attendu))
        # Hors de C:\Dev\Metres, sans --rapport : refusé.
        chemin, sha = self.fichier(echange_essai(), dossier=os.path.join(self.tmp, "ailleurs"))
        self.assertEqual(self.lancer(echange=chemin, sha=sha, rapport=False), 1)
        self.assertIn("--rapport", self.erreurs)

    def test_les_bornes_toutes_a_la_fois(self):
        e = echange_essai()
        e["calques"][0]["notes"] = "n" * 1001
        e["calques"][1]["composite_inputs"] = {f"x{i}": 0 for i in range(2000)}
        e["calques"][1]["bom_var_target"] = "v" * 121
        e["mesures"][1]["metadata"]["vue"] = "é" * 11000  # 66 000 octets en \u00e9
        chemin, sha = self.fichier(e)
        self.assertEqual(self.lancer(echange=chemin, sha=sha), 1)
        for x in ("note de 1001 caractères", "composite_inputs de", "bom_var_target de 121", "metadata de"):
            self.assertIn(x, self.erreurs)
        self.assertEqual(self.faux.requetes, [])
        E.MAX_VALEURS_JSON = 50
        self.assertEqual(self.lancer(), 1)
        self.assertIn("valeurs JSON", self.erreurs)

    def test_sans_attendu(self):
        e = echange_essai()
        del e["attendu"]
        chemin, sha = self.fichier(e)
        self.assertEqual(self.lancer(echange=chemin, sha=sha), 1)
        self.assertIn("attendu.bordereau absent", self.erreurs)
        self.assertEqual(self.faux.requetes, [])

    def test_aucune_redirection_suivie(self):
        self.faux.redirection = "http://127.0.0.1:%d" % self.piege.server_address[1]
        self.assertEqual(self.lancer(), 2)
        self.assertIn("redirection", self.erreurs)
        self.faux.redirection = None
        self.faux.rediriger_post = "http://127.0.0.1:%d" % self.piege.server_address[1]
        self.assertEqual(self.lancer(), 2)
        self.assertIn("redirection (307", self.erreurs)
        self.assertEqual(self.piege.recus, [], "rien n'arrive là où mène la redirection, ni le jeton")


# ---------- Le document, en ligne

class LeDocument(Banc):
    def test_un_document_inconnu(self):
        self.assertEqual(self.lancer(document=999), 1)
        self.assertIn("n'existe pas", self.erreurs)
        self.sans_post()

    def test_le_pdf_en_ligne_n_est_pas_celui_du_relais(self):
        self.assertEqual(self.lancer(document=902), 1)
        self.assertIn("n'a pas le sha256 du relais (--pdf)", self.erreurs)
        self.sans_post()

    def test_un_document_sans_pdf(self):
        self.assertEqual(self.lancer(document=903), 1)
        self.assertIn("n'a pas son PDF", self.erreurs)
        self.sans_post()

    def test_un_document_deja_mesure_sans_remplacer(self):
        self.importer_dans_le_faux(echange_essai())
        self.assertEqual(self.lancer("--importer", "--certitude", "90"), 1)
        self.assertIn("a déjà un métré", self.erreurs)
        self.assertIn("il est déjà importé", self.erreurs)
        chemin, sha = self.fichier(echange_v2(), "v2.json")
        self.assertEqual(self.lancer(echange=chemin, sha=sha), 1, "même un essai seul")
        self.assertNotIn("déjà importé", self.erreurs)
        self.sans_post()

    def test_les_pages(self):
        e = echange_essai()
        e["document"]["pages_total"] = 2
        chemin, sha = self.fichier(e)
        self.assertEqual(self.lancer(echange=chemin, sha=sha), 0, self.erreurs)
        self.assertIn("l'échange dit 2 page(s), et le document en a 1", self.sortie)
        e["mesures"][0]["page"] = 2
        chemin, sha = self.fichier(e)
        self.faux.requetes.clear()
        self.assertEqual(self.lancer(echange=chemin, sha=sha), 1)
        self.assertIn("va jusqu'à la page 2, et le PDF du document n'en a que 1", self.erreurs)
        self.sans_post()

    def test_429(self):
        self.faux.trop = True
        self.assertEqual(self.lancer(), 2)
        self.assertIn("429", self.erreurs)

    def test_une_reponse_imprevue_n_est_jamais_un_refus(self):
        """Une réponse de forme imprévue, ou un défaut de l'outil : le code est 2, jamais 1 (« refusé, rien d'écrit »)."""
        self.faux.documents[901].json = lambda: ["pas", "un", "objet"]
        self.assertEqual(self.lancer(), 2)
        self.assertIn("réponse 200 inattendue", self.erreurs)
        del self.faux.documents[901].json
        vrai = E.lire_etat
        E.lire_etat = lambda eg, doc: {}["mesures"]  # un défaut de l'outil : une KeyError
        try:
            self.assertEqual(self.lancer(), 2)
        finally:
            E.lire_etat = vrai
        self.assertIn("ERREUR inattendue de l'outil (KeyError)", self.erreurs)
        self.sans_post()
        # Un essai dont le bordereau et la géométrie viennent sous une forme imprévue : pas conforme, refusé (1).
        self.faux.retoucher = lambda r: r.update(geometrie=None, bordereau=["imprévu"])
        self.assertEqual(self.lancer("--importer", "--certitude", "90"), 1)
        self.assertEqual(len(self.faux.posts()), 1, "l'essai seul")


# ---------- L'essai

class LEssai(Banc):
    def test_conforme(self):
        self.assertEqual(self.lancer("--certitude", "70"), 0, self.erreurs)
        self.assertIn("CONFORME", self.sortie)
        self.assertIn("à l'arrondi du moteur (admis)", self.sortie)
        self.assertIn("TOTAL PARTIEL", self.sortie, "les avertissements s'affichent")
        posts = self.faux.posts()
        self.assertEqual(len(posts), 1)
        self.assertEqual(posts[0][2], {"essai": "1"})
        self.assertEqual(self.faux.documents[901].mesures, [], "l'essai n'écrit rien")
        r = self.rapport("rapport_essai")
        self.assertEqual((r["statut"], r["conforme"], r["certitude"], r["reponse"]["essai"]), (200, True, 70.0, True))
        self.assertEqual(len(r["outil_sha256"]), 16)
        self.assertIn("moteur", r["reponse"], "le rapport garde la réponse entière (hors de OneDrive)")

    def test_non_conforme_chaque_compte(self):
        cas = {
            "écarts": lambda s: [dict(s[0], lignes=[dict(s[0]["lignes"][0], quantite=21)])] + s[1:],
            "lignes manquantes": lambda s: [dict(s[0], lignes=[])] + s[1:],
            "lignes en trop": lambda s: [dict(s[0], lignes=s[0]["lignes"] + [{"materiau": "Clou ESSAI", "quantite": 400,
                                                                              "unite": "un"}])] + s[1:],
            "erreurs de formule": lambda s: [dict(s[0], lignes=s[0]["lignes"] + [{"materiau": "Vis ESSAI",
                                                                                  "erreur": "division par zéro"}])] + s[1:],
        }
        for quoi, moteur in cas.items():
            with self.subTest(quoi):
                self.faux.requetes.clear()
                self.faux.moteur = moteur
                self.assertEqual(self.lancer("--importer", "--certitude", "95"), 1, quoi)
                self.assertIn(f"bordereau, {quoi} : 1", self.erreurs)
                self.assertEqual([p[2] for p in self.faux.posts()], [{"essai": "1"}], "l'essai seul, pas d'import")
                self.assertEqual(self.faux.documents[901].mesures, [])
        self.faux.moteur = None
        e = echange_essai()
        e["mesures"][0]["value"] = 30.0  # 25 pi tracés : 20 % d'écart, un avertissement au serveur
        chemin, sha = self.fichier(e)
        self.faux.requetes.clear()
        self.assertEqual(self.lancer("--importer", "--certitude", "95", echange=chemin, sha=sha), 1)
        self.assertIn("géométrie, écarts de plus de 0,5 % : 1", self.erreurs)
        self.assertEqual(len(self.faux.posts()), 1)

    def test_200_mais_les_comptes_ne_retombent_pas(self):
        def retoucher(r):
            r["comptes"]["mesures"] = 2
            r["signature"] = "0" * 16
        self.faux.retoucher = retoucher
        self.assertEqual(self.lancer("--importer", "--certitude", "95"), 1)
        self.assertIn("comptes.mesures : 2 au serveur, 3 dans l'échange", self.erreurs)
        self.assertIn("la signature du serveur", self.erreurs)
        self.assertEqual(len(self.faux.posts()), 1)

    def test_503_puis_conforme(self):
        self.faux.occupe["essai"] = 2
        self.assertEqual(self.lancer(), 0, self.erreurs)
        self.assertEqual(len(self.faux.posts()), 3)
        self.assertEqual(self.sortie.count("L'essai se refait"), 2)

    def test_503_toujours(self):
        self.faux.occupe["essai"] = 9
        self.assertEqual(self.lancer(), 2)
        self.assertIn("503", self.erreurs)
        self.assertEqual(len(self.faux.posts()), 3)

    def test_422_du_serveur(self):
        e = echange_essai()
        e["calques"][0]["composite"]["nom"] = "Mur INCONNU"
        chemin, sha = self.fichier(e)
        self.assertEqual(self.lancer("--importer", "--certitude", "95", echange=chemin, sha=sha), 1)
        self.assertIn("« Mur INCONNU » (Recettes ESSAI) n'est pas au catalogue d'EG", self.sortie)
        e = echange_essai()
        e["mesures"][1]["calque_cle"] = "c9"
        chemin, sha = self.fichier(e)
        self.assertEqual(self.lancer(echange=chemin, sha=sha), 1)
        self.assertIn("calque_cle « c9 » inconnu", self.sortie)
        self.assertEqual(self.rapport("rapport_essai")["statut"], 422)


# ---------- L'import

class LImport(Banc):
    def test_conforme_puis_relu(self):
        self.assertEqual(self.lancer("--importer", "--certitude", "90"), 0, self.erreurs)
        self.assertEqual([p[2] for p in self.faux.posts()], [{"essai": "1"}, {}])
        d = self.faux.documents[901]
        sig = E.signature_de(echange_essai())
        self.assertEqual({m["metadata_json"]["passerelle"]["signature"] for m in d.mesures}, {sig})
        self.assertEqual(len(d.mesures), 3)
        r = self.rapport("rapport_import")
        self.assertEqual((r["statut"], r["conforme"], r["certitude"]), (201, True, 90.0))
        base = self.rapport("corrections_base")
        self.assertEqual(base["compte"]["inchangees"], 3)
        self.assertEqual(base["signature"], sig)
        self.assertIn("FAIT : l'import est écrit et relu", self.sortie)

    def test_503_puis_refait_une_fois(self):
        self.faux.occupe["import"] = 1
        self.assertEqual(self.lancer("--importer", "--certitude", "90"), 0, self.erreurs)
        self.assertEqual([p[2] for p in self.faux.posts()], [{"essai": "1"}, {}, {}])
        self.assertIn("l'import se refait, une seule fois", self.sortie)
        self.assertEqual(len(self.faux.documents[901].mesures), 3)

    def test_503_deux_fois(self):
        self.faux.occupe["import"] = 2
        self.assertEqual(self.lancer("--importer", "--certitude", "90"), 2)
        self.assertIn("deux fois sans réponse", self.erreurs)
        self.assertEqual(len(self.faux.posts()), 3, "l'essai, puis l'import deux fois, pas trois")
        self.assertEqual(self.faux.documents[901].mesures, [])

    def test_la_reponse_perdue(self):
        self.faux.perdre_reponse = 1
        self.assertEqual(self.lancer("--importer", "--certitude", "90"), 0, self.erreurs)
        self.assertIn("la réponse s'est perdue", self.sortie)
        self.assertEqual(len(self.faux.posts()), 2, "l'import ne se refait pas : il s'est fait")
        self.assertEqual(self.rapport("corrections_base")["compte"]["inchangees"], 3)

    def test_la_premiere_tentative_s_ecrit_en_retard(self):
        """Sans réponse, le document relu inchangé, l'import refait : la seconde tentative trouve le document déjà
        importé par la première (409). L'outil le voit, et ne dit pas « rien n'est écrit ».
        """
        self.faux.ecrire_en_retard = True
        self.assertEqual(self.lancer("--importer", "--certitude", "90"), 0, self.erreurs)
        self.assertIn("La première tentative s'est écrite", self.sortie)
        self.assertEqual([p[2] for p in self.faux.posts()], [{"essai": "1"}, {}, {}])
        self.assertEqual(len(self.faux.documents[901].mesures), 3)
        self.assertEqual(self.rapport("corrections_base")["compte"]["inchangees"], 3)

    def test_le_document_change_entre_l_essai_et_l_import(self):
        def ajouter(faux):
            faux.documents[901].groupes.append({"id": 1, "document_id": 901, "name": "Ajouté", "sort_order": 0,
                                               "collapsed": False, "created_at": faux.maintenant()})
        self.faux.apres_essai = ajouter
        self.assertEqual(self.lancer("--importer", "--certitude", "90"), 1)
        self.assertIn("n'est plus vide depuis l'essai", self.erreurs)
        self.assertEqual(len(self.faux.posts()), 1)


# ---------- Le remplacement

class LeRemplacement(Banc):
    def setUp(self):
        super().setUp()
        self.importer_dans_le_faux(echange_essai())
        self.sig1 = E.signature_de(echange_essai())
        self.avant, _ = self.fichier(echange_essai(), "avant.json")
        self.v2, self.sha2 = self.fichier(echange_v2(), "v2.json")

    def remplacer(self, *args):
        return self.lancer("--remplacer", self.sig1, "--avant", self.avant, "--certitude", "90", *args,
                           echange=self.v2, sha=self.sha2)

    def test_l_essai_d_un_remplacement_sans_certitude_ou_sous_85(self):
        """L'essai n'écrit rien : il se fait sans --certitude, ou sous 85 ; une certitude donnée va au rapport."""
        base = ["--remplacer", self.sig1, "--avant", self.avant]
        self.assertEqual(self.lancer(*base, echange=self.v2, sha=self.sha2), 0, self.erreurs)
        self.assertIsNone(self.rapport("rapport_essai_remplacer")["certitude"])
        self.assertEqual(self.lancer(*base, "--certitude", "70", echange=self.v2, sha=self.sha2), 0, self.erreurs)
        self.assertIn("l'essai se fait (il n'écrit rien), mais l'écriture irait au Répondant par Eve", self.sortie)
        self.assertEqual(self.rapport("rapport_essai_remplacer")["certitude"], 70.0)
        self.assertEqual([p[2] for p in self.faux.posts()], [{"essai": "1", "remplacer": self.sig1}] * 2)
        self.faux.requetes.clear()
        self.assertEqual(self.lancer(*base, "--importer", "--certitude", "84", echange=self.v2, sha=self.sha2), 1)
        self.assertIn("au Répondant par Eve", self.erreurs)
        self.assertEqual(self.faux.requetes, [], "l'écriture sous 85 : aucune requête")
        self.assertEqual({m["metadata_json"]["passerelle"]["signature"] for m in self.faux.documents[901].mesures},
                         {self.sig1}, "rien n'a changé")

    def test_essai_seul(self):
        self.assertEqual(self.remplacer(), 0, self.erreurs)
        self.assertEqual([p[2] for p in self.faux.posts()], [{"essai": "1", "remplacer": self.sig1}])
        self.assertEqual({m["metadata_json"]["passerelle"]["signature"] for m in self.faux.documents[901].mesures},
                         {self.sig1}, "rien n'a changé")
        self.assertTrue(self.rapport("corrections_avant"))
        self.assertEqual(self.rapport("rapport_essai_remplacer")["reponse"]["remplace"]["mesures"], 3)

    def test_remplace_puis_relu(self):
        self.assertEqual(self.remplacer("--importer"), 0, self.erreurs)
        sig2 = E.signature_de(echange_v2())
        d = self.faux.documents[901]
        self.assertEqual({m["metadata_json"]["passerelle"]["signature"] for m in d.mesures}, {sig2})
        self.assertEqual(len(d.mesures), 4)
        self.assertEqual(self.rapport("rapport_remplacement")["statut"], 201)
        self.assertEqual(self.rapport("corrections_base")["compte"]["inchangees"], 4)
        self.assertIn("FAIT : le remplacement est écrit et relu", self.sortie)

    def test_une_vraie_correction_dans_la_page(self):
        m = self.mesure("m1")
        m["points"][2]["y"] = 250.0
        m["value"] = 28.33
        self.toucher(m)
        self.assertEqual(self.remplacer("--importer"), 1)
        self.assertIn("des corrections ont été faites dans la page", self.erreurs)
        self.assertIn("1 mesure(s) corrigée(s)", self.erreurs)
        self.sans_post()
        self.assertEqual(self.rapport("corrections_avant")["compte"]["corrigees"], 1)

    def test_ce_que_la_garde_du_serveur_ne_voit_pas(self):
        d = self.faux.documents[901]
        cas = [
            ("calque renommé", lambda: d.calques[0].update(name="Murs extérieurs"), "retiré(s) ou renommé(s)"),
            ("saisie changée", lambda: d.calques[0].update(composite_inputs={"hauteur": 9}), "saisies"),
            ("recette changée", lambda: d.calques[0].update(composite_id=505), "recette"),
            ("note changée", lambda: d.calques[1].update(notes="validé par le Répondant"), "note"),
            ("calibration refaite", lambda: d.calibrations[1].update(scale_factor=0.06), "calibration(s) refaite(s)"),
        ]
        for quoi, changer, attendu in cas:
            with self.subTest(quoi):
                sauve = copy.deepcopy(d.__dict__)
                changer()
                self.faux.requetes.clear()
                self.assertEqual(self.remplacer("--importer"), 1, quoi)
                self.assertIn(attendu, self.erreurs)
                self.sans_post()
                d.__dict__.update(copy.deepcopy(sauve))

    def test_une_mesure_retiree_ou_ajoutee(self):
        d = self.faux.documents[901]
        retiree = d.mesures.pop(0)
        self.assertEqual(self.remplacer("--importer"), 1)
        self.assertIn("1 mesure(s) retirée(s) dans la page", self.erreurs)
        d.mesures.insert(0, retiree)
        d.mesures.append({"id": 9999, "document_id": 901, "page_number": 1, "type": "count", "label": "porte",
                          "value": 1.0, "unit": "ft", "points": [{"x": 5.0, "y": 5.0}], "color": "#FF0000",
                          "layer_id": d.calques[0]["id"], "product_id": None, "quantity": None,
                          "metadata_json": {"pdf_base_scale": 1.0}, "created_at": "x", "updated_at": "x"})
        self.assertEqual(self.remplacer("--importer"), 1)
        self.assertIn("1 mesure(s) ajoutée(s) dans la page", self.erreurs)
        self.sans_post()

    def reechelonner(self, cle="m1", k=0.5, garder_marque=True):
        """Ce que la page fait d'une mesure qu'on touche : ses points dans SES coordonnées, ses métadonnées à elle."""
        m = self.mesure(cle)
        m["points"] = [{"x": p["x"] * k, "y": p["y"] * k} for p in m["points"]]
        md = {"pdf_base_scale": k, "is_deduction": False}
        if garder_marque:
            md["passerelle"] = m["metadata_json"]["passerelle"]
        m["metadata_json"] = md
        self.toucher(m)
        return m["id"]

    # ---- Les reproduites (des points ajoutés dans la page, que la nouvelle version recrée aux mêmes endroits). La v2
    # d'essai a une mesure de plus, la m5 (calque « Murs ext », page 1, polyline, « longueur_mur »,
    # (100, 500)-(280, 500)).

    def ajouter_dans_la_page(self, ident=9001, label="longueur_mur", k=1.0, pts=None):
        """Une mesure tracée dans la page après l'import : sans la marque, ses points à l'échelle k de la page."""
        d = self.faux.documents[901]
        pts = pts or [(100, 500), (280, 500)]
        d.mesures.append({"id": ident, "document_id": 901, "page_number": 1, "type": "polyline", "label": label,
                          "value": 10.0, "unit": "ft", "points": [{"x": x * k, "y": y * k} for x, y in pts],
                          "color": "#FF0000", "layer_id": d.calques[0]["id"], "product_id": None, "quantity": None,
                          "metadata_json": {"pdf_base_scale": k}, "created_at": "x", "updated_at": "x"})
        return ident

    def test_une_ajoutee_que_la_v2_reproduit_se_force(self):
        ident = self.ajouter_dans_la_page()
        self.assertEqual(self.remplacer("--importer"), 1, "sans --forcer, la garde du serveur la refuse")
        self.assertIn(f"1 reproduite(s) par le nouvel échange", self.sortie)
        self.assertIn(f"id {ident} → m5 (écart 0 pt)", self.sortie)
        self.assertIn(f"--forcer {ident}", self.sortie, "l'outil le suggère, sans l'ajouter")
        self.assertNotIn("ajoutée(s) dans la page", self.erreurs, "ce n'est plus un ajout qui bloque")
        c = self.rapport("corrections_avant")
        self.assertEqual((c["compte"]["reproduites"], c["compte"]["ajoutees"]), (1, 0))
        self.assertEqual(c["reproduites"][0]["jumelle"], "m5")
        self.assertEqual([p[2] for p in self.faux.posts()], [{"essai": "1", "remplacer": self.sig1}])
        self.faux.requetes.clear()
        self.assertEqual(self.remplacer("--importer", "--forcer", str(ident)), 0, self.erreurs)
        d = self.faux.documents[901]
        self.assertEqual(len(d.mesures), 4, "la v2 : m1, m2, m4 et m5 ; l'ajoutée retirée, puis recréée par la m5")
        self.assertNotIn(ident, [m["id"] for m in d.mesures])
        self.assertEqual(self.rapport("rapport_remplacement")["reponse"]["remplace"]["forcees"], [ident])

    def test_une_reproduite_a_une_autre_echelle(self):
        ident = self.ajouter_dans_la_page(k=0.5)
        self.assertEqual(self.remplacer("--forcer", str(ident)), 0, self.erreurs)
        self.assertEqual(self.rapport("corrections_avant")["compte"]["reproduites"], 1)

    def test_ce_qui_n_est_pas_une_reproduite(self):
        cas = [
            ("une autre étiquette", lambda: [self.ajouter_dans_la_page(label="autre")], 1),
            ("deux ajoutées sur la même jumelle", lambda: [self.ajouter_dans_la_page(9001),
                                                          self.ajouter_dans_la_page(9002)], 2),
            ("un point plus loin que la tolérance", lambda: [self.ajouter_dans_la_page(pts=[(100, 500), (281, 500)])], 1),
            ("le double d'une mesure de l'import, que la v2 garde (la m1)",
             lambda: [self.ajouter_dans_la_page(pts=[(100, 100), (460, 100), (460, 190)])], 1),
        ]
        d = self.faux.documents[901]
        for quoi, ajouter, n in cas:
            with self.subTest(quoi):
                sauve = copy.deepcopy(d.mesures)
                ids = ajouter()
                self.faux.requetes.clear()
                self.assertEqual(self.remplacer("--importer", "--forcer", ",".join(str(i) for i in ids)), 1, quoi)
                self.assertIn(f"{n} mesure(s) ajoutée(s) dans la page", self.erreurs, quoi)
                self.assertEqual(self.rapport("corrections_avant")["compte"]["reproduites"], 0, quoi)
                self.sans_post()
                d.mesures = sauve

    def test_sans_le_nouvel_echange_aucune_reproduite(self):
        """La relecture après l'import (sans nouvel échange) ne classe rien en reproduite."""
        self.ajouter_dans_la_page()
        etat = {"mesures": self.faux.documents[901].mesures, "calques": self.faux.documents[901].calques,
                "groupes": self.faux.documents[901].groupes,
                "calibrations": list(self.faux.documents[901].calibrations.values())}
        cmp = E.comparer_document(echange_essai(), etat, {})
        self.assertEqual((cmp["compte"]["reproduites"], cmp["compte"]["ajoutees"]), (0, 1))
        cmp = E.comparer_document(echange_essai(), etat, {}, e_nouveau=echange_v2())
        self.assertEqual((cmp["compte"]["reproduites"], cmp["compte"]["ajoutees"]), (1, 0))
        self.assertIn(9001, E.forcables(cmp))

    # ---- Les calques reproduits (des saisies vidées dans la page, que la nouvelle version reprend telles quelles). Le
    # 1er calque de l'essai : « Murs ext » (saisie hauteur 8, note « tracé par l'IA »).

    def v2_avec(self, **calque0):
        """La v2, son 1er calque changé comme on le donne."""
        e = echange_v2()
        e["calques"][0].update(calque0)
        return self.fichier(e, "v2_calque.json")

    def remplacer_par(self, v2, sha, *args):
        return self.lancer("--remplacer", self.sig1, "--avant", self.avant, "--certitude", "90", *args,
                           echange=v2, sha=sha)

    def test_un_calque_reproduit_ne_bloque_pas(self):
        self.faux.documents[901].calques[0].update(composite_inputs={"hauteur": 9}, notes="validé")
        v2, sha = self.v2_avec(composite_inputs={"hauteur": 9}, notes="validé")
        self.assertEqual(self.remplacer_par(v2, sha, "--importer"), 0, self.erreurs)
        self.assertIn("calque reproduit par le nouvel échange", self.sortie)
        self.assertIn("« Murs ext » (saisies, note)", self.sortie)
        c = self.rapport("corrections_avant")["calques"]
        self.assertEqual(([x["nom"] for x in c["reproduits"]], c["changes"]), (["Murs ext"], []))
        self.assertIn("FAIT : le remplacement est écrit et relu", self.sortie)

    def test_une_saisie_videe_que_la_nouvelle_version_n_a_plus(self):
        """La saisie vidée dans la page (aucune), et la nouvelle version sans saisie non plus."""
        self.faux.documents[901].calques[0].update(composite_inputs=None)
        v2, sha = self.v2_avec(composite_inputs=None)
        self.assertEqual(self.remplacer_par(v2, sha), 0, self.erreurs)
        self.assertEqual([x["nom"] for x in self.rapport("corrections_avant")["calques"]["reproduits"]], ["Murs ext"])

    def test_un_calque_change_autrement_bloque_toujours(self):
        d = self.faux.documents[901]
        cas = [
            ("la saisie de la page n'est pas celle de la nouvelle version", {"composite_inputs": {"hauteur": 9}},
             {"composite_inputs": {"hauteur": 10}}, "saisies"),
            ("la note de la page n'est pas celle de la nouvelle version", {"notes": "validé"}, {"notes": "autre"}, "note"),
            ("la recette, même si le reste concorde", {"composite_id": 505, "composite_inputs": {"hauteur": 9}},
             {"composite_inputs": {"hauteur": 9}}, "recette"),
        ]
        for quoi, page, nouvelle, attendu in cas:
            with self.subTest(quoi):
                sauve = copy.deepcopy(d.__dict__)
                d.calques[0].update(page)
                v2, sha = self.v2_avec(**nouvelle)
                self.faux.requetes.clear()
                self.assertEqual(self.remplacer_par(v2, sha, "--importer"), 1, quoi)
                self.assertIn(attendu, self.erreurs, quoi)
                self.assertEqual(self.rapport("corrections_avant")["calques"]["reproduits"], [], quoi)
                self.sans_post()
                d.__dict__.update(copy.deepcopy(sauve))

    def test_une_reechelonnee_sans_forcer_puis_forcee(self):
        ident = self.reechelonner()
        self.assertEqual(self.remplacer("--importer"), 1)
        self.assertIn(f"rééchelonnée (même géométrie) : m1 (id {ident})", self.sortie)
        self.assertIn(f"--forcer {ident}", self.sortie, "l'outil le suggère, sans l'ajouter")
        self.assertIn("1 mesure(s) modifiée(s) dans la page depuis l'import", self.sortie, "la garde du serveur")
        self.assertEqual([p[2] for p in self.faux.posts()], [{"essai": "1", "remplacer": self.sig1}])
        self.faux.requetes.clear()
        self.assertEqual(self.remplacer("--importer", "--forcer", str(ident)), 0, self.erreurs)
        self.assertEqual([p[2] for p in self.faux.posts()],
                         [{"essai": "1", "remplacer": self.sig1, "forcer": str(ident)},
                          {"remplacer": self.sig1, "forcer": str(ident)}])
        self.assertEqual(self.rapport("rapport_remplacement")["reponse"]["remplace"]["forcees"], [ident])

    def test_la_marque_perdue_se_force_aussi(self):
        ident = self.reechelonner(garder_marque=False)
        self.assertEqual(self.remplacer("--forcer", str(ident)), 0, self.erreurs)
        self.assertIn("marque perdue", self.sortie)

    def test_forcer_une_mesure_qui_n_est_ni_reechelonnee_ni_touchee(self):
        self.reechelonner()
        autre = self.mesure("m2")["id"]  # inchangée, jamais touchée
        self.assertEqual(self.remplacer("--importer", "--forcer", str(autre)), 1)
        self.assertIn("ni « rééchelonnée(s) », ni « touchée(s) sans écart », ni « couleur seule »", self.erreurs)
        self.sans_post()

    def test_une_touchee_sans_ecart_se_force_une_a_une(self):
        """Seul updated_at a bougé : la garde du serveur la refuse ; --forcer la prend, nommée par l'équipe, jamais
        ajoutée par l'outil.
        """
        ident = self.mesure("m2")["id"]
        self.toucher(self.mesure("m2"))
        self.assertEqual(self.remplacer("--importer"), 1)
        self.assertIn("touchées sans écart 1", self.sortie)
        self.assertIn(f"1 touchée(s) sans écart (seul updated_at a bougé) : m2 (id {ident})", self.sortie)
        self.assertIn(f"--forcer {ident}", self.sortie, "l'outil le suggère, sans l'ajouter")
        self.assertIn("1 mesure(s) modifiée(s) dans la page depuis l'import", self.sortie, "la garde du serveur")
        self.assertEqual([p[2] for p in self.faux.posts()], [{"essai": "1", "remplacer": self.sig1}])
        av = self.rapport("corrections_avant")
        self.assertEqual((av["compte"]["touchees_sans_ecart"], av["touchees_sans_ecart"][0]["id"]), (1, ident))
        self.assertEqual(av["compte"]["inchangees"], 2)
        self.faux.requetes.clear()
        self.assertEqual(self.remplacer("--importer", "--forcer", str(ident)), 0, self.erreurs)
        self.assertEqual([p[2] for p in self.faux.posts()],
                         [{"essai": "1", "remplacer": self.sig1, "forcer": str(ident)},
                          {"remplacer": self.sig1, "forcer": str(ident)}])
        self.assertEqual(self.rapport("rapport_remplacement")["reponse"]["remplace"]["forcees"], [ident])

    def colorier(self, cle, couleur="#00AA00"):
        """Ce que fait le Dirigeant qui marque une mesure vérifiée : sa couleur seule change, et updated_at."""
        m = self.mesure(cle)
        m["color"] = couleur
        self.toucher(m)
        return m

    def test_une_couleur_seule_forcee_puis_le_remplacement_passe(self):
        ident = self.colorier("m2")["id"]
        self.assertEqual(self.remplacer("--importer", "--forcer", str(ident)), 0, self.erreurs)
        self.assertIn("couleur seule 1", self.sortie)
        self.assertIn(f"1 couleur seule (seule la couleur a changé, et updated_at : le geste d'une personne) : m2 "
                      f"(id {ident})", self.sortie)
        self.assertIn(f"(ids {ident}) : le remplacement remet leur couleur à celle de l'échange ; elle sera perdue",
                      self.sortie)
        av, r = self.rapport("corrections_avant"), self.rapport("rapport_remplacement")
        self.assertEqual((av["compte"]["couleur_seule"], av["couleur_seule"][0]["id"]), (1, ident))
        self.assertEqual(av["couleur_perdue"]["ids"], [ident])
        self.assertEqual(r["couleur_perdue"]["ids"], [ident], "chaque rapport qui suit le dit")
        self.assertEqual(r["reponse"]["remplace"]["forcees"], [ident])
        self.assertNotIn("00aa00", (json.dumps(av) + json.dumps(r)).lower(), "les ids, pas les couleurs")
        self.assertEqual(self.rapport("corrections_base")["compte"]["inchangees"], 4)

    def test_une_couleur_seule_non_forcee_la_garde_refuse(self):
        ident = self.colorier("m2")["id"]
        self.assertEqual(self.remplacer("--importer"), 1)
        self.assertIn(f"--forcer {ident}", self.sortie, "l'outil le suggère, sans l'ajouter")
        self.assertIn("1 mesure(s) modifiée(s) dans la page depuis l'import", self.sortie, "la garde du serveur")
        r = self.rapport("rapport_essai_remplacer")
        self.assertEqual(r["statut"], 409)
        self.assertNotIn("couleur_perdue", r, "rien n'est forcé : aucune couleur n'est perdue")
        self.assertEqual([p[2] for p in self.faux.posts()], [{"essai": "1", "remplacer": self.sig1}], "l'essai seul")

    def test_la_couleur_avec_un_autre_changement_bloque(self):
        m = self.colorier("m2")
        m["points"][2]["y"] = 470.0  # et un sommet déplacé : une correction
        self.assertEqual(self.remplacer("--importer", "--forcer", str(m["id"])), 1)
        self.assertIn("des corrections ont été faites dans la page", self.erreurs)
        self.assertIn("1 mesure(s) corrigée(s) dans la page", self.erreurs)
        av = self.rapport("corrections_avant")
        self.assertEqual((av["compte"]["corrigees"], av["compte"]["couleur_seule"]), (1, 0))
        self.assertEqual(av["corrigees"][0]["champs"], ["points", "couleur"])
        self.sans_post()

    def test_plus_de_50_a_forcer(self):
        """« Une couleur par calque » sur tout un document : 55 mesures à forcer, et le remplacement reste bloqué."""
        grand = echange_essai()
        for i in range(52):
            grand["mesures"].append({"cle": f"p{i:02d}", "calque_cle": "c1", "page": 1, "type": "count", "label": "porte",
                                     "value": 1.0, "unit": "ft", "points": [{"x": 10 + i, "y": 10}],
                                     "metadata": {"pdfBaseScale": 1.0}})
        self.faux.documents[901] = Document(901)
        self.importer_dans_le_faux(grand)
        for m in self.faux.documents[901].mesures:
            m["color"] = "#123456"
            self.toucher(m)
        avant, _ = self.fichier(grand, "grand.json")
        g2 = copy.deepcopy(grand)
        g2["source"].update(gel="t2", empreinte="e-t2")
        v2, sha2 = self.fichier(g2, "grand_v2.json")
        self.assertEqual(self.lancer("--remplacer", E.signature_de(grand), "--avant", avant, "--importer", "--certitude",
                                     "90", "--forcer", ",".join(str(m["id"]) for m in self.faux.documents[901].mesures[:50]),
                                     echange=v2, sha=sha2), 1)
        self.assertIn("55 mesures sont à forcer (rééchelonnées 0, touchées sans écart 0, couleur seule 55, reproduites 0)", self.erreurs)
        self.assertIn("au-delà de 50, le remplacement reste bloqué ; une garde du serveur qui passerait sur la couleur est "
                      "un besoin du logiciel, à décider en équipe, puis à signaler au soutien d'Entrepreneur Général, par le "
                      "Répondant", self.erreurs)
        self.assertEqual(self.rapport("corrections_avant")["compte"]["couleur_seule"], 55)
        self.sans_post()

    def test_une_calibration_posee_ailleurs_reste_et_ne_bloque_pas(self):
        """Au serveur, le remplacement n'efface que les mesures, les calques et les groupes, et ne pose que les
        calibrations de l'échange : une calibration d'une autre page reste. Un avertissement.
        """
        d = self.faux.documents[901]
        d.pages = 2
        d.calibrations[2] = {"id": 77, "document_id": 901, "page_number": 2, "scale_factor": 0.02, "unit": "ft",
                             "reference_length": 4.0, "pixel_length": 200.0, "pdf_base_scale": 1.0,
                             "created_at": "x", "updated_at": "x"}
        self.assertEqual(self.remplacer("--importer"), 0, self.erreurs)
        self.assertIn("sur une page que l'échange ne calibre pas (gardée(s) par l'import) : page(s) 2", self.sortie)
        self.assertEqual(self.faux.documents[901].calibrations[2]["id"], 77, "elle est restée")
        self.assertEqual(self.rapport("corrections_base")["calibrations"]["ajoutees"], [2])

    def test_les_memes_points_a_une_autre_echelle_sont_une_correction(self):
        m = self.mesure("m2")
        m["metadata_json"] = dict(m["metadata_json"], pdfBaseScale=0.5)  # les points d'avant, à une autre ancre
        self.toucher(m)
        self.assertEqual(self.remplacer("--importer"), 1)
        self.assertIn("1 mesure(s) corrigée(s)", self.erreurs)
        self.assertEqual(self.rapport("corrections_avant")["corrigees"][0]["champs"], ["echelle"])
        self.sans_post()

    def test_l_echange_d_avant_n_a_pas_la_signature(self):
        self.assertEqual(self.lancer("--remplacer", self.sig1, "--avant", self.v2, "--certitude", "90",
                                     echange=self.v2, sha=self.sha2), 1)
        self.assertIn("--avant est l'échange même", self.erreurs)
        autre, _ = self.fichier(echange_essai(gel="t9"), "t9.json")
        self.assertEqual(self.lancer("--remplacer", self.sig1, "--avant", autre, "--certitude", "90",
                                     echange=self.v2, sha=self.sha2), 1)
        self.assertIn("ce n'est pas l'échange de l'import à remplacer", self.erreurs)
        self.assertEqual(self.faux.requetes, [])

    def test_un_document_vide_n_a_rien_a_remplacer(self):
        d = self.faux.documents[901]
        d.mesures, d.calques, d.groupes = [], [], []
        self.assertEqual(self.remplacer(), 1)
        self.assertIn("il n'y a rien à remplacer", self.erreurs)
        self.sans_post()

    def test_une_correction_entre_l_essai_et_le_remplacement(self):
        def renommer(faux):
            faux.documents[901].calques[1]["name"] = "Gypse 5/8"
        self.faux.apres_essai = renommer
        self.assertEqual(self.remplacer("--importer"), 1)
        self.assertIn("le document a changé dans la page depuis l'essai", self.erreurs)
        self.assertEqual(len(self.faux.posts()), 1, "l'essai seul")


class LesCorrigeesSurDecision(LeRemplacement):
    """--corrigees et --decision : la correction d'une personne, remplacée sur une décision écrite du Répondant. Les
    essais de LeRemplacement y repassent aussi, tels quels."""
    DECISION = "AB-090, point 2 : « oui, la v2 remplace la v1 au Métré d'EG. »"

    def corriger(self, cle="m1", y=250.0):
        """Une personne déplace un point dans la page : la géométrie et la valeur changent, et updated_at."""
        m = self.mesure(cle)
        m["points"][-1]["y"] = y
        m["value"] = round(float(m["value"]) * 1.4 + 1.0, 3)
        self.toucher(m)
        return m

    def sur_decision(self, ids, *args, decision=None):
        return self.remplacer("--corrigees", ",".join(str(i) for i in ids), "--decision", decision or self.DECISION, *args)

    def test_les_entrees_de_la_decision(self):
        m = self.corriger()
        i = str(m["id"])
        for args, attendu in ((("--corrigees", i), "--corrigees exige --decision"),
                              (("--corrigees", i, "--decision", "Le Répondant est d'accord pour le remplacement"), "avec sa référence"),
                              (("--corrigees", i, "--decision", "AB-090"), "avec sa référence"),
                              (("--decision", self.DECISION), "--decision ne sert qu'avec --corrigees"),
                              (("--corrigees", "un,deux", "--decision", self.DECISION), "des numéros de mesures"),
                              (("--corrigees", i, "--forcer", i, "--decision", self.DECISION), "pas aux deux")):
            with self.subTest(args):
                self.assertEqual(self.remplacer(*args), 2)
                self.assertIn(attendu, self.erreurs)
        self.assertEqual(self.lancer("--corrigees", i, "--decision", self.DECISION), 2)
        self.assertIn("--corrigees ne sert qu'avec --remplacer", self.erreurs)
        beaucoup = ",".join(str(n) for n in range(1, 41))
        autres = ",".join(str(n) for n in range(101, 131))
        self.assertEqual(self.remplacer("--corrigees", beaucoup, "--forcer", autres, "--decision", self.DECISION), 2)
        self.assertIn("ensemble", self.erreurs)
        self.assertEqual(self.faux.requetes, [], "des entrées fautives : aucune requête")

    def test_l_essai_sur_decision_garde_la_copie(self):
        m = self.corriger()
        avant = copy.deepcopy(self.faux.documents[901].mesures)
        self.assertEqual(self.sur_decision([m["id"]]), 0, self.erreurs)
        self.assertEqual([p[2] for p in self.faux.posts()],
                         [{"essai": "1", "remplacer": self.sig1, "forcer": str(m["id"])}])
        self.assertEqual(self.faux.documents[901].mesures, avant, "l'essai n'écrit rien")
        copie = self.rapport("copie_document")
        self.assertEqual(copie["etat"]["mesures"], json.loads(json.dumps(avant)), "la correction de la personne, gardée")
        self.assertEqual({k: len(v) for k, v in copie["etat"].items()},
                         {"mesures": 3, "calques": 2, "groupes": len(self.faux.documents[901].groupes),
                          "calibrations": len(self.faux.documents[901].calibrations)})
        r = self.rapport("rapport_essai_remplacer")
        self.assertEqual((r["corrigees"], r["decision"]), ([m["id"]], self.DECISION))
        self.assertEqual([x["cle"] for x in r["corrigees_remplacees"]], ["m1"])
        self.assertIn("points", r["corrigees_remplacees"][0]["champs"])
        self.assertIn("AB-090", self.sortie)
        self.assertIn("la copie du document d'avant, relue", self.sortie)

    def test_le_remplacement_sur_decision(self):
        m = self.corriger()
        self.assertEqual(self.sur_decision([m["id"]], "--importer"), 0, self.erreurs)
        sig2 = E.signature_de(echange_v2())
        d = self.faux.documents[901]
        self.assertEqual({x["metadata_json"]["passerelle"]["signature"] for x in d.mesures}, {sig2})
        self.assertEqual(self.rapport("corrections_base")["compte"]["inchangees"], 4)
        self.assertEqual(self.rapport("rapport_remplacement")["decision"], self.DECISION)
        self.assertEqual(self.rapport("copie_document")["etat"]["mesures"][0]["points"][-1]["y"], 250.0)
        self.assertIn("FAIT : le remplacement est écrit et relu", self.sortie)
        self.assertIn("1 correction(s) de la page remplacée(s), sur décision", self.sortie)

    def test_une_correction_que_la_decision_ne_nomme_pas(self):
        m1, m2 = self.corriger("m1"), self.corriger("m2", y=60.0)
        self.assertEqual(self.sur_decision([m1["id"]], "--importer"), 1)
        self.assertIn("la décision ne couvre pas la différence", self.erreurs)
        self.assertIn(f"mais pas nommée(s) par --corrigees : {m2['id']}", self.erreurs)
        self.sans_post()
        self.assertEqual(self.sur_decision([m1["id"], m2["id"]], "--importer"), 0, self.erreurs)

    def test_une_mesure_nommee_qui_n_est_pas_corrigee(self):
        m1, m2 = self.corriger("m1"), self.mesure("m2")
        self.assertEqual(self.sur_decision([m1["id"], m2["id"]], "--importer"), 1)
        self.assertIn(f"mais pas corrigée(s) dans la page : {m2['id']}", self.erreurs)
        self.sans_post()

    def test_la_decision_ne_leve_que_les_corrigees(self):
        """Un ajout, un retrait, un calque renommé ou une calibration refaite bloquent toujours."""
        d = self.faux.documents[901]
        m = self.corriger("m1")
        cas = [("un calque renommé", lambda: d.calques[0].update(name="Murs extérieurs"), "retiré(s) ou renommé(s)"),
               ("une calibration refaite", lambda: d.calibrations[1].update(scale_factor=0.06), "calibration(s) refaite(s)"),
               ("un retrait", lambda: d.mesures.remove(self.mesure("m4")), "1 mesure(s) retirée(s)"),
               ("un ajout", lambda: self.ajouter_dans_la_page(label="porte"), "1 mesure(s) ajoutée(s)")]
        for quoi, changer, attendu in cas:
            with self.subTest(quoi):
                sauve = copy.deepcopy(d.__dict__)
                changer()
                self.faux.requetes.clear()
                self.assertEqual(self.sur_decision([m["id"]], "--importer"), 1, quoi)
                self.assertIn(attendu, self.erreurs)
                self.sans_post()
                d.__dict__.update(copy.deepcopy(sauve))

    def test_le_document_change_apres_la_copie(self):
        """Entre l'essai et l'écriture : la même mesure corrigée encore, ou une autre. Rien ne part."""
        for quoi, changer in (("la même, encore", lambda f: self.corriger("m1", y=300.0)),
                              ("une autre", lambda f: self.corriger("m2", y=70.0))):
            with self.subTest(quoi):
                d = self.faux.documents[901]
                sauve = copy.deepcopy(d.__dict__)
                m = self.corriger("m1")
                self.faux.requetes.clear()
                self.faux.apres_essai = changer
                self.assertEqual(self.sur_decision([m["id"]], "--importer"), 1)
                self.assertIn("le document a changé dans la page depuis l'essai", self.erreurs)
                self.assertIn("le document n'est plus celui de la copie", self.erreurs)
                self.assertEqual(len(self.faux.posts()), 1, "l'essai seul")
                self.faux.apres_essai = None
                d.__dict__.update(sauve)

    def test_une_copie_qui_ne_se_relit_pas(self):
        m = self.corriger()
        vrai = E.Rapports.ecrire

        def abimer(r, nom, contenu):
            if nom == "copie_document":
                contenu = copy.deepcopy(contenu)
                contenu["etat"]["mesures"].pop()
            return vrai(r, nom, contenu)
        E.Rapports.ecrire = abimer
        try:
            self.assertEqual(self.sur_decision([m["id"]], "--importer"), 2)
        finally:
            E.Rapports.ecrire = vrai
        self.assertIn("ne se relit pas comme le document", self.erreurs)
        self.sans_post()

    def test_une_forcee_et_une_corrigee_ensemble(self):
        m2 = self.mesure("m2")
        self.toucher(m2)                                    # touchée sans écart : --forcer
        m1 = self.corriger("m1")                            # corrigée : --corrigees, sur décision
        self.assertEqual(self.sur_decision([m1["id"]], "--forcer", str(m2["id"]), "--importer"), 0, self.erreurs)
        self.assertEqual(self.faux.posts()[-1][2]["forcer"], f"{m2['id']},{m1['id']}")
        self.assertEqual(sorted(self.rapport("rapport_remplacement")["reponse"]["remplace"]["forcees"]),
                         sorted([m1["id"], m2["id"]]))

    def test_sous_85_sur_decision(self):
        m = self.corriger()
        self.assertEqual(self.lancer("--remplacer", self.sig1, "--avant", self.avant, "--certitude", "84", "--importer",
                                     "--corrigees", str(m["id"]), "--decision", self.DECISION,
                                     echange=self.v2, sha=self.sha2), 1)
        self.assertIn("au Répondant par Eve", self.erreurs)
        self.assertEqual(self.faux.requetes, [])


class LAide(unittest.TestCase):
    def test_l_aide(self):
        sortie = io.StringIO()
        with contextlib.redirect_stdout(sortie):
            self.assertEqual(E.main(["--help"]), 0)
        t = sortie.getvalue()
        for x in ("envoyer_metre_eg.py : l'envoi d'un métré gelé de l'Estimateur au Métré d'Entrepreneur Général",
                  "LES ENTRÉES", "LES GARDES", "LES CODES DE SORTIE", "--certitude"):
            self.assertIn(x, t)


if __name__ == "__main__":
    unittest.main(verbosity=2)
