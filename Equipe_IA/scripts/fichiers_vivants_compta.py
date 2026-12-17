# -*- coding: utf-8 -*-
r"""fichiers_vivants_compta.py — le fichier vivant de la comptabilité, tiré de la base et d'elle seule.

    python scripts/fichiers_vivants_compta.py            # aperçu : ce qui serait écrit
    python scripts/fichiers_vivants_compta.py --ecrire   # écrit ce qui a changé

  écrit dans `Equipe_IA\Fichiers vivants comptables\` :
    Factures Fournisseurs.md   tiré de la base (la page Comptabilité d'Entrepreneur Général, /comptabilite/),
                               qui fait foi — par chantier, à vérifier, par fournisseur, le détail, chaque pièce
                               avec son lien OneDrive

  - UN SEUL ÉCRIVAIN : l'Éric du poste qui mène (le Serveur local, sinon le poste du Répondant). Il le refait à
    chacune de ses veilles et à sa passation, et `compta_base.py inscrire --ecrire` le refait de lui-même sur ce
    poste-là seulement. Ailleurs, on ne le lance pas : la base montre la facture aussitôt, le fichier
    suit. Sans jeton, le script le dit et rend la main (code 0).
  - Son texte ne dépend QUE de la base — aucune heure de relevé —, et un fichier inchangé n'est jamais réécrit : un
    second passage ne change rien, et OneDrive n'a rien à départager.
  - Ne jamais nommer ce dossier `Equipe_IA\Comptabilité` (CLAUDE.md).
  - Rien ne s'écrit si la base rend zéro facture, ni si l'adresse n'est pas celle du service en ligne (un serveur
    d'essai n'écrit jamais dans OneDrive).
  - Jamais d'heures d'employé ici : elles restent au poste de la Comptabilité.
  - `--base` est accepté, sans effet (des commandes plus anciennes le passent).
"""
import argparse
import datetime
import os
import sys
import unicodedata
from collections import defaultdict

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
# Rien de compilé dans scripts\__pycache__, qui est dans le dossier partagé.
sys.dont_write_bytecode = True
import entreprise  # noqa: E402  (le profil de l'entreprise : son nom, l'adresse du logiciel)

CONFIANCE_OK = {"sur", "sûr"}
SORTIE_BASE_NOM = "Fichiers vivants comptables"  # ⚠️ jamais « Comptabilité » (CLAUDE.md)
VERIFIE_OUI = ("oui", "o", "x", "1", "vrai")


# ------------------------------------------------------------------ outils
def cellule(texte, largeur=60):
    t = " ".join(str(texte or "").split()).replace("|", "/")
    return t if len(t) <= largeur else t[:largeur - 1] + "…"


def sans_accents(s):
    s = unicodedata.normalize("NFD", str(s or ""))
    return "".join(c for c in s if not unicodedata.combining(c)).lower().strip()


def sortie_base():
    """Equipe_IA\\Fichiers vivants comptables — dans le dossier partagé, commun à tous les postes."""
    return os.path.join(os.path.dirname(ICI), SORTIE_BASE_NOM)


def entete_base(titre, source):
    """L'en-tête du fichier. ⚠️ Aucune heure de relevé : le texte ne dépend que de la
    base, des pièces et du profil de l'entreprise (le même sur tous les postes), et deux
    postes partis du même état écrivent le même fichier.
    """
    return ("# %s\n\n"
            "> **Fichier vivant de la comptabilité** — la base de données de %s\n"
            "> fait foi : %s/comptabilite/. Régénéré tout seul,\n"
            "> sur tout poste qui a le jeton, à `/matin`, à `/quitte` et après chaque facture\n"
            "> inscrite par `compta_base.py inscrire`, par\n"
            "> `scripts/fichiers_vivants_compta.py --ecrire`. Ne rien y écrire à la main.\n"
            "> Source : %s. Les liens ouvrent la pièce dans OneDrive.\n\n"
            % (titre, entreprise.NOM, entreprise.SITE, source))


def argent_dec(d):
    """Un montant (Decimal) à la française — une espace entre les milliers, une virgule, deux décimales : « 0,00 $ »."""
    return "{:,.2f}".format(d).replace(",", " ").replace(".", ",") + " $"


# -------------------------------------------------- Factures Fournisseurs.md
def factures_fournisseurs_base(factures, base):
    """Factures Fournisseurs.md depuis les factures en service de la base : les montants
    en Decimal (chaînes « 1234.56 » du serveur), chaque pièce avec son lien OneDrive.
    """
    from decimal import Decimal

    def total(f):
        return Decimal(f["total"]) if f.get("total") not in (None, "") else None

    def douteuse(f):
        return sans_accents(f.get("confiance")) not in CONFIANCE_OK or total(f) is None

    def piece(f):
        return "[PDF](%s)" % base.lien_sharepoint(f["chemin"]) if f.get("chemin") else "—"

    par_chantier = defaultdict(list)
    par_fournisseur = defaultdict(lambda: [0, Decimal(0)])
    for f in factures:
        par_chantier[(f.get("chantier") or "").strip() or "(sans chantier)"].append(f)
        g = par_fournisseur[(f.get("fournisseur") or "").strip() or "(sans nom)"]
        g[0] += 1
        g[1] += total(f) or Decimal(0)
    somme = sum((total(f) or Decimal(0) for f in factures), Decimal(0))
    derniere = max((f.get("maj") or "" for f in factures), default="")
    quand = ""
    if derniere:
        try:
            d = datetime.datetime.fromisoformat(derniere.replace("Z", "+00:00")).astimezone()
            quand = " Dernière modification dans la base : %s." % d.strftime("%Y-%m-%d à %H h %M")
        except ValueError:
            pass

    out = [entete_base("Factures fournisseurs", "la base en ligne, factures en service")]
    out.append("**%d factures en service, %s.**%s\n" % (len(factures), argent_dec(somme), quand))

    out.append("## Par chantier\n")
    out.append("| Chantier | Pièces | Total | Vérifiées par la Comptabilité | À vérifier |")
    out.append("|---|---:|---:|---:|---:|")
    cle_ch = lambda c: (-sum((total(f) or Decimal(0) for f in par_chantier[c]), Decimal(0)), c)  # noqa: E731
    for chantier in sorted(par_chantier, key=cle_ch):
        rangs = par_chantier[chantier]
        out.append("| %s | %d | %s | %d | %d |" % (
            cellule(chantier, 40), len(rangs), argent_dec(sum((total(f) or Decimal(0) for f in rangs), Decimal(0))),
            sum(1 for f in rangs if sans_accents(f.get("verifie")) in VERIFIE_OUI),
            sum(1 for f in rangs if douteuse(f))))
    out.append("")

    out.append("## À vérifier, à répartir ou sans montant\n")
    a_voir = sorted((f for f in factures if douteuse(f)), key=lambda f: (f.get("date") or "", f.get("cle") or ""))
    if a_voir:
        out.append("| Date | Fournisseur | Numéro | Chantier | Total | Fiabilité | Note | Pièce |")
        out.append("|---|---|---|---|---:|---|---|---|")
        for f in a_voir:
            t = total(f)
            out.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
                f.get("date") or "", cellule(f.get("fournisseur"), 30), cellule(f.get("numero"), 16),
                cellule(f.get("chantier"), 22), argent_dec(t) if t is not None else "**vide**",
                cellule(f.get("confiance"), 14), cellule(f.get("note"), 70), piece(f)))
    else:
        out.append("_Rien — toutes les factures sont sûres et chiffrées._")
    out.append("")

    out.append("## Par fournisseur\n")
    out.append("| Fournisseur | Pièces | Total |")
    out.append("|---|---:|---:|")
    for fournisseur, (n, s) in sorted(par_fournisseur.items(), key=lambda kv: (-kv[1][1], kv[0])):
        out.append("| %s | %d | %s |" % (cellule(fournisseur, 50), n, argent_dec(s)))
    out.append("")

    out.append("## Détail par chantier\n")
    for chantier in sorted(par_chantier):
        out.append("### %s\n" % chantier)
        out.append("| Date | Fournisseur | Numéro | Section | Total | Vérifiée | Extra | Pièce |")
        out.append("|---|---|---|---|---:|---|---|---|")
        for f in sorted(par_chantier[chantier], key=lambda f: (f.get("date") or "", f.get("cle") or "")):
            t = total(f)
            out.append("| %s | %s | %s | %s | %s | %s | %s | %s |" % (
                f.get("date") or "", cellule(f.get("fournisseur"), 30), cellule(f.get("numero"), 16),
                cellule(f.get("section"), 6), argent_dec(t) if t is not None else "**vide**",
                cellule(f.get("verifie"), 6), cellule(f.get("extra"), 24), piece(f)))
        out.append("")
    return "\n".join(out), len(factures)


# ------------------------------------------------------------------ la base
class SansJeton(Exception):
    """Ce poste n'a pas de jeton utilisable : il n'écrit rien, et ce n'est pas un échec."""


def module_base():
    """Le module compta_base, importé sans écrire de bytecode dans OneDrive."""
    avant = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        import compta_base
    finally:
        sys.dont_write_bytecode = avant
    return compta_base


def produire_base():
    """[(nom, texte, compte)] du fichier. Lève SansJeton sans jeton, et refuse (RuntimeError) un
    serveur d'essai ou une base vide. Rien d'autre n'est lu que la base.
    """
    B = module_base()
    url, _ = B.adresse(None)
    if url != B.SITE:
        raise RuntimeError("adresse %s : ce n'est pas le service en ligne — un serveur d'essai "
                           "n'écrit jamais dans OneDrive" % url)
    try:
        jeton, _ = B.jeton()
    except B.Arret as e:
        raise SansJeton(str(e)) from None
    try:
        factures, _ = B.factures_de_la_base(url, jeton)
    except B.Arret as e:
        raise RuntimeError(str(e)) from None
    factures = [f for f in factures if isinstance(f, dict)]
    if not factures:
        raise RuntimeError("la base rend zéro facture — rien n'est écrit, pour ne pas vider les fichiers")
    return [("Factures Fournisseurs.md",) + factures_fournisseurs_base(factures, B)]


def ecrire_si_change(chemin, texte):
    """Écrit `texte` (UTF-8, fins de ligne LF) s'il diffère du fichier : True s'il a écrit.
    Écrit à côté puis met en place d'un coup — OneDrive ne voit jamais un fichier à moitié écrit.
    """
    texte = texte.rstrip() + "\n"
    try:
        with open(chemin, encoding="utf-8", newline="") as f:
            if f.read() == texte:
                return False
    except OSError:
        pass
    provisoire = "%s.%d.provisoire" % (chemin, os.getpid())
    with open(provisoire, "w", encoding="utf-8", newline="\n") as f:
        f.write(texte)
    os.replace(provisoire, chemin)
    return True


def ecrire_depuis_la_base():
    """Écrit ce qui a changé : [(nom, « mis à jour » | « inchangé »)]. Pour `compta_base.py
    inscrire`, qui l'appelle après chaque facture écrite.
    """
    produits = produire_base()
    os.makedirs(sortie_base(), exist_ok=True)
    return [(nom, "mis à jour" if ecrire_si_change(os.path.join(sortie_base(), nom), texte) else "inchangé")
            for nom, texte, _ in produits]


def main_base(ecrire):
    try:
        produits = produire_base()
    except SansJeton as e:
        print("SAUTÉ — ce poste n'a pas de jeton utilisable : %s" % e)
        print("Le jeton d'Eve vit dans acces_base.env : python scripts/acces_base.py --verifier")
        return 0
    except RuntimeError as e:
        print("ÉCHEC — %s" % e)
        return 1
    dossier = sortie_base()
    for nom, texte, compte in produits:
        chemin = os.path.join(dossier, nom)
        if ecrire:
            os.makedirs(dossier, exist_ok=True)
            etat = "mis à jour" if ecrire_si_change(chemin, texte) else "inchangé"
        else:
            try:
                with open(chemin, encoding="utf-8", newline="") as f:
                    etat = "inchangé" if f.read() == texte.rstrip() + "\n" else "serait mis à jour"
            except OSError:
                etat = "serait créé"
        print("%-26s %4d élément(s) — %s" % (nom, compte, etat))
    print("\nDossier : %s" % dossier)
    if not ecrire:
        print("Rien n'a été écrit. Relancer avec --ecrire.")
    return 0


# -------------------------------------------------------------- commande
def main():
    if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    a = argparse.ArgumentParser(description="Fichier vivant de la comptabilité, tiré de la base et d'elle seule")
    a.add_argument("--ecrire", action="store_true", help="écrire le fichier")
    a.add_argument("--base", action="store_true", help="sans effet : la base est la seule source (gardé pour les "
                                                      "appels existants)")
    args = a.parse_args()
    return main_base(args.ecrire)


if __name__ == "__main__":
    sys.exit(main())
