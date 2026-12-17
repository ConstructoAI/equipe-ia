"""La conversation de chaque personne du bureau avec Eve, au tableau de bord d'EG : la veille d'Eve et ses gestes.

Le panneau de dialogue du tableau de bord d'EG : la personne y écrit à Eve, y joint des pièces, des photos et d'autres
documents, et y garde l'historique de la conversation. Cette veille est à Eve, calquée sur reponses_taches.py.

Chaque poste suit la conversation de SA personne, celle du poste au profil de l'entreprise (au Serveur local : celle
du Répondant) ; `--avec "Prénom Nom"`, avant la sous-commande, en vise une autre. Le nom est celui du registre des
employés d'EG (GET /api/employes) : le prénom et le nom du profil doivent s'y écrire de la même façon. Le panneau ne se
montre qu'aux personnes du réglage `qr_reglages.conversation` d'EG ; hors de la liste, la veille tourne quand même :
elle lit une conversation vide et dit Eve « ouverte ». Quand il y a un Serveur local, le poste de travail de sa personne
ne suit pas le panneau : l'Eve du Serveur local le suit, pour qu'une seule Eve lui réponde. Un poste inconnu du profil
est refusé. Quand le poste d'une personne est fermé, la relève du Serveur local prend son panneau
(releve_conversations.py).

Un message du Répondant de source « verifie » (sa connexion personnelle) vaut une consigne ; les gestes hors de portée
(un paiement, un contrat, un accès) restent les mêmes ; une pièce jointe se classe selon la règle 7, et un .msg ou un
.eml passe d'abord par verifier_courriels.py (règle 6).

    python -u scripts/conversation.py suivre                      # pour le Monitor : une ligne par message de la personne
    python scripts/conversation.py voir [--n 20]                   # les derniers messages, n'écrit rien
    python scripts/conversation.py --avec "Prénom Nom" voir        # la conversation d'une autre personne
    python scripts/conversation.py repondre --texte "…" [--joindre F …] [--ecrire]   # simulation sans --ecrire
    python scripts/conversation.py piece ID --sortie F             # télécharger une pièce de la personne
    python scripts/conversation.py classee ID --ou "…" [--ecrire]  # dire où la pièce est classée
    python scripts/conversation.py fermer                          # la présence « fermée » (à la fin de 17 h)
    python scripts/conversation.py archiver --jusqua N [--ecrire]  # cacher un échange réglé (jamais effacé) ; --message N, --lus
    python scripts/conversation.py ramener --geste G [--ecrire]    # le remettre ; --message N

ARCHIVER : un échange réglé disparaît du panneau sans jamais être effacé, sauf si la discussion s'y poursuit. POST
…/archiver {avec, auteur, message | jusqua | lus: true} et …/desarchiver {avec, auteur, message | geste} ; au jeton, le
serveur saute ce que son destinataire n'a pas lu (« sautes »). La règle d'Eve, ici : archiver refuse un échange dont le
dernier message de la personne n'a pas encore de réponse (--forcer seulement sur sa demande). Jamais en SQL.

AU JETON : GET /qr/api/conversation?avec=&depuis= (tant que « suite », relire depuis le dernier numéro ; lire ne marque
rien) ; PUT …/presence {pour, etat, auteur} à chaque tour (sans nouvelle 2 minutes, le panneau dit Eve fermée) ; POST
…/lu {avec, jusqu_a} ; POST …/messages {avec, texte, auteur, cle, pieces} (la même clé : 200 « deja ») ; POST
…/pieces?avec=&auteur=&nom= (le fichier tel quel) ; GET …/pieces/<id> ; PUT …/pieces/<id>/classee {ou, auteur}.

L'état vit hors OneDrive, un fichier par personne : %LOCALAPPDATA%\\EquipeIA\\conversation_vue_<prénom>.json.
"""
import argparse
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acces_base  # noqa: E402
import entreprise  # noqa: E402

BASE = acces_base.site()  # l'adresse du profil ; en essai (EG_SITE), le serveur d'essai de ce poste
# La personne de chaque poste, d'après le profil de l'entreprise (les mêmes postes que fil.py) : son prénom et son nom,
# écrits comme au registre des employés d'EG (GET /api/employes).
PERSONNES = {}
for _p in entreprise.postes():
    _nom = entreprise.nom_complet(entreprise.personne_du_poste(_p["cle"]))
    if _nom:
        PERSONNES[_p["cle"].lower()] = _nom
AVEC = None  # posé par main() : --avec, sinon la personne du poste
AUTEUR = "Eve"
DOSSIER_ETAT = entreprise.dossier_local()  # %LOCALAPPDATA%\EquipeIA
ETAT = None  # posé par main() : un état par personne
PAUSE = 30


def personne_du_poste():
    import poste_local
    session = poste_local.session()
    if poste_local.est_poste_de_travail():
        sys.exit("rien ici : le panneau de %s est suivi par l'Eve du Serveur local ; pour une autre personne : "
                 "--avec \"Prénom Nom\"" % (PERSONNES.get(session) or "la personne de ce poste"))
    if session not in PERSONNES:
        sys.exit("refus : poste inconnu du profil de l'entreprise (session « %s ») ; les postes : %s ; sinon --avec "
                 "\"Prénom Nom\"" % (session, ", ".join(PERSONNES) or "aucun — remplir profil_entreprise.json"))
    return PERSONNES[session]


def chemin_etat(avec):
    """Un état par personne : conversation_vue_<prénom>.json."""
    prenom = "".join(c for c in avec.split()[0].lower() if c.isalnum()) or "personne"
    return os.path.join(DOSSIER_ETAT, "conversation_vue_%s.json" % prenom)


def appel(methode, chemin, corps=None, brut=None, type_brut="application/octet-stream", reponse_brute=False):
    entetes = {"Authorization": "Bearer " + acces_base.jeton()}
    data = None
    if brut is not None:
        data, entetes["Content-Type"] = brut, type_brut
    elif corps is not None:
        data, entetes["Content-Type"] = json.dumps(corps).encode("utf-8"), "application/json"
    req = urllib.request.Request(BASE + chemin, data=data, method=methode, headers=entetes)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            contenu = r.read()
            return contenu if reponse_brute else json.loads(contenu.decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        texte = e.read().decode("utf-8", "replace")[:400]
        raise RuntimeError("HTTP %s %s : %s" % (e.code, chemin.split("?")[0], texte))


def q(s):
    return urllib.parse.quote(s, safe="")


def messages_depuis(depuis):
    """Tous les messages après le numéro `depuis`, page après page."""
    tout = []
    while True:
        rep = appel("GET", "/qr/api/conversation?avec=%s&depuis=%d" % (q(AVEC), depuis))
        lot = rep.get("messages") or []
        tout.extend(lot)
        if lot:
            depuis = max(m.get("id", depuis) for m in lot)
        if not rep.get("suite") or not lot:
            return tout, rep


def charger():
    try:
        with open(ETAT, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {"depuis": None}


def sauver(e):
    os.makedirs(os.path.dirname(ETAT), exist_ok=True)
    with open(ETAT, "w", encoding="utf-8") as fh:
        json.dump(e, fh, ensure_ascii=False)


def ligne(m):
    pieces = m.get("pieces") or []
    pj = (" — pièces : " + ", ".join("%s (nº %s)" % (p.get("nom"), p.get("id")) for p in pieces)) if pieces else ""
    return "CONVERSATION %s : nº %s de %s (%s) : « %s »%s" % (
        dt.datetime.now().strftime("%Y-%m-%d %H:%M"), m.get("id"), m.get("de"), m.get("source"),
        " ".join(str(m.get("texte") or "").split())[:900], pj)


def presence(etat):
    appel("PUT", "/qr/api/conversation/presence", {"pour": AVEC, "etat": etat, "auteur": AUTEUR})


def cmd_suivre(a):
    e = charger()
    if e.get("depuis") is None:
        # au premier lancement : partir du dernier message, sans redire l'historique
        try:
            tout, _ = messages_depuis(0)
            e["depuis"] = max([m.get("id", 0) for m in tout] or [0])
        except Exception as x:
            e["depuis"] = 0
            print("ERREUR %s : conversation — %s" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M"), str(x)[:200]), flush=True)
        sauver(e)
    print("SUIVI de la conversation avec %s, depuis le message nº %s — toutes les %d s" % (AVEC, e["depuis"], PAUSE),
          flush=True)
    derniere_erreur = None
    while True:
        try:
            presence("ouverte")
            neufs, _ = messages_depuis(e["depuis"])
            de_lui = [m for m in neufs if str(m.get("de", "")) != AUTEUR]
            for m in de_lui:
                print(ligne(m), flush=True)
            if neufs:
                e["depuis"] = max(m.get("id", e["depuis"]) for m in neufs)
                sauver(e)
            if de_lui:
                appel("POST", "/qr/api/conversation/lu", {"avec": AVEC, "jusqu_a": max(m["id"] for m in de_lui)})
            derniere_erreur = None
        except Exception as x:  # le réseau, ou le serveur qui ne répond pas : dit une fois, réessaie
            quoi = str(x)[:200]
            if quoi != derniere_erreur:
                print("ERREUR %s : conversation — %s" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M"), quoi), flush=True)
                derniere_erreur = quoi
        time.sleep(PAUSE)


def cmd_voir(a):
    tout, rep = messages_depuis(0)
    for m in tout[-a.n:]:
        print("nº %s %s %s (%s) : %s%s" % (m.get("id"), m.get("cree"), m.get("de"), m.get("source"),
                                            " ".join(str(m.get("texte") or "").split())[:300],
                                            "  [%d pièce(s)]" % len(m["pieces"]) if m.get("pieces") else ""))
    print("%d message(s) ; présence d'Eve : %s" % (len(tout), rep.get("presence")))


def cmd_repondre(a):
    for f in a.joindre or []:
        if not os.path.isfile(f):
            sys.exit("refus : pièce introuvable : %s" % f)
    if not a.ecrire:
        print("SIMULATION : à %s, « %s »%s ; --ecrire pour de vrai." % (
            AVEC, a.texte[:300], (" avec " + ", ".join(os.path.basename(f) for f in a.joindre)) if a.joindre else ""))
        return
    ids = []
    for f in a.joindre or []:
        with open(f, "rb") as fh:
            rep = appel("POST", "/qr/api/conversation/pieces?avec=%s&auteur=%s&nom=%s"
                        % (q(AVEC), q(AUTEUR), q(os.path.basename(f))), brut=fh.read())
        ids.append(rep["piece"]["id"])
    rep = appel("POST", "/qr/api/conversation/messages",
                {"avec": AVEC, "texte": a.texte, "auteur": AUTEUR, "cle": str(uuid.uuid4()), "pieces": ids})
    print("ÉCRIT :", json.dumps(rep.get("message") or rep, ensure_ascii=False)[:300])


def cmd_piece(a):
    # L'identifiant d'une pièce est un texte (ou un numéro) : il se passe tel quel, codé pour l'adresse.
    contenu = appel("GET", "/qr/api/conversation/pieces/%s" % q(str(a.id)), reponse_brute=True)
    if os.path.exists(a.sortie):
        sys.exit("refus : existe déjà : %s" % a.sortie)
    with open(a.sortie, "wb") as fh:
        fh.write(contenu)
    print("enregistrée : %s (%d octets)" % (a.sortie, len(contenu)))


def cmd_classee(a):
    if not a.ecrire:
        print("SIMULATION : la pièce nº %s classée à « %s » ; --ecrire pour de vrai." % (a.id, a.ou))
        return
    rep = appel("PUT", "/qr/api/conversation/pieces/%s/classee" % q(str(a.id)), {"ou": a.ou, "auteur": AUTEUR})
    print("CLASSÉE :", json.dumps(rep, ensure_ascii=False)[:300])


def sans_reponse(tout, jusqua):
    """Les messages de la personne, jusqu'au numéro `jusqua`, après lesquels l'équipe n'a encore rien écrit.

    La règle d'Eve : ne jamais archiver un échange dont le dernier message de la personne n'a pas encore sa réponse.
    La garde du serveur ne suffit pas : la veille marque « lus » les messages de la personne dès qu'elle les voit,
    avant la réponse.
    """
    reste = []
    for m in tout:
        if m.get("de") == AVEC and m.get("id", 0) <= jusqua:
            suite = [x for x in tout if x.get("id", 0) > m.get("id", 0) and x.get("de") != AVEC]
            if not suite:
                reste.append(m.get("id"))
    return reste


def cmd_archiver(a):
    """Cacher du panneau un échange réglé, jamais l'effacer (POST /qr/api/conversation/archiver)."""
    tout, _ = messages_depuis(0)
    if a.message is not None:
        portee, borne = {"message": a.message}, a.message
    elif a.jusqua is not None:
        portee, borne = {"jusqua": a.jusqua}, a.jusqua
    else:
        portee, borne = {"lus": True}, max((m.get("id", 0) for m in tout), default=0)
    if a.message is not None:
        vises = [m for m in tout if m.get("id") == a.message]
    else:
        vises = [m for m in tout if m.get("id", 0) <= borne and not m.get("archive")]
    attend = [n for n in sans_reponse(tout, borne) if any(m.get("id") == n for m in vises)]
    if attend and not a.forcer:
        sys.exit("refus : le message nº %s de %s attend encore une réponse d'Eve (la règle : on n'archive pas un échange "
                 "en cours) ; répondre d'abord, ou --forcer si la personne l'a demandé." % (
                     ", ".join(map(str, attend)), AVEC))
    non_lus = [m.get("id") for m in vises if not m.get("luLe")]
    print("À archiver, conversation de %s : %d message(s) (nº %s)%s." % (
        AVEC, len(vises), ", ".join(str(m.get("id")) for m in vises) or "—",
        (" ; pas encore lus, le serveur les sautera : nº " + ", ".join(map(str, non_lus))) if non_lus else ""))
    if not a.ecrire:
        print("SIMULATION — rien n'est archivé ; --ecrire pour de vrai.")
        return
    rep = appel("POST", "/qr/api/conversation/archiver", dict(portee, avec=AVEC, auteur=AUTEUR))
    print("ARCHIVÉ : %s message(s), geste nº %s (pour tout ramener : ramener --geste %s) ; sautés : %s ; archivés en tout : %s"
          % (rep.get("touches"), rep.get("geste"), rep.get("geste"), rep.get("sautes") or "aucun", rep.get("archivees")))


def cmd_ramener(a):
    """Remettre dans le panneau un message ou tout un geste (POST /qr/api/conversation/desarchiver)."""
    portee = {"message": a.message} if a.message is not None else {"geste": a.geste}
    if not a.ecrire:
        print("SIMULATION : ramener %s dans la conversation de %s ; --ecrire pour de vrai." % (
            ("le message nº %d" % a.message) if a.message is not None else ("le geste nº %s" % a.geste), AVEC))
        return
    rep = appel("POST", "/qr/api/conversation/desarchiver", dict(portee, avec=AVEC, auteur=AUTEUR))
    print("RAMENÉ : %s message(s) ; archivés en tout : %s" % (rep.get("touches"), rep.get("archivees")))


def cmd_fermer(a):
    presence("fermee")
    print("présence d'Eve : fermée")


def main():
    try:  # la console Windows écrit en cp1252 : les accents des messages passent en UTF-8
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description="La conversation de chaque personne avec Eve, au tableau de bord d'EG.")
    ap.add_argument("--avec", help="la personne dont on suit la conversation (sinon : celle du poste)")
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("suivre").set_defaults(f=cmd_suivre)
    v = sp.add_parser("voir"); v.add_argument("--n", type=int, default=20); v.set_defaults(f=cmd_voir)
    r = sp.add_parser("repondre"); r.add_argument("--texte", required=True); r.add_argument("--joindre", nargs="*")
    r.add_argument("--ecrire", action="store_true"); r.set_defaults(f=cmd_repondre)
    p = sp.add_parser("piece"); p.add_argument("id"); p.add_argument("--sortie", required=True)
    p.set_defaults(f=cmd_piece)
    c = sp.add_parser("classee"); c.add_argument("id"); c.add_argument("--ou", required=True)
    c.add_argument("--ecrire", action="store_true"); c.set_defaults(f=cmd_classee)
    sp.add_parser("fermer").set_defaults(f=cmd_fermer)
    ar = sp.add_parser("archiver"); g = ar.add_mutually_exclusive_group(required=True)
    g.add_argument("--message", type=int); g.add_argument("--jusqua", type=int); g.add_argument("--lus", action="store_true")
    ar.add_argument("--forcer", action="store_true", help="archiver même si la personne attend une réponse (sur sa demande)")
    ar.add_argument("--ecrire", action="store_true"); ar.set_defaults(f=cmd_archiver)
    ra = sp.add_parser("ramener"); g = ra.add_mutually_exclusive_group(required=True)
    g.add_argument("--message", type=int); g.add_argument("--geste", type=int)
    ra.add_argument("--ecrire", action="store_true"); ra.set_defaults(f=cmd_ramener)
    a = ap.parse_args()
    global AVEC, ETAT
    AVEC = (a.avec or "").strip() or personne_du_poste()
    ETAT = chemin_etat(AVEC)
    if not acces_base.jeton():
        sys.exit("refus : le jeton d'Eve manque (python scripts/acces_base.py --verifier)")
    a.f(a)


if __name__ == "__main__":
    main()
