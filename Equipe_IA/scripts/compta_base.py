# -*- coding: utf-8 -*-
"""compta_base.py — Les factures reçues, dans la base de l'entreprise (Entrepreneur Général, module Comptabilité).

    python scripts/compta_base.py chercher --numero F-0001   # lire la base, sans rien écrire
    python scripts/compta_base.py inscrire --qui "Éric (comptable, <poste>)" --date AAAA-MM-JJ \\
        --fournisseur "…" --numero "…" --chantier "…" --sous-total … --tps … --tvq … \\
        --total … --confiance sur --chemin "Dossier Clients\\…\\07. Facture\\SECTION N — …\\x.pdf"
                                                    # SIMULATION ; la même avec --ecrire
    python scripts/compta_base.py pieces                # SIMULATION : les PDF du poste qui manquent à la base
    python scripts/compta_base.py pieces --ecrire       # les y envoyer, un fichier à la fois
    EG_SITE=http://127.0.0.1:PORT EG_JETON_ESSAI=… python scripts/compta_base.py chercher   # le serveur d'essai

La base fait foi pour les factures reçues des fournisseurs : une facture s'y entre par la page de la comptabilité ou
par `inscrire`, et s'y corrige. Une mise à jour qui n'atteint pas la base n'est pas faite. `inscrire` est le geste
d'Éric, le comptable des projets, seul écrivain des factures reçues : une autre session lui passe la pièce (le fil).
« Vérifié » (`--verifie oui`) dit que la Comptabilité a contrôlé la facture elle-même, à la main, pour la payer :
aucune session ne le coche.

UNE FACTURE À LA FOIS — `inscrire` et `chercher`
  `inscrire` écrit UNE facture par la route de l'import (POST /api/compta/import), par
  les règles de `retenir()` et `finir()`, sous la clé « date|numero|chemin » : ajoutée
  si la clé est nouvelle, corrigée si elle existe. Par défaut, il simule : il lit la
  base, fait simuler le serveur et dit tout ce qui bloquerait l'écriture ;
  --ecrire écrit, puis relit la facture en base. La section se lit dans le
  dossier de la pièce quand --section manque. Ce qui BLOQUE --ecrire — chaque
  blocage ne se lève que par son option :
    - la pièce introuvable sur ce poste (--sans-piece) ;
    - un fournisseur ou un chantier que la base n'écrit pas ainsi : les sommaires
      en feraient deux (--nouveau-fournisseur, --nouveau-chantier) ;
    - le même fournisseur et le même numéro sous une autre clé : la même facture
      compterait deux fois (--jumelle, pour une facture répartie sur deux chantiers).
  Ce que la route de l'import ne fait PAS, et que seule la page fait : retirer une
  facture, la remettre en service, changer sa clé (date, numéro, chemin), toucher
  une facture que la page a écrite en dernier (« protégée »).
  `chercher` lit la base par numéro, fournisseur, chantier ou date. Les deux
  exigent le jeton d'Eve.

LE PDF DANS LA BASE — `pieces`
  Tout va dans la base, pièces comprises : le serveur garde le FICHIER de chaque
  facture, rangé sous son chemin, et la page de la comptabilité l'ouvre d'un clic.
  - Après `inscrire --ecrire` réussi, le PDF de la facture part dans la base
    (POST /api/compta/pieces?chemin=…, le fichier tel quel, par le jeton),
    sauf si la base a déjà ce contenu sous ce chemin (même sha256 ; le chemin
    comparé sans casse ni forme d'accents). Une ligne. Un échec ne défait pas
    la facture écrite : il est dit, avec le rattrapage.
  - `pieces` rattrape : pour TOUTES les factures, retirées comprises, le PDF
    de chacune que ce poste a et qui manque à la base. SIMULATION par défaut
    (des comptes, et ce qui partirait) ; --ecrire les envoie, un fichier à la
    fois, et reprend après un 503 (le serveur lit deux envois à la fois au
    plus). Deux factures qui citent le même PDF ne l'envoient qu'une fois ;
    relancé, il n'envoie que ce qui manque encore.
  - Le chemin envoyé est celui de la facture, à la lettre près (sa forme
    canonique) : le serveur refuse tout autre (400). Un fichier n'est lu que
    s'il le faut — la base a ce chemin, de la même taille : un fichier « en
    ligne seulement » de OneDrive se télécharge à la lecture. 40 Mo au plus
    par pièce.

LES RÈGLES — `cle()`, `chemin_canonique()`, `code_section()`, `montant()` — ne s'écrivent qu'ici : la saisie et la
page doivent donner les mêmes clés et les mêmes valeurs. Les 14 sections sont celles de `nouveau_projet.SECTIONS`.
L'import écrit par clé : il ajoute ou modifie, ne supprime JAMAIS rien, et journalise chaque changement (table
compta_changements). Relancé, il ne change rien : 0 ajout, 0 modification.

⚠️ L'import NE SUPPRIME RIEN. Une date, un numéro ou un chemin corrigés changent la clé : l'ancienne facture reste en
base à côté de la nouvelle, et les sommaires la comptent deux fois. C'est la page de la comptabilité (/comptabilite/)
qui change la clé d'une facture et qui la retire.
⚠️ L'import RESPECTE LA PAGE. Le serveur laisse telles quelles, et compte à
part, trois sortes de factures — `inscrire` les dit, sans les tenir pour des
erreurs :
  - « retirees » : retirées dans la page ; l'import ne les remet jamais en
    service, la page les rétablit ;
  - « protegees » : écrites en dernier par la page (ajoutées ou corrigées là),
    que la saisie porte autrement ; l'import garde la version de la page ;
  - « deplacees » : sous l'ANCIENNE clé d'une facture que la page a redatée,
    renumérotée ou déplacée ; l'import ne la rajoute pas.
⚠️ Le serveur refuse un chemin qui n'est pas sous sa forme canonique : en NFC,
en barres inverses, sans segment vide, « . », « .. » ni bordé d'un blanc, sous
« Dossier Clients » ou « Inventaire » écrits à la lettre près. `chemin_canonique()`
y ramène ce qui se ramène sans deviner — un « é » décomposé, une barre oblique,
un chemin absolu, la racine en minuscules — et refuse le reste.
⚠️ La même pièce ne s'écrit qu'une fois : deux clés identiques à la casse près
sont refusées, comme une clé hors NFC (un numéro aux accents décomposés) — le
serveur les refuserait, et les sommaires les compteraient deux fois.
⚠️ Ce que le serveur refuserait est refusé dès la saisie : une section hors des
14 codes, une date hors de 1900-2100, un texte plus long que ceux du serveur,
une clé de plus de 2 000 octets (CLE_MAX, que les index de PostgreSQL imposent).
⚠️ Aucun montant ne passe par un float : Decimal ici, numeric(12,2) en base,
chaînes « 1234.56 » dans l'envoi.
⚠️ Le jeton est celui d'Eve, lu par acces_base.py dans acces_base.env — la seule
source. Il ne s'affiche jamais et ne s'écrit nulle part. L'adresse est celle du
profil de l'entreprise (acces_base.site()) ; --url ne peut que la redire. En
essai (EG_SITE, le serveur d'essai de ce poste), seul EG_JETON_ESSAI part. Le
jeton ne part qu'en https, sauf vers ce serveur d'essai, et ne suit jamais une
redirection.
"""
import argparse
import datetime
import difflib
import functools
import hashlib
import http.client
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from collections import OrderedDict, defaultdict
from decimal import Decimal, InvalidOperation

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)  # ...\Equipe_IA
GENERAL = os.path.dirname(RACINE)  # le dossier partagé : Dossier Clients, Inventaire
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import entreprise  # noqa: E402  (le profil de l'entreprise : son adresse dans le logiciel, son nom, le lien OneDrive)

SITE = entreprise.SITE  # l'adresse de l'entreprise dans Entrepreneur Général (profil) : la seule où part le jeton

ROUTE_IMPORT = "/api/compta/import"
ROUTE_FACTURES = "/api/compta/factures"
ROUTE_PIECES = "/api/compta/pieces"
# La source que le serveur inscrit aux écritures de la page.
SOURCE_PAGE = "page"
# Les comptes de l'import qui laissent une facture telle quelle, pour respecter la page : un serveur qui ne les rend
# pas les fait valoir 0.
LAISSEES = ("retirees", "protegees", "deplacees")
# Ce qu'on en dit : (dans la ligne d'un lot, dans le bilan, l'explication).
DIRE_LAISSEES = {
    "retirees": ("retirée(s)", "retirées",
                 "%d facture(s) de la saisie retirée(s) dans la page de la comptabilité : l'import "
                 "les laisse telles quelles, sans les remettre en service — la page les rétablit."),
    "protegees": ("protégée(s)", "protégées",
                  "%d facture(s) écrite(s) en dernier par la page — ajoutée(s) ou corrigée(s) là —, "
                  "que la saisie porte autrement : l'import garde la version de la page et ne la "
                  "modifie plus. Si la saisie a raison, corriger dans la page."),
    "deplacees": ("déplacée(s)", "déplacées",
                  "%d facture(s) de la saisie sous une ANCIENNE clé — la page a changé leur date, "
                  "leur numéro ou leur chemin : l'import ne les rajoute pas, elles compteraient "
                  "deux fois."),
}
LOT = 200  # factures par requête
DELAI = 120
PAUSE = 15  # secondes avant un second essai
BINAIRE = "application/octet-stream"  # le seul type qu'accepte l'envoi d'une pièce (415 sinon)
PIECE_MAX = 40 * 1024 * 1024  # octets par pièce ; le serveur le redit, et il prime
ESSAIS_PIECE = 5  # envois d'une même pièce, le serveur occupé (503) ou injoignable
PAUSE_PIECE = 3  # secondes entre deux essais : le « Retry-After » du serveur occupé
ARRETS_PIECE = (401, 403, 404, 405, 429, 507)  # des refus qui vaudraient pour toutes les pièces : arrêt au premier
LISTE_PIECES = 40  # lignes montrées par sorte de pièce, dans le bilan de `pieces`
# Les limites du serveur : ce qui les dépasse serait refusé là-bas, facture par facture ou en bloc. Les longueurs se
# comptent comme en JavaScript, en unités UTF-16 (voir `longueur_js()`).
LIMITE_CORPS = 5_000_000  # octets par requête
SOURCE_MAX = 200  # caractères de « source »
TEXTE_MAX = 4000  # caractères, pour chaque champ texte sauf la note
NOTE_MAX = 20000  # caractères de la note
CLE_MAX = 2000  # octets UTF-8 de la clé
AN_MIN, AN_MAX = 1900, 2100  # hors de là, une date est une coquille

# Les champs d'une facture, dans l'ordre du contrat de POST /api/compta/import.
CHAMPS = ("cle", "date", "fournisseur", "numero", "chantier", "section",
          "sous_total", "tps", "tvq", "total", "extra", "verifie", "confiance",
          "note", "chemin")
MONTANTS = ("sous_total", "tps", "tvq", "total")
TEXTES = ("date", "fournisseur", "numero", "chantier", "section", "extra",
          "verifie", "confiance", "note", "chemin")
# La longueur que le serveur admet pour chaque texte ; la date se contrôle à part.
LONGUEURS = {k: NOTE_MAX if k == "note" else TEXTE_MAX for k in TEXTES if k != "date"}
# Les deux racines d'un chemin relatif au dossier partagé, sous leur graphie canonique : le serveur les exige à la
# lettre près.
RACINES = {"dossier clients": "Dossier Clients", "inventaire": "Inventaire"}
FIABILITES = ("sur", "a verifier", "illisible", "a repartir")
CENT = Decimal("0.01")
PLAFOND = Decimal("10000000000")  # numeric(12,2) : dix chiffres avant la virgule


class Arret(Exception):
    """Une raison de s'arrêter, dite en clair : main() l'affiche, code de sortie 1."""


class Injoignable(Arret):
    """Le serveur n'a pas répondu."""


# ------------------------------------------------------------ les règles communes
# La saisie et la page doivent donner les mêmes clés et les mêmes valeurs.

def rogner(s):
    """`s` sans ses blancs de bord, comme trim() de JavaScript : ceux que strip()
    connaît, plus U+FEFF — l'indicateur d'ordre des octets, qu'un CSV ou un
    copier-coller laisse parfois en tête —, que strip() garde et que trim()
    enlève. Sans lui, le serveur rognerait ce que le script a gardé, et la clé
    écrite en base ne serait plus celle de la saisie.
    """
    while True:
        r = s.strip().strip("\ufeff")
        if r == s:
            return r
        s = r


def texte(v):
    """Une case de texte : None devient « », le reste perd ses blancs de bord."""
    if v is None:
        return ""
    if isinstance(v, str):
        return rogner(v)
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    if isinstance(v, datetime.datetime):
        return v.isoformat(sep=" ")
    return rogner(str(v))


def cle(date, numero, chemin):
    """L'identité d'une facture : « date|numero|chemin », la même que celle de la page.

    Sans ambiguïté : la date fait dix caractères, et « | » est interdit dans un nom de fichier Windows. Le chemin
    est donc ce qui suit le dernier « | ».
    """
    return "%s|%s|%s" % (date, numero, chemin)


def date_iso(v):
    """La date AAAA-MM-JJ d'une facture, ou ValueError. Une date Python
    (datetime.date) est acceptée aussi.

    Comme au serveur : des chiffres ASCII, une date qui existe au calendrier, entre 1900 et 2100 — au-delà, c'est
    une coquille.
    """
    if isinstance(v, datetime.datetime):
        v = v.date()
    if isinstance(v, datetime.date):
        jour = v
    else:
        s = texte(v)
        if not s:
            raise ValueError("date manquante")
        # ⚠️ Depuis Python 3.11, fromisoformat() accepte aussi « 20260921 » : le motif d'abord — en [0-9], puisque \d
        # admettrait d'autres chiffres qu'ASCII, que le serveur refuse.
        if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", s):
            raise ValueError("date illisible « %s »" % s)
        try:
            jour = datetime.date.fromisoformat(s)
        except ValueError:
            raise ValueError("date impossible « %s »" % s) from None
    if not AN_MIN <= jour.year <= AN_MAX:
        raise ValueError("date hors de %d-%d « %s » — une coquille, que le serveur refuse"
                         % (AN_MIN, AN_MAX, jour.isoformat()))
    return jour.isoformat()


def montant(v):
    """Un montant ramené au cent, en Decimal, ou None pour une case vide.

    Une case vide veut dire « inconnu » : jamais zéro. Lève ValueError plutôt que de deviner — un booléen, un
    texte illisible, plus de deux décimales, un montant hors de numeric(12,2).

    ⚠️ Un float passe par repr() : « 129.38999999999999 » redevient 129.39, la plus courte écriture qui redonne le
    même double. Jamais Decimal(float), qui rendrait l'expansion binaire entière. Ce qui aurait encore besoin d'un
    arrondi après repr() est refusé : on n'arrondit jamais.
    """
    if v is None:
        return None
    if isinstance(v, bool):
        raise ValueError("un booléen dans une colonne de montant")
    if isinstance(v, Decimal):
        d = v
    elif isinstance(v, int):
        d = Decimal(v)
    elif isinstance(v, float):
        d = Decimal(repr(v))
    elif isinstance(v, str):
        # « -1234.56 » ; une virgule ou une espace de milliers tapées à la main se lisent quand même.
        t = rogner(v)
        for espace in (" ", "\u00a0", "\u202f"):
            t = t.replace(espace, "")
        if not t:
            return None
        try:
            d = Decimal(t.replace(",", "."))
        except InvalidOperation:
            raise ValueError("montant illisible « %s »" % rogner(v)) from None
    else:
        raise ValueError("montant d'un type inattendu (%s)" % type(v).__name__)
    if not d.is_finite():
        raise ValueError("montant illisible")
    if abs(d) >= PLAFOND:
        raise ValueError("montant trop grand pour numeric(12,2)")
    q = d.quantize(CENT)
    if q != d:
        raise ValueError("plus de deux décimales — on n'arrondit jamais")
    # « -0.00 » s'écrirait avec son signe : zéro est zéro.
    return q if q else Decimal("0.00")


def texte_montant(d):
    """Decimal → « 1234.56 » ; None reste None."""
    return None if d is None else format(d, "f")


def decimal_souple(v):
    """Un total rendu par le serveur, pour comparer ou afficher : None vaut 0.

    Plus tolérant que `montant()`, puisqu'on ne fait que comparer à un demi-cent près ; un float passe quand même
    par repr().
    """
    if v is None:
        return Decimal(0)
    if isinstance(v, bool):
        raise ValueError("booléen")
    if isinstance(v, Decimal):
        d = v
    elif isinstance(v, int):
        d = Decimal(v)
    elif isinstance(v, float):
        d = Decimal(repr(v))
    else:
        try:
            d = Decimal(str(v).strip() or "0")
        except InvalidOperation:
            raise ValueError("montant illisible « %s »" % v) from None
    # ⚠️ « NaN » passerait Decimal(), puis ferait lever la moindre comparaison.
    if not d.is_finite():
        raise ValueError("montant illisible « %s »" % v)
    return d


@functools.lru_cache(maxsize=None)
def sections():
    """{libellé de la section: son code}, tiré de `nouveau_projet.SECTIONS` — une seule table pour tout le dossier :
    « SECTION 10A — GYPSE, JOINTS ET PEINTURE » donne « 10A ».

    ⚠️ Importer nouveau_projet.py écrirait scripts\\__pycache__ dans OneDrive : on coupe l'écriture du bytecode le
    temps de l'import.
    """
    avant = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        if ICI not in sys.path:
            sys.path.insert(0, ICI)
        import nouveau_projet
    finally:
        sys.dont_write_bytecode = avant
    table = {}
    for libelle in nouveau_projet.SECTIONS:
        m = re.match(r"SECTION\s+([0-9]{1,2}[A-Z]?)(?![0-9A-Za-z])", libelle)
        if m:
            table[libelle] = m.group(1)
    return table


def codes_sections():
    return frozenset(sections().values())


def code_section(brut):
    """Le code d'une section : « 1 » à « 13 », ou « 10A ».

    « 02 » donne « 2 », et « 10a » donne « 10A » : c'est la seule majuscule posée. Toute autre valeur est rendue
    telle quelle, et `retenir()` refuse la ligne si ce n'est pas l'un des 14 codes.
    """
    s = texte(brut)
    # Les zéros de tête tombent sans passer par int() sur toute la case : une case de 5 000 chiffres ne ferait pas
    # lever int().
    m = re.fullmatch(r"0*([1-9][0-9]?)", s)
    if m and int(m.group(1)) <= 13:
        return m.group(1)
    return "10A" if s == "10a" else s


def chemin_canonique(brut):
    """Le chemin d'une pièce, RELATIF au dossier partagé, sous sa forme canonique —
    celle que le serveur exige.

    En NFC, en barres inverses, ni barre doublée, ni « .\\ », coupé au premier segment « Dossier Clients » ou «
    Inventaire », écrit à la lettre près.

    ⚠️ NFC : un « é » décomposé (un e, puis l'accent), comme en laissent certains outils, s'affiche pareil qu'un «
    é » d'un seul caractère mais ne s'y compare pas — la même pièce aurait deux clés. La racine se récrit elle
    aussi (« dossier clients » → « Dossier Clients ») : Windows ignore la casse, c'est le même dossier. Le reste
    ne se devine pas : un « .. », un segment bordé d'un blanc, un chemin sans racine ou sans nom de fichier lèvent
    ValueError.
    """
    brut = texte(brut)
    segments = [s for s in re.split(r"[\\/]", unicodedata.normalize("NFC", brut))
                if s not in ("", ".")]
    for i, s in enumerate(segments):
        racine = RACINES.get(s.casefold())
        if racine is None:
            continue
        reste = [racine] + segments[i + 1:]
        if ".." in reste:
            raise ValueError("chemin avec « .. » : %s" % brut)
        if len(reste) < 2:
            raise ValueError("chemin sans nom de fichier : %s" % brut)
        bordes = [seg for seg in reste if rogner(seg) != seg]
        if bordes:
            raise ValueError("segment bordé d'un blanc « %s », que le serveur refuse : %s"
                             % (bordes[0], brut))
        return "\\".join(reste)
    raise ValueError("chemin hors de « Dossier Clients » et d'« Inventaire » : %s"
                     % (brut or "(vide)"))


def longueur_js(s):
    """La longueur de `s` comptée comme en JavaScript, en unités UTF-16 : un
    caractère hors du plan de base (un émoji) en vaut deux. C'est elle que le
    serveur compare à TEXTE_MAX, NOTE_MAX et SOURCE_MAX.
    """
    return len(s) + sum(1 for ch in s if ord(ch) > 0xFFFF)


def defaut_texte(champ, v):
    """Ce que le serveur refuserait dans le texte `v` du champ `champ`, ou None :
    le caractère NUL (PostgreSQL le refuse), un caractère Unicode isolé — une
    moitié de paire UTF-16, qui ne s'écrit même pas en UTF-8 —, une longueur
    au-delà de celles du serveur.
    """
    if "\x00" in v:
        return "caractère NUL dans « %s » — PostgreSQL le refuse" % champ
    if any("\ud800" <= ch <= "\udfff" for ch in v):
        return "caractère Unicode isolé dans « %s » — le serveur le refuse" % champ
    maxi = LONGUEURS.get(champ)
    if maxi is not None and longueur_js(v) > maxi:
        return "« %s » dépasse %d caractères — le serveur le refuserait" % (champ, maxi)
    return None


def defaut_cle(k):
    """Pourquoi le serveur refuserait la clé `k`, ou None : plus de CLE_MAX octets
    en UTF-8 — les index de PostgreSQL ne la prendraient pas.
    """
    octets = len(k.encode("utf-8", "surrogatepass"))
    if octets > CLE_MAX:
        return ("clé de %d octets (la date, le numéro et le chemin mis bout à bout), %d au plus "
                "— le serveur la refuserait : raccourcir le numéro ou le nom du fichier"
                % (octets, CLE_MAX))
    return None


def designation(fournisseur, numero):
    """Qui est la ligne, dans les messages : le fournisseur et le numéro.
    Jamais un montant.
    """
    return "%-28s %s" % ((fournisseur or "(fournisseur vide)")[:28], (numero or "")[:18])


def argent(d):
    """1234567.8 → « 1 234 567,80 », pour l'œil ; l'envoi garde le point."""
    return format(d, ",.2f").replace(",", " ").replace(".", ",")


# ------------------------------------------------------------ les contrôles d'une saisie

def lire_octets(chemin):
    """Le fichier entier, d'un coup : l'empreinte et la lecture portent sur les
    mêmes octets, même si OneDrive le remplace pendant qu'on lit.
    """
    try:
        with open(chemin, "rb") as fh:
            return fh.read()
    except FileNotFoundError:
        raise Arret("introuvable : %s" % chemin) from None
    except OSError as e:
        raise Arret("illisible : %s (%s) — si c'est un fichier « en ligne seulement », "
                    "OneDrive doit tourner." % (chemin, e)) from None


def essayer(motifs, fonction, valeur, nom=""):
    """fonction(valeur), ou None et le motif du refus ajouté à `motifs`."""
    try:
        return fonction(valeur)
    except ValueError as e:
        motifs.append("%s : %s" % (nom, e) if nom else str(e))
        return None


def piece_existe(chemin):
    """Vrai si la pièce est là, sur ce poste. N'ouvre rien, ne télécharge rien.

    ⚠️ Dans le dossier partagé, un chemin passe vite 260 caractères, et isfile() répond alors faux sans rien dire :
    le préfixe \\\\?\\ lève la limite.
    """
    p = os.path.abspath(os.path.join(GENERAL, chemin))
    if os.name == "nt" and re.match(r"^[A-Za-z]:\\", p):
        p = "\\\\?\\" + p
    return os.path.isfile(p)


def retenir(lec, ligne, qui, c, motifs):
    """Les contrôles d'une facture saisie, puis la facture au format du contrat.

    `c` porte les valeurs déjà lues : les textes, `montants` (des Decimal ou None) et `chemin`. Un seul motif, et
    la ligne est refusée entière — en particulier tout ce que le serveur refuserait : un texte trop long, un
    caractère NUL, une section hors des 14 codes, un « | » dans le numéro.
    """
    for k in TEXTES:
        motif = defaut_texte(k, c[k] or "")
        if motif:
            motifs.append(motif)
    if c["section"] and c["section"] not in codes_sections():
        motifs.append("section « %s » hors des 14 codes (1 à 13, et 10A)" % c["section"])
    if "|" in c["numero"]:
        motifs.append("numéro avec « | », qui sépare les parties de la clé — le serveur le refuse")
    if c["date"] and c["chemin"]:
        motif = defaut_cle(cle(c["date"], c["numero"], c["chemin"]))
        if motif:
            motifs.append(motif)
    if motifs:
        lec.refuser(ligne, qui, " ; ".join(motifs))
        return
    m = c["montants"]
    if m["total"] is None:
        lec.remarquer("total vide — la facture compte pour 0 $ dans les sommaires", ligne, qui)
    if not c["fournisseur"]:
        lec.remarquer("fournisseur vide", ligne, qui)
    if not c["section"]:
        lec.remarquer("section vide", ligne, qui)
    if (all(m[k] is not None for k in MONTANTS)
            and abs(m["sous_total"] + m["tps"] + m["tvq"] - m["total"]) > CENT):
        lec.remarquer("sous-total + TPS + TVQ ≠ total, à plus d'un cent — gardé tel quel "
                      "(p. ex. une assurance non taxée)", ligne, qui)
    if c["date"] > datetime.date.today().isoformat():
        lec.remarquer("date dans le futur", ligne, qui)
    if c["verifie"] and c["verifie"].lower() != "oui":
        lec.remarquer("« Vérifié » porte autre chose que « oui » — gardé tel quel", ligne,
                      "%s — « %s »" % (qui, c["verifie"]))
    if c["confiance"] not in FIABILITES:
        lec.remarquer("fiabilité hors de « %s »" % " / ".join(FIABILITES), ligne,
                      "%s — « %s »" % (qui, c["confiance"]))
    if not piece_existe(c["chemin"]):
        lec.remarquer("pièce introuvable sur ce poste, sous %s" % GENERAL, ligne, qui)
    f = {"cle": cle(c["date"], c["numero"], c["chemin"])}
    for k in CHAMPS[1:]:
        f[k] = texte_montant(m[k]) if k in MONTANTS else c[k]
    lec.retenues.append((ligne, f))


def sans_casse(k):
    """Une clé pour comparer à la casse près, et aux accents décomposés près."""
    return unicodedata.normalize("NFC", k).casefold()


def finir(lec):
    """Les contrôles qui portent sur l'ensemble : les clés en double, entières
    ou à la casse près, et celles qui ne sont pas en NFC. Toutes sont REFUSÉES.

    Une clé en double fait refuser toutes ses lignes : laquelle garder ne se devine pas. À la casse près aussi —
    les chemins Windows l'ignorent, c'est la même pièce, et le serveur écarterait la seconde. Une clé hors NFC (le
    chemin y est déjà ramené : c'est le numéro qui porte des accents décomposés) ne se comparerait pas à la même
    clé écrite ailleurs.
    """
    groupes = defaultdict(list)
    for ligne, f in lec.retenues:
        groupes[sans_casse(f["cle"])].append((ligne, f["cle"]))
    gardees = []
    for ligne, f in lec.retenues:
        autres = [(n, k) for n, k in groupes[sans_casse(f["cle"])] if n != ligne]
        memes = [str(n) for n, k in autres if k == f["cle"]]
        proches = [str(n) for n, k in autres if k != f["cle"]]
        motifs = []
        if memes:
            motifs.append("clé en double avec la ligne %s" % ", ".join(memes))
        if proches:
            motifs.append("clé identique, à la casse ou aux accents près, à celle de la ligne "
                          "%s — la même pièce deux fois ?" % ", ".join(proches))
        if not unicodedata.is_normalized("NFC", f["cle"]):
            motifs.append("clé hors NFC (un numéro aux accents décomposés) — elle ne se "
                          "comparerait pas à la même clé écrite ailleurs")
        if motifs:
            lec.refuser(ligne, designation(f["fournisseur"], f["numero"]), " ; ".join(motifs))
        else:
            gardees.append((ligne, f))
    lec.retenues = gardees
    lec.refus.sort(key=lambda r: r[0] or 0)


# ---------------------------------------------------------------- le serveur


def _acces_base():
    """Le module acces_base (le jeton d'Eve, et le serveur d'essai d'EG_SITE), ou None s'il manque."""
    try:
        import acces_base
    except ImportError:
        return None
    return acces_base


def _en_essai(ab):
    """Vrai si EG_SITE vise le serveur d'essai de ce poste (acces_base.en_essai ; une adresse EG_SITE qui n'est ni
    l'adresse du profil ni un serveur local arrête le script, là-bas).
    """
    return ab is not None and hasattr(ab, "en_essai") and ab.en_essai()


def jeton():
    """(le jeton, d'où il vient) : le jeton d'Eve, lu par acces_base.py — la variable EG_JETON pour un essai
    ponctuel, sinon acces_base.env, la SEULE source, lue sur tous les postes. En essai (EG_SITE), le jeton d'essai
    EG_JETON_ESSAI seulement : le jeton de l'entreprise ne part jamais vers l'essai. Il ne s'affiche jamais, et ne
    s'écrit nulle part.
    """
    ab = _acces_base()
    if ab is None:
        raise Arret("acces_base.py introuvable à côté de ce script : pas de jeton. Rien n'a été tenté.")
    valeur = (ab.jeton() or "").strip()
    if _en_essai(ab):
        if not valeur:
            raise Arret("jeton d'essai absent : en essai (EG_SITE=%s), seul EG_JETON_ESSAI part — jamais le "
                        "jeton de l'entreprise. Rien n'a été tenté." % ab.site())
        return valeur, "le jeton d'essai (EG_JETON_ESSAI)"
    origine = "le jeton d'Eve (%s)" % ("la variable EG_JETON" if os.environ.get("EG_JETON", "").strip()
                                       else "acces_base.env")
    valeur = valeur.lstrip("\ufeff")
    if not valeur:
        raise Arret("jeton absent : le jeton d'Eve manque dans acces_base.env, ou n'a pas la forme d'un jeton "
                    "(python scripts/acces_base.py --verifier). Rien n'a été tenté.")
    # ⚠️ Un en-tête HTTP ne porte que de l'ASCII visible : un accent, une espace ou un retour de ligne ferait échouer
    # l'envoi, ou pire, couperait l'en-tête.
    if any(not 33 <= ord(c) <= 126 for c in valeur):
        raise Arret("jeton illisible (%s) : il ne doit porter que des caractères ASCII "
                    "visibles, sans espace ni accent." % origine)
    return valeur, origine


def adresse(option):
    """(adresse du serveur, d'où elle vient) : l'adresse de l'entreprise dans le logiciel (profil de l'entreprise) ;
    --url ne peut que la redire — le jeton d'Eve ne part jamais vers une autre adresse que la sienne. En essai
    (EG_SITE), le serveur d'essai de ce poste, et un --url qui en diffère est refusé.
    """
    ab = _acces_base()
    if _en_essai(ab):
        essai = ab.site().rstrip("/")
        if option and option.strip() and option.strip().rstrip("/") != essai:
            raise Arret("adresse refusée (--url) : en essai, EG_SITE vise %s, et --url %s en diffère. "
                        "Retirer --url : l'essai suit EG_SITE." % (essai, option.strip()))
        return essai, "EG_SITE (le serveur d'essai de ce poste)"
    brut, origine = (option.strip(), "--url") if option and option.strip() else (SITE, "le profil de l'entreprise")
    u = urllib.parse.urlsplit(brut)
    if u.scheme not in ("http", "https") or not u.hostname:
        raise Arret("adresse illisible (%s) : %s" % (origine, brut))
    if u.username or u.password or u.query or u.fragment:
        raise Arret("adresse refusée (%s) : ni identifiants, ni « ? », ni « # » — "
                    "seulement https://hôte[:port]" % origine)
    # ⚠️ Un serveur local sans EG_SITE recevrait le jeton de l'entreprise : refusé.
    if u.hostname in ("localhost", "127.0.0.1", "::1"):
        raise Arret("adresse refusée (%s) : %s est un serveur local, et sans EG_SITE c'est le jeton de l'entreprise "
                    "qui y partirait. Pour le serveur d'essai : EG_SITE=%s EG_JETON_ESSAI=… (acces_base.py)."
                    % (origine, brut, brut.rstrip("/")))
    # ⚠️ En http, le jeton passerait en clair sur le réseau.
    if u.scheme == "http":
        raise Arret("adresse refusée (%s) : %s est en http, le jeton y passerait en clair. "
                    "https seulement (le serveur d'essai : EG_SITE)." % (origine, brut))
    if brut.rstrip("/") != SITE:
        raise Arret("adresse refusée (%s) : %s n'est pas l'adresse de l'entreprise dans le logiciel (%s, profil de "
                    "l'entreprise) — le jeton d'Eve n'y part pas." % (origine, brut, SITE))
    return brut.rstrip("/"), origine


class _SansRedirection(urllib.request.HTTPRedirectHandler):
    """⚠️ Aucune redirection : urllib renverrait l'en-tête Authorization — le
    jeton — à l'adresse de destination, quelle qu'elle soit, et changerait un
    POST en GET. Une redirection devient une erreur : vérifier --url.
    """

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


OUVREUR = urllib.request.build_opener(_SansRedirection)


def decoder(octets):
    """Le corps d'une réponse : du JSON (montants en Decimal), sinon le texte."""
    brut = (octets or b"").decode("utf-8", "replace")
    try:
        return json.loads(brut, parse_float=Decimal)
    except ValueError:
        return brut


def apercu(reponse):
    """Deux cents caractères d'une réponse, pour un message — jamais le jeton,
    que le serveur ne renvoie pas.
    """
    if isinstance(reponse, (dict, list)):
        brut = json.dumps(reponse, ensure_ascii=False, default=str)
    else:
        brut = re.sub(r"<[^>]+>", " ", str(reponse))
    return " ".join(brut.split())[:200]


def desactivee(reponse):
    """Le 503 d'une comptabilité fermée par son réglage — « Comptabilité
    fermée. » ou « Comptabilité désactivée » : un réglage à corriger, pas une
    panne passagère, donc jamais de second essai.
    Le serveur n'en dit pas plus à qui l'appelle ; la raison est dans son
    journal. (« Comptabilité indisponible : la base ne répond pas », lui, est
    passager.)
    """
    bas = apercu(reponse).lower()
    return any(m in bas for m in ("désactiv", "desactiv", "fermée", "fermee"))


def patienter(pourquoi, pause=PAUSE):
    print("  … %s — second essai dans %d s%s."
          % (pourquoi, pause, " (le serveur peut tarder à s'éveiller)" if pause == PAUSE else ""))
    sys.stdout.flush()
    time.sleep(pause)


def appeler(url, cle_jeton, methode, route, corps=None, rejouable=True, type_corps=None, pause=PAUSE):
    """(statut, réponse) d'une route /api/compta/*.

    Le jeton part dans l'en-tête Authorization et ne s'affiche jamais. Un second essai, après PAUSE secondes,
    quand la requête n'est sûrement pas passée — connexion refusée, 502, 503 hors « comptabilité désactivée ».
    Après un délai dépassé ou une connexion coupée, seule une requête `rejouable` recommence : une écriture a
    peut-être été faite, et on le dit plutôt que de la refaire.

    `corps` est déjà en octets : du JSON, sauf `type_corps` — BINAIRE pour le PDF d'une facture, envoyé tel quel
    (voir `envoyer_piece()`). `pause` : les secondes avant le second essai (PAUSE_PIECE pour une pièce : le
    serveur occupé demande de renvoyer dans 3 secondes). Sans eux, rien ne change.
    """
    # Le nom de l'entreprise passe en ASCII : un en-tête HTTP ne porte pas n'importe quel caractère.
    entetes = {"Authorization": "Bearer " + cle_jeton, "Accept": "application/json",
               "User-Agent": "compta_base.py (%s)" % entreprise.sans_accent(entreprise.NOM_COURT)}
    if corps is not None:
        entetes["Content-Type"] = type_corps or "application/json; charset=utf-8"
    for essai in (1, 2):
        req = urllib.request.Request(url + route, data=corps, headers=entetes, method=methode)
        try:
            with OUVREUR.open(req, timeout=DELAI) as r:
                return r.status, decoder(r.read())
        except urllib.error.HTTPError as e:
            try:
                reponse = decoder(e.read())
            except (OSError, http.client.HTTPException):
                reponse = ""
            passager = ((e.code in (502, 503) and not desactivee(reponse))
                        or (e.code == 504 and rejouable))
            if essai == 1 and passager:
                patienter("le serveur répond %d" % e.code, pause)
                continue
            return e.code, reponse
        except urllib.error.URLError as e:
            # La requête n'est pas partie — connexion refusée, nom inconnu, délai de connexion : la rejouer est
            # toujours sans danger.
            if essai == 1:
                patienter("connexion impossible (%s)" % e.reason, pause)
                continue
            raise Injoignable("%s injoignable : %s" % (url, e.reason)) from None
        except (TimeoutError, ConnectionError, http.client.HTTPException) as e:
            # La requête est partie, la réponse n'est pas venue.
            quoi = "%s %s" % (type(e).__name__, e)
            if essai == 1 and rejouable:
                patienter("pas de réponse (%s)" % quoi, pause)
                continue
            if rejouable:
                raise Injoignable("%s ne répond pas : %s" % (url, quoi)) from None
            raise Injoignable(
                "pas de réponse après l'envoi d'une écriture (%s) : le serveur a peut-être "
                "écrit ce lot. Relancer la même commande est sans danger — l'import est "
                "idempotent, ce qui est déjà écrit comptera comme inchangé." % quoi) from None
    raise Injoignable("%s ne répond pas" % url)  # jamais atteint


def refus(statut, reponse):
    """Le message d'un refus du serveur, en clair."""
    detail = apercu(reponse)
    if 300 <= statut < 400:
        return ("le serveur répond par une redirection (%d), refusée : le jeton ne suit jamais "
                "une redirection. Vérifier --url (https://hôte, sans chemin)." % statut)
    if statut == 401:
        if _en_essai(_acces_base()):
            return ("401 : le serveur d'essai refuse le jeton d'essai. Vérifier EG_JETON_ESSAI "
                    "(le jeton de l'entreprise d'essai, jamais celui de l'entreprise).")
        return ("401 : jeton absent ou refusé par le serveur. Vérifier le jeton d'Eve : "
                "python scripts/acces_base.py --verifier (révoqué : en créer un dans Entrepreneur Général, "
                "« Mon entreprise » → « Adjointe », et le remplacer dans acces_base.env).")
    if statut == 404:
        return ("404 : la route n'existe pas sur ce serveur — vérifier l'adresse (profil de l'entreprise, "
                "« logiciel »).")
    if statut == 413:
        return "413 : envoi trop gros pour le serveur (5 Mo au plus par lot)."
    if statut == 429:
        return ("429 : trop d'essais depuis ce poste — dix jetons refusés en 15 minutes "
                "bloquent l'adresse. Vérifier le jeton d'Eve, puis attendre 15 minutes avant de relancer.")
    if statut == 503 and desactivee(reponse):
        return ("503 : la comptabilité est fermée par un réglage du logiciel, pas une panne passagère : "
                "le noter dans Clara\\besoins_base_EG.md et le dire au Répondant, qui le signale au soutien "
                "d'Entrepreneur Général.")
    return "le serveur répond %d : %s" % (statut, detail or "(corps vide)")


def importer(url, cle_jeton, source, factures, simulation=True):
    """POST /api/compta/import, par lots de LOT factures. Rend, lot après lot,
    (numéro du lot, nombre de lots, factures du lot, réponse contrôlée).

    Chaque lot est une requête. Si un lot échoue, ceux d'avant sont passés (et écrits, hors simulation) et ceux
    d'après ne sont pas partis : relancer est sans danger, l'import étant idempotent.
    """
    route = ROUTE_IMPORT + ("?simulation=1" if simulation else "")
    lots = [factures[i:i + LOT] for i in range(0, len(factures), LOT)]
    for n, lot in enumerate(lots, 1):
        corps = json.dumps({"source": source, "factures": lot}, ensure_ascii=False,
                           separators=(",", ":")).encode("utf-8")
        if len(corps) > LIMITE_CORPS:
            raise Arret("le lot %d pèse %d octets, au-delà des %d que le serveur accepte."
                        % (n, len(corps), LIMITE_CORPS))
        # Une simulation n'écrit rien : la rejouer est toujours sans danger.
        statut, rep = appeler(url, cle_jeton, "POST", route, corps, rejouable=simulation)
        if not 200 <= statut < 300:
            raise Arret("lot %d/%d : %s" % (n, len(lots), refus(statut, rep)))
        controler_import(rep, simulation, n, len(lots))
        yield n, len(lots), lot, rep


def controler_import(rep, simulation, n, total):
    """La réponse d'un lot tient-elle le contrat ? Sinon, arrêt — en premier lieu
    si le serveur n'a pas fait la simulation qu'on lui demandait.
    """
    ou = "lot %d/%d" % (n, total)
    if not isinstance(rep, dict):
        raise Arret("%s : réponse illisible — %s" % (ou, apercu(rep)))
    if rep.get("simulation") is not simulation:
        if simulation:
            raise Arret("%s : le serveur n'a PAS confirmé la simulation (simulation = %r) — "
                        "il a peut-être ÉCRIT. Regarder compta_changements avant toute autre "
                        "chose." % (ou, rep.get("simulation")))
        raise Arret("%s : le serveur répond simulation = %r à une écriture — rien n'est écrit ?"
                    % (ou, rep.get("simulation")))
    for k in ("ajoutees", "modifiees", "inchangees"):
        if not isinstance(rep.get(k), int) or isinstance(rep.get(k), bool) or rep[k] < 0:
            raise Arret("%s : « %s » manque ou n'est pas un entier — %s" % (ou, k, apercu(rep)))
    # « retirees », « protegees », « deplacees » : les factures que l'import laisse telles quelles pour respecter la
    # page (voir LAISSEES). Un serveur qui ne les rend pas les fait valoir 0.
    for k in LAISSEES:
        v = rep.get(k, 0)
        if not isinstance(v, int) or isinstance(v, bool) or v < 0:
            raise Arret("%s : « %s » n'est pas un entier — %s" % (ou, k, apercu(rep)))
    if not isinstance(rep.get("erreurs"), list):
        raise Arret("%s : « erreurs » manque ou n'est pas une liste — %s" % (ou, apercu(rep)))


def dire_erreur(e):
    """Une erreur rendue par l'import, en une ligne : la clé, puis la raison.

    Le serveur écrit chaque refus {index, cle, raison} : sans « raison », la ligne montrerait le JSON brut de
    l'erreur. ⚠️ La raison cite souvent une AUTRE clé (« déjà en base à la casse près, sous la clé « … » ») : coupée
    trop court, elle s'arrêterait au milieu. 600 caractères suffisent à deux clés et à la phrase entière.
    """
    if isinstance(e, dict):
        quoi = next((e[k] for k in ("raison", "erreur", "motif", "message", "error") if e.get(k)), None)
        quoi = quoi if quoi is not None else apercu(e)
        return ("%s — %s" % (e["cle"], quoi) if e.get("cle") else str(quoi))[:600]
    return str(e)[:600]


def factures_de_la_base(url, cle_jeton, retirees=False):
    """GET /api/compta/factures : la liste des factures, telle que la base la rend.
    Avec retirees=True (?retirees=1), les factures retirées dans la page aussi,
    chacune marquée « retiree » et portant « anciennes_cles », les clés qu'elle
    avait avant une correction de la page ; un serveur qui ignore la demande ne
    rend que les factures en service, sans ces marques.
    """
    route = ROUTE_FACTURES + ("?retirees=1" if retirees else "")
    statut, rep = appeler(url, cle_jeton, "GET", route)
    if statut != 200:
        raise Arret(refus(statut, rep))
    if not isinstance(rep, dict) or not isinstance(rep.get("factures"), list):
        raise Arret("factures de la base illisibles : %s" % apercu(rep))
    return rep["factures"], rep.get("nombre")


# ---------------------------------------------------------------- comparer

def meme(champ, a, b):
    """Deux valeurs d'un champ sont-elles la même ? Les montants en valeur —
    « 1234.5 » et « 1234.50 » sont le même montant —, les textes au NFC près, et
    sinon à l'octet près (null et « » se valent : la base écrit « » par défaut).
    ⚠️ Le NFC : le serveur y ramène tous les textes d'une facture ; un texte aux
    accents décomposés dans la saisie — un copier-coller venu d'un PDF ou d'un
    Mac — est en base sous sa forme composée, et ce n'est pas une différence.
    """
    if champ in MONTANTS:
        if a is None or b is None:
            return a is None and b is None
        try:
            return decimal_souple(a) == decimal_souple(b)
        except ValueError:
            return False
    a = a if a is not None else ""
    b = b if b is not None else ""
    if isinstance(a, str) and isinstance(b, str):
        return unicodedata.normalize("NFC", a) == unicodedata.normalize("NFC", b)
    return a == b


# ------------------------------------------------ une facture à la fois : inscrire, chercher
# Tout se passe dans la base. `inscrire` y écrit UNE facture, par la route de l'import et par les règles de
# `retenir()` et `finir()` ; `chercher` la lit.

QUI_MAX = 60  # caractères du nom de qui demande la saisie
MOT_DU_SERVEUR = OrderedDict([  # ce que l'import fait (ou ferait) de la facture
    ("ajoutees", "AJOUTÉE"), ("modifiees", "MODIFIÉE"), ("inchangees", "INCHANGÉE"),
    ("retirees", "RETIRÉE"), ("protegees", "PROTÉGÉE"), ("deplacees", "DÉPLACÉE"),
])


class Saisie:
    """Une facture tapée à la commande (`inscrire`) : l'interface qu'attendent
    `retenir()` et `finir()` — retenues, refus, remarques.
    """

    genre = "saisie"

    def __init__(self, qui):
        self.qui = qui
        self.retenues = []
        self.refus = []
        self.remarques = OrderedDict()  # ce qui mérite un regard (⚠️)
        self.infos = []  # ce que la saisie a déduit d'elle-même (·)

    def refuser(self, ligne, qui, motif):
        self.refus.append((ligne, qui, motif))

    def remarquer(self, motif, ligne, qui=""):
        self.remarques.setdefault(motif, []).append((ligne, qui))

    @property
    def factures(self):
        return [f for _, f in self.retenues]

    @property
    def source(self):
        """Ce que la base retiendra de l'origine de l'écriture : qui l'a demandée,
        et depuis quel poste. Court : QUI_MAX tient sous SOURCE_MAX.
        """
        poste = (os.environ.get("USERNAME") or os.environ.get("COMPUTERNAME") or "?")[:40]
        return "saisie de %s — compta_base.py inscrire, poste %s" % (self.qui, poste)


def lien_sharepoint(chemin):
    """Le lien qui ouvre la pièce dans OneDrive, pour qui a accès au dossier partagé — `chemin` relatif au dossier
    partagé (« Dossier Clients\\…\\x.pdf »). « » sans chemin, ou si le profil de l'entreprise ne dit pas où est le
    partage (« microsoft365 ») : c'est `entreprise.lien_onedrive()` qui le fabrique.
    """
    return entreprise.lien_onedrive(chemin)


def section_du_chemin(chemin):
    """Le code de la section que nomme le dossier de la pièce, ou None :
    « …\\07. Facture\\SECTION 10A — GYPSE, JOINTS ET PEINTURE\\x.pdf » → « 10A ».
    """
    for seg in reversed(chemin.split("\\")[:-1]):
        m = re.match(r"SECTION\s+([0-9]{1,2}[Aa]?)(?![0-9A-Za-z])", seg, re.IGNORECASE)
        if m:
            return code_section(m.group(1))
    return None


def nom_simple(s):
    """Un nom réduit à ses lettres et à ses chiffres, sans accents ni casse : « Client-Exemple », « client
    exemple » et « CLIENT EXEMPLE » donnent tous « clientexemple »."""
    s = unicodedata.normalize("NFD", s or "")
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    return re.sub(r"[\W_]+", "", s.casefold())


def reperer(valeur, valeurs):
    """(écrite telle quelle dans la base ?, [les écritures proches]) : le même nom à la
    casse, aux accents ou à la ponctuation près d'abord, puis les plus voisins.
    """
    nfc = lambda v: unicodedata.normalize("NFC", v)  # noqa: E731
    valeurs = sorted({nfc(v) for v in valeurs if isinstance(v, str) and v})
    if nfc(valeur) in valeurs:
        return True, []
    par_simple = OrderedDict()
    for v in valeurs:
        par_simple.setdefault(nom_simple(v), []).append(v)
    simple = nom_simple(valeur)
    proches = list(par_simple.get(simple, []))
    for s, vs in par_simple.items():
        if min(len(s), len(simple)) >= 5 and (s in simple or simple in s):
            proches += [v for v in vs if v not in proches]
    for s in difflib.get_close_matches(simple, list(par_simple), n=3, cutoff=0.75):
        proches += [v for v in par_simple[s] if v not in proches]
    return False, proches[:5]


def facture_saisie(a):
    """La facture tapée à la commande, ramenée au contrat par les règles de
    `retenir()` et `finir()` : (saisie, facture, ou None si elle est refusée).

    La section se lit aussi dans le chemin : --section peut s'en passer, et une section qui contredit le dossier
    de la pièce est refusée.
    """
    sai = Saisie(texte(a.qui))
    motifs = []
    fournisseur, numero = texte(a.fournisseur), texte(a.numero)
    qui = designation(fournisseur, numero)
    date = essayer(motifs, date_iso, a.date)
    montants = {k: essayer(motifs, montant, getattr(a, k), k) for k in MONTANTS}
    brut, chemin = texte(a.chemin), None
    if not brut:
        motifs.append("chemin vide — il fait partie de la clé de la facture")
    else:
        chemin = essayer(motifs, chemin_canonique, brut)
        if chemin and chemin != brut:
            sai.infos.append("chemin ramené à sa forme canonique")
    du_chemin = section_du_chemin(chemin) if chemin else None
    section = code_section(a.section) if texte(a.section) else (du_chemin or "")
    if texte(a.section) and du_chemin and section != du_chemin:
        motifs.append("section %s, mais la pièce est rangée sous la SECTION %s — l'une des deux "
                      "se trompe" % (section, du_chemin))
    elif not texte(a.section) and du_chemin:
        sai.infos.append("section %s, lue dans le dossier de la pièce" % du_chemin)
    if not fournisseur:
        motifs.append("fournisseur vide")
    if not texte(a.chantier):
        motifs.append("chantier vide — « Inventaire » pour le stock d'atelier")
    retenir(sai, None, qui, {
        "date": date, "fournisseur": fournisseur, "numero": numero,
        "chantier": texte(a.chantier), "section": section, "montants": montants,
        "extra": texte(a.extra), "verifie": texte(a.verifie), "confiance": texte(a.confiance),
        "note": texte(a.note), "chemin": chemin,
    }, motifs)
    finir(sai)
    return sai, (sai.factures[0] if sai.factures else None)


def afficher_facture(f, retrait="  "):
    """Une facture, champ par champ — ses montants compris : c'est elle qu'on relit."""
    m = lambda k: "—" if f.get(k) is None else argent(decimal_souple(f[k])) + " $"  # noqa: E731
    print("%sdate        %s" % (retrait, f.get("date") or "—"))
    print("%sfournisseur %s" % (retrait, f.get("fournisseur") or "—"))
    print("%snuméro      %s" % (retrait, f.get("numero") or "—"))
    print("%schantier    %s" % (retrait, f.get("chantier") or "—"))
    print("%ssection     %s" % (retrait, f.get("section") or "—"))
    print("%smontants    sous-total %s · TPS %s · TVQ %s · total %s"
          % (retrait, m("sous_total"), m("tps"), m("tvq"), m("total")))
    print("%sfiabilité   %s · vérifiée %s · extra %s"
          % (retrait, f.get("confiance") or "—", f.get("verifie") or "non", f.get("extra") or "non"))
    if f.get("note"):
        print("%snote        %s" % (retrait, f["note"]))
    print("%spièce       %s" % (retrait, f.get("chemin") or "—"))
    if f.get("chemin") and lien_sharepoint(f["chemin"]):
        print("%slien        %s" % (retrait, lien_sharepoint(f["chemin"])))


def controler_saisie(a, f, toutes):
    """Les contrôles de `inscrire` contre la base, dits un à un : rend ce qui bloquerait
    --ecrire. Chaque blocage se lève par son option, jamais en silence.
    """
    bloquants = []
    en_service = [x for x in toutes if isinstance(x, dict) and not x.get("retiree")]
    print("\n  Contrôles")
    if piece_existe(f["chemin"]):
        print("    ✓ pièce présente sur ce poste")
    elif a.sans_piece:
        print("    ⚠️ pièce introuvable sur ce poste — acceptée quand même (--sans-piece)")
    else:
        print("    ✗ pièce introuvable sur ce poste, sous %s" % GENERAL)
        bloquants.append("pièce introuvable : ranger d'abord le PDF à ce chemin — ou --sans-piece, "
                         "si elle viendra plus tard")
    for champ, option, leve in (("fournisseur", "--nouveau-fournisseur", a.nouveau_fournisseur),
                                ("chantier", "--nouveau-chantier", a.nouveau_chantier)):
        v = f[champ]
        present, proches = reperer(v, [x.get(champ) for x in en_service])
        dits = ", ".join("« %s »" % p for p in proches)
        if present:
            n = sum(1 for x in en_service if meme(champ, x.get(champ), v))
            print("    ✓ %s « %s », tel que la base l'écrit (%d facture(s))" % (champ, v, n))
        elif leve:
            print("    ⚠️ %s « %s » absent de la base — écrit tel quel (%s)%s"
                  % (champ, v, option, " ; proches : " + dits if dits else ""))
        else:
            print("    ✗ %s « %s » absent de la base%s" % (champ, v, " — elle écrit : " + dits if dits else ""))
            bloquants.append("%s « %s » inconnu de la base%s : reprendre son écriture, sinon les "
                             "sommaires en feraient deux — ou %s s'il est vraiment nouveau"
                             % (champ, v, " (%s)" % dits if dits else "", option))
    numero = f["numero"].casefold()
    if numero:
        autres = [x for x in toutes if isinstance(x, dict) and x.get("cle") != f["cle"]
                  and texte(x.get("numero")).casefold() == numero]
        jumelles = [x for x in autres if nom_simple(x.get("fournisseur")) == nom_simple(f["fournisseur"])]
        for x in jumelles[:5]:
            print("    %s même fournisseur, même numéro, autre clé : %s · %s · total %s%s"
                  % ("⚠️" if a.jumelle else "✗", x.get("date"), x.get("chantier") or "—",
                     "—" if x.get("total") is None else argent(decimal_souple(x["total"])) + " $",
                     " · RETIRÉE" if x.get("retiree") else ""))
            print("        %s" % x.get("chemin"))
        if jumelles and not a.jumelle:
            bloquants.append("même fournisseur et même numéro déjà en base sous une autre clé : la "
                             "même facture compterait deux fois. Changer la date, le numéro ou le "
                             "chemin d'une facture se fait dans la page (Corriger) ; une vraie "
                             "jumelle — une facture répartie sur deux chantiers — s'écrit avec --jumelle")
        for x in [x for x in autres if x not in jumelles][:3]:
            if len(numero) >= 4:
                print("    ⚠️ même numéro chez un autre fournisseur : %s · %s · %s"
                      % (x.get("date"), x.get("fournisseur"), x.get("chantier") or "—"))
        if not autres:
            if any(isinstance(x, dict) and x.get("cle") == f["cle"] for x in toutes):
                print("    ✓ numéro « %s » : en base sous cette clé même, et nulle part ailleurs"
                      % f["numero"])
            else:
                print("    ✓ numéro « %s » pas encore en base" % f["numero"])
    return bloquants


def importer_une(url, cle_jeton, source, f, simulation):
    """POST /api/compta/import pour UNE facture : la réponse du serveur, contrôlée."""
    rep = None
    for _, _, _, rep in importer(url, cle_jeton, source, [f], simulation):
        pass
    return rep


def verdict(rep):
    """(ce que l'import fait de la facture, en un mot ; l'explication) — une facture
    tombe dans exactement un compte, ou dans les erreurs.
    """
    if rep["erreurs"]:
        return "REFUSÉE", "le serveur : %s" % dire_erreur(rep["erreurs"][0])
    comptes = [k for k in MOT_DU_SERVEUR if rep.get(k)]
    if len(comptes) != 1 or rep[comptes[0]] != 1:
        return "ILLISIBLE", "réponse du serveur inattendue : %s" % apercu(rep)
    k = comptes[0]
    return MOT_DU_SERVEUR[k], (DIRE_LAISSEES[k][2] % 1 if k in DIRE_LAISSEES else "")


def cmd_inscrire(a):
    url, d_ou_url = adresse(a.url)
    simulation = not a.ecrire
    qui = texte(a.qui)
    if not qui or longueur_js(qui) > QUI_MAX or any(ord(ch) < 32 for ch in qui):
        raise Arret("--qui : le nom de qui demande la saisie (« Éric (comptable, <poste>) »), "
                    "%d caractères au plus." % QUI_MAX)
    sai, f = facture_saisie(a)
    print("Inscrire une facture — %s" % ("SIMULATION : rien ne sera écrit" if simulation
                                         else "ÉCRITURE dans la base"))
    print("  serveur : %s (%s)" % (url, d_ou_url))
    print("  source  : %s" % sai.source)
    if f is None:
        for _, _, motifs in sai.refus:
            for motif in motifs.split(" ; "):
                print("  ✗ %s" % motif)
        raise Arret("facture refusée — rien n'est envoyé. Corriger la saisie, puis relancer.")
    print()
    afficher_facture(f)
    print("  clé         %s" % f["cle"])
    for info in sai.infos:
        print("  · %s" % info)
    for motif in sai.remarques:
        if not motif.startswith("pièce introuvable"):  # dite aux contrôles
            print("  ⚠️ %s" % motif)
    cle_jeton, d_ou_jeton = jeton()
    print("  jeton   : %s (jamais affiché)" % d_ou_jeton)

    toutes, _ = factures_de_la_base(url, cle_jeton, retirees=True)
    bloquants = controler_saisie(a, f, toutes)
    rep = importer_une(url, cle_jeton, sai.source, f, simulation=True)
    mot, pourquoi = verdict(rep)
    print("\n  Le serveur (simulation) : la facture serait %s." % mot)
    if pourquoi:
        print("      %s" % pourquoi)
    avant = next((x for x in toutes if isinstance(x, dict) and x.get("cle") == f["cle"]), None)
    if mot == "MODIFIÉE" and avant:
        for c in CHAMPS[1:]:
            if not meme(c, avant.get(c), f[c]):
                print("      %-12s %s  →  %s" % (c, avant.get(c) if avant.get(c) not in (None, "") else "—",
                                                 f[c] if f[c] not in (None, "") else "—"))
    if mot == "INCHANGÉE":
        print("  Déjà en base, identique : rien à écrire.")
        if not simulation:
            ranger_piece(url, cle_jeton, f["chemin"])
        return 0
    if mot in ("REFUSÉE", "ILLISIBLE"):
        print("  Rien n'est écrit : corriger la saisie d'après la réponse du serveur.")
        return 1
    if mot not in ("AJOUTÉE", "MODIFIÉE"):
        print("  Rien ne s'écrira par cette voie : c'est la page qui tranche "
              "(%s/comptabilite/)." % SITE)
        return 1
    if bloquants:
        print("\n  %s — rien n'est écrit :" % ("--ecrire serait refusé" if simulation else "Refusé"))
        for b in bloquants:
            print("    - %s" % b)
        return 1
    if simulation:
        print("\n  (simulation — rien n'a été écrit ; la même commande avec --ecrire pour de vrai)")
        return 0

    rep = importer_une(url, cle_jeton, sai.source, f, simulation=False)
    mot, pourquoi = verdict(rep)
    print("\n  Écrit par le serveur : la facture est %s." % mot)
    if pourquoi:
        print("      %s" % pourquoi)
    if mot not in ("AJOUTÉE", "MODIFIÉE", "INCHANGÉE"):
        return 1
    en_base = next((x for x in factures_de_la_base(url, cle_jeton)[0]
                    if isinstance(x, dict) and x.get("cle") == f["cle"]), None)
    if en_base is None:
        print("  ⚠️ relue en base : la clé est introuvable — vérifier dans la page.")
        return 1
    ecarts = [c for c in CHAMPS if not meme(c, f[c], en_base.get(c))]
    if ecarts:
        print("  ⚠️ relue en base : %s diffère(nt) de la saisie — vérifier dans la page." % ", ".join(ecarts))
        return 1
    print("  Relue en base : identique à la saisie.")
    ranger_piece(url, cle_jeton, f["chemin"])
    if url == SITE:
        rafraichir_fichiers_vivants()
    else:
        print("  · serveur d'essai : les fichiers vivants comptables ne sont pas touchés.")
    return 0


def poste_qui_mene():
    """La clé du poste qui mène : le Serveur local, s'il y en a un au profil, sinon le poste du Répondant, sinon le
    premier poste du profil ; « » sans poste au profil."""
    if entreprise.cle_du_serveur():
        return entreprise.cle_du_serveur()
    for p in entreprise.postes():
        if (entreprise.personne_du_poste(p["cle"]).get("role") or "").lower() == "repondant":
            return p["cle"].lower()
    postes = entreprise.postes()
    return postes[0]["cle"].lower() if postes else ""


def rafraichir_fichiers_vivants():
    """Après une facture écrite : Equipe_IA\\Fichiers vivants comptables suit la base, tout seul. Un échec ne défait
    rien — la facture est en base, qui fait foi.

    Ces fichiers ont un seul écrivain : l'Éric du poste qui mène (le Serveur local, sinon le poste du Répondant :
    poste_qui_mene). Ailleurs, rien ici, et on le dit : il les refait à sa veille suivante, avec
    `fichiers_vivants_compta.py --ecrire`, qui ne réécrit que si la base a changé. Un profil sans poste : ce poste-ci
    mène.
    """
    avant = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        if ICI not in sys.path:
            sys.path.insert(0, ICI)
        mene = poste_qui_mene()
        if mene and entreprise.cle_du_poste_de_la_session() != mene:
            print("  · fichiers vivants comptables : l'Éric du poste qui mène (« %s ») les refait ; il en est le seul "
                  "écrivain." % mene)
            return
        import fichiers_vivants_compta as fv
        for nom, etat in fv.ecrire_depuis_la_base():
            print("  · %s : %s" % (nom, etat))
    except Exception as e:  # jamais au prix de la facture écrite
        print("  ⚠️ fichiers vivants comptables non mis à jour (%s) — l'Éric du poste qui mène les refera à sa veille "
              "suivante." % e)
    finally:
        sys.dont_write_bytecode = avant


def cmd_chercher(a):
    criteres = [(a.numero, "numéro"), (a.fournisseur, "fournisseur"), (a.chantier, "chantier"),
                (a.date, "date")]
    if not any(texte(v) for v, _ in criteres):
        raise Arret("chercher : au moins un critère — --numero, --fournisseur, --chantier ou --date.")
    url, d_ou_url = adresse(a.url)
    cle_jeton, _ = jeton()
    # Toujours avec les retirées : une recherche qui ne trouve qu'une facture retirée le dit, au lieu de « 0 facture »
    toutes, _ = factures_de_la_base(url, cle_jeton, retirees=True)
    numero, date = texte(a.numero).casefold(), texte(a.date)
    fournisseur, chantier = nom_simple(texte(a.fournisseur)), nom_simple(texte(a.chantier))

    def garde(x):
        return (isinstance(x, dict)
                and (not numero or numero in texte(x.get("numero")).casefold())
                and (not fournisseur or fournisseur in nom_simple(x.get("fournisseur")))
                and (not chantier or chantier in nom_simple(x.get("chantier")))
                and (not date or texte(x.get("date")).startswith(date)))

    correspondent = [x for x in toutes if garde(x)]
    trouvees = [x for x in correspondent if a.retirees or not x.get("retiree")]
    cachees = len(correspondent) - len(trouvees)
    print("Chercher dans la base — %s (%s) · %s"
          % (url, d_ou_url, " · ".join("%s « %s »" % (n, texte(v)) for v, n in criteres if texte(v))))
    print("  %d facture(s)%s%s" % (len(trouvees), ", retirées comprises" if a.retirees else "",
                                   (" — et %d retirée(s) dans la page qui correspondent : --retirees pour la voir"
                                    % cachees) if cachees else ""))
    for x in trouvees[:a.limite]:
        total = "—" if x.get("total") is None else argent(decimal_souple(x["total"])) + " $"
        print("\n  %s  %s  n° %s  %s" % (x.get("date"), x.get("fournisseur") or "—", x.get("numero") or "—",
                                         total))
        print("      %s · section %s · %s%s%s" % (
            x.get("chantier") or "—", x.get("section") or "—", x.get("confiance") or "—",
            " · écrite par la page" if x.get("source") == SOURCE_PAGE else "",
            " · RETIRÉE" if x.get("retiree") else ""))
        print("      %s" % x.get("chemin"))
        if x.get("chemin") and lien_sharepoint(x["chemin"]):
            print("      %s" % lien_sharepoint(x["chemin"]))
    if len(trouvees) > a.limite:
        print("\n  … et %d autre(s) — --limite pour en voir plus" % (len(trouvees) - a.limite))
    return 0


# ------------------------------------------------ le PDF de chaque facture, dans la base : `pieces`
# Tout va dans la base : le serveur garde le PDF d'une facture sous le chemin de la facture ; ce qui suit l'y envoie,
# tel quel, par le jeton.

def cle_piece(chemin):
    """La clé d'un chemin parmi les pièces de la base, comme au serveur : en NFC et en minuscules — les chemins
    Windows ignorent la casse, et un même nom arrive composé ou décomposé.
    """
    return unicodedata.normalize("NFC", chemin or "").lower()


def fichier_piece(chemin):
    """Le fichier d'une pièce sur ce poste, dans le dossier partagé, préfixé de \\\\?\\ comme dans `piece_existe()` (un
    chemin de plus de 260 caractères se lit quand même) ; None si le chemin sortirait du dossier partagé.
    """
    racine = os.path.abspath(GENERAL)
    p = os.path.abspath(os.path.join(racine, chemin))
    if not os.path.normcase(p).startswith(os.path.normcase(racine).rstrip("\\") + "\\"):
        return None
    if os.name == "nt" and re.match(r"^[A-Za-z]:\\", p):
        p = "\\\\?\\" + p
    return p


def taille_lisible(n):
    """Des octets, lisibles : « 812 octets », « 37 Ko », « 2,4 Mo », comme la page."""
    n = int(n or 0)
    if n < 1024:
        return "%d octets" % n
    if n < 1048576:
        return "%d Ko" % max(1, int(round(n / 1024.0)))
    return "{:,.1f} Mo".format(n / 1048576.0).replace(",", " ").replace(".", ",")


def pieces_de_la_base(url, cle_jeton):
    """GET /api/compta/pieces → ({clé du chemin: pièce}, octets permis par pièce, {utilise, max}). Chaque pièce
    porte l'empreinte (sha256) de son contenu : un PDF du poste déjà dans la base ne repart pas.
    """
    statut, rep = appeler(url, cle_jeton, "GET", ROUTE_PIECES)
    if statut == 404:
        raise Arret("404 : ce serveur ne garde pas les pièces (%s) — vérifier l'adresse (profil de l'entreprise, "
                    "« logiciel »)." % ROUTE_PIECES)
    if statut != 200:
        raise Arret(refus(statut, rep))
    if not isinstance(rep, dict) or not isinstance(rep.get("pieces"), list):
        raise Arret("pièces de la base illisibles : %s" % apercu(rep))
    en_base = {cle_piece(p["chemin"]): p for p in rep["pieces"]
               if isinstance(p, dict) and isinstance(p.get("chemin"), str)}
    maxi = rep.get("maxFichier")
    maxi = maxi if isinstance(maxi, int) and not isinstance(maxi, bool) and maxi > 0 else PIECE_MAX
    return en_base, maxi, rep.get("espace") if isinstance(rep.get("espace"), dict) else {}


def examiner_piece(chemin, en_base, maxi):
    """Où en est le PDF d'une facture, par rapport à la base → {chemin, etat, taille, local, empreinte,
    raison}. etat : « nouvelle » (la base n'a pas ce chemin), « changee » (elle l'a, avec un autre contenu),
    « deja » (le même contenu), « introuvable » (pas sur ce poste), « vide », « trop_gros », « hors » (un chemin
    que le serveur refuserait, ou qui sortirait du dossier partagé).

    Le fichier n'est lu que s'il le faut — quand la base a ce chemin, de la même taille : un fichier « en ligne
    seulement » de OneDrive se télécharge à la lecture.
    """
    x = {"chemin": chemin, "etat": "", "taille": 0, "local": None, "empreinte": None, "raison": "",
         "maxi": maxi}
    try:
        if chemin_canonique(chemin) != chemin:
            x["etat"], x["raison"] = "hors", "pas sous sa forme canonique : le serveur le refuserait"
            return x
    except ValueError as e:
        x["etat"], x["raison"] = "hors", str(e)
        return x
    x["local"] = fichier_piece(chemin)
    if x["local"] is None:
        x["etat"] = "hors"
        return x
    try:
        if not os.path.isfile(x["local"]):
            x["etat"] = "introuvable"
            return x
        x["taille"] = os.path.getsize(x["local"])
        mtime = os.path.getmtime(x["local"])
    except OSError as e:
        x["etat"], x["raison"] = "introuvable", "illisible : %s" % (e.strerror or e)
        return x
    b = en_base.get(cle_piece(chemin))
    if not x["taille"]:
        x["etat"] = "vide"
    elif x["taille"] > maxi:
        x["etat"], x["raison"] = "trop_gros", "%s ; %s au plus par pièce" % (
            taille_lisible(x["taille"]), taille_lisible(maxi))
    elif b is None:
        x["etat"] = "nouvelle"
    elif b.get("taille") != x["taille"]:
        x["etat"] = "conflit" if plus_recente_en_base(b, mtime) else "changee"
    else:
        try:
            x["empreinte"] = hashlib.sha256(lire_octets(x["local"])).hexdigest()
        except Arret as e:
            x["etat"], x["raison"] = "introuvable", str(e)
            return x
        x["etat"] = "deja" if x["empreinte"] == b.get("empreinte") else ("conflit" if plus_recente_en_base(b, mtime) else "changee")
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


def refus_piece(statut, reponse):
    """Le refus d'un envoi de pièce, en une ligne : le texte du serveur (« 415 : Ce fichier est un programme… »),
    ou l'explication de `refus()` pour l'accès (401, 429), une redirection ou la comptabilité fermée.
    """
    if statut is None:
        return str(reponse)
    if statut in (401, 429) or 300 <= statut < 400 or (statut == 503 and desactivee(reponse)):
        return refus(statut, reponse).rstrip(".")
    return "%d : %s" % (statut, apercu(reponse).rstrip(".") or "(corps vide)")


def envoyer_piece(url, cle_jeton, x):
    """Envoie la pièce examinée `x` (« nouvelle » ou « changee ») : le PDF, tel quel (BINAIRE), sous le chemin
    de la facture. Le serveur occupé (503 : deux envois à la fois au plus) ou injoignable : nouvel essai dans
    PAUSE_PIECE secondes, ESSAIS_PIECE fois au plus — le même contenu sous le même chemin ne s'écrit jamais deux
    fois. Rend `x`, son état devenu « envoyee », « remplacee » (une nouvelle version : l'ancienne reste 30 jours
    dans la base), « deja », « refusee » ou « echec » ; « code » et « raison » disent un refus, « arret » qu'il
    vaudrait pour toutes les pièces (ARRETS_PIECE, ou la comptabilité fermée). L'empreinte que le serveur rend
    doit être celle des octets envoyés.
    """
    try:
        octets = lire_octets(x["local"])
    except Arret as e:
        x["etat"], x["raison"] = "introuvable", str(e)
        return x
    x["taille"], x["empreinte"] = len(octets), hashlib.sha256(octets).hexdigest()
    route = "%s?chemin=%s" % (ROUTE_PIECES, urllib.parse.quote(x["chemin"], safe=""))
    for essai in range(1, ESSAIS_PIECE + 1):
        try:
            statut, rep = appeler(url, cle_jeton, "POST", route, octets, rejouable=True, type_corps=BINAIRE,
                                  pause=PAUSE_PIECE)
        except Injoignable as e:
            statut, rep = None, str(e)
        if (statut is None or (statut == 503 and not desactivee(rep))) and essai < ESSAIS_PIECE:
            print("  … %s — nouvel essai dans %d s" % (refus_piece(statut, rep), PAUSE_PIECE))
            sys.stdout.flush()
            time.sleep(PAUSE_PIECE)
            continue
        break
    x["code"] = statut
    p = rep.get("piece") if isinstance(rep, dict) else None
    if statut in (200, 201) and isinstance(p, dict):
        if p.get("empreinte") != x["empreinte"]:
            x["etat"], x["raison"] = "echec", "le serveur rend une autre empreinte que celle du fichier : à vérifier"
        else:
            x["etat"] = "deja" if rep.get("deja") else "remplacee" if rep.get("remplace") else "envoyee"
        return x
    x["etat"] = "echec" if statut is None else "refusee"
    x["raison"] = refus_piece(statut, rep)
    x["arret"] = statut in ARRETS_PIECE or (statut == 503 and desactivee(rep))
    return x


def dire_piece(x):
    """Ce qu'il en est d'une pièce, en clair, pour sa ligne."""
    t = taille_lisible(x.get("taille"))
    return {
        "envoyee": "envoyée dans la base (%s)" % t,
        "remplacee": "envoyée dans la base, nouvelle version (%s) ; l'ancienne y reste 30 jours" % t,
        "deja": "déjà dans la base",
        "nouvelle": "à envoyer (%s)" % t,
        "changee": "à envoyer, nouvelle version (%s)" % t,
        "introuvable": "introuvable sur ce poste%s, pas envoyée" % (" (%s)" % x["raison"] if x.get("raison") else ""),
        "vide": "fichier vide, pas envoyée",
        "trop_gros": "trop grosse pour la base (%s ; %s au plus), pas envoyée"
                     % (t, taille_lisible(x.get("maxi"))),
        "hors": "chemin refusé (%s), pas envoyée" % (x.get("raison") or "hors du dossier partagé"),
        "conflit": "la base a une version PLUS RÉCENTE que ce poste (jointe depuis la page ?) : pas envoyée, à trancher",
        "refusee": "REFUSÉE par le serveur (%s)" % x.get("raison"),
        "echec": "PAS ENVOYÉE (%s)" % x.get("raison"),
    }.get(x["etat"], x["etat"])


def ranger_piece(url, cle_jeton, chemin):
    """Après `inscrire --ecrire` : le PDF de la facture dans la base, s'il est sur ce poste et qu'il y manque.
    Une ligne. Un échec ne défait pas la facture écrite : il est dit, avec le rattrapage. Ne lève jamais, sauf
    Ctrl+C.
    """
    try:
        en_base, maxi, _ = pieces_de_la_base(url, cle_jeton)
        x = examiner_piece(chemin, en_base, maxi)
        if x["etat"] in ("nouvelle", "changee"):
            x = envoyer_piece(url, cle_jeton, x)
    except Exception as e:
        x = {"chemin": chemin, "etat": "echec", "raison": str(e), "taille": 0}
    if x["etat"] in ("deja", "envoyee", "remplacee"):
        print("  Pièce : %s." % dire_piece(x))
    elif x["etat"] == "conflit":
        # Pas un échec : la base garde une version plus récente (jointe depuis la page ?).
        print("  Pièce : %s." % dire_piece(x))
        print("      La facture est en base, et la version de la base est gardée ; pour garder plutôt le fichier de "
              "ce poste, le joindre depuis la page (« Joindre », dans la facture) : elle demande de confirmer.")
    else:
        print("  ⚠️ Pièce : %s." % dire_piece(x))
        print("      La facture est en base. Pour rattraper, la cause réglée : compta_base.py pieces --ecrire")


def cmd_pieces(a):
    """Le PDF de chaque facture — en service et retirées — que ce poste a et qui manque à la base. SIMULATION
    par défaut : des comptes, et ce qui partirait ; --ecrire les envoie, un fichier à la fois, en reprenant
    après un 503. Deux factures qui citent le même PDF ne l'envoient qu'une fois.
    """
    url, d_ou_url = adresse(a.url)
    cle_jeton, d_ou_jeton = jeton()
    print("Pièces des factures — %s" % ("ENVOI dans la base, un fichier à la fois" if a.ecrire
                                        else "SIMULATION : rien ne sera envoyé"))
    print("  serveur : %s (%s)" % (url, d_ou_url))
    print("  jeton   : %s (jamais affiché)" % d_ou_jeton)
    toutes = [f for f in factures_de_la_base(url, cle_jeton, retirees=True)[0] if isinstance(f, dict)]
    chantier, date = nom_simple(texte(a.chantier)), texte(a.date)
    if chantier:
        toutes = [f for f in toutes if chantier in nom_simple(f.get("chantier"))]
    if date:
        toutes = [f for f in toutes if texte(f.get("date")).startswith(date)]
    en_base, maxi, espace = pieces_de_la_base(url, cle_jeton)
    par_cle, sans_chemin = OrderedDict(), 0
    for f in toutes:
        c = f.get("chemin") if isinstance(f.get("chemin"), str) else ""
        if not c:
            sans_chemin += 1
            continue
        par_cle.setdefault(cle_piece(c), {"chemin": c, "factures": []})["factures"].append(f)
    retirees = sum(1 for f in toutes if f.get("retiree") is True)
    filtres = " · ".join("%s « %s »" % (n, texte(v)) for v, n in ((a.chantier, "chantier"), (a.date, "date"))
                         if texte(v))
    print("  factures : %d%s%s — %d PDF distinct(s)" % (
        len(toutes), " (dont %d retirée(s) dans la page)" % retirees if retirees else "",
        " · " + filtres if filtres else "", len(par_cle)))
    if espace.get("max"):
        print("  la base garde %d pièce(s) de la comptabilité · l'espace des pièces : %s pris sur %s"
              % (len(en_base), taille_lisible(espace.get("utilise")), taille_lisible(espace.get("max"))))
    xs = []
    for k in sorted(par_cle):
        x = examiner_piece(par_cle[k]["chemin"], en_base, maxi)
        x["factures"] = par_cle[k]["factures"]
        xs.append(x)
    a_envoyer = [x for x in xs if x["etat"] in ("nouvelle", "changee")]
    volume = sum(x["taille"] for x in a_envoyer)
    print()
    if not a.ecrire:
        print("  À envoyer : %d fichier(s), %s" % (len(a_envoyer), taille_lisible(volume)))
        for x in a_envoyer[:LISTE_PIECES]:
            print("    %-18s %9s  %s" % ("nouvelle version" if x["etat"] == "changee" else "nouvelle",
                                       taille_lisible(x["taille"]), x["chemin"]))
        if len(a_envoyer) > LISTE_PIECES:
            print("    … et %d autre(s)" % (len(a_envoyer) - LISTE_PIECES))
        libre = (espace.get("max") or 0) - (espace.get("utilise") or 0)
        if espace.get("max") and volume > libre:
            print("  ⚠️ L'espace des pièces n'y suffit pas : %s libres. Le noter dans Clara\\besoins_base_EG.md et "
                  "le dire au Répondant, qui le signale au soutien d'Entrepreneur Général."
                  % taille_lisible(max(0, libre)))
    else:
        arret = None
        if not a_envoyer:
            print("  Rien à envoyer.")
        try:
            for i, x in enumerate(a_envoyer, 1):
                if arret:
                    x["etat"], x["raison"] = "echec", "pas tentée, après : %s" % arret
                    continue
                envoyer_piece(url, cle_jeton, x)
                print("  %*d/%d  %s — %s" % (len(str(len(a_envoyer))), i, len(a_envoyer), dire_piece(x),
                                             x["chemin"]))
                sys.stdout.flush()
                if x.get("arret"):
                    arret = x["raison"]
        except KeyboardInterrupt:
            raise Arret("interrompu. Ce qui est passé est dans la base ; relancer `pieces --ecrire` pour "
                        "reprendre.") from None
        if arret:
            n = sum(1 for x in a_envoyer if x.get("raison", "").startswith("pas tentée"))
            print("  ⚠️ Arrêt au premier refus qui vaut pour toutes : %s — %d fichier(s) pas tenté(s)."
                  % (arret, n))
    for etat, titre in (("conflit", "Plus récentes dans la base que sur ce poste (gardées ; pour garder plutôt le "
                                    "fichier du poste : « Joindre », dans la facture)"),
                        ("introuvable", "Introuvables sur ce poste"), ("trop_gros", "Trop grosses pour la base"),
                        ("vide", "Fichiers vides"), ("hors", "Chemins refusés")):
        lot = [x for x in xs if x["etat"] == etat]
        if lot:
            print("  %s : %d" % (titre, len(lot)))
            for x in lot[:LISTE_PIECES]:
                f = x["factures"][0]
                print("    %s  (%s · %s · n° %s%s)%s" % (
                    x["chemin"], f.get("date") or "—", f.get("fournisseur") or "—", f.get("numero") or "—",
                    " · et %d autre(s) facture(s)" % (len(x["factures"]) - 1) if len(x["factures"]) > 1 else "",
                    ("  — " + x["raison"]) if x.get("raison") else ""))
            if len(lot) > LISTE_PIECES:
                print("    … et %d autre(s)" % (len(lot) - LISTE_PIECES))
    compte = lambda *etats: sum(1 for x in xs if x["etat"] in etats)  # noqa: E731
    bouts = []
    if a.ecrire:
        parties = [x for x in xs if x["etat"] in ("envoyee", "remplacee")]
        bouts.append("envoyées %d (%s%s)" % (len(parties), taille_lisible(sum(x["taille"] for x in parties)),
                                             ", dont %d nouvelle(s) version(s)" % compte("remplacee")
                                             if compte("remplacee") else ""))
    else:
        bouts.append("à envoyer %d fichier(s), %s" % (len(a_envoyer), taille_lisible(volume)))
    bouts.append("déjà dans la base %d" % compte("deja"))
    if a.ecrire:
        bouts.append("refusées %d" % compte("refusee"))
        if compte("echec"):
            bouts.append("pas envoyées %d" % compte("echec"))
    if compte("conflit"):
        bouts.append("plus récentes dans la base %d (gardées)" % compte("conflit"))
    bouts.append("introuvables sur ce poste %d" % compte("introuvable"))
    for etat, mot in (("trop_gros", "trop grosses"), ("vide", "vides"), ("hors", "chemins refusés")):
        if compte(etat):
            bouts.append("%s %d" % (mot, compte(etat)))
    if sans_chemin:
        bouts.append("factures sans chemin %d" % sans_chemin)
    print("\n  Bilan : " + " · ".join(bouts))
    if not a.ecrire:
        print("  (simulation — rien n'a été envoyé ; la même commande avec --ecrire pour de vrai)")
        return 0
    ratees = compte("refusee", "echec")
    if ratees:
        print("\n  %d pièce(s) refusée(s) ou pas envoyée(s), dites plus haut. La cause réglée, relancer "
              "`pieces --ecrire` : ce qui est passé ne repartira pas." % ratees)
        return 1
    conflits = compte("conflit")
    if compte("envoyee", "remplacee"):
        print("  Envoyées. Relancée, la commande n'enverra que ce qui manquerait encore.")
    elif not conflits:
        print("  Rien ne manquait à la base de ce que ce poste peut lui donner.")
    if conflits:
        print("  %d pièce(s) plus récente(s) dans la base que sur ce poste : gardée(s), à trancher depuis la page "
              "(voir plus haut)." % conflits)
    return 0


def main():
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    p = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    p.add_argument("--url", default=None,
                   help="le serveur : l'adresse du profil de l'entreprise (%s), la seule permise ; "
                        "en essai, EG_SITE" % SITE)
    s = p.add_subparsers(dest="cmd", required=True)
    # --url est accepté avant comme après la sous-commande : SUPPRESS garde la valeur d'avant quand on ne le repasse
    # pas après.

    sp = s.add_parser("inscrire", help="UNE facture dans la base, ajoutée ou corrigée sous sa clé "
                                       "(simulation par défaut)")
    sp.add_argument("--qui", required=True,
                    help="qui demande la saisie : « Éric (comptable, <poste>) »… — "
                         "gardé au journal de la base")
    sp.add_argument("--date", required=True, help="AAAA-MM-JJ, la date de la facture")
    sp.add_argument("--fournisseur", required=True,
                    help="écrit comme la base l'écrit déjà (voir `chercher`)")
    sp.add_argument("--numero", default="", help="le numéro de la facture ; vide s'il n'y en a pas")
    sp.add_argument("--chantier", required=True,
                    help="écrit comme la base l'écrit déjà ; « Inventaire » pour le stock d'atelier")
    sp.add_argument("--section", default="",
                    help="1 à 13, ou 10A ; par défaut, celle du dossier de la pièce")
    for nom, quoi in (("--sous-total", "le sous-total"), ("--tps", "la TPS"), ("--tvq", "la TVQ"),
                      ("--total", "le total")):
        sp.add_argument(nom, default=None,
                        help="%s, « 1234.56 » (négatif pour un crédit : %s=-12.34) ; vide = inconnu, "
                             "jamais inventé" % (quoi, nom))
    sp.add_argument("--confiance", required=True, choices=FIABILITES,
                    help="la fiabilité de la lecture de la pièce")
    sp.add_argument("--chemin", required=True,
                    help="la pièce, relative au dossier partagé : « Dossier Clients\\…\\07. Facture\\"
                         "SECTION N — …\\x.pdf » ; un chemin complet est ramené de lui-même")
    sp.add_argument("--note", default="", help="pourquoi, d'où vient la lecture, ce qui reste à voir")
    sp.add_argument("--verifie", default="",
                    help="« oui » si la Comptabilité l'a vérifiée, à la main, pour la payer — aucune session ne le "
                         "coche")
    sp.add_argument("--extra", default="", help="le nom de l'extra, sur une trace écrite seulement")
    sp.add_argument("--ecrire", action="store_true",
                    help="écrire pour de vrai ; le PDF de la facture part ensuite dans la base")
    sp.add_argument("--jumelle", action="store_true",
                    help="accepter le même fournisseur et le même numéro sous une autre clé "
                         "(une facture répartie sur deux chantiers)")
    sp.add_argument("--nouveau-fournisseur", action="store_true",
                    help="accepter un fournisseur que la base n'écrit pas encore ainsi")
    sp.add_argument("--nouveau-chantier", action="store_true",
                    help="accepter un chantier que la base n'écrit pas encore ainsi")
    sp.add_argument("--sans-piece", action="store_true",
                    help="accepter une pièce introuvable sur ce poste")
    sp.add_argument("--url", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    sp.set_defaults(fn=cmd_inscrire)

    sp = s.add_parser("chercher", help="lire les factures de la base, sans rien écrire")
    sp.add_argument("--numero", default="", help="tout ou partie du numéro")
    sp.add_argument("--fournisseur", default="", help="tout ou partie du nom, sans égard aux accents")
    sp.add_argument("--chantier", default="", help="tout ou partie du nom, sans égard aux accents")
    sp.add_argument("--date", default="", help="AAAA, AAAA-MM ou AAAA-MM-JJ")
    sp.add_argument("--retirees", action="store_true", help="les factures retirées dans la page aussi")
    sp.add_argument("--limite", type=int, default=30, help="combien en montrer (30 par défaut)")
    sp.add_argument("--url", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    sp.set_defaults(fn=cmd_chercher)

    sp = s.add_parser("pieces", help="les PDF des factures que ce poste a et qui manquent à la base : "
                                     "SIMULATION (des comptes) ; --ecrire les y envoie, un fichier à la fois")
    sp.add_argument("--chantier", default="", help="un chantier : tout ou partie du nom, sans égard aux accents")
    sp.add_argument("--date", default="", help="AAAA, AAAA-MM ou AAAA-MM-JJ")
    sp.add_argument("--ecrire", action="store_true",
                    help="envoyer pour de vrai ; relancée, la commande reprend là où elle s'est arrêtée")
    sp.add_argument("--url", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    sp.set_defaults(fn=cmd_pieces)

    a = p.parse_args()
    try:
        code = a.fn(a)
    except Arret as e:
        sys.stdout.flush()
        print("\n⚠️  %s" % e, file=sys.stderr)
        code = 1
    sys.exit(code)


if __name__ == "__main__":
    main()
