"""journal.py — Le fichier vivant de l'entreprise

Tient `JOURNAL.md` à la racine du dossier : une entrée par journée travaillée, la plus récente en haut, avec le
travail fait en séance et ce qui reste en suspens. Deux relevés vivent dans `Equipe_IA/Fichiers vivants` (voir
`00 ORGANIGRAMME.md`) :

- les courriels : **un fichier par boîte**, `Courriels/Courriels <Prénom>.md`, le prénom étant celui de la personne du
  profil de l'entreprise dont c'est la boîte (à défaut, la partie de l'adresse avant « @ »). Une boîte n'écrit jamais
  sur le relevé d'une autre. En routine, **chaque poste relève sa boîte PAR DÉFAUT** : un seul poste rédacteur par
  fichier. `--toutes` reste un geste manuel — deux postes peuvent servir les mêmes boîtes, et deux postes qui
  écrivent le même fichier font naître des copies en conflit ;
- la carte des chantiers : `Entreprise/Clients.md`, régénérée seulement d'un poste qui sert la boîte du Dirigeant (sa
  colonne Outlook décrit les dossiers de cette boîte).

Sans `--depuis`, le relevé reprend à la **dernière journée déjà consignée** dans le fichier de la boîte — 14 jours au
plus, la journée en cours seulement pour un fichier neuf. Un poste resté éteint rattrape donc ses journées au passage
suivant, sans qu'on ait à y penser.

    python scripts/journal.py courriels                      # aperçu, sans rien écrire
    python scripts/journal.py courriels --ecrire             # la boîte par défaut du poste
    python scripts/journal.py courriels --toutes --ecrire    # toutes ses boîtes — à la main
    python scripts/journal.py --account "prenom@exemple.ca" courriels --ecrire
    python scripts/journal.py courriels --depuis AAAA-MM-JJ --ecrire
    python scripts/journal.py courriels --tout               # sans filtrer les infolettres
    python scripts/journal.py clients --ecrire               # carte des chantiers
    python scripts/journal.py seance "Texte de la note"
    python scripts/journal.py suspens "Rappeler Client Exemple"
    python scripts/journal.py suspens --fait "Rappeler Client Exemple"   # cocher
    python scripts/journal.py suspens --fait "Client Exemple" --date AAAA-MM-JJ
    python scripts/journal.py voir [--date AAAA-MM-JJ]

`suspens --fait` sans `--date` cherche dans les suspens ouverts de TOUS les jours, le plus récent d'abord, et coche le
PREMIER qui correspond — en disant le jour où il l'a trouvé. Avec `--date`, ce jour-là seulement.

Les objets de courriel sont écrits **sans montants ni heures** (« [montant] », « [heures] ») : ni montants ni heures
dans `Equipe_IA/Fichiers vivants`. Voir `masquer_montants_heures`.

Les tableaux de courriels et la carte sont **régénérés** à chaque passage : n'y écrivez rien à la main, ce serait
perdu. Les sections « Séance » et « En suspens » ne sont qu'ajoutées — le script n'y efface jamais rien.

Le journal reste un simple fichier Markdown : il s'ouvre dans n'importe quel éditeur, se synchronise par OneDrive, et
survit à ce script.

**`JOURNAL.md` n'a qu'un écrivain : le poste qui mène** (le Serveur local s'il y en a un, sinon le poste du Répondant :
poste_local.poste_qui_mene). Les autres postes écrivent leurs lignes dans `JOURNAL_<poste>.md`, et le poste qui mène les
reporte dans `JOURNAL.md` à chacune de ses écritures et à chaque relevé de sa boîte (`journal.py reporter --ecrire` à la
main), chaque ligne avec sa date et la marque de son poste (« [poste de Prénom] »). Le report est idempotent : une
ligne déjà là ne revient jamais, même après une coupure. `voir`, `suspens --fait` et le point du matin lisent tout,
sans attendre le report. Rien ne change pour écrire. Plusieurs postes qui réécriraient le même gros fichier feraient
naître des copies en conflit ; une copie en conflit d'un journal (« JOURNAL-….md », « JOURNAL_<poste>-….md ») n'est
jamais lue : elle se signale (`voir`, `reporter`, le point du matin), à reprendre par fusion_journal.py.

    python scripts/journal.py reporter [--ecrire]            # au poste qui mène : le report des autres postes
"""
import argparse, contextlib, datetime, glob, os, re, sys, time, unicodedata

try:
    import win32com.client as win32
except ImportError:
    win32 = None  # seules les commandes de lecture/écriture du fichier restent

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOURNAL = os.path.join(RACINE, "JOURNAL.md")
# Les dossiers de projet vivent à côté de ce dépôt, dans « <Partage> ».
DOSSIER_CLIENTS = os.path.join(os.path.dirname(RACINE), "Dossier Clients")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chemins  # noqa: E402
import entreprise  # noqa: E402
import poste_local  # noqa: E402
VIVANTS = chemins.dossier("Fichiers vivants")
DOSSIER_COURRIELS = os.path.join(VIVANTS, "Courriels")
CLIENTS_MD = os.path.join(VIVANTS, "Entreprise", "Clients.md")


def cle_poste():
    """La clé de ce poste (poste_local), en lettres et chiffres ; « inconnu » à défaut."""
    return re.sub(r"[^a-z0-9]+", "", (poste_local.session() or "").strip().lower()) or "inconnu"


def _nom_du_poste(cle):
    """Pour la marque d'une ligne reportée et l'en-tête d'un journal de poste : « Serveur local », le prénom de la
    personne du poste (« Prénom (poste de travail) » pour celui dont le Serveur local tient le fond), sinon la clé."""
    if cle and cle == entreprise.cle_du_serveur():
        return "Serveur local"
    prenom = entreprise.personne_du_poste(cle).get("prenom") or ""
    serveur = entreprise.poste(entreprise.cle_du_serveur())
    if prenom and serveur and serveur.get("personne") == entreprise.poste(cle).get("personne"):
        return "%s (poste de travail)" % prenom
    return prenom or cle


# JOURNAL.md n'a qu'un écrivain, le poste qui mène ; ailleurs, JOURNAL_<poste>.md (voir l'en-tête).
ICI_ECRIVAIN = poste_local.est_poste_qui_mene()
JOURNAL_POSTE = JOURNAL if ICI_ECRIVAIN else os.path.join(RACINE, "JOURNAL_%s.md" % cle_poste())


def _prenom_de_la_boite(boite):
    """Le prénom de la personne du profil dont c'est la boîte : celle qui porte ce courriel, sinon la personne du poste
    dont c'est la boîte par défaut ; à défaut, la partie de l'adresse avant « @ »."""
    b = (boite or "").strip().lower()
    for p in entreprise.personnes():
        if (p.get("courriel") or "").strip().lower() == b and p.get("prenom"):
            return p["prenom"]
    for poste in entreprise.postes():
        if (poste.get("boite_par_defaut") or "").strip().lower() == b:
            qui = entreprise.personne_du_poste(poste["cle"])
            if qui.get("prenom"):
                return qui["prenom"]
    return b.split("@")[0]


# Une boîte = un fichier, « Courriels <Prénom>.md ». Les boîtes sont celles du profil de l'entreprise : en ajouter une
# se fait au profil (« personnes », « postes »), nulle part ailleurs.
BOITES = {b: _prenom_de_la_boite(b) for b in entreprise.boites()}

# La boîte du Dirigeant : la carte des chantiers ne se régénère que d'un poste qui la sert (voir cmd_clients).
BOITE_DU_DIRIGEANT = (entreprise.personne("dirigeant").get("courriel") or "").strip().lower()

# Sans --depuis, le relevé reprend à la dernière journée déjà consignée dans le fichier de la boîte : un poste resté
# éteint rattrape ses journées au passage suivant. Jamais plus loin que ce plafond — une grosse boîte se lit lentement.
RATTRAPAGE_JOURS = 14

OL_INBOX, OL_SENT = 6, 5
OL_MAIL_ITEM = 43
ANCRE = "<!-- entrees -->"
ANCRE_CLIENTS = "<!-- clients -->"

JOURS = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")

# Expéditeurs automatiques : consignés seulement avec --tout. Une infolettre que l'entreprise reçoit souvent s'ajoute
# ici, par un bout de son adresse.
BRUIT = ("noreply", "no-reply", "donotreply", "nepasrepondre", "ne-pas-repondre",
         "newsletter", "mailer-daemon", "postmaster", "notification@",
         "notifications@", "bounce")

ENTETE = "# Journal — " + entreprise.NOM + """

Fichier vivant : une entrée par journée travaillée, la plus récente d'abord.

- **Séance** — ce qui a été fait, décidé, envoyé. Ajouté, jamais effacé.
- **En suspens** — ce qui attend encore. `- [ ]` tant que c'est ouvert.

Les courriels et la carte des chantiers vivent dans `Equipe_IA/Fichiers vivants`
(voir `00 ORGANIGRAMME.md`). Alimenté par `scripts/journal.py`.

---

# Journées

<!-- entrees -->
"""

ENTETE_COURRIELS = """# Courriels — {nom} ({adresse})

> **Fichier vivant**, écrit par `scripts/journal.py courriels --ecrire` depuis le
> poste dont c'est la boîte par défaut. Une section par journée, la plus récente en haut.
> Chaque tableau est **régénéré** à chaque passage : ne rien y écrire à la main.
> Les décisions et les suites se consignent dans `Equipe_IA/JOURNAL.md`.

---

<!-- entrees -->
"""

ENTETE_CLIENTS = """# Clients et chantiers

> **Fichier vivant.** Le tableau entre les balises est régénéré par
> `scripts/journal.py clients --ecrire` : ne rien y écrire à la main. Le reste
> du fichier se tient à la main.

## Carte des dossiers

<!-- clients -->
_Pas encore relevé — `python scripts/journal.py clients --ecrire`._
<!-- /clients -->
"""

RENVOI_CARTE = ("_La carte des chantiers vit dans "
                "`Equipe_IA/Fichiers vivants/Entreprise/Clients.md`._")


# --------------------------------------------------------------- fichier
# Pendant que OneDrive rapatrie le fichier qu'un autre poste vient d'écrire, une lecture rend « OSError: [Errno 22]
# Invalid argument » (attributs OFFLINE + RECALL_ON_DATA_ACCESS). D'où : relire en attendant, jamais recréer le
# fichier ; et relire après chaque écriture. Les lignes perdues dans une copie en conflit : journal_conflits.py.
ESSAIS_LECTURE = 20  # au plus 20 essais…
PAUSE_LECTURE = 3  # …à 3 secondes : une minute
def _lire_patient(chemin):
    import time
    for essai in range(ESSAIS_LECTURE):
        try:
            with open(chemin, encoding="utf-8") as f:
                return f.read()
        except OSError as e:
            if essai == ESSAIS_LECTURE - 1:
                raise
            if essai == 0:
                print("  (%s se relit mal — %s ; OneDrive le rapatrie sans doute : j'attends)"
                      % (os.path.basename(chemin), e), file=sys.stderr)
            time.sleep(PAUSE_LECTURE)


def lire():
    if not os.path.exists(JOURNAL):
        return ENTETE
    return _lire_patient(JOURNAL)


def ecrire(txt):
    with open(JOURNAL, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)
    # Relire ce qui vient d'être écrit : un écart veut dire qu'un autre poste (ou OneDrive) est passé entre-temps.
    relu = _lire_patient(JOURNAL)
    if relu != txt:
        print("  ATTENTION : JOURNAL.md relu ne correspond pas à ce qui vient d'être écrit — un autre poste l'a "
              "changé au même moment. Vérifier la ligne (journal.py voir) et lancer journal_conflits.py.",
              file=sys.stderr)


def lire_fichier(chemin, entete):
    if not os.path.exists(chemin):
        return entete
    with open(chemin, encoding="utf-8") as f:
        return f.read()


def ecrire_fichier(chemin, txt):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)


# --------------------------------------------------------------- les journaux des postes
ENTETE_POSTE = "# Journal du poste {nom} — " + entreprise.NOM + """

Les lignes de Séance et d'En suspens écrites sur ce poste. Le poste qui mène (le Serveur local, sinon le poste du
Répondant) les reporte dans `JOURNAL.md`, qui reste le journal de tous ; `python scripts/journal.py voir` montre tout,
sans attendre le report. Alimenté par `scripts/journal.py` : rien à écrire à la main.

---

# Journées

<!-- entrees -->
"""


def journaux_des_postes():
    """Les JOURNAL_<poste>.md (jamais une copie en conflit de OneDrive : elle porte un tiret)."""
    return sorted(p for p in glob.glob(os.path.join(RACINE, "JOURNAL_*.md"))
                  if re.fullmatch(r"JOURNAL_[a-z0-9]+\.md", os.path.basename(p)))


def lire_poste():
    """Le journal que CE poste écrit : JOURNAL.md au poste qui mène, JOURNAL_<poste>.md ailleurs."""
    if ICI_ECRIVAIN:
        return lire()
    if not os.path.exists(JOURNAL_POSTE):
        return ENTETE_POSTE.format(nom=_nom_du_poste(cle_poste()))
    return _lire_patient(JOURNAL_POSTE)


def ecrire_poste(txt):
    if ICI_ECRIVAIN:
        return ecrire(txt)
    with open(JOURNAL_POSTE, "w", encoding="utf-8", newline="\n") as f:
        f.write(txt)
    if _lire_patient(JOURNAL_POSTE) != txt:
        print("  ATTENTION : %s relu ne correspond pas à ce qui vient d'être écrit." % os.path.basename(JOURNAL_POSTE),
              file=sys.stderr)


def assurer_entree_ordonnee(txt, d):
    """Comme assurer_entree, mais à sa place dans l'ordre des dates (la plus récente en haut) : un report ou un
    --date d'un jour plus ancien ne monte pas en tête."""
    iso = d.isoformat()
    if f"<!-- seance:{iso} -->" in txt:
        return txt
    if ANCRE not in txt:
        txt = txt.rstrip() + "\n\n" + ANCRE + "\n"
    debut = txt.index(ANCRE) + len(ANCRE)
    for m in re.finditer(r"^## (\d{4}-\d{2}-\d{2}) ", txt[debut:], re.M):
        if m.group(1) < iso:
            pos = debut + m.start()
            return txt[:pos] + gabarit_entree(d) + "\n" + txt[pos:]
    return txt.rstrip("\n") + "\n\n" + gabarit_entree(d)


MARQUE_POSTE = re.compile(r"\s*\[poste de [^\]]+\]\s*$")
SUSPENS = re.compile(r"^- \[( |x|X)\] (.*)$")


def _sans_marque(texte):
    """Le texte d'une ligne sans la marque de son poste d'origine (« [poste de …] », en fin de ligne)."""
    return MARQUE_POSTE.sub("", texte).rstrip()


def reporter_dans(txt, chemins_postes):
    """Reporte dans le texte de JOURNAL.md les lignes des JOURNAL_<poste>.md qui n'y sont pas encore ; rend
    (texte, nombre de changements). Idempotent : une ligne déjà là, avec ou sans sa marque, ne revient jamais ; un
    suspens coché sur un poste se recoche ici. Chaque ligne garde sa date (son bloc) et prend la marque de son poste."""
    n = 0
    for chemin in chemins_postes:
        cle = os.path.basename(chemin)[len("JOURNAL_"):-len(".md")]
        try:
            autre = _lire_patient(chemin)
        except OSError:
            continue
        marque = " [poste de %s]" % _nom_du_poste(cle)
        for nom in ("seance", "suspens"):
            for iso in sorted(set(re.findall(r"<!-- %s:(\d{4}-\d{2}-\d{2}) -->" % nom, autre))):
                d = datetime.date.fromisoformat(iso)
                lignes = [l.rstrip() for l in contenu_bloc(autre, nom, d).split("\n") if l.strip()]
                if not lignes:
                    continue
                txt = assurer_entree_ordonnee(txt, d)
                ici = [l.rstrip() for l in contenu_bloc(txt, nom, d).split("\n") if l.strip()]
                change = 0
                for l in lignes:
                    if nom == "seance":
                        if any(_sans_marque(x) == _sans_marque(l) for x in ici):
                            continue
                        ici.append(_sans_marque(l) + marque)
                        change += 1
                        continue
                    m = SUSPENS.match(l.strip())
                    if not m:
                        continue
                    fait, texte = m.group(1).lower() == "x", _sans_marque(m.group(2))
                    for i, x in enumerate(ici):
                        mx = SUSPENS.match(x.strip())
                        if mx and _sans_marque(mx.group(2)) == texte:
                            if fait and mx.group(1) == " ":
                                ici[i] = x.replace("- [ ]", "- [x]", 1)
                                change += 1
                            break
                    else:
                        ici.append("- [%s] %s%s" % ("x" if fait else " ", texte, marque))
                        change += 1
                if change:
                    txt = remplacer_bloc(txt, nom, d, "\n".join(ici))
                    n += change
    return txt, n


REPORT = re.compile(r"<!-- dernier-report: ([^>]*?) -->\n?")


def marquer_report(txt):
    """Note dans JOURNAL.md l'heure du dernier report, pour qu'une lectrice de JOURNAL.md seul sache ce qui lui
    manque : un commentaire juste au-dessus de l'ancre des journées."""
    marque = "<!-- dernier-report: %s -->\n" % datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    if REPORT.search(txt):
        return REPORT.sub(lambda _: marque, txt, count=1)
    return txt.replace(ANCRE, marque + ANCRE, 1) if ANCRE in txt else txt


def copies_en_conflit():
    """Les copies en conflit d'un journal (« JOURNAL-….md », « JOURNAL_<poste>-….md »), jamais lues ici."""
    vues = set()
    for motif in ("JOURNAL-*.md", "JOURNAL_*-*.md"):
        for p in glob.glob(os.path.join(RACINE, motif)):
            vues.add(os.path.basename(p))
    return sorted(vues)


def avis_copies():
    c = copies_en_conflit()
    return ("⚠️ %d copie(s) en conflit, lignes NON lues : %s — à reprendre par fusion_journal.py --motif « … »"
            % (len(c), ", ".join(c))) if c else ""


# Plusieurs sessions écrivent sur un même poste : lire, changer et réécrire le journal se fait sous un verrou de ce
# poste (hors du dossier partagé). Un verrou de plus de 60 s est abandonné ; après 20 s, on écrit quand même.
VERROU = entreprise.dossier_local("journal.verrou")


@contextlib.contextmanager
def verrou():
    fd, debut = None, time.time()
    try:
        os.makedirs(os.path.dirname(VERROU), exist_ok=True)
    except OSError:
        pass
    while True:
        try:
            fd = os.open(VERROU, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            try:
                if time.time() - os.path.getmtime(VERROU) > 60:
                    os.remove(VERROU)
                    continue
            except OSError:
                pass
            if time.time() - debut > 20:
                print("  (journal : le verrou est pris depuis 20 s ; j'écris quand même)", file=sys.stderr)
                break
            time.sleep(0.3)
        except OSError:
            break
    try:
        yield
    finally:
        if fd is not None:
            os.close(fd)
            try:
                os.remove(VERROU)
            except OSError:
                pass


def lire_tout():
    """La vue de tous les postes : JOURNAL.md, plus les lignes des JOURNAL_<poste>.md pas encore reportées (en
    mémoire seulement : rien n'est écrit)."""
    txt, _ = reporter_dans(lire(), journaux_des_postes())
    return txt


def jour_fr(d):
    return JOURS[d.weekday()]


def date_arg(s):
    if not s:
        return datetime.date.today()
    try:
        return datetime.datetime.strptime(s, "%Y-%m-%d").date()
    except ValueError:
        sys.exit(f"date illisible : {s} (format attendu : AAAA-MM-JJ)")


def gabarit_entree(d):
    # Les anciennes entrées gardent la leur.
    iso = d.isoformat()
    return (f"## {iso} — {jour_fr(d)}\n\n"
            f"### Séance\n\n"
            f"<!-- seance:{iso} -->\n"
            f"<!-- /seance:{iso} -->\n\n"
            f"### En suspens\n\n"
            f"<!-- suspens:{iso} -->\n"
            f"<!-- /suspens:{iso} -->\n\n"
            f"---\n")


def assurer_entree(txt, d):
    """Insère l'entrée du jour juste sous l'ancre si elle n'existe pas encore."""
    iso = d.isoformat()
    if f"<!-- seance:{iso} -->" in txt:
        return txt
    if ANCRE not in txt:
        txt = txt.rstrip() + "\n\n" + ANCRE + "\n"
    return txt.replace(ANCRE, ANCRE + "\n\n" + gabarit_entree(d), 1)


def gabarit_jour_courriels(d):
    iso = d.isoformat()
    return (f"## {iso} — {jour_fr(d)}\n\n"
            f"<!-- courriels:{iso} -->\n"
            f"_Pas encore relevé._\n"
            f"<!-- /courriels:{iso} -->\n\n"
            f"---\n")


def assurer_jour_courriels(txt, d):
    """Place la journée dans un fichier de courriels, dans l'ordre des dates."""
    iso = d.isoformat()
    if f"<!-- courriels:{iso} -->" in txt:
        return txt
    if ANCRE not in txt:
        txt = txt.rstrip() + "\n\n" + ANCRE + "\n"
    bloc = gabarit_jour_courriels(d)
    debut = txt.index(ANCRE) + len(ANCRE)
    for m in re.finditer(r"^## (\d{4}-\d{2}-\d{2}) ", txt[debut:], re.M):
        if m.group(1) < iso:
            pos = debut + m.start()
            return txt[:pos] + bloc + "\n" + txt[pos:]
    return txt.rstrip("\n") + "\n\n" + bloc


def derniere_journee(txt):
    """La journée la plus récente déjà relevée dans un fichier de courriels."""
    dates = re.findall(r"<!-- courriels:(\d{4}-\d{2}-\d{2}) -->", txt)
    return max((datetime.date.fromisoformat(d) for d in dates), default=None)


def remplacer_bloc(txt, nom, d, contenu):
    """Remplace le contenu entre les marqueurs. d=None pour un bloc sans date."""
    cle = nom if d is None else f"{nom}:{d.isoformat()}"
    ouvre, ferme = f"<!-- {cle} -->", f"<!-- /{cle} -->"
    if ouvre not in txt:  # journal antérieur à ce bloc
        return txt
    motif = re.compile(re.escape(ouvre) + r".*?" + re.escape(ferme), re.S)
    return motif.sub(lambda _: ouvre + "\n" + contenu.rstrip() + "\n" + ferme,
                     txt, count=1)


def contenu_bloc(txt, nom, d):
    iso = d.isoformat()
    m = re.search(re.escape(f"<!-- {nom}:{iso} -->") + r"(.*?)"
                  + re.escape(f"<!-- /{nom}:{iso} -->"), txt, re.S)
    return m.group(1).strip("\n") if m else ""


# --------------------------------------------------------------- Outlook
def ns():
    if win32 is None:
        sys.exit("pywin32 manquant.  ->  pip install pywin32")
    return win32.Dispatch("Outlook.Application").GetNamespace("MAPI")


def dossier_compte(cle, account=None):
    """Boîte de réception ou Éléments envoyés du compte visé.

    Sans `account`, c'est le magasin PAR DÉFAUT du profil — et sur un poste qui en sert deux, ce n'est pas
    forcément celui du travail. D'où ce drapeau, et la même syntaxe que `outlook_mail.py` : `--account` se place
    AVANT la sous-commande.
    """
    n = ns()
    if not account:
        return n.GetDefaultFolder(cle)
    for i in range(1, n.Folders.Count + 1):
        racine = n.Folders.Item(i)
        if account.lower() in racine.Name.lower():
            defaut = n.GetDefaultFolder(cle)
            for j in range(1, racine.Folders.Count + 1):
                sf = racine.Folders.Item(j)
                if sf.Name.lower() == defaut.Name.lower():
                    return sf
            raise SystemExit(
                f"dossier « {defaut.Name} » introuvable dans {racine.Name}")
    dispo = ", ".join(n.Folders.Item(i).Name for i in range(1, n.Folders.Count + 1))
    raise SystemExit(f"compte introuvable : {account}\ncomptes disponibles : {dispo}")


def boite_par_defaut():
    """Le nom du magasin par défaut du profil — l'adresse de la boîte."""
    try:
        return ns().GetDefaultFolder(OL_INBOX).Parent.Name
    except Exception:
        return ""


def boites_servies():
    try:
        n = ns()
        return [n.Folders.Item(i).Name for i in range(1, n.Folders.Count + 1)]
    except Exception:
        return []


def boite_connue(adresse):
    """(adresse, nom) si la boîte a son fichier de courriels, sinon (None, None)."""
    a = (adresse or "").lower()
    for cle, nom in BOITES.items():
        if cle in a:
            return cle, nom
    return None, None


def _date(v):
    try:
        return datetime.date(v.year, v.month, v.day)
    except Exception:
        return None


def _heure(v):
    try:
        return f"{v.hour:02d}:{v.minute:02d}"
    except Exception:
        return "--:--"


def est_bruit(adresse, nom):
    cible = f"{adresse or ''} {nom or ''}".lower()
    return any(b in cible for b in BRUIT)


def _cell(v, largeur=70):
    v = " ".join(str(v or "").split()).replace("|", r"\|")
    if not v:
        return "_(sans objet)_"
    return v if len(v) <= largeur else v[:largeur - 1] + "…"


# Ni montants ni heures dans Equipe_IA\Fichiers vivants (CLAUDE.md, § Les fichiers vivants). Espace, insécable
# (U+00A0) et fine insécable (U+202F) de la typographie.
_ESP = "[ " + chr(0x00A0) + chr(0x202F) + "]"
_NOMBRE = (r"(?:\d{1,3}(?:" + _ESP + r"\d{3})+(?:[.,]\d+)?"  # 1 234,56
           r"|\d{1,3}(?:,\d{3})+(?:\.\d+)?"  # 1,234.56
           r"|\d{1,3}(?:\.\d{3})+(?:,\d+)?"  # 1.234,56
           r"|\d+(?:[.,]\d+)?)")  # 1234.56 · 12,5 · 40
_MONTANT = re.compile(
    r"(?<![\w.,])" + _NOMBRE + _ESP + r"?(?:[kKmM]" + _ESP + r"?)?"
    r"(?:\$(?:" + _ESP + r"?CAD?(?!\w))?|dollars?(?!\w))"
    r"|\$" + _ESP + r"?" + _NOMBRE + r"(?!\d)(?:" + _ESP + r"?[kKmM](?!\w))?")
# « 12,5 h », « 40 h », « 12h » isolé, « 40 heures », « 8 hrs ». Une heure d'horloge suivie de ses minutes (« 7 h 30
# », « 14h15 ») n'est PAS une quantité d'heures : le (?!\w) écarte « 14h15 », le dernier (?!…) écarte « 7 h 30 ».
_HEURES = re.compile(
    r"(?<![\w.,])" + _NOMBRE + _ESP + r"?h(?:eures?|rs?|res)?(?!\w)"
    r"(?!" + _ESP + r"?\d{2}(?!\d))")


def masquer_montants_heures(texte):
    """Rend `texte` sans montants en dollars ni quantités d'heures.

    « heures travaillées : 12,5 h » → « heures travaillées : [heures] » ; « Rendez-vous à 7 h 30 » → inchangé
    (heure d'horloge). Appliquée à l'objet ENTIER, avant la coupe à 70 caractères de `_cell` : un montant coupé en
    deux (« 1 234,5… ») échapperait au motif.
    """
    texte = _MONTANT.sub("[montant]", texte or "")
    return _HEURES.sub("[heures]", texte)


def releve(depuis, jusqua, tout=False, account=None):
    """Messages reçus et envoyés entre deux dates, du plus ancien au plus récent.

    Les dossiers sont ceux que parcourt la veille (classer_courriels.dossiers_courrier) : ni Éléments supprimés,
    ni Brouillons, ni Courrier indésirable, ni Boîte d'envoi, ni les dossiers de synchronisation. Un courriel est
    « envoyé » s'il est aux Éléments envoyés, ou si la boîte en est l'expéditrice (un envoi classé ensuite dans un
    dossier de projet) ; le même courriel trouvé dans deux dossiers ne compte qu'une fois.
    """
    import classer_courriels as cc
    try:
        racine, _nom = cc.magasin(account)
    except SystemExit as e:
        print(f"boîte inaccessible : {e}", file=sys.stderr)
        return []
    soi = (account or "").strip().lower()
    lignes, vus = [], set()
    for dossier, _nom_dossier, est_envoyes in cc.dossiers_courrier(racine):
        for it in cc.courriels_du_dossier(dossier, depuis, est_envoyes):
            try:
                de_smtp = (cc.propriete(it, cc.PR_SENDER_SMTP)
                           or getattr(it, "SenderEmailAddress", "") or "").strip().lower()
                envoye = est_envoyes or (bool(soi) and de_smtp == soi)
                sens = "envoyé" if envoye else "reçu"
                quand = getattr(it, "SentOn" if envoye else "ReceivedTime", None)
                d = _date(quand)
                if d is None or d > jusqua or d < depuis:
                    continue
                if sens == "reçu":
                    qui_nom = getattr(it, "SenderName", "") or ""
                    qui_adr = getattr(it, "SenderEmailAddress", "") or ""
                else:
                    qui_nom = getattr(it, "To", "") or ""
                    qui_adr = qui_nom
                if not tout and sens == "reçu" and est_bruit(qui_adr, qui_nom):
                    continue
                objet = getattr(it, "Subject", "") or ""
                cle = (d, _heure(quand), sens, objet)
                if cle in vus:
                    continue
                vus.add(cle)
                try:
                    pj = len(it.Attachments)
                except Exception:
                    pj = 0
                lignes.append(dict(date=d, heure=_heure(quand), sens=sens,
                                   qui=qui_nom or qui_adr, objet=objet, pj=pj))
            except Exception:
                continue
    lignes.sort(key=lambda r: (r["date"], r["heure"]))
    return lignes


def tableau(lignes, d):
    """Tableau Markdown des messages d'une journée."""
    duj = [r for r in lignes if r["date"] == d]
    if not duj:
        return "_Aucun courriel ce jour-là._"
    out = ["| Heure | Sens | Correspondant | Objet | PJ |",
           "|---|---|---|---|---|"]
    for r in duj:
        fleche = "↘ reçu" if r["sens"] == "reçu" else "↗ envoyé"
        pj = str(r["pj"]) if r["pj"] else "—"
        # Ce tableau sert au fichier ET à l'aperçu à l'écran : un seul endroit.
        out.append(f"| {r['heure']} | {fleche} | {_cell(r['qui'], 40)} "
                   f"| {_cell(masquer_montants_heures(r['objet']))} | {pj} |")
    recus = sum(1 for r in duj if r["sens"] == "reçu")
    out.append("")
    out.append(f"_{len(duj)} message(s) — {recus} reçu(s), "
               f"{len(duj) - recus} envoyé(s)._")
    return "\n".join(out)


# --------------------------------------------------------------- clients
# Mots trop courants pour rapprocher deux dossiers à eux seuls.
VIDES = {"plan", "plans", "projet", "projets", "dossier", "nouveau",
         "maison", "client", "clients", "inc", "chalet", "autres", "liste"}


def _sansaccents(s):
    s = unicodedata.normalize("NFD", s or "")
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower()


def _mots(s):
    return {m for m in re.split(r"[^a-z0-9]+", _sansaccents(s))
            if len(m) > 3 and m not in VIDES}


def dossiers_courrier():
    """Tous les sous-dossiers de courrier du profil, pour l'appariement."""
    if win32 is None:
        return []
    out = []

    def marche(f, prof=0):
        if prof > 4:
            return
        try:
            for i in range(1, f.Folders.Count + 1):
                sf = f.Folders.Item(i)
                out.append(sf.Name)
                marche(sf, prof + 1)
        except Exception:
            return

    try:
        n = ns()
        for i in range(1, n.Folders.Count + 1):
            marche(n.Folders.Item(i))
    except Exception as e:
        print(f"dossiers Outlook illisibles : {e}", file=sys.stderr)
    return out


# L'arborescence type n'est pas un chantier : elle ne figure pas dans la carte.
HORS_CARTE = {"template", "999. client (adresse, ville)", "nouveau dossier",
              "projet_ia"}


def scan_clients():
    """Un dictionnaire par dossier de projet : activité réelle et volume."""
    if not os.path.isdir(DOSSIER_CLIENTS):
        return None
    out = []
    for nom in sorted(os.listdir(DOSSIER_CLIENTS)):
        chemin = os.path.join(DOSSIER_CLIENTS, nom)
        if not os.path.isdir(chemin) or nom.strip().lower() in HORS_CARTE:
            continue
        recent, fichiers = 0, 0
        for rep, _, noms in os.walk(chemin):
            for f in noms:
                fichiers += 1
                try:
                    recent = max(recent, os.path.getmtime(os.path.join(rep, f)))
                except OSError:
                    pass
        out.append(dict(nom=nom, fichiers=fichiers,
                        date=(datetime.date.fromtimestamp(recent).isoformat()
                              if recent else "—")))
    out.sort(key=lambda c: c["date"], reverse=True)
    return out


def tableau_clients(clients, courrier):
    if clients is None:
        return (f"_Dossier introuvable : `{DOSSIER_CLIENTS}`._")
    if not clients:
        return "_Aucun dossier de projet._"
    out = ["| Projet / client | Dernière pièce | Fichiers | Dossier Outlook |",
           "|---|---|---|---|"]
    for c in clients:
        mots = _mots(c["nom"])
        # Deux noms en commun valent mieux qu'un prénom partagé par trois clients.
        scores = {}
        for d in {x for x in courrier}:
            n = len(mots & _mots(d))
            if n:
                scores[d] = n
        meilleur = max(scores.values()) if scores else 0
        apparies = sorted(d for d, n in scores.items() if n == meilleur)
        lien = ", ".join(f"`{d}`" for d in apparies[:2]) if apparies else "—"
        out.append(f"| {_cell(c['nom'], 40)} | {c['date']} "
                   f"| {c['fichiers']} | {lien} |")
    out.append("")
    out.append(f"_{len(clients)} dossier(s) dans_ `Dossier Clients` "
               f"— _relevé le {datetime.date.today().isoformat()}._")
    return "\n".join(out)


def cmd_clients(a):
    # La colonne « Dossier Outlook » décrit les dossiers de la boîte du DIRIGEANT (profil de l'entreprise). Régénérée
    # d'un poste qui ne la sert pas, elle se viderait ou mentirait.
    sert = bool(BOITE_DU_DIRIGEANT) and any(BOITE_DU_DIRIGEANT in b.lower() for b in boites_servies())
    if a.ecrire and not a.sans_outlook and not sert:
        sys.exit("La carte se régénère depuis un poste qui sert la boîte du Dirigeant (%s) : sa colonne Outlook "
                 "décrit les dossiers de cette boîte.\n"
                 "Ailleurs : ajouter --sans-outlook, et la colonne sera vide."
                 % (BOITE_DU_DIRIGEANT or "à inscrire au profil de l'entreprise"))
    clients = scan_clients()
    courrier = [] if a.sans_outlook else dossiers_courrier()
    bloc = tableau_clients(clients, courrier)
    if not a.ecrire:
        print(bloc)
        return
    txt = lire_fichier(CLIENTS_MD, ENTETE_CLIENTS)
    if ANCRE_CLIENTS not in txt:
        txt = (txt.rstrip() + "\n\n## Carte des dossiers\n\n" + ANCRE_CLIENTS
               + "\n<!-- /clients -->\n")
    ecrire_fichier(CLIENTS_MD, remplacer_bloc(txt, "clients", None, bloc))
    # L'ancienne carte du journal ne se tient plus : un renvoi à sa place (JOURNAL.md : son seul écrivain).
    journal = lire()
    if ICI_ECRIVAIN and ANCRE_CLIENTS in journal:
        neuf = remplacer_bloc(journal, "clients", None, RENVOI_CARTE)
        if neuf != journal:
            ecrire(neuf)
    print(f"Clients.md — carte des chantiers à jour "
          f"({0 if clients is None else len(clients)} dossier(s)).")


# --------------------------------------------------------------- commandes
def cmd_courriels(a):
    if poste_local.est_poste_de_travail() and not getattr(a, "account", None) and not a.toutes:
        # Le poste de travail de la personne dont le Serveur local tient le fond : le serveur relève sa boîte.
        _, nom = boite_connue(entreprise.poste(entreprise.cle_du_serveur()).get("boite_par_defaut") or "")
        print("Relevé fait par le Serveur local (%s, chaque heure) : rien ici. --account ADRESSE pour une boîte précise."
              % ("Courriels %s.md" % nom if nom else "sa boîte par défaut"))
        return 0
    # Au poste qui mène, le relevé reporte aussi dans JOURNAL.md les lignes des autres postes.
    if ICI_ECRIVAIN and a.ecrire:
        try:
            cmd_reporter(argparse.Namespace(ecrire=True))
        except Exception as e:  # le relevé passe avant
            print("  (report des journaux des postes : %s)" % e, file=sys.stderr)
    # Sans --depuis, chaque boîte reprend à sa propre dernière journée.
    depuis = date_arg(a.depuis) if a.depuis else None
    jusqua = date_arg(a.jusqu_a) if a.jusqu_a else datetime.date.today()
    if depuis and depuis > jusqua:
        sys.exit("--depuis est postérieur à --jusqu-a")
    if a.toutes:
        cibles = [b for b in boites_servies() if boite_connue(b)[0]]
        if not cibles:
            sys.exit("aucune boîte connue n'est servie sur ce poste "
                     "(les boîtes du profil de l'entreprise : profil_entreprise.json)")
    else:
        cibles = [getattr(a, "account", None) or boite_par_defaut()]
    for boite in cibles:
        relever_boite(boite, depuis, jusqua, a)


def relever_boite(boite, depuis, jusqua, a):
    """Relève une boîte dans SON fichier — jamais dans celui d'une autre.

    Sans `depuis`, reprend à la dernière journée déjà consignée — elle a pu n'être relevée que le matin — sans
    remonter plus de RATTRAPAGE_JOURS jours. Un fichier encore vide ne reçoit que la journée en cours.
    """
    adresse, nom = boite_connue(boite)
    if not adresse:
        sys.exit(f"boîte inconnue : {boite!r} — elle n'a pas de fichier dans "
                 f"Fichiers vivants/Courriels (l'ajouter au profil de l'entreprise : profil_entreprise.json)")
    chemin = os.path.join(DOSSIER_COURRIELS, f"Courriels {nom}.md")
    txt = lire_fichier(chemin, ENTETE_COURRIELS.format(nom=nom, adresse=adresse))
    if depuis is None:
        derniere = derniere_journee(txt)
        plancher = jusqua - datetime.timedelta(days=RATTRAPAGE_JOURS)
        depuis = jusqua if derniere is None else min(jusqua, max(derniere, plancher))
    lignes = releve(depuis, jusqua, a.tout, adresse)

    jours = []
    d = depuis
    while d <= jusqua:
        if any(r["date"] == d for r in lignes) or d == datetime.date.today():
            jours.append(d)
        d += datetime.timedelta(days=1)

    if not a.ecrire:
        print(f"\n# Courriels {nom} — {adresse} — du {depuis} au {jusqua}")
        for j in jours:
            print(f"\n## {j.isoformat()} — {jour_fr(j)}\n")
            print(tableau(lignes, j))
        if not jours:
            print("Aucun message sur la période.")
        return

    for j in jours:
        txt = assurer_jour_courriels(txt, j)
        txt = remplacer_bloc(txt, "courriels", j, tableau(lignes, j))
    ecrire_fichier(chemin, txt)
    print(f"Courriels {nom}.md — du {depuis} au {jusqua}, "
          f"{len(jours)} journée(s) mise(s) à jour "
          f"({len(lignes)} message(s) relevé(s)).")


def _texte_du_poste():
    """Le journal de ce poste, prêt à changer : au poste qui mène, JOURNAL.md avec d'abord le report des autres
    postes."""
    txt = lire_poste()
    if ICI_ECRIVAIN:
        txt, n = reporter_dans(txt, journaux_des_postes())
        if n:
            txt = marquer_report(txt)
    return txt


def _ajouter_ligne(nom, d, ligne):
    """Ajoute une ligne au journal de CE poste : JOURNAL.md au poste qui mène, JOURNAL_<poste>.md ailleurs."""
    with verrou():
        txt = assurer_entree_ordonnee(_texte_du_poste(), d)
        actuel = contenu_bloc(txt, nom, d)
        corps = (actuel + "\n" + ligne).strip("\n") if actuel else ligne
        ecrire_poste(remplacer_bloc(txt, nom, d, corps))


def cmd_seance(a):
    d = date_arg(a.date)
    _ajouter_ligne("seance", d, "- " + " ".join(a.texte))
    print(f"{os.path.basename(JOURNAL_POSTE)} — note ajoutée au {d.isoformat()}.")


def cmd_suspens(a):
    texte = " ".join(a.texte)
    if a.fait:
        # Sans --date, TOUS les jours, le plus récent d'abord : un suspens se règle rarement le jour où il a été
        # ouvert. Avec --date, ce jour-là seulement. Dans la vue de tous les postes : un suspens qui vit dans le journal
        # d'un autre poste ne s'y réécrit pas ; sa coche s'écrit dans le journal de ce poste, et le poste qui mène la
        # reporte dans JOURNAL.md.
        tout = lire_tout()
        if a.date:
            jours = [date_arg(a.date)]
        else:
            jours = sorted({datetime.date.fromisoformat(x) for x in re.findall(
                r"<!-- suspens:(\d{4}-\d{2}-\d{2}) -->", tout)}, reverse=True)
        for d in jours:
            cible = None
            for l in contenu_bloc(tout, "suspens", d).split("\n"):
                if texte.lower() in l.lower() and "- [ ]" in l:
                    cible = l
                    break
            if cible is None:
                continue
            visee = _sans_marque(re.sub(r"^- \[ \]\s*", "", cible.strip()))
            with verrou():
                txt = assurer_entree_ordonnee(_texte_du_poste(), d)
                lignes = [l for l in contenu_bloc(txt, "suspens", d).split("\n") if l.strip()]
                for i, l in enumerate(lignes):
                    m = SUSPENS.match(l.strip())
                    if m and m.group(1) == " " and _sans_marque(m.group(2)) == visee:
                        lignes[i] = l.replace("- [ ]", "- [x]", 1)
                        break
                else:
                    lignes.append("- [x] " + visee)
                ecrire_poste(remplacer_bloc(txt, "suspens", d, "\n".join(lignes)))
            print(f"{os.path.basename(JOURNAL_POSTE)} — coché au {d.isoformat()} : {texte}")
            # La ligne cochée, pour voir tout de suite si ce n'était pas la bonne : on coche le PREMIER qui correspond.
            ligne = "- [x] " + visee
            print("  " + (ligne if len(ligne) <= 160 else ligne[:159] + "…"))
            return
        sys.exit(f"rien d'ouvert ne correspond à : {texte}")
    d = date_arg(a.date)
    _ajouter_ligne("suspens", d, "- [ ] " + texte)
    print(f"{os.path.basename(JOURNAL_POSTE)} — en suspens ajouté au {d.isoformat()}.")


def cmd_voir(a):
    brut = lire()
    txt, manque = reporter_dans(brut, journaux_des_postes())
    m = REPORT.search(brut)
    # La première ligne dit ce que JOURNAL.md seul n'a pas encore.
    print("(Vue de tous les postes : JOURNAL.md%s ; %d changement(s) des journaux des postes pas encore reporté(s) "
          "dans JOURNAL.md.)" % (" — dernier report : %s" % m.group(1) if m else "", manque))
    if avis_copies():
        print(avis_copies())
    if not a.date:
        print(txt)
        return
    d = date_arg(a.date)
    iso = d.isoformat()
    m = re.search(r"^## " + re.escape(iso) + r".*?(?=^## |\Z)", txt, re.S | re.M)
    print(m.group(0).rstrip() if m else f"Aucune entrée au {iso}.")


def cmd_reporter(a):
    """Au poste qui mène : reporter dans JOURNAL.md les lignes des JOURNAL_<poste>.md (idempotent)."""
    if not ICI_ECRIVAIN:
        print("Le report se fait au poste qui mène (« %s »), seul écrivain de JOURNAL.md : rien ici. Ce poste écrit %s."
              % (poste_local.poste_qui_mene() or "?", os.path.basename(JOURNAL_POSTE)))
        return 0
    if avis_copies():
        print(avis_copies())
    if not getattr(a, "ecrire", False):
        _neuf, n = reporter_dans(lire(), journaux_des_postes())
        print("JOURNAL.md — %d changement(s) à reporter des autres postes (aperçu ; --ecrire pour écrire)." % n)
        return 0
    with verrou():
        neuf, n = reporter_dans(lire(), journaux_des_postes())
        if n:
            ecrire(marquer_report(neuf))
    print("JOURNAL.md — %d changement(s) reporté(s) des autres postes." % n)
    return 0


def main():
    # La console Windows est en cp1252 : sans ceci, l'aperçu plante sur ↘ et ↗.
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(description="Journal vivant de %s." % entreprise.NOM)
    p.add_argument("--account", metavar="ADRESSE",
                   help="boîte à relever quand le profil en sert plusieurs "
                        "(défaut : le compte par défaut du profil)")
    sp = p.add_subparsers(dest="cmd", required=True)

    c = sp.add_parser("courriels",
                      help="relever les courriels dans Fichiers vivants/Courriels")
    c.add_argument("--depuis", help="AAAA-MM-JJ (défaut : la dernière journée "
                                    "consignée, 14 jours au plus ; aujourd'hui "
                                    "pour un fichier neuf)")
    c.add_argument("--jusqu-a", dest="jusqu_a", help="AAAA-MM-JJ (défaut : aujourd'hui)")
    c.add_argument("--ecrire", action="store_true",
                   help="écrire le fichier Courriels <Nom>.md de la boîte")
    c.add_argument("--toutes", action="store_true",
                   help="relever toutes les boîtes connues servies sur ce poste "
                        "(à la main : en routine, chaque poste relève sa boîte par défaut)")
    c.add_argument("--tout", action="store_true", help="inclure les infolettres")
    c.set_defaults(f=cmd_courriels)

    s = sp.add_parser("seance", help="ajouter une note de séance")
    s.add_argument("texte", nargs="+")
    s.add_argument("--date", help="AAAA-MM-JJ (défaut : aujourd'hui)")
    s.set_defaults(f=cmd_seance)

    u = sp.add_parser("suspens", help="ajouter ou cocher un point en suspens")
    u.add_argument("texte", nargs="+")
    u.add_argument("--date", help="AAAA-MM-JJ (défaut : aujourd'hui ; avec --fait, "
                                  "tous les jours, le plus récent d'abord)")
    u.add_argument("--fait", action="store_true",
                   help="cocher le premier suspens ouvert qui contient le texte")
    u.set_defaults(f=cmd_suspens)

    k = sp.add_parser("clients", help="rafraîchir la carte des chantiers")
    k.add_argument("--ecrire", action="store_true",
                   help="écrire dans Fichiers vivants/Entreprise/Clients.md")
    k.add_argument("--sans-outlook", dest="sans_outlook", action="store_true",
                   help="ne pas apparier avec les dossiers de courrier")
    k.set_defaults(f=cmd_clients)

    v = sp.add_parser("voir", help="afficher le journal ou une journée (tous les postes)")
    v.add_argument("--date", help="AAAA-MM-JJ")
    v.set_defaults(f=cmd_voir)

    r = sp.add_parser("reporter", help="au poste qui mène : reporter dans JOURNAL.md les lignes des autres postes")
    r.add_argument("--ecrire", action="store_true", help="écrire JOURNAL.md (sans : l'aperçu)")
    r.set_defaults(f=cmd_reporter)

    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
