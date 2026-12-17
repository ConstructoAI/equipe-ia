# -*- coding: utf-8 -*-
"""Lit les plans d'un chantier et prepare les notes par corps de metier.

CE QUE CE SCRIPT FAIT, ET CE QU'IL NE FAIT PAS
----------------------------------------------
Il EXTRAIT le texte des plans, cherche par volet, et dit ce qu'il n'a PAS
trouve. C'est la sa vraie valeur : quand aucun mot d'un volet n'apparait au plan
(aucune maconnerie quand les revetements sont tous metalliques, par exemple), une
demande de prix pour ce volet serait vide de sens.

Il N'ECRIT PAS les notes a la place de quelqu'un. Le texte des plans de CAO sort colle et
mutile (« PARE-VAPEURLAINE R-202"x6" @ 24" C/C » vaut en realite pare-vapeur / laine
R-20 / 2"x6" @ 24" c/c). Le remettre en francais lisible demande de comprendre, pas
de decouper. Le script depose donc un RELEVE BRUT et un SQUELETTE ; c'est Claude ou le
Dirigeant qui redige la note.

    python scripts/analyser_plan.py                  choix du projet a l'ecran
    python scripts/analyser_plan.py "101"            un projet precis

Produit, dans « 03. Soumission Client » du chantier :
  releve_plan.md         le brut, REGENERE a chaque passage
  notes_fournisseurs.md  les notes par volet, CREE une seule fois puis JAMAIS
                         ecrase — c'est ce fichier que lit demande_soumission.py
"""
import io
import os
import re
import sys
from datetime import date

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GENERAL = os.path.dirname(RACINE)
CLIENTS = os.path.join(GENERAL, "Dossier Clients")
GENERATEUR = os.path.join(RACINE, "Generateurdemandesdeprix.html")
# Un dossier de chantier commence par son numero : « 101. Client Exemple (...) ».
# Le numero est CAPTURE : c'est lui qui dit si le dossier est un chantier ou un gabarit.
# Ajouter le groupe ne change rien aux appels en .match() ailleurs.
RE_PROJET = re.compile(r'^(\d{3})\.\s')

# ⚠️ La plage 900-999 est RESERVEE aux gabarits et aux essais. « 999. Client (Adresse,
# Ville) » n'est pas un chantier : c'est le MOULE qu'on recopie pour chaque nouveau client.
# Le proposer dans un menu numerote, c'est offrir a un doigt qui glisse d'une ligne
# d'ecrire releve_plan.md et notes_fournisseurs.md DANS le moule — et tous les dossiers
# ouverts ensuite naitraient avec le releve d'un autre chantier, sans que personne ne voie
# rien. Il sort donc de la liste, et un filtre qui ne vise QUE cette plage est refuse net
# plutot que traite comme une faute de frappe.
#
# Meme convention que scripts/nouveau_projet.py, qui reserve la plage pour ne pas numeroter
# le prochain chantier 1000. La valeur est RECOPIEE ici et non importee de
# demande_soumission : ce script enveloppe sys.stdout juste en dessous, demande_soumission
# l'enveloppe a l'import, et deux TextIOWrapper sur le meme tampon se ferment l'un l'autre
# (« ValueError: I/O operation on closed file » des le premier print). Si la valeur change
# un jour, elle change aux TROIS endroits : ici, demande_soumission.py, nouveau_projet.py.
NUMERO_RESERVE_MIN = 900

# Ce qu'on cherche au plan pour chaque volet. Sans accent ni casse : la comparaison se fait
# sur le texte normalise.
MOTS = {
    # Les cles portent le nom EXACT du volet au generateur, accents et tiret compris : la recherche se fait par
    # MOTS.get(volet), et un volet sans cle dit « RIEN AU PLAN » sans avoir cherche. Un volet renomme ou ajoute au
    # generateur (tableau VOLETS) change ici, le meme jour, et dans le notes_fournisseurs.md du gabarit de projet.
    "Excavation et terrassement": ["excavation", "remblai", "terrassement", "nivellement", "sol naturel",
                                   "terrain existant"],
    "Champ d'épuration — matériel et livraison": ["champ d'epuration", "champ epurateur", "installation septique",
                                                  "epurateur", "polissage"],
    "Excavation et granulats": ["pierre nette", "granulat", "gravier", "sable propre", "0-3/4", "drain francais"],
    "Fosse septique": ["fosse septique", "septique", "fosse"],
    # « puits » seul trouverait « puits de lumiere »
    "Puits artésien": ["puits artesien", "puits d'eau"],
    "Coffrage et fondation": ["fondation", "semelle", "empatement", "empattement", "coffrage",
                              "sonotube", "linteau de fondation", "armature", "membrane",
                              "beton 8", "non excavee", "pieu"],
    # Le plan ne dessine pas une pompe a beton : il dit OU il faut couler, et
    # c'est de la que sort le besoin de pomper. On cherche donc le beton a
    # mettre en place — dalles, murs de fondation, semelles, sonotubes — plus
    # la resistance specifiee (« 30 MPa »), qui renseigne le pompeur sur ce
    # qu'on lui demande.
    "Pompe à béton": ["pompe a beton", "pompage", "dalle de beton",
                      "mur de fondation", "semelle", "empattement", "sonotube",
                      "mpa"],
    "Finition de béton": ["dalle de beton", "treillis", "polyethylene", "polyeyhylene",
                          "drain de plancher", "sable propre"],
    # jamais « hydrofuge » : les plans l'ecrivent pour le gypse de la salle de bain
    "Goudron des murs de fondation": ["goudron", "bitume", "bitumineux", "impermeabilis"],
    "Matériaux de charpente": ["colombage", "montant", "sabliere", "lisse", "contreplaque", "osb", "aspenite",
                               "2x4", "2x6", "2 x 6", "2x8", "2x10"],
    "Fermes et poutrelles": ["poutrelle", "ferme de toit", "fermes de toit",
                             "lvl", "paralam", "solive", "croix",
                             "sabliere", "portee"],
    "Bois — pruche": ["pruche", "poutre decorative", "poutres decoratives", "bois massif", "bois traite"],
    "Recouvrement d'acier du fascia": ["fascia", "caping", "capping", "bordure de toit", "recouvrement de fascia"],
    "Main-d'œuvre de charpente": ["charpente", "ossature", "mur porteur", "colombage"],
    "Toiture": ["bardeau", "toiture", "toit plat", "elastomere", "solin", "sous-couche"],
    "Tôle de toiture": ["tole", "toit de metal", "toiture metallique", "acier prepeint"],
    "Portes et fenêtres": ["porte", "imposte", "side-light", "fenetre", "walk-in"],
    "Porte de garage": ["porte de garage", "garage"],
    "Plomberie": ["bain", "douche", "lavabo", "toilette", "entree d'eau", "robinet",
                  "chauffe-eau", "systeme d'eau", "laveuse", "secheuse", "drain",
                  "evier", "pompe a egout"],
    "Traitement de l'eau": ["adoucisseur", "traitement de l'eau", "traitement d'eau", "filtre a eau"],
    "Électricité": ["entree electrique", "detecteur de fumee", "telephone",
                    "cablodistribution", "aspirateur central", "panneau electrique",
                    "luminaire"],
    "Ventilation et système central": ["echangeur d'air", "hotte", "ventilateur",
                                       "cheminee", "foyer", "mecanique", "aeration"],
    "Thermopompe centrale": ["thermopompe", "climatis", "systeme central", "fournaise"],
    "Isolation": ["isolant", "laine", "r-20", "r-40", "r-4", "pare air", "pare-air",
                  "pare-vapeur", "urethane", "calfeutrage"],
    "Finition intérieure et escalier": ["escalier", "armoire", "moulure", "plinthe",
                                        "lingerie", "walk-in", "ilot", "rangement"],
    "Matériaux de finition intérieure": ["moulure", "plinthe", "cadrage", "porte interieure", "tablette"],
    "Peinture": ["peinture", "peint", "teinture", "vernis"],
    "Foyer": ["foyer", "cheminee", "poele"],
    "Maçonnerie — façade de foyer": ["foyer", "manteau", "pierre decorative", "atre"],
    "Pose de gypse": ["gypse", "fourrure", "plafond"],
    # « Pose de gypse », « Joints de gypse » et « Matériaux de gypse » partagent leur vocabulaire : le plan dit CE QU'IL Y A
    # a poser, jamais qui fournit, qui pose et qui tire les joints.
    "Joints de gypse": ["gypse", "joint"],
    "Matériaux de gypse": ["gypse", "fourrure", "panneau de beton", "type x"],
    "Revêtement extérieur": ["revetement exterieur", "revetement", "parement", "canexel", "vinyle", "fibrociment",
                             "declin"],
    "Revêtement de bois": ["epinette", "revetement de bois", "cedre", "bois torrefie"],
    # La maconnerie : un seul volet, la fourniture et la pose ensemble (« mortier » et « chantepleure » regardent la
    # fourniture, « echafaudage » la main-d'oeuvre).
    "Maçonnerie": ["maconnerie", "brique", "pierre de parement",
                   "parement de pierre", "bloc de beton", "allege",
                   "mortier", "linteau d'acier", "chantepleure", "echafaudage"],
    "Gouttières": ["gouttiere", "soffite", "solin", "debord", "moulure en j"],
    "Rampes et garde-corps": ["garde-corps", "garde corps", "rampe", "muret", "panneau vitre"],
}

# Mentions qui interdisent de diffuser un plan : une seule liste, dans
# scripts/mentions_plans.py, pour analyser_plan.py, demande_soumission.py et
# documents_base.py. Comparees sur les LETTRES SEULES : la CAO colle les mots, et un
# plan peut ecrire « APROBATION » avec un seul P.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mentions_plans import lettres, mentions  # noqa: E402


def sansaccent(s):
    import unicodedata
    s = unicodedata.normalize('NFD', s.lower())
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def est_reserve(nom):
    """Vrai si ce dossier est un gabarit ou un essai — numero 900 a 999."""
    m = RE_PROJET.match(nom)
    return bool(m) and int(m.group(1)) >= NUMERO_RESERVE_MIN


def demander(invite, defaut=""):
    suffixe = (" [%s]" % defaut) if defaut else ""
    try:
        return input("  %s%s : " % (invite, suffixe)).lstrip("﻿").strip() or defaut
    except (EOFError, KeyboardInterrupt):
        print("\n  Abandon.")
        sys.exit(1)


def lire_volets():
    t = open(GENERATEUR, encoding='utf-8', errors='replace').read()
    i = t.index('const VOLETS')
    bloc = t[t.index('[', i):t.index('];', i) + 1]
    out = []
    for e in re.findall(r'\{(.*?)\}', bloc, re.S):
        m = re.search(r'volet\s*:\s*"([^"]*)"', e)
        n = re.search(r'prenom\s*:\s*"([^"]*)"', e)
        en = re.search(r'entreprise\s*:\s*"([^"]*)"', e)
        if m:
            out.append({"volet": m.group(1).strip(),
                        "prenom": (n.group(1).strip() if n else ""),
                        "entreprise": (en.group(1).strip() if en else "")})
    return out


def texte_du_pdf(chemin):
    try:
        from pypdf import PdfReader
    except ImportError:
        print("  pypdf n'est pas installe : pip install pypdf")
        return []
    try:
        r = PdfReader(chemin)
    except Exception as e:
        print("  illisible : %s (%s)" % (os.path.basename(chemin), e))
        return []
    pages = []
    for p in r.pages:
        try:
            pages.append(p.extract_text() or "")
        except Exception:
            pages.append("")
    return pages


def fragments(texte, mot, largeur=90):
    """Les passages du plan autour d'un mot cherche."""
    plat = " ".join(texte.split())
    cible = sansaccent(plat)
    out = []
    for m in re.finditer(re.escape(sansaccent(mot)), cible):
        a = max(0, m.start() - largeur // 2)
        out.append(plat[a:a + largeur].strip())
        if len(out) >= 3:
            break
    return out


def main():
    if not os.path.isdir(CLIENTS):
        sys.exit("  Dossier Clients introuvable.")
    # LE SEUL endroit ou ce script apprend quels chantiers existent. Les gabarits (900-999)
    # sont mis a part ici, pas plus loin : en aval, la liste `projets` est la seule chose
    # que voient et le menu et le filtre, donc aucun chemin ne peut plus ramener le moule.
    numerotes = sorted(d for d in os.listdir(CLIENTS)
                       if RE_PROJET.match(d) and os.path.isdir(os.path.join(CLIENTS, d)))
    projets = [d for d in numerotes if not est_reserve(d)]
    reserves = [d for d in numerotes if est_reserve(d)]
    if not projets:
        sys.exit("  Aucun dossier de chantier dans %s." % CLIENTS)

    filtre = sys.argv[1] if len(sys.argv) > 1 else ""
    if filtre:
        # Un filtre qui ne designe QUE des gabarits est refuse en le NOMMANT. « 0
        # projet(s), precise » laisserait croire a une faute de frappe, alors que le
        # dossier existe et qu'il est interdit d'y ecrire. Le cas arrive pour de vrai :
        # Emails_Fournisseurs.bat passe ici le nom complet du dossier d'ou il est lance,
        # donc « 999. Client (Adresse, Ville) » quand on le lance depuis le moule. On teste
        # avec la MEME regle que la selection juste en dessous, pour que les deux ne
        # puissent pas diverger ; et on ne refuse que si rien de proposable ne correspond,
        # sinon un filtre comme « adresse », qui vise aussi un chantier nomme
        # « (Adresse, Ville) », se ferait refuser pour rien.
        vises = [p for p in projets if sansaccent(filtre) in sansaccent(p)]
        bloques = [p for p in reserves if sansaccent(filtre) in sansaccent(p)]
        if bloques and not vises:
            # Message SANS guillemets ni accent : sys.exit ecrit sur sys.stderr, que ce
            # script n'enveloppe PAS en UTF-8 (il n'enveloppe que sys.stdout, plus haut).
            # Un « » y sort en « ? » sur la console.
            sys.exit("  '%s' designe le dossier\n"
                     "       %s\n"
                     "  qui est le GABARIT recopie pour chaque nouveau client, pas un\n"
                     "  chantier. On n'y ecrit pas : releve_plan.md et\n"
                     "  notes_fournisseurs.md iraient dans le moule et tous les dossiers\n"
                     "  ouverts ensuite en heriteraient.\n"
                     "  Relance sans argument pour choisir un chantier dans la liste."
                     % (filtre, ", ".join(bloques)))
        if len(vises) != 1:
            sys.exit("  '%s' correspond a %d projet(s). Precise." % (filtre, len(vises)))
        projet_nom = vises[0]
    else:
        print("\n  Quel projet ?")
        for i, p in enumerate(projets, 1):
            print("   %2d. %s" % (i, p))
        while True:
            r = demander("Numero du projet")
            if r.isdigit() and 1 <= int(r) <= len(projets):
                projet_nom = projets[int(r) - 1]
                break
            print("  Numero hors de la liste.")

    projet_dir = os.path.join(CLIENTS, projet_nom)
    plans_dir = os.path.join(projet_dir, "01. Plans")
    print("\n  Projet : %s" % projet_nom)

    if not os.path.isdir(plans_dir):
        sys.exit("  Ce projet n'a pas de dossier « 01. Plans ».")
    pdfs = sorted(f for f in os.listdir(plans_dir) if f.lower().endswith(".pdf"))
    if not pdfs:
        sys.exit("  Aucun PDF dans « 01. Plans ».")

    # ---- lecture des plans --------------------------------------------
    print("\n  Lecture des plans")
    print("  " + "-" * 17)
    corpus = {}
    interdits_vus = set()
    for f in pdfs:
        pages = texte_du_pdf(os.path.join(plans_dir, f))
        t = "\n".join(pages)
        corpus[f] = t
        n = len(" ".join(t.split()))
        etat = "%d pages, %d caracteres" % (len(pages), n)
        if n < 200:
            etat += "   AUCUN TEXTE — scan ? il faudrait le lire en image"
        print("   %-58s %s" % (f[:58], etat))
        bloque, a_voir = mentions(t)
        if bloque:
            print("      ATTENTION : ce plan porte une mention qui en INTERDIT")
            print("      la diffusion — %s." % ", ".join(bloque))
            print("      IL NE PART PAS CHEZ UN FOURNISSEUR.")
            interdits_vus.add(f)
        for dit in a_voir:
            print("      A VERIFIER : %s." % dit)

    # ---- recherche par volet ------------------------------------------
    volets = lire_volets()
    tout = "\n".join(corpus.values())
    print("\n  Ce que les plans disent, volet par volet")
    print("  " + "-" * 39)
    trouvailles = {}
    muets = []
    for d in volets:
        v = d["volet"]
        hits = {}
        for mot in MOTS.get(v, []):
            fr = fragments(tout, mot)
            if fr:
                hits[mot] = fr
        trouvailles[v] = hits
        if hits:
            print("   %-34s %d mot(s) trouve(s)" % (v[:34], len(hits)))
        else:
            print("   %-34s RIEN AU PLAN" % v[:34])
            muets.append(v)

    if muets:
        print("\n  Volets muets : %s." % ", ".join(muets))
        print("  Verifier s'ils sont vraiment au contrat avant d'ecrire a quiconque.")

    # ---- releve brut ---------------------------------------------------
    # Le contexte IA du chantier vit dans « 03. Soumission Client ».
    dossier_ia = os.path.join(projet_dir, "03. Soumission Client")
    if not os.path.isdir(dossier_ia):
        os.makedirs(dossier_ia)
    L = ["# Relevé au plan — %s" % projet_nom, "",
         "<!-- REGÉNÉRÉ par scripts/analyser_plan.py le %s." % date.today().isoformat(),
         "     Ne rien écrire ici : tout est réécrit au passage suivant.",
         "     Les notes du chantier vivent dans",
         "     notes_fournisseurs.md, à côté (pour la relecture). -->", "",
         "Plans lus : " + ", ".join("`%s`" % f for f in pdfs), ""]
    if interdits_vus:
        L += ["## ⚠️ Plans qui NE DOIVENT PAS être diffusés", "",
              "Ces plans portent une mention qui en interdit l'usage pour la",
              "construction. Ils servent à estimer, jamais à bâtir, et **ne partent",
              "jamais chez un fournisseur** :", ""]
        L += ["- `%s`" % f for f in sorted(interdits_vus)]
        L += [""]
    L += [
         "⚠️ Texte extrait d'un PDF de CAO : il sort **collé et mutilé**.",
         "Il sert à retrouver ce que le plan dit, jamais à être recopié tel quel",
         "dans un courriel.", "", "---", ""]
    for d in volets:
        v = d["volet"]
        L.append("## %s" % v)
        L.append("")
        hits = trouvailles[v]
        if not hits:
            L.append("**Rien au plan.** Vérifier que ce volet est bien au contrat.")
            L.append("")
            continue
        for mot, frs in sorted(hits.items()):
            L.append("- **%s**" % mot)
            for fr in frs:
                L.append("  - `%s`" % fr.replace("`", "'"))
        L.append("")
    releve = os.path.join(dossier_ia, "releve_plan.md")
    open(releve, 'w', encoding='utf-8', newline='').write("\n".join(L))
    print("\n  Relevé brut écrit : %s" % releve)

    # ---- squelette de notes, jamais ecrase -----------------------------
    notes = os.path.join(dossier_ia, "notes_fournisseurs.md")
    if os.path.exists(notes):
        print("  Notes déjà présentes, laissées intactes : %s" % notes)
    else:
        N = ["# Notes fournisseurs — %s" % projet_nom, "",
             "<!-- Une note par volet, pour la relecture : le courriel court n'en",
             "     porte aucune (ni celle-ci, ni la note générique du volet).",
             "     Écrire en français lisible, avec les vraies cotes du plan :",
             "     le relevé brut (releve_plan.md) sert de matière première.",
             "     Ce fichier n'est JAMAIS écrasé par analyser_plan.py. -->", "",
             "---", ""]
        for d in volets:
            v = d["volet"]
            N.append("## %s" % v)
            N.append("")
            if not trouvailles[v]:
                N.append("<!-- Rien au plan pour ce volet. Vérifier qu'il est au")
                N.append("     contrat avant d'écrire. -->")
                N.append("")
            else:
                N.append("")
        open(notes, 'w', encoding='utf-8', newline='').write("\n".join(N))
        print("  Squelette de notes créé : %s" % notes)

    print("")
    print("  La suite : remplir notes_fournisseurs.md (pour la relecture), puis")
    print("  lancer Emails_Fournisseurs.bat, dans le 03. Soumission Client du chantier —")
    print("  le courriel court ne porte aucune note.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
