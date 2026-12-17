"""crm_creer.py — Crée des cartes du CRM, une par client : POST /qr/api/questionnaires, puis PUT …/<id>/crm (l'étape,
la note, le montant).

Simulation par défaut ; --ecrire pour écrire. Le jeton d'Eve (acces_base.py, jamais affiché). Rien n'est envoyé au
client : créer un questionnaire ne fait que l'enregistrer. Une carte dont le client est déjà au CRM (le même nom,
accents et ponctuation ignorés) est laissée telle quelle. Le mode d'emploi du CRM :
`Equipe_IA\\Fichiers vivants\\CRM\\CRM dans la base.md`.

    python scripts/crm_creer.py <cartes.json>            # SIMULATION : ce qui serait créé
    python scripts/crm_creer.py <cartes.json> --ecrire   # pour de vrai

cartes.json, hors OneDrive (le dossier temporaire) : il porte des noms et des montants.
    [{"dossier": "101", "client": "Client Exemple", "courriel": "…", "telephone": "…", "soumission": 7,
      "etape": "…", "note": "…", "montant": 0}, …]
(« courriel », « telephone », « soumission », « note » et « montant » sont facultatifs ; une note tient en 2 000
caractères au plus.)
"""
import argparse
import json
import os
import re
import sys
import unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)

NOTE_MAX = 2000


def cle(nom):
    """Le nom d'un client, comparable : sans accents, sans ponctuation, en minuscules."""
    s = unicodedata.normalize("NFKD", nom or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    p = argparse.ArgumentParser(description="Créer des cartes du CRM, une par client (simulation par défaut).")
    p.add_argument("cartes", help="le fichier JSON des cartes (hors OneDrive)")
    p.add_argument("--ecrire", action="store_true", help="écrire pour de vrai")
    a = p.parse_args()

    import acces_base
    if not acces_base.jeton():
        sys.exit("refus : pas de jeton d'Eve (acces_base.env : python scripts/acces_base.py --verifier). Rien n'est fait.")
    import nouveau_projet as N  # base_eg : le jeton d'Eve, l'adresse du profil, aucune redirection suivie

    with open(a.cartes, encoding="utf-8") as fh:
        cartes = json.load(fh)
    code, etat = N.base_eg("GET", "/qr/api/etat")
    if code != 200:
        sys.exit("GET /qr/api/etat : %s" % code)
    existants = {cle(q.get("client")): q for q in etat.get("questionnaires", [])}
    faites = []
    for c in cartes:
        k = cle(c["client"])
        if k in existants:
            print("DÉJÀ AU CRM  %s  %s → qr#%s : rien fait" % (c.get("dossier", "?"), c["client"], existants[k]["id"]))
            continue
        corps = {"client": c["client"]}
        for f in ("courriel", "telephone", "soumission"):
            if c.get(f) not in (None, ""):
                corps[f] = c[f]
        crm = {"etape": c["etape"]}
        if c.get("note"):
            crm["note"] = c["note"]
        if c.get("montant") is not None:
            crm["montant"] = c["montant"]
        if len(crm.get("note", "")) > NOTE_MAX:
            print("REFUS  %s : note de %d caractères (%d au plus)" % (c.get("dossier", "?"), len(crm["note"]), NOTE_MAX))
            continue
        print("%s  %s | %s | %s" % ("ÉCRIRE" if a.ecrire else "SIMULÉ", c.get("dossier", "?"),
                                   json.dumps(corps, ensure_ascii=False), json.dumps(crm, ensure_ascii=False)))
        if not a.ecrire:
            continue
        code, r = N.base_eg("POST", "/qr/api/questionnaires", corps)
        if code != 201:
            print("   ÉCHEC de la création : %s %s" % (code, r))
            continue
        qid = r["questionnaire"]["id"]
        code2, r2 = N.base_eg("PUT", "/qr/api/questionnaires/%s/crm" % qid, crm)
        if code2 != 200:
            print("   qr#%s créée, mais la carte refuse : %s %s" % (qid, code2, r2))
        else:
            fiche = r2.get("crm") or {}
            print("   qr#%s créée ; étape %s ; valeur %s (%s)" % (qid, r2.get("etape", fiche.get("etape")),
                                                             r2.get("valeur", fiche.get("valeur")),
                                                             r2.get("valeurSource", fiche.get("valeurSource"))))
        faites.append({"dossier": c.get("dossier"), "client": c["client"], "qr": qid, "creation": code, "carte": code2})
    if a.ecrire:
        print("FAIT :", json.dumps(faites, ensure_ascii=False))
    else:
        print("\nSIMULATION — rien n'est écrit. Relancer avec --ecrire.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
