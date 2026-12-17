"""Le fil du parcours : les relais entre les sessions de l'équipe IA, écrits, suivis, et montrés au Répondant.

Le parcours (l'ordre des étapes, qui fait quoi) est `Equipe_IA\\Clara\\parcours_client.md`, tenu par Clara ; ce fil en
porte les RELAIS, un par ligne.

Les fichiers, dans `Equipe_IA\\Clara\\` :
  - `fil_du_parcours_<poste>.log` : un journal PAR POSTE (la clé du poste au profil de l'entreprise), en ajout seul ;
    chaque poste n'écrit que le sien : deux postes qui écrivent le même fichier font des copies en conflit. Une ligne
    par geste :
        AAAA-MM-JJ HH:MM:SS | #XX12 | ÉTAT | de → à | projet | étape | texte
    Le numéro porte le préfixe du poste : deux lettres, fixées au profil (« prefixe_fil »).
    ÉTAT : PASSÉ (un relais), PRIS (celle qui le reçoit l'a pris), BLOQUÉ (il attend quelque chose du dehors : un
    fournisseur, une pièce), FAIT, ANNULÉ, REPONDANT (un point d'arrêt : une décision qui attend le Répondant), INFO
    (une annonce qui ne demande rien). Les lignes PRIS, BLOQUÉ, FAIT et ANNULÉ sont adressées à celle qui a passé le
    relais.
  - `fil_du_parcours.md` : le tableau, tiré de TOUS les journaux et REFAIT par ce script — jamais écrit à la main.
    Un seul poste l'écrit : le Serveur local s'il y en a un, sinon le poste du Répondant (poste_local.poste_qui_mene) ;
    à chacun de ses relais, et à chaque ligne nouvelle que son « suivre » voit arriver d'un autre poste.

Les noms sont fixes — ceux de l'équipe (entreprise.MEMBRES), plus le Répondant et « toutes » :
    adjointe (Eve), clara (Clara), dessinateur (Jessica), ingenieur (Paul), estimateur (Mathieu), eric (Éric),
    avocat (Hélène), notaire (Gabriel), repondant, toutes.
Un ancien nom (entreprise.ANCIENS_NOMS), dans une commande ou une ligne d'avant au journal, se lit au nouveau.
Le Monitor de chaque session :
    python -u scripts/fil.py suivre --pour clara
(une ligne par relais nouveau qui lui est adressé, ou à « toutes » ; ne s'arrête pas de lui-même.)

Entre les postes, Eve à Eve seulement : une spécialiste (tous les noms sauf adjointe) ne voit que ce qui lui est adressé
au journal de SON poste, plus les annonces à « toutes » d'une Eve, ou de son poste ; ce qui va à une spécialiste d'un
autre poste passe par les deux Eve (adjointe → adjointe), ou commence par « Pour la Clara du poste de … » (« Pour
l'Éric du Serveur local, … ») : seule la spécialiste de ce poste le voit. Un relais d'Eve à Eve commence par « Pour l'Eve
du poste de … » (le prénom de la personne du poste, « du Dirigeant », « de la Comptabilité », « qui mène »…), « Pour
les Eve des postes de … », « Pour l'Eve du Serveur local » ou « Pour l'Eve de mon poste (…), l'Eve du poste de … » :
seules les Eve de ces
postes le voient. Sans ce début, toutes le voient. Un « (1 de 2) » en tête ne change rien ; une parenthèse suivie d'une
suite d'adresse (« (pour Prénom), l'Eve du poste de … ») est sautée, toute autre parenthèse ferme l'adresse. L'Eve et
le tableau voient tout. `--tous-postes` lève le filtre (un essai, un secours).

Commandes :
    python scripts/fil.py passer --de adjointe --a clara --projet 101 --etape 5 --texte "Prix reçu : vérifier la portée"
    python scripts/fil.py passer --de clara --a repondant --projet 101 --etape 6 --texte "Prix au client prêt"   # point d'arrêt
    python scripts/fil.py passer --de adjointe --a toutes --projet équipe --etape — --texte "…" --info       # une annonce
    python scripts/fil.py prendre 12 --par clara        # un numéro nu (« 12 ») vise le journal de ce poste
    python scripts/fil.py bloquer 12 --par clara --texte "attend la réponse du fournisseur"
    python scripts/fil.py fait 12 --par clara [--texte "…"]
    python scripts/fil.py annuler 12 --par adjointe --texte "doublon du 11"
    python scripts/fil.py voir [--pour clara]      # ce qui est ouvert (pour elle, ou pour tous), tous postes ; avec
                                                   # --pour, aussi ses INFO et les INFO « → toutes » depuis sa dernière
                                                   # ligne ici, et, une fois, celles d'avant que « voir » n'a jamais
                                                   # montrées ici ; --revoir : toutes, sept jours
    python scripts/fil.py suivre --pour clara      # pour le Monitor
    python scripts/fil.py tableau                  # refaire le tableau (le poste qui l'écrit)
    python scripts/fil.py chemin                   # le dossier et le journal de ce poste

Un texte court, sur une ligne (1 200 caractères au plus) ; le projet par son numéro (« 101 ») ; pas de mot de passe,
de jeton ni de montant qui n'ait rien à y faire. Une annonce « → toutes » passée depuis plus de deux jours ouvrables se
tait dans « voir --pour » (« voir » sans --pour la montre). Écriture une à la fois, sous verrou (le verrou ne vaut que
sur ce poste : d'où un journal par poste).
"""
import argparse
import datetime
import functools
import glob
import os
import re
import sys
import time
from pathlib import Path

# FIL_DOSSIER, FIL_POSTE et FIL_VUS_DOSSIER pour un essai.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chemins  # noqa: E402
import entreprise  # noqa: E402
import poste_local  # noqa: E402

# Les noms au fil : ceux des huit membres de l'équipe (entreprise.MEMBRES, dans l'ordre de entreprise.SESSIONS), le
# Répondant (un point d'arrêt) et « toutes » (une annonce).
MEMBRES_AU_FIL = tuple(entreprise.MEMBRES[k]["fil"] for k in entreprise.SESSIONS)
NOMS = MEMBRES_AU_FIL + ("repondant", "toutes")
SPECIALISTES = tuple(n for n in MEMBRES_AU_FIL if n != "adjointe")   # Eve à Eve : le journal de leur poste (pour_elle)
ARRET = "REPONDANT"                                                  # un point d'arrêt : une décision attend le Répondant
ETATS_OUVERTS = ("PASSÉ", "PRIS", "BLOQUÉ", ARRET)
ETAPES = {
    "1": "La demande", "2": "Le dossier", "3": "L'estimation", "4": "Les demandes de prix",
    "5": "Les soumissions reçues", "6": "La soumission client", "7": "La vente", "8": "Le chantier",
    "9": "Les extras", "10": "La facturation", "11": "La fin", "—": "—",
}

# Les postes du profil de l'entreprise : clé -> (clé, préfixe des numéros). Le tableau s'écrit d'un seul poste : le
# Serveur local s'il y en a un, sinon le poste du Répondant, sinon le premier poste du profil.
POSTES = {p["cle"].lower(): (p["cle"].lower(), entreprise.prefixe_du_fil(p["cle"])) for p in entreprise.postes()}
POSTE_DU_TABLEAU = poste_local.poste_qui_mene()

GENERAL = Path(chemins.GENERAL)
DOSSIER = Path(os.environ.get("FIL_DOSSIER") or chemins.dossier("Clara"))
TABLEAU = DOSSIER / "fil_du_parcours.md"

LIGNE = re.compile(r"^(?P<quand>\d{4}-\d{2}-\d{2} \d{2}:\d{2}(?::\d{2})?) \| #(?P<n>[A-Z]{2}\d+) \| (?P<etat>[A-ZÉ]+) \| "
                   r"(?P<de>[a-z]+) → (?P<a>[a-z]+) \| (?P<projet>[^|]*) \| (?P<etape>[^|]*) \| (?P<texte>.*)$")


@functools.lru_cache(maxsize=1)
def poste():
    """(nom du poste, préfixe des numéros), d'après poste_local (poste.txt, sinon la session Windows) ; FIL_POSTE pour
    un essai.
    """
    s = (os.environ.get("FIL_POSTE") or poste_local.session() or "").lower()
    if s in POSTES:
        return POSTES[s]
    sys.exit("refus : poste inconnu (session « %s ») ; les postes du profil de l'entreprise : %s"
             % (s, ", ".join(POSTES) or "aucun — remplir profil_entreprise.json"))


def journal_local():
    return DOSSIER / ("fil_du_parcours_%s.log" % poste()[0])


def verrou_local():
    if os.environ.get("FIL_DOSSIER"):
        DOSSIER.mkdir(parents=True, exist_ok=True)  # un essai seulement
    return DOSSIER / ("fil_du_parcours_%s.lock" % poste()[0])


def maintenant(secondes=True):
    """À la seconde dans le journal : deux postes qui écrivent dans la même minute restent dans l'ordre."""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S" if secondes else "%Y-%m-%d %H:%M")


def court(quand):
    """Une heure lisible pour le tableau : à la minute."""
    return quand[:16]


def propre(texte, longueur=400):
    """Une seule ligne, sans barre verticale (le séparateur) ni caractère de contrôle."""
    t = re.sub(r"[\x00-\x1f\x7f]+", " ", str(texte or "")).replace("|", "/")
    t = re.sub(r"\s+", " ", t).strip()
    return t[:longueur]


TEXTE_MAX = 1200  # caractères ; au-delà, refus : le détail va dans un fichier, et le texte y renvoie


def texte_entier(texte):
    """Le texte d'un relais, propre et ENTIER : refusé au-delà de TEXTE_MAX, jamais coupé en silence."""
    t = propre(texte, 10 ** 6)
    if len(t) > TEXTE_MAX:
        sys.exit("refus : texte de %d caractères ; %d au plus. Mettre le détail dans un fichier (dans le dossier Clara, "
                 "par exemple) et y renvoyer dans le texte. Rien n'a été écrit." % (len(t), TEXTE_MAX))
    return t


class Verrou:
    def __init__(self, chemin):
        self.chemin = chemin

    def __enter__(self):
        debut = time.time()
        while True:
            try:
                self.fd = os.open(str(self.chemin), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(self.fd, str(os.getpid()).encode())
                return self
            except FileNotFoundError:
                # Jamais recréé en silence : un dossier vide repartirait au numéro 1.
                sys.exit("refus : le dossier du fil est introuvable (%s) ; rien n'est écrit. Voir scripts/chemins.py."
                         % self.chemin.parent)
            except (FileExistsError, PermissionError):
                # PermissionError (Windows) : le verrou qu'une autre session est en train d'effacer, pas encore parti ;
                # il s'attend comme un verrou tenu.
                try:
                    if time.time() - self.chemin.stat().st_mtime > 30:  # un verrou abandonné
                        self.chemin.unlink()
                        continue
                except (FileNotFoundError, PermissionError):
                    pass
                if time.time() - debut > 15:
                    sys.exit("refus : verrou tenu depuis plus de 15 s (%s)" % self.chemin)
                time.sleep(0.05)

    def __exit__(self, *exc):
        os.close(self.fd)
        for _ in range(20):  # un antivirus ou OneDrive peut tenir le fichier un instant
            try:
                self.chemin.unlink()
                return
            except FileNotFoundError:
                return
            except PermissionError:
                time.sleep(0.05)
        # Sinon il reste là, et le prochain l'efface après 30 s (« abandonné ») : ce qui est écrit l'est déjà.


def journaux():
    """Les journaux des postes du profil, par leur nom exact, et rien d'autre : une copie en conflit de OneDrive
    (« fil_du_parcours_<poste>-<ordinateur>.log ») se lirait sinon comme un journal de plus, et « suivre » rejouerait
    tout son contenu comme des relais neufs."""
    noms = {"fil_du_parcours_%s.log" % nom for nom, _ in POSTES.values()}
    return sorted(Path(p) for p in glob.glob(str(DOSSIER / "fil_du_parcours_*.log")) if Path(p).name in noms)


def ligne_lue(m):
    """Une ligne du journal (LIGNE), en dictionnaire ; un ancien nom au fil (entreprise.ANCIENS_NOMS) y vaut le
    nouveau."""
    l = m.groupdict()
    l["de"], l["a"] = entreprise.nom_actuel(l["de"]), entreprise.nom_actuel(l["a"])
    return l


def lire_fichier(p):
    out = []
    try:
        texte = p.read_text(encoding="utf-8")
    except FileNotFoundError:
        return out
    for brut in texte.splitlines():
        m = LIGNE.match(brut)
        if m:
            out.append(ligne_lue(m))
    return out


def lire():
    """Toutes les lignes de tous les journaux, dans l'ordre du temps (puis du journal)."""
    lignes = []
    for i, p in enumerate(journaux()):
        for j, l in enumerate(lire_fichier(p)):
            q = l["quand"] if len(l["quand"]) > 16 else l["quand"] + ":00"
            lignes.append((q, i, j, l))
    return [l for _, _, _, l in sorted(lignes, key=lambda x: x[:3])]


def relais(lignes):
    """L'état de chaque relais : sa ligne de départ, puis, dans l'ordre du temps, chacun de ses changements. Les
    départs se posent d'abord : un changement écrit d'un autre poste dans la même seconde ne se perd pas.
    """
    r = {}
    for l in lignes:
        if l["etat"] in ("PASSÉ", ARRET) and l["n"] not in r:
            r[l["n"]] = dict(l, depart=l["quand"], etat_final=l["etat"], dernier=l["quand"])
    for l in lignes:
        x = r.get(l["n"])
        if x is None or l["etat"] in ("PASSÉ", ARRET):
            continue
        x["etat_final"] = l["etat"]
        x["dernier"] = l["quand"]
        if l["etat"] in ("FAIT", "BLOQUÉ") and l["texte"].strip():
            x["note"] = l["texte"]
    return r


def ecrire_ligne(etat, n, de, a, projet, etape, texte):
    if os.environ.get("FIL_DOSSIER"):
        DOSSIER.mkdir(parents=True, exist_ok=True)  # un essai seulement
    elif not DOSSIER.is_dir():
        # Jamais recréé en silence : un dossier vide repartirait au numéro 1.
        sys.exit("refus : le dossier du fil est introuvable (%s) ; rien n'est écrit. Voir scripts/chemins.py." % DOSSIER)
    ligne = "%s | #%s | %s | %s → %s | %s | %s | %s\n" % (maintenant(), n, etat, de, a, projet, etape, texte)
    with open(journal_local(), "a", encoding="utf-8", newline="\n") as f:
        f.write(ligne)
        f.flush()
        os.fsync(f.fileno())
    return ligne.rstrip("\n")


def cle_tri(n):
    return (n[:2], int(n[2:]))


def refaire_tableau():
    """Refait `fil_du_parcours.md` depuis tous les journaux. Un seul poste l'écrit (POSTE_DU_TABLEAU) : ailleurs, ne
    fait rien et rend False."""
    if poste()[0] != POSTE_DU_TABLEAU and not os.environ.get("FIL_DOSSIER"):
        return False
    r = relais(lire())
    ouverts = [x for x in r.values() if x["etat_final"] in ETATS_OUVERTS]
    arrets = sorted([x for x in ouverts if x["a"] == "repondant"], key=lambda x: x["depart"])
    encours = sorted([x for x in ouverts if x["a"] != "repondant"], key=lambda x: (x["projet"], x["depart"]))
    limite = (datetime.datetime.now() - datetime.timedelta(days=7)).strftime("%Y-%m-%d %H:%M")
    faits = sorted([x for x in r.values() if x["etat_final"] == "FAIT" and x["dernier"] >= limite],
                   key=lambda x: x["dernier"], reverse=True)[:30]
    etat_lu = {"PRIS": "pris", "BLOQUÉ": "bloqué", "PASSÉ": "à prendre"}
    t = ["# Le fil du parcours — le tableau", "",
         "> Refait par `Equipe_IA\\scripts\\fil.py` : **ne rien écrire à la main**. Les journaux",
         "> sont `fil_du_parcours_<poste>.log` (en ajout seul, un par poste) ; le parcours, `parcours_client.md`.",
         "> Mis à jour : %s." % maintenant(False), "",
         "## Ce qui attend le Répondant (%d)" % len(arrets), ""]
    if arrets:
        t += ["| # | Depuis | Projet | Étape | De | La décision attendue |", "|---|---|---|---|---|---|"]
        t += ["| %s | %s | %s | %s | %s | %s |" % (x["n"], court(x["depart"]), x["projet"], x["etape"], x["de"], x["texte"])
              for x in arrets]
    else:
        t.append("Rien.")
    t += ["", "## En cours (%d)" % len(encours), ""]
    if encours:
        t += ["| # | Projet | Étape | Chez | De | Depuis | État | Ce qui est attendu |",
              "|---|---|---|---|---|---|---|---|"]
        t += ["| %s | %s | %s | %s | %s | %s | %s | %s |" % (
            x["n"], x["projet"], x["etape"], x["a"], x["de"], court(x["depart"]),
            etat_lu.get(x["etat_final"], x["etat_final"].lower())
            + (" : " + x["note"] if x["etat_final"] == "BLOQUÉ" and x.get("note") else ""), x["texte"])
            for x in encours]
    else:
        t.append("Rien.")
    t += ["", "## Faits ces sept derniers jours (%d)" % len(faits), ""]
    if faits:
        t += ["| # | Projet | Étape | Par | Fait le | Le relais | Ce qui a été fait |", "|---|---|---|---|---|---|---|"]
        t += ["| %s | %s | %s | %s | %s | %s | %s |" % (x["n"], x["projet"], x["etape"], x["a"], court(x["dernier"]),
                                                     x["texte"], x.get("note", "")) for x in faits]
    else:
        t.append("Rien.")
    tmp = TABLEAU.with_suffix(".md.tmp")
    # Le tableau n'est qu'une vue (les journaux font foi) : un remplacement refusé — OneDrive qui le synchronise, ou un
    # autre fil.py qui le refait — se réessaie trois fois, puis se laisse au tour suivant. Il ne doit jamais faire
    # tomber « suivre », « passer » ni « fait ».
    for essai in range(3):
        try:
            tmp.write_text("\n".join(t) + "\n", encoding="utf-8", newline="\n")
            os.replace(tmp, TABLEAU)
            return True
        except OSError:
            time.sleep(1)
    return False


def nom(v, quoi):
    v = entreprise.nom_actuel(v)
    if v not in NOMS:
        sys.exit("refus : %s « %s » inconnu ; les noms : %s" % (quoi, v, ", ".join(NOMS)))
    return v


def projet_de(v):
    v = propre(v, 40)
    if not v or v.lower() in ("équipe", "equipe", "—", "-"):
        return "—"
    if not re.fullmatch(r"\d{3}", v):
        sys.exit("refus : le projet s'écrit par son numéro à trois chiffres (« 101 »), ou « équipe »")
    return v


def etape_de(v):
    v = propre(v, 10) or "—"
    if v not in ETAPES:
        sys.exit("refus : l'étape est 1 à 11 (parcours_client.md), ou « — »")
    return v if v == "—" else "%s. %s" % (v, ETAPES[v])


def numero(v):
    v = str(v).strip().upper().lstrip("#")
    if re.fullmatch(r"\d+", v):
        v = poste()[1] + v
    if not re.fullmatch(r"[A-Z]{2}\d+", v):
        sys.exit("refus : numéro de relais « %s » illisible (deux lettres et un nombre : %s12…)" % (v, poste()[1]))
    return v


def cmd_passer(a):
    de, vers = nom(a.de, "expéditrice"), nom(a.a, "destinataire")
    if de in ("toutes", "repondant"):
        sys.exit("refus : un relais part d'une session (%s)" % ", ".join(MEMBRES_AU_FIL))
    texte = texte_entier(a.texte)
    if not texte:
        sys.exit("refus : --texte vide")
    projet, etape = projet_de(a.projet), etape_de(a.etape)
    _, prefixe = poste()
    with Verrou(verrou_local()):
        locaux = [int(l["n"][2:]) for l in lire_fichier(journal_local()) if l["n"].startswith(prefixe)]
        n = "%s%d" % (prefixe, max(locaux or [0]) + 1)
        etat = ARRET if vers == "repondant" else ("INFO" if getattr(a, "info", False) else "PASSÉ")
        print(ecrire_ligne(etat, n, de, vers, projet, etape, texte))
        refaire_tableau()


def changer(a, etat):
    par = nom(a.par, "session")
    n = numero(a.n)
    texte = texte_entier(getattr(a, "texte", "") or "")
    if etat == "BLOQUÉ" and not texte:
        sys.exit("refus : bloquer demande --texte (ce qu'on attend, et de qui)")
    with Verrou(verrou_local()):
        x = relais(lire()).get(n)
        if not x:
            sys.exit("refus : aucun relais %s" % n)
        if x["etat_final"] not in ETATS_OUVERTS:
            sys.exit("refus : le relais %s est déjà %s" % (n, x["etat_final"]))
        if etat == "PRIS" and x["a"] not in (par, "toutes"):
            sys.exit("refus : le relais %s est pour %s, pas pour %s" % (n, x["a"], par))
        # Une annonce « → toutes » ne se ferme que par son autrice, de son poste : l'état d'un relais est commun, et la
        # fermer ailleurs la retirerait aux Eve des autres postes.
        if etat in ("FAIT", "ANNULÉ") and x["a"] == "toutes" and (par != x["de"] or not est_d_ici(n)):
            sys.exit("refus : %s est une annonce à « toutes » de %s ; seule son autrice la ferme, de son poste, à sa "
                     "passation (qui_fait_quoi.md, § 5). Pour y répondre : fil.py passer --info --a %s …"
                     % (n, x["de"], x["de"]))
        print(ecrire_ligne(etat, n, par, x["de"], x["projet"], x["etape"], texte))
        refaire_tableau()


# ------------------------------------------------------------------ à qui s'adresse un relais
# Les adresses se lisent sur le texte sans accents (_plat), à la même longueur : les étiquettes des postes se comparent
# sans accent ni majuscule, et les positions restent celles du texte.
def _plat(texte):
    out = []
    for c in texte or "":
        b = entreprise.sans_accent(c)
        out.append(b if len(b) == 1 else c)
    return "".join(out)


# Un relais d'Eve à Eve dit, en tête, le poste qu'il vise : « Pour l'Eve du poste de Prénom, … », « Pour les Eve des
# postes de Prénom2, Prénom3 et Prénom4, … », « Pour l'Eve du Serveur local, … », « Pour l'Eve de mon poste (…), l'Eve
# du poste de … ». Seule l'Eve de ce poste le voit ; les changements d'état (PRIS, FAIT…) vont à celle qui l'a passé, au
# poste de son numéro. Sans ce début, toutes le voient. « mon poste » vise le poste de l'autrice (le préfixe du numéro).
_VISE = re.compile(r"^\s*Pour (?:(?:l['’]Eve du poste|les Eve des postes)\b|l['’]Eve de (?P<mien>mon poste)\b"
                   r"|(?P<serveur>l['’]Eve du(?= Serveur)))(?P<reste>.*)$", re.I | re.S)
# Ce qui ferme l'adresse : « , d'… », « , de l'… », « , de la … », « : », une parenthèse qui n'est pas sautée, « , à
# porter », « , suite », « , réponse », « , pour … », un point, un tiret entre deux blancs.
_FIN_VISE = re.compile(r",\s*d['’]|,\s*de l['’]|,\s*de la\b|\s:|\s\(|,\s*a porter|,\s*suite|,\s*reponse|,\s*pour\b|\."
                       r"|\s[—–]\s", re.I)
_PARTIE = re.compile(r"^\s*\(\s*\d+\s*(?:de|/)\s*\d+\s*\)\s*")   # « (1 de 2) » ou « (1/2) »
# Les mots qui nomment un membre de l'équipe (prénoms et titres, sans accent) : « Pour la Clara du poste de … ».
TITRES_DES_MEMBRES = ("Adjointe", "Estimateur", "Dessinatrice", "Dessinateur", "Comptable", "Ingenieur", "Avocate",
                      "Avocat", "Notaire")


def sans_partie(texte):
    """Le texte sans « (1 de 2) » en tête : un relais en deux parties garde son poste visé."""
    return _PARTIE.sub("", texte or "", count=1)


@functools.lru_cache(maxsize=1)
def _etiquettes_des_postes():
    """Ce qui nomme un poste dans une adresse -> ses clés, en deux tables (sans accent, en minuscules) :
    - les noms : le prénom de la personne du poste, et « serveur » pour le Serveur local ;
    - les rôles, avec leur article (« du dirigeant », « de la comptabilite », « du responsable de chantier ») : seuls,
      « chantier » ou « comptabilité » sont des mots courants d'un relais, qui viseraient un poste à tort.
    La clé d'un poste n'en est pas une étiquette : celles du profil d'exemple sont des mots courants (« chantier »)."""
    roles = {"repondant": ("du repondant",), "dirigeant": ("du dirigeant",), "comptabilite": ("de la comptabilite",),
             "chantier": ("du responsable de chantier", "du responsable du chantier")}
    noms, par_role = {}, {}
    for p in entreprise.postes():
        cle = p["cle"].lower()
        if p.get("serveur_local"):
            noms.setdefault("serveur", set()).add(cle)
            continue
        qui = entreprise.personne(p.get("personne", ""))
        prenom = entreprise.sans_accent(qui.get("prenom", "")).strip().lower()
        if prenom:
            noms.setdefault(prenom, set()).add(cle)
        for mot in roles.get(qui.get("role", ""), ()):
            par_role.setdefault(mot, set()).add(cle)
    if poste_local.poste_qui_mene():  # « Pour l'Eve du poste qui mène, … »
        par_role.setdefault("qui mene", set()).add(poste_local.poste_qui_mene())
    return noms, par_role


def _alternance(mots):
    mots = sorted({m for m in mots if m}, key=len, reverse=True)
    return "|".join(re.escape(m) for m in mots) or r"(?!)"


@functools.lru_cache(maxsize=1)
def _motifs_des_postes():
    """[(motif, clés)] : chaque étiquette d'un poste, cherchée dans la tête d'une adresse."""
    noms, par_role = _etiquettes_des_postes()
    return [(re.compile(r"(?<![a-z0-9])%s(?![a-z0-9])" % re.escape(e).replace(r"\ ", r"\s+"), re.I), cles)
            for e, cles in list(noms.items()) + list(par_role.items())]


@functools.lru_cache(maxsize=1)
def _mots_des_membres():
    """Les prénoms des membres (sans accent) et leurs titres : ce qui suit « l' », « la » ou « le » dans une adresse.
    Un ancien nom (entreprise.ANCIENS_NOMS) était aussi un titre : un relais d'avant qui le dit vise encore son
    poste."""
    prenoms = [entreprise.sans_accent(m["prenom"]) for m in entreprise.MEMBRES.values()]
    return prenoms + list(TITRES_DES_MEMBRES) + list(entreprise.ANCIENS_NOMS)


@functools.lru_cache(maxsize=1)
def _suite_adresse():
    """Une suite d'adresse derrière une parenthèse : « , l'Eve… », « et l'Éric… », « , les Eve… », « et de Prénom »,
    « , Prénom », « et, par l'Eve… », « et pour l'Eve… ». Une telle parenthèse se saute, avec son contenu (un nom entre
    parenthèses ne vise personne) ; toute autre parenthèse ferme l'adresse."""
    noms, par_role = _etiquettes_des_postes()
    return re.compile(r"\s*,?\s*(?:et\b\s*,?\s*)?(?:(?:pour(?:\s+info(?:rmation)?)?|par)\s+)?"
                      r"(?:l['’](?:Eve|%s)\b|les Eve\b|(?:de\s+)?(?:%s)(?![a-z0-9])|(?:%s)(?![a-z0-9]))"
                      % (_alternance(_mots_des_membres()), _alternance(noms), _alternance(par_role)), re.I)


@functools.lru_cache(maxsize=1)
def _vise_specialiste():
    """« Pour la Clara du poste de … », « Pour l'Éric du Serveur local, … », « Pour le Mathieu du poste du Dirigeant » :
    une spécialiste nommée par son prénom ou son titre (sans Eve, qui passe par _VISE)."""
    mots = [m for m in _mots_des_membres() if m.lower() not in ("eve", "adjointe")]
    return re.compile(r"^\s*Pour (?:l['’]|la |le )?(?:%s)\s+du\s+(?:poste\b|(?=Serveur))(?P<reste>.*)$"
                      % _alternance(mots), re.I | re.S)


def _fermante(texte, i):
    """L'indice de la « ) » qui répond à la « ( » de l'indice i (les imbriquées comprises), ou -1."""
    profondeur = 0
    for k in range(i, len(texte)):
        if texte[k] == "(":
            profondeur += 1
        elif texte[k] == ")":
            profondeur -= 1
            if profondeur == 0:
                return k
    return -1


def sauter_parentheses(reste):
    """L'adresse sans les parenthèses que suit une suite d'adresse (_suite_adresse) ; la première qui n'en est pas
    suivie reste en place, et _FIN_VISE y ferme l'adresse."""
    suite = _suite_adresse()
    i = 0
    while True:
        j = reste.find("(", i)
        if j < 0:
            return reste
        k = _fermante(reste, j)
        if k < 0 or not suite.match(reste, k + 1):
            return reste
        debut = j
        while debut > 0 and reste[debut - 1].isspace():
            debut -= 1
        reste = reste[:debut] + reste[k + 1:]
        i = debut


def _postes_de_la_tete(reste):
    """Les clés des postes nommés en tête d'une adresse (jusqu'à _FIN_VISE, ou 120 caractères) ; « @auteur » si elle
    dit « mon poste »."""
    reste = sauter_parentheses(reste)
    f = _FIN_VISE.search(reste)
    tete = reste[:f.start()] if f else reste[:120]
    vises = set()
    for motif, cles in _motifs_des_postes():
        if motif.search(tete):
            vises |= cles
    if re.search(r"\bmon poste\b", tete, re.I):
        vises.add("@auteur")
    return vises


def postes_vises(texte):
    """Les clés des postes visés par un relais d'Eve à Eve (« @auteur » : le poste de son autrice), ou None s'il n'en
    nomme aucun en tête."""
    m = _VISE.match(_plat(sans_partie(texte)))
    if not m:
        return None
    if m.group("serveur"):
        return set(_etiquettes_des_postes()[0].get("serveur", ())) or None
    vises = _postes_de_la_tete(m.group("reste"))
    if m.group("mien"):
        vises.add("@auteur")
    return vises or None


def postes_vises_specialiste(texte):
    """Les clés des postes visés par « Pour la Clara (le Mathieu, l'Éric…) du poste de … » en tête d'un relais, ou
    None."""
    m = _vise_specialiste().match(_plat(sans_partie(texte)))
    if not m:
        return None
    return _postes_de_la_tete(m.group("reste")) or None


def est_d_ici(n):
    """Un numéro « d'ici » : au préfixe de ce poste."""
    return str(n or "").startswith(poste()[1])


def _ici_et_ses_pareils():
    """La clé de ce poste et, au Serveur local, celles des postes de la même personne : le serveur tient son fond."""
    ici = poste()[0]
    pareils = {ici}
    if ici == entreprise.cle_du_serveur():
        qui = entreprise.poste(ici).get("personne")
        pareils |= {p["cle"].lower() for p in entreprise.postes() if p.get("personne") == qui and qui}
    return pareils


def _vise_ici(vises, ligne):
    """Vrai si l'adresse lue (postes_vises) comprend ce poste, ou « mon poste » d'une autrice d'ici."""
    if vises is None:
        return False
    return bool(vises & _ici_et_ses_pareils()) or ("@auteur" in vises and est_d_ici(ligne.get("n")))


def pour_elle(pour, a_qui, d_ici, tous_postes=False, ligne=None):
    """Ce geste regarde-t-il `pour` ? Adressé à elle, ou à « toutes ».
    - Une spécialiste ne voit que ce qui lui est adressé au journal de son poste, plus les annonces à « toutes » d'une
      Eve (de tous les postes) ou d'une spécialiste de son poste, plus ce qui commence par « Pour la Clara du poste de
      … » quand ce poste est le sien.
    - L'Eve d'un poste voit en plus ce que les spécialistes de SON poste lui adressent, les relais d'Eve à Eve qui
      visent son poste (ou n'en nomment aucun), les INFO d'une autre Eve qui le visent, les changements de ses propres
      relais et les « → repondant » de son poste ; au Serveur local, aussi ce qu'une spécialiste d'un autre poste
      adresse à « l'Eve du Serveur local ».
    --tous-postes rend tout. Le tableau lit tous les journaux.
    """
    if a_qui == "toutes":
        # Un « → toutes » d'une spécialiste ne sonne que sur son poste ; celui d'une Eve sonne partout.
        if ligne is not None and ligne.get("de") in SPECIALISTES and not d_ici and not tous_postes:
            return False
        return True
    # L'Eve voit aussi les « → repondant » de son poste, qu'elle pose en tâches pour le Répondant.
    if pour == "adjointe" and a_qui == "repondant" and ligne is not None and d_ici:
        return True
    if a_qui != pour:
        return False
    if pour == "adjointe" and ligne is not None and ligne.get("de") == "adjointe" and not tous_postes:
        if ligne.get("etat") in ("PASSÉ", ARRET):
            vises = postes_vises(ligne.get("texte"))
            return vises is None or _vise_ici(vises, ligne)
        # Une passation part en --info ; celle de l'Eve d'un autre poste qui s'adresse à l'Eve d'ici se montre ici.
        if ligne.get("etat") == "INFO" and _vise_ici(postes_vises(ligne.get("texte")), ligne):
            return True
        return est_d_ici(ligne.get("n"))
    # Une spécialiste ne parle qu'aux sessions de son poste : ce qu'une Clara, un Mathieu ou une Jessica d'un autre poste
    # adresse à « adjointe » est pour l'Eve de ce poste-là — sauf « Pour l'Eve du Serveur local, … », au Serveur local.
    if pour == "adjointe" and ligne is not None and ligne.get("de") in SPECIALISTES and not tous_postes:
        if d_ici:
            return True
        if poste()[0] == entreprise.cle_du_serveur():
            vises = postes_vises(ligne.get("texte"))
            return vises is not None and poste()[0] in vises
        return False
    # « Pour la Clara (l'Éric…) du poste de X, … » ne sonne que chez la spécialiste de ce poste.
    if pour in SPECIALISTES and ligne is not None and not tous_postes and ligne.get("etat") in ("PASSÉ", ARRET, "INFO"):
        vises = postes_vises_specialiste(ligne.get("texte"))
        if vises is not None:
            return _vise_ici(vises, ligne)
    return tous_postes or pour not in SPECIALISTES or d_ici


# ------------------------------------------------------------------ voir et suivre
def _sec(quand):
    return quand if len(quand) > 16 else quand + ":00"


INFOS_JOURS = 7  # une INFO se montre par « voir » sept jours au plus


def _plancher(jours=INFOS_JOURS):
    return (datetime.datetime.now() - datetime.timedelta(days=jours)).strftime("%Y-%m-%d %H:%M:%S")


def derniere_ligne(pour):
    """L'heure de sa dernière ligne au journal de ce poste, ou « »."""
    siennes = [_sec(l["quand"]) for l in lire_fichier(journal_local()) if l["de"] == pour]
    return max(siennes) if siennes else ""


def infos_pour(pour, lignes, tous_postes=False, jours=INFOS_JOURS, a_toutes=False):
    """Les INFO adressées à `pour` (pas les annonces « → toutes ») des sept derniers jours, celles que « voir » peut
    montrer. Une INFO n'est jamais « ouverte » : sans ce rappel, une session fermée la manquerait à son ouverture.
    Avec a_toutes : les INFO « → toutes », sauf les siennes — la nuit, ou à l'ouverture d'une séance, le suivi ne
    tourne pas. Lesquelles sont déjà montrées : `cmd_voir`, par leur numéro."""
    plancher = _plancher(jours)
    if a_toutes:
        return [l for l in lignes if l["etat"] == "INFO" and l["a"] == "toutes" and l["de"] != pour
                and pour_elle(pour, "toutes", est_d_ici(l["n"]), tous_postes, ligne=l)
                and _sec(l["quand"]) > plancher]
    return [l for l in lignes if l["etat"] == "INFO" and l["a"] == pour and _sec(l["quand"]) > plancher
            and pour_elle(pour, l["a"], est_d_ici(l["n"]), tous_postes, ligne=l)]


# Les INFO déjà montrées par « voir », par leur NUMÉRO : une INFO arrivée entre une lecture et l'écriture suivante de la
# session, ou qu'OneDrive apporte en retard d'un autre poste, plus vieille que la dernière ligne d'ici, se montre ainsi
# une fois ; celles d'après la dernière ligne, toujours. Un fichier par poste et par session, hors du dossier partagé
# (propre à la machine) : une ligne « NUMÉRO HEURE » par INFO montrée, sept jours gardés ; FIL_VUS_DOSSIER pour un essai.
VUS_DOSSIER = Path(os.environ.get("FIL_VUS_DOSSIER") or entreprise.dossier_local("fil_vus"))


def _vus_chemin(pour):
    return VUS_DOSSIER / ("%s_%s.txt" % (poste()[0], pour))


def vus_lire(pour):
    """({numéro: heure} des INFO déjà montrées, l'heure du dernier « voir » ou None) ; (None, None) : jamais lancé ici."""
    try:
        texte = _vus_chemin(pour).read_text(encoding="utf-8")
    except OSError:
        return None, None
    vus, dernier = {}, None
    for brut in texte.splitlines():
        if brut.startswith("# dernier voir : "):
            dernier = brut[len("# dernier voir : "):].strip() or None
            continue
        x = brut.split(" ", 1)
        if x and re.fullmatch(r"[A-Z]{2}\d+", x[0]):
            vus[x[0]] = x[1].strip() if len(x) > 1 else ""
    return vus, dernier


def vus_ecrire(pour, vus):
    """Les INFO montrées, sept jours gardés (au-delà, « voir » ne les montre plus de toute façon) ; écrit d'un coup
    (un fichier temporaire, puis remplacé). Un échec ne fait jamais tomber « voir » : il le dit, c'est tout."""
    garde = _plancher(INFOS_JOURS + 1)
    lignes = ["# dernier voir : %s" % maintenant()]
    lignes += ["%s %s" % (n, q) for n, q in sorted(vus.items(), key=lambda x: (x[1], x[0])) if not q or q >= garde]
    chemin = _vus_chemin(pour)
    try:
        chemin.parent.mkdir(parents=True, exist_ok=True)
        tmp = chemin.with_name(chemin.name + ".tmp%d" % os.getpid())
        tmp.write_text("\n".join(lignes) + "\n", encoding="utf-8", newline="\n")
        os.replace(str(tmp), str(chemin))
    except OSError as e:
        print("(les INFO montrées ne sont pas notées : %s ; le prochain « voir » peut les remontrer)" % e,
              file=sys.stderr)


def jours_ouvrables_depuis(quand):
    """Les jours ouvrables (lundi au vendredi) écoulés depuis `quand`."""
    try:
        jour = datetime.datetime.strptime(str(quand)[:16], "%Y-%m-%d %H:%M").date()
    except ValueError:
        return 0
    n, fin = 0, datetime.date.today()
    while jour < fin:
        jour += datetime.timedelta(days=1)
        if jour.weekday() < 5:
            n += 1
    return n


def cmd_voir(a):
    pour = nom(a.pour, "session") if a.pour else None
    lignes = lire()
    r = relais(lignes)
    ouverts = sorted([x for x in r.values() if x["etat_final"] in ETATS_OUVERTS
                      and (pour is None
                           or pour_elle(pour, x["a"], est_d_ici(x["n"]), a.tous_postes, ligne=x)
                           or (getattr(a, "sortants", False) and est_d_ici(x["n"]) and x["a"] == "adjointe"))
                      # une annonce « → toutes » passée depuis plus de deux jours ouvrables se tait (voir sans --pour
                      # la montre)
                      and not (pour is not None and x["a"] == "toutes" and x["etat_final"] == "PASSÉ"
                               and jours_ouvrables_depuis(x["depart"]) > 2)],
                     key=lambda x: x["depart"])
    if not ouverts:
        print("Rien d'ouvert%s." % (" pour " + pour if pour else ""))
    for x in ouverts:
        print("#%s  %s  %s → %s  %s  %s  [%s]  %s" % (x["n"], court(x["depart"]), x["de"], x["a"], x["projet"], x["etape"],
                                                     x["etat_final"].lower(), x["texte"]))
    if pour:
        infos = infos_pour(pour, lignes, a.tous_postes)
        annonces = infos_pour(pour, lignes, a.tous_postes, a_toutes=True)
        # Jamais cachée : une INFO écrite depuis sa dernière ligne ici, sept jours au plus ; plus, une fois, chaque INFO
        # plus vieille que cette ligne que « voir » n'a encore jamais montrée ici.
        depuis = derniere_ligne(pour)
        vus, _dernier = vus_lire(pour)
        if vus is None:
            # La première fois sur ce poste : ce qui est d'avant sa dernière ligne compte comme déjà vu.
            vus = {l["n"]: _sec(l["quand"]) for l in infos + annonces if _sec(l["quand"]) <= depuis}
        revoir = getattr(a, "revoir", False)
        infos = [l for l in infos if revoir or _sec(l["quand"]) > depuis or l["n"] not in vus]
        annonces = [l for l in annonces if revoir or _sec(l["quand"]) > depuis or l["n"] not in vus]
        quoi = "des sept derniers jours" if revoir else (
            "depuis sa dernière ligne ici (%s), et celles que « voir » n'a jamais montrées ici" % court(depuis or "—"))
        if infos:
            print("INFO pour %s %s — à lire, rien à fermer :" % (pour, quoi))
        for l in infos:
            print("#%s  %s  %s → %s  %s  %s  [info]  %s" % (l["n"], court(l["quand"]), l["de"], l["a"], l["projet"],
                                                          l["etape"], l["texte"]))
        if annonces:
            print("INFO « → toutes » pour %s %s — à lire, rien à fermer :" % (pour, quoi))
        for l in annonces:
            print("#%s  %s  %s → %s  %s  %s  [info]  %s" % (l["n"], court(l["quand"]), l["de"], l["a"], l["projet"],
                                                          l["etape"], l["texte"]))
        vus.update({l["n"]: _sec(l["quand"]) for l in infos + annonces})
        vus_ecrire(pour, vus)


def cmd_suivre(a):
    """Pour un Monitor : une ligne par geste nouveau adressé à `pour` (ou à « toutes »), de tous les postes."""
    pour = nom(a.pour, "session")
    positions = {}
    for p in journaux():
        positions[p] = 0 if a.depuis_debut else p.stat().st_size
    print("SUIVI du fil pour %s : %d journal(aux) — %s" % (pour, len(positions), maintenant(False)), flush=True)
    reste = {}
    while True:
        nouveau_ailleurs = False
        for p in journaux():
            try:
                taille = p.stat().st_size
            except FileNotFoundError:
                continue
            pos = positions.get(p, 0)
            if taille < pos:
                # Un journal réécrit plus court (un masquage, une fusion, OneDrive) : le relire depuis son début
                # rejouerait chez chacune des centaines de vieux relais. On reprend à sa fin, et on le dit une fois.
                print("FIL %s réécrit (plus court) : suivi repris à sa fin, sans relire l'ancien" % p.name, flush=True)
                positions[p] = taille
                reste[p] = b""
                continue
            if taille == pos:
                positions[p] = pos
                continue
            with open(p, "rb") as f:
                f.seek(pos)
                bloc = reste.get(p, b"") + f.read(taille - pos)
            positions[p] = taille
            lignes = bloc.split(b"\n")
            reste[p] = lignes.pop()  # une ligne pas encore finie attend le tour suivant
            for brut in lignes:
                m = LIGNE.match(brut.decode("utf-8", "replace").rstrip("\r"))
                if not m:
                    continue
                l = ligne_lue(m)
                if p != journal_local():
                    nouveau_ailleurs = True
                # Ses propres gestes ne la réveillent pas (une annonce à « toutes », un relais qu'elle ferme elle-
                # même) : seulement ceux du journal de SON poste. Ceux d'une autre Eve, d'une autre Clara, d'un autre
                # Mathieu (même nom, autre poste) la réveillent : un relais Eve à Eve, une annonce à « toutes ».
                if pour_elle(pour, l["a"], p == journal_local() or est_d_ici(l["n"]), a.tous_postes, ligne=l) and (
                        l["de"] != pour or p != journal_local()):
                    print("FIL %s" % m.group(0), flush=True)
        if nouveau_ailleurs and poste()[0] == POSTE_DU_TABLEAU:
            try:
                with Verrou(verrou_local()):
                    refaire_tableau()
            except SystemExit:
                pass
        time.sleep(a.toutes_les)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    p = argparse.ArgumentParser(description="Le fil du parcours : les relais de l'équipe IA. Les noms : %s."
                                % ", ".join(NOMS))
    s = p.add_subparsers(dest="cmd", required=True)
    q = s.add_parser("passer")
    q.add_argument("--de", required=True)
    q.add_argument("--a", required=True)
    q.add_argument("--projet", required=True)
    q.add_argument("--etape", required=True)
    q.add_argument("--texte", required=True)
    q.add_argument("--info", action="store_true",
                   help="une annonce qui ne demande rien : vue au suivi, jamais « ouverte », rien à fermer")
    for c in ("prendre", "bloquer", "fait", "annuler"):
        q = s.add_parser(c)
        q.add_argument("n")
        q.add_argument("--par", required=True)
        if c != "prendre":
            q.add_argument("--texte", default="")
    q = s.add_parser("voir")
    q.add_argument("--pour")
    q.add_argument("--sortants", action="store_true",
                   help="l'Eve : aussi ce que ce poste a passé aux Eve des autres postes, encore ouvert")
    q.add_argument("--tous-postes", action="store_true", help="une spécialiste : aussi les relais des autres postes")
    q.add_argument("--revoir", action="store_true",
                   help="aussi les INFO déjà montrées ici (sept jours au plus) : une sortie trop longue, une relecture")
    q = s.add_parser("suivre")
    q.add_argument("--pour", required=True)
    q.add_argument("--tous-postes", action="store_true", help="une spécialiste : aussi les relais des autres postes")
    q.add_argument("--toutes-les", type=float, default=5.0, help="secondes entre deux regards (5 par défaut)")
    q.add_argument("--depuis-debut", action="store_true", help="relire tout le journal d'abord (essai)")
    s.add_parser("tableau")
    s.add_parser("chemin")
    a = p.parse_args()
    if a.cmd == "passer":
        cmd_passer(a)
    elif a.cmd in ("prendre", "bloquer", "fait", "annuler"):
        changer(a, {"prendre": "PRIS", "bloquer": "BLOQUÉ", "fait": "FAIT", "annuler": "ANNULÉ"}[a.cmd])
    elif a.cmd == "voir":
        cmd_voir(a)
    elif a.cmd == "suivre":
        cmd_suivre(a)
    elif a.cmd == "tableau":
        with Verrou(verrou_local()):
            ok = refaire_tableau()
        print("tableau refait : %s" % TABLEAU if ok else "le tableau ne s'écrit que du poste « %s »" % POSTE_DU_TABLEAU)
    elif a.cmd == "chemin":
        print("dossier :", DOSSIER.as_posix())
        print("journal de ce poste :", journal_local().as_posix())


if __name__ == "__main__":
    main()
