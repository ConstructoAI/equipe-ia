# -*- coding: utf-8 -*-
"""Écrit `Gabarits_demandes_de_prix.txt` dans le `03. Soumission Client` d'un chantier.

Les courriels COMPLETS, un par corps de métier, déjà remplis avec le vrai projet, le lieu, le
début et la signature (le courriel court : aucune note n'y entre). On l'ouvre dans le Bloc-notes,
on corrige n'importe quel mot, et `demande_soumission.py` fabrique les brouillons Outlook **à
partir de ce fichier-là**. Ce qu'on a relu est ce qui part : aucune couche cachée.

CRÉÉ UNE FOIS, JAMAIS ÉCRASÉ — même règle que `notes_fournisseurs`. Dès qu'un humain a écrit
dedans, le script ne le touche plus. Pour repartir du neuf : `--forcer`, qui met l'ancien de côté
sous `.avant-AAAAMMJJ-HHMM` au lieu de le perdre.

POURQUOI UN .txt ET PAS UN .md. On l'ouvre d'un double-clic. Sous Windows, `.md` n'a pas de
programme par défaut et ouvre une boîte « Comment voulez-vous ouvrir ce fichier ? » ; `.txt`
tombe dans le Bloc-notes.

NE PAS CONFONDRE avec le `Gabarits_demandes_de_prix.md` du central : celui-là est le catalogue de
doctrine, régénéré par `gabarits_demandes_prix.py`, qu'on ne modifie pas. Celui-ci vit dans un
dossier de chantier, et c'est lui qu'on corrige.

    python scripts/gabarits_projet.py                  # choisit le projet dans une liste
    python scripts/gabarits_projet.py 101              # par numéro ou par bout de nom
    python scripts/gabarits_projet.py 101 --forcer     # remplace, ancien mis de côté
    python scripts/gabarits_projet.py 101 --signature repondant

Le gabarit 999 est refusé : on n'écrit pas dans le moule.

QUI SIGNE. Par défaut le Dirigeant. `--signature <rôle>` (dirigeant, repondant, chantier,
comptabilite) met la signature de la personne qui tient ce rôle dans tous les courriels, et
l'en-tête du fichier le dit en clair. Les signatures se bâtissent du profil de l'entreprise
(`profil_entreprise.json`), comme dans `demande_soumission.py` : prénom, nom, titre, nom de
l'entreprise, téléphone, courriel. Sans `--signature`, et s'il y a plus d'un signataire, le
script demande qui signe.

L'objet de chaque courriel : « Demande de prix — <projet> — <volet> », celui du module Demandes de
prix d'EG. Le lieu et le début des travaux se tapent au lancement (le courriel court) ; un courriel
de plus de 40 mots, la signature à part, est marqué dans le .txt, et le choix 4 s'arrêtera dessus.
"""
import os
import re
import sys
import time

# Tout vient de demande_soumission : les volets, la fiche du chantier, les notes, le squelette, la
# signature, la substitution des crochets.
#
# NE PAS envelopper sys.stdout ici. demande_soumission le fait a l'import, et deux TextIOWrapper
# sur le meme tampon se battent : le premier, plus reference par personne, se fait ramasser et
# FERME le tampon sous les pieds du second. Son emballage nous sert : l'import seul suffit.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import demande_soumission as ds  # noqa: E402

NOM = "Gabarits_demandes_de_prix.txt"
BARRE = "#" * 78
TIRETS = "-" * 78

# Les clés d'en-tête que le lecteur comprend.
CLES = ("VOLET", "FOURNISSEUR", "A", "OBJET", "SAUTER")


def projets():
    """Les dossiers de chantier, dans l'ordre de leur numéro.

    Délègue à `ds.chantiers()`, qui écarte la plage 900-999 réservée aux gabarits — le filtre
    vit là, à un seul endroit pour les trois scripts, et non recopié dans chaque menu. Voir le
    commentaire de `NUMERO_RESERVE_MIN` dans demande_soumission.py.
    """
    return ds.chantiers()


def vises_par(filtre, dossiers):
    """Les dossiers que `filtre` désigne : numéro de préfixe, ou bout de nom.

    Une seule règle, appelée et par la sélection et par le refus, pour que les deux ne
    puissent pas diverger.
    """
    f = filtre.strip()
    # Un filtre NUMERIQUE vise le prefixe du dossier, pas son nom : lettres() depouille « 101 » de
    # ses chiffres et rend une chaine VIDE, qui est contenue dans TOUT — chaque dossier
    # correspondrait.
    if f.isdigit():
        return [d for d in dossiers if d.startswith(f.zfill(3) + ".")]
    return [d for d in dossiers if ds.lettres(f) in ds.lettres(d)]


def choisir_projet(filtre):
    """Rend le nom du dossier de chantier. `filtre` = numéro ou bout de nom."""
    tous = projets()
    if filtre:
        vises = vises_par(filtre, tous)
        # Un filtre qui ne désigne QUE des gabarits est refusé en le NOMMANT : « aucun chantier ne
        # correspond » ferait croire à une faute de frappe, alors que le dossier existe et qu'il
        # est interdit d'y écrire. Le cas arrive pour de vrai : Emails_Fournisseurs.bat passe ici
        # le nom complet du dossier d'où il est lancé, donc « 999. Client (Adresse, Ville) » quand
        # on le lance depuis le moule. Taper « 999 » à la main ne passe pas outre non plus — ce
        # script ÉCRIT dans le dossier choisi, et la seule façon sûre de ne jamais écrire dans le
        # moule est de n'avoir aucune porte de sortie. Pour travailler le gabarit lui-même, on
        # l'ouvre à la main ; ce n'est pas le travail de ce script.
        bloques = vises_par(filtre, ds.chantiers(reserves=True))
        # On ne refuse que si rien de proposable ne correspond : un filtre comme « adresse », qui
        # vise aussi un dossier « (Adresse, Ville) » de la plage reservee, ne se fait pas refuser
        # pour rien.
        if bloques and not vises:
            raise SystemExit(
                "  « %s » désigne le dossier\n"
                "       %s\n"
                "  qui est le GABARIT recopié pour chaque nouveau client, pas un\n"
                "  chantier. Ce script y écrirait Gabarits_demandes_de_prix.txt et\n"
                "  tous les dossiers ouverts ensuite en hériteraient.\n"
                "  Relancez sans argument pour choisir un chantier dans la liste."
                % (filtre, ", ".join(bloques)))
        if len(vises) == 1:
            return vises[0]
        if not vises:
            raise SystemExit("aucun chantier ne correspond à « %s »" % filtre)
        print("  Plusieurs chantiers correspondent :")
        for d in vises:
            print("     %s" % d)
        raise SystemExit("précisez")
    ds.titre("Quel chantier ?")
    for i, d in enumerate(tous, 1):
        print("   %2d. %s" % (i, d))
    i = ds.choisir_numeros("Numéro du chantier", len(tous), permettre_tout=False)[0]
    return tous[i - 1]


def entete(projet, client, adresse, travaux, n, source_texte, notes_projet,
           signataire=ds.SIGNATAIRE_DEFAUT, notes_partent=False):
    """Le mode d'emploi, en tête du fichier. C'est ce qu'on lit en premier.
    `notes_partent` : le bloc du courriel porte [Notes spécifiques] (le courriel
    court, non) ; la ligne « Notes » ne dit jamais qu'une note part quand elle
    ne part pas."""
    if notes_partent:
        note_txt = ("notes du chantier pour %d volet(s)" % len(notes_projet) if notes_projet
                    else "aucune note de chantier — notes génériques du catalogue")
    else:
        note_txt = "aucune ne part (le courriel court)" + (
            " ; %d volet(s) en ont une au chantier, à relire" % len(notes_projet)
            if notes_projet else "")
    L = ["=" * 78,
         "  DEMANDES DE PRIX — %s" % projet,
         "=" * 78,
         "",
         "  CE FICHIER EST LE VÔTRE. Corrigez n'importe quel mot : c'est ce texte-ci",
         "  qui partira, pas un gabarit caché ailleurs.",
         "",
         "  Pour fabriquer les brouillons une fois vos corrections faites :",
         "  Emails_Fournisseurs.bat, choix 4. Rien ne s'envoie — les brouillons attendent",
         "  dans Outlook et c'est vous qui cliquez Envoyer.",
         "",
         "  CE QUI NE SE TOUCHE PAS :",
         "    - les lignes de dièses, qui séparent les courriels ;",
         "    - les lignes de tirets, qui séparent l'en-tête du message ;",
         "    - les étiquettes VOLET, FOURNISSEUR, A, OBJET, SAUTER en début de ligne.",
         "  Leur VALEUR, après les deux-points, se change librement.",
         "",
         "  POUR NE PAS ÉCRIRE À QUELQU'UN : mettez « SAUTER : oui » sur son courriel.",
         "  Inutile de supprimer le bloc.",
         "",
         "  POUR AJOUTER UN FOURNISSEUR QUI N'EN AVAIT PAS : écrivez son adresse sur",
         "  la ligne « A : », passez « SAUTER » à « non », et il sera proposé.",
         "",
         "  [Pièce jointe] EST LE SEUL CROCHET QUI RESTE. Il se remplit au moment de",
         "  fabriquer les brouillons, avec les plans que vous choisirez à ce moment-là.",
         "  Laissez-le tel quel.",
         "",
         "  Ce fichier n'est JAMAIS régénéré par-dessus vos corrections.",
         "",
         TIRETS,
         "  Projet   : %s" % projet,
         "  Client   : %s" % (client or "(vide)"),
         "  Adresse  : %s" % (adresse or "(vide)"),
         "  Travaux  : %s" % (travaux or "(vide)"),
         "  Courriels: %d" % n,
         "  Texte    : %s" % source_texte,
         "  Signature: %s" % signataire,
         "  Notes    : %s" % note_txt,
         "  Écrit le : %s" % time.strftime("%Y-%m-%d à %H h %M"),
         TIRETS,
         ""]
    return L


def construire(volets, projet, client, adresse, travaux, notes_projet, sig_texte,
               gab_objet, gab_corps, signataire=ds.SIGNATAIRE_DEFAUT, lieu="", debut=""):
    source_texte = "Gabaritcourriel.md" if gab_corps else "SECOURS (Gabaritcourriel.md illisible)"
    avec_notes = ds.notes_partent(gab_corps)
    L = entete(projet, client, adresse, travaux, len(volets), source_texte,
               notes_projet, signataire, avec_notes)
    w = L.append
    for n, d in enumerate(volets, 1):
        note = notes_projet.get(d['volet'], "")
        vals = ds.valeurs_courriel(d, projet, client, adresse, travaux, [],
                                   sig_texte, note, lieu, debut)
        # Le SEUL crochet qu'on laisse vivant : la liste des plans n'est pas encore
        # connue — on les choisit au moment de fabriquer les brouillons. On le
        # substitue PAR LUI-MEME, ce qui le laisse exactement ou le gabarit le
        # place (au milieu de la phrase du courriel court) et l'empeche de tomber
        # comme une ligne vide.
        vals["[Pièce jointe]"] = "[Pièce jointe]"
        # L'objet du module Demandes de prix d'EG : la meme regle que demande_soumission.py.
        sujet = ds.objet_courriel(gab_objet, vals)
        # appliquer() DIRECTEMENT, et non corps_courriel() : celui-la rebatit ses
        # propres valeurs et ecraserait le jeton [Pièce jointe]. Sans le .md, le
        # secours est le meme courriel court.
        corps = ds.appliquer(gab_corps or ds.CORPS_SECOURS, vals)

        w(BARRE)
        w("VOLET : %s" % d['volet'])
        w("FOURNISSEUR : %s" % (d['entreprise'] or d.get('prenom') or "(inconnu)"))
        w("A : %s" % d['courriel'])
        w("OBJET : %s" % sujet)
        w("SAUTER : %s" % ("oui" if not d['courriel'] else "non"))
        if not d['courriel']:
            w("; aucune adresse connue pour ce volet — écrivez-la sur la ligne A")
            w("; ci-dessus et passez SAUTER a non pour qu'il soit propose.")
        if not d.get('prenom'):
            w("; aucun prenom connu : l'appel est « Bonjour, » tout court.")
        if note and not avec_notes:
            w("; une note du chantier existe (notes_fournisseurs) : elle n'entre pas")
            w("; dans le courriel court. La relire avant d'envoyer, au besoin.")
        # Le compte du choix 4, ici d'avance : la signature a part, le plan joint
        # (« Le plan est joint. » compte).
        n_mots = ds.mots_sans_signature(ds.poser_piece_jointe(corps, ["plan.pdf"]))
        if n_mots > ds.MOTS_MAX:
            w("; %d mots : plus de %d (signature a part, le plan joint). A raccourcir ici," % (n_mots, ds.MOTS_MAX))
            w("; sinon le choix 4 s'arretera sans rien creer (--forcer : quand meme).")
        w(TIRETS)
        L.extend(corps.split("\n"))
        w("")
    w(BARRE)
    w("")
    w("  Fin. %d courriel(s)." % len(volets))
    w("")
    return L


def trop_longs(L):
    """[(volet, mots)] des courriels que construire() a marques de plus de 40 mots
    (« ; N mots : plus de 40 », avant les tirets de chaque volet)."""
    out, volet = [], None
    for ln in L:
        if ln.startswith("VOLET : "):
            volet = ln[len("VOLET : "):]
        m = re.match(r"; (\d+) mots : plus de ", ln)
        if m:
            out.append((volet, int(m.group(1))))
    return out


def main():
    # --signature <nom> consomme le mot qui le suit : on ecarte donc les deux de la liste des
    # arguments positionnels, sinon le nom du signataire serait pris pour un filtre de chantier.
    brut = sys.argv[1:]
    forcer = "--forcer" in brut
    signataire = ds.SIGNATAIRE_DEFAUT
    signataire_donne = False
    args = []
    saute = False
    for i, a in enumerate(brut):
        if saute:
            saute = False
            continue
        if a == "--signature":
            if i + 1 >= len(brut):
                raise SystemExit("--signature attend un role : %s" % ", ".join(ds.SIGNATAIRES))
            signataire = brut[i + 1]
            signataire_donne = True
            saute = True
        elif not a.startswith("--"):
            args.append(a)

    print("")
    print("  ============================================================")
    print("     GABARITS DE DEMANDE DE PRIX - fichier du chantier")
    print("")
    print("     Les courriels complets, remplis, dans un .txt qu'on")
    print("     corrige a la main. Rien ne part d'ici.")
    print("  ============================================================")

    projet_nom = choisir_projet(args[0] if args else "")
    projet_dir = os.path.join(ds.CLIENTS, projet_nom)
    dossier_ia = os.path.join(projet_dir, "03. Soumission Client")
    if not os.path.isdir(dossier_ia):
        raise SystemExit("pas de « 03. Soumission Client » dans " + projet_nom)
    dest = os.path.join(dossier_ia, NOM)

    if os.path.exists(dest) and not forcer:
        print("")
        print("  Ce fichier existe deja :")
        print("     %s" % dest)
        print("")
        print("  Il n'est PAS ecrase : il porte peut-etre des corrections faites a")
        print("  la main. Pour repartir du neuf, relancez avec --forcer — l'ancien")
        print("  sera mis de cote, pas perdu.")
        return 1

    # tous=True : on veut AUSSI les volets sans adresse, marques SAUTER dans le .txt. On peut
    # alors y ecrire une adresse a la main et activer un volet sans toucher au generateur HTML que
    # tous les chantiers partagent.
    volets = ds.lire_volets(tous=True)
    infos = ds.lire_fiche_projet(projet_dir)
    notes_projet = ds.lire_notes_projet(projet_dir)
    sigs = ds.lire_signatures()
    # SANS --signature, on DEMANDE. Un defaut muet sur un courriel qui part chez un fournisseur,
    # c'est un defaut de trop.
    if not signataire_donne and len(sigs) > 1:
        ds.titre("Qui signe ces courriels ?")
        # PAS sorted() : l'ordre du menu est celui de SIGNATAIRES (demande_soumission.py) — le
        # Dirigeant, le Répondant, le Responsable de chantier, la Comptabilité — et non
        # l'alphabet, qui mettrait la Comptabilité en tete. Pour le changer, deplacer la cle dans
        # SIGNATAIRES.
        noms = list(sigs)
        for i, n in enumerate(noms, 1):
            print("   %2d. %s" % (i, sigs[n].split(chr(10))[0]))
        i = ds.choisir_numeros("Numero du signataire", len(noms),
                               permettre_tout=False)[0]
        signataire = noms[i - 1]
    if not sigs:
        raise SystemExit("aucune signature : le profil de l'entreprise n'est pas rempli (« a_remplir » : "
                         "INSTALLER.md, etape 2), ou il ne nomme personne (profil_entreprise.json, « personnes »). "
                         "Rien n'est ecrit.")
    if signataire not in sigs:
        raise SystemExit("signataire inconnu : %s. Connus : %s"
                         % (signataire, ", ".join(sorted(sigs)) or "aucun"))
    sig_texte = sigs[signataire]
    gab_objet, gab_corps = ds.lire_gabarit()

    defaut = re.sub(r'\s*\(.*\)\s*$', '', re.sub(r'^\d{3}\.\s*', '', projet_nom)).strip()
    ds.titre("Le projet")
    if infos["client"] or infos["adresse"]:
        print("  Lus dans le fichier vivant du chantier. Enter pour accepter.")
    else:
        print("  Aucun fichier vivant exploitable : a saisir. Ne rien inventer.")
    projet = ds.demander("Projet", defaut)
    client = ds.demander("Client", infos["client"] or defaut)
    adresse = ds.demander("Adresse du chantier", infos["adresse"])
    travaux = ds.demander("Type de travaux", infos["travaux"])

    # Les 40 mots, comptes des que le lieu est tape : les memes comptes que les
    # marques du .txt.
    def mesure(l, dbt):
        return trop_longs(construire(volets, projet, client, adresse, travaux, notes_projet,
                                     sig_texte, gab_objet, gab_corps, signataire, l, dbt))
    lieu, debut = ds.demander_lieu_et_debut(adresse, mesure)

    L = construire(volets, projet, client, adresse, travaux, notes_projet,
                   sig_texte, gab_objet, gab_corps, signataire, lieu, debut)

    if os.path.exists(dest):
        vieux = dest + ".avant-" + time.strftime("%Y%m%d-%H%M")
        os.replace(dest, vieux)
        print("")
        print("  ancien mis de cote : %s" % os.path.basename(vieux))

    # CRLF et UTF-8 AVEC BOM : le fichier est fait pour etre ouvert dans le Bloc-notes de Windows.
    # Sans le BOM, un editeur qui devine l'encodage lit « é » comme deux caracteres, et on corrige
    # un texte deja abime.
    with open(dest, 'w', encoding='utf-8-sig', newline='\r\n') as f:
        f.write("\n".join(L))

    sans_adresse = [d['volet'] for d in volets if not d['courriel']]
    print("")
    print("  ecrit   : %s" % dest)
    print("  volets  : %d" % len(volets))
    print("  notes du chantier : %d volet(s)%s" % (
        len(notes_projet), "" if ds.notes_partent(gab_corps)
        else " (elles ne partent pas : le courriel court)"))
    print("  signature : %s" % signataire)
    longs = trop_longs(L)
    if longs:
        print("  TROP LONG : %d courriel(s) de plus de %d mots, marques dans le .txt" % (len(longs), ds.MOTS_MAX))
    if sans_adresse:
        print("  sans adresse (SAUTER = oui) : %s" % ", ".join(sans_adresse))
    print("")
    print("  La suite : ouvrir le .txt, le corriger, puis Emails_Fournisseurs.bat choix 4.")
    print("")
    return 0


if __name__ == "__main__":
    sys.exit(main())
