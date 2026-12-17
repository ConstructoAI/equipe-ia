"""La feuille de temps de la semaine, pour la Comptabilité, chaque lundi matin.

Les heures viennent du Bon de travail d'EG (`GET /api/doc`, au jeton d'Eve ; jamais affiché). La semaine est du lundi
au dimanche (--lundi), ou du dimanche au samedi (--dimanche, comme le Bon de travail) : le choix de la Comptabilité,
posé une fois dans DEFAUT (plus bas). La page range ses semaines du dimanche au samedi : un lundi-dimanche chevauche
donc deux clés « AAAA-Snn », un dimanche-samedi n'en a qu'une. Une case se lit comme la page (`partsOf`) : « 7 » = 7 h
normales, « 2e » = 2 h en extra, « 7+2e », « 7h30 », « 7:30 », « 7,5 ».

DEUX CALCULS INDÉPENDANTS, comparés au centième : A part des dates de la semaine et va chercher chaque case ; B
parcourt toutes les cases du document, retrouve la date de chacune et garde celles de la semaine, avec son propre
lecteur de cases. S'ils diffèrent, rien n'est rendu (code 2) et l'écart est dit. Une case illisible ou « sem » (toute
la semaine, sans jour) est dite, jamais devinée.

    python scripts/feuille_temps.py                        # la dernière semaine finie, à la façon de DEFAUT (plus bas)
    python scripts/feuille_temps.py --lundi AAAA-MM-JJ     # une semaine précise, du lundi au dimanche
    python scripts/feuille_temps.py --dimanche AAAA-MM-JJ  # une semaine précise, du dimanche au samedi
    python scripts/feuille_temps.py --dimanche             # la dernière semaine finie, du dimanche au samedi (--lundi aussi)
    python scripts/feuille_temps.py --json F               # le détail, écrit dans F (« jours » : l'ordre des colonnes)
    python scripts/feuille_temps.py --noter-faite          # noter faite une feuille faite autrement, sans la refaire

La feuille faite se note au lundi que la semaine contient (une semaine du dimanche 6 au samedi 12 : le lundi 7) : la
veille du poste de la Comptabilité attend ce lundi-là, par une égalité.

Rien n'est écrit dans la base ; rien n'est envoyé : la session remet le texte à la Comptabilité, et un courriel, s'il en
faut un, reste en brouillon (règle 1 du CLAUDE.md). La date de la dernière feuille faite vit hors du dossier partagé,
dans %LOCALAPPDATA%\\EquipeIA\\feuille_temps_faite.json : la veille ne redit pas une feuille déjà faite.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import unicodedata
import urllib.request
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acces_base  # noqa: E402
import entreprise  # noqa: E402

BASE = acces_base.site()   # la production ; en essai (EG_SITE), le serveur d'essai de ce poste
JOURS_PAGE = ["dim", "lun", "mar", "mer", "jeu", "ven", "sam"]   # l'ordre de la page (getDay)
NOMS_JOURS = {0: "lundi", 1: "mardi", 2: "mercredi", 3: "jeudi", 4: "vendredi", 5: "samedi", 6: "dimanche"}   # weekday
MAX_JOUR = 24
# La semaine sans --lundi ni --dimanche : « lundi » (du lundi au dimanche) ou « dimanche » (du dimanche au samedi, comme
# le Bon de travail). Le choix de la Comptabilité : il se pose ici une fois, et plus rien n'est à retenir chaque lundi.
DEFAUT = "lundi"
PREMIER_JOUR = {"lundi": 0, "dimanche": 6}   # le premier jour de la semaine (weekday)


def nom_jour(d):
    return NOMS_JOURS[d.weekday()]


def derniere_semaine(auj, semaine):
    """Le premier jour de la dernière semaine finie : celle dont le dernier jour tombe avant `auj` (pour « lundi »,
    `auj - (auj.weekday() + 7)`)."""
    dernier = (PREMIER_JOUR[semaine] + 6) % 7
    fin = auj - dt.timedelta(days=(auj.weekday() - dernier) % 7 or 7)
    return fin - dt.timedelta(days=6)


def lire_json(chemin):
    """Une lecture au jeton d'Eve, par acces_base.OUVREUR : aucune redirection suivie, le jeton ne part jamais
    ailleurs."""
    req = urllib.request.Request(BASE + chemin, headers={"Authorization": "Bearer " + acces_base.jeton()})
    with acces_base.OUVREUR.open(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


# ---------- les semaines de la page : du dimanche au samedi, l'année de leur samedi, la semaine 1 contient le 1er janvier
def dimanche_avant(d):
    return d - dt.timedelta(days=(d.weekday() + 1) % 7)


def dimanche_de(annee, semaine):
    return dimanche_avant(dt.date(annee, 1, 1)) + dt.timedelta(weeks=semaine - 1)


def cle_de(d):
    dim = dimanche_avant(d)
    annee = (dim + dt.timedelta(days=6)).year
    return "%d-S%02d" % (annee, (dim - dimanche_de(annee, 1)).days // 7 + 1)


def date_de(cle, jour):
    m = re.fullmatch(r"(\d{4})-S(\d{2})", cle)
    if not m or jour not in JOURS_PAGE:
        return None
    return dimanche_de(int(m.group(1)), int(m.group(2))) + dt.timedelta(days=JOURS_PAGE.index(jour))


# ---------- calcul A : le lecteur de la page (partsOf), porté tel quel
def un_nombre(s):
    m = re.fullmatch(r"(\d{1,3})(?:h|:)([0-5]\d)", s)
    if m:
        return float(m.group(1)) + int(m.group(2)) / 60
    s = re.sub(r"h$", "", s).replace(",", ".", 1)
    return float(s) if re.fullmatch(r"(\d+\.?\d*|\.\d+)", s) else float("nan")


def parts_a(brut):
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
    if n == n and x == x and n >= 0 and x >= 0 and n + x <= MAX_JOUR:  # n == n : pas NaN
        return n, x
    return "illisible"


def calcul_a(doc, debut):
    tot, illis = {}, []
    for i in range(7):
        d = debut + dt.timedelta(days=i)
        cle, jour = cle_de(d), JOURS_PAGE[(d.weekday() + 1) % 7]
        for ch, semaines in doc.get("heures", {}).items():
            for sec, emps in (semaines.get(cle) or {}).items():
                for emp, jours in emps.items():
                    if jour not in jours:
                        continue
                    p = parts_a(jours[jour])
                    if p is None:
                        continue
                    if p == "illisible":
                        illis.append((d.isoformat(), ch, sec, emp, jours[jour]))
                        continue
                    t = tot.setdefault(emp, [0.0, 0.0, [0.0] * 7])
                    t[0] += p[0]
                    t[1] += p[1]
                    t[2][i] += p[0] + p[1]
    return tot, illis


# ---------- calcul B : toutes les cases, leur date, un autre lecteur (en Decimal)
def heures_b(s):
    """Un nombre d'heures : « 7 », « 7,5 », « 7.5 », « 7h30 », « 7:30 », « 7h »."""
    s = s.replace(",", ".")
    if re.fullmatch(r"\d{1,3}[h:]\d{2}", s):
        h, mn = re.split(r"[h:]", s)
        if int(mn) > 59:
            raise ValueError(s)
        return Decimal(h) + Decimal(mn) / Decimal(60)
    s = s[:-1] if s.endswith("h") else s
    if not re.fullmatch(r"\d+(\.\d*)?|\.\d+", s):
        raise ValueError(s)
    return Decimal(s)


def parts_b(brut):
    s = "".join(str("" if brut is None else brut).split()).lower()
    if s == "":
        return None
    try:
        if "+" in s:
            gauche, droite = s.split("+", 1)
            if not droite.endswith("e") or "+" in droite:
                raise ValueError(s)
            n, x = heures_b(gauche), heures_b(droite[:-1])
        elif s.endswith("e"):
            n, x = Decimal(0), heures_b(s[:-1])
        else:
            n, x = heures_b(s), Decimal(0)
    except (ValueError, ArithmeticError):
        return "illisible"
    return (n, x) if n + x <= MAX_JOUR else "illisible"


def calcul_b(doc, debut):
    fin = debut + dt.timedelta(days=6)
    tot, illis, sem = {}, [], []
    for ch, semaines in doc.get("heures", {}).items():
        for cle, sections in semaines.items():
            for sec, emps in sections.items():
                for emp, jours in emps.items():
                    for jour, val in jours.items():
                        if jour == "sem":
                            premier = date_de(cle, "dim")
                            if premier and premier <= fin and premier + dt.timedelta(days=6) >= debut:
                                sem.append((cle, ch, sec, emp, val))
                            continue
                        d = date_de(cle, jour)
                        if d is None or not (debut <= d <= fin):
                            continue
                        p = parts_b(val)
                        if p is None:
                            continue
                        if p == "illisible":
                            illis.append((d.isoformat(), ch, sec, emp, val))
                            continue
                        t = tot.setdefault(emp, [Decimal(0), Decimal(0), [Decimal(0)] * 7])
                        t[0] += p[0]
                        t[1] += p[1]
                        t[2][(d - debut).days] += p[0] + p[1]
    return tot, illis, sem


def h(x):
    return ("%.2f" % float(x)).replace(".", ",")


def cle_tri(nom):
    return unicodedata.normalize("NFD", nom).encode("ascii", "ignore").decode().lower()


def liste_fr(noms):
    return noms[0] if len(noms) == 1 else ", ".join(noms[:-1]) + " et " + noms[-1]


def texte(tot, debut, sans_heures):
    tn = sum(v[0] for v in tot.values())
    tx = sum(v[1] for v in tot.values())
    lignes = ["TOTAL DE LA SEMAINE : %s h, dont %s h normales et %s h en extra." % (h(tn + tx), h(tn), h(tx)),
              "PAR EMPLOYÉ (normales + extra = total)"]
    dates = [debut + dt.timedelta(days=i) for i in range(7)]
    for emp in sorted(tot, key=cle_tri):
        n, x, jours = tot[emp]
        # la fin de semaine : le samedi et le dimanche de la semaine, dans l'ordre de la semaine
        fin_sem = ["%s h le %s %d" % (h(jours[i]), nom_jour(dates[i]), dates[i].day)
                   for i in range(7) if dates[i].weekday() in (5, 6) and jours[i]]
        lignes.append("- %s : %s + %s = %s h%s" % (emp, h(n), h(x), h(n + x),
                      (" (dont %s)" % " et ".join(fin_sem)) if fin_sem else ""))
    if sans_heures:
        lignes.append("- %s : aucune heure saisie." % liste_fr(sorted(sans_heures, key=cle_tri)))
    return "\n".join(lignes)


# Notée quand les deux calculs concordent, ou par --noter-faite (une feuille faite autrement).
FAITE = entreprise.dossier_local("feuille_temps_faite.json")  # %LOCALAPPDATA%\EquipeIA : propre au poste


def noter_faite(lundi):
    # La marque ne recule jamais : refaire la feuille d'une semaine plus ancienne ne doit pas effacer celle d'une
    # semaine plus récente (la veille la redirait à tort).
    try:
        with open(FAITE, encoding="utf-8") as f:
            deja = json.load(f).get("lundi") or ""
        if deja and deja > str(lundi):
            return True
    except (OSError, ValueError, AttributeError):
        pass
    try:
        os.makedirs(os.path.dirname(FAITE), exist_ok=True)
        with open(FAITE, "w", encoding="utf-8") as f:
            json.dump({"lundi": str(lundi), "quand": dt.datetime.now().isoformat(timespec="seconds")}, f)
        return True
    except OSError:
        return False


def main():
    ap = argparse.ArgumentParser(description="La feuille de temps de la semaine, pour la Comptabilité (lecture seule).")
    quelle = ap.add_mutually_exclusive_group()
    quelle.add_argument("--lundi", nargs="?", const="", metavar="AAAA-MM-JJ",
                        help="la semaine du lundi au dimanche, de ce lundi (sans date : la dernière semaine finie)")
    quelle.add_argument("--dimanche", nargs="?", const="", metavar="AAAA-MM-JJ",
                        help="la semaine du dimanche au samedi, de ce dimanche (sans date : la dernière semaine finie)")
    ap.add_argument("--json", help="écrire le détail dans ce fichier")
    ap.add_argument("--noter-faite", action="store_true",
                    help="seulement noter la feuille de cette semaine faite (la veille ne la redit plus), sans la refaire")
    a = ap.parse_args()
    if a.lundi is not None:
        semaine, date = "lundi", a.lundi
    elif a.dimanche is not None:
        semaine, date = "dimanche", a.dimanche
    else:
        semaine, date = DEFAUT, ""
    if date:
        debut = dt.date.fromisoformat(date)
        if debut.weekday() != PREMIER_JOUR[semaine]:
            sys.exit("refus : %s n'est pas un %s" % (debut, semaine))
    else:
        debut = derniere_semaine(dt.date.today(), semaine)
    fin = debut + dt.timedelta(days=6)
    # La marque de la feuille faite : le lundi que la semaine contient (le début, pour une semaine du lundi).
    lundi = debut + dt.timedelta(days=(7 - debut.weekday()) % 7)
    if a.noter_faite:
        quoi = ("feuille du lundi %s" % lundi if semaine == "lundi"
                else "feuille du dimanche %s au samedi %s (sa marque : le lundi %s)" % (debut, fin, lundi))
        print("%s notée faite : %s" % (quoi, "oui" if noter_faite(lundi) else "ÉCHEC (rien écrit)"))
        return
    if not acces_base.jeton():
        sys.exit("refus : le jeton d'Eve manque (acces_base.env)")
    rep = lire_json("/api/doc")
    doc = rep.get("doc", rep)
    ta, ia = calcul_a(doc, debut)
    tb, ib, sem = calcul_b(doc, debut)
    # la comparaison, au centième
    ecarts = []
    for emp in sorted(set(ta) | set(tb), key=cle_tri):
        va = ta.get(emp, [0.0, 0.0, [0.0] * 7])
        vb = tb.get(emp, [Decimal(0), Decimal(0), [Decimal(0)] * 7])
        for k, nom in ((0, "normales"), (1, "extra")):
            if round(float(va[k]), 2) != round(float(vb[k]), 2):
                ecarts.append("%s, %s : A %s, B %s" % (emp, nom, h(va[k]), h(vb[k])))
        for i in range(7):
            if round(float(va[2][i]), 2) != round(float(vb[2][i]), 2):
                ecarts.append("%s, %s : A %s, B %s" % (emp, nom_jour(debut + dt.timedelta(days=i)), h(va[2][i]),
                                                       h(vb[2][i])))
    if sorted(map(str, ia)) != sorted(map(str, ib)):
        ecarts.append("les cases illisibles diffèrent : A %s ; B %s" % (ia, ib))
    # les employés de chantier sans heures : la liste des capacités (chantier : vrai)
    try:
        cap = lire_json("/api/capacites")
        chantier = [c["nom"] for c in cap.get("capacites", []) if c.get("chantier")]
    except Exception:
        chantier = []
    sans = [n for n in chantier if n not in ta]
    print("Feuille de temps du %s %s au %s %s — Bon de travail, révision %s" % (
        nom_jour(debut), debut, nom_jour(fin), fin, rep.get("rev", "?")))
    if cle_de(debut) == cle_de(fin):
        print("Clé de la page : %s (la semaine du dimanche au samedi)" % cle_de(debut))
    else:
        print("Clés de la page : %s et %s (semaines du dimanche au samedi)" % (cle_de(debut), cle_de(fin)))
    print("Calcul A : %d employé(s) ; calcul B : %d employé(s)" % (len(ta), len(tb)))
    if ia or ib:
        print("CASES ILLISIBLES (non comptées) :", ia or ib)
    if sem:
        print("CASES « SEMAINE » sans jour (non comptées, à voir) :", sem)
    if a.json:
        # « lundi » : la marque de la feuille faite ; les jours de A et de B, dans l'ordre de « jours » (« premier_jour »,
        # « debut », « fin » et « jours » viennent après les autres clés)
        json.dump({"lundi": str(lundi), "A": {k: [v[0], v[1], v[2]] for k, v in ta.items()},
                   "B": {k: [float(v[0]), float(v[1]), [float(z) for z in v[2]]] for k, v in tb.items()},
                   "illisibles": ia, "semaine": sem, "ecarts": ecarts,
                   "premier_jour": semaine, "debut": str(debut), "fin": str(fin),
                   "jours": [[nom_jour(debut + dt.timedelta(days=i)), str(debut + dt.timedelta(days=i))]
                             for i in range(7)]}, open(a.json, "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
    if ecarts:
        print("ÉCART ENTRE LES DEUX CALCULS — rien n'est rendu :")
        for e in ecarts:
            print("  " + e)
        sys.exit(2)
    print("Les deux calculs concordent au centième.\n")
    print("Objet : Feuille de temps — semaine du %d au %d %s %d (Eve)" % (
        debut.day, fin.day, ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre",
                             "octobre", "novembre", "décembre"][fin.month - 1], fin.year))
    print()
    print(texte(ta, debut, sans))
    noter_faite(lundi)


if __name__ == "__main__":
    main()
