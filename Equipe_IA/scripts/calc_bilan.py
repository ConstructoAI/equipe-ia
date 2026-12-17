"""calc_bilan.py — Le prix ajusté d'un chantier du module Extras, calculé comme la page Extras (le prix du contrat, les
écarts des lignes du devis, les travaux ajoutés sans ligne), pour le comparer au dernier bilan envoyé au client — le
troisième des contrôles d'Éric — et pour vérifier un plan AVANT de l'écrire : `--plan plan.json` applique en mémoire
des postes neufs et des changements de fiches. LECTURE SEULE. Aucune donnée dans ce fichier.

    python -X utf8 -B scripts/calc_bilan.py 101 [--plan <plan.json HORS OneDrive>]

plan.json : {"ajouter": [ {fiche de poste}, … ], "modifier": [ {"sorte": "poste"|"ligne", "id": N, "champs": {…}}, … ]}
Les règles de la page (à revoir si la page change) : un poste compte au bilan si son état est approuvé, en attente,
budget ou crédit, et son compte « sans ligne », « sur une ligne », « dans un budget », « déduit » ou mixte ; il s'ajoute
au réel de sa ligne (« l. N ») ; un poste « sans ligne » s'ajoute aux travaux ajoutés ; le réel d'une ligne part du devis
(« devis »), d'un montant tapé (« fixe ») ou de zéro, plus ses postes si « reelPostes » ; son écart = réel − au devis.
La console montre les montants : ils ne partent ni au fil ni dans OneDrive. Il lit le module par
Clara\\scripts\\extras_base.py.
"""
import json
import re
import sys
import os

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..", "Clara", "scripts")))
import extras_base as eb  # noqa: E402

COMPTES_AU_BILAN = {"sans-ligne", "sur-ligne", "budget", "deduit"}
ETATS_AU_BILAN = {"approuve", "attente", "budget", "credit"}


def cle_ligne(t):
    return re.sub(r"\s+", "", str(t or "")).lower()


def cle_no(t):
    return re.sub(r"^0+(?=\d)", "", cle_ligne(t))


def ent(v):
    return int(v) if isinstance(v, (int, float)) else 0


def calc(postes, lignes, prix):
    par_ligne, ajoutes = {}, 0
    for p in postes:
        m = p.get("montant") if isinstance(p.get("montant"), (int, float)) else None
        mixte = p.get("compte") == "mixte"
        compte = p.get("etat") in ETATS_AU_BILAN and (mixte or p.get("compte") in COMPTES_AU_BILAN)
        au_bilan = m if (compte and m is not None) else 0
        part = ent(p.get("partLigne")) if (mixte and compte) else 0
        if mixte:
            n = re.search(r"l\.\s*(\d+)", str(p.get("ligne") or ""), re.I)
            if n and part:
                k = "l." + cle_no(n.group(1))
                par_ligne[k] = par_ligne.get(k, 0) + part
            ajoutes += au_bilan - part
        else:
            if au_bilan:
                k = cle_ligne(p.get("ligne"))
                par_ligne[k] = par_ligne.get(k, 0) + au_bilan
            if p.get("compte") == "sans-ligne":
                ajoutes += au_bilan
    ecarts, detail = 0, {}
    for l in lignes:
        base, avec = str(l.get("reelBase") or ""), l.get("reelPostes") is True
        if not (base or avec):
            continue
        reel = ent(l.get("montant")) if base == "devis" else ent(l.get("reelFixe")) if base == "fixe" else 0
        if avec:
            reel += par_ligne.get("l." + cle_no(l.get("no")), 0)
        e = reel - ent(l.get("montant"))
        ecarts += e
        detail[str(l.get("no"))] = (reel, e)
    return {"prix": prix, "ecarts": ecarts, "ajoutes": ajoutes, "ajuste": (prix or 0) + ecarts + ajoutes, "lignes": detail}


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    aide = "-h" in sys.argv or "--help" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    plan_f = sys.argv[sys.argv.index("--plan") + 1] if "--plan" in sys.argv[:-1] else None
    if plan_f in args:
        args.remove(plan_f)
    if aide or len(args) != 1:
        print(__doc__)
        return 0 if aide else 2
    plan = json.load(open(plan_f, encoding="utf-8")) if plan_f else None
    sv = eb.sb.Serveur(eb.sb.SITE)
    c = eb.trouver_chantier(eb.donnees(sv), args[0])
    postes = [dict(p) for p in eb.vivantes(c.get("postes"))]
    lignes = [dict(l) for l in eb.vivantes(c.get("lignes"))]
    prix = (c.get("classeur") or {}).get("sousTotalDevis")
    avant = calc(postes, lignes, prix)
    print("%s — prix du contrat %s ; écarts des lignes %s ; ajoutés sans ligne %s ; PRIX AJUSTÉ %s"
          % (c.get("nom"), eb.dollars(prix), eb.dollars(avant["ecarts"]), eb.dollars(avant["ajoutes"]), eb.dollars(avant["ajuste"])))
    if prix is None:
        print("  (le prix du contrat n'est pas inscrit au classeur : à la page, par une personne)")
    if not plan:
        return
    pris = {eb.no_cle(p.get("no")) for p in postes}
    for f in plan.get("ajouter", []):
        if eb.no_cle(f.get("no")) in pris:
            sys.exit("le nº %s est déjà pris" % f.get("no"))
        postes.append(dict(f))
    for m in plan.get("modifier", []):
        liste = postes if m["sorte"] == "poste" else lignes
        cible = [x for x in liste if int(x.get("id", -1)) == int(m["id"])]
        if not cible:
            sys.exit("introuvable : %s %s" % (m["sorte"], m["id"]))
        cible[0].update(m["champs"])
    apres = calc(postes, lignes, prix)
    print("après le plan : écarts des lignes %s ; ajoutés sans ligne %s ; PRIX AJUSTÉ %s"
          % (eb.dollars(apres["ecarts"]), eb.dollars(apres["ajoutes"]), eb.dollars(apres["ajuste"])))
    for no in sorted(set(apres["lignes"]) | set(avant["lignes"]), key=lambda x: int(x) if x.isdigit() else 0):
        if apres["lignes"].get(no) != avant["lignes"].get(no):
            print("   l. %s : écart %s → %s" % (no, eb.dollars((avant["lignes"].get(no) or (0, None))[1]),
                                                eb.dollars((apres["lignes"].get(no) or (0, None))[1])))


if __name__ == "__main__":
    sys.exit(main())
