r"""La liste des pièces d'une demande de prix, en PDF d'une page : seulement le produit, la section, la longueur et la
quantité de chaque pièce, tirées du métré, sans plan — pour un fournisseur qui ne lit pas de plan (une scierie) : la
liste est alors la demande elle-même (qui_fait_quoi.md, § 3, « Les demandes de prix »).

Usage :
  python scripts\liste_pieces_pdf.py --sortie "<chemin du PDF>" --titre "Demande de prix - bois"
      --date "le 15 janvier 2027" --chantier "123 rue Exemple, Ville" --produit "Bois Exemple"
      --piece "8 x 8:8:6" --piece "8 x 8:10:1" … [--total-pieces N] [--cueillette <ville> | --pied "…"]
      [--apercu]
--cueillette <ville du chantier> écrit le pied « Votre prix en PDF, pour cueillette, avec un prix séparé pour la
livraison au chantier, à <ville>, svp. » (quand la consigne de l'entreprise le demande : consignes.md) ; rien d'autre
sur ce qu'il n'y a pas. Un pied trop long passe à la ligne.
Chaque --piece : « section:longueur en pi:quantité ». --total-pieces : le compte attendu, vérifié avant d'écrire.
--apercu : la liste à l'écran, rien d'écrit. Un PDF qui existe déjà n'est jamais écrasé (refus, code 1). Le nom de
l'entreprise vient du profil (profil_entreprise.json) : un profil pas encore rempli, rien ne s'écrit."""
import argparse
import os
import sys

import fitz

ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.append(ICI)
import chemins_clara as chemins  # noqa: E402 — Equipe_IA\scripts et Dossier Clients, trouvés depuis ce script
sys.path.insert(0, chemins.scripts_communs(ICI))
import entreprise  # noqa: E402 — le nom de l'entreprise, au profil


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--sortie", required=True)
    a.add_argument("--titre", required=True)
    a.add_argument("--date", required=True)
    a.add_argument("--chantier", required=True)
    a.add_argument("--produit", required=True)
    a.add_argument("--piece", action="append", required=True)
    a.add_argument("--total-pieces", type=int)
    g = a.add_mutually_exclusive_group()
    g.add_argument("--pied", default="Votre prix livré au chantier, svp.",
                   help="la dernière phrase (pour cueillette : --cueillette)")
    g.add_argument("--cueillette", metavar="VILLE",
                   help="le pied d'une demande pour cueillette : un prix séparé pour la livraison au chantier, à cette "
                        "ville")
    a.add_argument("--apercu", action="store_true")
    o = a.parse_args()
    if o.cueillette:
        o.pied = ("Votre prix en PDF, pour cueillette, avec un prix séparé pour la livraison au chantier, à %s, svp."
                  % o.cueillette.strip())
    print("pied :", o.pied)
    lignes = []
    for p in o.piece:
        section, longueur, qte = p.split(":")
        lignes.append((o.produit, section.strip(), int(longueur), int(qte)))
    total = sum(q for *_, q in lignes)
    if o.total_pieces is not None and total != o.total_pieces:
        sys.exit("refus : %d pièces au total, %d attendues ; rien d'écrit" % (total, o.total_pieces))
    for p, s, l, q in lignes:
        print("%-16s %-6s %3d pi  %d" % (p, s, l, q))
    print("pièces : %d ; pieds linéaires : %d" % (total, sum(l * q for _, _, l, q in lignes)))
    if o.apercu:
        print("aperçu : rien d'écrit")
        return 0
    if not entreprise.est_rempli():
        sys.exit("refus : le profil de l'entreprise n'est pas rempli (profil_entreprise.json, « a_remplir ») : son nom "
                 "irait faux sur la liste ; rien d'écrit")
    if os.path.exists(o.sortie):
        sys.exit("refus : le fichier existe déjà, rien d'écrit : " + o.sortie)
    doc = fitz.open()
    page = doc.new_page(width=612, height=792)  # lettre
    x0, y = 60, 70
    page.insert_text((x0, y), o.titre, fontsize=16, fontname="hebo")
    y += 26
    page.insert_text((x0, y), entreprise.NOM + " - " + o.date, fontsize=11, fontname="helv")
    y += 18
    page.insert_text((x0, y), "Chantier : " + o.chantier, fontsize=11, fontname="helv")
    y += 34
    cols = [x0, x0 + 190, x0 + 290, x0 + 390]
    for c, t in zip(cols, ["Produit", "Section", "Longueur", "Quantité"]):
        page.insert_text((c, y), t, fontsize=11, fontname="hebo")
    y += 6
    page.draw_line((x0, y), (x0 + 470, y), width=0.8)
    y += 18
    for p, s, l, q in lignes:
        for c, t in zip(cols, [p, s, "%d pi" % l, str(q)]):
            page.insert_text((c, y), t, fontsize=11, fontname="helv")
        y += 20
    page.draw_line((x0, y - 12), (x0 + 470, y - 12), width=0.8)
    y += 8
    page.insert_text((x0, y), "Total : %d pièces." % total, fontsize=11, fontname="helv")
    y += 28
    ligne = ""
    for mot in o.pied.split():  # le pied, coupé à la largeur du tableau (470 pt)
        essai = (ligne + " " + mot).strip()
        if ligne and fitz.get_text_length(essai, fontname="helv", fontsize=11) > 470:
            page.insert_text((x0, y), ligne, fontsize=11, fontname="helv")
            y += 15
            ligne = mot
        else:
            ligne = essai
    page.insert_text((x0, y), ligne, fontsize=11, fontname="helv")
    doc.set_metadata({"title": o.titre, "author": entreprise.NOM})
    doc.save(o.sortie)
    print("écrit :", o.sortie)
    return 0


if __name__ == "__main__":
    sys.exit(main())
