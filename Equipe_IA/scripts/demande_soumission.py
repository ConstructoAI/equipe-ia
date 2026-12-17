# -*- coding: utf-8 -*-
"""Demande de prix aux fournisseurs — choix du projet, des plans, des volets.

Prépare des BROUILLONS dans Outlook. **N'envoie jamais** (règle 1 du CLAUDE.md) : le script s'arrête au brouillon,
et la personne dont c'est la boîte le relit puis clique « Envoyer ».

Lancé par le choix 4 de `Emails_Fournisseurs.bat` (dans le `03. Soumission Client` de chaque chantier), ou
directement :

    python scripts/demande_soumission.py

    python scripts/demande_soumission.py --forcer       # crée aussi les courriels de plus de 40 mots

Le parcours, dans l'ordre : le projet (les chantiers numérotés, sans la plage 900-999 des gabarits), les fichiers de
`01. Plans` à joindre (`0` = tous), les renseignements du chantier, le lieu et le début des travaux (le courriel court),
les volets (`0` = tous), la signature — sauf en mode `.txt`, où elle est déjà dans le texte —, le destinataire. Puis
un récapitulatif, et rien ne s'écrit avant un `o`.

Les sources :
  - `Generateurdemandesdeprix.html`, tableau `VOLETS` : les volets, leurs contacts, leur `couvre` (le travail ou le
    produit, tel qu'il entre dans la phrase) et leur `option` (« sans demande… », « après le métré » : jamais proposés) ;
  - `Gabaritcourriel.md` : l'objet et le corps du courriel court, avec leurs crochets ;
  - `<chantier>\\03. Soumission Client\\notes_fournisseurs.md` : les notes propres au chantier — pour la relecture : le
    courriel court n'en porte aucune, sauf si le crochet [Notes spécifiques] revient dans Gabaritcourriel.md ;
  - `<chantier>\\03. Soumission Client\\Gabarits_demandes_de_prix.txt`, écrit par gabarits_projet.py et relu à la
    main : s'il existe, il prime sur tout le reste et part mot pour mot ;
  - le profil de l'entreprise (`profil_entreprise.json`) : les signatures, une par rôle (prénom, nom, titre,
    entreprise, adresse, téléphone, courriel), le Dirigeant par défaut ; aucune tant que le profil n'est pas rempli.

L'objet : « Demande de prix — <projet> — <volet> », celui du module Demandes de prix d'EG (le suivi en dépend).
Le corps : 40 mots au plus, la signature à part ; au-delà, rien ne se crée sans --forcer.

Garde-fous : un plan dont le PDF porte une mention qui en interdit la diffusion est signalé et demande une
confirmation ; un fichier « en ligne seulement » (OneDrive arrêté) ou de plus de 20 Mo est signalé ; un crochet inconnu
dans Gabaritcourriel.md arrête tout avant le premier brouillon ; une adresse d'essai remplace TOUS les destinataires.
"""
import io
import json
import os
import re
import subprocess
import sys

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GENERAL = os.path.dirname(RACINE)
CLIENTS = os.path.join(GENERAL, "Dossier Clients")
GENERATEUR = os.path.join(RACINE, "Generateurdemandesdeprix.html")
GABARIT = os.path.join(RACINE, "Gabaritcourriel.md")
OUTLOOK = os.path.join(RACINE, "scripts", "outlook_mail.py")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entreprise  # noqa: E402  (le profil de l'entreprise : son nom, ses personnes, leurs signatures)

# Un dossier de projet commence par son numero : « 101. Client Exemple (...) ». Le gabarit et les
# fichiers libres du dossier n'en sont pas. Le numero est CAPTURE : c'est lui qui dit si le
# dossier est un chantier ou un gabarit. Ajouter le groupe ne change rien aux appels en .match()
# — ici comme dans gabarits_projet.py, qui utilise ce meme RE_PROJET.
RE_PROJET = re.compile(r'^(\d{3})\.\s')
CLOUD_ONLY = 0x400000  # FILE_ATTRIBUTE_RECALL_ON_DATA_ACCESS

# ⚠️ La plage 900-999 est RESERVEE aux gabarits et aux essais. « 999. Client (Adresse, Ville) »
# n'est pas un chantier : c'est le MOULE qu'on recopie pour chaque nouveau client. Le proposer
# dans un menu numerote, c'est offrir a un doigt qui glisse d'une ligne d'ecrire dans le moule —
# et tous les dossiers ouverts ensuite naitraient avec les courriels d'un autre chantier, sans
# que personne ne voie rien. Meme convention que scripts/nouveau_projet.py, qui reserve la plage
# pour ne pas numeroter le prochain chantier 1000.
NUMERO_RESERVE_MIN = 900


def est_reserve(nom):
    """Vrai si ce dossier est un gabarit ou un essai — numero 900 a 999."""
    m = RE_PROJET.match(nom)
    return bool(m) and int(m.group(1)) >= NUMERO_RESERVE_MIN


def chantiers(reserves=False):
    """Les dossiers de chantier numerotes, tries par numero.

    LE SEUL endroit ou ce script et gabarits_projet.py apprennent quels chantiers existent :
    mettre le filtre ici, et non dans chaque menu, est ce qui garantit qu'aucun chemin ne
    peut ramener le gabarit 999.

    Par defaut, les PROPOSABLES seulement — la plage reservee est ecartee. `reserves=True`
    rend au contraire cette plage, pour qu'un filtre qui la vise puisse etre refuse en la
    NOMMANT au lieu de repondre « aucun ne correspond », qui ferait croire a une faute de
    frappe.
    """
    if not os.path.isdir(CLIENTS):
        raise SystemExit("  Dossier Clients introuvable : %s" % CLIENTS)
    numerotes = sorted(d for d in os.listdir(CLIENTS)
                       if RE_PROJET.match(d) and os.path.isdir(os.path.join(CLIENTS, d)))
    return [d for d in numerotes if est_reserve(d) == reserves]


def titre(t):
    print("")
    print("  " + t)
    print("  " + "-" * max(12, len(t)))


def demander(invite, defaut=""):
    """Lit une reponse. Enter garde le defaut."""
    suffixe = (" [%s]" % defaut) if defaut else ""
    try:
        # Le BOM se glisse en tete quand l'entree vient d'un tuyau et non du clavier : le
        # retirer, sinon « 20 » devient illisible.
        r = input("  %s%s : " % (invite, suffixe)).lstrip("﻿").strip()
    except (EOFError, KeyboardInterrupt):
        print("\n  Abandon.")
        sys.exit(1)
    return r or defaut


def choisir_numeros(invite, maxi, permettre_tout=True):
    """Rend une liste d'index (1-based) a partir de « 1,3,4 » ou « tout »."""
    while True:
        r = demander(invite).lower().replace(" ", "")
        if not r:
            print("  Il faut choisir au moins un numero.")
            continue
        if permettre_tout and r in ("0", "tout", "tous", "*"):
            return list(range(1, maxi + 1))
        try:
            nums = sorted({int(x) for x in r.replace(";", ",").split(",") if x})
        except ValueError:
            print("  Reponse illisible. Exemples : 4   ou   1,3,4   ou   tout")
            continue
        hors = [n for n in nums if not 1 <= n <= maxi]
        if hors:
            print("  Hors de la liste : %s (1 a %d)" % (hors, maxi))
            continue
        return nums


def onedrive_tourne():
    try:
        s = subprocess.run(["tasklist", "/FI", "IMAGENAME eq OneDrive.exe"],
                           capture_output=True, text=True)
        return "OneDrive.exe" in (s.stdout or "")
    except Exception:
        return True  # dans le doute, ne pas bloquer


def lire_volets(tous=False):
    """Extrait le tableau `VOLETS` du generateur HTML — la source de verite.

    `tous=True` rend AUSSI les volets sans adresse. Le defaut les ecarte, parce qu'un
    brouillon sans destinataire ne part pas ; mais `gabarits_projet.py` les veut, pour qu'on
    puisse ecrire une adresse a la main dans le .txt du chantier et activer un volet sans
    toucher au generateur.

    Un volet dont l'`option` commence par « sans demande » (un travail que l'entreprise fait
    elle-meme, ou qu'elle met au budget) n'est jamais propose : « TOUS » ne doit pas ecrire a
    son fournisseur. Un volet « après le métré » (une cour a bois, sur les quantites de Mathieu, l'Estimateur)
    non plus : le metre d'abord, puis une demande a part, preparee a la main. Avec `tous=True`,
    ces volets reviennent sans leur adresse : `gabarits_projet.py` les marque donc SAUTER, comme
    les autres.
    """
    t = open(GENERATEUR, encoding='utf-8', errors='replace').read()
    i = t.index('const VOLETS')
    bloc = t[t.index('[', i):t.index('];', i) + 1]
    out = []
    for e in re.findall(r'\{(.*?)\}', bloc, re.S):
        d = {}
        # `couvre` remplit le point 1 : ce sur quoi porte le prix. Un volet qui ne l'a pas reste
        # valide — voir valeurs_courriel().
        for k in ('volet', 'prenom', 'entreprise', 'courriel', 'notes', 'couvre'):
            m = re.search(k + r'\s*:\s*"([^"]*)"', e, re.S)
            d[k] = (m.group(1) if m else '').strip()
        m = re.search(r'option\s*:\s*"([^"]*)"', e)
        opt = (m.group(1) if m else '').strip().lower()
        if opt.startswith(("sans demande", "après le métré")) or "après le métré" in d['notes'].lower():
            d['courriel'] = ''
        if d['volet'] and (tous or d['courriel']):
            out.append(d)
    return out


def lire_fiche_projet(dossier):
    """Tire client et adresse du fichier vivant, s'il existe. Ne devine rien."""
    fv = os.path.join(dossier, "03. Soumission Client", "fichier_vivant_projet.md")
    infos = {"client": "", "adresse": "", "travaux": ""}
    if not os.path.exists(fv):
        return infos
    t = open(fv, encoding='utf-8', errors='replace').read()
    m = re.search(r'Client\s*:\s*\*\*(.+?)\*\*', t)
    if m and "[" not in m.group(1):
        infos["client"] = m.group(1).strip()
    m = re.search(r'B[aâ]timent\s*:\s*\*\*(.+?)\*\*', t)
    if m and "[" not in m.group(1):
        infos["adresse"] = m.group(1).strip()
    m = re.search(r'^-\s+\*\*(Construction neuve|R[eé]novation|Agrandissement)\*\*\s*(.*)$',
                  t, re.M)
    if m:
        infos["travaux"] = (m.group(1) + " " + m.group(2)).strip(" -—")
    return infos


sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mentions_plans import lettres, mentions  # noqa: E402,F401


def plans_interdits(plans_dir, fichiers):
    """Ouvre chaque PDF et cherche la mention qui en interdit la diffusion.

    Rend deux dictionnaires, fichier -> libelle : ce qui est INTERDIT, et ce qui demande un
    regard (le mot « approbation » seul, souvent une note de devis). Plus sur que de s'en
    remettre au fichier vivant : marche sur tout projet, meme sans fichier vivant dans « 03.
    Soumission Client ».
    """
    trouve, a_voir = {}, {}
    try:
        from pypdf import PdfReader
    except ImportError:
        # Sans pypdf, AUCUN plan ne peut etre lu. La garde ne se tait pas : elle le dit, et met chaque PDF « a
        # voir », pour qu'un plan « pour approbation au client seulement » ne parte pas faute d'avoir ete lu.
        print("  !! pypdf est absent (pip install -r requirements.txt) : la mention qui interdit de diffuser un plan "
              "ne peut pas etre cherchee. Ouvrir chaque PDF et le verifier a l'oeil avant de le joindre.")
        for f in fichiers:
            if f.lower().endswith(".pdf"):
                a_voir[f] = "NON VERIFIE (pypdf absent) : l'ouvrir avant de le joindre"
        return trouve, a_voir
    for f in fichiers:
        if not f.lower().endswith(".pdf"):
            continue
        try:
            r = PdfReader(os.path.join(plans_dir, f))
            t = "".join((p.extract_text() or "") for p in r.pages)
        except Exception:
            continue
        bloque, voir = mentions(t)
        if bloque:
            trouve[f] = ", ".join(bloque)
        elif voir:
            a_voir[f] = "; ".join(voir)
    return trouve, a_voir


def lire_notes_projet(dossier):
    """Les notes par volet ecrites pour CE chantier, si elles existent.

    Fichier : « 03. Soumission Client\\notes_fournisseurs.md », une section « ## Volet » par
    corps de metier. Une section vide veut dire : garder la note generique du gabarit. C'est
    ce qui permet a une demande de prix de porter les vraies cotes du plan plutot qu'un texte
    passe-partout.
    """
    f = os.path.join(dossier, "03. Soumission Client", "notes_fournisseurs.md")
    notes = {}
    if not os.path.exists(f):
        return notes
    t = open(f, encoding='utf-8', errors='replace').read()
    t = re.sub(r'<!--.*?-->', '', t, flags=re.S)  # les commentaires ne partent pas
    for m in re.finditer(r'^##\s+(.+?)\s*$(.*?)(?=^##\s|\Z)', t, re.S | re.M):
        corps = m.group(2).strip()
        corps = re.sub(r'\n{3,}', '\n\n', corps)
        if corps and corps != "---":
            notes[m.group(1).strip()] = corps.strip("- \n")
    return notes


# Le fichier du chantier, ecrit par gabarits_projet.py et corrige a la main. Une ligne de dieses
# ouvre un courriel, une ligne de tirets separe son en-tete de son corps. Les lignes « ; » sont
# des commentaires pour qui le relit.
GABARITS_TXT = "Gabarits_demandes_de_prix.txt"
RE_DIESES = re.compile(r'^#{10,}\s*$')
RE_TIRETS = re.compile(r'^-{10,}\s*$')
RE_CLE = re.compile(r'^([A-Z]{1,12})[ \t]*:[ \t]*(.*)$')
CLES_TXT = ("VOLET", "FOURNISSEUR", "A", "OBJET", "SAUTER")


def lire_gabarits_projet(dossier):
    """Les courriels COMPLETS ecrits pour CE chantier, si le fichier existe.

    POURQUOI. Sans ce fichier, le texte s'assemble a l'envoi — le generateur HTML, plus
    Gabaritcourriel.md, plus notes_fournisseurs — et on ne voit le resultat qu'au
    recapitulatif, trop tard pour le retoucher. Ce fichier renverse le sens :
    gabarits_projet.py ecrit les courriels deja remplis, on les corrige dans le Bloc-notes,
    et c'est CE texte qui part. Ce qu'on a relu est ce qui part.

    Rend une liste de dicts {volet, entreprise, courriel, objet, corps, sauter}, ou une liste
    vide si le fichier manque. Un bloc sans adresse ou marque « SAUTER : oui » est rendu
    quand meme, avec sauter=True : l'appelant le montre ecarte plutot que de le faire
    disparaitre sans explication.
    """
    f = os.path.join(dossier, "03. Soumission Client", GABARITS_TXT)
    if not os.path.exists(f):
        return []
    # utf-8-sig : le fichier est ecrit AVEC un BOM, pour que le Bloc-notes de Windows ne prenne
    # pas ses accents pour de l'ANSI.
    lignes = open(f, encoding='utf-8-sig', errors='replace').read().split("\n")

    blocs, courant, dans_corps = [], None, False
    inconnues = set()
    for brute in lignes:
        l = brute.rstrip("\r")
        if RE_DIESES.match(l):
            if courant:
                blocs.append(courant)
            courant, dans_corps = {"corps": []}, False
            continue
        if courant is None:  # l'en-tete du fichier, avant le 1er courriel
            continue
        if dans_corps:
            courant["corps"].append(l)
            continue
        if RE_TIRETS.match(l):
            dans_corps = True
            continue
        if l.strip().startswith(";") or not l.strip():
            continue
        m = RE_CLE.match(l)
        if not m:
            continue
        cle, val = m.group(1), m.group(2).strip()
        if cle in CLES_TXT:
            courant[cle] = val
        else:
            inconnues.add(cle)
    if courant:
        blocs.append(courant)

    if inconnues:
        print("  !  etiquettes inconnues dans %s, ignorees : %s"
              % (GABARITS_TXT, ", ".join(sorted(inconnues))))

    out = []
    for b in blocs:
        volet = b.get("VOLET", "").strip()
        corps = "\n".join(b.get("corps", [])).strip("\n")
        if not volet or not corps:
            continue
        courriel = b.get("A", "").strip()
        saute = b.get("SAUTER", "").strip().lower() in ("oui", "o", "1", "true")
        out.append({
            "volet": volet,
            "entreprise": b.get("FOURNISSEUR", "").strip(),
            "courriel": courriel,
            "objet": b.get("OBJET", "").strip(),
            "corps": corps,
            "sauter": saute or not courriel,
            "prenom": "",
            "notes": "",
            "couvre": "",
            "_txt": True,
        })
    return out


def signataire_du_texte(corps):
    """Le nom du signataire dont la signature est ecrite dans ce corps.

    POURQUOI. En mode .txt la signature est deja dans le texte, et le recapitulatif se
    contentait de dire « celle deja ecrite dans le fichier ». Un recapitulatif qui ne nomme
    pas ce qu'il resume ne sert a rien : on retrouve donc le signataire en comparant le corps
    aux signatures connues, et on le NOMME.

    Rend la cle du signataire, ou None si le texte n'en porte aucune de connue — ce qui
    arrive legitimement si quelqu'un a reecrit la signature a la main.
    """
    for nom, sig in lire_signatures().items():
        # La premiere ligne suffit et resiste a une retouche du bas de bloc.
        premiere = sig.split("\n")[0].strip()
        if premiere and premiere in corps:
            return nom
    return None


def poser_piece_jointe(corps, plans):
    """Remplace le seul crochet que le fichier du chantier garde vivant.

    La liste des plans n'est connue qu'ici : on les choisit a l'envoi, pas a l'ecriture du
    .txt. Si le crochet a ete supprime a la main, on ne le remet pas — c'est un choix, pas un
    oubli a rattraper.
    """
    piece = phrase_piece_jointe(plans)
    sortie = []
    retiree = False
    for l in corps.split("\n"):
        if "[Pièce jointe]" not in l:
            sortie.append(l)
            continue
        if not piece:
            # Au milieu de la phrase du courriel court : pas deux espaces.
            l = l.replace(" [Pièce jointe] ", " ")
        l = l.replace("[Pièce jointe]", piece)
        if not l.strip():  # aucun plan : la ligne n'a plus rien a dire
            retiree = True
            continue
        sortie.append(l)
    texte = "\n".join(sortie)
    # La ligne du crochet a une ligne vide au-dessus et une en dessous : la retirer les met cote
    # a cote et creuse un trou de deux lignes dans le courriel. On resserre, et SEULEMENT dans ce
    # cas — ailleurs, deux lignes vides peuvent etre voulues par qui a relu le texte.
    if retiree:
        texte = re.sub(r'\n{3,}', '\n\n', texte)
    return texte


# Le signataire par defaut. Le Dirigeant envoie la plupart des demandes de prix, et un defaut qui
# changerait selon le poste serait une surprise desagreable : mieux vaut un defaut stable et un
# choix explicite.
SIGNATAIRE_DEFAUT = "dirigeant"

# Les signataires possibles : les roles du profil de l'entreprise, le defaut en tete. Les trois
# premiers sont aussi les cles du selecteur « Qui signe » du generateur HTML.
SIGNATAIRES = ("dirigeant", "repondant", "chantier", "comptabilite")


def signature_du_profil(role):
    """Le TEXTE de la signature d'un role, bati du profil de l'entreprise.

    Dans l'ordre : prenom et nom, titre, nom de l'entreprise, adresse de l'entreprise (si le
    profil la porte), le telephone de la personne (« Cell : »), a defaut celui de l'entreprise
    (« Tel. : »), le courriel. Une ligne vide au profil ne part pas. Rend "" si le profil ne
    nomme personne pour ce role.
    """
    p = entreprise.personne(role)
    if not p or not entreprise.nom_complet(p):
        return ""
    e = entreprise.profil().get("entreprise") or {}
    lignes = [entreprise.nom_complet(p), p.get("titre", ""), entreprise.NOM, e.get("adresse", "")]
    if (p.get("telephone") or "").strip():
        lignes.append("Cell : %s" % p["telephone"].strip())
    elif (e.get("telephone") or "").strip():
        lignes.append("Tel. : %s" % e["telephone"].strip())
    lignes.append(p.get("courriel", ""))
    return "\n".join(l.strip() for l in lignes if l and l.strip())


def lire_signatures():
    """Les signatures TEXTE, par role (dirigeant, repondant, chantier, comptabilite).

    POURQUOI. Un brouillon cree par COM ne recoit jamais la signature d'Outlook : sans ce
    bloc, le courriel s'arrete sur « Merci. » et le fournisseur ne sait
    meme pas a qui repondre. Elles se batissent du profil de l'entreprise (voir
    signature_du_profil) : une seule source, que les deux scripts de demandes de prix lisent.
    Un role que le profil ne remplit pas n'a pas de signature. Et tant que le profil n'est pas
    rempli (« a_remplir » a true : INSTALLER.md, etape 2), il n'y en a AUCUNE : une signature
    d'exemple ne doit jamais partir chez un fournisseur.

    NE PAS CONFONDRE avec `profiles/signature_<nom>.html`, que outlook_mail.py pose en HTML
    riche sur le brouillon. Celles-ci sont le TEXTE du corps du courriel. Les deux doivent
    dire la meme chose.
    """
    out = {}
    if not entreprise.est_rempli():
        return out
    for role in SIGNATAIRES:
        texte = signature_du_profil(role)
        if texte:
            out[role] = texte
    return out


def lire_signature(nom=None):
    """La signature d'un signataire. Sans nom : le defaut, puis n'importe quelle.

    Rend "" si le profil n'en donne aucune, ou si le nom demande est inconnu — l'appelant doit
    tenir ce cas, un envoi ne s'arrete pas parce qu'un bloc de texte manque.
    """
    sigs = lire_signatures()
    if not sigs:
        return ""
    if nom:
        return sigs.get(nom, "")
    return sigs.get(SIGNATAIRE_DEFAUT) or next(iter(sigs.values()))


def lisible(md):
    """Une rangee de tableau markdown rendue lisible a l'ecran.

    Le fichier vivant decrit les plans dans un tableau. Recrachee telle quelle, une rangee
    donnerait « | Fichier | Role | |---|---| | `01. Plans...` | ... » : illisible, donc non
    lue, donc inutile.
    """
    s = md.strip().strip("|")
    s = re.sub(r'\s*\|\s*', " - ", s)  # les cloisons deviennent des tirets
    s = s.replace("**", "").replace("~~", "").replace("`", "")
    s = re.sub(r'-{3,}', "", s)  # la ligne de separation du tableau
    s = re.sub(r'\s*-\s*-\s*', " - ", s)
    return " ".join(s.split()).strip(" -")


def plans_deconseilles(dossier, fichiers):
    """Plans que le fichier vivant met en garde de diffuser.

    POURQUOI. Un dossier peut porter deux jeux de plans : celui de reference, et un « POUR
    APPROBATION AU CLIENT SEULEMENT [...] NE DOIT PAS SERVIR A LA CONSTRUCTION ». Le second ne
    part jamais chez un fournisseur, et rien dans son nom ne le dit. Seul le fichier vivant le
    sait — on va donc lui demander.

    RANGEE PAR RANGEE, et non paragraphe par paragraphe. Le fichier vivant decrit les plans
    dans un TABLEAU, une rangee par plan : compare au paragraphe entier, chaque plan
    heriterait de la mise en garde de son voisin, celui de reference compris. Un
    avertissement qui se declenche sur tout n'avertit de rien : a la longue on le saute, et le
    jour ou il designe un vrai plan interdit on ne le lit plus.

    Hors tableau, on garde le paragraphe comme unite : un nom de fichier long y est parfois
    coupe sur deux lignes, alors qu'une rangee de tableau markdown tient toujours sur une
    seule.
    """
    fv = os.path.join(dossier, "03. Soumission Client", "fichier_vivant_projet.md")
    trouve = {}
    if not os.path.exists(fv):
        return trouve
    texte = open(fv, encoding='utf-8', errors='replace').read()
    # L'HISTORIQUE EST ECARTE. C'est un journal RETROSPECTIF : il raconte les alertes passees, y
    # compris celles qui se sont revelees fausses. Un avertissement vivant vit dans les sections
    # vivantes ; l'historique raconte ce qui est clos.
    coupe = re.search(r'^#{1,3}\s*Historique', texte, re.M | re.I)
    if coupe:
        texte = texte[:coupe.start()]
    alerte = re.compile(r'(ne part jamais|jamais.{0,20}fournisseur|SEULEMENT|'
                        r'ne doivent pas servir|ne pas (?:le )?confondre|'
                        r'ap?probation|pas servir a la construction)', re.I)
    # Ce qui DESIGNE un plan comme celui de reference ne le met pas en garde : sans ce filtre, la
    # rangee qui dit « LE plan de construction » declencherait l'alerte des qu'elle mentionne
    # aussi le jeu retire.
    reference = re.compile(r'(LE plan de construction|plan de r[ée]f[ée]rence|'
                           r"c'est avec celui-l[aà] qu'on travaille)", re.I)
    for para in re.split(r'\n\s*\n', texte):
        lignes = para.split("\n")
        tableau = any(re.match(r'\s*\|', l) for l in lignes)
        unites = lignes if tableau else [para]
        for u in unites:
            plat = " ".join(u.split())
            if not plat or not alerte.search(plat) or reference.search(plat):
                continue
            for f in fichiers:
                base = os.path.splitext(f)[0]
                if base and base in plat and f not in trouve:
                    trouve[f] = lisible(plat)[:400]
    return trouve


def signatures_html():
    """Les signatures de `profiles/signature_<nom>.html`, utilisables par
    outlook_mail.py --signature.
    """
    dossier = os.path.join(RACINE, "profiles")
    if not os.path.isdir(dossier):
        return []
    return sorted(f[10:-5] for f in os.listdir(dossier)
                  if f.startswith("signature_") and f.endswith(".html"))


def lire_gabarit():
    """Le texte des courriels, tire de `Gabaritcourriel.md`.

    POURQUOI LA. Le squelette du courriel vit dans le .md, qu'on edite sans toucher au Python
    — un script que tous les projets partagent. Les deux blocs encadres sous « ## Objet » et
    « ## Corps du message » font foi.

    Rend (objet, corps), ou (None, None) si le fichier manque ou ne porte pas ses deux blocs
    — l'appelant retombe alors sur le texte de secours.
    """
    if not os.path.exists(GABARIT):
        return None, None
    t = open(GABARIT, encoding='utf-8', errors='replace').read()

    def bloc(titre_section):
        # Le PREMIER bloc encadre qui suit le titre, et rien d'autre : le fichier en porte
        # d'autres plus bas (commandes python) qu'on ne veut pas. Le .*? avant le ``` ouvrant
        # saute une eventuelle ligne de texte entre le titre et le bloc.
        m = re.search(r'^##[ \t]+' + re.escape(titre_section) + r'[ \t]*$'
                      r'.*?^```[^\n]*\n(.*?)^```[ \t]*$',
                      t, re.S | re.M)
        return m.group(1).rstrip("\n") if m else None

    objet = bloc("Objet")
    corps = bloc("Corps du message")
    if not objet or not corps:
        return None, None
    return objet.strip("\n"), corps


# Tout crochet que le gabarit peut porter. Un crochet HORS de cette liste est une faute de frappe
# : mieux vaut arreter que d'envoyer « [Prenon] » a un fournisseur. Voir crochets_inconnus().
# [Nom de l'entreprise] prend le nom du profil de l'entreprise.
CROCHETS = ("[PROJET EN MAJUSCULES]", "[VOLET]", "[Prénom]", "[Nom du projet]",
            "[Nom du client]", "[Adresse du chantier]", "[Type de travaux]",
            "[Notes spécifiques]", "[Pièce jointe]", "[Ce que couvre le volet]",
            "[Lieu du chantier]", "[Début des travaux]", "[Signature]", "[Nom de l'entreprise]")

# Le courriel court : le meme que les blocs « Objet » et « Corps du message » de
# Gabaritcourriel.md, mot pour mot — le texte de secours quand le .md manque ou a
# perdu ses blocs. Le generateur HTML et le module Demandes de prix d'EG disent le
# meme ; l'objet est celui du module, dont le suivi des reponses depend.
OBJET_SECOURS = "Demande de prix — [Nom du projet] — [VOLET]"
CORPS_SECOURS = """Bonjour [Prénom],

Pouvez-vous nous donner votre prix pour [Ce que couvre le volet] [Lieu du chantier] ? [Pièce jointe] Début des travaux vers [Début des travaux] ; votre prix en PDF joint, svp.

Merci.

[Signature]"""
# 40 mots au plus, la signature a part : un fournisseur lit un courriel court ; le detail va dans la piece jointe.
MOTS_MAX = 40


def mots(texte):
    """Les mots d'un courriel, comptés comme au générateur et dans EG : un
    nombre écrit par groupes de trois chiffres (« 1 234 567 ») compte pour un."""
    t = re.sub(r'\d(?:[^\S\n]\d{3})+(?!\d)',
               lambda m: re.sub(r'[^\S\n]', '', m.group(0)), texte)
    return len([w for w in t.split() if re.search(r'[0-9A-Za-zÀ-ÿ]', w)])


def mots_sans_signature(corps):
    """Les mots d'un courriel du .txt du chantier, la signature a part.

    La signature est le bloc de la fin : le corps est coupe a la DERNIERE ligne
    qui porte, seule, la 1re ligne d'une signature connue (lire_signatures),
    suivie de sa 2e ligne. Deux lignes entieres : un nom cite en pleine phrase,
    ou un « Cordialement, » seul plus haut, ne coupe rien ; une retouche plus bas
    dans le bloc n'y change rien. Sans signature reconnue (reecrite a la main),
    tout compte."""
    ancres = set()
    for sig in lire_signatures().values():
        s = [l.strip() for l in sig.split("\n")]
        if s[0]:
            ancres.add((s[0], s[1] if len(s) > 1 else None))
    brutes = corps.split("\n")
    lignes = [l.strip() for l in brutes]
    for i in range(len(lignes) - 1, -1, -1):
        for premiere, deuxieme in ancres:
            if lignes[i] == premiere and (deuxieme is None
                                          or (i + 1 < len(lignes) and lignes[i + 1] == deuxieme)):
                return mots("\n".join(brutes[:i]))
    return mots(corps)


def notes_partent(gab_corps):
    """Vrai si le bloc du courriel porte [Notes spécifiques]. Le courriel court
    n'en porte pas : les notes ne partent que si quelqu'un remet le crochet dans
    Gabaritcourriel.md. Les messages en dependent : aucun ne doit laisser croire
    qu'une note part quand elle ne part pas."""
    return "[Notes spécifiques]" in (gab_corps or CORPS_SECOURS)


def phrase_piece_jointe(plans):
    """La phrase des plans joints, celle du courriel court : le nom du fichier
    est sur la pièce jointe elle-même."""
    if plans:
        return "Le plan est joint."   # toujours, meme pour deux plans ou plus
    return ""


# Les mots qui ouvrent un lieu dans la phrase, comme EG les écrit (« à Ville »,
# « au 123 rue Exemple, à Ville », « aux Cèdres », « en Gaspésie », « dans les
# Laurentides »), et quelques autres qui se tiennent (« près du lac », « sur le
# rang 4 », « en face du parc », « le long du rang ») ; ou une virgule, comme EG
# devant une rue sans numéro (« , rang Exemple, à Ville »). Sans capitale :
# « À Ville » passe. Un lieu sans eux (« Ville ») ferait « …pour la toiture
# Ville ? » : redemandé.
PREP_LIEU = re.compile(r"(?:,|(?:à|au|aux|en|dans|sur|sous|près|chez|vers|derrière|devant|entre|face|après|avant)"
                       r"(?!\w)|le\s+long\s+d)", re.I)
# Un jour dans le début : un nombre de 1 à 31 seul (« le 15 avril », « 1er mai »)
# ou une date AAAA-MM-JJ. Le début se dit au mois (« avril 2027 ») : un jour
# s'avertit, et la personne choisit.
JOUR = re.compile(r"(?<!\d)(?:0?[1-9]|[12]\d|3[01])(?:er)?(?!\d)|\d{4}-\d{2}-\d{2}", re.I)


def preposition_manque(lieu):
    """Vrai, et dit pourquoi, si le lieu n'ouvre pas sur une preposition (PREP_LIEU)."""
    if PREP_LIEU.match(lieu):
        return False
    print("  Il manque la preposition (à, au, aux, en, dans...) :")
    print("  « ... votre prix pour la toiture %s ? » ne se dit pas." % lieu)
    return True


def demander_lieu_et_debut(adresse, mesure=None):
    """Les deux trous du courriel court : où est le chantier et quand il commence.
    Le lieu se tape tel qu'il entre dans la phrase, avec sa préposition (« à Ville »,
    « au 123 rue Exemple, à Ville »), comme le dit le module Demandes de prix d'EG
    pour la même adresse ; sans préposition, il est redemandé. Le début, au mois
    (« avril 2027 » : jamais au jour) : un « vers » tapé en tête est retiré (la
    phrase le dit déjà), un jour est averti. Jamais vides : « Début des travaux
    vers ; » ne part pas chez un fournisseur.

    mesure(lieu, debut), quand l'appelant la donne, rend [(volet, mots)] : les
    courriels que ce lieu et ce début feraient, le plan joint, la signature à
    part. Au-delà de 40 mots, on le dit aussitôt, et un lieu plus court se tape
    (Entrée : le garder) ; l'arrêt avant de créer reste."""
    titre("Le chantier et le debut des travaux (le courriel court)")
    if adresse:
        print("  Adresse du chantier : %s" % adresse)
    print("  Le lieu entre dans la phrase : ... votre prix pour <le travail> <le lieu> ?")
    print("  Ecrivez-le avec sa preposition, comme EG : à Ville, au 123 rue Exemple, à Ville")
    lieu = ""
    while not lieu:
        lieu = demander("Le chantier, en quelques mots")
        if lieu and preposition_manque(lieu):
            lieu = ""
    debut = ""
    while not debut:
        debut = demander("Debut des travaux vers (le mois : avril 2027)")
        # « vers » est deja dans la phrase (« Début des travaux vers [Début des
        # travaux] ») : tape en tete, il ferait « vers vers avril 2027 ».
        sans_vers = re.sub(r"^vers(?!\w)[\s,:]*", "", debut, flags=re.I)
        if sans_vers != debut:
            print("  « vers » retire : la phrase le dit deja.")
            debut = sans_vers
        if debut and JOUR.search(debut):
            print("  Le debut se dit au mois, jamais au jour : « avril 2027 ».")
            if demander("Garder « %s » quand meme ? (o/N)" % debut, "N").lower() not in ("o", "oui"):
                debut = ""
    while mesure is not None:
        longs = [n for _, n in mesure(lieu, debut) if n > MOTS_MAX]
        if not longs:
            break
        print("  Avec ce lieu, %d courriel(s) de plus de %d mots (jusqu'a %d ; le plan"
              % (len(longs), MOTS_MAX, max(longs)))
        print("  joint, la signature a part) : au-dela de %d, les brouillons ne se" % MOTS_MAX)
        print("  creent pas sans --forcer. Un lieu plus court ? Entree : garder celui-ci.")
        nouveau = demander("Un lieu plus court", lieu)
        if nouveau == lieu:
            break
        if not preposition_manque(nouveau):
            lieu = nouveau
    return lieu, debut


def crochets_inconnus(texte):
    """Les crochets du gabarit qui ne correspondent a rien de connu."""
    return sorted(set(re.findall(r'\[[^\]\n]{1,40}\]', texte)) - set(CROCHETS))


def appliquer(gabarit, valeurs):
    """Remplace les crochets, puis nettoie ce que les vides laissent derriere.

    Trois regles, dans cet ordre :
      1. les crochets sont substitues ;
      2. une ligne qui n'a plus QUE son etiquette disparait — « Adresse : »
         sans adresse ne part pas. Mais « Bonjour [Prénom], » sans prenom
         reste : « Bonjour, » se tient tout seul. Ce qui distingue les deux,
         c'est le deux-points suivi de rien ;
      3. l'espace avant une virgule est resserre : « Bonjour , » -> « Bonjour, ».
         UNIQUEMENT la virgule : en francais l'espace avant « : » et « ; » est
         correcte, et la manger donnerait « Projet: » et « Cell: ».
    """
    sortie = []
    for ligne in gabarit.split("\n"):
        presents = [c for c in CROCHETS if c in ligne]
        if not presents:
            sortie.append(ligne)
            continue
        vide = all(not valeurs.get(c, "") for c in presents)
        for c in presents:
            if not valeurs.get(c, ""):
                # Un crochet vide au milieu d'une phrase n'y laisse pas deux
                # espaces : « ? [Pièce jointe] Début » sans plan -> « ? Début ».
                ligne = ligne.replace(" %s " % c, " ")
            ligne = ligne.replace(c, valeurs.get(c, ""))
        if vide:
            depouillee = ligne.strip()
            # « Adresse : » ou une ligne devenue vide : l'etiquette seule ne veut plus rien dire.
            # « Bonjour , » n'a pas de deux-points : garde.
            if not depouillee or re.match(r'^[^:]*:\s*$', depouillee):
                continue
        sortie.append(ligne)
    texte = "\n".join(sortie)
    texte = re.sub(r'[ \t]+,', ',', texte)
    texte = re.sub(r'[ \t]+$', '', texte, flags=re.M)
    return texte


def valeurs_courriel(d, projet, client, adresse, travaux, plans, sig_texte="",
                     note_projet="", lieu="", debut=""):
    """Ce que vaut chaque crochet pour un volet donne."""
    if note_projet:
        # Ecrite pour CE chantier, avec les cotes du plan : elle prime.
        notes = note_projet
    else:
        notes = "\n".join(l.strip() for l in d['notes'].replace('. ', '.\n').split('\n')
                          if l.strip())
    piece = phrase_piece_jointe(plans)
    return {
        "[PROJET EN MAJUSCULES]": projet.upper(),
        "[VOLET]": d['volet'],
        "[Prénom]": d.get('prenom', ''),
        "[Nom du projet]": projet,
        "[Nom du client]": client,
        "[Adresse du chantier]": adresse,
        "[Type de travaux]": travaux,
        "[Notes spécifiques]": notes,
        "[Pièce jointe]": piece,
        # Le travail ou le produit, tel qu'il entre dans la phrase du courriel
        # court (« pour [Ce que couvre le volet] ») ; sans `couvre`, le volet.
        "[Ce que couvre le volet]": d.get('couvre', '') or ("le volet %s" % d['volet']),
        "[Lieu du chantier]": lieu,
        "[Début des travaux]": debut,
        "[Signature]": sig_texte,
        "[Nom de l'entreprise]": entreprise.NOM,
    }


def objet_courriel(gab_objet, valeurs):
    """L'objet d'une demande de prix : « Demande de prix — <projet> — <volet> », celui du module
    Demandes de prix d'EG, dont le suivi des reponses depend. Le bloc « ## Objet » de
    Gabaritcourriel.md s'applique s'il existe, sinon le texte de secours (OBJET_SECOURS)."""
    return appliquer(gab_objet or OBJET_SECOURS, valeurs)


def corps_courriel(d, projet, client, adresse, travaux, plans, sig_texte="",
                   note_projet="", gabarit=None, lieu="", debut=""):
    """Le corps du message. `gabarit` absent = le texte de secours, CORPS_SECOURS :
    le même courriel court, mot pour mot. Il ne sert que si Gabaritcourriel.md a
    disparu ou perdu ses blocs encadres ; un envoi ne doit jamais s'arreter parce
    qu'un fichier de texte manque."""
    v = valeurs_courriel(d, projet, client, adresse, travaux, plans, sig_texte,
                         note_projet, lieu, debut)
    return appliquer(gabarit or CORPS_SECOURS, v)


def main():
    # Un seul argument permis : --forcer, pour creer quand meme des courriels de
    # plus de 40 mots. Le projet, lui,
    # se choisit toujours au menu.
    inconnus = [a for a in sys.argv[1:] if a != "--forcer"]
    if inconnus:
        sys.exit("  Argument inconnu : %s (le seul permis : --forcer)" % " ".join(inconnus))
    forcer = "--forcer" in sys.argv[1:]
    print("")
    print("  ============================================================")
    print("     DEMANDE DE PRIX AUX FOURNISSEURS - %s" % entreprise.sans_accent(entreprise.NOM).upper())
    print("")
    print("     Prepare des BROUILLONS. N'envoie rien.")
    # On ne nomme personne ici : le bandeau s'affiche AVANT le choix du signataire, l'outil ne
    # sait donc pas encore qui est au clavier. Et le poste peut etre celui du Dirigeant, du
    # Répondant ou du Responsable de chantier.
    print("     C'est vous qui relisez et qui envoyez.")
    print("  ============================================================")

    if not os.path.isdir(CLIENTS):
        sys.exit("  Dossier Clients introuvable : %s" % CLIENTS)

    # ---- 1. le projet -------------------------------------------------
    # chantiers() ecarte la plage reservee aux gabarits (900-999) : ce script
    # n'accepte aucun projet en argument (seulement --forcer), donc ce menu est le
    # SEUL chemin par lequel un projet entre ici, et le moule 999 n'y figure pas.
    projets = chantiers()
    if not projets:
        sys.exit("  Aucun dossier de projet numerote dans %s" % CLIENTS)
    titre("Pour quel projet ?")
    for i, p in enumerate(projets, 1):
        n = 0
        pl = os.path.join(CLIENTS, p, "01. Plans")
        if os.path.isdir(pl):
            n = len([f for f in os.listdir(pl) if os.path.isfile(os.path.join(pl, f))])
        marque = "%d plan(s)" % n if n else "aucun plan"
        print("   %2d. %-58s %s" % (i, p[:58], marque))
    ip = choisir_numeros("Numero du projet", len(projets), permettre_tout=False)[0]
    projet_nom = projets[ip - 1]
    projet_dir = os.path.join(CLIENTS, projet_nom)
    print("\n  -> %s" % projet_nom)

    # ---- 2. les plans -------------------------------------------------
    plans_dir = os.path.join(projet_dir, "01. Plans")
    fichiers = []
    if os.path.isdir(plans_dir):
        fichiers = sorted(f for f in os.listdir(plans_dir)
                          if os.path.isfile(os.path.join(plans_dir, f)))
    if not fichiers:
        print("\n  Ce projet n'a AUCUN fichier dans « 01. Plans ».")
        print("  Une demande de prix sans plan n'a pas de sens : rien n'a ete cree.")
        return 1
    if not onedrive_tourne():
        print("\n  ATTENTION : OneDrive ne tourne pas. Les plans sont peut-etre")
        print("  « en ligne seulement » et ne pourront pas etre joints.")
        if demander("Continuer quand meme ? (o/N)", "N").lower() not in ("o", "oui"):
            return 1
    avertis = plans_deconseilles(projet_dir, fichiers)
    interdits, a_voir_pdf = plans_interdits(plans_dir, fichiers)
    titre("Quel(s) fichier(s) joindre ?")
    print("    0. TOUS les fichiers (%d)" % len(fichiers))
    for i, f in enumerate(fichiers, 1):
        p = os.path.join(plans_dir, f)
        mo = os.path.getsize(p) / 1048576.0
        try:
            enligne = bool(os.stat(p).st_file_attributes & CLOUD_ONLY)
        except Exception:
            enligne = False
        # Nom complet, jamais tronque : on choisit un plan par son nom, et un nom coupe fait
        # joindre le mauvais fichier.
        print("   %2d. %s" % (i, f))
        marques = ["%.2f Mo" % mo]
        if enligne:
            marques.append("EN LIGNE SEULEMENT")
        if mo > 20:
            marques.append("plus de 20 Mo : sera probablement refuse")
        if f in interdits:
            marques.append("NE DOIT PAS ETRE DIFFUSE")
        elif f in a_voir_pdf:
            marques.append("A VERIFIER : mention au plan, voir ci-dessous")
        if f in avertis:
            marques.append("MISE EN GARDE au fichier vivant, voir ci-dessous")
        print("       %s" % "  |  ".join(marques))
    if interdits:
        print("")
        for f, dit in interdits.items():
            print("   INTERDIT DE DIFFUSION : « %s »" % f)
            print("   Le PDF porte la mention : %s." % dit)
            print("   Il sert a estimer, jamais a batir. Ne pas le joindre.")
    if a_voir_pdf:
        print("")
        for f, dit in a_voir_pdf.items():
            print("   A VERIFIER sur « %s » :" % f)
            print("   %s." % dit)
    if avertis:
        print("")
        for f, ligne in avertis.items():
            print("   ATTENTION sur « %s » :" % f)
            print("   %s" % ligne)
    print("\n   Exemples : 4   ou   1,3   ou   0 pour tous")
    ifs = choisir_numeros("Numero(s) du ou des fichiers", len(fichiers))
    plans = [os.path.join(plans_dir, fichiers[i - 1]) for i in ifs]
    choisis_interdits = [fichiers[i - 1] for i in ifs if fichiers[i - 1] in interdits]
    if choisis_interdits:
        print("")
        for f in choisis_interdits:
            print("   ARRET : « %s » porte une mention qui en interdit la" % f)
            print("   diffusion (%s)." % interdits[f])
        print("   L'envoyer a un fournisseur, c'est le faire chiffrer sur un plan")
        print("   qui n'est pas bon pour construire.")
        if demander("Le joindre quand meme ? (o/N)", "N").lower() not in ("o", "oui"):
            print("  Rien n'a ete cree.")
            return 1
    poids = sum(os.path.getsize(p) for p in plans) / 1048576.0
    print("\n  -> %d fichier(s), %.2f Mo au total" % (len(plans), poids))

    # ---- 3. les renseignements du projet ------------------------------
    infos = lire_fiche_projet(projet_dir)
    titre("Renseignements du projet")
    if infos["client"] or infos["adresse"]:
        print("  Lus dans le fichier vivant du projet. Enter pour accepter.")
    else:
        print("  Aucun fichier vivant exploitable : a saisir. Ne rien inventer.")
    defaut_projet = re.sub(r'^\d{3}\.\s*', '', projet_nom)
    defaut_projet = re.sub(r'\s*\(.*\)\s*$', '', defaut_projet).strip()
    projet = demander("Projet", defaut_projet)
    client = demander("Client", infos["client"] or defaut_projet)
    adresse = demander("Adresse du chantier", infos["adresse"])
    travaux = demander("Type de travaux", infos["travaux"])
    if not adresse:
        print("  (adresse laissee vide — elle n'apparaitra pas dans le courriel)")

    # ---- 4. les volets ------------------------------------------------
    # Le fichier du chantier, s'il existe, PRIME sur l'assemblage : il a ete
    # relu et corrige, on n'a pas a le refabriquer dans le dos de qui l'a relu.
    txt = lire_gabarits_projet(projet_dir)
    # (ancien, nouveau, nombre) si la signature du .txt a ete remplacee a la volee pour cet envoi
    # ; None sinon. Sert au recapitulatif, qui doit dire que ce qui part n'est plus exactement ce
    # que le fichier porte.
    sig_remplacee = None
    # Le lieu et le debut : seulement pour le gabarit. Le .txt du chantier porte
    # deja son texte entier, relu a la main.
    lieu = debut = ""
    if txt:
        volets = txt
        notes_projet = {}
    else:
        volets = lire_volets()
        notes_projet = lire_notes_projet(projet_dir)
        # Les 40 mots, comptes des que le lieu est tape : chaque volet propose,
        # le plan joint, sans la signature, comme l'arret plus bas.
        corps_gab = lire_gabarit()[1]

        def mesure(l, dbt):
            return [(d['volet'], mots(corps_courriel(d, projet, client, adresse, travaux,
                                                     ["plan.pdf"], "",
                                                     notes_projet.get(d['volet'], ""),
                                                     corps_gab, l, dbt)))
                    for d in volets]
        lieu, debut = demander_lieu_et_debut(adresse, mesure)
    titre("A quels fournisseurs ?")
    if txt:
        print("  Source : %s du chantier — %d courriel(s) deja rediges."
              % (GABARITS_TXT, len(txt)))
        print("  C'est ce texte qui part, mot pour mot. Pour le changer,")
        print("  ouvrez le .txt, corrigez, et relancez ce choix.")
        # On NOMME le signataire ici, avant tout choix : c'est le seul moment ou un poste qui
        # n'est pas celui du Dirigeant peut s'en apercevoir a temps.
        qui = {signataire_du_texte(d['corps']) for d in txt}
        qui.discard(None)
        if len(qui) == 1:
            sig_du_txt = qui.pop()
            sigs = lire_signatures()
            print("  SIGNATAIRE ecrit dans le fichier : %s"
                  % sigs[sig_du_txt].split(chr(10))[0])
            # On PROPOSE de le changer ici meme. Renvoyer l'utilisateur vers une ligne de
            # commande, c'est le renvoyer vers rien : il cree les brouillons avec la mauvaise
            # signature et s'en apercoit apres.
            noms = list(sigs)
            print("")
            print("  Enter pour le garder, ou choisissez qui signe :")
            for i, nm in enumerate(noms, 1):
                marque = " (celui du fichier)" if nm == sig_du_txt else ""
                print("   %2d. %s%s" % (i, sigs[nm].split(chr(10))[0], marque))
            r = demander("Signataire", "")
            if r:
                if not r.isdigit() or not 1 <= int(r) <= len(noms):
                    print("")
                    print("  Reponse illisible : %s. On garde %s."
                          % (r, sigs[sig_du_txt].split(chr(10))[0]))
                else:
                    choisi = noms[int(r) - 1]
                    if choisi != sig_du_txt:
                        faits = 0
                        for d in txt:
                            if sigs[sig_du_txt] in d['corps']:
                                d['corps'] = d['corps'].replace(
                                    sigs[sig_du_txt], sigs[choisi])
                                faits += 1
                        # Le fichier n'est PAS modifie : ce remplacement ne vaut que pour les
                        # brouillons de cet envoi. On le dit.
                        sig_remplacee = (sig_du_txt, choisi, faits)
                        print("")
                        print("  Signature remplacee dans %d courriel(s) : %s"
                              % (faits, sigs[choisi].split(chr(10))[0]))
                        print("  Le fichier .txt du chantier n'est PAS modifie - il")
                        print("  garde %s. Pour l'y changer aussi :"
                              % sigs[sig_du_txt].split(chr(10))[0])
                        print("     python scripts/gabarits_projet.py %s --signature %s --forcer"
                              % (projet_nom.split(".")[0], choisi))
        elif qui:
            print("  ATTENTION : plusieurs signataires dans le meme fichier : %s"
                  % ", ".join(sorted(qui)))
        else:
            print("  SIGNATAIRE : introuvable - la signature a ete reecrite a la main.")
            print("  Relisez la fin d'un courriel avant de creer les brouillons.")
        ecartes = [d for d in volets if d['sauter']]
        if ecartes:
            print("  Ecartes (SAUTER ou sans adresse) : %s"
                  % ", ".join(d["volet"] for d in ecartes))
        volets = [d for d in volets if not d['sauter']]
        if not volets:
            print("")
            print("  ARRET : tous les courriels du fichier sont ecartes.")
            return 1
    # En mode .txt, le texte du fichier part mot pour mot : parler ici de note
    # generique ou de note de chantier n'aurait pas de sens. Le courriel court
    # n'en porte aucune : ne pas laisser croire qu'elles partent.
    avec_notes = not txt and notes_partent(lire_gabarit()[1])
    if txt:
        pass
    elif not avec_notes:
        print("  Les notes (du chantier ou du catalogue) ne partent pas : le courriel")
        print("  court n'en porte aucune. Elles restent pour vous, a la relecture.")
    elif notes_projet:
        print("  Notes propres a ce chantier trouvees pour %d volet(s) : elles"
              % len(notes_projet))
        print("  remplaceront la note generique du gabarit. (*)")
    else:
        print("  Aucune note propre a ce chantier : la note generique du gabarit")
        print("  s'applique. Pour en ecrire : python scripts/analyser_plan.py")
    print("")
    print("    0. TOUS les fournisseurs (%d)" % len(volets))
    for i, d in enumerate(volets, 1):
        qui = d['entreprise'] or d['prenom'] or "?"
        etoile = " *" if avec_notes and d['volet'] in notes_projet else "  "
        print("   %2d.%s %-33s %-24s %s"
              % (i, etoile, d['volet'][:33], qui[:24], d['courriel']))
    print("\n   Exemples : 0 pour tous   ou   1,5,6")
    iv = choisir_numeros("Numero(s) du ou des volets", len(volets))
    choisis = [volets[i - 1] for i in iv]

    # ---- 5. la signature ----------------------------------------------
    # Un brouillon cree par COM n'herite JAMAIS de la signature d'Outlook :
    # sans ce choix, le courriel s'arrete sur une virgule.
    # En mode .txt la signature est DEJA dans le corps, ecrite a la generation :
    # en rajouter une la doublerait. Ce qu'on a relu est ce qui part.
    if txt:
        sig_type, sig_nom = "aucune", ""
        _q = {signataire_du_texte(d['corps']) for d in txt}
        _q.discard(None)
        if sig_remplacee:
            _sigs = lire_signatures()
            sig_libelle = "%s - REMPLACEE pour cet envoi (le .txt porte %s)" % (
                _sigs[sig_remplacee[1]].split(chr(10))[0],
                _sigs[sig_remplacee[0]].split(chr(10))[0])
        elif len(_q) == 1:
            sig_libelle = "%s - ecrite dans le .txt" % (
                lire_signatures()[_q.pop()].split(chr(10))[0])
        elif _q:
            sig_libelle = "PLUSIEURS dans le meme fichier : %s" % ", ".join(sorted(_q))
        else:
            sig_libelle = "inconnue - reecrite a la main dans le .txt"
        sig_texte = ""
    else:
        titre("Quelle signature ?")
        # Les signatures texte du profil de l'entreprise, une par role, le Dirigeant en tete ;
        # puis les signatures HTML de profiles/, s'il y en a.
        sigs_texte = lire_signatures()
        choix_sig = []
        for role, texte_sig in sigs_texte.items():
            choix_sig.append(("texte", role, "%s - %s (profil de l'entreprise)"
                              % (texte_sig.split("\n")[0], entreprise.NOM)))
        for nom in signatures_html():
            choix_sig.append(("html", nom, "profiles/signature_%s.html" % nom))
        choix_sig.append(("aucune", "", "aucune signature"))
        for i, (_, _, libelle) in enumerate(choix_sig, 1):
            print("   %2d. %s" % (i, libelle))
        isig = choisir_numeros("Numero de la signature", len(choix_sig),
                               permettre_tout=False)[0]
        sig_type, sig_nom, sig_libelle = choix_sig[isig - 1]
        sig_texte = sigs_texte.get(sig_nom, "") if sig_type == "texte" else ""

    # ---- 6. destinataire ----------------------------------------------
    titre("Destinataire")
    print("  Enter = les vrais fournisseurs. Sinon, une adresse d'essai qui")
    print("  remplacera tous les destinataires (pour un test).")
    essai = demander("Adresse d'essai", "")
    copie = demander("Mettre quelqu'un en copie (Cc)", "")

    # ---- 7. recapitulatif AVANT d'ecrire ------------------------------
    # Le gabarit se lit MAINTENANT, pas dans la boucle : une faute de frappe
    # dans un crochet doit arreter l'envoi avant le premier brouillon, pas
    # apres le septieme.
    gab_objet, gab_corps = lire_gabarit()
    if gab_corps:
        fautes = crochets_inconnus(gab_objet) + crochets_inconnus(gab_corps)
        if fautes:
            print("")
            print("  ARRET : Gabaritcourriel.md porte un crochet inconnu.")
            for f in fautes:
                print("     %s" % f)
            print("")
            print("  Ces crochets partiraient tels quels chez le fournisseur.")
            print("  Corrigez-les dans Gabaritcourriel.md, section")
            print("  « Les crochets, et comment ils se remplissent ».")
            return 1

    titre("Recapitulatif")
    print("  Projet      : %s" % projet)
    print("  Client      : %s" % client)
    print("  Adresse     : %s" % (adresse or "(vide)"))
    print("  Pieces      : %d fichier(s), %.2f Mo" % (len(plans), poids))
    for p in plans:
        print("                - %s" % os.path.basename(p))
    print("  Signature   : %s" % sig_libelle)
    if txt:
        print("  Texte       : %s du chantier (relu a la main)" % GABARITS_TXT)
    elif gab_corps:
        print("  Texte       : Gabaritcourriel.md")
    else:
        print("  Texte       : SECOURS - Gabaritcourriel.md illisible ou absent")
    if not txt:
        print("  Lieu        : %s" % lieu)
        print("  Debut       : vers %s" % debut)
    sans_couvre = [] if txt else [d['volet'] for d in choisis
                                  if not d.get('couvre')]
    if sans_couvre:
        print("  Sans couvre : %s" % ", ".join(sans_couvre))
        print("                (leur phrase dira « pour le volet <son nom> »)")
    # Le courriel court : 40 mots au plus, la signature a part — le .txt du chantier
    # aussi, qui a pu etre ecrit plus long. Au-dela, rien ne se cree sans --forcer.
    noms_pj = [os.path.basename(p) for p in plans]
    if txt:
        longs = [(d['volet'], mots_sans_signature(poser_piece_jointe(d['corps'], noms_pj)))
                 for d in choisis]
    else:
        longs = [
            (d['volet'], mots(corps_courriel(d, projet, client, adresse, travaux,
                                             noms_pj, "",
                                             notes_projet.get(d['volet'], ""), gab_corps,
                                             lieu, debut)))
            for d in choisis]
    longs = [(v, n) for v, n in longs if n > MOTS_MAX]
    if longs:
        print("  Trop long   : %s" % ", ".join("%s (%d mots)" % x for x in longs))
        if txt:
            print("                (40 au plus : les raccourcir dans le .txt, ou le refaire au")
            print("                court : python scripts/gabarits_projet.py %s --forcer)"
                  % projet_nom[:3])
        else:
            print("                (40 au plus : raccourcir le lieu, ou le `couvre` du volet)")
        if forcer:
            print("                --forcer : ils seront crees quand meme.")
    print("  Brouillons  : %d" % len(choisis))
    for d in choisis:
        if txt:
            src = "texte du .txt"
        elif not avec_notes:
            src = "court, sans note"
        else:
            src = "note du chantier" if d['volet'] in notes_projet else "note generique"
        print("                - %-34s %-30s %s"
              % (d['volet'][:34], essai or d['courriel'], src))
    if copie:
        print("  Copie (Cc)  : %s" % copie)
    if essai:
        print("\n  MODE ESSAI : aucun fournisseur ne sera vise.")
    print("")
    if longs and not forcer:
        print("  ARRET : %d courriel(s) de plus de 40 mots (le courriel court)."
              % len(longs))
        print("  Rien n'a ete cree. Pour les creer quand meme, relancez avec --forcer :")
        print("     python scripts/demande_soumission.py --forcer")
        return 1
    if demander("Creer ces brouillons ? (o/N)", "N").lower() not in ("o", "oui"):
        print("  Rien n'a ete cree.")
        return 0

    # ---- 8. creation ---------------------------------------------------
    titre("Creation")
    noms_plans = [os.path.basename(p) for p in plans]
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    faits, rates = [], []
    for d in choisis:
        if txt:
            # Le texte du fichier, mot pour mot. Seul [Pièce jointe] se remplit.
            sujet = d['objet'] or ("Demande de prix — %s — %s" % (projet, d['volet']))
            corps = poser_piece_jointe(d['corps'], noms_plans)
        else:
            vals = valeurs_courriel(d, projet, client, adresse, travaux, noms_plans,
                                    sig_texte, notes_projet.get(d['volet'], ""),
                                    lieu, debut)
            sujet = objet_courriel(gab_objet, vals)
            corps = corps_courriel(d, projet, client, adresse, travaux,
                                   noms_plans, sig_texte,
                                   notes_projet.get(d['volet'], ""), gab_corps,
                                   lieu, debut)
        cmd = [sys.executable, OUTLOOK, "draft",
               "--to", essai or d['courriel'],
               "--subject", sujet,
               "--body", corps,
               "--attach"] + plans
        if sig_type == "html":
            cmd += ["--signature", sig_nom]
        if copie:
            cmd += ["--cc", copie]
        p = subprocess.run(cmd, capture_output=True, text=True,
                           encoding='utf-8', errors='replace', env=env, cwd=RACINE)
        if p.returncode != 0:
            print("   ECHEC  %-34s %s" % (d['volet'][:34], (p.stderr or "").strip()[:90]))
            rates.append(d['volet'])
            continue
        try:
            json.loads(p.stdout)
        except Exception:
            print("   ECHEC  %-34s sortie illisible" % d['volet'][:34])
            rates.append(d['volet'])
            continue
        print("   ok     %-34s %s" % (d['volet'][:34], essai or d['courriel']))
        faits.append(d['volet'])

    titre("Termine")
    print("  %d brouillon(s) cree(s)%s." % (
        len(faits), (", %d en echec" % len(rates)) if rates else ""))
    print("")
    print("  Ils sont dans le dossier Brouillons d'Outlook. RIEN N'A ETE ENVOYE.")
    # Ici le signataire EST connu : on le nomme, c'est plus utile qu'un « vous » — surtout quand
    # on signe pour quelqu'un d'autre.
    if sig_libelle:
        print("  Relisez-les, puis cliquez Envoyer. Ils partiront signes %s."
              % sig_libelle.split(" - ")[0])
    else:
        print("  Relisez-les, puis cliquez Envoyer.")
    print("")
    print("  Les soumissions recues se rangent ensuite sous")
    print("  « 02. Soumissions fournisseurs », dans la section du corps de metier.")
    return 0 if not rates else 1


if __name__ == "__main__":
    sys.exit(main())
