#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""acces_base.py — le jeton d'Eve : l'accès des scripts à la base de l'entreprise, dans Entrepreneur Général.

    python scripts/acces_base.py --verifier     # le jeton est-il là, de la bonne forme, et la base répond-elle ? Rien d'écrit.
    python scripts/acces_base.py --jeton-mcp    # pour Adjointe.bat seulement : passe le jeton à Claude Code (serveur MCP), jamais à l'écran.

Le jeton vit dans `Equipe_IA\\acces_base.env` (la ligne `EG_JETON=…`) : la SEULE source. Tous les postes le lisent là ;
aucun n'en garde une copie. Il se crée dans Entrepreneur Général (« Mon entreprise » → « Adjointe » → « Créer un
jeton ») ; un jeton perdu ou révoqué se remplace dans CE fichier, et nulle part ailleurs. Une séance lancée avant le
changement garde l'ancien jeton dans EG_JETON : la relancer (Adjointe.bat).

Ne jamais afficher son contenu (ni `type`, ni une recherche qui en sortirait la ligne), ne le recopier dans aucun autre
fichier, et révoquer le jeton dans Entrepreneur Général s'il a pu sortir.

L'ordre de lecture : la variable d'environnement EG_JETON (un essai ponctuel), sinon le fichier. Un jeton qui n'a pas
la forme « eg_ » + 43 caractères ne part jamais : chaque jeton refusé par le serveur compte parmi les essais qui
bloquent l'adresse du bureau (429). Le dossier partagé arrêté, le fichier peut être illisible : il n'y a alors pas de
jeton, et rien n'est tenté.

L'adresse visée est celle du profil de l'entreprise (`profil_entreprise.json`, « logiciel », « adresse »).
- Pour un essai seulement, EG_SITE peut viser un serveur d'essai de CE poste (http://127.0.0.1:PORT ou
  http://localhost:PORT ; toute autre adresse est refusée, le script s'arrête), et le jeton est alors EG_JETON_ESSAI,
  celui de l'entreprise d'essai : le jeton de l'entreprise ne part jamais vers une autre adresse que la sienne.
- site() donne l'adresse visée, en_essai() dit si c'est l'essai ; SITE est site() au chargement. Un script qui écrit
  l'adresse en dur viserait la vraie base avec le jeton d'essai : 401, rien d'écrit, mais un essai refusé de plus pour
  l'adresse du bureau. N'utiliser que site() (ou SITE d'ici).
- ⚠️ Aucune redirection n'est suivie (OUVREUR) : elle renverrait le jeton à l'adresse de destination.
"""
import io
import json
import os
import re
import sys
import urllib.error
import urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import entreprise  # noqa: E402

RACINE = os.path.dirname(ICI)  # le dossier Equipe_IA
FICHIER = os.path.join(RACINE, "acces_base.env")
PRODUCTION = entreprise.SITE   # l'adresse de l'entreprise dans le logiciel (profil de l'entreprise)
VARIABLE = "EG_JETON"
VARIABLE_SITE = "EG_SITE"
VARIABLE_ESSAI = "EG_JETON_ESSAI"  # le jeton de l'entreprise d'essai ; jamais celui de l'entreprise
LOCALE = re.compile(r"https?://(?:127\.0\.0\.1|localhost)(?::\d{1,5})?\Z")
FORME = re.compile(r"eg_[A-Za-z0-9_-]{43}\Z")


def site():
    """L'adresse d'Entrepreneur Général visée : celle du profil, sauf si EG_SITE vise un serveur d'essai de CE poste
    (http://127.0.0.1:PORT ou http://localhost:PORT). Toute autre adresse arrête le script : aucun jeton n'y partira.
    """
    v = os.environ.get(VARIABLE_SITE, "").strip().rstrip("/")
    if not v or v == PRODUCTION:
        return PRODUCTION
    if LOCALE.match(v):
        return v
    sys.exit("refus : %s vise « %s » ; seuls l'adresse du profil de l'entreprise et un serveur d'essai de ce poste "
             "(http://127.0.0.1:PORT ou http://localhost:PORT) sont permis" % (VARIABLE_SITE, v))


def en_essai():
    """Vrai si EG_SITE vise un serveur d'essai de ce poste (jamais la vraie base)."""
    return site() != PRODUCTION


SITE = site()  # l'adresse visée au chargement (les scripts qui lisent SITE la suivent)


class _SansRedirection(urllib.request.HTTPRedirectHandler):
    """⚠️ Aucune redirection : urllib renverrait l'en-tête Authorization — le jeton — à l'adresse de destination, quelle
    qu'elle soit. Une redirection devient une erreur (HTTPError 3xx).
    """

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OUVREUR = urllib.request.build_opener(_SansRedirection)


def lire_fichier():
    """La valeur de EG_JETON dans le fichier partagé, ou « » (fichier absent, dossier partagé arrêté, ligne absente)."""
    try:
        with io.open(FICHIER, encoding="utf-8-sig") as fh:
            for ligne in fh.read().splitlines():
                if ligne.lstrip().startswith("#") or "=" not in ligne:
                    continue
                nom, _, valeur = ligne.partition("=")
                if nom.strip() in (VARIABLE, "export " + VARIABLE):
                    return valeur.strip().strip("\"'")
    except OSError:
        pass
    return ""


def jeton():
    """Le jeton du site visé, ou « » s'il manque ou n'a pas la forme d'un jeton : rien n'est alors tenté. Il ne
    s'affiche jamais.
    - Sans EG_SITE : le jeton d'Eve — la variable EG_JETON, sinon le fichier partagé.
    - En essai (EG_SITE) : EG_JETON_ESSAI seulement, et jamais s'il égale le jeton de l'entreprise : celui-ci ne part
      jamais vers une autre adresse que la sienne.
    """
    if en_essai():
        valeur = os.environ.get(VARIABLE_ESSAI, "").strip()
        if not FORME.match(valeur) or valeur in (os.environ.get(VARIABLE, "").strip(), lire_fichier()):
            return ""
        return valeur
    valeur = os.environ.get(VARIABLE, "").strip() or lire_fichier()
    return valeur if FORME.match(valeur) else ""


def essayer(j):
    """(code, révision) : 200 et la révision du calendrier si le jeton ouvre la base ; sinon le code HTTP et rien, ou 0 et
    le motif si la base ne répond pas. Une lecture légère, rien d'écrit.
    """
    req = urllib.request.Request(site() + "/api/calendrier", headers={"Authorization": "Bearer " + j,
                                                                      "Accept": "application/json"})
    try:
        with OUVREUR.open(req, timeout=60) as r:
            return 200, json.loads(r.read().decode("utf-8")).get("rev")
    except urllib.error.HTTPError as e:
        return e.code, None
    except (urllib.error.URLError, OSError, ValueError) as e:
        return 0, str(e)


def verifier():
    """Le jeton ouvre-t-il la base ? Une lecture légère (la révision du calendrier), jamais affiché. Un seul essai :
    chaque jeton refusé compte parmi les essais qui bloquent l'adresse du bureau."""
    if en_essai():
        print("SITE D'ESSAI : %s" % site())
        j = jeton()
        if not j:
            print("!! Aucun jeton d'essai utilisable : %s est absent, de mauvaise forme, ou égal au jeton de "
                  "l'entreprise (refusé)" % VARIABLE_ESSAI)
            return 1
        origine = "la variable %s" % VARIABLE_ESSAI
    else:
        j = jeton()
        origine = "la variable %s" % VARIABLE if os.environ.get(VARIABLE, "").strip() else "acces_base.env"
        if not j:
            print("!! Aucun jeton d'Eve utilisable : acces_base.env est absent, illisible (le dossier partagé est-il en "
                  "marche ?) ou sa ligne %s n'a pas la forme « eg_ » + 43 caractères. Voir acces_base.env.exemple."
                  % VARIABLE)
            return 1
    code, info = essayer(j)
    if code == 200:
        print("jeton   : présent, de la bonne forme (%s ; jamais affiché)" % origine)
        print("la base : %s — le calendrier est à la révision %s" % (site(), info))
        return 0
    if code == 401:
        print("!! La base répond 401 : jeton inconnu ou révoqué (%s) — en créer un dans Entrepreneur Général "
              "(« Mon entreprise » → « Adjointe ») et le poser dans acces_base.env" % origine)
    elif 300 <= code < 400:
        print("!! La base répond %d : redirection refusée, la connexion est exigée" % code)
    elif code == 0:
        print("!! La base ne répond pas : %s" % info)
    else:
        print("!! La base répond %d" % code)
    return 1


if __name__ == "__main__":
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1:] == ["--jeton-mcp"]:
        # Pour Adjointe.bat, qui capture la sortie et la pose dans EG_JETON, le temps de la séance (le serveur MCP du
        # .mcp.json la lit là). Dans une console, le jeton s'afficherait : refusé.
        if sys.stdout.isatty():
            sys.exit("Le jeton ne s'affiche pas : --jeton-mcp sert à Adjointe.bat, qui le passe à Claude Code.")
        j = jeton()
        if j:
            print(j)
        sys.exit(0)
    sys.exit(verifier() if sys.argv[1:] == ["--verifier"] else
             print("Usage : python scripts/acces_base.py --verifier") or 2)
