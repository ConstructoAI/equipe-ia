# -*- coding: utf-8 -*-
"""structure.py — La carte du dossier partagé (`<Partage>`), tenue à jour.

Écrit et maintient `<Partage>\\STRUCTURE.md` : à quoi sert chaque zone, où trouver quoi, et les pièges. Il existe pour
qu'une recherche de fichier parte d'une carte plutôt que d'un balayage — le dossier partagé porte vite des milliers de
fichiers, et les ouvrir au hasard coûte cher.

    python scripts/structure.py voir      # le relevé à l'écran, n'écrit rien
    python scripts/structure.py ecrire    # régénère le bloc dans STRUCTURE.md — du poste qui tient la carte seulement

⚠️ **Le fichier a DEUX parties, et le script n'en touche qu'une.**

1. Le **relevé automatique**, entre `<!-- RELEVÉ … début -->` et `<!-- … fin -->` : l'arborescence réelle, les comptes
   de fichiers, les poids. Régénéré **en entier** à chaque passage — ne rien y écrire à la main, ce serait perdu. Même
   règle que les tableaux de `Courriels <Prénom>.md`.
2. **Tout le reste** — ce que font les zones, où chercher quoi, les pièges. Écrit par un humain ou par Claude, et
   **jamais touché** par le script. C'est la partie qui a de la valeur : un comptage de fichiers ne dit pas qu'un
   dossier sert de boîte d'entrée ni qu'un autre est un gabarit. Les comptes de fichiers n'ont rien à y faire : ils
   bougent à chaque ajout, et le relevé les porte.

⚠️ **Le script ne rédige que le relevé, pas le récit.** Si `STRUCTURE.md` n'existe pas encore, il le pose d'après le
modèle de la trousse (`Equipe_IA\\modeles\\STRUCTURE.modele.md`), dont le texte des zones se complète ensuite à la
main ; sans modèle, il ne crée rien et le dit, sans échec — un fichier qui ne porterait que des comptes ne servirait
à rien.

⚠️ **Le script ne descend pas plus bas que le deuxième niveau.** `Dossier Clients` porte vite plus de mille fichiers :
une arborescence complète serait illisible et périmée le lendemain. Les comptes, eux, restent justes.

**Un seul poste écrit la carte** : le poste qui mène — le Serveur local s'il y en a un, sinon le poste du Répondant
(poste_local.poste_qui_mene, la même règle que le tableau du fil). Plusieurs postes qui la régénéreraient feraient naître
des copies en conflit. Sur tout autre poste, `ecrire` ne fait rien et le dit, avec le code 0 (ni `/matin` ni `/quitte`
n'y voient un échec). Relancé sans rien de neuf, il réécrit le bloc sans en changer le fond.

⚠️ **Les chemins du relevé s'écrivent RELATIFS à la racine du dossier partagé**, annoncée en tête du bloc : un chemin
absolu ne survit pas au passage d'un poste à l'autre (§ Les postes du `CLAUDE.md`), chacun lisant le dossier partagé
depuis sa propre racine.

⚠️ **Écrasé par erreur**, le fichier se rétablit depuis l'historique des versions de OneDrive.
"""
import argparse
import datetime
import io
import os
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)  # ...\Equipe_IA
GENERAL = os.path.dirname(RACINE)  # ...\<Partage>
FICHIER = os.path.join(GENERAL, "STRUCTURE.md")
MODELE = os.path.join(RACINE, "modeles", "STRUCTURE.modele.md")  # la carte de départ, livrée avec la trousse
sys.path.insert(0, ICI)
import entreprise  # noqa: E402
import poste_local  # noqa: E402

DEBUT = "<!-- RELEVÉ AUTOMATIQUE — début. Ne rien écrire ici. -->"
FIN = "<!-- RELEVÉ AUTOMATIQUE — fin -->"

# Dossiers qu'on ne balaie pas : bruit de machine, jamais cherché à la main.
IGNORES = {"__pycache__", ".git", ".claude", "node_modules", ".pytest_cache"}


def poste_ecrivain():
    """La clé du seul poste qui écrit la carte : le poste qui mène (le Serveur local s'il y en a un, sinon le poste du
    Répondant, sinon le premier poste du profil). STRUCTURE_POSTE ne sert qu'aux essais."""
    essai = (os.environ.get("STRUCTURE_POSTE") or "").strip().lower()
    return essai or poste_local.poste_qui_mene()


POSTE_ECRIVAIN = poste_ecrivain()


def racine_canonique():
    """La racine du relevé : le dossier partagé, tel que ce poste le voit (le parent de Equipe_IA) ; None s'il ne se lit
    pas."""
    return GENERAL if os.path.isdir(GENERAL) else None


def poids_lisible(octets):
    for unite, seuil in (("Go", 1024 ** 3), ("Mo", 1024 ** 2), ("Ko", 1024)):
        if octets >= seuil:
            return "%.1f %s" % (octets / seuil, unite)
    return "%d o" % octets


def peser(chemin):
    """Compte les fichiers et le poids d'une arborescence. Tolère l'illisible.

    ⚠️ Les fichiers « en ligne seulement » de OneDrive lèvent un OSError à la lecture quand OneDrive ne tourne pas
    — voir § OneDrive du CLAUDE.md. On les compte quand même : leur existence est réelle, seul leur contenu est
    absent.
    """
    n, poids = 0, 0
    for dossier, sous, fichiers in os.walk(chemin):
        sous[:] = [s for s in sous if s not in IGNORES]
        for f in fichiers:
            n += 1
            try:
                poids += os.path.getsize(os.path.join(dossier, f))
            except OSError:
                pass
    return n, poids


def dernier_ecrit(chemin):
    """La date de la pièce la plus récente de l'arborescence."""
    recent = 0
    for dossier, sous, fichiers in os.walk(chemin):
        sous[:] = [s for s in sous if s not in IGNORES]
        for f in fichiers:
            try:
                recent = max(recent, os.path.getmtime(os.path.join(dossier, f)))
            except OSError:
                pass
    if not recent:
        return "—"
    return datetime.date.fromtimestamp(recent).isoformat()


def relever(racine, canonique=True):
    """Le relevé du dossier partagé, lu depuis `racine` : niveau 1, puis niveau 2 pour les grosses zones.

    `canonique` : vrai sur le poste qui tient la carte (le seul qui l'écrit) ; faux pour la vue de CE poste, montrée à
    l'écran par `voir` sur un autre poste — et jamais écrite.
    """
    lignes = [
        DEBUT,
        "",
        "## Relevé automatique",
        "",
        "> Régénéré par `scripts/structure.py` le **%s**. **Ne rien écrire dans"
        % datetime.date.today().isoformat(),
        "> ce bloc** : il est réécrit en entier à chaque passage. Ce qui doit",
        "> durer va dans le texte autour.",
        ">",
    ]
    if canonique:
        lignes += [
            "> **Racine : le dossier partagé.** Tous les chemins ci-dessous en partent, quel que soit le poste",
            "> qui lit ce fichier : chacun les lit depuis sa propre racine du dossier partagé. Une seule source :",
            "> le relevé n'est écrit que d'un poste (le Serveur local, sinon le poste du Répondant).",
        ]
    else:
        lignes += ["> ⚠️ Vue de CE poste : ce n'est PAS la carte écrite dans STRUCTURE.md (le poste « %s » l'écrit)."
                   % (POSTE_ECRIVAIN or "?")]
    lignes.append("")

    entrees = sorted(os.listdir(racine), key=lambda s: s.lower())
    dossiers = [e for e in entrees
                if os.path.isdir(os.path.join(racine, e)) and e not in IGNORES]
    fichiers = [e for e in entrees if os.path.isfile(os.path.join(racine, e))]

    total_n = total_p = 0
    rangs = []
    for d in dossiers:
        chemin = os.path.join(racine, d)
        n, p = peser(chemin)
        total_n += n
        total_p += p
        rangs.append((d, n, p, dernier_ecrit(chemin)))

    lignes += [
        "**Les zones du dossier partagé** — %d dossier(s), %d fichier(s), %s."
        % (len(dossiers), total_n, poids_lisible(total_p)),
        "",
        "| Zone | Fichiers | Poids | Dernière pièce |",
        "|---|---:|---:|---|",
    ]
    for d, n, p, quand in sorted(rangs, key=lambda r: -r[1]):
        lignes.append("| `%s\\` | %d | %s | %s |" % (d, n, poids_lisible(p), quand))

    if fichiers:
        lignes += ["", "**Les fichiers posés à la racine du dossier partagé**", "",
                   "| Fichier | Poids |", "|---|---:|"]
        for f in fichiers:
            try:
                p = os.path.getsize(os.path.join(racine, f))
            except OSError:
                p = 0
            lignes.append("| `%s` | %s |" % (f, poids_lisible(p)))

    # Deuxième niveau, pour les seules zones qui le méritent.
    for d, n, _p, _q in sorted(rangs, key=lambda r: -r[1]):
        if n < 40:
            continue
        chemin = os.path.join(racine, d)
        try:
            sous = sorted([s for s in os.listdir(chemin)
                           if os.path.isdir(os.path.join(chemin, s))
                           and s not in IGNORES], key=lambda s: s.lower())
        except OSError:
            continue
        if not sous:
            continue
        lignes += ["", "**`%s\\` — %d sous-dossier(s)**" % (d, len(sous)), "",
                   "| Sous-dossier | Fichiers |", "|---|---:|"]
        for s in sous:
            sn, _sp = peser(os.path.join(chemin, s))
            lignes.append("| `%s` | %d |" % (s, sn))

    lignes += ["", FIN]
    return "\n".join(lignes)


def _session():
    return poste_local.session()


def cmd_voir(a):
    racine = racine_canonique()
    if racine is None:
        sys.exit("dossier partagé illisible : %s" % GENERAL)
    print(relever(racine, canonique=bool(POSTE_ECRIVAIN) and _session() == POSTE_ECRIVAIN))


def cmd_ecrire(a):
    racine = racine_canonique()
    # Un seul poste écrit la carte : le poste qui mène.
    if racine is None or not POSTE_ECRIVAIN or _session() != POSTE_ECRIVAIN:
        # Une seule source de vérité : ni erreur ni échec — /matin et /quitte continuent, rien n'est écrit.
        print("  STRUCTURE.md — non écrit : la carte ne s'écrit que du poste « %s » (le poste qui mène : le Serveur "
              "local s'il y en a un, sinon le poste du Répondant), une seule source de vérité. Rien à faire sur ce poste."
              % (POSTE_ECRIVAIN or "?"))
        return
    bloc = relever(racine)
    premiere_fois = not os.path.isfile(FICHIER)
    if premiere_fois and not os.path.isfile(MODELE):
        # Ni la carte ni son modèle : rien n'est créé, et ce n'est pas un échec (/matin et /quitte continuent).
        print("  STRUCTURE.md — non écrit : la carte n'existe pas encore, et son modèle (%s) non plus. Poser la carte à "
              "la main, puis relancer : le script ne rédige que le relevé." % MODELE)
        return
    # La première fois, la carte part du modèle de la trousse : le texte des zones se complète ensuite à la main.
    with io.open(MODELE if premiere_fois else FICHIER, encoding="utf-8-sig") as fh:
        texte = fh.read()
    if DEBUT in texte and FIN in texte:
        debut = texte.index(DEBUT)
        fin = texte.index(FIN) + len(FIN)
        neuf = texte[:debut] + bloc + texte[fin:]
        geste = "bloc remplacé"
    else:
        sep = "" if texte.endswith("\n") else "\n"
        neuf = texte + sep + "\n---\n\n" + bloc + "\n"
        geste = "bloc ajouté en fin de fichier"
    if premiere_fois:
        geste = "carte posée d'après le modèle de la trousse ; le texte des zones se complète à la main"
    # ⚠️ Jamais de BOM : Windows PowerShell en ajoute un et casse les frontmatter.
    with io.open(FICHIER, "w", encoding="utf-8", newline="") as fh:
        fh.write(neuf)
    print("  %s — %s." % (FICHIER, geste))


def main():
    p = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("voir", help="le relevé à l'écran").set_defaults(fn=cmd_voir)
    s.add_parser("ecrire", help="régénérer le bloc (du poste qui tient la carte seulement)").set_defaults(fn=cmd_ecrire)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
