"""check_setup.py — Vérifie que l'environnement permet de piloter Outlook.

    python scripts/check_setup.py             # diagnostic seul, ne modifie rien
    python scripts/check_setup.py --lancer    # démarre Outlook s'il dort

Avec `--lancer`, le script ouvre Outlook quand il n'est pas déjà là **et attend que MAPI réponde** : le processus
démarre bien avant que la couche COM soit servable, et interroger trop tôt donne « le serveur RPC n'est pas
disponible ». L'attente est plafonnée à 90 secondes.

MAPI se sonde dans un processus à part, borné : un Outlook figé (une fenêtre de connexion qui attend, « ne répond
pas ») bloquerait un appel COM sans fin, et seul un processus se tue. Un Outlook qui tourne sans répondre rend donc un
échec après 90 secondes, au lieu de bloquer sans fin le lanceur qui l'appelle.

Sans `--lancer`, rien n'est démarré — le script se contente de constater. Avec `--lancer`, il pose aussi, s'ils
manquent, les raccourcis du Bureau de ce poste — « Menu Équipe IA », « Eve » et « Équipe IA » (scripts/raccourci_eve.py ; un raccourci
retiré par la personne ne revient pas), sans jamais bloquer : au pire, une ligne.
"""
import sys, os, platform, subprocess, time

if any(a in ("-h", "--help", "/?") for a in sys.argv[1:]):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(__doc__)
    sys.exit(0)

OK, KO, WARN = "[ OK ]", "[ECHEC]", "[ ! ]"
problems = []
LANCER = "--lancer" in sys.argv
ATTENTE_MAX = 90  # secondes


def line(state, label, detail=""):
    print(f"{state} {label}" + (f" — {detail}" if detail else ""))


# 1. Système -----------------------------------------------------------------
if platform.system() != "Windows":
    line(KO, "Système", f"{platform.system()} — ce kit exige Windows (MAPI/COM)")
    problems.append("Windows requis : MAPI/COM n'existe pas ailleurs.")
else:
    line(OK, "Système", f"Windows {platform.release()}")

# 2. Python ------------------------------------------------------------------
v = sys.version_info
if v < (3, 8):
    line(KO, "Python", f"{v.major}.{v.minor} — 3.8 minimum requis")
    problems.append("Installer Python 3.8 ou plus récent.")
else:
    line(OK, "Python", f"{v.major}.{v.minor}.{v.micro}")

# 3. pywin32 -----------------------------------------------------------------
try:
    import win32com.client as win32
    import pythoncom
    line(OK, "pywin32", "installé")
except ImportError:
    line(KO, "pywin32", "absent")
    problems.append("pip install pywin32")
    win32 = None

# 3 bis. Les autres modules de requirements.txt -------------------------------
# Les trois premiers sont requis : sans pypdf, la garde des plans « pour approbation au client seulement » ne peut
# lire aucun plan ; sans openpyxl, les classeurs (les bordereaux de Mathieu) ne s'ouvrent pas ; sans pillow, aucun
# document remis à l'extérieur ne se bâtit. Les autres ne manquent qu'aux outils de Clara et de Mathieu : un
# avertissement.
import importlib.util

MODULES = (
    ("pypdf", "pypdf", True, "le texte des plans, et la garde des plans à ne pas diffuser"),
    ("openpyxl", "openpyxl", True, "les classeurs (les bordereaux de Mathieu)"),
    ("PIL", "pillow", True, "les documents remis à l'extérieur"),
    ("fitz", "pymupdf", False, "le rendu d'un PDF en image (Clara, Mathieu)"),
    ("extract_msg", "extract-msg", False, "la lecture des courriels .msg rangés (Clara)"),
    ("docx", "python-docx", False, "la lecture des documents Word (Clara)"),
    ("numpy", "numpy", False, "les outils de Mathieu"),
    ("scipy", "scipy", False, "les outils de Mathieu"),
)
requis_absents, autres_absents = [], []
for module, paquet, requis, usage in MODULES:
    try:
        present = importlib.util.find_spec(module) is not None
    except (ImportError, ValueError):
        present = False
    if present:
        continue
    line(KO if requis else WARN, paquet, "absent — %s" % usage)
    (requis_absents if requis else autres_absents).append(paquet)
if not requis_absents and not autres_absents:
    line(OK, "Modules Python", ", ".join(m[1] for m in MODULES))
if requis_absents:
    problems.append("pip install -r requirements.txt   (il manque : %s)" % ", ".join(requis_absents + autres_absents))
elif autres_absents:
    print("        pour les outils de Clara et de Mathieu : pip install -r requirements.txt")

# 4. Outlook installé --------------------------------------------------------
outlook_exe = None
for base in (os.environ.get("ProgramFiles", r"C:\Program Files"),
             os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")):
    for sub in (r"Microsoft Office\root\Office16\OUTLOOK.EXE",
                r"Microsoft Office\Office16\OUTLOOK.EXE",
                r"Microsoft Office\Office15\OUTLOOK.EXE"):
        p = os.path.join(base, sub)
        if os.path.exists(p):
            outlook_exe = p
            break
    if outlook_exe:
        break
if outlook_exe:
    line(OK, "Outlook installé", outlook_exe)
else:
    line(WARN, "Outlook installé", "introuvable aux emplacements habituels")

# 5. Outlook lancé -----------------------------------------------------------
running = False
try:
    out = subprocess.run(["tasklist", "/FI", "IMAGENAME eq OUTLOOK.EXE"],
                         capture_output=True, text=True, timeout=20).stdout
    running = "OUTLOOK.EXE" in out
except Exception:
    pass
# La sonde de MAPI tourne dans un processus à part, borné : un Outlook figé (« ne répond pas », une fenêtre de connexion
# à Microsoft qui attend) bloque un appel COM sans fin, et seul un processus se tue.
SONDE_MAPI = ("import pythoncom, win32com.client as w\n"
              "pythoncom.CoInitialize()\n"
              "w.Dispatch('Outlook.Application').GetNamespace('MAPI').Folders.Count\n")
SONDE_MAX = 20  # secondes pour une sonde


def mapi_repond(delai=SONDE_MAX):
    """Vrai si la couche COM sert un espace de noms MAPI dans `delai` secondes (la sonde est tuée au-delà)."""
    if not win32:
        return False
    try:
        r = subprocess.run([sys.executable, "-c", SONDE_MAPI], capture_output=True, timeout=delai)
        return r.returncode == 0
    except Exception:  # TimeoutExpired compris : subprocess.run a tué la sonde
        return False


def attendre_mapi(maximum):
    """(vrai, secondes) dès que MAPI répond ; (faux, secondes) après `maximum` secondes."""
    debut = time.time()
    while True:
        reste = maximum - (time.time() - debut)
        if reste <= 0:
            return False, int(time.time() - debut)
        if mapi_repond(min(SONDE_MAX, max(5, reste))):
            return True, int(time.time() - debut)
        time.sleep(2)


mapi_muet = False
if running and win32:
    repond, secondes = attendre_mapi(ATTENTE_MAX)
    if repond:
        line(OK, "Outlook lancé", "processus actif, MAPI servable")
    else:
        mapi_muet = True
        line(KO, "Outlook lancé", f"processus actif, mais MAPI ne répond pas après {secondes} s")
        problems.append(
            "Outlook tourne mais ne répond pas. Une fenêtre attend peut-être une action (connexion à "
            "Microsoft, mot de passe, profil) : regarder l'écran, ne pas relancer en boucle.")
elif running:
    line(OK, "Outlook lancé", "processus actif")
elif LANCER and outlook_exe:
    line(WARN, "Outlook lancé", "non démarré — ouverture en cours")
    try:
        subprocess.Popen([outlook_exe], close_fds=True)
    except Exception as e:
        line(KO, "Démarrage d'Outlook", str(e))
        problems.append(f"Impossible de lancer {outlook_exe} — l'ouvrir à la main.")
    else:
        # Le processus apparaît vite ; MAPI, non. C'est MAPI qui fait foi.
        running, secondes = attendre_mapi(ATTENTE_MAX)
        if running:
            line(OK, "Outlook lancé", f"démarré et MAPI servable en {secondes} s")
        else:
            line(KO, "Outlook lancé",
                 f"démarré, mais MAPI ne répond pas après {secondes} s")
            problems.append(
                "Outlook s'ouvre mais MAPI ne répond pas. Une fenêtre attend "
                "peut-être une action (profil à choisir, mot de passe, mode sans "
                "échec) : regarder l'écran.")
elif LANCER:
    line(KO, "Outlook lancé", "non démarré, et OUTLOOK.EXE introuvable")
    problems.append("Ouvrir Outlook à la main : son exécutable n'a pas été localisé.")
else:
    line(KO, "Outlook lancé", "non démarré")
    problems.append("Démarrer Outlook : l'automatisation pilote une instance vivante."
                    "  (ou relancer avec --lancer)")

# 6. Accès MAPI --------------------------------------------------------------
if win32 and running and not mapi_muet:
    try:
        pythoncom.CoInitialize()
        ns = win32.Dispatch("Outlook.Application").GetNamespace("MAPI")
        names = [ns.Folders.Item(i).Name for i in range(1, ns.Folders.Count + 1)]
        line(OK, "Accès MAPI", f"{len(names)} compte(s)")
        for n in names:
            print(f"        • {n}")
        try:
            inbox = ns.GetDefaultFolder(6)
            line(OK, "Boîte de réception",
                 f"{inbox.Items.Count} éléments, {inbox.UnReadItemCount} non lus")
            if inbox.Items.Count == 0:
                line(WARN, "Boîte vide",
                     "voir .claude/skills/courriels-outlook/references/depannage.md")
        except Exception as e:
            line(WARN, "Boîte de réception", str(e))
    except Exception as e:
        line(KO, "Accès MAPI", str(e))
        problems.append("MAPI inaccessible. Outlook est-il configuré avec un compte ?")
    finally:
        try:
            pythoncom.CoUninitialize()
        except Exception:
            pass
elif win32 and mapi_muet:
    line(WARN, "Accès MAPI", "non testé (Outlook ne répond pas)")
elif win32:
    line(WARN, "Accès MAPI", "non testé (Outlook n'est pas lancé)")

# 7. Les raccourcis du Bureau ---------------------------------------------------
# Un raccourci porte le chemin de CE poste : chaque poste pose donc les siens, ici, à la prochaine ouverture de
# l'Adjointe (scripts/raccourci_eve.py : « Menu Équipe IA », « Eve » et « Équipe IA »). Seulement avec --lancer — le diagnostic seul ne
# touche à rien — et sans jamais bloquer : au pire, une ligne. Un raccourci déjà là ne se dit pas.
if LANCER and platform.system() == "Windows":
    try:
        sys.dont_write_bytecode = True  # rien de compilé dans le dossier partagé
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import raccourci_eve
        for message in raccourci_eve.assurer_tous():
            if "déjà là" not in message:
                ennui = "IMPOSSIBLE" in message or "impossible" in message
                line(WARN if ennui else OK, "Raccourci du Bureau", message)
    except Exception:
        pass

# 8. Synthèse ----------------------------------------------------------------
print()
if problems:
    print("À corriger :")
    for p in problems:
        print(f"  → {p}")
    sys.exit(1)
print("Environnement prêt.  Essayez :")
print("    python scripts/outlook_mail.py folders")
print("    python scripts/outlook_mail.py list --limit 10")
