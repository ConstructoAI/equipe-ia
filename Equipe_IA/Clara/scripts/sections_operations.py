#!/usr/bin/env python3
"""Les sections des opérations du calendrier d'Entrepreneur Général, au format 3.xx.

La section de chaque opération se pose au format 3.xx : les groupes du gabarit du Métré, les sections de la
main-d'œuvre des soumissions, et 10.xx pour les finitions intérieures. C'est ce que lit la vue « Charge ».
L'administratif, les appels, les échéances et la mécanique restent vides : EG propose.

    python sections_operations.py lister <lieu> [<lieu> …]      les opérations d'un lieu (sa clé : « cexemple »…)
    python sections_operations.py poser <plan.json>             simulation : ce qui serait posé, rien d'écrit
    python sections_operations.py poser <plan.json> --ecrire    PATCH /api/calendrier/operations/<op>, une à une

Le plan, un JSON : { "<lieu>": { "<op>": "3.xx" } } ou { "<lieu>": { "<op>": ["3.xx", <pourcentage>] } }. Une section
vide ("") retire la section. Chaque écriture est une révision du calendrier ; un 409 (révision dépassée) se relit et
se refait, deux fois au plus. Le nom de qui écrit : --qui (par défaut « Clara »).

L'accès : le jeton d'Eve, par calendrier_en_ligne.py et acces_base.py (Equipe_IA\\scripts), que chemins_clara.py
trouve depuis l'emplacement de ce script : aucun lecteur ni chemin de poste. Le jeton ne s'affiche jamais.
"""
import argparse
import json
import os
import re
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

FORME = re.compile(r"^\d{1,2}\.\d{2}$")


def operations(lieu):
    statut, texte = CAL.http("GET", "/api/calendrier/operations?lieu=" + lieu)
    if statut != 200:
        sys.exit("GET des opérations du lieu %s : %s %s" % (lieu, statut, texte[:200]))
    rep = json.loads(texte)
    return rep["rev"], rep.get("operations") or []


def cmd_lister(a):
    for lieu in a.lieux:
        rev, ops = operations(lieu)
        print("== %s — rév. %s — %d opération(s)" % (lieu, rev, len(ops)))
        for o in ops:
            print("  %-36s | %-8s | %-7s | %-10s | %s → %s | %-5s | %s" % (
                o["op"][:36], o.get("type") or "", o.get("etat") or "-", (o.get("eq") or "")[:10],
                o.get("debut"), o.get("fin"), o.get("section") or "∅", (o.get("titre") or "")[:60]))


def cmd_poser(a):
    with open(a.plan, encoding="utf-8") as fh:
        plan = json.load(fh)
    # contrôle du plan avant tout appel d'écriture
    for lieu, ops in plan.items():
        for op, v in ops.items():
            section = v[0] if isinstance(v, list) else v
            if section and not FORME.match(section):
                sys.exit("Section mal formée pour %s : « %s » (attendu 3.xx ou 10.xx, ou vide)" % (op, section))
    rev = None
    poses = deja = erreurs = 0
    for lieu, ops in plan.items():
        rev_lieu, liste = operations(lieu)
        rev = rev if rev is not None else rev_lieu
        connues = {o["op"]: o for o in liste}
        for op, v in ops.items():
            section, pct = (v[0], v[1]) if isinstance(v, list) else (v, None)
            o = connues.get(op)
            if not o:
                print("  INCONNUE au lieu %s : %s" % (lieu, op))
                erreurs += 1
                continue
            avant = o.get("section") or ""
            if avant == section:
                print("  déjà     %-36s %s" % (op, section or "∅"))
                deja += 1
                continue
            note = " (%s %%)" % pct if pct is not None else ""
            if not a.ecrire:
                print("  poserait %-36s %-5s → %-6s%s %s" % (op, avant or "∅", section or "∅", note, (o.get("titre") or "")[:50]))
                poses += 1
                continue
            for _ in range(3):
                statut, texte = CAL.http("PATCH", "/api/calendrier/operations/" + op,
                                         {"rev": rev, "section": section, "qui": a.qui})
                try:
                    rep = json.loads(texte)
                except ValueError:
                    rep = {"texte": texte[:200]}
                if statut == 200:
                    rev = rep.get("rev", rev)
                    poses += 1
                    print("  posé     %-36s → %-6s rév. %s%s" % (op, section or "∅", rev, " (déjà)" if rep.get("deja") else ""))
                    break
                if statut == 409 and isinstance(rep, dict) and rep.get("rev"):
                    rev = rep["rev"]
                    continue
                print("  REFUS %s %s : %s" % (statut, op, str(rep)[:200]))
                erreurs += 1
                break
            time.sleep(0.3)
    print("bilan : %d %s, %d déjà, %d erreur(s) ; révision %s" % (
        poses, "posée(s)" if a.ecrire else "à poser (simulation : rien d'écrit)", deja, erreurs, rev))
    if erreurs:
        sys.exit(1)


def main():
    p = argparse.ArgumentParser(description="Les sections 3.xx des opérations du calendrier (EG)")
    sp = p.add_subparsers(dest="cmd", required=True)
    l = sp.add_parser("lister", help="les opérations d'un ou de plusieurs lieux")
    l.add_argument("lieux", nargs="+")
    l.set_defaults(f=cmd_lister)
    w = sp.add_parser("poser", help="poser les sections d'un plan JSON (simulation sans --ecrire)")
    w.add_argument("plan")
    w.add_argument("--ecrire", action="store_true", help="écrire pour de vrai (PATCH), une opération à la fois")
    w.add_argument("--qui", default="Clara", help="le nom de qui écrit (par défaut : Clara)")
    w.set_defaults(f=cmd_poser)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
