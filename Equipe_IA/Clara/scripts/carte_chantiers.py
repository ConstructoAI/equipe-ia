"""La carte « chantiers » du tableau de bord (la Clara du poste qui mène ; qui_fait_quoi.md, § 2) : lire, puis écrire.
  lire  <sortie.json>            GET /qr/api/tableau/notes/chantiers, la réponse entière écrite dans <sortie.json>
  ecrire <corps.json> [--ecrire] PUT du corps JSON (sans --ecrire : simulation), puis relecture et comparaison
Le jeton se lit par acces_base.jeton() et ne s'affiche jamais ; aucune redirection n'est suivie."""
import http.client
import json
import sys
import urllib.parse

import os  # noqa: E402
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.append(ICI)
import chemins_clara as chemins  # noqa: E402 — Equipe_IA\scripts et Dossier Clients, trouvés depuis ce script
sys.path.insert(0, chemins.scripts_communs(ICI))
import acces_base  # noqa: E402

CHEMIN = "/qr/api/tableau/notes/chantiers"


def appel(methode, corps=None):
    site = acces_base.site()
    assert site == acces_base.PRODUCTION, "la production seulement"
    j = acces_base.jeton()
    assert j, "aucun jeton"
    u = urllib.parse.urlsplit(site)
    c = http.client.HTTPSConnection(u.hostname, timeout=30)
    h = {"Authorization": "Bearer " + j, "Accept": "application/json"}
    data = None
    if corps is not None:
        data = json.dumps(corps, ensure_ascii=False).encode("utf-8")
        h["Content-Type"] = "application/json; charset=utf-8"
    c.request(methode, CHEMIN, body=data, headers=h)
    r = c.getresponse()
    brut = r.read().decode("utf-8", "replace")
    if 300 <= r.status < 400:
        sys.exit("redirection refusée (%d)" % r.status)
    return r.status, brut


if __name__ == "__main__":
    if len(sys.argv) < 3 or sys.argv[1] not in ("lire", "ecrire"):
        sys.exit(__doc__)
    if sys.argv[1] == "lire":
        st, brut = appel("GET")
        print("GET", st, len(brut), "car.")
        open(sys.argv[2], "w", encoding="utf-8").write(brut)
    elif sys.argv[1] == "ecrire":
        corps = json.load(open(sys.argv[2], encoding="utf-8"))
        print("corps :", len(json.dumps(corps, ensure_ascii=False)), "car. ; clés :", sorted(corps))
        if "--ecrire" not in sys.argv:
            print("(simulation : rien d'écrit)")
            sys.exit(0)
        st, brut = appel("PUT", corps)
        print("PUT", st, brut[:200])
        st2, brut2 = appel("GET")
        lu = json.loads(brut2)
        print("relu", st2, "| texte identique :", json.dumps(lu, ensure_ascii=False).find(corps.get("texte", "")[:60]) >= 0)
