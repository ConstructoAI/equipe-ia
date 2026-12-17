r"""La liste de gypse d'une demande de prix à un fournisseur de matériaux de gypse, en PDF d'une page : la sorte,
l'épaisseur, le format, l'endroit et le nombre de feuilles de chaque ligne, tirés du métré — dans chaque demande et chaque
relance, la liste étant la demande elle-même (qui_fait_quoi.md, § 3, « Les demandes de prix »). La forme de
liste_pieces_pdf.py, une colonne « Où » en plus.

Usage :
  python scripts\liste_gypse_pdf.py --sortie "<chemin du PDF>" --titre "Demande de prix - matériaux de gypse"
      --date "le 15 janvier 2027" --chantier "123 rue Exemple, Ville"
      --ligne "Régulier|1/2 po|54 po x 12 pi|murs du rez-de-chaussée|158" --ligne … [--total N]
      [--note "Les quantités de notre métré, …"] [--pied "Votre prix livré au chantier, svp."] [--apercu]
Chaque --ligne : « sorte|épaisseur|format|où|feuilles ». --total : le compte attendu, vérifié avant d'écrire.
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

SORTES = ("Régulier", "Hydrofuge", "Type X")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--sortie", required=True)
    a.add_argument("--titre", required=True)
    a.add_argument("--date", required=True)
    a.add_argument("--chantier", required=True)
    a.add_argument("--ligne", action="append", required=True)
    a.add_argument("--total", type=int)
    a.add_argument("--note", default="")
    a.add_argument("--pied", default="Votre prix livré au chantier, svp.")
    a.add_argument("--apercu", action="store_true")
    o = a.parse_args()
    lignes = []
    for p in o.ligne:
        morceaux = [m.strip() for m in p.split("|")]
        if len(morceaux) != 5:
            sys.exit("refus : une ligne a %d champs, 5 attendus : %s" % (len(morceaux), p))
        sorte, ep, fmt, ou, q = morceaux
        if sorte not in SORTES:
            sys.exit("refus : la sorte « %s » n'est pas l'une de %s" % (sorte, ", ".join(SORTES)))
        lignes.append((sorte, ep, fmt, ou, int(q)))
    total = sum(l[4] for l in lignes)
    if o.total is not None and total != o.total:
        sys.exit("refus : %d feuilles au total, %d attendues ; rien d'écrit" % (total, o.total))
    for l in lignes:
        print("%-10s %-7s %-15s %-42s %4d" % l)
    print("feuilles : %d" % total)
    cols = [50, 125, 185, 280, 520]
    for l in lignes:
        for k in range(4):
            larg = fitz.get_text_length(l[k], fontname="helv", fontsize=10)
            if cols[k] + larg > cols[k + 1] - 8:
                sys.exit("refus : « %s » déborde de sa colonne ; rien d'écrit" % l[k])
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
    x0, y = 50, 70
    page.insert_text((x0, y), o.titre, fontsize=16, fontname="hebo")
    y += 26
    page.insert_text((x0, y), entreprise.NOM + " - " + o.date, fontsize=11, fontname="helv")
    y += 18
    page.insert_text((x0, y), "Chantier : " + o.chantier, fontsize=11, fontname="helv")
    y += 34
    for c, t in zip(cols, ["Sorte", "Épaisseur", "Format", "Où", "Feuilles"]):
        page.insert_text((c, y), t, fontsize=11, fontname="hebo")
    y += 6
    page.draw_line((x0, y), (x0 + 512, y), width=0.8)
    y += 18
    for l in lignes:
        for c, t in zip(cols, [l[0], l[1], l[2], l[3], str(l[4])]):
            page.insert_text((c, y), t, fontsize=10, fontname="helv")
        y += 20
    page.draw_line((x0, y - 12), (x0 + 512, y - 12), width=0.8)
    y += 8
    page.insert_text((x0, y), "Total : %d feuilles." % total, fontsize=11, fontname="helv")
    if o.note:
        y += 22
        page.insert_text((x0, y), o.note, fontsize=10, fontname="helv")
    y += 28
    page.insert_text((x0, y), o.pied, fontsize=11, fontname="helv")
    doc.set_metadata({"title": o.titre, "author": entreprise.NOM})
    doc.save(o.sortie)
    print("écrit :", o.sortie)
    return 0


if __name__ == "__main__":
    sys.exit(main())
