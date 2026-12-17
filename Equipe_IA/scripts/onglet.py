"""Le titre de l'onglet d'une session de l'équipe : « Poste/Agent/Fonction ».

Claude Code écrit sinon dans l'onglet le sujet de la conversation (« Relevé du matin »).

Le geste, dans le settings.json du dossier de chaque session :
  - "env": {"CLAUDE_CODE_DISABLE_TERMINAL_TITLE": "1"} : Claude Code ne réécrit plus le titre ;
  - un crochet SessionStart qui lance ce script avec le membre : il pose le titre une fois, au démarrage.
Le crochet tourne sans la console de la session : le script remonte donc jusqu'au claude.exe qui l'a lancé, s'attache
à sa console (AttachConsole), puis pose le titre. Lancé hors de Claude (un .bat), il pose le titre de sa propre console.

    python onglet.py adjointe|clara|dessinateur|ingenieur|estimateur|eric|avocat|notaire [--voir]

Le membre se donne par son nom au fil ou par sa clé de session (« adjointe » ou « eve ») : entreprise.MEMBRES ; un
ancien nom vaut le nouveau (entreprise.ANCIENS_NOMS). Le
« Poste » est le prénom de la personne du poste, d'après le profil de l'entreprise ; « Serveur » au Serveur local.
Rien n'est écrit sur la sortie, sauf avec --voir : un crochet SessionStart verse sa sortie dans la conversation.
"""
import ctypes
import ctypes.wintypes as wt
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# La fonction de chaque membre, courte, pour l'onglet ; son prénom vient de entreprise.MEMBRES.
FONCTIONS = {"eve": "Adjointe", "clara": "Chargée de projet", "estimateur": "Estimateur", "dessinateur": "Dessinatrice",
             "eric": "Comptable", "ingenieur": "Ingénieur", "avocat": "Avocate", "notaire": "Notaire"}


class _Processus(ctypes.Structure):
    _fields_ = [("dwSize", wt.DWORD), ("cntUsage", wt.DWORD), ("th32ProcessID", wt.DWORD),
                ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wt.DWORD), ("cntThreads", wt.DWORD),
                ("th32ParentProcessID", wt.DWORD), ("pcPriClassBase", ctypes.c_long), ("dwFlags", wt.DWORD),
                ("szExeFile", ctypes.c_wchar * 260)]


def _table(k):
    k.CreateToolhelp32Snapshot.restype = wt.HANDLE
    instantane = k.CreateToolhelp32Snapshot(0x2, 0)
    e = _Processus()
    e.dwSize = ctypes.sizeof(e)
    table = {}
    ok = k.Process32FirstW(instantane, ctypes.byref(e))
    while ok:
        table[e.th32ProcessID] = (e.th32ParentProcessID, e.szExeFile.lower())
        ok = k.Process32NextW(instantane, ctypes.byref(e))
    k.CloseHandle(instantane)
    return table


def _claude_parent(k):
    """Le PID du claude.exe dont ce script descend, ou None."""
    table, pid = _table(k), os.getpid()
    for _ in range(25):
        if pid not in table:
            return None
        parent, _exe = table[pid]
        if parent in table and table[parent][1] == "claude.exe":
            return parent
        pid = parent
    return None


def agent(role):
    """« Prénom/Fonction » du membre (son nom au fil ou sa clé de session) ; le rôle tel quel s'il n'est pas de
    l'équipe."""
    import entreprise
    m = entreprise.membre(role)
    if not m:
        return role or "Claude"
    return "%s/%s" % (m["prenom"], FONCTIONS.get(m["cle"], m["titre"]))


def titre(role):
    import entreprise
    import poste_local
    u = poste_local.session()
    if poste_local.est_serveur():
        nom = "Serveur"
    else:
        nom = entreprise.personne_du_poste(u).get("prenom") or u or "Poste"
    return "%s/%s" % (nom, agent(role))


def poser(texte):
    k = ctypes.windll.kernel32
    cible = _claude_parent(k)
    if cible:
        k.FreeConsole()
        if not k.AttachConsole(cible):
            return None
    k.SetConsoleTitleW(texte)
    lu = ctypes.create_unicode_buffer(512)
    k.GetConsoleTitleW(lu, 512)
    return lu.value


def main():
    if any(a in ("-h", "--help", "/?") for a in sys.argv[1:]):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        print(__doc__)
        return
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    texte = titre(args[0] if args else "")
    try:
        lu = poser(texte)
    except Exception as x:  # un titre manqué ne doit jamais gêner la session
        lu = "échec : %s" % x
    if "--voir" in sys.argv:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        print("voulu : %s | lu : %s" % (texte, lu))


if __name__ == "__main__":
    main()
