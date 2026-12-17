r"""Le rapprochement ligne à ligne du métré et de la soumission (qui_fait_quoi.md, § 3, « La soumission client »).

LECTURE SEULE : rien n'est écrit, ni dans la base ni sur le disque (sauf --json, dans le dossier temporaire).

    python scripts\rapprochement_metre.py <N> [--avant <M>] [--vivant <fichier_vivant_projet.md>] [--json <fichier>]

Ce qu'il compte, dans le document de la soumission nº N (`mo` → sections → groupes → articles) :
  - les lignes du métré : les articles importés du Métré d'EG (leur identifiant dans `doc.metre.articles`, ou la
    marque `ajoutMetre`) — les sections et les groupes portent aussi la marque, mais ce ne sont pas des lignes ;
  - reportées : présentes, avec une quantité plus grande que zéro et un nom de produit ;
  - non incluses : celles que la rubrique « Lignes du métré non incluses » du fichier vivant nomme, avec leur raison ;
  - manquantes : (a) un identifiant importé qui n'est plus dans le document ; (b) une quantité à zéro, vide ou à
    calculer, ou un produit vide, sans raison au fichier vivant ; (c) avec --avant M (la révision précédente : une
    révision a un nouveau numéro ; une soumission à la corbeille se lit aussi), un nom de produit de la nº M qui n'est
    plus dans la nº N, sans raison au fichier vivant.
  Zéro manquante, sinon rien ne part.

La clé d'une ligne entre deux révisions : le nom du produit et son unité (les quantités d'un même produit, sommées sur
tous ses groupes) ; un article renommé paraît des deux côtés : Clara le juge.

La rubrique du fichier vivant, lue telle quelle (une ligne par produit ; le nom entre accents graves, puis l'unité
entre parenthèses, puis la raison) :
    ### Lignes du métré non incluses
    - `Pieux de beton` (un) : sans objet pour ce projet — la fondation est sur semelles (plan, f. 3).
    - `Plywood 5/8 standard` (un) [3.02.01, 3.02.01b] : retiré par décision — … (seulement dans ces groupes).
    - `a_w4gufuif` : retirée de la soumission le … — sa raison (un article retiré se nomme par son identifiant).
Les crochets, après l'unité : la raison ne vaut que pour les groupes nommés (le code du groupe,
celui que l'outil affiche) ; sans crochets, elle vaut pour le nom dans tous les groupes, et l'outil dit celles qui en
couvrent plus d'un. Un même nom peut avoir plusieurs lignes, chacune ses groupes et sa raison.
"""
import sys, os, re, io, json, argparse, datetime, collections, unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.append(ICI)
import chemins_clara as chemins  # noqa: E402 — Equipe_IA\scripts et Dossier Clients, trouvés depuis ce script
sys.path.insert(0, chemins.scripts_communs(ICI))
import soumission_base as sb  # noqa: E402  (la lecture de la base, le jeton lu par le module lui-même)

TITRE_RUBRIQUE = "### Lignes du métré non incluses"
try:
    DOSSIERS = chemins.dossier_clients(ICI)
except FileNotFoundError:
    DOSSIERS = ""


def norme(s):
    s = unicodedata.normalize("NFKC", s or "").replace("\u2019", "'").replace("\u00a0", " ")
    return re.sub(r"\s+", " ", s).strip().lower()


def nombre(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return float(str(v).replace(",", ".").replace(" ", ""))
    except ValueError:
        return None


def code_groupe(titre):
    m = re.search(r"\((\d+(?:\.\d+)+[a-z]?)\b", titre or "")
    return m.group(1) if m else (titre or "—")[:40]


def articles(doc):
    """Chaque article de doc.mo : (section, groupe, article)."""
    for s in (doc.get("mo") or {}).get("sections") or []:
        for g in s.get("groupes") or []:
            for a in g.get("articles") or []:
                yield s, g, a


def lire_rubrique(chemin):
    """{(produit normé, unité normée) : [(groupes, raison), …]} ; unité None = toutes ; groupes None = tous
    (sinon, l'ensemble des codes de groupe normés que la ligne nomme entre crochets, après l'unité)."""
    if not chemin:
        return {}, None
    t = io.open(chemin, encoding="utf-8").read()
    i = t.find(TITRE_RUBRIQUE)
    if i < 0:
        return {}, "pas de rubrique « %s »" % TITRE_RUBRIQUE[4:]
    bloc = t[i + len(TITRE_RUBRIQUE):]
    fin = re.search(r"\n#{1,3} ", bloc)
    bloc = bloc[:fin.start()] if fin else bloc
    r = {}
    for l in bloc.split("\n"):
        m = re.match(r"\s*- `([^`]+)`\s*(?:\(([^)]*)\))?\s*(?:\[([^\]]*)\])?\s*:\s*(.+)", l)
        if m:
            groupes = None
            if m.group(3) is not None:
                groupes = frozenset(norme(c) for c in m.group(3).split(",") if c.strip())
            cle = (norme(m.group(1)), norme(m.group(2)) if m.group(2) else None)
            r.setdefault(cle, []).append((groupes, m.group(4).strip()))
    return r, None


def trouver(rub, produit, unite, code=None):
    """(raison, groupes de la ligne qui la donne) ; code None : la première raison du nom, quels que soient ses
    groupes (un nom disparu de la révision précédente n'a plus de groupe) ; (None, None) sinon."""
    for cle in ((norme(produit), norme(unite)), (norme(produit), None)):
        for groupes, texte in rub.get(cle, []):
            if code is None or groupes is None or norme(code) in groupes:
                return texte, groupes
    return None, None


def raison(rub, produit, unite, code=None):
    return trouver(rub, produit, unite, code)[0]


def vivant_du_dossier(dossier):
    if not dossier or not DOSSIERS or not os.path.isdir(DOSSIERS):
        return None
    for nom in sorted(os.listdir(DOSSIERS)):
        if nom.startswith(dossier + ". "):
            p = os.path.join(DOSSIERS, nom, "03. Soumission Client", "fichier_vivant_projet.md")
            return p if os.path.exists(p) else None
    return None


def par_nom(doc):
    """{(produit normé, unité normée) : [produit affiché, unité, quantité sommée, nombre d'articles]}"""
    d = {}
    for s, g, a in articles(doc):
        k = (norme(a.get("produit")), norme(a.get("unite")))
        e = d.setdefault(k, [a.get("produit") or "", a.get("unite") or "", 0.0, 0])
        e[2] += nombre(a.get("qte")) or 0.0
        e[3] += 1
    return d


def main():
    p = argparse.ArgumentParser(description="Le rapprochement du métré et de la soumission (lecture seule).")
    p.add_argument("n", type=int)
    p.add_argument("--avant", type=int, help="la révision précédente (son numéro de soumission)")
    p.add_argument("--vivant", help="le fichier vivant du projet (par défaut : celui du dossier de la soumission)")
    p.add_argument("--json", help="le détail en JSON, dans le dossier temporaire")
    a = p.parse_args()
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    if a.json and sb.expose(a.json):
        sys.exit("REFUS : %s est dans le dossier partagé (OneDrive) ; le détail va au dossier temporaire." % a.json)
    sv = sb.Serveur(sb.adresse_courante(None))
    rep = sv.lire(a.n)
    doc = rep["doc"]
    quand = datetime.datetime.now()
    vivant = a.vivant or vivant_du_dossier(doc.get("dossier"))
    rub, avis = lire_rubrique(vivant)

    importes = list((doc.get("metre") or {}).get("articles") or [])
    tous = list(articles(doc))
    par_id = {x[2].get("id"): x for x in tous}
    du_metre = [x for x in tous if x[2].get("id") in set(importes) or x[2].get("ajoutMetre")]
    # Un article importé puis retiré de la soumission n'a plus de nom : la rubrique le nomme par son identifiant.
    absents_tous = [i for i in importes if i not in par_id]
    absents = [i for i in absents_tous if (norme(i), None) not in rub]
    reportees, non_incluses, a_calculer = [], [], []
    for s, g, art in du_metre:
        q = nombre(art.get("qte"))
        ligne = {"code": code_groupe(g.get("titre")), "groupe": g.get("titre"), "produit": art.get("produit"),
                 "unite": art.get("unite"), "qte": art.get("qte"), "id": art.get("id"),
                 "ajoutMetre": art.get("ajoutMetre")}
        r, groupes_r = trouver(rub, art.get("produit"), art.get("unite"), ligne["code"])
        if q and q > 0 and (art.get("produit") or "").strip():
            reportees.append(ligne)
        elif r:
            ligne["raison"] = r
            ligne["sans_groupe"] = groupes_r is None
            non_incluses.append(ligne)
        else:
            a_calculer.append(ligne)

    disparus, changes = [], []
    avant_info = None
    if a.avant:
        rep0 = sv.lire(a.avant)
        doc0 = rep0["doc"]
        avant_info = (a.avant, doc0.get("revision"), rep0.get("supprime"))
        n0, n1 = par_nom(doc0), par_nom(doc)
        for k, (prod, un, q, c) in sorted(n0.items()):
            if k not in n1:
                r = raison(rub, prod, un)
                disparus.append({"produit": prod, "unite": un, "qte_avant": q, "raison": r})
            elif abs(n1[k][2] - q) > 1e-9:
                changes.append({"produit": prod, "unite": un, "qte_avant": q, "qte": n1[k][2]})
    disparus_sans = [d for d in disparus if not d["raison"]]
    manquantes = len(absents) + len(a_calculer) + len(disparus_sans)

    w = sys.stdout.write
    w("RAPPROCHEMENT DU MÉTRÉ — soumission nº %d (%s, dossier %s), lu le %s à %d h %02d%s\n" % (
        a.n, doc.get("revision"), doc.get("dossier"), quand.strftime("%Y-%m-%d"), quand.hour, quand.minute,
        " — À LA CORBEILLE" if rep.get("supprime") else ""))
    w("  le métré lié : %s (projet du Métré nº %s ; %d identifiants importés)\n" % (
        (doc.get("metre") or {}).get("nom") or "aucun", (doc.get("metre") or {}).get("projet") or "—", len(importes)))
    w("  le fichier vivant lu : %s%s\n" % (vivant or "aucun", (" — " + avis) if avis else ""))
    w("\n| Lignes du métré | Reportées | Non incluses (raison au fichier vivant) | Manquantes |\n")
    w("|---:|---:|---:|---:|\n")
    w("| %d | %d | %d | %d |\n" % (len(du_metre) + len(absents_tous), len(reportees),
                                   len(non_incluses) + len(absents_tous) - len(absents), manquantes))
    w("\n  Manquantes : %d identifiants importés absents du document ; %d à zéro, vides ou sans produit, sans raison ;"
      " %d noms de la révision précédente disparus sans raison.\n" % (len(absents), len(a_calculer), len(disparus_sans)))
    if avant_info:
        w("  Révision précédente : nº %d (%s)%s — %d noms disparus (%d avec leur raison), %d quantités changées.\n" % (
            avant_info[0], avant_info[1], " — à la corbeille" if avant_info[2] else "", len(disparus),
            len(disparus) - len(disparus_sans), len(changes)))
    w("  VERDICT : %s\n" % ("zéro manquante" if manquantes == 0 else "%d manquantes — rien ne part" % manquantes))
    if a_calculer:
        w("\nÀ zéro, vides ou sans produit, par recette (le code du groupe) :\n")
        par = collections.defaultdict(list)
        for l in a_calculer:
            par[l["code"]].append(l)
        for code in sorted(par):
            w("  %s — %s\n" % (code, par[code][0]["groupe"]))
            for l in par[code]:
                w("      %-60s %-6s qte=%s\n" % ((l["produit"] or "(vide)")[:60], l["unite"] or "", l["qte"]))
    if absents:
        w("\nIdentifiants importés absents du document : %s\n" % ", ".join(absents))
    if disparus:
        w("\nNoms de la nº %d absents de la nº %d :\n" % (a.avant, a.n))
        for d in disparus:
            w("  %-60s %-6s qte avant=%g%s\n" % (d["produit"][:60], d["unite"], d["qte_avant"],
                                                   ("  → " + d["raison"]) if d["raison"] else ""))
    if changes:
        w("\nQuantités changées (nº %d → nº %d) :\n" % (a.avant, a.n))
        for c in changes:
            w("  %-60s %-6s %g → %g\n" % (c["produit"][:60], c["unite"], c["qte_avant"], c["qte"]))
    if non_incluses:
        w("\nNon incluses, avec leur raison :\n")
        for l in non_incluses:
            w("  %-60s %-6s [%s] → %s\n" % ((l["produit"] or "")[:60], l["unite"] or "", l["code"], l["raison"]))
        # Une raison sans groupe vaut pour le nom dans tous les groupes : un zéro accidentel d'un autre groupe y
        # passerait. Celles qui couvrent déjà plus d'un groupe se disent, pour qu'on les restreigne.
        larges = collections.defaultdict(set)
        for l in non_incluses:
            if l.get("sans_groupe"):
                larges[(l["produit"] or "", l["unite"] or "")].add(l["code"])
        larges = {k: v for k, v in larges.items() if len(v) > 1}
        if larges:
            w("\nRaisons sans groupe qui couvrent plusieurs groupes (à restreindre : « [code, …] » après l'unité) :\n")
            for (prod, un), codes in sorted(larges.items()):
                w("  %-60s %-6s %s\n" % (prod[:60], un, ", ".join(sorted(codes))))
    if a.json:
        with io.open(a.json, "w", encoding="utf-8") as fh:
            json.dump({"n": a.n, "avant": a.avant, "lu": quand.isoformat(timespec="seconds"),
                       "reportees": reportees, "non_incluses": non_incluses, "a_calculer": a_calculer,
                       "absents": absents, "disparus": disparus, "changes": changes}, fh, ensure_ascii=False, indent=1)
    return 0 if manquantes == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
