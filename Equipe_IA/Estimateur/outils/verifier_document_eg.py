# Lecture SEULE, en ligne : un document du Métré d'Entrepreneur Général est-il prêt à recevoir un métré ?
#
#   python -B -X utf8 outils/verifier_document_eg.py <document_id> [<sha256 attendu>] [--json]   (depuis le dossier
#   de Mathieu)
#
# Ce qu'il vérifie, comme l'import (POST /metre/api/metre/documents/<id>/import) le vérifiera à la fin :
#   - le document existe (sinon 404) ;
#   - il a son PDF, dont il calcule le sha256 (et le compare à celui attendu, s'il est donné) ;
#   - il n'a ni mesure, ni calque, ni groupe (les calibrations sont permises : elles sont dites, sans bloquer).
# Des GET seulement, au jeton d'Eve qu'acces_base.py lit lui-même : le jeton ne s'affiche jamais, et rien n'est
# écrit dans la base. Code de sortie : 0 si le document est prêt, 1 sinon, 2 pour une erreur (réseau, 429, réponse
# inattendue).
import hashlib
import json
import os
import sys
import urllib.error
import urllib.request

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
args = [a for a in sys.argv[1:] if not a.startswith("--")]
EN_JSON = "--json" in sys.argv
if not args or not args[0].isdigit():
    sys.exit("usage : verifier_document_eg.py <document_id> [<sha256 attendu>] [--json]")
DOC = int(args[0])
ATTENDU = args[1].strip().lower() if len(args) > 1 else ""
if ATTENDU and (len(ATTENDU) != 64 or any(c not in "0123456789abcdef" for c in ATTENDU)):
    sys.exit("le sha256 attendu : 64 chiffres hexadécimaux")


class SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):  # une redirection renverrait l'en-tête Authorization ailleurs
        return None


OUVREUR = urllib.request.build_opener(SansRedirection)
cle = acces_base.jeton()
cle = cle[0] if isinstance(cle, tuple) else cle
if not (isinstance(cle, str) and cle.startswith("eg_")):
    sys.exit("jeton d'Eve introuvable ou de forme inattendue (rien n'est affiché)")
ENTETES = {"Authorization": "Bearer " + cle, "User-Agent": "verifier_document_eg.py (Estimateur)"}
del cle


def get(route, brut=False):
    """(statut, contenu) : le JSON lu, ou les octets (brut) ; une erreur HTTP rend son statut et son texte."""
    h = dict(ENTETES, Accept="application/pdf" if brut else "application/json")
    req = urllib.request.Request(SITE + route, headers=h, method="GET")
    try:
        with OUVREUR.open(req, timeout=120) as r:
            corps = r.read()
            return r.status, corps if brut else json.loads(corps.decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 429:
            print("429 : trop d'essais. Attendre 15 minutes, sans réessayer.", file=sys.stderr)
            sys.exit(2)
        return e.code, e.read().decode("utf-8", "replace")[:300]
    except (urllib.error.URLError, TimeoutError) as e:
        print("le serveur ne répond pas :", e, file=sys.stderr)
        sys.exit(2)


def liste(v, *cles):
    """Une liste, qu'elle vienne nue ou sous l'une des clés (`items`, `measurements`, …)."""
    if isinstance(v, list):
        return v
    if isinstance(v, dict):
        for k in cles + ("items",):
            if isinstance(v.get(k), list):
                return v[k]
    return None


rapport = {"document": DOC, "pret": False, "raisons": [], "avertissements": []}
s, d = get(f"/metre/api/metre/documents/{DOC}")
if s == 404:
    rapport["raisons"].append("le document n'existe pas (404)")
elif s != 200 or not isinstance(d, dict):
    print(f"le document : réponse {s} inattendue : {d}", file=sys.stderr)
    sys.exit(2)
else:
    rapport.update(projet=d.get("project_id"), nom=d.get("original_filename") or d.get("filename"),
                   pages=d.get("page_count"), octets=d.get("file_size_bytes"), televerse=d.get("uploaded_at"))
    # Le PDF lui-même, et son empreinte.
    if d.get("has_file_data") is False:
        rapport["raisons"].append("le document n'a pas de PDF")
    else:
        s, pdf = get(f"/metre/api/metre/documents/{DOC}/file", brut=True)
        if s != 200 or not isinstance(pdf, bytes) or not pdf.startswith(b"%PDF-"):
            rapport["raisons"].append(f"le PDF ne se lit pas (réponse {s})")
        else:
            rapport["sha256"] = hashlib.sha256(pdf).hexdigest()
            if ATTENDU:
                rapport["sha256_egal"] = rapport["sha256"] == ATTENDU
                if not rapport["sha256_egal"]:
                    rapport["raisons"].append("le sha256 du PDF n'est pas celui attendu (l'import refuserait : 409)")
    # Vide ? Les mesures, les calques et les groupes (l'import refuse un document qui en a : 409).
    for nom, route, cles in (("mesures", "measurements", ("measurements",)), ("calques", "layers", ("layers",)),
                             ("groupes", "layer-groups", ("groups", "layer_groups")),
                             ("calibrations", "calibrations", ("calibrations",))):
        s, v = get(f"/metre/api/metre/documents/{DOC}/{route}")
        l = liste(v, *cles) if s == 200 else None
        if l is None:
            print(f"{nom} : réponse {s} inattendue : {str(v)[:200]}", file=sys.stderr)
            sys.exit(2)
        rapport[nom] = len(l)
        if nom == "calibrations":
            if l:
                rapport["avertissements"].append(f"{len(l)} calibration(s) déjà posée(s) : permis, l'import les met à jour")
        elif l:
            rapport["raisons"].append(f"{len(l)} {nom} déjà dans le document (l'import refuserait : 409)")
    rapport["pret"] = not rapport["raisons"]

if EN_JSON:
    print(json.dumps(rapport, ensure_ascii=False, indent=1))
else:
    print(f"Document nº {DOC} : {'PRÊT pour un métré et son import' if rapport['pret'] else 'PAS PRÊT'}")
    for k in ("projet", "nom", "pages", "octets", "televerse", "sha256", "sha256_egal", "mesures", "calques", "groupes",
              "calibrations"):
        if k in rapport:
            print(f"  {k} : {rapport[k]}")
    for r in rapport["raisons"]:
        print("  ✗", r)
    for a in rapport["avertissements"]:
        print("  ·", a)
sys.exit(0 if rapport["pret"] else 1)
