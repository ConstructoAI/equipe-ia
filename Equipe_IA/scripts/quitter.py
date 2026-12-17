# -*- coding: utf-8 -*-
"""quitter.py — Ranger la journée, puis éteindre.

Le pendant de `/matin` : met les fichiers vivants à jour, vérifie que rien ne serait perdu, puis arrête l'ordinateur
avec **60 secondes pour annuler**.

    python scripts/quitter.py verifier            # ce qui serait fait, n'écrit rien
    python scripts/quitter.py ranger              # les mises à jour, SANS éteindre
    python scripts/quitter.py ranger --fermer     # + arrêt dans 60 s
    shutdown /a                                   # annuler l'arrêt en cours

Dans l'ordre : la carte `STRUCTURE.md` (structure.py ecrire ; un seul poste l'écrit), le relevé des courriels, puis
les courriels de chantier. Les fichiers vivants de la comptabilité ne se refont pas ici : Éric en est le seul écrivain
(fichiers_vivants_compta.py, après chaque inscription et à sa passation).

**Le relevé des courriels tourne sur TOUS les postes** : chaque boîte a son propre fichier,
`Equipe_IA\\Fichiers vivants\\Courriels\\Courriels <Prénom>.md`, et `journal.py courriels --ecrire` relève la boîte PAR
DÉFAUT du poste dans le sien — un seul poste rédacteur par fichier. Il est sauté si MAPI ne répond pas.

**Les courriels de chantier sont rangés** : `classer_courriels.py auto` copie chaque courriel de projet, en `.msg`, dans
le `05. Communication` de son dossier. Il ne fait que **simuler** au premier passage d'une boîte sur ce poste, et un
échec ne retient pas l'arrêt — les courriels restent dans Outlook. Au Serveur local, la veille les range déjà.

Consigner la séance (journal.py seance, suspens) vient AVANT : aucun script ne sait ce qui s'est passé.

⚠️ **Deux barrages**, et aucun ne se contourne.

1. **OneDrive doit tourner.** Éteindre pendant une synchronisation laisse le travail du jour sur ce seul poste — et au
   réveil, OneDrive sait créer des copies en conflit. Vérifié AVANT le rangement, ce barrage bloque TOUT : rien n'est
   écrit, rien n'est éteint, `ranger` rend 1. Il se revérifie avant l'arrêt.
2. **Un délai de grâce** après les écritures, pour laisser OneDrive téléverser ce qu'on vient d'écrire. Les 60
   secondes du compte à rebours s'y ajoutent.

Une étape en échec refuse l'arrêt (sauf les courriels de chantier) ; ce qui a été écrit reste écrit. Le Serveur local,
lui, ne s'éteint jamais par ce script : `--fermer` y range, puis n'éteint rien. S'il doit s'éteindre le soir, c'est
par l'arrêt du soir, une tâche planifiée facultative (`Fichiers vivants\\Le rythme du jour.md`, § Le Serveur local), et
son rallumage du matin se règle sur le poste ; les deux s'écrivent dans sa fiche, sous `Fichiers vivants\\Ordis`.
"""
import argparse
import os
import subprocess
import sys
import time

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
GENERAL = os.path.dirname(RACINE)
sys.path.insert(0, ICI)
import entreprise  # noqa: E402

DELAI_ARRET = 60  # secondes pour taper `shutdown /a`
GRACE_ONEDRIVE = 25  # secondes laissées à OneDrive après les écritures

try:
    import win32com.client as win32
except ImportError:
    win32 = None


# ------------------------------------------------------------------ le poste
def comptes_servis():
    """Les boîtes que MAPI sert sur ce poste. La question qui décide de tout."""
    if win32 is None:
        return []
    try:
        n = win32.Dispatch("Outlook.Application").GetNamespace("MAPI")
        return [n.Folders.Item(i).Name for i in range(1, n.Folders.Count + 1)]
    except Exception:
        return []


def dirigeant_est_servi(comptes):
    """Vrai si la boîte du Dirigeant (profil de l'entreprise) est servie sur ce poste."""
    boite = (entreprise.personne("dirigeant").get("courriel") or "").strip().lower()
    return bool(boite) and any(boite in c.lower() for c in comptes)


# ------------------------------------------------------------- les barrages
def processus_tourne(nom):
    """Vrai si un processus de ce nom tourne. `nom` sans le .exe."""
    try:
        sortie = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq %s.exe" % nom, "/NH"],
            capture_output=True, text=True, timeout=30).stdout
        return nom.lower() in (sortie or "").lower()
    except Exception:
        return False


def controler(comptes):
    """Rend (liste des blocages, liste des avertissements)."""
    blocages, avertissements = [], []

    if not processus_tourne("OneDrive"):
        blocages.append(
            "OneDrive ne tourne pas — le travail du jour resterait sur ce seul "
            "poste. Le démarrer, attendre la fin de la synchronisation.")

    if not comptes:
        avertissements.append(
            "MAPI ne répond pas : le poste n'a pas pu être identifié. "
            "Le relevé des courriels est sauté par prudence.")

    return blocages, avertissements


# ------------------------------------------------------------- les rangements
def lancer(etiquette, args, ecrire):
    """Lance une commande du dossier, ou l'annonce en simulation."""
    ligne = "python " + " ".join(args)
    if not ecrire:
        print("    [ ] %-22s %s" % (etiquette, ligne))
        return True
    print("    --- %s" % etiquette)
    try:
        # ⚠️ `encoding` explicite : les scripts du dossier écrivent en UTF-8, et `text=True` seul les décoderait en
        # cp1252 — un « é » devient « Ã© » à l'écran. `errors="replace"` pour qu'un octet isolé ne fasse jamais échouer
        # une fin de journée.
        r = subprocess.run([sys.executable] + args, cwd=RACINE,
                           capture_output=True, text=True, timeout=900,
                           encoding="utf-8", errors="replace",
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    except Exception as e:
        print("        ÉCHEC : %s" % e)
        return False
    for l in (r.stdout or "").strip().splitlines()[-6:]:
        print("        " + l)
    if r.returncode != 0:
        print("        ÉCHEC (code %d)" % r.returncode)
        for l in (r.stderr or "").strip().splitlines()[-4:]:
            print("        " + l)
        return False
    return True


def ranger(comptes, ecrire):
    """Les mises à jour de fin de journée. Rend le nombre d'échecs."""
    echecs = 0
    print("\n  Fichiers vivants")

    # Un seul poste écrit la carte ; ailleurs, structure.py ne fait rien et le dit (code 0).
    if not lancer("carte du dossier", ["scripts/structure.py", "ecrire"], ecrire):
        echecs += 1

    # Les fichiers vivants de la comptabilité : Éric, leur seul écrivain (après chaque inscription, à sa passation) ;
    # plusieurs postes qui les réécrivaient faisaient des copies en conflit.
    print("    [—] comptabilité (base)      rien ici : Éric, leur seul écrivain.")

    # Une boîte, un fichier, UN poste rédacteur : chaque poste relève sa boîte PAR DÉFAUT. Deux postes peuvent servir
    # les mêmes boîtes (celui du Dirigeant et celui de la Comptabilité, par exemple) ; avec --toutes, ils écriraient
    # les mêmes fichiers et OneDrive en ferait des copies en conflit. Sauté si MAPI n'a pas répondu.
    if comptes:
        if not lancer("relevé des courriels",
                      ["scripts/journal.py", "courriels", "--ecrire"],
                      ecrire):
            echecs += 1
    else:
        print("    [—] relevé des courriels     SAUTÉ — MAPI n'a pas répondu, "
              "le poste n'est pas identifié.")

    # Les courriels de chantier, copiés en .msg dans le « 05. Communication » de leur projet. `auto` ne fait que
    # SIMULER au premier passage d'une boîte sur ce poste : c'est un humain qui relit la première liste, puis lance
    # `ecrire` une fois. ⚠️ Un échec ici ne bloque PAS l'arrêt, à la différence des autres étapes : les courriels restent
    # dans Outlook, rien n'est perdu, et une grosse boîte se lit lentement — un balayage trop long ne doit pas retenir
    # la fin de journée.
    import poste_local
    if comptes and poste_local.est_serveur():
        print("    [—] courriels de chantier    SAUTÉ — au Serveur local, la veille les range déjà.")
    elif comptes:
        if not lancer("courriels de chantier",
                      ["scripts/classer_courriels.py", "auto"], ecrire):
            print("        ⚠️  sans conséquence pour l'arrêt : les courriels "
                  "restent dans Outlook.")
            print("            Reprendre à la main : python "
                  "scripts/classer_courriels.py voir")
    else:
        print("    [—] courriels de chantier    SAUTÉ — MAPI n'a pas répondu.")
    return echecs


# ------------------------------------------------------------------ l'arrêt
def eteindre(delai):
    print("\n  Arrêt de l'ordinateur dans %d secondes." % delai)
    print("  Pour annuler — taper :  shutdown /a")
    try:
        subprocess.run(["shutdown", "/s", "/t", str(delai), "/c",
                        "Fin de journee - Equipe IA. Tapez shutdown /a pour annuler."],
                       check=True, timeout=30)
        return True
    except Exception as e:
        print("  L'arrêt n'a pas pu être demandé : %s" % e)
        return False


# --------------------------------------------------------------- commandes
def entete(comptes):
    print("=" * 70)
    print("FIN DE JOURNÉE — ranger, puis éteindre")
    print("=" * 70)
    if comptes:
        print("  Boîte(s) servie(s) : %s" % ", ".join(comptes))
        print("  La boîte du Dirigeant est servie ici : %s"
              % ("oui" if dirigeant_est_servi(comptes) else "non"))
    else:
        print("  Boîte(s) servie(s) : aucune — MAPI n'a pas répondu.")


def cmd_verifier(a):
    comptes = comptes_servis()
    entete(comptes)
    blocages, avertissements = controler(comptes)
    print("\n  Ce qui serait fait")
    ranger(comptes, ecrire=False)
    if avertissements:
        print("\n  Avertissements")
        for m in avertissements:
            print("    ⚠️  %s" % m)
    # Un barrage ne retient pas que l'arrêt — `ranger` s'arrête AVANT d'écrire quoi que ce soit (voir cmd_ranger).
    if blocages:
        print("\n  BLOCAGES — le rangement ET l'arrêt seraient refusés "
              "(rien ne serait écrit)")
        for m in blocages:
            print("    ✗  %s" % m)
    else:
        print("\n  Aucun blocage : le rangement serait lancé, puis l'arrêt "
              "(avec --fermer) si aucune étape n'échoue.")
    print("\n  (simulation — rien n'a été écrit, rien n'a été éteint)")


def cmd_ranger(a):
    comptes = comptes_servis()
    entete(comptes)
    blocages, avertissements = controler(comptes)

    for m in avertissements:
        print("  ⚠️  %s" % m)

    # Le barrage vaut pour le RANGEMENT autant que pour l'arrêt : sans OneDrive, rien de ce qu'on écrirait ne quitterait
    # ce poste.
    if blocages:
        print("\n  BLOCAGES :")
        for m in blocages:
            print("    ✗  %s" % m)
        print("\n  Rien n'a été écrit, rien n'a été éteint. Régler, puis relancer.")
        return 1

    echecs = ranger(comptes, ecrire=True)

    if echecs:
        print("\n  %d étape(s) en échec — l'arrêt est refusé." % echecs)
        print("  Le travail fait est écrit ; regarder ce qui a échoué.")
        return 1

    print("\n  Tout est à jour.")

    import poste_local
    if a.fermer and poste_local.est_serveur():
        print("  Le Serveur local reste allumé, avec l'équipe : ce script ne l'éteint jamais (l'arrêt du soir, s'il est "
              "posé, est une tâche planifiée). Rien n'est éteint.")
        return 0

    if not a.fermer:
        print("  L'ordinateur reste allumé (pas de --fermer).")
        return 0

    # On relit le barrage : OneDrive a pu s'arrêter pendant le rangement.
    blocages, _ = controler(comptes)
    if blocages:
        print("\n  L'arrêt est refusé — quelque chose a changé pendant le rangement :")
        for m in blocages:
            print("    ✗  %s" % m)
        return 1

    print("\n  On laisse %d secondes à OneDrive pour téléverser…" % GRACE_ONEDRIVE)
    time.sleep(GRACE_ONEDRIVE)
    if not processus_tourne("OneDrive"):
        print("  OneDrive s'est arrêté entre-temps — arrêt refusé.")
        return 1

    eteindre(DELAI_ARRET)
    return 0


def main():
    p = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("verifier", help="ce qui serait fait, sans rien écrire"
                 ).set_defaults(fn=cmd_verifier)
    r = s.add_parser("ranger", help="mettre à jour les fichiers vivants")
    r.add_argument("--fermer", action="store_true",
                   help="éteindre l'ordinateur après, avec %d s pour annuler"
                        % DELAI_ARRET)
    r.set_defaults(fn=cmd_ranger)
    a = p.parse_args()
    sys.exit(a.fn(a) or 0)


if __name__ == "__main__":
    main()
