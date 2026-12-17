"""nouveau_projet.py — L'arborescence type d'un dossier de projet.

La trousse d'un nouveau dossier vit dans `Equipe_IA\\modeles\\gabarit_projet` (son `LISEZ-MOI.md`, à la racine du
gabarit, dit d'où vient chaque fichier). La structure est chronologique, du plan à la facture — **huit** étapes, dont
la deuxième et la septième se divisent en quatorze sections de métier (10A comprise), la quatrième reçoit les extras au
contrat et la troisième ses `Archives` : 38 sous-dossiers en tout. Chaque nouveau chantier en reçoit une copie à son
nom, sous `<Partage>\\Dossier Clients`.

Le contexte IA du chantier — règles de travail (`CLAUDE.md`), fichier vivant qui fait autorité, lanceur
`Emails_Fournisseurs.bat`, profil métier — vit dans `03. Soumission Client`, pas dans un dossier séparé. `creer` l'y
dépose, copié du gabarit, avec le nom du projet inscrit ; ce que le script ne sait pas reste entre crochets et
s'énumère à l'écran. Il pose aussi la trousse des extras — leurs consignes (`CLAUDE.md`), copiées du
`04. Contrat\\Extras` du gabarit (voir `poser_trousse_extras`) : un extra se tient au module Extras d'Entrepreneur
Général, jamais dans un classeur, et aucun classeur d'extras n'est posé.

La soumission, son bordereau, le calendrier et les factures reçues sont dans Entrepreneur Général, le logiciel de
l'entreprise : aucun classeur ne fait partie de la trousse. Le pilotage des dossiers est à Clara, la chargée de
projet — une seule pour tous —, que lance `Equipe_IA\\Chargé de projet.bat`. Le seul lanceur du dossier est
`Emails_Fournisseurs.bat`, qui n'a aucune ligne à remplir.

Le numéro vient de la base d'EG : il naît avec la soumission du client, et `creer --numero NNN` le reprend, vérifié
dans la base ; sans soumission, `creer --reserver [--carte N]` en réserve un neuf ; sinon `creer` refuse. La plage
900-999 reste réservée aux gabarits et aux essais. Le nom d'un nouveau dossier (« NNN. Nom (adresse) ») tient en 40
caractères au plus : chaque caractère se paie sur tous les chemins en dessous.

    python scripts/nouveau_projet.py template            # (re)bâtir l'arborescence du gabarit (modeles\\gabarit_projet)
    python scripts/nouveau_projet.py creer "Client Exemple" --numero 101          # le NNN de sa soumission dans la base
    python scripts/nouveau_projet.py creer "Client Exemple" --numero 101 --adresse "<adresse du chantier>"
    python scripts/nouveau_projet.py creer "Client Exemple" --reserver --carte 7  # sans soumission : un NNN neuf
    python scripts/nouveau_projet.py creer "Client Exemple" --sans-numero        # un dossier sans numéro (un essai)
    python scripts/nouveau_projet.py completer [projet] [--ecrire]               # ce qui manque aux dossiers existants
    python scripts/nouveau_projet.py voir                # afficher l'arborescence

`template` n'écrase jamais rien : il ajoute les dossiers manquants et laisse en place ce qui existe. `creer` refuse
d'écrire dans un dossier client existant — un dossier de projet déjà commencé ne se réinitialise pas par accident.
"""
import argparse, datetime, io, os, re, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entreprise  # noqa: E402

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOSSIER_CLIENTS = os.path.join(os.path.dirname(RACINE), "Dossier Clients")
# Le nom que `voir` donne à la racine de l'arborescence : la forme d'un nom de dossier de projet.
TEMPLATE = "NNN. Client (adresse)"

# Le classement suit l'ordre du chantier : ce qu'on dessine, ce qu'on demande, ce qu'on vend, ce qu'on signe, ce qu'on
# se dit, ce qu'on planifie, ce qu'on paie.
ETAPES = [
    "01. Plans",
    # « fournisseurs », sans préfixe « Sous-traitant- » : un sous-traitant est un fournisseur de service, et le préfixe
    # coûterait 13 caractères sur tous les chemins en dessous (CLAUDE.md, la longueur des chemins).
    "02. Soumissions fournisseurs",
    "03. Soumission Client",
    "04. Contrat",
    "05. Communication",
    "06. Échéancier sous-traitant",
    "07. Facture",
    # Ce que l'entreprise facture au client — les versements sur la construction, ses factures d'acompte. À ne pas
    # mêler à « 07. Facture », qui ne reçoit que ce qu'on PAIE aux fournisseurs et sous-traitants : d'un côté les
    # sorties, de l'autre les entrées, et la marge d'un chantier se lit.
    "08. Acompte client",
    # Pas de dossier à part pour la trousse Claude — règles de travail, fichier vivant qui fait autorité, lanceur :
    # elle est déposée dans « 03. Soumission Client » à la création (voir PROJET_IA et poser_gabarit_ia).
]

SOUMISSIONS_ST = "02. Soumissions fournisseurs"
FACTURES = "07. Facture"
ACOMPTES = "08. Acompte client"

# Le contexte IA du chantier vit dans « 03. Soumission Client ». La trousse y est déposée à côté des pièces
# d'estimation (relevé de plan, notes fournisseurs, soumission).
PROJET_IA = "03. Soumission Client"

# Les versions antérieures d'un livrable : un échéancier refait, un .bat d'avant une refonte. Le dossier est dans la
# liste du script, comme les sections : un dossier qui n'existerait que dans le gabarit dériverait d'un chantier à
# l'autre (un dossier créé par `creer` n'en aurait pas, un dossier copié à la main en aurait un).
ARCHIVES = "Archives"

# La trousse d'un nouveau dossier : `Equipe_IA\modeles\gabarit_projet`, et sous lui le « 03. Soumission Client » que
# chaque chantier reçoit — `Emails_Fournisseurs.bat`, le profil métier, `CLAUDE.md` (sous le nom `CLAUDE.md.modele`),
# `fichier_vivant_projet.md`, `notes_fournisseurs.md`, `releve_plan.md`, `PDF_ORIGINE.txt` et `.claude\`. Composé à
# partir de ce que le script connaît déjà (RACINE + PROJET_IA) : le jour où le gabarit bouge, une seule ligne change.
GABARIT = os.path.join(RACINE, "modeles", "gabarit_projet")
GABARIT_IA = os.path.join(GABARIT, PROJET_IA)
# Dans le gabarit, le CLAUDE.md d'un chantier s'appelle « CLAUDE.md.modele » : sous son vrai nom, Claude Code le
# chargerait dans les consignes d'Eve dès qu'elle lit un fichier du gabarit (le gabarit est sous Equipe_IA).
MODELE = ".modele"


def nom_pose(f):
    """Le nom d'un fichier du gabarit dans le dossier créé : « CLAUDE.md.modele » y redevient « CLAUDE.md »."""
    return f[:-len(MODELE)] if f.endswith(MODELE) else f

# Le mode d'emploi du gabarit parle du gabarit, pas du chantier : il n'a rien à faire dans un dossier client.
IA_EXCLUS = {"LISEZ-MOI.md"}

# Les pièces sans lesquelles un dossier ne démarre pas. Vérifiées APRÈS la copie et nommées une par une si elles
# manquent : un message de succès ne doit jamais cacher un lanceur absent.
ESSENTIELS = (
    "Emails_Fournisseurs.bat",  # le lanceur de la pipeline
    "Profile_Entrepreneur_Général_legé.txt",  # le profil métier
    "CLAUDE.md",
    "fichier_vivant_projet.md",
)

# ⚠️ Ce qui ne descend JAMAIS dans un dossier client : les sauvegardes et les copies mortes. Le gabarit peut en porter
# — dans `Archives\` ou à sa racine, des `<nom>.avant-<raison>` — parce qu'on sauvegarde avant chaque refonte. Le
# compte bouge de semaine en semaine ; c'est le MOTIF qui est stable, pas la liste. Deux raisons de les laisser là :
# recopiées, elles feraient croire à un historique de chantier qui n'a jamais eu lieu, et la prochaine main qui
# cherche « la dernière version du .bat » en trouverait trois. Et le poids : chaque sauvegarde se paierait dans chaque
# dossier créé. `~$…` est le verrou qu'Excel laisse derrière un classeur resté ouvert : un résidu, pas une pièce. Le
# dossier `Archives\` lui-même est toujours créé, avec ce qu'il porte de vivant.
IA_SUFFIXES_MORTS = (".bak", ".old", ".orig", ".tmp")


def est_copie_morte(nom):
    """Vrai si ce fichier est une sauvegarde ou un résidu, pas une pièce du gabarit."""
    bas = nom.lower()
    if bas.startswith("~$"):  # verrou Excel d'un classeur resté ouvert
        return True
    if ".avant-" in bas:  # notre convention : <nom>.avant-<raison>
        return True
    return bas.endswith(IA_SUFFIXES_MORTS)

CONTRAT = "04. Contrat"
# Le contrat de base se signe une fois ; les extras s'ajoutent au fil du chantier, chacun avec son prix et son
# approbation écrite. Mêlés au contrat, ils ne se totalisent plus. Un sous-dossier par extra, numéroté et portant son
# numéro de devis — la clé commune avec les courriels. Un extra n'est jamais un seul papier : le devis, l'approbation
# du client et les relevés d'heures vivent ensemble — pas les factures reçues, qui vont sous « 07. Facture ».
# ⚠️ Un extra est de l'argent qui ENTRE : il ne va donc jamais aux factures reçues des fournisseurs.
EXTRAS = "Extras"

# La trousse des extras : le `CLAUDE.md` des Extras du chantier (« CLAUDE.md.modele » au gabarit). Elle vit dans le
# gabarit, comme la trousse du « 03 », et se copie de la même façon. Tout extra, sa main-d'œuvre et son matériel vont
# au module Extras d'Entrepreneur Général, jamais dans un classeur : un classeur d'extras qui reviendrait au gabarit par
# erreur n'est jamais posé (CLASSEUR_EXTRAS_RETIRE).
GABARIT_EXTRAS = os.path.join(GABARIT, CONTRAT, EXTRAS)
CLASSEUR_EXTRAS_RETIRE = "fichier vivant des extras"

SECTIONS = [
    "SECTION 1 — EXCAVATION ET TERRASSEMENT",
    "SECTION 2 — FONDATION",
    # « / » est interdit dans un nom de dossier Windows : remplacé par un tiret.
    "SECTION 3 — STRUCTURE - CHARPENTE",
    "SECTION 4 — TOITURE",
    "SECTION 5 — PORTES ET FENÊTRES",
    "SECTION 6 — PLOMBERIE",
    "SECTION 7 — ÉLECTRICITÉ",
    "SECTION 8 — VENTILATION - HVAC",
    "SECTION 9 — ISOLATION COMPLÉMENTAIRE",
    "SECTION 10 — FINITION INTÉRIEURE",
    # Le gypse, les joints et la peinture forment un lot à part : ils se soumissionnent ensemble, chez d'autres corps
    # que la finition intérieure. Une section ne s'ajoute pas dans l'Explorateur : ici, puis `template` la porte sur
    # le gabarit — sinon le script bâtirait des dossiers différents du gabarit.
    "SECTION 10A — GYPSE, JOINTS ET PEINTURE",
    "SECTION 11 — FINITION EXTÉRIEURE",
    "SECTION 12 — DIVERS",
    "SECTION 13 — GARANTIES ET ASSURANCES",
]
# Chaque section reçoit directement ses pièces. Pas de division entre « Fournisseur » et « Sous-traitant » : un sous-
# traitant est un fournisseur de service, et deviner de quel côté ranger une facture fait perdre plus de temps que le
# classement n'en fait gagner.

INTERDITS = '<>:"/\\|?*'


def arborescence():
    """Tous les chemins relatifs à créer, dans l'ordre.

    Les mêmes sections servent DEUX fois : sous « 02. Soumissions fournisseurs » pour ce qu'on demande, sous
    « 07. Facture » pour ce qu'on paie. Un même corps de métier se lit ainsi d'un bout à l'autre — le prix annoncé en
    face du prix facturé. « Extras » sous « 04. Contrat » et « Archives » sous « 03. Soumission Client » sont dans la
    liste aussi.

    ⚠️ Une dérive ne se rattrape pas dans l'Explorateur — elle se corrige dans CETTE liste, sinon elle revient au
    dossier suivant.
    """
    chemins = list(ETAPES)
    chemins.append(os.path.join(CONTRAT, EXTRAS))
    chemins.append(os.path.join(PROJET_IA, ARCHIVES))
    for parent in (SOUMISSIONS_ST, FACTURES):
        for s in SECTIONS:
            chemins.append(os.path.join(parent, s))
    return chemins


def batir(racine):
    """Crée ce qui manque sous `racine`. Retourne (créés, déjà là)."""
    neufs, presents = [], []
    os.makedirs(racine, exist_ok=True)
    for rel in arborescence():
        chemin = os.path.join(racine, rel)
        if os.path.isdir(chemin):
            presents.append(rel)
        else:
            os.makedirs(chemin, exist_ok=True)
            neufs.append(rel)
    return neufs, presents


def poser_gabarit_ia(racine, nom):
    """Copie la trousse du gabarit dans « 03. Soumission Client ».

    Retourne (fichiers posés, octets copiés), ou None si le gabarit est introuvable. N'écrase jamais un fichier
    déjà là : un dossier repris garde son fichier vivant, qui vaut toujours plus que le gabarit vierge — et les
    pièces d'estimation déjà dans « 03. Soumission Client » ne sont pas touchées.

    ⚠️ **La copie est binaire, à `shutil.copy2`, et JAMAIS autrement.** Un classeur relu puis réécrit par
    openpyxl perdrait ses images, ses dessins et ses extensions. Ici aucun fichier n'est ouvert : chacun est
    recopié octet pour octet, comme un glisser-déposer. La contrepartie est le poids de la trousse dans chaque
    dossier créé, et le temps d'un aller-retour OneDrive. C'est le prix de fichiers intacts.
    """
    if not os.path.isdir(GABARIT_IA):
        return None
    cible = os.path.join(racine, PROJET_IA)
    # La cible ne doit jamais être le gabarit lui-même : se recopier sur soi-même ne casse rien (tout existe, donc
    # rien n'est écrit), mais autant le dire que de laisser croire à une pose.
    if (os.path.normcase(os.path.abspath(cible))
            == os.path.normcase(os.path.abspath(GABARIT_IA))):
        return [], 0
    poses, octets = [], 0
    for dossier, _, fichiers in os.walk(GABARIT_IA):
        rel = os.path.relpath(dossier, GABARIT_IA)
        dest_dir = cible if rel == "." else os.path.join(cible, rel)
        os.makedirs(dest_dir, exist_ok=True)
        for f in fichiers:
            if rel == "." and f in IA_EXCLUS:
                continue
            if est_copie_morte(f):
                continue
            dest = os.path.join(dest_dir, nom_pose(f))
            if os.path.exists(dest):
                continue
            shutil.copy2(os.path.join(dossier, f), dest)
            octets += os.path.getsize(dest)
            poses.append(os.path.relpath(dest, cible))
    return poses, octets


def poser_trousse_extras(racine):
    """Copie la trousse des extras du gabarit dans « 04. Contrat\\Extras ».

    Mêmes règles que `poser_gabarit_ia` : copie binaire à `shutil.copy2`, rien d'écrasé, ni sauvegarde ni copie
    morte, et seulement les fichiers du dossier — pas son `Archives\\`. Retourne la liste des fichiers posés, ou
    None si le gabarit est introuvable.
    """
    if not os.path.isdir(GABARIT_EXTRAS):
        return None
    cible = os.path.join(racine, CONTRAT, EXTRAS)
    if os.path.normcase(os.path.abspath(cible)) == os.path.normcase(os.path.abspath(GABARIT_EXTRAS)):
        return []
    os.makedirs(cible, exist_ok=True)
    poses = []
    for f in sorted(os.listdir(GABARIT_EXTRAS)):
        source = os.path.join(GABARIT_EXTRAS, f)
        if not os.path.isfile(source) or est_copie_morte(f):
            continue
        if CLASSEUR_EXTRAS_RETIRE in f.lower() and f.lower().endswith((".xlsx", ".xlsm", ".xls")):
            continue  # aucun classeur d'extras dans un nouveau dossier : les extras sont au module Extras d'EG
        dest = os.path.join(cible, nom_pose(f))
        if os.path.exists(dest):
            continue
        shutil.copy2(source, dest)
        poses.append(nom_pose(f))
    return poses


def separer_nom(dossier):
    """« 101. Client Exemple (123 rue Exemple, Ville) » -> (client, adresse).

    Sans parenthèse, l'adresse revient VIDE — et vide veut dire inconnue, pas à deviner.
    """
    reste = RE_NUMERO.sub("", dossier).strip()
    m = re.search(r"\s*\(([^()]*)\)\s*$", reste)
    if m:
        return reste[:m.start()].strip(), m.group(1).strip()
    return reste, ""


# Les trous que le script NE PEUT PAS boucher, dans l'ordre du LISEZ-MOI du gabarit. Le jeton sert de sonde : s'il
# n'est plus dans le fichier, c'est que quelqu'un l'a rempli, et on n'en parle plus. On ne récite pas une liste de
# mémoire, on regarde dans les fichiers.
A_LA_MAIN = (
    ("CLAUDE.md", "[ Type de projet ]",
     "le type de projet (neuve, rénovation, agrandissement)"),
    ("CLAUDE.md", "[ Ville ]", "la ville"),
    ("CLAUDE.md", "[ À REMPLIR — adresse, ville, numéro de lot ]",
     "l'adresse, la ville et le numéro de lot du bâtiment"),
    ("CLAUDE.md", "[ À REMPLIR — nom, titre, ordre professionnel ]",
     "le concepteur : nom, titre, ordre professionnel"),
    ("CLAUDE.md", "lot [ à remplir ]", "le numéro de lot, au CLAUDE.md aussi"),
    ("CLAUDE.md", "[ À REMPLIR — qui mène le dossier : la carte du CRM ]", "qui mène le dossier"),
    ("fichier_vivant_projet.md", "[ adresse, ville ]", "l'adresse et la ville"),
    ("fichier_vivant_projet.md", "**Lot [ numéro ]**", "le numéro de lot"),
)

# Ce qui n'est pas un jeton mais une manœuvre : le script ne peut pas la faire — il ne connaît pas les plans.
ETAPES_MANUELLES = (
    "PDF_ORIGINE.txt : nom d'origine, taille et MD5 des plans, AVANT la "
    "pipeline\n       (l'étape 1 renomme en 0(1).pdf — irréversible sans ce fichier)",
)


def manques(cible):
    """Les jetons de A_LA_MAIN encore en place. Rend [(fichier, quoi), …]."""
    reste = []
    for f, jeton, quoi in A_LA_MAIN:
        chemin = os.path.join(cible, f)
        if not os.path.isfile(chemin):
            continue
        # Lecture binaire puis décodage : on ne teste qu'une présence, aucune raison de laisser Python traduire des
        # fins de ligne au passage.
        with open(chemin, "rb") as fh:
            texte = fh.read().decode("utf-8", "replace")
        if jeton in texte:
            reste.append((f, quoi))
    return reste


def personnaliser(cible, dossier, adresse=""):
    """Inscrit dans la trousse ce que le script SAIT, et nomme le reste à l'écran.

    **Ce qu'il sait** : le nom du dossier (il vient de le composer), le nom du client (ce nom moins le numéro et
    moins la parenthèse), l'adresse si `--adresse` l'a donnée ou si elle est déjà dans le nom du dossier, et la
    date du jour. Rien d'autre. Le type de bâtiment, la ville, le numéro de lot, le concepteur, le facteur de
    prix, le taux horaire : le script ne les a pas. Les deviner serait inventer, et un chiffre inventé dans un
    fichier qui « fait autorité » se propage ensuite dans toutes les soumissions du dossier. Ils restent entre
    crochets et sont ÉNUMÉRÉS, un par un.

    ⚠️ Les jetons cherchés sont ceux du gabarit, mot pour mot : un jeton qui n'y est pas ne remplit RIEN, en
    silence. Un gabarit qui change ses crochets change aussi `tables`, plus bas.

    ⚠️ **Ne JAMAIS remplacer « [ À REMPLIR ] » partout.** Dans `fichier_vivant_projet.md` il paraît SIX fois, et
    quatre d'entre elles sont le technologue, l'arpenteur-géomètre, le génie septique et le puisatier. Un
    remplacement global inscrirait le client comme arpenteur ET comme puisatier — quatre faux interlocuteurs dans
    le fichier qui fait autorité. Chaque jeton est donc remplacé ANCRÉ à sa ligne (« Client : **[ À REMPLIR ]** »,
    « | Clients | [ À REMPLIR ] | »), jamais nu.
    """
    client, adresse_du_nom = separer_nom(dossier)
    adresse = (adresse or adresse_du_nom).strip()
    aujourd_hui = datetime.date.today().isoformat()

    # Remplacements ancrés, fichier par fichier, du jeton le plus long au plus court : « [ À REMPLIR — Nom du client ]
    # » contient « À REMPLIR », il passe donc AVANT tout ce qui ressemble à « [ À REMPLIR ] ».
    tables = {
        "CLAUDE.md": [
            ("[ À REMPLIR — Nom du client ]", client),
            ("| Client | [ À REMPLIR ] |", "| Client | %s |" % client),
        ],
        "fichier_vivant_projet.md": [
            ("[ À REMPLIR — Nom du client ]", client),
            ("Client : **[ À REMPLIR ]**", "Client : **%s**" % client),
            ("| Clients | [ À REMPLIR ] |", "| Clients | %s |" % client),
            ("[ NNN. Nom du client (adresse) ]", dossier),
            # La date du jour EST la date de création du dossier : « dernière mise à jour » et la ligne « v1 » de
            # l'historique disent vrai.
            ("[ AAAA-MM-JJ ]", aujourd_hui),
        ],
        "notes_fournisseurs.md": [
            ("[ À REMPLIR — NNN. Nom du client (adresse) ]", dossier),
            # Pas la date ici : « Rédigé le … d'après [ nom du plan ] » serait faux — rien n'est rédigé et aucun plan
            # n'est encore lu.
        ],
        "PDF_ORIGINE.txt": [
            ("[ NNN. Nom du client (adresse, ville) ]", dossier),
            # Pas « Écrit le » non plus : ce formulaire se remplit à la main, AVANT le renommage des PDF, et le
            # renommage est irréversible sans lui. Le pré-dater laisserait croire qu'il a été fait.
        ],
    }
    if adresse:
        # On connaît l'adresse, pas le lot : on remplit l'une et on laisse l'autre en trou VISIBLE, plutôt que
        # d'effacer la demande de lot.
        tables["CLAUDE.md"].append(
            ("[ À REMPLIR — adresse, ville, numéro de lot ]",
             "%s — lot [ à remplir ]" % adresse))
        tables["fichier_vivant_projet.md"].append(("[ adresse, ville ]", adresse))

    faits = []
    for f, paires in sorted(tables.items()):
        chemin = os.path.join(cible, f)
        if not os.path.isfile(chemin):
            continue
        # newline="" aux DEUX bouts. Sans lui, Python traduit les fins de ligne à la lecture et les réécrit à sa façon
        # : les .md et .txt du gabarit sont en LF, les .bat en CRLF. On ne touche ni à l'un ni à l'autre.
        with io.open(chemin, encoding="utf-8", newline="") as fh:
            texte = fh.read()
        neuf, combien = texte, 0
        for jeton, valeur in paires:
            combien += neuf.count(jeton)
            neuf = neuf.replace(jeton, valeur)
        if neuf != texte:
            with io.open(chemin, "w", encoding="utf-8", newline="") as fh:
                fh.write(neuf)
            faits.append((f, combien))

    print("  Personnalisation de « %s » :" % PROJET_IA)
    for f, combien in faits:
        print("     %-28s %d jeton(s) rempli(s)" % (f, combien))
    if not faits:
        print("     rien à remplir : les jetons du gabarit sont déjà bouchés.")
    print("     client retenu : « %s »" % client)
    print("     adresse       : %s"
          % ("« %s »" % adresse if adresse
             else "INCONNUE — la donner par --adresse, ou la mettre à la main"))

    reste = manques(cible)
    if reste or ETAPES_MANUELLES:
        print("  ⚠  À FAIRE À LA MAIN avant la première séance :")
    for f, quoi in reste:
        print("     - %s : %s" % (f, quoi))
    for etape in ETAPES_MANUELLES:
        print("     - %s" % etape)


def verifier_socle():
    if not os.path.isdir(DOSSIER_CLIENTS):
        sys.exit(f"dossier introuvable : {DOSSIER_CLIENTS}")


def cmd_template(a):
    verifier_socle()
    racine = GABARIT  # Equipe_IA\modeles\gabarit_projet
    neufs, presents = batir(racine)
    print(f"{racine}")
    print(f"  {len(neufs)} dossier(s) créé(s), {len(presents)} déjà en place "
          f"({len(neufs) + len(presents)} au total).")


RE_NUMERO = re.compile(r"^(\d{3})\.\s")

# Ni chantiers ni numéros : ces noms restent à l'écart de la série.
HORS_SERIE = {"template", "projet_ia", "nouveau dossier"}

# ⚠️ La plage 900-999 est RÉSERVÉE aux gabarits et aux essais — les copies de test « 999. ... ». Sans cette réserve,
# une copie d'essai compterait comme projet 999 et le prochain chantier porterait le numéro 1000.
NUMERO_RESERVE_MIN = 900


def prochain_numero():
    """Le plus grand numéro de CHANTIER en place, plus un.

    Les numéros ne sont jamais recalculés d'après l'ordre alphabétique ou la date : un numéro attribué est une
    étiquette, et une étiquette qui bouge ne sert à rien. On lit ce qui existe, on prend la suite — en sautant la
    plage réservée aux gabarits (900-999).
    """
    vus = []
    if os.path.isdir(DOSSIER_CLIENTS):
        for nom in os.listdir(DOSSIER_CLIENTS):
            if not os.path.isdir(os.path.join(DOSSIER_CLIENTS, nom)):
                continue
            if nom.strip().lower() in HORS_SERIE:
                continue
            m = RE_NUMERO.match(nom)
            if m and int(m.group(1)) < NUMERO_RESERVE_MIN:
                vus.append(int(m.group(1)))
    return (max(vus) + 1) if vus else 1


def numero_de_la_base(v):
    """Le NNN donné par la base d'EG (le numéro d'un nouveau dossier vient toujours de la base) : de 1 à 899, hors
    de la plage des gabarits, et pris par aucun dossier.
    """
    v = str(v).strip()
    if not re.fullmatch(r"\d{1,3}", v):
        sys.exit(f"refus : --numero « {v} » : un numéro de 1 à {NUMERO_RESERVE_MIN - 1}")
    n = int(v)
    if not 1 <= n < NUMERO_RESERVE_MIN:
        sys.exit(f"refus : --numero {n} : de 1 à {NUMERO_RESERVE_MIN - 1} (la plage {NUMERO_RESERVE_MIN}-999 est "
                 f"réservée aux gabarits)")
    if os.path.isdir(DOSSIER_CLIENTS):
        for x in os.listdir(DOSSIER_CLIENTS):
            m = RE_NUMERO.match(x)
            if m and int(m.group(1)) == n and os.path.isdir(os.path.join(DOSSIER_CLIENTS, x)):
                sys.exit(f"refus : le numéro {n:03d} est déjà pris au disque : « {x} ». Rien n'a été créé.")
    plus_haut = prochain_numero() - 1
    if n <= plus_haut:
        print(f"  ⚠  numéro {n:03d} plus bas que le plus haut du disque ({plus_haut:03d}) : vérifier qu'il "
              f"vient bien de la base.")
    return n


# Les numéros de dossier de la base d'EG : GET /soumission/api/dossiers (le prochain et les numéros réservés),
# POST /soumission/api/dossiers/reserver {pour, questionnaire?} → {numero}, et la liste des soumissions (leur champ
# « dossier »). L'adresse est celle de l'entreprise dans le logiciel (profil de l'entreprise), par le jeton d'Eve
# (acces_base.py) ; sans base, rien ne se crée.
SITE_EG = entreprise.SITE

# Pendant un essai (EG_SITE, acces_base.py), ce script ne vise que la vraie base : le jeton d'essai y serait refusé
# (401), et chaque refus compte parmi les essais qui bloquent l'adresse du bureau. Il refuse donc de tourner.
if (os.environ.get("EG_SITE") or "").strip().rstrip("/") not in ("", SITE_EG):
    sys.exit("refus : nouveau_projet.py ne vise que la production ; pas pendant l'essai (EG_SITE). Rien n'a été tenté.")


def base_eg(methode, chemin, corps=None):
    import json
    import urllib.error
    import urllib.request
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import acces_base as ACCES
    jeton = ACCES.jeton()
    if not jeton:
        sys.exit("refus : pas de jeton d'Eve (acces_base.env) : le numéro vient de la base, qui ne se joint "
                 "pas d'ici. Rien n'a été créé.")
    entetes = {"Accept": "application/json", "Authorization": "Bearer " + jeton}
    data = None
    if corps is not None:
        data = json.dumps(corps).encode("utf-8")
        entetes["Content-Type"] = "application/json"
    req = urllib.request.Request(SITE_EG + chemin, data=data, headers=entetes, method=methode)
    try:
        with ACCES.OUVREUR.open(req, timeout=60) as r:
            return r.status, json.loads(r.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8") or "{}")
        except Exception:
            return e.code, {}
    except Exception as e:
        sys.exit(f"refus : la base ne répond pas ({e}). Rien n'a été créé.")


def verifier_dans_la_base(n):
    """Un --numero doit être connu de la base : réservé, ou le dossier d'une soumission."""
    nnn = f"{n:03d}"
    code, d = base_eg("GET", "/soumission/api/dossiers")
    if code != 200:
        sys.exit(f"refus : la base ne rend pas ses numéros ({code}). Rien n'a été créé.")
    reserves = {str(r.get("numero")) for r in d.get("reserves") or []}
    code, s = base_eg("GET", "/soumission/api/soumissions")
    if code != 200:
        sys.exit(f"refus : la base ne rend pas ses soumissions ({code}). Rien n'a été créé.")
    soumissions = {str(x.get("dossier") or "") for x in s.get("soumissions") or []}
    if nnn not in reserves and nnn not in soumissions:
        sys.exit(f"refus : le numéro {nnn} n'est ni réservé ni le dossier d'une soumission dans la base (le prochain "
                 f"est {d.get('prochain')}). Prendre celui de la soumission du client, ou --reserver. Rien n'a été créé.")


def reserver_dans_la_base(nom, carte=None):
    """Réserve le prochain NNN dans la base (une réservation à la fois, sous verrou) et le rend."""
    corps = {"pour": f"nouveau_projet.py : {nom}"[:120]}
    if carte:
        corps["questionnaire"] = int(str(carte).lower().lstrip("qr#"))
    code, d = base_eg("POST", "/soumission/api/dossiers/reserver", corps)
    if code != 201 or not str(d.get("numero") or "").isdigit():
        sys.exit(f"refus : la base n'a pas réservé de numéro ({code} {d.get('erreur', '')}). Rien n'a été créé.")
    print(f"  numéro réservé dans la base : {d['numero']} ({corps['pour']})")
    return d["numero"]


def cmd_completer(a):
    """Ajoute l'arborescence type aux dossiers de projet qui l'ont perdue.

    Ne cree QUE ce qui manque et ne deplace, ne renomme, ne supprime rien : les dossiers libres deja en place (nommes
    a la main) restent ou ils sont, avec leurs pieces. Les ranger dans les sections est un travail de classement,
    piece par piece, qui touche aussi les chemins inscrits dans la base — pas un effet de bord de la creation de
    dossiers.
    """
    verifier_socle()
    vises = " ".join(a.projet).strip() if a.projet else ""
    lignes = []
    for nom in sorted(os.listdir(DOSSIER_CLIENTS)):
        chemin = os.path.join(DOSSIER_CLIENTS, nom)
        if not os.path.isdir(chemin) or nom.strip().lower() in HORS_SERIE:
            continue
        if vises and vises.lower() not in nom.lower():
            continue
        manque = [rel for rel in arborescence()
                  if not os.path.isdir(os.path.join(chemin, rel))]
        if manque:
            lignes.append((nom, chemin, manque))

    if not lignes:
        print("Rien a completer : tous les dossiers vises ont l'arborescence.")
        return

    total = sum(len(m) for _, _, m in lignes)
    for nom, _, manque in lignes:
        print("  %-45s %2d dossier(s) a creer" % (nom, len(manque)))
    print("\n%d dossier(s) de projet, %d sous-dossier(s) au total." % (len(lignes), total))

    if not a.ecrire:
        print("Rien n'a ete cree. Ajouter --ecrire pour appliquer.")
        return
    faits, trousses = 0, 0
    for nom, chemin, manque in lignes:
        neufs, _ = batir(chemin)
        faits += len(neufs)
        # La trousse Claude va dans « 03. Soumission Client » (PROJET_IA). On ne la pose QUE si ce dossier est vide :
        # sur un chantier déjà travaillé, le « 03 » porte les pièces d'estimation (et parfois déjà un fichier vivant)
        # — on n'y touche pas. Cela évite aussi de ressusciter un fichier vivant dans un dossier qu'on vient de vider
        # volontairement.
        ia = os.path.join(chemin, PROJET_IA)
        if os.path.isdir(ia) and not os.listdir(ia):
            resultat = poser_gabarit_ia(chemin, nom)
            # `poser_gabarit_ia` rend un COUPLE — et un couple vide est vrai au sens booléen. On regarde la liste.
            if resultat and resultat[0]:
                trousses += 1
                print("  %s :" % nom)
                personnaliser(ia, nom)
    print("%d sous-dossier(s) cree(s)." % faits)
    if trousses:
        print("%d trousse(s) « %s » posee(s)." % (trousses, PROJET_IA))


def cmd_creer(a):
    verifier_socle()
    nom = " ".join(a.nom).strip().rstrip(". ")
    if not nom:
        sys.exit("nom de projet vide")
    mauvais = [c for c in INTERDITS if c in nom]
    if mauvais:
        sys.exit(f"caractères interdits dans un nom de dossier : {' '.join(mauvais)}")

    # Numérotation « NNN. Nom (adresse) ». L'adresse ne s'invente pas : sans --adresse, le dossier porte son numéro et
    # son nom, et ce nom ne change plus — l'adresse va au fichier vivant et à la table PROJETS. Le numéro naît avec la
    # soumission du client dans la base (sa carte du CRM à « Estimation ») et le dossier reprend le même, par
    # --numero ; jamais compté sur le disque : deux postes pourraient prendre le même.
    if a.sans_numero or RE_NUMERO.match(nom):
        dossier = nom
    else:
        if a.numero and a.reserver:
            sys.exit("refus : --numero (celui de la soumission) ou --reserver (un numéro neuf), pas les deux")
        # Un nom court, 40 caractères au plus : sur le poste dont la racine du dossier partagé est la plus longue, le
        # chemin le plus profond (« 02. Soumissions fournisseurs\SECTION 11 — … ») passerait 259 au-delà. Vérifié
        # AVANT la base : une réservation ne se perd pas pour un nom trop long.
        prevu = f"000. {nom}" + (f" ({a.adresse.strip()})" if a.adresse else "")
        if len(prevu) > 40:
            sys.exit(f"refus : « {prevu[5:]} » donnerait un nom de dossier de {len(prevu)} caractères ; 40 au plus "
                     f"pour un nouveau dossier (sur le poste dont la racine est la plus longue, les chemins profonds "
                     f"passeraient 259). Rien n'a été créé.")
        if a.reserver:
            n = numero_de_la_base(reserver_dans_la_base(nom, a.carte))
        elif a.numero:
            n = numero_de_la_base(a.numero)
            verifier_dans_la_base(n)
        else:
            sys.exit("refus : le numéro d'un nouveau dossier vient de la base d'EG. Donner --numero NNN, celui de la "
                     "soumission du client dans la base (soumission_base.py liste), ou --reserver [--carte N] s'il "
                     "n'a pas encore de soumission. Rien n'a été créé.")
        dossier = f"{n:03d}. {nom}"
        if a.adresse:
            dossier += f" ({a.adresse.strip()})"
    nom = dossier
    cible = os.path.join(DOSSIER_CLIENTS, nom)
    if os.path.isdir(cible) and os.listdir(cible):
        sys.exit(f"le dossier existe déjà et n'est pas vide : {cible}\n"
                 f"rien n'a été touché.")
    neufs, _ = batir(cible)
    print(f"{cible}")
    print(f"  {len(neufs)} dossier(s) créé(s) — prêt pour « {nom} ».")
    # Tout courriel de chantier se range dans « 05. Communication » dès qu'il arrive. Un projet que la table de
    # rattachement ignore n'en reçoit AUCUN, sans un mot.
    cle_projets = RE_NUMERO.match(nom).group(1) if RE_NUMERO.match(nom) else nom
    print(f"  ⚠  COURRIELS : ajouter « {cle_projets} » à la table PROJETS de "
          f"scripts/courriels_projet.py")
    print("     (noms des clients, adresse AVEC son numéro civique), sinon aucun"
          " de ses courriels ne sera rangé.")
    extras = poser_trousse_extras(cible)
    if extras is None:
        print(f"  ⚠  TROUSSE DES EXTRAS INTROUVABLE : {GABARIT_EXTRAS}")
    elif extras:
        print(f"  {len(extras)} fichier(s) dans « {CONTRAT}\\{EXTRAS} » : {', '.join(extras)}")
    resultat = poser_gabarit_ia(cible, nom)
    if resultat is None:
        # ⚠️ Un échec silencieux ici donnerait un chantier sans lanceur de pipeline. On le dit, et on le dit en
        # entier.
        print(f"  ⚠  GABARIT INTROUVABLE : {GABARIT_IA}")
        print(f"     « {PROJET_IA} » reste VIDE : ni Emails_Fournisseurs.bat (la")
        print("        pipeline), ni le profil métier, ni le fichier vivant.")
        print("     Copier le gabarit à la main avant de travailler le dossier.")
        return
    poses, octets = resultat
    print(f"  {len(poses)} fichier(s) dans « {PROJET_IA} », "
          f"{octets / (1024 * 1024):.1f} Mo copiés octet pour octet :")
    for p in sorted(poses):
        print(f"     {p}")

    # La trousse porte-t-elle ce qu'il faut pour démarrer ? Un succès ne s'annonce pas sans l'avoir vérifié.
    absents = [f for f in ESSENTIELS
               if not os.path.isfile(os.path.join(cible, PROJET_IA, f))]
    if absents:
        print("  ⚠  PIÈCE ESSENTIELLE ABSENTE — le dossier ne peut pas démarrer :")
        for f in absents:
            print(f"       {f}")
        print(f"     À aller chercher dans : {GABARIT_IA}")

    personnaliser(os.path.join(cible, PROJET_IA), nom, a.adresse)


def cmd_voir(a):
    # Ce que chaque étape porte en dessous : les sections des DEUX côtés — demandé sous le 02, payé sous le 07 —,
    # « Archives » sous le 03 et « Extras » sous le 04. L'affichage montre tout ce que `arborescence()` crée.
    enfants_de = {
        SOUMISSIONS_ST: SECTIONS,
        PROJET_IA: [ARCHIVES],
        CONTRAT: [EXTRAS],
        FACTURES: SECTIONS,
    }
    print(f"{TEMPLATE}/")
    for e in ETAPES:
        dernier_e = e == ETAPES[-1]
        print(f"{'└──' if dernier_e else '├──'} {e}")
        enfants = enfants_de.get(e, [])
        if not enfants:
            continue
        # « 07. Facture » n'est pas la dernière étape : ses sections restent rattachées au tronc, sinon l'arbre paraît
        # coupé avant le 08.
        barre = "    " if dernier_e else "│   "
        for i, s in enumerate(enfants):
            dernier_s = i == len(enfants) - 1
            print(f"{barre}{'└──' if dernier_s else '├──'} {s}")
    print(f"\n{len(arborescence())} dossiers.")


def sortie_utf8():
    """Rend la sortie console tolérante aux accents et aux « » ⚠ └──.

    `cmd.exe` ouvre parfois la console en page 850 ou 1252 ; Python y refuse alors d'écrire un caractère absent de
    la table et lève UnicodeEncodeError. `creer` détaille la trousse et énumère les trous : un plantage d'affichage
    tomberait APRÈS la copie de la trousse, et laisserait un dossier à moitié personnalisé, sans un message.
    L'affichage ne doit jamais faire échouer une création de dossier. (Les .bat du dossier posent `PYTHONIOENCODING=utf-8` et `chcp 65001` ; ceci couvre les lancements à
    la main, qui ne passent pas par eux.)
    """
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass  # console exotique ou sortie redirigée : on n'insiste pas


def main():
    sortie_utf8()
    p = argparse.ArgumentParser(description="Arborescence type d'un dossier de projet.")
    sp = p.add_subparsers(dest="cmd", required=True)

    t = sp.add_parser("template",
                      help="créer ou compléter l'arborescence du gabarit (modeles\\gabarit_projet)")
    t.set_defaults(f=cmd_template)

    c = sp.add_parser("creer", help="créer un dossier de projet à ce nom")
    c.add_argument("nom", nargs="+")
    c.add_argument("--adresse", default="",
                   help="adresse du chantier, mise entre parenthèses — "
                        "ne la donner que si une pièce la porte")
    c.add_argument("--sans-numero", action="store_true", dest="sans_numero",
                   help="ne pas préfixer d'un numéro de projet")
    c.add_argument("--numero", default="",
                   help="le NNN du dossier : celui de la soumission du client dans la base d'EG ; vérifié dans la base")
    c.add_argument("--reserver", action="store_true",
                   help="réserver un numéro neuf dans la base, pour un dossier qui n'a pas encore de soumission")
    c.add_argument("--carte", default="",
                   help="avec --reserver : le numéro de la carte du CRM (qr#N), dont l'Estimation reprendra ce numéro")
    c.set_defaults(f=cmd_creer)

    k = sp.add_parser("completer",
                      help="ajouter l'arborescence type aux dossiers existants")
    k.add_argument("projet", nargs="*",
                   help="ne viser que les dossiers dont le nom contient ceci "
                        "(vide = tous)")
    k.add_argument("--ecrire", action="store_true",
                   help="créer pour de bon ; sans ce drapeau, rien n'est touché")
    k.set_defaults(f=cmd_completer)

    v = sp.add_parser("voir", help="afficher l'arborescence sans rien créer")
    v.set_defaults(f=cmd_voir)

    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
