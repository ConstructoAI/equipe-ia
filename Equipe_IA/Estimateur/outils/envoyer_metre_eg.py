# -*- coding: utf-8 -*-
r"""envoyer_metre_eg.py : l'envoi d'un métré gelé de l'Estimateur au Métré d'Entrepreneur Général, par la route de
l'import.

    POST <adresse d'EG>/metre/api/metre/documents/<id>/import[?essai=1][&remplacer=<sig>][&forcer=<id,…>]

L'Eve du poste le lance, au jeton, sur le relais de Mathieu au fil (que Mathieu le lance lui-même se décide en
équipe) :

    python -I -X utf8 Estimateur\outils\envoyer_metre_eg.py --echange <échange.json> --sha256 <64 hex> --document <id>
        --pdf <64 hex> [--certitude N --importer] [--remplacer <16 hex> --avant <l'échange importé d'avant>]
        (depuis le dossier d'Eve, Equipe_IA ; sans --importer, l'essai seul)

LE BUT. Ce qui part en ligne est bien l'échange que Mathieu a gelé et contrôlé, sur le bon plan. Rien ne s'écrit sans
un essai conforme fait juste avant et sans la règle des 85 %. Un remplacement n'efface aucune correction faite dans la
page. Le jeton ne s'affiche jamais, et l'écran ne montre que des comptes, jamais un coût.

LES ENTRÉES (celles du relais de Mathieu) :
  --echange <chemin>     l'échange « metre_echange v1 », gelé et contrôlé
  --sha256 <64 hex>      le sha256 de ce fichier, donné par le relais
  --document <id>        le document du Métré d'EG visé
  --pdf <64 hex>         le sha256 du PDF de ce document, en ligne
  --importer             pour écrire. Sans lui, l'outil ne fait que l'essai (?essai=1), qui n'écrit rien
  --remplacer <16 hex>   la signature de l'import d'avant, que celui-ci remplace. L'essai se fait sur le remplacement,
                         et l'écriture aussi avec --importer
  --avant <chemin>       l'échange importé d'avant, exigé avec --remplacer, pour relire les corrections faites dans la page
  --forcer <id,…>        les mesures à qui la garde du remplacement passe outre, nommées une à une, sur décision
                         d'équipe : seulement des « rééchelonnées » (même géométrie), des « touchées sans écart » (seul
                         updated_at a bougé) ou des « couleur seule » (dont la couleur sera perdue), 50 au plus.
                         L'outil n'en ajoute jamais de lui-même
  --corrigees <id,…>     les mesures CORRIGÉES dans la page que la nouvelle version remplace quand même, nommées une à une,
                         sur une décision écrite du Répondant. Toutes, et elles seules : une correction de plus, ou de
                         moins, et rien ne part
  --decision <texte>     cette décision, mot pour mot, avec sa référence (le numéro de son relais au fil, ou « nº … ») ;
                         exigée avec --corrigees, elle va à chaque rapport
  --certitude N          le pourcentage de l'équipe, exigé avec --importer (l'écriture). Sous 85 : refusé, au Répondant
                         par Eve. L'essai, qui n'écrit rien, se fait sans lui, ou sous 85 ; une certitude donnée va
                         au rapport
  --rapport <dossier>    où vont les rapports JSON. Par défaut, C:\Dev\Metres\<NNN>\import\, le dossier de travail de
                         l'échange. Jamais dans OneDrive ni dans le dossier partagé (son lecteur facultatif compris :
                         « lecteur_partage » au profil de l'entreprise), ni sous « Dossier Clients » : les rapports d'EG
                         portent les prix du catalogue

LES GARDES, dans l'ordre (aucune requête en ligne avant les gardes 1 à 5) :
  1. Les entrées : les formats ; --forcer et --corrigees seulement avec --remplacer ; --corrigees seulement avec
     --decision, qui porte sa référence ; --remplacer seulement avec --avant.
  2. Le 85 %, pour l'écriture : --importer exige --certitude N. Sous 85, l'outil refuse, et la décision va au
     Répondant par Eve, avec le pourcentage. L'essai, même celui d'un remplacement, se fait sans certitude ou sous 85,
     puisqu'il n'écrit rien ; une certitude donnée va dans chaque rapport.
  3. Les rapports : un dossier hors de OneDrive, du dossier partagé et de « Dossier Clients », vérifié avant d'écrire
     quoi que ce soit.
  4. L'échange : il a le sha256 du relais (ce qui part est ce qui a été gelé) ; c'est un « metre_echange » v1 ; son
     document.sha256 est le --pdf du relais ; il a son attendu.bordereau. Les bornes connues du serveur sont vérifiées
     avant l'envoi, toutes à la fois : la note d'un calque (1 000 caractères), composite_inputs (16 Ko), la metadata
     d'une mesure avec sa marque (64 Ko), bom_var_target (120), les noms (255), le type (50), le nombre de valeurs JSON
     (320 000). La taille du corps (10 Mo par défaut) n'est qu'un avertissement.
  5. Avec --remplacer : l'échange d'avant a bien la signature --remplacer, et son document.sha256 est le même plan.
  6. Le document, en ligne (des GET, au jeton d'Eve lu par acces_base, sans suivre aucune redirection) : il
     existe (un document inconnu est refusé), il a son PDF, ce PDF a le sha256 --pdf, il a assez de pages (un
     pages_total différent n'est qu'un avertissement). C'est la logique de verifier_document_eg.py.
  7. Vide ? Sans --remplacer, un document qui a déjà des mesures, des calques ou des groupes est refusé (les
     calibrations sont permises). Avec --remplacer, un document vide est refusé : il n'y a rien à remplacer.
  8. Avec --remplacer : les corrections faites dans la page depuis l'import d'avant, relues d'office. C'est la
     logique de corrections_eg.py, reprise ici. Elle compare les mesures, avec en plus le produit, la quantité, la
     déduction, son parent, la pente et l'échelle des points. Elle compare aussi ce que la garde du serveur ne voit
     pas : les calques (renommés, recette, saisies, variable cible, note, groupe), les groupes et les calibrations. Une
     mesure touchée dans la page (updated_at a bougé) sans aucun autre changement, la couleur comprise, est « touchée
     sans écart ». Une mesure dont seule la couleur a changé (et updated_at) est « couleur seule » : ni une
     correction, ni une touchée sans écart. La couleur ne change aucune quantité, mais c'est le geste d'une personne
     (le Dirigeant peut s'en servir pour marquer ce qu'il a vérifié), et le remplacement la remettrait à celle de
     l'échange. La couleur avec un autre changement : une correction. Une correction, un ajout ou un retrait : refusé ;
     sauf un ajout que le NOUVEL échange reproduit (des points ajoutés dans la page, que la nouvelle version reprend) :
     une mesure de la page sans la marque, qui a dans le nouvel échange une seule jumelle (le même calque, la même
     étiquette, le même type, la même page, les mêmes points à la tolérance, après la mise à l'échelle), que rien
     d'autre ne reproduit déjà ; c'est une « reproduite », montrée à part avec sa jumelle et son écart. De même pour un
     calque : changé dans la page, mais seulement par ses saisies, sa note ou sa variable cible, et à des valeurs que le
     calque du même nom a dans le nouvel échange (des saisies vidées dans la page, que la nouvelle version n'a plus),
     c'est un « calque reproduit », montré à part, qui ne bloque pas : le remplacement le recrée tel qu'il est.
     --forcer n'accepte que les « rééchelonnées », les « touchées sans écart », les « couleur seule » et les
     « reproduites » ; quand une couleur seule est forcée, chaque rapport dit que sa couleur sera perdue (les ids, pas
     les couleurs). Au-delà de 50 mesures à forcer (« Une couleur par calque » sur tout un document, par exemple), le
     remplacement reste bloqué. Une calibration posée dans la page sur une page que l'échange ne calibre pas n'est
     qu'un avertissement : l'import la garde (le remplacement n'efface que les mesures, les calques et les groupes, et
     il ne pose que les calibrations de l'échange).
     Les corrections remplacées SUR DÉCISION (--corrigees, --decision) : quand le Répondant a vu la correction d'une
     personne et dit que la nouvelle version la remplace, les mesures corrigées sont nommées une à une, et l'ensemble
     nommé doit être exactement celui que la page porte. Rien d'autre ne passe : un ajout, un retrait, une valeur
     seule, un calque, un groupe ou une calibration touchés bloquent comme avant. D'abord, le document entier (ses
     mesures, ses calques, ses groupes, ses calibrations) est copié dans un rapport « copie_document_… », relu du disque
     et comparé : la correction d'une personne se garde toujours. L'avant et l'après de chaque correction vont au
     rapport, avec la décision.
  9. L'essai, toujours d'abord (?essai=1, qui n'écrit rien ; sur un 503 ou sans réponse, il se refait). « Conforme »,
     en clair : le code 200 ; au bordereau, conforme, et 0 écart, 0 manquante, 0 en trop, 0 erreur de formule (les
     arrondis du moteur sont admis) ; à la géométrie, 0 écart. Les comptes doivent retomber sur l'échange : les
     mesures, les calques, les groupes, les calibrations, les déductions, les lignes attendues, la signature, et, au
     remplacement, ce qui est remplacé et les mesures forcées. Le code 200 seul ne suffit pas : l'essai répond 200
     même quand le bordereau ne retombe pas. Les avertissements s'affichent, sans bloquer.
 10. L'écriture, seulement avec --importer, et seulement si l'essai qui vient d'être fait est conforme. Avec
     --remplacer, les corrections sont relues encore une fois juste avant ; avec --corrigees, le document doit être
     encore, à l'octet, celui de la copie.
 11. Après le 201 : le document se relit (le nombre de mesures, leur marque, la signature, les numéros rendus), puis
     la base des corrections (tout « inchangé ») est écrite. Sur un 503, ou sans réponse, l'outil relit le document avant
     tout. S'il est resté tel quel, l'import se refait une seule fois ; si cette seconde tentative trouve le document
     déjà importé par la première (le serveur travaillait encore), c'est écrit, une fois. S'il porte le nouvel import,
     la réponse s'est perdue, et l'outil le relit. Autrement, il s'arrête.

LES RAPPORTS (dans --rapport, jamais écrasés) : rapport_essai_…, rapport_essai_remplacer_…, rapport_import_…,
rapport_remplacement_…, corrections_avant_…, copie_document_… (avec --corrigees) et corrections_base_…, horodatés comme ceux d'avant (AAAA-MM-JJ_HHhMM).
Chacun porte la réponse du serveur, telle quelle, sous « reponse ». Elle contient les prix du catalogue d'EG : un
rapport ne se livre jamais au client, et ne se copie pas dans OneDrive.

LES CODES DE SORTIE, comme verifier_document_eg.py :
  0  fait : l'essai est conforme (sans --importer), ou l'import est écrit et relu ;
  1  refusé : une garde, ou le serveur (non conforme, 404, 409, 413, 422). Rien n'est écrit ;
  2  une erreur : les entrées, le réseau, un 429, une réponse inattendue, ou une relecture qui ne retombe pas après une
     écriture (le message dit alors ce qui est écrit).

Pas d'option pour créer un projet ou un document du Métré : l'outil n'en crée pas. La bibliothèque standard
seulement ; à lancer par « python -I -X utf8 ». acces_base.py (le jeton) et entreprise.py (le profil) se trouvent
depuis l'emplacement de ce fichier (Equipe_IA\Estimateur\outils → Equipe_IA\scripts), jamais d'après le dossier courant.
Reprend la logique de verifier_document_eg.py et de corrections_eg.py, qu'on ne peut pas importer, puisqu'ils
travaillent dès leur chargement. Si corrections_eg.py change, ce qui est repris ici se revoit avec lui. Les essais,
hors ligne, contre un faux Métré d'EG : essais_envoyer_metre_eg.py, à côté.
"""
import argparse
import datetime
import hashlib
import http.client
import json
import math
import os
import re
import sys
import time
import traceback
import urllib.error
import urllib.request
from collections import Counter

sys.dont_write_bytecode = True  # aucun __pycache__ dans le dossier partagé (OneDrive), ni à côté d'acces_base

SITE = ""  # l'adresse du logiciel : acces_base.site() (le profil de l'entreprise, entreprise.SITE), lue avant tout appel
API = "/metre/api/metre"
# Equipe_IA\scripts (acces_base.py, qui lit lui-même le jeton ; entreprise.py) : deux niveaux au-dessus de ce fichier
# (Equipe_IA\Estimateur\outils\x.py), jamais d'après le dossier courant. Le dossier partagé (OneDrive) est au-dessus
# d'Equipe_IA.
_EQUIPE_IA = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPTS_ADJOINTE = os.path.join(_EQUIPE_IA, "scripts")
PARTAGE = os.path.dirname(_EQUIPE_IA)
RACINE_METRES = r"C:\Dev\Metres"
SEUIL_CERTITUDE = 85

# Les bornes connues du serveur. Toutes, sauf la taille du corps, sont des refus.
NOTES_CALQUE_MAX = 1000  # des caractères, et non des octets (une note accentuée de plus de 1 000 octets peut passer)
MAX_COMPOSITE_INPUTS = 16 * 1024  # len(json.dumps(composite_inputs))
MAX_METADATA = 64 * 1024  # len(json.dumps(metadata)), la marque comprise
MAX_BOM_VAR_TARGET = 120  # la variable cible d'un calque
MAX_NOM = 255  # les noms des calques et des groupes, l'étiquette d'une mesure, projet.nom
MAX_NOM_DOCUMENT = 512  # document.nom
MAX_TYPE = 50  # le type d'une mesure
MAX_VALEURS_JSON = 320_000  # les chaînes (clés comprises), nombres, objets, listes (413)
MAX_CORPS = 10 * 1024 * 1024  # la taille du corps par défaut (413) : un réglage du serveur, donc un avertissement
MAX_FORCER = 50  # les mesures à forcer, au plus
TYPES_CONNUS = ("area", "perimeter", "polyline", "distance", "count")  # les types de mesure que le serveur connaît

TOLERANCE_VALEUR = 0.005  # corrections_eg.py : en deçà de 0,5 %, une valeur recalculée n'est pas une correction
DELAI_GET, DELAI_PDF, DELAI_POST = 120, 300, 300  # secondes ; le serveur coupe une requête de l'import à 120 s
ATTENTES_ESSAI = (15, 30)  # un 503 (le projet occupé) ou pas de réponse : l'essai se refait après 15 s, puis 30 s
ATTENTE_IMPORT = 15  # avant de relire le document, après un import resté sans réponse
MONTANT = re.compile(r"\d[\d \u00a0\u202f.,]*\s*\$|\$\s*\d")  # un montant (« 0,00 $ », « $0 ») : masqué à l'écran


class Refus(Exception):
    """Une garde, ou le serveur, dit non : rien n'est écrit (code 1)."""

    def __init__(self, titre, details=()):
        super().__init__(titre)
        self.details = [str(d) for d in details]


class Panne(Exception):
    """Une erreur : le réseau, un 429, une réponse inattendue, une relecture qui ne retombe pas (code 2)."""

    def __init__(self, titre, details=()):
        super().__init__(titre)
        self.details = [str(d) for d in details]


class Injoignable(Exception):
    """Aucune réponse (le réseau, un délai) : l'essai se refait ; après un import, le document se relit d'abord."""


def dire(*morceaux, err=False):
    """Une ligne à l'écran. Un montant qui s'y glisserait est masqué : l'écran ne montre jamais un coût."""
    t = " ".join(str(m) for m in morceaux)
    print(MONTANT.sub("[montant masqué]", t), file=sys.stderr if err else sys.stdout, flush=True)


def quelques(liste_, n=5):
    """Les n premiers d'une liste, puis « … et N autres »."""
    l = [str(x) for x in liste_]
    return l[:n] + ([f"… et {len(l) - n} autre(s), au rapport"] if len(l) > n else [])


# ---------- Le réseau : le jeton, aucune redirection suivie

class SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):  # une redirection renverrait l'en-tête Authorization ailleurs
        return None


OUVREUR = urllib.request.build_opener(SansRedirection)


def lire_jeton():
    """Le jeton d'Eve, que acces_base.py lit lui-même. Il ne s'affiche jamais."""
    if SCRIPTS_ADJOINTE not in sys.path:
        sys.path.insert(0, SCRIPTS_ADJOINTE)
    import acces_base  # noqa: E402 (seulement ici : un essai hors ligne ne le charge jamais)
    global SITE
    if hasattr(acces_base, "site"):  # EG_SITE, l'essai : le site avant le jeton, qui ne rend alors que
        SITE = acces_base.site()     # EG_JETON_ESSAI, jamais celui de l'entreprise ; sans EG_SITE, l'adresse du profil
        if getattr(acces_base, "en_essai", lambda: False)():
            print("SITE D'ESSAI : " + SITE, file=sys.stderr)
    else:
        import entreprise  # noqa: E402 (le profil : l'adresse du logiciel, jamais en dur)
        SITE = entreprise.SITE
    cle = acces_base.jeton()
    cle = cle[0] if isinstance(cle, tuple) else cle
    if not (isinstance(cle, str) and cle.startswith("eg_")):
        raise Panne("jeton d'Eve introuvable ou de forme inattendue (rien n'est affiché)")
    return cle


def json_ou_texte(octets):
    try:
        return json.loads(octets.decode("utf-8"))
    except (UnicodeDecodeError, ValueError):
        return octets.decode("utf-8", "replace")[:300]


class EG:
    """Les requêtes au Métré d'EG : le jeton dans l'en-tête, jamais ailleurs ; une redirection est refusée."""

    def __init__(self, jeton):
        self._entetes = {"Authorization": "Bearer " + jeton, "User-Agent": "envoyer_metre_eg.py (Estimateur)"}

    def _envoyer(self, methode, route, corps=None, accept="application/json", delai=DELAI_GET):
        h = dict(self._entetes, Accept=accept)
        if corps is not None:
            h["Content-Type"] = "application/json"
        req = urllib.request.Request(SITE + route, data=corps, headers=h, method=methode)
        try:
            with OUVREUR.open(req, timeout=delai) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if 300 <= e.code < 400:
                vers = e.headers.get("Location", "") if e.headers else ""
                raise Panne(f"{methode} {route.split('?')[0]} : une redirection ({e.code}{', vers ' + vers if vers else ''}),"
                            " refusée : elle renverrait le jeton ailleurs. Rien n'est suivi.")
            if e.code == 429:
                raise Panne("429 : trop d'essais. Attendre 15 minutes, sans réessayer.")
            try:
                return e.code, e.read()
            except (OSError, http.client.HTTPException):
                return e.code, b""
        except (urllib.error.URLError, TimeoutError, OSError, http.client.HTTPException) as e:
            raison = getattr(e, "reason", None) or type(e).__name__
            raise Injoignable(f"{methode} {route.split('?')[0]} : le serveur ne répond pas ({raison})")

    def get_json(self, route):
        try:
            s, b = self._envoyer("GET", route)
        except Injoignable as x:
            raise Panne(str(x))
        return s, json_ou_texte(b)

    def get_pdf(self, route):
        try:
            return self._envoyer("GET", route, accept="application/pdf", delai=DELAI_PDF)
        except Injoignable as x:
            raise Panne(str(x))

    @staticmethod
    def route_import(doc, essai, remplacer, forcer):
        q = (["essai=1"] if essai else []) + ([f"remplacer={remplacer}"] if remplacer else []) \
            + ([f"forcer={','.join(str(i) for i in forcer)}"] if forcer else [])
        return f"{API}/documents/{doc}/import" + ("?" + "&".join(q) if q else "")

    def post_import(self, doc, corps, essai, remplacer, forcer):
        route = self.route_import(doc, essai, remplacer, forcer)
        s, b = self._envoyer("POST", route, corps=corps, delai=DELAI_POST)
        return route, s, json_ou_texte(b)


def liste(v, *cles):
    """Une liste, qu'elle vienne nue ou sous l'une des clés (comme verifier_document_eg.py)."""
    if isinstance(v, list):
        return v
    if isinstance(v, dict):
        for k in cles + ("items",):
            if isinstance(v.get(k), list):
                return v[k]
    return None


def lire_etat(eg, doc):
    """Les mesures, les calques, les groupes et les calibrations du document, en ligne (des GET)."""
    etat = {}
    for nom, route, cles in (("mesures", "measurements", ("measurements",)), ("calques", "layers", ("layers",)),
                             ("groupes", "layer-groups", ("groups", "layer_groups")),
                             ("calibrations", "calibrations", ("calibrations",))):
        s, v = eg.get_json(f"{API}/documents/{doc}/{route}")
        l = liste(v, *cles) if s == 200 else None
        if l is None:
            raise Panne(f"le document nº {doc}, {nom} : réponse {s} inattendue", [str(v)[:200]])
        etat[nom] = [x for x in l if isinstance(x, dict)]
    return etat


def lire_produits(eg):
    """Le catalogue d'EG, réduit à {id: (nom, catégorie)} : les prix ne sont pas gardés, même en mémoire."""
    s, v = eg.get_json(f"{API}/products")
    l = liste(v, "products") if s == 200 else None
    if l is None:
        raise Panne(f"le catalogue d'EG : réponse {s} inattendue")
    return {p.get("id"): (p.get("name"), p.get("category") or "") for p in l if isinstance(p, dict)}


def instantane(etat):
    """Les numéros des fiches du document : ce qui dit, après un import sans réponse, s'il s'est fait."""
    return tuple(frozenset(x.get("id") for x in etat[k]) for k in ("mesures", "calques", "groupes"))


# ---------- L'échange : son sha256, sa forme, sa signature, les bornes

def sha256_de(octets):
    return hashlib.sha256(octets).hexdigest()


def est_hex(s, n):
    return isinstance(s, str) and len(s) == n and all(c in "0123456789abcdef" for c in s)


def lire_octets(chemin, quoi):
    try:
        with open(chemin, "rb") as f:
            return f.read()
    except OSError as x:
        raise Panne(f"{quoi} ne se lit pas : {x}")


def lire_json(octets, quoi):
    try:
        return json.loads(octets)  # comme le serveur : UTF-8, avec ou sans BOM
    except (UnicodeDecodeError, ValueError) as x:
        raise Panne(f"{quoi} n'est pas du JSON lisible : {x}")


def dict_ou_vide(v):
    return v if isinstance(v, dict) else {}


def signature_de(e):
    """La signature d'un import (comme le serveur la calcule ; corrections_eg.py) : 16 chiffres du sha256 de
    {source: {projet, empreinte, gel}, projet: projet.nom, document: document.nom}, trié et serré.
    """
    src = dict_ou_vide(dict_ou_vide(e).get("source"))
    ident = {"source": {"projet": src.get("projet"), "empreinte": src.get("empreinte"), "gel": src.get("gel")},
             "projet": dict_ou_vide(e.get("projet")).get("nom"), "document": dict_ou_vide(e.get("document")).get("nom")}
    texte = json.dumps(ident, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()[:16]


def analyser_echange(e, pdf):
    """Les contrôles de forme (la garde 4), et ce que l'essai doit rendre si tout retombe."""
    err = []
    if not isinstance(e, dict):
        raise Refus("l'échange n'est pas un objet JSON : rien n'est envoyé.")
    if e.get("format") != "metre_echange":
        err.append(f"format « {e.get('format')} » : un « metre_echange » est attendu")
    v = e.get("version")
    if isinstance(v, bool) or v != 1:
        err.append(f"version {v!r} : la version 1 est attendue")
    projet, document = dict_ou_vide(e.get("projet")), dict_ou_vide(e.get("document"))
    nom = projet.get("nom")
    if not (isinstance(nom, str) and nom.strip() and len(nom) <= MAX_NOM):
        err.append(f"projet.nom : un texte de 1 à {MAX_NOM} caractères est exigé")
    nom = document.get("nom")
    if not (isinstance(nom, str) and nom.strip() and len(nom) <= MAX_NOM_DOCUMENT):
        err.append("document.nom manquant")
    sha_doc = document.get("sha256")
    sha_doc = sha_doc.strip().lower() if isinstance(sha_doc, str) else None
    if not est_hex(sha_doc, 64):
        err.append("document.sha256 absent ou illisible : l'échange ne nomme pas son plan (64 chiffres hexadécimaux)")
    elif sha_doc != pdf:
        err.append("document.sha256 de l'échange n'est pas le --pdf du relais : ce n'est pas le même plan")
    src = dict_ou_vide(e.get("source"))
    for k in ("projet", "empreinte", "gel"):
        if not (isinstance(src.get(k), str) and src[k].strip()):
            err.append(f"source.{k} manquant : un échange gelé le porte, et la signature de l'import en dépend")
    for k in ("pages", "groupes", "calques", "mesures"):
        if not isinstance(e.get(k), list):
            err.append(f"« {k} » : une liste est exigée")
    att = dict_ou_vide(e.get("attendu")).get("bordereau")
    if not isinstance(att, list) or not att:
        err.append("attendu.bordereau absent ou vide : le bordereau d'EG ne serait pas comparé, et rien ne serait conforme")
    if err:
        raise Refus("l'échange est refusé avant tout envoi :", err)
    pages_cal = [p.get("page") for p in e["pages"] if isinstance(p, dict) and isinstance(p.get("calibration"), dict)]
    calibrees = {p for p in pages_cal if isinstance(p, int)}
    mesures = [m for m in e["mesures"] if isinstance(m, dict)]
    return {
        "lignes": len(att),
        "comptes": {"calibrations": len(pages_cal), "groupes": len(e["groupes"]), "calques": len(e["calques"]),
                    "mesures": len(e["mesures"]),
                    "deductions": sum(1 for m in mesures if dict_ou_vide(m.get("metadata")).get("isDeduction") is True)},
        "controlees": sum(1 for m in mesures if m.get("page") in calibrees and m.get("type") in TYPES_CONNUS),
        "pages_max": max([p for p in pages_cal if isinstance(p, int)]
                         + [m.get("page") for m in mesures if isinstance(m.get("page"), int)] + [0]),
    }


def compter_valeurs(v):
    """Les valeurs JSON comme le serveur les compte : chaque chaîne (les clés comprises), nombre, objet, liste et
    littéral.
    """
    n, pile = 0, [v]
    while pile:
        x = pile.pop()
        n += 1
        if isinstance(x, dict):
            n += len(x)
            pile.extend(x.values())
        elif isinstance(x, list):
            pile.extend(x)
    return n


def verifier_bornes(e, signature, corps):
    """Les bornes connues du serveur, toutes à la fois : (erreurs, avertissements, la plus longue note)."""
    err, avert = [], []
    note_max = 0
    for c in e["calques"]:
        if not isinstance(c, dict):
            continue
        qui = f"calque « {c.get('nom') or c.get('cle')} »"
        n = c.get("notes")
        if isinstance(n, str):
            note_max = max(note_max, len(n))
            if len(n) > NOTES_CALQUE_MAX:
                err.append(f"{qui} : note de {len(n)} caractères, au-delà de {NOTES_CALQUE_MAX} (la borne d'EG : 422)")
        ci = c.get("composite_inputs")
        if ci is not None and len(json.dumps(ci)) > MAX_COMPOSITE_INPUTS:
            err.append(f"{qui} : composite_inputs de {len(json.dumps(ci))} octets, au-delà de {MAX_COMPOSITE_INPUTS} (422)")
        b = c.get("bom_var_target")
        if isinstance(b, str) and len(b) > MAX_BOM_VAR_TARGET:
            err.append(f"{qui} : bom_var_target de {len(b)} caractères, au-delà de {MAX_BOM_VAR_TARGET} (422)")
        if isinstance(c.get("nom"), str) and len(c["nom"]) > MAX_NOM:
            err.append(f"{qui} : un nom de plus de {MAX_NOM} caractères (422)")
    for g in e["groupes"]:
        if isinstance(g, dict) and isinstance(g.get("nom"), str) and len(g["nom"]) > MAX_NOM:
            err.append(f"groupe « {g.get('cle')} » : un nom de plus de {MAX_NOM} caractères (422)")
    for m in e["mesures"]:
        if not isinstance(m, dict):
            continue
        qui = f"mesure « {m.get('cle')} »"
        md = m.get("metadata")
        if isinstance(md, dict):
            md = dict(md)
            if md.get("parentMeasurementId") is not None:
                md["parentMeasurementId"] = "2147483647"  # le numéro du parent, au plus long
            md["passerelle"] = {"signature": signature, "cle": str(m.get("cle"))}
            t = len(json.dumps(md))
            if t > MAX_METADATA:
                err.append(f"{qui} : metadata de {t} octets avec sa marque, au-delà de {MAX_METADATA} (422)")
        if isinstance(m.get("label"), str) and len(m["label"]) > MAX_NOM:
            err.append(f"{qui} : une étiquette de plus de {MAX_NOM} caractères (422)")
        if isinstance(m.get("type"), str) and len(m["type"]) > MAX_TYPE:
            err.append(f"{qui} : un type de plus de {MAX_TYPE} caractères (422)")
    nv = compter_valeurs(e)
    if nv > MAX_VALEURS_JSON:
        err.append(f"l'échange compte {nv} valeurs JSON, au-delà de {MAX_VALEURS_JSON} (413)")
    if len(corps) > MAX_CORPS:
        avert.append(f"l'échange fait {len(corps) / 1048576:.1f} Mo : la porte du Métré en prend {MAX_CORPS // 1048576} "
                     "par défaut (un réglage du serveur), un 413 est probable")
    return err, avert, note_max, nv


# ---------- Les rapports : hors de OneDrive et de « Dossier Clients »

def _sous(p, base):
    try:
        return os.path.commonpath([os.path.normcase(p), os.path.normcase(os.path.abspath(base))]) \
            == os.path.normcase(os.path.abspath(base))
    except ValueError:  # deux lecteurs
        return False


def lecteur_du_partage():
    """La lettre du lecteur facultatif qui mène au dossier partagé (« lecteur_partage » au profil de l'entreprise), en
    majuscule, ou « » : sans profil lisible, aucune (les autres gardes restent)."""
    try:
        if SCRIPTS_ADJOINTE not in sys.path:
            sys.path.insert(0, SCRIPTS_ADJOINTE)
        import entreprise  # noqa: E402 (le profil seulement : aucun jeton)
        v = str(entreprise.profil().get("lecteur_partage") or "")
    except Exception:
        return ""
    v = v.strip().rstrip(":\\/").upper()
    return v if len(v) == 1 and "A" <= v <= "Z" else ""


def raison_onedrive(chemin):
    """Pourquoi ce dossier est refusé (OneDrive, le dossier partagé ou son lecteur, « Dossier Clients »), ou None. Le
    chemin et sa cible réelle sont vus tous les deux : un lecteur court peut être un « subst » du dossier partagé.
    """
    a = os.path.abspath(chemin)
    vus = [a]
    try:
        vus.append(os.path.realpath(a))
    except (OSError, ValueError):
        pass
    lecteur = lecteur_du_partage()
    # Le dossier partagé, que OneDrive synchronise quel que soit son nom ; sauf s'il porte lui-même RACINE_METRES (une
    # trousse posée hors du partage), où cette garde refuserait tout.
    partage = PARTAGE if PARTAGE and not _sous(os.path.abspath(RACINE_METRES), PARTAGE) else None
    for p in vus:
        if lecteur and os.path.splitdrive(p)[0].upper() == lecteur + ":":
            return f"sur {lecteur}:, le lecteur du dossier partagé, qui est dans OneDrive"
        if partage and _sous(p, partage):
            return "dans le dossier partagé, qui est dans OneDrive"
        morceaux = [x.lower() for x in re.split(r"[\\/]+", p) if x]
        if any(x.startswith("onedrive") for x in morceaux):
            return "dans OneDrive"
        if "dossier clients" in morceaux:
            return "sous « Dossier Clients »"
        for var in ("OneDrive", "OneDriveCommercial", "OneDriveConsumer"):
            base = os.environ.get(var)
            if base and _sous(p, base):
                return f"dans OneDrive ({var})"
    return None


def dossier_par_defaut(echange):
    """C:\\Dev\\Metres\\<NNN>\\import\\ quand l'échange est sous C:\\Dev\\Metres\\<NNN>\\, comme les rapports d'avant."""
    p = os.path.normcase(os.path.realpath(os.path.abspath(echange)))
    racine = os.path.normcase(os.path.realpath(os.path.abspath(RACINE_METRES)))
    if not _sous(p, racine):
        return None
    reste = os.path.relpath(p, racine).split(os.sep)
    if len(reste) < 2:  # l'échange directement dans la racine : pas de dossier de travail
        return None
    vrai = os.path.realpath(os.path.abspath(RACINE_METRES))
    nom = next((x for x in os.listdir(vrai) if os.path.normcase(x) == reste[0]), reste[0]) if os.path.isdir(vrai) else reste[0]
    return os.path.join(vrai, nom, "import")


class Rapports:
    """Les rapports JSON d'un envoi : un fichier par étape, horodaté, jamais écrasé ; le contexte de l'envoi (les
    entrées, la certitude) en tête de chacun.
    """

    def __init__(self, dossier, contexte):
        self.dossier, self.contexte, self.ecrits = dossier, contexte, []

    def ecrire(self, nom, contenu):
        try:
            os.makedirs(self.dossier, exist_ok=True)
            horo = datetime.datetime.now().strftime("%Y-%m-%d_%Hh%M")
            chemin = os.path.join(self.dossier, f"{nom}_{horo}.json")
            n = 2
            while os.path.exists(chemin):
                chemin = os.path.join(self.dossier, f"{nom}_{horo}_{n}.json")
                n += 1
            tout = dict(self.contexte, etape=nom, le=datetime.datetime.now().astimezone().isoformat(timespec="seconds"))
            tout.update(contenu)
            with open(chemin, "x", encoding="utf-8") as f:
                json.dump(tout, f, ensure_ascii=False, indent=1)
        except OSError as x:
            raise Panne(f"le rapport « {nom} » ne s'écrit pas dans {self.dossier} : {x}")
        self.ecrits.append(chemin)
        return chemin


# ---------- Les corrections faites dans la page (la logique de corrections_eg.py, et ce qu'elle ne voyait pas)

def dict_de(v):
    """metadata_json, qu'il vienne en objet ou en texte JSON (corrections_eg.py)."""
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
    """Les points, en couples (x, y) : [[x, y], …] ou [{x, y}, …], ou leur texte JSON (corrections_eg.py)."""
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
    if isinstance(v, bool):
        return None
    try:
        x = float(v)
    except (TypeError, ValueError):
        return None
    return x if math.isfinite(x) else None


def memes_nombres(a, b, rel=1e-9):
    a, b = nombre(a), nombre(b)
    if a is None or b is None:
        return a is None and b is None
    return abs(a - b) <= rel * max(1.0, abs(a), abs(b))


def echelle(md):
    """L'échelle des points d'une mesure : pdf_base_scale (la page) ou pdfBaseScale (l'échange) (corrections_eg.py)."""
    for cle in ("pdf_base_scale", "pdfBaseScale"):
        x = nombre(md.get(cle)) if isinstance(md, dict) else None
        if x and x > 0:
            return x
    return None


def md_valeur(md, cle):
    """Une clé des métadonnées sous ses deux formes, la snake_case d'abord, comme le moteur du serveur."""
    if not isinstance(md, dict):
        return None
    snake = {"isDeduction": "is_deduction", "parentMeasurementId": "parent_measurement_id",
             "slopeFactor": "slope_factor"}.get(cle) or re.sub(r"[A-Z]", lambda x: "_" + x.group(0).lower(), cle)
    return md[snake] if snake in md else md.get(cle)


def pente(md):
    """slopeFactor, 1 s'il manque ou ne se lit pas, comme le moteur."""
    x = nombre(md_valeur(md, "slopeFactor"))
    return 1.0 if x is None else x


def marque(m):
    p = dict_de(m.get("metadata_json")).get("passerelle")
    return p if isinstance(p, dict) else {}


def couleur6(v):
    """« #RRGGBB » en minuscules, la transparence d'un « #RRGGBBAA » retirée (comme l'import) ; None sinon."""
    if isinstance(v, str) and len(v) in (7, 9) and v.startswith("#") and all(c in "0123456789abcdefABCDEF" for c in v[1:]):
        return v[:7].lower()
    return None


def produit_de(v):
    """(nom, catégorie) d'un {nom, categorie} de l'échange, ou None (la clé d'un produit, pour l'import)."""
    if not isinstance(v, dict) or not v.get("nom"):
        return None
    return (v.get("nom"), v.get("categorie") or "")


def produit_du_serveur(pid, produits):
    if pid is None:
        return None
    return produits.get(pid) or ("(introuvable au catalogue)", f"nº {pid}")


def numero(v):
    """Un numéro de mesure, qu'il vienne en nombre ou en texte (le parent d'une déduction est un texte)."""
    try:
        x = float(str(v).strip())
    except (TypeError, ValueError):
        return None
    return int(x) if math.isfinite(x) and x == int(x) else None


def comparer_document(e, etat, produits, e_nouveau=None):
    """L'échange importé contre le document aujourd'hui. C'est le rapport de corrections_eg.py, et en plus : le produit,
    la quantité, la déduction, son parent et la pente de chaque mesure ; les calques, les groupes et les calibrations ;
    les mesures touchées sans écart visible ; et, avec le nouvel échange (`e_nouveau`, le remplacement), les ajoutées
    que la nouvelle version reproduit (les « reproduites »).
    """
    signature = signature_de(e)
    src = dict_ou_vide(e.get("source"))
    dec = src.get("decimales_points")
    tol = 0.5 * 10 ** -dec if isinstance(dec, int) and not isinstance(dec, bool) and 0 <= dec <= 8 else 1e-3
    calques_e = {c.get("cle"): c.get("nom") for c in e.get("calques") or [] if isinstance(c, dict)}
    mesures_e = {m.get("cle"): m for m in e.get("mesures") or [] if isinstance(m, dict) and m.get("cle")}
    nom_calque = {c.get("id"): c.get("name") for c in etat["calques"]}

    # L'appariement : la marque d'abord (metadata.passerelle = {signature, cle}).
    marques = Counter()
    apparies, ajoutees = {}, []
    for ms in etat["mesures"]:
        p = marque(ms)
        if p.get("cle"):
            marques[p.get("signature")] += 1
        if p.get("signature") == signature and p.get("cle") in mesures_e and p.get("cle") not in apparies:
            apparies[p["cle"]] = ms
        else:
            ajoutees.append(ms)
    # Une mesure qui a perdu sa marque : rapprochée de celle de l'échange restée sans pareille, par la page, le type,
    # l'étiquette et le calque (corrections_eg.py).
    cle_du = lambda me: (me.get("page"), me.get("type"), me.get("label"), calques_e.get(me.get("calque_cle"), me.get("calque_cle")))
    cle_ds = lambda ms: (ms.get("page_number"), ms.get("type"), ms.get("label"), nom_calque.get(ms.get("layer_id"), ms.get("layer_id")))
    orphelines = {k: me for k, me in mesures_e.items() if k not in apparies}
    sans_marque, restent = [], []
    for ms in ajoutees:
        pareilles = [k for k, me in orphelines.items() if cle_du(me) == cle_ds(ms)]
        if len(pareilles) != 1:
            restent.append(ms)
            continue
        sans_marque.append((pareilles[0], orphelines.pop(pareilles[0]), ms))
    cle_de_id = {ms.get("id"): k for k, ms in apparies.items()}
    cle_de_id.update({ms.get("id"): k for k, _me, ms in sans_marque})

    # Les « reproduites » (des points ajoutés dans la page, que la nouvelle version reproduit) : une mesure ajoutée dans
    # la page, sans la marque, qui a dans le NOUVEL échange une seule jumelle — le même calque, la même étiquette, le
    # même type, la même page et les mêmes points (à la tolérance de memes_points, après la mise à l'échelle de la page)
    # —, une jumelle qu'aucune autre ajoutée ni aucune mesure de l'import d'avant restée dans la page ne reproduit déjà.
    # Le remplacement la retire, puis la nouvelle version la recrée au même endroit : --forcer la prend, sur décision
    # d'équipe, jamais de lui-même. Sans le nouvel échange (la relecture après l'import), aucune.
    reproduites = []
    if e_nouveau is not None and restent:
        calques_n = {c.get("cle"): c.get("nom") for c in e_nouveau.get("calques") or [] if isinstance(c, dict)}
        dec_n = dict_ou_vide(e_nouveau.get("source")).get("decimales_points")
        tol_n = (0.5 * 10 ** -dec_n if isinstance(dec_n, int) and not isinstance(dec_n, bool) and 0 <= dec_n <= 8
                 else 1e-3)
        mesures_n = [m for m in e_nouveau.get("mesures") or [] if isinstance(m, dict) and m.get("cle")]
        cle_dn = lambda mn: (mn.get("page"), mn.get("type"), mn.get("label"),
                             calques_n.get(mn.get("calque_cle"), mn.get("calque_cle")))

        def ecart_jumelle(mn, ms):
            """L'écart le plus grand entre une mesure du nouvel échange et une de la page, en points PDF ; None : pas
            jumelles (une autre clé, un autre nombre de points, ou des points plus loin que la tolérance).
            """
            if cle_dn(mn) != cle_ds(ms):
                return None
            pn, ps = points(mn.get("points")), points(ms.get("points"))
            en, es = echelle(mn.get("metadata") or {}), echelle(dict_de(ms.get("metadata_json")))
            k = es / en if en and es else 1.0
            pn = [(x * k, y * k) for x, y in pn]
            if not pn or not memes_points(pn, ps, max(tol, tol_n) * max(1.0, k)):
                return None
            return max(max(abs(p[0] - q[0]), abs(p[1] - q[1])) for p, q in zip(pn, ps)) / (es or 1.0)

        restees = list(apparies.values()) + [ms for _k, _me, ms in sans_marque]
        deja = {mn.get("cle") for mn in mesures_n if any(ecart_jumelle(mn, ms) is not None for ms in restees)}
        jumelles = {}
        for ms in restent:
            jumelles[id(ms)] = [(mn.get("cle"), ec) for mn in mesures_n if mn.get("cle") not in deja
                                for ec in [ecart_jumelle(mn, ms)] if ec is not None]
        prises = Counter(j[0][0] for j in jumelles.values() if len(j) == 1)
        gardees = []
        for ms in restent:
            j = jumelles[id(ms)]
            if len(j) == 1 and prises[j[0][0]] == 1:
                reproduites.append({"id": ms.get("id"), "jumelle": j[0][0], "ecart_pt": round(j[0][1], 4),
                                    "calque": nom_calque.get(ms.get("layer_id"), ms.get("layer_id")),
                                    "page": ms.get("page_number"), "label": ms.get("label")})
            else:
                gardees.append(ms)
        restent = gardees

    def comparer(me, ms):
        """(les champs changés, la valeur changée ?, rééchelonnée ?) : corrections_eg.py, puis les ajouts."""
        champs = []
        if calques_e.get(me.get("calque_cle"), me.get("calque_cle")) != nom_calque.get(ms.get("layer_id"), ms.get("layer_id")):
            champs.append("calque")
        for ce, cs, defaut in (("page", "page_number", None), ("type", "type", None), ("label", "label", None),
                               ("unit", "unit", "m")):
            if (me.get(ce) or defaut) != (ms.get(cs) or None):  # l'unité absente de l'échange : « m », comme l'import
                champs.append(ce)
        pe, ps = points(me.get("points")), points(ms.get("points"))
        reech = False
        ee, es = echelle(me.get("metadata") or {}), echelle(dict_de(ms.get("metadata_json")))
        if not memes_points(pe, ps, tol):
            k = es / ee if ee and es else None
            if k and abs(k - 1) > 1e-9 and memes_points([(x * k, y * k) for x, y in pe], ps, tol * max(1.0, k)):
                reech = True
            else:
                champs.append("points")
        elif ee and es and abs(es - ee) > 1e-9 * max(ee, es):
            champs.append("echelle")  # les mêmes points, mais à une autre échelle : une autre géométrie (un ajout)
        ve, vs = nombre(me.get("value")), nombre(ms.get("value"))
        ecart_valeur = ve is not None and vs is not None and abs(vs - ve) > TOLERANCE_VALEUR * max(abs(ve), 1e-9)
        # Les ajouts : ce qui change les quantités et que corrections_eg.py ne lisait pas.
        mde, mds = dict_ou_vide(me.get("metadata")), dict_de(ms.get("metadata_json"))
        if produit_de(me.get("produit")) != produit_du_serveur(ms.get("product_id"), produits):
            champs.append("produit")
        if not memes_nombres(me.get("quantity"), ms.get("quantity")):
            champs.append("quantite")
        if bool(md_valeur(mde, "isDeduction")) != bool(md_valeur(mds, "isDeduction")):
            champs.append("deduction")
        pe_ = md_valeur(mde, "parentMeasurementId")
        ps_ = md_valeur(mds, "parentMeasurementId")
        if (None if pe_ is None else str(pe_)) != (None if ps_ is None else cle_de_id.get(numero(ps_), f"nº {ps_}")):
            champs.append("parent")
        if not memes_nombres(pente(mde), pente(mds)):
            champs.append("pente")
        return champs, ecart_valeur, reech

    def resume_s(ms):
        return {"id": ms.get("id"), "calque": nom_calque.get(ms.get("layer_id"), ms.get("layer_id")),
                "page": ms.get("page_number"), "type": ms.get("type"), "label": ms.get("label"),
                "valeur": ms.get("value"), "unite": ms.get("unit"), "points": len(points(ms.get("points"))),
                "maj": ms.get("updated_at")}

    def resume_e(me):
        return {"cle": me.get("cle"), "calque": calques_e.get(me.get("calque_cle"), me.get("calque_cle")),
                "page": me.get("page"), "type": me.get("type"), "label": me.get("label"), "valeur": me.get("value"),
                "unite": me.get("unit"), "points": len(points(me.get("points")))}

    # La couleur qu'avait chaque mesure à l'import (comme l'import la pose) : la sienne, sinon celle de son calque
    # (« #0000FF » sans couleur), sinon « #FF0000 » ; la transparence retirée.
    couleur_calque = {c.get("cle"): couleur6(c.get("couleur")) or "#0000ff"
                      for c in e.get("calques") or [] if isinstance(c, dict)}

    def couleur_import(me):
        c = couleur6(me.get("couleur"))
        if c:
            return c
        return couleur_calque.get(me.get("calque_cle"), "#0000ff") if me.get("calque_cle") is not None else "#ff0000"

    def couleur_changee(me, ms):
        return (str(ms.get("color") or "").lower() or None) != couleur_import(me)

    # La couleur ne change aucune quantité, mais c'est le geste d'une personne (le Dirigeant peut s'en servir pour
    # marquer ce qu'il a vérifié), et le remplacement la remettrait à celle de l'échange : seule, c'est une classe à
    # part, « couleur seule » ; avec un autre changement, c'est une correction.
    corrigees, valeurs, reechelonnees, touchees, couleur_seule, inchangees = [], [], [], [], [], 0
    for k, me in mesures_e.items():
        ms = apparies.get(k)
        if ms is None:
            continue
        champs, ecart_valeur, reech = comparer(me, ms)
        coul = couleur_changee(me, ms)
        if champs:
            corrigees.append({"cle": k, "champs": champs + (["valeur"] if ecart_valeur else []) + (["couleur"] if coul else []),
                              "avant": resume_e(me), "apres": resume_s(ms)})
        elif ecart_valeur:
            valeurs.append({"cle": k, "id": ms.get("id"), "avant": me.get("value"), "apres": ms.get("value"),
                            "unite": ms.get("unit"), "couleur_changee": coul})
        elif reech:
            reechelonnees.append({"cle": k, "id": ms.get("id"), "marque": True, "couleur_changee": coul})
        elif ms.get("updated_at") is not None and ms.get("updated_at") != ms.get("created_at"):
            # Touchée dans la page : updated_at a bougé. La metadata compte par ce qui change une quantité (la déduction,
            # le parent, la pente, l'échelle), puisque la page la réécrit à sa façon à chaque geste.
            (couleur_seule if coul else touchees).append({"cle": k, "id": ms.get("id")})
        else:
            inchangees += 1
    for k, me, ms in sans_marque:
        champs, ecart_valeur, reech = comparer(me, ms)
        coul = couleur_changee(me, ms)
        if champs or ecart_valeur:
            corrigees.append({"cle": k, "champs": champs + (["valeur"] if ecart_valeur else []) + (["couleur"] if coul else []),
                              "avant": resume_e(me), "apres": resume_s(ms), "marque_perdue": True})
        else:
            reechelonnees.append({"cle": k, "id": ms.get("id"), "marque": False, "meme_geometrie": True,
                                  "reechelonnee": reech, "couleur_changee": coul})
    retirees = [resume_e(me) for me in orphelines.values()]

    # Les calques, par leur nom : ce que la garde du serveur ne voit pas (un calque n'a pas de date de modification).
    groupes_e = {g.get("cle"): g.get("nom") for g in e.get("groupes") or [] if isinstance(g, dict)}
    groupes_s = {g.get("id"): g.get("name") for g in etat["groupes"]}
    cal_e = {c.get("nom"): c for c in e.get("calques") or [] if isinstance(c, dict)}
    cal_s, calques_ajoutes = {}, []
    for c in etat["calques"]:
        if c.get("name") in cal_s:
            calques_ajoutes.append(c.get("name"))
        else:
            cal_s[c.get("name")] = c
    calques_retires = [n for n in cal_e if n not in cal_s]
    calques_ajoutes += [n for n in cal_s if n not in cal_e]
    note = lambda v: v if isinstance(v, str) and v.strip() else None  # une note vide vaut « aucune », comme au serveur
    cible = lambda v: v if v not in ("", None) else None
    calques_changes = []
    for n, ce in cal_e.items():
        cs = cal_s.get(n)
        if cs is None:
            continue
        champs = []
        if produit_de(ce.get("composite")) != produit_du_serveur(cs.get("composite_id"), produits):
            champs.append("recette")
        si, ss = dict_ou_vide(ce.get("composite_inputs")), dict_ou_vide(cs.get("composite_inputs"))
        if set(si) != set(ss) or any(not (memes_nombres(si[x], ss[x]) if nombre(si[x]) is not None else si[x] == ss[x])
                                     for x in si):
            champs.append("saisies")
        if cible(ce.get("bom_var_target")) != cible(cs.get("bom_var_target")):
            champs.append("variable_cible")
        if note(ce.get("notes")) != note(cs.get("notes")):
            champs.append("note")
        if groupes_e.get(ce.get("groupe_cle")) != groupes_s.get(cs.get("group_id")):
            champs.append("groupe")
        if champs:
            calques_changes.append({"nom": n, "id": cs.get("id"), "champs": champs})
    # Les calques « reproduits » (des saisies vidées dans la page, que la nouvelle version reprend telles quelles) : un
    # calque changé dans la page dont les SEULS champs changés sont des saisies, la note ou la variable cible, et qui
    # valent exactement ceux du calque du même nom dans le NOUVEL échange. Le remplacement le recrée tel qu'il est
    # maintenant : rien ne se perd. Montré à part ; il ne bloque pas. Tout autre changement de calque (la recette, le
    # groupe, un renommage) bloque comme avant ; sans le nouvel échange, aucun.
    calques_reproduits = []
    if e_nouveau is not None and calques_changes:
        cal_n = {c.get("nom"): c for c in e_nouveau.get("calques") or [] if isinstance(c, dict)}
        gardes = []
        for x in calques_changes:
            cn, cs = cal_n.get(x["nom"]), cal_s.get(x["nom"])
            ok = cn is not None and cs is not None and set(x["champs"]) <= {"saisies", "note", "variable_cible"}
            if ok and "saisies" in x["champs"]:
                sn, ss = dict_ou_vide(cn.get("composite_inputs")), dict_ou_vide(cs.get("composite_inputs"))
                ok = set(sn) == set(ss) and all(memes_nombres(sn[v], ss[v]) if nombre(sn[v]) is not None
                                                else sn[v] == ss[v] for v in sn)
            if ok and "note" in x["champs"]:
                ok = note(cn.get("notes")) == note(cs.get("notes"))
            if ok and "variable_cible" in x["champs"]:
                ok = cible(cn.get("bom_var_target")) == cible(cs.get("bom_var_target"))
            (calques_reproduits if ok else gardes).append(x)
        calques_changes = gardes
    noms_ge, noms_gs = Counter(groupes_e.values()), Counter(groupes_s.values())
    groupes_retires = sorted((noms_ge - noms_gs).elements(), key=str)
    groupes_ajoutes = sorted((noms_gs - noms_ge).elements(), key=str)

    # Les calibrations : l'import les remplace page par page ; une calibration refaite dans la page se perdrait.
    pages_e = {p.get("page"): p.get("calibration") for p in e.get("pages") or []
               if isinstance(p, dict) and isinstance(p.get("calibration"), dict)}
    pages_s = {c.get("page_number"): c for c in etat["calibrations"]}
    cal_changees = []
    for page, ce in pages_e.items():
        cs = pages_s.get(page)
        if cs is None:
            continue
        diff = [k for k in ("scale_factor", "reference_length", "pixel_length") if not memes_nombres(ce.get(k), cs.get(k))]
        if not memes_nombres(ce.get("pdf_base_scale") or 1.0, cs.get("pdf_base_scale") or 1.0):
            diff.append("pdf_base_scale")
        if (ce.get("unit") or "m") != (cs.get("unit") or "m"):
            diff.append("unit")
        if diff:
            cal_changees.append({"page": page, "champs": diff})
    cal_retirees = sorted(p for p in pages_e if p not in pages_s)
    cal_ajoutees = sorted(p for p in pages_s if p not in pages_e)

    # Les classes des mesures de l'échange se partagent : inchangées (jamais touchées), rééchelonnées, touchées sans
    # écart, couleur seule, corrigées, valeur seule, retirées.
    return {
        "signature": signature, "signatures_vues": dict(marques),
        "compte": {"echange": len(mesures_e), "serveur": len(etat["mesures"]), "inchangees": inchangees,
                   "reechelonnees": len(reechelonnees), "touchees_sans_ecart": len(touchees),
                   "couleur_seule": len(couleur_seule), "corrigees": len(corrigees), "valeur_seule": len(valeurs),
                   "ajoutees": len(restent), "reproduites": len(reproduites), "retirees": len(retirees)},
        "marquees": len(apparies),
        "reechelonnees": reechelonnees, "touchees_sans_ecart": touchees, "couleur_seule": couleur_seule,
        "reproduites": reproduites,
        "corrigees": corrigees, "valeur_seule": valeurs, "ajoutees": [resume_s(ms) for ms in restent],
        "retirees": retirees,
        "calques": {"retires_ou_renommes": calques_retires, "ajoutes_ou_renommes": calques_ajoutes,
                    "changes": calques_changes, "reproduits": calques_reproduits},
        "groupes": {"retires_ou_renommes": groupes_retires, "ajoutes_ou_renommes": groupes_ajoutes},
        "calibrations": {"changees": cal_changees, "retirees": cal_retirees, "ajoutees": cal_ajoutees},
    }


def bloquants(cmp, corrigees_decidees=False):
    """Ce qui empêche un remplacement : une correction, un ajout ou un retrait, en phrases. corrigees_decidees : les mesures
    corrigées sont remplacées sur une décision écrite (--corrigees), déjà comparées une à une ; tout le reste bloque."""
    c, out = dict(cmp["compte"]), []
    if corrigees_decidees:
        c["corrigees"] = 0
    for k, quoi in (("corrigees", "mesure(s) corrigée(s) dans la page"),
                    ("valeur_seule", "mesure(s) dont la valeur seule a changé de plus de 0,5 % (une calibration refaite ?)"),
                    ("ajoutees", "mesure(s) ajoutée(s) dans la page"),
                    ("retirees", "mesure(s) retirée(s) dans la page")):
        if c[k]:
            out.append(f"{c[k]} {quoi}")
    noms = lambda l: ", ".join(f"« {n} »" for n in l[:3]) + (f" et {len(l) - 3} autre(s)" if len(l) > 3 else "")
    k = cmp["calques"]
    if k["retires_ou_renommes"]:
        out.append(f"{len(k['retires_ou_renommes'])} calque(s) de l'import retiré(s) ou renommé(s) : "
                   + noms(k["retires_ou_renommes"]))
    if k["ajoutes_ou_renommes"]:
        out.append(f"{len(k['ajoutes_ou_renommes'])} calque(s) ajouté(s) ou renommé(s) dans la page : "
                   + noms(k["ajoutes_ou_renommes"]))
    for x in k["changes"][:5]:
        out.append(f"calque « {x['nom']} » changé dans la page : {', '.join(x['champs'])}")
    if len(k["changes"]) > 5:
        out.append(f"… et {len(k['changes']) - 5} autre(s) calque(s) changé(s), au rapport")
    g = cmp["groupes"]
    if g["retires_ou_renommes"] or g["ajoutes_ou_renommes"]:
        out.append(f"groupes : {len(g['retires_ou_renommes'])} retiré(s) ou renommé(s), "
                   f"{len(g['ajoutes_ou_renommes'])} ajouté(s) ou renommé(s)")
    b = cmp["calibrations"]
    if b["changees"]:
        out.append("calibration(s) refaite(s) dans la page : page(s) " + ", ".join(str(x["page"]) for x in b["changees"]))
    if b["retirees"]:
        out.append("calibration(s) retirée(s) dans la page : page(s) " + ", ".join(str(p) for p in b["retirees"]))
    return out


def forcables(cmp):
    """Les mesures que --forcer peut nommer, sur décision d'équipe : les rééchelonnées, les touchées sans écart, les
    couleur seule, et les reproduites (des ajoutées que la nouvelle version recrée aux mêmes endroits). Ce sont aussi
    celles que la garde du serveur refusera sans --forcer. L'outil ne les ajoute jamais de lui-même.
    """
    return {x["id"] for k in ("reechelonnees", "touchees_sans_ecart", "couleur_seule", "reproduites")
            for x in cmp.get(k, [])}


def corrigees_de_la_page(cmp):
    """{id: la correction} : les mesures corrigées dans la page, avec leur avant et leur après."""
    return {x["apres"].get("id"): x for x in cmp["corrigees"]}


def ecart_des_corrigees(cmp, corrigees):
    """Ce qui sépare les mesures nommées par --corrigees de celles que la page porte corrigées, en phrases ; vide : les mêmes."""
    page, out = set(corrigees_de_la_page(cmp)), []
    trop, manque = sorted(set(corrigees) - page), sorted(page - set(corrigees), key=str)
    if trop:
        out.append(f"nommée(s) par --corrigees, mais pas corrigée(s) dans la page : {', '.join(str(i) for i in trop)}")
    if manque:
        out.append(f"corrigée(s) dans la page, mais pas nommée(s) par --corrigees : {', '.join(str(i) for i in manque)}")
    return out


def copier_le_document(rapports, etat):
    """Le document tel qu'il est en ligne, gardé dans un rapport, puis relu du disque et comparé ; (le chemin, le sha256)."""
    quatre = {k: etat[k] for k in ("mesures", "calques", "groupes", "calibrations")}
    chemin = rapports.ecrire("copie_document", {"pourquoi": "des corrections faites dans la page vont être remplacées, sur "
                                                "décision : elles se gardent ici", "etat": quatre})
    octets = lire_octets(chemin, "la copie du document")
    relu = lire_json(octets, "la copie du document")
    if not isinstance(relu, dict) or relu.get("etat") != quatre:
        raise Panne("la copie du document ne se relit pas comme le document : rien n'est envoyé.", [chemin])
    return chemin, sha256_de(octets)


def couleurs_a_perdre(cmp, forcer):
    """Les mesures forcées dont la couleur a été posée dans la page : le remplacement la remet à celle de l'échange."""
    a_couleur = {x["id"] for x in cmp["couleur_seule"]} | {x["id"] for x in cmp["reechelonnees"] if x.get("couleur_changee")}
    return sorted(i for i in forcer if i in a_couleur)


def afficher_corrections(cmp, titre):
    c = cmp["compte"]
    dire(titre)
    dire(f"  mesures : {c['echange']} dans l'échange, {c['serveur']} au serveur ; inchangées {c['inchangees']} · "
         f"rééchelonnées {c['reechelonnees']} · touchées sans écart {c['touchees_sans_ecart']} · couleur seule "
         f"{c['couleur_seule']} · corrigées {c['corrigees']} · valeur seule {c['valeur_seule']} · ajoutées {c['ajoutees']} · "
         f"reproduites {c.get('reproduites', 0)} · retirées {c['retirees']}")
    if cmp.get("reproduites"):
        dire(f"  · {len(cmp['reproduites'])} reproduite(s) par le nouvel échange (ajoutées dans la page, sans la marque ; "
             "la nouvelle version les recrée aux mêmes endroits) : "
             + ", ".join(f"id {x['id']} → {x['jumelle']} (écart {x['ecart_pt']:g} pt)" for x in cmp["reproduites"][:10])
             + (" …" if len(cmp["reproduites"]) > 10 else ""))
    for x in cmp["reechelonnees"][:10]:
        dire(f"  · rééchelonnée (même géométrie) : {x['cle']} (id {x['id']}){'' if x.get('marque') else ', marque perdue'}"
             + (", et sa couleur a changé" if x.get("couleur_changee") else ""))
    for k, quoi in (("touchees_sans_ecart", "touchée(s) sans écart (seul updated_at a bougé)"),
                    ("couleur_seule", "couleur seule (seule la couleur a changé, et updated_at : le geste d'une personne)")):
        if cmp[k]:
            dire(f"  · {len(cmp[k])} {quoi} : " + ", ".join(f"{x['cle']} (id {x['id']})" for x in cmp[k][:10])
                 + (" …" if len(cmp[k]) > 10 else ""))
    for x in cmp["corrigees"][:5]:
        dire(f"  ✗ corrigée : {x['cle']} (id {x['apres'].get('id')}) : {', '.join(x['champs'])}")
    k, g, b = cmp["calques"], cmp["groupes"], cmp["calibrations"]
    for x in k.get("reproduits", [])[:10]:
        dire(f"  · calque reproduit par le nouvel échange (changé dans la page, et la nouvelle version a les mêmes "
             f"valeurs) : « {x['nom']} » ({', '.join(x['champs'])})")
    dire(f"  calques : {len(k['retires_ou_renommes'])} retiré ou renommé · {len(k['ajoutes_ou_renommes'])} ajouté · "
         f"{len(k['changes'])} changé · {len(k.get('reproduits', []))} reproduit ; groupes : "
         f"{len(g['retires_ou_renommes'])} retiré · "
         f"{len(g['ajoutes_ou_renommes'])} ajouté ; calibrations : {len(b['changees'])} refaite · "
         f"{len(b['retirees'])} retirée · {len(b['ajoutees'])} ajoutée")
    if b["ajoutees"]:
        dire("  · calibration(s) posée(s) dans la page sur une page que l'échange ne calibre pas (gardée(s) par l'import) : "
             "page(s) " + ", ".join(str(p) for p in b["ajoutees"]))


# ---------- L'essai et l'import : la réponse, jugée

def juger(s, rep, local, ecrit, remplacer, forcer, avant):
    """(conforme, raisons) : « conforme » en clair (la garde 9), et les comptes qui doivent retomber sur l'échange."""
    attendu_code = 201 if ecrit else 200
    if s != attendu_code:
        return False, [f"réponse {s} (et non {attendu_code})"]
    if not isinstance(rep, dict):
        return False, ["la réponse n'est pas un objet JSON"]
    r = []
    if rep.get("essai") is not (not ecrit) or rep.get("ecrit") is not ecrit:
        r.append(f"essai = {rep.get('essai')!r}, ecrit = {rep.get('ecrit')!r} : ce n'est pas la réponse attendue")
    if rep.get("signature") != local["signature"]:
        r.append(f"la signature du serveur, {rep.get('signature')}, n'est pas celle de l'échange, {local['signature']}")
    c = dict_ou_vide(rep.get("comptes"))
    for k, v in local["comptes"].items():
        if c.get(k) != v:
            r.append(f"comptes.{k} : {c.get(k)} au serveur, {v} dans l'échange")
    b = dict_ou_vide(rep.get("bordereau"))
    if b.get("conforme") is not True:
        r.append("le bordereau n'est pas comparé (sans attendu)" if b.get("conforme") is None
                 else "le bordereau d'EG ne retombe pas sur l'attendu")
    for k, quoi in (("ecarts", "écarts"), ("manquantes", "lignes manquantes"), ("en_trop", "lignes en trop"),
                    ("erreurs_formule", "erreurs de formule")):
        n = len(b[k]) if isinstance(b.get(k), list) else None
        if n != 0:
            r.append(f"bordereau, {quoi} : {n if n is not None else '?'}")
    if b.get("attendues") != local["lignes"]:
        r.append(f"bordereau : {b.get('attendues')} ligne(s) attendue(s) au serveur, {local['lignes']} dans l'échange")
    if not (b.get("identiques") == b.get("attendues") == b.get("moteur")):
        r.append(f"bordereau : {b.get('identiques')} identique(s) pour {b.get('attendues')} attendue(s) et "
                 f"{b.get('moteur')} au moteur")
    g = dict_ou_vide(rep.get("geometrie"))
    n = len(g["ecarts"]) if isinstance(g.get("ecarts"), list) else None
    if n != 0:
        r.append(f"géométrie, écarts de plus de 0,5 % : {n if n is not None else '?'}")
    if g.get("controlees") != local["controlees"]:
        r.append(f"géométrie : {g.get('controlees')} mesure(s) contrôlée(s), {local['controlees']} attendue(s)")
    rem = rep.get("remplace")
    if remplacer:
        rem = dict_ou_vide(rem)
        if rem.get("signature") != remplacer:
            r.append(f"le serveur dit remplacer l'import {rem.get('signature')}, et non {remplacer}")
        for k, v in zip(("mesures", "calques", "groupes"), avant):
            if rem.get(k) != v:
                r.append(f"remplace.{k} : {rem.get(k)} au serveur, {v} au document avant l'essai")
        if sorted(rem.get("forcees") or []) != sorted(forcer):
            r.append(f"mesures forcées : {rem.get('forcees')} au serveur, {forcer} demandées")
    elif rem is not None:
        r.append("le serveur dit remplacer un import, sans --remplacer")
    if ecrit:
        ids = dict_ou_vide(rep.get("ids"))
        for k in ("groupes", "calques", "mesures"):
            if len(dict_ou_vide(ids.get(k))) != local["comptes"][k]:
                r.append(f"ids.{k} : {len(dict_ou_vide(ids.get(k)))} numéro(s) rendu(s), {local['comptes'][k]} attendu(s)")
    return not r, r


def afficher_reponse(s, rep):
    """Les comptes d'une réponse de l'import, ou son refus : jamais le moteur, qui porte les prix du catalogue."""
    if not isinstance(rep, dict):
        dire(f"  réponse {s} : {str(rep)[:200]}")
        return
    if "comptes" not in rep and isinstance(rep.get("rapport"), dict):
        dire(f"  réponse {s} : {rep.get('detail')}")
        rep = rep["rapport"]  # le 422 d'un import dont le bordereau ne retombe pas : son rapport
    elif "comptes" not in rep:
        dire(f"  réponse {s} : {rep.get('detail')}")
        for x in quelques(rep.get("erreurs") or [], 15):
            dire("   ✗", x)
        return
    n = lambda l: len(l) if isinstance(l, list) else "?"
    c, b, g = dict_ou_vide(rep.get("comptes")), dict_ou_vide(rep.get("bordereau")), dict_ou_vide(rep.get("geometrie"))
    dire(f"  réponse {s} : {rep.get('detail', '')}")
    dire(f"  comptes : {c.get('calibrations')} calibration(s), {c.get('groupes')} groupe(s), {c.get('calques')} calque(s), "
         f"{c.get('mesures')} mesure(s) dont {c.get('deductions')} déduction(s)")
    if b.get("conforme") is None:
        dire(f"  bordereau : non comparé ({b.get('note', 'sans attendu')})")
    else:
        dire(f"  bordereau ({b.get('forme')}) : {b.get('attendues')} ligne(s) attendue(s), {b.get('moteur')} au moteur d'EG, "
             f"{b.get('identiques')} identique(s), dont {n(b.get('arrondis'))} à l'arrondi du moteur (admis) ; "
             f"{n(b.get('ecarts'))} écart, {n(b.get('manquantes'))} manquante, {n(b.get('en_trop'))} en trop, "
             f"{n(b.get('erreurs_formule'))} erreur de formule")
        for k, quoi in (("ecarts", "écart"), ("manquantes", "manquante"), ("en_trop", "en trop"),
                        ("erreurs_formule", "erreur de formule")):
            for x in quelques(b.get(k) or []):
                dire(f"   ✗ {quoi} : {x}")
    dire(f"  géométrie : {g.get('controlees')} mesure(s) contrôlée(s), {n(g.get('ecarts'))} écart de plus de 0,5 %")
    for x in quelques(g.get("ecarts") or []):
        dire(f"   ✗ géométrie : {x.get('cle') if isinstance(x, dict) else x}")
    rem = rep.get("remplace")
    if isinstance(rem, dict):
        dire(f"  remplace l'import {rem.get('signature')} : {rem.get('groupes')} groupe(s), {rem.get('calques')} calque(s), "
             f"{rem.get('mesures')} mesure(s) ; forcées : {', '.join(str(x) for x in rem.get('forcees') or []) or 'aucune'}")
    av = [str(x) for x in rep.get("avertissements") or []]
    av += [f"(moteur d'EG) {x}" for x in dict_ou_vide(rep.get("moteur")).get("avertissements") or []]
    for x in quelques(av, 10):
        dire("  · avertissement :", x)


def essayer(eg, a, corps, remplacer, forcer):
    """L'essai (?essai=1), refait sur un 503 ou sans réponse : il n'écrit rien."""
    for i in range(len(ATTENTES_ESSAI) + 1):
        dernier = i == len(ATTENTES_ESSAI)
        try:
            route, s, rep = eg.post_import(a.document, corps, True, remplacer, forcer)
        except Injoignable as x:
            if dernier:
                raise Panne(f"{x} ; l'essai a été tenté {i + 1} fois. Rien n'est écrit.")
            dire(f"  {x} : l'essai se refait dans {ATTENTES_ESSAI[i]} s")
            time.sleep(ATTENTES_ESSAI[i])
            continue
        if s == 503 and not dernier:
            dire(f"  503 : {rep.get('detail') if isinstance(rep, dict) else 'le Métré est occupé'} "
                 f"L'essai se refait dans {ATTENTES_ESSAI[i]} s.")
            time.sleep(ATTENTES_ESSAI[i])
            continue
        return route, s, rep


def est_l_import(etat, e, signature):
    """Le document porte-t-il cet import, tout entier ? (toutes ses mesures, marquées de cette signature)"""
    cles = {m.get("cle") for m in e["mesures"] if isinstance(m, dict)}
    ms = etat["mesures"]
    return bool(ms) and len(ms) == len(e["mesures"]) and all(marque(m).get("signature") == signature for m in ms) \
        and {marque(m).get("cle") for m in ms} == cles


def relire_apres(eg, a, e, signature, rep, produits):
    """Après l'écriture : le document relu, puis la base des corrections (tout « inchangé ») ; (base, raisons)."""
    etat = lire_etat(eg, a.document)
    r = []
    ms = etat["mesures"]
    if len(ms) != len(e["mesures"]):
        r.append(f"{len(ms)} mesure(s) au document, {len(e['mesures'])} dans l'échange")
    sigs = Counter(marque(m).get("signature") for m in ms)
    if set(sigs) - {signature}:
        r.append(f"des mesures sans la signature {signature} : {dict(sigs)}")
    for k, quoi in (("calques", "calque(s)"), ("groupes", "groupe(s)")):
        if len(etat[k]) != len(e[k]):
            r.append(f"{len(etat[k])} {quoi} au document, {len(e[k])} dans l'échange")
    ids = dict_ou_vide(dict_ou_vide(rep).get("ids"))
    for k, quoi in (("mesures", "mesures"), ("calques", "calques"), ("groupes", "groupes")):
        if ids.get(k) is not None and set(dict_ou_vide(ids[k]).values()) != {x.get("id") for x in etat[k]}:
            r.append(f"les numéros des {quoi} relus ne sont pas ceux que l'import a rendus")
    base = comparer_document(e, etat, produits)
    c = base["compte"]
    if c["inchangees"] != len(e["mesures"]):
        r.append(f"la base des corrections : {c['inchangees']} mesure(s) inchangée(s) sur {len(e['mesures'])}")
    r += [f"la base des corrections : {x}" for x in bloquants(base)]
    if c["reechelonnees"] or c["touchees_sans_ecart"] or c["couleur_seule"]:
        r.append(f"la base des corrections : {c['reechelonnees']} rééchelonnée(s), {c['touchees_sans_ecart']} touchée(s) "
                 f"sans écart, {c['couleur_seule']} couleur seule")
    return base, r


def rapport_corrections(a, chemin_echange, cmp):
    """La forme de corrections_eg.py (document, echange, signature, compte…), et ce que cet outil y ajoute."""
    return dict({"document": a.document, "echange": os.path.abspath(chemin_echange)}, **cmp)


# ---------- Le déroulé

def lire_forcer(t):
    """--forcer : des numéros de 1 à 2 147 483 647, séparés par des virgules, 50 au plus, comme le serveur ; None sinon."""
    l = []
    for x in t.split(","):
        x = x.strip()
        if not x.isdigit() or not 1 <= int(x) <= 2_147_483_647:
            return None
        if int(x) not in l:
            l.append(int(x))
    return l if 0 < len(l) <= MAX_FORCER else None


def executer(a, ap):
    # 1. Les entrées.
    sha, pdf = (a.sha256 or "").strip().lower(), (a.pdf or "").strip().lower()
    if not est_hex(sha, 64):
        ap.error("--sha256 : 64 chiffres hexadécimaux, le sha256 de l'échange donné par le relais")
    if not est_hex(pdf, 64):
        ap.error("--pdf : 64 chiffres hexadécimaux, le sha256 du PDF du document en ligne")
    if a.document < 1:
        ap.error("--document : le numéro d'un document du Métré d'EG (1 ou plus)")
    remplacer = None
    if a.remplacer is not None:
        remplacer = a.remplacer.strip().lower()
        if not est_hex(remplacer, 16):
            ap.error("--remplacer : la signature de l'import d'avant, 16 chiffres hexadécimaux")
        if not a.avant:
            ap.error("--remplacer demande --avant <l'échange importé d'avant> : les corrections faites dans la page se "
                     "relisent d'office")
    elif a.avant:
        ap.error("--avant ne sert qu'avec --remplacer")
    forcer = []
    if a.forcer is not None:
        if remplacer is None:
            ap.error("--forcer ne sert qu'avec --remplacer")
        forcer = lire_forcer(a.forcer)
        if forcer is None:
            ap.error(f"--forcer : des numéros de mesures du serveur, séparés par des virgules ({MAX_FORCER} au plus)")
    corrigees, decision = [], None
    if a.corrigees is not None:
        if remplacer is None:
            ap.error("--corrigees ne sert qu'avec --remplacer")
        corrigees = lire_forcer(a.corrigees)
        if corrigees is None:
            ap.error(f"--corrigees : des numéros de mesures du serveur, séparés par des virgules ({MAX_FORCER} au plus)")
        if set(corrigees) & set(forcer):
            ap.error("une mesure est à --forcer ou à --corrigees, pas aux deux")
        if len(corrigees) + len(forcer) > MAX_FORCER:
            ap.error(f"--forcer et --corrigees ensemble : {MAX_FORCER} mesures au plus, comme le serveur")
        decision = " ".join((a.decision or "").split())
        if len(decision) < 20 or not re.search(r"\b[A-Z]{2}-?\d+|nº ?\d+", decision):
            ap.error("--corrigees exige --decision <texte> : la décision écrite du Répondant, mot pour mot, avec sa "
                     "référence (le numéro de son relais au fil, deux lettres et un nombre, ou « nº … »)")
    elif a.decision is not None:
        ap.error("--decision ne sert qu'avec --corrigees")
    passees = forcer + corrigees        # ce que la garde du serveur laisse passer (?forcer=) : les unes et les autres
    ecrire = bool(a.importer)
    if ecrire and a.certitude is None:
        ap.error("--importer exige --certitude N, le pourcentage de l'équipe (l'essai seul s'en passe : il n'écrit rien)")
    if a.certitude is not None and not (0 <= a.certitude <= 100):
        ap.error("--certitude : un pourcentage, de 0 à 100")
    mode = ("remplacement" if remplacer else "import") if ecrire else ("essai d'un remplacement" if remplacer else "essai")
    dire(f"Envoi au Métré d'EG : document nº {a.document}, {mode}"
         + (f", certitude {a.certitude:g} %" if a.certitude is not None else ""))

    # 2. Le 85 %, pour l'écriture seulement : l'essai n'écrit rien.
    if ecrire and a.certitude < SEUIL_CERTITUDE:
        raise Refus(f"certitude {a.certitude:g} % : sous {SEUIL_CERTITUDE} %, la décision n'est pas à l'équipe ; elle va "
                    "au Répondant par Eve (fil.py passer --a repondant), avec le pourcentage. Rien n'est envoyé.")
    if a.certitude is not None and a.certitude < SEUIL_CERTITUDE:
        dire(f"  · certitude {a.certitude:g} % : l'essai se fait (il n'écrit rien), mais l'écriture irait au Répondant "
             "par Eve")

    # 3. Les rapports : vérifiés avant d'écrire quoi que ce soit.
    dossier = a.rapport or dossier_par_defaut(a.echange)
    if not dossier:
        raise Refus(f"l'échange n'est pas sous {RACINE_METRES}\\<NNN>\\ : --rapport <dossier> dit où vont les rapports "
                    f"(hors de OneDrive). Rien n'est envoyé.")
    raison = raison_onedrive(dossier)
    if raison:
        raise Refus(f"le dossier des rapports ({os.path.abspath(dossier)}) est {raison}. Les rapports d'EG portent les prix "
                    f"de son catalogue : ils vont hors de OneDrive, du dossier partagé et de « Dossier Clients », par "
                    f"exemple dans {RACINE_METRES}\\<NNN>\\import\\. Rien n'est envoyé.")

    # 4. L'échange : le sha256 du relais, la forme, le plan, les bornes.
    corps = lire_octets(a.echange, "l'échange")
    if sha256_de(corps) != sha:
        raise Refus("l'échange n'a plus le sha256 du relais : ce n'est pas ce qui a été gelé et contrôlé. Rien n'est envoyé.",
                    [f"le relais : {sha[:16]}…", f"le fichier : {sha256_de(corps)[:16]}…"])
    e = lire_json(corps, "l'échange")
    local = analyser_echange(e, pdf)
    signature = signature_de(e)
    local["signature"] = signature
    err, avert, note_max, nv = verifier_bornes(e, signature, corps)
    if err:
        raise Refus("l'échange dépasse les bornes connues du serveur (l'import s'arrêterait au premier refus) :", err)
    dire(f"  ✓ l'échange : le sha256 du relais ({sha[:12]}…), « metre_echange » v1, le plan du --pdf, signature {signature}")
    dire(f"  ✓ les bornes : la plus longue note {note_max} caractères (≤ {NOTES_CALQUE_MAX}), {nv} valeurs JSON "
         f"(≤ {MAX_VALEURS_JSON}), {len(corps) // 1024} Ko")
    for x in avert:
        dire("  · avertissement :", x)

    # 5. L'échange d'avant.
    e_avant = None
    if remplacer:
        if os.path.normcase(os.path.abspath(a.avant)) == os.path.normcase(os.path.abspath(a.echange)):
            raise Refus("--avant est l'échange même : il faut l'échange importé d'avant.")
        e_avant = lire_json(lire_octets(a.avant, "l'échange d'avant (--avant)"), "l'échange d'avant (--avant)")
        if not isinstance(e_avant, dict) or e_avant.get("format") != "metre_echange":
            raise Refus("--avant n'est pas un « metre_echange ».")
        sig_avant = signature_de(e_avant)
        if sig_avant != remplacer:
            raise Refus(f"--avant a la signature {sig_avant}, et non --remplacer {remplacer} : ce n'est pas l'échange de "
                        "l'import à remplacer.")
        sha_av = dict_ou_vide(e_avant.get("document")).get("sha256")
        if isinstance(sha_av, str) and sha_av.strip().lower() != pdf:
            raise Refus("l'échange d'avant a été fait sur un autre plan (son document.sha256 n'est pas le --pdf).")
        if signature == remplacer:
            dire("  · avertissement : le nouvel échange a la même signature que l'import d'avant (le même gel ?)")
        dire(f"  ✓ l'échange d'avant : la signature {remplacer}")

    contexte = {"outil": "envoyer_metre_eg.py", "outil_sha256": sha256_de(lire_octets(__file__, "l'outil"))[:16],
                "document": a.document, "echange": os.path.abspath(a.echange),
                "echange_sha256": sha, "signature": signature, "pdf_sha256": pdf, "certitude": a.certitude,
                "importer": ecrire, "remplacer": remplacer, "avant": os.path.abspath(a.avant) if a.avant else None,
                "forcer": forcer}
    if corrigees:
        contexte.update({"corrigees": corrigees, "decision": decision})
    rapports = Rapports(dossier, contexte)

    # 6. Le document, en ligne (des GET) : il existe, son PDF, son sha256, ses pages (verifier_document_eg.py).
    eg = EG(lire_jeton())
    s, d = eg.get_json(f"{API}/documents/{a.document}")
    if s == 404:
        raise Refus(f"le document nº {a.document} n'existe pas au Métré d'EG (404) : un document inconnu est refusé.")
    if s in (401, 403):
        raise Panne(f"le jeton est refusé ({s})")
    if s != 200 or not isinstance(d, dict):
        raise Panne(f"le document nº {a.document} : réponse {s} inattendue", [str(d)[:200]])
    if d.get("has_file_data") is not True:
        raise Refus(f"le document nº {a.document} n'a pas son PDF dans la base : l'import se fait sur son plan (409).")
    s, octets = eg.get_pdf(f"{API}/documents/{a.document}/file")
    if s != 200 or not octets.startswith(b"%PDF-"):
        raise Panne(f"le PDF du document nº {a.document} ne se lit pas (réponse {s})")
    if sha256_de(octets) != pdf:
        raise Refus(f"le PDF du document nº {a.document} n'a pas le sha256 du relais (--pdf) : ce n'est pas le même plan.")
    pages = d.get("page_count")
    if isinstance(pages, int) and local["pages_max"] > pages:
        raise Refus(f"l'échange va jusqu'à la page {local['pages_max']}, et le PDF du document n'en a que {pages}.")
    dire(f"  ✓ le document nº {a.document} (projet nº {d.get('project_id')}) : son PDF a le sha256 du relais, {pages} page(s)")
    total = dict_ou_vide(e.get("document")).get("pages_total")
    if isinstance(total, int) and isinstance(pages, int) and total != pages:
        dire(f"  · avertissement : l'échange dit {total} page(s), et le document en a {pages}")

    # 7. Vide, ou l'import d'avant ; 8. les corrections faites dans la page.
    etat = lire_etat(eg, a.document)
    g, k, m = len(etat["groupes"]), len(etat["calques"]), len(etat["mesures"])
    produits, copie, sha_copie = None, None, None
    if not remplacer:
        if g + k + m:
            deja = any(marque(x).get("signature") == signature for x in etat["mesures"])
            raise Refus(f"le document nº {a.document} a déjà un métré ({g} groupe(s), {k} calque(s), {m} mesure(s)) : sans "
                        "--remplacer <signature de l'import d'avant> --avant <son échange>, rien n'est envoyé."
                        + (" C'est ce même échange (sa signature) : il est déjà importé." if deja else ""))
        dire(f"  ✓ le document est vide (ni groupe, ni calque, ni mesure)"
             + (f" ; {len(etat['calibrations'])} calibration(s), que l'import remplace page par page"
                if etat["calibrations"] else ""))
    else:
        if g + k + m == 0:
            raise Refus(f"le document nº {a.document} est vide : il n'y a rien à remplacer. Relancer sans --remplacer ni "
                        "--avant.")
        produits = lire_produits(eg)
        cmp = comparer_document(e_avant, etat, produits, e_nouveau=e)
        perdues = couleurs_a_perdre(cmp, forcer)
        if perdues:  # dit dans le rapport des corrections et dans chaque rapport qui suit : les ids, pas les couleurs
            rapports.contexte["couleur_perdue"] = {
                "ids": perdues, "note": "Ces mesures forcées ont une couleur posée dans la page : le remplacement la remet "
                                        "à celle de l'échange. Elle est perdue."}
        chemin = rapports.ecrire("corrections_avant", rapport_corrections(a, a.avant, cmp))
        afficher_corrections(cmp, f"Les corrections dans la page depuis l'import {remplacer} (l'échange d'avant contre le "
                                  f"document aujourd'hui) :")
        dire(f"  le détail : {chemin}")
        if cmp["marquees"] == 0:
            raise Refus(f"aucune mesure du document ne porte la marque de l'import {remplacer} : ce n'est pas l'import "
                        "d'avant.", [f"signatures vues : {cmp['signatures_vues']}"])
        if corrigees:
            ecarts = ecart_des_corrigees(cmp, corrigees)
            if ecarts:
                raise Refus("les mesures corrigées dans la page ne sont pas exactement celles que --corrigees nomme : la décision "
                            "ne couvre pas la différence. Rien n'est envoyé.", ecarts)
        b = bloquants(cmp, corrigees_decidees=bool(corrigees))
        if b:
            raise Refus("des corrections ont été faites dans la page depuis l'import d'avant : on ne remplace pas. Le "
                        "Répondant tranche, par Eve, entre la correction et la nouvelle version.", b)
        permis = forcables(cmp)
        if len(permis) > MAX_FORCER:
            c = cmp["compte"]
            raise Refus(f"{len(permis)} mesures sont à forcer (rééchelonnées {c['reechelonnees']}, touchées sans écart "
                        f"{c['touchees_sans_ecart']}, couleur seule {c['couleur_seule']}, reproduites {c.get('reproduites', 0)}), "
                        f"et --forcer en prend {MAX_FORCER} "
                        f"au plus : au-delà de {MAX_FORCER}, le remplacement reste bloqué ; une garde du serveur qui "
                        "passerait sur la couleur est un besoin du logiciel, à décider en équipe, puis à signaler au "
                        "soutien d'Entrepreneur Général, par le Répondant.")
        hors = [i for i in forcer if i not in permis]
        if hors:
            raise Refus(f"--forcer {','.join(str(i) for i in hors)} : ni « rééchelonnée(s) », ni « touchée(s) sans écart », "
                        "ni « couleur seule », ni « reproduite(s) » au contrôle des corrections ; --forcer n'accepte que celles-là"
                        + (f" (ici : {', '.join(str(i) for i in sorted(permis))})" if permis else " (il n'y en a aucune ici)")
                        + ".")
        manquent = sorted(permis - set(forcer))
        if manquent:
            dire(f"  · {len(manquent)} mesure(s) que --forcer peut prendre, non forcée(s) (ids "
                 f"{', '.join(str(i) for i in manquent)}) : la garde du serveur les refusera. Si l'équipe le décide : "
                 "--forcer " + ",".join(str(i) for i in manquent))
        if perdues:
            dire(f"  · {len(perdues)} mesure(s) forcée(s) à couleur posée dans la page (ids "
                 f"{', '.join(str(i) for i in perdues)}) : le remplacement remet leur couleur à celle de l'échange ; elle "
                 "sera perdue.")
        if corrigees:
            page = corrigees_de_la_page(cmp)
            rapports.contexte["corrigees_remplacees"] = [page[i] for i in corrigees]
            copie, sha_copie = copier_le_document(rapports, etat)
            dire(f"  ✓ {len(corrigees)} mesure(s) corrigée(s) dans la page, que la nouvelle version remplace sur décision (ids "
                 f"{', '.join(str(i) for i in corrigees)}) : {decision}")
            dire(f"  ✓ la copie du document d'avant, relue : {copie} (sha256 {sha_copie[:12]}…)")
            dire("  ✓ aucune autre correction, aucun ajout, aucun retrait dans la page")
        else:
            dire("  ✓ aucune correction, aucun ajout, aucun retrait dans la page")
    avant = (m, k, g)

    # 9. L'essai, toujours d'abord.
    route, s, rep = essayer(eg, a, corps, remplacer, passees)
    conforme, raisons = juger(s, rep, local, False, remplacer, passees, avant)
    nom = "rapport_essai_remplacer" if remplacer else "rapport_essai"
    chemin = rapports.ecrire(nom, {"requete": "POST " + route, "statut": s, "conforme": conforme, "raisons": raisons,
                                   "reponse": rep})
    dire(f"L'essai (?essai=1 : rien n'est écrit) :")
    afficher_reponse(s, rep)
    dire(f"  le rapport : {chemin}")
    if s == 503:
        raise Panne(f"l'essai a répondu 503 {len(ATTENTES_ESSAI) + 1} fois : le Métré est occupé. Rien n'est écrit ; "
                    "réessayer plus tard.")
    if s in (401, 403):
        raise Panne(f"le jeton est refusé ({s})")
    if s >= 500 or s in (200, 201) and not isinstance(rep, dict):
        raise Panne(f"l'essai : réponse {s} inattendue. Rien n'est écrit.")
    if not conforme:
        if s == 409 and remplacer:
            dire("  la garde du serveur refuse le remplacement : ce qui a été touché est dit plus haut.")
        raise Refus("l'essai n'est pas conforme : rien n'est importé.", raisons)
    dire("  ✓ CONFORME : le code 200 ; au bordereau, 0 écart, 0 manquante, 0 en trop, 0 erreur de formule ; à la "
         "géométrie, 0 écart ; les comptes retombent sur l'échange.")
    if not ecrire:
        dire("L'essai est conforme, et rien n'est écrit. Pour écrire : la même commande, avec --importer et --certitude N "
             f"({SEUIL_CERTITUDE} ou plus).")
        return 0

    # 10. L'écriture, juste après l'essai conforme. Au remplacement, les corrections relues encore une fois.
    etat = lire_etat(eg, a.document)
    if remplacer:
        cmp = comparer_document(e_avant, etat, produits, e_nouveau=e)
        b = bloquants(cmp, corrigees_decidees=bool(corrigees))
        if corrigees:
            b += ecart_des_corrigees(cmp, corrigees)
            garde = lire_octets(copie, "la copie du document")
            if sha256_de(garde) != sha_copie:
                b.append("la copie du document n'est plus la même sur le disque")
            elif lire_json(garde, "la copie du document")["etat"] != etat:
                b.append("le document n'est plus celui de la copie")
        hors = [i for i in forcer if i not in forcables(cmp)]
        nouvelles = sorted(forcables(cmp) - set(forcer))
        if b or hors or nouvelles or cmp["marquees"] == 0 or couleurs_a_perdre(cmp, forcer) != perdues:
            rapports.ecrire("corrections_avant", rapport_corrections(a, a.avant, cmp))
            raise Refus("le document a changé dans la page depuis l'essai : rien n'est remplacé.",
                        b + ([f"--forcer {hors} : plus forçable(s), maintenant"] if hors else [])
                        + ([f"mesure(s) touchée(s) depuis l'essai, non forcée(s) : {nouvelles}"] if nouvelles else []))
    elif etat["mesures"] or etat["calques"] or etat["groupes"]:
        raise Refus("le document n'est plus vide depuis l'essai : rien n'est importé.")
    avant_import = instantane(etat)
    quoi = "le remplacement" if remplacer else "l'import"
    dire(f"L'écriture ({quoi}) :")
    route = EG.route_import(a.document, False, remplacer, passees)
    s, rep, perdu = None, None, False
    for tentative in (1, 2):
        try:
            route, s, rep = eg.post_import(a.document, corps, False, remplacer, passees)
        except Injoignable as x:
            s, rep = None, str(x)
        if s is not None and s < 500:
            if tentative == 2 and s != 201 and est_l_import(lire_etat(eg, a.document), e, signature):
                # La première tentative s'est écrite après la relecture (le serveur travaillait encore) : la seconde
                # trouve le document déjà importé (409). C'est écrit, une seule fois.
                dire(f"  réponse {s} : le document porte ce nouvel import. La première tentative s'est écrite, "
                     "et sa réponse s'est perdue. On le relit.")
                perdu = True
            break
        dire(f"  {'pas de réponse' if s is None else f'réponse {s}'} : le document se relit avant tout"
             + (f" ({rep})" if s is None else ""))
        time.sleep(ATTENTE_IMPORT)
        etat2 = lire_etat(eg, a.document)
        if instantane(etat2) == avant_import:
            if tentative == 1:
                dire("  le document n'a pas changé : l'import se refait, une seule fois")
                continue
            raise Panne("l'import est resté deux fois sans réponse, et le document n'avait pas changé à la relecture. Si "
                        "le serveur travaillait encore, l'import peut s'écrire après : relire le document dans quelques "
                        "minutes (verifier_document_eg.py, corrections_eg.py) avant de rien refaire.")
        if est_l_import(etat2, e, signature):
            dire("  le document porte ce nouvel import : il s'est fait, et la réponse s'est perdue. On le relit.")
            perdu = True
            break
        raise Panne("le document a changé, mais il ne porte pas cet import tout entier : ne rien refaire, et le relire "
                    "avec Mathieu (corrections_eg.py, verifier_document_eg.py) ; un défaut du logiciel se signale au "
                    "soutien d'Entrepreneur Général, par le Répondant.")
    nom = "rapport_remplacement" if remplacer else "rapport_import"
    if perdu:
        rapports.ecrire(nom, {"requete": "POST " + route, "statut": s, "reponse_perdue": True, "reponse": rep})
    else:
        conforme, raisons = juger(s, rep, local, True, remplacer, passees, avant)
        chemin = rapports.ecrire(nom, {"requete": "POST " + route, "statut": s, "conforme": conforme, "raisons": raisons,
                                       "reponse": rep})
        afficher_reponse(s, rep)
        dire(f"  le rapport : {chemin}")
        if s in (401, 403):
            raise Panne(f"le jeton est refusé ({s}) : rien n'est écrit")
        if s != 201:
            if 200 <= s < 300:
                raise Panne(f"l'import a répondu {s}, une réponse inattendue : relire le document avant tout.")
            raise Refus(f"l'import a répondu {s} : rien n'est écrit.", raisons)
        if not conforme:
            raise Panne("L'IMPORT EST ÉCRIT (201), mais sa réponse ne retombe pas sur l'échange : à relire avec Mathieu "
                        "avant tout (corrections_eg.py, verifier_document_eg.py).", raisons)

    # 11. La relecture, et la base des corrections.
    if produits is None:
        produits = lire_produits(eg)
    base, raisons = relire_apres(eg, a, e, signature, None if perdu else rep, produits)
    chemin = rapports.ecrire("corrections_base", rapport_corrections(a, a.echange, base))
    c = base["compte"]
    dire(f"La relecture : {c['serveur']} mesure(s) au document, toutes de la signature {signature} ; inchangées "
         f"{c['inchangees']} sur {c['echange']}. La base des corrections : {chemin}")
    if raisons:
        raise Panne("L'IMPORT EST ÉCRIT, mais la relecture ne retombe pas : à voir avec Mathieu avant tout ; un défaut du "
                    "logiciel se signale au soutien d'Entrepreneur Général, par le Répondant.", raisons)
    if corrigees:
        dire(f"  {len(corrigees)} correction(s) de la page remplacée(s), sur décision ; elles sont gardées dans {copie}")
    dire(f"FAIT : {quoi} est écrit et relu (certitude {a.certitude:g} %). À dire au fil et au journal des gestes du "
         "poste.")
    return 0


def construire_analyseur():
    ap = argparse.ArgumentParser(prog="envoyer_metre_eg.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--echange", required=True, metavar="CHEMIN", help="l'échange « metre_echange v1 », gelé")
    ap.add_argument("--sha256", required=True, metavar="HEX64", help="le sha256 de l'échange, donné par le relais")
    ap.add_argument("--document", required=True, type=int, metavar="ID", help="le document du Métré d'EG visé")
    ap.add_argument("--pdf", required=True, metavar="HEX64", help="le sha256 du PDF de ce document, en ligne")
    ap.add_argument("--importer", action="store_true", help="écrire, après un essai conforme (sans lui : l'essai seul)")
    ap.add_argument("--remplacer", metavar="SIGNATURE", help="la signature de l'import d'avant, à remplacer")
    ap.add_argument("--avant", metavar="CHEMIN", help="l'échange importé d'avant (exigé avec --remplacer)")
    ap.add_argument("--forcer", metavar="ID,…", help="des mesures rééchelonnées, touchées sans écart, couleur seule ou reproduites, que la "
                                                     "garde laisse passer (avec --remplacer ; 50 au plus)")
    ap.add_argument("--corrigees", metavar="ID,…", help="les mesures corrigées dans la page que la nouvelle version remplace, sur "
                                                        "une décision écrite du Répondant : toutes, et elles seules")
    ap.add_argument("--decision", metavar="TEXTE", help="cette décision, mot pour mot, avec son numéro (exigée avec --corrigees)")
    ap.add_argument("--certitude", type=float, metavar="N", help="le pourcentage de l'équipe (exigé avec --importer ; sous "
                                                                 "85, refusé ; l'essai s'en passe)")
    ap.add_argument("--rapport", metavar="DOSSIER", help="le dossier des rapports (par défaut "
                                                          "C:\\Dev\\Metres\\<NNN>\\import\\ ; jamais dans OneDrive)")
    return ap


def main(argv=None):
    ap = construire_analyseur()
    try:
        a = ap.parse_args(argv)
        return executer(a, ap)
    except SystemExit as x:  # argparse : l'aide (0) ou une entrée fautive (2)
        return x.code if isinstance(x.code, int) else 2
    except Refus as x:
        dire("REFUSÉ :", x, err=True)
        for d in x.details:
            dire("  ✗", d, err=True)
        return 1
    except Panne as x:
        dire("ERREUR :", x, err=True)
        for d in x.details:
            dire("  ✗", d, err=True)
        return 2
    except Exception as x:  # un défaut de l'outil, ou une réponse imprévue : jamais le code 1 (« refusé, rien d'écrit »)
        for ligne in traceback.format_exc().rstrip().splitlines():
            dire(ligne, err=True)
        dire(f"ERREUR inattendue de l'outil ({type(x).__name__}). Si l'écriture était lancée, relire le document "
             "(verifier_document_eg.py, corrections_eg.py) avant de rien refaire.", err=True)
        return 2


if __name__ == "__main__":
    sys.exit(main())
