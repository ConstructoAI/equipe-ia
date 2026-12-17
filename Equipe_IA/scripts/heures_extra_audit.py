"""heures_extra_audit.py — Les heures en extra (« e ») du Bon de travail, chantier par chantier, contre le module
Extras : chaque case « e » est-elle comptée, et une seule fois ? Le deuxième des contrôles d'Éric sur le module Extras.
LECTURE SEULE. Aucune donnée dans ce fichier.

    python -X utf8 -B scripts/heures_extra_audit.py 101 102 [--json <fichier HORS OneDrive>]

Pour chaque chantier : les cases « e » du Bon de travail (GET /api/doc ; la valeur d'une case : « 8 », « 2e », « 7+2e »),
leur section et la description du gars ; les rangées de main-d'œuvre « À présenter » du module et les présentations ;
une case « e » ni à présenter ni présentée (l'oubli) ; une rangée du module qui n'est plus au Bon de travail ; le total
par section, par gars. Une heure « e » déjà comptée dans le prix d'un poste (son calcul, son texte, un bilan envoyé) se
signale au Dirigeant avant de présenter : le module ne lie pas une heure à un poste.
Les heures et les noms des gars restent dans la console : ni au fil ni dans OneDrive (« --json » refuse un chemin dans
OneDrive ou dans le dossier partagé). Il lit le module par Clara\\scripts\\extras_base.py.
"""
import json
import os
import re
import sys

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..", "Clara", "scripts")))
import extras_base as eb  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass


def hors_onedrive(chemin, quoi):
    """Le chemin d'un --json, s'il tombe hors de OneDrive et du dossier partagé ; sinon, arrêt (des {quoi})."""
    p = os.path.normcase(os.path.abspath(chemin))
    import entreprise
    racines = [os.environ.get(k) for k in ("OneDrive", "OneDriveCommercial", "OneDriveConsumer")] + [entreprise.PARTAGE]
    lettre = str(entreprise.profil().get("lecteur_partage") or "").strip().rstrip("\\/:")
    if lettre:
        racines.append(lettre + ":\\")
    for r in racines:
        if r and (p + "\\").startswith(os.path.normcase(os.path.abspath(r)).rstrip("\\") + "\\"):
            sys.exit("--json : %s est dans OneDrive ou dans le dossier partagé (des %s) ; un chemin hors de "
                     "OneDrive (%%LOCALAPPDATA%%, le dossier temporaire), s'il vous plaît. Rien n'est écrit." % (chemin, quoi))
    return chemin


def nombre(s):
    m = re.fullmatch(r"(\d{1,3})[h:]([0-5]\d)", s)
    if m:
        return int(m.group(1)) + int(m.group(2)) / 60.0
    t = s[:-1] if s.endswith("h") else s
    t = t.replace(",", ".", 1)
    return float(t) if re.fullmatch(r"\d+\.?\d*|\.\d+", t) else float("nan")


def parts(raw, maxi):
    """La valeur d'une case : (normales, extra), None si vide, « illisible » sinon."""
    s = "" if raw is None else str(raw)
    s = "".join(ch for ch in s.strip().lower() if not ch.isspace())
    if not s:
        return None
    if s.count("+") == 1 and s.index("+") >= 1 and len(s) >= s.index("+") + 3 and s.endswith("e"):
        p = s.index("+")
        n, x = nombre(s[:p]), nombre(s[p + 1:-1])
    elif s.endswith("e"):
        n, x = 0.0, nombre(s[:-1])
    else:
        n, x = nombre(s), 0.0
    if n >= 0 and x >= 0 and n + x <= maxi:
        return (n, x)
    return "illisible"


def main():
    aide = "-h" in sys.argv or "--help" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if aide or not args:
        print(__doc__)
        return 0 if aide else 2
    sortie = hors_onedrive(sys.argv[sys.argv.index("--json") + 1], "heures d'employés") if "--json" in sys.argv[:-1] else None
    if sortie in args:
        args.remove(sortie)
    sv = eb.sb.Serveur(eb.sb.SITE)
    st, r = sv.appel("GET", "/api/doc")
    if st != 200 or not isinstance(r, dict):
        sys.exit("le Bon de travail : %s" % st)
    doc = r.get("doc", r)
    rev = r.get("rev")
    noms = {}

    def ramasser(x):
        if isinstance(x, dict):
            if "id" in x and ("code" in x or "nom" in x):
                noms[x["id"]] = (x.get("code") or "", x.get("nom") or "")
            for v in x.values():
                ramasser(v)
        elif isinstance(x, list):
            for v in x:
                ramasser(v)

    ramasser(doc.get("sectionsAjoutees"))
    ramasser(doc.get("sectionsChantier"))
    DM = eb.donnees(sv)
    rapport = {}
    for nnn in args:
        ch = eb.trouver_chantier(DM, nnn)
        cid = ch["id"]
        H = (doc.get("heures") or {}).get(cid) or {}
        DX = (doc.get("descriptionsExtra") or {}).get(cid) or {}
        cases = []
        for sem, secs in sorted(H.items()):
            for sec, emps in (secs or {}).items():
                for emp, jours in (emps or {}).items():
                    for jour, raw in (jours or {}).items():
                        p = parts(raw, 168.0 if jour == "sem" else 24.0)
                        if p is None:
                            continue
                        if p == "illisible":
                            cases.append({"semaine": sem, "section": sec, "employe": emp, "jour": jour, "illisible": True})
                            continue
                        if p[1] <= 0:
                            continue
                        desc = (((DX.get(sem) or {}).get(sec) or {}).get(emp) or {}).get(jour) if isinstance(DX, dict) else None
                        cases.append({"semaine": sem, "section": sec, "code": noms.get(sec, ("", ""))[0] or sec,
                                      "nom": noms.get(sec, ("", ""))[1], "employe": emp, "jour": jour, "e": round(p[1], 2),
                                      "description": desc or ""})
        mo = {x.get("cle"): x for x in (ch.get("aPresenter") or []) if x.get("type") == "mo"}
        presentees = set()
        for pr in ch.get("presentations") or []:
            for l in (pr.get("lignes") or []) if isinstance(pr, dict) else []:
                if isinstance(l, dict) and l.get("type") == "mo":
                    presentees.add(l.get("cle"))

        def cle_de(c):
            return json.dumps(["mo", c["semaine"], c["section"], c["employe"], c["jour"]], ensure_ascii=False,
                              separators=(",", ":"))

        lisibles = [c for c in cases if not c.get("illisible")]
        manquantes = [c for c in lisibles if cle_de(c) not in mo and cle_de(c) not in presentees]
        cles_bt = {cle_de(c) for c in lisibles}
        surplus = [k for k in mo if k not in cles_bt]
        print("=" * 110)
        print("%s — Bon de travail rév. %s : %d case(s) « e », %.2f h ; module, « À présenter » : %d rangées, %.2f h ; "
              "présentées : %d ; illisibles : %d" % (ch.get("nom"), rev, len(lisibles), sum(c["e"] for c in lisibles), len(mo),
                                                    sum(float(x.get("valeur") or 0) for x in mo.values()), len(presentees),
                                                    len(cases) - len(lisibles)))
        for c in manquantes:
            print("  ⚠ OUBLI : %s %s %s %s : %.2f h e, ni à présenter ni présentée" % (c["semaine"], c["jour"], c["code"],
                                                                                     c["employe"], c["e"]))
        if surplus:
            print("  ⚠ au module mais plus au Bon de travail :", surplus[:5])
        par = {}
        for c in lisibles:
            s = par.setdefault((c["code"], c["nom"]), {"h": 0.0, "n": 0, "gars": {}, "desc": set(), "sem": set()})
            s["h"] += c["e"]
            s["n"] += 1
            s["gars"][c["employe"]] = s["gars"].get(c["employe"], 0) + c["e"]
            s["sem"].add(c["semaine"])
            if c["description"]:
                s["desc"].add(c["description"][:90])
        for (code, nom), s in sorted(par.items()):
            print("  %-10s %-55s %6.2f h e, %2d cases, %s | %s" % (code, nom[:55], s["h"], s["n"], ",".join(sorted(s["sem"])),
                                                             "; ".join("%s %.2f" % (g, h) for g, h in sorted(s["gars"].items()))))
            for dsc in sorted(s["desc"])[:4]:
                print("             « %s »" % dsc)
        rapport[nnn] = {"chantier": ch.get("nom"), "rev": rev, "cases": cases}
    if sortie:
        json.dump(rapport, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("gardé dans", sortie)


if __name__ == "__main__":
    sys.exit(main())
