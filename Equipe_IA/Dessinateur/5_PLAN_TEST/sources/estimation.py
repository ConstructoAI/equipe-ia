#!/usr/bin/env python3
"""Estimation préliminaire « cost-plus » d'une maison neuve (Québec), selon le profil Entrepreneur général QC.

Méthode (résumée du profil, section « UN SEUL CHIFFRAGE COST-PLUS ») :
  COÛT DE BASE = somme par zone (superficie brute × tarif de base $/pi² × poids de l'étage)
               (+ toit plat : +15 % sur le coût de base de TOITURE de la portion plate, soit 15 % × 11 $/pi² Éco)
  + Administration 3 % + Contingences 12 % + Profit 15 % (marge fixe)  = Sous-total HT (base × 1,30)
  + TPS 5 % + TVQ 9,975 % (calculées sur le sous-total HT)             = PRIX TOTAL TTC
Gamme par défaut : Économique (192 $/pi² habitable, 115 $/pi² garage froid ou abri, 95 $/pi² sous-sol non fini).

Usage : python estimation.py [dossier_sortie] --rdc 1120 --etage 0 --garage 0 --sous-sol 0 --toit-plat 0
                             [--garage-chauffe] [--sous-sol-fini] [--libelle-garage "Garage"]
Les cinq superficies sont obligatoires, 0 compris : le script n'en suppose aucune et refuse de chiffrer s'il en manque une.
--libelle-garage nomme la zone froide (par ex. « Abri ouvert ») ; --toit-plat donne les pi² de la portion de toit plat
(majoration de la RÈGLE 3 du profil). Résultat indicatif : ne remplace ni une soumission ni un devis.
"""
import argparse, json, os
from decimal import Decimal as D, InvalidOperation, ROUND_HALF_UP

TARIF_HABITABLE = D("192")   # $/pi², coût de base, gamme Économique, résidentiel neuf
TARIF_GARAGE_FROID = D("115")
TARIF_SOUS_SOL = D("95")     # sous-sol non fini
TARIF_TOITURE = D("11")      # part « Toiture » du tarif de base Économique
MAJ_TOIT_PLAT = D("0.15")
POIDS = {"rdc": D("1"), "dernier": D("0.85"), "intermediaire": D("0.80")}
ADMIN, CONTING, PROFIT = D("0.03"), D("0.12"), D("0.15")
TPS, TVQ = D("0.05"), D("0.09975")
CORPS = [("Excavation et préparation", 15), ("Fondation et dalle", 26), ("Charpente / structure", 19), ("Toiture", 11),
         ("Revêtement extérieur", 12), ("Portes et fenêtres", 11), ("Plomberie", 17), ("Électricité", 15),
         ("Ventilation / HVAC", 9), ("Isolation, cloisons et gypse", 28), ("Finition intérieure", 16),
         ("Aménagement extérieur", 13)]


def c(x):
    return x.quantize(D("0.01"), ROUND_HALF_UP)


def fmt(x):
    return f"{c(x):,.2f}".replace(",", " ").replace(".", ",") + " $"


def superficie(texte):
    """Superficie en pi² : nombre fini, positif ou nul. La virgule est refusée : « 1,120 » serait ambigu."""
    try:
        v = D(texte)
    except InvalidOperation:
        raise argparse.ArgumentTypeError(f"« {texte} » n'est pas une superficie en pi² (exemples : 1120 ou 1120.5, sans espace ni virgule)") from None
    if not v.is_finite() or v < 0:
        raise argparse.ArgumentTypeError(f"« {texte} » n'est pas une superficie valide : il faut un nombre positif ou nul")
    return v


def main():
    ap = argparse.ArgumentParser(
        usage="python estimation.py [dossier_sortie] --rdc PI2 --etage PI2 --garage PI2 --sous-sol PI2 --toit-plat PI2 [options]",
        description="Estimation préliminaire cost-plus. Aucune superficie n'est supposée : indiquez-les toutes, 0 s'il n'y en a pas.")
    ap.add_argument("out", nargs="?", default=".")
    ap.add_argument("--rdc", type=superficie, help="rez-de-chaussée, pi² bruts, plus de 0")
    ap.add_argument("--etage", type=superficie, help="étage, pi² bruts")
    ap.add_argument("--garage", type=superficie, help="garage ou abri, pi² bruts")
    ap.add_argument("--garage-chauffe", action="store_true")
    ap.add_argument("--libelle-garage", default="Garage")
    ap.add_argument("--sous-sol", type=superficie, help="sous-sol, pi² bruts")
    ap.add_argument("--sous-sol-fini", action="store_true")
    ap.add_argument("--toit-plat", type=superficie, help="portion de toit plat, pi²")
    a = ap.parse_args()
    manquantes = [o for o, v in (("--rdc", a.rdc), ("--etage", a.etage), ("--garage", a.garage), ("--sous-sol", a.sous_sol),
                                 ("--toit-plat", a.toit_plat)) if v is None]
    if manquantes:
        ap.error("superficies manquantes : " + ", ".join(manquantes) + ". Aucune n'est supposée : indiquez-les toutes, 0 s'il n'y en a pas.")
    if a.rdc == 0:
        ap.error("--rdc doit être supérieur à 0.")

    zones = [("Rez-de-chaussée (habitable)", a.rdc, TARIF_HABITABLE, POIDS["rdc"])]
    if a.etage > 0:
        zones.append(("Étage (dernier étage, poids 85 %)", a.etage, TARIF_HABITABLE, POIDS["dernier"]))
    if a.garage > 0:
        zones.append((a.libelle_garage + " " + ("chauffé" if a.garage_chauffe else "froid"), a.garage,
                      TARIF_HABITABLE if a.garage_chauffe else TARIF_GARAGE_FROID, D("1")))
    if a.sous_sol > 0:
        zones.append(("Sous-sol " + ("fini" if a.sous_sol_fini else "non fini"), a.sous_sol,
                      TARIF_HABITABLE if a.sous_sol_fini else TARIF_SOUS_SOL, D("1")))
    lignes = [(n, s, t, p, c(s * t * p)) for n, s, t, p in zones]
    maj_tp = c(a.toit_plat * TARIF_TOITURE * MAJ_TOIT_PLAT)
    base = sum((l[4] for l in lignes), D("0")) + maj_tp
    admin, cont, prof = c(base * ADMIN), c(base * CONTING), c(base * PROFIT)
    ht = base + admin + cont + prof
    tps, tvq = c(ht * TPS), c(ht * TVQ)
    ttc = ht + tps + tvq
    tot_brut = a.rdc + a.etage + a.garage
    corps = [(n, c((base - maj_tp) * D(v) / D(192))) for n, v in CORPS]
    corps = [(n, m + (maj_tp if n == "Toiture" else D("0"))) for n, m in corps]
    ecart = base - sum((x[1] for x in corps), D("0"))
    corps[-1] = (corps[-1][0], corps[-1][1] + ecart)

    L = ["# Estimation préliminaire — gamme Économique (indicatif)", "",
         "Données fictives : maison d'exemple. Estimation indicative, non valide comme soumission.", "",
         "## Zones et coût de base", "", "| Zone | Superficie (pi²) | Tarif de base ($/pi²) | Poids | Coût de base |",
         "|---|---:|---:|---:|---:|"]
    for n, s, t, p, m in lignes:
        L.append(f"| {n} | {s} | {t} | {int(p*100)} % | {fmt(m)} |")
    if maj_tp > 0:
        L.append(f"| Majoration toit plat (+15 % × 11 $/pi² de toiture) | {a.toit_plat} | 1,65 | 100 % | {fmt(maj_tp)} |")
    L += ["", "## Prix", "", f"- Coût de base : {fmt(base)}", f"- Administration 3 % : {fmt(admin)}",
          f"- Contingences 12 % : {fmt(cont)}", f"- Profit 15 % (marge fixe) : {fmt(prof)}",
          f"- Sous-total HT (= base × 1,30) : {fmt(ht)}", f"- TPS 5 % : {fmt(tps)}", f"- TVQ 9,975 % : {fmt(tvq)}",
          f"- **PRIX TOTAL TTC : {fmt(ttc)}**", "",
          f"Soit environ {fmt(ttc / tot_brut)} par pi² brut hors sous-sol ({tot_brut} pi²).", "",
          "## Ventilation indicative du coût de base par corps de métier (proportions du tarif Économique)", "",
          "| Corps de métier | Coût de base |", "|---|---:|"]
    L += [f"| {n} | {fmt(m)} |" for n, m in corps]
    L += ["", "Hypothèses : zone froide (garage ou abri) et sous-sol non fini par défaut ; gamme Économique ; aucune plus-value "
          "(hiver, Novoclimat, terrain, raccordements). Selon le profil, toute montée en gamme exige la confirmation du client."]
    os.makedirs(a.out, exist_ok=True)
    open(os.path.join(a.out, "estimation.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    json.dump({"base": str(base), "maj_toit_plat": str(maj_tp), "admin": str(admin), "contingences": str(cont),
               "profit": str(prof), "ht": str(ht), "tps": str(tps), "tvq": str(tvq), "ttc": str(ttc),
               "zones": [[n, str(s), str(t), str(p), str(m)] for n, s, t, p, m in lignes],
               "corps": [[n, str(m)] for n, m in corps]},
              open(os.path.join(a.out, "estimation.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print("\n".join(L))


if __name__ == "__main__":
    main()
