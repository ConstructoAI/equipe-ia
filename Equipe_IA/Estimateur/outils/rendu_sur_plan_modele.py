# MODÈLE du rendu d'un relevé sur le plan, en PDF, qui accompagne chaque relevé et chaque métré (CLAUDE.md de Mathieu,
# « Tes règles de métré »). Chaque face comptée est tracée sur son mur, en couleur par type, sur le plan en gris pâle,
# avec une légende et le tableau des surfaces et des feuilles ; en PNG et en PDF. À COPIER dans le dossier du relevé
# (<dossier>/releve/outils/) et à réécrire : les chemins (BASE, PDF), le titre, les pages et les données (segments,
# pièces, coordonnées en points PDF). On ne le relance jamais en place : tant que BASE et PDF portent « NNN », il
# s'arrête. L'exemple ci-dessous : un relevé du gypse sur deux pages d'un plan (le rez-de-chaussée et le garage, puis
# le sous-sol), à 150 ppp, à partir des données du relevé (RELEVE_GYPSE.json, segs_p<N>.json, pieces_p<N>.json).
import fitz, json
import numpy as np
from scipy import ndimage
from PIL import Image, ImageDraw, ImageFont

BASE = "C:/Dev/Metres/NNN-plan/releve/"                # à réécrire à la copie : le dossier du relevé
PDF = "C:/Dev/Metres/NNN-plan/reference/plan.pdf"      # à réécrire à la copie : la copie du plan de référence
if "NNN" in BASE or "NNN" in PDF:
    raise SystemExit("modèle : réécrire BASE et PDF (et le titre, les pages, les données) dans la copie du dossier du "
                     "relevé ; il ne se lance jamais en place")
DPI = 150; K = DPI / 72.0
J = json.load(open(BASE + "RELEVE_GYPSE.json", encoding="utf-8"))
Z = J["zones"]; FZ = J["feuilles_par_zone"]; TT = J["totaux"]
# Les couleurs, par type, celles de tous les rendus : le WR (les pièces d'eau, murs et plafonds) en vert, le type X
# (coupe-feu) en rouge ; les murs ordinaires de la maison en bleu, le mitoyen côté garage en orange, et les autres murs
# du garage en violet. Le rouge et le vert se confondent pour un daltonien (environ 1 homme sur 12) : le type X se trace
# donc en TIRETS rouges sur un mur et en HACHURES rouges sur un plafond, et le WR en trait plein et en aplat vert.
ORD, WR, MIT, GAR, TYPEX = (0, 90, 230), (0, 150, 60), (255, 140, 0), (128, 0, 160), (220, 0, 0)
T_ORD, T_WR, T_GAR = (255, 225, 110), (140, 215, 140), (190, 150, 230)
F = lambda s, b=False: ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if b else "arial.ttf"), s)
TITRE = "NNN — Client (adresse) — relevé du AAAA-MM-JJ (Mathieu, l'Estimateur)"  # à remplir à la copie

def fond(pno):
    p = fitz.open(PDF)[pno - 1]
    pix = p.get_pixmap(dpi=DPI)
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("L").convert("RGB")
    return Image.blend(im, Image.new("RGB", im.size, "white"), 0.62)

def etiquettes(pno, ponts):
    S = json.load(open(BASE + f"segs_p{pno}.json"))
    U = sorted(set((t, a, b, c) for t, a, b, c, w, *_ in S if w == 1.14))
    W, H = int(1728 * K), int(1296 * K)
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    for t, a, b, c in U + [tuple(x) for x in ponts]:
        if t == "H": d.line([(a * K, c * K), (b * K, c * K)], fill=255, width=2)
        else: d.line([(c * K, a * K), (c * K, b * K)], fill=255, width=2)
    lab, n = ndimage.label(~(np.array(m) > 0))
    return lab

def comp_pour(lab, boite):
    x0, y0, x1, y1 = boite
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    best, bi = None, 0
    sub = lab[int(y0 * K) + 3:int(y1 * K) - 3, int(x0 * K) + 3:int(x1 * K) - 3]
    ids, cnt = np.unique(sub[sub > 0], return_counts=True)
    i = ids[np.argmax(cnt)]
    return lab == i

def teinte(arr, mask, rgb, a=0.33):
    arr[mask] = (arr[mask] * (1 - a) + np.array(rgb) * a).astype(np.uint8)

def bord(mask, ep=5):
    b = mask & ~ndimage.binary_erosion(mask, structure=np.ones((3, 3)))
    return ndimage.binary_dilation(b, structure=np.ones((3, 3)), iterations=ep // 2)

def peindre(arr, mask, rgb):
    arr[mask] = rgb

def hachure(arr, mask, pas=14, rgb=(110, 110, 110)):
    yy, xx = np.indices(mask.shape)
    h = mask & (((xx + yy) % pas) < 3)
    arr[h] = rgb

def panneau(im, lignes_tab, note_page):
    W, H = im.size
    out = Image.new("RGB", (W, H + 130 + 820), "white")
    out.paste(im, (0, 130))
    d = ImageDraw.Draw(out)
    d.text((40, 38), TITRE, fill=(0, 0, 0), font=F(46, True))
    y0 = H + 130 + 30
    d.text((40, y0), "Légende", fill=(0, 0, 0), font=F(38, True))
    leg = [(ORD, "trait", "1/2 po ordinaire, murs de la maison : chaque face comptée, tracée sur son mur"),
           (WR, "trait", "1/2 po WR (4 x 8 hydrofuge), murs des pièces d'eau (SDB, murets de douche)"),
           (TYPEX, "trait", "5/8 po type X (coupe-feu), là où il est compté"),
           (MIT, "trait", "mur mitoyen, côté garage (1/2 po ordinaire ; le seul gypse du garage en option A)"),
           (GAR, "trait", "autres murs du garage (option B)"),
           (T_ORD, "aplat", "plafond 1/2 po ordinaire (4 x 12)"),
           (T_WR, "aplat", "plafond WR (4 x 8)"),
           (T_GAR, "aplat", "plafond du garage en 1/2 po (B) ; hachures rouges : en 5/8 po type X (B + X)"),
           ((110, 110, 110), "hach", "chambre froide : exclue, hors de l'enveloppe")]
    y = y0 + 60
    for rgb, kind, txt in leg:
        if kind == "trait" and rgb == TYPEX:  # le type X en tirets (et en hachures au plafond) : un daltonien le
            for k in range(40, 130, 30): d.rectangle([k, y + 14, k + 18, y + 24], fill=rgb)  # distingue du WR vert
        elif kind == "trait": d.rectangle([40, y + 14, 130, y + 24], fill=rgb)
        elif kind == "aplat": d.rectangle([40, y, 130, y + 36], fill=tuple(int(255 * 0.62 + c * 0.38) for c in rgb), outline=(120, 120, 120))
        else:
            d.rectangle([40, y, 130, y + 36], outline=(110, 110, 110))
            for k in range(0, 55, 14): d.line([(40 + k, y + 36), (40 + k + 36, y)], fill=(110, 110, 110), width=3)
        d.text((150, y), txt, fill=(0, 0, 0), font=F(30))
        y += 52
    d.text((40, y + 14), note_page, fill=(0, 0, 0), font=F(28))
    d.text((40, y + 100), "5 % de perte, ouvertures non retranchées. Feuilles = CEIL(surface ÷ aire de la feuille × 1,05), par type et par zone. Aucun prix.",
           fill=(0, 0, 0), font=F(28, True))
    x0 = 1900; y = y0
    d.text((x0, y), "Surfaces et feuilles (RELEVE_GYPSE.json)", fill=(0, 0, 0), font=F(38, True)); y += 60
    cols = [x0, x0 + 300, x0 + 1180, x0 + 1420]
    for i, h in enumerate(["Zone", "Type", "Surface (pi²)", "Feuilles"]): d.text((cols[i], y), h, fill=(0, 0, 0), font=F(30, True))
    y += 44; d.line([(x0, y), (W - 60, y)], fill=(0, 0, 0), width=2); y += 8
    for z, t, s, f in lignes_tab:
        for i, v in enumerate([z, t, s, f]): d.text((cols[i], y), v, fill=(0, 0, 0), font=F(28))
        y += 42
    y += 20
    d.text((x0, y), "Totaux de la maison (les deux pages)", fill=(0, 0, 0), font=F(32, True)); y += 50
    c2 = [x0, x0 + 520, x0 + 830, x0 + 1100, x0 + 1340]
    for i, h in enumerate(["Option", "54 po x 12 pi 1/2", "4 x 12 1/2", "4 x 8 WR", "4 x 12 5/8 X"]): d.text((c2[i], y), h, fill=(0, 0, 0), font=F(28, True))
    y += 40; d.line([(x0, y), (W - 60, y)], fill=(0, 0, 0), width=2); y += 8
    for k, v in TT.items():
        vals = [k, str(v["54 po x 12 pi 1/2 ordinaire"]), str(v["4 x 12 1/2 ordinaire"]), str(v["4 x 8 1/2 WR"]), str(v["4 x 12 5/8 type X"])]
        for i, s in enumerate(vals): d.text((c2[i], y), s, fill=(0, 0, 0), font=F(28))
        y += 40
    return out

def nb(x): return f"{x:,.1f}".replace(",", " ").replace(".", ",")

# ---------------- p. 5 : RDC et garage ----------------
PAGE5 = json.load(open(BASE + "pieces_p5.json", encoding="utf-8"))
lab = etiquettes(5, PAGE5["ponts"])
im = fond(5); arr = np.array(im)
boites = {r["id"]: r["boite"] for r in PAGE5["pieces"]}
ordin = [5, 9, 16, 18, 21, 28, 37]
masks = {i: comp_pour(lab, boites[i]) for i in ordin + [38, 27]}
for i in ordin: teinte(arr, masks[i], T_ORD)
teinte(arr, masks[38], T_WR); teinte(arr, masks[27], T_GAR); hachure(arr, masks[27], pas=22, rgb=TYPEX)
for i in ordin: peindre(arr, bord(masks[i]), ORD)
peindre(arr, bord(masks[38]), WR)
bg = bord(masks[27])
yy, xx = np.indices(bg.shape)
def pres(xa, xb, ya, yb, tol=4.0):
    return (xx >= (xa - tol) * K) & (xx <= (xb + tol) * K) & (yy >= (ya - tol) * K) & (yy <= (yb + tol) * K)
mit = pres(1116.2, 1116.2, 772.1, 848.6) | pres(940.7, 1116.2, 848.6, 848.6) | pres(940.7, 940.7, 848.6, 1051.1)
peindre(arr, bg & ~mit, GAR); peindre(arr, bg & mit, MIT)
R, G = Z["RDC"], Z["GARAGE"]
tab5 = [("RDC", "murs 1/2 ordinaire, 54 po x 12 pi, 2 rangs (9'-0\")", nb(R["ordinaire_murs_pi2"]), str(FZ["RDC"]["54x12 ordinaire (murs 9'-0\")"])),
        ("RDC", "plafonds 1/2 ordinaire, 4 x 12", nb(R["ordinaire_plafonds_pi2"]), str(FZ["RDC"]["4x12 ordinaire (plafonds)"])),
        ("RDC", f"SDB WR 4 x 8 : murs {nb(R['WR_murs_pi2'])} + plafond {nb(R['WR_plafond_pi2'])}", nb(R["WR_murs_pi2"] + R["WR_plafond_pi2"]), str(FZ["RDC"]["4x8 WR (murs + plafond SDB)"])),
        ("Garage A", "mitoyen côté garage : 54 x 12 (2 rangs) + 4 x 12 (3e rang)", nb(G["surface_mitoyen_cote_garage_pi2"]), f"{FZ['GARAGE_A']['54x12 ordinaire (mitoyen cote garage, 2 rangs)']} + {FZ['GARAGE_A']['4x12 ordinaire (mitoyen, 3e rang)']}"),
        ("Garage B", "murs 12'-10\" : 54 x 12 (2 rangs) + 4 x 12 (3e rang)", nb(G["surface_murs_pi2"]), f"{FZ['GARAGE_B']['54x12 ordinaire (murs, 2 rangs)']} + {FZ['GARAGE_B']['4x12 ordinaire (murs, 3e rang)']}"),
        ("Garage B", "plafond 4 x 12 : 1/2 ordinaire (B) ou 5/8 type X (B + X)", nb(G["plafond_pi2"]), str(FZ["GARAGE_B"]["4x12 ordinaire 1/2 (plafond)"]))]
note5 = "p. 5 (RDC et garage). Hauteurs : RDC 9'-0\" (convention de l'entreprise ; 9'-2\" écrit au-dessus du plancher, p. 2 et 3) ;\ngarage 12'-10\" écrit (p. 2 et 3)."
out5 = panneau(Image.fromarray(arr), tab5, note5)
out5.save(BASE + "livraison/gypse_releve_p5.png")

# ---------------- p. 4 : sous-sol ----------------
PAGE4 = json.load(open(BASE + "pieces_p4.json", encoding="utf-8"))
lab = etiquettes(4, PAGE4["ponts"])
im = fond(4); arr = np.array(im)
b4 = {r["id"]: r["boite"] for r in PAGE4["pieces"]}
ss = comp_pour(lab, b4[3]); cf = comp_pour(lab, b4[5])
fini = ndimage.binary_erosion(ss, structure=np.ones((3, 3)), iterations=int(round(5.625 * K)))
sdb = np.zeros_like(fini); sdb[int(623.6 * K):int(788.6 * K), int(491.1 * K):int(618.9 * K)] = True
teinte(arr, fini & ~sdb, T_ORD)
teinte(arr, sdb, T_WR)
hachure(arr, cf)
peindre(arr, bord(fini), ORD)
im2 = Image.fromarray(arr); d = ImageDraw.Draw(im2)
TR = [("V", 878, 308.6, 366.3), ("V", 878, 456.3, 521.5), ("H", 670.6, 933.5, 1093.7), ("V", 933.5, 674.0, 776.6), ("V", 622.3, 481.9, 795.3),
      ("H", 485.2, 583.7, 618.9), ("H", 620.2, 583.7, 618.9), ("H", 792.0, 490.7, 618.9), ("H", 834.0, 490.7, 935.0), ("V", 704.0, 837.3, 1046.6),
      ("H", 921.2, 707.5, 742.8), ("V", 746.1, 924.6, 1046.6), ("V", 622.3, 795.3, 830.6), ("H", 524.9, 881.2, 1093.7)]
e = 3.375
for t, c, a, b in TR:
    for s in (-e, e):
        if t == "H": d.line([(a * K, (c + s) * K), (b * K, (c + s) * K)], fill=ORD, width=5)
        else: d.line([((c + s) * K, a * K), ((c + s) * K, b * K)], fill=ORD, width=5)
d.rectangle([491.1 * K, 623.6 * K, 618.9 * K, 788.6 * K], outline=WR, width=6)
S4 = Z["SOUS_SOL"]
tab4 = [("Sous-sol", "murs 1/2 ordinaire 4 x 12, 2 rangs (8'-0\"), muret 36\" compris", nb(S4["ordinaire_murs_pi2"]), str(FZ["SOUS_SOL"]["4x12 ordinaire (murs 8'-0\")"])),
        ("Sous-sol", "plafonds 1/2 ordinaire, 4 x 12 (mécanique comprise)", nb(S4["ordinaire_plafonds_pi2"]), str(FZ["SOUS_SOL"]["4x12 ordinaire (plafonds)"])),
        ("Sous-sol", f"SDB WR 4 x 8 : murs {nb(S4['WR_murs_pi2'])} + plafond {nb(S4['WR_plafond_pi2'])}", nb(S4["WR_murs_pi2"] + S4["WR_plafond_pi2"]), str(FZ["SOUS_SOL"]["4x8 WR (murs + plafond SDB)"])),
        ("Exclu", "chambre froide (aire au sol), sans gypse", nb(S4["chambre_froide_exclue_pi2"]), "—")]
note4 = "p. 4 (sous-sol). Hauteur 8'-0\" : convention de l'entreprise, non écrite (la coupe, p. 6, donne environ 7'-8\"). Murs de fondation au fini (béton − 3,75 po).\nCage d'escalier non comptée (V4)."
out4 = panneau(im2, tab4, note4)
out4.save(BASE + "livraison/gypse_releve_p4.png")
out4.save(BASE + "livraison/gypse_releve_sur_plan.pdf", save_all=True, append_images=[out5], resolution=150)
print("ok", out4.size, out5.size)
