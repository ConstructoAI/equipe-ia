# -*- coding: utf-8 -*-
"""fournisseurs_base.py — Le carnet des fournisseurs, dans la base de l'entreprise (module Demandes de prix).

Une seule source de vérité : les fiches fournisseurs du module Demandes de prix (`/demandes/`, table
`dp_fournisseurs`). `Fournisseurs.md` n'en est qu'une copie : toute coordonnée nouvelle ou corrigée s'écrit d'abord
dans la base. Ce script lit et écrit ces fiches par l'API du serveur, jamais en SQL.

    python scripts/fournisseurs_base.py liste [--cherche X]      # les fiches de la base, une par ligne
    python scripts/fournisseurs_base.py voir ID                  # une fiche en entier
    python scripts/fournisseurs_base.py comparer                 # Fournisseurs.md contre la base : qui y est déjà, qui manque
    python scripts/fournisseurs_base.py importer                 # SIMULATION : les fiches qui seraient créées
    python scripts/fournisseurs_base.py importer --ecrire        # les crée ; les fiches déjà en base ne sont pas touchées
    python scripts/fournisseurs_base.py note ID "texte"          # SIMULATION : ajoute une ligne aux notes de la fiche
    python scripts/fournisseurs_base.py note ID "texte" --ecrire  # (`creer` aussi : --ecrire pour écrire)
    python scripts/fournisseurs_base.py creer "Fournisseur Exemple inc." --volet "Toiture" \
        --contact "Prénom Nom ; estimateur ; 450 555-0101 ; soumissions@exemple.ca" --note "…"

Une fiche : `entreprise`, `volets`, `contacts` (nom, role, telephone, courriel), `notes`, `actif`. Il n'y a pas de
case « adresse » : l'adresse postale, la RBQ, le NEQ et les numéros de taxes vont dans `notes`, avec leur source entre
crochets (« [F, devis D-0001] »), comme dans Fournisseurs.md ; une contradiction s'écrit plutôt que d'être résolue à
l'aveugle. La page refuse (409) une écriture qui part d'une révision dépassée, et un nom déjà au carnet. Rien ne
s'efface ici : `importer` ne fait que créer, `note` que d'ajouter.

Deux fiches qui partagent un courriel ou un téléphone paraissent la même entreprise. Une adresse que plusieurs
fournisseurs partagent (l'adresse d'envoi d'une plateforme de facturation, par exemple) ne le dit pas : elle se
déclare au profil de l'entreprise, « courriels_generiques » (une liste), et ne compte plus pour le rapprochement.
"""
import argparse
import datetime
import io
import json
import os
import re
import sys
import unicodedata

sys.dont_write_bytecode = True
ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)

import demandes_base as D  # noqa: E402
import entreprise  # noqa: E402
import soumission_base as sb  # noqa: E402

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, OSError):
    pass

RACINE = os.path.dirname(ICI)  # ...\Equipe_IA
GENERAL = os.path.dirname(RACINE)  # ...\<Partage>
import chemins
FICHIER_MD = chemins.vivants("Entreprise", "Fournisseurs.md")

# Le corps de métier de la fiche : celui de la section du fichier où le fournisseur était rangé.
SECTIONS = {
    "1": "Excavation et granulats", "2": "Fondation et béton", "3": "Structure et bois", "4": "Toiture",
    "5": "Portes et fenêtres", "6": "Plomberie, puits et septique", "7": "Électricité",
    "8": "Ventilation et chauffage", "9": "Isolation", "10": "Finition intérieure",
    "10A": "Gypse, joints et peinture", "11": "Finition extérieure", "12": "Divers",
    "13": "Garanties et assurances",
}
MOTS_VIDES = {"inc", "ltee", "enr", "les", "des", "de", "du", "la", "le", "et", "fils", "freres", "construction",
              "entreprises", "groupe", "services", "cie", "ass", "associes", "quebec", "canada", "ltd", "sawmill",
              "scierie", "centre", "renovation", "materiaux", "aluminium", "portes", "fenetres", "gouttieres",
              "plomberie", "isolation", "ventilation"}
RE_COURRIEL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
# Des adresses que plusieurs fournisseurs partagent (l'envoi d'une plateforme de facturation, par exemple) : elles ne
# disent pas que deux fiches sont la même entreprise. Elles se déclarent au profil de l'entreprise (« courriels_generiques »).
GENERIQUES = {str(c).strip().lower() for c in (entreprise.profil().get("courriels_generiques") or []) if str(c).strip()}
RE_TEL = re.compile(r"(?<!\d)(?:\+?1[ .-])?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}(?!\d)(?:,? ?poste \d+)?", re.I)


def plie(s):
    s = unicodedata.normalize("NFKD", str(s or "").lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def cle_nom(s):
    """Les mots qui distinguent un nom d'entreprise des autres : sans accents, sans « inc. », sans pluriel."""
    mots = set()
    for m in re.findall(r"[a-z0-9]{3,}", plie(s)):
        if m in MOTS_VIDES:
            continue
        mots.add(m[:-1] if len(m) >= 6 and m.endswith("s") else m)
    return mots


def chiffres_tel(t):
    c = re.sub(r"\D", "", re.sub(r",? ?poste \d+", "", t, flags=re.I))
    return c[-10:] if len(c) >= 10 else ""


# ------------------------------------------------------------------ Fournisseurs.md
def lire_md(chemin=FICHIER_MD):
    """Les fournisseurs du fichier : une ligne qui commence par « **Nom** », sous une section numérotée ou celle des
    magasins. Les lignes suivantes (« - … », et leurs suites en retrait) sont à lui, jusqu'à la ligne vide.
    """
    out, sect, cur = [], None, None
    for l in io.open(chemin, encoding="utf-8").read().splitlines():
        m = re.match(r"^## (\d+A?) — (.+)$", l)
        if m:
            sect, cur = SECTIONS.get(m.group(1)), None
            continue
        if l.startswith("## "):
            sect = "Magasins et quincailleries" if l[3:].strip().startswith("Magasins") else None
            cur = None
            continue
        if sect is None:
            continue
        m = re.match(r"^\*\*(.+?)\*\*(.*)$", l)
        if m:
            cur = {"nom": m.group(1).strip(), "volet": sect, "titre": l.strip(), "lignes": []}
            out.append(cur)
            continue
        if cur is None:
            continue
        if not l.strip():
            cur = None
            continue
        b = re.match(r"^- (.*)$", l)
        if b:
            cur["lignes"].append(b.group(1).strip())
        elif l.startswith(" ") and cur["lignes"]:
            cur["lignes"][-1] += " " + l.strip()
    for f in out:
        texte = " ".join([f["titre"]] + f["lignes"])
        f["courriels"] = {e.lower() for e in RE_COURRIEL.findall(texte)} - GENERIQUES
        f["telephones"] = {t for t in (chiffres_tel(x.group(0)) for x in RE_TEL.finditer(texte)) if t}
        alias = re.search(r"\*\*[^*]+\*\*\s*\(([^)]*)\)", f["titre"])
        f["cle"] = cle_nom(f["nom"] + " " + (alias.group(1).split(",")[0] if alias else ""))
    return out


def sans_gras(t):
    return t.replace("**", "").replace("`", "").strip()


def contacts_de(f):
    """Un contact par ligne qui porte un courriel ou un téléphone ; le nom est ce qui précède, s'il en a l'air."""
    contacts, vus = [], set()
    for ligne in f["lignes"]:
        if ligne.lstrip().startswith("⚠"):  # un avertissement : l'adresse qu'il cite n'est pas un contact
            continue
        texte = sans_gras(ligne)
        mails = RE_COURRIEL.findall(texte)
        tels = [x.group(0).strip(" ,") for x in RE_TEL.finditer(texte)]
        if not mails and not tels:
            continue
        nom, role = "", ""
        premier = re.split(r"\s·\s", texte)[0]
        if not RE_COURRIEL.search(premier) and not re.search(r"\d", premier) and len(premier) <= 70 \
                and not re.match(r"(?i)(t[ée]l|siège|rbq|facture|compte|client|adresse|autre|courriel)", premier):
            if ":" in premier:
                role, _, nom = premier.partition(":")
            else:
                nom = premier
            nom = re.sub(r"\s*\[.*?\]", "", nom).strip(" ,;")
            if "," in nom:
                nom, _, reste = nom.partition(",")
                role = (role.strip() + " " + reste.strip()).strip()
            nom = nom.strip(" ,;")
            if re.match(r"(?i)^(saint|sainte|st|ste)[-. ]", nom):  # une ville, pas une personne
                nom = ""
            role = role.strip()
        clef = (plie(nom), mails[0].lower() if mails else "", chiffres_tel(tels[0]) if tels else "")
        if clef in vus:
            continue
        vus.add(clef)
        contacts.append({"nom": nom[:120], "role": role[:120], "telephone": (tels[0] if tels else "")[:60],
                         "courriel": (mails[0] if mails else "")[:200]})
    return contacts[:20]


def fiche_de(f, jour):
    notes = "\n".join([sans_gras(f["titre"])] + [sans_gras(x) for x in f["lignes"]])
    notes += "\nCopié de Fournisseurs.md le %s." % jour
    return {"entreprise": sans_gras(f["nom"]), "volets": [f["volet"]], "contacts": contacts_de(f),
            "notes": notes[:7900], "actif": True}


# ------------------------------------------------------------------ la base
def fiches_base(sv):
    return D.etat(sv).get("fournisseurs") or []


def cles_base(x):
    mails, tels = set(), set()
    for c in x.get("contacts") or []:
        if c.get("courriel"):
            mails.add(c["courriel"].lower())
        t = chiffres_tel(c.get("telephone") or "")
        if t:
            tels.add(t)
    notes = x.get("notes") or ""
    mails |= {e.lower() for e in RE_COURRIEL.findall(notes)}
    tels |= {t for t in (chiffres_tel(m.group(0)) for m in RE_TEL.finditer(notes)) if t}
    return cle_nom(x.get("entreprise") or ""), mails - GENERIQUES, tels


def rapprocher(f, base):
    """Les fiches de la base qui paraissent être la même entreprise, avec la raison : le nom, un courriel ou un
    téléphone en commun.
    """
    trouvees = []
    for x in base:
        kn, mails, tels = cles_base(x)
        raisons = []
        commun = f["cle"] & kn
        # Deux mots communs au moins, ou un seul nom d'un seul mot de part et d'autre : un mot courant (« expert »,
        # « home », « peinture ») ne fait pas, à lui seul, deux fournisseurs en un.
        if commun and (len(commun) >= 2 or len(commun) == len(f["cle"]) == len(kn) == 1):
            raisons.append("nom : " + "/".join(sorted(commun)))
        if f["courriels"] & mails:
            raisons.append("courriel : " + sorted(f["courriels"] & mails)[0])
        if f["telephones"] & tels:
            raisons.append("tél. : " + sorted(f["telephones"] & tels)[0])
        if raisons:
            trouvees.append((x, raisons))
    return trouvees


# ------------------------------------------------------------------ les commandes
def cmd_liste(a, sv):
    fs = fiches_base(sv)
    if a.cherche:
        k = plie(a.cherche)
        fs = [x for x in fs if k in plie(json.dumps(x, ensure_ascii=False))]
    for x in sorted(fs, key=lambda y: plie(y.get("entreprise"))):
        print("  nº %-4s rév %-2s %-48s %s" % (x.get("id"), x.get("rev"), (x.get("entreprise") or "")[:48],
                                            ", ".join(x.get("volets") or [])[:60]))
    print("\n  %d fiche(s)." % len(fs))


def cmd_voir(a, sv):
    x = next((y for y in fiches_base(sv) if y.get("id") == a.id), None)
    if not x:
        sys.exit("La fiche nº %s n'existe pas." % a.id)
    print(json.dumps(x, ensure_ascii=False, indent=2))


def comparer(sv):
    base = fiches_base(sv)
    md = lire_md()
    deja, manque = [], []
    for f in md:
        r = rapprocher(f, base)
        (deja if r else manque).append((f, r))
    return base, md, deja, manque


def cmd_comparer(a, sv):
    base, md, deja, manque = comparer(sv)
    print("  Fournisseurs.md : %d fournisseurs ; base : %d fiches." % (len(md), len(base)))
    print("\n  Déjà en base (%d) :" % len(deja))
    for f, r in deja:
        print("    %-52s → %s" % (f["nom"][:52], " ; ".join("nº %s %s (%s)" % (x.get("id"), (x.get("entreprise") or "")[:26],
                                                                           "; ".join(rs)) for x, rs in r[:2])))
    print("\n  Absents de la base (%d) :" % len(manque))
    for f, _ in manque:
        print("    [%s] %s" % (f["volet"][:28], f["nom"][:70]))
    pris = {x.get("id") for _, r in deja for x, _ in r}
    seuls = [x for x in base if x.get("id") not in pris]
    print("\n  Seulement dans la base (%d) : %s" % (len(seuls), " · ".join("nº %s %s" % (x.get("id"), (x.get("entreprise") or "")[:30]) for x in seuls)))


def cmd_importer(a, sv):
    base, md, deja, manque = comparer(sv)
    jour = datetime.date.today().isoformat()
    exclus = {plie(n).strip() for n in (a.sauf or [])}
    a_creer = [f for f, _ in manque if plie(f["nom"]).strip() not in exclus]
    print("  %d fournisseur(s) du fichier ne sont pas en base ; %d à créer." % (len(manque), len(a_creer)))
    fiches = [fiche_de(f, jour) for f in a_creer]
    for fi in fiches:
        print("  + %-52s %-28s %d contact(s), notes %d car." % (fi["entreprise"][:52], fi["volets"][0][:28],
                                                              len(fi["contacts"]), len(fi["notes"])))
        if a.detail:
            for c in fi["contacts"]:
                print("        contact : %s | %s | %s | %s" % (c["nom"], c["role"], c["telephone"], c["courriel"]))
    if not a.ecrire:
        print("\n  SIMULATION — rien n'est écrit. Relancer avec --ecrire.")
        return
    crees, refus = [], []
    for fi in fiches:
        code, rep = sv.appel("POST", "/demandes/api/fournisseurs", {"fournisseur": fi})
        if code in (200, 201):
            crees.append((fi["entreprise"], (rep.get("fournisseur") or rep).get("id")))
        else:
            refus.append((fi["entreprise"], code, str(rep)[:160]))
    print("\n  ÉCRIT : %d fiche(s) créée(s), %d refusée(s)." % (len(crees), len(refus)))
    for nom, code, msg in refus:
        print("    refusée : %s (%s) %s" % (nom, code, msg))
    apres = fiches_base(sv)
    print("  La base compte maintenant %d fiche(s) (%d avant)." % (len(apres), len(base)))


def cmd_creer(a, sv):
    """Une fiche neuve, sans passer par une demande. Un contact s'écrit « Nom ; Rôle ; Téléphone ; Courriel »."""
    contacts = []
    for c in a.contact or []:
        morceaux = [m.strip() for m in c.split(";")] + ["", "", "", ""]
        contacts.append({"nom": morceaux[0], "role": morceaux[1], "telephone": morceaux[2], "courriel": morceaux[3]})
    fiche = {"entreprise": a.entreprise.strip(), "volets": [v.strip() for v in a.volet or [] if v.strip()],
             "contacts": contacts, "notes": (a.note or "").strip(), "actif": True}
    existe = [x for x in fiches_base(sv) if plie(x.get("entreprise")).strip() == plie(fiche["entreprise"]).strip()]
    if existe:
        sys.exit("Une fiche porte déjà ce nom : nº %s. Pour y ajouter, `note %s \"texte\"`." % (existe[0].get("id"), existe[0].get("id")))
    voisines = rapprocher({"cle": cle_nom(fiche["entreprise"]), "courriels": {c["courriel"].lower() for c in contacts if c["courriel"]} - GENERIQUES,
                           "telephones": {t for t in (chiffres_tel(c["telephone"]) for c in contacts) if t}}, fiches_base(sv))
    print("  + %s — %s ; %d contact(s)" % (fiche["entreprise"], ", ".join(fiche["volets"]) or "sans corps de métier", len(contacts)))
    for x, raisons in voisines:
        print("  ⚠️ ressemble à la fiche nº %s %s (%s)" % (x.get("id"), x.get("entreprise"), " ; ".join(raisons)))
    if voisines and not a.malgre_voisines:
        sys.exit("Une fiche voisine existe : la compléter (`note`), ou relancer avec --malgre-voisines.")
    if not a.ecrire:
        print("\n  SIMULATION — rien n'est écrit. Relancer avec --ecrire.")
        return
    code, rep = sv.appel("POST", "/demandes/api/fournisseurs", {"fournisseur": fiche})
    if code not in (200, 201):
        sys.exit("Écriture refusée (%s) : %s" % (code, str(rep)[:300]))
    print("\n  ÉCRITE — fiche nº %s." % (rep.get("fournisseur") or rep).get("id"))


def cmd_note(a, sv):
    x = next((y for y in fiches_base(sv) if y.get("id") == a.id), None)
    if not x:
        sys.exit("La fiche nº %s n'existe pas." % a.id)
    canon = {"entreprise": x.get("entreprise") or "", "volets": list(x.get("volets") or []),
             "contacts": [{k: c.get(k) or "" for k in ("nom", "role", "telephone", "courriel")} for c in x.get("contacts") or []],
             "notes": ((x.get("notes") or "").rstrip() + "\n" + a.texte.strip()).strip(), "actif": x.get("actif") is not False}
    print("  nº %s %s (révision %s)\n  + %s" % (x.get("id"), x.get("entreprise"), x.get("rev"), a.texte.strip()))
    if not a.ecrire:
        print("\n  SIMULATION — rien n'est écrit. Relancer avec --ecrire.")
        return
    code, rep = sv.appel("PUT", "/demandes/api/fournisseurs/%d" % a.id, {"fournisseur": canon, "rev": x.get("rev")})
    if code == 409:
        sys.exit("Refusée (409) : la fiche a changé depuis la lecture. Relancer. Rien d'écrit.")
    if code != 200:
        sys.exit("Écriture refusée (%s) : %s" % (code, str(rep)[:300]))
    print("\n  ÉCRITE — révision %s." % (rep.get("fournisseur") or rep).get("rev"))


def main():
    p = argparse.ArgumentParser(description="Le carnet des fournisseurs, dans la base de %s." % entreprise.NOM)
    p.add_argument("--url", help="le serveur (par défaut le service en ligne ; un serveur d'essai : http://127.0.0.1:PORT)")
    sub = p.add_subparsers(dest="commande", required=True)
    s = sub.add_parser("liste", help="les fiches de la base")
    s.add_argument("--cherche")
    s = sub.add_parser("voir", help="une fiche en entier")
    s.add_argument("id", type=int)
    sub.add_parser("comparer", help="Fournisseurs.md contre la base")
    s = sub.add_parser("importer", help="créer en base les fournisseurs du fichier qui n'y sont pas")
    s.add_argument("--sauf", action="append", help="un nom du fichier à ne pas créer (répétable)")
    s.add_argument("--detail", action="store_true", help="montrer les contacts de chaque fiche")
    s.add_argument("--ecrire", action="store_true")
    s = sub.add_parser("creer", help="une fiche neuve (un fournisseur qui n'a encore aucune demande)")
    s.add_argument("entreprise")
    s.add_argument("--volet", action="append", help="un corps de métier (répétable)")
    s.add_argument("--contact", action="append", help="« Nom ; Rôle ; Téléphone ; Courriel » (répétable)")
    s.add_argument("--note", help="l'adresse, la RBQ, le NEQ, les taxes, avec leur source entre crochets")
    s.add_argument("--malgre-voisines", action="store_true", help="créer même si une fiche lui ressemble")
    s.add_argument("--ecrire", action="store_true")
    s = sub.add_parser("note", help="ajouter une ligne aux notes d'une fiche")
    s.add_argument("id", type=int)
    s.add_argument("texte")
    s.add_argument("--ecrire", action="store_true")
    a = p.parse_args()
    url = sb.adresse_courante(a.url)
    sv = sb.Serveur(url)
    if not sv.production:
        print("  serveur : %s" % sv.url)
    {"liste": cmd_liste, "voir": cmd_voir, "comparer": cmd_comparer, "importer": cmd_importer, "creer": cmd_creer,
     "note": cmd_note}[a.commande](a, sv)


if __name__ == "__main__":
    main()
