#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""menu_equipe.py — le menu d'entrée de l'équipe : la page « Menu Equipe IA.html », servie sur CE poste, dont les
boutons ouvrent Eve, l'équipe du poste ou un membre, et affichent les documents de la trousse et son manuel
(« Manuel d'utilisation.html », « Manuel d'installation.html »).

    python scripts/menu_equipe.py              # sert le menu et l'ouvre dans le navigateur (Menu Equipe IA.bat)
    python scripts/menu_equipe.py --voir       # dit ce qu'il servirait, sans rien servir ni ouvrir
    python scripts/menu_equipe.py --essai      # sert le menu, l'éprouve (sans rien lancer), puis s'arrête

La page se lit aussi seule (un double-clic sur « Menu Equipe IA.html ») : ses boutons disent alors où double-cliquer.
Servie par ce script, elle reçoit l'état du poste et ses boutons lancent les lanceurs de la trousse.

Les gardes : le serveur n'écoute que 127.0.0.1, sur un port libre tiré au hasard ; chaque demande porte un jeton tiré
au hasard au départ (dans l'adresse pour une page, dans l'en-tête X-Jeton pour un lancement) ; l'en-tête Host doit être
celui du serveur ; il ne lance que les lanceurs de la trousse, jamais une commande reçue ; il n'affiche que les
documents .md et .txt de la trousse ; il s'arrête seul après quatre heures sans demande, ou quand on ferme sa
fenêtre. Un membre s'ouvre par `ouvrir_collegue.py <clé> --ouvrir`, qui refuse une session déjà ouverte.
MENU_ESSAI=1 : rien n'est lancé, la réponse dit ce qui l'aurait été (les essais de la trousse).
"""
import hmac
import html
import json
import os
import re
import secrets
import subprocess
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

ICI = os.path.dirname(os.path.abspath(__file__))
RACINE = os.path.dirname(ICI)
PAGE = os.path.join(RACINE, "Menu Equipe IA.html")
MANUELS = {"/utilisation": os.path.join(RACINE, "Manuel d'utilisation.html"),
           "/installation": os.path.join(RACINE, "Manuel d'installation.html"),
           "/user-manual": os.path.join(RACINE, "User manual.html"),
           "/installation-manual": os.path.join(RACINE, "Installation manual.html")}
sys.path.insert(0, ICI)
import entreprise  # noqa: E402

try:
    import ouvrir_collegue as _oc  # noqa: E402
except Exception:  # un poste sans pywin32, par exemple : le menu sert quand même
    _oc = None

JETON = secrets.token_urlsafe(24)
INACTIF = 4 * 3600
ESSAI = os.environ.get("MENU_ESSAI") == "1"
_dernier = [time.time()]

CIBLES = ("equipe", "eve") + tuple(c for c in entreprise.SESSIONS if c != "eve")


def _lanceur(cle):
    """Le chemin du lanceur d'une cible de la trousse ; « » s'il n'existe pas."""
    if cle == "equipe":
        p = os.path.join(RACINE, "Equipe IA.bat")
    elif cle == "clara":
        p = next((os.path.join(RACINE, n) for n in sorted(os.listdir(RACINE))
                  if n.lower().startswith("charg") and n.lower().endswith("de projet.bat")), "")
    else:
        p = os.path.join(RACINE, *entreprise.MEMBRES.get(cle, {}).get("lanceur", "").split("\\"))
    return p if p and os.path.isfile(p) else ""


def _dossier_de_seance(cle):
    """Le dossier où la séance du membre s'ouvre (pour savoir si elle est déjà ouverte)."""
    if cle == "eve":
        return RACINE
    if cle == "dessinateur":
        return r"C:\Dev\Dessinateur"
    d = entreprise.MEMBRES.get(cle, {}).get("dossier", "")
    return os.path.join(RACINE, d) if d else ""


def _ouvert(cle):
    f = getattr(_oc, "deja_ouverte", None) if _oc else None
    dossier = _dossier_de_seance(cle)
    if not f or not dossier:
        return False
    try:
        return bool(f(dossier))
    except Exception:
        return False


def _present(cle):
    if not _lanceur(cle):
        return False
    if cle == "estimateur":
        return os.path.isdir(r"C:\Dev\Metres")
    if cle == "dessinateur":
        return os.path.isfile(r"C:\Dev\Dessinateur\CLAUDE.md")
    return True


def etat():
    p = entreprise.poste_de_la_session()
    serveur = entreprise.poste(entreprise.cle_du_serveur())
    return {
        "nom": entreprise.NOM if entreprise.est_rempli() else "",
        "rempli": entreprise.est_rempli(),
        "manques": len(entreprise.manques()),
        "poste": p.get("nom") or "",
        "serveur": serveur.get("nom") or "",
        "est_serveur": bool(serveur) and entreprise.cle_du_poste_de_la_session() == entreprise.cle_du_serveur(),
        "membres": {c: {"ouvert": _ouvert(c), "present": _present(c)} for c in entreprise.SESSIONS},
    }


def _demarrer(titre, chemin):
    """Ouvre un lanceur dans sa propre fenêtre, comme un double-clic."""
    if ESSAI:
        return "ESSAI : serait ouvert : %s" % chemin
    subprocess.Popen('start "%s" "%s"' % (titre, chemin), shell=True, cwd=os.path.dirname(chemin))
    return ""


def ouvrir(cible):
    """Ouvre une cible ; rend (ok, message). Un ancien nom de membre vaut le nouveau (entreprise.ANCIENS_NOMS)."""
    cible = entreprise.nom_actuel(cible)
    if cible not in CIBLES:
        return False, "Cible inconnue."
    if not entreprise.est_rempli() and cible not in ("eve", "equipe"):
        return False, "Le profil de l'entreprise reste à remplir : ouvrez d'abord Eve, qui mène l'installation."
    chemin = _lanceur(cible)
    if not chemin:
        return False, "Le lanceur est introuvable dans la trousse."
    if cible == "equipe":
        m = _demarrer("Equipe IA", chemin)
        return True, m or "L'équipe du poste s'ouvre : une fenêtre par session. Celle d'Equipe IA.bat demande qui est devant le poste."
    if cible == "eve":
        if _ouvert("eve"):
            return False, "Eve est déjà ouverte sur ce poste : jamais deux Eve."
        m = _demarrer("Adjointe", chemin)
        return True, m or "Eve s'ouvre dans sa propre fenêtre."
    # un membre : par ouvrir_collegue.py, qui connaît les règles du poste et refuse une session déjà ouverte
    commande = [sys.executable, os.path.join(ICI, "ouvrir_collegue.py"), cible]
    if not ESSAI:
        commande.append("--ouvrir")
    try:
        r = subprocess.run(commande, cwd=RACINE, capture_output=True, timeout=90,
                           env=dict(os.environ, PYTHONIOENCODING="utf-8"))
        sortie = (r.stdout or b"").decode("utf-8", "replace").strip() or (r.stderr or b"").decode("utf-8", "replace").strip()
    except (OSError, subprocess.SubprocessError) as e:
        return False, "ouvrir_collegue.py n'a pas répondu : %s" % e
    nom = entreprise.MEMBRES[cible]["prenom"]
    lignes = [l for l in sortie.splitlines() if l.strip()][-4:]
    texte = "\n".join(lignes) if lignes else ("%s s'ouvre dans sa propre fenêtre." % nom)
    return r.returncode == 0, texte


# ------------------------------------------------------------------ un Markdown simple, pour lire les documents
def _en_ligne(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*([^*\n]+)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" rel="noopener noreferrer" target="_blank">\1</a>', t)
    return t


def markdown(texte):
    sortie, para, liste, code, table = [], [], None, None, []

    def fermer_para():
        if para:
            sortie.append("<p>%s</p>" % _en_ligne(" ".join(para)))
            para.clear()

    def fermer_liste():
        nonlocal liste
        if liste:
            sortie.append("<%s>%s</%s>" % (liste[0], "".join("<li>%s</li>" % _en_ligne(x) for x in liste[1]), liste[0]))
            liste = None

    def fermer_table():
        if table:
            lignes = [l for l in table if not re.match(r"^\|?\s*:?-{2,}", l.strip())]
            rangs = []
            for i, l in enumerate(lignes):
                cases = [c.strip() for c in l.strip().strip("|").split("|")]
                balise = "th" if i == 0 else "td"
                rangs.append("<tr>%s</tr>" % "".join("<%s>%s</%s>" % (balise, _en_ligne(c), balise) for c in cases))
            sortie.append("<table>%s</table>" % "".join(rangs))
            table.clear()

    for ligne in texte.replace("\r\n", "\n").split("\n"):
        if code is not None:
            if ligne.strip().startswith("```"):
                sortie.append("<pre><code>%s</code></pre>" % html.escape("\n".join(code)))
                code = None
            else:
                code.append(ligne)
            continue
        s = ligne.strip()
        if s.startswith("```"):
            fermer_para(), fermer_liste(), fermer_table()
            code = []
            continue
        if s.startswith("|"):
            fermer_para(), fermer_liste()
            table.append(s)
            continue
        fermer_table()
        if not s:
            fermer_para(), fermer_liste()
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", s)
        if m:
            fermer_para(), fermer_liste()
            n = len(m.group(1))
            sortie.append("<h%d>%s</h%d>" % (n, _en_ligne(m.group(2)), n))
            continue
        if re.match(r"^(-{3,}|\*{3,})$", s):
            fermer_para(), fermer_liste()
            sortie.append("<hr>")
            continue
        if s.startswith(">"):
            fermer_para(), fermer_liste()
            sortie.append("<blockquote>%s</blockquote>" % _en_ligne(s.lstrip("> ")))
            continue
        m = re.match(r"^([-*]|\d+[.)])\s+(.*)$", s)
        if m:
            fermer_para()
            sorte = "ol" if m.group(1)[0].isdigit() else "ul"
            if not liste or liste[0] != sorte:
                fermer_liste()
                liste = (sorte, [])
            liste[1].append(m.group(2))
            continue
        if liste and ligne.startswith(("  ", "\t")):
            liste[1][-1] += " " + s
            continue
        fermer_liste()
        para.append(s)
    if code is not None:
        sortie.append("<pre><code>%s</code></pre>" % html.escape("\n".join(code)))
    fermer_para(), fermer_liste(), fermer_table()
    return "\n".join(sortie)


PAGE_DOC = """<!DOCTYPE html><html lang="fr-CA"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>%(titre)s — Équipe IA</title>
<style>
body{margin:0;font-family:"Segoe UI",system-ui,sans-serif;line-height:1.6;color:#323130;background:#f4f8fc;
background-image:linear-gradient(rgba(0,120,212,.05) 1px,transparent 1px),linear-gradient(90deg,rgba(0,120,212,.05) 1px,transparent 1px);
background-size:24px 24px}
header{background:linear-gradient(135deg,#001a3d 0%%,#002050 40%%,#003366 100%%);color:#fff;padding:14px 24px;
font:700 1.3rem "Barlow Condensed","Arial Narrow",sans-serif;letter-spacing:.02em}
header small{display:block;font:500 .75rem ui-monospace,Consolas,monospace;letter-spacing:.08em;color:#9fd3fb;text-transform:uppercase}
main{max-width:980px;margin:24px auto 60px;padding:28px 34px;background:#fff;border:1.5px solid rgba(0,32,80,.5);box-shadow:6px 6px 0 rgba(0,120,212,.06)}
h1,h2,h3{font-family:"Barlow Condensed","Arial Narrow",sans-serif;color:#002050;line-height:1.15}
h1{font-size:2.2rem;border-bottom:3px solid #f97316;padding-bottom:6px}
h2{font-size:1.6rem;margin-top:1.8em}
code{font-family:"JetBrains Mono",Consolas,monospace;font-size:.88em;background:rgba(0,120,212,.07);padding:1px 5px;border-radius:4px}
pre{background:#00102a;color:#e5f2fd;padding:14px 16px;border-radius:6px;overflow:auto}
pre code{background:none;color:inherit}
table{border-collapse:collapse;width:100%%;margin:12px 0;font-size:.92rem}
th,td{border:1px solid rgba(0,32,80,.18);padding:7px 10px;text-align:left;vertical-align:top}
th{background:#DEECF9;color:#002050}
blockquote{margin:12px 0;padding:8px 14px;border-left:4px solid #0078D4;background:rgba(0,120,212,.06)}
a{color:#005A9E}
</style></head><body><header>Équipe IA<small>%(fichier)s</small></header><main>%(corps)s</main></body></html>"""


def document(rel):
    """Le document .md ou .txt de la trousse, rendu en HTML ; None s'il n'est pas permis."""
    rel = (rel or "").replace("/", "\\").strip("\\")
    if not rel or ".." in rel.split("\\") or not rel.lower().endswith((".md", ".txt")):
        return None
    chemin = os.path.normpath(os.path.join(RACINE, rel))
    if not chemin.lower().startswith(os.path.normpath(RACINE).lower() + os.sep) or not os.path.isfile(chemin):
        return None
    with open(chemin, encoding="utf-8-sig", errors="replace") as f:
        texte = f.read()
    corps = markdown(texte) if rel.lower().endswith(".md") else "<pre>%s</pre>" % html.escape(texte)
    return PAGE_DOC % {"titre": html.escape(os.path.basename(rel)), "fichier": html.escape(rel), "corps": corps}


# ------------------------------------------------------------------ le serveur
class Menu(BaseHTTPRequestHandler):
    server_version = "EquipeIA-Menu"
    sys_version = ""

    def log_message(self, fmt, *args):  # la fenêtre reste lisible
        pass

    def _entetes(self, code, sorte, longueur):
        self.send_response(code)
        self.send_header("Content-Type", sorte)
        self.send_header("Content-Length", str(longueur))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; "
                         "img-src data:; font-src data:; connect-src 'self'; frame-ancestors 'none'; "
                         "base-uri 'none'; form-action 'none'")
        self.end_headers()

    def _repondre(self, code, corps, sorte="text/html; charset=utf-8"):
        donnees = corps.encode("utf-8")
        self._entetes(code, sorte, len(donnees))
        self.wfile.write(donnees)

    def _hote_permis(self):
        port = self.server.server_address[1]
        return (self.headers.get("Host") or "") in ("127.0.0.1:%d" % port, "localhost:%d" % port)

    def _jeton_permis(self, valeur):
        return bool(valeur) and hmac.compare_digest(valeur, JETON)

    def do_GET(self):  # noqa: N802
        _dernier[0] = time.time()
        if not self._hote_permis():
            return self._repondre(403, "Refusé.")
        u = urlparse(self.path)
        q = parse_qs(u.query)
        if not self._jeton_permis((q.get("t") or [""])[0]):
            return self._repondre(403, "<p>Ouvrez le menu par <b>Menu Equipe IA.bat</b>.</p>")
        if u.path in ("/", "/menu"):
            try:
                with open(PAGE, encoding="utf-8") as f:
                    page = f.read()
            except OSError:
                return self._repondre(500, "Menu Equipe IA.html est introuvable.")
            config = json.dumps({"jeton": JETON, "etat": etat()}, ensure_ascii=False).replace("</", "<\\/")
            return self._repondre(200, page.replace("/*CONFIG*/null", config, 1))
        if u.path in MANUELS:
            try:
                with open(MANUELS[u.path], encoding="utf-8") as f:
                    return self._repondre(200, f.read())
            except OSError:
                return self._repondre(404, "Ce manuel est introuvable dans la trousse.")
        if u.path == "/etat":
            return self._repondre(200, json.dumps(etat(), ensure_ascii=False), "application/json; charset=utf-8")
        if u.path == "/doc":
            page = document((q.get("f") or [""])[0])
            if page is None:
                return self._repondre(404, "Document introuvable.")
            return self._repondre(200, page)
        return self._repondre(404, "Introuvable.")

    def do_POST(self):  # noqa: N802
        _dernier[0] = time.time()
        if not self._hote_permis() or not self._jeton_permis(self.headers.get("X-Jeton") or ""):
            return self._repondre(403, json.dumps({"ok": False, "message": "Refusé."}), "application/json")
        if urlparse(self.path).path != "/ouvrir" or "application/json" not in (self.headers.get("Content-Type") or ""):
            return self._repondre(404, json.dumps({"ok": False, "message": "Introuvable."}), "application/json")
        try:
            n = min(int(self.headers.get("Content-Length") or 0), 1024)
            cible = str(json.loads(self.rfile.read(n).decode("utf-8") or "{}").get("cible", ""))
        except (ValueError, AttributeError):
            cible = ""
        ok, texte = ouvrir(cible)
        return self._repondre(200, json.dumps({"ok": ok, "message": texte}, ensure_ascii=False),
                              "application/json; charset=utf-8")


def _veilleur(serveur):
    while True:
        time.sleep(60)
        if time.time() - _dernier[0] > INACTIF:
            print("Quatre heures sans demande : le menu s'arrête.")
            serveur.shutdown()
            return


def _essai(serveur):
    """Éprouve le menu servi : la page, l'état, un document, un refus sans jeton, un lancement à blanc."""
    import urllib.request
    import urllib.error
    port = serveur.server_address[1]
    base = "http://127.0.0.1:%d" % port
    resultats = []

    def lire(chemin, donnees=None, entetes=None):
        req = urllib.request.Request(base + chemin, data=donnees, headers=entetes or {})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            return e.code, ""

    code, page = lire("/?t=" + JETON)
    resultats.append(("la page", code == 200 and '"jeton"' in page and "/*CONFIG*/" not in page))
    code, _ = lire("/")
    resultats.append(("refus sans jeton", code == 403))
    code, j = lire("/etat?t=" + JETON)
    resultats.append(("l'état", code == 200 and '"membres"' in j))
    code, d = lire("/doc?f=LISEZ-MOI.md&t=" + JETON)
    resultats.append(("un document", code == 200 and "<h1>" in d))
    for route, chemin in MANUELS.items():
        if os.path.isfile(chemin):
            code, m = lire(route + "?t=" + JETON)
            resultats.append(("le manuel " + route[1:], code == 200 and "<html" in m.lower()))
    code, _ = lire("/doc?f=..%5C..%5Cx.md&t=" + JETON)
    resultats.append(("refus hors de la trousse", code == 404))
    code, r = lire("/ouvrir", json.dumps({"cible": "ingenieur"}).encode(),
                   {"Content-Type": "application/json", "X-Jeton": JETON})
    resultats.append(("un lancement à blanc", code == 200 and '"message"' in r))
    code, _ = lire("/ouvrir", json.dumps({"cible": "eve"}).encode(), {"Content-Type": "application/json"})
    resultats.append(("refus d'un lancement sans jeton", code == 403))
    for quoi, bon in resultats:
        print("  %-34s %s" % (quoi, "OK" if bon else "ÉCHEC"))
    serveur.shutdown()
    return all(b for _, b in resultats)


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "--voir" in argv:
        print("Le menu servirait : %s" % PAGE)
        print("Les cibles : %s" % ", ".join("%s (%s)" % (c, _lanceur(c) or "absent") for c in CIBLES))
        return 0
    if not os.path.isfile(PAGE):
        print("Menu Equipe IA.html est introuvable dans %s" % RACINE)
        return 1
    if "--essai" in argv:
        os.environ["MENU_ESSAI"] = "1"
        globals()["ESSAI"] = True
    serveur = ThreadingHTTPServer(("127.0.0.1", 0), Menu)
    port = serveur.server_address[1]
    adresse = "http://127.0.0.1:%d/?t=%s" % (port, JETON)
    if "--essai" in argv:
        t = threading.Thread(target=serveur.serve_forever, daemon=True)
        t.start()
        ok = _essai(serveur)
        print("Essai du menu : %s" % ("réussi" if ok else "ÉCHEC"))
        return 0 if ok else 1
    threading.Thread(target=_veilleur, args=(serveur,), daemon=True).start()
    print("Le menu de l'équipe est servi sur ce poste seulement : %s" % adresse.split("?")[0])
    print("Il s'ouvre dans le navigateur. Garder cette fenêtre ouverte tant qu'on s'en sert ; la fermer arrête le menu.")
    webbrowser.open(adresse)
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
