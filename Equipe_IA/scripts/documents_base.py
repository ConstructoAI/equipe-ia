#!/usr/bin/env python
"""Le module Documents d'EG : les documents pertinents d'un projet, pour l'équipe du chantier.

Les employés du chantier voient les Documents (rôle `employe` : Bon de travail, Documents, Calendrier). Donc :
- y vont : le plan à jour pour la construction, les détails techniques (ingénieur, technologue, fermes, poutrelles),
  les fiches de pose des produits retenus, le permis, les rapports de la GCR à corriger, les choix du client sans
  prix ;
- n'y vont jamais : un prix (contrat, soumission, facture, demande de prix), un plan « pour approbation » ou qui « ne
  doit pas servir à la construction », un document personnel.
Toujours la dernière révision, seule : l'ancienne s'y retire (`retirer`), et elle reste au dossier du projet.
Seuls les chantiers du Bon de travail ont des Documents (GET /documents/api/etat) ; ce script n'en crée pas.

    python scripts/documents_base.py etat [--projet NNN]
    python scripts/documents_base.py ajouter --projet NNN --fichier "<chemin>" [--nom "…"] [--ecrire]
    python scripts/documents_base.py retirer <id> [--ecrire]          # réversible 24 h (remettre <id>), puis EG l'efface du module ; l'original reste au dossier
    python scripts/documents_base.py remettre <id> [--ecrire]
    python scripts/documents_base.py renommer <id> --nom "…" [--ecrire]

Simulation par défaut ; --ecrire écrit. Le jeton d'Eve (acces_base.py). Un chemin relatif se lit depuis la racine du
dossier partagé (le dossier au-dessus de Equipe_IA).
"""
import argparse
import hashlib
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
RACINE = os.path.dirname(os.path.dirname(ICI))  # <Partage>

# Là où vivent les prix : un fichier de ces dossiers ne part qu'avec --sans-prix-verifie (on l'a ouvert, aucun prix).
DOSSIERS_PRIX = ("02. Soumissions fournisseurs", "03. Soumission Client", "04. Contrat", "07. Facture",
                 "08. Acompte client")
MOTS_PRIX = ("soumission", "facture", "devis", "contrat", "estimation", "estime", "prix", "acompte", "bordereau")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# Les mentions qui interdisent un plan au chantier, comparées sur les lettres seules : une seule liste, dans
# scripts/mentions_plans.py, pour documents_base.py, demande_soumission.py et analyser_plan.py.
from mentions_plans import mentions  # noqa: E402
TYPES = {".pdf": "application/pdf", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg"}
RE_MARQUE = re.compile(r"\s*\[[0-9a-f]{8}\]$")


def lettres(s):
    import unicodedata
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z]", "", s)


def api(methode, chemin, corps=None, octets=None, type_=None, delai=300):
    """(code, réponse lue en JSON si elle l'est, sinon le texte)."""
    import acces_base
    jeton = acces_base.jeton()
    if not jeton:
        sys.exit("Pas de jeton d'Eve (acces_base.env) : python scripts/acces_base.py --verifier")
    entetes = {"Authorization": "Bearer " + jeton, "Accept": "application/json"}
    data = None
    if octets is not None:
        data, entetes["Content-Type"] = octets, type_ or "application/octet-stream"
    elif corps is not None:
        data, entetes["Content-Type"] = json.dumps(corps).encode("utf-8"), "application/json"
    req = urllib.request.Request(acces_base.SITE + chemin, data=data, headers=entetes, method=methode)
    try:
        with acces_base.OUVREUR.open(req, timeout=delai) as r:
            code, brut = r.status, r.read()
    except urllib.error.HTTPError as x:
        code, brut = x.code, x.read()
    texte = brut.decode("utf-8", "replace")
    try:
        return code, json.loads(texte)
    except ValueError:
        return code, texte


def lire_etat():
    code, e = api("GET", "/documents/api/etat")
    if code != 200 or not isinstance(e, dict):
        sys.exit("GET /documents/api/etat : %s %s" % (code, str(e)[:200]))
    return e


def chantier_du_projet(etat, nnn):
    nnn = str(nnn).zfill(3)
    for c in etat.get("chantiers") or []:
        if str(c.get("nom") or "").startswith(nnn + "."):
            return c
    return None


def mo(n):
    return "%.1f Mo" % ((n or 0) / 1048576)


def cmd_etat(a):
    e = lire_etat()
    esp = e.get("espace") or {}
    print("Espace : %s sur %s ; %s au plus par fichier" % (mo(esp.get("utilise")), mo(esp.get("max")),
                                                           mo(e.get("maxFichier"))))
    noms = {c["id"]: c["nom"] for c in e.get("chantiers") or []}
    for cid, nom in noms.items():
        if a.projet and not nom.startswith(str(a.projet).zfill(3) + "."):
            continue
        docs = [d for d in e.get("documents") or [] if d.get("chantier") == cid]
        print("\n%s  (chantier %s) — %d document(s)" % (nom, cid, len(docs)))
        for d in sorted(docs, key=lambda d: str(d.get("ajoute"))):
            print("  %s  %-55s %8s  %s%s" % (str(d.get("ajoute"))[:10], str(d.get("nom"))[:55], mo(d.get("taille")),
                                             d.get("id"), "  [RETIRÉ]" if d.get("retire") else ""))


def texte_pdf(chemin):
    try:
        from pypdf import PdfReader
        r = PdfReader(chemin)
        return "".join((p.extract_text() or "") for p in r.pages)
    except Exception:
        return ""


def cmd_ajouter(a):
    chemin = a.fichier if os.path.isabs(a.fichier) else os.path.join(RACINE, a.fichier)
    if not os.path.isfile(chemin):
        sys.exit("Introuvable : %s (OneDrive tourne-t-il ? un fichier « en ligne seulement » ne se lit pas sans lui)"
                 % chemin)
    e = lire_etat()
    c = chantier_du_projet(e, a.projet)
    if not c:
        sys.exit("Le %s n'est pas un chantier du Bon de travail : le module Documents n'a que ceux-là (%s). Ses "
                 "documents restent au dossier OneDrive ; en créer un se décide (pas par ce script)."
                 % (str(a.projet).zfill(3), ", ".join(str(x.get("nom"))[:3] for x in e.get("chantiers") or [])))
    octets = open(chemin, "rb").read()
    taille, ext = len(octets), os.path.splitext(chemin)[1].lower()
    esp = e.get("espace") or {}
    refus = []
    if taille > (e.get("maxFichier") or 0):
        refus.append("trop gros : %s, au-delà de %s" % (mo(taille), mo(e.get("maxFichier"))))
    if (esp.get("utilise") or 0) + taille > (esp.get("max") or 0):
        refus.append("l'espace du module serait plein (%s sur %s)" % (mo((esp.get("utilise") or 0) + taille),
                                                                     mo(esp.get("max"))))
    rel = os.path.relpath(chemin, RACINE)
    if any(d.lower() in rel.lower() for d in DOSSIERS_PRIX) or any(m in lettres(os.path.basename(chemin))
                                                                   for m in MOTS_PRIX):
        if not a.sans_prix_verifie:
            refus.append("rangé là où vivent les prix, ou nommé comme une pièce de prix : l'ouvrir, puis "
                         "--sans-prix-verifie s'il n'en porte aucun (les employés voient les Documents)")
    if ext == ".pdf":
        t = lettres(texte_pdf(chemin))
        if not t:
            if not a.sans_texte_vu:
                refus.append("PDF sans texte (un scan) : regarder la page à l'image (une mention « pour "
                             "approbation » ?), puis --sans-texte-vu")
        else:
            bloque, a_voir = mentions(t, deja_en_lettres=True)
            if bloque and not a.malgre_mention:
                refus.append("le PDF porte %s : jamais au chantier (--malgre-mention \"raison\" seulement si "
                             "une personne l'a vu et le permet)" % ", ".join(bloque))
            for dit in a_voir:
                print("  ⚠ à vérifier : %s." % dit)
    nom = a.nom or RE_MARQUE.sub("", os.path.splitext(os.path.basename(chemin))[0]).strip()
    memes = [d for d in e.get("documents") or [] if d.get("chantier") == c["id"] and not d.get("retire")
             and (d.get("nom") == nom or d.get("taille") == taille)]
    print("Chantier : %s (%s)" % (c["nom"], c["id"]))
    print("Fichier  : %s (%s, sha256 %s…)" % (rel, mo(taille), hashlib.sha256(octets).hexdigest()[:12]))
    print("Nom      : %s" % nom)
    for d in memes:
        print("  ⚠ déjà au chantier, même %s : « %s » (%s, %s)" % ("nom" if d.get("nom") == nom else "taille",
                                                                  d.get("nom"), mo(d.get("taille")), d.get("id")))
    if refus:
        for r in refus:
            print("REFUS : " + r)
        sys.exit(1)
    if not a.ecrire:
        print("Simulation : rien envoyé. Relancer avec --ecrire.")
        return
    q = urllib.parse.urlencode({"chantier": c["id"], "nom": nom, "fichier": os.path.basename(chemin)})
    code, r = api("POST", "/documents/api/documents?" + q, octets=octets,
                  type_=TYPES.get(ext, "application/octet-stream"))
    if code not in (200, 201) or not isinstance(r, dict):
        sys.exit("ÉCHEC : %s %s" % (code, str(r)[:300]))
    d = r.get("document") or r.get("plan") or next((v for v in r.values() if isinstance(v, dict)), {})
    import acces_base  # l'adresse du logiciel : celle du profil de l'entreprise (ou du serveur d'essai)
    print("%s : « %s », %s, id %s — %s/documents/?chantier=%s"
          % ("DÉJÀ LÀ (même contenu)" if r.get("deja") else "AJOUTÉ", d.get("nom"), mo(d.get("taille")), d.get("id"),
             acces_base.site(), urllib.parse.quote(c["id"])))


def cmd_geste(a, geste):
    if not re.fullmatch(r"[A-Za-z0-9_-]{6,40}", a.id):
        sys.exit("id invalide : %s" % a.id)
    e = lire_etat()
    d = next((x for x in e.get("documents") or [] if x.get("id") == a.id), None)
    print("Document : %s" % (("« %s » (%s)" % (d.get("nom"), mo(d.get("taille")))) if d else "introuvable à l'état"))
    if not a.ecrire:
        print("Simulation : %s, rien fait. Relancer avec --ecrire." % geste)
        return
    if geste == "renommer":
        code, r = api("PUT", "/documents/api/documents/" + a.id, corps={"nom": a.nom})
    else:
        code, r = api("POST", "/documents/api/documents/%s/%s" % (a.id, geste), corps={})
    print(("FAIT (%s) : " % geste if code == 200 else "ÉCHEC %s : " % code) + str(r)[:300])
    if code != 200:
        sys.exit(1)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    s = p.add_subparsers(dest="cmd", required=True)
    x = s.add_parser("etat")
    x.add_argument("--projet")
    x = s.add_parser("ajouter")
    x.add_argument("--projet", required=True)
    x.add_argument("--fichier", required=True)
    x.add_argument("--nom")
    x.add_argument("--sans-prix-verifie", action="store_true")
    x.add_argument("--sans-texte-vu", action="store_true")
    x.add_argument("--malgre-mention")
    x.add_argument("--ecrire", action="store_true")
    for g in ("retirer", "remettre", "renommer"):
        x = s.add_parser(g)
        x.add_argument("id")
        x.add_argument("--ecrire", action="store_true")
        if g == "renommer":
            x.add_argument("--nom", required=True)
    a = p.parse_args()
    if a.cmd == "etat":
        cmd_etat(a)
    elif a.cmd == "ajouter":
        cmd_ajouter(a)
    else:
        cmd_geste(a, a.cmd)


if __name__ == "__main__":
    main()
