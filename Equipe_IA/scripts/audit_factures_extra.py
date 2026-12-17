"""audit_factures_extra.py — Les factures « extra » des fournisseurs, comptées au module Extras : à leur ligne ou à
leur poste, sans oubli ni double compte. Le premier des contrôles d'Éric sur le module Extras, chantier par chantier.
LECTURE SEULE : rien n'est écrit dans la base ni au module. Aucune donnée dans ce fichier.

    python -X utf8 -B scripts/audit_factures_extra.py 101 102 [--json <fichier HORS OneDrive>]

Pour chaque chantier du module (par son numéro de dossier) :
  A. la base (compta_base) : les factures marquées extra dont le chantier de la Comptabilité est un des noms reliés au
     chantier du module (ses réglages, « compta ») ; pour l'oubli, celles marquées extra sous un nom voisin ;
  B. le module : ses factures extra (facturesExtra), « À présenter » (aPresenter), les liens facture-poste (le champ
     « factures » des postes), les factures sans montant, les présentations ;
  C. pour chaque facture : où elle compte (liée à un poste ; à présenter ; présentée ; nulle part) et les écarts :
     absente du module, sans sous-total, liée deux fois, liée au poste d'un autre chantier, liée à un poste qui ne se
     facture pas, à présenter alors que son extra a un poste au prix fixé (le double compte), son extra sans poste ;
  D. les lignes du devis au réel « fixe » (un montant tapé), à recouper avec les factures.
Le rattachement d'une facture à un poste par son nom est un indice, pas une preuve : il se vérifie au texte du poste
(son titre, son texte, son calcul nomment la facture ; son prix en est tiré) avant tout lien.
La console montre les montants : ils ne partent ni au fil ni dans OneDrive (« --json » refuse un chemin dans OneDrive
ou dans le dossier partagé). Il lit le module par Clara\\scripts\\extras_base.py, et les factures par compta_base.py.
"""
import json
import os
import re
import sys
import unicodedata

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.normpath(os.path.join(ICI, "..", "Clara", "scripts")))
import compta_base as cb  # noqa: E402
import extras_base as eb  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

GENERIQUES = {"chalet", "maison", "projet", "chantier", "residence"}


def plier(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    return " ".join("".join(c for c in s if unicodedata.category(c) != "Mn").casefold().split())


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


def no_de_extra(ex):
    m = re.match(r"^\s*(\d{1,3}[a-z]?)\s*[-–—.]\s*", str(ex or ""), re.I)
    return m.group(1) if m else ""


def main():
    aide = "-h" in sys.argv or "--help" in sys.argv
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    if aide or not args:
        print(__doc__)
        return 0 if aide else 2
    sortie = hors_onedrive(sys.argv[sys.argv.index("--json") + 1], "montants") if "--json" in sys.argv[:-1] else None
    if sortie in args:
        args.remove(sortie)
    url, _ = cb.adresse(None)
    cle = cb.jeton()
    cle = cle[0] if isinstance(cle, tuple) else cle
    F, _n = cb.factures_de_la_base(url, cle)
    sv = eb.sb.Serveur(eb.sb.SITE)
    D = eb.donnees(sv)
    tous = D.get("chantiers") or []
    rapport = {}
    for nnn in args:
        c = eb.trouver_chantier(D, nnn)
        reg = c.get("reglages") or {}
        noms = {plier(x) for x in (reg.get("compta") or [])}
        postes = eb.vivantes(c.get("postes"))
        par_no = {eb.no_cle(p.get("no")): p for p in postes}
        lie = {}
        for p in postes:
            for fid in p.get("factures") or []:
                lie.setdefault(int(fid), []).append(p)
        for autre in tous:
            if autre.get("id") == c.get("id"):
                continue
            for p in eb.vivantes(autre.get("postes")):
                for fid in p.get("factures") or []:
                    lie.setdefault(int(fid), []).append(dict(p, _chantier=autre.get("nom")))
        fx = {int(f["id"]): f for f in (c.get("facturesExtra") or []) if f.get("id") is not None}
        ap = {int(x["id"]): x for x in (c.get("aPresenter") or []) if x.get("type") == "facture" and x.get("id") is not None}
        sans_montant = {int(f["id"]) for f in (c.get("facturesSansMontant") or []) if f.get("id") is not None}
        presentees = set()
        for pr in c.get("presentations") or []:
            for l in (pr.get("lignes") or []) if isinstance(pr, dict) else []:
                if isinstance(l, dict) and l.get("type") == "facture" and l.get("id") is not None:
                    presentees.add(int(l["id"]))
        base = [f for f in F if (f.get("extra") or "").strip() and plier(f.get("chantier")) in noms]
        mots = [m for m in re.findall(r"[a-z]{4,}", plier(c.get("nom")).split("(")[0]) if m not in GENERIQUES]
        voisines = [f for f in F if (f.get("extra") or "").strip() and plier(f.get("chantier")) not in noms
                    and any(m in plier(f.get("chantier")) for m in mots)]
        print("=" * 118)
        print("%s — réglages « compta » : %s ; postes : %d ; factures extra : base %d, module %d ; à présenter : %d"
              % (c.get("nom"), sorted(reg.get("compta") or []), len(postes), len(base), len(fx), len(ap)))
        if voisines:
            print("  ⚠ OUBLI POSSIBLE — marquées extra sous un nom voisin, que le module ne relie pas :")
            for f in voisines:
                print("     %s %s %s | chantier « %s » | extra « %s »" % (f.get("date"), f.get("fournisseur"), f.get("numero"),
                                                                        f.get("chantier"), f.get("extra")))
        lignes_rapport, ids_base = [], set()
        for f in sorted(base, key=lambda x: (x.get("date") or "", x.get("fournisseur") or "")):
            cand = [i for i, m in fx.items() if (m.get("numero") or "") == (f.get("numero") or "")
                    and plier(m.get("fournisseur")) == plier(f.get("fournisseur")) and (m.get("date") or "") == (f.get("date") or "")]
            fid = cand[0] if len(cand) == 1 else None
            if fid is not None:
                ids_base.add(fid)
            ex = (f.get("extra") or "").strip()
            no = no_de_extra(ex)
            p_nom = par_no.get(eb.no_cle(no)) if no else None
            if p_nom is None and plier(ex) not in ("oui", ""):
                for p in postes:
                    if plier(ex) in plier(p.get("titre")) or plier(p.get("titre")) in plier(ex):
                        p_nom = p
                        break
            liens = lie.get(fid, []) if fid is not None else []
            ou = []
            if liens:
                ou.append("liée : " + " ; ".join("poste %s (%s)%s" % (p.get("no"), p.get("etat"),
                                                                      (" — AUTRE CHANTIER " + p["_chantier"]) if p.get("_chantier") else "")
                                                   for p in liens))
            if fid in ap:
                ou.append("à présenter")
            if fid in presentees:
                ou.append("présentée")
            if fid in sans_montant:
                ou.append("sans montant")
            ecarts = []
            if fid is None:
                ecarts.append("ABSENTE du module (ou ambiguë)")
            if f.get("sous_total") in (None, "", 0):
                ecarts.append("SANS SOUS-TOTAL dans la base")
            if fid is not None and (fx[fid].get("avantTaxes") or {}).get("source") != "sous_total":
                ecarts.append("l'avant-taxes pris sur « %s »" % (fx[fid].get("avantTaxes") or {}).get("source"))
            if len(liens) > 1:
                ecarts.append("LIÉE DEUX FOIS")
            if any(p.get("_chantier") for p in liens):
                ecarts.append("LIÉE AU POSTE D'UN AUTRE CHANTIER")
            if liens and not any(p.get("etat") in ("approuve", "attente") for p in liens if not p.get("_chantier")):
                ecarts.append("liée à un poste qui ne se facture pas : présentée NULLE PART")
            if liens and fid in ap:
                ecarts.append("DOUBLE : liée ET à présenter")
            if fid in ap and not liens and p_nom is not None and p_nom.get("etat") in ("approuve", "attente"):
                ecarts.append("DOUBLE COMPTE POSSIBLE : à présenter, alors que le poste %s (indice par le nom) est « %s »"
                              % (p_nom.get("no"), p_nom.get("etat")))
            if p_nom is None and not liens:
                ecarts.append("aucun poste au module pour son extra « %s »" % ex)
            if not ou and fid is not None:
                ecarts.append("COMPTÉE NULLE PART")
            lignes_rapport.append({"id": fid, "date": f.get("date"), "fournisseur": f.get("fournisseur"),
                                   "numero": f.get("numero"), "extra": ex, "sous_total": f.get("sous_total"),
                                   "poste_du_nom": (p_nom or {}).get("no"), "ou": ou, "ecarts": ecarts})
            print("  %-10s %-26s %-14s ST %-11s | extra « %s » → poste %s | %s%s" % (
                f.get("date"), (f.get("fournisseur") or "")[:26], (f.get("numero") or "")[:14], f.get("sous_total"),
                ex[:40], (p_nom or {}).get("no") or "—", " ; ".join(ou) or "—",
                ("\n      ⚠ " + " | ".join(ecarts)) if ecarts else ""))
        surplus = [i for i in fx if i not in ids_base]
        if surplus:
            print("  ⚠ au module mais pas trouvées dans la base sous ces noms :",
                  [(fx[i].get("fournisseur"), fx[i].get("numero")) for i in surplus])
        fixes = [l for l in eb.vivantes(c.get("lignes")) if (l.get("reelBase") or "") == "fixe"]
        if fixes:
            print("  Lignes du devis au réel « fixe » (à recouper avec les factures) :")
            for l in sorted(fixes, key=lambda x: int(x.get("no")) if str(x.get("no")).isdigit() else 0):
                print("     l. %s %-11s au devis %s | réel fixe %s | %s" % (l.get("no"), l.get("nature"), eb.dollars(l.get("montant")),
                                                                         eb.dollars(l.get("reelFixe")), (l.get("libelle") or "")[:70]))
        print("  Postes qui lient des factures : %s" % ([(p.get("no"), p.get("etat"), p.get("factures"))
                                                       for p in postes if p.get("factures")] or "aucun"))
        rapport[nnn] = {"chantier": c.get("nom"), "factures": lignes_rapport, "surplus_module": surplus}
    if sortie:
        json.dump(rapport, open(sortie, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("\ngardé dans", sortie)


if __name__ == "__main__":
    sys.exit(main())
