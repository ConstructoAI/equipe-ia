"""crm_plan.py — Joint un plan (PDF) à la fiche d'un client du CRM : POST /qr/api/questionnaires/<id>/pieces?nom=<nom>,
les octets bruts en corps (50 Mo au plus ; la pièce n'est pas montrée au client).

Simulation par défaut ; --ecrire pour joindre. Le jeton d'Eve (acces_base.py, jamais affiché). Une fiche qui a déjà
une pièce du même nom est laissée telle quelle. Le mode d'emploi du CRM :
`Equipe_IA\\Fichiers vivants\\CRM\\CRM dans la base.md`.

    python scripts/crm_plan.py <plans.json>            # SIMULATION : ce qui serait joint
    python scripts/crm_plan.py <plans.json> --ecrire   # pour de vrai

plans.json : [{"qr": 6, "chemin": "<dossier partagé>\\Dossier Clients\\…\\01. Plans\\x.pdf"}, …]
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)

MAX = 50 * 1024 * 1024  # octets par pièce


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    p = argparse.ArgumentParser(description="Joindre un plan à la fiche d'un client du CRM (simulation par défaut).")
    p.add_argument("plans", help="le fichier JSON des plans à joindre")
    p.add_argument("--ecrire", action="store_true", help="joindre pour de vrai")
    a = p.parse_args()

    import acces_base
    jeton = acces_base.jeton()
    if not jeton:
        sys.exit("refus : pas de jeton d'Eve (acces_base.env : python scripts/acces_base.py --verifier). Rien n'est fait.")
    import nouveau_projet as N  # base_eg : le jeton d'Eve, l'adresse du profil, aucune redirection suivie
    site = acces_base.site()   # l'adresse du profil ; en essai (EG_SITE), le serveur d'essai de ce poste

    with open(a.plans, encoding="utf-8") as fh:
        plans = json.load(fh)
    code, etat = N.base_eg("GET", "/qr/api/etat")
    if code != 200:
        sys.exit("GET /qr/api/etat : %s" % code)
    fiches = {q["id"]: q for q in etat.get("questionnaires", [])}
    for x in plans:
        qid, chemin = int(x["qr"]), x["chemin"]
        q = fiches.get(qid)
        nom = os.path.basename(chemin)
        if not q:
            print("REFUS  qr#%s introuvable au CRM" % qid)
            continue
        deja = [y.get("nom") for y in (q.get("pieces") or []) if isinstance(y, dict)]
        if nom in deja:
            print("DÉJÀ   qr#%s %s : « %s » est déjà joint" % (qid, q.get("client"), nom))
            continue
        if not os.path.isfile(chemin):
            print("REFUS  qr#%s : fichier introuvable — %s" % (qid, chemin))
            continue
        taille = os.path.getsize(chemin)
        if taille > MAX:
            print("REFUS  qr#%s : %s fait %.1f Mo (50 au plus)" % (qid, nom, taille / 1048576))
            continue
        print("%s qr#%s %s ← %s (%.1f Mo)" % ("JOINDRE" if a.ecrire else "SIMULÉ ", qid, q.get("client"), nom,
                                             taille / 1048576))
        if not a.ecrire:
            continue
        with open(chemin, "rb") as fh:
            octets = fh.read()
        req = urllib.request.Request(
            site + "/qr/api/questionnaires/%d/pieces?nom=%s" % (qid, urllib.parse.quote(nom)), data=octets,
            method="POST", headers={"Authorization": "Bearer " + jeton, "Accept": "application/json",
                                    "Content-Type": "application/pdf" if nom.lower().endswith(".pdf")
                                    else "application/octet-stream"})
        try:
            with acces_base.OUVREUR.open(req, timeout=300) as r:
                print("   %s : %s" % (r.status, r.read().decode("utf-8", "replace")[:200]))
        except urllib.error.HTTPError as e:
            print("   ÉCHEC %s : %s" % (e.code, e.read().decode("utf-8", "replace")[:300]))
    if not a.ecrire:
        print("\nSIMULATION — rien n'est joint. Relancer avec --ecrire.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
