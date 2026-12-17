# -*- coding: utf-8 -*-
"""Le Résumé du dossier, dans la carte du CRM d'Entrepreneur Général — par Clara.

Le texte se montre en tête de la carte du CRM, « Résumé du dossier » ; il passe par la route du Résumé des Soumissions
(l'onglet « Résumé », caché dans la page). Dans ce script, « l'onglet » veut dire ce texte en ligne.

La méthode : le résumé est TIRÉ du fichier vivant, qui reste la référence — il ne peut donc pas en diverger. Les
fonctions de lecture du fichier vivant (les rubriques du gabarit) sont dans `lecture_vivant.py`, à côté.

Six parties : le projet · où on en est · les fournisseurs · à régler en premier · ce qui attend qui · les dates. En
tête : « tiré du fichier vivant du <date, heure> ». Il n'ajoute RIEN : chaque ligne est une phrase ou une cellule du
fichier vivant, raccourcie au besoin. Il retire les coordonnées (courriels, téléphones) et toute phrase qui porte un
prix au client ; les montants des fournisseurs restent (l'onglet est interne : jamais sur la page du client).

    python scripts\\resume_projet.py 101            écrit Clara\\resumes\\101_faits.md et dit sa taille
    python scripts\\resume_projet.py 101 --voir     le relevé à l'écran, rien d'écrit
    python scripts\\resume_projet.py 101 --verser   l'aperçu : contrôle Clara\\resumes\\101_resume.md et lit l'onglet (GET)
    python scripts\\resume_projet.py 101 --verser --ecrire     le verse dans l'onglet « Résumé » (PUT, une version de plus)
    (un essai : EG_SITE=http://127.0.0.1:PORT, un dossier de la plage 900-999, et --fichier <le texte à verser>)

Ce script TIRE LES FAITS (`<NNN>_faits.md`) ; Clara rédige le résumé elle-même à partir d'eux (`<NNN>_resume.md`) :
simple, propre et cohérent — des phrases courtes et complètes, une action = un responsable, un verbe, une date, rien
deux fois —, sans rien inventer, chaque fait pris au fichier vivant. Un relevé mécanique, versé tel quel, couperait des
phrases et répéterait les mêmes faits sous plusieurs personnes.

LECTURE SEULE dans le dossier du projet. Seul s'écrit `Clara\\resumes\\<NNN>_faits.md` (UTF-8 sans BOM, LF).

L'envoi : `--verser` envoie le résumé rédigé (`<NNN>_resume.md`) par PUT /soumission/api/dossiers/<NNN>/resume
{ texte, auteur }, au jeton d'Eve par `soumission_base.Serveur` (acces_base ; jamais affiché ; aucune redirection ; en
essai, EG_SITE et le jeton d'essai seuls). Sans `--ecrire`, rien ne s'écrit : les contrôles et la lecture de l'onglet
(GET). Un texte identique répond « inchangé ». L'onglet ne montre que des titres (#), des puces d'UNE ligne (« - »),
des paragraphes et du **gras** : un tableau, une puce coupée sur deux lignes, une liste numérotée ou de l'italique s'y
montreraient mal — refusés. Refusés aussi : une coordonnée, une phrase de prix au client, le mot « échoir » (dire
« expirer »).

L'auteur : « Clara (<le nom du poste au profil de l'entreprise>) », tiré du poste de cette machine ; `--auteur` le
remplace (par exemple « Clara (poste du Dirigeant) »).
"""
import argparse
import datetime
import io
import os
import re
import sys

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.realpath(os.path.abspath(__file__)))
if ICI not in sys.path:
    sys.path.append(ICI)
import lecture_vivant as lv  # noqa: E402 (la lecture du fichier vivant)
import chemins_clara as chemins  # noqa: E402

SORTIE = os.path.normpath(os.path.join(ICI, "..", "resumes"))
SCRIPTS_COMMUNS = chemins.scripts_communs(ICI)  # Equipe_IA\scripts (entreprise, soumission_base)
if SCRIPTS_COMMUNS not in sys.path:
    sys.path.append(SCRIPTS_COMMUNS)
import entreprise  # noqa: E402 (le profil de l'entreprise : ses personnes, ses postes)

ROUTE_RESUME = "/soumission/api/dossiers/%s/resume"
RE_ECHOIR = re.compile(r"\béch(?:oir|oit|oient|oira|oiront|u|ue|us|ues)\b", re.I)
TAILLE_MAX = 20000  # la borne de l'onglet : 20 000 caractères au plus
EQUIPE_IA = ["Eve", "Clara", "Jessica", "Paul", "Mathieu", "Éric", "Hélène", "Gabriel"]


def _auteur():
    """« Clara (<le poste>) » : le nom du poste de cette machine au profil de l'entreprise ; « Clara » s'il n'y est pas."""
    nom = (entreprise.poste_de_la_session().get("nom") or "").strip()
    return "Clara (%s)" % nom if nom else "Clara"


def _gens():
    """Les prénoms qu'une prochaine étape ou une case du § 4 peut nommer : les personnes du profil de l'entreprise,
    puis l'équipe IA."""
    prenoms = [(p.get("prenom") or "").strip() for p in entreprise.personnes()]
    prenoms = [p for p in prenoms if p]
    return prenoms + [n for n in EQUIPE_IA if n not in prenoms]


AUTEUR = _auteur()
GENS = _gens()
MOIS = r"(?:janv|févr|fevr|mars|avr|mai|juin|juil|août|aout|sept|oct|nov|déc|dec)"

RE_COURRIEL = re.compile(r"\s*\(?\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b\)?")
RE_TEL = re.compile(r"\(?\b\d{3}\)?[ .-]\d{3}[ .-]\d{4}\b(?:,?\s*poste\s*\d+)?")
RE_PRIX_CLIENT = re.compile(r"prix (?:au |de vente au |)client|au client\b|total client|prix de vente|taxes comprises.*n[º°] ?\d",
                            re.I)


def propre(s):
    """Sans coordonnées, sans renvois de section, les blancs resserrés."""
    s = RE_COURRIEL.sub("", s)
    s = RE_TEL.sub("[tél. au carnet]", s)
    s = re.sub(r"\(\s*(?:copie à\s*)?\)", "", s)
    return " ".join(s.split()).strip(" ,;")


def court(s, n=230):
    s = propre(s)
    if len(s) > n:
        s = s[:n - 1].rsplit(" ", 1)[0].rstrip(" ,;:") + "…"
    return s


def sans_prix_client(phr):
    return [p for p in phr if not ("$" in p and RE_PRIX_CLIENT.search(p))]


RE_FIN_PHRASE = re.compile(r"(?<=[.!?])(?<!\d\.)(?<!\bp\.)(?<!\bf\.)\s+(?=[A-ZÀÂÉÈÊÎÔÛÇ«])")
RE_ATTENTE = re.compile(r"\battend|à envoyer|à faire|à trancher|à confirmer|à valider|à redemander|demandée? à|"
                        r"décisions? à|relanc|la suite le|à son adresse|à reconfirmer|à décider|à préciser|"
                        r"reste tel quel|à corriger|qui (?:les )?fait", re.I)
RE_A_VENIR = re.compile(r"(?:la suite|d'ici|avant|au plus tard|jusqu'|relance|à partir|dès|échéance)\s*(?:le |au |du |à )?"
                        r"\(?\d{1,2}(?:er)? %s\.?" % MOIS, re.I)


def phrases(s):
    """Les phrases d'un texte, sans couper « 03. Soumission Client » ni « p. 4 »."""
    return [p.strip() for p in RE_FIN_PHRASE.split(s) if p.strip()]


def nom_pour_humain(nom, texte):
    """« NNN. Client (adresse, ville) », comme le dossier ; un dossier sans adresse à son nom prend le lot et le
    bâtiment de l'en-tête du fichier vivant."""
    if "(" in nom:
        return nom
    m = re.search(r"\*\*Lot ([\d\s]+)", texte)
    lot = re.sub(r"\D", "", m.group(1)) if m else ""
    if len(lot) >= 4:
        lot = "{:,}".format(int(lot)).replace(",", " ")
    bat = re.search(r"Bâtiment\s*:\s*\*\*(.+?)\*\*", texte)
    bat = lv.nettoyer(bat.group(1)) if bat else ""
    morceaux = [x for x in ("lot " + lot if lot else "", bat) if x]
    return "%s (%s)" % (nom, ", ".join(morceaux)) if morceaux else nom


def heure_fichier(chemin):
    t = datetime.datetime.fromtimestamp(os.path.getmtime(chemin))
    return t.strftime("%Y-%m-%d à %H h %M").replace(" à 0", " à ").replace(" h 0", " h 0")


def fin_de(s, n=170):
    """La FIN d'une cellule (son dernier état), coupée à un mot, précédée de « … »."""
    s = propre(s)
    if len(s) <= n:
        return s
    bout = s[-n:]
    return "…" + bout[bout.find(" ") + 1:] if " " in bout else "…" + bout


def pluriel(n, mot):
    return "%d %s" % (n, mot if n < 2 else mot + "s")


def morceaux_de(s):
    """Les morceaux d'un texte coupé aux « ; » — jamais à l'intérieur de parenthèses ni de guillemets."""
    sortie, cur, prof = [], "", 0
    i = 0
    while i < len(s):
        c = s[i]
        if c in "(«":
            prof += 1
        elif c in ")»" and prof:
            prof -= 1
        if s.startswith(" ; ", i) and prof == 0:
            sortie.append(cur.strip())
            cur = ""
            i += 3
            continue
        cur += c
        i += 1
    if cur.strip():
        sortie.append(cur.strip())
    return sortie


def gras_lisible(g):
    """Le titre en gras d'une puce, avec le point d'une abréviation de mois que titre_court() a retiré."""
    return g + "." if re.search(r"\b%s$" % MOIS, g) else g


def paragraphe_etape(lignes):
    """Le paragraphe « Prochaine étape » : son titre (avec sa date), ses phrases d'introduction et, s'il est tenu par
    personne, ses puces (« - **Prénom** : … »)."""
    i = lv.ligne_qui(lignes, r"^\*\*prochaine etape")
    if i is None:
        return "", [], []
    bloc = []
    for l in lignes[i:]:
        if not l.strip():
            break
        bloc.append(l)
    premiere = next((k for k, l in enumerate(bloc) if re.match(r"^\s*- ", l)), None)
    tete, suite = (bloc, []) if premiere is None else (bloc[:premiere], bloc[premiere:])
    puces = lv.elements(suite) if suite else []
    brut = " ".join(l.strip() for l in tete)
    m = re.match(r"^\*\*(Prochaine étape[^*]*?)\s*:?\s*\*\*\s*:?\s*", brut)
    titre = lv.nettoyer(m.group(1)) if m else "Prochaine étape"
    corps = lv.nettoyer(brut[m.end():] if m else brut)
    return titre, sans_prix_client([lv.majuscule(p) for p in phrases(corps)]), puces


def table_par_entete(lignes, *mots):
    for t in lv.tableaux(lignes):
        ent = " ".join(lv.sans_accents(c) for c in t["entete"])
        if all(m in ent for m in mots):
            return t
    return None


def construire(nom):
    dossier = os.path.join(lv.DOSSIER_CLIENTS, nom)
    chemin = os.path.join(dossier, "03. Soumission Client", "fichier_vivant_projet.md")
    with io.open(chemin, encoding="utf-8-sig") as fh:
        texte = fh.read()
    lignes = texte.splitlines()
    rubs = lv.rubriques(lignes)
    humain = nom_pour_humain(nom, texte)
    out = []
    maj = re.search(r"Dernière mise à jour\s*:\s*\*\*(.+?)\*\*", texte)
    out.append("# %s — Résumé du projet" % humain)
    out.append("")
    out.append("_Tiré du fichier vivant du %s%s, par %s. Le fichier vivant fait foi : ce résumé n'y ajoute rien. "
               "Interne seulement._" % (heure_fichier(chemin),
                                        " (« Dernière mise à jour » : %s)" % lv.nettoyer(maj.group(1)) if maj else "",
                                        AUTEUR))

    out += ["", "## 1. Le projet", ""]
    for etiquette in ("Client", "Bâtiment"):
        m = re.search(etiquette + r"\s*:\s*\*\*(.+?)\*\*", texte)
        if m and "[" not in m.group(1):
            out.append("- **%s** : %s" % (etiquette, propre(lv.nettoyer(m.group(1)))))
    _, corps_1 = lv.rubrique(rubs, "le projet", niveau=2)
    travaux = next((e for e in lv.elements(corps_1 or [])
                    if e["gras"] in ("Construction neuve", "Rénovation", "Agrandissement")), None)
    if travaux:
        out.append("- **%s** : %s" % (travaux["gras"], court(travaux["reste"], 400)))
    plan = re.search(r"\*\*Le plan de référence — `([^`]+)`", texte)
    if plan:
        out.append("- **Plan de référence** : `%s`" % plan.group(1))
    mention = None
    for l in lignes:
        m = re.match(r"^\s*(✔|✅|⚠️?|🔴)\s*\*\*(.+?)\*\*", l)
        g = lv.sans_accents(m.group(2)) if m else ""
        if m and re.search(r"la mention est (absente|presente)", g):
            mention = lv.nettoyer(m.group(2))
    if mention:
        out.append("- **« Pour approbation »** : %s" % mention)
    for t in lv.tableaux(corps_1 or []):
        for r in t["rangs"]:
            if r and "concept" in lv.sans_accents(r[0]) and len(r) > 1 and r[1] and "[" not in r[1]:
                out.append("- **Conception** : %s" % court(r[1], 200))

    out += ["", "## 2. Où on en est", ""]
    titre_ou, corps_ou = lv.rubrique(rubs, "ou en est")
    if corps_ou is not None:
        out.append("**%s**" % lv.nettoyer(re.sub(r"\(lire en premier\)", "", titre_ou)).strip(" 📍"))
        for e in lv.elements(corps_ou)[:8]:
            out.append("- %s" % court(("**%s** — " % e["gras"] if e["gras"] else "") + e["reste"], 320))
        out.append("")
    titre_et, phr, puces = paragraphe_etape(lignes)
    if phr or puces:
        out.append("**%s**" % titre_et)
        total = 0
        for p in phr:
            if total > 3000:
                out.append("- … (la suite au fichier vivant)")
                break
            out.append("- %s" % court(p, 360))
            total += len(p)
        for e in puces:
            out.append("- %s" % court(("**%s** — " % gras_lisible(e["gras"]) if e["gras"] else "") + e["reste"], 1600))
    # Les phrases datées et les attentes se cherchent aussi dans les puces, morceau par morceau.
    morceaux = list(phr) + [lv.majuscule(x) for e in puces for x in morceaux_de(e["reste"])]
    histo = lv.rubrique(rubs, "historique")[1] or []
    derniers = [e for e in lv.elements(histo) if e["gras"] or e["reste"]]
    if derniers:
        d = derniers[-1]
        out.append("")
        out.append("**La dernière ligne de l'historique** : %s" % court(
            ("%s — " % d["gras"] if d["gras"] else "") + d["reste"], 420))

    # 3. Les fournisseurs
    out += ["", "## 3. Les fournisseurs", ""]
    _, corps_dp = lv.rubrique(rubs, "demandes de prix parties")
    tdp = table_par_entete(corps_dp or [], "fournisseur")
    if tdp:
        out.append("**Les demandes de prix parties** (%d)" % len(tdp["rangs"]))
        out.append("")
        out.append("| Volet | Fournisseur | Partie le | Où elle en est |")
        out.append("|---|---|---|---|")
        for r in tdp["rangs"]:
            if not r or not r[0]:
                continue
            fourn = propre(re.sub(r"\s*\(.*$", "", r[1])) if len(r) > 1 else ""
            quand = r[2] if len(r) > 2 else ""
            etat = fin_de(r[3], 170) if len(r) > 3 else ""
            out.append("| %s | %s | %s | %s |" % (court(r[0], 60), court(fourn, 70), court(quand, 40),
                                                 etat.replace("|", "/")))
        out.append("")
    _, corps_3 = lv.rubrique(rubs, "professionnels")
    vus = 0
    for t in lv.tableaux(corps_3 or []):
        ent = [lv.sans_accents(c) for c in t["entete"]]
        if not (any("montant" in c for c in ent) and any("fournisseur" in c for c in ent)):
            continue
        vus += 1
        out.append("**Les soumissions reçues**%s" % ("" if vus == 1 else " (suite)"))
        out.append("")
        garder = [i for i, c in enumerate(ent)
                  if any(k in c for k in ("volet", "section", "fournisseur", "recue", "montant", "report", "validite", "savoir"))]
        out.append("| " + " | ".join(t["entete"][i] for i in garder) + " |")
        out.append("|" + "---|" * len(garder))
        for r in t["rangs"]:
            if not r or not r[0]:
                continue
            out.append("| " + " | ".join(court(r[i], 150 if "savoir" in ent[i] else 70).replace("|", "/")
                                         if i < len(r) else "" for i in garder) + " |")
        out.append("")
    # Les autres soumissions, détaillées au fichier vivant : leurs titres en gras « Volet — Fournisseur, pièce ».
    autres = []
    for l in corps_3 or []:
        m = re.match(r"^\*\*([^*]+ — [^*]+)\*\*", l.strip())
        if m and not lv.sans_accents(m.group(1)).startswith(("les echeances", "cinq soumissions")):
            autres.append(court(m.group(1), 160))
    if autres:
        out.append("**Les soumissions détaillées au fichier vivant** (§ 3)")
        for a_ in autres:
            out.append("- %s" % a_)
        out.append("")
    i = lv.ligne_qui(corps_3 or [], r"^\*\*les echeances|echoient|echoit")
    validites = court(lv.nettoyer(lv.paragraphe(corps_3, i)), 600) if i is not None else ""
    validites = re.sub(r"^Les échéances\s*(?:\([^)]*\))?\s*:?\s*", "", validites)
    if validites:
        out.append("**Les validités** : %s" % validites)
        out.append("")

    # 4. À régler en premier
    out += ["## 4. À régler en premier", ""]
    _, corps_2b = lv.rubrique(rubs, "ce que le plan a livre")
    if corps_2b is not None:
        i = lv.ligne_qui(corps_2b, r"points? bloquants?")
        if i is not None:
            suite = []
            for l in corps_2b[i + 1:]:
                if suite and l.strip().startswith(("**", "#", "|", ">")):
                    break
                suite.append(l)
            bloq = [e for e in lv.elements(suite) if e["case"] != "x"]
            if bloq:
                out.append("**Les points bloquants** (à trancher avec le concepteur, § 2b)")
                for e in bloq:
                    out.append("- %s" % court(("**%s** — " % e["gras"] if e["gras"] else "") + e["reste"], 260))
                out.append("")
    _, corps_4 = lv.rubrique(rubs, "reste a valider")
    a_valider = [e for e in lv.elements(corps_4 or []) if e["case"] == ""]
    if a_valider:
        out.append("**Ce qui reste à valider avant la signature** (%d cases ouvertes au § 4)" % len(a_valider))
        for e in a_valider[:15]:
            out.append("- %s" % court(e["gras"] or lv.premiere_proposition(e["reste"], 160), 180))
        if len(a_valider) > 15:
            out.append("- … et %d autres au fichier vivant" % (len(a_valider) - 15))

    # 5. Ce qui attend qui
    out += ["", "## 5. Ce qui attend qui", ""]
    # Une prochaine étape tenue par personne (« - **Prénom** : … ») fait foi : ses puces, morceau par morceau. Sinon, les
    # phrases de la prochaine étape qui disent une attente, et les cases ouvertes du § 4 (leur titre ; le nom cherché
    # dans tout leur texte).
    par_personne = [e for e in puces if e["gras"] in GENS]
    pris = 0
    for e in par_personne:
        pris += 1
        out.append("**%s**" % e["gras"])
        items = morceaux_de(e["reste"])
        for x in sans_prix_client(items)[:8]:
            out.append("- %s" % court(lv.majuscule(x), 300))
        out.append("")
    sources = [] if par_personne else [(p, p) for p in sans_prix_client([p for p in phr if RE_ATTENTE.search(p)])]
    sources += [((e["gras"] or lv.premiere_proposition(e["reste"], 160)) + " (§ 4)",
                 e["gras"] + " " + e["reste"]) for e in a_valider]
    if par_personne:
        out.append("**Les cases ouvertes du § 4 qui nomment quelqu'un**")
    for g in GENS:
        a_lui = []
        for montre, cherche in sources:
            if re.search(r"\b%s\b" % re.escape(g), cherche) and montre not in a_lui:
                a_lui.append(montre)
        if a_lui:
            pris += 1
            if par_personne:
                out.append("- **%s** : %s" % (g, " · ".join(court(p.replace(" (§ 4)", ""), 90) for p in a_lui[:6])
                                            + (" · et %s" % pluriel(len(a_lui) - 6, "autre") if len(a_lui) > 6 else "")))
                continue
            out.append("**%s**" % g)
            for p in a_lui[:6]:
                out.append("- %s" % court(p, 260))
            if len(a_lui) > 6:
                out.append("- … et %s au fichier vivant" % pluriel(len(a_lui) - 6, "autre"))
            out.append("")
    if par_personne:
        out.append("")
    if not pris:
        out.append("Le fichier vivant ne nomme personne dans sa prochaine étape ni au § 4.")
        out.append("")

    out += ["## 6. Les dates", ""]
    _, corps_2 = lv.rubrique(rubs, "estimation")
    vues = set()

    def date_(p, n=300):
        c = court(p, n)
        if c not in vues:
            vues.add(c)
            out.append("- %s" % c)
    i = lv.ligne_qui(corps_2 or [], r"chantier vise")
    if i is not None:
        for p in phrases(lv.nettoyer(lv.paragraphe(corps_2, i)))[:3]:
            date_(p)
        # L'échéancier : le dernier « Refait le … » s'il y en a un (l'état courant), sinon la première phrase.
        refaits = [j for j, l in enumerate(corps_2) if re.match(r"^\*\*refait le", lv.sans_accents(l.strip()))]
        k = refaits[-1] if refaits else lv.ligne_qui(corps_2, r"echeancier approximatif")
        if k is not None:
            date_(phrases(lv.nettoyer(lv.paragraphe(corps_2, k)))[0], 700)
    if validites:
        date_("Les validités des soumissions reçues : " + re.sub(r"^Les échéances\s*(\(.*?\))?\s*:?\s*", "", validites), 600)
    for p in [p for p in morceaux if RE_A_VENIR.search(p)][:6]:
        date_(p, 260)

    texte_final = "\n".join(out).rstrip() + "\n"
    texte_final = re.sub(r"\n{3,}", "\n\n", texte_final)
    if len(texte_final) > TAILLE_MAX:
        texte_final = texte_final[:TAILLE_MAX - 60].rsplit("\n", 1)[0] + "\n\n_(coupé à 20 000 caractères)_\n"
    return humain, texte_final


def defauts_du_texte(texte):
    """Ce qui empêche d'envoyer le texte à l'onglet : la forme (ce que l'onglet ne montre pas bien) et le fond (une
    coordonnée, un prix au client, « échoir »). Rend une liste de phrases ; vide, le texte peut partir.
    """
    out = []
    if not texte.strip():
        out.append("le texte est vide")
    if len(texte) > TAILLE_MAX:
        out.append("%d caractères : plus de %d" % (len(texte), TAILLE_MAX))
    for i, l in enumerate(texte.split("\n"), 1):
        s = l.strip()
        if not s:
            continue
        if s.startswith("|"):
            out.append("l. %d : un tableau (l'onglet montrerait ses barres)" % i)
        elif re.match(r"^\d+[.)]\s", s):
            out.append("l. %d : une liste numérotée (l'onglet en ferait un paragraphe)" % i)
        elif l[:1] in (" ", "\t") and not re.match(r"^\s*[-*•]\s", l):
            out.append("l. %d : la suite d'une puce sur sa propre ligne (elle sortirait de la liste)" % i)
        if re.match(r"^#{4,}\s", s):
            out.append("l. %d : un titre de quatre « # » ou plus (non reconnu)" % i)
        if re.match(r"^_.+_$", s):
            out.append("l. %d : de l'italique (les soulignés seraient montrés tels quels)" % i)
        if RE_COURRIEL.search(l) or RE_TEL.search(l):
            out.append("l. %d : une coordonnée (courriel ou téléphone)" % i)
        if RE_PRIX_CLIENT.search(l):
            out.append("l. %d : une phrase de prix au client" % i)
        if RE_ECHOIR.search(l):
            out.append("l. %d : le mot « échoir » (dire « expirer »)" % i)
    return out


def resume_de(rep):
    """Le résumé d'une réponse de la route (GET ou PUT), ou None."""
    if isinstance(rep, dict):
        r = rep.get("resume")
        if isinstance(r, dict):
            return r
    return None


def verser(nnn, chemin, ecrire):
    """L'aperçu (sans --ecrire) ou l'envoi du résumé rédigé à l'onglet « Résumé » du dossier NNN."""
    if not os.path.isfile(chemin):
        sys.exit("refusé : %s n'existe pas (Clara le rédige d'après %s_faits.md)" % (chemin, nnn))
    octets = open(chemin, "rb").read()
    if octets.startswith(b"\xef\xbb\xbf"):
        sys.exit("refusé : %s commence par un BOM" % chemin)
    texte = octets.decode("utf-8").replace("\r\n", "\n").strip()
    defauts = defauts_du_texte(texte)
    print("le texte : %s (%d caractères, %d lignes)" % (chemin, len(texte), texte.count("\n") + 1))
    if defauts:
        for d in defauts:
            print("  · " + d)
        sys.exit("refusé : %d défaut(s) à corriger dans le texte ; rien n'a été envoyé" % len(defauts))
    print("  contrôles : la forme de l'onglet, aucune coordonnée, aucun prix au client, aucun « échoir »")
    import soumission_base as sb  # noqa: E402 (l'accès au jeton, sans redirection ; le mode essai)
    srv = sb.Serveur(sb.SITE)
    route = ROUTE_RESUME % nnn
    code, rep = srv.appel("GET", route)
    if code == 404:
        sys.exit("le dossier %s est inconnu du serveur %s (404 : ni réservé, ni porté par une soumission) ; rien d'envoyé"
                 % (nnn, srv.url))
    if code != 200:
        sys.exit("lecture de l'onglet refusée (%s) : %s ; rien d'envoyé" % (code, str(rep)[:300]))
    actuel = resume_de(rep)
    if actuel:
        print("  l'onglet : %s version(s), la dernière le %s par %s"
              % (actuel.get("nombreVersions", "?"), actuel.get("le", "?"), actuel.get("par", "?")))
        identique = (actuel.get("texte") or "").strip() == texte
    else:
        print("  l'onglet : aucun résumé encore pour le dossier %s" % nnn)
        identique = False
    print("  l'auteur : %s" % AUTEUR)
    if not ecrire:
        print("APERÇU seulement, rien d'écrit : %s. Pour verser : la même commande avec --ecrire."
              % ("le texte est identique, l'envoi répondrait « inchangé »" if identique else "l'envoi ferait une version de plus"))
        return
    code, rep = srv.appel("PUT", route, {"texte": texte, "auteur": AUTEUR})
    if code != 200:
        sys.exit("envoi refusé (%s) : %s" % (code, str(rep)[:300]))
    r = resume_de(rep) or {}
    inchange = isinstance(rep, dict) and bool(rep.get("inchange"))
    print("VERSÉ : %s ; %s version(s) ; le %s par %s"
          % ("inchangé (texte identique)" if inchange else "une version de plus", r.get("nombreVersions", "?"),
             r.get("le", "?"), r.get("par", "?")))
    code, rep = srv.appel("GET", route)
    relu = resume_de(rep) if code == 200 else None
    if not relu or (relu.get("texte") or "").strip() != texte:
        sys.exit("ATTENTION : la relecture (GET, %s) ne rend pas le texte envoyé ; le noter dans besoins_base_EG.md, "
                 "qu'Eve passe au Répondant" % code)
    print("  relu : le texte de l'onglet est celui du fichier, mot pour mot")


def main():
    ap = argparse.ArgumentParser(description="Le Résumé du dossier (la carte du CRM), tiré de son fichier vivant.")
    ap.add_argument("projet", help="le numéro (« 7 », « 007 »), le client ou l'adresse")
    ap.add_argument("--voir", action="store_true", help="à l'écran seulement, rien d'écrit")
    ap.add_argument("--verser", action="store_true",
                    help="envoyer le résumé rédigé (<NNN>_resume.md) à l'onglet « Résumé » ; l'aperçu sans --ecrire")
    ap.add_argument("--ecrire", action="store_true", help="avec --verser : écrire vraiment (PUT)")
    ap.add_argument("--fichier", help="avec --verser : le texte à envoyer, au lieu de Clara\\resumes\\<NNN>_resume.md")
    ap.add_argument("--auteur", help="l'auteur, par exemple « Clara (poste du Dirigeant) » ; par défaut, tiré du poste")
    a = ap.parse_args()
    global AUTEUR
    if a.auteur and a.auteur.strip():
        AUTEUR = a.auteur.strip()
    if not AUTEUR:
        sys.exit("refusé : l'auteur est inconnu ; donne-le par --auteur, par exemple « Clara (poste du Dirigeant) »")
    if a.ecrire and not a.verser:
        sys.exit("refusé : --ecrire va avec --verser")
    if a.verser:
        if re.fullmatch(r"\d{1,3}", a.projet.strip()):
            nnn = a.projet.strip().zfill(3)
        else:
            try:
                nnn = lv.trouver(a.projet).split(".", 1)[0]
            except (lv.Erreur, OSError) as x:
                sys.exit("refusé : %s" % x)
        verser(nnn, a.fichier or os.path.join(SORTIE, "%s_resume.md" % nnn), a.ecrire)
        return
    try:
        nom = lv.trouver(a.projet)
        humain, texte = construire(nom)
    except (lv.Erreur, OSError) as x:
        sys.exit("refusé : %s" % x)
    if a.voir:
        print(texte)
        return
    os.makedirs(SORTIE, exist_ok=True)
    dest = os.path.join(SORTIE, "%s_faits.md" % nom.split(".", 1)[0])
    with io.open(dest, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(texte)
    print("écrit : %s (%d caractères, %d lignes) — %s" % (dest, len(texte), texte.count("\n"), humain))


if __name__ == "__main__":
    main()
