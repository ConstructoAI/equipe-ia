#!/usr/bin/env python3
"""coherence.py — Le contrôle de cohérence des consignes : les vieilles règles restées dans nos consignes, et les
décisions qui n'y sont pas encore.

Pourquoi : une règle change (une décision du Répondant, un vote de l'équipe), et son ancienne forme reste écrite
ailleurs, dans le CLAUDE.md d'une collègue, une commande, une fiche de poste. Ce script, sans jeton IA, l'attrape le jour
même ; la session corrige.

    python scripts/coherence.py                 # le rapport à l'écran et dans %LOCALAPPDATA%\\EquipeIA\\coherence_AAAA-MM-JJ.txt
    python scripts/coherence.py --resume        # une ligne seulement : « COHÉRENCE : n écart(s), m décision(s) à voir »
    python scripts/coherence.py --jours 14      # la fenêtre des décisions lues au fil (14 par défaut)
    python scripts/coherence.py --jours-relais 3   # la fenêtre des décisions relayées (sinon : depuis le rapport d'avant)

Trois contrôles :
1. LES MOTIFS PÉRIMÉS (la table MOTIFS ci-dessous : chacun avec la règle qui le rend périmé). Un motif se cherche sur le
   paragraphe JOINT (les lignes coupées à 120 colonnes se rejoignent), après normalisation (NFC, espaces insécables,
   apostrophes courbes, casse). Il est excusé : dans un bloc d'historique (un titre qui dit « historique », ou
   `<!-- historique -->`), quand le paragraphe porte une date antérieure à sa décision, ou quand le paragraphe porte une
   de ses excuses (une marque du passé : « avant le … », « remplacée par »…).
2. LES DÉCISIONS ADOPTÉES des 14 derniers jours (une ligne du fil qui commence par « ADOPTÉ », « DÉCISION DE … »,
   « RÈGLE DE … », ou « RÉSULTAT ») : leur numéro au fil doit se retrouver dans une consigne ; sinon, « à voir » (pas un
   écart : une décision d'un seul projet n'a pas à y être).
3. LES DÉCISIONS RELAYÉES : une personne du bureau décide (le Répondant, le Dirigeant…), et Eve relaie au fil « Prénom
   (ou « le Répondant »), nº N … mot pour mot ». Le numéro N se lit avant le dernier « mot pour mot » du relais, et se
   cherche aux consignes comme « nº N », une liste (« nº N, M et P ») ou une plage qui le couvre (« nº M à P »),
   jamais N seul. Absent : « à voir ». La fenêtre : depuis le rapport d'un jour d'avant, au plus 14 jours ;
   --jours-relais N la fixe.

AJOUTER UN MOTIF. Quand une règle change, ajouter à MOTIFS une ligne (clé, expression, décision, date, excuses, fichiers
exclus) : l'expression de l'ancienne règle, telle qu'on la retrouverait écrite (minuscules, apostrophes droites ; les
accents tels quels, et leur forme sans accent si elle peut se trouver) ; la nouvelle règle en mots simples ; la date de
la décision (AAAA-MM-JJ ; « » s'il n'y en a pas) ; les excuses (une expression qui, dans le même paragraphe, dit que la
phrase est permise ; PASSE pour les marques du passé) ; les fichiers où le motif ne vaut pas. Un faux écart connu
s'écrit dans EXCEPTIONS, avec sa raison. Les deux tables se tiennent ici, avec la décision qui les fait naître.

Ce qu'il ne fait jamais : il ne corrige rien, n'écrit dans aucune consigne, ne lit ni courriel ni base, ne dépense aucun
jeton IA, et son rapport ne recopie JAMAIS le texte d'une ligne (fichier:ligne, motif, décision).
"""
import argparse
import datetime
import glob
import os
import re
import sys
import unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)  # …\Equipe_IA
sys.path.insert(0, ICI)
import entreprise  # noqa: E402

LOCAL = entreprise.dossier_local()

# Les consignes lues : celles d'Eve, ses commandes et ses habiletés, celles de chaque membre (entreprise.MEMBRES), les
# fichiers par sujet et les fiches des postes. Les fichiers de données (Clients.md, Fournisseurs.md…) n'en sont pas.
FICHIERS = [
    "CLAUDE.md", "DEMARRER.md", ".claude/commands/*.md", ".claude/skills/*/SKILL.md", ".claude/skills/*/references/*.md",
    "Clara/qui_fait_quoi.md", "Clara/parcours_client.md",
    "Fichiers vivants/00 ORGANIGRAMME.md", "Fichiers vivants/Le rythme du jour.md", "Fichiers vivants/Les postes.md",
    "Fichiers vivants/Dossiers de projet.md", "Fichiers vivants/Suivis datés.md", "Fichiers vivants/Ordis/*.md",
    "Fichiers vivants/Soumissions/*.md", "Fichiers vivants/Base de données/*.md", "Fichiers vivants/CRM/*.md",
    "Fichiers vivants/Comptabilité/*.md",
] + ["%s/CLAUDE.md" % m["dossier"] for m in entreprise.MEMBRES.values() if m.get("dossier")] \
  + ["%s/.claude/agents/*.md" % m["dossier"] for m in entreprise.MEMBRES.values() if m.get("dossier")]
HORS_RACINE = [r"C:\Dev\Dessinateur\CLAUDE.md", r"C:\Dev\Metres\CLAUDE.md"]  # les ateliers locaux, s'ils existent
JAMAIS = set()  # un fichier qui porterait un secret ne se lit pas ici

MOIS = {"janv": 1, "févr": 2, "fevr": 2, "mars": 3, "avr": 4, "mai": 5, "juin": 6, "juil": 7, "août": 8, "aout": 8,
        "sept": 9, "oct": 10, "nov": 11, "déc": 12, "dec": 12}

# Des marques du passé seulement : « avant », « retiré » ou « ancien » nus excuseraient des phrases au présent (« … avant
# toute mise en ligne »).
PASSE = (r"\bd'avant\b|\bavant\W{0,3}:|\bavant le \d|\bjusqu'au\b|\bjusque-la\b|\bjusque-là\b|\bdisai(en)?t\b|"
         r"\bauparavant\b|\bremplace(e)? par\b|\bremplacé(e)? par\b|\bretire(e)? le \d|\bretiré(e)? le \d|"
         r"\bl'ancienne regle\b|\bl'ancienne règle\b|\bne vaut plus\b|\bn'est plus\b|\bne sert plus\b|\bautrefois\b")

# Chaque motif : (clé, expression cherchée, la règle qui le rend périmé, la date de la décision (« » : aucune), excuses
# dans le même paragraphe, fichiers où il ne vaut pas). Les expressions se cherchent sur le texte normalisé (minuscules,
# espaces simples, apostrophes droites). La table part avec un motif, la règle des réglages de la trousse ; l'entreprise
# y ajoute les siens à chaque règle qui change (voir l'en-tête).
MOTIFS = [
    ("modele", r"\bhaiku\b|\bsonnet\b", "Opus 5.5 partout, agents compris (les réglages de la trousse) — à retirer si "
                                        "l'entreprise change de modèle", "", PASSE, ()),
]

# Les faux écarts connus : (fichier, clé du motif, un bout de texte normalisé du paragraphe, la raison).
EXCEPTIONS = []

DECISION = re.compile(r"\bADOPTÉE?S?\b|\bDÉCISION D(?:E|U|')|\bRÈGLE D(?:E|U|')")
# Les numéros du fil : le préfixe d'un poste du profil (« prefixe_fil »), puis un nombre.
_PREFIXES = sorted({entreprise.prefixe_du_fil(p["cle"]) for p in entreprise.postes()}) or ["XX"]
NUMERO = re.compile(r"\b(?:%s)\d{1,5}\b" % "|".join(re.escape(x) for x in _PREFIXES))
# Une décision relayée, sur le texte normalisé (la casse pliée), avant le « mot pour mot » d'un relais d'Eve :
# « Prénom, nº N », « le Répondant, sa nº N », « tes nº N et M » ; « la nº N du Répondant ».
LISTE_NO = r"n[º°o]s? ?((?:\d{1,5}(?:, ?| et ))*\d{1,5})\b"
PLAGE_NO = re.compile(r"\bn[º°o]s? ?(\d{1,5}) (?:à|au|a) (\d{1,5})\b")


def normaliser(t):
    t = unicodedata.normalize("NFC", t)
    for a, b in (("\u00a0", " "), ("\u202f", " "), ("\u2009", " "), ("\u2019", "'"), ("\u2018", "'"), ("\u02bc", "'")):
        t = t.replace(a, b)
    t = re.sub(r"\s+", " ", t)
    return t.casefold()


def _alternance(mots):
    mots = sorted({m for m in mots if m}, key=len, reverse=True)
    return "|".join(re.escape(m) for m in mots) or r"(?!)"


# Ceux dont les décisions se relaient : les prénoms des personnes du profil, et leurs rôles (normalisés).
_PRENOMS = _alternance(normaliser(p.get("prenom", "")).strip() for p in entreprise.personnes())
_ROLES = _alternance(("répondant", "repondant", "dirigeant", "comptabilité", "comptabilite", "responsable de chantier"))
RELAIS_APRES = re.compile(r"(?<![\w])(?:%s|(?:le|la) (?:%s))\b[^«»]{0,40}?\b%s" % (_PRENOMS, _ROLES, LISTE_NO))
RELAIS_AVANT = re.compile(r"\b%s (?:de la |de |du |d')(?:%s|%s)\b" % (LISTE_NO, _PRENOMS, _ROLES))


def paragraphes(lignes):
    """Les paragraphes joints : (première ligne, texte joint, dans un bloc d'historique ?). Une ligne vide, un titre, une
    nouvelle puce ou une rangée de tableau commence un paragraphe."""
    blocs, courant, debut, histo, histo_titre, citation = [], [], 0, False, False, False
    for i, l in enumerate(lignes, 1):
        s = l.strip()
        etait_citation = citation
        citation = s.startswith(">")
        if citation:  # une citation (« > ») se joint comme un paragraphe ; « > » seul le coupe
            s = s[1:].strip()
        marqueur = "<!-- historique -->" in s or "<!-- /historique -->" in s
        nouveau = (not s or s.startswith("#") or re.match(r"^([-*+]|\d+[.)])\s", s) or s.startswith("|")
                   or citation != etait_citation or marqueur)
        # Le paragraphe en cours se range AVANT qu'un titre ou un marqueur change le drapeau : sinon il prendrait le
        # drapeau du titre suivant.
        if nouveau and courant:
            blocs.append((debut, " ".join(courant), histo or histo_titre))
            courant = []
        if s.startswith("#"):
            histo_titre = "historique" in s.casefold()
        if "<!-- historique -->" in s:
            histo = True
        if "<!-- /historique -->" in s:
            histo = False
        if marqueur or s.startswith("#"):
            continue  # un marqueur ou un titre n'est pas une règle : il ne se joint à rien
        if s:
            if not courant:
                debut = i
            courant.append(s)
    if courant:
        blocs.append((debut, " ".join(courant), histo or histo_titre))
    return blocs


def dates(texte):
    """Les dates d'un paragraphe (AAAA-MM-JJ ; « le 17 nov. » pris dans l'année en cours, ou celle d'avant quand le mois
    vient après le mois courant)."""
    vues = []
    for m in re.finditer(r"\b(20\d\d)-(\d\d)-(\d\d)\b", texte):
        try:
            vues.append(datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3))))
        except ValueError:
            pass
    auj = datetime.date.today()
    for m in re.finditer(r"\b(\d{1,2})(?:er)? (janv|févr|fevr|mars|avr|mai|juin|juil|août|aout|sept|oct|nov|déc|dec)\w*", texte):
        try:
            mois = MOIS[m.group(2)]
            vues.append(datetime.date(auj.year - (1 if mois > auj.month else 0), mois, int(m.group(1))))
        except (ValueError, KeyError):
            pass
    return vues


def lire_fichiers():
    vus = []
    for motif in FICHIERS:
        for chemin in sorted(glob.glob(os.path.join(RACINE, motif))):
            rel = os.path.relpath(chemin, RACINE).replace("\\", "/")
            if rel in JAMAIS or not os.path.isfile(chemin) or any(rel == r for r, _c in vus):
                continue
            vus.append((rel, chemin))
    for chemin in HORS_RACINE:
        if os.path.isfile(chemin):
            vus.append((chemin, chemin))
    return vus


def ecarts():
    trouves, lus = [], 0
    for rel, chemin in lire_fichiers():
        try:
            lignes = open(chemin, encoding="utf-8", errors="replace").read().splitlines()
        except OSError:
            continue
        lus += 1
        for debut, texte, histo in paragraphes(lignes):
            if histo:
                continue
            n = normaliser(texte)
            for cle, expr, decision, quand, excuses, hors in MOTIFS:
                if rel in hors or not re.search(expr, n):
                    continue
                if excuses and re.search(excuses, n):
                    continue
                if quand:
                    date_decision = datetime.date.fromisoformat(quand)
                    if any(d < date_decision for d in dates(n)):
                        continue
                if any(rel == f and cle == c and bout in n for f, c, bout, _ in EXCEPTIONS):
                    continue
                trouves.append((rel, debut, cle, decision))
    return trouves, lus


def numeros_relayes(texte):
    """Les numéros des décisions qu'un relais d'Eve porte, lus sur le texte normalisé avant son DERNIER « mot pour
    mot » (un relais à deux décisions)."""
    t = normaliser(texte)
    i = t.rfind("mot pour mot")
    if i < 0:
        return []
    avant = t[:i]
    ns = []
    for m in list(RELAIS_APRES.finditer(avant)) + list(RELAIS_AVANT.finditer(avant)):
        for n in re.findall(r"\d{1,5}", m.group(1)):
            if n not in ns:
                ns.append(n)
    return ns


def debut_relais(jours_relais):
    """Le début de la fenêtre des décisions relayées : --jours-relais N, sinon l'heure du dernier rapport d'un jour
    d'avant (un soir sans contrôle, une fin de semaine : pas de trou), au plus 14 jours ; sans rapport, la journée."""
    maintenant = datetime.datetime.now()
    if jours_relais is not None:
        return maintenant - datetime.timedelta(days=jours_relais)
    aujourd_hui = datetime.date.today().isoformat()
    avant = sorted(f for f in glob.glob(os.path.join(LOCAL, "coherence_????-??-??.txt"))
                   if os.path.basename(f)[10:20] < aujourd_hui)
    if not avant:
        return maintenant - datetime.timedelta(days=1)
    debut = datetime.datetime.fromtimestamp(os.path.getmtime(avant[-1]))
    return max(debut, maintenant - datetime.timedelta(days=14))


def decisions(jours, depuis_relais=None):
    """Les décisions adoptées au fil depuis `jours` jours dont aucun numéro ne se retrouve dans une consigne ; et les
    décisions relayées par Eve depuis `depuis_relais` dont « nº N » n'est dans aucune."""
    limite = datetime.datetime.now() - datetime.timedelta(days=jours)
    limite_r = depuis_relais or (datetime.datetime.now() - datetime.timedelta(days=1))
    corpus = ""
    for _, chemin in lire_fichiers():
        try:
            corpus += open(chemin, encoding="utf-8", errors="replace").read()
        except OSError:
            pass
    corpus_n = normaliser(corpus)
    # Une plage large et sans rapport (des numéros de demandes de prix) cacherait un manque : 50 numéros au plus.
    plages = [(int(x), int(y)) for x, y in PLAGE_NO.findall(corpus_n) if int(x) < int(y) < int(x) + 50]
    absentes, vues = [], 0
    relayees, relayees_vues = [], {}
    for log in sorted(glob.glob(os.path.join(RACINE, "Clara", "fil_du_parcours_*.log"))):
        try:
            lignes = open(log, encoding="utf-8", errors="replace").read().splitlines()
        except OSError:
            continue
        for l in lignes:
            parties = [p.strip() for p in l.split("|")]
            if len(parties) < 7:
                continue
            # Une décision mentionnée n'est pas une décision : le mot-clé au début du texte, ou une ligne « RÉSULTAT ».
            # Un relais : une ligne d'une Eve, passée ou en information, qui porte les mots d'une personne « mot pour
            # mot ».
            decision = bool(DECISION.search(parties[6][:60]) or parties[6].startswith("RÉSULTAT"))
            relais = (parties[3].startswith("adjointe") and parties[2] in ("PASSÉ", "INFO")
                      and "mot pour mot" in normaliser(parties[6]))
            if not (decision or relais):
                continue
            try:
                quand = datetime.datetime.strptime(parties[0], "%Y-%m-%d %H:%M:%S")
            except ValueError:
                continue
            if quand < min(limite, limite_r):
                continue
            propre = parties[1].lstrip("#")
            if decision and quand >= limite:
                vues += 1
                numeros = {propre} | {m.group(0) for m in NUMERO.finditer(parties[6][:160])}
                if not any(re.search(r"\b%s\b" % re.escape(x), corpus) for x in numeros):
                    absentes.append((parties[0][:16], propre, sorted(numeros - {propre})))
            if relais and quand >= limite_r:
                for n in numeros_relayes(parties[6]):
                    if n in relayees_vues:
                        continue
                    relayees_vues[n] = propre
                    present = (re.search(r"\bn[º°o]s? ?(?:\d+(?:, ?| et ))*" + re.escape(n) + r"\b", corpus_n)
                               or any(x <= int(n) <= y for x, y in plages))
                    if not present:
                        relayees.append((parties[0][:16], propre, n))
    return absentes, vues, relayees, len(relayees_vues)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Le contrôle de cohérence des consignes (voir l'en-tête).")
    ap.add_argument("--resume", action="store_true", help="une ligne seulement")
    ap.add_argument("--jours", type=int, default=14, help="la fenêtre des décisions lues au fil (14 par défaut)")
    ap.add_argument("--jours-relais", type=int, default=None,
                    help="la fenêtre des décisions relayées, en jours (par défaut : depuis le rapport d'un jour "
                         "d'avant, au plus 14 jours)")
    a = ap.parse_args()
    if a.jours_relais is not None and a.jours_relais < 1:
        ap.error("--jours-relais : au moins 1 (une fenêtre vide ne lirait aucun relais)")
    trouves, lus = ecarts()
    depuis_r = debut_relais(a.jours_relais)
    absentes, vues, relayees, vues_r = decisions(a.jours, depuis_r)
    aujourdhui = datetime.date.today().isoformat()
    lignes = ["CONTRÔLE DE COHÉRENCE — %s — %d fichier(s) de consignes lus ; %d motif(s) à chercher"
              % (aujourdhui, lus, len(MOTIFS)), ""]
    lignes.append("1. LES MOTIFS PÉRIMÉS : %d écart(s)" % len(trouves))
    for rel, debut, cle, decision in trouves:
        lignes.append("   %s:%d  [%s]  périmé par : %s" % (rel, debut, cle, decision))
    lignes.append("")
    lignes.append("2. LES DÉCISIONS DES %d DERNIERS JOURS : %d lue(s), %d à voir (aucun de leurs numéros dans une consigne)"
                  % (a.jours, vues, len(absentes)))
    for quand, propre, autres in absentes[:30]:
        lignes.append("   %s  %s%s" % (quand, propre, ("  (cite " + ", ".join(autres) + ")") if autres else ""))
    if len(absentes) > 30:
        lignes.append("   … et %d autre(s)" % (len(absentes) - 30))
    lignes.append("")
    lignes.append("3. LES DÉCISIONS RELAYÉES DEPUIS LE %s (« Prénom, nº N … mot pour mot ») : %d lue(s), %d à voir "
                  "(« nº N » dans aucune consigne ; celle d'un seul projet n'a pas à y être)"
                  % (depuis_r.strftime("%Y-%m-%d %H:%M"), vues_r, len(relayees)))
    relayees.sort()
    for i in range(0, len(relayees), 5):
        lignes.append("   " + " ; ".join("nº %s (%s, %s)" % (n, propre, quand[5:10]) for quand, propre, n in relayees[i:i + 5]))
    resume = "COHÉRENCE : %d écart(s), %d décision(s) à voir, %d relayée(s) à voir" % (len(trouves), len(absentes),
                                                                                    len(relayees))
    lignes += ["", resume]
    try:
        os.makedirs(LOCAL, exist_ok=True)
        with open(os.path.join(LOCAL, "coherence_%s.txt" % aujourdhui), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lignes) + "\n")
    except OSError:
        pass
    print(resume if a.resume else "\n".join(lignes))
    return 0


if __name__ == "__main__":
    sys.exit(main())
