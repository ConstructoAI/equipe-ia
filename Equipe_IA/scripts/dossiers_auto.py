"""Le dossier OneDrive de chaque nouveau projet, créé seul.

Le numéro vient de la base d'EG ; le nom est « NNN. Client », sans parenthèses, 40 caractères au plus.

Ce que fait un tour (la veille du poste qui crée l'appelle toutes les 10 minutes, la première fois 10 minutes après son
départ ; ailleurs, rien) :
  1. il lit la base : les numéros (GET /soumission/api/dossiers : le plancher et les réservations), les soumissions
     (leur champ « dossier ») et les cartes du CRM ;
  2. pour chaque NNN AU-DESSUS du plancher qui n'a pas de dossier « NNN. » au disque, il cherche un nom SÛR : le client
     de la plus ancienne soumission à ce NNN qui en a un ; sinon, pour une réservation liée à une carte du CRM, le
     client de la carte ; sinon, pour une réservation de nouveau_projet.py, le nom qu'il a donné. Sans nom sûr, il
     attend (jamais de nom inventé, jamais d'adresse : elle s'ajoute au fichier vivant) ;
  3. il crée le dossier par `nouveau_projet.py creer "<client>" --numero NNN` (les 38 sous-dossiers ; la trousse si le
     gabarit est là), passe le relais à Clara au fil (le fichier vivant) et écrit une ligne DOSSIER pour l'Adjointe
     (l'entrée PROJETS de courriels_projet.py).
Garde-fous :
  - rien sous le plancher ni sans plancher ; rien pour un NNN qui a déjà son dossier (un second tour ne fait rien, une
    révision R1, R2 au même NNN non plus) ; rien pour une soumission ou une carte à la corbeille ;
  - un délai : 30 minutes après la soumission ou la réservation (le temps qu'une session d'un autre poste crée le
    dossier elle-même et que OneDrive l'apporte ici), 2 heures pour une réservation de nouveau_projet.py, qui crée son
    dossier lui-même (on ne prend le relais que s'il a échoué) ;
  - rien pour un nom d'essai (« essai », « test ») ; rien si OneDrive ne tourne pas ; trois dossiers au plus par tour ;
  - un seul poste crée : le poste qui mène — le Serveur local s'il y en a un au profil de l'entreprise, sinon le poste
    du Répondant (poste_local.poste_qui_mene, la même règle que le tableau du fil) ; chaque attente, chaque échec ne se
    dit qu'une fois par veille.

    python scripts/dossiers_auto.py voir     # ce qui serait créé, ce qui attend, et pourquoi ; rien n'est écrit
    python scripts/dossiers_auto.py creer    # un tour, pour de vrai (le poste qui crée seulement)
"""
import datetime
import os
import re
import subprocess
import sys
import unicodedata

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import entreprise  # noqa: E402
import poste_local  # noqa: E402


# Le poste qui crée les dossiers : le poste qui mène (le Serveur local s'il y en a un au profil de l'entreprise, sinon le
# poste du Répondant, sinon le premier poste du profil) — la même règle que le tableau du fil.
POSTE_CREATEUR = poste_local.poste_qui_mene()
MAX_PAR_TOUR = 3
DELAI_NEUF = 30 * 60  # secondes : une soumission, une carte
DELAI_NOUVEAU_PROJET = 2 * 3600  # secondes : une réservation de nouveau_projet.py
# Le nom du dossier entier (« NNN. Client »), au plus : chaque caractère se paie sur tous les chemins en dessous, et la
# racine du dossier partagé est longue sur certains postes.
NOM_MAX = 40
RE_NUMERO = re.compile(r"^(\d{3})\.\s")
RE_ESSAI = re.compile(r"\b(essais?|tests?|bidon|exemple|supprimer)\b", re.I)
INTERDITS = '<>:"/\\|?*'
PREFIXE_NP = "nouveau_projet.py : "
_DEJA_DIT = set()


def dossier_clients():
    import nouveau_projet
    return nouveau_projet.DOSSIER_CLIENTS


def numeros_au_disque(racine):
    pris = set()
    if os.path.isdir(racine):
        for x in os.listdir(racine):
            m = RE_NUMERO.match(x)
            if m and os.path.isdir(os.path.join(racine, x)):
                pris.add(m.group(1))
    return pris


def noms_au_disque(racine):
    """Les noms des dossiers « NNN. … » du disque (pour la garde du client déjà présent)."""
    try:
        return [x for x in os.listdir(racine) if RE_NUMERO.match(x) and os.path.isdir(os.path.join(racine, x))]
    except OSError:
        return []


MOTS_VIDES = {"les", "des", "une", "aux", "rue", "avenue", "chemin", "boul", "route", "inc", "projet", "client"}


def _mots_nom(v):
    """Les mots d'un nom de client (trois lettres et plus, sans accents ni adresse entre parenthèses)."""
    v = re.sub(r"\(.*?\)", " ", str(v or ""))
    v = unicodedata.normalize("NFKD", v).encode("ascii", "ignore").decode().lower()
    return {m for m in re.findall(r"[a-z]{3,}", v) if m not in MOTS_VIDES}


def client_deja_au_disque(nom, nnn, noms_disque):
    """Le dossier du disque, sous un AUTRE numéro, qui porte déjà ce client, ou "".

    Même client : les mêmes mots, ou tous les mots de l'un (deux au moins) dans l'autre, ou deux mots en commun.
    Rien n'est alors créé : la ligne DOSSIER le dit, et une personne tranche (même projet : la soumission reprend
    le numéro du dossier ; nouveau projet : nouveau_projet.py creer).
    """
    a = _mots_nom(nom)
    if not a:
        return ""
    for d in sorted(noms_disque):
        m = RE_NUMERO.match(d)
        if not m or m.group(1) == nnn:
            continue
        b = _mots_nom(d[m.end():])
        if not b:
            continue
        if a == b or (a <= b and len(a) >= 2) or (b <= a and len(b) >= 2) or len(a & b) >= 2:
            return d
    return ""


def numero_de_carte(cartes, nnn, soumissions_liees=(), questionnaire=None):
    """(la carte, son numéro) quand une carte du CRM liée à ce NNN — par la réservation, ou parce que sa soumission
    rattachée est celle de ce NNN — porte déjà un AUTRE numéro de dossier (le champ `crm.dossier`) ; sinon None. Le
    numéro de la carte passe avant tout.
    """
    liees = []
    if questionnaire is not None and str(questionnaire) in cartes:
        liees.append(cartes[str(questionnaire)])
    ids = {str(s.get("id")) for s in soumissions_liees if s.get("id") is not None}
    liees += [q for q in cartes.values() if ids and str(q.get("soumission")) in ids]
    for q in liees:
        d = str(((q.get("crm") or {}).get("dossier")) or "").strip()
        if d.isdigit() and d.zfill(3) != nnn:
            return q.get("id"), d.zfill(3)
    return None


def nom_propre(v):
    """Le nom du client, sans caractère interdit, coupé sur un mot pour que « NNN. Nom » tienne en NOM_MAX."""
    v = "".join("-" if c in INTERDITS else c for c in str(v or ""))
    v = re.sub(r"\s+", " ", v).strip().rstrip(". ")
    place = NOM_MAX - len("000. ")
    if len(v) > place:
        coupe = v[:place + 1].rsplit(" ", 1)[0] if " " in v[:place + 1] else v[:place]
        v = coupe.strip().rstrip(".,;:- ")
    return v


def age(iso, maintenant):
    """Les secondes écoulées depuis un horodatage de la base (« AAAA-MM-JJTHH:MM:SS.sssZ »), ou None s'il manque."""
    try:
        t = datetime.datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=datetime.timezone.utc)
    return (maintenant - t).total_seconds()


def plan(dossiers_api, soumissions_api, crm_api, au_disque, maintenant=None, noms_disque=()):
    """Sans rien lire ni écrire : (à créer [(nnn, nom, source)], en attente [(nnn, raison)] — à dire,
    patience [(nnn, raison)] — le délai qui court, à taire, avis [texte]).
    """
    maintenant = maintenant or datetime.datetime.now(datetime.timezone.utc)
    reserves = dossiers_api.get("reserves") or []
    planchers = [int(r["numero"]) for r in reserves if r.get("plancher") and str(r.get("numero", "")).isdigit()]
    if not planchers:
        return [], [], [], ["aucun plancher dans la base : rien ne se crée"]
    plancher = max(planchers)
    par_nnn = {}
    for s in soumissions_api.get("soumissions") or []:
        d = str(s.get("dossier") or "").strip()
        if not s.get("supprime") and d.isdigit() and int(d) > plancher:
            par_nnn.setdefault(d.zfill(3), []).append(s)
    cartes = {str(q["id"]): q for q in (crm_api or {}).get("questionnaires") or []
              if isinstance(q, dict) and q.get("id") is not None}
    res_par_nnn = {}
    for r in reserves:
        n = str(r.get("numero") or "")
        if n.isdigit() and int(n) > plancher and not r.get("plancher"):
            res_par_nnn[n.zfill(3)] = r
    a_creer, attente, patience = [], [], []
    for nnn in sorted(set(par_nnn) | set(res_par_nnn)):
        if nnn in au_disque:
            continue
        nom, source, delai = "", "", DELAI_NEUF
        if nnn in par_nnn:
            liste = sorted(par_nnn[nnn], key=lambda s: str(s.get("cree") or ""))
            depuis = liste[0].get("cree")
            for s in liste:
                if nom_propre(s.get("client")):
                    nom, source = nom_propre(s.get("client")), "la soumission nº %s" % s.get("id")
                    break
            if not nom:
                attente.append((nnn, "la soumission nº %s n'a pas encore de client : on attend son nom" % liste[0].get("id")))
                continue
        else:
            r = res_par_nnn[nnn]
            depuis = r.get("reserve")
            if r.get("questionnaire") is not None:
                q = cartes.get(str(r["questionnaire"]))
                if not q or q.get("supprime"):
                    attente.append((nnn, "réservé pour la carte qr#%s, introuvable ou à la corbeille" % r["questionnaire"]))
                    continue
                nom, source = nom_propre(q.get("client")), "la carte qr#%s du CRM" % q.get("id")
            elif str(r.get("pour") or "").startswith(PREFIXE_NP):
                nom, source = nom_propre(str(r["pour"])[len(PREFIXE_NP):]), "la réservation de nouveau_projet.py"
                delai = DELAI_NOUVEAU_PROJET
            if not nom:
                attente.append((nnn, "réservé sans nom sûr (« %s ») : on attend la soumission" % str(r.get("pour") or "")[:60]))
                continue
        lien = numero_de_carte(cartes, nnn, par_nnn.get(nnn, ()), (res_par_nnn.get(nnn) or {}).get("questionnaire"))
        if lien:
            if lien[1] in au_disque and nnn not in par_nnn:
                # On le tait au journal ; `voir` le dit.
                patience.append((nnn, "brûlé : « %s », de %s, est au dossier %s (la carte qr#%s et sa soumission) ; "
                                      "rien à créer" % (nom, source, lien[1], lien[0])))
                continue
            attente.append((nnn, "« %s », de %s : la carte qr#%s porte déjà le dossier %s — la soumission doit reprendre "
                                 "ce numéro ; rien créé" % (nom, source, lien[0], lien[1])))
            continue
        if RE_ESSAI.search(nom):
            attente.append((nnn, "nom d'essai (« %s », de %s) : rien créé ; un vrai client se crée à la main, "
                                 "nouveau_projet.py creer \"…\" --numero %s" % (nom, source, nnn)))
            continue
        jumeau = client_deja_au_disque(nom, nnn, noms_disque)
        if jumeau:
            attente.append((nnn, "« %s », de %s : ce client a déjà le dossier « %s » — même projet ou nouveau ? Rien "
                                 "créé ; même projet : la soumission reprend son numéro ; nouveau projet : "
                                 "nouveau_projet.py creer \"…\" --numero %s" % (nom, source, jumeau, nnn)))
            continue
        a = age(depuis, maintenant)
        if a is not None and a < delai:
            patience.append((nnn, "« %s », de %s : créé dans %d min" % (nom, source, max(1, int((delai - a) // 60)))))
            continue
        a_creer.append((nnn, nom, source))
    avis = []
    if len(a_creer) > MAX_PAR_TOUR:
        avis.append("%d dossiers à créer d'un coup (plus de %d) : rien fait, à vérifier — %s" % (
            len(a_creer), MAX_PAR_TOUR, ", ".join(n for n, _, _ in a_creer)))
        a_creer = []
    return a_creer, attente, patience, avis


def lire_la_base():
    import nouveau_projet as N
    code, d = N.base_eg("GET", "/soumission/api/dossiers")
    if code != 200:
        raise RuntimeError("GET /soumission/api/dossiers : %s" % code)
    code, s = N.base_eg("GET", "/soumission/api/soumissions")
    if code != 200:
        raise RuntimeError("GET /soumission/api/soumissions : %s" % code)
    code, c = N.base_eg("GET", "/qr/api/etat")
    return d, s, (c if code == 200 else {})


def onedrive_tourne():
    """OneDrive est-il lancé ? Lu en octets : la sortie de tasklist n'est pas en UTF-8. Dans le doute : non."""
    try:
        r = subprocess.run(["tasklist", "/FI", "IMAGENAME eq OneDrive.exe", "/NH"], capture_output=True, timeout=30,
                           stdin=subprocess.DEVNULL)
        return b"onedrive.exe" in (r.stdout or b"").lower()
    except (OSError, subprocess.SubprocessError):
        return False


def _une_fois(lignes, cle, texte):
    if cle not in _DEJA_DIT:
        _DEJA_DIT.add(cle)
        lignes.append(texte)


def tour(quand):
    """Un tour de veille : les lignes à écrire au journal. Ne crée que sur le poste qui crée (POSTE_CREATEUR)."""
    if not POSTE_CREATEUR or poste_local.session() != POSTE_CREATEUR:
        return []
    d, s, c = lire_la_base()
    a_creer, attente, _patience, avis = plan(d, s, c, numeros_au_disque(dossier_clients()),
                                             noms_disque=noms_au_disque(dossier_clients()))
    lignes = []
    for t in avis:
        _une_fois(lignes, ("avis", t), "DOSSIER %s : ⚠️ %s" % (quand, t))
    for nnn, raison in attente:
        _une_fois(lignes, ("attente", nnn, raison), "DOSSIER %s : %s en attente — %s" % (quand, nnn, raison))
    if not a_creer:
        return lignes
    if not onedrive_tourne():
        _une_fois(lignes, ("onedrive",), "DOSSIER %s : ⚠️ OneDrive ne tourne pas : %s attend(ent) qu'il reparte" % (
            quand, ", ".join(n for n, _, _ in a_creer)))
        return lignes
    _DEJA_DIT.discard(("onedrive",))
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    for nnn, nom, source in a_creer:
        r = subprocess.run([sys.executable, os.path.join(ICI, "nouveau_projet.py"), "creer", nom, "--numero", nnn],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600,
                           stdin=subprocess.DEVNULL, env=env)
        sortie = (r.stdout or "") + (r.stderr or "")
        if r.returncode != 0:
            fin = sortie.strip().splitlines()[-1][:200] if sortie.strip() else "code %s" % r.returncode
            _une_fois(lignes, ("echec", nnn, fin), "ECHEC %s : dossier %s (« %s », de %s) — %s" % (quand, nnn, nom, source, fin))
            continue
        trousse = ("sans la trousse (gabarit de projet introuvable : modeles\\gabarit_projet)" if "INTROUVABLE" in sortie
                   else "avec la trousse")
        lignes.append("DOSSIER %s : « %s. %s » créé seul, de %s, %s — ajouter %s à la table PROJETS de "
                      "courriels_projet.py (noms, adresse avec son numéro civique)" % (quand, nnn, nom, source, trousse, nnn))
        f = subprocess.run([sys.executable, os.path.join(ICI, "fil.py"), "passer", "--de", "adjointe", "--a", "clara",
                            "--projet", nnn, "--etape", "2", "--texte",
                            "Dossier « %s. %s » créé seul (38 sous-dossiers, %s), de %s : ouvrir son fichier vivant"
                            % (nnn, nom, trousse, source)], capture_output=True, timeout=120,
                           stdin=subprocess.DEVNULL, env=env)
        if f.returncode != 0:
            lignes.append("ECHEC %s : le relais du dossier %s à Clara n'est pas écrit au fil — le passer à la main "
                          "(fil.py passer)" % (quand, nnn))
    return lignes


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    cmd = sys.argv[1] if len(sys.argv) > 1 else "voir"
    if cmd in ("-h", "--help", "/?"):
        print(__doc__)
        return
    if cmd == "voir":
        d, s, c = lire_la_base()
        a_creer, attente, patience, avis = plan(d, s, c, numeros_au_disque(dossier_clients()),
                                                noms_disque=noms_au_disque(dossier_clients()))
        print("plancher et réservations :", [(r.get("numero"), r.get("plancher")) for r in d.get("reserves") or []])
        print("OneDrive :", "tourne" if onedrive_tourne() else "NE TOURNE PAS (rien ne se créerait)")
        for t in avis:
            print("⚠️", t)
        for nnn, nom, source in a_creer:
            print("À CRÉER    %s. %s   (de %s)" % (nnn, nom, source))
        for nnn, raison in patience:
            print("%s %s : %s" % ("BRÛLÉ     " if raison.startswith("brûlé") else "PATIENCE  ", nnn, raison))
        for nnn, raison in attente:
            print("EN ATTENTE %s : %s" % (nnn, raison))
        if not (a_creer or attente or patience or avis):
            print("Rien à créer : chaque numéro au-dessus du plancher a son dossier.")
    elif cmd == "creer":
        for l in tour(datetime.datetime.now().strftime("%Y-%m-%d %H:%M")):
            print(l)
    else:
        sys.exit("commandes : voir, creer")


if __name__ == "__main__":
    main()
