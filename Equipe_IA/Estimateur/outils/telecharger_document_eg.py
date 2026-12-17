# Lecture SEULE, en ligne : copie le PDF d'un document du Métré d'Entrepreneur Général dans le dossier de travail d'un
# métré, à l'octet près, quand Clara a désigné ce PDF comme plan de référence. Sur le modèle de verifier_document_eg.py.
#
#   python -B -X utf8 outils/telecharger_document_eg.py <document_id> <sha256 attendu> <fichier de sortie>   (depuis le
#   dossier de Mathieu)
#
# - Un GET seulement (/metre/api/metre/documents/<id>/file), au jeton d'Eve qu'acces_base.py lit lui-même : le
#   jeton ne s'affiche jamais, aucune redirection n'est suivie, et rien n'est écrit dans la base.
# - Le sha256 attendu est OBLIGATOIRE : si les octets reçus ne le donnent pas, rien n'est écrit (code 1).
# - La sortie va sous C:\Dev\Metres\ seulement (hors de OneDrive et de « Dossier Clients ») ; un fichier déjà là n'est
#   jamais écrasé : s'il a déjà le bon sha256, rien ne change (code 0) ; sinon, refus (code 1).
# Code de sortie : 0 la copie est là et juste ; 1 refusé (sha256, chemin, fichier existant) ; 2 une erreur (réseau, 429,
# réponse inattendue).
import hashlib
import os
import sys
import urllib.error
import urllib.request

sys.dont_write_bytecode = True
# Equipe_IA\scripts (acces_base.py, entreprise.py) : deux niveaux au-dessus de ce fichier
# (Equipe_IA\Estimateur\outils\x.py), jamais d'après le dossier courant.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))
import acces_base  # noqa: E402

if hasattr(acces_base, "site"):
    SITE = acces_base.site()
else:  # l'adresse du logiciel, au profil de l'entreprise : jamais en dur
    import entreprise  # noqa: E402
    SITE = entreprise.SITE
if getattr(acces_base, "en_essai", lambda: False)():
    print("SITE D'ESSAI : " + SITE, file=sys.stderr)
if len(sys.argv) != 4 or not sys.argv[1].isdigit():
    sys.exit("usage : telecharger_document_eg.py <document_id> <sha256 attendu> <fichier de sortie>")
DOC = int(sys.argv[1])
ATTENDU = sys.argv[2].strip().lower()
if len(ATTENDU) != 64 or any(c not in "0123456789abcdef" for c in ATTENDU):
    sys.exit("le sha256 attendu : 64 chiffres hexadécimaux")
SORTIE = os.path.abspath(sys.argv[3])
if not os.path.normcase(SORTIE).startswith(os.path.normcase("C:\\Dev\\Metres\\")):
    print("refusé : la sortie doit être sous C:\\Dev\\Metres\\ (hors de OneDrive et de « Dossier Clients »)")
    sys.exit(1)


def sha(octets):
    return hashlib.sha256(octets).hexdigest()


if os.path.exists(SORTIE):
    deja = sha(open(SORTIE, "rb").read())
    if deja == ATTENDU:
        print("déjà là, au bon sha256 :", SORTIE)
        sys.exit(0)
    print("refusé : un autre fichier est déjà là (sha256", deja[:16] + "…) ; rien n'est écrasé")
    sys.exit(1)


class SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):  # une redirection renverrait l'en-tête Authorization ailleurs
        return None


OUVREUR = urllib.request.build_opener(SansRedirection)
cle = acces_base.jeton()
cle = cle[0] if isinstance(cle, tuple) else cle
if not (isinstance(cle, str) and cle.startswith("eg_")):
    sys.exit("jeton d'Eve introuvable ou de forme inattendue (rien n'est affiché)")
ENTETES = {"Authorization": "Bearer " + cle, "User-Agent": "telecharger_document_eg.py (Estimateur)",
           "Accept": "application/pdf"}
del cle

req = urllib.request.Request(SITE + f"/metre/api/metre/documents/{DOC}/file", headers=ENTETES, method="GET")
try:
    with OUVREUR.open(req, timeout=180) as r:
        statut, octets = r.status, r.read()
except urllib.error.HTTPError as e:
    if e.code == 429:
        print("429 : trop d'essais. Attendre 15 minutes, sans réessayer.", file=sys.stderr)
    else:
        print("HTTP", e.code, ":", e.read().decode("utf-8", "replace")[:200], file=sys.stderr)
    sys.exit(2)
except (urllib.error.URLError, TimeoutError) as e:
    print("le serveur ne répond pas :", e, file=sys.stderr)
    sys.exit(2)

if statut != 200 or not octets.startswith(b"%PDF"):
    print("réponse inattendue : statut", statut, ", début", octets[:8], file=sys.stderr)
    sys.exit(2)
recu = sha(octets)
if recu != ATTENDU:
    print("refusé : le sha256 reçu", recu[:16] + "… n'est pas celui attendu", ATTENDU[:16] + "… ; rien n'est écrit")
    sys.exit(1)
os.makedirs(os.path.dirname(SORTIE), exist_ok=True)
temp = SORTIE + ".partiel"
with open(temp, "wb") as f:
    f.write(octets)
os.replace(temp, SORTIE)
print("copié :", SORTIE, "|", len(octets), "octets | sha256", recu)
sys.exit(0)
