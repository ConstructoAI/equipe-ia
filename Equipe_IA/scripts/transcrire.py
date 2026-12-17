"""transcrire.py — Transcrire en texte l'enregistrement d'une rencontre (Mémos vocaux d'un téléphone, .m4a ; aussi .mp3,
.wav, .mp4…), EN LOCAL, sur le poste où la transcription est installée. FACULTATIF.

L'audio d'un client ne va jamais dans un service en ligne : Whisper tourne sur le poste (faster-whisper, logiciel
libre), hors du dossier partagé, le modèle « medium » en français. Le script fait d'un fichier audio un texte (.txt, et
un .srt avec les heures) à côté de l'audio. Il travaille HORS LIGNE (HF_HUB_OFFLINE=1) : rien ne sort du poste, sauf le
seul téléchargement du modèle, fait une fois avec --telecharger, sans aucun audio.

Où (sur le poste qui transcrit seulement — le Serveur local, s'il y en a un) :
    C:\\Dev\\transcription\\.venv     faster-whisper et ce qu'il demande (son propre environnement Python)
    C:\\Dev\\transcription\\modeles   le modèle « medium » (environ 1,5 Go), téléchargé une seule fois (--telecharger)
    C:\\Dev\\transcription\\vocabulaire.txt   facultatif : des noms à donner à Whisper (voir `vocabulaire`)
L'installation, une fois, avec l'accord du Répondant (environ 2 Go en tout) :
    py -3 -m venv C:\\Dev\\transcription\\.venv
    C:\\Dev\\transcription\\.venv\\Scripts\\python -m pip install faster-whisper
    python scripts/transcrire.py --telecharger
Le script se relance lui-même avec le Python de cet environnement.

    python scripts/transcrire.py "chemin\\audio.m4a"              # écrit audio.txt et audio.srt à côté de l'audio
    python scripts/transcrire.py "audio.m4a" --modele small       # plus rapide, moins juste
    python scripts/transcrire.py "audio.m4a" --forcer             # réécrire un .txt ou un .srt déjà là
    python scripts/transcrire.py --telecharger [--modele medium]  # le téléchargement du modèle, une fois

L'usage : la personne passe l'enregistrement ; Eve le transcrit, range l'audio et le texte au 05. Communication du
projet ; Clara met le fichier vivant à jour. Le client est avisé qu'on enregistre (Loi 25). Le texte est une
transcription automatique : il se relit avant de servir (un nom, un chiffre, une mesure).
"""
import argparse
import datetime as dt
import os
import re
import subprocess
import sys
import time

RACINE = r"C:\Dev\transcription"
VENV_PY = os.path.join(RACINE, ".venv", "Scripts", "python.exe")
MODELES = os.path.join(RACINE, "modeles")
# Notre vocabulaire, donné à Whisper à chaque tranche de 30 secondes (« hotwords ») : un essai l'a montré, un mot de
# métier mal entendu (« taule » pour « tôle ») se corrige ainsi. L'ordre compte : faster-whisper garde le début (223
# jetons au plus).
METIER = ["tôle", "solive", "poutrelle", "ferme de toit", "linteau", "gypse", "crépi", "soffite", "fascia", "pieux",
          "semelle", "coffrage", "chevron", "pignon", "dalle", "drain français", "pare-air", "OSB", "LVL", "contreplaqué",
          "revêtement", "fibrociment", "uréthane", "cellulose", "extra", "soumission"]
VOCABULAIRE = os.path.join(RACINE, "vocabulaire.txt")  # les fournisseurs, hors du dossier partagé
BUDGET_JETONS = 190
EXTENSIONS = {".m4a", ".mp3", ".wav", ".mp4", ".aac", ".ogg", ".flac", ".webm", ".mov", ".wma", ".caf"}


def dans_le_venv():
    try:
        return os.path.normcase(os.path.abspath(sys.executable)) == os.path.normcase(os.path.abspath(VENV_PY))
    except Exception:
        return False


def relancer():
    """Relance ce script avec le Python de C:\\Dev\\transcription (faster-whisper n'est que là)."""
    if not os.path.exists(VENV_PY):
        sys.exit("refus : la transcription n'est pas installée sur ce poste (%s introuvable). Elle est facultative ; son "
                 "installation : l'en-tête de ce script. Sinon, passer l'enregistrement au poste qui transcrit."
                 % VENV_PY)
    r = subprocess.run([VENV_PY, os.path.abspath(__file__)] + sys.argv[1:])
    sys.exit(r.returncode)


def horodatage(s):
    ms = int(round(s * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    sec, ms = divmod(ms, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, sec, ms)


def vocabulaire(audio):
    """Les mots à donner à Whisper, le plus utile d'abord : le client du projet nommé au début du fichier audio
    (« 101 … » : la table PROJETS de courriels_projet.py), le nom de l'entreprise, nos termes de métier, les noms de
    vocabulaire.txt (une section « [fournisseurs] », et une section par projet, « [101] »), puis nos clients.

    vocabulaire.txt, en UTF-8 :
        # un commentaire
        [fournisseurs]
        Fournisseur Exemple inc.
        [101]
        Client Exemple
    """
    noms = []
    projets = {}
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import courriels_projet  # la table des chantiers, locale
        projets = courriels_projet.PROJETS
    except Exception:  # jamais au prix de la transcription
        pass
    nom_entreprise = ""
    try:
        import entreprise
        nom_entreprise = entreprise.NOM if entreprise.NOM != "l'entreprise" else ""
    except Exception:
        pass

    def client(v):
        return str(v.get("titre") or "").split(" — ")[0].strip()

    sections, courante = {}, None
    try:
        with open(VOCABULAIRE, encoding="utf-8") as fh:
            for l in fh:
                l = l.strip()
                if not l or l.startswith("#"):
                    continue
                if l.startswith("[") and l.endswith("]"):
                    courante = l[1:-1].strip()
                    sections.setdefault(courante, [])
                elif courante:
                    sections[courante].append(l)
    except OSError:
        pass
    m = re.match(r"\s*(\d{3})\b", os.path.basename(audio))
    projet = m.group(1) if m else None
    if projet in projets:
        noms.append(client(projets[projet]))
    if nom_entreprise:
        noms.append(nom_entreprise)
    noms += sections.get(projet, []) if projet else []  # les fournisseurs du projet, d'abord
    noms += METIER
    noms += sections.get("fournisseurs", [])
    noms += [client(v) for k, v in sorted(projets.items()) if not v.get("archive")]
    vus, propres = set(), []
    for n in noms:
        if n and n.lower() not in vus:
            vus.add(n.lower())
            propres.append(n)
    return propres


def amorce(modele, noms):
    """Les mots, joints par des virgules, tant qu'ils tiennent dans le budget de jetons."""
    texte = ""
    for n in noms:
        essai = (texte + ", " + n) if texte else n
        try:
            jetons = len(modele.hf_tokenizer.encode(" " + essai).ids)
        except Exception:
            jetons = len(essai) // 3
        if jetons > BUDGET_JETONS:
            break
        texte = essai
    return texte


def lire_audio(chemin):
    """L'audio en 16 kHz mono (float32), lu par PyAV : on décode ici et on passe le signal à faster-whisper (certaines
    versions ouvrent le fichier avec une option que PyAV a retirée)."""
    import av
    import numpy as np
    morceaux = []
    with av.open(chemin) as conteneur:
        reech = av.AudioResampler(format="s16", layout="mono", rate=16000)
        for trame in conteneur.decode(audio=0):
            for t in reech.resample(trame):
                morceaux.append(t.to_ndarray().reshape(-1))
        for t in reech.resample(None):
            morceaux.append(t.to_ndarray().reshape(-1))
    if not morceaux:
        sys.exit("refus : aucun son lisible dans %s" % chemin)
    return np.concatenate(morceaux).astype(np.float32) / 32768.0


def charger_modele(nom, appareil, calcul, hors_ligne=True):
    if hors_ligne:
        os.environ["HF_HUB_OFFLINE"] = "1"  # rien ne sort du poste pendant une transcription
    os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")
    from faster_whisper import WhisperModel  # importé ici : après HF_HUB_OFFLINE
    return WhisperModel(nom, device=appareil, compute_type=calcul, download_root=MODELES,
                        cpu_threads=os.cpu_count() or 4)


def cmd_telecharger(a):
    os.makedirs(MODELES, exist_ok=True)
    debut = time.time()
    charger_modele(a.modele, "cpu", "int8", hors_ligne=False)
    print("Modèle « %s » prêt dans %s (%.0f s)." % (a.modele, MODELES, time.time() - debut))


def cmd_transcrire(a):
    audio = os.path.abspath(a.audio)
    if not os.path.isfile(audio):
        sys.exit("refus : fichier introuvable : %s" % audio)
    base, ext = os.path.splitext(audio)
    if ext.lower() not in EXTENSIONS:
        sys.exit("refus : %s n'est pas un fichier audio connu (%s)" % (ext, ", ".join(sorted(EXTENSIONS))))
    txt, srt = base + ".txt", base + ".srt"
    for p in (txt, srt):
        if os.path.exists(p) and not a.forcer:
            sys.exit("refus : %s existe déjà (--forcer pour le réécrire)" % p)
    debut = time.time()
    modele = charger_modele(a.modele, a.appareil, a.calcul)
    charge = time.time() - debut
    mots = "" if a.sans_vocabulaire else amorce(modele, vocabulaire(audio))
    segments, info = modele.transcribe(lire_audio(audio), language=a.langue, beam_size=5, vad_filter=True,
                                       hotwords=mots or None)
    lignes_srt, lignes_txt = [], []
    for i, s in enumerate(segments, 1):
        texte = s.text.strip()
        if not texte:
            continue
        lignes_srt.append("%d\n%s --> %s\n%s\n" % (i, horodatage(s.start), horodatage(s.end), texte))
        lignes_txt.append(texte)
    duree = time.time() - debut
    entete = ("Transcription automatique (Whisper « %s », en local) de « %s », le %s.\n"
              "Durée de l'audio : %s. À relire avant de s'en servir (noms, chiffres, mesures).\n\n"
              % (a.modele, os.path.basename(audio), dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
                 horodatage(info.duration)[:8]))
    with open(txt, "w", encoding="utf-8") as fh:
        fh.write(entete + "\n".join(lignes_txt) + "\n")
    with open(srt, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lignes_srt))
    par_minute = duree / (info.duration / 60.0) if info.duration else 0
    print("ÉCRIT : %s" % txt)
    print("ÉCRIT : %s" % srt)
    print("Vocabulaire donné à Whisper : %d mot(s) ou nom(s)%s." % (
        len([m for m in mots.split(", ") if m]) if mots else 0, (" — " + mots[:160] + "…") if mots else ""))
    print("Audio : %.1f s ; %d segment(s) ; langue %s (%.0f %%) ; modèle chargé en %.1f s ; en tout %.1f s, "
          "soit %.1f s par minute d'audio." % (info.duration, len(lignes_txt), info.language,
                                               100 * (info.language_probability or 0), charge, duree, par_minute))


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Transcrire un enregistrement, en local (facultatif ; voir l'en-tête).")
    ap.add_argument("audio", nargs="?", help="le fichier audio (.m4a, .mp3, .wav…)")
    ap.add_argument("--modele", default="medium", help="tiny, base, small, medium (défaut), large-v3")
    ap.add_argument("--langue", default="fr")
    ap.add_argument("--appareil", default="cpu", help="cpu (défaut) ou cuda")
    ap.add_argument("--calcul", default="int8", help="int8 (défaut, au processeur), float32, int8_float32…")
    ap.add_argument("--forcer", action="store_true", help="réécrire un .txt ou un .srt déjà là")
    ap.add_argument("--sans-vocabulaire", action="store_true", help="sans notre vocabulaire (pour comparer)")
    ap.add_argument("--telecharger", action="store_true", help="télécharger le modèle une fois (aucun audio)")
    a = ap.parse_args()  # --help et une erreur d'usage répondent ici, sans l'environnement de la transcription
    if not (a.telecharger or a.audio):
        ap.print_help()
        return
    if not dans_le_venv():
        relancer()
    if a.telecharger:
        cmd_telecharger(a)
    else:
        cmd_transcrire(a)


if __name__ == "__main__":
    main()
