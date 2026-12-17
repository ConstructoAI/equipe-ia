r"""Lit, en LECTURE SEULE (GET), la question et les réponses de tâches de « Ma journée » d'EG, pour vérifier à la source
une décision du Répondant (ou d'une autre personne) qu'une collègue relaie au fil, avant de changer des consignes.

Usage, depuis le dossier de Mathieu : python -I -B -X utf8 outils/lire_tache_eg.py <nº> [<nº> …] [--depuis AAAA-MM-JJ]

- La route : GET /qr/api/taches?repondues_depuis=<date> (les tâches qui ont une réponse depuis cette date, faites
  comprises). --depuis vaut aujourd'hui par défaut : une tâche répondue avant n'est pas rendue.
- N'affiche que les tâches nommées : la question (« quoi »), les choix, le projet, pour qui, qui l'a posée, et chaque
  réponse (par qui, quand, sa source : « verifie » = la connexion vérifiée de la personne). Rien d'autre.
- N'écrit rien, ni en ligne ni sur le disque (l'état de reponses_taches.py d'Eve n'est pas touché) ; sans redirection ;
  le jeton d'Eve, pris par acces_base comme les autres lectures, ne s'affiche jamais. Le site : acces_base.site()
  (l'adresse du logiciel au profil de l'entreprise, ou le serveur d'essai si EG_SITE le dit).
Code 0 : toutes trouvées ; 1 : une ou plusieurs absentes ; 2 : une erreur.
"""
import datetime as dt
import json
import os
import sys
import urllib.parse
import urllib.request

sys.dont_write_bytecode = True
# Equipe_IA\scripts (acces_base.py, entreprise.py) : deux niveaux au-dessus de ce fichier
# (Equipe_IA\Estimateur\outils\x.py), jamais d'après le dossier courant.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scripts"))


class SansRedirection(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


def court(v, n=700):
    return " ".join(str(v).split())[:n]


def main(argv):
    depuis = dt.date.today().isoformat()
    nums = []
    i = 0
    if any(x in ("-h", "--help") for x in argv):
        print(__doc__)
        return 0
    while i < len(argv):
        if argv[i] == "--depuis" and i + 1 < len(argv):
            depuis = argv[i + 1]
            i += 2
            continue
        try:
            nums.append(int(argv[i]))
        except ValueError:
            print("argument inattendu :", argv[i])
            return 2
        i += 1
    if not nums:
        print(__doc__.split("\n\n")[1])
        return 2
    try:
        import acces_base  # noqa: E402
        base = acces_base.site()
        if getattr(acces_base, "en_essai", lambda: False)():
            print("SITE D'ESSAI :", base, file=sys.stderr)
        q = urllib.parse.quote(depuis, safe="")
        cle = acces_base.jeton()
        cle = cle[0] if isinstance(cle, tuple) else cle
        if not cle:
            print("jeton d'Eve introuvable (rien n'est affiché)")
            return 2
        req = urllib.request.Request(base + "/qr/api/taches?repondues_depuis=" + q, method="GET",
                                     headers={"Authorization": "Bearer " + cle})
        with urllib.request.build_opener(SansRedirection).open(req, timeout=40) as r:
            rep = json.loads(r.read().decode("utf-8"))
    except Exception as e:  # noqa: BLE001
        print("erreur de lecture :", type(e).__name__, court(e, 200))
        return 2
    vues = set()
    for t in rep.get("taches", []):
        try:
            n = int(t.get("id"))
        except (TypeError, ValueError):
            continue
        if n not in nums:
            continue
        vues.add(n)
        print("=== tâche nº %d (pour %s ; posée par %s)" % (n, t.get("pour"), t.get("creePar")))
        for k in ("quoi", "choix", "projet", "fait"):
            if t.get(k) not in (None, "", []):
                print("  %s : %s" % (k, court(t[k])))
        for x in t.get("reponses") or []:
            print("  RÉPONSE par %s, %s, source %s : « %s »" % (x.get("par"), x.get("quand"), x.get("source"),
                                                              court(x.get("texte", ""))))
    absentes = [n for n in nums if n not in vues]
    if absentes:
        print("absentes (sans réponse depuis %s, ou inconnues) : %s" % (depuis, ", ".join(map(str, absentes))))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
