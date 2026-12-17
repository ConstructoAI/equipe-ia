# -*- coding: utf-8 -*-
"""Le contrôle du rangement et de la base : à l'ouverture et toutes les 30 minutes.

Il vérifie que chaque courriel de chantier de la boîte du poste est rangé dans son projet avec ses pièces jointes, et
que tout est dans la base, modules Demandes de prix et Soumissions.

LE SCRIPT CONSTATE ; IL NE CORRIGE RIEN. Il ne change rien dans Outlook, dans OneDrive ni dans la base. Il n'écrit que
son état, hors OneDrive (%LOCALAPPDATA%\\EquipeIA\\audit_courriels.json), et le geste `sortir --ecrire` écrit en plus.
La session corrige chaque manque par les gestes habituels (règle 7 du CLAUDE.md, § Les soumissions client, TOUJOURS).
Ce qui demande une décision se dit à la personne.

    python scripts/audit_courriels.py                        # le contrôle entier (matin.py, à l'ouverture)
    python scripts/audit_courriels.py --nouveaux             # les manques pas encore signalés (le tour des 30 minutes)
    python scripts/audit_courriels.py --json F               # en plus, le détail dans un fichier
    python scripts/audit_courriels.py ignorer CLÉ --motif "…"     # un manque jugé sans suite : il ne revient plus
    python scripts/audit_courriels.py ignorer --liste             # ce qui est ignoré sur ce poste (--retirer CLÉ)
    python scripts/audit_courriels.py sortir MARQUE               # les pièces d'un .msg rangé, avec leur rang
    python scripts/audit_courriels.py sortir MARQUE --rang N [--ecrire]   # une pièce → « PDF à classer »

QUAND. À l'ouverture : `matin.py` (étape 9). Toutes les 30 minutes : la session, à chaque expiration du Monitor de la
veille (`--nouveaux`).

CE QU'IL CONTRÔLE, sur la boîte par défaut du poste (ou --account), 14 jours au plus (règle 6) :
  RANGEMENT    un courriel de chantier qui n'est pas rangé 15 minutes après son arrivée (la veille passe toutes les 10) ;
               un « à confirmer » ; un « hors chantier » qui porte une pièce jointe, ou qui vient d'un fournisseur du
               carnet ou lui est envoyé.
  PIÈCES       chaque pièce jointe d'un courriel rangé (EXT_PIECES de classer_courriels.py : PDF, Word, Excel, plans,
               photos…) doit être DANS son projet, reconnue par son contenu (SHA-256), où qu'elle y soit. Une pièce
               encore dans « PDF à classer » est à classer.
  DEMANDES     le .msg d'une demande de prix envoyée, et celui de la réponse d'un fournisseur, doivent être parmi les
               pièces d'une demande du module. Une pièce classée sous « 02. Soumissions fournisseurs » aussi. Les
               pièces des demandes de cette boîte doivent être dans la base.
  SOUMISSIONS  une demande reçue (prix connu) doit être liée à une ligne de la soumission vivante de son projet, et
               cette ligne doit porter un prix. Une demande liée à une soumission à la corbeille se signale. Un prix
               concurrent (la ligne porte le prix d'une autre demande liée à elle) n'est pas un manque.
  Les contrôles de la base ne portent que sur les demandes de CETTE boîte (une de leurs pièces est un courriel de
  la boîte) : deux postes ne corrigent pas la même demande en même temps.

Chaque manque a une CLÉ : « pj:… » (une pièce, par son empreinte), « msg:… » (un courriel, par sa marque), « dem:… »
(une demande). `ignorer CLÉ` le fait taire pour de bon : un logo, une image publicitaire de signature, un courriel
administratif. Avec `--nouveaux`, un manque déjà signalé n'est pas redit tant qu'il dure. Sans `--nouveaux` (le
matin), tout ce qui manque encore est redit.

⚠️ Une pièce d'un .msg ouvert par Outlook (OpenSharedItem) rend Size = 0 : un tri sur Size y écarterait toutes les
images, qui pèseraient moins que IMAGE_MIN. `pieces_jointes()` de classer_courriels.py mesure donc la pièce sur le
disque (poids_sur_disque). Ce script lit quand même les courriels dans la boîte, et `sortir` mesure toujours la pièce
sur le disque.
"""
import argparse
import contextlib
import datetime
import io
import json
import os
import re
import shutil
import sys
import time
import types
import unicodedata

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

sys.dont_write_bytecode = True  # rien de compilé dans OneDrive
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
import classer_courriels as cc  # noqa: E402
import entreprise  # noqa: E402

GENERAL = os.path.dirname(cc.DOSSIER_CLIENTS)
LOCAL = entreprise.dossier_local()  # %LOCALAPPDATA%\EquipeIA : l'état propre à ce poste
ETAT = entreprise.dossier_local("audit_courriels.json")
JOURS = 14  # règle 6 : deux semaines au plus, sur tous les postes
DELAI_RANGEMENT = datetime.timedelta(minutes=15)  # la veille passe toutes les 10 minutes
BUDGET = 240  # secondes ; matin.py en donne 300 à l'étape
GENERIQUES = {"gmail.com", "hotmail.com", "hotmail.ca", "hotmail.fr", "outlook.com", "outlook.fr", "live.ca",
              "live.com", "msn.com", "yahoo.ca", "yahoo.com", "yahoo.fr", "icloud.com", "me.com", "videotron.ca",
              "videotron.qc.ca", "sympatico.ca", "bell.net", "cgocable.ca", "globetrotter.net", "telus.net",
              entreprise.DOMAINE}  # le domaine de l'entreprise (profil) : jamais celui d'un fournisseur
# Les plateformes de soumissions : une seule liste, PLATEFORMES_SOUMISSIONS de verifier_courriels.py.
PLATEFORMES = tuple(sorted(getattr(cc.verif, "PLATEFORMES_SOUMISSIONS", ())))
DEMANDE = re.compile(r"demande de prix", re.I)
MOTS_FOURNISSEUR = re.compile(r"demande de prix|soumission|devis|estimation|estim[ée]|cotation|quote|prix", re.I)
FACTURE = re.compile(r"factur|invoice|[ée]tat de compte|statement|receipt|paiement|payment", re.I)  # la comptabilité
ETAPE_SOUMISSIONS = "\\02. soumissions fournisseurs\\"
# Ce qui, sous « 02. Soumissions fournisseurs », n'est pas une soumission à inscrire au module : les pièces d'assurance
# (l'offre d'un assureur va en 02\SECTION 13 ; la police, le certificat, l'avenant, la règle proportionnelle et la
# facture, en 07\SECTION 13), un formulaire, une garantie, une fiche technique, des conditions générales. Une ancienne
# version (« Anciennes versions - ne pas utiliser ») ne compte pas non plus. Le reste ne se signale que s'il se
# reconnaît comme une offre : un mot de prix dans le nom de la pièce ou l'objet du courriel, ou un courriel d'un
# fournisseur du carnet.
PAS_SOUMISSION = re.compile(r"police|certificat|attestation|avenant|proportionnelle|contrat d.assurance|formulaire|"
                            r"\bsav\b|service apr[eè]s|garantie|fiche technique|conditions? g[ée]n[ée]rales|"
                            r"sens d.ouverture", re.I)
ANCIENNES = "anciennes versions"


def est_offre(nom, objet, fournisseur):
    """Une pièce classée sous 02 et absente du module se signale-t-elle ? `fournisseur` : une fonction, appelée
    seulement au besoin (elle lit le courriel dans Outlook) : le courriel vient-il d'un fournisseur du carnet ?
    """
    if PAS_SOUMISSION.search(nom):
        return False
    return bool(MOTS_FOURNISSEUR.search(nom) or MOTS_FOURNISSEUR.search(objet or "") or fournisseur())
ETAPE_A_CLASSER = "\\%s\\" % cc.A_CLASSER.lower()


# ------------------------------------------------------------------ l'état du poste
def lire_etat():
    try:
        with io.open(ETAT, encoding="utf-8") as fh:
            e = json.load(fh)
        if isinstance(e, dict):
            e.setdefault("pieces", {})
            e.setdefault("ignores", {})
            e.setdefault("signales", [])
            return e
    except (OSError, ValueError):
        pass
    return {"pieces": {}, "ignores": {}, "signales": []}


def ecrire_etat(e):
    os.makedirs(LOCAL, exist_ok=True)
    tmp = ETAT + ".tmp"
    with io.open(tmp, "w", encoding="utf-8", newline="") as fh:
        json.dump(e, fh, ensure_ascii=False, indent=1)
    os.replace(tmp, ETAT)


# ------------------------------------------------------------------ petits outils
def plie(s):
    s = unicodedata.normalize("NFD", s or "")
    return "".join(c for c in s if c.isalnum() and not unicodedata.combining(c)).lower()


def meme_fournisseur(a, b):
    """Le même fournisseur sous deux graphies : « Fournisseur Exemple » et « Fournisseur Exemple inc. » le sont (les
    huit premières lettres de l'un sont dans l'autre)."""
    a, b = plie(a), plie(b)
    return bool(a and b) and (a[:8] in b or b[:8] in a)


def rel(p):
    """Le chemin relatif à <Partage>, sans le préfixe \\\\?\\ des chemins longs."""
    return os.path.relpath(p.replace("\\\\?\\", ""), GENERAL)


def domaine(adr):
    return adr.rsplit("@", 1)[-1].strip().lower() if "@" in (adr or "") else ""


def adresses(item):
    try:
        de = (cc.propriete(item, cc.PR_SENDER_SMTP) or item.SenderEmailAddress or "").strip().lower()
    except Exception:
        de = ""
    dest = []
    try:
        for r in item.Recipients:
            dest.append((cc.propriete(r, cc.PR_SMTP) or r.Address or "").strip().lower())
    except Exception:
        pass
    return de, [x for x in dest if x]


def interne(adr):
    return (adr or "").endswith(cc.DOMAINE)


def decrire(info):
    texte = "[%s] %s %s %s « %s »" % (info["marque"], info["envoi"].strftime("%Y-%m-%d %H:%M"),
                                     "à" if info["envoye"] else "de", (info.get("correspondant") or "?")[:30],
                                     (info.get("objet") or "")[:70])
    # Déjà rangé dans un autre chantier (classer_courriels.py : « à confirmer », jamais rangé une seconde fois) : le
    # dire, pour qu'une session ne le confirme pas au chantier de son dossier Outlook sans l'avoir lu.
    if info.get("deja_ailleurs"):
        texte += " — %s" % (info.get("motif") or "déjà rangé au %s" % info["deja_ailleurs"])
    return texte


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


class Manques:
    def __init__(self, ignores):
        self.ignores = ignores
        self.liste, self.cles, self.ignores_vus = [], set(), 0

    def ajouter(self, cle, sorte, projet, quoi, geste):
        if cle in self.ignores:
            self.ignores_vus += 1
            return
        if cle in self.cles:
            return
        self.cles.add(cle)
        self.liste.append({"cle": cle, "sorte": sorte, "projet": projet or "—", "quoi": quoi, "geste": geste})


# ------------------------------------------------------------------ la base (modules Demandes et Soumissions)
class Base:
    def __init__(self):
        import soumission_base as sb
        import demandes_base as db
        self.db = db
        with contextlib.redirect_stdout(io.StringIO()):  # « accès : jeton d'Eve… » : rien à dire ici
            self.sv = sb.Serveur(sb.adresse_courante(None))
            e = db.etat(self.sv)
            self.en_base, _maxi, _esp = db.pieces_de_la_base(self.sv)
            self.vivantes = {s["id"]: s for s in self.sv.liste()}
            self.corbeille = {s["id"]: s for s in self.sv.liste(corbeille=True)}
        self.demandes = db.en_service(e)
        self.par_id = {d["id"]: d for d in self.demandes}
        self.index = {}  # clé du chemin d'une pièce → [nº de demande]
        for d in self.demandes:
            for p in d.get("pieces") or []:
                if isinstance(p, dict) and p.get("chemin"):
                    self.index.setdefault(db.cle_piece(p["chemin"]), []).append(d["id"])
        self.adresses = set()
        for d in self.demandes:
            c = (d.get("courriel") or "").strip().lower()
            if "@" in c:
                self.adresses.add(c)
        for f in e.get("fournisseurs") or []:
            for c in (f.get("contacts") or []) if isinstance(f, dict) else []:
                x = (c.get("courriel") or "").strip().lower() if isinstance(c, dict) else ""
                if "@" in x:
                    self.adresses.add(x)
        self.domaines = {domaine(x) for x in self.adresses} - GENERIQUES
        self._docs = {}

    def cle(self, chemin):
        return self.db.cle_piece(chemin)

    def est_fournisseur(self, adr):
        d = domaine(adr)
        return bool(adr) and not interne(adr) and (
            adr in self.adresses or d in self.domaines or any(d == p or d.endswith("." + p) for p in PLATEFORMES))

    def demandes_pour(self, projet, adrs):
        """Les demandes du projet qui écrivent à l'une de ces adresses (ou à leur domaine, s'il n'est pas générique)."""
        doms = {domaine(x) for x in adrs} - GENERIQUES
        out = []
        for d in self.demandes:
            if str(d.get("projet") or "")[:3] != projet:
                continue
            c = (d.get("courriel") or "").strip().lower()
            if c and (c in adrs or domaine(c) in doms):
                out.append(d["id"])
        return out

    def doc(self, n):
        if n not in self._docs:
            with contextlib.redirect_stdout(io.StringIO()):
                rep = self.sv.lire(n)
            self._docs[n] = rep.get("doc", rep) if isinstance(rep, dict) else {}
        return self._docs[n]


# ------------------------------------------------------------------ le contrôle
def releve(account):
    depuis = (datetime.date.today() - datetime.timedelta(days=JOURS)).isoformat()
    a = types.SimpleNamespace(account=account, projet=None, confirmer=None, depuis=depuis, tout=False,
                              detail=False, trieur=0)
    boite, table, _avis, _texte, plan = cc.relever(a)
    cc.trier(plan, table, cc.Rangement())
    return boite, table, plan, depuis


def controler(a, etat):
    t0 = time.monotonic()
    m = Manques(etat["ignores"])
    bilan = {"boite": None, "depuis": None, "lus": 0, "ranges": 0, "partiel": False, "outlook": True, "base": True}
    try:
        base = Base()
    except (Exception, SystemExit) as e:
        base = None
        bilan["base"] = "la base ne répond pas (%s) : contrôles de la base sautés" % str(e)[:120]
    try:
        boite, table, plan, depuis = releve(a.account)
    except (Exception, SystemExit) as e:
        bilan["outlook"] = "Outlook ne répond pas (%s) : contrôle des courriels sauté" % str(e)[:120]
        return m, bilan
    bilan.update(boite=boite, depuis=depuis, lus=plan.get("lus", 0), ranges=len(plan.get("deja", [])))
    projets = {cle: os.path.dirname(ch["dossier"]) for cle, ch in table.items() if ch["dossier"]}
    maintenant = datetime.datetime.now()

    # 1. RANGEMENT
    for info in plan.get("ranger", []):
        if maintenant - info["envoi"] < DELAI_RANGEMENT:
            continue
        m.ajouter("msg:%s:ranger" % info["marque"], "À RANGER", info.get("cle"), decrire(info),
                  "classer_courriels.py ecrire --depuis %s (la veille le fait à son tour : tourne-t-elle ? "
                  "veille --statut)" % info["envoi"].date().isoformat())
    for info in plan.get("confirmer", []):
        cles = info.get("cles")
        cles = "/".join(cles) if isinstance(cles, (list, tuple)) else str(cles or "?")
        m.ajouter("msg:%s:confirmer" % info["marque"], "À CONFIRMER", cles, decrire(info),
                  "le lire, puis classer_courriels.py ecrire --depuis %s --confirmer %s=NNN"
                  % (info["envoi"].date().isoformat(), info["marque"]))
    for info in plan.get("hors", []):
        try:
            n_pj = len(cc.pieces_jointes(info["item"]))
        except Exception:
            n_pj = 0
        de, dest = adresses(info["item"])
        fourn = base is not None and any(base.est_fournisseur(x) for x in [de] + dest)
        if n_pj or fourn:
            m.ajouter("msg:%s:hors" % info["marque"], "HORS CHANTIER", None,
                      decrire(info) + " — %s" % ", ".join(x for x in (
                          "%d pièce(s) jointe(s)" % n_pj if n_pj else "", "fournisseur du carnet" if fourn else "") if x),
                      "le juger : d'un projet → classer_courriels.py ecrire --depuis %s --confirmer %s=NNN ; sinon "
                      "audit_courriels.py ignorer msg:%s:hors --motif « … »"
                      % (info["envoi"].date().isoformat(), info["marque"], info["marque"]))

    # 2. PIÈCES et 3. DEMANDES (les courriels rangés)
    idx = cc.PiecesDuProjet()

    def trouver(projet, taille, h):
        res = []
        for p in idx._index(projet).get(taille, []):
            if p not in idx.empreintes:
                try:
                    idx.empreintes[p] = cc.empreinte(p)
                except OSError:
                    continue
            if idx.empreintes[p] == h:
                res.append(p)
        return res

    noms_msg = {}

    def chemin_msg(cle, marque):
        if cle not in noms_msg:
            try:
                noms_msg[cle] = os.listdir(cc.chemin_long(table[cle]["dossier"]))
            except OSError:
                noms_msg[cle] = []
        fin = " [%s].msg" % marque
        for n in noms_msg[cle]:
            if n.endswith(fin):
                return rel(os.path.join(table[cle]["dossier"], n))
        return None

    os.makedirs(cc.TEMPORAIRE, exist_ok=True)
    msg_de_la_boite = set()  # les clés des .msg de cette boîte : ses demandes, pour l'étape 4
    deja = sorted(plan.get("deja", []), key=lambda x: x["envoi"], reverse=True)
    for k, info in enumerate(deja, 1):
        cle, marque, item = info.get("cle"), info["marque"], info["item"]
        if cle not in projets:
            continue
        projet = projets[cle]
        cmsg = chemin_msg(cle, marque)
        if cmsg and base is not None:
            msg_de_la_boite.add(base.cle(cmsg))
        # — les pièces
        cache = etat["pieces"].get(marque)
        trouvees = None
        if cache and cache.get("complet") and all(
                os.path.exists(cc.chemin_long(os.path.join(GENERAL, r)))
                for x in cache.get("trouvees", {}).values() for r in x.get("chemins", [])):
            trouvees = cache["trouvees"]
        elif time.monotonic() - t0 > BUDGET:
            bilan["partiel"] = True
        else:
            trouvees, complet = {}, True
            try:
                joints = cc.pieces_jointes(item)
            except Exception:
                joints = []
            for i, nom in joints:
                tmp = os.path.join(cc.TEMPORAIRE, "audit-%s-%d%s" % (marque, i, os.path.splitext(nom)[1].lower()))
                try:
                    if os.path.exists(tmp):
                        os.remove(tmp)
                    item.Attachments.Item(i).SaveAsFile(tmp)
                    taille, h = os.path.getsize(tmp), cc.empreinte(tmp)
                except Exception as e:
                    complet = False
                    m.ajouter("msg:%s:pj%d" % (marque, i), "PIÈCE ILLISIBLE", cle,
                              "« %s » du courriel %s : %s" % (nom, decrire(info), str(e)[:80]),
                              "la sortir à la main (audit_courriels.py sortir %s --rang %d)" % (marque, i))
                    continue
                finally:
                    try:
                        os.remove(tmp)
                    except OSError:
                        pass
                cle_pj = "pj:" + h[:16]
                if cle_pj in etat["ignores"]:
                    m.ignores_vus += 1
                    continue
                chemins = trouver(projet, taille, h)
                if not chemins:
                    for autre, racine in sorted(projets.items()):
                        if autre != cle:
                            chemins = trouver(racine, taille, h)
                            if chemins:
                                break
                if not chemins:
                    complet = False
                    m.ajouter(cle_pj, "PIÈCE ABSENTE", cle,
                              "« %s » (%s) du courriel %s" % (nom, cc.mo(taille), decrire(info)),
                              "audit_courriels.py sortir %s --rang %d --ecrire, la lire, puis pdf-classer ; un logo ou "
                              "une image de signature : audit_courriels.py ignorer %s --motif « … »" % (marque, i, cle_pj))
                    continue
                rels = [rel(p) for p in chemins]
                if all(ETAPE_A_CLASSER in "\\" + r.lower() for r in rels):
                    complet = False
                    m.ajouter(cle_pj + ":classer", "PIÈCE À CLASSER", cle, "« %s » attend dans « %s » (courriel %s)"
                              % (os.path.basename(rels[0]), cc.A_CLASSER, decrire(info)),
                              "classer_courriels.py pdf --liste, la lire, puis pdf-classer")
                trouvees[h[:16]] = {"nom": nom, "chemins": rels}
            if complet:
                etat["pieces"][marque] = {"quand": maintenant.isoformat(timespec="seconds"), "complet": True,
                                          "trouvees": trouvees}
            if k % 10 == 0:
                ecrire_etat(etat)  # un contrôle coupé (délai de matin.py) garde ce qu'il a fait
        if base is None:
            continue
        # — une soumission classée sous 02. Soumissions fournisseurs, hors du module
        for h16, x in (trouvees or {}).items():
            sous_02 = [r for r in x.get("chemins", []) if ETAPE_SOUMISSIONS in "\\" + r.lower()
                       and ANCIENNES not in r.lower()]
            if sous_02 and not any(base.cle(r) in base.index for r in x.get("chemins", [])):
                if not est_offre(os.path.basename(sous_02[0]), info.get("objet"),
                                 lambda: not info["envoye"] and base.est_fournisseur(adresses(item)[0])):
                    continue
                m.ajouter("pj:%s:module" % h16, "SOUMISSION HORS MODULE", cle,
                          "« %s » classée sous « %s », dans aucune demande (courriel %s)"
                          % (os.path.basename(sous_02[0]), os.path.dirname(sous_02[0]).split("\\")[-1], decrire(info)),
                          "la joindre à sa demande (demandes_base.py modifier ID --piece « … »=<chemin>), ou l'inscrire "
                          "(ajouter) ; sans suite : audit_courriels.py ignorer pj:%s:module --motif « … »" % h16)
        # — le courriel lui-même : une demande envoyée, ou la réponse d'un fournisseur, hors du module
        if not cmsg or base.cle(cmsg) in base.index:
            continue
        de, dest = adresses(item)
        objet = info.get("objet") or ""
        if FACTURE.search(objet) and not DEMANDE.search(objet):
            continue  # une facture, un état de compte : la comptabilité, pas le module
        if info["envoye"]:
            externes = [x for x in dest if not interne(x)]
            if externes and (DEMANDE.search(objet) or (MOTS_FOURNISSEUR.search(objet)
                                                       and any(base.est_fournisseur(x) for x in externes))):
                cands = base.demandes_pour(cle, externes)
                m.ajouter("msg:%s:demande" % marque, "DEMANDE HORS MODULE", cle, decrire(info),
                          ("demandes_base.py modifier %s --piece « … »=<le .msg> (relance, mise à jour)"
                           % "/".join(str(x) for x in cands)) if cands else
                          "demandes_base.py ajouter … --piece « Demande du … »=<le .msg> (vérifiée aux Éléments envoyés)")
        elif base.est_fournisseur(de):
            cands = base.demandes_pour(cle, [de])
            if not cands and not MOTS_FOURNISSEUR.search(objet):
                continue  # un fournisseur, mais ni demande de ce projet ni mot de prix
            m.ajouter("msg:%s:reponse" % marque, "RÉPONSE HORS MODULE", cle, decrire(info),
                      ("demandes_base.py modifier %s --piece « Réponse du … »=<le .msg> ; un prix : statut, montant, "
                       "ligne de la soumission (§ Reporter un prix reçu)" % "/".join(str(x) for x in cands)) if cands else
                      "trouver sa demande (ou l'inscrire : ajouter), puis --piece ; sans suite : audit_courriels.py "
                      "ignorer msg:%s:reponse --motif « … »" % marque)

    # 4. LES DEMANDES DE CETTE BOÎTE : leurs pièces dans la base, et leur ligne de soumission
    if base is not None:
        db = base.db
        for d in base.demandes:
            cles_pieces = [base.cle(p["chemin"]) for p in d.get("pieces") or [] if isinstance(p, dict) and p.get("chemin")]
            if not any(c in msg_de_la_boite for c in cles_pieces):
                continue
            n, projet = d["id"], str(d.get("projet") or "")[:3]
            nom = "nº %d (%s, %s)" % (n, d.get("fournisseur") or "?", d.get("volet") or "?")
            hors = [c for c in cles_pieces if c not in base.en_base]
            if hors:
                m.ajouter("dem:%d:base" % n, "PIÈCE HORS BASE", projet,
                          "demande %s : %d pièce(s) pas dans la base" % (nom, len(hors)),
                          "demandes_base.py pieces --projet %s (simulation) ; --ecrire si elle n'envoie que des pièces "
                          "récentes, sinon l'accord du Répondant (la première copie de l'existant)" % projet)
            if d.get("statut") not in ("recue", "retenue") or d.get("montant") in (None, ""):
                continue
            s = d.get("soumission")
            viv = sorted(x for x, v in base.vivantes.items() if str(v.get("dossier") or "")[:3] == projet)
            if s in base.corbeille:
                m.ajouter("dem:%d:corbeille" % n, "SOUMISSION À LA CORBEILLE", projet,
                          "demande %s liée à la soumission nº %s, à la corbeille ; vivante(s) du projet : %s"
                          % (nom, s, ", ".join("nº %d" % x for x in viv) or "aucune"),
                          "la relier à la vivante : demandes_base.py modifier %d --soumission N --ligne CODE "
                          "(plusieurs révisions vivantes : la personne tranche)" % n)
                continue
            if not s:
                if viv:
                    m.ajouter("dem:%d:sans-soumission" % n, "SANS SOUMISSION", projet,
                              "demande %s reçue, liée à aucune soumission ; vivante(s) du projet : %s"
                              % (nom, ", ".join("nº %d" % x for x in viv)),
                              "la relier (demandes_base.py modifier %d --soumission N --ligne CODE) ; voulu (hors "
                              "contrat) : audit_courriels.py ignorer dem:%d:sans-soumission --motif « … »" % (n, n))
                continue
            if s not in base.vivantes:
                continue
            fige = str(base.vivantes[s].get("statut") or "brouillon") != "brouillon"
            ligne = d.get("ligne")
            if not ligne:
                m.ajouter("dem:%d:ligne" % n, "NON LIÉE", projet, "demande %s reçue, liée à aucune ligne de la nº %d"
                          % (nom, s), "demandes_base.py modifier %d --ligne CODE, puis reporter le prix%s"
                          % (n, " (soumission figée : un avenant, par le Répondant)" if fige else ""))
                continue
            try:
                doc = base.doc(s)
            except (Exception, SystemExit) as e:
                m.ajouter("dem:%d:lecture" % n, "SOUMISSION ILLISIBLE", projet, "nº %d : %s" % (s, str(e)[:80]),
                          "réessayer au prochain tour")
                continue
            lignes = {l.get("id"): l for sec in doc.get("sections") or [] for l in sec.get("lignes") or []}
            l = lignes.get(ligne)
            if l is None:
                m.ajouter("dem:%d:ligne-perdue" % n, "LIGNE INTROUVABLE", projet,
                          "demande %s liée à une ligne (%s) absente de la nº %d" % (nom, ligne, s),
                          "la relier à la bonne ligne : demandes_base.py modifier %d --ligne CODE" % n)
                continue
            autres = [o for o in base.demandes if o is not d and o.get("soumission") == s and o.get("ligne") == ligne]
            fl, prix = l.get("fournisseur") or "", num(l.get("prix"))
            if not prix:
                ailleurs = [x for x in lignes.values() if num(x.get("prix"))
                            and meme_fournisseur(x.get("fournisseur"), d.get("fournisseur"))]
                if not ailleurs and not l.get("verifie"):
                    m.ajouter("dem:%d:prix" % n, "PRIX NON REPORTÉ", projet,
                              "demande %s : la ligne %s de la nº %d est à 0 $" % (nom, l.get("code") or "?", s),
                              "reporter le prix avant taxes (§ Reporter un prix reçu)%s ; un prix concurrent : le dire"
                              % (" — soumission figée : un avenant, par le Répondant" if fige else ""))
            elif fl and not meme_fournisseur(fl, d.get("fournisseur")) and not any(
                    meme_fournisseur(fl, o.get("fournisseur")) for o in autres):
                m.ajouter("dem:%d:autre" % n, "LIGNE D'UN AUTRE", projet,
                          "demande %s liée à la ligne %s de la nº %d, qui porte le prix de « %s »"
                          % (nom, l.get("code") or "?", s, fl),
                          "prix concurrent ou mauvaise ligne : le dire à la personne")
    return m, bilan


# ------------------------------------------------------------------ les commandes
def cmd_controle(a):
    etat = lire_etat()
    m, bilan = controler(a, etat)
    signales = set(etat.get("signales") or [])
    a_dire = [x for x in m.liste if not (a.nouveaux and x["cle"] in signales)]
    etat["signales"] = sorted({x["cle"] for x in m.liste})  # ce qui dure reste signalé ; ce qui est réglé s'oublie
    etat["dernier"] = datetime.datetime.now().isoformat(timespec="seconds")
    try:
        ecrire_etat(etat)
    except OSError as e:
        print("  (état non écrit : %s)" % e)
    print("CONTRÔLE DU RANGEMENT ET DE LA BASE — %s — %s"
          % (bilan["boite"] or "?", ("depuis le %s" % bilan["depuis"]) if bilan["depuis"] else "—"))
    for k in ("outlook", "base"):
        if bilan[k] is not True:
            print("  ⚠️  " + bilan[k])
    print("  %d courriel(s) lu(s), %d rangé(s) dans un projet%s."
          % (bilan["lus"], bilan["ranges"], " — CONTRÔLE PARTIEL (le temps a manqué : la suite au prochain passage)"
             if bilan["partiel"] else ""))
    for x in a_dire:
        print("MANQUE · %s · %s · %s" % (x["sorte"], x["projet"], x["quoi"]))
        print("      → %s   [clé %s]" % (x["geste"], x["cle"]))
    tus = len(m.liste) - len(a_dire)
    if not m.liste:
        print("Aucun manque%s." % (" (%d ignoré(s) sur ce poste)" % m.ignores_vus if m.ignores_vus else ""))
    else:
        print("%d manque(s)%s%s." % (len(m.liste), (" — %d déjà signalé(s), non redit(s)" % tus) if tus else "",
                                     (" ; %d ignoré(s) sur ce poste" % m.ignores_vus) if m.ignores_vus else ""))
    if a.json:
        with io.open(a.json, "w", encoding="utf-8") as fh:
            json.dump({"bilan": bilan, "manques": m.liste}, fh, ensure_ascii=False, indent=1)
    return 0


def cmd_ignorer(a):
    etat = lire_etat()
    if a.liste or not a.cle:
        for k, v in sorted(etat["ignores"].items()):
            print("  %s — %s (%s)" % (k, v.get("motif") or "", v.get("quand") or ""))
        print("%d manque(s) ignoré(s) sur ce poste." % len(etat["ignores"]))
        return 0
    if a.retirer:
        if etat["ignores"].pop(a.cle, None) is None:
            sys.exit("« %s » n'est pas ignoré." % a.cle)
        ecrire_etat(etat)
        print("« %s » n'est plus ignoré." % a.cle)
        return 0
    if not re.fullmatch(r"(pj|msg|dem):[0-9a-z:-]+", a.cle):
        sys.exit("une clé de manque ressemble à « pj:0123abcd4567ef89 », « msg:1a2b3c4d:hors » ou « dem:167:sans-soumission ».")
    if not (a.motif or "").strip():
        sys.exit("--motif est requis : pourquoi ce manque est sans suite.")
    etat["ignores"][a.cle] = {"motif": a.motif.strip(), "quand": datetime.datetime.now().isoformat(timespec="seconds")}
    ecrire_etat(etat)
    print("« %s » ignoré sur ce poste : %s" % (a.cle, a.motif.strip()))
    return 0


def cmd_sortir(a):
    """Une pièce d'un .msg déjà rangé → « 05. Communication\\PDF à classer » de son projet, nommée comme le fait
    classer_courriels.py (« <nom> [marque].<ext> »). Jamais de remplacement, jamais un doublon du projet.
    """
    marque = a.marque.lower()
    table, _ = cc.chantiers()
    trouve = None
    for cle, ch in sorted(table.items()):
        if not ch["dossier"]:
            continue
        try:
            noms = [n for n in os.listdir(cc.chemin_long(ch["dossier"])) if n.endswith(" [%s].msg" % marque)]
        except OSError:
            noms = []
        if noms:
            trouve = (cle, ch, noms[0])
            break
    if not trouve:
        sys.exit("aucun .msg [%s] dans les « %s » des projets." % (marque, cc.COMMUNICATION))
    cle, ch, nom_msg = trouve
    projet = os.path.dirname(ch["dossier"])
    item, copie = cc.ouvrir_msg(cc.ns(), os.path.join(ch["dossier"], nom_msg), marque)
    os.makedirs(cc.TEMPORAIRE, exist_ok=True)
    try:
        n = item.Attachments.Count
        print("%s · %s" % (cle, nom_msg))
        if not a.rang:
            for i in range(1, n + 1):
                att = item.Attachments.Item(i)
                tmp = os.path.join(cc.TEMPORAIRE, "voir-%s-%d" % (marque, i))
                try:
                    att.SaveAsFile(tmp)
                    taille = os.path.getsize(tmp)
                    os.remove(tmp)
                except Exception:
                    taille = None
                print("  rang %d : %s (%s)" % (i, att.FileName, cc.mo(taille) if taille is not None else "?"))
            return 0
        if not 1 <= a.rang <= n:
            sys.exit("rang %d : le courriel a %d pièce(s)." % (a.rang, n))
        att = item.Attachments.Item(a.rang)
        nom = att.FileName or "piece"
        tmp = os.path.join(cc.TEMPORAIRE, "sortir-%s-%d%s" % (marque, a.rang, os.path.splitext(nom)[1].lower()))
        if os.path.exists(tmp):
            os.remove(tmp)
        att.SaveAsFile(tmp)
    finally:
        cc.fermer_msg(item, copie)
    taille, h = os.path.getsize(tmp), cc.empreinte(tmp)
    deja = cc.PiecesDuProjet().contient(projet, taille, h)
    if deja:
        os.remove(tmp)
        print("  déjà dans le projet : %s" % rel(deja))
        return 0
    dest = os.path.join(ch["dossier"], cc.A_CLASSER)
    place = cc.CHEMIN_MAX - (cc.RACINE_LONGUE + len(ch["nom"]) + 1 + len(cc.COMMUNICATION) + 1 + len(cc.A_CLASSER) + 1)
    final = cc.nom_piece(nom, marque, max(45, min(cc.MAX_NOM_ABSOLU, place)))
    cible = os.path.join(dest, final)
    if os.path.exists(cc.chemin_long(cible)):
        os.remove(tmp)
        sys.exit("un fichier porte déjà ce nom dans « %s » : %s" % (cc.A_CLASSER, final))
    if not a.ecrire:
        os.remove(tmp)
        print("  (simulation) « %s » (%s) sortirait → %s" % (nom, cc.mo(taille), rel(cible)))
        return 0
    os.makedirs(cc.chemin_long(dest), exist_ok=True)
    shutil.move(tmp, cc.chemin_long(cible))
    print("  sortie : « %s » (%s) → %s" % (nom, cc.mo(taille), rel(cible)))
    print("  Ensuite : la lire, puis classer_courriels.py pdf-classer --projet %s --fichier \"%s\" --vers …" % (cle, final[:20]))
    return 0


def main():
    p = argparse.ArgumentParser(description="Le contrôle du rangement et de la base (lecture seule).")
    p.add_argument("--account", help="une autre boîte que celle par défaut du poste")
    p.add_argument("--nouveaux", action="store_true", help="seulement les manques pas encore signalés")
    p.add_argument("--json", metavar="F", help="le détail, écrit dans F")
    s = p.add_subparsers(dest="commande")
    sp = s.add_parser("ignorer", help="faire taire un manque jugé sans suite")
    sp.add_argument("cle", nargs="?")
    sp.add_argument("--motif")
    sp.add_argument("--liste", action="store_true")
    sp.add_argument("--retirer", action="store_true")
    sp = s.add_parser("sortir", help="une pièce d'un .msg rangé vers « PDF à classer »")
    sp.add_argument("marque")
    sp.add_argument("--rang", type=int)
    sp.add_argument("--ecrire", action="store_true")
    a = p.parse_args()
    if a.commande == "ignorer":
        return cmd_ignorer(a)
    if a.commande == "sortir":
        return cmd_sortir(a)
    return cmd_controle(a)


if __name__ == "__main__":
    sys.exit(main())
