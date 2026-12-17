# -*- coding: utf-8 -*-
"""matin.py — Le relevé du matin en une commande : tout le mécanique de /matin, puis le point du matin.

Un seul programme fait le mécanique dans l'ordre et ne rend que l'essentiel ; le point du matin (compte_rendu.py
--point) donne les données des sources en texte court, sans dépenser un token. La session n'a plus qu'à juger :
classer les PDF, trier le point et dire l'essentiel à la personne du poste.

    python -u scripts/matin.py              # tout, dans l'ordre
    python -u scripts/matin.py --poste      # l'essentiel du poste, en quelques lignes : n'écrit rien
    python -u scripts/matin.py --sans-point # le mécanique seul

CE QU'IL FAIT, dans l'ordre (chaque étape a son délai ; un délai dépassé est signalé, puis on passe à la suite) :
  1. Outlook : check_setup.py --lancer — l'ouvre s'il dort, attend que MAPI réponde ;
  2. le poste : les boîtes servies, la racine, le jeton des scripts, les suspens de sa fiche `Ordi <Nom>.md` ;
  3. la veille des courriels : la lance si elle est arrêtée ; ses lignes des dernières 24 heures ;
  4. le relevé de la boîte du poste (journal.py courriels --ecrire) ;
  5. la vérification des courriels — chaque boîte que sert l'Outlook du poste, une à la fois, JAMAIS en parallèle
     (verifier_courriels.py voir, règle 6) ;
  6. les fichiers vivants de la comptabilité : rien ici — Éric en est le seul écrivain (fichiers_vivants_compta.py,
     après chaque inscription et à sa passation) : plusieurs postes qui les réécrivaient faisaient des copies en
     conflit ;
  7. la carte STRUCTURE.md (structure.py ecrire ; un seul poste l'écrit, ailleurs l'étape ne fait rien) ;
  8. les PDF à classer, avec le verdict de leur courriel (classer_courriels.py pdf --liste), s'il y en a, et ce qui
     attend dans <Partage>\\Scan : au poste qui mène (le Serveur local, sinon le poste du Répondant), l'Éric du poste
     les traite (une facture : lui ; le reste : l'Eve) ; ailleurs, la liste se lit sans geste (règle 7) ;
  9. le contrôle du rangement et de la base (audit_courriels.py), à l'ouverture et toutes les 30 minutes. Il vérifie
     que chaque courriel de chantier de la boîte est rangé avec ses pièces jointes et que tout est dans les modules
     Demandes et Soumissions. Il constate, la session corrige ; les 30 minutes, c'est la session qui les tient (à
     chaque expiration du Monitor) ;
  10. le point du matin (compte_rendu.py --point).

Sur un poste sans veille — le poste de travail de la personne dont le Serveur local tient le fond
(poste_local.est_poste_de_travail()), ou un poste dont le profil de l'entreprise porte « veille »: false —, les
étapes 3 et 4 ne font rien : la veille et le relevé de sa boîte tournent ailleurs.

Il n'écrit que le relevé et la carte ; il n'envoie rien, ne déplace rien, ne supprime rien. Le point du matin reste à
l'écran.

⚠️ BUDGET : 9 minutes au plus en tout, parce que l'outil Bash de Claude coupe à 10. Une étape qui dépasse son délai —
souvent une fenêtre d'Outlook qui attend à l'écran (« Un programme essaie d'accéder… », « Choix d'un profil ») — est
arrêtée et signalée ; l'étape qui écrit la carte cède sa place au point quand le temps manque (/quitte la refait le
soir).
"""
import argparse
import contextlib
import datetime
import glob
import io
import json
import os
import re
import subprocess
import sys
import time

sys.dont_write_bytecode = True  # rien de compilé dans OneDrive
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
RACINE = os.path.dirname(ICI)  # ...\Equipe_IA
GENERAL = os.path.dirname(RACINE)  # ...\<Partage>
import chemins  # noqa: E402
import entreprise  # noqa: E402
import poste_local  # noqa: E402
LOCAL = entreprise.dossier_local()  # %LOCALAPPDATA%\EquipeIA : l'état propre à ce poste
JOURNAL_VEILLE = os.path.join(LOCAL, "veille_courriels.log")
FICHES = chemins.vivants("Ordis")
TITRE_VEILLE = "Veille courriels - ne pas fermer"
BUDGET = 540  # secondes, en tout
RESERVE_POINT = 75  # gardées pour le point du matin
EVENEMENTS = ("RANGÉ", "PDF", "SCAN", "TRIEUR", "SUSPECT", "À CONFIRMER", "ECHEC", "ERREUR", "PAUSE", "RELEVÉ")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

DEBUT = time.monotonic()
NB_ETAPES = 10


def reste():
    return BUDGET - (time.monotonic() - DEBUT)


def dire(n, titre, etat, lignes=()):
    print("[%d/%d] %s%s" % (n, NB_ETAPES, titre, (" — " + etat) if etat else ""), flush=True)
    for l in lignes:
        print("      " + l, flush=True)


def lancer(args, delai, garder_point=True):
    """Un script du dossier, sortie capturée : (code, lignes, secondes). `code` vaut « délai » si le délai est
    dépassé, « budget » si le temps manque avant même de lancer.
    """
    permis = int(reste() - (RESERVE_POINT if garder_point else 5))
    if permis < 10:
        return "budget", [], 0.0
    # PYTHONIOENCODING seulement : le mode UTF-8 (PYTHONUTF8) ferait lire en UTF-8 la sortie de `tasklist`, écrite
    # dans la page de codes de la console — classer_courriels.py concluait alors « Outlook fermé »
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    env.pop("PYTHONUTF8", None)
    t0 = time.monotonic()
    try:
        r = subprocess.run([sys.executable, "-B"] + args, cwd=RACINE, env=env, capture_output=True,
                           timeout=min(delai, permis))
        sortie, code = (r.stdout or b"") + (r.stderr or b""), r.returncode
    except subprocess.TimeoutExpired as x:
        sortie, code = (x.stdout or b"") + (x.stderr or b""), "délai"
    lignes = [l.rstrip() for l in sortie.decode("utf-8", "replace").splitlines() if l.strip()]
    return code, lignes, time.monotonic() - t0


def rate(code, secondes):
    """Le libellé d'une étape qui n'a pas abouti."""
    if code == "budget":
        return "SAUTÉE — le temps manque (le point du matin passe d'abord)"
    if code == "délai":
        return "DÉLAI DÉPASSÉ (%d s) — une fenêtre d'Outlook attend peut-être à l'écran" % secondes
    return "ÉCHEC (code %s)" % code


def court(texte, n=180):
    t = re.sub(r"\s+", " ", str(texte or "")).strip()
    return t if len(t) <= n else t[:n - 1].rstrip() + "…"


# ------------------------------------------------------------------ le poste
def sur_un_poste_sans_veille():
    """Vrai sur un poste où ni la veille ni le relevé ne tournent : le poste de travail de la personne dont le Serveur
    local tient le fond (poste_local.est_poste_de_travail()), ou un poste dont le profil de l'entreprise porte
    « veille »: false. Sa boîte est relevée et rangée ailleurs : un seul rédacteur par fichier.
    """
    if poste_local.est_poste_de_travail():
        return True
    return entreprise.poste(poste_local.session()).get("veille") is False


def ou_tourne_la_veille():
    """Pour le message d'un poste sans veille."""
    return "sur le Serveur local" if entreprise.cle_du_serveur() else "sur un autre poste"


def personne_du_poste():
    import compte_rendu as C
    return C.personne_du_poste()


def boites_servies():
    """Les boîtes que MAPI sert, lues par outlook_mail.py accounts ; None si Outlook ne répond pas."""
    code, lignes, _dt = lancer(["scripts/outlook_mail.py", "--json", "accounts"], 60)
    if code != 0:
        return None
    try:
        return [x["name"] for x in json.loads("\n".join(lignes)) if x.get("name")]
    except (ValueError, TypeError, KeyError):
        return None


def jeton_present():
    """Le jeton d'Eve est-il là, de la bonne forme ? (acces_base.py ; il ne s'affiche jamais, rien n'est tenté.)"""
    try:
        import acces_base
        with contextlib.redirect_stdout(io.StringIO()):
            return bool(acces_base.jeton())
    except (Exception, SystemExit):  # EG_SITE refusé, fichier illisible : pas de jeton
        return False


def suspens_de_la_fiche(personne, n=6):
    """Les cases ouvertes (« - [ ] ») de la section « En suspens sur ce poste » de la fiche du poste."""
    chemin = os.path.join(FICHES, "Ordi %s.md" % personne)
    try:
        with io.open(chemin, encoding="utf-8") as fh:
            texte = fh.read()
    except OSError:
        return None, []
    m = re.search(r"^## En suspens sur ce poste\s*$(.*?)(?=^## |\Z)", texte, re.M | re.S)
    items = []
    for l in (m.group(1) if m else "").splitlines():
        mm = re.match(r"^- \[ \] (.*)$", l.strip())
        if mm:
            items.append(court(re.sub(r"\*\*|`", "", mm.group(1)), 170))
    return chemin, items[:n]


def etape_poste(n, boites):
    personne, defaut = personne_du_poste()
    lignes = []
    if boites is None:
        lignes.append("boîtes servies : inconnues (Outlook ne répond pas)")
    else:
        ordre = sorted(boites, key=lambda b: (b.lower() != (defaut or "").lower(), b.lower()))
        lignes.append("boîte(s) servie(s) : %s" % ", ".join(
            b + (" (par défaut)" if b.lower() == (defaut or "").lower() else "") for b in ordre))
        # Le piège d'un poste qui sert plusieurs boîtes : sans --account, les commandes visent la boîte par défaut.
        autres = [b for b in ordre if b.lower() != (defaut or "").lower()]
        if autres:
            lignes.append("⚠ sans --account, les commandes visent la boîte par défaut ; pour %s : --account \"%s\" "
                          "AVANT la sous-commande" % (" ou ".join(autres), autres[0]))
    lignes.append("racine du dossier partagé : %s" % GENERAL)
    lignes.append("jeton des scripts (base en ligne) : %s" % ("présent" if jeton_present() else
                                                              "ABSENT — compta, demandes et soumissions en ligne indisponibles"))
    nom_fiche = "Serveur local" if poste_local.est_serveur() else personne
    fiche, items = suspens_de_la_fiche(nom_fiche)
    if fiche:
        lignes.append("fiche : %s — à ouvrir pour un geste propre au poste (imprimer, comptes, clés)"
                      % os.path.relpath(fiche, GENERAL))
        lignes.extend("suspens du poste : " + i for i in items)
    else:
        lignes.append("fiche du poste introuvable (Fichiers vivants\\Ordis\\Ordi %s.md)" % nom_fiche)
    if poste_local.est_serveur():
        dire(n, "Serveur local — l'équipe IA ; la boîte de %s (session %s)" % (personne, os.environ.get("USERNAME") or "?"),
             "", lignes)
    else:
        dire(n, "Poste de %s (session %s)" % (personne, os.environ.get("USERNAME") or "?"), "", lignes)
    return personne, defaut


# ------------------------------------------------------------------ la veille des courriels
def lignes_de_la_veille(heures=24, n=15):
    """Les événements du journal de la veille (RANGÉ, PDF, SUSPECT…) des dernières heures, et son dernier tour."""
    try:
        with io.open(JOURNAL_VEILLE, encoding="utf-8", errors="replace") as fh:
            lignes = [l.rstrip() for l in fh.readlines()[-400:] if l.strip()]
    except OSError:
        return [], None
    borne = datetime.datetime.now() - datetime.timedelta(hours=heures)
    evenements, dernier_tour = [], None
    for l in lignes:
        m = re.match(r"^([A-ZÀ-Ý][A-ZÀ-Ý ]*?) (\d{4}-\d{2}-\d{2} \d{2}:\d{2})", l)
        if not m:
            continue
        try:
            quand = datetime.datetime.strptime(m.group(2), "%Y-%m-%d %H:%M")
        except ValueError:
            continue
        if m.group(1) == "VEILLE":
            dernier_tour = l
        elif quand >= borne and m.group(1) in EVENEMENTS:
            evenements.append(court(l, 220))
    return evenements[-n:], dernier_tour


def etape_veille(n):
    if sur_un_poste_sans_veille():
        dire(n, "Veille des courriels", "%s — rien ici (la boîte de ce poste y est rangée)" % ou_tourne_la_veille())
        return
    code, lignes, _dt = lancer(["scripts/classer_courriels.py", "veille", "--statut"], 60)
    active = any("VEILLE ACTIVE" in l for l in lignes)
    etat = "active"
    if not active and code == 0:
        try:
            subprocess.Popen(["cmd", "/c", "start", TITRE_VEILLE, "/min", sys.executable, "-u",
                              os.path.join("scripts", "classer_courriels.py"), "veille"], cwd=RACINE)
            etat = "ARRÊTÉE — relancée dans sa fenêtre réduite"
        except OSError as x:
            etat = "ARRÊTÉE — relance impossible (%s) : lancer Adjointe.bat" % x
    elif code != 0:
        etat = rate(code, _dt)
    evenements, tour = lignes_de_la_veille()
    extra = ([court(tour, 220)] if tour else []) + (
        ["depuis 24 h :"] + ["  " + e for e in evenements] if evenements else ["rien de neuf depuis 24 h"])
    dire(n, "Veille des courriels", etat, extra)


# ------------------------------------------------------------------ les étapes qui écrivent
def derniere_ligne(lignes, motif=None):
    if motif:
        choix = [l for l in lignes if re.search(motif, l, re.I)]
        if choix:
            return court(choix[-1], 200)
    return court(lignes[-1], 200) if lignes else ""


def etape_script(n, titre, args, delai, motif=None, garder_point=True):
    code, lignes, dt = lancer(args, delai, garder_point)
    if code == 0:
        dire(n, titre, "fait (%d s)" % dt, [derniere_ligne(lignes, motif)] if lignes else [])
    else:
        dire(n, titre, rate(code, dt), [court(l, 200) for l in lignes[-4:]])
    return code


def verification(n, boites, defaut):
    """verifier_courriels.py voir, pour chaque boîte que sert l'Outlook du poste, une à la fois : des lectures Outlook
    simultanées abîment le cache pywin32. Le détail des SUSPECTS et des « à vérifier » est dans le point du matin.
    """
    if not boites:
        dire(n, "Vérification des courriels (règle 6)", "SAUTÉE — Outlook ne répond pas")
        return
    lignes = []
    ordre = sorted(boites, key=lambda b: (b.lower() != (defaut or "").lower(), b.lower()))
    for b in ordre:
        args = ["scripts/verifier_courriels.py"] + ([] if b.lower() == (defaut or "").lower() else ["--account", b]) + ["voir"]
        code, sortie, dt = lancer(args, 300)
        if code != 0:
            lignes.append("%s : %s" % (b, rate(code, dt)))
            continue
        bilan = lire_bilan(b)
        lignes.append("%s : %s (%d s)" % (b, bilan or derniere_ligne(sortie, r"\bOK\b|SUSPECT|VÉRIFIER"), dt))
    dire(n, "Vérification des courriels (règle 6)", "faite" if lignes else "rien", lignes)


def lire_bilan(boite):
    chemin = os.path.join(LOCAL, "verifier_courriels_derniere_%s.json" % re.sub(r"[^a-z0-9]+", "_", boite.lower()))
    try:
        with io.open(chemin, encoding="utf-8") as fh:
            v = json.load(fh)
    except (OSError, ValueError):
        return None
    return "%d courriel(s) sur %s jours — %d SUSPECT(S), %d à vérifier" % (
        int(v.get("total") or 0), v.get("jours"), int(v.get("suspects") or 0), int(v.get("a_verifier") or 0))


def fichiers_scan():
    """Les fichiers qui attendent dans <Partage>\\Scan : [(nom, octets)], ou None si le dossier est illisible. Les noms
    seulement : un scan peut être un document personnel, que personne n'ouvre pour le lister (règle 7).
    """
    dossier = os.path.join(GENERAL, "Scan")
    try:
        noms = sorted(os.listdir(dossier))
    except OSError:
        return None
    sortie = []
    for nom in noms:
        chemin = os.path.join(dossier, nom)
        if nom.startswith(("~$", ".")) or not os.path.isfile(chemin):
            continue
        try:
            sortie.append((nom, os.path.getsize(chemin)))
        except OSError:
            continue
    return sortie


def lignes_du_scan(scan, maxi=15):
    if not scan:
        return []
    # Le Scan n'a qu'un poste qui le vide, le poste qui mène : l'Éric du poste les traite (une facture : lui ; le reste :
    # l'Eve). Ailleurs, la liste se lit sans geste : deux postes qui classeraient le même scan le feraient en double.
    if poste_local.est_poste_qui_mene():
        lignes = ["Scan\\ : %d fichier(s) — l'Éric du poste les traite (une facture : lui ; le reste : l'Eve) : à LIRE, "
                  "classer au dossier du projet, inscrire si facture, puis corbeille (règle 7) ; un fichier personnel "
                  "ne s'ouvre pas, on le laisse et on le dit" % len(scan)]
    else:
        lignes = ["Scan\\ : %d fichier(s) — l'Éric du poste « %s » (le poste qui mène) les traite : rien à faire ici"
                  % (len(scan), poste_local.poste_qui_mene() or "?")]
    lignes += ["  %s (%d Ko)" % (court(nom, 100), max(1, round(o / 1024.0))) for nom, o in scan[:maxi]]
    if len(scan) > maxi:
        lignes.append("  … et %d autre(s)" % (len(scan) - maxi))
    return lignes


def etape_pdf(n):
    # Les PDF sortis des courriels, puis ce qui attend dans Scan\ : tout se trie, sur tous les postes (règle 7).
    scan = fichiers_scan()
    lignes_scan = lignes_du_scan(scan)
    # Toutes les pièces jointes sorties des courriels, pas seulement les PDF : le dossier garde son nom.
    motif = os.path.join(GENERAL, "Dossier Clients", "*", "05. Communication", "PDF à classer", "*")
    nb = len([f for f in glob.glob(motif) if os.path.isfile(f) and not os.path.basename(f).startswith("~$")
              and os.path.basename(f).lower() not in ("desktop.ini", "thumbs.db")])
    if not nb:
        dire(n, "PDF à classer", "aucun" + (" — mais Scan\\ attend" if scan else ""), lignes_scan)
        return
    code, lignes, dt = lancer(["scripts/classer_courriels.py", "pdf", "--liste"], 180)
    if code != 0:
        dire(n, "PDF à classer", "%d pièce(s) — liste : %s" % (nb, rate(code, dt)), lignes_scan)
        return
    garde = [court(l, 220) for l in lignes if not l.startswith("=")][:40]
    dire(n, "PDF à classer", "%d pièce(s) — à LIRE puis classer (pdf-classer), sans redemander" % nb, garde + lignes_scan)


def etape_controle(n):
    # audit_courriels.py constate, la session corrige chaque manque (règle 7).
    titre = "Contrôle du rangement et de la base"
    code, lignes, dt = lancer(["scripts/audit_courriels.py"], 300)
    if code != 0:
        dire(n, titre, rate(code, dt), [court(l, 220) for l in lignes][-6:])
        return
    manques = [l for l in lignes if l.startswith("MANQUE")]
    etat = ("aucun manque (%d s)" % dt) if not manques else \
        "%d manque(s) (%d s) — à CORRIGER, sans redemander ; une décision se dit à la personne" % (len(manques), dt)
    dire(n, titre, etat, [court(l, 260) for l in lignes if not l.startswith("CONTRÔLE")][:40])


def etape_point(n):
    import compte_rendu as C
    ctx = C.Contexte(datetime.date.today(), 10)
    t0 = time.monotonic()
    sections = [C.produire(f, ident, titre, ctx) for ident, titre, f in C.SECTIONS]
    dire(n, "Point du matin", "(%d s) — ci-dessous" % (time.monotonic() - t0))
    print()
    print(C.point_texte(ctx, sections), flush=True)


# ------------------------------------------------------------------ le tout
def main():
    global NB_ETAPES
    p = argparse.ArgumentParser(description="Le relevé du matin en une commande, puis le point du matin.")
    p.add_argument("--poste", action="store_true", help="l'essentiel du poste seulement ; n'écrit rien")
    p.add_argument("--sans-point", action="store_true", help="le mécanique seul, sans le point du matin")
    a = p.parse_args()

    # Un profil encore à l'exemple : ni relevé, ni veille, ni point du matin sur des données d'exemple. La séance fait
    # d'abord l'installation.
    if not entreprise.est_rempli():
        print("PROFIL DE L'ENTREPRISE À REMPLIR — le relevé du matin ne tourne pas sur le profil d'exemple.")
        print("  La suite : lis et suis INSTALLER.md. Ce qui manque : python scripts/entreprise.py --verifier")
        return

    maintenant = datetime.datetime.now()
    if a.poste:
        NB_ETAPES = 1
        etape_poste(1, boites_servies())
        return
    print("RELEVÉ DU MATIN — %s — %s" % (maintenant.strftime("%Y-%m-%d %H:%M"), os.environ.get("USERNAME") or "?"),
          flush=True)

    code, lignes, dt = lancer(["scripts/check_setup.py", "--lancer"], 150)
    outlook = code == 0
    if outlook:
        dire(1, "Outlook", "prêt (%d s)" % dt)
    else:
        dire(1, "Outlook", "PAS PRÊT — %s ; le dire à la personne, ne pas relancer en boucle" % rate(code, dt),
             [court(l, 200) for l in lignes if not l.startswith("[ OK ]")][-6:])
    boites = boites_servies() if outlook else None
    personne, defaut = etape_poste(2, boites)
    etape_veille(3)
    if sur_un_poste_sans_veille():
        dire(4, "Relevé de la boîte du poste", "%s — rien ici (un seul rédacteur de Courriels %s.md)"
             % (ou_tourne_la_veille(), personne))
    elif outlook:
        etape_script(4, "Relevé de la boîte du poste (Courriels %s.md)" % personne,
                     ["scripts/journal.py", "courriels", "--ecrire"], 420)
    else:
        dire(4, "Relevé de la boîte du poste", "SAUTÉ — Outlook ne répond pas")
    verification(5, boites, defaut)
    # Les fichiers vivants comptables : Éric, leur seul écrivain (après chaque inscription, à sa passation).
    dire(6, "Fichiers vivants comptables", "Éric, leur seul écrivain — rien ici")
    etape_script(7, "Carte STRUCTURE.md", ["scripts/structure.py", "ecrire"], 240)
    etape_pdf(8)
    if outlook:
        etape_controle(9)
    else:
        dire(9, "Contrôle du rangement et de la base", "SAUTÉ — Outlook ne répond pas")
    if a.sans_point:
        dire(10, "Point du matin", "SAUTÉ (--sans-point)")
    else:
        etape_point(10)
    print("\n(relevé en %d s)" % (time.monotonic() - DEBUT), flush=True)


if __name__ == "__main__":
    main()
