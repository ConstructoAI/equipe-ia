"""Imprime un PDF en 11 x 17 (Tabloïd), paysage, chaque page ajustée à la feuille.
Le format et l'orientation sont fixés dans le DEVMODE du travail lui-même : aucun réglage gardé par un lecteur PDF ne
s'applique. Usage : python imprimer_11x17.py <pdf> [--essai] [--pages 1,2,...] [--dpi 160] [--bac N]
                       [--imprimante "<nom de la file>"]
--essai : crée le contexte d'impression et dit la taille de la feuille, sans rien imprimer.
--imprimante : la file d'impression ; sans elle, l'imprimante par défaut de Windows.
--bac : le numéro du bac du pilote (un bac multifonction, par exemple), si le 11 x 17 n'est pas dans le bac par défaut.
Une file en cours de suppression, hors ligne, en erreur ou en pause : ARRÊT, rien n'est imprimé. Une imprimante qui
ne prend pas le 11 x 17 : ARRÊT aussi. Le titre du travail : le nom du PDF.
Il faut pywin32, Pillow et PyMuPDF.
"""
import sys

if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
    sys.exit(__doc__)

import os
import pymupdf
import win32con
import win32gui
import win32print
import win32ui
from PIL import Image, ImageWin

DMPAPER_TABLOID = 3          # 11 x 17 po
DMORIENT_LANDSCAPE = 2
# PRINTER_STATUS_* (winspool) : ce qui arrête l'impression
BLOQUANTS = {0x1: "en pause", 0x2: "en erreur", 0x4: "en cours de suppression", 0x80: "hors ligne"}
PRINTER_ATTRIBUTE_WORK_OFFLINE = 0x400


def option(nom, defaut=None):
    return sys.argv[sys.argv.index(nom) + 1] if nom in sys.argv else defaut


pdf = sys.argv[1]
essai = "--essai" in sys.argv
dpi = int(option("--dpi", 160))
doc = pymupdf.open(pdf)
pages = list(range(1, len(doc) + 1))
if "--pages" in sys.argv:
    pages = [int(x) for x in option("--pages").split(",")]

IMPRIMANTE = option("--imprimante") or win32print.GetDefaultPrinter()

h = win32print.OpenPrinter(IMPRIMANTE)
info = win32print.GetPrinter(h, 2)
problemes = [texte for bit, texte in BLOQUANTS.items() if info["Status"] & bit]
if info["Attributes"] & PRINTER_ATTRIBUTE_WORK_OFFLINE:
    problemes.append("utilisée hors connexion")
print(f"file : {IMPRIMANTE} ; port {info['pPortName']} ; pilote {info['pDriverName']} ; "
      f"travaux en attente : {info['cJobs']}")
if problemes:
    win32print.ClosePrinter(h)
    sys.exit(f"ARRÊT : la file « {IMPRIMANTE} » est " + ", ".join(problemes) + " ; rien n'est imprimé")
dm = info["pDevMode"]
if dm is None:
    win32print.ClosePrinter(h)
    sys.exit(f"ARRÊT : la file « {IMPRIMANTE} » ne donne pas ses réglages (DEVMODE) ; rien n'est imprimé")
BAC = int(option("--bac")) if "--bac" in sys.argv else None   # le numéro de bac du pilote
dm.PaperSize = DMPAPER_TABLOID
dm.Orientation = DMORIENT_LANDSCAPE
dm.Copies = 1
dm.Fields = dm.Fields | win32con.DM_PAPERSIZE | win32con.DM_ORIENTATION | win32con.DM_COPIES
if BAC is not None:
    dm.DefaultSource = BAC
    dm.Fields = dm.Fields | win32con.DM_DEFAULTSOURCE
win32print.DocumentProperties(0, h, IMPRIMANTE, dm, dm, win32con.DM_IN_BUFFER | win32con.DM_OUT_BUFFER)
win32print.ClosePrinter(h)
print(f"réglages du travail : papier {dm.PaperSize} (3 = 11 x 17), orientation {dm.Orientation} (2 = paysage), bac {dm.DefaultSource}")
if dm.PaperSize != DMPAPER_TABLOID or dm.Orientation != DMORIENT_LANDSCAPE or (BAC is not None and dm.DefaultSource != BAC):
    sys.exit("ARRÊT : le pilote n'a pas gardé les réglages demandés ; rien n'est imprimé")

hdc = win32gui.CreateDC("WINSPOOL", IMPRIMANTE, dm)
dc = win32ui.CreateDCFromHandle(hdc)
lx, ly = dc.GetDeviceCaps(win32con.LOGPIXELSX), dc.GetDeviceCaps(win32con.LOGPIXELSY)
pw, ph = dc.GetDeviceCaps(110), dc.GetDeviceCaps(111)      # PHYSICALWIDTH, PHYSICALHEIGHT
ox, oy = dc.GetDeviceCaps(112), dc.GetDeviceCaps(113)      # PHYSICALOFFSETX, PHYSICALOFFSETY
hw, hh = dc.GetDeviceCaps(win32con.HORZRES), dc.GetDeviceCaps(win32con.VERTRES)
largeur, hauteur = pw / lx, ph / ly
print(f"feuille : {largeur:.2f} x {hauteur:.2f} po ; zone imprimable : {hw / lx:.2f} x {hh / ly:.2f} po ; {lx} ppp")
if not (abs(largeur - 17) < 0.2 and abs(hauteur - 11) < 0.2):
    dc.DeleteDC()
    sys.exit("ARRÊT : la feuille n'est pas du 11 x 17 en paysage ; rien n'est imprimé")
titre = os.path.splitext(os.path.basename(pdf))[0] + " — 11 x 17"
if essai:
    dc.DeleteDC()
    print(f"essai seulement : rien n'est imprimé (le travail s'appellerait « {titre} » ; pages {pages})")
    sys.exit(0)

dc.StartDoc(titre)
for n in pages:
    pg = doc[n - 1]
    pix = pg.get_pixmap(dpi=dpi)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    if img.width < img.height:                      # une page en portrait : la tourner pour la feuille paysage
        img = img.rotate(90, expand=True)
    k = min(hw / img.width, hh / img.height)
    w, ht = int(img.width * k), int(img.height * k)
    x0, y0 = (hw - w) // 2, (hh - ht) // 2
    dc.StartPage()
    ImageWin.Dib(img).draw(dc.GetHandleOutput(), (x0, y0, x0 + w, y0 + ht))
    dc.EndPage()
    print(f"page {n} envoyée : {pg.rect.width / 72:.1f} x {pg.rect.height / 72:.1f} po, réduite à {k * dpi / lx * 100:.0f} %")
dc.EndDoc()
dc.DeleteDC()
print(f"{len(pages)} page(s) envoyée(s) à {IMPRIMANTE} (« {titre} »)")
