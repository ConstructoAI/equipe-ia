# -*- coding: utf-8 -*-
"""Regénère `Gabarits_demandes_de_prix.md` — le catalogue : un gabarit de courriel par volet.

Le .md est ÉCRASÉ à chaque passage : ne rien y écrire à la main, ce serait perdu. Corriger la
source, puis relancer.

Sources de vérité :
  - `Generateurdemandesdeprix.html`, tableau `VOLETS` — volets, contacts, courriels, ce que
    couvre chaque volet (`couvre`, qui entre dans la phrase du courriel court) et ses notes
    (pour nous : elles ne partent pas) ;
  - le profil de l'entreprise (`profil_entreprise.json`) — les signatures, une par rôle,
    bâties comme dans `demande_soumission.py`.

    python scripts/gabarits_demandes_prix.py

Il tourne de n'importe quel poste : il ne lit que le générateur et le profil.
"""
import os
import re
import sys

# Les signatures viennent du profil, par demande_soumission : une seule source pour les trois
# scripts de demandes de prix.
#
# NE PAS envelopper sys.stdout ici. demande_soumission le fait a l'import, et deux TextIOWrapper
# sur le meme tampon se battent : le premier, plus reference par personne, se fait ramasser et
# FERME le tampon sous les pieds du second.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import demande_soumission as ds  # noqa: E402
import entreprise  # noqa: E402

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "Generateurdemandesdeprix.html")
DEST = os.path.join(BASE, "Gabarits_demandes_de_prix.md")

# Écarts entre les sources, relevés à la main : le volet -> l'avertissement à montrer sous son
# adresse (« Deux adresses existent pour ce contact : confirmer avant d'envoyer. »). À vider quand
# ils sont tranchés.
ECART = {}


def lire_signatures():
    """Les signatures TEXTE, par rôle, bâties du profil de l'entreprise.

    Une seule source, la même que `demande_soumission.py` et `gabarits_projet.py` : ce script
    n'en garde aucune copie. Sans aucune signature (le profil ne nomme personne), il s'arrête :
    un catalogue sans signataire ne sert à rien.
    """
    out = ds.lire_signatures()
    if not out:
        raise SystemExit("aucune signature : le profil de l'entreprise n'est pas rempli (« a_remplir » : "
                         "INSTALLER.md, étape 2), ou il ne nomme personne (profil_entreprise.json, « personnes »)")
    return out


def lire_volets():
    """Extrait le tableau `VOLETS` du générateur HTML."""
    t = open(SRC, encoding='utf-8', errors='replace').read()
    i = t.index('const VOLETS')
    bloc = t[t.index('[', i):t.index('];', i) + 1]
    out = []
    for e in re.findall(r'\{(.*?)\}', bloc, re.S):
        d = {}
        for k in ('volet', 'prenom', 'entreprise', 'courriel', 'notes', 'couvre'):
            m = re.search(k + r'\s*:\s*"([^"]*)"', e, re.S)
            d[k] = (m.group(1) if m else '').strip()
        out.append(d)
    if not out:
        raise SystemExit("aucun volet extrait de " + SRC)
    return out


def construire(volets):
    L = []
    w = L.append
    w("# Demandes de prix — un gabarit par fournisseur")
    w("")
    n = len(volets)
    w(f"Un courriel **individuel par corps de métier**. {n} volets au catalogue,")
    w("chacun avec sa formule d'appel, ce qu'il couvre et son adresse — parce qu'un")
    w(f"gabarit unique envoyé à {n} personnes ne pose jamais la bonne question.")
    w("")
    w("> ⚠️ **Ce fichier est REGÉNÉRÉ en entier** par")
    w("> `python scripts/gabarits_demandes_prix.py`. Ne rien y écrire à la main : ce")
    w("> serait perdu au passage suivant. Les sources sont")
    w("> `Generateurdemandesdeprix.html` (tableau `VOLETS`) et le profil de l'entreprise")
    w("> (`profil_entreprise.json`) ; corriger là, puis regénérer — sinon les deux divergent.")
    w("")
    w("---")
    w("")
    w("## Le geste, du début à la fin")
    w("")
    w("1. **Demander pour quel projet.** Toujours — jamais deviner, même si un seul")
    w("   chantier est actif.")
    w("2. **Ouvrir `Dossier Clients\\<NNN. Projet>\\01. Plans`** et présenter le contenu")
    w("   en **liste numérotée**, avec la taille de chaque fichier. C'est la personne du")
    w("   poste qui désigne les numéros à joindre.")
    w("3. **Vérifier qu'OneDrive tourne** (`Get-Process OneDrive`) : les plans sont des")
    w("   espaces réservés « en ligne seulement » et ne s'ouvrent pas sans lui.")
    w("4. **Préparer le brouillon** avec les pièces jointes en **chemin absolu** —")
    w("   `Attachments.Add` refuse le relatif.")
    w("5. **Montrer le brouillon. La personne dont c'est la boîte clique « Envoyer ».**")
    w("   Règle 1 du `CLAUDE.md`, sans exception.")
    w("")
    w("⚠️ Si le dossier `01. Plans` du projet visé est vide, le dire au lieu d'envoyer une")
    w("demande de prix sans plan.")
    w("")
    w("---")
    w("")
    w("## Signature")
    w("")
    sigs = lire_signatures()
    w("Les gabarits ci-dessous portent `{{SIGNATURE}}`, remplacé par la signature du")
    w("**signataire choisi**. %d signataires au catalogue, bâtis du profil de l'entreprise :"
      % len(sigs))
    w("")
    # L'ordre de SIGNATAIRES (demande_soumission.py), pas l'alphabet : le catalogue montre
    # les signataires dans l'ordre où le menu les propose.
    for cle in sigs:
        w("**`%s`** (%s)" % (cle, entreprise.LIBELLES.get(cle, cle)))
        w("")
        w("```")
        w(sigs[cle])
        w("```")
        w("")
    w("⚠️ Pour corriger des coordonnées, **un seul endroit** : le profil de l'entreprise")
    w("(`profil_entreprise.json`, « personnes »). Ce script les y lit, comme")
    w("`demande_soumission.py` et `gabarits_projet.py`. Penser aussi à la signature HTML")
    w("jumelle de `profiles/signature_<nom>.html`, s'il y en a une : celle qu'Outlook pose")
    w("sur le brouillon.")
    w("")
    w("⚠️ **Le défaut est le Dirigeant** (`%s`). Un poste ne sert que ses propres boîtes"
      % ds.SIGNATAIRE_DEFAUT)
    w("Outlook : un brouillon bâti sur un poste qui ne sert pas la boîte du signataire")
    w("partirait de la boîte du poste, sous le nom d'un autre. Prendre la signature de la")
    w("personne dont c'est la boîte (`gabarits_projet.py <NNN> --signature <rôle>`).")
    w("")
    w("---")
    w("")
    w("## Ce qui ne change jamais")
    w("")
    w("**Objet** — l'identifiant du projet le rend retrouvable deux ans plus tard :")
    w("")
    w("```")
    w("Demande de prix — [Projet] — [VOLET]")
    w("```")
    w("")
    w("C'est l'objet du module Demandes de prix d'EG : le suivi des réponses en dépend.")
    w("")
    w("**Le courriel court** : 40 mots au plus, la signature à part ; le même texte que")
    w("le générateur, `Gabaritcourriel.md` et le module Demandes de prix d'EG.")
    w("**Les crochets à remplir** dans chaque gabarit : `[Projet]`, `[le chantier, en")
    w("quelques mots]` (avec sa préposition, comme le dit EG : « à Ville », « au 123")
    w("rue Exemple, à Ville ») et `[le mois]` (le début des travaux, au mois : « avril")
    w("2027 », jamais au jour). Les lire dans le dossier de projet — **jamais les")
    w("deviner** (règle 4).")
    w("")
    w("---")
    w("")

    for n, d in enumerate(volets, 1):
        titre = d['volet'] + (" — " + d['entreprise'] if d['entreprise'] else "")
        w("## %d. %s" % (n, titre))
        w("")
        if d['courriel']:
            w("**À :** `%s`" % d['courriel'])
        else:
            w("**À :** *à compléter* — aucune adresse au générateur : ce volet ne part chez personne.")
        if d['volet'] in ECART:
            w("")
            w("⚠️ " + ECART[d['volet']])
        w("")
        w("**Objet :** `Demande de prix — [Projet] — %s`" % d['volet'])
        w("")
        w("```")
        w("Bonjour%s," % ((" " + d['prenom']) if d['prenom'] else ""))
        w("")
        # Le courriel court, mot pour mot : la phrase porte le travail (`couvre`
        # du volet), le lieu et le début ; les notes n'y entrent pas : elles
        # restent à côté, pour nous.
        w("Pouvez-vous nous donner votre prix pour %s [le chantier, en quelques mots] ? "
          "Le plan est joint. Début des travaux vers [le mois] ; votre prix en PDF joint, svp."
          % (d.get('couvre') or "le volet " + d['volet']))
        w("")
        w("Merci.")
        w("")
        w("{{SIGNATURE}}")
        w("```")
        w("")
        if d['notes']:
            w("*Pour nous (n'entre pas dans le courriel) :* %s" % d['notes'])
            w("")
        if not d['prenom']:
            w("⚠️ Aucun prénom connu pour ce contact — l'appel est « Bonjour, » tout court.")
            w("Si une réponse arrive signée, noter le prénom dans la fiche du fournisseur")
            w("(la base, `fournisseurs_base.py`) et dans le tableau `VOLETS` du générateur.")
            w("")
        w("---")
        w("")

    sans = [d['volet'] for d in volets if not d['courriel']]
    w("## Volets sans adresse")
    w("")
    if sans:
        w("Au générateur, **%d volet(s) sans adresse** : %s. Un volet sans adresse ne part"
          % (len(sans), ", ".join(sans)))
        w("chez personne : `demande_soumission.py` le saute, et le dit.")
    else:
        w("Aucun : chaque volet du générateur a son adresse.")
    w("")
    w("Un contact ne s'invente pas : **une facture donne un fournisseur, pas la bonne")
    w("personne à qui écrire**. Le contact se confirme, puis s'inscrit d'abord dans la fiche")
    w("du fournisseur (la base), ensuite dans le tableau `VOLETS` du générateur.")
    w("")
    w("---")
    w("")
    w("## Pièges connus")
    w("")
    w("- **Une adresse qui diffère entre le générateur et la fiche du fournisseur** ne se")
    w("  tranche pas à l'aveugle : confirmer avant d'envoyer, puis corriger les deux.")
    w("- **`Attachments.Add` exige un chemin absolu**, sinon « Ce chemin d'accès")
    w("  n'existe pas ».")
    w("- **Ne pas réécrire `.Body` plusieurs fois** : le message est en HTML et chaque")
    w("  réécriture en texte brut double les interlignes. Poser le corps d'un seul jet.")
    w("- **`01. Plans` ne contient pas que des plans** : un addenda d'ingénierie, une")
    w("  attestation, un permis de puits peuvent s'y trouver. Envoyer tous les fichiers à")
    w("  tout le monde, c'est du bruit.")
    w("- **Les soumissions reçues se rangent** sous")
    w("  `02. Soumissions fournisseurs`, dans la section du corps de métier.")
    w("")
    return L


def main():
    volets = lire_volets()
    L = construire(volets)
    open(DEST, 'w', encoding='utf-8', newline='').write("\n".join(L))
    sans_prenom = [d['volet'] for d in volets if not d['prenom']]
    print("écrit   : %s" % DEST)
    print("volets  : %d" % len(volets))
    if sans_prenom:
        print("sans prénom : %s" % ", ".join(sans_prenom))


if __name__ == "__main__":
    main()
