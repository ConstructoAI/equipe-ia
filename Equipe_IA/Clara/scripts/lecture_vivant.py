# -*- coding: utf-8 -*-
"""lecture_vivant.py — la lecture du fichier vivant d'un projet, pour les scripts de Clara (resume_projet.py).

Ce module ne fait que lire : il trouve le dossier d'un projet dans Dossier Clients et découpe le markdown du fichier
vivant (`03. Soumission Client\\fichier_vivant_projet.md`) en rubriques, tableaux, puces et paragraphes, d'après les
titres et les formules du gabarit de fichier vivant. Une rubrique renommée échappe à ces fonctions : garder les titres
du gabarit (CLAUDE.md de Clara, « Le fichier vivant est lu par des scripts »).

    import lecture_vivant as lv
    nom = lv.trouver("101")                  # « 101. Client Exemple (123 rue Exemple, Ville) »
    rubs = lv.rubriques(texte.splitlines())  # [(niveau, titre, lignes)]
    titre, corps = lv.rubrique(rubs, "reste a valider")
    lv.elements(corps)                       # [{case, gras, reste}] : les puces, les cases et leurs lignes de suite
    lv.tableaux(corps)                       # [{entete, rangs}]

Dossier Clients se trouve par chemins_clara.py, depuis l'emplacement de ce fichier : aucun lecteur ni chemin de poste.
"""
import os
import re
import sys
import unicodedata

ICI = os.path.dirname(os.path.realpath(os.path.abspath(__file__)))
if ICI not in sys.path:
    sys.path.append(ICI)
import chemins_clara as chemins  # noqa: E402

try:
    DOSSIER_CLIENTS = chemins.dossier_clients(ICI)
except FileNotFoundError:
    DOSSIER_CLIENTS = os.path.normpath(os.path.join(ICI, "..", "..", "..", "Dossier Clients"))
GABARIT = "999."  # le dossier gabarit, s'il y en a un dans Dossier Clients : jamais un projet


class Erreur(Exception):
    pass


# ------------------------------------------------------------------ le texte
def sans_accents(s):
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def nettoyer(s):
    """Un bout de markdown en texte : sans gras ni code ni lien, sans renvoi « (§ 1b) », les blancs resserrés."""
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", s)
    s = s.replace("**", "").replace("`", "")
    s = re.sub(r"\s*\((?:voir )?§\s*[\w.]+(?:\s*et\s*§?\s*[\w.]+)*\)", "", s)
    return " ".join(s.split()).strip()


def sans_tiret(s):
    return re.sub(r"^[\s:;,—–-]+", "", s).strip()


def titre_court(s):
    """Un début en gras, sans son point final."""
    return s.strip().rstrip(".").strip()


def majuscule(s):
    return s[:1].upper() + s[1:] if s else s


def premiere_proposition(s, longueur=110):
    """Le début d'un texte : jusqu'au premier « — », « ; » ou point, et `longueur` caractères au plus."""
    s = sans_tiret(s)
    coupe = re.split(r"\s[—–]\s|;\s|(?<=[a-zé)»])\.\s", s, maxsplit=1)[0].strip().rstrip(".")
    if len(coupe) > longueur:
        coupe = coupe[:longueur - 1].rsplit(" ", 1)[0] + "…"
    return coupe


# ------------------------------------------------------------------ le fichier vivant
def rubriques(lignes):
    """[(niveau, titre, lignes)] : chaque titre markdown et ses lignes, jusqu'au titre suivant de même niveau ou plus
    haut (une rubrique ## garde ses ###)."""
    titres = []
    for i, l in enumerate(lignes):
        m = re.match(r"^(#{1,4})\s+(.*)$", l)
        if m:
            titres.append((i, len(m.group(1)), m.group(2).strip()))
    sortie = []
    for k, (i, niveau, titre) in enumerate(titres):
        fin = next((j for (j, n, _) in titres[k + 1:] if n <= niveau), len(lignes))
        sortie.append((niveau, titre, lignes[i + 1:fin]))
    return sortie


def rubrique(rubs, *mots, niveau=None):
    """(titre, lignes) de la première rubrique dont le titre, sans accents, contient tous ces mots ; (None, None)."""
    for n, titre, corps in rubs:
        t = sans_accents(titre)
        if all(m in t for m in mots) and (niveau is None or n == niveau):
            return titre, corps
    return None, None


def tableaux(lignes):
    """Les tableaux markdown de ces lignes : [{entete, rangs}], sans la ligne de tirets ; une cellule nettoyée."""
    tous, courant = [], []
    for l in list(lignes) + [""]:
        s = l.strip()
        if s.startswith("|") and s.endswith("|") and len(s) > 1:
            courant.append([c.strip() for c in s[1:-1].split("|")])
        elif courant:
            tous.append(courant)
            courant = []
    sortie = []
    for t in tous:
        rangs = [r for r in t if not all(re.fullmatch(r":?-{3,}:?", c.replace(" ", "")) for c in r if c)]
        if rangs:
            sortie.append({"entete": [nettoyer(c) for c in rangs[0]], "rangs": [[nettoyer(c) for c in r] for r in rangs[1:]]})
    return sortie


RE_ELEMENT = re.compile(r"^(?P<retrait>\s*)(?:\d+\.|[-*])\s+(?:\[(?P<case>[ xX])\]\s*)?(?P<texte>.*)$")


def elements(lignes):
    """Les puces et les numéros de ces lignes, leurs lignes de suite rattachées : [{case, gras, reste}]. `case` : None
    (une puce), « » (non cochée) ou « x ». `gras` : le début en gras, s'il y en a un."""
    sortie = []
    for l in lignes:
        m = RE_ELEMENT.match(l)
        if m and len(m.group("retrait")) <= 2:
            texte = m.group("texte").strip()
            g = re.match(r"^\*\*(.+?)\*\*\s*(.*)$", texte)
            gras, reste = (g.group(1), g.group(2)) if g else ("", texte)
            case = m.group("case")
            sortie.append({"case": None if case is None else case.strip().lower(), "gras": titre_court(nettoyer(gras)),
                           "reste": sans_tiret(nettoyer(reste))})
        elif sortie and l.startswith("  ") and l.strip() and not l.strip().startswith(("|", "#", ">")):
            sortie[-1]["reste"] = sans_tiret(sortie[-1]["reste"] + " " + nettoyer(l))
    return [e for e in sortie if e["gras"] or e["reste"]]


def paragraphe(lignes, debut):
    """Le paragraphe qui commence à la ligne `debut` : ses lignes jusqu'à la première vide, en un texte."""
    morceaux = []
    for l in lignes[debut:]:
        if not l.strip():
            break
        morceaux.append(l.strip())
    return " ".join(morceaux)


def ligne_qui(lignes, motif):
    """L'indice de la première ligne qui répond au motif (cherché sans accents, en minuscules) ; None sinon."""
    for i, l in enumerate(lignes):
        if re.search(motif, sans_accents(l)):
            return i
    return None


# ------------------------------------------------------------------ les projets
def projets():
    """Les dossiers de projet de Dossier Clients (« NNN. … »), sans le gabarit."""
    try:
        noms = sorted(n for n in os.listdir(DOSSIER_CLIENTS) if os.path.isdir(os.path.join(DOSSIER_CLIENTS, n)))
    except OSError as x:
        raise Erreur("Dossier Clients est introuvable (%s)" % x)
    return [n for n in noms if re.match(r"^\d{3}\. ", n) and not n.startswith(GABARIT)]


def trouver(demande):
    """Le dossier du projet nommé : son numéro (« 7 », « 007 »), son nom ou son adresse, en partie."""
    tous = projets()
    d = demande.strip()
    if re.fullmatch(r"\d{1,3}", d):
        n = "%03d. " % int(d)
        trouves = [p for p in tous if p.startswith(n)]
    else:
        cle = sans_accents(d)
        trouves = [p for p in tous if p.startswith(d)] or [p for p in tous if cle in sans_accents(p)]
    if not trouves:
        raise Erreur("aucun projet ne répond à « %s » dans Dossier Clients" % demande)
    if len(trouves) > 1:
        raise Erreur("plusieurs projets répondent à « %s » : %s" % (demande, " ; ".join(trouves)))
    return trouves[0]
