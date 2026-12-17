"""Les pièces que les gars joignent au Bon de travail — le côté d'Eve : les lister, les sortir au dossier, les classer.

Un employé joint au Bon de travail une facture, un bon de livraison, une photo, un plan ou autre chose, avec un
commentaire ; Eve la classe au bon endroit. Les routes d'Entrepreneur Général, au jeton d'Eve :
  GET  /api/pieces?etat=a_classer|classees|toutes[&depuis=AAAA-MM-JJ]   → {pieces, tronquee, espace}
  GET  /api/pieces/<id>/fichier                                        → les octets
  POST /api/pieces/<id>/prendre {auteur} · POST …/rendre {auteur}
  PUT  /api/pieces/<id>/classee {auteur, ou, base?, note?}              (ou : relatif au dossier partagé, 240 caractères)
  POST /api/pieces/<id>/reponses {auteur, texte}                        (500 caractères ; le gars la voit)
Un gars voit l'état de sa pièce et les réponses, jamais `ou`, `base` ni la note (une note peut porter un montant).

Le geste d'Eve (la règle 7, comme un courriel ou un scan) :
  1. `voir` : ce qui attend ;
  2. `sortir ID` : la pièce prise (une seule Eve), puis posée telle quelle dans « 05. Communication\\PDF à classer »
     de son chantier, nommée « <nom> [bt<ID>] » ;
  3. la lire, puis `classer_courriels.py pdf-classer --projet NNN --fichier "bt<ID>" --vers … --ecrire`. Une facture
     reçue, elle, ne se classe pas ici : elle reste dans « PDF à classer » et se passe à Éric (le relais « → eric »,
     avec le nom de l'extra si le gars l'a marquée), qui la classe sous « 07. Facture » puis l'inscrit : il en est le
     seul écrivain (`compta_base.py inscrire … --chemin <le chemin classé> [--extra "Nom"]`) ;
  4. `classee ID --ou "<le chemin relatif au dossier partagé>" --base "<ce qui est fait dans la base>" --ecrire` ;
     pour une facture, quand Éric a répondu « fait », avec le chemin où il l'a classée ;
  5. au besoin, `repondre ID --texte "…" --ecrire` (« je ne trouve pas le chantier », « la photo est floue »).

    python scripts/pieces_bt.py voir [--etat a_classer|classees|toutes] [--depuis AAAA-MM-JJ]
    python scripts/pieces_bt.py sortir ID [--projet NNN] [--ecrire]
    python scripts/pieces_bt.py classee ID --ou CHEMIN [--base TEXTE] [--note TEXTE] [--ecrire]
    python scripts/pieces_bt.py repondre ID --texte TEXTE [--ecrire]
    python scripts/pieces_bt.py rendre ID [--ecrire]

Les écritures simulent sans --ecrire. L'adresse est celle du profil de l'entreprise, ou, pour un essai, le serveur
d'essai de ce poste (EG_SITE et son jeton d'essai, acces_base.py) : le jeton d'Eve ne part jamais ailleurs.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import poste_local  # noqa: E402
import acces_base  # noqa: E402

# L'adresse d'Entrepreneur Général : celle du profil de l'entreprise, ou, en essai (EG_SITE), le serveur d'essai de ce
# poste, avec le jeton d'essai (acces_base.py). Jamais une adresse écrite ici.
SITE = acces_base.site().rstrip("/")
SORTES = ("facture", "livraison", "photo", "plan", "autre")
RE_NNN = re.compile(r"^\s*(\d{3})\b")


def auteur():
    """« Eve (Adjointe, Serveur local) », ou « Eve (Adjointe, poste de <Prénom>) » : le prénom de la personne du poste,
    au profil de l'entreprise (à défaut, la session Windows) — la même forme que les tâches de « Ma journée »."""
    if poste_local.est_serveur():
        return "Eve (Adjointe, Serveur local)"
    import entreprise
    prenom = entreprise.personne_du_poste(poste_local.session()).get("prenom") or \
        (os.environ.get("USERNAME") or "?").capitalize()
    return "Eve (Adjointe, poste de %s)" % prenom


def _ouvreur_et_entetes():
    entetes = {"Accept": "application/json"}
    jeton = acces_base.jeton()
    if not jeton:
        sys.exit("refus : pas de jeton d'Eve (acces_base.env) ; rien n'est fait")
    entetes["Authorization"] = "Bearer " + jeton
    return acces_base.OUVREUR, entetes


def appeler(methode, chemin, corps=None, brut=False, timeout=60):
    ouvreur, entetes = _ouvreur_et_entetes()
    donnees = None
    if corps is not None:
        donnees = json.dumps(corps).encode("utf-8")
        entetes = dict(entetes, **{"Content-Type": "application/json"})
    req = urllib.request.Request(SITE + chemin, data=donnees, headers=entetes, method=methode)
    try:
        with ouvreur.open(req, timeout=timeout) as r:
            octets = r.read()
            return r.status, (octets if brut else (json.loads(octets.decode("utf-8")) if octets else {}))
    except urllib.error.HTTPError as x:
        texte = x.read().decode("utf-8", "replace")
        try:
            return x.code, json.loads(texte)
        except ValueError:
            return x.code, {"erreur": texte[:300]}


def lister(etat="a_classer", depuis=None):
    q = {"etat": etat}
    if depuis:
        q["depuis"] = depuis
    code, d = appeler("GET", "/api/pieces?" + urllib.parse.urlencode(q))
    if code != 200:
        sys.exit("refus du serveur (%s) : %s" % (code, d.get("erreur") if isinstance(d, dict) else d))
    return d


def numero_du_chantier(p):
    """Le NNN du dossier, tiré du nom du chantier du Bon de travail (« 101. Client Exemple … ») ; None sinon."""
    m = RE_NNN.match(str(p.get("chantier_nom") or p.get("chantier") or ""))
    return m.group(1) if m else None


def court(texte, n=120):
    t = " ".join(str(texte or "").split())
    return t if len(t) <= n else t[:n - 1] + "…"


def cmd_voir(a):
    d = lister(a.etat, a.depuis)
    pieces = d.get("pieces") or []
    e = d.get("espace") or {}
    print("%d pièce(s) %s%s — espace : %s sur %s%s" % (
        len(pieces), a.etat, " (tronqué : il en reste)" if d.get("tronquee") else "",
        e.get("pris", "?"), e.get("max", "?"), " ⚠ ALERTE" if e.get("alerte") else ""))
    for p in pieces:
        print("  nº %s · %s · %s · %s%s · %s · %s (%s o)%s%s" % (
            p.get("id"), p.get("ajoute") or p.get("cree") or "", p.get("chantier_nom") or p.get("chantier") or "?",
            p.get("sorte") or "?", (" · extra « %s »" % p.get("extra_nom")) if p.get("extra") else "",
            p.get("ajoute_par") or "?", p.get("nom") or "?", p.get("taille") or "?",
            (" · pris par %s" % p.get("pris_par")) if p.get("pris_par") else "",
            (" · classée : %s" % (p.get("classee") or {}).get("ou")) if (p.get("classee") or {}).get("ou") else ""))
        if p.get("commentaire"):
            print("      « %s »" % court(p.get("commentaire"), 300))
    return 0


def cmd_sortir(a):
    """La pièce prise puis posée au « PDF à classer » de son chantier ; le classement suit par pdf-classer."""
    d = lister("toutes")
    p = next((x for x in d.get("pieces") or [] if str(x.get("id")) == str(a.id)), None)
    if p is None:
        sys.exit("refus : aucune pièce nº %s" % a.id)
    nnn = a.projet or numero_du_chantier(p)
    if not nnn:
        sys.exit("refus : le chantier « %s » ne donne pas de numéro de dossier ; --projet NNN" % p.get("chantier_nom"))
    import chemins
    racine = chemins.GENERAL if hasattr(chemins, "GENERAL") else os.path.dirname(os.path.dirname(ICI))
    dossiers = [x for x in os.listdir(os.path.join(racine, "Dossier Clients")) if x.startswith(nnn + ".")]
    if len(dossiers) != 1:
        sys.exit("refus : le dossier %s est introuvable ou en double dans Dossier Clients (%s)" % (nnn, dossiers))
    base, ext = os.path.splitext(str(p.get("nom") or "piece"))
    base = re.sub(r'[\\/:*?"<>|]+', " ", base).strip()[:80] or "piece"
    cible_dir = os.path.join(racine, "Dossier Clients", dossiers[0], "05. Communication", "PDF à classer")
    cible = os.path.join(cible_dir, "%s [bt%s]%s" % (base, p.get("id"), ext or ""))
    print("Pièce nº %s (%s, %s) → %s" % (p.get("id"), p.get("sorte"), p.get("ajoute_par"), cible))
    if not a.ecrire:
        print("SIMULATION — rien n'est pris ni écrit ; --ecrire pour de vrai.")
        return 0
    code, r = appeler("POST", "/api/pieces/%s/prendre" % p["id"], {"auteur": auteur()})
    if code != 200:
        sys.exit("refus de prendre (%s) : %s" % (code, r))
    code, octets = appeler("GET", "/api/pieces/%s/fichier" % p["id"], brut=True, timeout=180)
    if code != 200:
        sys.exit("refus de lire le fichier (%s) : %s" % (code, octets))
    os.makedirs(cible_dir, exist_ok=True)
    if os.path.exists(cible):
        sys.exit("refus : %s existe déjà ; rien n'est remplacé" % cible)
    with open(cible, "wb") as f:
        f.write(octets)
    print("SORTIE : %d octets ; puis : classer_courriels.py pdf-classer --projet %s --fichier \"bt%s\" --vers …"
          % (len(octets), nnn, p["id"]))
    return 0


def cmd_classee(a):
    corps = {"auteur": auteur(), "ou": a.ou}
    if a.base:
        corps["base"] = a.base
    if a.note:
        corps["note"] = a.note
    if len(a.ou) > 240 or ".." in a.ou or os.path.isabs(a.ou):
        sys.exit("refus : `ou` est relatif au dossier partagé, sans « .. », 240 caractères au plus")
    print("Classée nº %s : %s" % (a.id, json.dumps(corps, ensure_ascii=False)))
    if not a.ecrire:
        print("SIMULATION — --ecrire pour de vrai.")
        return 0
    code, r = appeler("PUT", "/api/pieces/%s/classee" % a.id, corps)
    print("%s : %s" % (code, court(json.dumps(r, ensure_ascii=False), 300)))
    return 0 if code == 200 else 1


def cmd_repondre(a):
    if not 1 <= len(a.texte) <= 500:
        sys.exit("refus : la réponse fait de 1 à 500 caractères")
    print("Réponse au gars, pièce nº %s : « %s »" % (a.id, a.texte))
    if not a.ecrire:
        print("SIMULATION — --ecrire pour de vrai.")
        return 0
    code, r = appeler("POST", "/api/pieces/%s/reponses" % a.id, {"auteur": auteur(), "texte": a.texte})
    print("%s : %s" % (code, court(json.dumps(r, ensure_ascii=False), 300)))
    return 0 if code in (200, 201) else 1


def cmd_rendre(a):
    print("Rendre la pièce nº %s (une autre Eve pourra la prendre)." % a.id)
    if not a.ecrire:
        print("SIMULATION — --ecrire pour de vrai.")
        return 0
    code, r = appeler("POST", "/api/pieces/%s/rendre" % a.id, {"auteur": auteur()})
    print("%s : %s" % (code, court(json.dumps(r, ensure_ascii=False), 300)))
    return 0 if code == 200 else 1


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass
    p = argparse.ArgumentParser(description="Les pièces des gars au Bon de travail, côté Eve")
    s = p.add_subparsers(dest="cmd", required=True)
    v = s.add_parser("voir")
    v.add_argument("--etat", default="a_classer", choices=("a_classer", "classees", "toutes"))
    v.add_argument("--depuis")
    v.set_defaults(f=cmd_voir)
    o = s.add_parser("sortir")
    o.add_argument("id")
    o.add_argument("--projet", help="NNN, si le nom du chantier ne le donne pas")
    o.add_argument("--ecrire", action="store_true")
    o.set_defaults(f=cmd_sortir)
    c = s.add_parser("classee")
    c.add_argument("id")
    c.add_argument("--ou", required=True)
    c.add_argument("--base")
    c.add_argument("--note")
    c.add_argument("--ecrire", action="store_true")
    c.set_defaults(f=cmd_classee)
    r = s.add_parser("repondre")
    r.add_argument("id")
    r.add_argument("--texte", required=True)
    r.add_argument("--ecrire", action="store_true")
    r.set_defaults(f=cmd_repondre)
    d = s.add_parser("rendre")
    d.add_argument("id")
    d.add_argument("--ecrire", action="store_true")
    d.set_defaults(f=cmd_rendre)
    a = p.parse_args()
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
