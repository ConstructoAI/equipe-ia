"""outlook_mail.py — Contrôle complet d'une boîte Outlook depuis Python (MAPI/COM).

Lire, chercher, rédiger, répondre, envoyer, classer, supprimer. Fonctionne avec le profil Outlook déjà authentifié sur
le poste : aucun mot de passe, aucun jeton, aucune inscription d'application, aucun accès administrateur.

Prérequis : Windows, Outlook (classique) installé et LANCÉ, `pip install pywin32`.

    python outlook_mail.py accounts
    python outlook_mail.py folders
    python outlook_mail.py list   --folder inbox --limit 25 [--unread] [--query TEXTE]
    python outlook_mail.py search --query TEXTE [--folder all] [--limit 50]
    python outlook_mail.py read   --id <EntryID> [--html]
    python outlook_mail.py thread --id <EntryID>
    python outlook_mail.py draft  --to client@exemple.ca --subject "..." --body "..." [--cc ADRESSE] [--bcc ADRESSE]
                                  [--attach F ...] [--signature NOM]
    python outlook_mail.py reply  --id <EntryID> --body "..." [--all] [--attach F ...]
    python outlook_mail.py pieces --id <EntryID> [--sortir DOSSIER] [--rang N]      # n'écrase rien
    python outlook_mail.py edit   --id <EntryID> [--to/--cc ...] [--ajouter F ...] [--retirer NOM ...]   # brouillon seul
    python outlook_mail.py forward --id <EntryID> --to ... [--body "..."] [--sans-pieces]          # en brouillon
    python outlook_mail.py send   --id <EntryID> --yes-send
    python outlook_mail.py move   --id <EntryID> --folder archive
    python outlook_mail.py mark   --id <EntryID> [--unread]
    python outlook_mail.py flag   --id <EntryID> [--off]
    python outlook_mail.py delete --id <EntryID>

Ajoutez --json à n'importe quelle commande pour une sortie exploitable par script. Ajoutez --account "adresse@domaine"
pour cibler une boîte précise (sinon : compte par défaut du profil). Les deux se placent AVANT la sous-commande.

Deux garde-fous sont codés en dur, volontairement :
  * `send` refuse de partir sans --yes-send. La session, elle, s'arrête toujours au brouillon (règle 1) : la
    personne dont c'est la boîte le relit et clique « Envoyer ».
  * `delete` déplace vers les Éléments supprimés et refuse d'agir sur un message
    qui s'y trouve déjà. Aucune purge définitive n'est exposée.

Deux refus sur les signatures :
  * `draft --signature` exige un NOM : aucune signature par défaut, celle d'une personne partirait sous le nom d'une
    autre. Le NOM est celui d'un `profiles/signature_<NOM>.html`, ou, sans ce fichier, un rôle (ou une clé) du profil
    de l'entreprise — dirigeant, repondant, chantier, comptabilite — dont la signature se bâtit du profil.
  * `reply --signature` (et `forward --signature`) est refusé : Reply() pose déjà la signature d'Outlook, et la nôtre
    la doublerait. Le texte d'une réponse se pose juste après la balise <body…>, au-dessus de la signature d'Outlook
    et de la citation.

`pieces --sortir` et `forward` refusent un courriel SUSPECT (règle 6, verifier_courriels.py), sauf
--verifie-par-une-personne, une fois qu'une personne l'a vérifié.
"""
import argparse, json, sys, datetime, os, io, re

try:
    import win32com.client as win32
    import pythoncom
except ImportError:
    sys.exit("pywin32 manquant.  ->  pip install pywin32")

# Identifiants de dossiers par défaut d'Outlook (OlDefaultFolders)
OL = dict(deleted=3, outbox=4, sent=5, inbox=6, calendar=9, contacts=10,
          journal=11, notes=12, tasks=13, drafts=16, junk=23)
OL_MAIL_ITEM = 43  # olMail
CREATE_MAIL = 0  # olMailItem


# --------------------------------------------------------------- connexion
def ns():
    return win32.Dispatch("Outlook.Application").GetNamespace("MAPI")


def list_accounts():
    n, out = ns(), []
    for i in range(1, n.Folders.Count + 1):
        try:
            f = n.Folders.Item(i)
            out.append(dict(name=f.Name, items=f.Folders.Count))
        except Exception:
            pass
    return out


def store_root(account=None):
    """Racine du magasin visé. Sans --account : celui de la boîte par défaut."""
    n = ns()
    if account:
        for i in range(1, n.Folders.Count + 1):
            f = n.Folders.Item(i)
            if account.lower() in f.Name.lower():
                return f
        raise SystemExit(f"compte introuvable : {account}\n"
                         f"comptes disponibles : "
                         f"{', '.join(a['name'] for a in list_accounts())}")
    try:
        return n.GetDefaultFolder(OL["inbox"]).Parent
    except Exception:
        return n.Folders.Item(1)


def folder_path(f):
    parts, cur, guard = [], f, 0
    while cur is not None and guard < 20:
        guard += 1
        try:
            parts.append(cur.Name)
            cur = cur.Parent
            if cur is None or not hasattr(cur, "Name"):
                break
        except Exception:
            break
    return "/".join(reversed(parts))


def resolve_folder(name, account=None):
    """Accepte un alias (inbox, sent, drafts…), un nom simple, ou un chemin A/B."""
    name = (name or "inbox").strip()
    key = name.lower()
    if key in OL:
        f = ns().GetDefaultFolder(OL[key])
        if account:  # forcer le bon magasin
            root = store_root(account)
            if not folder_path(f).startswith(root.Name):
                found = _find(root, [f.Name.lower()])
                if found:
                    return found
        return f
    root = store_root(account)
    if key in ("root", "racine"):
        return root
    parts = [p for p in key.replace("\\", "/").split("/") if p]
    found = _find(root, parts)
    if found is None:
        raise SystemExit(f"dossier introuvable : {name}")
    return found


def _find(root, parts):
    best = None
    for f in _walk(root):
        try:
            fp = folder_path(f).lower()
        except Exception:
            continue
        if fp.endswith("/".join(parts)) or f.Name.lower() == parts[-1]:
            if best is None or len(fp) < len(folder_path(best)):
                best = f
    return best


def _walk(f, depth=0, maxdepth=5):
    yield f
    if depth >= maxdepth:
        return
    try:
        for i in range(1, f.Folders.Count + 1):
            yield from _walk(f.Folders.Item(i), depth + 1, maxdepth)
    except Exception:
        return


# --------------------------------------------------------------- lecture
def _dt(v):
    try:
        return datetime.datetime(v.year, v.month, v.day,
                                 v.hour, v.minute, v.second).isoformat(" ")
    except Exception:
        return None


def brief(m, body_chars=0):
    """Dictionnaire normalisé décrivant un message. body_chars=-1 => corps entier."""
    d = {}
    for attr, key in (("EntryID", "id"), ("Subject", "subject"),
                      ("SenderName", "from"), ("SenderEmailAddress", "from_addr"),
                      ("To", "to"), ("CC", "cc"), ("Categories", "categories"),
                      ("ConversationTopic", "topic")):
        try:
            d[key] = getattr(m, attr)
        except Exception:
            d[key] = None
    for attr, key in (("ReceivedTime", "received"), ("SentOn", "sent")):
        try:
            d[key] = _dt(getattr(m, attr))
        except Exception:
            d[key] = None
    for attr, key, dflt in (("UnRead", "unread", False), ("Size", "size", 0),
                            ("FlagStatus", "flag", 0), ("Importance", "importance", 1)):
        try:
            d[key] = getattr(m, attr)
        except Exception:
            d[key] = dflt
    try:
        d["attachments"] = [a.FileName for a in m.Attachments]
    except Exception:
        d["attachments"] = []
    try:
        d["folder"] = folder_path(m.Parent)
    except Exception:
        d["folder"] = None
    if body_chars:
        try:
            b = " ".join((m.Body or "").split())
            d["body"] = b if body_chars < 0 else b[:body_chars]
        except Exception:
            d["body"] = None
    return d


def iter_items(folder, limit=None, unread=False, newest=True):
    items = folder.Items
    try:
        items.Sort("[ReceivedTime]", newest)
    except Exception:
        pass
    if unread:
        try:
            items = items.Restrict("[UnRead] = True")
            items.Sort("[ReceivedTime]", newest)
        except Exception:
            pass
    out = []
    for it in items:
        try:
            if it.Class != OL_MAIL_ITEM:
                continue
        except Exception:
            continue
        out.append(it)
        if limit and len(out) >= limit:
            break
    return out


def matches(m, q):
    q = q.lower()
    for attr in ("Subject", "SenderName", "SenderEmailAddress", "To", "CC"):
        try:
            v = getattr(m, attr)
            if v and q in str(v).lower():
                return True
        except Exception:
            pass
    try:
        if m.Body and q in m.Body.lower():
            return True
    except Exception:
        pass
    return False


# --------------------------------------------------------------- commandes
def cmd_accounts(a):
    rows = list_accounts()
    print(json.dumps(rows, ensure_ascii=False, indent=2) if a.json
          else "\n".join("  " + r["name"] for r in rows))


def cmd_folders(a):
    rows = []
    for f in _walk(store_root(a.account)):
        try:
            rows.append(dict(path=folder_path(f), items=f.Items.Count,
                             unread=f.UnReadItemCount,
                             depth=folder_path(f).count("/")))
        except Exception:
            pass
    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
    else:
        base = min((r["depth"] for r in rows), default=0)
        for r in rows:
            if r["items"] or r["unread"]:
                pad = "  " * (r["depth"] - base)
                print(f"{pad}{r['path'].split('/')[-1]:<38} "
                      f"{r['items']:>6} élts  {r['unread']:>4} non lus")


def cmd_list(a):
    f = resolve_folder(a.folder, a.account)
    items = iter_items(f, (a.limit * 6 if a.query else a.limit), a.unread)
    if a.query:
        items = [m for m in items if matches(m, a.query)][:a.limit]
    emit([brief(m, 160) for m in items], a)


def cmd_search(a):
    if a.folder and a.folder.lower() != "all":
        folders = [resolve_folder(a.folder, a.account)]
    else:
        folders = list(_walk(store_root(a.account), maxdepth=3))
    rows = []
    for f in folders:
        try:
            for m in iter_items(f, 500):
                if matches(m, a.query):
                    rows.append(brief(m, 160))
                    if len(rows) >= a.limit:
                        break
        except Exception:
            continue
        if len(rows) >= a.limit:
            break
    emit(rows, a)


def cmd_read(a):
    m = ns().GetItemFromID(a.id)
    d = brief(m, -1)
    if a.html:
        try:
            d["html"] = m.HTMLBody
        except Exception:
            d["html"] = None
    if a.json:
        print(json.dumps(d, ensure_ascii=False, indent=2))
        return
    print(f"De      : {d['from']} <{d['from_addr']}>")
    print(f"À       : {d['to']}")
    if d["cc"]:
        print(f"Cc      : {d['cc']}")
    print(f"Date    : {d['received'] or d['sent']}")
    print(f"Dossier : {d['folder']}")
    print(f"Objet   : {d['subject']}")
    if d["attachments"]:
        print(f"PJ      : {', '.join(d['attachments'])}")
    print("-" * 72)
    print(d.get("body") or "")


def cmd_thread(a):
    src = ns().GetItemFromID(a.id)
    topic = (src.ConversationTopic or src.Subject or "").strip().lower()
    rows = []
    for f in _walk(store_root(a.account), maxdepth=3):
        try:
            for m in iter_items(f, 500):
                if (m.ConversationTopic or "").strip().lower() == topic:
                    rows.append(brief(m, 400))
        except Exception:
            continue
    rows.sort(key=lambda r: r["received"] or r["sent"] or "")
    emit(rows, a)


def compte_envoi(adresse):
    """Objet Account Outlook correspondant à `adresse`, ou None.

    Sans lui, un brouillon part TOUJOURS du compte par défaut du profil, quel que soit `--account` : le drapeau ne
    servirait qu'à choisir le magasin où LIRE.
    """
    if not adresse:
        return None
    comptes = win32.Dispatch("Outlook.Application").Session.Accounts
    besoin = adresse.lower().strip()
    for i in range(1, comptes.Count + 1):
        try:
            c = comptes.Item(i)
        except Exception:
            continue
        for attribut in ("SmtpAddress", "DisplayName", "UserName"):
            try:
                v = (getattr(c, attribut) or "").lower()
            except Exception:
                v = ""
            if v and (besoin == v or besoin in v):
                return c
    raise SystemExit(
        f"compte expéditeur introuvable : {adresse}\n"
        f"comptes du profil : " + ", ".join(
            (comptes.Item(i).SmtpAddress or comptes.Item(i).DisplayName or "?")
            for i in range(1, comptes.Count + 1)))


def _poser_expediteur(m, a):
    """Applique --account comme compte expéditeur, si demandé.

    ⚠️ L'affectation peut être SILENCIEUSEMENT IGNORÉE par Outlook : sur un compte IMAP ajouté au profil,
    `SendUsingAccount` relisait `None` après affectation, avant ET après `Save()`, et créer l'élément dans les
    Brouillons du compte levait « Vous n'avez pas l'autorisation de créer une entrée dans ce dossier ». Le compte
    était pourtant bien dans `Session.Accounts` et sa boîte lisible. Cause probable : compte non pleinement
    configuré pour l'envoi côté Outlook, pas un défaut d'API.

    On VÉRIFIE donc que l'affectation a pris, et on refuse plutôt que de laisser partir un brouillon depuis le
    mauvais expéditeur — une erreur qui ne se découvrirait que chez le destinataire.
    """
    demande = getattr(a, "account", None)
    compte = compte_envoi(demande)
    if compte is None:
        return None

    # `SendUsingAccount` n'est PAS relisible via pywin32 : elle rend `None` après affectation quel que soit le compte,
    # y compris le compte par défaut pour lequel l'envoi fonctionne. Vérifier par relecture était donc un faux test —
    # il refusait aussi le cas qui marchait. On raisonne sur le RANG.
    try:
        defaut = ns().Accounts.Item(1)
        est_defaut = (compte.SmtpAddress or "").lower() == (defaut.SmtpAddress or "").lower()
    except Exception:
        est_defaut = False

    if est_defaut:
        return compte  # rien à poser : c'est déjà l'expéditeur naturel

    m.SendUsingAccount = compte
    print(f"[avertissement] expéditeur « {compte.SmtpAddress} » demandé sur un compte "
          f"NON PAR DÉFAUT.\n"
          f"    Outlook ne permet pas de relire ce réglage : je ne peux pas garantir "
          f"qu'il a pris.\n"
          f"    OUVRE LE BROUILLON DANS OUTLOOK et vérifie le champ « De » avant "
          f"d'autoriser l'envoi.", file=sys.stderr)
    return compte


RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def charger_signature(nom):
    """La signature HTML `nom` : `profiles/signature_<nom>.html` s'il existe ; sinon, si `nom` est un rôle ou une clé
    du profil de l'entreprise, la signature bâtie du profil (signature_du_profil) ; sinon, refus.

    POURQUOI UN FICHIER PLUTÔT QU'OUTLOOK. Les signatures d'Outlook peuvent être INFONUAGIQUES : elles vivent dans la
    boîte Microsoft 365, se gèrent depuis Outlook Web et ne redescendent pas toujours dans
    `%APPDATA%\\Microsoft\\Signatures`. Et un brouillon créé par COM ne reçoit jamais de signature : Outlook ne les
    applique que dans sa propre fenêtre de rédaction.

    Un `profiles/signature_<nom>.html` s'extrait donc d'un COURRIEL RÉELLEMENT ENVOYÉ — la seule source qui dise ce
    qui part vraiment. ⚠️ En l'extrayant, resserrer les bornes : une extraction trop large emporte la réponse citée,
    donc l'adresse du destinataire de ce message-là.
    """
    chemin = os.path.join(RACINE, "profiles", f"signature_{nom}.html")
    if os.path.exists(chemin):
        with io.open(chemin, encoding="utf-8") as f:
            return f.read()
    sig = signature_du_profil(nom)
    if sig:
        return sig
    dispo = signatures_disponibles()
    raise SystemExit(
        f"signature introuvable : ni {chemin}, ni une personne du profil de l'entreprise sous « {nom} »\n"
        f"disponibles : {', '.join(dispo) if dispo else '(aucune)'}\n"
        f"Pour en ajouter une : remplir la personne au profil (profil_entreprise.json), ou extraire la signature\n"
        f"d'un courriel envoyé qui la porte et l'écrire dans profiles/signature_<nom>.html")


def signature_du_profil(nom):
    """La signature HTML d'une personne du profil de l'entreprise, par son rôle ou sa clé (dirigeant, repondant,
    chantier, comptabilite) : prénom et nom, titre, nom de l'entreprise, adresse de l'entreprise (si le profil la
    porte), le téléphone de la personne (« Cell : »), à défaut celui de l'entreprise (« Tél. : »), le courriel. Les
    mêmes lignes que la signature des demandes de prix (demande_soumission.py).

    « » si le profil ne nomme personne sous ce nom, ou s'il n'est pas encore rempli : une signature d'exemple ne part
    jamais dans un brouillon.
    """
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import entreprise
    except ImportError:
        return ""
    if not entreprise.est_rempli():
        return ""
    p = entreprise.personne(nom)
    if not p or not entreprise.nom_complet(p):
        return ""
    e = entreprise.profil().get("entreprise") or {}
    lignes = [entreprise.nom_complet(p), p.get("titre", ""), entreprise.NOM, e.get("adresse", "")]
    if (p.get("telephone") or "").strip():
        lignes.append("Cell : %s" % p["telephone"].strip())
    elif (e.get("telephone") or "").strip():
        lignes.append("Tél. : %s" % e["telephone"].strip())
    lignes.append(p.get("courriel", ""))
    return _texte_en_html("\n".join(l.strip() for l in lignes if l and l.strip()))


def signatures_disponibles():
    """Les NOM possibles, pour le dire au refus : ceux de `profiles/signature_<NOM>.html`, puis les rôles du profil
    de l'entreprise qui ont une personne."""
    dossier = os.path.join(RACINE, "profiles")
    fichiers = []
    if os.path.isdir(dossier):
        fichiers = sorted(f[10:-5] for f in os.listdir(dossier)
                          if f.startswith("signature_") and f.endswith(".html"))
    roles = []
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import entreprise
        if entreprise.est_rempli():
            roles = [r for r in entreprise.ROLES if entreprise.nom_complet(entreprise.personne(r))]
    except ImportError:
        pass
    return fichiers + [r for r in roles if r not in fichiers]


def _texte_en_html(corps):
    """Le texte brut en un bloc HTML : échappé, sauts de ligne en <br>."""
    echappe = (corps.replace("&", "&amp;").replace("<", "&lt;")
                    .replace(">", "&gt;").replace("\n", "<br>"))
    return f'<div style="font-family:Aptos,Calibri,sans-serif;font-size:12pt">{echappe}</div>'


def _corps_avec_signature(a):
    """Rend (html, utilise_html) en tenant compte de --signature."""
    corps = a.body or ""
    if not getattr(a, "signature", None):
        return corps, bool(getattr(a, "html_body", False))
    sig = charger_signature(a.signature)
    if getattr(a, "html_body", False):
        return corps + "<br>" + sig, True
    # Corps en texte + signature HTML : on passe en HTML en préservant les sauts de ligne, sinon le texte s'affiche en
    # un seul bloc.
    return _texte_en_html(corps) + f"<br>{sig}", True


def _resoudre(m):
    """Résout les destinataires d'un brouillon avant Save(). Posé par `m.To = …`, un destinataire peut rester NON
    RÉSOLU (son adresse vide, Resolved = False) : le brouillon ne part pas d'un téléphone, tant qu'on n'a pas retapé
    l'adresse ; ResolveAll() puis Save() le règle. Rend les noms restés non résolus ([] : tous résolus ; None : la
    résolution a échoué). Un échec ne perd jamais le brouillon : il se dit, et le brouillon s'enregistre quand même."""
    try:
        r = m.Recipients
        if not r.Count:
            return []
        r.ResolveAll()
        return [r.Item(i).Name for i in range(1, r.Count + 1) if not r.Item(i).Resolved]
    except Exception as e:
        print(f"[avertissement] les destinataires n'ont pas pu être résolus ({str(e)[:120]}) : ouvrir le brouillon "
              "et les vérifier avant l'envoi.", file=sys.stderr)
        return None


def _dire_non_resolus(non_resolus, sortie):
    """Un destinataire non résolu se dit, à l'écran et dans la sortie JSON (`non_resolus`)."""
    if non_resolus:
        print("[avertissement] destinataire(s) NON RÉSOLU(S) : " + ", ".join(non_resolus)
              + " — vérifier l'adresse avant l'envoi.", file=sys.stderr)
    if non_resolus is None or non_resolus:
        sortie["non_resolus"] = non_resolus
    return sortie


def cmd_draft(a):
    if a.signature == "":
        raise SystemExit(
            "refus : --signature exige un NOM, par exemple --signature dirigeant (un rôle du profil de l'entreprise,\n"
            "ou le <nom> d'un profiles/signature_<nom>.html). Aucune signature par défaut : celle d'une personne\n"
            "partirait sous le nom d'une autre.\n"
            "disponibles : " + (", ".join(signatures_disponibles()) or "(aucune)"))
    m = win32.Dispatch("Outlook.Application").CreateItem(CREATE_MAIL)
    _poser_expediteur(m, a)
    m.To = a.to
    if a.cc:
        m.CC = a.cc
    if a.bcc:
        m.BCC = a.bcc
    m.Subject = a.subject or ""
    corps, en_html = _corps_avec_signature(a)
    if en_html:
        m.HTMLBody = corps
    else:
        m.Body = corps
    for p in (a.attach or []):
        if os.path.exists(p):
            m.Attachments.Add(os.path.abspath(p))
        else:
            print(f"[avertissement] pièce jointe introuvable : {p}", file=sys.stderr)
    non_resolus = _resoudre(m)      # avant Save()
    m.Save()
    print(json.dumps(_dire_non_resolus(non_resolus, dict(status="brouillon créé", id=m.EntryID,
                                                         subject=m.Subject, to=m.To,
                                                         expediteur=_adresse_expediteur(m))),
                     ensure_ascii=False, indent=2))


def _adresse_expediteur(m):
    """Adresse réellement utilisée à l'envoi, pour la montrer avant d'envoyer."""
    try:
        c = m.SendUsingAccount
        if c is not None:
            return c.SmtpAddress or c.DisplayName
    except Exception:
        pass
    try:
        return ns().Accounts.Item(1).SmtpAddress + " (compte par défaut)"
    except Exception:
        return "(compte par défaut)"


# La balise ouvrante <body …> d'un HTMLBody, attributs compris.
_BODY = re.compile(r"<body\b[^>]*>", re.I)


def cmd_reply(a):
    # Refusé, et AVANT de toucher Outlook : Reply() pose déjà la signature d'Outlook, et --signature en ajouterait une
    # seconde au-dessus.
    if a.signature is not None:
        raise SystemExit(
            "refus : Reply() pose déjà la signature d'Outlook ; pour une réponse, "
            "ne pas passer --signature (voir CLAUDE.md).")
    src = ns().GetItemFromID(a.id)
    r = src.ReplyAll() if a.all else src.Reply()
    # Par défaut Outlook répond depuis le compte qui a REÇU le message, ce qui est le bon comportement ; --account
    # permet de le forcer autrement.
    _poser_expediteur(r, a)
    # Le texte se pose juste APRÈS la balise <body…>, d'un seul jet — au-dessus de la signature d'Outlook et de la
    # citation, qui restent intactes. Réécrire `.Body` en texte brut ferait perdre sa mise en forme à la citation
    # (piège 1 de CLAUDE.md).
    try:
        html_existant = r.HTMLBody or ""
    except Exception:
        html_existant = ""
    m = _BODY.search(html_existant)
    if m:
        r.HTMLBody = (html_existant[:m.end()] + _texte_en_html(a.body or "")
                      + html_existant[m.end():])
    else:
        print("[avertissement] aucune balise <body> dans la réponse : le texte "
              "est posé en tête du corps brut (repli) — la "
              "citation y perd sa mise en forme.", file=sys.stderr)
        r.Body = (a.body or "") + "\n\n" + (r.Body or "")
    # --attach : les pièces jointes s'ajoutent après le corps.
    _joindre(r, getattr(a, "attach", None))
    r.Save()
    print(json.dumps(dict(status="réponse enregistrée en brouillon", id=r.EntryID,
                          subject=r.Subject, to=r.To,
                          expediteur=_adresse_expediteur(r)),
                     ensure_ascii=False, indent=2))


# ---------------------------------------------------------------------------
# Les gestes sur les pièces jointes, les brouillons et les transferts (pieces, edit, forward, reply --attach).
# Aucun n'envoie : un brouillon reste un brouillon (règle 1).
# ---------------------------------------------------------------------------

def _joindre(m, chemins):
    """Joint des fichiers par leur chemin ABSOLU (Attachments.Add l'exige, piège 3 de CLAUDE.md)."""
    noms = []
    for p in (chemins or []):
        if os.path.exists(p):
            m.Attachments.Add(os.path.abspath(p))
            noms.append(os.path.basename(p))
        else:
            print(f"[avertissement] pièce jointe introuvable : {p}", file=sys.stderr)
    return noms


def _noms_pieces(m):
    return [m.Attachments.Item(i).FileName for i in range(1, m.Attachments.Count + 1)]


_INTERDITS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')


def _sans_ecraser(chemin):
    """Le chemin tel quel s'il est libre ; sinon « nom (2).ext », « nom (3).ext »… Jamais un fichier remplacé."""
    if not os.path.exists(chemin):
        return chemin
    base, ext = os.path.splitext(chemin)
    n = 2
    while os.path.exists("%s (%d)%s" % (base, n, ext)):
        n += 1
    return "%s (%d)%s" % (base, n, ext)


def _garde_regle6(m, a, geste):
    """Règle 6, dans le code : un courriel SUSPECT ne se dépouille pas
    (pieces --sortir) et ne se transfère pas (forward). Le verdict vient de verifier_courriels.py, comme `message --id`.
    S'il ne peut pas se calculer, on refuse aussi. --verifie-par-une-personne passe outre, une fois qu'une personne a
    vérifié le courriel (ce que dit la règle 6 pour ranger un SUSPECT).
    """
    if getattr(a, "verifie_par_une_personne", False):
        print("[règle 6] vérifié par une personne (--verifie-par-une-personne) : la garde est levée pour ce geste.",
              file=sys.stderr)
        return
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import verifier_courriels as vc
        import classer_courriels as cc
        racine_boite, boite = cc.magasin(a.account)
        res = vc.Verificateur(racine_boite, boite).evaluer(m)
    except SystemExit:
        raise
    except Exception as e:
        raise SystemExit(f"refus : la vérification de la règle 6 n'a pas pu se faire ({str(e)[:120]}) ; {geste} attend. "
                         "Vérifier d'abord : python scripts/verifier_courriels.py message --id …")
    if res.get("verdict") == vc.SUSPECT:
        raise SystemExit(f"refus : ce courriel est SUSPECT (règle 6) — {vc.raison_courte(res)} ; {geste} ne se fait pas. "
                         "Le dire à la personne. Une fois qu'elle l'a vérifié : --verifie-par-une-personne.")
    if res.get("verdict") == vc.A_VERIFIER:
        print(f"[règle 6] À VÉRIFIER — {vc.raison_courte(res)} : le signaler à la personne.", file=sys.stderr)


def cmd_pieces(a):
    """Les pièces jointes d'un message, par rang. Avec --sortir DOSSIER, les copie (ou la seule --rang N) dans ce
    dossier, sans jamais remplacer un fichier. Rien ne change dans Outlook. Un courriel SUSPECT ne se dépouille pas
    (règle 6) : --sortir le vérifie d'abord, et refuse un SUSPECT.
    """
    m = ns().GetItemFromID(a.id)
    if a.sortir:
        _garde_regle6(m, a, "la sortie des pièces")
    rangees = []
    for i in range(1, m.Attachments.Count + 1):
        att = m.Attachments.Item(i)
        nom = _INTERDITS.sub("_", att.FileName or att.DisplayName or ("piece_%d" % i)).strip() or ("piece_%d" % i)
        try:
            taille = att.Size
        except Exception:
            taille = None
        r = dict(rang=i, nom=nom, taille=taille)
        if a.sortir and (a.rang is None or a.rang == i):
            dossier = os.path.abspath(a.sortir)
            os.makedirs(dossier, exist_ok=True)
            cible = _sans_ecraser(os.path.join(dossier, nom))
            att.SaveAsFile(cible)
            r["sortie"] = cible
        rangees.append(r)
    if a.rang is not None and not any(r["rang"] == a.rang for r in rangees):
        raise SystemExit(f"refus : aucune pièce jointe au rang {a.rang} (il y en a {len(rangees)})")
    print(json.dumps(dict(sujet=m.Subject, pieces=rangees), ensure_ascii=False, indent=2))


def cmd_edit(a):
    """Retoucher un BROUILLON : ses destinataires (--to, --cc, --bcc remplacent la liste) et ses pièces jointes
    (--ajouter F…, --retirer NOM… par le nom exact). Jamais son corps ; jamais un message envoyé ou reçu. Rien ne
    part.
    """
    m = ns().GetItemFromID(a.id)
    if getattr(m, "Sent", False):
        raise SystemExit("refus : ce message n'est pas un brouillon (envoyé ou reçu) ; seul un brouillon se retouche.")
    if a.to is not None:
        m.To = a.to
    if a.cc is not None:
        m.CC = a.cc
    if a.bcc is not None:
        m.BCC = a.bcc
    retirees = []
    for nom in (a.retirer or []):
        trouve = False
        for i in range(m.Attachments.Count, 0, -1):
            if (m.Attachments.Item(i).FileName or "") == nom:
                m.Attachments.Item(i).Delete()
                retirees.append(nom)
                trouve = True
        if not trouve:
            print(f"[avertissement] aucune pièce jointe nommée exactement « {nom} »", file=sys.stderr)
    ajoutees = _joindre(m, a.ajouter)
    # Les destinataires se résolvent avant Save(), changés ou non (un brouillon déjà là, retouché
    # pour une pièce, se répare du même coup ; déjà résolus, rien ne change).
    non_resolus = _resoudre(m)
    m.Save()
    print(json.dumps(_dire_non_resolus(non_resolus, dict(status="brouillon retouché", id=m.EntryID, subject=m.Subject,
                                                         to=m.To, cc=m.CC, ajoutees=ajoutees, retirees=retirees,
                                                         pieces=_noms_pieces(m), expediteur=_adresse_expediteur(m))),
                     ensure_ascii=False, indent=2))


def cmd_forward(a):
    """Préparer un TRANSFERT en brouillon : le texte au-dessus de la citation, comme `reply`, et les pièces
    d'origine gardées (--sans-pieces les retire). Rien ne part. Comme Reply(), Forward() pose la signature
    d'Outlook : --signature est refusé.
    """
    if a.signature is not None:
        raise SystemExit("refus : Forward() pose déjà la signature d'Outlook ; ne pas passer --signature.")
    src = ns().GetItemFromID(a.id)
    _garde_regle6(src, a, "le transfert")
    f = src.Forward()
    _poser_expediteur(f, a)
    f.To = a.to
    if a.cc:
        f.CC = a.cc
    try:
        html_existant = f.HTMLBody or ""
    except Exception:
        html_existant = ""
    m = _BODY.search(html_existant)
    if m:
        f.HTMLBody = html_existant[:m.end()] + _texte_en_html(a.body or "") + html_existant[m.end():]
    else:
        f.Body = (a.body or "") + "\n\n" + (f.Body or "")
    if a.sans_pieces:
        for i in range(f.Attachments.Count, 0, -1):
            f.Attachments.Item(i).Delete()
    _joindre(f, a.attach)
    non_resolus = _resoudre(f)      # avant Save()
    f.Save()
    print(json.dumps(_dire_non_resolus(non_resolus, dict(status="transfert enregistré en brouillon", id=f.EntryID,
                                                         subject=f.Subject, to=f.To, pieces=_noms_pieces(f),
                                                         expediteur=_adresse_expediteur(f))),
                     ensure_ascii=False, indent=2))


def cmd_send(a):
    if not a.yes_send:
        raise SystemExit(
            "refus : l'envoi exige --yes-send.\n"
            "Ce drapeau matérialise un accord explicite de l'utilisateur pour CET envoi.")
    m = ns().GetItemFromID(a.id)
    to, subj = m.To, m.Subject
    m.Send()
    print(json.dumps(dict(status="envoyé", to=to, subject=subj),
                     ensure_ascii=False, indent=2))


def cmd_move(a):
    m = ns().GetItemFromID(a.id)
    dest = resolve_folder(a.folder, a.account)
    src = folder_path(m.Parent)
    m.Move(dest)
    print(json.dumps(dict(status="déplacé", de=src, vers=folder_path(dest)),
                     ensure_ascii=False, indent=2))


def cmd_mark(a):
    m = ns().GetItemFromID(a.id)
    m.UnRead = bool(a.unread)
    m.Save()
    print(json.dumps(dict(status="marqué", unread=m.UnRead), ensure_ascii=False, indent=2))


def cmd_flag(a):
    m = ns().GetItemFromID(a.id)
    m.FlagStatus = 0 if a.off else 2
    m.Save()
    print(json.dumps(dict(status="indicateur", flag=m.FlagStatus),
                     ensure_ascii=False, indent=2))


def cmd_delete(a):
    """Déplace vers les Éléments supprimés. RÉVERSIBLE. Jamais de purge définitive."""
    m = ns().GetItemFromID(a.id)
    cur = folder_path(m.Parent).lower()
    if any(k in cur for k in ("supprim", "deleted", "gelöscht", "eliminado")):
        raise SystemExit(
            "refus : ce message est déjà dans les Éléments supprimés.\n"
            "La suppression définitive n'est pas exposée par cet outil.\n"
            "Si vous la voulez, faites-la vous-même depuis Outlook.")
    subj = m.Subject
    m.Delete()
    print(json.dumps(dict(status="déplacé vers les Éléments supprimés (réversible)",
                          subject=subj), ensure_ascii=False, indent=2))


def emit(rows, a):
    if a.json:
        print(json.dumps(rows, ensure_ascii=False, indent=2))
        return
    for r in rows:
        mark = ("*" if r.get("unread") else " ") + ("@" if r.get("attachments") else " ")
        print(f"\n{mark} {r.get('received') or r.get('sent')}  [{r.get('folder')}]")
        print(f"    De    : {r.get('from')} <{r.get('from_addr')}>")
        print(f"    Objet : {r.get('subject')}")
        if r.get("body"):
            print(f"    Corps : {r['body'][:200]}")
        print(f"    ID    : {r.get('id')}")
    print(f"\n({len(rows)} message(s))")


# --------------------------------------------------------------- CLI
def main():
    p = argparse.ArgumentParser(
        description="Contrôle complet d'une boîte Outlook via MAPI/COM.")
    p.add_argument("--account", default=None,
                   help="adresse ou nom du magasin (défaut : compte principal)")
    p.add_argument("--json", action="store_true", help="sortie JSON")
    sub = p.add_subparsers(dest="cmd", required=True)

    def add(name, fn, help=""):
        s = sub.add_parser(name, help=help)
        s.set_defaults(func=fn)
        return s

    add("accounts", cmd_accounts, "lister les comptes du profil")
    add("folders", cmd_folders, "arborescence des dossiers avec compteurs")
    s = add("list", cmd_list, "lister les messages d'un dossier")
    s.add_argument("--folder", default="inbox")
    s.add_argument("--limit", type=int, default=25)
    s.add_argument("--unread", action="store_true")
    s.add_argument("--query", default=None)
    s = add("search", cmd_search, "rechercher dans plusieurs dossiers")
    s.add_argument("--query", required=True)
    s.add_argument("--folder", default="all")
    s.add_argument("--limit", type=int, default=50)
    s = add("read", cmd_read, "lire un message complet")
    s.add_argument("--id", required=True)
    s.add_argument("--html", action="store_true")
    s = add("thread", cmd_thread, "reconstituer un fil de discussion")
    s.add_argument("--id", required=True)
    s = add("draft", cmd_draft, "créer un brouillon")
    s.add_argument("--to", required=True)
    s.add_argument("--subject", default="")
    s.add_argument("--body", default="")
    s.add_argument("--cc", default="")
    s.add_argument("--bcc", default="")
    s.add_argument("--attach", nargs="*")
    s.add_argument("--html-body", action="store_true")
    s.add_argument("--signature", nargs="?", const="", default=None,
                   metavar="NOM",
                   help="ajouter une signature ; le NOM est obligatoire : celui d'un "
                        "profiles/signature_<NOM>.html, ou un rôle du profil de l'entreprise "
                        "(dirigeant, repondant, chantier, comptabilite). Le corps passe alors en HTML.")
    s = add("reply", cmd_reply, "préparer une réponse en brouillon")
    s.add_argument("--id", required=True)
    s.add_argument("--body", default="")
    s.add_argument("--all", action="store_true")
    # Gardé pour refuser en clair plutôt que sur « unrecognized arguments ».
    s.add_argument("--signature", nargs="?", const="", default=None,
                   metavar="NOM", help="REFUSÉ : Reply() pose déjà la signature "
                                       "d'Outlook (voir CLAUDE.md)")
    s.add_argument("--attach", nargs="*", help="joindre des fichiers à la réponse")
    s = add("pieces", cmd_pieces, "les pièces jointes d'un message ; --sortir DOSSIER les copie")
    s.add_argument("--id", required=True)
    s.add_argument("--sortir", default=None, metavar="DOSSIER")
    s.add_argument("--rang", type=int, default=None, help="une seule pièce, par son rang")
    s.add_argument("--verifie-par-une-personne", action="store_true",
                   help="lever la garde de la règle 6, une fois le courriel vérifié par une personne")
    s = add("edit", cmd_edit, "retoucher un brouillon : destinataires, pièces jointes (jamais le corps)")
    s.add_argument("--id", required=True)
    s.add_argument("--to", default=None)
    s.add_argument("--cc", default=None)
    s.add_argument("--bcc", default=None)
    s.add_argument("--ajouter", nargs="*", metavar="FICHIER")
    s.add_argument("--retirer", nargs="*", metavar="NOM")
    s = add("forward", cmd_forward, "préparer un transfert en brouillon")
    s.add_argument("--id", required=True)
    s.add_argument("--to", required=True)
    s.add_argument("--cc", default="")
    s.add_argument("--body", default="")
    s.add_argument("--attach", nargs="*")
    s.add_argument("--sans-pieces", action="store_true", help="retirer les pièces d'origine")
    s.add_argument("--verifie-par-une-personne", action="store_true",
                   help="lever la garde de la règle 6, une fois le courriel vérifié par une personne")
    s.add_argument("--signature", nargs="?", const="", default=None, metavar="NOM",
                   help="REFUSÉ : Forward() pose déjà la signature d'Outlook")
    s = add("send", cmd_send, "envoyer un brouillon existant")
    s.add_argument("--id", required=True)
    s.add_argument("--yes-send", action="store_true")
    s = add("move", cmd_move, "déplacer vers un dossier")
    s.add_argument("--id", required=True)
    s.add_argument("--folder", required=True)
    s = add("mark", cmd_mark, "marquer lu / non lu")
    s.add_argument("--id", required=True)
    s.add_argument("--unread", action="store_true")
    s = add("flag", cmd_flag, "poser / retirer l'indicateur de suivi")
    s.add_argument("--id", required=True)
    s.add_argument("--off", action="store_true")
    s = add("delete", cmd_delete, "déplacer vers les Éléments supprimés")
    s.add_argument("--id", required=True)

    a = p.parse_args()
    pythoncom.CoInitialize()
    try:
        a.func(a)
    except Exception as e:
        sys.exit(f"erreur : {e}\n"
                 f"(Outlook est-il lancé ? Le compte existe-t-il ? "
                 f"Essayez : python outlook_mail.py accounts)")
    finally:
        pythoncom.CoUninitialize()


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    main()
