# -*- coding: utf-8 -*-
"""demandes_base.py — Les DEMANDES DE PRIX aux fournisseurs, dans la base de l'entreprise

Toute demande de prix qui part vers un fournisseur ou un sous-traitant s'inscrit dans le module Demandes de prix — la
page /demandes/ d'Entrepreneur Général, à l'adresse du profil de l'entreprise — dès qu'elle est envoyée, et chaque
relance, promesse, soumission reçue ou refus s'y reporte. Le mode d'emploi : `Equipe_IA\\Fichiers vivants\\Soumissions\\Soumissions dans la base.md`, § Les
demandes de prix.

    python scripts/demandes_base.py liste                          # les demandes en service, par projet
    python scripts/demandes_base.py liste --projet 101             # un projet : numéro de dossier ou bout du nom
    python scripts/demandes_base.py carnet --cherche toiture       # le carnet des fournisseurs
    python scripts/demandes_base.py voir 12                        # une demande en entier ; n'écrit rien
    python scripts/demandes_base.py ajouter --soumission 7 --volet Toiture --section 4 \\
        --fournisseur "Fournisseur Exemple inc." --contact Prénom \\
        --telephone "450 555-0101" --courriel soumissions@exemple.ca \\
        --envoi AAAA-MM-JJ --piece "Demande du AAAA-MM-JJ=Dossier Clients\\101…\\05. Communication\\….msg"
                                                                   # SIMULATION ; --ecrire pour de vrai
    python scripts/demandes_base.py modifier 12 --relance AAAA-MM-JJ              # SIMULATION ; --ecrire
    python scripts/demandes_base.py modifier 12 --statut recue --reponse AAAA-MM-JJ --numero S-0001 \\
        --montant … --piece "Soumission S-0001=Dossier Clients\\101. Client Exemple\\…\\x.pdf" \\
        --partie "Dalle du garage=…"                                               # SIMULATION ; --ecrire
    python scripts/demandes_base.py modifier 34 --soumission 7 --ligne 2.D        # rattacher à la soumission vivante
                                                                   # (la ligne est cherchée dans la soumission 7)
    python scripts/demandes_base.py lot "%TEMP%\\lot_101.json"      # plusieurs d'un coup : SIMULATION ; --ecrire
    python scripts/demandes_base.py relances                       # les relances dues (6 jours ouvrables) ; n'écrit rien
    python scripts/demandes_base.py pieces                         # SIMULATION : les pièces du poste qui manquent à la base
    python scripts/demandes_base.py pieces --projet 101 --ecrire   # les y envoyer, un fichier à la fois
    python scripts/demandes_base.py --url http://127.0.0.1:3917 liste            # un serveur d'essai (option AVANT)

TOUT PASSE PAR L'API DU SERVEUR, jamais en SQL (la base refuse l'extérieur) :
  - `ajouter` passe par POST /demandes/api/import. Le serveur SIMULE d'abord
    (?simulation=1 : la transaction est annulée) ; la vraie écriture n'a lieu
    que si la simulation ne rend aucune erreur et ajoute exactement une demande.
    Le carnet y est complété, jamais amputé ; une demande en double (même
    soumission, même fournisseur, même corps de métier) est ignorée.
  - `modifier` relit la demande, montre champ par champ ce qui change, puis
    l'écrit par PUT /demandes/api/demandes/:id avec sa révision : si quelqu'un
    l'a changée dans la page entre-temps, le serveur refuse (409). Relire,
    refaire, jamais forcer.
  - Rien ne s'efface : ce script ne supprime aucune demande. La page le fait,
    et la restaure.

⚠️ 10 échecs en 15 minutes bloquent l'adresse du bureau pour tout le monde, comptabilité comprise.

LES PIÈGES
  - Une demande ne se lie à une LIGNE de la soumission (`--ligne 4.A`) que si
    cette ligne ne porte qu'elle et ses concurrentes : « Reporter », dans la page,
    écrit le prix ET le fournisseur dans la ligne liée. Jamais une ligne qui
    additionne plusieurs soumissions. Sans ligne, la demande se lie plus tard,
    dans la page.
  - « Retenir », dans la page, ferme les autres demandes du même corps de
    métier : écrire le même corps de métier que les demandes concurrentes
    (`liste` montre ceux en usage).
  - « montant » est le prix AVANT taxes ; « 1 234,56 » se lit.
  - Une pièce est un chemin dans le dossier partagé (un chemin complet, ou pris
    par un lecteur raccourci qui pointe sur le dossier partagé, est ramené à
    « Dossier Clients\\… ») ou une adresse https://. Une pièce introuvable sur
    le disque est refusée ; `--sans-verifier` passe outre.
  - Un fournisseur absent du carnet est créé. Si un nom voisin, le même
    courriel ou le même téléphone y est déjà, le script refuse, pour ne pas
    faire deux fiches de la même entreprise : écrire le nom du carnet, ou
    `--nouveau-fournisseur` si c'est bien une autre entreprise.

LES PIÈCES DANS LA BASE
  Tout va dans la base : le serveur garde le FICHIER de chaque pièce, rangé
  sous son chemin dans le dossier partagé (pieces.js), et la page l'ouvre d'un
  clic, sous l'accès des demandes de prix. La copie du dossier partagé reste.
  - Après une écriture réussie (`ajouter`, `modifier`, `lot`, avec --ecrire),
    chaque pièce des demandes écrites qui est un chemin dans le dossier partagé, et dont
    le fichier est sur ce poste, part dans la base (POST /demandes/api/pieces,
    le fichier tel quel) — sauf si la base a déjà ce contenu sous ce chemin
    (même sha256 ; le chemin comparé sans casse ni forme d'accents). Une ligne
    par pièce : envoyée, déjà dans la base, introuvable sur ce poste, refusée
    (la raison du serveur). Une adresse https:// et une pièce « Base\\… »
    (jointe depuis la page) n'existent que là : rien à envoyer. Un échec ne
    défait pas la demande écrite : il est dit, avec le rattrapage.
  - `pieces` rattrape : pour TOUTES les demandes — en service et supprimées,
    qui se restaurent —, les pièces de ce poste qui manquent à la base.
    SIMULATION par défaut (des comptes, et ce qui partirait) ; --ecrire les
    envoie, un fichier à la fois, et reprend après un 503 (le serveur lit deux
    envois à la fois au plus). Un même chemin cité par plusieurs demandes ne
    part qu'une fois ; relancé, il n'envoie que ce qui manque encore.
    ⚠️ L'état de la page (/demandes/api/etat) ne rend que les demandes en
    service : les supprimées se lisent dans le journal (leur « suppression »
    garde la demande entière), 1 000 lignes au plus — au-delà, le script le dit.
  - Un fichier n'est lu que s'il le faut — la base a déjà ce chemin, de la
    même taille : un fichier « en ligne seulement » de OneDrive se télécharge
    à la lecture. 40 Mo au plus par pièce ; un programme (.exe, .bat, .lnk…)
    est refusé par le serveur. Les écritures passent par le jeton d'Eve
    (acces_base.py), comme tout le reste.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import stat
import sys
import time
import unicodedata
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entreprise  # noqa: E402 — le profil de l'entreprise (son nom)
import soumission_base as sb  # noqa: E402 — l'accès au serveur (Serveur), commun aux Soumissions et aux Demandes

GENERAL = sb.GENERAL
STATUTS = {
    "redigee": "Rédigée", "envoyee": "Envoyée", "promise": "Promise", "recue": "Reçue",
    "retenue": "Retenue", "non_retenue": "Non retenue", "declinee": "Déclinée", "annulee": "Annulée",
}
# Les 14 sections, comme dans demandes-regles.js et les dossiers « SECTION … » des chantiers.
SECTIONS = [
    ("1", "Excavation et terrassement"), ("2", "Fondation"), ("3", "Structure - charpente"), ("4", "Toiture"),
    ("5", "Portes et fenêtres"), ("6", "Plomberie"), ("7", "Électricité"), ("8", "Ventilation - HVAC"),
    ("9", "Isolation complémentaire"), ("10", "Finition intérieure"), ("10A", "Gypse, joints et peinture"),
    ("11", "Finition extérieure"), ("12", "Divers"), ("13", "Garanties et assurances"),
]
# L'ordre des champs d'une demande (CHAMPS_DEMANDE de demandes-regles.js).
# « commande » (le jour où la commande est partie par écrit) et « commandePar » (le nom de la personne qui l'a passée) :
# renvoyés tels quels, pour qu'une modification ne les efface pas.
CHAMPS = ["soumission", "projet", "volet", "section", "ligne", "fournisseurId", "fournisseur", "contact",
          "telephone", "courriel", "statut", "envoi", "relances", "promisePour", "reponse", "reponseNote", "numero",
          "montant", "tps", "tvq", "total", "validite", "commande", "commandePar", "parties", "conditions", "exclusions", "aVerifier", "notes",
          "pieces", "suivi"]
# Des mots trop communs pour dire que deux entreprises se ressemblent.
MOTS_VIDES = {"inc", "ltee", "ltd", "enr", "senc", "cie", "et", "fils", "les", "la", "le", "de", "des", "du",
              "construction", "constructions", "entreprise", "entreprises", "groupe", "services", "service"}
ROUTE_PIECES = "/demandes/api/pieces"
RACINE_BASE = "Base"  # « Base\k3x9q2\x.pdf » : jointe depuis la page, elle n'existe que dans la base
PIECE_MAX = 40 * 1024 * 1024  # octets par pièce (MAX_FICHIER de pieces.js) ; le serveur le redit, et c'est lui qui prime
ESSAIS_PIECE = 10  # envois d'une même pièce quand le serveur est occupé (503) ou la connexion perdue
PAUSE_PIECE = 3  # secondes entre deux essais : le « Retry-After » du serveur
ARRETS = (403, 404, 405, 507)  # des refus qui vaudraient pour toutes les pièces : on s'arrête au premier
RANGEES = ("deja", "envoyee", "remplacee", "web", "base", "conflit")  # rien ne manque à la base
LISTE_MAX = 40  # lignes montrées par sorte de pièce, dans le bilan de `pieces`
JOURNAL_MAX = 1000  # lignes du journal lues d'un coup (JOURNAL_MAX de demandes.js)


# ------------------------------------------------------------------ petits outils
def plie(s):
    """Comme plie() de demandes-regles.js : sans accents, en minuscules, rien que des lettres et des chiffres."""
    s = unicodedata.normalize("NFD", str(s or ""))
    s = "".join(c for c in s if not ("\u0300" <= c <= "\u036f")).lower()
    return " ".join(re.sub(r"[\W_]+", " ", s).split())


def chiffres(t):
    return re.sub(r"\D", "", str(t or ""))


def dollars(v):
    if v in (None, ""):
        return ""
    try:
        n = float(v)
    except ValueError:
        return str(v)
    return ("-" if n < 0 else "") + "{:,.2f}".format(abs(n)).replace(",", " ").replace(".", ",") + " $"


def lire_date(s, nom):
    s = (s or "").strip()
    if not s:
        return None
    try:
        datetime.date.fromisoformat(s)
    except ValueError:
        sys.exit("« %s » : une date AAAA-MM-JJ, pas %r." % (nom, s))
    return s


def lire_montant(s, nom):
    """« 1 234,56 » ou « 1234.56 » → « 1234.56 », le texte qu'attend le serveur."""
    if s is None:
        return None
    t = re.sub(r"[\s\u00a0\u202f$]", "", str(s))
    if t == "":
        return None
    if "," in t and "." in t:
        sys.exit("« %s » : %r est ambigu — écrire 1234.56 ou 1 234,56." % (nom, s))
    t = t.replace(",", ".")
    if not re.fullmatch(r"-?\d{1,10}(\.\d{1,2})?", t):
        sys.exit("« %s » : %r n'est pas un montant (1234.56 attendu)." % (nom, s))
    ent, _, dec = t.partition(".")
    return ent + "." + dec.ljust(2, "0")


def lire_section(s):
    s = (s or "").strip()
    if not s:
        return ""
    for code, nom in SECTIONS:
        libelle = "%s — %s" % (code, nom)
        if plie(s) in (plie(code), plie(nom), plie(libelle)):
            return libelle
    return s  # un texte libre : la page l'accepte


def lire_piece(txt, verifier=True):
    """« Libellé=chemin » (ou le chemin seul) → {libelle, chemin}, le chemin ramené au dossier partagé."""
    # Coupé au « = » que suit un vrai chemin : un libellé peut porter « = », « / » ou « : » (« N/D : 26-171 »).
    m = re.match(r"^(.*?)=\s*((?:[A-Za-z]:[\\/]|\\\\|https://|(?:Dossier Clients|Inventaire|Fichiers vivants|Equipe_IA)[\\/]).*)$",
                 txt.strip(), re.I)
    libelle, chemin = (m.group(1).strip(), m.group(2).strip()) if m else ("", txt.strip())
    return {"libelle": libelle, "chemin": chemin_piece(chemin, verifier)}


# Les dossiers du premier niveau du dossier partagé : un chemin pris par un lecteur raccourci (subst) qui pointe sur le
# dossier partagé commence par l'un d'eux, juste après sa lettre.
DOSSIERS_DU_PARTAGE = ("Dossier Clients", "Inventaire", "Scan", "Logo", "Equipe_IA")


def chemin_piece(chemin, verifier=True):
    """Un chemin tapé ou collé → relatif à <Partage> (« Dossier Clients\\… »), ou une adresse https:// telle quelle.

    Un chemin complet sous le dossier partagé perd sa racine. Un chemin pris par un lecteur raccourci qui pointe sur le
    dossier partagé (« X:\\Dossier Clients\\… ») perd sa lettre ; aucune lettre n'est écrite en dur ici.
    """
    chemin = (chemin or "").strip().strip('"')
    if re.match(r"(?i)^https://", chemin):
        return chemin
    p = chemin.replace("/", "\\")
    if re.match(r"(?i)^[a-z]:\\", p) or p.startswith("\\\\"):
        complet = os.path.abspath(p)
        racine = os.path.abspath(GENERAL).rstrip("\\")  # « X:\ » à la racine d'un lecteur : sans sa barre finale
        premier = p[3:].split("\\", 1)[0].lower() if re.match(r"(?i)^[a-z]:\\", p) else ""
        if os.path.normcase(complet).startswith(os.path.normcase(racine) + "\\"):
            rel = complet[len(racine) + 1:]
        elif premier in {d.lower() for d in DOSSIERS_DU_PARTAGE}:
            rel = p[3:]
        else:
            sys.exit("Pièce hors du dossier partagé : %s" % chemin)
    else:
        rel = p
    rel = unicodedata.normalize("NFC", rel.strip("\\"))
    if verifier and not os.path.exists(os.path.join(GENERAL, rel)):
        sys.exit("Pièce introuvable dans le dossier partagé : %s\n(--sans-verifier pour l'inscrire quand même)" % rel)
    return rel


def libelle_projet(s):
    """Comme libelleProjet() de demandes-regles.js : « 101 — client — adresse »."""
    parts = [str(s.get(k) or "").strip() for k in ("dossier",)]
    parts.append(str(s.get("client") or s.get("titre") or s.get("projet") or "").strip())
    parts.append(str(s.get("adresse") or "").strip())
    parts = [p for p in parts if p]
    return " — ".join(parts) or ("Soumission nº %s" % s.get("id") if s.get("id") else "Soumission sans nom")


def cle_doublon(d):
    projet = ("s%s" % d["soumission"]) if d.get("soumission") else "p" + plie(d.get("projet"))
    return "%s|%s|%s" % (projet, plie(d.get("fournisseur")), plie(d.get("volet")))


def canon(x):
    """La demande telle qu'on la renvoie au serveur : ses champs seuls, dans l'ordre."""
    o = {k: x.get(k) for k in CHAMPS}
    o["relances"] = [{"date": r.get("date"), "note": r.get("note") or ""} for r in (o["relances"] or [])]
    o["parties"] = [{"partie": p.get("partie") or "", "description": p.get("description") or "",
                     "montant": p.get("montant")} for p in (o["parties"] or [])]
    o["pieces"] = [{"libelle": p.get("libelle") or "", "chemin": p.get("chemin") or ""} for p in (o["pieces"] or [])]
    s = o["suivi"] or {}
    o["suivi"] = {"quoi": s.get("quoi") or "", "qui": s.get("qui") or "", "quand": s.get("quand")}
    return o


def stable(v):
    return json.dumps(v, ensure_ascii=False, sort_keys=True)


# ------------------------------------------------------------------ le serveur
def etat(sv):
    code, rep = sv.appel("GET", "/demandes/api/etat")
    if code != 200:
        sys.exit("Le module des demandes ne répond pas (%s) : %s" % (code, str(rep)[:300]))
    return rep


def en_service(e):
    return [x for x in e.get("demandes") or [] if not x.get("supprime")]


# Une demande sans réponse se relance après six jours ouvrables, et la relance s'inscrit au module. La veille du Serveur
# local (sans Serveur local, celle du poste du Répondant) en écrit la ligne RELANCE (une fois par jour de semaine, dès
# 8 h) ; la session prépare la relance en brouillon, puis `modifier ID --relance …` une fois envoyée.
JOURS_RELANCE = 6  # jours OUVRABLES, comme la page (pages/demandes-regles.js, DELAI_RELANCE et etatDe)


def _paques(an):
    a, b, c = an % 19, an // 100, an % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    import datetime
    return datetime.date(an, (h + l - 7 * m + 114) // 31, ((h + l - 7 * m + 114) % 31) + 1)


def feries_quebec(an):
    """Les fériés du Québec que compte la page des demandes (les deux de Pâques ; la Fête nationale et la fête du
    Canada d'un dimanche passent au lundi).
    """
    import datetime
    un = datetime.timedelta(days=1)
    p = _paques(an)
    lundi_de = lambda x: x + datetime.timedelta(days=(7 - x.weekday()) % 7)
    pas_dimanche = lambda x: x + un if x.weekday() == 6 else x
    mai24 = datetime.date(an, 5, 24)
    return {datetime.date(an, 1, 1), p - 2 * un, p + un, mai24 - datetime.timedelta(days=mai24.weekday()),
            pas_dimanche(datetime.date(an, 6, 24)), pas_dimanche(datetime.date(an, 7, 1)),
            lundi_de(datetime.date(an, 9, 1)), lundi_de(datetime.date(an, 10, 1)) + 7 * un, datetime.date(an, 12, 25)}


def jours_ouvrables_apres(jour, n):
    """Le n-ième jour ouvrable APRÈS `jour` (ni fin de semaine ni férié du Québec)."""
    import datetime
    d, k = jour, 0
    while k < n:
        d += datetime.timedelta(days=1)
        if d.weekday() < 5 and d not in feries_quebec(d.year):
            k += 1
    return d


def relances_dues(demandes, aujourdhui, jours=JOURS_RELANCE):
    """(dues, à venir, écartées) : des (date due, demande, raison), par la règle de la page des demandes. Envoyée : due
    `jours` jours ouvrables après l'envoi ou la dernière relance. Promise : le lendemain de la date promise (si aucune
    relance ne l'a suivie), sinon `jours` jours ouvrables après la dernière relance, la promesse ou l'envoi. Ce que
    l'équipe y ajoute : un suivi qui prévoit une relance (« relancer » et une date) donne sa date ; un suivi « ne pas
    relancer » l'écarte.
    """
    import datetime
    jour = lambda x: datetime.date.fromisoformat(str(x)[:10])
    auj = jour(aujourdhui)
    dues, avenir, ecartees = [], [], []
    for d in demandes:
        if d.get("supprime") or d.get("statut") not in ("envoyee", "promise"):
            continue
        suivi = d.get("suivi") or {}
        quoi = str(suivi.get("quoi") or "")
        if "ne pas relancer" in quoi.lower():
            ecartees.append((None, d, quoi))
            continue
        try:
            rel = max([jour(y["date"]) for y in d.get("relances") or [] if y.get("date")] or [None],
                      key=lambda x: x or datetime.date.min)
            if d.get("statut") == "promise" and d.get("promisePour") and not (rel and rel >= jour(d["promisePour"])):
                depuis = jour(d["promisePour"])
                due = depuis + datetime.timedelta(days=1)
                raison = "promis pour le %s, rien reçu" % depuis
            else:
                base = rel or (d.get("reponse") and d.get("statut") == "promise" and jour(d["reponse"])) or \
                    (d.get("envoi") and jour(d["envoi"]))
                if not base:
                    continue
                depuis = base
                due = jours_ouvrables_apres(base, jours)
                raison = "sans réponse depuis le %s (%d jours ouvrables le %s)" % (base, jours, due)
        except (KeyError, ValueError):
            continue
        if "relanc" in quoi.lower() and suivi.get("quand"):
            try:
                due = jour(suivi["quand"])
                raison += " ; relance prévue au suivi pour le %s" % due
            except ValueError:
                pass
        (dues if due <= auj else avenir).append((due, d, raison))
    dues.sort(key=lambda t: (t[0], t[1].get("id") or 0))
    avenir.sort(key=lambda t: (t[0], t[1].get("id") or 0))
    return dues, avenir, ecartees


def cmd_relances(a, sv):
    e = etat(sv)
    dues, avenir, ecartees = relances_dues(en_service(e), e.get("aujourdhui") or "", a.jours)
    if a.projet:
        garde = lambda t: str(t[1].get("projet") or "").startswith(a.projet) or a.projet.lower() in str(t[1].get("projet") or "").lower()
        dues, avenir, ecartees = [t for t in dues if garde(t)], [t for t in avenir if garde(t)], [t for t in ecartees if garde(t)]

    def ligne(t, marge):
        due, d, raison = t
        print("%snº %-4s %s  %-28s %-26s %s" % (marge, d.get("id"), str(d.get("projet"))[:3], str(d.get("fournisseur"))[:28],
                                               str(d.get("volet"))[:26], d.get("courriel") or "(sans courriel)"))
        print("%s        envoyée le %s · %d relance(s) · %s%s" % (marge, d.get("envoi"), len(d.get("relances") or []), raison,
                                                                 "" if due is None or t in dues else " — due le %s" % due))
    print("Relances après %d jours ouvrables sans réponse — aujourd'hui %s" % (a.jours, e.get("aujourdhui")))
    print("\nDUES (%d) :" % len(dues))
    for t in dues:
        ligne(t, "  ")
    print("\nÀ VENIR (%d) :" % len(avenir))
    for t in avenir[:30]:
        ligne(t, "  ")
    if ecartees:
        print("\nÉCARTÉES (%d) : « ne pas relancer » au suivi" % len(ecartees))
        for _, d, quoi in ecartees:
            print("  nº %-4s %s  %s — %s" % (d.get("id"), str(d.get("projet"))[:3], d.get("fournisseur"), quoi[:90]))
    print("\nLe geste : la relance se prépare en BROUILLON dans la boîte d'origine, en réponse au courriel d'origine "
          "(remettre le destinataire : répondre à un message des Éléments envoyés s'adresse à soi-même), et la personne "
          "dont c'est la boîte l'envoie (règle 1) ; une fois envoyée, modifier ID --relance AAAA-MM-JJ:note --piece "
          "\"Relance du …=<le .msg rangé>\" --suivi \"… ; sans nouvelles, relancer le …\" --suivi-quand AAAA-MM-JJ --ecrire.")


def montrer(x, marge="  "):
    d = x
    etat_txt = STATUTS.get(d.get("statut"), d.get("statut"))
    print("%snº %-4s %-11s %-28s %s" % (marge, x.get("id"), etat_txt, (d.get("volet") or "")[:28], d.get("fournisseur")))
    bouts = []
    if d.get("envoi"):
        bouts.append("envoyée le %s" % d["envoi"])
    if d.get("relances"):
        bouts.append("relancée le %s" % d["relances"][-1]["date"])
    if d.get("promisePour"):
        bouts.append("promise pour le %s" % d["promisePour"])
    if d.get("reponse"):
        bouts.append("réponse le %s" % d["reponse"])
    if d.get("numero"):
        bouts.append("nº %s" % d["numero"])
    if d.get("montant"):
        bouts.append("%s avant taxes" % dollars(d["montant"]))
    # La commande, comme la page : la date et le nom ; un nom sans date le dit.
    if d.get("commande"):
        bouts.append("commandée le %s%s" % (d["commande"], " par %s" % d["commandePar"] if d.get("commandePar") else ""))
    elif d.get("commandePar"):
        bouts.append("commandée par %s, date ?" % d["commandePar"])
    # Une Retenue commandée par écrit : sa validité ne compte plus.
    if d.get("validite") and not (d.get("statut") == "retenue" and d.get("commande")):
        bouts.append("valide jusqu'au %s" % d["validite"])
    if bouts:
        print("%s         %s" % (marge, " · ".join(bouts)))
    contact = " · ".join(v for v in (d.get("contact"), d.get("telephone"), d.get("courriel")) if v)
    if contact:
        print("%s         %s" % (marge, contact))
    su = d.get("suivi") or {}
    if su.get("quoi"):
        print("%s         → %s%s" % (marge, su["quoi"], (" (%s)" % su["qui"]) if su.get("qui") else ""))


def fournisseurs_voisins(carnet, nom, courriel, telephone):
    """(la fiche du même nom, ou None ; les fiches qui lui ressemblent, avec la raison)."""
    k = plie(nom)
    mots = {m for m in k.split() if len(m) > 2 and m not in MOTS_VIDES}
    exacte, voisins = None, []
    tel = chiffres(telephone)
    for f in carnet:
        if plie(f.get("entreprise")) == k:
            exacte = f
            continue
        raison = None
        for c in f.get("contacts") or []:
            if courriel and (c.get("courriel") or "").strip().lower() == courriel.strip().lower():
                raison = "même courriel"
            elif len(tel) >= 7 and tel in chiffres(c.get("telephone")):
                raison = "même téléphone"
        autres = {m for m in plie(f.get("entreprise")).split() if len(m) > 2 and m not in MOTS_VIDES}
        if not raison and mots & autres:
            raison = "nom voisin (%s)" % ", ".join(sorted(mots & autres))
        if raison:
            voisins.append((f, raison))
    return exacte, voisins


# ------------------------------------------------------------------ les pièces dans la base
def cle_piece(chemin):
    """La clé d'un chemin parmi les pièces de la base (cleDe de pieces.js) : en NFC et en minuscules — les chemins
    Windows ignorent la casse, et un même nom arrive composé ou décomposé.
    """
    return unicodedata.normalize("NFC", chemin or "").lower()


def sorte_piece(chemin):
    """Ce qu'est le chemin d'une pièce : « web » (une adresse https://), « base » (« Base\\… » : jointe depuis la
    page, elle n'existe que dans la base), « vide », sinon « disque » — un chemin dans le dossier partagé.
    """
    c = (chemin or "").strip()
    if not c:
        return "vide"
    if re.match(r"(?i)^https?://", c):
        return "web"
    if re.match(r"(?i)^%s\\" % RACINE_BASE, c):
        return "base"
    return "disque"


def fichier_local(chemin):
    """Le fichier d'une pièce sur ce poste, dans le dossier partagé ; None si le chemin en sortirait.

    ⚠️ Sous <Partage>, un chemin passe vite 260 caractères, et Windows répond alors « introuvable » sans rien dire
    : le préfixe \\\\?\\ lève la limite, comme piece_existe() de compta_base.py.
    """
    racine = os.path.abspath(GENERAL)
    p = os.path.abspath(os.path.join(racine, chemin))
    if not os.path.normcase(p).startswith(os.path.normcase(racine).rstrip("\\") + "\\"):
        return None
    if os.name == "nt" and re.match(r"^[A-Za-z]:\\", p):
        p = "\\\\?\\" + p
    return p


def taille(n):
    """Des octets, lisibles : « 812 octets », « 37 Ko », « 2,4 Mo » (comme tailleLisible de pieces.js)."""
    n = int(n or 0)
    if n < 1024:
        return "%d octets" % n
    if n < 1048576:
        return "%d Ko" % max(1, int(round(n / 1024.0)))
    return "{:,.1f} Mo".format(n / 1048576.0).replace(",", " ").replace(".", ",")


def empreinte_fichier(p):
    """Le sha256 d'un fichier, lu par blocs d'un Mo."""
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for bloc in iter(lambda: fh.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def demandes_supprimees(sv, en_service):
    """Les demandes supprimées — elles sortent des listes, et se restaurent. L'état de la page ne les rend pas
    (/demandes/api/etat : celles en service seulement) ; le journal les garde : la dernière ligne d'une demande
    supprimée est sa « suppression », dont « avant » est la demande telle qu'elle était (une demande supprimée ne se
    modifie plus). Rend (demandes, avis) ; l'avis dit si le journal lu peut en cacher (JOURNAL_MAX lignes au plus).
    """
    code, rep = sv.appel("GET", "/demandes/api/journal?objet=demande&limite=%d" % JOURNAL_MAX)
    if code != 200 or not isinstance(rep, dict) or not isinstance(rep.get("journal"), list):
        return [], "journal illisible (%s) : les demandes supprimées ne sont pas comptées" % code
    vues, supprimees = set(), []
    for j in rep["journal"]:  # le plus récent d'abord : la première ligne d'une demande dit où elle en est
        i = j.get("objetId") if isinstance(j, dict) else None
        if i is None or i in vues:
            continue
        vues.add(i)
        if j.get("action") == "suppression" and i not in en_service and isinstance(j.get("avant"), dict):
            supprimees.append(dict(j["avant"], id=i, supprime=j.get("quand") or True))
    avis = ""
    if len(rep["journal"]) >= JOURNAL_MAX:
        avis = ("le journal lu remonte au %s (%d lignes, le plus qu'il rende) : une demande supprimée avant ce jour "
                "n'est pas vue" % (str(rep["journal"][-1].get("quand") or "?")[:10], JOURNAL_MAX))
    return supprimees, avis


def pieces_de_la_base(sv):
    """GET /demandes/api/pieces → ({clé du chemin: pièce}, octets permis par pièce, {utilise, max}). Chaque pièce
    porte l'empreinte (sha256) de son contenu : un fichier du poste déjà dans la base ne repart pas.
    """
    code, rep = sv.appel("GET", ROUTE_PIECES)
    if code == 404:
        sys.exit("Ce serveur ne garde pas les pièces (404 sur %s) : pieces.js n'y est pas encore déployé, "
                 "ou --url se trompe de serveur." % ROUTE_PIECES)
    if code != 200 or not isinstance(rep, dict) or not isinstance(rep.get("pieces"), list):
        sys.exit("Pièces de la base illisibles (%s) : %s" % (code, str(rep)[:300]))
    en_base = {cle_piece(p["chemin"]): p for p in rep["pieces"] if isinstance(p, dict) and p.get("chemin")}
    maxi = rep.get("maxFichier")
    maxi = maxi if isinstance(maxi, int) and not isinstance(maxi, bool) and maxi > 0 else PIECE_MAX
    return en_base, maxi, rep.get("espace") if isinstance(rep.get("espace"), dict) else {}


def examiner(chemin, en_base, maxi):
    """Où en est une pièce dans le dossier partagé, par rapport à la base → {chemin, etat, taille, local, empreinte, raison}.
    etat : « nouvelle » (la base n'a pas ce chemin), « changee » (elle l'a, avec un autre contenu), « deja » (le même
    contenu), « introuvable » (pas sur ce poste), « vide », « trop_gros » (plus que le serveur n'en prend), « hors »
    (le chemin sortirait du dossier partagé).

    Le fichier n'est lu que s'il le faut — quand la base a ce chemin, de la même taille : un fichier « en ligne
    seulement » de OneDrive se télécharge à la lecture.
    """
    x = {"chemin": chemin, "etat": "", "taille": 0, "local": fichier_local(chemin), "empreinte": None, "raison": "",
         "maxi": maxi}
    if x["local"] is None:
        x["etat"] = "hors"
        return x
    try:
        st = os.stat(x["local"])
    except OSError:
        st = None
    if st is None or not stat.S_ISREG(st.st_mode):
        x["etat"] = "introuvable"
        return x
    x["taille"] = st.st_size
    b = en_base.get(cle_piece(chemin))
    if not x["taille"]:
        x["etat"] = "vide"
    elif x["taille"] > maxi:
        x["etat"], x["raison"] = "trop_gros", "%s ; %s au plus par pièce" % (taille(x["taille"]), taille(maxi))
    elif b is None:
        x["etat"] = "nouvelle"
    elif b.get("taille") != x["taille"]:
        x["etat"] = "conflit" if plus_recente_en_base(b, st.st_mtime) else "changee"
    else:
        try:
            x["empreinte"] = empreinte_fichier(x["local"])
        except OSError as e:
            x["etat"], x["raison"] = "introuvable", "illisible : %s" % (e.strerror or e)
            return x
        x["etat"] = "deja" if x["empreinte"] == b.get("empreinte") else ("conflit" if plus_recente_en_base(b, st.st_mtime) else "changee")
    return x


def plus_recente_en_base(b, mtime):
    """La version de la base est-elle plus récente que le fichier de ce poste — jointe depuis la page, par exemple ?
    Alors elle n'est pas écrasée : « conflit », à trancher, jamais remplacée sans le dire.
    """
    try:
        ajoute = datetime.datetime.fromisoformat(str((b or {}).get("ajoute") or "").replace("Z", "+00:00"))
    except ValueError:
        return False
    return ajoute.timestamp() > mtime


def dire_refus(code, rep):
    """Un refus du serveur, ou une connexion perdue, en une ligne : « 415 : Ce fichier est un programme… »."""
    texte = rep if isinstance(rep, str) else json.dumps(rep, ensure_ascii=False)
    texte = " ".join(texte.split())[:300].rstrip(".")
    return texte if code is None else "%s : %s" % (code, texte or "(corps vide)")


def envoyer_piece(sv, x):
    """Envoie la pièce examinée `x` (« nouvelle » ou « changee ») : le fichier, tel quel, sous son chemin.

    Le serveur occupé (503 : deux envois à la fois au plus) ou une connexion perdue : nouvel essai dans
    PAUSE_PIECE secondes, ESSAIS_PIECE fois au plus — le même contenu sous le même chemin ne s'écrit jamais deux
    fois. Rend `x`, son état devenu « envoyee », « remplacee » (une nouvelle version : l'ancienne reste 30 jours
    dans la base), « deja », « refusee » ou « echec » ; « code » et « raison » disent un refus, « arret » qu'il
    vaudrait pour toutes les pièces (ARRETS). L'empreinte que le serveur rend doit être celle des octets envoyés.
    """
    try:
        with open(x["local"], "rb") as fh:
            octets = fh.read()
    except OSError as e:
        x["etat"], x["raison"] = "introuvable", "illisible : %s" % (e.strerror or e)
        return x
    x["taille"], x["empreinte"] = len(octets), hashlib.sha256(octets).hexdigest()
    route = "%s?chemin=%s" % (ROUTE_PIECES, urllib.parse.quote(x["chemin"], safe=""))
    for essai in range(1, ESSAIS_PIECE + 1):
        code, rep = sv.envoyer(route, octets)
        if code in (None, 503) and essai < ESSAIS_PIECE:
            print("  … %s — nouvel essai dans %d s" % (dire_refus(code, rep), PAUSE_PIECE))
            sys.stdout.flush()
            time.sleep(PAUSE_PIECE)
            continue
        break
    x["code"] = code
    p = rep.get("piece") if isinstance(rep, dict) else None
    if code in (200, 201) and isinstance(p, dict):
        if p.get("empreinte") != x["empreinte"]:
            x["etat"], x["raison"] = "echec", "le serveur rend une autre empreinte que celle du fichier : à vérifier"
        else:
            x["etat"] = "deja" if rep.get("deja") else "remplacee" if rep.get("remplace") else "envoyee"
        return x
    x["etat"] = "echec" if code is None else "refusee"
    x["raison"] = dire_refus(code, rep)
    x["arret"] = code in ARRETS
    return x


def dire_piece(x):
    """Ce qu'il en est d'une pièce, en clair, pour sa ligne."""
    t = taille(x.get("taille"))
    return {
        "envoyee": "envoyée dans la base (%s)" % t,
        "remplacee": "envoyée dans la base, nouvelle version (%s) ; l'ancienne y reste 30 jours" % t,
        "deja": "déjà dans la base",
        "nouvelle": "à envoyer (%s)" % t,
        "changee": "à envoyer, nouvelle version (%s)" % t,
        "introuvable": "introuvable sur ce poste%s, pas envoyée" % (" (%s)" % x["raison"] if x.get("raison") else ""),
        "vide": "fichier vide, pas envoyée",
        "trop_gros": "trop grosse pour la base (%s ; %s au plus), pas envoyée" % (t, taille(x.get("maxi"))),
        "hors": "hors du dossier partagé, pas envoyée",
        "refusee": "REFUSÉE par le serveur (%s)" % x.get("raison"),
        "echec": "PAS ENVOYÉE (%s)" % x.get("raison"),
        "web": "adresse web, rien à envoyer",
        "base": "jointe depuis la page, elle n'existe que dans la base",
        "conflit": "la base a une version PLUS RÉCENTE que ce poste (jointe depuis la page ?) : pas envoyée, à trancher",
    }.get(x["etat"], x["etat"])


def ranger_pieces(sv, pieces, ecrite="La demande est écrite"):
    """Après une écriture réussie : les pièces des demandes écrites qui sont sur ce poste et qui manquent à la base y
    partent, chaque chemin une fois. Une ligne par pièce. Un échec ne défait pas ce qui est écrit : il est dit, avec
    le rattrapage (`pieces --ecrire`). Ne lève jamais, sauf Ctrl+C.
    """
    chemins, vus = [], set()
    for p in pieces or []:
        c = ((p or {}).get("chemin") or "").strip()
        if c and cle_piece(c) not in vus:
            vus.add(cle_piece(c))
            chemins.append(c)
    if not chemins:
        return
    print()
    restent = [c for c in chemins if sorte_piece(c) == "disque"]  # les fichiers qui manquent encore à la base
    try:
        en_base, maxi, _ = pieces_de_la_base(sv)
        arret = None
        for c in chemins:
            s = sorte_piece(c)
            if s != "disque":
                x = {"chemin": c, "etat": s}
            else:
                x = examiner(c, en_base, maxi)
                if x["etat"] in ("nouvelle", "changee"):
                    if arret:
                        x["etat"], x["raison"] = "echec", "pas tentée, après : %s" % arret
                    else:
                        x = envoyer_piece(sv, x)
                        if x.get("arret"):
                            arret = x["raison"]
            print("  Pièce       : %s — %s" % (dire_piece(x), c))
            if x["etat"] == "conflit":
                print("                la version de la base est gardée ; pour garder plutôt le fichier de ce poste, "
                      "le joindre depuis la page (le trombone de la pièce) : elle demande de confirmer.")
            if x["etat"] in RANGEES and c in restent:
                restent.remove(c)
    except (Exception, SystemExit) as e:
        print("  ⚠️  Pièces : arrêt — %s" % (e.code if isinstance(e, SystemExit) else e))
    if restent:
        print("  ⚠️  %s, mais %d pièce(s) ne sont pas dans la base. Pour rattraper, la cause réglée : "
              "demandes_base.py pieces --ecrire" % (ecrite, len(restent)))


# ------------------------------------------------------------------ les commandes
def cmd_liste(a, sv):
    e = etat(sv)
    ds = (e.get("demandes") or []) if a.supprimees else en_service(e)
    if a.soumission:
        ds = [x for x in ds if x.get("soumission") == a.soumission]
    if a.projet:
        cle = plie(a.projet)
        ds = [x for x in ds if cle in plie(x.get("projet")) or cle == str(x.get("soumission") or "")]
    if not ds:
        print("  Aucune demande%s." % (" pour ce projet" if (a.projet or a.soumission) else ""))
        return
    projets = {}
    for x in ds:
        projets.setdefault((x.get("projet") or "(sans projet)", x.get("soumission")), []).append(x)
    ordre = list(STATUTS)
    for (projet, n), liste in sorted(projets.items(), key=lambda t: t[0][0]):
        print("\n%s%s" % (projet, ("   (soumission nº %s)" % n) if n else ""))
        for x in sorted(liste, key=lambda y: (y.get("section") or "", y.get("volet") or "",
                                              ordre.index(y["statut"]) if y.get("statut") in ordre else 9)):
            montrer(x)
    print("\n  %d demande(s)." % len(ds))


def cmd_voir(a, sv):
    """Une demande en entier, par son numéro. N'écrit rien."""
    x = next((d for d in (etat(sv).get("demandes") or []) if str(d.get("id")) == str(a.id)), None)
    if not x:
        sys.exit("  Aucune demande nº %s." % a.id)
    print("\n%s%s" % (x.get("projet") or "(sans projet)",
                      ("   (soumission nº %s, ligne %s)" % (x.get("soumission"), x.get("ligne") or "—"))
                      if x.get("soumission") else ""))
    if x.get("supprime"):
        print("  ⚠️  supprimée le %s" % x["supprime"])
    montrer(x)
    for cle, titre in (("section", "Section"), ("reponseNote", "Réponse"), ("aVerifier", "À vérifier"),
                       ("exclusions", "Exclusions"), ("conditions", "Conditions"), ("notes", "Notes")):
        if x.get(cle):
            print("  %-12s %s" % (titre + " :", x[cle]))
    for r in x.get("relances") or []:
        print("  Relance :    %s — %s" % (r.get("date"), r.get("note") or ""))
    for p in x.get("pieces") or []:
        print("  Pièce :      %s = %s" % (p.get("libelle"), p.get("chemin")))


def cmd_carnet(a, sv):
    fs = etat(sv).get("fournisseurs") or []
    if a.cherche:
        k = plie(a.cherche)
        fs = [f for f in fs if k in plie(json.dumps(f, ensure_ascii=False))]
    for f in sorted(fs, key=lambda y: plie(y.get("entreprise"))):
        print("  nº %-4s %s — %s%s" % (f.get("id"), f.get("entreprise"), ", ".join(f.get("volets") or []) or "—",
                                      "" if f.get("actif", True) else "  (inactif)"))
        for c in f.get("contacts") or []:
            print("           %s" % " · ".join(v for v in (c.get("nom"), c.get("role"), c.get("telephone"),
                                                           c.get("courriel")) if v))
    print("\n  %d fournisseur(s)." % len(fs))


def ligne_de(sv, soumission, code):
    """« 4.A » → l'identifiant de la ligne dans la soumission ; un identifiant (l_…) passe tel quel."""
    if not code:
        return None
    if re.fullmatch(r"l_[\w-]+", code):
        return code
    if not soumission:
        sys.exit("--ligne demande --soumission.")
    doc = sv.lire(soumission).get("doc") or {}
    for s in doc.get("sections") or []:
        for l in s.get("lignes") or []:
            if plie(l.get("code")) == plie(code):
                return l.get("id")
    sys.exit("La ligne %s n'existe pas dans la soumission nº %s." % (code, soumission))


def cmd_ajouter(a, sv):
    e = etat(sv)
    projet = (a.projet or "").strip()
    if a.soumission and not projet:
        # Le libellé des demandes déjà inscrites sur cette soumission, pour qu'elles se rangent ensemble ; sinon celui
        # que la page tire de la soumission.
        projet = next((x.get("projet") for x in en_service(e) if x.get("soumission") == a.soumission
                       and x.get("projet")), "")
        s = next((s for s in e.get("soumissions") or [] if s.get("id") == a.soumission), None)
        if not projet and s:
            projet = libelle_projet(s)
    if not projet and not a.soumission:
        sys.exit("Il faut --soumission N, ou --projet « 101 — client — adresse ».")
    exacte, voisins = fournisseurs_voisins(e.get("fournisseurs") or [], a.fournisseur, a.courriel, a.telephone)
    if not exacte and voisins and not a.nouveau_fournisseur:
        print("  « %s » n'est pas au carnet, mais ces fiches lui ressemblent :" % a.fournisseur)
        for f, raison in voisins:
            print("    nº %s  %s — %s" % (f.get("id"), f.get("entreprise"), raison))
        sys.exit("Rien d'écrit. Écrire le nom du carnet, ou --nouveau-fournisseur si c'est une autre entreprise.")
    nom = exacte.get("entreprise") if exacte else a.fournisseur.strip()
    statut = a.statut or ("envoyee" if a.envoi else "redigee")
    envoi = lire_date(a.envoi, "Envoyée le")
    if statut != "redigee" and not envoi:
        sys.exit("Une demande %s a une date d'envoi : --envoi AAAA-MM-JJ." % STATUTS[statut].lower())
    d = {
        "soumission": a.soumission, "projet": projet, "volet": a.volet.strip(), "section": lire_section(a.section),
        "ligne": ligne_de(sv, a.soumission, a.ligne), "fournisseurId": None, "fournisseur": nom,
        "contact": ", ".join(v for v in (a.contact, a.role) if v), "telephone": a.telephone or "",
        "courriel": a.courriel or "", "statut": statut, "envoi": envoi, "relances": [],
        "promisePour": lire_date(a.promise_pour, "Promise pour le"), "reponse": None, "reponseNote": "",
        "numero": "", "montant": None, "tps": None, "tvq": None, "total": None, "validite": None, "parties": [],
        "conditions": "", "exclusions": "", "aVerifier": "", "notes": a.note or "",
        "pieces": [lire_piece(p, not a.sans_verifier) for p in a.piece or []],
        "suivi": {"quoi": a.suivi or "", "qui": a.suivi_qui or "", "quand": lire_date(a.suivi_quand, "Quand")},
    }
    deja = [x for x in en_service(e) if cle_doublon(x) == cle_doublon(d)]
    if deja:
        print("  Déjà inscrite — même projet, même fournisseur, même corps de métier :")
        montrer(deja[0])
        sys.exit("Rien d'écrit. Pour la compléter : demandes_base.py modifier %s …" % deja[0].get("id"))
    f = {"entreprise": nom, "volets": [d["volet"]], "contacts": [], "notes": a.carnet_note or "", "actif": True}
    if a.contact or a.role or a.telephone or a.courriel:
        f["contacts"].append({"nom": a.contact or "", "role": a.role or "", "telephone": a.telephone or "",
                              "courriel": a.courriel or ""})
    lot = {"fournisseurs": [f], "demandes": [d]}

    print("  Projet      : %s%s" % (projet, ("  (soumission nº %s)" % a.soumission) if a.soumission else ""))
    print("  Demande     : %s — %s, section %s%s" % (d["volet"], nom, d["section"] or "(aucune)",
                                                    (", ligne %s" % a.ligne) if a.ligne else ""))
    print("  État        : %s%s" % (STATUTS[statut], (", envoyée le %s" % envoi) if envoi else ""))
    if d["contact"] or d["telephone"] or d["courriel"]:
        print("  Contact     : %s" % " · ".join(v for v in (d["contact"], d["telephone"], d["courriel"]) if v))
    for p in d["pieces"]:
        print("  Pièce       : %s — %s" % (p["libelle"] or "(sans libellé)", p["chemin"]))
    if d["notes"]:
        print("  Notes       : %s" % d["notes"])
    if d["suivi"]["quoi"]:
        print("  Prochaine   : %s%s" % (d["suivi"]["quoi"], (" (%s)" % d["suivi"]["qui"]) if d["suivi"]["qui"] else ""))
    print("  Carnet      : %s" % ("fiche nº %s, complétée au besoin" % exacte.get("id") if exacte
                                  else "NOUVELLE fiche « %s »" % nom))

    code, rep = sv.appel("POST", "/demandes/api/import?simulation=1", lot)
    if code != 200:
        sys.exit("Simulation refusée (%s) : %s" % (code, rep))
    bilan(rep)
    if rep.get("erreurs") or (rep.get("demandes") or {}).get("ajoutees") != 1:
        sys.exit("Rien d'écrit : la simulation doit ajouter une demande, sans erreur.")
    if not a.ecrire:
        print("\n  SIMULATION — rien n'est écrit. Relancer avec --ecrire.")
        return
    code, rep = sv.appel("POST", "/demandes/api/import", lot)
    if code != 200 or rep.get("erreurs") or (rep.get("demandes") or {}).get("ajoutees") != 1:
        sys.exit("Écriture refusée (%s) : %s" % (code, rep))
    x = next((x for x in en_service(etat(sv)) if cle_doublon(x) == cle_doublon(d)), None)
    if not x:
        sys.exit("Écrite, mais introuvable à la relecture : vérifier dans la page.")
    print("\n  ÉCRITE — relue dans la base :")
    montrer(x)
    ranger_pieces(sv, x.get("pieces"))


def bilan(rep):
    f, d = rep.get("fournisseurs") or {}, rep.get("demandes") or {}
    print("  Serveur     : %s demande(s) ajoutée(s), %s en double ; carnet : %s ajouté(s), %s complété(s), "
          "%s inchangé(s)%s" % (d.get("ajoutees"), d.get("doublons"), f.get("ajoutes"), f.get("completes"),
                                f.get("inchanges"), " (simulation)" if rep.get("simulation") else ""))
    for err in rep.get("erreurs") or []:
        print("  ERREUR      : %s %s — %s" % (err.get("quoi"), err.get("index"), err.get("raison")))


def cmd_modifier(a, sv):
    x = next((x for x in etat(sv).get("demandes") or [] if x.get("id") == a.id), None)
    if not x:
        sys.exit("La demande nº %s n'existe pas." % a.id)
    if x.get("supprime"):
        sys.exit("La demande nº %s est supprimée : la restaurer d'abord, dans la page." % a.id)
    avant = canon(x)
    d = json.loads(json.dumps(avant))
    if a.soumission is not None:
        if a.soumission and not (sv.lire(a.soumission) or {}).get("doc"):
            sys.exit("La soumission nº %s est introuvable." % a.soumission)
        d["soumission"] = a.soumission or None
        if a.ligne is None and avant.get("soumission") != d["soumission"]:
            d["ligne"] = None  # une ligne de l'ancienne soumission n'existe pas dans la nouvelle
    if a.statut:
        d["statut"] = a.statut
    for k, v in (("envoi", a.envoi), ("promisePour", a.promise_pour), ("reponse", a.reponse),
                 ("validite", a.validite), ("commande", a.commande_le)):
        if v is not None:
            d[k] = lire_date(v, k)
    for k, v in (("montant", a.montant), ("tps", a.tps), ("tvq", a.tvq), ("total", a.total)):
        if v is not None:
            d[k] = lire_montant(v, k)
    for k, v in (("numero", a.numero), ("reponseNote", a.reponse_note), ("contact", a.contact),
                 ("telephone", a.telephone), ("courriel", a.courriel), ("volet", a.volet)):
        if v is not None:
            d[k] = v.strip()
    if a.commande_par is not None:
        # Vide, None et non « » : c'est la forme du serveur ; une demande sans nom resterait sinon « changée ».
        d["commandePar"] = a.commande_par.strip() or None
    if a.section is not None:
        d["section"] = lire_section(a.section)
    if a.ligne is not None:
        d["ligne"] = ligne_de(sv, d.get("soumission"), a.ligne) if a.ligne else None
    for r in a.relance or []:
        date, _, note = r.partition(":")
        date = lire_date(date, "Relance")
        if not any(y["date"] == date for y in d["relances"]):
            d["relances"].append({"date": date, "note": note.strip()})
    d["relances"].sort(key=lambda y: y["date"])
    for p in a.piece or []:
        piece = lire_piece(p, not a.sans_verifier)
        if not any(y["chemin"] == piece["chemin"] for y in d["pieces"]):
            d["pieces"].append(piece)
    if a.partie and a.remplacer:
        d["parties"] = []
    for t in a.partie or []:
        libelle, _, m = t.rpartition("=")
        if not libelle.strip():
            sys.exit("--partie : « libellé=montant » attendu, pas %r." % t)
        partie = {"partie": libelle.strip(), "description": "", "montant": lire_montant(m, "Montant de la partie")}
        if not any(plie(y["partie"]) == plie(partie["partie"]) for y in d["parties"]):
            d["parties"].append(partie)
    for k, v in (("notes", a.note), ("conditions", a.conditions), ("exclusions", a.exclusions),
                 ("aVerifier", a.a_verifier)):
        if v:
            d[k] = v.strip() if a.remplacer or not d[k] else (d[k] + "\n" + v).strip()
    if a.suivi is not None:
        d["suivi"]["quoi"] = a.suivi.strip()
    if a.suivi_qui is not None:
        d["suivi"]["qui"] = a.suivi_qui.strip()
    if a.suivi_quand is not None:
        d["suivi"]["quand"] = lire_date(a.suivi_quand, "Quand")

    changes = [k for k in CHAMPS if stable(avant[k]) != stable(d[k])]
    montrer(x)
    if not changes:
        print("\n  Rien à changer.")
        return
    print("\n  Ce qui change (révision %s) :" % x.get("rev"))
    for k in changes:
        print("    %-12s %s\n    %-12s → %s" % (k, stable(avant[k]), "", stable(d[k])))
    if not a.ecrire:
        print("\n  SIMULATION — rien n'est écrit. Relancer avec --ecrire.")
        return
    code, rep = sv.appel("PUT", "/demandes/api/demandes/%d" % a.id, {"demande": d, "rev": x.get("rev")})
    if code == 409:
        sys.exit("Refusée (409) : la demande a changé dans la page depuis la lecture. Relancer la commande, "
                 "qui repartira de la version enregistrée. Rien d'écrit.")
    if code != 200:
        sys.exit("Écriture refusée (%s) : %s" % (code, rep))
    y = rep.get("demande") or rep
    print("\n  ÉCRITE — révision %s :" % y.get("rev"))
    montrer(y)
    ranger_pieces(sv, y.get("pieces"))


def cmd_lot(a, sv):
    """Plusieurs demandes d'un coup, depuis un fichier JSON : {"soumission": N, "projet": "…" (facultatif),
    "demandes": [{fournisseur, volet, section, ligne (le CODE, ex. 7.1), contact, telephone, courriel, statut, envoi,
    relances, promisePour, reponse, reponseNote, numero, montant, tps, tvq, total, validite, commande, commandePar,
    parties, conditions, exclusions, aVerifier, notes, pieces, suivi, nouveau_fournisseur, carnet: {contacts, notes}}]}.
    Les mêmes contrôles qu'`ajouter`, puis l'import du serveur : simulé d'abord, écrit avec --ecrire."""
    if sb.expose(a.fichier):
        sys.exit("Le fichier du lot porte des noms et des montants : le garder hors OneDrive (dossier temporaire).")
    lot = json.load(open(a.fichier, encoding="utf-8"))
    e = etat(sv)
    n = lot.get("soumission")
    projet = (lot.get("projet") or "").strip()
    if n and not projet:
        projet = next((x.get("projet") for x in en_service(e) if x.get("soumission") == n and x.get("projet")), "")
        if not projet:
            projet = libelle_projet(dict(sv.lire(n).get("doc") or {}, id=n))
    if not n and not projet:
        sys.exit("Le lot n'a ni « soumission » ni « projet ».")
    doc = (sv.lire(n).get("doc") or {}) if n else {}
    codes = {plie(l.get("code")): l.get("id") for s in doc.get("sections") or [] for l in s.get("lignes") or []}
    carnet = e.get("fournisseurs") or []
    deja = {cle_doublon(x): x for x in en_service(e)}
    demandes, fournisseurs, refus = [], {}, []
    for i, x in enumerate(lot.get("demandes") or []):
        nom = (x.get("fournisseur") or "").strip()
        titre = "%d. %s — %s" % (i + 1, nom or "?", x.get("volet") or "?")
        if not nom or not (x.get("volet") or "").strip():
            refus.append(titre + " : fournisseur ou corps de métier manquant")
            continue
        # Le carnet d'abord ; puis les fiches que ce lot crée déjà ; sinon, deux noms voisins (au carnet ou dans le
        # même lot) feraient deux fiches de la même entreprise.
        exacte = next((f for f in carnet if plie(f.get("entreprise")) == plie(nom)), None)
        du_lot = None if exacte else fournisseurs.get(plie(nom))
        if exacte:
            nom = exacte["entreprise"]
        elif du_lot:
            nom = du_lot["entreprise"]
        else:
            _, voisins = fournisseurs_voisins(carnet + list(fournisseurs.values()), nom, x.get("courriel"),
                                              x.get("telephone"))
            if voisins and not x.get("nouveau_fournisseur"):
                refus.append(titre + " : pas au carnet, mais voisin de " + ", ".join(
                    "%s %s (%s)" % ("nº %s" % f["id"] if f.get("id") else "(fiche de ce lot)", f["entreprise"], r)
                    for f, r in voisins))
                continue
        ligne = None
        if x.get("ligne"):
            ligne = codes.get(plie(x["ligne"]))
            if not ligne:
                refus.append(titre + " : la ligne %s n'existe pas dans la soumission nº %s" % (x["ligne"], n))
                continue
        statut = x.get("statut") or ("envoyee" if x.get("envoi") else "redigee")
        if statut not in STATUTS:
            refus.append(titre + " : état inconnu %r" % statut)
            continue
        su = x.get("suivi") or {}
        d = {
            "soumission": n, "projet": projet, "volet": x["volet"].strip(), "section": lire_section(x.get("section")),
            "ligne": ligne, "fournisseurId": None, "fournisseur": nom, "contact": x.get("contact") or "",
            "telephone": x.get("telephone") or "", "courriel": x.get("courriel") or "", "statut": statut,
            "envoi": lire_date(x.get("envoi"), "envoi"),
            "relances": sorted(({"date": lire_date(r.get("date"), "relance"), "note": r.get("note") or ""}
                                for r in x.get("relances") or [] if r.get("date")), key=lambda r: r["date"]),
            "promisePour": lire_date(x.get("promisePour"), "promisePour"), "reponse": lire_date(x.get("reponse"), "reponse"),
            "reponseNote": x.get("reponseNote") or "", "numero": x.get("numero") or "",
            "montant": lire_montant(x.get("montant"), "montant"), "tps": lire_montant(x.get("tps"), "tps"),
            "tvq": lire_montant(x.get("tvq"), "tvq"), "total": lire_montant(x.get("total"), "total"),
            "validite": lire_date(x.get("validite"), "validite"), "commande": lire_date(x.get("commande"), "commande"),
            "commandePar": (x.get("commandePar") or "").strip() or None,
            "parties": [{"partie": p.get("partie") or "", "description": p.get("description") or "",
                         "montant": lire_montant(p.get("montant"), "partie")} for p in x.get("parties") or []
                        if p.get("partie") or p.get("description") or p.get("montant")],
            "conditions": x.get("conditions") or "", "exclusions": x.get("exclusions") or "",
            "aVerifier": x.get("aVerifier") or "", "notes": x.get("notes") or "",
            "pieces": [{"libelle": p.get("libelle") or "", "chemin": chemin_piece(p.get("chemin"), not a.sans_verifier)}
                       for p in x.get("pieces") or [] if p.get("chemin")],
            "suivi": {"quoi": su.get("quoi") or "", "qui": su.get("qui") or "", "quand": lire_date(su.get("quand"), "quand")},
        }
        if cle_doublon(d) in deja:
            refus.append(titre + " : déjà inscrite (nº %s) — `modifier` pour la compléter" % deja[cle_doublon(d)]["id"])
            continue
        deja[cle_doublon(d)] = d
        demandes.append(d)
        f = fournisseurs.setdefault(plie(nom), {"entreprise": nom, "volets": [], "contacts": [], "notes": "", "actif": True})
        if d["volet"] not in f["volets"]:
            f["volets"].append(d["volet"])
        cs = (x.get("carnet") or {}).get("contacts") or ([{"nom": x.get("contact") or "", "telephone": x.get("telephone") or "",
                                                            "courriel": x.get("courriel") or ""}] if not exacte else [])
        for c in cs:
            c = {k: (c.get(k) or "") for k in ("nom", "role", "telephone", "courriel")}
            if any(c.values()) and c not in f["contacts"]:
                f["contacts"].append(c)
        f["notes"] = f["notes"] or (x.get("carnet") or {}).get("notes") or ""
        print("  %-3s %-34s %-26s %-11s %-12s %14s  %s%s" % (
            i + 1, nom[:34], d["volet"][:26], STATUTS[statut], d["numero"][:12], dollars(d["montant"]),
            "%d pièce(s)" % len(d["pieces"]), "" if exacte else ("  [fiche nouvelle de ce lot]" if du_lot
                                                                    else "  [NOUVELLE fiche]")))
    for r in refus:
        print("  REFUSÉE — " + r)
    if not demandes:
        sys.exit("Rien à inscrire.")
    corps = {"fournisseurs": list(fournisseurs.values()), "demandes": demandes}
    code, rep = sv.appel("POST", "/demandes/api/import?simulation=1", corps)
    if code != 200:
        sys.exit("Simulation refusée (%s) : %s" % (code, rep))
    bilan(rep)
    if rep.get("erreurs") or (rep.get("demandes") or {}).get("ajoutees") != len(demandes):
        sys.exit("Rien d'écrit : la simulation doit ajouter les %d demandes, sans erreur." % len(demandes))
    if refus and not a.malgre_refus:
        sys.exit("Rien d'écrit : %d demande(s) refusée(s) plus haut — les corriger, ou --malgre-refus." % len(refus))
    if not a.ecrire:
        print("\n  SIMULATION — rien n'est écrit. Relancer avec --ecrire.")
        return
    code, rep = sv.appel("POST", "/demandes/api/import", corps)
    if code != 200 or rep.get("erreurs") or (rep.get("demandes") or {}).get("ajoutees") != len(demandes):
        sys.exit("Écriture refusée ou incomplète (%s) : %s" % (code, rep))
    bilan(rep)
    relues = {cle_doublon(x): x for x in en_service(etat(sv))}
    print("\n  ÉCRITES — relues dans la base :")
    for d in demandes:
        x = relues.get(cle_doublon(d))
        if x:
            montrer(x)
        else:
            print("  (introuvable à la relecture : %s — %s)" % (d["fournisseur"], d["volet"]))
    # Les pièces de tout le lot, chaque chemin une fois : telles que la base les a relues, sinon telles qu'envoyées.
    ranger_pieces(sv, [p for d in demandes for p in (relues.get(cle_doublon(d)) or d).get("pieces") or []],
                  "Les demandes sont écrites")


def cmd_pieces(a, sv):
    """Les pièces des demandes — en service et supprimées, qui se restaurent — qui sont sur ce poste et qui manquent
    à la base. SIMULATION par défaut : des comptes, et ce qui partirait ; --ecrire les envoie, un fichier à la fois,
    en reprenant après un 503. Un même chemin cité par plusieurs demandes ne part qu'une fois. Les supprimées se
    lisent dans le journal (voir demandes_supprimees).
    """
    e = etat(sv)
    ds = e.get("demandes") or []
    supprimees, avis = demandes_supprimees(sv, {x.get("id") for x in ds})
    ds = ds + supprimees
    if a.soumission:
        ds = [x for x in ds if x.get("soumission") == a.soumission]
    if a.projet:
        cle = plie(a.projet)
        ds = [x for x in ds if cle in plie(x.get("projet")) or cle == str(x.get("soumission") or "")]
    en_base, maxi, espace = pieces_de_la_base(sv)
    disque, autres, citees = {}, {"web": set(), "base": set()}, 0
    for x in ds:
        for p in x.get("pieces") or []:
            c = ((p or {}).get("chemin") or "").strip()
            s = sorte_piece(c)
            if s == "vide":
                continue
            citees += 1
            if s == "disque":
                disque.setdefault(cle_piece(c), {"chemin": c, "demandes": []})["demandes"].append(x.get("id"))
            else:
                autres[s].add(cle_piece(c))
    supprimees = sum(1 for x in ds if x.get("supprime"))
    print("  Pièces des demandes de prix — %s" % ("ENVOI dans la base, un fichier à la fois" if a.ecrire
                                               else "SIMULATION : rien ne sera envoyé"))
    print("  %d demande(s)%s%s — %d pièce(s) citée(s), %d fichier(s) distinct(s) dans le dossier partagé"
          % (len(ds), (" (projet « %s »)" % a.projet) if a.projet else "",
             (", dont %d supprimée(s)" % supprimees) if supprimees else "", citees, len(disque)))
    if espace.get("max"):
        print("  la base garde %d pièce(s) des demandes · l'espace des pièces : %s pris sur %s"
              % (len(en_base), taille(espace.get("utilise")), taille(espace.get("max"))))
    if avis:
        print("  ⚠️  Demandes supprimées : %s." % avis)
    xs = []
    for k in sorted(disque):
        x = examiner(disque[k]["chemin"], en_base, maxi)
        x["demandes"] = disque[k]["demandes"]
        xs.append(x)
    a_envoyer = [x for x in xs if x["etat"] in ("nouvelle", "changee")]
    volume = sum(x["taille"] for x in a_envoyer)
    print()
    if not a.ecrire:
        print("  À envoyer : %d fichier(s), %s" % (len(a_envoyer), taille(volume)))
        for x in a_envoyer[:LISTE_MAX]:
            print("    %-18s %9s  %s" % ("nouvelle version" if x["etat"] == "changee" else "nouvelle",
                                       taille(x["taille"]), x["chemin"]))
        if len(a_envoyer) > LISTE_MAX:
            print("    … et %d autre(s)" % (len(a_envoyer) - LISTE_MAX))
        libre = (espace.get("max") or 0) - (espace.get("utilise") or 0)
        if espace.get("max") and volume > libre:
            print("  ⚠️  L'espace des pièces n'y suffit pas : %s libres. Le noter dans Clara\\besoins_base_EG.md : "
                  "le Répondant le signale au soutien d'Entrepreneur Général." % taille(max(0, libre)))
    else:
        arret = None
        if not a_envoyer:
            print("  Rien à envoyer.")
        try:
            for i, x in enumerate(a_envoyer, 1):
                if arret:
                    x["etat"], x["raison"] = "echec", "pas tentée, après : %s" % arret
                    continue
                envoyer_piece(sv, x)
                print("  %*d/%d  %s — %s" % (len(str(len(a_envoyer))), i, len(a_envoyer), dire_piece(x), x["chemin"]))
                sys.stdout.flush()
                if x.get("arret"):
                    arret = x["raison"]
        except KeyboardInterrupt:
            sys.exit("\n  Interrompu. Ce qui est passé est dans la base ; relancer `pieces --ecrire` pour reprendre.")
        if arret:
            n = sum(1 for x in a_envoyer if x.get("raison", "").startswith("pas tentée"))
            print("  ⚠️  Arrêt au premier refus qui vaut pour toutes : %s — %d fichier(s) pas tenté(s)." % (arret, n))
    for etat_, titre in (("conflit", "Plus récentes dans la base que sur ce poste (gardées ; pour garder plutôt le "
                                     "fichier du poste : le trombone de la pièce, dans la page)"),
                         ("introuvable", "Introuvables sur ce poste"), ("trop_gros", "Trop grosses pour la base"),
                         ("vide", "Fichiers vides"), ("hors", "Hors du dossier partagé")):
        lot = [x for x in xs if x["etat"] == etat_]
        if lot:
            print("  %s : %d" % (titre, len(lot)))
            for x in lot[:LISTE_MAX]:
                print("    %s  (demande%s nº %s)%s" % (x["chemin"], "s" if len(x["demandes"]) > 1 else "",
                                                    ", ".join(str(n) for n in x["demandes"]),
                                                    ("  — " + x["raison"]) if x.get("raison") else ""))
            if len(lot) > LISTE_MAX:
                print("    … et %d autre(s)" % (len(lot) - LISTE_MAX))
    compte = lambda *etats: sum(1 for x in xs if x["etat"] in etats)  # noqa: E731
    bouts = []
    if a.ecrire:
        parties = [x for x in xs if x["etat"] in ("envoyee", "remplacee")]
        bouts.append("envoyées %d (%s%s)" % (len(parties), taille(sum(x["taille"] for x in parties)),
                                             ", dont %d nouvelle(s) version(s)" % compte("remplacee")
                                             if compte("remplacee") else ""))
    else:
        bouts.append("à envoyer %d fichier(s), %s" % (len(a_envoyer), taille(volume)))
    bouts.append("déjà dans la base %d" % compte("deja"))
    if a.ecrire:
        bouts.append("refusées %d" % compte("refusee"))
        if compte("echec"):
            bouts.append("pas envoyées %d" % compte("echec"))
    if compte("conflit"):
        bouts.append("plus récentes dans la base %d (gardées)" % compte("conflit"))
    bouts.append("introuvables sur ce poste %d" % compte("introuvable"))
    for etat_, mot in (("trop_gros", "trop grosses"), ("vide", "vides"), ("hors", "hors du dossier partagé")):
        if compte(etat_):
            bouts.append("%s %d" % (mot, compte(etat_)))
    bouts.append("adresses web ignorées %d" % len(autres["web"]))
    if autres["base"]:
        bouts.append("jointes depuis la page %d" % len(autres["base"]))
    print("\n  Bilan : " + " · ".join(bouts))
    if not a.ecrire:
        print("\n  SIMULATION — rien n'est envoyé. Relancer avec --ecrire.")
        return
    ratees = compte("refusee", "echec")
    if ratees:
        sys.exit("%d pièce(s) refusée(s) ou pas envoyée(s), dites plus haut. La cause réglée, relancer "
                 "`pieces --ecrire` : ce qui est passé ne repartira pas." % ratees)
    conflits = compte("conflit")
    if compte("envoyee", "remplacee"):
        print("\n  ENVOYÉES. Relancée, la commande n'enverra que ce qui manquerait encore.")
    elif not conflits:
        print("\n  Rien ne manquait à la base de ce que ce poste peut lui donner.")
    if conflits:
        print("\n  %d pièce(s) plus récente(s) dans la base que sur ce poste : gardée(s), à trancher depuis la page "
              "(voir plus haut)." % conflits)


def main():
    p = argparse.ArgumentParser(description="Les demandes de prix aux fournisseurs, dans la base de %s." % entreprise.NOM)
    p.add_argument("--url", help="le serveur (par défaut %s ; un serveur d'essai : http://127.0.0.1:PORT)" % sb.SITE)
    sub = p.add_subparsers(dest="commande", required=True)

    s = sub.add_parser("liste", help="les demandes, par projet")
    s.add_argument("--projet", help="numéro de dossier (101) ou bout du nom du projet")
    s.add_argument("--soumission", type=int)
    s.add_argument("--supprimees", action="store_true", help="avec les demandes supprimées")

    s = sub.add_parser("voir", help="une demande en entier, par son numéro ; n'écrit rien")
    s.add_argument("id", type=int, help="le numéro de la demande (53, par exemple)")

    s = sub.add_parser("carnet", help="le carnet des fournisseurs")
    s.add_argument("--cherche", help="un bout de nom, de corps de métier, de courriel…")

    s = sub.add_parser("ajouter", help="inscrire une demande (et son fournisseur, s'il est nouveau)")
    s.add_argument("--soumission", type=int, help="le numéro de la soumission client du projet, dans la base")
    s.add_argument("--projet", help="le libellé du projet, si la demande n'a pas de soumission")
    s.add_argument("--volet", required=True, help="le corps de métier : Toiture, Plomberie…")
    s.add_argument("--section", help="4, « Toiture » ou « 4 — Toiture »")
    s.add_argument("--ligne", help="la ligne de la soumission (4.A) — voir LES PIÈGES")
    s.add_argument("--fournisseur", required=True)
    s.add_argument("--contact")
    s.add_argument("--role")
    s.add_argument("--telephone")
    s.add_argument("--courriel")
    s.add_argument("--statut", choices=list(STATUTS), help="envoyee si --envoi, sinon redigee")
    s.add_argument("--envoi", help="date d'envoi, AAAA-MM-JJ")
    s.add_argument("--promise-pour")
    s.add_argument("--piece", action="append", help="« Libellé=chemin » (répétable)")
    s.add_argument("--note", help="les notes de la demande")
    s.add_argument("--suivi", help="la prochaine étape")
    s.add_argument("--suivi-qui")
    s.add_argument("--suivi-quand")
    s.add_argument("--carnet-note", help="les notes de la fiche du carnet, si elle est nouvelle (RBQ, site…)")
    s.add_argument("--nouveau-fournisseur", action="store_true")
    s.add_argument("--sans-verifier", action="store_true", help="ne pas exiger les pièces sur le disque")
    s.add_argument("--ecrire", action="store_true", help="pour de vrai ; ses pièces partent ensuite dans la base")

    s = sub.add_parser("modifier", help="relance, réponse, prix, pièce, état… d'une demande")
    s.add_argument("id", type=int)
    s.add_argument("--soumission", type=int,
                   help="rattacher à cette soumission (la vivante) ; --ligne y est alors cherchée ; 0 retire")
    s.add_argument("--statut", choices=list(STATUTS))
    s.add_argument("--envoi")
    s.add_argument("--relance", action="append", help="AAAA-MM-JJ[:note] (répétable)")
    s.add_argument("--promise-pour")
    s.add_argument("--reponse", help="date de la réponse")
    s.add_argument("--reponse-note")
    s.add_argument("--numero", help="le numéro de la soumission reçue")
    s.add_argument("--montant", help="AVANT taxes")
    s.add_argument("--tps")
    s.add_argument("--tvq")
    s.add_argument("--total")
    s.add_argument("--validite", help="date de fin de validité")
    # dest : « commande » est déjà le nom de la sous-commande (add_subparsers) ; la même place l'écraserait.
    s.add_argument("--commande", dest="commande_le",
                   help="le jour où la commande est partie par écrit (le courriel ou le bon de commande, à joindre à "
                        "la demande) ; une chaîne vide l'efface")
    s.add_argument("--commande-par", help="la personne qui a passé la commande ; une chaîne vide l'efface")
    s.add_argument("--contact")
    s.add_argument("--telephone")
    s.add_argument("--courriel")
    s.add_argument("--volet")
    s.add_argument("--section")
    s.add_argument("--ligne", help="4.A ; une chaîne vide retire le lien")
    s.add_argument("--piece", action="append", help="« Libellé=chemin » (répétable), ajoutée")
    s.add_argument("--partie", action="append", help="un poste de la soumission, « libellé=montant » avant taxes "
                                                     "(répétable), ajouté")
    s.add_argument("--note", help="ajoutée à la fin des notes")
    s.add_argument("--conditions", help="ajoutées")
    s.add_argument("--exclusions", help="ajoutées")
    s.add_argument("--a-verifier", help="ajouté")
    s.add_argument("--remplacer", action="store_true",
                   help="--note, --conditions, --exclusions et --a-verifier REMPLACENT le texte au lieu de s'y ajouter ; "
                        "avec --partie, les parties données remplacent toutes les parties (une soumission révisée)")
    s.add_argument("--suivi", help="la prochaine étape (remplace)")
    s.add_argument("--suivi-qui")
    s.add_argument("--suivi-quand")
    s.add_argument("--sans-verifier", action="store_true")
    s.add_argument("--ecrire", action="store_true", help="pour de vrai ; ses pièces partent ensuite dans la base")

    s = sub.add_parser("lot", help="plusieurs demandes d'un coup, depuis un fichier JSON (voir cmd_lot)")
    s.add_argument("fichier", help="le lot, dans le dossier temporaire (il porte des noms et des montants)")
    s.add_argument("--sans-verifier", action="store_true", help="ne pas exiger les pièces sur le disque")
    s.add_argument("--malgre-refus", action="store_true", help="écrire les demandes valables même si d'autres sont refusées")
    s.add_argument("--ecrire", action="store_true", help="pour de vrai ; leurs pièces partent ensuite dans la base")

    s = sub.add_parser("pieces", help="les pièces des demandes que ce poste a et qui manquent à la base : SIMULATION "
                                      "(des comptes) ; --ecrire les y envoie, un fichier à la fois")
    s.add_argument("--projet", help="numéro de dossier (101) ou bout du nom du projet")
    s.add_argument("--soumission", type=int)
    s.add_argument("--ecrire", action="store_true", help="envoyer pour de vrai ; relancée, la commande reprend là où "
                                                         "elle s'est arrêtée")

    s = sub.add_parser("relances", help="les demandes à relancer : envoyées ou promises, sans réponse depuis 6 jours "
                                        "ouvrables ; n'écrit rien")
    s.add_argument("--jours", type=int, default=JOURS_RELANCE)
    s.add_argument("--projet", help="numéro de dossier (101) ou bout du nom du projet")

    a = p.parse_args()
    url = sb.adresse_courante(a.url)
    sv = sb.Serveur(url)
    if not sv.production:
        print("  serveur : %s" % sv.url)
    {"liste": cmd_liste, "voir": cmd_voir, "carnet": cmd_carnet, "ajouter": cmd_ajouter, "modifier": cmd_modifier,
     "lot": cmd_lot, "pieces": cmd_pieces, "relances": cmd_relances}[a.commande](a, sv)


if __name__ == "__main__":
    main()
