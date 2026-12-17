"""verifier_fournisseur.py — La vérification finale avant chaque envoi à un fournisseur.

Avant qu'un courriel parte chez un fournisseur — une demande de prix, une réponse, une liste, un plan —, celui qui le
présente ou l'envoie (l'Eve du poste, ou la Clara du projet) le relit en entier contre les règles des demandes de prix
et le fichier vivant du projet, chaque fait contre sa pièce. Ce script fait la partie mécanique, en lecture seule (il ne
change ni n'envoie rien) ; la relecture reste à la personne qui présente le brouillon. Il relève :
  - un chiffre dans la demande : une quantité, une surface, une longueur — le plan joint fait foi, et le fournisseur
    prend ses quantités au plan, c'est lui qui en répond ; sauf une demande qui EST une liste de matériaux (--liste :
    ses quantités restent dans la liste jointe, pas dans le courriel) ; des quantités « provisoires » ;
  - notre numéro de projet (« 101. ») : à un fournisseur, l'adresse du chantier, jamais notre numéro ;
  - plus de 40 mots avant la signature : à un fournisseur, une à trois phrases ;
  - aucune pièce jointe, aucun PDF : jamais sans le plan « pour construction », à sa dernière révision (sauf une
    relance dans le fil d'une demande qui l'avait déjà : à vérifier à la main) ;
  - un plan « pour approbation » (par son nom) : il ne part jamais chez un fournisseur (mentions_plans.py lit le plan
    lui-même : demande_soumission.py le fait avant de joindre un plan).

    python -X utf8 scripts/verifier_fournisseur.py --id <EntryID du brouillon>
    python -X utf8 scripts/verifier_fournisseur.py --texte-fichier F [--a adresse@fournisseur] [--joint "nom.pdf" ...]
    python -X utf8 scripts/verifier_fournisseur.py --id <EntryID> --liste      # une liste de matériaux

`--id` lit le brouillon dans Outlook (sans rien y changer) : la session ne le lance que sur SON poste, pour un brouillon
qu'elle vient de préparer.

Code de sortie : 0 rien relevé ; 1 au moins un point À REVOIR ; 2 un REFUS (le brouillon ne se présente pas tel quel :
sans destinataire, par exemple).
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import entreprise  # noqa: E402

UNITES = (r"pi²|pi2|pi\.? ?ca\b|pieds? carrés?|pi\.? ?lin\b|pieds? lin[ée]aires?|pi\b|pieds?\b|po\b|pouces?|mm\b|cm\b|"
          r"m²|m2\b|m\b|mètres?|verges?|vg\b|tonnes?|kg\b|lb\b|livres?\b|sacs?\b|boîtes?\b|rouleaux?\b|feuilles?\b|"
          r"pièces?\b|morceaux?\b|mcx\b|unités?\b|madriers?\b|panneaux?\b|chevrons?\b|poutrelles?\b|fermes?\b|arrêts?\b|"
          r"pieux\b|colonnes?\b|portes?\b|fenêtres?\b|longueurs?\b")
QUANTITE = re.compile(r"(?<![\d/x×])\b\d[\d\s]*(?:[.,]\d+)?\s*(?:%s)" % UNITES, re.I)
ENVIRON = re.compile(r"\b(environ|approx\.?|≈|quantité|qté)\s*:?\s*\d[\d ]*(?:[.,]\d+)?", re.I)
DIMENSION = re.compile(r"\b\d+\s*[x×]\s*\d+\b")  # « 2 x 12 » : le produit, pas une quantité
NUMERO_PROJET = re.compile(r"(?<![\d-])\b\d{3}\.\s|\bprojet\s+(?:no\.?|nº|n°)?\s*\d{3}\b", re.I)
MOTS_MAX = 40


def _signature():
    """Le début de la signature : « Cordialement », « -- », le nom de l'entreprise, ou le nom d'une personne du bureau
    (profil de l'entreprise)."""
    noms = [entreprise.nom_complet(p) for p in entreprise.personnes() if entreprise.nom_complet(p)]
    noms += [n for n in (entreprise.NOM, entreprise.NOM_COURT) if n and n != "l'entreprise"]
    alternance = "|".join(re.escape(n) for n in sorted(set(noms), key=len, reverse=True))
    return re.compile(r"^\s*(Cordialement|Salutations|--\s*$%s)" % ("|" + alternance if alternance else ""), re.I | re.M)


SIGNATURE = _signature()
# Le fil cité d'une réponse : sous lui, c'est le courriel d'avant, pas le nôtre (son « Merci. », ses mots).
FIL_CITE = re.compile(r"^\s*(?:From|De|Sent|Envoyé)\s*:|^\s*-{2,}\s*(?:Original Message|Message d'origine)|"
                      r"^\s*_{10,}\s*$|^\s*(?:Le|On)\s.+(?:a écrit|wrote)\s*:", re.I | re.M)


def corps_utile(texte):
    """Notre texte seul : avant la signature et le fil cité ; là-dedans, du début à « Merci. » (le gabarit)."""
    fin = len(texte)
    for rx in (SIGNATURE, FIL_CITE):
        s = rx.search(texte)
        if s and s.start() < fin:
            fin = s.start()
    texte = texte[:fin]
    m = re.search(r"^\s*Merci\.?\s*$", texte, re.M)
    return texte[:m.end()] if m else texte


def est_reponse(texte):
    return bool(FIL_CITE.search(texte))


def verifier(corps, destinataires="", copies="", joints=(), liste=False, avec_destinataires=False):
    """(à revoir, refus, notes, mots) ; `avec_destinataires` : les destinataires sont connus (un brouillon d'Outlook),
    leur absence est donc un refus."""
    revoir, refus, notes = [], [], []
    utile = corps_utile(corps)
    # 1. aucun chiffre : le plan joint fait foi
    sans_dim = DIMENSION.sub(" ", utile)
    q = [m.group(0).strip() for m in QUANTITE.finditer(sans_dim)] + [m.group(0).strip() for m in ENVIRON.finditer(sans_dim)]
    if q:
        revoir.append("un chiffre dans la demande (%s) : ni quantité, ni surface, ni longueur — le plan joint fait foi%s"
                      % ("; ".join(sorted(set(q))[:6]),
                         " ; une liste de matériaux garde ses quantités dans la liste jointe, pas dans le courriel"
                         if liste else ""))
    elif liste:
        notes.append("une liste de matériaux : ses quantités restent dans la liste jointe")
    if re.search(r"provisoire", utile, re.I):
        revoir.append("« provisoire » : pas de quantités provisoires dans une demande ; le fournisseur prend les siennes "
                      "au plan")
    # 2. notre numéro de projet
    m = NUMERO_PROJET.search(utile)
    if m:
        revoir.append("notre numéro de projet (« %s ») : à un fournisseur, l'adresse du chantier, jamais notre numéro"
                      % m.group(0).strip())
    # 3. court : un numéro compte pour un mot (« lot 1 234 567 », un mot) ; une ponctuation seule ne compte pas
    mots = len([w for w in re.findall(r"\S+", re.sub(r"(?<=\d) (?=\d)", "", utile)) if re.search(r"\w", w)])
    if mots > MOTS_MAX:
        revoir.append("%d mots avant la signature : %d au plus, à un fournisseur" % (mots, MOTS_MAX))
    # 4. l'adresse : un brouillon sans destinataire ne se présente pas ; un courriel « à un fournisseur » qui ne va qu'à
    # l'entreprise elle-même se dit
    adresses = re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", (destinataires + " " + copies).lower())
    if avec_destinataires and not adresses:
        refus.append("aucun destinataire : le brouillon ne se présente pas tel quel")
    if adresses and all(entreprise.est_de_l_entreprise(x) for x in adresses):
        notes.append("tous les destinataires sont de l'entreprise : est-ce bien un envoi à un fournisseur ?")
    # 5. le plan
    pdfs = [j for j in joints if j.lower().endswith(".pdf")]
    if not joints and est_reponse(corps):
        revoir.append("aucune pièce jointe, une réponse dans le fil : la demande d'origine avait-elle le plan « pour "
                      "construction », sa dernière révision ? À vérifier à la main")
    elif not joints:
        revoir.append("aucune pièce jointe : jamais sans le plan « pour construction », sa dernière révision — sauf une "
                      "relance dans le fil qui l'avait déjà")
    elif not pdfs and not liste:
        revoir.append("aucun PDF joint : le plan « pour construction » manque ?")
    for j in joints:
        if re.search(r"a?pprobation", j, re.I):
            revoir.append("« %s » : un plan « pour approbation » ne part jamais chez un fournisseur — le plan « pour "
                          "construction », à sa dernière révision" % j)
    return revoir, refus, notes, mots


def depuis_outlook(entry_id):
    import win32com.client
    ns = win32com.client.Dispatch("Outlook.Application").GetNamespace("MAPI")
    m = ns.GetItemFromID(entry_id)
    joints = [m.Attachments.Item(i + 1).FileName for i in range(m.Attachments.Count)]
    adresses = []  # les adresses réelles (un nom affiché, « Département des ventes », ne dit rien)
    for i in range(m.Recipients.Count):
        r = m.Recipients.Item(i + 1)
        try:
            adresses.append(r.PropertyAccessor.GetProperty("http://schemas.microsoft.com/mapi/proptag/0x39FE001F"))
        except Exception:
            adresses.append(r.Address or "")
    return m.Subject or "", m.Body or "", (m.To or "") + " " + " ".join(adresses), m.CC or "", joints


def regles():
    """Où relire les règles des demandes de prix, dans la trousse."""
    for rel in ("Clara\\consignes.md", "Fichiers vivants\\Soumissions\\Demandes de prix et fournisseurs.md"):
        if os.path.isfile(os.path.join(entreprise.RACINE, rel)):
            return rel
    return "les règles des demandes de prix (Clara\\CLAUDE.md)"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="La vérification finale avant un envoi à un fournisseur (voir l'en-tête).")
    ap.add_argument("--id", help="l'EntryID du brouillon d'Outlook")
    ap.add_argument("--texte-fichier", help="le texte du courriel, dans un fichier UTF-8")
    ap.add_argument("--a", default="", help="le destinataire (avec --texte-fichier)")
    ap.add_argument("--joint", action="append", default=[], help="une pièce jointe (avec --texte-fichier)")
    ap.add_argument("--liste", action="store_true",
                    help="la demande est une liste de matériaux : ses quantités sont dans la liste jointe")
    a = ap.parse_args()
    if a.id:
        sujet, corps, a_qui, cc, joints = depuis_outlook(a.id)
    elif a.texte_fichier:
        with open(a.texte_fichier, encoding="utf-8-sig") as f:
            corps = f.read()
        sujet, a_qui, cc, joints = "", a.a, "", a.joint
    else:
        ap.error("--id ou --texte-fichier")
    revoir, refus, notes, mots = verifier(corps, a_qui, cc, joints, a.liste, avec_destinataires=bool(a.id))
    print("Brouillon : %s" % (sujet or "(texte)"))
    print("À : %s%s ; %d mots avant la signature ; pièces : %s"
          % (a_qui.strip() or "—", (" ; Cc : " + cc) if cc else "", mots, ", ".join(joints) or "aucune"))
    for x in refus:
        print("REFUS     : " + x)
    for x in revoir:
        print("À REVOIR  : " + x)
    for x in notes:
        print("NOTE      : " + x)
    if not refus and not revoir:
        print("Rien relevé par l'outil.")
    print("Puis, à la main : le texte entier relu contre %s et le fichier vivant du projet, chaque fait contre sa pièce."
          % regles())
    sys.exit(2 if refus else (1 if revoir else 0))


if __name__ == "__main__":
    main()
