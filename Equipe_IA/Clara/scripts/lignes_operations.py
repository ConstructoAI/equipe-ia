#!/usr/bin/env python3
"""Les lignes de « 3. Détails » reliées aux opérations du calendrier d'Entrepreneur Général.

La colonne Date des Soumissions montre, pour chaque ligne de « 3. Détails », la date des opérations du chantier qui la
portent : `lignes` sur l'opération, au lieu dont le nnn est le dossier. Le calendrier fait foi ; rien ne s'écrit dans
la soumission.

    python lignes_operations.py lister <lieu> [<lieu> …]      les opérations d'un lieu et leurs lignes
    python lignes_operations.py poser <plan.json>             simulation : ce qui serait posé, rien d'écrit
    python lignes_operations.py poser <plan.json> --ecrire    PATCH /api/calendrier/operations/<op>, une à une

Le plan, un JSON : { "<lieu>": { "soumission": N, "ops": { "<op>": ["3.A", "l_xxxxxxxx", …] } } }. Une ligne se nomme
par son code (« 3.A ») ou par son id (« l_… », pour une ligne sans code). Le script lit la soumission au jeton et
refuse un code inconnu, ambigu ou masqué, une ligne d'une autre soumission, une opération absente du lieu, plus de 50
lignes. Une liste vide retire les lignes. La liste posée REMPLACE celle de l'opération. Chaque écriture est une
révision du calendrier ; un 409 (révision dépassée) se relit et se refait, deux fois au plus.

Les règles du plan :
- chaque opération porte les lignes qui décrivent son travail : le fournisseur, le matériau, la main-d'œuvre ;
- une ligne peut porter plusieurs opérations (la livraison et la pose, le brut et la finition) ;
- la ligne de main-d'œuvre de l'entreprise de la STRUCTURE (3.A) porte les opérations de l'entreprise à section 3.xx ;
  celle de la FINITION INTÉRIEURE, les opérations de l'entreprise à section 10.xx ;
- une ligne « NON INCLUS » ou sans travail au plan ne porte aucune opération.

L'accès : le jeton d'Eve, par calendrier_en_ligne.py et acces_base.py (Equipe_IA\\scripts), que chemins_clara.py
trouve depuis l'emplacement de ce script : aucun lecteur ni chemin de poste. Le jeton ne s'affiche jamais.
"""
import argparse
import json
import os
import sys
import time

ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.append(ICI)
import chemins_clara as chemins  # noqa: E402
SCRIPTS_EVE = chemins.scripts_communs(ICI)
if not os.path.isfile(os.path.join(SCRIPTS_EVE, "calendrier_en_ligne.py")):
    sys.exit("calendrier_en_ligne.py introuvable : attendu dans %s (Equipe_IA\\scripts, à côté du dossier Clara)."
             % SCRIPTS_EVE)
sys.path.insert(0, SCRIPTS_EVE)
import calendrier_en_ligne as CAL  # noqa: E402

MAX_LIGNES = 50


def operations(lieu):
    statut, texte = CAL.http("GET", "/api/calendrier/operations?lieu=" + lieu)
    if statut != 200:
        sys.exit("GET des opérations du lieu %s : %s %s" % (lieu, statut, texte[:200]))
    rep = json.loads(texte)
    return rep["rev"], rep.get("operations") or []


def lignes_soumission(n):
    """{id: ligne} et {code: [ids]} de « 3. Détails » de la soumission nº n, lue au jeton."""
    statut, texte = CAL.http("GET", "/soumission/api/soumissions/%d" % n)
    if statut != 200:
        sys.exit("GET de la soumission nº %d : %s %s" % (n, statut, texte[:200]))
    rep = json.loads(texte)
    if rep.get("supprime"):
        sys.exit("La soumission nº %d est à la corbeille : rien ne se relie." % n)
    par_id, par_code = {}, {}
    for s in rep["doc"].get("sections") or []:
        for l in s.get("lignes") or []:
            par_id[l["id"]] = dict(l, _section=s.get("titre") or "")
            c = (l.get("code") or "").strip()
            if c:
                par_code.setdefault(c, []).append(l["id"])
    return rep.get("rev"), par_id, par_code


def resoudre(n, noms, par_id, par_code):
    ids, erreurs = [], []
    for nom in noms:
        if nom.startswith("l_"):
            if nom not in par_id:
                erreurs.append("ligne %s absente de la nº %d" % (nom, n))
                continue
            lid = nom
        else:
            trouves = par_code.get(nom) or []
            if len(trouves) != 1:
                erreurs.append("code %s : %s dans la nº %d" % (nom, "absent" if not trouves else "ambigu", n))
                continue
            lid = trouves[0]
        if par_id[lid].get("masque"):
            erreurs.append("ligne %s (%s) masquée dans la nº %d" % (lid, nom, n))
            continue
        if lid not in ids:
            ids.append(lid)
    return ids, erreurs


def etiquette(par_id, lid):
    l = par_id.get(lid) or {}
    return "%s %s" % (l.get("code") or "·", (l.get("description") or "").replace("\n", " ")[:34])


def cmd_lister(a):
    for lieu in a.lieux:
        rev, ops = operations(lieu)
        print("== %s — rév. %s — %d opération(s)" % (lieu, rev, len(ops)))
        for o in ops:
            print("  %-26s | %-8s | %s → %s | %-5s | %-40s | %s" % (
                o["op"][:26], o.get("type") or "", o.get("debut"), o.get("fin"), o.get("section") or "∅",
                (o.get("titre") or "")[:40], ", ".join(o.get("lignes") or []) or "—"))


def cmd_poser(a):
    with open(a.plan, encoding="utf-8") as fh:
        plan = json.load(fh)
    # 1. Tout se vérifie avant le premier appel d'écriture.
    travail = []
    for lieu, bloc in plan.items():
        if lieu.startswith("_"):
            continue
        n = int(bloc["soumission"])
        rev_s, par_id, par_code = lignes_soumission(n)
        rev_lieu, liste = operations(lieu)
        connues = {o["op"]: o for o in liste}
        fautes = []
        voulu = {}
        for op, noms in bloc["ops"].items():
            if op not in connues:
                fautes.append("opération %s absente du lieu %s" % (op, lieu))
                continue
            ids, err = resoudre(n, noms, par_id, par_code)
            fautes += ["%s : %s" % (op, e) for e in err]
            if len(ids) > MAX_LIGNES:
                fautes.append("%s : %d lignes (50 au plus)" % (op, len(ids)))
            voulu[op] = ids
        if fautes:
            print("PLAN REFUSÉ pour %s (rien d'écrit) :" % lieu)
            for f in fautes:
                print("  - " + f)
            sys.exit(2)
        portees = {lid for ids in voulu.values() for lid in ids}
        sans = [lid for lid in par_id if lid not in portees and not par_id[lid].get("masque")]
        travail.append((lieu, n, rev_s, rev_lieu, connues, voulu, par_id, sans))
    # 2. La simulation, ou l'écriture.
    poses = deja = erreurs = 0
    rev = None
    for lieu, n, rev_s, rev_lieu, connues, voulu, par_id, sans in travail:
        rev = rev_lieu if rev is None else rev
        print("== %s — la soumission nº %d (rév. %s) — calendrier rév. %s — %d opération(s) au plan sur %d" % (
            lieu, n, rev_s, rev_lieu, len(voulu), len(connues)))
        for op, ids in voulu.items():
            avant = connues[op].get("lignes") or []
            if list(avant) == ids:
                deja += 1
                print("  déjà     %-24s %s" % (op, " | ".join(etiquette(par_id, x) for x in ids)[:150] or "—"))
                continue
            if not a.ecrire:
                poses += 1
                print("  poserait %-24s %s" % (op, " | ".join(etiquette(par_id, x) for x in ids)[:150] or "— (retirer)"))
                continue
            for _ in range(3):
                statut, texte = CAL.http("PATCH", "/api/calendrier/operations/" + op,
                                         {"rev": rev, "lignes": ids, "qui": a.qui})
                try:
                    rep = json.loads(texte)
                except ValueError:
                    rep = {"texte": texte[:200]}
                if statut == 200:
                    rev = rep.get("rev", rev)
                    poses += 1
                    print("  posé     %-24s %d ligne(s) — rév. %s%s" % (op, len(ids), rev, " (déjà)" if rep.get("deja") else ""))
                    break
                if statut == 409 and isinstance(rep, dict) and rep.get("rev"):
                    rev = rep["rev"]
                    continue
                print("  REFUS %s %s : %s" % (statut, op, str(rep)[:200]))
                erreurs += 1
                break
            time.sleep(0.3)
        hors = [op for op in connues if op not in voulu]
        print("  hors du plan (aucune ligne) : %s" % (", ".join(hors) or "—"))
        print("  lignes sans opération : %s" % (" | ".join(etiquette(par_id, x) for x in sans) or "—"))
    print("bilan : %d %s, %d déjà, %d erreur(s) ; révision %s" % (
        poses, "posée(s)" if a.ecrire else "à poser (simulation : rien d'écrit)", deja, erreurs, rev))
    if erreurs:
        sys.exit(1)


def main():
    p = argparse.ArgumentParser(description="Les lignes de « 3. Détails » reliées aux opérations du calendrier (EG)")
    sp = p.add_subparsers(dest="cmd", required=True)
    l = sp.add_parser("lister", help="les opérations d'un ou de plusieurs lieux, et leurs lignes")
    l.add_argument("lieux", nargs="+")
    l.set_defaults(f=cmd_lister)
    w = sp.add_parser("poser", help="poser les lignes d'un plan JSON (simulation sans --ecrire)")
    w.add_argument("plan")
    w.add_argument("--ecrire", action="store_true", help="écrire pour de vrai (PATCH), une opération à la fois")
    w.add_argument("--qui", default="Clara", help="le nom de qui écrit (par défaut : Clara)")
    w.set_defaults(f=cmd_poser)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
