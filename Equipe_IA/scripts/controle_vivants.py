"""controle_vivants.py — Le contrôle des fichiers vivants des dossiers de projet, avant les revues du Répondant.

Chaque jour de semaine, avant les revues, l'Eve du poste vérifie en lecture les fichiers vivants des dossiers de sa
Clara : la date de chaque fichier vivant contre la pièce la plus récente arrivée au dossier (sans la comptabilité ni les
réponses automatiques), les demandes de prix et les décisions de « Ma journée ». Un dossier en retard : elle réveille sa
Clara avec la liste exacte (le dossier, la pièce ou la décision) ; Clara les met à jour, puis se remet en veille. Rien en
retard : Clara reste en veille.

LECTURE SEULE : rien n'est écrit, ni au disque ni dans la base. Pour chaque dossier « NNN. … » de Dossier Clients :
  - le fichier vivant : 03. Soumission Client\\fichier_vivant_projet.md, sa date de modification ;
  - la pièce la plus récente : un fichier arrivé au dossier (la plus récente de sa création et de sa modification, pour
    une copie qui garde sa date d'origine), hors du 03 (le travail de Clara et de Mathieu), de la comptabilité (07, 08),
    des « Anciennes versions » et des archives, et hors des réponses automatiques ;
  - la demande de prix la plus récemment touchée (GET /demandes/api/etat, le jeton d'Eve) ;
  - la décision la plus récente de « Ma journée » : une réponse d'une personne (source « verifie ») sous une tâche du
    projet (GET /qr/api/taches?repondues_depuis=…).
Un dossier est EN RETARD quand l'une des trois est plus récente que son fichier vivant.

LES DOSSIERS VISÉS : sans --dossiers, le script les trouve lui-même — chaque dossier « NNN. … » de Dossier Clients qui
a un fichier vivant (la plage 900-999 des gabarits et des essais exclue). Avec --dossiers, ceux de la liste seulement
(les dossiers d'une Clara, quand chaque poste tient les siens) ; un dossier de la liste sans fichier vivant est en retard.

Usage : python scripts/controle_vivants.py [--dossiers 101-110,115] [--jours 30] [--json]
Code de sortie : 0 rien en retard ; 1 au moins un dossier en retard ; 2 erreur.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acces_base  # noqa: E402
import chemins  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

CLIENTS = os.path.join(chemins.GENERAL, "Dossier Clients")
VIVANT = os.path.join("03. Soumission Client", "fichier_vivant_projet.md")
# Les dossiers de premier niveau qui ne comptent pas : le travail de Clara et de Mathieu (03), la comptabilité (07, 08).
SAUTER_HAUT = re.compile(r"^(03|07|08)\.", re.I)
SAUTER_PARTOUT = re.compile(r"anciennes versions|^archives?$|^\.", re.I)
AUTOMATIQUE = re.compile(r"r[ée]ponse automatique|automatic reply|absence du bureau|out of office|"
                         r"remis\s*:|non remis|undeliverable|delivery status", re.I)
# Un CLAUDE.md (les consignes d'une session, au dossier des Extras par exemple) n'est pas une pièce du projet, et un
# verrou d'AutoCAD (.dwl, .dwl2 : le dessin ouvert sur un poste) non plus : tous deux feraient de faux retards.
FICHIER_A_SAUTER = re.compile(r"^(~\$|desktop\.ini$|thumbs\.db$|claude\.md$)|\.(tmp|lnk|bak|dwl|dwl2)$", re.I)


NUMERO_RESERVE_MIN = 900  # 900-999 : les gabarits et les essais, jamais un chantier


def dossiers_voulus(spec):
    """[(NNN, nom du dossier)] : ceux de la liste (« 101-110,115 »), ou, sans liste, chaque dossier de chantier qui a un
    fichier vivant."""
    if not os.path.isdir(CLIENTS):
        raise RuntimeError("Dossier Clients introuvable : %s" % CLIENTS)
    if not spec.strip():
        trouves = []
        for nom in sorted(os.listdir(CLIENTS)):
            m = re.match(r"^(\d{3})\. ", nom)
            if (m and int(m.group(1)) < NUMERO_RESERVE_MIN and os.path.isdir(os.path.join(CLIENTS, nom))
                    and os.path.isfile(os.path.join(CLIENTS, nom, VIVANT))):
                trouves.append((m.group(1), nom))
        return trouves
    voulus = set()
    for morceau in spec.split(","):
        morceau = morceau.strip()
        if "-" in morceau:
            a, b = morceau.split("-", 1)
            voulus.update("%03d" % n for n in range(int(a), int(b) + 1))
        elif morceau:
            voulus.add("%03d" % int(morceau))
    trouves = []
    for nom in sorted(os.listdir(CLIENTS)):
        m = re.match(r"^(\d{3})\. ", nom)
        if m and m.group(1) in voulus and os.path.isdir(os.path.join(CLIENTS, nom)):
            trouves.append((m.group(1), nom))
    return trouves


def piece_la_plus_recente(dossier):
    meilleur = (0.0, "")
    for haut in os.listdir(dossier):
        chemin_haut = os.path.join(dossier, haut)
        if not os.path.isdir(chemin_haut) or SAUTER_HAUT.match(haut) or SAUTER_PARTOUT.search(haut):
            continue
        for racine, sous, fichiers in os.walk(chemin_haut):
            sous[:] = [s for s in sous if not SAUTER_PARTOUT.search(s)]
            for f in fichiers:
                if FICHIER_A_SAUTER.search(f) or AUTOMATIQUE.search(f):
                    continue
                p = os.path.join(racine, f)
                try:
                    st = os.stat(p)
                except OSError:
                    continue
                quand = max(st.st_mtime, st.st_ctime)
                if quand > meilleur[0]:
                    meilleur = (quand, os.path.relpath(p, dossier))
    return meilleur


def appel(chemin):
    jeton = acces_base.jeton()
    if not jeton:
        raise RuntimeError("pas de jeton d'Eve (acces_base.env)")
    req = urllib.request.Request(acces_base.site() + chemin, headers={"Accept": "application/json",
                                                                       "Authorization": "Bearer " + jeton})
    with acces_base.OUVREUR.open(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def instant(v):
    """Une date ISO (avec ou sans heure) en secondes depuis l'époque, ou 0."""
    if not v or not isinstance(v, str):
        return 0.0
    try:
        if len(v) == 10:
            return dt.datetime.strptime(v, "%Y-%m-%d").timestamp()
        return dt.datetime.fromisoformat(v.replace("Z", "+00:00")).timestamp()
    except ValueError:
        return 0.0


def demandes_par_projet():
    rep = appel("/demandes/api/etat")
    par = {}
    for d in rep.get("demandes") or []:
        if d.get("supprime"):
            continue
        # /demandes/api/etat rend les champs à la racine (projet, maj, volet, fournisseur), sans « doc » ; on garde
        # « doc » s'il revient un jour.
        doc = d.get("doc") if isinstance(d.get("doc"), dict) else d
        nnn = (doc.get("projet") or "")[:3]
        if not re.match(r"^\d{3}$", nnn):
            continue
        quand = max(instant(d.get("maj")), instant(doc.get("maj")))
        if quand > par.get(nnn, (0.0, ""))[0]:
            par[nnn] = (quand, "demande de prix nº %s (%s, %s)" % (d.get("id"), doc.get("volet") or "?",
                                                                     doc.get("fournisseur") or "?"))
    return par


def decisions_par_projet(jours):
    depuis = (dt.date.today() - dt.timedelta(days=jours)).isoformat()
    rep = appel("/qr/api/taches?" + urllib.parse.urlencode({"repondues_depuis": depuis}))
    par = {}
    for t in rep.get("taches") or []:
        nnn = t.get("projet") or ""
        if not re.match(r"^\d{3}$", nnn) or t.get("supprime"):
            continue
        for r in t.get("reponses") or []:
            if r.get("source") != "verifie":
                continue
            quand = instant(r.get("quand"))
            if quand > par.get(nnn, (0.0, ""))[0]:
                par[nnn] = (quand, "réponse de %s sous la tâche nº %s" % (r.get("par") or "?", t.get("id")))
    return par


def heure(ts):
    return dt.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M") if ts else "—"


def main():
    ap = argparse.ArgumentParser(description="Le contrôle des fichiers vivants des dossiers de projet (lecture seule).")
    ap.add_argument("--dossiers", default="",
                    help="les dossiers visés, « 101-110,115 » (ceux d'une Clara) ; sans liste, chaque dossier de "
                         "chantier qui a un fichier vivant")
    ap.add_argument("--jours", type=int, default=30, help="la fenêtre des décisions de « Ma journée »")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        voulus = dossiers_voulus(a.dossiers)
    except (OSError, RuntimeError, ValueError) as x:
        print("ERREUR : %s ; rien conclu." % x)
        return 2
    if not voulus:
        print("Aucun dossier de chantier visé (aucun fichier vivant dans %s) : rien à contrôler." % CLIENTS)
        return 0
    try:
        demandes = demandes_par_projet()
        decisions = decisions_par_projet(a.jours)
    except Exception as x:  # la base injoignable : le dire, sans rien conclure
        print("ERREUR : la base ne répond pas (%s) ; contrôle incomplet, rien conclu." % x)
        return 2
    resultats = []
    for nnn, nom in voulus:
        dossier = os.path.join(CLIENTS, nom)
        vivant = os.path.join(dossier, VIVANT)
        t_vivant = os.path.getmtime(vivant) if os.path.isfile(vivant) else 0.0
        t_piece, piece = piece_la_plus_recente(dossier)
        t_dem, dem = demandes.get(nnn, (0.0, ""))
        t_dec, dec = decisions.get(nnn, (0.0, ""))
        motifs = []
        if not t_vivant:
            motifs.append("aucun fichier vivant")
        if t_piece > t_vivant:
            motifs.append("pièce du %s : %s" % (heure(t_piece), piece))
        if t_dem > t_vivant:
            motifs.append("%s, le %s" % (dem, heure(t_dem)))
        if t_dec > t_vivant:
            motifs.append("%s, le %s" % (dec, heure(t_dec)))
        resultats.append({"dossier": nom, "vivant": heure(t_vivant), "retard": bool(motifs), "motifs": motifs})
    if a.json:
        print(json.dumps(resultats, ensure_ascii=False, indent=1))
    else:
        en_retard = [r for r in resultats if r["retard"]]
        print("CONTRÔLE DES FICHIERS VIVANTS — %s — %d dossier(s), %d en retard" % (
            dt.datetime.now().strftime("%Y-%m-%d %H:%M"), len(resultats), len(en_retard)))
        for r in en_retard:
            print("  EN RETARD · %s (fichier vivant : %s)" % (r["dossier"], r["vivant"]))
            for m in r["motifs"]:
                print("      - %s" % m)
        if not en_retard:
            print("  Rien en retard : Clara reste en veille.")
    return 1 if any(r["retard"] for r in resultats) else 0


if __name__ == "__main__":
    sys.exit(main())
