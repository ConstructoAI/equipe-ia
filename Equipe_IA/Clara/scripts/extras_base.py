#!/usr/bin/env python3
"""Le module Extras d'Entrepreneur Général (/comptabilite/extras), au jeton d'Eve : l'outil d'Éric.

Éric, le comptable des projets, est le seul à écrire au module (modifier, ajouter) ; les autres sessions le lisent
(chantiers, voir, fiche). Le script vit dans le dossier de Clara, avec ses autres outils (qui_fait_quoi.md, § 2).

Lire :
  python extras_base.py chantiers
  python extras_base.py voir 101                        les postes ; --sorte questions|references|documents|lignes|
                                                         analyses|heures|toutes ; --json FICHIER : le chantier entier
  python extras_base.py fiche poste 72                  une fiche, tous ses champs, en entier

Écrire, en simulation d'abord (--ecrire pour écrire) :
  python extras_base.py modifier poste 72 --champ etat=approuve --champ "reference+=@accord.txt"
  python extras_base.py ajouter 101 poste --champ no=auto --champ "titre=Extra exemple"
  python extras_base.py ajouter 101 reference --champ poste=08 --champ "quand=AAAA-MM-JJ HH h MM" \
      --champ "auteur=Client Exemple" --champ courriel=@courriel.txt

  --champ k=v remplace un champ ; k+=v l'allonge d'une ligne. Une valeur « @fichier » se lit dans ce fichier (UTF-8) ;
  « @@ » au début écrit un @. Un montant s'écrit en dollars (2800,00 ; -150 pour un crédit ; « aucun » pour le vider).
  --url http://127.0.0.1:PORT vise un serveur d'essai (avant la commande).

Les factures du coûtant d'un poste (le lien facture-poste d'Entrepreneur Général) — les ids, à la Comptabilité, des
factures reçues dont le poste porte le coûtant :
  python extras_base.py modifier poste 103 --champ factures+=212          lier une facture (ou « 212, 215 »)
  python extras_base.py modifier poste 103 --champ factures-=212          la délier
  python extras_base.py modifier poste 103 --champ factures=aucune        les délier toutes
  Une facture liée sort de « À présenter au client » (le prix du poste la couvre) et reste extra partout ailleurs. Le
  serveur juge le lien (inconnue, retirée, d'un autre chantier, déjà liée, pas marquée extra, sans sous-total) ; la
  simulation le dit d'avance, d'après les factures extra du chantier (facturesExtra). « fiche poste N » montre le coûtant
  (le sous-total avant taxes) et la marge : au module et dans la console seulement, jamais au fil ni dans OneDrive.

Les gardes :
- une modification relit la fiche, la fusionne et la renvoie ENTIÈRE avec son « maj » : le serveur remplace la fiche
  par ce qu'il reçoit, et un envoi partiel remettrait les autres champs à leur défaut. Une fiche changée ailleurs
  entre-temps est refusée (409) : rien n'est écrit ;
- un montant (montant, partLigne, reelFixe, ecartRemis) ne s'écrit qu'avec --source-montant : qui l'a fixé (le
  Dirigeant, ou la personne qui mène le dossier) ou d'où il vient (le contrat, la soumission). Aucun prix inventé ;
- un poste qui passe à « approuve » demande sa référence refaite dans le même geste : l'accord du client ;
- ni suppression (« retirer »), ni présentation au client, ni classeur, ni réglages : à la page, par une personne ;
- les rangées d'heures (« heures », une par employé et par semaine) restent internes : jamais au fil ni dans un
  fichier vivant (un total par semaine au plus), jamais dans un document du client ;
- une facture se lie seulement à un poste dont le montant est un prix de vente qui se facture, « approuve » ou
  « attente » : liée à un poste « sans-prix », « reporte », « a-valider »…, elle ne serait présentée nulle part. Une
  facture déjà présentée au client se lierait deux fois. L'un et l'autre demandent --accord-dirigeant : la source écrite
  de l'accord du Dirigeant (le prix au client) ;
- après l'écriture, le lien se relit : un serveur qui ne le connaît pas encore l'ignore, et le script le dit.
Le jeton ne s'affiche jamais (acces_base.py, par soumission_base.Serveur).
"""
import argparse
import json
import os
import re
import sys
import unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.append(ICI)
import chemins_clara as chemins  # noqa: E402 — Equipe_IA\scripts, trouvé depuis l'emplacement de ce script
sys.path.insert(0, chemins.scripts_communs(ICI))
import soumission_base as sb  # noqa: E402 — l'accès au serveur (Serveur), commun aux scripts de la base

PREFIXE = "/comptabilite/extras"
# Pluriel (l'adresse) → (la clé de l'envoi, les champs, les champs requis).
SORTES = {
    "postes": ("poste", ["no", "titre", "texte", "montant", "calcul", "etat", "reference", "quand", "dossier", "ancienNo",
                         "compte", "ligne", "partLigne", "factures"], ["no", "titre"]),
    "questions": ("question", ["no", "question", "enjeu", "ou", "statut"], ["no", "question"]),
    "references": ("reference", ["poste", "extra", "quand", "auteur", "courriel"], ["courriel"]),
    "documents": ("document", ["piece", "emplacement", "quoi"], ["piece"]),
    "lignes": ("ligne", ["no", "page", "libelle", "nature", "montant", "rattaches", "reelBase", "reelFixe", "reelPostes",
                         "aConfirmer", "ecartRemis", "comment"], ["no", "libelle"]),
    "analyses": ("analyse", ["titre", "corps"], ["titre"]),
    # Les heures des feuilles de temps, par semaine : une rangée par employé et par semaine, non numérotée ; « semaine »
    # (AAAA-Sww) se calcule au serveur à partir de « fin ». INTERNES : jamais au fil, dans un fichier vivant (un total
    # par semaine au plus) ni dans un document du client.
    "heures": ("heure", ["fin", "employe", "normales", "extra", "source", "poste", "note"], ["fin", "employe"]),
}
NUMEROTEES = ("postes", "questions", "lignes")
# Pluriel → (le nom, « Nouveau … » au bon genre).
NOMS = {"postes": ("poste", "Nouveau poste"), "questions": ("question", "Nouvelle question"),
        "references": ("référence", "Nouvelle référence"), "documents": ("document", "Nouveau document"),
        "lignes": ("ligne", "Nouvelle ligne"), "analyses": ("analyse", "Nouvelle analyse"),
        "heures": ("rangée d'heures", "Nouvelle rangée d'heures")}
META = {"id", "chantier", "cree", "creePar", "maj", "qui", "retire", "supprime", "semaine"}
CENTS = {"montant", "partLigne", "reelFixe", "ecartRemis"}
HEURES = {"normales", "extra"}      # des heures, de 0 à 168, deux décimales
DATES = {"fin"}                     # AAAA-MM-JJ
BOOLS = {"reelPostes"}
LISTES = {"factures"}               # des ids de la Comptabilité : k=v remplace, k+=v ajoute, k-=v retire
FACTURES_MAX = 50                   # la limite du serveur
ETATS_QUI_SE_FACTURENT = ("approuve", "attente")   # un prix de vente au total
CHOIX = {
    "etat": ["approuve", "attente", "sans-prix", "sans-chiffre", "credit", "budget", "a-valider", "reporte"],
    "compte": ["", "sans-ligne", "sur-ligne", "budget", "deduit", "pas-fait", "hors-total", "a-venir", "mixte"],
    "statut": ["ouvert", "regle"],
    "nature": ["", "client", "non-inclus", "inclus", "budgetaire", "prix-fixe", "heure"],
    "reelBase": ["", "devis", "fixe"],
}
LARGEUR = 118


def plier(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").casefold()


def sorte_de(mot):
    m = plier(mot).rstrip("s")
    for pl in SORTES:
        if pl.rstrip("s") == m:
            return pl
    sys.exit("sorte inconnue : « %s » (poste, question, reference, document, ligne, analyse)" % mot)


def dollars(c):
    if c is None or c == "":
        return "—"
    if not isinstance(c, (int, float)):
        return str(c)
    n = int(c)
    signe = "-" if n < 0 else ""
    n = abs(n)
    entier = "{:,}".format(n // 100).replace(",", " ")
    return "%s%s,%02d $" % (signe, entier, n % 100)


def cents_de(texte, champ):
    t = str(texte).strip().replace(" ", "").replace(" ", "").replace(" ", "").replace("$", "")
    if plier(t) in ("", "aucun", "vide", "null", "aetablir"):
        return None
    neg = t.startswith("-")
    t = t.lstrip("+-")
    if "," in t and "." in t:
        sys.exit("« %s » : %s — une virgule ou un point, pas les deux (2800,00)" % (champ, texte))
    t = t.replace(",", ".")
    if not re.fullmatch(r"\d{1,10}(\.\d{1,2})?", t):
        sys.exit("« %s » : %s n'est pas un montant en dollars (2800,00 ; -150 ; aucun)" % (champ, texte))
    entier, _, dec = t.partition(".")
    c = int(entier) * 100 + int((dec + "00")[:2])
    return -c if neg else c


def valeur_de(v):
    if v.startswith("@@"):
        return v[1:]
    if v.startswith("@") and len(v) > 1:
        chemin = v[1:]
        if not os.path.isfile(chemin):
            sys.exit("fichier introuvable : %s (pour un texte qui commence par @, écrire @@)" % chemin)
        with open(chemin, encoding="utf-8-sig") as f:
            return f.read().replace("\r\n", "\n").rstrip("\n")
    return v


def court(v, n):
    s = " ".join(str(v if v is not None else "").split())
    return s if len(s) <= n else s[: n - 1] + "…"


def ids_de(v, k):
    """« 212 », « 212, 215 » ou « 212 215 » → [212, 215] ; « aucune » (ou vide) → []."""
    t = str(v).strip()
    if plier(t) in ("", "aucune", "aucun", "vide"):
        return []
    ids = []
    for x in [x for x in re.split(r"[\s,;]+", t) if x]:
        if not re.fullmatch(r"\d{1,15}", x) or int(x) < 1:
            sys.exit("« %s » : %s — les numéros (id) des factures à la Comptabilité, des entiers de 1 et plus "
                     "(la page de la Comptabilité les donne)" % (k, x))
        if int(x) in ids:
            sys.exit("« %s » : la facture %s y est deux fois" % (k, x))
        ids.append(int(x))
    return ids


def liste_ids(v):
    """Les ids d'une liste lue (le champ « factures » d'un poste) ; [] s'il n'en a pas."""
    return [int(x) for x in (v or []) if isinstance(x, (int, float)) and not isinstance(x, bool)]


def decrire_facture(f, ident):
    """Une facture extra du chantier (une ligne de facturesExtra) : « <fournisseur> n° <numéro> du <date> (id <id>),
    … avant taxes ». Le montant est un coûtant : dans la console seulement, jamais au fil ni dans OneDrive."""
    if not f:
        return "facture id %s" % ident
    s = "%s n° %s du %s (id %s)" % (f.get("fournisseur") or "sans fournisseur", f.get("numero") or "—",
                                    f.get("date") or "sans date", ident)
    if (f.get("avantTaxes") or {}).get("source") == "sous_total":
        s += ", %s avant taxes" % dollars(f.get("valeur"))
    return s


def no_cle(no):
    s = str(no or "").strip()
    return str(int(s)) if s.isdigit() else plier(s)


def prochain_no(fiches):
    nums = [str(f.get("no") or "").strip() for f in fiches]
    chiffres = [n for n in nums if n.isdigit()]
    largeur = max((len(n) for n in chiffres), default=2)
    return str(max((int(n) for n in chiffres), default=0) + 1).zfill(largeur)


# ------------------------------------------------------------------ le serveur

def appel(sv, methode, route, corps=None):
    st, rep = sv.appel(methode, PREFIXE + route, corps)
    return st, rep


def donnees(sv):
    st, rep = appel(sv, "GET", "/api/donnees")
    if st != 200 or not isinstance(rep, dict):
        sys.exit("lecture du module refusée (%s) : %s" % (st, court(rep, 300)))
    return rep


def vivantes(fiches):
    return [f for f in (fiches or []) if not f.get("retire")]


def trouver_chantier(d, cle):
    ch = d.get("chantiers") or []
    for c in ch:
        if c.get("id") == cle:
            return c
    if re.fullmatch(r"\d{1,3}", cle):
        nnn = cle.zfill(3)
        l = [c for c in ch if re.match(r"%s[ .]" % nnn, c.get("nom") or "")]
    else:
        p = plier(cle)
        l = [c for c in ch if p in plier(c.get("nom"))]
    if len(l) == 1:
        return l[0]
    if not l:
        sys.exit("aucun chantier du module ne répond à « %s » (la liste : extras_base.py chantiers)" % cle)
    sys.exit("plusieurs chantiers répondent à « %s » : %s" % (cle, " ; ".join(c["nom"] for c in l)))


def trouver_fiche(d, pl, ident):
    for c in d.get("chantiers") or []:
        for f in c.get(pl) or []:
            if str(f.get("id")) == str(ident):
                return f, c
    sys.exit("aucune fiche « %s » nº %s au module (voir les ids : extras_base.py voir NNN --sorte %s)" % (pl, ident, pl))


def refus(st, rep):
    msg = rep if isinstance(rep, str) else json.dumps(rep, ensure_ascii=False)
    print("REFUSÉ par le serveur (%s) : %s" % (st, court(msg, 600)))
    if st == 409:
        print("  La fiche a changé ailleurs, ou le numéro est déjà pris : relire (voir / fiche), puis refaire.")
    sys.exit("Rien n'est écrit.")


# ------------------------------------------------------------------ les champs

def appliquer(doc, paires, pl, connus, existantes=None):
    """Les --champ, dans l'ordre : k=v remplace, k+=v allonge d'une ligne (pour « factures » : ajoute ; k-=v retire)."""
    for p in paires or []:
        m = re.match(r"^\s*([A-Za-z]+)\s*(\+=|-=|=)(.*)$", p, re.S)
        if not m:
            sys.exit("--champ « %s » : écrire nom=valeur ou nom+=valeur (factures-=id pour délier)" % p)
        k, op, v = m.group(1), m.group(2), valeur_de(m.group(3))
        if k in META:
            sys.exit("« %s » se tient seul, par le serveur : il ne s'écrit pas" % k)
        if k not in connus:
            sys.exit("champ inconnu pour %s : « %s » (les champs : %s)" % (pl, k, ", ".join(sorted(connus))))
        if op == "-=" and k not in LISTES:
            sys.exit("« %s » : -= ne vaut que pour %s" % (k, ", ".join(sorted(LISTES))))
        if k in LISTES:
            liste = liste_ids(doc.get(k))
            ids = ids_de(v, k)
            if op == "=":
                liste = ids
            elif op == "+=":
                for x in ids:
                    if x in liste:
                        sys.exit("« %s » : la facture %s y est déjà" % (k, x))
                    liste.append(x)
            else:
                for x in ids:
                    if x not in liste:
                        sys.exit("« %s » : la facture %s n'y est pas" % (k, x))
                    liste.remove(x)
            if len(liste) > FACTURES_MAX:
                sys.exit("« %s » : %d factures au plus" % (k, FACTURES_MAX))
            doc[k] = liste
        elif k in CENTS:
            if op == "+=":
                sys.exit("« %s » est un montant : k=v seulement" % k)
            doc[k] = cents_de(v, k)
        elif k in HEURES:
            if op == "+=":
                sys.exit("« %s » est un nombre d'heures : k=v seulement" % k)
            t = v.strip().replace(",", ".")
            if plier(t) in ("", "aucun", "vide"):
                doc[k] = None
            elif re.fullmatch(r"\d{1,3}(\.\d{1,2})?", t) and float(t) <= 168:
                doc[k] = round(float(t), 2)
            else:
                sys.exit("« %s » : %s n'est pas un nombre d'heures de 0 à 168, à deux décimales au plus" % (k, v))
        elif k in DATES:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", v.strip()):
                sys.exit("« %s » : %s — la date en AAAA-MM-JJ, telle qu'écrite à la feuille" % (k, v))
            doc[k] = v.strip()
        elif k in BOOLS:
            if plier(v) not in ("oui", "non", "true", "false", "1", "0"):
                sys.exit("« %s » : oui ou non" % k)
            doc[k] = plier(v) in ("oui", "true", "1")
        elif k in CHOIX:
            if v not in CHOIX[k]:
                sys.exit("« %s » : %s n'est pas permis (%s)" % (k, v, ", ".join(x or "« vide »" for x in CHOIX[k])))
            doc[k] = v
        elif k == "no" and plier(v) == "auto":
            if pl not in NUMEROTEES or existantes is None:
                sys.exit("no=auto : à l'ajout d'un poste, d'une question ou d'une ligne seulement")
            doc[k] = prochain_no(existantes)
        elif op == "+=":
            avant = str(doc.get(k) or "")
            doc[k] = (avant + "\n" + v) if avant.strip() else v
        else:
            doc[k] = v


def gardes(pl, avant, apres, source_montant, accord_dirigeant=""):
    for k in SORTES[pl][2]:
        if not str(apres.get(k) or "").strip():
            sys.exit("« %s » est requis pour %s : rien n'est écrit" % (k, pl))
    if pl == "postes":
        if "factures" in apres and not apres["factures"] and not liste_ids(avant.get("factures")):
            del apres["factures"]           # une liste vide sur un poste qui ne lie rien : rien à envoyer
        av, ap = liste_ids(avant.get("factures")), liste_ids(apres.get("factures"))
        ajoutees = [x for x in ap if x not in av]
        etat = apres.get("etat") or ""
        if ap and etat not in ETATS_QUI_SE_FACTURENT and (ajoutees or etat != (avant.get("etat") or "")) \
                and not (accord_dirigeant or "").strip():
            sys.exit("Le poste serait « %s » avec des factures liées : son montant n'est pas un prix de vente qui se "
                     "facture. Ses factures liées sortent de « À présenter au client » et ne seraient présentées nulle "
                     "part. Au Dirigeant d'abord (le prix au client) ; avec son accord écrit : --accord-dirigeant "
                     "\"<sa source>\". Rien n'est écrit." % (etat or "sans état"))
    changes = sorted(k for k in CENTS if k in apres and apres.get(k) != avant.get(k))
    if changes and not (source_montant or "").strip():
        sys.exit("Un montant change (%s) : --source-montant est requis — qui l'a fixé (le Dirigeant, ou la personne qui "
                 "mène le dossier) ou d'où il vient (le contrat, la soumission). Aucun prix inventé ; rien n'est écrit."
                 % ", ".join(changes))
    if pl == "postes" and apres.get("etat") == "approuve" and avant.get("etat") != "approuve":
        ref = str(apres.get("reference") or "").strip()
        if not ref or ref == str(avant.get("reference") or "").strip():
            sys.exit("Un poste qui passe à « approuve » demande sa référence refaite dans le même geste : l'accord du "
                     "client, mot pour mot, avec sa source (--champ reference=… ou reference+=…) ; rien n'est écrit.")
    return changes


def verifier_factures(c, poste_id, avant, apres, accord_dirigeant=""):
    """La simulation du lien facture-poste : chaque facture AJOUTÉE se lit dans les factures extra du chantier
    (facturesExtra, telles que ses postes les voient) et se juge comme le serveur la jugera — il reste le seul juge ; une
    facture retirée de la liste revient à « À présenter au client ». Rend les lignes à montrer ; s'arrête sur un refus."""
    av, ap = liste_ids(avant.get("factures")), liste_ids(apres.get("factures"))
    if av == ap:
        return []
    if "facturesExtra" not in c:
        sys.exit("Le serveur ne donne pas les factures extra du chantier (facturesExtra) : le lien facture-poste n'y est "
                 "pas encore en ligne. Rien n'est écrit.")
    par_id = {str(f.get("id")): f for f in (c.get("facturesExtra") or []) if isinstance(f, dict) and f.get("id") is not None}
    lignes, bloquants = [], []
    for x in ap:
        if x in av:
            continue                    # déjà liée : le serveur ne la rejuge pas
        f = par_id.get(str(x))
        quoi = decrire_facture(f, x)
        p = (f or {}).get("poste") or {}
        pres = (f or {}).get("presentee")
        if not f:
            bloquants.append("facture id %s : pas parmi les factures extra de ce chantier (inconnue, retirée, d'un autre "
                             "chantier ou pas marquée extra : la page de la Comptabilité le dit)" % x)
        elif p.get("id") is not None and str(p.get("id")) != str(poste_id or ""):
            bloquants.append("%s : déjà liée au poste n° %s%s : la retirer de ce poste d'abord"
                             % (quoi, p.get("no"), "" if p.get("chantier") == c.get("id") else " d'un autre chantier"))
        elif f.get("aRevoir"):
            bloquants.append("%s : à revoir (%s)" % (quoi, f.get("aRevoir")))
        elif (f.get("avantTaxes") or {}).get("source") != "sous_total":
            bloquants.append("%s : sous-total manquant : à compléter à la Comptabilité (la page)" % quoi)
        elif isinstance(pres, dict) and not (accord_dirigeant or "").strip():
            bloquants.append("%s : déjà présentée au client (présentation n° %s) ; si le prix du poste la couvre, elle "
                             "serait facturée deux fois : au Dirigeant d'abord (--accord-dirigeant)"
                             % (quoi, pres.get("no") if pres.get("no") is not None else "?"))
        else:
            lignes.append("  lier         : %s%s" % (quoi, " — déjà présentée au client : accord du Dirigeant" if pres else ""))
    for x in av:
        if x not in ap:
            lignes.append("  délier       : %s — elle revient à « À présenter au client »"
                          % decrire_facture(par_id.get(str(x)), x))
    if bloquants:
        print("\n".join("  REFUS        : " + b for b in bloquants))
        sys.exit("Le lien ne passerait pas : rien n'est écrit.")
    return lignes


def coutant_du_poste(c, poste):
    """Le coûtant d'un poste (ses factures liées, avant taxes, sans celles à revoir), lu comme la page le lit
    (coutantDuPoste), et sa marge (le prix moins le coûtant, sans les heures) — seulement pour un poste qui se facture
    (approuve, attente) : ailleurs, son montant n'est pas un prix de vente. Rend (lignes, somme, à revoir, marge)."""
    par_id = {str(f.get("id")): f for f in (c.get("facturesExtra") or []) if isinstance(f, dict) and f.get("id") is not None}
    lignes, somme, a_revoir = [], 0, 0
    for x in liste_ids(poste.get("factures")):
        f = par_id.get(str(x))
        p = (f or {}).get("poste") or {}
        pourquoi = ("introuvable parmi les factures extra de ce chantier" if not f
                    else "déjà liée au poste n° %s" % p.get("no") if p.get("id") is not None
                    and str(p.get("id")) != str(poste.get("id")) else (f.get("aRevoir") or "")
                    or ("" if (f.get("avantTaxes") or {}).get("source") == "sous_total"
                        else "sous-total manquant : à compléter à la Comptabilité"))
        if pourquoi:
            a_revoir += 1
        else:
            somme += int(f.get("valeur") or 0)
        lignes.append("  %s%s" % (decrire_facture(f, x), (" — À REVOIR : %s" % pourquoi) if pourquoi else ""))
    marge = None
    if poste.get("etat") in ETATS_QUI_SE_FACTURENT and isinstance(poste.get("montant"), (int, float)):
        marge = int(poste["montant"]) - somme
    return lignes, somme, a_revoir, marge


def montrer_ecart(avant, apres):
    lignes = []
    for k in sorted(set(avant) | set(apres), key=lambda x: (x not in ("no", "titre"), x)):
        a, b = avant.get(k), apres.get(k)
        if k in META or a == b or (a in (None, "") and b in (None, "")):
            continue
        if k in CENTS:
            a, b = dollars(a), dollars(b)
        if k in LISTES:
            a = ", ".join(str(x) for x in liste_ids(a)) or "aucune"
            b = ", ".join(str(x) for x in liste_ids(b)) or "aucune"
            if a == b:
                continue
            lignes.append("  %-12s avant : %s" % (k, a))
            lignes.append("  %-12s après : %s" % ("", b))
            continue
        if not avant:
            lignes.append("  %-12s %s" % (k + " :", court(b, 160)))
            continue
        if isinstance(a, str) and isinstance(b, str) and a.strip() and b.startswith(a) and len(b) > len(a):
            lignes.append("  %-12s ajouté : %s" % (k, court(b[len(a):].lstrip("\n"), 160)))
            continue
        lignes.append("  %-12s avant : %s" % (k, court(a, 160) if a not in (None, "") else "—"))
        lignes.append("  %-12s après : %s" % ("", court(b, 160) if b not in (None, "") else "—"))
    return lignes


# ------------------------------------------------------------------ les commandes

def cmd_chantiers(a, sv):
    d = donnees(sv)
    print("%-16s %-48s %s" % ("id", "chantier", "postes · questions · références · documents · lignes · analyses · heures"))
    for c in d.get("chantiers") or []:
        n = [len(vivantes(c.get(pl))) for pl in SORTES]
        print("%-16s %-48s %s" % (c.get("id"), court(c.get("nom"), 48), " · ".join(str(x) for x in n)))


def voir_sorte(c, pl):
    fiches = vivantes(c.get(pl))
    print("\n%s — %d" % (pl.upper(), len(fiches)))
    if not fiches:
        return
    if pl == "postes":
        print("  %-5s %-6s %-44s %13s  %-12s %-16s %s" % ("id", "no", "titre", "montant", "état", "quand", "référence"))
        for f in fiches:
            print("  %-5s %-6s %-44s %13s  %-12s %-16s %s" % (
                f.get("id"), court(f.get("no"), 6), court(f.get("titre"), 44), dollars(f.get("montant")),
                f.get("etat") or "", court(f.get("quand"), 16), court(f.get("reference"), 30)))
        liants = [f for f in fiches if liste_ids(f.get("factures"))]
        if liants:
            print("  Factures du coûtant (le détail : fiche poste <id>) :")
            for f in liants:
                ids = liste_ids(f.get("factures"))
                print("    poste %s (id %s), %s : %d facture(s) liée(s), id %s" % (
                    f.get("no"), f.get("id"), f.get("etat") or "sans état", len(ids), ", ".join(str(x) for x in ids)))
    elif pl == "questions":
        for f in fiches:
            print("  %-5s %-5s %-7s %s" % (f.get("id"), court(f.get("no"), 5), f.get("statut") or "",
                                           court(f.get("question"), LARGEUR - 22)))
    elif pl == "references":
        for f in fiches:
            print("  %-5s poste %-5s %-18s %-24s %s" % (f.get("id"), court(f.get("poste"), 5), court(f.get("quand"), 18),
                                                       court(f.get("auteur"), 24), court(f.get("courriel"), 50)))
    elif pl == "documents":
        for f in fiches:
            print("  %-5s %-48s %s" % (f.get("id"), court(f.get("piece"), 48), court(f.get("emplacement"), 60)))
    elif pl == "lignes":
        for f in fiches:
            print("  %-5s %-6s %-60s %13s  %s" % (f.get("id"), court(f.get("no"), 6), court(f.get("libelle"), 60),
                                                 dollars(f.get("montant")), f.get("nature") or ""))
    elif pl == "heures":
        print("  %-5s %-10s %-8s %-24s %8s %7s  %-6s %s" % ("id", "fin", "semaine", "employé", "normales", "extra", "poste",
                                                           "source"))
        for f in fiches:
            print("  %-5s %-10s %-8s %-24s %8s %7s  %-6s %s" % (
                f.get("id"), f.get("fin") or "", f.get("semaine") or "", court(f.get("employe"), 24),
                f.get("normales") if f.get("normales") is not None else "—",
                f.get("extra") if f.get("extra") is not None else "—", court(f.get("poste"), 6), court(f.get("source"), 34)))
    else:
        for f in fiches:
            print("  %-5s %s" % (f.get("id"), court(f.get("titre"), LARGEUR - 8)))
    retires = len(c.get(pl) or []) - len(fiches)
    if retires:
        print("  (%d supprimée(s), non montrée(s))" % retires)


def cmd_voir(a, sv):
    d = donnees(sv)
    c = trouver_chantier(d, a.chantier)
    print("%s — %s (lu le %s)" % (c.get("nom"), c.get("id"), d.get("maintenant", "")))
    if a.json:
        with open(a.json, "w", encoding="utf-8", newline="\n") as f:
            json.dump(c, f, ensure_ascii=False, indent=1)
        print("le chantier entier : %s" % a.json)
    sortes = list(SORTES) if a.sorte == "toutes" else [sorte_de(a.sorte)]
    for pl in sortes:
        voir_sorte(c, pl)


def cmd_fiche(a, sv):
    pl = sorte_de(a.sorte)
    f, c = trouver_fiche(donnees(sv), pl, a.id)
    print("%s nº %s — %s (%s)%s" % (NOMS[pl][0], f.get("id"), c.get("nom"), c.get("id"),
                                    " — SUPPRIMÉE" if f.get("retire") else ""))
    for k in (SORTES[pl][1] + sorted(k for k in f if k not in SORTES[pl][1] and k not in META)
              + (["semaine"] if "semaine" in f else []) + ["cree", "creePar", "maj", "qui"]):
        v = f.get(k)
        if k in CENTS and v not in (None, ""):
            v = "%s (%s cents)" % (dollars(v), v)
        if k in LISTES:
            v = ", ".join(str(x) for x in liste_ids(v)) or None
        print("%-11s %s" % (k + " :", "" if v is None else str(v).replace("\n", "\n            ")))
    if pl == "postes" and liste_ids(f.get("factures")):
        lignes, somme, a_revoir, marge = coutant_du_poste(c, f)
        print("\nLes factures du coûtant (au module et dans cette console seulement : jamais au fil, dans OneDrive ni "
              "chez le client) :")
        print("\n".join(lignes))
        print("Coûtant : %s avant taxes, %d facture(s)%s." % (
            dollars(somme), len(lignes) - a_revoir, (" ; %d à revoir n'y compte(nt) pas" % a_revoir) if a_revoir else ""))
        if marge is not None:
            print("Marge sur les factures liées (le prix moins le coûtant, sans les heures) : %s." % dollars(marge))
        else:
            print("Marge : aucune — le poste est « %s » : pas de prix de vente, il ne se facture pas (encore) ; ses "
                  "factures liées ne sont présentées nulle part (à trancher par le Dirigeant)." % (f.get("etat") or "sans état"))


def cmd_modifier(a, sv):
    pl = sorte_de(a.sorte)
    cle = SORTES[pl][0]
    f, c = trouver_fiche(donnees(sv), pl, a.id)
    if f.get("retire"):
        sys.exit("cette fiche est supprimée : rien n'est écrit")
    avant = {k: v for k, v in f.items() if k not in META}
    apres = dict(avant)
    connus = set(SORTES[pl][1]) | set(avant)
    appliquer(apres, a.champ, pl, connus)
    if pl in NUMEROTEES and no_cle(apres.get("no")) != no_cle(avant.get("no")):
        pris = [x for x in vivantes(c.get(pl)) if x.get("id") != f.get("id") and no_cle(x.get("no")) == no_cle(apres.get("no"))]
        if pris:
            sys.exit("le nº %s est déjà pris dans ce chantier (id %s) : rien n'est écrit" % (apres.get("no"), pris[0].get("id")))
    changes = gardes(pl, avant, apres, a.source_montant, a.accord_dirigeant)
    print("%s nº %s%s — %s" % (NOMS[pl][0], f.get("id"), (" (no %s)" % avant.get("no")) if avant.get("no") else "",
                               c.get("nom")))
    ecart = montrer_ecart(avant, apres)
    if not ecart:
        print("Aucun changement : rien à écrire.")
        return
    liens = verifier_factures(c, f.get("id"), avant, apres, a.accord_dirigeant) if pl == "postes" else []
    print("\n".join(ecart + liens))
    if changes:
        print("  montant : source — %s" % a.source_montant)
    if (a.accord_dirigeant or "").strip():
        print("  accord du Dirigeant : %s" % a.accord_dirigeant)
    if not a.ecrire:
        print("SIMULATION : rien n'est écrit (--ecrire pour écrire).")
        return
    st, rep = appel(sv, "PUT", "/api/%s/%s" % (pl, int(f["id"])), {cle: apres, "maj": f.get("maj")})
    if st != 200:
        refus(st, rep)
    n = (rep or {}).get(cle) or {}
    print("ÉCRIT : %s nº %s, maj %s." % (NOMS[pl][0], n.get("id", f.get("id")), n.get("maj", "?")))
    relire_factures(pl, apres, n)


def cmd_ajouter(a, sv):
    pl = sorte_de(a.sorte)
    cle = SORTES[pl][0]
    c = trouver_chantier(donnees(sv), a.chantier)
    existantes = vivantes(c.get(pl))
    connus = set(SORTES[pl][1]) | {k for x in existantes for k in x if k not in META}
    doc = {}
    appliquer(doc, a.champ, pl, connus, existantes=existantes)
    if pl in NUMEROTEES:
        pris = [x for x in existantes if no_cle(x.get("no")) == no_cle(doc.get("no"))]
        if pris and str(doc.get("no") or "").strip():
            sys.exit("le nº %s est déjà pris dans ce chantier (id %s) : rien n'est écrit" % (doc.get("no"), pris[0].get("id")))
    if pl == "postes" and "etat" not in doc:
        doc["etat"] = "attente"
    changes = gardes(pl, {}, doc, a.source_montant, a.accord_dirigeant)
    print("%s — %s (%s)" % (NOMS[pl][1], c.get("nom"), c.get("id")))
    liens = verifier_factures(c, None, {}, doc, a.accord_dirigeant) if pl == "postes" else []
    print("\n".join(montrer_ecart({}, doc) + liens))
    if changes:
        print("  montant : source — %s" % a.source_montant)
    if (a.accord_dirigeant or "").strip():
        print("  accord du Dirigeant : %s" % a.accord_dirigeant)
    if not a.ecrire:
        print("SIMULATION : rien n'est écrit (--ecrire pour écrire).")
        return
    st, rep = appel(sv, "POST", "/api/%s" % pl, {"chantier": c["id"], cle: doc})
    if st not in (200, 201):
        refus(st, rep)
    n = (rep or {}).get(cle) or {}
    print("ÉCRIT : %s nº %s%s, maj %s." % (NOMS[pl][0], n.get("id", "?"), (" (no %s)" % n.get("no")) if n.get("no") else "",
                                         n.get("maj", "?")))
    relire_factures(pl, doc, n)


def relire_factures(pl, envoye, n):
    """Après l'écriture d'un poste : le serveur a-t-il gardé ses factures du coûtant ? Un serveur d'avant le lien les
    ignore sans un mot."""
    if pl != "postes" or "factures" not in envoye:
        return
    voulu, lu = liste_ids(envoye.get("factures")), liste_ids(n.get("factures"))
    if voulu != lu:
        print("ATTENTION : les factures du coûtant relues (%s) ne sont pas celles envoyées (%s) : le lien facture-poste "
              "n'est peut-être pas en ligne. À regarder : fiche poste %s." % (
                  ", ".join(map(str, lu)) or "aucune", ", ".join(map(str, voulu)) or "aucune", n.get("id", "?")))
    else:
        print("Factures du coûtant relues au serveur : %s." % (", ".join(map(str, lu)) or "aucune"))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description="Le module Extras d'Entrepreneur Général, au jeton d'Eve (Éric y écrit).")
    ap.add_argument("--url", default=sb.SITE, help="le serveur (d'office : %s)" % sb.SITE)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("chantiers", help="les chantiers du module et leurs fiches")
    p = sp.add_parser("voir", help="les fiches d'un chantier (NNN, son id ou un mot de son nom)")
    p.add_argument("chantier")
    p.add_argument("--sorte", default="postes", help="postes (d'office), questions, references, documents, lignes, "
                                                       "analyses, heures ou toutes")
    p.add_argument("--json", help="écrire le chantier entier dans ce fichier")
    p = sp.add_parser("fiche", help="une fiche en entier")
    p.add_argument("sorte")
    p.add_argument("id")
    for nom, aide in (("modifier", "changer des champs d'une fiche (relue, fusionnée, renvoyée entière)"),
                      ("ajouter", "une fiche neuve dans un chantier")):
        p = sp.add_parser(nom, help=aide)
        if nom == "ajouter":
            p.add_argument("chantier")
            p.add_argument("sorte")
        else:
            p.add_argument("sorte")
            p.add_argument("id")
        p.add_argument("--champ", action="append", default=[], help="k=v, k+=v ; @fichier pour un long texte")
        p.add_argument("--source-montant", default="", help="qui a fixé le montant, ou d'où il vient")
        p.add_argument("--accord-dirigeant", default="", help="la source écrite de l'accord du Dirigeant : une facture liée à un "
                       "poste qui ne se facture pas, ou une facture déjà présentée au client")
        p.add_argument("--ecrire", action="store_true", help="écrire pour vrai (sinon, une simulation)")
    a = ap.parse_args()
    sv = sb.Serveur(a.url)
    {"chantiers": cmd_chantiers, "voir": cmd_voir, "fiche": cmd_fiche, "modifier": cmd_modifier,
     "ajouter": cmd_ajouter}[a.cmd](a, sv)


if __name__ == "__main__":
    main()
