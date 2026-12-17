#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""extras_materiaux.py — Les matériaux d'extra notés au Bon de travail : chaque jour, les descriptions NOUVELLES, pour
retrouver les factures de ces matériaux et les inscrire en extra (Eve retrouve la facture et la passe à Éric, qui la
classe et l'inscrit : il est le seul écrivain des factures reçues).

Les gars du chantier notent les matériaux utilisés dans la case « Description de l'extra » du Bon de travail d'EG, sous
les heures normales et en extra, dans la fenêtre du E d'une case d'heures ; cette description suffit comme trace écrite
d'un extra. Ce script en liste les textes, une ligne par description non vide :

    NNN. Chantier | AAAA-MM-JJ (jour) | section | employé | heures de la case | texte

    python scripts/extras_materiaux.py                       # les descriptions pas encore vues
    python scripts/extras_materiaux.py --tout                # toutes, vues ou non (« * » : pas encore vue)
    python scripts/extras_materiaux.py --depuis AAAA-MM-JJ   # à partir de cette date (seule, ou avec --tout)
    python scripts/extras_materiaux.py --marquer             # puis retenir comme vues celles qui viennent d'être listées

D'OÙ VIENNENT LES DONNÉES. Une seule lecture, `GET /api/doc` (le document du Bon de travail), au jeton d'Eve
(acces_base.jeton(), jamais affiché), par acces_base.OUVREUR : aucune redirection, le jeton ne suit jamais une adresse de
détour. Pas de jeton, base injoignable ou réponse illisible : un message, le code 1, et aucun nouvel essai.
  - descriptionsExtra[chantier][semaine][section][employé][jour] = texte. Un texte vide (une description effacée reste
    notée, vide) est ignoré.
  - heures[...], même arborescence : la case d'heures de la description, montrée telle que tapée (« 7 », « 2e »,
    « 7+2e », « 7h30 ») ; « sans extra » si elle n'a pas d'heures en extra (la page des Extras de la Comptabilité ne
    montre alors pas cette description), « aucune » si elle est vide, « illisible » si la page ne la lit pas.
  - LA DATE D'UNE CASE suit la page du Bon de travail et le serveur du logiciel : des semaines du dimanche au samedi,
    à l'année de leur samedi, la semaine 1 contenant le 1er janvier.
    ⚠️ Ce n'est PAS la semaine ISO. Les deux tombent souvent d'accord ; mais l'année où ce jour-là tombe un vendredi
    ou un samedi, la semaine 1 de la page commence en décembre, et la semaine ISO 1 le lundi suivant : un calcul ISO
    daterait toute l'année une semaine trop tard. Une case « sem » (toute la semaine, anciennes saisies) se date à son
    samedi, comme au serveur.
  - LE NOM D'UNE SECTION, dans l'ordre de la page et du serveur (sectionDe) : la soumission du chantier
    (sectionsChantier : ses sous-sections, puis ses retirées), puis le bordereau commun, puis les sections ajoutées
    (clés « s… », sectionsAjoutees), sinon la clé seule. Les noms du bordereau commun ne sont pas dans /api/doc : ils
    sont une COPIE de la liste que montre la page du Bon de travail (BORDEREAU plus bas ; la trousse la livre vide).
    La page fait foi : un code absent de la copie se montre seul, sans nom.

L'ÉTAT « VU » vit hors OneDrive : %LOCALAPPDATA%\EquipeIA\extras_materiaux_vus.json. Il porte une clé par description
(chantier|semaine|section|employé|jour, le chantier par son identifiant) et l'empreinte (SHA-256) de son texte : un
texte modifié revient comme nouveau. Ni texte, ni heure, ni montant n'y est écrit. L'écriture est atomique (un fichier
provisoire, puis os.replace). Sans --marquer, rien ne s'écrit, nulle part.

CE QU'IL NE FAIT PAS : il n'écrit RIEN dans la base (ni le Bon de travail, ni la comptabilité) ; il ne trouve pas lui-
même les factures et n'inscrit rien en extra : Eve retrouve la facture du fournisseur et la passe à Éric, qui la classe
puis l'inscrit
(compta_base.py inscrire --extra "Nom de l'extra", simulation d'abord) ; il n'écrit rien sous OneDrive.

Codes de sortie : 0 fait ; 1 pas de jeton, base injoignable ou réponse illisible ; 2 options invalides ; 3 l'état « vu
» n'a pas pu s'écrire (--marquer : rien n'est marqué).
"""
import argparse
import datetime as dt
import hashlib
import http.client
import json
import os
import re
import sys
import tempfile
import unicodedata
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acces_base  # noqa: E402
import entreprise  # noqa: E402

JOURS = ["dim", "lun", "mar", "mer", "jeu", "ven", "sam"]  # l'ordre de la page (getDay)
SEM = "sem"  # une case pour toute la semaine (anciennes saisies)
MAX_JOUR, MAX_SEM = 24.0, 168.0  # les heures d'une case, au plus, comme la page
ETAT = entreprise.dossier_local("extras_materiaux_vus.json")  # %LOCALAPPDATA%\EquipeIA : propre au poste
OK_CODE = re.compile(r"\d{1,4}(\.\d{1,4}){1,4}")  # un code de sous-section (okCode de la page)

# Les noms du bordereau commun du Bon de travail : une COPIE a tenir, « code » : « nom », telle que la page les
# montre (le serveur, lui, relit la page). La trousse la livre VIDE : chaque code se montre alors seul, sans nom.
# Pour la remplir, recopier ici les sections du Bon de travail de l'entreprise, une par ligne, par exemple :
#     '3.01.02': 'Drain français',
BORDEREAU = {
}


class Injoignable(Exception):
    """Pas de jeton, base injoignable ou réponse illisible : le motif, en clair."""


def lire_doc():
    """(réponse, doc) de GET /api/doc — UNE requête, sans nouvel essai ; Injoignable sinon."""
    j = acces_base.jeton()
    if not j:
        raise Injoignable("le jeton d'Eve manque ou n'a pas la forme d'un jeton (acces_base.env ; OneDrive "
                          "est-il en marche ?) : rien n'est tenté")
    req = urllib.request.Request(acces_base.SITE + "/api/doc",
                                 headers={"Authorization": "Bearer " + j, "Accept": "application/json"})
    try:
        with acces_base.OUVREUR.open(req, timeout=60) as r:
            rep = json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        if e.code == 401:
            motif = "la base répond 401 : jeton refusé ou révoqué (python scripts/acces_base.py --verifier)"
        elif 300 <= e.code < 400:
            motif = "la base répond %d : redirection refusée (la connexion est exigée)" % e.code
        elif e.code == 429:
            motif = "la base répond 429 : trop d'essais depuis cette adresse, attendre avant de relancer"
        else:
            motif = "la base répond %d" % e.code
        raise Injoignable(motif) from None
    except (urllib.error.URLError, http.client.HTTPException, OSError) as e:
        raise Injoignable("la base ne répond pas : %s" % (getattr(e, "reason", None) or e)) from None
    except ValueError:
        raise Injoignable("la réponse de la base n'est pas du JSON lisible") from None
    doc = rep.get("doc") if isinstance(rep, dict) else None
    if not isinstance(doc, dict):
        raise Injoignable("la réponse de la base n'a pas de document (« doc »)")
    return rep, doc


def dimanche_avant(d):
    return d - dt.timedelta(days=(d.weekday() + 1) % 7)


def dimanche_de(annee, semaine):
    return dimanche_avant(dt.date(annee, 1, 1)) + dt.timedelta(weeks=semaine - 1)


def semaine_de(d):
    dim = dimanche_avant(d)
    annee = (dim + dt.timedelta(days=6)).year
    return annee, (dim - dimanche_de(annee, 1)).days // 7 + 1


def semaines_dans(annee):
    """Le numéro de la semaine qui contient le dernier samedi de l'année (weeksIn de la page)."""
    dec31 = dt.date(annee, 12, 31)
    return semaine_de(dec31 - dt.timedelta(days=(dec31.weekday() + 2) % 7))[1]


def date_de(cle, jour):
    """La date d'une case (« AAAA-Snn », « lun ») ; une case « sem » se date à son samedi ; None si illisible."""
    m = re.fullmatch(r"(\d{4})-S(\d{2})", cle or "")
    if not m:
        return None
    annee, semaine = int(m.group(1)), int(m.group(2))
    if not (1900 <= annee <= 2200 and 1 <= semaine <= semaines_dans(annee)):
        return None
    if jour == SEM:
        i = 6
    elif jour in JOURS:
        i = JOURS.index(jour)
    else:
        return None
    return dimanche_de(annee, semaine) + dt.timedelta(days=i)


# ---------- une case d'heures, lue comme la page (partsOf) : (normales, extra), None (vide) ou « illisible »
def un_nombre(s):
    m = re.fullmatch(r"(\d{1,3})(?:h|:)([0-5]\d)", s)
    if m:
        return float(m.group(1)) + int(m.group(2)) / 60
    s = re.sub(r"h$", "", s).replace(",", ".", 1)
    return float(s) if re.fullmatch(r"(\d+\.?\d*|\.\d+)", s) else float("nan")


def parts(brut, maxi):
    s = re.sub(r"\s", "", str("" if brut is None else brut).strip().lower())
    if not s:
        return None
    m = re.fullmatch(r"([^+]+)\+([^+]+)e", s)
    if m:
        n, x = un_nombre(m.group(1)), un_nombre(m.group(2))
    elif s.endswith("e"):
        n, x = 0.0, un_nombre(s[:-1])
    else:
        n, x = un_nombre(s), 0.0
    if n == n and x == x and n >= 0 and x >= 0 and n + x <= maxi:  # n == n : pas NaN
        return n, x
    return "illisible"


def sous(o, *cles):
    """o[c1][c2]… sans jamais lever : None dès qu'un niveau manque ou n'est pas un objet."""
    for c in cles:
        if not isinstance(o, dict):
            return None
        o = o.get(c)
    return o


def objets(o):
    return o.items() if isinstance(o, dict) else ()


def heures_de(doc, ch, semaine, sec, emp, jour):
    brut = sous(doc, "heures", ch, semaine, sec, emp, jour)
    if brut is None or not str(brut).strip():
        return "aucune"
    tape = " ".join(str(brut).split())
    p = parts(brut, MAX_SEM if jour == SEM else MAX_JOUR)
    if p == "illisible":
        return "%s (illisible)" % tape
    if p is None or not p[1] > 0:
        return "%s (sans extra)" % tape
    return tape


# ---------- le nom d'une section, dans l'ordre de sectionDe (page) et de section_de (serveur)
def propre(t):
    return " ".join(str("" if t is None else t).split())


def libelle(code, nom):
    return "%s %s" % (code, nom) if nom else code


def sections_du_chantier(doc, ch):
    """({code: nom} des sous-sections de la soumission du chantier, {code: nom} de ses sous-sections retirées), lus
    défensivement : sectionsChantier n'est écrit que par le serveur, pour un chantier venu d'une soumission acceptée.
    """
    e = sous(doc, "sectionsChantier", ch)
    actives, retirees = {}, {}
    if not isinstance(e, dict):
        return actives, retirees
    for x in e.get("sections") if isinstance(e.get("sections"), list) else ():
        for y in x.get("sous") if isinstance(x, dict) and isinstance(x.get("sous"), list) else ():
            code = y.get("code") if isinstance(y, dict) else None
            if isinstance(code, str) and OK_CODE.fullmatch(code) and code not in actives:
                actives[code] = propre(y.get("nom"))
    for y in e.get("retirees") if isinstance(e.get("retirees"), list) else ():
        code = y.get("code") if isinstance(y, dict) else None
        if isinstance(code, str) and OK_CODE.fullmatch(code) and code not in actives and code not in retirees:
            retirees[code] = propre(y.get("nom"))
    return actives, retirees


class Sections:
    def __init__(self, doc):
        self.doc = doc
        self.par_chantier = {}
        self.ajoutees = {}
        for x in doc.get("sectionsAjoutees") if isinstance(doc.get("sectionsAjoutees"), list) else ():
            if isinstance(x, dict) and isinstance(x.get("id"), str) and x["id"] not in self.ajoutees:
                self.ajoutees[x["id"]] = x

    def nom(self, cle, ch):
        if ch not in self.par_chantier:
            self.par_chantier[ch] = sections_du_chantier(self.doc, ch)
        actives, retirees = self.par_chantier[ch]
        if cle in actives:
            return libelle(cle, actives[cle])
        if cle in retirees:
            return libelle(cle, retirees[cle]) + " (retirée de la soumission)"
        if cle in BORDEREAU:
            return libelle(cle, BORDEREAU[cle])
        x = self.ajoutees.get(cle)
        if x:
            code, nom = propre(x.get("code")), propre(x.get("nom"))
            return (libelle(code, nom) if code else (nom or cle)) + (" (retirée)" if x.get("retire") else "")
        return cle


# ---------- les descriptions
def empreinte(texte):
    return hashlib.sha256(unicodedata.normalize("NFC", texte.strip()).encode("utf-8")).hexdigest()[:16]


def cle_tri(t):
    return unicodedata.normalize("NFD", str(t)).encode("ascii", "ignore").decode().lower()


def descriptions(doc):
    """Chaque description non vide : un dict (cle, empreinte, ch, semaine, sec, emp, jour, texte, date)."""
    for ch, semaines in objets(doc.get("descriptionsExtra")):
        for semaine, secs in objets(semaines):
            for sec, emps in objets(secs):
                for emp, jours in objets(emps):
                    for jour, texte in objets(jours):
                        if not isinstance(texte, str) or not texte.strip():
                            continue
                        yield {"cle": "|".join((ch, semaine, sec, emp, jour)), "empreinte": empreinte(texte),
                               "ch": ch, "semaine": semaine, "sec": sec, "emp": emp, "jour": jour,
                               "texte": texte, "date": date_de(semaine, jour)}


# ---------- l'état « vu », hors OneDrive
def lire_etat(chemin):
    """({clé: {"empreinte", "vu"}}, problème) — problème : None, ou pourquoi l'état n'a pas pu se lire."""
    try:
        with open(chemin, encoding="utf-8") as f:
            o = json.load(f)
    except FileNotFoundError:
        return {}, None
    except (OSError, ValueError) as e:
        return {}, "%s : %s" % (type(e).__name__, e)
    vus = o.get("vus") if isinstance(o, dict) else None
    if not isinstance(vus, dict):
        return {}, "forme inattendue (pas de « vus »)"
    return {k: v for k, v in vus.items() if isinstance(v, dict) and isinstance(v.get("empreinte"), str)}, None


def ecrire_etat(chemin, vus):
    """Écriture atomique : un fichier provisoire dans le même dossier, puis os.replace."""
    dossier = os.path.dirname(os.path.abspath(chemin))
    os.makedirs(dossier, exist_ok=True)
    fd, provisoire = tempfile.mkstemp(prefix=".extras_materiaux_vus.", suffix=".tmp", dir=dossier)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump({"v": 1, "maj": dt.datetime.now().isoformat(timespec="seconds"), "vus": vus}, f,
                      ensure_ascii=False, indent=1, sort_keys=True)
            f.flush()
            os.fsync(f.fileno())
        os.replace(provisoire, chemin)
    except BaseException:
        try:
            os.remove(provisoire)
        except OSError:
            pass
        raise


# ---------- la ligne
def date_affichee(d):
    if d["date"] is None:
        return "????-??-?? (%s %s, date illisible)" % (d["semaine"], d["jour"])
    if d["jour"] == SEM:
        return "%s (sem : toute la semaine du %s)" % (d["date"], d["date"] - dt.timedelta(days=6))
    return "%s (%s)" % (d["date"], d["jour"])


def texte_affiche(t):
    return " / ".join(" ".join(ligne.split()) for ligne in t.strip().splitlines() if ligne.strip())


def heure_locale(maj):
    """« AAAA-MM-JJTHH:MM:SS.sssZ » (UTC, comme la base l'écrit) → « AAAA-MM-JJ HH:MM », à l'heure du poste."""
    try:
        return dt.datetime.fromisoformat(str(maj).replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d %H:%M")
    except (TypeError, ValueError):
        return str(maj or "?")


def une_date(s):
    try:
        return dt.date.fromisoformat(s)
    except ValueError:
        raise argparse.ArgumentTypeError("date attendue sous la forme AAAA-MM-JJ : %r" % s) from None


def main():
    for flux in (sys.stdout, sys.stderr):
        if hasattr(flux, "reconfigure"):  # une sortie remplacée (capturée par un autre script) n'en a pas
            flux.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Les descriptions de l'extra (les matériaux) du Bon de travail d'EG : "
                                             "par défaut, celles pas encore vues (lecture seule : rien n'est écrit "
                                             "dans la base).")
    ap.add_argument("--tout", action="store_true", help="toutes les descriptions, vues ou non")
    ap.add_argument("--depuis", type=une_date, metavar="AAAA-MM-JJ", help="seulement à partir de cette date")
    ap.add_argument("--marquer", action="store_true",
                    help="après l'affichage, retenir comme vues celles qui viennent d'être listées")
    ap.add_argument("--etat", default=ETAT, help=argparse.SUPPRESS)  # un fichier d'état d'essai
    a = ap.parse_args()

    try:
        rep, doc = lire_doc()
    except Injoignable as e:
        print("!! %s." % e)
        return 1

    vus, probleme = lire_etat(a.etat)
    noms = {c.get("id"): propre(c.get("nom")) for c in doc.get("chantiers") or () if isinstance(c, dict)}
    sections = Sections(doc)
    toutes = list(descriptions(doc))
    for d in toutes:
        d["neuve"] = (vus.get(d["cle"]) or {}).get("empreinte") != d["empreinte"]
        d["chantier"] = noms.get(d["ch"]) or "chantier inconnu (%s)" % d["ch"]
        d["section"] = sections.nom(d["sec"], d["ch"])
    nouvelles = sum(d["neuve"] for d in toutes)
    choisies = [d for d in toutes if (a.tout or d["neuve"])
                and (a.depuis is None or d["date"] is None or d["date"] >= a.depuis)]
    choisies.sort(key=lambda d: (d["date"] or dt.date.max, cle_tri(d["chantier"]), cle_tri(d["emp"]),
                                 cle_tri(d["section"]), d["semaine"], d["jour"]))

    print("Descriptions de l'extra — Bon de travail, révision %s (document du %s)" % (rep.get("rev", "?"),
                                                                                     heure_locale(doc.get("maj"))))
    if probleme:
        print("!! L'état « vu » (%s) ne se lit pas (%s) : tout est montré comme nouveau." % (a.etat, probleme))
    if a.tout:
        print("   (« * » : pas encore vue)")
    for d in choisies:
        print("%s%s | %s | %s | %s | %s | %s" % (("* " if d["neuve"] else "  ") if a.tout else "", d["chantier"],
                                                 date_affichee(d), d["section"], d["emp"],
                                                 heures_de(doc, d["ch"], d["semaine"], d["sec"], d["emp"], d["jour"]),
                                                 texte_affiche(d["texte"])))
    portee = " depuis le %s" % a.depuis if a.depuis else ""
    if a.tout:
        print("%d description(s) listée(s)%s, dont %d pas encore vue(s) ; %d non vide(s) au Bon de travail, %d "
              "nouvelle(s) en tout." % (len(choisies), portee, sum(d["neuve"] for d in choisies), len(toutes),
                                        nouvelles))
    elif choisies:
        print("%d description(s) nouvelle(s)%s, sur %d non vide(s) au Bon de travail." % (len(choisies), portee,
                                                                                         len(toutes)))
    else:
        print("Aucune description nouvelle%s (%d non vide(s) au Bon de travail, dont %d pas encore vue(s) en tout)."
              % (portee, len(toutes), nouvelles))
    sans_date = [d for d in choisies if d["date"] is None]
    if sans_date:
        print("!! %d description(s) à la date illisible : montrées quand même, en fin de liste." % len(sans_date))

    if a.marquer:
        a_marquer = [d for d in choisies if d["neuve"]]
        if not a_marquer:
            print("--marquer : rien de neuf à marquer, l'état n'est pas touché.")
            return 0
        quand = dt.datetime.now().isoformat(timespec="seconds")
        try:
            if probleme and os.path.exists(a.etat):
                garde = "%s.illisible-%s" % (a.etat, dt.datetime.now().strftime("%Y%m%d-%H%M%S"))
                os.replace(a.etat, garde)
                print("   l'état illisible est gardé sous %s" % garde)
            for d in a_marquer:
                vus[d["cle"]] = {"empreinte": d["empreinte"], "vu": quand}
            ecrire_etat(a.etat, vus)
        except OSError as e:
            print("!! L'état « vu » ne s'écrit pas (%s) : rien n'est marqué." % e)
            return 3
        print("--marquer : %d description(s) retenue(s) comme vue(s) — %s" % (len(a_marquer), a.etat))
    return 0


if __name__ == "__main__":
    sys.exit(main())
