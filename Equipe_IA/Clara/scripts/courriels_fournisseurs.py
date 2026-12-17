# -*- coding: utf-8 -*-
"""Les courriels de demande de prix d'un projet, comme le choix 4 d'Emails_Fournisseurs.bat — pour Clara, qui ne tape pas
dans une console.

Il lance les scripts mêmes du choix 4 — Equipe_IA\\scripts\\gabarits_projet.py, puis demande_soumission.py — et répond
à leurs questions à partir de choix donnés d'avance. Il ne refait rien de leur logique : ce que fait le choix 4, il le
fait, ni plus ni moins (l'objet, qui finit par le nom de l'entreprise, et les signatures, bâties du profil de
l'entreprise, sont les leurs). Et comme lui, il N'ENVOIE RIEN : les brouillons attendent dans Outlook ; la personne
dont c'est la boîte les relit et clique Envoyer (règle 1 ; la garde d'Eve refuse de toute façon un envoi).

LE COURRIEL COURT (40 mots au plus, la signature à part). « texte » écrit des courriels courts et demande deux choses :
le chantier en quelques mots, tel qu'il entre dans la phrase, avec sa préposition (« à Ville », « au 123 rue Exemple, à
Ville »), et le début des travaux, au mois (« avril 2027 », jamais au jour). --lieu et --debut y répondent d'avance. Si
un courriel passe 40 mots avec ce lieu, le script le dit aussitôt et propose un lieu plus court : le pilote garde le
lieu (Entrée) ; le .txt marque alors les volets trop longs, à raccourcir avant tout brouillon, et « brouillons »
s'arrête sans rien créer, car le pilote ne passe jamais --forcer à demande_soumission.py.

Deux temps, comme le choix 4 :

    python scripts\\courriels_fournisseurs.py 101 texte --signature dirigeant --lieu "à Ville" --debut "avril 2027"
                                              [--forcer] [--ouvrir]
        Écrit Gabarits_demandes_de_prix.txt dans « 03. Soumission Client » du projet : les courriels complets, un par
        corps de métier, à relire et corriger AVANT tout brouillon. Rien ne se crée dans Outlook. --signature : le rôle
        de qui signe (dirigeant, repondant, chantier ou comptabilite), jamais choisi en silence. --forcer : repartir
        d'un texte neuf (gabarits_projet.py met l'ancien de côté). --ouvrir : l'ouvrir dans le Bloc-notes.

    python scripts\\courriels_fournisseurs.py 101 brouillons --plans "Plan Exemple rév. A.pdf" [--volets 0]
                                              [--signataire N] [--essai ADRESSE] [--cc ADRESSE] [--ecrire]
        Les brouillons Outlook, tirés du .txt mot pour mot. SANS --ecrire : le récapitulatif seulement — projet, pièces,
        signataire, destinataires — et rien n'est créé. AVEC --ecrire : les brouillons sont créés.
        --plans : des noms de fichiers de « 01. Plans » ou leurs numéros, séparés par des virgules ; 0 pour tous.
        --volets : les numéros de la liste des fournisseurs ; 0 (d'office) pour tous ceux du .txt.
        --signataire : le numéro du signataire, pour remplacer celui du .txt dans cet envoi seulement.

Ce qu'il refuse, toujours : des brouillons sans le .txt ; un plan dont le PDF porte une mention qui en interdit la
diffusion (il répond non à « Le joindre quand même ? ») ; un lieu sans préposition, un début au jour ; des courriels
de plus de 40 mots (jamais --forcer à demande_soumission.py) ; une question qu'il ne connaît pas, ou qui revient,
même après une autre (il arrête tout, et rien n'est créé).
"""
import argparse
import codecs
import os
import queue
import re
import subprocess
import sys
import threading
import unicodedata

sys.dont_write_bytecode = True  # rien de compilé dans OneDrive
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ICI = os.path.dirname(os.path.realpath(os.path.abspath(__file__)))
if ICI not in sys.path:
    sys.path.append(ICI)
import chemins_clara as chemins  # noqa: E402
SCRIPTS = chemins.scripts_communs(ICI)
RACINE = os.path.dirname(SCRIPTS)
TXT = "Gabarits_demandes_de_prix.txt"
SANS_FENETRE = getattr(subprocess, "CREATE_NO_WINDOW", 0)
# Une question de demande() : « ␣␣Invite : » ou « ␣␣Invite [défaut] : », sans fin de ligne (input() l'attend).
RE_QUESTION = re.compile(r"^  (?P<invite>\S.*?)(?: \[(?P<defaut>.*)\])? : $")


class Arret(Exception):
    pass


def plat(s):
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower().strip()


def module_central():
    sys.path.insert(0, SCRIPTS)
    import demande_soumission as ds  # noqa: E402 — le même module que le choix 4
    return ds


def trouver_projet(ds, quoi):
    """Le dossier du projet : par son numéro (« 101 » ; « 7 » vaut « 007 ») ou un morceau de son nom ; un seul doit répondre."""
    projets = ds.chantiers()
    q = quoi.strip()
    if q.isdigit():
        hits = [p for p in projets if p.split(".")[0] == q.zfill(3)]
    else:
        hits = [p for p in projets if plat(q) in plat(p)]
    if len(hits) != 1:
        raise Arret("« %s » désigne %s." % (quoi, "aucun projet" if not hits else
                                            "plusieurs projets : " + " ; ".join(hits)))
    return projets, hits[0]


def numeros_des_plans(plans_dir, demande):
    """Les numéros que demande_soumission.py attend, pour des plans nommés ou numérotés — sur SA liste, triée."""
    fichiers = sorted(f for f in os.listdir(plans_dir) if os.path.isfile(os.path.join(plans_dir, f))) \
        if os.path.isdir(plans_dir) else []
    if not fichiers:
        raise Arret("aucun fichier dans « 01. Plans » : pas de demande de prix sans plan")
    if not demande:
        if len(fichiers) == 1:
            return "1", fichiers
        raise Arret("plusieurs plans dans « 01. Plans » : dis lesquels joindre (--plans) — %s" % " ; ".join(fichiers))
    if demande.strip().lower() in ("0", "tous", "tout"):
        return "0", fichiers
    nums = []
    for morceau in (m.strip() for m in demande.split(",") if m.strip()):
        if morceau.isdigit():
            n = int(morceau)
        elif morceau in fichiers:
            n = fichiers.index(morceau) + 1
        else:
            raise Arret("« %s » n'est pas dans « 01. Plans » — %s" % (morceau, " ; ".join(fichiers)))
        if not 1 <= n <= len(fichiers):
            raise Arret("plan n° %d hors de la liste (1 à %d)" % (n, len(fichiers)))
        nums.append(str(n))
    return ",".join(nums), fichiers


def reponse(invite, choix):
    """La réponse à une question connue ; None : inconnue, on arrête."""
    q = plat(invite)
    if q.startswith("numero du projet"):
        return choix["projet"]
    if q.startswith("numero(s) du ou des fichiers"):
        return choix["plans"]
    if q.startswith("numero(s) du ou des volets"):
        return choix["volets"]
    if q.startswith("le joindre quand meme"):
        return "N"  # un plan interdit de diffusion ne part jamais d'ici
    if q.startswith("continuer quand meme"):
        return "N"  # OneDrive arrêté : des plans « en ligne seulement » ne se joindraient pas
    if q in ("projet", "client", "adresse du chantier", "type de travaux"):
        return ""  # Entrée : la valeur lue au fichier vivant
    if q == "signataire":
        return choix.get("signataire", "")
    if q.startswith("adresse d'essai"):
        return choix.get("essai", "")
    if q.startswith("mettre quelqu'un en copie"):
        return choix.get("cc", "")
    if q.startswith("creer ces brouillons"):
        return "o" if choix.get("ecrire") else "N"
    # Le courriel court : le lieu et le début, donnés d'avance (--lieu, --debut).
    if q.startswith("le chantier, en quelques mots"):
        if not choix.get("lieu"):
            raise Arret("le script demande le chantier, en quelques mots : --lieu « à Ville »")
        return choix["lieu"]
    if q.startswith("debut des travaux vers"):
        if not choix.get("debut"):
            raise Arret("le script demande le début des travaux : --debut « avril 2027 »")
        return choix["debut"]
    if q.startswith("garder ") and "quand meme" in q:
        return "N"                      # un début au jour n'est jamais gardé d'ici : au mois
    if q.startswith("un lieu plus court"):
        return ""                       # Entrée : le lieu est gardé ; le .txt marque les volets de plus de 40 mots
    return None


def piloter(script, args, choix):
    """Lance un script du choix 4 et répond à ses questions ; tout ce qu'il écrit passe ici, avec les réponses.
    Rend (code, sortie) : le code de fin du script et tout ce qu'il a écrit.

    Chaque question n'a qu'une réponse : posée une 2e fois, même après une autre (« Debut des travaux vers », puis
    « Garder … ? », puis le début encore), c'est que la réponse n'a pas été prise ; tout s'arrête."""
    # Ni -X utf8 ni PYTHONUTF8 : en mode UTF-8, demande_soumission.py lirait la sortie de tasklist (page de codes OEM)
    # en UTF-8, planterait sur un accent et croirait OneDrive arrêté. PYTHONIOENCODING suffit à nos échanges : il ne
    # touche qu'à l'entrée et à la sortie du script.
    cmd = [sys.executable, "-B", os.path.join(SCRIPTS, script)] + args
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    env.pop("PYTHONUTF8", None)
    p = subprocess.Popen(cmd, cwd=RACINE, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, bufsize=0, creationflags=SANS_FENETRE)
    arrivee = queue.Queue()

    def lire():
        while True:
            morceau = os.read(p.stdout.fileno(), 4096)
            if not morceau:
                break
            arrivee.put(morceau)
        arrivee.put(None)

    threading.Thread(target=lire, daemon=True).start()
    decodeur = codecs.getincrementaldecoder("utf-8")("replace")
    depuis, vues, tout = "", {}, []
    while True:
        try:
            morceau = arrivee.get(timeout=0.4)
        except queue.Empty:
            ligne = depuis.rsplit("\n", 1)[-1]
            m = RE_QUESTION.match(ligne)
            if not m or p.poll() is not None:
                continue
            invite = m.group("invite")
            cle = plat(invite)
            vues[cle] = vues.get(cle, 0) + 1
            try:
                r = reponse(invite, choix)
            except Arret:
                p.kill()
                raise
            if r is None or vues[cle] > 1:
                p.kill()
                raise Arret("question %s : « %s » — tout est arrêté, rien n'a été créé"
                            % ("inconnue" if r is None else "reposée (la réponse donnée n'a pas été prise)", invite))
            print("[Clara répond : %s]" % (r if r else "Entrée, la valeur proposée"), flush=True)
            p.stdin.write((r + "\n").encode("utf-8"))
            p.stdin.flush()
            depuis = ""
            continue
        texte = decodeur.decode(morceau or b"", final=morceau is None).replace("\r\n", "\n")
        sys.stdout.write(texte)
        sys.stdout.flush()
        depuis += texte
        tout.append(texte)
        if morceau is None:
            break
    return p.wait(), "".join(tout)


def verifier_lieu_et_debut(ds, lieu, debut):
    """Le lieu et le début du courriel court, vérifiés d'avance par les règles mêmes du script (PREP_LIEU, JOUR) :
    sans préposition, ou au jour, il les redemanderait, et le pilote s'arrêterait sur la question reposée."""
    lieu, debut = lieu.strip(), debut.strip()
    if not hasattr(ds, "demander_lieu_et_debut"):
        print("[Le courriel court n'est pas encore posé : « texte » écrit le format long ; --lieu et --debut n'y "
              "servent pas.]", flush=True)
        return lieu, debut
    if not lieu or not debut:
        raise Arret("le courriel court demande le lieu et le début : --lieu « à Ville » --debut « avril 2027 »")
    if not ds.PREP_LIEU.match(lieu):
        raise Arret("« %s » : il manque la préposition (à, au, aux, en, dans…) ; « …votre prix pour la toiture %s ? » "
                    "ne se dit pas" % (lieu, lieu))
    if ds.JOUR.search(debut):
        raise Arret("« %s » : le début se dit au mois, jamais au jour (« avril 2027 »)" % debut)
    return lieu, debut


def main():
    a = argparse.ArgumentParser(description="Les courriels de demande de prix d'un projet, comme le choix 4.")
    a.add_argument("projet", help="le numéro du projet (101) ou un morceau de son nom")
    a.add_argument("temps", choices=("texte", "brouillons"))
    a.add_argument("--signature", default="", help="texte : le rôle de qui signe (dirigeant, repondant, chantier ou "
                                                   "comptabilite) — jamais choisi en silence")
    a.add_argument("--lieu", default="", help="texte : le chantier en quelques mots, avec sa préposition (« à Ville »)")
    a.add_argument("--debut", default="", help="texte : le début des travaux, au mois (« avril 2027 »)")
    a.add_argument("--forcer", action="store_true", help="texte : repartir d'un texte neuf, l'ancien mis de côté "
                                                         "(jamais passé à demande_soumission.py)")
    a.add_argument("--ouvrir", action="store_true", help="texte : ouvrir le .txt dans le Bloc-notes")
    a.add_argument("--plans", default="", help="brouillons : les plans à joindre (noms ou numéros ; 0 pour tous)")
    a.add_argument("--volets", default="0", help="brouillons : les fournisseurs (numéros ; 0 pour tous)")
    a.add_argument("--signataire", default="", help="brouillons : le numéro du signataire, pour cet envoi seulement")
    a.add_argument("--essai", default="", help="brouillons : une adresse d'essai qui remplace tous les destinataires")
    a.add_argument("--cc", default="", help="brouillons : une adresse en copie")
    a.add_argument("--ecrire", action="store_true", help="brouillons : créer les brouillons (sinon, le récapitulatif)")
    o = a.parse_args()
    try:
        ds = module_central()
        projets, nom = trouver_projet(ds, o.projet)
        dossier = os.path.join(ds.CLIENTS, nom)
        txt = os.path.join(dossier, "03. Soumission Client", TXT)
        print("Projet : %s" % nom, flush=True)
        if o.temps == "texte":
            if not o.signature:
                raise Arret("qui signe ? --signature %s : le choix 4 ne le prend jamais en silence"
                            % ", ".join(getattr(ds, "SIGNATAIRES", ("dirigeant", "repondant", "chantier"))))
            if os.path.isfile(txt) and not o.forcer:
                raise Arret("%s existe déjà : il porte peut-être les corrections de la personne qui l'a relu. Le relire, "
                            "ou --forcer pour repartir d'un texte neuf (l'ancien est mis de côté)" % TXT)
            lieu, debut = verifier_lieu_et_debut(ds, o.lieu, o.debut)
            args = [nom.split(".")[0], "--signature", o.signature] + (["--forcer"] if o.forcer else [])
            code, sortie = piloter("gabarits_projet.py", args, {"lieu": lieu, "debut": debut})
            if code == 0 and os.path.isfile(txt):
                print("\nÉcrit : %s\nÀ relire et corriger avant tout brouillon : c'est ce texte-là qui partira." % txt)
                if "TROP LONG" in sortie:
                    print("[Des courriels de plus de 40 mots (le courriel court) : le .txt les marque, à leurs "
                          "lignes « ; N mots : plus de 40 ». Les raccourcir dans le .txt, ou refaire le texte avec un "
                          "lieu plus court (--forcer --lieu …) ; sinon, « brouillons » s'arrêtera sans rien créer.]")
                if o.ouvrir:
                    subprocess.Popen(["notepad.exe", txt])
            return code
        if not os.path.isfile(txt):
            raise Arret("pas encore de %s pour ce projet : d'abord le premier temps (texte), relu par la personne qui "
                        "signe" % TXT)
        plans, _ = numeros_des_plans(os.path.join(dossier, "01. Plans"), o.plans)
        choix = {"projet": str(projets.index(nom) + 1), "plans": plans, "volets": o.volets or "0",
                 "signataire": o.signataire, "essai": o.essai, "cc": o.cc, "ecrire": o.ecrire,
                 "lieu": o.lieu.strip(), "debut": o.debut.strip()}
        code, sortie = piloter("demande_soumission.py", [], choix)
        if code != 0 and "de plus de 40 mots" in sortie:
            print("\n[Arrêté avant de créer : des courriels de plus de 40 mots (le courriel court). Les "
                  "raccourcir dans le .txt, ou refaire le texte au court (texte --forcer --lieu … --debut …), puis "
                  "relancer. Le pilote ne passe jamais --forcer à demande_soumission.py.]")
        elif code != 0:
            print("\n[Le script s'est arrêté (code %d) : voir son message ci-dessus.]" % code)
        elif not o.ecrire:
            print("\n[Simulation : aucun brouillon créé. Relancer avec --ecrire pour les créer.]")
        return code
    except Arret as x:
        print("ARRÊT : %s" % x)
        return 1


if __name__ == "__main__":
    sys.exit(main())
