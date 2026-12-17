#!/usr/bin/env python3
"""revenus_base.py — les factures CLIENTS (les revenus) dans la base en ligne : chercher, inscrire.

Le pendant de compta_base.py pour l'argent qui ENTRE : une facture ÉMISE par l'entreprise à un client (acompte,
versement progressif, finale, extra — les PDF des dossiers « 08. Acompte client ») s'inscrit dans la Comptabilité
d'Entrepreneur Général (la page /comptabilite/, onglet « Factures clients »), à part des factures reçues des
fournisseurs : table compta_revenus, routes /api/compta/revenus… Même jeton (celui d'Eve, acces_base.py), même
serveur (l'adresse du profil de l'entreprise), mêmes règles de chemin et de montants que compta_base.py, dont ce
script reprend les fonctions. Éric, le comptable des projets, en est l'écrivain ; la Comptabilité décide.

    python scripts/revenus_base.py chercher [--numero N] [--chantier X] [--date AAAA-MM] [--retirees]
    python scripts/revenus_base.py inscrire --qui "Éric (comptable, <poste>)" --numero F-0001 --date AAAA-MM-JJ \\
        --chantier "client exemple" --sorte acompte --objet "1er versement" \\
        --sous-total … --tps … --tvq … --total … --confiance sur \\
        --chemin "Dossier Clients\\101. …\\08. Acompte client\\Facture F-0001.pdf"          # simulation
    … puis la même commande avec --ecrire

⚠️ UNE FACTURE ÉMISE NE PASSE JAMAIS PAR `compta_base.py inscrire` : ce serait une dépense, et elle s'y compterait
comme telle. Les deux tables sont séparées, et leurs routes aussi.

Une facture émise par le module Facturation (/comptabilite/facturation) est déjà dans la base : la vérifier
(`chercher`) ; `inscrire` ne sert qu'à une facture faite hors du module.

⚠️ La facture se LIT sur le PDF, jamais ailleurs : les scans de l'entreprise n'ont aucune couche texte — `pypdf` ne
sort rien, il faut passer par l'image (le PDF d'un scan à l'envers se lit à l'envers). Aucun montant n'est inventé :
une case illisible reste vide (« inconnu »), jamais zéro, et la note le dit. Les montants que le papier porte doivent
se recouper (sous-total + TPS + TVQ = total ; TPS 5 %, TVQ 9,975 % du sous-total) : `inscrire` le contrôle et le dit.

Le contrat du serveur pour les factures clients :
  - la CLÉ est le numéro de la facture, du texte (« 0001 », jamais le nombre 1), unique sans égard à la casse,
    retirées comprises ;
  - champs : numero, date (AAAA-MM-JJ), chantier (écrit comme la base l'écrit déjà pour les factures
    fournisseurs : la marge par chantier se calcule par lui), sorte (acompte, progressive, finale, extra, ou
    vide pour une autre), objet (texte court), sous_total, tps, tvq, total (« 0.00 », point décimal), encaissee
    (AAAA-MM-JJ ; vide : « à recevoir »), verifie, confiance, note, chemin (relatif au dossier partagé) ;
  - rien ne se supprime ; une facture que la page a écrite en dernier n'est plus modifiée par ce script
    (« protégée ») ; une facture retirée reste retirée ; ni le numéro ni le PDF d'une autre facture ;
  - le PDF part par /api/compta/pieces, sous son chemin, comme celui d'une facture fournisseur.
  - « encaissee » : la date où le paiement a été REÇU. Ne jamais la deviner : sans preuve, la facture reste
    « à recevoir » — ce n'est pas une erreur, la page se corrige en un clic.

Simulation par défaut ; `--ecrire` écrit, relit la facture en base et envoie le PDF. Le jeton ne s'affiche jamais :
c'est celui d'Eve, lu par acces_base.py (`Equipe_IA\\acces_base.env`), comme pour compta_base.py.
"""
import argparse
import json
import os
import sys
import unicodedata
from collections import OrderedDict
from decimal import ROUND_HALF_UP, Decimal

# Pas de __pycache__ dans OneDrive : un fichier de plus à synchroniser, sur chaque poste.
sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import compta_base as cb  # noqa: E402 — le jeton, le serveur, les chemins et les montants sont les siens
import entreprise  # noqa: E402

ROUTE_REVENUS = "/api/compta/revenus"
ROUTE_IMPORT = ROUTE_REVENUS + "/import"
SORTES = ("acompte", "progressive", "finale", "extra", "autre")  # « autre » s'écrit vide dans la base
CHAMPS = ("date", "chantier", "numero", "sorte", "objet", "sous_total", "tps", "tvq", "total", "encaissee",
          "verifie", "confiance", "note", "chemin")
TPS_TAUX = Decimal("0.05")
TVQ_TAUX = Decimal("0.09975")
CENT = Decimal("0.01")
PAGE = cb.SITE + "/comptabilite/"
QUI_MAX = cb.QUI_MAX


# ------------------------------------------------------------ le serveur

def revenus_de_la_base(url, cle_jeton, retirees=False):
    """GET /api/compta/revenus : les factures clients, telles que la base les rend (retirées comprises avec
    retirees=True, chacune marquée « retiree »).
    """
    statut, rep = cb.appeler(url, cle_jeton, "GET", ROUTE_REVENUS + ("?retirees=1" if retirees else ""))
    if statut == 404:
        raise cb.Arret("404 : ce serveur n'a pas les routes des factures clients (%s) — elles ne sont pas "
                       "déployées, ou --url se trompe de serveur." % ROUTE_REVENUS)
    if statut != 200:
        raise cb.Arret(cb.refus(statut, rep))
    if not isinstance(rep, dict) or not isinstance(rep.get("factures"), list):
        raise cb.Arret("factures clients de la base illisibles : %s" % cb.apercu(rep))
    return [x for x in rep["factures"] if isinstance(x, dict)]


def importer_une(url, cle_jeton, source, f, simulation):
    """POST /api/compta/revenus/import pour UNE facture : la réponse du serveur, contrôlée."""
    corps = json.dumps({"source": source, "factures": [f]}, ensure_ascii=False,
                       separators=(",", ":")).encode("utf-8")
    if len(corps) > cb.LIMITE_CORPS:
        raise cb.Arret("l'envoi pèse %d octets, au-delà des %d que le serveur accepte." % (len(corps), cb.LIMITE_CORPS))
    route = ROUTE_IMPORT + ("?simulation=1" if simulation else "")
    # Une simulation n'écrit rien : la rejouer est toujours sans danger. Une écriture, non : on le dit.
    statut, rep = cb.appeler(url, cle_jeton, "POST", route, corps, rejouable=simulation)
    if not 200 <= statut < 300:
        raise cb.Arret(cb.refus(statut, rep))
    cb.controler_import(rep, simulation, 1, 1)
    return rep


# ------------------------------------------------------------ la facture tapée à la commande

def numero_permis(c):
    """Ce qu'un numéro de facture admet (PERMIS_NUMERO de compta.js) : des lettres latines, les chiffres 0 à 9,
    l'espace et . - _ / # ( ) ' + & :
    """
    return (c in " .-_/#()'+&:" or "0" <= c <= "9"
            or (c.isalpha() and unicodedata.name(c, "").startswith("LATIN")))


def facture_saisie(a):
    """La facture tapée à la commande, ramenée au contrat : (facture, motifs de refus)."""
    motifs = []
    f = OrderedDict()
    f["date"] = cb.essayer(motifs, cb.date_iso, a.date, "date")
    f["chantier"] = cb.texte(a.chantier)
    f["numero"] = unicodedata.normalize("NFC", cb.texte(a.numero))
    f["sorte"] = "" if a.sorte == "autre" else a.sorte
    f["objet"] = cb.texte(a.objet)
    for k in cb.MONTANTS:
        d = cb.essayer(motifs, cb.montant, getattr(a, k), k)
        f[k] = cb.texte_montant(d)
    encaissee = cb.texte(a.encaissee)
    f["encaissee"] = cb.essayer(motifs, cb.date_iso, encaissee, "encaissée") if encaissee else None
    f["verifie"] = cb.texte(a.verifie)
    f["confiance"] = cb.texte(a.confiance)
    f["note"] = cb.texte(a.note)
    brut = cb.texte(a.chemin)
    f["chemin"] = cb.essayer(motifs, cb.chemin_canonique, brut, "chemin") if brut else ""
    if not brut:
        motifs.append("chemin vide — le PDF de la facture part toujours avec elle")

    if not f["numero"]:
        motifs.append("numéro vide : c'est la clé d'une facture client")
    elif "|" in f["numero"]:
        motifs.append("le numéro contient « | », qu'un numéro de facture n'admet pas")
    else:
        mauvais = next((c for c in f["numero"] if not numero_permis(c)), None)
        if mauvais:
            motifs.append("le numéro contient « %s » (U+%04X) : des lettres, des chiffres de 0 à 9, l'espace "
                          "et . - _ / # ( ) ' + & : seulement" % (mauvais, ord(mauvais)))
    if len(f["numero"].encode("utf-8", "surrogatepass")) > cb.CLE_MAX:
        motifs.append("numéro trop long (%d octets au plus)" % cb.CLE_MAX)
    if not f["chantier"]:
        motifs.append("chantier vide — écrit comme la base l'écrit déjà (voir `chercher`)")
    for champ in ("chantier", "numero", "objet", "verifie", "confiance", "note", "chemin"):
        v = f[champ] or ""
        defaut = cb.defaut_texte(champ, v)
        if defaut:
            motifs.append(defaut)
        elif champ == "objet" and cb.longueur_js(v) > cb.TEXTE_MAX:
            motifs.append("« objet » dépasse %d caractères — le serveur le refuserait" % cb.TEXTE_MAX)
    return f, motifs


def montants_de(f):
    return [None if f.get(k) in (None, "") else Decimal(f[k]) for k in cb.MONTANTS]


def verifier_montants(f):
    """Ce que les montants disent d'eux-mêmes : [(signe, phrase)]. Un écart ne bloque rien — il demande de
    relire le papier —, mais il se dit.
    """
    st, tps, tvq, total = montants_de(f)
    lignes = []
    if None not in (st, tps, tvq, total):
        somme = st + tps + tvq
        if somme == total:
            lignes.append(("✓", "sous-total + TPS + TVQ = total (%s $)" % cb.argent(total)))
        else:
            lignes.append(("⚠️", "sous-total + TPS + TVQ = %s $, et le total écrit est %s $ (écart %s $) : "
                                 "relire le papier" % (cb.argent(somme), cb.argent(total), cb.argent(total - somme))))
    for nom, valeur, taux, pct in (("TPS", tps, TPS_TAUX, "5 %"), ("TVQ", tvq, TVQ_TAUX, "9,975 %")):
        if st is None or valeur is None:
            continue
        attendu = (st * taux).quantize(CENT, rounding=ROUND_HALF_UP)
        if abs(valeur - attendu) <= CENT:
            lignes.append(("✓", "%s = %s du sous-total, à un cent près" % (nom, pct)))
        else:
            lignes.append(("⚠️", "%s = %s $, mais %s du sous-total ferait %s $ : taxe exempte, ou à relire"
                           % (nom, cb.argent(valeur), pct, cb.argent(attendu))))
    for nom, valeur in (("sous-total", st), ("TPS", tps), ("TVQ", tvq), ("total", total)):
        if valeur is None:
            lignes.append(("⚠️", "%s inconnu — laissé vide, jamais inventé" % nom))
    return lignes


def afficher(f, retrait="  "):
    """Une facture, champ par champ — ses montants compris : c'est elle qu'on relit."""
    m = lambda k: "—" if f.get(k) in (None, "") else cb.argent(Decimal(f[k])) + " $"  # noqa: E731
    print("%snuméro      %s  (la clé)" % (retrait, f.get("numero") or "—"))
    print("%sdate        %s" % (retrait, f.get("date") or "—"))
    print("%schantier    %s" % (retrait, f.get("chantier") or "—"))
    print("%ssorte       %s · %s" % (retrait, f.get("sorte") or "autre", f.get("objet") or "—"))
    print("%smontants    sous-total %s · TPS %s · TVQ %s · total %s"
          % (retrait, m("sous_total"), m("tps"), m("tvq"), m("total")))
    print("%sencaissée   %s" % (retrait, f.get("encaissee") or "non — à recevoir"))
    print("%sfiabilité   %s · vérifiée %s" % (retrait, f.get("confiance") or "—", f.get("verifie") or "non"))
    if f.get("note"):
        print("%snote        %s" % (retrait, f["note"]))
    print("%spièce       %s" % (retrait, f.get("chemin") or "—"))
    if f.get("chemin"):
        print("%slien        %s" % (retrait, cb.lien_sharepoint(f["chemin"])))


def meme_champ(champ, a, b):
    """Le même champ des deux côtés ? Un montant vide est « inconnu », jamais zéro."""
    if champ in cb.MONTANTS:
        vide = (a in (None, ""), b in (None, ""))
        if any(vide):
            return vide[0] == vide[1]
        return cb.decimal_souple(a) == cb.decimal_souple(b)
    if champ == "encaissee":
        return (a or None) == (b or None)
    nfc = lambda v: unicodedata.normalize("NFC", cb.texte(v))  # noqa: E731
    return nfc(a) == nfc(b)


def controler(a, f, revenus, depenses):
    """Les contrôles de `inscrire` contre la base, dits un à un : rend ce qui bloquerait --ecrire."""
    bloquants = []
    print("\n  Contrôles")
    for signe, phrase in verifier_montants(f):
        print("    %s %s" % (signe, phrase))
    if f.get("encaissee") and f.get("date") and f["encaissee"] < f["date"]:
        print("    ⚠️ encaissée le %s, avant la date de la facture (%s)" % (f["encaissee"], f["date"]))

    if cb.piece_existe(f["chemin"]):
        print("    ✓ pièce présente sur ce poste")
    elif a.sans_piece:
        print("    ⚠️ pièce introuvable sur ce poste — acceptée quand même (--sans-piece)")
    else:
        print("    ✗ pièce introuvable sur ce poste, sous %s" % cb.GENERAL)
        bloquants.append("pièce introuvable : ranger d'abord le PDF à ce chemin — ou --sans-piece, si elle "
                         "viendra plus tard")
    segs = f["chemin"].split("\\")
    if len(segs) >= 3 and "acompte client" not in cb.nom_simple(segs[-2]) and "acompte" not in cb.nom_simple(segs[-2]):
        print("    ⚠️ la pièce n'est pas rangée sous « 08. Acompte client » (%s)" % segs[-2])

    # Le chantier s'écrit comme la base l'écrit : les sommaires regroupent à l'écriture exacte, et la marge par
    # chantier rapproche les revenus des dépenses par ce nom.
    ecritures = [x.get("chantier") for x in depenses + revenus if not x.get("retiree")]
    present, proches = cb.reperer(f["chantier"], ecritures)
    dits = ", ".join("« %s »" % p for p in proches)
    if present:
        n_dep = sum(1 for x in depenses if cb.nom_simple(x.get("chantier")) == cb.nom_simple(f["chantier"]))
        n_rev = sum(1 for x in revenus if cb.nom_simple(x.get("chantier")) == cb.nom_simple(f["chantier"]))
        print("    ✓ chantier « %s », tel que la base l'écrit (%d facture(s) fournisseur, %d facture(s) client)"
              % (f["chantier"], n_dep, n_rev))
    elif a.nouveau_chantier:
        print("    ⚠️ chantier « %s » absent de la base — écrit tel quel (--nouveau-chantier)%s"
              % (f["chantier"], " ; proches : " + dits if dits else ""))
    else:
        print("    ✗ chantier « %s » absent de la base%s" % (f["chantier"], " — elle écrit : " + dits if dits else ""))
        bloquants.append("chantier « %s » inconnu de la base%s : reprendre son écriture, sinon la marge par "
                         "chantier en ferait deux — ou --nouveau-chantier s'il est vraiment nouveau"
                         % (f["chantier"], " (%s)" % dits if dits else ""))
    if len(segs) >= 2 and cb.nom_simple(f["chantier"]) and cb.nom_simple(f["chantier"]) not in cb.nom_simple(segs[1]):
        print("    ⚠️ le chantier « %s » ne se lit pas dans le dossier de la pièce « %s » : bon chantier ?"
              % (f["chantier"], segs[1]))

    numero = f["numero"].casefold()
    memes = [x for x in revenus if cb.texte(x.get("numero")).casefold() == numero]
    if not memes:
        print("    ✓ numéro « %s » pas encore en base" % f["numero"])
    for x in memes[:3]:
        print("    · numéro « %s » déjà en base : %s · %s · total %s%s" % (
            x.get("numero"), x.get("date"), x.get("chantier") or "—",
            "—" if x.get("total") in (None, "") else cb.argent(cb.decimal_souple(x["total"])) + " $",
            " · RETIRÉE" if x.get("retiree") else ""))
    return bloquants


def cmd_inscrire(a):
    url, d_ou_url = cb.adresse(a.url)
    simulation = not a.ecrire
    qui = cb.texte(a.qui)
    if not qui or cb.longueur_js(qui) > QUI_MAX or any(ord(ch) < 32 for ch in qui):
        raise cb.Arret("--qui : le nom de qui demande la saisie (« Éric (comptable, <poste>) », « <Prénom> (par "
                       "Claude) »), %d caractères au plus." % QUI_MAX)
    poste = (entreprise.cle_du_poste_de_la_session() or os.environ.get("COMPUTERNAME") or "?")[:40]
    source = "saisie de %s — revenus_base.py inscrire, poste %s" % (qui, poste)
    f, motifs = facture_saisie(a)
    print("Inscrire une facture CLIENT — %s" % ("SIMULATION : rien ne sera écrit" if simulation
                                                else "ÉCRITURE dans la base"))
    print("  serveur : %s (%s)" % (url, d_ou_url))
    print("  source  : %s" % source)
    if motifs:
        for motif in motifs:
            print("  ✗ %s" % motif)
        raise cb.Arret("facture refusée — rien n'est envoyé. Corriger la saisie, puis relancer.")
    print()
    afficher(f)
    cle_jeton, d_ou_jeton = cb.jeton()
    print("  jeton   : %s (jamais affiché)" % d_ou_jeton)

    revenus = revenus_de_la_base(url, cle_jeton, retirees=True)
    depenses, _ = cb.factures_de_la_base(url, cle_jeton)
    depenses = [x for x in depenses if isinstance(x, dict)]
    bloquants = controler(a, f, revenus, depenses)
    rep = importer_une(url, cle_jeton, source, f, simulation=True)
    mot, pourquoi = cb.verdict(rep)
    print("\n  Le serveur (simulation) : la facture serait %s." % mot)
    if pourquoi:
        print("      %s" % pourquoi)
    avant = next((x for x in revenus if cb.texte(x.get("numero")).casefold() == f["numero"].casefold()), None)
    if mot == "MODIFIÉE" and avant:
        for c in CHAMPS:
            if not meme_champ(c, avant.get(c), f[c]):
                print("      %-12s %s  →  %s" % (c, avant.get(c) if avant.get(c) not in (None, "") else "—",
                                                 f[c] if f[c] not in (None, "") else "—"))
    if mot == "INCHANGÉE":
        print("  Déjà en base, identique : rien à écrire.")
        if not simulation:
            cb.ranger_piece(url, cle_jeton, f["chemin"])
        return 0
    if mot in ("REFUSÉE", "ILLISIBLE"):
        print("  Rien n'est écrit : corriger la saisie d'après la réponse du serveur.")
        return 1
    if mot not in ("AJOUTÉE", "MODIFIÉE"):
        print("  Rien ne s'écrira par cette voie : c'est la page qui tranche (%s)." % PAGE)
        return 1
    if bloquants:
        print("\n  %s — rien n'est écrit :" % ("--ecrire serait refusé" if simulation else "Refusé"))
        for b in bloquants:
            print("    - %s" % b)
        return 1
    if simulation:
        print("\n  (simulation — rien n'a été écrit ; la même commande avec --ecrire pour de vrai)")
        return 0

    rep = importer_une(url, cle_jeton, source, f, simulation=False)
    mot, pourquoi = cb.verdict(rep)
    print("\n  Écrit par le serveur : la facture est %s." % mot)
    if pourquoi:
        print("      %s" % pourquoi)
    if mot not in ("AJOUTÉE", "MODIFIÉE", "INCHANGÉE"):
        return 1
    en_base = next((x for x in revenus_de_la_base(url, cle_jeton)
                    if cb.texte(x.get("numero")).casefold() == f["numero"].casefold()), None)
    if en_base is None:
        print("  ⚠️ relue en base : le numéro est introuvable — vérifier dans la page (%s)." % PAGE)
        return 1
    ecarts = [c for c in CHAMPS if not meme_champ(c, f[c], en_base.get(c))]
    if ecarts:
        print("  ⚠️ relue en base : %s diffère(nt) de la saisie — vérifier dans la page (%s)."
              % (", ".join(ecarts), PAGE))
        return 1
    print("  Relue en base : identique à la saisie.")
    cb.ranger_piece(url, cle_jeton, f["chemin"])
    print("  Page : %s (onglet « Factures clients »)" % PAGE)
    return 0


def cmd_chercher(a):
    url, d_ou_url = cb.adresse(a.url)
    cle_jeton, _ = cb.jeton()
    toutes = revenus_de_la_base(url, cle_jeton, retirees=a.retirees)
    numero, date = cb.texte(a.numero).casefold(), cb.texte(a.date)
    chantier = cb.nom_simple(cb.texte(a.chantier))

    def garde(x):
        return ((not numero or numero in cb.texte(x.get("numero")).casefold())
                and (not chantier or chantier in cb.nom_simple(x.get("chantier")))
                and (not date or cb.texte(x.get("date")).startswith(date)))

    trouvees = [x for x in toutes if garde(x)]
    print("Chercher dans les factures clients — %s (%s)" % (url, d_ou_url))
    print("  %d facture(s) client sur %d%s" % (len(trouvees), len(toutes), ", retirées comprises" if a.retirees else ""))
    for x in trouvees[:a.limite]:
        t = lambda k: "—" if x.get(k) in (None, "") else cb.argent(cb.decimal_souple(x[k])) + " $"  # noqa: E731
        print("  %s · n° %s · %s · %s%s" % (x.get("date"), x.get("numero"), x.get("chantier") or "—",
                                          x.get("sorte") or "autre", " · RETIRÉE" if x.get("retiree") else ""))
        print("      %s · sous-total %s · total %s · %s" % (
            x.get("objet") or "—", t("sous_total"), t("total"),
            ("encaissée le %s" % x["encaissee"]) if x.get("encaissee") else "à recevoir"))
        if x.get("chemin"):
            print("      %s" % cb.lien_sharepoint(x["chemin"]))
    if len(trouvees) > a.limite:
        print("  … et %d autre(s) : --limite N pour en voir plus." % (len(trouvees) - a.limite))
    return 0


def main():
    for flux in (sys.stdout, sys.stderr):
        try:
            flux.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            pass
    p = argparse.ArgumentParser(description=__doc__.strip().split("\n")[0])
    p.add_argument("--url", default=None,
                   help="le serveur : l'adresse du profil de l'entreprise (%s), que --url ne peut que redire ; "
                        "en essai (EG_SITE), le serveur d'essai de ce poste" % cb.SITE)
    s = p.add_subparsers(dest="cmd", required=True)

    sp = s.add_parser("inscrire", help="UNE facture client dans la base, ajoutée ou corrigée sous son numéro "
                                       "(simulation par défaut)")
    sp.add_argument("--qui", required=True,
                    help="qui demande la saisie : « Éric (comptable, <poste>) », « <Prénom> (par Claude) »… — "
                         "gardé au journal")
    sp.add_argument("--numero", required=True, help="le numéro de la facture émise (« F-0001 ») : la clé")
    sp.add_argument("--date", required=True, help="AAAA-MM-JJ, la date de la facture")
    sp.add_argument("--chantier", required=True, help="écrit comme la base l'écrit déjà (voir `chercher` "
                                                      "et `compta_base.py chercher`)")
    sp.add_argument("--sorte", required=True, choices=SORTES, help="acompte, progressive, finale, extra ou autre")
    sp.add_argument("--objet", default="", help="texte court : « 1er versement », « 2e acompte »…")
    for nom, quoi in (("--sous-total", "le sous-total"), ("--tps", "la TPS"), ("--tvq", "la TVQ"),
                      ("--total", "le total")):
        sp.add_argument(nom, default=None,
                        help="%s, « 1234.56 » ; vide = inconnu, jamais inventé" % quoi)
    sp.add_argument("--encaissee", default="",
                    help="AAAA-MM-JJ, la date où le paiement a été REÇU ; vide : à recevoir. Jamais devinée")
    sp.add_argument("--confiance", required=True, choices=cb.FIABILITES,
                    help="la fiabilité de la lecture de la pièce")
    sp.add_argument("--chemin", required=True,
                    help="le PDF, relatif au dossier partagé : « Dossier Clients\\…\\08. Acompte client\\x.pdf » ; "
                         "un chemin complet est ramené de lui-même")
    sp.add_argument("--note", default="", help="pourquoi, d'où vient la lecture, ce qui reste à voir")
    sp.add_argument("--verifie", default="", help="« oui » seulement si la Comptabilité l'a vérifiée elle-même, à la "
                                                  "main : aucune session ne le coche")
    sp.add_argument("--ecrire", action="store_true",
                    help="écrire pour de vrai ; le PDF de la facture part ensuite dans la base")
    sp.add_argument("--nouveau-chantier", action="store_true",
                    help="accepter un chantier que la base n'écrit pas encore ainsi")
    sp.add_argument("--sans-piece", action="store_true", help="accepter une pièce introuvable sur ce poste")
    sp.add_argument("--url", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    sp.set_defaults(fn=cmd_inscrire)

    sp = s.add_parser("chercher", help="lire les factures clients de la base, sans rien écrire")
    sp.add_argument("--numero", default="", help="tout ou partie du numéro")
    sp.add_argument("--chantier", default="", help="tout ou partie du nom, sans égard aux accents")
    sp.add_argument("--date", default="", help="AAAA, AAAA-MM ou AAAA-MM-JJ")
    sp.add_argument("--retirees", action="store_true", help="les factures retirées dans la page aussi")
    sp.add_argument("--limite", type=int, default=30, help="combien en montrer (30 par défaut)")
    sp.add_argument("--url", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    sp.set_defaults(fn=cmd_chercher)

    a = p.parse_args()
    try:
        code = a.fn(a)
    except cb.Arret as e:
        sys.stdout.flush()
        print("\n⚠️  %s" % e, file=sys.stderr)
        code = 1
    sys.exit(code)


if __name__ == "__main__":
    main()
