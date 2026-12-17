"""Les réponses écrites sous les tâches de « Ma journée » d'EG, pour qu'Eve les traite aussitôt.

La liste de Q&R vit dans « Ma journée » : chaque personne peut écrire sous chaque question pour y répondre. Chaque
réponse se lit ici, s'applique (la base, les fichiers vivants), puis la tâche se ferme, la réponse en preuve.

    python scripts/reponses_taches.py voir [--depuis AAAA-MM-JJ]   # les réponses reçues, n'écrit rien
    python -u scripts/reponses_taches.py suivre                     # pour le Monitor : une ligne par réponse nouvelle
    python scripts/reponses_taches.py ecrire N --texte "…"          # écrire sous la tâche N (simulation ; --ecrire)

Au jeton d'Eve : GET /qr/api/taches?repondues_depuis=<instant ISO> (toutes les tâches, faites comprises) ;
POST /qr/api/taches/<n>/reponses {texte, auteur}. Chaque lecture repart une minute avant la précédente, et une réponse
déjà vue se reconnaît à sa tâche, son « quand », son « par » et son « modifie ». Les réponses d'Eve elle-même ne se
signalent pas. L'état vit hors OneDrive : %LOCALAPPDATA%\\EquipeIA\\reponses_vues.json.

QUI FERME. Toute réponse écrite ferme sa tâche, le jour même : la première Eve qui la lit la ferme, avec les mots de
la personne, si elle est encore ouverte — même si le poste qui l'a posée est fermé ; une réponse écrite ne se redemande
jamais. Chaque ligne le rappelle, et dit qui a posé la tâche, d'après « creePar » : « Eve (Adjointe, poste de
<Prénom>) » — le prénom de la personne du poste, au profil de l'entreprise — ou « Eve (Adjointe, Serveur local) ». Le
poste de travail dont le Serveur local tient le fond ne suit rien : ses tâches sont au Serveur local, qui reprend aussi
celles qu'a posées l'Eve de ce poste de travail.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acces_base  # noqa: E402
import entreprise  # noqa: E402

BASE = acces_base.site()  # la production ; en essai (EG_SITE), le serveur d'essai de ce poste
ETAT = entreprise.dossier_local("reponses_vues.json")
PAUSE = 120


def api(methode, chemin, corps=None):
    data = json.dumps(corps).encode("utf-8") if corps is not None else None
    req = urllib.request.Request(BASE + chemin, data=data, method=methode,
                                 headers={"Authorization": "Bearer " + acces_base.jeton(),
                                          "Content-Type": "application/json"})
    # acces_base.OUVREUR : aucune redirection suivie — elle renverrait le jeton à l'adresse de destination.
    with acces_base.OUVREUR.open(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))


def reponses_depuis(instant):
    q = urllib.parse.quote(instant, safe="")
    rep = api("GET", "/qr/api/taches?repondues_depuis=" + q)
    for t in rep.get("taches", []):
        for r in t.get("reponses") or []:
            yield t, r


# Toute réponse écrite ferme sa tâche, le jour même, par la première Eve qui la lit, avec les mots de la personne :
# chaque ligne le rappelle, et dit qui l'a posée, d'après « creePar ». Le nom d'un poste dans « creePar » : « Serveur »
# pour le Serveur local, sinon le prénom de la personne du poste (profil de l'entreprise).
import poste_local  # noqa: E402


def _nom_du_poste(cle):
    if cle and cle == entreprise.cle_du_serveur():
        return "Serveur"
    return entreprise.personne_du_poste(cle).get("prenom", "")


def _pareil(nom):
    """Un nom comparable : sans accent, en minuscules."""
    return entreprise.sans_accent(nom or "").strip().lower()


POSTES = {p["cle"].lower(): _nom_du_poste(p["cle"].lower()) for p in entreprise.postes()}
# Le poste de travail dont le Serveur local tient le fond ne suit rien : ses tâches sont au Serveur local.
ICI = "" if poste_local.est_poste_de_travail() else POSTES.get(poste_local.session(), "")
# Le Serveur local reprend aussi les tâches posées par l'Eve du poste de travail de la même personne : c'est elle qui y
# tourne. Ses tâches à lui portent « Eve (Adjointe, Serveur local) ».
ICI_AUSSI = ({_pareil(entreprise.personne_du_poste(entreprise.cle_du_serveur()).get("prenom", ""))} - {""}
             if ICI == "Serveur" else set())


def qui_ferme(t):
    c = str(t.get("creePar") or "")
    m = re.search(r"poste de ([\w-]+)|(Serveur) local", c, re.I)
    poste = (m.group(1) or m.group(2)) if m else ""
    ou = "ici" if (poste and ICI and (_pareil(poste) == _pareil(ICI) or _pareil(poste) in ICI_AUSSI)) else (
        "par %s" % (c or "?"))
    return ("posée %s ; la première Eve qui la lit la ferme, le jour même, avec les mots de la personne, si elle est "
            "encore ouverte" % ou)


def ligne(t, r):
    return "RÉPONSE %s : tâche nº %s (pour %s%s) — %s, %s : « %s » — %s" % (
        dt.datetime.now().strftime("%Y-%m-%d %H:%M"), t.get("id"), t.get("pour"),
        (", " + t["projet"]) if t.get("projet") else "", r.get("par"), r.get("quand"),
        " ".join(str(r.get("texte", "")).split())[:700], qui_ferme(t))


def charger():
    try:
        with open(ETAT, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {"vues": [], "depuis": None}


def sauver(e):
    os.makedirs(os.path.dirname(ETAT), exist_ok=True)
    e["vues"] = e["vues"][-2000:]
    with open(ETAT, "w", encoding="utf-8") as fh:
        json.dump(e, fh, ensure_ascii=False)


def est_eve(r):
    return str(r.get("par", "")).lower().startswith("eve") and r.get("source") == "jeton"


def cmd_voir(a):
    depuis = a.depuis or dt.date.today().isoformat()
    n = 0
    for t, r in reponses_depuis(depuis):
        print(ligne(t, r))
        n += 1
    print("%d réponse(s) depuis %s." % (n, depuis))


def cmd_suivre(a):
    if poste_local.est_poste_de_travail():
        sys.exit("rien ici : sur ce poste, les réponses sous les tâches sont suivies par l'Eve du Serveur local")
    e = charger()
    if not e.get("depuis"):
        e["depuis"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print("SUIVI des réponses de « Ma journée », depuis %s — toutes les %d s" % (e["depuis"], PAUSE), flush=True)
    derniere_erreur = None
    while True:
        debut = dt.datetime.now(dt.timezone.utc)
        try:
            # la clé : (tâche, quand, par, modifie). « modifie » vient avec « Modifier » une réponse : une réponse
            # corrigée revient. Une réponse sans « modifie », déjà vue sous la clé à trois, ne se redit pas.
            vues = set(tuple(v) for v in e["vues"])
            for t, r in reponses_depuis(e["depuis"]):
                cle = (t.get("id"), r.get("quand"), r.get("par"), r.get("modifie"))
                if cle in vues or (cle[3] is None and cle[:3] in vues):
                    continue
                e["vues"].append(list(cle))
                vues.add(cle)
                if not est_eve(r):
                    print(ligne(t, r) + (" (modifiée à %s)" % r.get("modifie") if r.get("modifie") else ""), flush=True)
            e["depuis"] = (debut - dt.timedelta(minutes=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
            sauver(e)
            derniere_erreur = None
        except Exception as x:  # le réseau ou la base qui dort : dit une fois, réessaie
            quoi = "%s : %s" % (type(x).__name__, str(x)[:160])
            if quoi != derniere_erreur:
                print("ERREUR %s : réponses — %s" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M"), quoi), flush=True)
                derniere_erreur = quoi
        time.sleep(PAUSE)


def cmd_ecrire(a):
    t = api("GET", "/qr/api/taches/%d" % a.n).get("tache", {})
    print("Tâche nº %s, pour %s : %s" % (t.get("id"), t.get("pour"), str(t.get("quoi"))[:160]))
    deja = [r for r in t.get("reponses") or [] if r.get("texte") == a.texte]
    if deja:
        sys.exit("refus : la même réponse y est déjà (%s)" % deja[0].get("quand"))
    if not a.ecrire:
        print("SIMULATION : la réponse « %s » (auteur %s) ; --ecrire pour de vrai." % (a.texte[:200], a.auteur))
        return
    rep = api("POST", "/qr/api/taches/%d/reponses" % a.n, {"texte": a.texte, "auteur": a.auteur})
    print("ÉCRITE :", json.dumps(rep.get("reponse"), ensure_ascii=False)[:300])


def main():
    ap = argparse.ArgumentParser(description="Les réponses sous les tâches de « Ma journée » d'EG.")
    sp = ap.add_subparsers(dest="cmd", required=True)
    v = sp.add_parser("voir"); v.add_argument("--depuis"); v.set_defaults(f=cmd_voir)
    s = sp.add_parser("suivre"); s.set_defaults(f=cmd_suivre)
    w = sp.add_parser("ecrire"); w.add_argument("n", type=int); w.add_argument("--texte", required=True)
    w.add_argument("--auteur", default=("Eve (Adjointe, Serveur local)" if poste_local.est_serveur()
                                        else "Eve (Adjointe, poste de %s)" % (
                                            POSTES.get(poste_local.session()) or os.environ.get("USERNAME") or "?")))
    w.add_argument("--ecrire", action="store_true")
    w.set_defaults(f=cmd_ecrire)
    a = ap.parse_args()
    if not acces_base.jeton():
        sys.exit("refus : le jeton d'Eve manque (acces_base.env ; python scripts/acces_base.py --verifier)")
    a.f(a)


if __name__ == "__main__":
    main()
