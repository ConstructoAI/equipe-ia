# -*- coding: utf-8 -*-
"""soumission_base.py — Les soumissions CLIENT, dans la base de données de l'entreprise.

Le mode d'emploi est le fichier vivant `Equipe_IA\\Fichiers vivants\\Soumissions\\Soumissions dans la base.md` ; ce
script en fait les gestes.

La page : le module Soumissions d'Entrepreneur Général (<adresse du profil>/soumission/). Les données : PostgreSQL,
tables bt_soumissions et bt_soumissions_versions (100 versions gardées par soumission), TOUJOURS par l'API du serveur,
/soumission/api/soumissions — jamais en SQL : la base refuse l'extérieur, et le serveur vérifie chaque soumission par
son module de calcul, garde les versions et refuse une écriture partie d'une version dépassée (409).

    python scripts/soumission_base.py liste                        # les soumissions en ligne
    python scripts/soumission_base.py lire 5                       # le détail, section par section
    python scripts/soumission_base.py lire 5 --json %TEMP%\\s5.json  # pour la modifier à la main
    python scripts/soumission_base.py importer "<classeur>.xlsx"   # SIMULATION : ce qui serait créé
    python scripts/soumission_base.py importer "<classeur>.xlsx" --ecrire
    python scripts/soumission_base.py creer --depuis N --dossier 101 --client "…"   # une NOUVELLE soumission : la N, VIDÉE ; SIMULATION
    python scripts/soumission_base.py creer gabarit.json --dossier 101 --client "…" --ecrire   # … depuis un JSON déjà vidé
    python scripts/soumission_base.py mettre-a-jour 5 "<classeur>.xlsx"            # refuse : on travaille dans la base
    python scripts/soumission_base.py ecrire 5 %TEMP%\\s5.json      # SIMULATION ; --ecrire pour de vrai
    python scripts/soumission_base.py vivant                       # le bloc du fichier vivant, à l'écran
    python scripts/soumission_base.py vivant --ecrire              # … écrit dans le fichier vivant
    python scripts/soumission_base.py --url http://127.0.0.1:3917 liste   # un serveur d'essai (option AVANT)

LA SOUMISSION SE TRAVAILLE DANS LA BASE : dans la page, ou par `lire --json` puis `ecrire`. `mettre-a-jour` refuse,
sans rien lire ni écrire. `importer` crée une NOUVELLE soumission depuis un classeur Excel, avec l'importeur de la page
elle-même (soumission/import-xlsx.js) : exactement ce que ferait le bouton « Importer un classeur Excel », sur une
COPIE (Excel garde le classeur ouvert). Dans la page (3. Détails), « Vérifié » fige le prix fournisseur d'une ligne —
le serveur refuse (400) l'écriture qui le change sans mettre "verifie": false sur la ligne ; et un prix peut être « en
attente » ("attente": true, prix 0). Une soumission FIGÉE (en attente de signature, ou signée) refuse toute écriture
(423) : le Répondant fait un avenant dans la page.

L'ACCÈS — jamais écrit, jamais affiché
  Les Soumissions s'ouvrent par le JETON D'EVE — acces_base.py, qui le lit dans
  acces_base.env, la source unique —, en Bearer, comme le reste de la base. Il ne
  part qu'à SITE (l'adresse de l'entreprise dans le logiciel, au profil de
  l'entreprise), jamais à un autre serveur. Chaque refus compte — 10 en 15 minutes
  bloquent l'adresse du bureau, pour tous : un refus (401, 403) arrête sans
  insister, et une écriture part en UNE seule requête.
  En essai (EG_SITE, acces_base.py) : le serveur d'essai de ce poste seulement,
  avec le jeton d'essai (EG_JETON_ESSAI) ; jamais le jeton de l'entreprise.
  Un autre serveur distant (--url, ou BT_URL : la variable, ou sa ligne dans
  %LOCALAPPDATA%\\EquipeIA\\.env) ne se joint que par SOUMISSION_MOT_DE_PASSE (et
  SOUMISSION_UTILISATEUR, le nom de l'entreprise par défaut). Un serveur local
  (http://localhost, 127.0.0.1) se passe d'accès.

LES PIÈCES
  `Serveur.envoyer()` envoie un fichier TEL QUEL (application/octet-stream, le seul type que le serveur prend pour
  une pièce), avec le même accès qu'`appel()` et les mêmes refus (401, 429 : arrêt, sans insister). C'est par lui que
  `demandes_base.py` range les pièces des demandes de prix dans la base (POST /demandes/api/pieces?chemin=…).

NODE
  Le CALCUL se fait au serveur, par défaut : POST /soumission/api/calcul { doc } → { calcul }, le même calc(doc) que
  le module de la page, au caractère près, sans rien écrire. L'IMPORTEUR (import-xlsx.js) passe par Node.js, avec les
  modules que sert la page (/soumission/calcul.js, import-xlsx.js) ; sans Node, le bouton « Importer un classeur
  Excel » de la page fait le même import. ⚠️ Les pages peuvent refuser le jeton (403) : l'import passe alors par la
  page. SOUMISSION_CALCUL=serveur force le calcul au serveur ; SOUMISSION_CALCUL=node le fait par Node (pour un
  essai), et refuse le repli.
"""
import argparse
import atexit
import base64
import copy
import datetime
import http.client
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import chemins  # noqa: E402
import entreprise  # noqa: E402

# L'adresse de l'entreprise dans Entrepreneur Général (profil de l'entreprise ; la même que acces_base.PRODUCTION) :
# la SEULE où part le jeton d'Eve. En essai (EG_SITE), Serveur la remplace par le serveur d'essai de ce poste
# (acces_base.site()) ; SITE, lui, reste l'adresse de l'entreprise : « production » se juge contre elle.
SITE = entreprise.SITE
LOCAL = entreprise.dossier_local()  # %LOCALAPPDATA%\EquipeIA : hors OneDrive
FICHIER_ENV = os.path.join(LOCAL, ".env")  # sa ligne BT_URL, s'il y en a une (voir adresse_courante)
# UN dossier PAR PROCESSUS : deux sessions à la fois s'écraseraient requete.json, qui porte des montants.
TEMP = os.path.join(tempfile.gettempdir(), "EquipeIA_soumission_%d" % os.getpid())
atexit.register(shutil.rmtree, TEMP, True)
GENERAL = os.path.dirname(os.path.dirname(ICI))  # …\<Partage> (le parent de Equipe_IA)
FICHIER_VIVANT = chemins.vivants("Soumissions", "Soumissions dans la base.md")
DEBUT, FIN = "<!-- soumissions -->", "<!-- /soumissions -->"
ENTETE = ["dossier", "titre", "projet", "client", "adresse", "type", "date", "revision", "superficie"]
MARQUE_APP = "mb-soumission"  # `app` de tout document de soumission : la marque que pose calcul.js (le logiciel)
# L'entreprise elle-même, fournisseur des lignes liées à la M.O. : pas un fournisseur d'un autre chantier. Elle doit
# s'écrire comme la page l'écrit sur ces lignes (le nom de l'entreprise, au profil).
PROPRE = entreprise.NOM
TAUX_STANDARD = {"markup": 1.15, "admin": 1.03, "contingence": 1.12}  # calcul.js, TAUX : × 1,30 (additionnés)
SANS_TAUX = {"markup": None, "admin": None, "contingence": None}
IDS = {"id", "qteLien", "descriptionLien"}  # des identifiants, pas du contenu

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")


# ------------------------------------------------------------------ petits outils
def argent(n):
    try:
        n = float(n)
    except (TypeError, ValueError):
        return "—"
    return ("%s $" % "{:,.2f}".format(n)).replace(",", " ").replace(".", ",")


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def sans_ids(o):
    if isinstance(o, dict):
        return {k: sans_ids(v) for k, v in o.items() if k not in IDS}
    if isinstance(o, list):
        return [sans_ids(x) for x in o]
    return o


def canon(o):
    """Le contenu, sans les identifiants ni l'ordre des clés (PostgreSQL les réordonne)."""
    return json.dumps(sans_ids(o), sort_keys=True, ensure_ascii=False)


def court(v, n=60):
    t = "" if v is None else str(v)
    return t if len(t) <= n else t[: n - 1] + "…"


def lire_env():
    """Les lignes CLE=valeur de %LOCALAPPDATA%\\EquipeIA\\.env, hors OneDrive."""
    env = {}
    try:
        with io.open(FICHIER_ENV, encoding="utf-8-sig") as fh:
            for ligne in fh:
                if "=" in ligne and not ligne.lstrip().startswith("#"):
                    k, v = ligne.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    except OSError:
        pass
    return env


def _acces():
    """Le module acces_base (le jeton d'Eve ; le mode essai : EG_SITE et EG_JETON_ESSAI)."""
    if ICI not in sys.path:
        sys.path.insert(0, ICI)
    import acces_base
    return acces_base


def adresse_courante(option=None):
    """L'adresse du serveur : --url (jamais touchée), sinon BT_URL, sinon la ligne BT_URL du .env, sinon SITE.
    En essai (EG_SITE vers le serveur d'essai de ce poste, acces_base.py) : ce serveur-là seulement ; BT_URL n'est
    pas lu, et une --url qui en diffère est refusée.
    """
    ab = _acces()
    if ab.en_essai():
        if option and option.rstrip("/") != ab.site():
            sys.exit("refus : --url (%s) diffère d'EG_SITE (%s) ; en essai, seul le serveur d'essai de ce poste. Rien "
                     "n'a été tenté." % (option, ab.site()))
        return ab.site()
    if option:
        return option
    for valeur in (os.environ.get("BT_URL"), lire_env().get("BT_URL")):
        if valeur and valeur.strip():
            return valeur.strip()
    return SITE


def expose(chemin):
    """Vrai si le fichier tomberait dans OneDrive, dans le dossier partagé, ou sous le lecteur raccourci du dossier
    partagé, s'il y en a un (« lecteur_partage » au profil de l'entreprise)."""
    bas = os.path.abspath(chemin).lower()
    racines = [os.environ.get(k) for k in ("OneDrive", "OneDriveCommercial", "OneDriveConsumer")]
    lettre = str(entreprise.profil().get("lecteur_partage") or "").strip().rstrip("\\/:").lower()
    racines = ([os.path.abspath(r).lower() for r in racines if r] + ([lettre + ":\\"] if lettre else [])
               + [GENERAL.lower()])
    return any(bas.startswith(r.rstrip("\\") + "\\") for r in racines)


def heure_locale(iso):
    try:
        t = datetime.datetime.fromisoformat(str(iso).replace("Z", "+00:00")).astimezone()
        return t.strftime("%Y-%m-%d ") + t.strftime("%H h %M")
    except ValueError:
        return str(iso or "")


# ------------------------------------------------------------------ le serveur
class _SansRedirection(urllib.request.HTTPRedirectHandler):
    """⚠️ Aucune redirection : urllib renverrait l'en-tête Authorization — le jeton ou le mot de passe — à l'adresse de
    destination, quelle qu'elle soit (comme compta_base.py et acces_base.py). Une redirection devient une erreur :
    vérifier --url.
    """

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OUVREUR = urllib.request.build_opener(_SansRedirection)
REDIRECTION = ("Le serveur répond par une redirection (%s), refusée : l'accès ne suit jamais une redirection. "
               "Vérifier l'adresse du serveur (--url, ou BT_URL : https://hôte, sans chemin). Rien n'a été écrit.")


class Serveur:
    def __init__(self, url):
        url = url.rstrip("/")
        ab = _acces()
        self.essai = ab.en_essai()
        if self.essai:
            # En essai, la production (l'adresse d'office des scripts) devient le serveur d'essai ; une autre adresse
            # est refusée : le jeton d'essai ne part qu'au serveur d'essai, et jamais celui de l'entreprise
            # (acces_base.jeton()).
            if url not in (SITE, ab.site()):
                sys.exit("refus : en essai (EG_SITE = %s), un autre serveur (%s) est refusé. Rien n'a été tenté."
                         % (ab.site(), url))
            url = ab.site()
            print("  SITE D'ESSAI : %s (le jeton d'essai, EG_JETON_ESSAI)" % url)
        self.url = url
        hote = urllib.parse.urlparse(self.url).hostname or ""
        self.local = hote in ("localhost", "127.0.0.1", "::1")
        self.production = self.url == SITE
        self._auth = None

    def auth(self):
        """L'en-tête Authorization, ou None pour un serveur local. Sur SITE : le jeton d'Eve, en Bearer (acces_base.py).
        En essai : le jeton d'essai (EG_JETON_ESSAI), au seul serveur d'essai. Ailleurs : SOUMISSION_MOT_DE_PASSE
        seulement. Le jeton de l'entreprise ne part jamais à un autre serveur que SITE.
        """
        if self._auth:
            return self._auth
        if self.essai:
            jeton = _acces().jeton()
            if not jeton:
                sys.exit("Pas de jeton d'essai utilisable (EG_JETON_ESSAI absent, de mauvaise forme, ou égal au jeton de "
                         "l'entreprise). Rien n'a été tenté.")
            self._auth = "Bearer " + jeton
            return self._auth
        if self.local:
            return None
        if self.production:
            if ICI not in sys.path:
                sys.path.insert(0, ICI)
            import acces_base
            jeton = acces_base.jeton()
            if not jeton:
                sys.exit("Pas de jeton d'Eve utilisable sur ce poste : acces_base.env est absent ou illisible (OneDrive "
                         "est-il en marche ?), ou la ligne EG_JETON n'a pas la bonne forme. Contrôle : "
                         "python scripts/acces_base.py --verifier. Rien n'a été tenté (aucun échec compté).")
            print("  accès : jeton d'Eve (acces_base.env ; jamais affiché)")
            self._auth = "Bearer " + jeton
            return self._auth
        nom = os.environ.get("SOUMISSION_UTILISATEUR", "").strip() or entreprise.NOM
        passe = os.environ.get("SOUMISSION_MOT_DE_PASSE", "")
        if not passe:
            sys.exit("Pas d'accès à %s : seul %s se joint par le jeton d'Eve ; un autre serveur distant demande "
                     "SOUMISSION_MOT_DE_PASSE (et SOUMISSION_UTILISATEUR). Rien n'a été tenté (aucun échec compté)."
                     % (self.url, SITE))
        print("  accès : identifiant « %s », mot de passe de la variable SOUMISSION_MOT_DE_PASSE" % nom)
        self._auth = "Basic " + base64.b64encode(("%s:%s" % (nom, passe)).encode("utf-8")).decode("ascii")
        return self._auth

    def refus_401(self):
        """Le motif d'un 401, selon l'accès employé."""
        if self.essai:
            return "jeton d'essai refusé par le serveur d'essai (EG_JETON_ESSAI : voir acces_base.py)"
        if (self._auth or "").startswith("Bearer "):
            return ("jeton d'Eve inconnu ou révoqué (python scripts/acces_base.py --verifier ; au besoin en créer un "
                    "dans Entrepreneur Général — « Mon entreprise » → « Adjointe » — et le remplacer dans acces_base.env)")
        return "identifiant ou mot de passe"

    def appel(self, methode, chemin, corps=None):
        data = None if corps is None else json.dumps(corps, ensure_ascii=False).encode("utf-8")
        h = {"Accept": "application/json"}
        a = self.auth()
        if a:
            h["Authorization"] = a
        if data is not None:
            h["Content-Type"] = "application/json; charset=utf-8"
        req = urllib.request.Request(self.url + chemin, data=data, method=methode, headers=h)
        try:
            with OUVREUR.open(req, timeout=120) as r:
                return r.status, json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as x:
            texte = x.read().decode("utf-8", "replace")
            if 300 <= x.code < 400:
                sys.exit(REDIRECTION % x.code)
            if x.code == 401:
                sys.exit("Accès refusé (401) : %s. Rien d'écrit. Ne pas insister : chaque refus compte, "
                         "10 en 15 minutes bloquent l'adresse du bureau, pour tous." % self.refus_401())
            if x.code == 429:
                sys.exit("Trop d'essais (429) : attendre 15 minutes avant de réessayer.")
            if x.code == 403 and (self._auth or "").startswith("Bearer ") and not re.search(r"blocked|cloudflare", texte, re.I):
                print("  · 403 avec le jeton d'Eve : cette route lui est peut-être fermée en %s. Ne pas insister."
                      % ("lecture" if methode == "GET" else "écriture"), file=sys.stderr)
            try:
                return x.code, json.loads(texte)
            except ValueError:
                return x.code, texte[:500]
        except urllib.error.URLError as x:
            # Un serveur qui ne répond pas (le serveur d'essai éteint, par exemple) : le dire, sans trace Python.
            sys.exit("Le serveur %s ne répond pas (%s). Rien n'a été écrit." % (self.url, x.reason))

    def envoyer(self, chemin, octets):
        """POST d'un fichier tel quel, en application/octet-stream — le seul type que le serveur prend pour une
        pièce (415 sinon) —, avec l'accès d'`appel()` et ses refus : 401 et 429 arrêtent tout, sans insister.

        Rend (code, réponse) : du JSON, ou le texte d'un refus (les pièces refusent en texte : 400, 413, 415,
        503, 507). Une connexion perdue rend (None, la raison), sans lever : le même envoi se rejoue sans
        danger — le même contenu sous le même chemin répond « déjà » (voir `pieces` de demandes_base.py).
        """
        h = {"Accept": "application/json", "Content-Type": "application/octet-stream"}
        a = self.auth()
        if a:
            h["Authorization"] = a
        req = urllib.request.Request(self.url + chemin, data=octets, method="POST", headers=h)
        try:
            with OUVREUR.open(req, timeout=120) as r:
                code, brut = r.status, r.read()
        except urllib.error.HTTPError as x:
            if 300 <= x.code < 400:
                sys.exit(REDIRECTION % x.code)
            if x.code == 401:
                sys.exit("Accès refusé (401) : %s. Envoi arrêté. Ne pas insister : chaque refus compte, "
                         "10 en 15 minutes bloquent l'adresse du bureau, pour tous." % self.refus_401())
            if x.code == 429:
                sys.exit("Trop d'essais (429) : attendre 15 minutes avant de réessayer.")
            try:
                code, brut = x.code, x.read()
            except (OSError, http.client.HTTPException):
                code, brut = x.code, b""
        except (OSError, http.client.HTTPException) as x:  # URLError compris : la connexion, pas le serveur
            return None, "connexion perdue : %s" % (getattr(x, "reason", None) or x)
        texte = brut.decode("utf-8", "replace")
        try:
            return code, json.loads(texte)
        except ValueError:
            return code, texte[:500]

    def liste(self, corbeille=False):
        code, rep = self.appel("GET", "/soumission/api/soumissions" + ("?corbeille=1" if corbeille else ""))
        if code != 200:
            sys.exit("Liste illisible (%s) : %s" % (code, rep))
        return rep["soumissions"]

    def lire(self, n):
        code, rep = self.appel("GET", "/soumission/api/soumissions/%d" % n)
        if code == 404:
            sys.exit("La soumission n° %d n'existe pas." % n)
        if code != 200:
            sys.exit("Soumission n° %d illisible (%s) : %s" % (n, code, rep))
        return rep


# ------------------------------------------------------------------ Node : le calcul et l'importeur de la page
OUTIL_JS = r"""'use strict';
const fs = require('fs'), path = require('path');
const [, , dossier, entree, sortie] = process.argv;
const C = require(path.join(dossier, 'calcul.js'));
const q = JSON.parse(fs.readFileSync(entree, 'utf8'));
function calc(doc) {
  const valide = C.valider(doc);
  const n = C.normaliser(doc);
  const c = C.calculer(n);
  return {
    valide, totaux: c.totaux, sousTotal: c.sousTotal, tps: c.tps, tvq: c.tvq, total: c.total,
    mo: { heures: c.mo.heures, cout: c.mo.cout },
    sections: n.sections.map((s, i) => Object.assign({}, c.sections[s.id], { no: i + 1, titre: s.titre, client: s.client,
      lignes: s.lignes.map(l => ({ code: l.code, description: l.description, fournisseur: l.fournisseur,
        prix: c.lignes[l.id].prix, lien: l.lien, masque: l.masque })) })),
  };
}
(async () => {
  let r;
  if (q.op === 'importer') {
    const imp = require(path.join(dossier, 'import-xlsx.js'));
    const x = await imp.lire(fs.readFileSync(q.xlsx));
    r = { doc: x.doc, avertissements: x.avertissements, calcul: calc(x.doc) };
  } else if (q.op === 'calculer') {
    r = { calcul: calc(q.doc) };
  } else throw new Error('opération inconnue : ' + q.op);
  fs.writeFileSync(sortie, JSON.stringify(r));
})().catch(e => {
  fs.writeFileSync(sortie, JSON.stringify({ erreur: (e.code ? e.code + ' — ' : '') + e.message }));
  process.exitCode = 1;
});
"""


def lisible(chemin):
    """Vrai si le fichier s'ouvre et se lit. Dans OneDrive, un fichier « en ligne
    seulement » existe (isfile) mais ne se lit pas quand OneDrive est arrêté.
    """
    try:
        with io.open(chemin, "rb") as fh:
            fh.read(1)
        return True
    except OSError:
        return False


def modules(serveur):
    """Le dossier de calcul.js et import-xlsx.js : ceux que sert la page, copiés dans le dossier temporaire. Une page
    qui refuse (le jeton, par exemple : 403) arrête net, avec le geste de remplacement."""
    d = os.path.join(TEMP, "modules")
    os.makedirs(d, exist_ok=True)
    for f in ("calcul.js", "import-xlsx.js"):
        req = urllib.request.Request(serveur.url + "/soumission/" + f,
                                     headers={"Authorization": serveur.auth()} if serveur.auth() else {})
        try:
            with OUVREUR.open(req, timeout=60) as r, io.open(os.path.join(d, f), "wb") as fh:
                fh.write(r.read())
        except urllib.error.HTTPError as x:
            sys.exit("La page ne donne pas %s (%s) : importer par la page (bouton « Importer un classeur Excel »). "
                     "Rien n'a été écrit." % (f, x.code))
    return d


def calcul_serveur(serveur, doc):
    """Le calcul d'un doc par le serveur : POST /soumission/api/calcul { doc } → { calcul }, sans rien écrire ; le
    même calc(doc) que le module de la page, au caractère près."""
    code, rep = serveur.appel("POST", "/soumission/api/calcul", {"doc": doc})
    if code == 413:
        sys.exit("Le calcul au serveur refuse ce document : plus de 8 Mo (413). Rien d'écrit.")
    if code != 200 or not isinstance(rep, dict) or not isinstance(rep.get("calcul"), dict):
        sys.exit("Le calcul au serveur a échoué (%s) : %s. Rien d'écrit." % (code, str(rep)[:300]))
    return {"calcul": rep["calcul"]}


def node(serveur, op, **q):
    choix = os.environ.get("SOUMISSION_CALCUL", "").strip().lower()
    exe = shutil.which("node")
    # Le calcul se fait au serveur PAR DÉFAUT, même sur un poste qui a Node : la route rend le calc(doc) de la page en
    # ligne. SOUMISSION_CALCUL=node le fait par Node, avec les modules que sert la page, pour un essai seulement.
    if op == "calculer" and choix != "node":
        if not getattr(serveur, "_dit_calcul", False):
            print("  calcul : au serveur (POST /soumission/api/calcul ; %s)"
                  % ("SOUMISSION_CALCUL=serveur" if choix == "serveur"
                     else "par défaut" if exe else "Node.js est introuvable sur ce poste"))
            serveur._dit_calcul = True
        return calcul_serveur(serveur, q["doc"])
    if not exe:
        if op == "calculer":
            sys.exit("Node.js est introuvable sur ce poste, et SOUMISSION_CALCUL=node refuse le calcul au serveur.")
        sys.exit("Node.js est introuvable sur ce poste : importer par la page (bouton « Importer un classeur Excel »).")
    os.makedirs(TEMP, exist_ok=True)
    outil = os.path.join(TEMP, "outil_soumission.js")
    with io.open(outil, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(OUTIL_JS)
    entree, sortie = os.path.join(TEMP, "requete.json"), os.path.join(TEMP, "reponse.json")
    q["op"] = op
    with io.open(entree, "w", encoding="utf-8") as fh:
        json.dump(q, fh, ensure_ascii=False)
    if os.path.exists(sortie):
        os.remove(sortie)
    p = subprocess.run([exe, outil, modules(serveur), entree, sortie], capture_output=True)
    try:
        with io.open(sortie, encoding="utf-8") as fh:
            rep = json.load(fh)
    except (OSError, ValueError):
        sys.exit("Node n'a rien rendu : %s" % (p.stderr.decode("utf-8", "replace")[:500] or p.returncode))
    if rep.get("erreur"):
        sys.exit("Échec : %s" % rep["erreur"])
    return rep


def importer_classeur(serveur, chemin):
    """Le classeur lu par l'importeur de la page, sur une copie (Excel le garde ouvert)."""
    if not os.path.isfile(chemin):
        sys.exit("Classeur introuvable : %s" % chemin)
    os.makedirs(TEMP, exist_ok=True)
    copie = os.path.join(TEMP, "classeur.xlsx")
    shutil.copyfile(chemin, copie)
    quand = datetime.datetime.fromtimestamp(os.path.getmtime(chemin)).strftime("%Y-%m-%d %H h %M")
    print("  classeur : %s (enregistré le %s)" % (os.path.basename(chemin), quand))
    if os.path.exists(os.path.join(os.path.dirname(chemin), "~$" + os.path.basename(chemin))):
        print("  ⚠️  il est ouvert dans Excel : ce qui n'est pas ENREGISTRÉ n'est pas lu.")
    return node(serveur, "importer", xlsx=copie)


# ------------------------------------------------------------------ l'affichage
def montrer_totaux(c, titre="totaux"):
    t = c["totaux"]
    print("  %s : prix fournisseurs %s · prix client %s · profit %s · taxes comprises %s"
          % (titre, argent(t["prix"]), argent(t["vente"]), argent(t["profit"]), argent(c["total"])))


def montrer_sections(c, detail=False):
    for s in c["sections"]:
        print("  S%-2d %-32s prix %14s · client %14s%s" % (s["no"], court(s["titre"], 32), argent(s["prix"]),
                                                          argent(s["vente"]), "  [Inclus]" if s["client"] == "inclus" else ""))
        if detail:
            for l in s["lignes"]:
                print("      %-5s %-58s %-28s %14s%s" % (l["code"] or "·", court(l["description"], 58),
                                                        court(l["fournisseur"], 28), argent(l["prix"]),
                                                        "  (masquée)" if l["masque"] else ""))


def montrer_entete(doc):
    for k in ENTETE:
        if doc.get(k):
            print("  %-10s %s" % (k, doc[k]))


# ------------------------------------------------------------------ comparer et fusionner
def fusionner(courant, neuf):
    """La soumission `courant` mise au contenu de `neuf`, en gardant ses identifiants là où la structure
    n'a pas bougé. Rend (document, liste des changements). Le statut, la marque et la version ne changent pas.
    """
    doc = copy.deepcopy(courant)
    ch = []
    for k in ENTETE:
        if (courant.get(k) or "") != (neuf.get(k) or ""):
            ch.append("en-tête « %s » : « %s » → « %s »" % (k, court(courant.get(k)), court(neuf.get(k))))
            doc[k] = neuf.get(k)
    s1, s2 = courant.get("sections") or [], neuf.get("sections") or []
    meme = (len(s1) == len(s2) and all(
        a.get("titre") == b.get("titre")
        and [l.get("code") for l in a.get("lignes") or []] == [l.get("code") for l in b.get("lignes") or []]
        for a, b in zip(s1, s2)))
    if meme:
        for i, (a, b) in enumerate(zip(doc["sections"], s2)):
            for k in ("commentaire", "client"):
                if canon(a.get(k)) != canon(b.get(k)):
                    ch.append("S%d %s : « %s » → « %s »" % (i + 1, k, court(a.get(k)), court(b.get(k))))
                    a[k] = b.get(k)
            for l, m in zip(a["lignes"], b["lignes"]):
                d = []
                for k in ("description", "fournisseur"):
                    if (l.get(k) or "") != (m.get(k) or ""):
                        d.append("%s « %s » → « %s »" % (k, court(l.get(k), 45), court(m.get(k), 45)))
                        l[k] = m.get(k)
                if abs(num(l.get("prix")) - num(m.get("prix"))) > 0.004:
                    d.append("prix %s → %s" % (argent(l.get("prix")), argent(m.get("prix"))))
                    l["prix"] = m.get("prix")
                for k in ("lien", "masque", "taux"):
                    if canon(l.get(k)) != canon(m.get(k)):
                        d.append("%s %s → %s" % (k, canon(l.get(k)), canon(m.get(k))))
                        l[k] = copy.deepcopy(m.get(k))
                if d:
                    ch.append("%s : %s" % (m.get("code") or "(sans code)", " ; ".join(d)))
    else:
        avant = {(l.get("code") or "") for s in s1 for l in s.get("lignes") or []}
        apres = {(l.get("code") or "") for s in s2 for l in s.get("lignes") or []}
        ch.append("SECTIONS REPRISES DU CLASSEUR (la structure a changé) — lignes ajoutées : %s ; retirées : %s"
                  % (", ".join(sorted(apres - avant)) or "aucune", ", ".join(sorted(avant - apres)) or "aucune"))
        doc["sections"] = copy.deepcopy(s2)
    # Les autres blocs. La M.O. et la tôle vont ensemble : la tôle vise des articles de la M.O. par leur id.
    lies = {"mo", "tole"}
    for k in sorted((set(courant) | set(neuf)) - set(ENTETE) - {"sections", "statut", "app", "v"} - lies):
        if canon(courant.get(k)) != canon(neuf.get(k)):
            ch.append("bloc « %s » repris du classeur" % k)
            doc[k] = copy.deepcopy(neuf.get(k))
    if any(canon(courant.get(k)) != canon(neuf.get(k)) for k in lies):
        ch.append("M.O. et commande de tôle reprises du classeur")
        for k in lies:
            doc[k] = copy.deepcopy(neuf.get(k))
    return doc, ch


# ------------------------------------------------------------------ le fichier vivant
def bloc_vivant(serveur):
    rangs = serveur.liste()
    corbeille = serveur.liste(corbeille=True)
    lignes = ["| N° | Dossier | Client ou titre | Révision | Statut | Date | Dernière mise à jour |",
              "|---|---|---|---|---|---|---|"]
    for r in sorted(rangs, key=lambda x: x["id"]):
        nom = r.get("client") or r.get("titre") or "(vide)"
        lignes.append("| %s | %s | %s | %s | %s | %s | %s |" % (
            r["id"], r.get("dossier") or "—", nom.replace("|", "/"), r.get("revision") or "—",
            r.get("statut") or "—", r.get("date") or "—", heure_locale(r.get("maj"))))
    lignes.append("")
    lignes.append("%d soumission(s) en ligne, %d à la corbeille. Ni montant ici : ils se lisent dans la page, "
                  "ou par `soumission_base.py liste`." % (len(rangs), len(corbeille)))
    return "\n".join(lignes)


def ecrire_vivant(serveur, ecrire=True):
    """Régénère le bloc du fichier vivant. Rend un message ; ne lève jamais."""
    if not serveur.production:
        return "fichier vivant : pas touché (serveur d'essai)"
    if not os.path.isfile(FICHIER_VIVANT):
        return "fichier vivant introuvable (%s) : pas touché" % FICHIER_VIVANT
    texte = io.open(FICHIER_VIVANT, encoding="utf-8-sig").read()
    i, j = texte.find(DEBUT), texte.find(FIN)
    if i < 0 or j < i:
        return "fichier vivant sans ses balises %s … %s : pas touché" % (DEBUT, FIN)
    neuf = texte[: i + len(DEBUT)] + "\n" + bloc_vivant(serveur) + "\n" + texte[j:]
    if neuf == texte:
        return "fichier vivant : déjà à jour"
    if not ecrire:
        return "fichier vivant : serait mis à jour (--ecrire)"
    with io.open(FICHIER_VIVANT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(neuf)
    return "fichier vivant : bloc des soumissions mis à jour"


# ------------------------------------------------------------------ les commandes
def cmd_liste(a, sv):
    rangs = sv.liste(corbeille=a.corbeille)
    print("  %d soumission(s)%s" % (len(rangs), " à la corbeille" if a.corbeille else ""))
    for r in sorted(rangs, key=lambda x: x["id"]):
        print("  n° %-3s %-5s %-34s %-4s %-9s %s  client %14s · TTC %14s · profit %13s · maj %s" % (
            r["id"], r.get("dossier") or "—", court(r.get("client") or r.get("titre") or "(vide)", 34),
            r.get("revision") or "", r.get("statut") or "", r.get("date") or "", argent(r.get("sousTotal")),
            argent(r.get("total")), argent(r.get("profit")), heure_locale(r.get("maj"))))


def cmd_lire(a, sv):
    rep = sv.lire(a.n)
    doc = rep["doc"]
    print("  soumission n° %d — révision de la base %s, mise à jour %s%s" % (
        a.n, rep["rev"], heure_locale(rep["maj"]), " — À LA CORBEILLE" if rep.get("supprime") else ""))
    montrer_entete(doc)
    c = node(sv, "calculer", doc=doc)["calcul"]
    montrer_sections(c, detail=True)
    montrer_totaux(c)
    if a.json:
        if expose(a.json):
            sys.exit("REFUS : %s est dans OneDrive, dans le dossier partagé ou sous son lecteur court. Les soumissions portent des noms, "
                     "des adresses et des montants : écrire dans le dossier temporaire (%%TEMP%%)." % a.json)
        with io.open(a.json, "w", encoding="utf-8") as fh:
            json.dump({"id": a.n, "rev": rep["rev"], "doc": doc}, fh, ensure_ascii=False, indent=1)
        print("  écrit : %s (rev de départ %s) — le modifier, puis `ecrire %d <fichier>`" % (a.json, rep["rev"], a.n))


def cmd_importer(a, sv):
    r = importer_classeur(sv, a.classeur)
    doc, c = r["doc"], r["calcul"]
    if c["valide"]:
        sys.exit("REFUS du module de calcul : %s" % c["valide"])
    montrer_entete(doc)
    montrer_sections(c)
    montrer_totaux(c)
    for av in r["avertissements"]:
        print("  ⚠️  " + av)
    memes = [x for x in sv.liste() if doc.get("dossier") and x.get("dossier") == doc.get("dossier")]
    doublon = [x for x in memes if (x.get("revision") or "") == (doc.get("revision") or "")]
    if doublon and not a.nouvelle:
        sys.exit("REFUS : le dossier %s a déjà sa soumission %s en ligne (n° %s). Mettre celle-là à jour dans la page, "
                 "ou par `lire %s --json` puis `ecrire` — ou --nouvelle pour en créer une seconde."
                 % (doc.get("dossier"), doc.get("revision"), doublon[0]["id"], doublon[0]["id"]))
    for x in memes:
        if x not in doublon:
            print("  (le dossier %s a aussi la soumission n° %s, révision %s)" % (doc.get("dossier"), x["id"], x.get("revision")))
    if not a.ecrire:
        print("\n  (simulation — rien n'a été créé ; --ecrire pour de vrai)")
        return
    code, rep = sv.appel("POST", "/soumission/api/soumissions", {"doc": doc})
    if code != 201:
        sys.exit("REFUS du serveur (%s) : %s" % (code, rep))
    n = rep["id"]
    verifier(sv, n, c, "créée : soumission n° %d, rev %s" % (n, rep["rev"]))
    print("  " + ecrire_vivant(sv))


# ------------------------------------------------------------------ creer : une NOUVELLE soumission depuis le gabarit
# Un JSON vidé du gabarit — une soumission passée par vider_strict, jamais ses prix ni ses fournisseurs — ou --depuis N
# (la soumission n° N, vidée à la volée). Refuse un doublon dossier + révision (le serveur ne le vérifie pas). UN seul
# POST, jamais rejoué : après une erreur réseau, `liste` d'abord.
def _nombre(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


# La nature d'une ligne, comme `mentionsDe` de calcul.js et le calcul du serveur : la nature posée si elle est valide
# (« » compris), sinon lue de sa description (« optionnel », puis « budget » : un mot qui commence, les marques d'accent
# sautées, les 2 000 premiers caractères). Une ligne budgétaire garde son prix du modèle, comme « Nouvelle soumission »
# de la page.
NATURES = ("", "budgetaire", "optionnel")
_MARQUES = "̀-ͯ"


def _mot_souple(m):
    corps = "".join("[\\s\\-%s]*" % _MARQUES if c == " " else "%s[%s]*" % (re.escape(c), _MARQUES) for c in m)
    return re.compile("(?:^|[^A-Za-z0-9_%s])[%s]*%s" % (_MARQUES, _MARQUES, corps), re.IGNORECASE)


_OPTIONNEL, _BUDGET = _mot_souple("optionnel"), _mot_souple("budget")


def nature_de(l):
    if "nature" in l and isinstance(l.get("nature"), str) and l["nature"] in NATURES:
        return l["nature"]
    d = l.get("description")
    t = unicodedata.normalize("NFD", d[:2000] if isinstance(d, str) else "")
    return "optionnel" if _OPTIONNEL.search(t) else "budgetaire" if _BUDGET.search(t) else ""


def vider_strict(doc):
    """Une COPIE de `doc` sans rien de ce qui appartient à un chantier. Plus sévère que `vider()` de calcul.js (le
    « Nouvelle soumission » de la page), qui laisse les fournisseurs, les taux de ligne, les taux globaux, la liste des
    sous-traitants, les fourchettes des postes budgétaires et les fournisseurs des groupes de M.O.

    GARDE (la charpente) : les 13 sections et leurs titres, toutes les lignes (id, code,
    libellé, lien M.O., choix « Inclus/Montant », masque, Inclus/Non inclus, Budgétaire/Optionnel), les sections
    de M.O. (id, code, titre, heures PAR JOUR, taux horaire), leurs groupes de matériaux et articles (produit,
    unité), la tôle, les textes génériques (inclusions, exclusions, services, clauses, risques, échéancier),
    l'affichage client ; et le prix ET les taux propres d'une ligne budgétaire (`nature_de`), comme la page et le
    serveur : un poste au budget aux taux à 1 garde son prix du modèle (sans ses taux, les taux globaux le
    majoreraient). VIDE : en-tête, synthèse, tous les autres prix, les taux (globaux remis au standard
    1,15/1,03/1,12), les fournisseurs (sauf « l'entreprise » sur une ligne liée à la M.O.),
    vérifié/attente/annexe, hommes et jours de la M.O., les quantités des articles et de la tôle, l'en-tête de la
    M.O., les montants des postes budgétaires, les sous-traitants nommés, le contrat (réduit à {joint}).
    """
    d = copy.deepcopy(doc)
    for k in ("dossier", "titre", "projet", "client", "adresse", "type", "superficie", "date"):
        d[k] = ""
    d["revision"], d["statut"] = "R00", "brouillon"
    d["synthese"] = []
    d["taux"] = dict(TAUX_STANDARD)
    for s in d.get("sections", []):
        for l in s.get("lignes", []):
            if nature_de(l) != "budgetaire":
                l["prix"] = 0
                l["taux"] = dict(SANS_TAUX)
            l["attente"], l["verifie"], l["verifieLe"], l["annexe"] = False, False, "", False
            l["fournisseur"] = PROPRE if l.get("lien") == "mo" else ""
    mo = d.setdefault("mo", {})
    mo["entete"] = ""
    for s in mo.get("sections", []):
        s["hommes"], s["jours"] = 0, 0  # `heures` (par jour, 9) reste : c'est la journée de travail
        for g in s.get("groupes", []):
            g["fournisseur"] = ""
            for a in g.get("articles", []):
                a["qte"] = None
    tole = d.setdefault("tole", {})
    tole["projet"] = ""
    for l in tole.get("lignes", []):
        if isinstance(l.get("qte"), (int, float)) and not isinstance(l.get("qte"), bool):
            l["qte"] = None  # le texte « quantité selon tole » reste
    for b in d.get("budgets", []):
        b["budget"] = b["basse"] = b["haute"] = None
    for st in d.get("soustraitants", []):
        for k in ("entreprise", "contact", "telephone", "rbq", "note"):
            st[k] = ""
    d["contrat"] = {"joint": (d.get("contrat") or {}).get("joint") is True}
    return d


def restes_du_chantier(doc):
    """Ce qu'un document vidé ne doit plus porter : la liste des raisons (vide = propre)."""
    r = []

    def lot(titre, items):
        if items:
            r.append("%s : %s%s" % (titre, ", ".join(items[:6]), " … (%d)" % len(items) if len(items) > 6 else ""))

    lignes = [(s, l) for s in doc.get("sections") or [] for l in s.get("lignes") or []]
    # Une ligne budgétaire garde son prix et ses taux du modèle (`nature_de`) : ce ne sont pas des restes.
    lot("prix non nuls", [l.get("code") or "·" for _, l in lignes
                          if _nombre(l.get("prix")) != 0 and nature_de(l) != "budgetaire"])
    lot("taux propres à la ligne", [l.get("code") or "·" for _, l in lignes if nature_de(l) != "budgetaire"
                                    and any(v is not None for v in (l.get("taux") or {}).values())])
    # Un fournisseur n'est permis que sur la ligne liée à la M.O., qui porte l'entreprise elle-même.
    lot("fournisseurs", [l.get("code") or "·" for _, l in lignes
                         if (l.get("fournisseur") or "") not in ("", PROPRE if l.get("lien") == "mo" else "")])
    lot("vérifié / en attente / annexe", [l.get("code") or "·" for _, l in lignes
                                          if l.get("verifie") or l.get("attente") or l.get("annexe")])
    mo = doc.get("mo") or {}
    lot("hommes ou jours de M.O.", [m.get("code") or "·" for m in mo.get("sections") or []
                                    if _nombre(m.get("hommes")) or _nombre(m.get("jours"))])
    lot("fournisseurs de groupes de M.O.", [g.get("titre", "")[:30] for m in mo.get("sections") or []
                                            for g in m.get("groupes") or [] if g.get("fournisseur")])
    lot("quantités d'articles de M.O.", [a.get("produit", "")[:30] for m in mo.get("sections") or []
                                         for g in m.get("groupes") or [] for a in g.get("articles") or []
                                         if a.get("qte") not in (None, "")])
    if mo.get("entete"):
        r.append("l'en-tête de la M.O. est rempli (« %s »)" % mo["entete"][:40])
    tole = doc.get("tole") or {}
    if tole.get("projet"):
        r.append("« Projet » de la commande de tôle rempli")
    lot("quantités de tôle", [l.get("produit", "")[:25] for l in tole.get("lignes") or []
                              if isinstance(l.get("qte"), (int, float)) and not isinstance(l.get("qte"), bool)])
    lot("montants de postes budgétaires", [b.get("poste", "")[:25] for b in doc.get("budgets") or []
                                           if any(b.get(k) not in (None, "") for k in ("budget", "basse", "haute"))])
    lot("sous-traitants nommés", [st.get("metier", "")[:25] for st in doc.get("soustraitants") or []
                                  if any(st.get(k) for k in ("entreprise", "contact", "telephone", "rbq", "note"))])
    if doc.get("synthese"):
        r.append("la synthèse est remplie (%d paragraphe(s))" % len(doc["synthese"]))
    ct = doc.get("contrat")
    if isinstance(ct, dict) and set(ct) - {"joint"}:
        r.append("le contrat porte des données : %s" % ", ".join(sorted(set(ct) - {"joint"})[:8]))
    return r


def lire_modele(chemin):
    """Un JSON de `lire N --json` ({id, rev, doc}) ou un document nu."""
    with io.open(chemin, encoding="utf-8-sig") as fh:
        f = json.load(fh)
    doc = f["doc"] if isinstance(f, dict) and isinstance(f.get("doc"), dict) else f
    if not isinstance(doc, dict) or doc.get("app") != MARQUE_APP or not isinstance(doc.get("sections"), list):
        sys.exit("REFUS : %s n'est pas une soumission (marque « %s » ou sections absentes)." % (chemin, MARQUE_APP))
    return doc


def arguments_creer(s):
    s.add_argument("fichier", nargs="?", help="le gabarit vidé (JSON de `lire --json`, ou un document nu)")
    s.add_argument("--depuis", type=int, metavar="N", help="au lieu d'un fichier : la soumission n° N en ligne, vidée à la volée")
    s.add_argument("--vider", action="store_true", help="vider aussi le fichier donné (sinon il doit déjà être propre)")
    s.add_argument("--dossier", help="le numéro de dossier du chantier, par exemple 101")
    s.add_argument("--client")
    s.add_argument("--adresse")
    s.add_argument("--titre")
    s.add_argument("--projet")
    s.add_argument("--type")
    s.add_argument("--superficie")
    s.add_argument("--date", help="AAAA-MM-JJ (par défaut : aujourd'hui)")
    s.add_argument("--revision", help="R00 par défaut")
    s.add_argument("--nouvelle", action="store_true", help="même si le dossier a déjà cette révision en ligne")
    s.add_argument("--permettre-contenu", action="store_true", help="accepter un document qui porte encore des prix, des fournisseurs…")
    s.add_argument("--vers-json", metavar="FICHIER", help="écrire aussi le document prêt dans ce fichier (dossier temporaire) et s'arrêter")
    s.add_argument("--ecrire", action="store_true")


def verifier_reservation(sv, dossier):
    """Un dossier NEUF pour la base doit avoir son numéro réservé dans la base : le numéro d'un nouveau dossier vient
    toujours de la base. Un ancien dossier du disque, sous le plancher, passe. Pas de repli sur le disque : sans la
    route, un dossier neuf est refusé."""
    m = re.match(r"\s*(\d+)", dossier or "")
    if not m:
        sys.exit("REFUS : le dossier « %s » ne commence pas par son numéro (NNN)." % dossier)
    n = int(m.group(1))
    try:
        code, rep = sv.appel("GET", "/soumission/api/dossiers")
    except Exception as e:  # connexion coupée, délai dépassé…
        sys.exit("REFUS : la numérotation de la base ne répond pas (%s). Pas de repli sur le disque : un dossier neuf "
                 "attend la route." % e)
    if code != 200 or not isinstance(rep, dict):
        sys.exit("REFUS : la numérotation de la base répond %s. Pas de repli sur le disque : un dossier neuf attend la "
                 "route." % code)
    reserves = rep.get("reserves") or []
    planchers = [int(r["numero"]) for r in reserves if r.get("plancher") and str(r.get("numero", "")).isdigit()]
    plancher = max(planchers) if planchers else 0
    if n <= plancher:
        print("  (le dossier %s : un ancien dossier du disque, sous le plancher %03d ; pas de réservation à faire)"
              % (dossier, plancher))
        return
    resa = [r for r in reserves if not r.get("plancher") and str(r.get("numero", "")).isdigit() and int(r["numero"]) == n]
    if not resa:
        sys.exit("REFUS : le dossier %s n'est pas réservé dans la base. Le réserver d'abord (nouveau_projet.py creer "
                 "--reserver [--carte N], ou POST /soumission/api/dossiers/reserver) ; le prochain numéro libre est le %s."
                 % (dossier, rep.get("prochain", "?")))
    print("  (le dossier %s est réservé dans la base : %s)" % (dossier, resa[0].get("pour") or "sans libellé"))


def cmd_creer(a, sv):
    if bool(a.fichier) == bool(a.depuis):
        sys.exit("REFUS : donner UN seul modèle — un fichier JSON (le gabarit vidé) ou --depuis N.")
    if a.depuis:
        rep = sv.lire(a.depuis)
        if rep.get("supprime"):
            sys.exit("REFUS : la soumission n° %d est à la corbeille." % a.depuis)
        doc = vider_strict(rep["doc"])
        origine = "la n° %d en ligne (rév. %s), vidée à la volée" % (a.depuis, rep["rev"])
    else:
        doc = lire_modele(a.fichier)
        origine = "le fichier %s" % os.path.basename(a.fichier)
        if a.vider:
            doc, origine = vider_strict(doc), origine + ", vidé"
    # 2. l'en-tête, brouillon
    for k in ("dossier", "client", "adresse", "titre", "projet", "type", "superficie"):
        v = getattr(a, k)
        if v is not None:
            doc[k] = v.strip()
    doc["date"] = (a.date or doc.get("date") or datetime.date.today().isoformat()).strip()
    doc["revision"] = (a.revision or doc.get("revision") or "R00").strip()
    if doc.get("statut") not in (None, "", "brouillon"):
        print("  (le statut « %s » du modèle devient « brouillon »)" % doc["statut"])
    doc["statut"] = "brouillon"
    if not (doc.get("dossier") or "").strip() or not (doc.get("client") or "").strip():
        sys.exit("REFUS : le dossier (--dossier 101) et le client (--client) sont obligatoires — une soumission sans nom "
                 "s'affiche « (vide) » dans la liste.")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", doc["date"]):
        sys.exit("REFUS : la date doit s'écrire AAAA-MM-JJ (la page client la met en lettres à partir de là).")
    if not re.fullmatch(r"R\d{2,}", doc["revision"]):
        print("  ⚠️  révision « %s » : les autres s'écrivent R00, R01… (--revision)" % doc["revision"])
    # 3. rien du chantier d'origine
    restes = restes_du_chantier(doc)
    if restes and not a.permettre_contenu:
        sys.exit("REFUS : le modèle porte encore du chantier d'origine (on n'en copie jamais les prix, les taux ni les "
                 "fournisseurs) :\n    - " + "\n    - ".join(restes) +
                 "\n  → le vider (--vider, ou --depuis N), ou --permettre-contenu si c'est voulu.")
    # 4. le module de calcul de la page, hors ligne
    c = node(sv, "calculer", doc=doc)["calcul"]
    if c["valide"]:
        sys.exit("REFUS du module de calcul : %s" % c["valide"])
    nl = sum(len(s.get("lignes") or []) for s in doc["sections"])
    nm = len((doc.get("mo") or {}).get("sections") or [])
    print("  modèle : %s" % origine)
    montrer_entete(doc)
    montrer_sections(c)
    montrer_totaux(c)
    print("  contenu : %d sections, %d lignes, %d sections de M.O. (hommes et jours à saisir), taux globaux %s"
          % (len(doc["sections"]), nl, nm, doc.get("taux")))
    gardees = ["%s (%s, taux %s)" % (l.get("code") or "·", l.get("prix"), l.get("taux"))
               for s in doc["sections"] for l in s.get("lignes") or []
               if nature_de(l) == "budgetaire" and _nombre(l.get("prix")) != 0]
    if gardees:
        print("  lignes budgétaires gardées avec leur prix du modèle (comme « Nouvelle soumission ») : %s"
              % ", ".join(gardees))
    if doc.get("taux") != TAUX_STANDARD:
        print("  ⚠️  les taux globaux ne sont pas ceux de calcul.js (1,15 / 1,03 / 1,12) : %s" % doc.get("taux"))
    if a.vers_json:
        if expose(a.vers_json):
            sys.exit("REFUS : %s est dans OneDrive, dans le dossier partagé ou sous son lecteur court (dossier temporaire seulement)."
                     % a.vers_json)
        with io.open(a.vers_json, "w", encoding="utf-8") as fh:
            json.dump({"id": None, "rev": None, "doc": doc}, fh, ensure_ascii=False, indent=1)
        print("  écrit : %s (rien n'a été créé en ligne)" % a.vers_json)
        return
    # 5. une seule soumission par dossier et par révision (le serveur ne le vérifie pas)
    memes = [x for x in sv.liste() if x.get("dossier") == doc["dossier"]]
    doublon = [x for x in memes if (x.get("revision") or "") == doc["revision"]]
    if doublon and not a.nouvelle:
        sys.exit("REFUS : le dossier %s a déjà sa soumission %s en ligne (n° %s). La mettre à jour (`lire %s --json` puis "
                 "`ecrire`), ou --nouvelle pour en créer une seconde." % (doc["dossier"], doc["revision"], doublon[0]["id"],
                                                                         doublon[0]["id"]))
    for x in memes:
        if x not in doublon:
            print("  (le dossier %s a aussi la soumission n° %s, révision %s)" % (doc["dossier"], x["id"], x.get("revision")))
    corbeille = [x for x in sv.liste(corbeille=True) if x.get("dossier") == doc["dossier"]
                 and (x.get("revision") or "") == doc["revision"]]
    if corbeille:
        print("  ⚠️  la corbeille a déjà un %s %s (n° %s) : la restaurer est peut-être ce qu'il faut."
              % (doc["dossier"], doc["revision"], ", ".join(str(x["id"]) for x in corbeille)))
    if not memes and not [x for x in sv.liste(corbeille=True) if x.get("dossier") == doc["dossier"]]:
        verifier_reservation(sv, doc["dossier"])
    if not a.ecrire:
        print("\n  (simulation — rien n'a été créé ; --ecrire pour de vrai)")
        return
    # 6. le POST — une seule fois, jamais rejoué tout seul
    try:
        code, rep = sv.appel("POST", "/soumission/api/soumissions", {"doc": doc})
    except Exception as e:  # connexion coupée, délai dépassé…
        sys.exit("ÉCHEC RÉSEAU (%s). La soumission a PEUT-ÊTRE été créée : lancer `liste` AVANT de recommencer." % e)
    if code != 201:
        texte = rep if isinstance(rep, str) else json.dumps(rep, ensure_ascii=False)
        if code == 403 and re.search(r"blocked|cloudflare", texte, re.I):
            sys.exit("REFUS (403 « Blocked ») : le pare-feu devant le serveur a coupé l'envoi — pas l'application. "
                     "Un texte du document ressemble à une commande ou à du code. Ne pas insister ; chercher ce texte.")
        sys.exit("REFUS du serveur (%s) : %s" % (code, texte[:500]))
    n = rep["id"]
    verifier(sv, n, c, "créée : soumission n° %d, rev %s" % (n, rep["rev"]))
    re_lue = sv.lire(n)["doc"]
    ok = (len(re_lue["sections"]) == len(doc["sections"])
          and sum(len(s["lignes"]) for s in re_lue["sections"]) == nl
          and len((re_lue.get("mo") or {}).get("sections") or []) == nm
          and all(re_lue.get(k) == doc.get(k) for k in ("dossier", "client", "revision", "statut", "date")))
    print("  structure relue : %s" % ("conforme (sections, lignes, M.O., en-tête)" if ok else "⚠️ DIFFÉRENTE de celle envoyée"))
    print("  page : %s/soumission/#/s/%d" % (sv.url, n))
    print("  " + ecrire_vivant(sv))


def cmd_mettre_a_jour(a, sv):
    """Refuse, sans rien lire ni écrire : une soumission ne se met pas à jour depuis un classeur ; elle se travaille
    dans la base."""
    sys.exit("REFUS : une soumission ne se met pas à jour depuis un classeur Excel ; on travaille seulement dans la "
             "base. Modifiez la soumission dans la page, ou par « lire %d --json » puis « ecrire »." % a.n)


def cmd_ecrire(a, sv):
    with io.open(a.fichier, encoding="utf-8-sig") as fh:
        f = json.load(fh)
    if not isinstance(f, dict) or not isinstance(f.get("rev"), int) or "doc" not in f:
        sys.exit("Le fichier doit venir de `lire N --json` : {\"id\": …, \"rev\": …, \"doc\": …}")
    if f.get("id") not in (None, a.n):
        sys.exit("REFUS : ce fichier est celui de la soumission n° %s, pas de la n° %d." % (f.get("id"), a.n))
    rep = sv.lire(a.n)
    _, ch = fusionner(rep["doc"], f["doc"])
    avant = node(sv, "calculer", doc=rep["doc"])["calcul"]
    apres = node(sv, "calculer", doc=f["doc"])["calcul"]
    if apres["valide"]:
        sys.exit("REFUS du module de calcul : %s" % apres["valide"])
    print("  soumission n° %d : le fichier part de la rev %s, la base est à la rev %s — %d changement(s) :"
          % (a.n, f["rev"], rep["rev"], len(ch)))
    for x in ch:
        print("    " + x)
    montrer_totaux(avant, "avant")
    montrer_totaux(apres, "après")
    if f["rev"] != rep["rev"]:
        sys.exit("REFUS : la soumission a été enregistrée ailleurs depuis (rev %s → %s). Relire, refaire, réécrire."
                 % (f["rev"], rep["rev"]))
    if not ch:
        print("\n  (aucune différence — rien à écrire)")
        return
    if not a.ecrire:
        print("\n  (simulation — rien n'a été écrit ; --ecrire pour de vrai)")
        return
    ecrire_version(sv, a.n, f["rev"], f["doc"], apres)


def ecrire_version(sv, n, base, doc, attendu):
    code, rep = sv.appel("PUT", "/soumission/api/soumissions/%d" % n, {"base": base, "doc": doc})
    if code == 409:
        sys.exit("REFUS du serveur (409) : la soumission est passée à la rev %s entre la lecture et l'écriture. "
                 "Relire, refaire, réécrire." % (rep.get("rev") if isinstance(rep, dict) else "?"))
    if code == 423:
        # Jamais de nouvel essai : le Répondant fait un avenant dans la page.
        sys.exit("REFUS du serveur (423) : la soumission n° %d est FIGÉE (en attente de signature, ou signée). Ne pas "
                 "réessayer : le Répondant fait un avenant (« Modifier (avenant) », dans la page) s'il faut la changer. "
                 "Réponse : %s" % (n, rep))
    if code != 200:
        sys.exit("REFUS du serveur (%s) : %s" % (code, rep))
    verifier(sv, n, attendu, "écrite : soumission n° %d, rev %s → %s" % (n, base, rep["rev"]))
    print("  " + ecrire_vivant(sv))


def verifier(sv, n, attendu, message):
    """Relit la soumission et refait le calcul : les totaux doivent être ceux qu'on a envoyés."""
    rep = sv.lire(n)
    c = node(sv, "calculer", doc=rep["doc"])["calcul"]
    ok = all(abs(c["totaux"][k] - attendu["totaux"][k]) < 0.005 for k in ("prix", "vente", "profit"))
    print("\n  %s — relue : %s" % (message, "totaux conformes" if ok else "⚠️ TOTAUX DIFFÉRENTS"))
    montrer_totaux(c)
    if not ok:
        sys.exit(1)


def cmd_vivant(a, sv):
    print(bloc_vivant(sv))
    print("\n  " + ecrire_vivant(sv, ecrire=a.ecrire))


def main():
    p = argparse.ArgumentParser(description="Les soumissions client dans la base de %s." % entreprise.NOM)
    p.add_argument("--url", help="le serveur (par défaut %s ; un serveur d'essai : http://127.0.0.1:PORT)" % SITE)
    sub = p.add_subparsers(dest="commande", required=True)
    s = sub.add_parser("liste", help="les soumissions en ligne")
    s.add_argument("--corbeille", action="store_true")
    s = sub.add_parser("lire", help="le détail d'une soumission")
    s.add_argument("n", type=int)
    s.add_argument("--json", help="écrire aussi {id, rev, doc} dans ce fichier (dossier temporaire)")
    s = sub.add_parser("importer", help="créer une soumission depuis le classeur Excel du chantier")
    s.add_argument("classeur")
    s.add_argument("--ecrire", action="store_true")
    s.add_argument("--nouvelle", action="store_true", help="même si le dossier a déjà cette révision en ligne")
    s = sub.add_parser("creer", help="créer une NOUVELLE soumission depuis un JSON vidé (le gabarit) ou depuis la n° N vidée")
    arguments_creer(s)
    s = sub.add_parser("mettre-a-jour", help="refuse : on travaille seulement dans la base (la page, ou lire --json puis ecrire)")
    s.add_argument("n", type=int)
    s.add_argument("classeur")
    s.add_argument("--ecrire", action="store_true")
    s.add_argument("--autre-dossier", action="store_true")
    s = sub.add_parser("ecrire", help="écrire un JSON tiré de `lire --json` et modifié à la main")
    s.add_argument("n", type=int)
    s.add_argument("fichier")
    s.add_argument("--ecrire", action="store_true")
    s = sub.add_parser("vivant", help="le bloc des soumissions du fichier vivant")
    s.add_argument("--ecrire", action="store_true")
    a = p.parse_args()
    url = adresse_courante(a.url)
    sv = Serveur(url)
    if not sv.production:
        print("  serveur : %s" % sv.url)
    {"liste": cmd_liste, "lire": cmd_lire, "importer": cmd_importer, "creer": cmd_creer, "mettre-a-jour": cmd_mettre_a_jour,
     "ecrire": cmd_ecrire, "vivant": cmd_vivant}[a.commande](a, sv)


if __name__ == "__main__":
    main()
