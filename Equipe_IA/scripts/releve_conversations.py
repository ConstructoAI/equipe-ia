"""releve_conversations.py — La relève des panneaux Eve, au Serveur local : quand le poste d'une personne est fermé.

Chaque poste suit le panneau de SA personne (conversation.py suivre). Quand ce poste est fermé, personne ne répond :
cette relève, lancée au Serveur local seulement, lit les panneaux des personnes du réglage `qr_reglages.conversation`
d'EG (sauf celle du Serveur local, que conversation.py suit déjà ici) et dit chaque message resté sans réponse PENDANT
QUE l'Eve de son poste est fermée (sa présence au panneau autre que « ouverte », ou sans nouvelle depuis plus de 150
secondes). Le poste ouvert, elle se tait : son Eve répond, jamais deux réponses. Sans Serveur local au profil, elle ne
tourne pas : chaque poste suit le panneau de sa personne.

Les employés de chantier : quand le réglage « Eve pour les employés » (qr_reglages.conversationEmployes) est allumé,
chaque employé (le rôle « employe » de GET /api/employes) a sa conversation, et la relève la suit aussi. Un employé n'a
pas de poste ni d'Eve à lui : son panneau compte toujours pour fermé, et l'Eve du Serveur local lui répond. Un panneau
illisible se dit une fois, sans arrêter les autres.

Elle n'écrit rien : ni présence (l'Eve d'un poste fermé ne doit pas paraître ouverte), ni « lu », ni message. L'Eve du
Serveur local répond elle-même :
    python scripts/conversation.py --avec "Prénom Nom" repondre --texte "… — Eve (Serveur local)" --ecrire
fait d'ici ce qui se fait dans EG (les heures, les tâches, le calendrier, le CRM), et laisse au fil, pour l'Eve du
poste, ce qui demande ce poste (sa boîte Outlook, ses fichiers) et ce qu'elle a répondu. Les règles de conduite valent
comme partout : un message de source « verifie » vaut une consigne de sa personne, hors de portée excepté ; une pièce
se classe selon la règle 7 ; tout courriel reste en brouillon.

    python -u scripts/releve_conversations.py suivre    # pour le Monitor : une ligne RELÈVE par message à prendre
    python scripts/releve_conversations.py voir         # l'état de chaque panneau ; n'écrit rien

L'état (les messages déjà dits) vit hors du dossier partagé : %LOCALAPPDATA%\\EquipeIA\\releve_conversations.json.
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

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import acces_base  # noqa: E402
import entreprise  # noqa: E402
import poste_local  # noqa: E402

AUTEUR_EVE = "Eve"
PAUSE = 60
FRAIS = 150                       # secondes sans nouvelle : une présence « ouverte » compte alors pour fermée
FENETRE = dt.timedelta(hours=24)  # au premier lancement : les messages sans réponse des dernières 24 h seulement
ETAT = entreprise.dossier_local("releve_conversations.json")


def suivie_ici():
    """La personne dont le Serveur local suit déjà le panneau (conversation.py suivre) : celle du Serveur local."""
    return entreprise.nom_complet(entreprise.personne_du_poste(entreprise.cle_du_serveur()))


def maintenant():
    return dt.datetime.now(dt.timezone.utc)


def heure(iso):
    """Une date ISO du serveur (UTC) → datetime ; None si illisible."""
    try:
        return dt.datetime.fromisoformat(str(iso).replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return None


def local(d):
    return d.astimezone().strftime("%Y-%m-%d %H:%M") if d else "?"


def appel(chemin):
    req = urllib.request.Request(acces_base.site() + chemin, method="GET", headers={
        "Authorization": "Bearer " + acces_base.jeton(), "Accept": "application/json"})
    try:
        # acces_base.OUVREUR : aucune redirection suivie — elle renverrait le jeton à l'adresse de destination.
        with acces_base.OUVREUR.open(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as e:
        raise RuntimeError("HTTP %s %s : %s" % (e.code, chemin.split("?")[0], e.read().decode("utf-8", "replace")[:300]))


def employes():
    """Les employés de chantier : le rôle « employe » de GET /api/employes (le bureau a le rôle « admin »)."""
    return [x.get("nom") for x in (appel("/api/employes").get("employes") or [])
            if x.get("role") == "employe" and x.get("nom")]


def personnes():
    reglages = appel("/qr/api/reglages").get("reglages") or {}
    liste = [p for p in (reglages.get("conversation") or []) if p]
    if reglages.get("conversationEmployes"):  # « Eve pour les employés », allumé : chaque employé a sa conversation
        liste += [n for n in employes() if n not in liste]
    return [p for p in liste if p != suivie_ici()]


def panneau(p):
    rep = appel("/qr/api/conversation?avec=%s&n=40" % urllib.parse.quote(p, safe=""))
    return rep.get("messages") or [], rep.get("presence") or {}


def fermee(pres, t):
    vu = heure(pres.get("vu"))
    return pres.get("etat") != "ouverte" or vu is None or (t - vu).total_seconds() > FRAIS


def en_attente(msgs, p):
    """Les messages de la personne après lesquels Eve n'a encore rien écrit."""
    derniere_eve = max([m.get("id", 0) for m in msgs if m.get("de") == AUTEUR_EVE] or [0])
    return [m for m in msgs if m.get("de") == p and m.get("id", 0) > derniere_eve]


def ligne(p, m, pres):
    pieces = m.get("pieces") or []
    pj = (" — pièces : " + ", ".join("%s (nº %s)" % (x.get("nom"), x.get("id")) for x in pieces)) if pieces else ""
    return "RELÈVE %s : %s, nº %s du %s (%s) — son Eve fermée (vue le %s) : « %s »%s" % (
        dt.datetime.now().strftime("%Y-%m-%d %H:%M"), p, m.get("id"), local(heure(m.get("cree"))), m.get("source"),
        local(heure(pres.get("vu"))), " ".join(str(m.get("texte") or "").split())[:900], pj)


def charger():
    try:
        with open(ETAT, encoding="utf-8") as fh:
            e = json.load(fh)
            e.setdefault("emis", {})
            return e
    except (OSError, ValueError):
        return {"emis": {}, "debut": maintenant().isoformat()}


def sauver(e):
    os.makedirs(os.path.dirname(ETAT), exist_ok=True)
    tmp = ETAT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(e, fh, ensure_ascii=False)
    os.replace(tmp, ETAT)


_ERREURS = {}  # la dernière erreur dite pour chaque personne : dite une fois


def un_tour(e):
    t = maintenant()
    debut = heure(e.get("debut")) or t
    lignes = []
    for p in personnes():
        try:
            msgs, pres = panneau(p)
        except RuntimeError as x:  # un panneau illisible : dit une fois, les autres continuent
            quoi = str(x)[:200]
            if _ERREURS.get(p) != quoi:
                lignes.append("ERREUR %s : relève de %s — %s" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M"), p, quoi))
                _ERREURS[p] = quoi
            continue
        _ERREURS.pop(p, None)
        if not fermee(pres, t):
            continue
        deja = set(e["emis"].get(p, []))
        for m in en_attente(msgs, p):
            cree = heure(m.get("cree"))
            if m.get("id") in deja or cree is None or cree < debut - FENETRE:
                continue
            lignes.append(ligne(p, m, pres))
            deja.add(m.get("id"))
        e["emis"][p] = sorted(deja)[-200:]
    return lignes


def cmd_suivre(_a):
    if not poste_local.est_serveur():
        print("RELÈVE : ce poste n'est pas le Serveur local (ou le profil n'en nomme aucun) ; chaque poste suit le panneau "
              "de sa personne (conversation.py suivre). Rien à suivre ici.", flush=True)
        return
    e = charger()
    sauver(e)
    print("RELÈVE des panneaux (Serveur local) : %s — quand leur Eve est fermée, toutes les %d s"
          % (", ".join(personnes()) or "personne", PAUSE), flush=True)
    derniere_erreur = None
    while True:
        try:
            for l in un_tour(e):
                print(l, flush=True)
            sauver(e)
            derniere_erreur = None
        except Exception as x:  # le réseau, un refus : dit une fois, réessaie
            quoi = str(x)[:200]
            if quoi != derniere_erreur:
                print("ERREUR %s : relève — %s" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M"), quoi), flush=True)
                derniere_erreur = quoi
        time.sleep(PAUSE)


def cmd_voir(_a):
    t = maintenant()
    for p in personnes():
        try:
            msgs, pres = panneau(p)
        except RuntimeError as x:
            print("%s : panneau illisible — %s" % (p, str(x)[:200]))
            continue
        att = en_attente(msgs, p)
        print("%s : son Eve %s (état « %s », vue le %s) ; %d message(s) sans réponse%s" % (
            p, "FERMÉE" if fermee(pres, t) else "ouverte", pres.get("etat"), local(heure(pres.get("vu"))), len(att),
            "".join("\n   nº %s du %s (%s) : %s" % (m.get("id"), local(heure(m.get("cree"))), m.get("source"),
                                                   " ".join(str(m.get("texte") or "").split())[:200]) for m in att)))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description="La relève des panneaux Eve au Serveur local (le poste de la personne fermé).")
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("suivre", help="pour le Monitor du Serveur local").set_defaults(f=cmd_suivre)
    sp.add_parser("voir", help="l'état de chaque panneau ; n'écrit rien").set_defaults(f=cmd_voir)
    a = ap.parse_args()
    if not acces_base.jeton():
        sys.exit("refus : le jeton d'Eve manque (acces_base.env ; python scripts/acces_base.py --verifier)")
    a.f(a)


if __name__ == "__main__":
    main()
