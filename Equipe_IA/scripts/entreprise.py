#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""entreprise.py — le profil de l'entreprise : la seule source de ce qui lui est propre.

Tout ce qui change d'une entreprise à l'autre — son nom, son domaine de courriel, ses personnes et leurs rôles, ses
postes, leurs boîtes Outlook, leurs préfixes au fil, son locataire Microsoft 365 — se lit dans
`Equipe_IA\\profil_entreprise.json`, et nulle part ailleurs. Aucun script n'écrit ces valeurs en dur.

    import entreprise
    entreprise.NOM                      # le nom de l'entreprise
    entreprise.DOMAINE                  # « exemple.ca »
    entreprise.dossier_local("x.json")  # %LOCALAPPDATA%\\EquipeIA\\x.json : l'état propre à chaque poste
    entreprise.personne("dirigeant")    # la personne qui tient un rôle
    entreprise.poste_de_la_session()    # le poste de cette machine, d'après sa session Windows ou son poste.txt
    entreprise.lien_onedrive(chemin)    # le lien qui ouvre une pièce du dossier partagé
    entreprise.MEMBRES["clara"]         # un membre de l'équipe : prénom, titre, nom au fil, dossier, lanceur
    entreprise.nom_actuel(nom)          # la clé ou le nom au fil d'un membre ; un ancien nom rend celui d'aujourd'hui

    python scripts/entreprise.py --nom               # le nom, sur une ligne
    python scripts/entreprise.py --personnes-ascii   # les prénoms, sans accent, un par ligne (pour les lanceurs)
    python scripts/entreprise.py --sessions          # les sessions de l'équipe que ce poste ouvre (pour Equipe IA.bat)
    python scripts/entreprise.py --est-serveur       # code 0 sur le Serveur local (pour le réveil et la reprise)
    python scripts/entreprise.py --autonomie         # code 0 si les sessions de ce poste s'ouvrent sans permission
    python scripts/entreprise.py --constructo-ai     # code 0 si l'ERP Constructo AI est branché (le connecteur d'Eve)
    python scripts/entreprise.py --url-constructo-ai # l'adresse de ce connecteur, code 0 ; rien et code 1 s'il n'est pas
                                                     # branché (pour Adjointe.bat et la reprise : --mcp-config)
    python scripts/entreprise.py --qui-du-serveur    # le prénom ASCII de la personne du Serveur local
    python scripts/entreprise.py --verifier          # ce qui manque au profil ; code 1 s'il reste à remplir

Aucun secret ici : le jeton d'Eve est dans `acces_base.env`, lu par `acces_base.py` ; la connexion à Constructo AI
(facultative) vit dans Claude Code, sur chaque poste, après la page d'autorisation de l'ERP.
Un profil absent ou illisible ne fait jamais planter un script à l'import : les valeurs de l'exemple servent, et
`est_rempli()` répond faux.
"""
import json
import os
import re
import sys
import unicodedata

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(SCRIPTS)                       # …\Equipe_IA
PARTAGE = os.path.dirname(RACINE)                       # le dossier partagé : Dossier Clients, Scan, Inventaire, Logo
FICHIER = os.path.join(RACINE, "profil_entreprise.json")

ROLES = ("repondant", "dirigeant", "comptabilite", "chantier")
LIBELLES = {"repondant": "le Répondant", "dirigeant": "le Dirigeant", "comptabilite": "la Comptabilité",
            "chantier": "le Responsable de chantier"}

_DEFAUT = {
    "a_remplir": True,
    "entreprise": {"nom": "l'entreprise", "nom_court": "l'entreprise", "metier": "", "ville": "", "adresse": "",
                   "licence_rbq": "", "accreditation_gcr": "", "telephone": "", "courriel": "",
                   "domaine_courriel": "exemple.ca",
                   "microsoft365": {"locataire": "exemple", "proprietaire_du_partage": "", "dossier_partage": "General"}},
    "logiciel": {"adresse": "https://entrepreneur-general.ca", "serveur_mcp": "https://mcp.entrepreneur-general.ca/mcp"},
    # Facultatif : l'ERP Constructo AI, par son connecteur MCP, pour Eve seule. Il n'est pas dans .mcp.json : le lanceur
    # d'Eve le passe à sa seule séance (--mcp-config), à cette adresse.
    "constructo_ai": {"actif": False, "serveur_mcp": "https://constructo-mcp.onrender.com/mcp"},
    # Facultatifs : la plus longue racine du dossier partagé parmi les postes (les chemins de plus de 259 caractères),
    # la lettre d'un lecteur court qui y mène, les plateformes par lesquelles des fournisseurs envoient leurs
    # soumissions, et les adresses génériques qui ne disent pas que deux fiches sont le même fournisseur.
    "racine_la_plus_longue": 100,
    "lecteur_partage": "",
    "couleurs": {"principale": "", "accent": ""},   # les documents remis à l'extérieur (presentation.py) ; vides : la palette de la trousse
    "plateformes_soumissions": [],
    "courriels_generiques": [],
    "autonomie": False,   # les sessions sans demande de permission : seulement après le oui du Répondant
    "personnes": [],
    "postes": [],
}
_CACHE = {}


def profil():
    """Le profil, lu une fois par processus. Illisible ou absent : les valeurs par défaut, sans exception."""
    if "p" not in _CACHE:
        p = json.loads(json.dumps(_DEFAUT))
        try:
            with open(FICHIER, encoding="utf-8-sig") as f:
                lu = json.load(f)
            for cle, valeur in lu.items():
                if isinstance(valeur, dict) and isinstance(p.get(cle), dict):
                    p[cle].update(valeur)
                else:
                    p[cle] = valeur
            _CACHE["erreur"] = ""
        except (OSError, ValueError) as e:
            _CACHE["erreur"] = "%s : %s" % (FICHIER, e)
        _CACHE["p"] = p
    return _CACHE["p"]


def erreur_de_lecture():
    """« » si le profil s'est lu ; sinon, pourquoi il ne s'est pas lu."""
    profil()
    return _CACHE.get("erreur", "")


def est_rempli():
    """Vrai quand l'installation est faite : le profil se lit, et « a_remplir » est à false."""
    return not erreur_de_lecture() and not profil().get("a_remplir", True)


def _e(cle, defaut=""):
    return (profil().get("entreprise") or {}).get(cle) or defaut


NOM = _e("nom", "l'entreprise")
NOM_COURT = _e("nom_court", NOM)
DOMAINE = _e("domaine_courriel", "exemple.ca").lstrip("@").lower()
LOCATAIRE = ((profil().get("entreprise") or {}).get("microsoft365") or {}).get("locataire", "") or ""
SITE = (profil().get("logiciel") or {}).get("adresse", "https://entrepreneur-general.ca").rstrip("/")
SERVEUR_MCP = (profil().get("logiciel") or {}).get("serveur_mcp", "")
NOM_DU_DOSSIER_LOCAL = "EquipeIA"      # le même sur tous les postes : les lanceurs .bat l'écrivent tel quel
# L'équipe de la trousse : huit membres. La clé de session sert aux lanceurs, au profil (« sessions » d'un poste) et à
# ouvrir_collegue.py ; « fil » est le nom du membre au fil (fil.py) ; « memoire », le dossier de sa mémoire sous
# ~/.claude/memoire-equipe (vide : la mémoire du projet).
SESSIONS = ("eve", "clara", "dessinateur", "ingenieur", "estimateur", "eric", "avocat", "notaire")
SESSIONS_DE_BASE = ("eve", "clara", "dessinateur", "estimateur", "eric")   # ce qu'Equipe IA.bat ouvre sans « sessions »
SESSIONS_SUR_DEMANDE = ("ingenieur", "avocat", "notaire")                  # Eve les ouvre quand la personne le demande
MEMBRES = {
    "eve": {"prenom": "Eve", "titre": "l'Adjointe", "fil": "adjointe", "dossier": "",
            "lanceur": "Adjointe.bat", "memoire": ""},
    "clara": {"prenom": "Clara", "titre": "la chargée de projet", "fil": "clara", "dossier": "Clara",
              "lanceur": "Chargé de projet.bat", "memoire": "clara"},
    "dessinateur": {"prenom": "Jessica", "titre": "la Dessinatrice", "fil": "dessinateur", "dossier": "Dessinateur",
                    "lanceur": "Dessinateur\\_Jessica.bat", "memoire": ""},
    "ingenieur": {"prenom": "Paul", "titre": "l'Ingénieur en structure", "fil": "ingenieur", "dossier": "Ingenieur",
                  "lanceur": "Ingenieur\\Ingenieur.bat", "memoire": "paul"},
    "estimateur": {"prenom": "Mathieu", "titre": "l'Estimateur", "fil": "estimateur", "dossier": "Estimateur",
                   "lanceur": "Estimateur\\Estimateur.bat", "memoire": "mathieu"},
    "eric": {"prenom": "Éric", "titre": "le comptable des projets", "fil": "eric", "dossier": "Eric",
             "lanceur": "Eric\\Eric.bat", "memoire": "eric"},
    "avocat": {"prenom": "Hélène", "titre": "l'Avocate en droit de la construction", "fil": "avocat",
               "dossier": "Avocat", "lanceur": "Avocat\\Avocat.bat", "memoire": "helene"},
    "notaire": {"prenom": "Gabriel", "titre": "le Notaire", "fil": "notaire", "dossier": "Notaire",
                "lanceur": "Notaire\\Notaire.bat", "memoire": "gabriel"},
}
# Les anciens noms d'un membre -> son nom d'aujourd'hui : la seule table des alias de la trousse. Mathieu, l'Estimateur,
# s'appelait le Métreur : sa clé de session et son nom au fil étaient « metreur » (son dossier et son lanceur,
# « Metreur »). Une trousse mise à jour peut encore dire l'ancien nom — la clé « sessions » d'un poste au profil gardé,
# les lignes d'avant aux journaux du fil, une commande apprise (fil.py --pour, ouvrir_collegue.py, onglet.py) — : il
# vaut le nouveau partout où un nom de membre se lit (nom_actuel, membre, sessions_du_poste) ; les scripts n'écrivent
# que le nouveau.
ANCIENS_NOMS = {"metreur": "estimateur"}


def nom_actuel(cle_ou_fil):
    """La clé de session ou le nom au fil, en minuscules ; un ancien nom (ANCIENS_NOMS) rend celui d'aujourd'hui."""
    c = str(cle_ou_fil or "").strip().lower()
    return ANCIENS_NOMS.get(c, c)


def membre(cle_ou_fil):
    """Le membre de l'équipe de cette clé de session, ou de ce nom au fil (« adjointe » = Eve ; un ancien nom vaut le
    nouveau, ANCIENS_NOMS) ; {} sinon."""
    c = nom_actuel(cle_ou_fil)
    if c in MEMBRES:
        return dict(MEMBRES[c], cle=c)
    for k, m in MEMBRES.items():
        if m["fil"] == c:
            return dict(m, cle=k)
    return {}


def plateformes_soumissions():
    """Les domaines des plateformes par lesquelles des fournisseurs envoient leurs soumissions (profil), en minuscules."""
    return [str(d).strip().lower().lstrip("@.") for d in (profil().get("plateformes_soumissions") or []) if str(d).strip()]


def courriels_generiques():
    """Les adresses que plusieurs fournisseurs partagent (profil), en minuscules."""
    return [str(c).strip().lower() for c in (profil().get("courriels_generiques") or []) if str(c).strip()]


def dossier_local(*parties):
    """Un chemin sous %LOCALAPPDATA%\\<dossier_local> : ce qui est propre à ce poste, hors du dossier partagé."""
    return os.path.join(os.environ.get("LOCALAPPDATA") or ".", NOM_DU_DOSSIER_LOCAL, *parties)


def sans_accent(texte):
    """Le texte en ASCII : pour un lanceur .bat, un nom de fichier, une clé."""
    return "".join(c for c in unicodedata.normalize("NFKD", texte or "") if not unicodedata.combining(c)) \
        .encode("ascii", "ignore").decode("ascii")


# ------------------------------------------------------------------ les personnes et les rôles
def personnes():
    """Les personnes du bureau, dans l'ordre du profil : des dictionnaires (cle, role, prenom, nom, courriel…)."""
    return [p for p in (profil().get("personnes") or []) if isinstance(p, dict) and p.get("cle")]


def personne(cle_ou_role):
    """La personne de cette clé ou, à défaut, la première qui tient ce rôle ; {} si personne."""
    c = (cle_ou_role or "").strip().lower()
    for p in personnes():
        if p.get("cle", "").lower() == c:
            return p
    for p in personnes():
        if p.get("role", "").lower() == c:
            return p
    return {}


def personne_par_prenom(prenom):
    """La personne dont c'est le prénom, sans égard aux accents ni à la casse ; {} sinon."""
    v = sans_accent(prenom or "").strip().lower()
    for p in personnes():
        if sans_accent(p.get("prenom", "")).strip().lower() == v and v:
            return p
    return {}


def nom_complet(p):
    return ("%s %s" % (p.get("prenom", ""), p.get("nom", ""))).strip()


def noms_proteges():
    """Les noms qu'un courriel venu de l'extérieur ne devrait pas porter : l'entreprise et ses personnes, en minuscules."""
    noms = {NOM.lower(), NOM_COURT.lower(), DOMAINE.split(".")[0]}
    for p in personnes():
        if nom_complet(p):
            noms.add(nom_complet(p).lower())
    return sorted(n for n in noms if len(n) >= 4 and n != "l'entreprise")


# ------------------------------------------------------------------ les postes
def postes():
    """Les postes du profil : des dictionnaires (cle, nom, personne, session_windows, prefixe_fil, boites…)."""
    return [p for p in (profil().get("postes") or []) if isinstance(p, dict) and p.get("cle")]


def poste(cle):
    c = (cle or "").strip().lower()
    for p in postes():
        if p.get("cle", "").lower() == c:
            return p
    return {}


def cle_du_serveur():
    """La clé du Serveur local, s'il y en a un au profil ; « » sinon."""
    for p in postes():
        if p.get("serveur_local"):
            return p["cle"].lower()
    return ""


def cle_du_poste_de_la_session():
    """La clé du poste de cette machine : POSTE_SESSION, sinon la première ligne de poste.txt (propre à la machine),
    sinon le poste dont « session_windows » est la session ouverte, sinon la session elle-même, en minuscules."""
    s = (os.environ.get("POSTE_SESSION") or "").strip().lower()
    if s:
        return s
    try:
        with open(dossier_local("poste.txt"), "rb") as f:
            brut = f.read(4096)
        for enc in ("utf-8-sig", "utf-16", "cp1252"):
            try:
                lignes = brut.decode(enc).replace("\x00", "").splitlines()
                if lignes and lignes[0].strip():
                    return lignes[0].strip().lower()
                break
            except (UnicodeDecodeError, ValueError):
                continue
    except OSError:
        pass
    u = (os.environ.get("USERNAME") or "").strip().lower()
    for p in postes():
        if (p.get("session_windows") or "").strip().lower() == u and u and not p.get("serveur_local"):
            return p["cle"].lower()
    return u


def poste_de_la_session():
    """Le poste de cette machine, d'après le profil ; {} si le profil ne le connaît pas."""
    return poste(cle_du_poste_de_la_session())


def prefixe_du_fil(cle_du_poste):
    """Les deux lettres du poste au fil ; à défaut, les deux premières de sa clé, en majuscules."""
    p = poste(cle_du_poste)
    v = re.sub(r"[^A-Za-z]", "", p.get("prefixe_fil") or "")[:2].upper()
    return v or re.sub(r"[^A-Za-z]", "", cle_du_poste or "XX")[:2].upper() or "XX"


def personne_du_poste(cle_du_poste):
    """La personne dont c'est le poste ; {} si le profil ne la nomme pas."""
    return personne(poste(cle_du_poste).get("personne", ""))


def sessions_du_poste():
    """Les sessions de l'équipe que ce poste ouvre : la clé « sessions » de son poste au profil, sinon les sessions de
    base (Eve, Clara, Jessica, Mathieu, Éric) ; Paul, Hélène et Gabriel s'ouvrent sur demande, ou par cette clé.
    Eve y est toujours, en tête : c'est elle qui mène, et par elle que passe ce qui va à un humain. Un ancien nom, au
    profil, vaut le nouveau (ANCIENS_NOMS)."""
    voulues = []
    for s in poste_de_la_session().get("sessions") or SESSIONS_DE_BASE:
        s = nom_actuel(s) if isinstance(s, str) else ""
        if s in SESSIONS and s not in voulues:
            voulues.append(s)
    return ["eve"] + [s for s in voulues if s != "eve"]


def boites():
    """Toutes les boîtes de l'entreprise connues du profil, en minuscules, sans doublon."""
    vues = []
    for p in personnes():
        if p.get("courriel"):
            vues.append(p["courriel"])
    for p in postes():
        vues.append(p.get("boite_par_defaut") or "")
        vues.extend(p.get("autres_boites") or [])
    propres = []
    for b in vues:
        b = (b or "").strip().lower()
        if b and b not in propres:
            propres.append(b)
    return propres


def autonomie():
    """Vrai quand les sessions de ce poste s'ouvrent sans demande de permission (--dangerously-skip-permissions) :
    le profil rempli, et « autonomie » à true — celle du bloc de ce poste si elle y est, sinon celle de l'entreprise.
    Faux par défaut : Claude Code demande alors avant chaque geste sensible. Elle ne s'active qu'après le oui explicite
    du Répondant (INSTALLER.md, étape 7)."""
    if not est_rempli():
        return False
    ici = poste_de_la_session().get("autonomie")
    if isinstance(ici, bool):
        return ici
    return profil().get("autonomie") is True


# L'adresse du connecteur de Constructo AI passe par une ligne de commande de cmd.exe (Adjointe.bat, la reprise), dans
# un JSON : https://, un nom d'hôte, un port au besoin, puis un chemin de lettres, de chiffres et de . - _ ~ / ? = + ;
# ni espace, ni guillemet, ni barre oblique inverse, ni & | < > ^ % ! ( ), que cmd.exe interpréterait.
_URL_SURE = re.compile(r"https://[A-Za-z0-9](?:[A-Za-z0-9.-]{0,251}[A-Za-z0-9])?(?::[0-9]{1,5})?(?:/[A-Za-z0-9._~/?=+-]{0,300})?")


def url_constructo_ai():
    """L'adresse du connecteur MCP de Constructo AI au profil (« constructo_ai.serveur_mcp », la page Configuration > MCP
    de l'ERP), si elle a la forme sûre ci-dessus ; « » sinon."""
    v = profil().get("constructo_ai")
    u = v.get("serveur_mcp") if isinstance(v, dict) else _DEFAUT["constructo_ai"]["serveur_mcp"]
    u = u.strip() if isinstance(u, str) else ""
    return u if _URL_SURE.fullmatch(u) else ""


def constructo_ai():
    """Vrai quand l'entreprise branche l'ERP Constructo AI par son connecteur MCP, le serveur « constructo-ai » : le
    profil rempli, « constructo_ai.actif » à true et une adresse sûre (url_constructo_ai). Pour Eve seule, en lecture et
    en écriture, sous les règles de CLAUDE.md (règle 8 bis). Le serveur n'est pas dans .mcp.json : Adjointe.bat (et la
    reprise) le passe à la seule séance d'Eve, par --mcp-config ; aucun autre lanceur ne le voit, et aucune approbation
    ne s'écrit dans le dossier partagé. La connexion se fait dans la séance d'Eve, par /mcp : la page de Constructo AI
    demande le courriel et le mot de passe de l'entreprise, que la personne entre elle-même (INSTALLER.md, étape 3 bis).
    Faux par défaut : aucune séance ne reçoit alors le serveur."""
    if not est_rempli():
        return False
    v = profil().get("constructo_ai")
    if isinstance(v, bool):
        actif = v
    else:
        actif = isinstance(v, dict) and v.get("actif") is True
    return actif and bool(url_constructo_ai())


def est_de_l_entreprise(adresse):
    """Vrai si l'adresse est du domaine de l'entreprise."""
    return (adresse or "").strip().lower().endswith("@" + DOMAINE)


# ------------------------------------------------------------------ le lien OneDrive d'une pièce
def _coder_sp(s):
    """Le codage de SharePoint : tout sauf les lettres et les chiffres ASCII, en UTF-8."""
    return "".join(ch if ch.isascii() and ch.isalnum()
                   else "".join("%%%02X" % b for b in ch.encode("utf-8")) for ch in s)


def lien_onedrive(chemin):
    """Le lien qui ouvre une pièce du dossier partagé dans OneDrive, pour qui y a accès. `chemin` est relatif au
    dossier partagé (« Dossier Clients\\…\\x.pdf »). « » sans chemin, ou si le profil ne dit pas où est le partage."""
    m = (profil().get("entreprise") or {}).get("microsoft365") or {}
    locataire, proprio, dossier = m.get("locataire") or "", m.get("proprietaire_du_partage") or "", m.get("dossier_partage") or ""
    segs = [s for s in (chemin or "").replace("/", "\\").split("\\") if s]
    if not (segs and locataire and proprio and dossier):
        return ""
    hote = "https://" + locataire + "-my" + ".sharepoint" + ".com"
    liste = "/personal/" + re.sub(r"[^A-Za-z0-9]", "_", proprio.lower()) + "/Documents"
    racine = liste + "/" + dossier
    piece = "/".join([racine] + segs)
    parent = "/".join([racine] + segs[:-1])
    return "%s/shared?listurl=%s&id=%s&parent=%s" % (hote, _coder_sp(hote + liste), _coder_sp(piece), _coder_sp(parent))


# ------------------------------------------------------------------ la vérification du profil
def manques():
    """Ce qui manque au profil pour que l'équipe travaille : une liste de phrases, vide si tout y est."""
    m = []
    if erreur_de_lecture():
        return ["le profil ne se lit pas : " + erreur_de_lecture()]
    e = profil().get("entreprise") or {}
    if not e.get("nom") or "Exemple" in e.get("nom", ""):
        m.append("entreprise.nom : le nom de l'entreprise")
    if not e.get("domaine_courriel") or e.get("domaine_courriel", "").startswith("exemple."):
        m.append("entreprise.domaine_courriel : le domaine des boîtes de l'entreprise")
    m365 = e.get("microsoft365") or {}
    if not m365.get("locataire") or str(m365.get("locataire")).lower() == "exemple":
        m.append("entreprise.microsoft365.locataire : le locataire Microsoft 365 (ce qui précède « -my.sharepoint.com ») ; "
                 "sans lui, les liens OneDrive des pièces sont faux")
    if not m365.get("proprietaire_du_partage") or str(m365.get("proprietaire_du_partage")).endswith("@exemple.ca"):
        m.append("entreprise.microsoft365.proprietaire_du_partage : le compte dont le OneDrive porte le dossier partagé")
    for role in ROLES:
        p = personne(role)
        if not p or not p.get("prenom") or p.get("prenom", "").startswith("Prenom"):
            m.append("personnes : qui tient le rôle « %s » (%s)" % (role, LIBELLES[role]))
        elif "remplir" in (p.get("titre") or "").lower():
            m.append("personnes : le titre de %s (il paraît dans la signature de ses courriels)" % p.get("prenom"))
    if not postes():
        m.append("postes : au moins un poste")
    prefixes, cles = {}, set()
    for p in postes():
        c = p["cle"].lower()
        if not re.fullmatch(r"[a-z0-9]+", c):
            m.append("postes : la clé « %s » doit être en lettres minuscules et chiffres, sans accent" % p["cle"])
        if c in cles:
            m.append("postes : la clé « %s » est là deux fois" % c)
        cles.add(c)
        pf = prefixe_du_fil(c)
        if pf in prefixes:
            m.append("postes : le préfixe « %s » sert à « %s » et à « %s »" % (pf, prefixes[pf], c))
        prefixes[pf] = c
        if not personne(p.get("personne", "")):
            m.append("postes : la personne du poste « %s » n'est pas dans « personnes »" % c)
        if not p.get("boite_par_defaut") or (p.get("boite_par_defaut") or "").endswith("@exemple.ca"):
            m.append("postes : la boîte par défaut du poste « %s »" % c)
        session_w = str(p.get("session_windows") or "").strip().lower()
        if not p.get("serveur_local") and (not session_w or re.fullmatch(r"prenom\d*", session_w)):
            m.append("postes : la session Windows du poste « %s » (le nom que rend « echo %%USERNAME%% » dans cmd)" % c)
    c = profil().get("constructo_ai")
    if isinstance(c, dict) and c.get("actif") is True and not url_constructo_ai():
        m.append("constructo_ai.serveur_mcp : l'adresse du connecteur de Constructo AI, telle que la page Configuration "
                 "> MCP de l'ERP la donne : https://…, sans espace ni guillemet ni & % ^ < > | ( ) ! (le lanceur d'Eve "
                 "la passe à sa séance)")
    if profil().get("a_remplir", True) and not m:
        m.append("a_remplir : tout y est ; mettre « a_remplir » à false pour dire que l'installation est faite")
    return m


def _main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    option = argv[0] if argv else "--verifier"
    if option == "--nom":
        print(NOM)
        return 0
    if option == "--personnes":
        for p in personnes():
            print(p.get("prenom", ""))
        return 0
    if option == "--personnes-ascii":
        for p in personnes():
            v = re.sub(r"[^A-Za-z0-9\-]", "", sans_accent(p.get("prenom", "")))
            if v:
                print(v)
        return 0
    if option == "--sessions":
        for s in sessions_du_poste():
            print(s.upper())
        return 0
    if option == "--autonomie":
        # Code 0 si les sessions de ce poste s'ouvrent en autonomie (les lanceurs .bat), 1 sinon.
        print("oui" if autonomie() else "non")
        return 0 if autonomie() else 1
    if option == "--constructo-ai":
        # Code 0 si l'ERP Constructo AI est branché au profil (le lanceur d'Eve ouvre alors son connecteur), 1 sinon.
        print("oui" if constructo_ai() else "non")
        return 0 if constructo_ai() else 1
    if option == "--url-constructo-ai":
        # L'adresse du connecteur, code 0, quand il est branché : Adjointe.bat et la reprise la passent à la seule
        # séance d'Eve (--mcp-config). Rien, et le code 1, sinon.
        if not constructo_ai():
            return 1
        print(url_constructo_ai())
        return 0
    if option == "--serveur":
        # La clé du Serveur local, s'il y en a un au profil ; code 1 sinon.
        print(cle_du_serveur())
        return 0 if cle_du_serveur() else 1
    if option == "--est-serveur":
        # Code 0 sur le Serveur local (ce poste est celui du profil qui porte « serveur_local »), 1 ailleurs.
        return 0 if cle_du_serveur() and cle_du_poste_de_la_session() == cle_du_serveur() else 1
    if option == "--qui-du-serveur":
        # Le prénom, en ASCII, de la personne dont le Serveur local tient le fond (pour EQUIPE_QUI) ; rien sinon.
        v = re.sub(r"[^A-Za-z0-9\-]", "", sans_accent(personne_du_poste(cle_du_serveur()).get("prenom", "")))
        if v:
            print(v)
        return 0 if v else 1
    if option == "--poste":
        p = poste_de_la_session()
        print(cle_du_poste_de_la_session() + (" : " + p.get("nom", "") if p else " : inconnu du profil"))
        return 0
    if option == "--verifier":
        m = manques()
        if not m:
            print("Profil complet : %s, %d personne(s), %d poste(s)." % (NOM, len(personnes()), len(postes())))
            return 0
        print("Il reste à remplir, dans %s :" % FICHIER)
        for ligne in m:
            print("  - " + ligne)
        return 1
    sys.stderr.write("Usage : python scripts/entreprise.py --nom | --personnes | --personnes-ascii | --sessions | --poste"
                     " | --serveur | --est-serveur | --qui-du-serveur | --autonomie | --constructo-ai"
                     " | --url-constructo-ai | --verifier\n")
    return 2


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
