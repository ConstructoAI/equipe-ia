# -*- coding: utf-8 -*-
"""compte_rendu.py — Le point du matin : les données des sources, en texte court, pour la session qui juge.

    python scripts/compte_rendu.py --point              # le point du matin : rien n'est envoyé ni écrit
    python scripts/compte_rendu.py --point --jours 14   # la fenêtre du calendrier (10 jours par défaut)

`scripts/matin.py` le lance avec tout le mécanique du matin (son étape « Point du matin »). Le programme lit les
sources sans dépenser un token ; la session ne fait plus que juger : classer les pièces, trier le point, dire
l'essentiel à la personne du poste. Sans --point, il le rappelle et s'arrête : il ne produit rien d'autre.

CE QU'IL LIT — il n'écrit rien :
  - les relevés de chaque boîte, `Equipe_IA\\Fichiers vivants\\Courriels\\Courriels <Prénom>.md` (chaque poste relève
    la sienne : un poste qui ne l'a pas fait est signalé) ;
  - la dernière vérification des courriels de chaque boîte servie sur CE poste
    (`%LOCALAPPDATA%\\EquipeIA\\verifier_courriels_derniere_*.json`, que pose `verifier_courriels.py voir`) ; celle des
    autres postes se lit au journal du jour ;
  - la base de l'entreprise en ligne, par le jeton d'Eve : le calendrier et la météo, les heures du Bon de travail,
    les demandes de prix, les factures reçues, les soumissions client, le CRM, les tâches de « Ma journée » qui
    attendent l'équipe, les questions entre postes ;
  - JOURNAL.md (les suspens ouverts des dernières journées, ce qui s'est fait ce matin) et les pièces qui attendent
    dans les `05. Communication\\PDF à classer`.

⚠️ RIEN SUR LE DISQUE : le point porte des heures d'employés et des montants ; il s'affiche, il ne s'écrit jamais
(ni montants ni heures dans `Equipe_IA\\Fichiers vivants`, ni heures d'employé dans OneDrive).

⚠️ CHAQUE SECTION EST INDÉPENDANTE : une source qui ne répond pas (jeton absent, serveur qui ne répond pas, fichier
introuvable) donne une section « indisponible » qui dit pourquoi, jamais un point manquant.

⚠️ RIEN N'EST JUGÉ NI INVENTÉ : le programme recopie ce que disent les sources. Ce qui demande du jugement — les
échéances qui pressent, les courriels qui attendent une réponse — revient à la session.

Les sections bâtissent aussi des fragments HTML (`Section.corps`, `Section.note`) et des indicateurs (`ctx.kpi`) que
le point n'affiche pas : du code inerte, laissé tel quel pour ne pas toucher au calcul des sections.
"""
import argparse
import contextlib
import datetime
import glob
import html
import io
import json
import os
import re
import sys
import urllib.error
import urllib.request

sys.dont_write_bytecode = True  # rien de compilé dans OneDrive
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import chemins  # noqa: E402
import entreprise  # noqa: E402  (le profil de l'entreprise : son adresse dans le logiciel, ses postes, ses boîtes)

RACINE = os.path.dirname(ICI)  # ...\Equipe_IA
GENERAL = os.path.dirname(RACINE)  # le dossier partagé
COURRIELS = chemins.vivants("Courriels")
JOURNAL = os.path.join(RACINE, "JOURNAL.md")
DOSSIERS = os.path.join(GENERAL, "Dossier Clients")
LOCAL = entreprise.dossier_local()  # %LOCALAPPDATA%\EquipeIA : l'état propre à ce poste
JOURNAL_VEILLE = os.path.join(LOCAL, "veille_courriels.log")
SITE = entreprise.SITE  # l'adresse de l'entreprise dans le logiciel (profil)

# L'essai (EG_SITE, acces_base.py) : ce script ne vise que l'adresse du profil — le jeton d'essai y serait refusé
# (401), et chaque refus compte pour l'adresse du bureau. Il refuse donc de tourner pendant l'essai.
if (os.environ.get("EG_SITE") or "").strip().rstrip("/") not in ("", entreprise.SITE):
    sys.exit("refus : compte_rendu.py ne vise que l'adresse du profil ; pas pendant l'essai (EG_SITE). "
             "Rien n'a été tenté.")


def _prenom_de_la_boite(boite):
    """Le prénom de la personne du profil dont c'est la boîte — celui de son relevé « Courriels <Prénom>.md »
    (journal.py) ; à défaut, la partie de l'adresse avant « @ »."""
    b = (boite or "").strip().lower()
    for p in entreprise.personnes():
        if (p.get("courriel") or "").strip().lower() == b and p.get("prenom"):
            return p["prenom"]
    return b.split("@")[0]


# Les postes du profil de l'entreprise : (prénom, boîte par défaut, clé du poste), une entrée par boîte — le Serveur
# local, qui relève la boîte de sa personne, n'en ajoute pas une seconde.
POSTES = []
for _p in entreprise.postes():
    _boite = (_p.get("boite_par_defaut") or "").strip().lower()
    if _boite and _boite not in [b for _n, b, _c in POSTES]:
        POSTES.append((_prenom_de_la_boite(_boite), _boite, _p["cle"].lower()))
PERSONNES = [p for p, _, _ in POSTES]
# La ville de l'entreprise, pour le titre de la météo (profil) ; « » si le profil ne la dit pas.
VILLE = str((entreprise.profil().get("entreprise") or {}).get("ville") or "").strip()

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
JOURS_BT = ["lun", "mar", "mer", "jeu", "ven", "sam", "dim"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]
MOIS_COURT = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juill.", "août",
              "sept.", "oct.", "nov.", "déc."]
# Les types d'événement du calendrier, avec les libellés de sa page (Calendrier chantier.html).
TYPES_CAL = {
    "confirme": ("Confirmé", "ok"), "attente": ("À confirmer", "attention"),
    "echeance": ("Échéance", "alerte"), "appel": ("Appel", "info"),
    "gros": ("Jalon", "brun"), "ferie": ("Férié", "neutre"),
}
# Les états d'une demande de prix (demandes_base.STATUTS).
STATUTS_DP = {
    "redigee": ("Rédigée", "neutre"), "envoyee": ("Envoyée", "info"), "promise": ("Promise", "info"),
    "recue": ("Reçue", "or"), "retenue": ("Retenue", "ok"), "non_retenue": ("Non retenue", "neutre"),
    "declinee": ("Déclinée", "neutre"), "annulee": ("Annulée", "neutre"),
}
RELANCE_JOURS = 7  # une demande sans réponse depuis une semaine se relance
TEXTE_MAX = 420  # au-delà, une ligne du journal se replie

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")


# ------------------------------------------------------------------ petits outils


def e(s):
    return html.escape("" if s is None else str(s), quote=True)


def date_longue(d):
    return "%s %d %s %d" % (JOURS[d.weekday()], d.day, MOIS[d.month - 1], d.year)


def date_courte(d):
    return "%s %d %s" % (JOURS[d.weekday()][:3] + ".", d.day, MOIS_COURT[d.month - 1])


def jour_mois(d):
    return "%d %s" % (d.day, MOIS_COURT[d.month - 1])


def fin(texte):
    """Termine une phrase par un point, sans doubler celui d'un mois abrégé (« sept. », « déc. »)."""
    return texte if texte.endswith(".") else texte + "."


def heure_fr(t):
    return "%d h %02d" % (t.hour, t.minute)


def lire_date(s):
    try:
        return datetime.date.fromisoformat(str(s)[:10])
    except (TypeError, ValueError):
        return None


def instant_local(iso):
    """Un horodatage ISO (souvent en UTC, « Z ») ramené à l'heure du poste, ou None."""
    try:
        t = datetime.datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    return t.astimezone().replace(tzinfo=None) if t.tzinfo else t


def argent(n):
    try:
        n = float(n)
    except (TypeError, ValueError):
        return "—"
    return ("%s $" % "{:,.2f}".format(n)).replace(",", " ").replace(".", ",")


def heures(n):
    if not n:
        return "—"
    t = ("%.2f" % n).rstrip("0").rstrip(".").replace(".", ",")
    return "%s h" % t


def jour_ouvrable_precedent(d):
    j = d - datetime.timedelta(days=1)
    while j.weekday() >= 5:
        j -= datetime.timedelta(days=1)
    return j


def badge(texte, genre="neutre"):
    return '<span class="badge %s">%s</span>' % (genre, e(texte))


def replie(texte, n=TEXTE_MAX):
    """Un texte long se replie : le début visible, le reste sous « la suite »."""
    t = str(texte or "")
    if len(t) <= n:
        return e(t)
    coupe = t.rfind(" ", 0, n)
    coupe = coupe if coupe > n // 2 else n
    return '%s <details style="display:inline"><summary class="petit">la suite</summary>%s</details>' % (
        e(t[:coupe]) + " …", e(t[coupe:]))


def court(texte, n=200):
    """Une ligne de texte brut pour le point du matin, repliée à n caractères."""
    t = re.sub(r"\s+", " ", str(texte or "")).replace("\\$", "$").replace("\\|", "|").strip()
    return t if len(t) <= n else t[:n - 1].rstrip() + "…"


# --- les dates que portent les suspens du journal (le point du matin, à la place de l'agent « Échéances ») ---
MOIS_PREFIXES = [("janv", 1), ("fevr", 2), ("mars", 3), ("avr", 4), ("mai", 5), ("juin", 6), ("juil", 7),
                 ("aou", 8), ("sept", 9), ("oct", 10), ("nov", 11), ("dec", 12)]
RE_DATE_ISO = re.compile(r"\b(20\d\d)-(\d\d)-(\d\d)\b")
RE_DATE_FR = re.compile(r"\b(1er|[0-3]?\d)\s+(janv(?:ier)?|f[ée]vr(?:ier)?|mars|avr(?:il)?|mai|juin|juil(?:let)?|"
                        r"ao[uû]t|sept(?:embre)?|oct(?:obre)?|nov(?:embre)?|d[ée]c(?:embre)?)\b\.?(?:\s+(20\d\d))?",
                        re.I)
RE_DEMAIN = re.compile(r"\b(apr[èe]s-demain|demain)\b", re.I)
# « du » n'en est pas un.
RE_ECHEANCE = re.compile(r"(?:d['’]ici|avant|au plus tard|[ée]ch[ée]ance|date limite|expir\w*|[ée]chue?s?|\bdûe?|"
                         r"\bdue|pour le|limite)\W{0,3}(?:(?:le|la|du|au)\s+)?"
                         r"(?:(?:lun|mar|mer|jeu|ven|sam|dim)\w*\.?\s+)?$", re.I)
ECHEANCES_RECUL = 30  # une échéance dépassée depuis plus longtemps ne se compte plus que dans le total


def sans_accents(t):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))


def dates_du_texte(texte, jour):
    """Les dates que porte un suspens écrit le `jour` : [(date, echeance)], `echeance` vrai quand un mot
    d'échéance la précède. Sans année, celle du suspens (l'année suivante pour janvier-février écrits en fin
    d'année) ; « demain » compte depuis le jour du suspens.
    """
    out = []

    def ajoute(annee, mois, jour_m, debut, echeance=None):
        try:
            d = datetime.date(annee, mois, jour_m)
        except ValueError:
            return
        if echeance is None:
            echeance = bool(RE_ECHEANCE.search(texte[max(0, debut - 28):debut]))
        out.append((d, echeance))

    for m in RE_DATE_ISO.finditer(texte):
        ajoute(int(m.group(1)), int(m.group(2)), int(m.group(3)), m.start())
    for m in RE_DATE_FR.finditer(texte):
        mot = sans_accents(m.group(2).lower())
        mois = next((n for p, n in MOIS_PREFIXES if mot.startswith(p)), None)
        if not mois:
            continue
        annee = int(m.group(3)) if m.group(3) else (jour.year + 1 if jour.month >= 11 and mois <= 2 else jour.year)
        ajoute(annee, mois, 1 if m.group(1).lower() == "1er" else int(m.group(1)), m.start())
    for m in RE_DEMAIN.finditer(texte):
        d = jour + datetime.timedelta(days=2 if m.group(1).lower().startswith("apr") else 1)
        ajoute(d.year, d.month, d.day, m.start(), echeance=True)
    return out


def echeances(jours, aujourdhui, fenetre):
    """Les suspens ouverts qui portent une date : (à venir, dépassées) — à venir, une date d'ici `fenetre` jours ;
    dépassées, une date passée précédée d'un mot d'échéance. Des (date, jour du suspens, texte), triés.
    """
    borne = aujourdhui + datetime.timedelta(days=fenetre)
    a_venir, depassees = [], []
    for d, j in jours.items():
        dj = lire_date(d)
        if not dj or dj > aujourdhui:
            continue
        for fait, texte in j["suspens"]:
            if fait:
                continue
            dates = dates_du_texte(texte, dj)
            futures = sorted(x for x, ech in dates if aujourdhui <= x <= borne and (x != dj or ech))
            if futures:
                a_venir.append((futures[0], d, texte))
                continue
            passees = sorted((x for x, ech in dates if ech and x < aujourdhui), reverse=True)
            if passees:
                depassees.append((passees[0], d, texte))
    return sorted(a_venir), sorted(depassees, reverse=True)


def tableau(entetes, lignes, num=()):
    """`lignes` : des listes de cellules DÉJÀ en HTML, ou un dict {"classe": …, "cellules": […]}."""
    tete = "".join('<th%s>%s</th>' % (' class="num"' if i in num else "", e(t)) for i, t in enumerate(entetes))
    corps = []
    for l in lignes:
        if isinstance(l, dict):
            classe, cellules = l.get("classe", ""), l["cellules"]
        else:
            classe, cellules = "", l
        tds = []
        for i, c in enumerate(cellules):
            if isinstance(c, tuple):  # (html, classe de la cellule)
                tds.append('<td class="%s">%s</td>' % (c[1], c[0]))
            else:
                tds.append('<td%s>%s</td>' % (' class="num"' if i in num else "", c))
        corps.append('<tr%s>%s</tr>' % (' class="%s"' % classe if classe else "", "".join(tds)))
    return '<div class="defile"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (
        tete, "".join(corps))


def ligne_jour(texte, colonnes, aujourdhui=False):
    """La ligne d'en-tête d'une journée, dans un tableau groupé par jour."""
    return {"classe": "jour" + (" aujourdhui" if aujourdhui else ""),
            "cellules": ['<span>%s</span>' % e(texte)] + [""] * (colonnes - 1)}


def lire_base(chemin):
    """Une route de la base en lecture (demandes de prix, Soumissions, CRM, tâches) : par le jeton d'Eve
    (acces_base.env, la source unique, qui ouvre tout). Un refus (401, 403) est dit. Sans jeton :
    soumission_base.Serveur, qui prend lui aussi le jeton d'Eve.
    """
    import acces_base as ACCES
    jetons = [j for j in (ACCES.jeton(),) if j]
    refus = None
    for jeton in jetons:
        req = urllib.request.Request(SITE + chemin, headers={"Authorization": "Bearer " + jeton,
                                                             "Accept": "application/json"})
        try:
            with ACCES.OUVREUR.open(req, timeout=120) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as x:
            refus = x.code
            if x.code not in (401, 403):
                raise RuntimeError("%s répond %d" % (chemin, x.code))
    if refus is not None:
        raise RuntimeError("%s répond %d" % (chemin, refus))
    import soumission_base as S
    code, rep = S.Serveur(S.SITE).appel("GET", chemin)
    if code != 200:
        raise RuntimeError("%s répond %s" % (chemin, code))
    return rep


def lire_json_http(chemin, timeout=90):
    """Une route JSON du Bon de travail (la météo, les heures). Elles exigent le jeton d'Eve (acces_base.py :
    acces_base.env, la seule source), en Bearer ; sans lui le serveur répond 401 et la section est « indisponible ».
    """
    import acces_base as ACCES
    entetes = {"Accept": "application/json", "Cache-Control": "no-store"}
    jeton = ACCES.jeton()
    if jeton:
        entetes["Authorization"] = "Bearer " + jeton
    req = urllib.request.Request(SITE + chemin, headers=entetes)
    with ACCES.OUVREUR.open(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def personne_du_poste():
    """(prénom, boîte par défaut) de la personne de ce poste, d'après le profil de l'entreprise — au Serveur local,
    la personne dont il tient la boîte ; à défaut, la session Windows et « »."""
    import poste_local
    cle = poste_local.session()
    qui = entreprise.personne_du_poste(cle)
    if qui.get("prenom"):
        return qui["prenom"], (entreprise.poste(cle).get("boite_par_defaut") or qui.get("courriel") or "").lower()
    return os.environ.get("USERNAME") or "?", ""


# ------------------------------------------------------------------ les sections
class Section:
    def __init__(self, ident, titre):
        self.ident, self.titre = ident, titre
        self.note = ""  # HTML, sous le titre : la source et sa fraîcheur (inerte : le point ne l'affiche pas)
        self.corps = []  # fragments HTML (inertes : le point ne les affiche pas)
        self.points = []  # le point du matin (--point) : des lignes de texte brut, courtes
        self.alertes = 0  # ce qui demande une action
        self.indispo = None  # la raison, si la source n'a pas répondu


class Contexte:
    """Ce que les sections partagent : les dates, les indicateurs, les sources déjà lues."""

    def __init__(self, aujourdhui, jours):
        self.aujourdhui = aujourdhui
        self.depuis = jour_ouvrable_precedent(aujourdhui)
        self.jours = jours
        self.kpi = {}
        self._cal = None
        self._dp = None
        self._journal = None

    def calendrier(self):
        if self._cal is None:
            import calendrier_en_ligne as C
            self._cal = C.lire_api()[1]
        return self._cal

    def demandes(self):
        if self._dp is None:
            self._dp = lire_base("/demandes/api/etat")
        return self._dp

    def journal(self):
        if self._journal is None:
            self._journal = lire_journal(JOURNAL)
        return self._journal


def produire(fonction, ident, titre, ctx):
    s = Section(ident, titre)
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            fonction(s, ctx)
    except SystemExit as x:
        s.indispo = str(x) or "la source s'est arrêtée"
    except Exception as x:
        s.indispo = "%s : %s" % (type(x).__name__, str(x)[:300])
    return s


# --- les courriels des boîtes du bureau --------------------------------------------
def lire_releve(chemin):
    """{AAAA-MM-JJ: ([[heure, sens, correspondant, objet, pj], …], résumé)} d'un relevé."""
    with io.open(chemin, encoding="utf-8") as fh:
        texte = fh.read()
    jours = {}
    for m in re.finditer(r"<!-- courriels:(\d{4}-\d{2}-\d{2}) -->(.*?)<!-- /courriels:\1 -->", texte, re.S):
        lignes, resume = [], ""
        for l in m.group(2).splitlines():
            l = l.strip()
            if l.startswith("|") and not re.match(r"^\|\s*:?-", l) and not l.startswith("| Heure"):
                cellules = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", l.strip().strip("|"))]
                if len(cellules) >= 5:
                    lignes.append(cellules[:5])
            elif len(l) > 2 and l.startswith("_") and l.endswith("_"):
                resume = l.strip("_")
        jours[m.group(1)] = (lignes, resume)
    return jours


RE_AUTOMATIQUE = re.compile(r"amazon|no-?reply|ne-?pas-?r[ée]pondre|newsletter|infolettre|notification|linkedin|"
                            r"facebook", re.I)
RE_FACTURE = re.compile(r"factur|invoice|[ée]tat de compte|relev[ée] de compte|statement", re.I)
SANS_REPONSE_MAX = 10  # par boîte, dans le point du matin
ROUGES_MAX = 12  # « à placer » marqués en rouge, dans le point du matin


def objet_norme(objet):
    """L'objet sans ses « RE: », « TR: »… : ce qui relie une réponse au courriel qu'elle suit."""
    o = str(objet or "").strip()
    if not o or o.startswith("_(sans objet)"):
        return ""
    while True:
        n = re.sub(r"^\s*(?:re|tr|fw|fwd|r[ée]f|aw|r[ée]p)\s*(?:\[\d+\])?\s*:\s*", "", o, flags=re.I)
        if n == o:
            break
        o = n
    return re.sub(r"\s+", " ", o).strip().lower()


def de_l_entreprise(qui):
    """Vrai si le correspondant porte le nom de l'entreprise (profil) : l'une de nos boîtes — le numériseur, souvent.
    Comparé sur les lettres et les chiffres seuls, sans accents ni casse, « inc. » ôté."""
    t = re.sub(r"[^a-z0-9]", "", sans_accents(str(qui or "")).lower())
    for nom in {entreprise.NOM, entreprise.NOM_COURT}:
        n = re.sub(r"[\s,]+inc\.?$", "", (nom or "").strip(), flags=re.I)
        n = re.sub(r"[^a-z0-9]", "", sans_accents(n).lower())
        if len(n) >= 4 and n != "lentreprise" and n in t:
            return True
    return False


def sans_reponse(jours, debut, borne):
    """Les courriels reçus du `debut` à la `borne` (AAAA-MM-JJ) après lesquels la boîte n'a rien envoyé sous le
    même objet : [(jour, heure, correspondant, objet, pj)], du plus récent au plus ancien. C'est mécanique : un fil
    répondu d'une autre boîte, ou sous un autre objet, y reste — la session juge.
    """
    envois = {}
    for jour, (contenu, _r) in jours.items():
        for heure, sens, _qui, objet, _pj in contenu:
            cle = objet_norme(objet)
            if "reçu" not in sens and cle:
                envois.setdefault(cle, []).append((jour, heure))
    out = []
    for jour in sorted((d for d in jours if debut <= d <= borne), reverse=True):
        for heure, sens, qui, objet, pj in sorted(jours[jour][0], key=lambda l: l[0], reverse=True):
            if "reçu" not in sens or RE_AUTOMATIQUE.search("%s %s" % (qui, objet)):
                continue
            cle = objet_norme(objet)
            if not cle and de_l_entreprise(qui):
                continue  # sans objet, de nos boîtes : une numérisation, le plus souvent
            if cle and any((j, h) >= (jour, heure) for j, h in envois.get(cle, [])):
                continue
            out.append((jour, heure, qui, objet, pj))
    return out


def s_courriels(s, ctx):
    debut, borne = ctx.depuis.isoformat(), ctx.aujourdhui.isoformat()
    s.note = ("Les relevés de chaque boîte, du %s à ce matin, sur tous ses dossiers de courrier. Chaque poste "
              "relève SA boîte à son démarrage, puis toutes les heures : un poste qui n'a pas encore ouvert sa "
              "session n'a pas son relevé du jour. « Sans réponse vue » : la boîte n'a rien envoyé depuis sous "
              "le même objet." % e(date_courte(ctx.depuis)))
    recus_total = 0
    for personne, boite, _ in POSTES:
        chemin = os.path.join(COURRIELS, "Courriels %s.md" % personne)
        if not os.path.isfile(chemin):
            s.corps.append('<h3>%s <span class="petit">%s</span> %s</h3>' % (
                e(personne), e(boite), badge("relevé introuvable", "alerte")))
            s.points.append("%s (%s) : relevé introuvable." % (personne, boite))
            s.alertes += 1
            continue
        jours = lire_releve(chemin)
        dernier = max(jours) if jours else None
        ecrit = datetime.datetime.fromtimestamp(os.path.getmtime(chemin))
        if dernier is None or dernier < debut:
            texte_etat = "en retard : dernier jour relevé %s" % (date_courte(lire_date(dernier)) if dernier else "aucun")
            etat = badge(texte_etat, "alerte")
            s.alertes += 1
        elif dernier < borne:
            texte_etat = "pas encore relevé ce matin"
            etat = badge(texte_etat, "attention")
        else:
            texte_etat = "relevé à %s" % heure_fr(ecrit)
            etat = badge(texte_etat, "ok")
        attente = sans_reponse(jours, debut, borne)
        sans = {(j, h, o) for j, h, _q, o, _p in attente}
        lignes, recus, envoyes = [], 0, 0
        for jour in sorted((d for d in jours if debut <= d <= borne), reverse=True):
            contenu, _resume = jours[jour]
            dj = lire_date(jour)
            lignes.append(ligne_jour(("Aujourd'hui — " if jour == borne else "") + date_longue(dj), 5, jour == borne))
            if not contenu:
                lignes.append(['<span class="petit">aucun courriel</span>', "", "", "", ""])
            for heure, sens, qui, objet, pj in contenu:
                recu = "reçu" in sens
                recus += recu
                envoyes += not recu
                lignes.append([
                    ('%s' % e(heure), "heure"),
                    (badge("reçu", "info") + ((" " + badge("sans réponse vue", "attention"))
                                               if (jour, heure, objet) in sans else "")) if recu
                    else badge("envoyé", "neutre"),
                    e(qui), e(objet), ("" if pj in ("", "—") else e(pj)),
                ])
        recus_total += recus
        s.points.append("%s (%s) — %s — %d reçu(s), %d envoyé(s) depuis le %s ; %d reçu(s) sans réponse vue%s" % (
            personne, boite, texte_etat, recus, envoyes, date_courte(ctx.depuis), len(attente),
            " :" if attente else "."))
        for jour, heure, qui, objet, pj in attente[:SANS_REPONSE_MAX]:
            s.points.append("  %s %s · %s · %s%s%s" % (
                jour_mois(lire_date(jour)), heure, court(qui, 40), court(objet, 110),
                (" · %s PJ" % pj) if pj not in ("", "—") else "",
                " · FACTURE ?" if RE_FACTURE.search(objet) else ""))
        if len(attente) > SANS_REPONSE_MAX:
            s.points.append("  … et %d autre(s)." % (len(attente) - SANS_REPONSE_MAX))
        entete = '<h3>%s <span class="petit">%s</span> %s</h3>' % (e(personne), e(boite), etat)
        if not lignes:
            s.corps.append(entete + '<p class="vide">Aucun jour relevé dans la fenêtre.</p>')
            continue
        s.corps.append('%s<details open><summary>%d reçu(s), %d envoyé(s)</summary>%s</details>' % (
            entete, recus, envoyes, tableau(["Heure", "Sens", "Correspondant", "Objet", "PJ"], lignes)))
    ctx.kpi["courriels"] = (recus_total, "courriels reçus", "%d boîte(s), depuis %s" % (len(POSTES),
                                                                                        date_courte(ctx.depuis)))


# --- la vérification des courriels (faux fournisseurs) ------------------------------
def s_securite(s, ctx):
    fichiers = sorted(glob.glob(os.path.join(LOCAL, "verifier_courriels_derniere_*.json")))
    suspects_total = 0
    if not fichiers:
        s.corps.append('<p class="vide">Aucune vérification enregistrée sur ce poste : '
                       '<code>verifier_courriels.py voir</code> la pose à chaque passage.</p>')
    for f in fichiers:
        try:
            with io.open(f, encoding="utf-8") as fh:
                v = json.load(fh)
        except (OSError, ValueError):
            continue
        quand = instant_local(v.get("quand"))
        du_jour = bool(quand and quand.date() == ctx.aujourdhui)
        nb_s, nb_v = int(v.get("suspects") or 0), int(v.get("a_verifier") or 0)
        suspects_total += nb_s
        s.alertes += nb_s
        tete = '<h3>%s %s %s %s</h3>' % (
            e(v.get("boite")),
            badge("%d suspect(s)" % nb_s, "alerte" if nb_s else "ok"),
            badge("%d à vérifier" % nb_v, "attention" if nb_v else "ok"),
            badge(("vérifiée à %s" % heure_fr(quand)) if du_jour else
                  ("dernière vérification : %s" % (date_courte(quand.date()) if quand else "?")),
                  "neutre" if du_jour else "attention"))
        s.points.append("%s : %d courriel(s) sur %s jours — %d SUSPECT(S), %d à vérifier — %s." % (
            v.get("boite"), int(v.get("total") or 0), v.get("jours"), nb_s, nb_v,
            ("vérifiée à %s" % heure_fr(quand)) if du_jour else
            ("⚠ dernière vérification : %s" % (date_courte(quand.date()) if quand else "?"))))
        for r in v.get("details") or []:
            s.points.append("  %s · %s · %s <%s> · %s · %s" % (
                r.get("verdict"), (r.get("recu") or "")[:16], court(r.get("nom"), 40), r.get("de"),
                court(r.get("objet"), 90), court(" ; ".join(x.get("texte") or "" for x in r.get("raisons") or []), 220)))
        lignes = []
        for r in v.get("details") or []:
            verdict = r.get("verdict")
            raisons = "<br>".join(e(x.get("texte")) for x in (r.get("raisons") or []))
            lignes.append([
                badge(verdict, "alerte" if verdict == "SUSPECT" else "attention"),
                ('%s' % e((r.get("recu") or "")[:16]), "heure"),
                "%s<br><span class=\"petit\">%s</span>" % (e(r.get("nom") or ""), e(r.get("de"))),
                e(r.get("objet")), '<span class="detail">%s</span>' % raisons,
            ])
        s.corps.append(tete + (tableau(["Verdict", "Reçu", "Expéditeur", "Objet", "Raisons"], lignes)
                               if lignes else '<p class="vide">Rien de suspect ni de douteux sur %d courriel(s), '
                                              '%s jours.</p>' % (int(v.get("total") or 0), e(v.get("jours")))))
    # Les autres postes vérifient leurs boîtes à leur /matin : leur verdict est au journal du jour.
    seance = (ctx.journal().get(ctx.aujourdhui.isoformat()) or {}).get("seance") or []
    # En capitales seulement : les relevés du matin écrivent « 0 suspect(s) », qui n'est pas une alerte.
    autres = [l for l in seance if re.search(r"\bSUSPECTS?\b|FAUX FOURNISSEUR", l)]
    if autres:
        s.corps.append("<h3>Relevé par les autres postes ce matin (journal)</h3><ul class=\"liste\">%s</ul>"
                       % "".join("<li>%s</li>" % replie(l) for l in autres))
        s.points.extend("Autre poste, au journal du jour : %s" % court(l, 240) for l in autres)
    if not fichiers:
        s.points.append("Aucune vérification enregistrée sur ce poste.")
    s.note = ("Règle 6 : un courriel SUSPECT ne sert à rien — ni lien, ni pièce, ni réponse, ni paiement. "
              "Un changement de coordonnées bancaires se confirme TOUJOURS par téléphone, au numéro déjà connu.")
    ctx.kpi["suspects"] = (suspects_total, "courriels suspects", "boîte(s) de ce poste")


# --- le calendrier ------------------------------------------------------------------
def s_calendrier(s, ctx):
    d = ctx.calendrier()
    lieux = {x.get("code"): x for x in d.get("lieux") or [] if isinstance(x, dict)}
    equipes = {x.get("code"): x for x in d.get("equipes") or [] if isinstance(x, dict)}
    fin_fenetre = ctx.aujourdhui + datetime.timedelta(days=ctx.jours)
    evenements = d.get("evenements") or {}
    lignes, aujourdhui_n, conflits = [], 0, []
    maj = lire_date(d.get("maj"))
    vieux = maj and (ctx.aujourdhui - maj).days >= 2
    s.points.append(fin("Données du calendrier mises à jour le %s" % (date_courte(maj) if maj else "?"))
                    + ((" ⚠ L'horaire n'a pas bougé depuis %d jours." % (ctx.aujourdhui - maj).days) if vieux else ""))
    for jour in sorted(k for k in evenements if ctx.aujourdhui.isoformat() <= k <= fin_fenetre.isoformat()):
        dj = lire_date(jour)
        liste = evenements.get(jour) or []
        if not liste or not dj:
            continue
        est_auj = dj == ctx.aujourdhui
        lignes.append(ligne_jour(("Aujourd'hui — " if est_auj else "") + date_longue(dj), 5, est_auj))
        s.points.append(("AUJOURD'HUI, " if est_auj else "") + date_courte(dj) + " :")
        par_equipe = {}
        for ev in sorted(liste, key=lambda x: str(x.get("h") or "")):
            aujourdhui_n += est_auj
            lieu = lieux.get(ev.get("lieu")) or {}
            eq = equipes.get(ev.get("eq")) or {}
            libelle, genre = TYPES_CAL.get(ev.get("type"), (ev.get("type") or "", "neutre"))
            lignes.append([
                ('%s' % e(ev.get("h") or ""), "heure"),
                "<strong>%s</strong>%s" % (e(ev.get("t")), ('<br><span class="detail">%s</span>' % e(ev.get("ou")))
                                           if ev.get("ou") else ""),
                e(lieu.get("court") or ev.get("lieu") or ""),
                e(eq.get("nom") or ev.get("eq") or ""),
                badge(libelle, genre) if libelle else "",
            ])
            s.points.append("  %s%s%s%s%s%s" % (
                (ev.get("h") + " · ") if ev.get("h") else "", court(ev.get("t"), 90),
                (" — " + court(ev.get("ou"), 90)) if ev.get("ou") else "",
                (" · " + str(lieu.get("court") or ev.get("lieu"))) if (lieu.get("court") or ev.get("lieu")) else "",
                (" · " + str(eq.get("nom") or ev.get("eq"))) if (eq.get("nom") or ev.get("eq")) else "",
                (" · [%s]" % libelle) if ev.get("type") in ("attente", "echeance") else ""))
            if ev.get("type") == "echeance" and est_auj:
                s.alertes += 1
            if ev.get("eq") and ev.get("lieu") and ev.get("type") != "ferie":
                par_equipe.setdefault(ev.get("eq"), set()).add(ev.get("lieu"))
        for code, endroits in sorted(par_equipe.items()):
            if len(endroits) > 1:
                conflits.append((dj, (equipes.get(code) or {}).get("nom") or code,
                                 sorted(str((lieux.get(x) or {}).get("court") or x) for x in endroits)))
    s.note = ('Lu en ligne : <a href="%s/calendrier">%s/calendrier</a>. '
              "Données mises à jour le %s%s" % (
                  SITE, e(SITE), e(date_courte(maj)) if maj else "?",
                  (' — <strong>l\'horaire n\'a pas bougé depuis %d jours</strong>.' % (ctx.aujourdhui - maj).days)
                  if vieux else "."))
    if conflits:
        s.corps.append('<div class="avis attention"><strong>Une même équipe à deux endroits le même jour</strong> '
                       '(à vérifier) : %s</div>' % e(" ; ".join("%s — %s : %s" % (date_courte(dj), eq, ", ".join(ls))
                                                              for dj, eq, ls in conflits)))
        s.points.extend("À VÉRIFIER : %s — l'équipe %s à deux endroits : %s." % (date_courte(dj), eq, ", ".join(ls))
                        for dj, eq, ls in conflits)
    if lignes:
        s.corps.append(tableau(["Heure", "Quoi", "Où", "Équipe", "État"], lignes))
    else:
        s.corps.append('<p class="vide">%s</p>' % e(fin("Rien au calendrier d'ici le %s" % date_courte(fin_fenetre))))
        s.points.append(fin("Rien au calendrier d'ici le %s" % date_courte(fin_fenetre)))
    ouverts = [x for x in d.get("aPlacer") or [] if isinstance(x, dict) and not x.get("fait")]
    if ouverts:
        urgents = [x for x in ouverts if str(x.get("pri") or "").lower() == "x"]
        items = []
        for x in sorted(ouverts, key=lambda y: (str(y.get("pri") or "").lower() != "x")):
            rouge = str(x.get("pri") or "").lower() == "x"
            items.append("<li>%s<strong>%s</strong>%s</li>" % (
                (badge("urgent", "alerte") + " ") if rouge else "", e(x.get("quoi")),
                (' <span class="detail">— %s</span>' % e(x.get("sous"))) if x.get("sous") else ""))
        s.corps.append('<details><summary>À placer : %d point(s) ouvert(s), dont %d marqué(s) en rouge</summary>'
                       '<ul class="liste">%s</ul></details>' % (len(ouverts), len(urgents), "".join(items)))
        s.points.append("À placer : %d point(s) ouvert(s), dont %d en rouge%s" % (
            len(ouverts), len(urgents), " :" if urgents else "."))
        s.points.extend("  EN ROUGE · %s%s" % (court(x.get("quoi"), 110),
                                               (" — " + court(x.get("sous"), 90)) if x.get("sous") else "")
                        for x in urgents[:ROUGES_MAX])
        if len(urgents) > ROUGES_MAX:
            s.points.append("  … et %d autre(s) en rouge." % (len(urgents) - ROUGES_MAX))
    ctx.kpi["calendrier"] = (aujourdhui_n, "au calendrier aujourd'hui",
                             "fenêtre de %d jours" % ctx.jours)


# --- la météo -------------------------------------------------------------------------
def s_meteo(s, ctx):
    m = lire_json_http("/api/meteo")
    s.note = 'Source : %s — %s. <a href="%s">Prévisions complètes</a>.' % (
        e(m.get("source")), e(m.get("secteur") or m.get("lieu")), e(m.get("lien") or ""))
    alertes = m.get("alertes") or []
    for a in alertes if isinstance(alertes, list) else [alertes]:
        texte = a.get("titre") or a.get("texte") or a.get("nom") if isinstance(a, dict) else a
        if texte:
            s.corps.append('<div class="avis alerte"><strong>Alerte météo :</strong> %s</div>' % e(texte))
            s.points.append("ALERTE MÉTÉO : %s" % court(texte, 200))
            s.alertes += 1
    cartes = []
    for cle in sorted(m.get("jours") or {})[:6]:
        j = (m["jours"].get(cle) or {})
        jour, nuit = j.get("jour") or {}, j.get("nuit") or {}
        dj = lire_date(cle)
        nom = jour.get("nom") or nuit.get("nom") or (date_courte(dj) if dj else cle)
        tmax = jour.get("max")
        tmin = nuit.get("min") if nuit.get("min") is not None else jour.get("min")
        pdp = max([x for x in (jour.get("pdp"), nuit.get("pdp")) if isinstance(x, (int, float))] or [0])
        resume = jour.get("resume") or nuit.get("resume") or ""
        cartes.append('<div class="jourm"><div class="nom">%s</div><div class="t">%s%s</div>'
                      '<div class="r">%s</div>%s</div>' % (
                          e(nom), ("%s°" % tmax) if tmax is not None else "",
                          (' <span class="petit">/ %s°</span>' % tmin) if tmin is not None else "",
                          e(resume), ('<div class="p">Précipitations : %s %%</div>' % pdp) if pdp else ""))
        if len(cartes) <= 3:
            s.points.append("%s : %s%s — %s%s" % (
                nom, ("%s°" % tmax) if tmax is not None else "?", (" / %s°" % tmin) if tmin is not None else "",
                court(resume, 90), (" — précipitations %s %%" % pdp) if pdp else ""))
    if cartes:
        s.corps.append('<div class="meteo">%s</div>' % "".join(cartes))


# --- les heures du Bon de travail --------------------------------------------------------
def cles_semaine(d):
    y, w, _ = d.isocalendar()
    return {"%d-S%02d" % (y, w), "%d-S%d" % (y, w)}


def un_nombre(s):
    """Un nombre d'heures comme la page du Bon de travail le lit (unNombre) : « 7 », « 7,5 », « 7h », « 7h30 », « 7:30 »."""
    m = re.fullmatch(r"(\d{1,3})(?:h|:)([0-5]\d)", s)
    if m:
        return int(m.group(1)) + int(m.group(2)) / 60.0
    s = re.sub(r"h$", "", s).replace(",", ".", 1)
    return float(s) if re.fullmatch(r"\d+\.?\d*|\.\d+", s) else None


def heures_case(v, maximum=24.0):
    """Une case d'heures du Bon de travail, comme la page la lit (partsOf) : (normales, en extra), ou None si elle est
    vide ou illisible. « 7 » : 7 normales ; « 2e » : 2 en extra ; « 7+2e » : 7 normales et 2 en extra, dans la même case
    (une heure est en extra quand sa case le dit). Au plus 24 h en tout dans une journée,
    168 h pour la case « sem » (toute la semaine) : au-delà, la page ne la compte pas non plus.
    """
    s = re.sub(r"\s", "", str(v if v is not None else "")).lower()
    if not s:
        return None
    m = re.fullmatch(r"([^+]+)\+([^+]+)e", s)
    if m:
        n, x = un_nombre(m.group(1)), un_nombre(m.group(2))
    elif s.endswith("e"):
        n, x = 0.0, un_nombre(s[:-1])
    else:
        n, x = un_nombre(s), 0.0
    if n is None or x is None or n < 0 or x < 0 or n + x > maximum:
        return None
    return n, x


def s_temps(s, ctx):
    rep = lire_json_http("/api/doc")
    doc = rep.get("doc") or {}
    noms = {c.get("id"): c.get("nom") for c in doc.get("chantiers") or [] if isinstance(c, dict)}
    equipe = [x.get("nom") for x in doc.get("equipe") or [] if isinstance(x, dict) and x.get("nom")]
    lundi = ctx.aujourdhui - datetime.timedelta(days=ctx.aujourdhui.weekday())
    sem, prec = cles_semaine(ctx.aujourdhui), cles_semaine(lundi - datetime.timedelta(days=7))
    grille = {}  # (semaine: "cette"/"prec", employé) -> {jour: heures}
    par_chantier = {}  # chantier -> [cette semaine, dont extra, semaine précédente]
    illisibles = 0
    for cid, semaines in (doc.get("heures") or {}).items():
        for wk, sections in (semaines or {}).items():
            quelle = "cette" if wk in sem else ("prec" if wk in prec else None)
            if not quelle:
                continue
            for sec, emps in (sections or {}).items():
                for emp, jours in (emps or {}).items():
                    for j, v in (jours or {}).items():
                        hc = heures_case(v, 168.0 if j == "sem" else 24.0)
                        if hc is None:
                            if str(v if v is not None else "").strip():
                                illisibles += 1
                            continue
                        h, h_extra = hc[0] + hc[1], hc[1]
                        g = grille.setdefault((quelle, emp), {})
                        g[j] = g.get(j, 0.0) + h
                        c = par_chantier.setdefault(cid, [0.0, 0.0, 0.0])
                        if quelle == "cette":
                            c[0] += h
                            c[1] += h_extra
                        else:
                            c[2] += h
    # Les ACTIFS : qui a des heures cette semaine ou la précédente. `equipe`, dans le Bon de travail, est la liste de
    # ceux qui le remplissent, pas celle des travailleurs : y chercher des « heures manquantes » signalait la
    # direction et taisait les ouvriers.
    actifs = sorted({emp for (_q, emp) in grille})
    sans_heures = [n for n in equipe if n not in actifs]
    veille = ctx.depuis
    veille_q = "cette" if veille >= lundi else "prec"
    sans_veille = [emp for emp in actifs
                   if not (grille.get((veille_q, emp)) or {}).get(JOURS_BT[veille.weekday()])]
    lignes, total_sem = [], 0.0
    for emp in actifs:
        g = grille.get(("cette", emp)) or {}
        cellules = [e(emp)]
        for i, j in enumerate(JOURS_BT):
            jour = lundi + datetime.timedelta(days=i)
            h = g.get(j, 0.0)
            if h:
                cellules.append((e(heures(h)), "num"))
            elif jour < ctx.aujourdhui and jour.weekday() < 5:
                cellules.append(("—", "manque"))
            else:
                cellules.append(("·" if jour >= ctx.aujourdhui else "", "futur"))
        t = sum(g.values())
        total_sem += t
        cellules.append((e(heures(t)), "num total"))
        cellules.append((e(heures(sum((grille.get(("prec", emp)) or {}).values()))), "num"))
        lignes.append(cellules)
    maj = instant_local(doc.get("maj"))
    s.note = ('Lu en ligne dans le Bon de travail : <a href="%s/">entrepreneur-general.ca</a>. '
              "Semaine du %s ; un tiret ambré = un jour ouvrable passé sans heure. Dernière saisie : %s." % (
                  SITE, e(jour_mois(lundi)),
                  e("%s à %s" % (date_courte(maj.date()), heure_fr(maj))) if maj else "?"))
    if sans_veille:
        s.alertes += len(sans_veille)
        s.corps.append('<div class="avis attention">Aucune heure saisie le %s pour : <strong>%s</strong> '
                       '(des heures les autres jours de ces deux semaines).</div>'
                       % (e(date_courte(veille)), e(", ".join(sans_veille))))
    entetes = ["Employé"] + ["%s %d" % (j, (lundi + datetime.timedelta(days=i)).day)
                             for i, j in enumerate(JOURS_BT)] + ["Semaine", "Sem. précédente"]
    s.corps.append(tableau(entetes, lignes, num=tuple(range(1, 10))) if lignes else
                   '<p class="vide">Aucune heure saisie cette semaine ni la précédente.</p>')
    if par_chantier:
        lc = []
        for cid, (cette, extra, avant) in sorted(par_chantier.items(), key=lambda t: -t[1][0]):
            lc.append([e(noms.get(cid) or cid), (e(heures(cette)), "num"),
                       (e(heures(extra)) if extra else "—", "num"), (e(heures(avant)), "num")])
        s.corps.append("<h3>Par chantier</h3>" + tableau(
            ["Chantier", "Cette semaine", "dont en extra", "Semaine précédente"], lc, num=(1, 2, 3)))
    if sans_heures:
        s.corps.append('<p class="petit">Sans heure ces deux semaines : %s.</p>' % e(", ".join(sans_heures)))
    if illisibles:
        s.corps.append('<p class="petit">%d case(s) illisible(s) ignorée(s).</p>' % illisibles)
    s.points.append("Semaine du %s : %s saisies par %d employé(s) actif(s) ; dernière saisie : %s." % (
        jour_mois(lundi), heures(total_sem), len(actifs),
        ("%s à %s" % (date_courte(maj.date()), heure_fr(maj))) if maj else "?"))
    if sans_veille:
        s.points.append("AUCUNE HEURE le %s pour : %s." % (date_courte(veille), ", ".join(sans_veille)))
    if par_chantier:
        s.points.append("Par chantier cette semaine : %s." % " ; ".join(
            "%s %s%s" % (noms.get(cid) or cid, heures(cette), (" (dont %s en extra)" % heures(extra)) if extra else "")
            for cid, (cette, extra, _avant) in sorted(par_chantier.items(), key=lambda t: -t[1][0]) if cette))
    ctx.kpi["heures"] = (heures(total_sem), "heures saisies", "semaine du %s" % jour_mois(lundi))


# --- les demandes de prix -----------------------------------------------------------------
def derniere_touche(x):
    dates = [lire_date(x.get("envoi"))] + [lire_date(r.get("date")) for r in x.get("relances") or []
                                            if isinstance(r, dict)]
    dates = [d for d in dates if d]
    return max(dates) if dates else None


def s_demandes(s, ctx):
    etat = ctx.demandes()
    ds = [x for x in etat.get("demandes") or [] if isinstance(x, dict) and not x.get("supprime")]
    compte = {}
    for x in ds:
        compte[x.get("statut")] = compte.get(x.get("statut"), 0) + 1
    s.note = ('Lu en ligne : <a href="%s/demandes/">entrepreneur-general.ca/demandes</a>. '
              "%d demande(s) en service — %s." % (SITE, len(ds), ", ".join(
                  "%d %s" % (n, STATUTS_DP.get(k, (k, ""))[0].lower()) for k, n in sorted(
                      compte.items(), key=lambda t: -t[1]))))
    if etat.get("avis"):
        s.corps.append('<div class="avis info">%s</div>' % e(etat["avis"]))
    attente = []
    for x in ds:
        if x.get("statut") not in ("envoyee", "promise"):
            continue
        touche = derniere_touche(x)
        attente_j = (ctx.aujourdhui - touche).days if touche else None
        promise = lire_date(x.get("promisePour"))
        if promise and promise < ctx.aujourdhui:
            etat_t, genre, rang = "promise pour le %s — dépassée" % date_courte(promise), "alerte", 0
            s.alertes += 1
        elif attente_j is not None and attente_j >= RELANCE_JOURS:
            etat_t, genre, rang = "sans réponse depuis %d jours — %s" % (
                attente_j, "à relancer" if attente_j <= 30 else "relancer ou fermer"), "attention", 1
            s.alertes += 1
        elif promise:
            etat_t, genre, rang = "promise pour le %s" % date_courte(promise), "info", 2
        else:
            etat_t, genre, rang = "envoyée il y a %s jour(s)" % (attente_j if attente_j is not None else "?"), "neutre", 3
        etat_b = badge(etat_t, genre)
        if rang <= 1:
            s.points.append("  %s · %s · %s%s · %s" % (
                court(x.get("projet"), 40), court(x.get("volet"), 40), court(x.get("fournisseur"), 40),
                (" (%s)" % " · ".join(v for v in (x.get("contact"), x.get("telephone")) if v))
                if (x.get("contact") or x.get("telephone")) else "", etat_t.upper() if rang == 0 else etat_t))
        attente.append((rang, -(attente_j or 0), [
            e(x.get("projet")), e(x.get("volet")),
            "%s%s" % (e(x.get("fournisseur")), ('<br><span class="petit">%s</span>' % e(" · ".join(
                v for v in (x.get("contact"), x.get("telephone")) if v))) if (x.get("contact") or x.get("telephone")) else ""),
            ('%s' % e(date_courte(lire_date(x.get("envoi"))) if lire_date(x.get("envoi")) else ""), "heure"),
            etat_b]))
    s.points.insert(0, "%d demande(s) en attente de réponse, dont %d dépassée(s) ou à relancer%s" % (
        len(attente), s.alertes, " :" if s.alertes else "."))
    s.corps.append("<h3>En attente de réponse %s</h3>" % badge(str(len(attente)), "info"))
    s.corps.append(tableau(["Projet", "Corps de métier", "Fournisseur", "Envoyée", "Où en est-on"],
                           [l for _r, _a, l in sorted(attente, key=lambda t: (t[0], t[1]))])
                   if attente else '<p class="vide">Aucune demande en attente de réponse.</p>')
    recues = [x for x in ds if x.get("statut") == "recue"]
    if recues:
        lr = []
        for x in sorted(recues, key=lambda y: str(y.get("reponse") or ""), reverse=True):
            val = lire_date(x.get("validite"))
            lr.append([e(x.get("projet")), e(x.get("volet")), e(x.get("fournisseur")),
                       ('%s' % e(date_courte(lire_date(x.get("reponse")))) if lire_date(x.get("reponse")) else "", "heure"),
                       (e(argent(x.get("montant"))) if x.get("montant") not in (None, "") else "—", "num"),
                       (badge("échue le %s" % date_courte(val), "attention") if val and val < ctx.aujourdhui else
                        (e("jusqu'au %s" % date_courte(val)) if val else ""))])
        s.corps.append('<details><summary>Soumissions reçues, à analyser ou à trancher : %d</summary>%s</details>' % (
            len(recues), tableau(["Projet", "Corps de métier", "Fournisseur", "Reçue", "Avant taxes", "Validité"],
                                 lr, num=(4,))))
        s.points.append("Soumissions reçues, à analyser ou à trancher : %d — %s." % (len(recues), " ; ".join(
            "%s · %s · %s" % (court(x.get("projet"), 30), court(x.get("volet"), 30), court(x.get("fournisseur"), 30))
            for x in sorted(recues, key=lambda y: str(y.get("reponse") or ""), reverse=True)[:8])
            + (" ; …" if len(recues) > 8 else "")))
    redigees = [x for x in ds if x.get("statut") == "redigee"]
    if redigees:
        s.corps.append('<p class="petit">%d demande(s) rédigée(s), pas encore envoyée(s) : %s.</p>' % (
            len(redigees), e(", ".join("%s (%s)" % (x.get("fournisseur"), x.get("volet")) for x in redigees))))
        s.points.append("Rédigées, pas encore envoyées : %d — %s." % (len(redigees), court(", ".join(
            "%s (%s)" % (x.get("fournisseur"), x.get("volet")) for x in redigees), 300)))
    ctx.kpi["demandes"] = (len(attente), "demandes sans réponse", "%d à relancer ou dépassées" % s.alertes)


# --- les commandes et les livraisons -------------------------------------------------------
def s_commandes(s, ctx):
    morceaux, erreurs = [], []
    try:
        etat = ctx.demandes()
        retenues = [x for x in etat.get("demandes") or [] if isinstance(x, dict)
                    and not x.get("supprime") and x.get("statut") == "retenue"]
        lr = []
        for x in sorted(retenues, key=lambda y: str(y.get("maj") or y.get("reponse") or ""), reverse=True):
            su = x.get("suivi") or {}
            suite = " — ".join(v for v in (su.get("quoi"), su.get("qui"),
                                            date_courte(lire_date(su.get("quand"))) if lire_date(su.get("quand")) else "")
                               if v)
            lr.append([e(x.get("projet")), e(x.get("volet")), e(x.get("fournisseur")),
                       (e(argent(x.get("montant"))) if x.get("montant") not in (None, "") else "—", "num"),
                       e(x.get("numero") or ""), '<span class="detail">%s</span>' % e(suite)])
        morceaux.append("<h3>Fournisseurs retenus %s</h3>" % badge(str(len(retenues)), "ok"))
        morceaux.append('<p class="note">« Retenue » dans le module des demandes de prix : la commande est à '
                        "passer ou passée — la colonne Suite dit ce qui a été noté.</p>")
        morceaux.append(tableau(["Projet", "Corps de métier", "Fournisseur", "Avant taxes", "Nº", "Suite"], lr, num=(3,))
                        if lr else '<p class="vide">Aucun fournisseur retenu.</p>')
        s.points.append("Fournisseurs retenus (commande à passer ou passée) : %d%s" % (len(retenues), " :" if retenues else "."))
        for x in sorted(retenues, key=lambda y: str(y.get("maj") or y.get("reponse") or ""), reverse=True)[:8]:
            su = x.get("suivi") or {}
            s.points.append("  %s · %s · %s%s" % (
                court(x.get("projet"), 35), court(x.get("volet"), 35), court(x.get("fournisseur"), 35),
                (" — suite : " + court(" · ".join(str(v) for v in (su.get("quoi"), su.get("qui"), su.get("quand")) if v), 120))
                if (su.get("quoi") or su.get("qui") or su.get("quand")) else " — aucune suite notée"))
        if len(retenues) > 8:
            s.points.append("  … et %d autre(s)." % (len(retenues) - 8))
    except (Exception, SystemExit) as x:
        erreurs.append("demandes de prix : %s" % (str(x)[:200] or type(x).__name__))
    try:
        d = ctx.calendrier()
        fin_fenetre = ctx.aujourdhui + datetime.timedelta(days=ctx.jours)
        lieux = {x.get("code"): x for x in d.get("lieux") or [] if isinstance(x, dict)}
        livraisons = []
        for jour, liste in sorted((d.get("evenements") or {}).items()):
            if not (ctx.aujourdhui.isoformat() <= jour <= fin_fenetre.isoformat()):
                continue
            for ev in liste or []:
                texte = "%s %s" % (ev.get("t") or "", ev.get("ou") or "")
                if re.search(r"livr|command", texte, re.I):
                    libelle, genre = TYPES_CAL.get(ev.get("type"), (ev.get("type") or "", "neutre"))
                    livraisons.append([('%s' % e(date_courte(lire_date(jour))), "heure"),
                                       e(ev.get("t")), e((lieux.get(ev.get("lieu")) or {}).get("court") or ""),
                                       badge(libelle, genre) if libelle else ""])
        morceaux.append("<h3>Livraisons au calendrier, d'ici le %s</h3>" % e(date_courte(fin_fenetre)))
        morceaux.append(tableau(["Date", "Quoi", "Où", "État"], livraisons) if livraisons else
                        '<p class="vide">Aucune livraison inscrite au calendrier dans la fenêtre.</p>')
        s.points.append("Livraisons et commandes au calendrier d'ici le %s : %d (déjà dans la section du calendrier)." % (
            date_courte(fin_fenetre), len(livraisons)))
        a_commander = [x for x in d.get("aPlacer") or [] if isinstance(x, dict) and not x.get("fait")
                       and re.search(r"command", "%s %s" % (x.get("quoi") or "", x.get("sous") or ""), re.I)]
        if a_commander:
            s.alertes += len(a_commander)
            morceaux.append('<div class="avis attention"><strong>À commander (calendrier, à placer) :</strong> %s</div>'
                            % e(" ; ".join(x.get("quoi") or "" for x in a_commander)))
            s.points.append("À COMMANDER (calendrier, à placer) : %s." % court(" ; ".join(
                x.get("quoi") or "" for x in a_commander), 300))
    except (Exception, SystemExit) as x:
        erreurs.append("calendrier : %s" % (str(x)[:200] or type(x).__name__))
    s.corps.extend(morceaux)
    if erreurs:
        s.corps.append('<p class="indispo">Indisponible en partie — %s</p>' % e(" ; ".join(erreurs)))
        s.points.append("Indisponible en partie — %s" % court(" ; ".join(erreurs), 300))


# --- la comptabilité -------------------------------------------------------------------
def s_compta(s, ctx):
    import compta_base as B
    url, _ = B.adresse(None)
    jeton, _ = B.jeton()
    factures, _ = B.factures_de_la_base(url, jeton)
    factures = [f for f in factures if isinstance(f, dict)]
    depuis = datetime.datetime.combine(ctx.depuis, datetime.time())
    nouvelles = [f for f in factures if (instant_local(f.get("cree")) or datetime.datetime.min) >= depuis]
    corrigees = [f for f in factures if f not in nouvelles
                 and (instant_local(f.get("maj")) or datetime.datetime.min) >= depuis]
    a_verifier = [f for f in factures if (f.get("confiance") or "") not in ("sur", "")]
    non_vues = [f for f in factures if str(f.get("verifie") or "").lower() != "oui"]
    s.note = ('Lu en ligne : <a href="%s/comptabilite/">entrepreneur-general.ca/comptabilite</a> '
              "(la base fait foi). %d facture(s) reçue(s) au total ; %d dont la lecture est à vérifier ; "
              "%d pas encore vérifiée(s) par la Comptabilité." % (SITE, len(factures), len(a_verifier), len(non_vues)))
    lignes = []
    for f in sorted(nouvelles, key=lambda x: str(x.get("cree") or ""), reverse=True):
        cree = instant_local(f.get("cree"))
        conf = f.get("confiance") or ""
        lignes.append([('%s' % e(date_courte(cree.date()) if cree else ""), "heure"),
                       e(date_courte(lire_date(f.get("date"))) if lire_date(f.get("date")) else f.get("date")),
                       e(f.get("fournisseur")), e(f.get("numero")), e(f.get("chantier")),
                       (e(argent(f.get("total"))), "num"),
                       badge(conf or "?", "ok" if conf == "sur" else "attention"),
                       badge("vérifiée", "ok") if str(f.get("verifie") or "").lower() == "oui" else ""])
    s.corps.append("<h3>Entrées depuis le %s %s</h3>" % (e(date_courte(ctx.depuis)), badge(str(len(nouvelles)), "info")))
    s.corps.append(tableau(["Entrée", "Date", "Fournisseur", "Nº", "Chantier", "Total", "Lecture", "Vérifiée"],
                           lignes, num=(5,)) if lignes else '<p class="vide">%s</p>' % e(fin(
                               "Aucune facture entrée dans la base depuis le %s" % date_courte(ctx.depuis))))
    if corrigees:
        s.corps.append('<p class="petit">%s</p>' % e(fin("%d facture(s) corrigée(s) dans la page depuis le %s" % (
            len(corrigees), date_courte(ctx.depuis)))))
    s.points.append("Au total, %d facture(s) dont la lecture est à vérifier, %d pas encore vérifiée(s) par la "
                    "Comptabilité ; "
                    "%d corrigée(s) dans la page depuis le %s" % (len(a_verifier), len(non_vues), len(corrigees),
                                                                 date_courte(ctx.depuis)))
    s.points.append("%d facture(s) entrée(s) dans la base depuis le %s%s" % (
        len(nouvelles), date_courte(ctx.depuis), " :" if nouvelles else ""))
    for f in sorted(nouvelles, key=lambda x: str(x.get("cree") or ""), reverse=True)[:12]:
        s.points.append("  %s · nº %s · %s · %s · lecture : %s%s" % (
            court(f.get("fournisseur"), 40), f.get("numero"), court(f.get("chantier"), 40), argent(f.get("total")),
            f.get("confiance") or "?",
            " · vérifiée par la Comptabilité" if str(f.get("verifie") or "").lower() == "oui" else ""))
    ctx.kpi["factures"] = (len(nouvelles), "factures entrées", "depuis le %s" % date_courte(ctx.depuis))


# --- les soumissions client ----------------------------------------------------------------
def s_soumissions(s, ctx):
    liste = lire_base("/soumission/api/soumissions").get("soumissions") or []
    s.note = ('Lu en ligne : <a href="%s/soumission/">entrepreneur-general.ca/soumission</a>.' % SITE)
    lignes = []
    for x in sorted(liste, key=lambda y: str(y.get("maj") or ""), reverse=True):
        maj = instant_local(x.get("maj"))
        lignes.append([e(x.get("id")), e(x.get("dossier")), e(x.get("titre") or x.get("projet")),
                       e(x.get("client")), e(x.get("statut") or ""), e(x.get("revision") or ""),
                       (e(argent(x.get("sousTotal"))), "num"),
                       ('%s' % e(("%s à %s" % (date_courte(maj.date()), heure_fr(maj))) if maj else ""), "heure")])
    s.corps.append(tableau(["Nº", "Dossier", "Titre", "Client", "État", "Révision", "Avant taxes", "Modifiée"],
                           lignes, num=(6,)) if lignes else '<p class="vide">Aucune soumission en ligne.</p>')
    depuis = datetime.datetime.combine(ctx.depuis, datetime.time())
    recentes = [x for x in liste if (instant_local(x.get("maj")) or datetime.datetime.min) >= depuis]
    s.points.append("%d soumission(s) en ligne ; modifiée(s) depuis le %s : %s" % (
        len(liste), date_courte(ctx.depuis), fin(" ; ".join(
            "nº %s %s (%s, %s)" % (x.get("id"), court(x.get("titre") or x.get("projet"), 50), x.get("client") or "?",
                                  x.get("statut") or "?") for x in recentes) or "aucune")))


# --- le CRM : ses rappels et ses nouvelles demandes ---------------------------------------------
# Lu par GET /qr/api/etat, JAMAIS par la fiche d'un questionnaire (GET /qr/api/questionnaires/<id>), qui efface son
# « Nouveau » même par un script. Le mode d'emploi : Equipe_IA\Fichiers vivants\CRM\CRM dans la base.md.
CRM_ETAPES = {"nouveau": "Nouvelle demande", "a_rappeler": "Premier contact", "rencontre": "Rencontre",
              "estimation": "Estimation", "soumission": "Soumission présentée", "perdu": "Perdu",
              "signe": "Contrat signé", "permis": "Plans et permis", "preparation": "Préparation",
              "construction": "En construction", "livraison": "Comptabilité", "garantie": "Garantie", "ferme": "Archive"}
CRM_VENTES = ("nouveau", "a_rappeler", "rencontre", "estimation", "soumission", "perdu")
CRM_FINIES = ("perdu", "ferme")  # une carte perdue ou fermée n'a plus de rappel à faire


def s_crm(s, ctx):
    etat = lire_base("/qr/api/etat")
    s.note = ('Lu en ligne : <a href="%s/qr/">entrepreneur-general.ca/qr</a> (le CRM ; mode d\'emploi : '
              '<code>Fichiers vivants\\CRM\\CRM dans la base.md</code>).' % SITE)
    if not etat.get("crm"):
        s.points.append("Le CRM est éteint (« Mon entreprise » → « Votre site web et le CRM »).")
        return
    cartes = [q for q in etat.get("questionnaires") or [] if not q.get("supprime") and not q.get("revoque")]
    borne = ctx.aujourdhui + datetime.timedelta(days=ctx.jours)

    def etape(q):
        return (q.get("crm") or {}).get("etape") or "nouveau"

    def nom(q):
        contact = (q.get("crm") or {}).get("contact") or {}
        return court(contact.get("nom") or q.get("client") or "?", 40)

    def decrire(q):
        c = q.get("crm") or {}
        p = c.get("priorite") or "?"
        bouts = [nom(q), CRM_ETAPES.get(etape(q), etape(q)), "priorité " + ("à évaluer" if p == "evaluer" else p)]
        if c.get("note"):
            bouts.append(court(c["note"], 90))
        return " · ".join(bouts)

    compte = {}
    for q in cartes:
        compte[etape(q)] = compte.get(etape(q), 0) + 1
    ventes = sum(n for k, n in compte.items() if k in CRM_VENTES)
    repartition = " ; ".join("%d %s" % (compte[k], CRM_ETAPES[k]) for k in CRM_ETAPES if compte.get(k))
    s.points.append("%d carte(s) : %d aux Ventes, %d aux Projets%s." % (
        len(cartes), ventes, len(cartes) - ventes, (" — " + repartition) if repartition else ""))

    dus, avenir = [], []
    for q in cartes:
        d = lire_date((q.get("crm") or {}).get("rappel"))
        if not d or etape(q) in CRM_FINIES:
            continue
        if d <= ctx.aujourdhui:
            dus.append((d, q))
        elif d <= borne:
            avenir.append((d, q))
    if dus:
        s.points.append("RAPPELS DUS (%d) :" % len(dus))
        for d, q in sorted(dus, key=lambda x: x[0]):
            quand = "AUJOURD'HUI" if d == ctx.aujourdhui else "EN RETARD depuis le %s" % date_courte(d)
            s.points.append("  %s · %s" % (quand, decrire(q)))
            s.alertes += 1
    if avenir:
        s.points.append("Rappels d'ici le %s (%d) :" % (date_courte(borne), len(avenir)))
        for d, q in sorted(avenir, key=lambda x: x[0]):
            s.points.append("  %s · %s" % (date_courte(d), decrire(q)))
    if not dus and not avenir:
        s.points.append(fin("Aucun rappel d'ici le %s" % date_courte(borne)))

    # « Nouveau », comme le compte le serveur (GET /qr/api/etat, « nouveaux ») : une demande du site jamais ouverte.
    neuves = [q for q in cartes if q.get("origine") == "site" and not q.get("vu")]
    if neuves:
        s.points.append("NOUVELLES DEMANDES DU SITE, jamais ouvertes (%d) :" % len(neuves))
        for q in sorted(neuves, key=lambda x: str(x.get("cree") or "")):
            cree = instant_local(q.get("cree"))
            s.points.append("  %s · reçue le %s · %s réponse(s) sur %s · %s" % (
                nom(q), date_courte(cree.date()) if cree else "?", q.get("repondues", "?"), q.get("total", "?"),
                CRM_ETAPES.get(etape(q), etape(q))))
            s.alertes += 1

    lignes = [[e(date_courte(d)), e(nom(q)), e(CRM_ETAPES.get(etape(q), etape(q))),
               e((q.get("crm") or {}).get("priorite") or ""), replie((q.get("crm") or {}).get("note") or "", 160)]
              for d, q in sorted(dus + avenir, key=lambda x: x[0])]
    s.corps.append(tableau(["Rappel", "Client", "Étape", "Priorité", "Note"], lignes) if lignes else
                   '<p class="vide">Aucun rappel d\'ici le %s.</p>' % e(date_courte(borne)))


# --- « Ma journée » : en attente de l'équipe -----------------------------------------------------
# Une tâche répondue par sa personne ou son relais passe « En attente de l'équipe » : elle ne revient plus chez elle
# tant que l'équipe n'y a rien fait (une question, une réponse, une mise à jour), même en retard. Le retard est alors
# celui de l'équipe : le point le montre, pour qu'on y revienne. Lu par
# GET /qr/api/taches?attente=1 (le champ « attente », calculé par le serveur). Sans échéance, une tâche répondue depuis
# plus de ATTENTE_JOURS jours sans geste de l'équipe vient aussi : sinon elle dormirait pour toujours.
ATTENTE_JOURS = 2


def s_attente(s, ctx):
    rep = lire_base("/qr/api/taches?attente=1")
    s.note = ('Lu en ligne : <a href="%s/qr/">« Ma journée »</a> (GET /qr/api/taches?attente=1), les tâches répondues '
              'par leur personne, qui attendent l\'équipe.' % SITE)
    taches = [t for t in rep.get("taches") or []
              if t.get("attente") and t.get("etat") != "fait" and not t.get("supprime")]
    maintenant = datetime.datetime.now()
    a_reprendre = []
    for t in taches:
        derniere = (t.get("reponses") or [{}])[-1]
        quand = instant_local(derniere.get("quand"))
        ech = lire_date(t.get("echeance"))
        if ech and ech < ctx.aujourdhui:
            pourquoi = "ÉCHÉANCE PASSÉE (%s)" % date_courte(ech)
        elif quand and (maintenant - quand).days >= ATTENTE_JOURS:
            pourquoi = "rien depuis %d jours" % (maintenant - quand).days
        else:
            continue
        a_reprendre.append((ech or ctx.aujourdhui, t, derniere, quand, pourquoi))
    s.points.append("%d tâche(s) en attente de l'équipe (hors de la vue de leur personne) ; %s" % (
        len(taches), ("%d à reprendre :" % len(a_reprendre)) if a_reprendre else "aucune à reprendre."))
    a_reprendre.sort(key=lambda x: (x[0], str(x[1].get("id"))))
    for _d, t, derniere, quand, pourquoi in a_reprendre:
        s.points.append("  nº %s · %s · %s · répondue le %s : « %s » · %s" % (
            t.get("id"), t.get("pour") or "?", pourquoi, date_courte(quand.date()) if quand else "?",
            court(derniere.get("texte") or "", 110), court(t.get("quoi") or "", 120)))
        s.alertes += 1
    if rep.get("tronquee"):
        s.points.append("  (liste tronquée par le serveur)")
    lignes = [[e(str(t.get("id"))), e(t.get("pour") or ""), e(t.get("projet") or ""), e(pourquoi),
               e(date_courte(quand.date()) if quand else ""), replie(derniere.get("texte") or "", 160),
               replie(t.get("quoi") or "", 200)]
              for _d, t, derniere, quand, pourquoi in a_reprendre]
    s.corps.append(tableau(["Nº", "Pour", "Projet", "Pourquoi", "Répondue le", "Sa réponse", "La tâche"], lignes)
                   if lignes else '<p class="vide">Aucune tâche en attente de l\'équipe à reprendre.</p>')


# --- le journal ------------------------------------------------------------------------------
def lire_journal(chemin):
    """{AAAA-MM-JJ: {"seance": [lignes], "suspens": [(fait, texte)]}} : JOURNAL.md, plus les lignes des
    JOURNAL_<poste>.md que le poste qui mène n'a pas encore reportées (journal.reporter_dans, en mémoire)."""
    with io.open(chemin, encoding="utf-8") as fh:
        texte = fh.read()
    try:
        import journal as _journal
        texte, _ = _journal.reporter_dans(texte, _journal.journaux_des_postes())
    except Exception:  # sans les journaux des postes, JOURNAL.md seul
        pass
    jours = {}
    for m in re.finditer(r"<!-- seance:(\d{4}-\d{2}-\d{2}) -->(.*?)<!-- /seance:\1 -->", texte, re.S):
        jours.setdefault(m.group(1), {"seance": [], "suspens": []})["seance"] = [
            l.strip()[2:].strip() for l in m.group(2).splitlines() if l.strip().startswith("- ")]
    for m in re.finditer(r"<!-- suspens:(\d{4}-\d{2}-\d{2}) -->(.*?)<!-- /suspens:\1 -->", texte, re.S):
        items = []
        for l in m.group(2).splitlines():
            mm = re.match(r"^- \[( |x|X)\] (.*)$", l.strip())
            if mm:
                items.append((mm.group(1).lower() == "x", mm.group(2).strip()))
        jours.setdefault(m.group(1), {"seance": [], "suspens": []})["suspens"] = items
    return jours


def responsables(texte):
    """Les personnes nommées en fin de suspens (« … - Prenom1, Prenom2. »), parmi celles du profil."""
    m = re.search(r"[-–—]\s*([A-ZÉ][\wéè]+(?:\s*(?:,|et)\s*[A-ZÉ][\wéè]+)*)\s*\.?\s*$", texte)
    if not m:
        return []
    return [n for n in re.split(r"\s*(?:,|et)\s*", m.group(1)) if n in PERSONNES]


ECHEANCES_MAX, RECENTS_MAX = 25, 20  # lignes du point du matin


def s_journal(s, ctx):
    jours = ctx.journal()
    ouverts_total = sum(1 for j in jours.values() for fait, _t in j["suspens"] if not fait)
    recents = sorted((d for d in jours if d <= ctx.aujourdhui.isoformat() and jours[d]["suspens"]), reverse=True)[:3]
    s.note = ("JOURNAL.md : %d suspens encore ouverts, toutes journées confondues. Ci-dessous, ceux qui portent une "
              "date proche ou une échéance dépassée, puis ceux des %d dernières journées, par personne."
              % (ouverts_total, len(recents)))
    try:  # une copie en conflit d'un journal (OneDrive) se dit
        import journal as _journal
        if _journal.avis_copies():
            s.note += " " + _journal.avis_copies()
    except Exception:
        pass
    # Les suspens datés : une date d'ici la fin de la fenêtre, ou une échéance passée (un mot d'échéance devant la
    # date). C'est mécanique ; la session trie ce qui presse vraiment.
    a_venir, depassees = echeances(jours, ctx.aujourdhui, ctx.jours)
    recul = ctx.aujourdhui - datetime.timedelta(days=ECHEANCES_RECUL)
    proches = [x for x in depassees if x[0] >= recul]
    borne = ctx.aujourdhui + datetime.timedelta(days=ctx.jours)
    s.points.append("%d suspens ouverts au journal. Datés d'ici le %s : %d ; échéance dépassée depuis moins de %d jours : "
                    "%d (et %d plus anciennes)." % (ouverts_total, date_courte(borne), len(a_venir), ECHEANCES_RECUL,
                                                     len(proches), len(depassees) - len(proches)))
    if a_venir:
        s.points.append("À VENIR :")
        s.points.extend("  %s · [suspens du %s] %s" % (date_courte(dt), jour_mois(lire_date(d)), court(t, 220))
                        for dt, d, t in a_venir[:ECHEANCES_MAX])
    if proches:
        s.points.append("ÉCHÉANCE DÉPASSÉE :")
        s.points.extend("  %s · [suspens du %s] %s" % (date_courte(dt), jour_mois(lire_date(d)), court(t, 220))
                        for dt, d, t in proches[:ECHEANCES_MAX])
    if a_venir or proches:
        s.corps.append('<details open><summary>Datés d\'ici le %s : %s · échéance dépassée : %s</summary>'
                       '<ul class="liste">%s</ul></details>' % (
                           e(date_courte(borne)), badge(str(len(a_venir)), "info"),
                           badge(str(len(proches)), "attention" if proches else "neutre"), "".join(
                               '<li><strong>%s</strong>%s <span class="petit">(suspens du %s)</span> — %s</li>' % (
                                   e(date_courte(dt)), (" " + badge("dépassée", "attention")) if dt < ctx.aujourdhui else "",
                                   e(jour_mois(lire_date(d))), replie(t))
                               for dt, d, t in a_venir[:ECHEANCES_MAX] + proches[:ECHEANCES_MAX])))
    deja = {(d, t) for _dt, d, t in a_venir + depassees}
    frais = [(d, t) for d in recents[:2] for fait, t in jours[d]["suspens"] if not fait and (d, t) not in deja]
    if frais:
        s.points.append("OUVERTS CES DERNIÈRES JOURNÉES (%s) :" % " et ".join(jour_mois(lire_date(d)) for d in recents[:2]))
        s.points.extend("  [%s] %s" % (jour_mois(lire_date(d)), court(t, 220)) for d, t in frais[:RECENTS_MAX])
        if len(frais) > RECENTS_MAX:
            s.points.append("  … et %d autre(s)." % (len(frais) - RECENTS_MAX))
    par_personne = {}
    for d in recents:
        for fait, texte in jours[d]["suspens"]:
            if fait:
                continue
            for p in (responsables(texte) or ["Sans nom"]):
                par_personne.setdefault(p, []).append((d, texte))
    moi, _boite = personne_du_poste()
    for p in PERSONNES + ["Sans nom"]:
        items = par_personne.get(p)
        if not items:
            continue
        # Chacun sa liste, repliée ; celle de la personne du poste s'ouvre d'elle-même.
        s.corps.append('<details%s><summary>%s %s</summary><ul class="liste">%s</ul></details>' % (
            " open" if p == moi else "", e(p), badge(str(len(items)), "or"),
            "".join('<li><span class="petit">%s</span> — %s</li>' % (e(date_courte(lire_date(d))), replie(t))
                    for d, t in items)))
    seance = (jours.get(ctx.aujourdhui.isoformat()) or {}).get("seance") or []
    if seance:
        s.corps.append('<details><summary>Déjà consigné au journal aujourd\'hui : %d ligne(s)</summary>'
                       '<ul class="liste">%s</ul></details>' % (len(seance), "".join(
                           "<li>%s</li>" % replie(l) for l in seance)))
        s.points.append("Déjà consigné au journal aujourd'hui (séance) : %d ligne(s)." % len(seance))


# --- les PDF qui attendent un classement -------------------------------------------------------
def s_pdf(s, ctx):
    motif = os.path.join(DOSSIERS, "*", "05. Communication", "PDF à classer", "*")
    fichiers = sorted(f for f in glob.glob(motif) if os.path.isfile(f) and not os.path.basename(f).startswith("~$")
                      and os.path.basename(f).lower() not in ("desktop.ini", "thumbs.db"))
    s.note = ("Les pièces sorties des courriels attendent ici qu'une session les lise et les classe "
              "(<code>classer_courriels.py pdf --liste</code>).")
    if not fichiers:
        s.corps.append('<p class="vide">Aucune pièce à classer.</p>')
        s.points.append("Aucune pièce à classer.")
        return
    lignes = []
    s.points.append("%d pièce(s) à classer (classer_courriels.py pdf --liste donne le verdict de leur courriel) :" % len(fichiers))
    for f in fichiers:
        projet = os.path.basename(os.path.dirname(os.path.dirname(os.path.dirname(f))))
        age = (datetime.date.today() - datetime.date.fromtimestamp(os.path.getmtime(f))).days
        lignes.append([e(projet), e(os.path.basename(f)), ("%d j" % age, "num")])
        s.points.append("  %s · %s · %d j" % (court(projet, 50), court(os.path.basename(f), 110), age))
        s.alertes += 1
    s.corps.append(tableau(["Projet", "Pièce", "Depuis"], lignes, num=(2,)))


# --- les questions entre postes (entre_postes.py, règle 9) ------------------------------------------------------
def s_entre_postes(s, ctx):
    import entre_postes as E
    moi = E.qui_suis_je()
    if not moi:
        raise SystemExit("ce poste n'est pas au profil de l'entreprise")
    pour_moi, mes, reponses = E.en_cours(moi)
    s.note = ("Les questions d'un poste à l'autre, dans la base (<code>entre_postes.py voir</code>). Règle 9 : une "
              "réponse ne part qu'avec le « oui » de la personne du poste qui répond.")
    if not (pour_moi or mes or reponses):
        s.corps.append('<p class="vide">Aucune question entre postes en cours.</p>')
        s.points.append("Aucune question entre postes en cours.")
        return
    lignes = []
    for rangs, sorte, entete, alerte in (
            (pour_moi, "pour ce poste", "%d question(s) des autres postes, à montrer à la personne "
                                        "(entre_postes.py lire N --prendre) :", True),
            (reponses, "réponse arrivée", "%d réponse(s) arrivée(s), à transmettre "
                                          "(entre_postes.py lire N --marquer-lu) :", True),
            (mes, "posée par ce poste", "%d question(s) de ce poste, sans réponse encore :", False)):
        if not rangs:
            continue
        s.points.append(entete % len(rangs))
        for r in rangs:
            texte = E.ligne_courte(r, moi)
            s.points.append("  " + texte)
            lignes.append([e(sorte), e(texte)])
            s.alertes += 1 if alerte else 0
    s.corps.append(tableau(["Sorte", "Question"], lignes))


# --- l'état des postes -------------------------------------------------------------------------
def s_postes(s, ctx):
    lignes = []
    for personne, boite, _sess in POSTES:
        chemin = os.path.join(COURRIELS, "Courriels %s.md" % personne)
        if os.path.isfile(chemin):
            jours = lire_releve(chemin)
            dernier = lire_date(max(jours)) if jours else None
            ecrit = datetime.datetime.fromtimestamp(os.path.getmtime(chemin))
            releve = "%s (fichier écrit le %s à %s)" % (date_courte(dernier) if dernier else "aucun",
                                                        date_courte(ecrit.date()), heure_fr(ecrit))
            ok = bool(dernier and dernier >= ctx.aujourdhui)
        else:
            releve, ok = "relevé introuvable", False
        lignes.append([e(personne), e(boite), e(releve),
                       badge("a fait son relevé ce matin", "ok") if ok else badge("pas encore ce matin", "attention")])
        s.points.append("%s : %s — %s." % (personne, "relevé fait ce matin" if ok else "pas encore de relevé ce matin",
                                           releve))
    s.corps.append(tableau(["Poste", "Boîte", "Dernier jour relevé", "Ce matin"], lignes))
    try:
        with io.open(JOURNAL_VEILLE, encoding="utf-8", errors="replace") as fh:
            dernieres = [l.strip() for l in fh.readlines()[-200:] if l.strip()]
        veille = [l for l in dernieres if l.startswith("VEILLE")]
        pause = [l for l in dernieres if l.startswith("PAUSE")]
        if veille:
            s.corps.append('<p class="petit">Veille des courriels de ce poste — dernier tour noté : %s</p>'
                           % e(veille[-1][:300]))
        if pause and (not veille or dernieres.index(pause[-1]) > dernieres.index(veille[-1])):
            s.corps.append('<div class="avis attention">%s</div>' % e(pause[-1][:300]))
            s.points.append("⚠ %s" % court(pause[-1], 240))
    except OSError:
        pass


# ------------------------------------------------------------------ le point du matin
SECTIONS = [
    ("securite", "Courriels suspects (faux fournisseurs)", s_securite),
    ("entre", "Questions entre postes", s_entre_postes),
    ("courriels", "Courriels des boîtes du bureau", s_courriels),
    ("calendrier", "Calendrier des chantiers", s_calendrier),
    ("meteo", "Météo" + (" à " + VILLE if VILLE else ""), s_meteo),
    ("temps", "Heures des employés (Bon de travail)", s_temps),
    ("demandes", "Demandes de prix aux fournisseurs", s_demandes),
    ("commandes", "Commandes et livraisons", s_commandes),
    ("comptabilite", "Comptabilité — factures reçues", s_compta),
    ("soumissions", "Soumissions client", s_soumissions),
    ("crm", "CRM — rappels et nouvelles demandes", s_crm),
    ("attente", "« Ma journée » — en attente de l'équipe", s_attente),
    ("journal", "Ce qui reste ouvert (journal)", s_journal),
    ("pdf", "PDF à classer", s_pdf),
    ("postes", "Les postes du bureau", s_postes),
]


def point_texte(ctx, sections):
    """Le point du matin : les sections en texte court, pour la session. Le programme lit les sources sans dépenser
    un token ; la session ne fait plus que juger.
    """
    personne, _boite = personne_du_poste()
    out = ["POINT DU MATIN — %s, %s — poste de %s" % (date_longue(ctx.aujourdhui), heure_fr(datetime.datetime.now()),
                                                     personne),
           "Les données brutes des sources, en bref. Rien n'y est jugé ; rien n'est envoyé ni écrit."]
    for s in sections:
        etat = ("INDISPONIBLE — %s" % court(s.indispo, 200)) if s.indispo else (
            ("%d à voir" % s.alertes) if s.alertes else "ok")
        out.append("")
        out.append("■ %s — %s" % (s.titre, etat))
        if not s.indispo:
            out.extend("  " + l for l in s.points)
    return "\n".join(out)


def main():
    p = argparse.ArgumentParser(description="Le point du matin : les données des sources, en texte court.")
    p.add_argument("--jours", type=int, default=10, help="la fenêtre du calendrier, en jours (10)")
    p.add_argument("--point", action="store_true",
                   help="le point du matin, en texte court, pour la session : rien n'est envoyé ni écrit")
    a = p.parse_args()
    if not a.point:
        # Code 0 : rien n'est en panne ; le programme ne produit rien d'autre que le point.
        print("Ce programme ne rend que le point du matin : python scripts/compte_rendu.py --point")
        return
    ctx = Contexte(datetime.date.today(), max(1, min(a.jours, 60)))
    print(point_texte(ctx, [produire(f, ident, titre, ctx) for ident, titre, f in SECTIONS]))


if __name__ == "__main__":
    main()
