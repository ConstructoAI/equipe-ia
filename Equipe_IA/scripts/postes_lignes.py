r"""postes_lignes.py — Chaque poste au bilan compte-t-il une fois au prix ajusté du module Extras, comme le calcul de
la page Extras ? Un « sans-ligne » qui porte une ligne qui additionne ses postes compte deux fois ; un poste sur une
ligne qui ne les additionne pas, ou sur une clé qu'aucune ligne ne porte (« l. 08 », « l. 31 et 32 »), ne compte pas
(voulu seulement si le réel fixe de la ligne porte déjà son montant). Un poste sur des lignes au réel FIXE compte une
fois si l'écart de ses lignes égale la somme des postes rangés là (« (vu) ») ; sinon, un avertissement. Un des
contrôles d'Éric sur le module Extras, chantier par chantier.
LECTURE SEULE ; aucun montant affiché. Aucune donnée dans ce fichier. Il lit le module par
Clara\scripts\extras_base.py.

    python -X utf8 -B scripts/postes_lignes.py 101 102 …
"""
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..", "Clara", "scripts")))

COMPTES_AU_BILAN = {"sans-ligne", "sur-ligne", "budget", "deduit"}
ETATS_AU_BILAN = {"approuve", "attente", "budget", "credit"}


def texte(v):
    return "" if v is None else str(v)


def cle_ligne(t):
    return re.sub(r"\s+", "", texte(t).lower())


def cle_no(t):
    return re.sub(r"^0+(?=\d)", "", cle_ligne(t))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    aide = "-h" in sys.argv or "--help" in sys.argv
    voulus = [a for a in sys.argv[1:] if not a.startswith("-")]
    if aide or not voulus:
        print(__doc__)
        return 0 if aide else 2
    import extras_base as eb  # noqa: E402 — Clara\scripts : l'accès au module Extras, au jeton d'Eve
    sv = eb.sb.Serveur(eb.sb.SITE)
    for c in eb.donnees(sv)["chantiers"]:
        nom = c.get("nom") or ""
        if nom.split(".", 1)[0].strip() not in voulus:  # le code entier : « 101-A » n'est pas « 101 »
            continue
        st, r = eb.appel(sv, "GET", "/api/donnees?chantier=" + c["id"])
        ch = [x for x in r["chantiers"] if x.get("id") == c["id"]][0]
        lignes = {("l." + cle_no(l.get("no"))): l for l in ch.get("lignes") or [] if l and l.get("id")}
        avertis = []
        fixes = []
        for p in ch.get("postes") or []:
            if not p or not p.get("id") or p.get("retire"):
                continue
            m = p.get("montant") if isinstance(p.get("montant"), (int, float)) else None
            mixte = p.get("compte") == "mixte"
            compte = p.get("etat") in ETATS_AU_BILAN and (mixte or p.get("compte") in COMPTES_AU_BILAN)
            if not compte or not m:
                continue
            if mixte:
                n = re.search(r"l\.\s*(\d+)", texte(p.get("ligne")), re.I)
                l = lignes.get("l." + cle_no(n.group(1))) if n else None
                if p.get("partLigne") and (not l or l.get("reelPostes") is not True):
                    avertis.append((p["no"], "mixte : sa part sur la ligne ne compte nulle part", p.get("ligne")))
                continue
            k = cle_ligne(p.get("ligne"))
            l = lignes.get(k) if k else None
            sans = p.get("compte") == "sans-ligne"
            par_ligne = bool(l and l.get("reelPostes") is True)
            if sans and par_ligne:
                avertis.append((p["no"], "DEUX FOIS : sans-ligne, et sa ligne additionne ses postes", p.get("ligne")))
            elif not sans and not par_ligne:
                # Le cas d'un réel FIXE : la ligne n'additionne pas ses postes, mais son réel fixe les comprend déjà ;
                # compté une fois si l'écart de ses lignes égale la somme des postes rangés là.
                nos = re.findall(r"\d+", texte(p.get("ligne"))) if re.match(r"^\s*l\.", texte(p.get("ligne")), re.I) else []
                ls = [lignes.get("l." + cle_no(n)) for n in nos]
                if ls and all(x is not None and texte(x.get("reelBase")) == "fixe" and x.get("reelPostes") is not True for x in ls):
                    ecart = sum((x.get("reelFixe") or 0) - (x.get("montant") or 0) for x in ls)
                    cles = {"l." + cle_no(n) for n in nos}
                    meme = 0
                    for q in ch.get("postes") or []:
                        if not q or q.get("retire") or q.get("compte") != "sur-ligne" or q.get("etat") not in ETATS_AU_BILAN:
                            continue
                        qn = re.findall(r"\d+", texte(q.get("ligne")))
                        if qn and {"l." + cle_no(n) for n in qn} == cles and isinstance(q.get("montant"), (int, float)):
                            meme += q["montant"]
                    if ecart == meme:
                        fixes.append((p["no"], "compté une fois, par le réel fixe de %s (l'écart égale ses postes)" % ", ".join(sorted(cles))))
                        continue
                    avertis.append((p["no"], "réel fixe de %s : l'écart ne correspond pas à ses postes" % ", ".join(sorted(cles)), p.get("ligne")))
                    continue
                pourquoi = ("aucune ligne ne porte cette clé" if k and not l else "pas de ligne" if not k
                            else "sa ligne n'additionne pas ses postes (réel %s)" % texte(l.get("reelBase")))
                avertis.append((p["no"], "NE COMPTE PAS au prix ajusté : " + pourquoi, p.get("ligne")))
        print(nom.split(".", 1)[0].strip(), "—", len(lignes), "lignes ;", "aucun poste mal compté" if not avertis else "")
        for a in avertis:
            print("   poste", a[0], "|", a[1], "|", repr(a[2]))
        for a in fixes:
            print("   (vu) poste", a[0], "|", a[1])
    return 0


if __name__ == "__main__":
    sys.exit(main())
