# -*- coding: utf-8 -*-
"""
calendrier_en_ligne.py — les données du calendrier d'Entrepreneur Général, lues et écrites par le serveur.

    python scripts/calendrier_en_ligne.py lire                               # résumé : rev, événements
    python scripts/calendrier_en_ligne.py lire --json C:\\...\\cal.json     # les données, pour les modifier
    python scripts/calendrier_en_ligne.py ecrire C:\\...\\cal.json          # simulation : ce qui changerait
    python scripts/calendrier_en_ligne.py ecrire C:\\...\\cal.json --ecrire # pour de vrai

LE GESTE, pour une demande d'une personne du bureau :
  1. `lire --json F` — le fichier porte les données ET la révision de départ ;
  2. modifier F (le bloc `donnees`, champs t, h, ou, type, lieu, eq ; mettre
     `maj` à la date du jour ; ajouter une ligne à `historique`) ;
  3. `ecrire F` (simulation), relire ce qui change, puis `ecrire F --ecrire`.
     Si la révision a bougé depuis `lire` — quelqu'un a enregistré depuis la
     page —, REFUS : relire, refaire, réécrire. Personne ne perd son travail :
     les pages ouvertes voient la nouvelle révision en moins d'une minute
     (« Le calendrier a été modifié ailleurs »).

LA VOIE : le serveur lui-même — `GET /api/calendrier?donnees=1` pour lire, `POST /api/calendrier` pour écrire. Le
serveur fait l'écriture dans PostgreSQL, avec son contrôle de révision (409) et son historique de 60 versions. Pas de
ROLLBACK possible : --essai n'est qu'une simulation.

L'ACCÈS : le serveur exige une connexion. Le jeton d'Eve (EG_JETON), en Bearer, lu par scripts/acces_base.py dans
acces_base.env — la seule source, jamais affichée. Sans lui, l'outil s'arrête sur un 401 ou sur la redirection vers la
page de connexion (refusée : le jeton ne suit jamais une redirection). Ne pas insister : chaque refus compte parmi les
essais qui bloquent l'adresse du bureau (429).

Ces données — noms, adresses, montants — ne vont jamais dans un fichier du dossier partagé : leur place est la base.
Le fichier de `lire --json` se pose hors OneDrive et hors du dossier partagé : le dossier temporaire.
"""
import argparse
import datetime
import io
import json
import os
import sys
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# acces_base : le jeton d'Eve (acces_base.env, la seule source) et l'ouvreur sans redirection.
import acces_base as ACCES  # noqa: E402
import chemins  # noqa: E402
import entreprise  # noqa: E402

SITE = ACCES.site()  # l'adresse du profil ; en essai (EG_SITE, acces_base.py), le serveur d'essai de ce poste


# ------------------------------------------------------------ le serveur
def entetes():
    """Les en-têtes d'une requête : le jeton d'Eve, en Bearer. Le nom de l'entreprise passe en ASCII : un en-tête HTTP
    ne porte pas n'importe quel caractère."""
    h = {"Accept": "application/json, text/html", "Cache-Control": "no-cache",
         "User-Agent": "calendrier_en_ligne.py (%s)" % entreprise.sans_accent(entreprise.NOM_COURT)}
    jeton = ACCES.jeton()
    if jeton:
        h["Authorization"] = "Bearer " + jeton
    return h


def http(methode, chemin, corps=None):
    """(statut, texte) d'une requête au serveur, au jeton d'Eve. 90 s de patience : une première requête peut tarder.
    Une redirection (la page de connexion), un 401 ou un 429 arrêtent le script."""
    donnees = json.dumps(corps, ensure_ascii=False).encode("utf-8") if corps is not None else None
    h = entetes()
    if donnees is not None:
        h["Content-Type"] = "application/json"
    req = urllib.request.Request(SITE + chemin, data=donnees, headers=h, method=methode)
    try:
        with ACCES.OUVREUR.open(req, timeout=90) as r:
            return r.status, r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        texte = e.read().decode("utf-8", "replace")
        if 300 <= e.code < 400:
            sys.exit("%d : le serveur renvoie vers sa page de connexion (redirection refusée : le jeton ne suit jamais "
                     "une redirection) — le jeton d'Eve manque : python scripts/acces_base.py --verifier" % e.code)
        if e.code == 401:
            sys.exit("401 : accès refusé — le jeton d'Eve (acces_base.env) est inconnu ou révoqué : en créer un dans "
                     "Entrepreneur Général (« Mon entreprise » → « Adjointe ») et le remplacer dans ce fichier ; "
                     "python scripts/acces_base.py --verifier. Ne pas insister : les refus comptent pour le 429.")
        if e.code == 429:
            sys.exit("429 : trop d'essais de mot de passe depuis ce poste — attendre 15 minutes")
        return e.code, texte


def lire_api():
    """(révision, données) du calendrier : `GET /api/calendrier?donnees=1`. La page /calendrier ne se lit pas d'ici (la
    connexion est exigée) ; cette route, elle, ouvre au jeton d'Eve.
    """
    statut, texte = http("GET", "/api/calendrier?donnees=1")
    if statut != 200:
        sys.exit("le calendrier en ligne répond %d : %s" % (statut, texte[:200]))
    try:
        rep = json.loads(texte)
        rev, donnees = rep["rev"], rep["donnees"]
    except (ValueError, KeyError, TypeError):
        sys.exit("réponse du calendrier méconnaissable : ni révision, ni données")
    if not isinstance(rev, int) or not isinstance(donnees, dict):
        sys.exit("réponse du calendrier méconnaissable : une révision entière et un objet de données sont attendus")
    return rev, donnees


def ecrire_api(base, donnees):
    statut, texte = http("POST", "/api/calendrier", {"base": base, "donnees": donnees})
    try:
        rev = json.loads(texte).get("rev")
    except ValueError:
        rev = None
    if statut == 200:
        return True, rev
    if statut == 409:
        return False, rev
    sys.exit("le serveur refuse l'écriture (%d) : %s" % (statut, texte[:200]))


# ------------------------------------------------------------- les écarts
def resume(d):
    ev = d.get("evenements", {})
    auj = datetime.date.today().isoformat()
    return ("maj %s · %d jours · %d événements, dont %d à venir · %d à placer ouverts · %d notes"
            % (d.get("maj"), len(ev), sum(len(v) for v in ev.values()),
               sum(len(v) for j, v in ev.items() if j >= auj),
               sum(1 for x in d.get("aPlacer", []) if isinstance(x, dict) and not x.get("fait")),
               len(d.get("notes", []))))


def canon(x):
    return json.dumps(x, sort_keys=True, ensure_ascii=False)


def ecarts(avant, apres):
    """Les jours et les clés qui changent — ce qu'on relit avant d'écrire."""
    lignes = []
    ea, eb = avant.get("evenements", {}), apres.get("evenements", {})
    for jour in sorted(set(ea) | set(eb)):
        a = sorted(canon(x) for x in ea.get(jour, []))
        b = sorted(canon(x) for x in eb.get(jour, []))
        for x in sorted(set(a) - set(b)):
            lignes.append("  - %s  %s" % (jour, str(json.loads(x).get("t", x))[:90]))
        for x in sorted(set(b) - set(a)):
            lignes.append("  + %s  %s" % (jour, str(json.loads(x).get("t", x))[:90]))
    for k in sorted((set(avant) | set(apres)) - {"evenements"}):
        if canon(avant.get(k)) != canon(apres.get(k)):
            lignes.append("  ~ %s" % k)
    return lignes


# --------------------------------------------------------------- commandes
def lire(a):
    return lire_api()


def cmd_lire(a):
    rev, doc = lire(a)
    print("  Calendrier en ligne — rev %d" % rev)
    print("  " + resume(doc))
    if a.json:
        chemin = os.path.abspath(a.json)
        with io.open(chemin, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"rev": rev, "donnees": doc}, fh, ensure_ascii=False, indent=1)
        print("  Données écrites dans %s (rev de départ : %d)." % (chemin, rev))
        if expose(chemin):
            print("  ⚠️  Ce fichier est dans OneDrive ou dans le dossier partagé : le déplacer.")


def expose(chemin):
    """Vrai si le fichier est sous une racine OneDrive ou dans le dossier partagé de l'entreprise : des données de
    chantier n'y vont pas."""
    bas = os.path.abspath(chemin).lower()
    racines = [os.environ.get(k) for k in ("OneDrive", "OneDriveCommercial", "OneDriveConsumer")] + [chemins.GENERAL]
    racines = [os.path.abspath(r).lower() for r in racines if r]
    return any(bas.startswith(r.rstrip("\\") + "\\") for r in racines)


def ecrire_version(a, base, donnees, motif):
    if not isinstance(donnees, dict) or not isinstance(donnees.get("evenements"), dict):
        sys.exit("données illisibles : un objet avec « evenements » est attendu")
    rev, doc = lire_api()
    if base != rev:
        sys.exit("REFUS : le calendrier est à la rev %d, ce fichier part de la rev %d. "
                 "Quelqu'un a enregistré entre-temps : relire, refaire, réécrire." % (rev, base))
    changes = ecarts(doc, donnees)
    print("  %s — rev %d → %d" % (motif, rev, rev + 1))
    print("  avant : " + resume(doc))
    print("  après : " + resume(donnees))
    print("\n".join(changes) if changes else "  (aucune différence — rien à écrire)")
    if not changes or not a.ecrire:  # --essai : une simulation, comme sans option
        if changes:
            print("\n  (simulation — rien n'a été écrit ; --ecrire pour de vrai)")
        return
    ok, nouvelle = ecrire_api(base, donnees)
    if not ok:
        sys.exit("REFUS du serveur (409) : le calendrier est passé à la rev %s "
                 "entre la lecture et l'écriture. Relire, refaire, réécrire." % nouvelle)
    print("\n  Écrit par le serveur : le calendrier est à la rev %s." % nouvelle)


def cmd_ecrire(a):
    with io.open(a.fichier, encoding="utf-8") as fh:
        f = json.load(fh)
    if not isinstance(f, dict) or not isinstance(f.get("rev"), int) or "donnees" not in f:
        sys.exit("le fichier doit venir de `lire --json` : {\"rev\": …, \"donnees\": …}")
    ecrire_version(a, f["rev"], f["donnees"], "Écriture de %s" % os.path.basename(a.fichier))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    p = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    p.add_argument("--voie", choices=["api"], default="api",
                   help="par le serveur, la seule voie — AVANT la sous-commande")
    s = p.add_subparsers(dest="cmd", required=True)
    sp = s.add_parser("lire", help="résumé ; --json FICHIER pour les données et la rev")
    sp.add_argument("--json", metavar="FICHIER", default=None,
                    help="écrire {rev, donnees} dans ce fichier (hors OneDrive, hors du dossier partagé)")
    sp.set_defaults(fn=cmd_lire)
    sp = s.add_parser("ecrire", help="écrire un fichier de `lire --json` modifié")
    sp.add_argument("fichier")
    g = sp.add_mutually_exclusive_group()
    g.add_argument("--essai", action="store_true", help="une simulation, comme sans option")
    g.add_argument("--ecrire", action="store_true", help="écrire pour de vrai")
    sp.set_defaults(fn=cmd_ecrire)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
