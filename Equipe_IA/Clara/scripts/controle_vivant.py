# -*- coding: utf-8 -*-
"""Vérifie le fichier vivant d'un projet après une retouche, avec les fonctions mêmes qui le lisent.

    python scripts\\controle_vivant.py "<dossier du projet>"

Ce qu'il montre : la fiche que `demande_soumission.py` en tire pour les courriels fournisseurs (client, adresse,
travaux) ; les plans que son détecteur dirait interdits à l'envoi, d'après le fichier vivant (`plans_deconseilles`) et
d'après le PDF lui-même (`plans_interdits`) ; le mot REMPLIR ; l'encodage (UTF-8 sans BOM, fins de ligne LF,
apostrophes droites). Une fiche dont le client, l'adresse ou les travaux sont vides compte comme un défaut : les
courriels partiraient sans client ni travaux. Il ne fait que lire.

Les scripts communs (demande_soumission.py) se trouvent par chemins_clara.py, depuis l'emplacement de ce script.
"""
import os
import sys

sys.dont_write_bytecode = True  # rien de compilé dans OneDrive
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ICI = os.path.dirname(os.path.realpath(os.path.abspath(__file__)))
if ICI not in sys.path:
    sys.path.append(ICI)
import chemins_clara as chemins  # noqa: E402
CENTRAL = chemins.scripts_communs(ICI)


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 2
    dossier = os.path.realpath(os.path.abspath(sys.argv[1]))
    fv = os.path.join(dossier, "03. Soumission Client", "fichier_vivant_projet.md")
    if not os.path.isfile(fv):
        print("Pas de fichier vivant : %s" % fv)
        return 1
    sys.path.insert(0, CENTRAL)
    try:
        import demande_soumission as ds
    except ImportError as x:
        print("demande_soumission.py introuvable dans %s (%s)" % (CENTRAL, x))
        return 1

    plans_dir = os.path.join(dossier, "01. Plans")
    plans = sorted(f for f in os.listdir(plans_dir) if f.lower().endswith(".pdf")) if os.path.isdir(plans_dir) else []
    with open(fv, "rb") as fh:
        brut = fh.read()
    texte = brut.decode("utf-8", "replace")

    print("Fichier vivant      : %s" % fv)
    print("Plans vus           : %s" % (", ".join(plans) or "aucun"))
    print("Fiche des courriels :")
    fiche = ds.lire_fiche_projet(dossier)
    for cle, valeur in fiche.items():
        print("    %-8s = %s" % (cle, valeur or "(vide)"))
    vides = [cle for cle in ("client", "adresse", "travaux") if not str(fiche.get(cle) or "").strip()]
    deconseilles = ds.plans_deconseilles(dossier, plans)
    print("Plans déconseillés  : %s" % ("; ".join("%s — %s" % kv for kv in deconseilles.items())
                                      if deconseilles else "aucun, d'après le fichier vivant"))
    # plans_interdits rend deux dictionnaires : ce qui est interdit, et ce qui demande un regard (le mot « approbation »
    # seul ; la liste unique est dans mentions_plans.py).
    interdits, a_voir = ds.plans_interdits(plans_dir, plans)
    print("Plans interdits     : %s" % ("; ".join("%s — %s" % kv for kv in interdits.items())
                                      if interdits else "aucun, d'après les PDF"))
    print("Plans à regarder    : %s" % ("; ".join("%s — %s" % kv for kv in a_voir.items())
                                      if a_voir else "aucun, d'après les PDF"))
    remplir = texte.count("REMPLIR")
    bom = brut.startswith(b"\xef\xbb\xbf")
    crlf = brut.count(b"\r\n")
    courbes = texte.count("’")
    print("REMPLIR             : %d" % remplir)
    print("BOM / CRLF          : %s / %d" % ("oui" if bom else "non", crlf))
    print("Apostrophes courbes : %d" % courbes)
    defauts = [n for n, mal in (("REMPLIR", remplir), ("BOM", bom), ("CRLF", crlf), ("apostrophes courbes", courbes))
               if mal]
    if vides:
        defauts.append("fiche des courriels vide (%s)" % ", ".join(vides))
    print("VERDICT             : %s" % ("à corriger — " + ", ".join(defauts) if defauts else "propre"))
    return 1 if defauts else 0


if __name__ == "__main__":
    sys.exit(main())
