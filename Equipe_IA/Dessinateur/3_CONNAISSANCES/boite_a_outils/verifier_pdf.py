"""Chaque page d'un PDF ouverte au rendu, avant une livraison (chaque fichier d'une livraison se vérifie).

Un PDF de 17 pages peut s'afficher blanc, sans aucune erreur : le dessin y était à 72 fois l'échelle, hors de la
page (ezdxf 1.4.5, moteur PyMuPDF : get_replay transforme l'enregistrement sur place, un 2e appel le retransforme).
Ce contrôle le prend avant qu'un humain l'ouvre. Pour chaque page :
  1. le format : par défaut 22 x 17 po (le standard), à 1 pt près, en paysage ;
  2. le rendu : la page tracée par MuPDF, en gris ;
  3. l'encre : une part des pixels plus foncés que 200/255, au moins 0,2 % ;
  4. le dessin dans la feuille : la boîte de chaque tracé, texte et image (get_bboxlog) reste dans la page, à 1 pt
     près ; un seul tracé hors de la page suffit à arrêter.
Il ne remplace pas le regard : il dit seulement qu'il y a de l'encre, au bon endroit, sur une feuille du bon format.
Chaque feuille se regarde encore, les endroits clés de près (le standard, § 9).

Usage : python verifier_pdf.py <fichier.pdf> [--format 22x17 | --format aucun] [--png <dossier>] [--ppp 50]
Code de sortie : 0, tout passe ; 1, un défaut (la livraison s'arrête) ; 2, le fichier manque ou ne s'ouvre pas.
Utilisable aussi par import : verifier(chemin, format_po=(22, 17)) rend (passe, lignes).
"""
import os
import sys

SEUIL_GRIS = 200          # un pixel « d'encre » : plus foncé que 200 sur 255
ENCRE_MIN = 0.002         # au moins 0,2 % des pixels de la page
TOL_PT = 1.0              # tolérance de format et de débordement, en points (1/72 po)


def _ouvrir():
    try:
        import pymupdf as fitz
    except ImportError:                       # les anciennes versions ne connaissent que « fitz »
        import fitz
    return fitz


def verifier(chemin, format_po=(22, 17), dossier_png=None, ppp=50):
    """Rend (passe, lignes). passe est False au premier défaut d'une page ; lignes dit chaque page."""
    fitz = _ouvrir()
    lignes, passe = [], True
    if not os.path.isfile(chemin):            # le fichier nommé, jamais un dossier
        return False, [f"ABSENT : {chemin} n'est pas un fichier"]
    doc = fitz.open(chemin)
    if doc.page_count == 0:
        return False, [f"VIDE : {chemin} n'a aucune page"]
    if dossier_png:
        os.makedirs(dossier_png, exist_ok=True)
    for i, page in enumerate(doc, start=1):
        defauts = []
        r = page.rect
        l_po, h_po = r.width / 72.0, r.height / 72.0
        if format_po:
            attendu_l, attendu_h = format_po[0] * 72.0, format_po[1] * 72.0
            if abs(r.width - attendu_l) > TOL_PT or abs(r.height - attendu_h) > TOL_PT:
                defauts.append(f"format {l_po:.2f} x {h_po:.2f} po, attendu {format_po[0]} x {format_po[1]} po")
        # le dessin dans la feuille : chaque opération d'encre (tracé, texte, image) et sa boîte
        dehors, boite = 0, None
        for _type, b in page.get_bboxlog():
            rb = fitz.Rect(b)
            if rb.is_empty or rb.is_infinite:
                continue
            boite = rb if boite is None else boite | rb
            if (rb.x0 < r.x0 - TOL_PT or rb.y0 < r.y0 - TOL_PT
                    or rb.x1 > r.x1 + TOL_PT or rb.y1 > r.y1 + TOL_PT):
                dehors += 1
        if boite is None:
            defauts.append("aucun tracé, aucun texte : page vide")
        elif dehors:
            defauts.append(f"{dehors} tracé(s) hors de la feuille ; le dessin va de "
                           f"({boite.x0:.0f}, {boite.y0:.0f}) à ({boite.x1:.0f}, {boite.y1:.0f}) pt, "
                           f"la page de (0, 0) à ({r.width:.0f}, {r.height:.0f})")
        # le rendu, tel que MuPDF l'affiche : l'encre réellement visible dans la page
        pix = page.get_pixmap(dpi=ppp, colorspace=fitz.csGRAY, alpha=False)
        echantillons = pix.samples
        total = pix.width * pix.height
        try:
            import numpy as np
            fonces = int((np.frombuffer(echantillons, dtype=np.uint8) < SEUIL_GRIS).sum())
        except ImportError:
            fonces = sum(1 for o in echantillons if o < SEUIL_GRIS)
        part = fonces / total if total else 0.0
        if part < ENCRE_MIN:
            defauts.append(f"encre {part * 100:.3f} % (au moins {ENCRE_MIN * 100:.1f} %) : page blanche au rendu")
        if dossier_png:
            base = os.path.splitext(os.path.basename(chemin))[0]
            pix.save(os.path.join(dossier_png, f"{base}_p{i:02d}.png"))
        etat = "OK" if not defauts else "DÉFAUT"
        lignes.append(f"page {i} : {etat} ; {l_po:.2f} x {h_po:.2f} po ; encre {part * 100:.2f} %"
                      + ("" if not defauts else " ; " + " ; ".join(defauts)))
        if defauts:
            passe = False
    doc.close()
    lignes.append(f"{'PASSE' if passe else 'ARRÊT'} : {len(lignes)} page(s) de {os.path.basename(chemin)}")
    return passe, lignes


def _format(arg):
    if arg.lower() == "aucun":
        return None
    l, h = arg.lower().split("x")
    return float(l), float(h)


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        sys.exit(0)
    chemin, fmt, png, ppp = args[0], (22.0, 17.0), None, 50
    i = 1
    while i < len(args):
        if args[i] == "--format":
            fmt = _format(args[i + 1]); i += 2
        elif args[i] == "--png":
            png = args[i + 1]; i += 2
        elif args[i] == "--ppp":
            ppp = int(args[i + 1]); i += 2
        else:
            print(f"argument inconnu : {args[i]}"); sys.exit(2)
    try:
        ok, sortie = verifier(chemin, fmt, png, ppp)
    except Exception as exc:                  # un PDF illisible arrête aussi la livraison
        print(f"ILLISIBLE : {chemin} : {exc}")
        sys.exit(2)
    print("\n".join(sortie))
    sys.exit(0 if ok else (2 if sortie and sortie[0].startswith(("ABSENT", "VIDE")) else 1))
