# -*- coding: utf-8 -*-
"""presentation.py — La présentation des documents de l'entreprise : le logo, les couleurs, la mise en page.

La mise en page : le logo à gauche et les coordonnées à droite, un filet brun, le titre en brun, des cartes à liseré
or, des tableaux à en-tête brun, les changements sur fond crème, le solde sur fond brun, et les coordonnées de
l'entreprise en pied de page.

Tout document remis à un client, à un fournisseur ou à la Ville — bilan, relevé d'extras, sommaire — part d'ici, pour
que tous se ressemblent :

    import presentation as pres
    corps = (pres.entete() + pres.titre("TRAVAUX EN EXTRA", "Relevé du AAAA-MM-JJ")
             + pres.cartes(("Client", "Client Exemple"), ("Contrat", "AAAA-MM-JJ")) + ...)
    pres.pdf(corps, r"...\\document.pdf", "Travaux en extra — Client Exemple")

Les briques : `entete`, `titre`, `cartes`, `encadre`, `section`, `sommaire`, `signature`, `saut_de_page`, et les
classes CSS des tableaux (`chg`, `total`, `n`, `pay`, `credit`, `muet`, `appro` — voir `CSS`).

Les coordonnées viennent du profil de l'entreprise (`profil_entreprise.json`, bloc « entreprise ») : le nom, l'adresse,
le téléphone, le courriel, la licence RBQ ; une case vide n'est pas imprimée. « Préparé par » est le Dirigeant du
profil (prénom et nom, titre, nom de l'entreprise). Les deux couleurs maîtresses — celle des filets, des titres et des
en-têtes, celle des liserés — sont celles du profil s'il les donne (« couleurs » : « principale », « accent », en
#rrggbb) ; sinon, la palette de la trousse, brun et or. La présentation au client des extras d'un chantier, Éric la
prépare ici, d'après le module Extras d'Entrepreneur Général.

Le PDF est imprimé par Microsoft Edge sans fenêtre (`--headless`), à partir d'une page HTML autonome : le logo y est
intégré en base64, rien ne dépend du réseau. Le HTML de travail va dans le dossier temporaire, jamais dans OneDrive —
il porte des noms et des montants.

⚠️ **Le logo est la première image (par ordre alphabétique) de `<Partage>\\Logo`**, lue par un chemin relatif au
script : elle vaut sur tous les postes. Ne pas la copier ailleurs — un seul logo. Pour en choisir une autre parmi
plusieurs, lui donner un nom qui passe devant (« 0 - logo.png »).

⚠️ **Les montants s'écrivent à la française** : espace fine insécable pour les milliers, virgule décimale, « $ »
après, et le vrai signe « − ». `argent()` s'en charge ; ne pas formater à la main.

⚠️ **`pdf()` ne remplace jamais un fichier existant**, sauf `remplacer=True`. Une nouvelle version d'un document porte
un nouveau nom, ou l'ancienne part d'abord dans `Archives`.
"""
import base64
import html
import io
import os
import shutil
import subprocess
import sys
import tempfile
from decimal import Decimal

ICI = os.path.dirname(os.path.abspath(__file__))
if ICI not in sys.path:
    sys.path.insert(0, ICI)
import entreprise  # noqa: E402

RACINE = os.path.dirname(ICI)  # ...\Equipe_IA
GENERAL = os.path.dirname(RACINE)  # ...\<Partage>
DOSSIER_LOGO = os.path.join(GENERAL, "Logo")
IMAGES = (".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp")


def _premiere_image(dossier):
    """La première image du dossier, par ordre alphabétique ; « » s'il n'y en a pas (ou s'il est illisible)."""
    try:
        noms = sorted(os.listdir(dossier), key=str.lower)
    except OSError:
        return ""
    for nom in noms:
        chemin = os.path.join(dossier, nom)
        if nom.lower().endswith(IMAGES) and not nom.startswith(("~$", ".")) and os.path.isfile(chemin):
            return chemin
    return ""


LOGO = _premiere_image(DOSSIER_LOGO)

# Les coordonnées : le profil de l'entreprise. Une case vide n'est pas imprimée.
_E = entreprise.profil().get("entreprise") or {}
ENTREPRISE = entreprise.NOM.upper()
ADRESSE = (_E.get("adresse") or "").strip()
TELEPHONE = (_E.get("telephone") or "").strip()
COURRIEL = (_E.get("courriel") or "").strip()
RBQ = ("RBQ " + _E["licence_rbq"].strip()) if (_E.get("licence_rbq") or "").strip() else ""
PIED = "  ·  ".join(x for x in (entreprise.NOM, ADRESSE, TELEPHONE, RBQ) if x)


def _prepare_par():
    """« Prénom Nom, titre — Nom de l'entreprise » : le Dirigeant du profil de l'entreprise."""
    p = entreprise.personne("dirigeant")
    qui = ", ".join(x for x in (entreprise.nom_complet(p), (p.get("titre") or "").strip()) if x)
    return " — ".join(x for x in (qui, entreprise.NOM) if x)


PREPARE_PAR = _prepare_par()

NBSP, NNBSP = "\u00a0", "\u202f"

# La palette : brun (#5b3a1e) pour les filets, les titres et les en-têtes ; or (#c8984f) pour les liserés ; crème
# (#fbf7f0, #f8ecd5, #efe3cf) pour les fonds ; vert (#2f6b3a) pour les crédits et les approbations. Le brun et l'or
# cèdent la place aux couleurs du profil de l'entreprise, s'il les donne (_couleurs_du_profil, plus bas).
CSS = """
@page { size: letter __ORIENTATION__; margin: 13mm 12mm 15mm 12mm;
  @bottom-left { content: "__PIED__"; font: 7pt 'Segoe UI', Arial, sans-serif; color: #7a5a3a; }
  @bottom-right { content: "Page " counter(page) " de " counter(pages); font: 7pt 'Segoe UI', Arial, sans-serif; color: #7a5a3a; } }
* { box-sizing: border-box; }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: __TAILLE__; color: #2b2118; margin: 0;
  -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.entete { display: flex; align-items: center; justify-content: space-between; border-bottom: 2.5pt solid #5b3a1e; padding-bottom: 8pt; }
.entete img { height: 74pt; }
.coord { text-align: right; line-height: 1.5; color: #4a3322; font-size: 8.5pt; }
.coord strong { font-size: 11pt; color: #5b3a1e; letter-spacing: .3pt; }
h1 { font-size: 17pt; color: #5b3a1e; margin: 12pt 0 2pt; letter-spacing: .5pt; }
.sous { color: #8a6a44; font-size: 9.5pt; margin-bottom: 10pt; }
.bloc { display: flex; gap: 12pt; margin-bottom: 10pt; }
.carte { flex: 1; border: 0.8pt solid #d8c3a0; border-top: 2.2pt solid #c8984f; background: #fbf7f0; padding: 6pt 9pt; }
.carte .lbl { font-size: 7pt; text-transform: uppercase; letter-spacing: .8pt; color: #9a7a50; }
.carte .val { font-size: 9.5pt; margin-top: 2pt; line-height: 1.35; }
.lecture { background: #fbf7f0; border-left: 2.5pt solid #c8984f; padding: 7pt 11pt; margin: 4pt 0 10pt; line-height: 1.5; color: #3d2c1f; }
h2 { font-size: 11.5pt; color: #5b3a1e; margin: 14pt 0 5pt; padding-bottom: 2pt; border-bottom: 0.8pt solid #d8c3a0; page-break-after: avoid; }
.etiquette { display: inline-block; margin-left: 8pt; padding: 1.5pt 6pt; font-size: 6.8pt; font-weight: 600; letter-spacing: .8pt;
  text-transform: uppercase; color: #5b3a1e; background: #f8ecd5; border: 0.6pt solid #c8984f; vertical-align: 2pt; }
.etiquette.muette { color: #8a6a44; background: #f4f1ec; border-color: #d8c3a0; }
.intro { margin: 2pt 0 8pt; line-height: 1.5; color: #3d2c1f; page-break-after: avoid; }
table { width: 100%; border-collapse: collapse; }
thead { display: table-header-group; }
th { background: #5b3a1e; color: #fff; font-weight: 600; font-size: 7.6pt; padding: 5pt 6pt; text-align: left; vertical-align: bottom; }
th.n { text-align: right; }
td { padding: 6pt 6pt; vertical-align: top; border-bottom: 0.5pt solid #e6d8c2; line-height: 1.42; }
tr { page-break-inside: avoid; }
tbody tr:nth-child(even) td { background: #fcfaf6; }
tr.chg td { background: #f8ecd5 !important; }
tr.chg td:first-child { border-left: 2.2pt solid #c8984f; }
tr.ouv td { background: #f4f1ec !important; }
td.n { text-align: right; white-space: nowrap; }
td.num { color: #8a6a44; font-weight: 600; white-space: nowrap; }
td.c { color: #6b5540; }
td.ref { text-align: center; color: #8a6a44; font-size: 7.2pt; }
td.pay { font-weight: 700; color: #5b3a1e; }
td.credit { font-weight: 700; color: #2f6b3a; }
td.muet { color: #8f7d6a; font-style: italic; }
.poste { font-weight: 700; color: #2b2118; }
.desc { margin-top: 2pt; color: #3d2c1f; }
.appro { margin-top: 3pt; font-size: 7.4pt; font-style: italic; color: #2f6b3a; }
.note { font-size: 7pt; color: #8a6a44; font-style: italic; }
tr.total td { background: #efe3cf !important; font-weight: 700; border-top: 1.2pt solid #5b3a1e; border-bottom: 1.2pt solid #5b3a1e; }
.sommaire { display: flex; gap: 18pt; align-items: flex-start; page-break-inside: avoid; margin-top: 6pt; }
.sommaire table { width: 58%; }
.sommaire td { padding: 5pt 8pt; font-size: 9.2pt; }
.sommaire td.n { width: 32%; }
.sommaire tr.sep td { border-top: 1.2pt solid #5b3a1e; font-weight: 700; }
.sommaire tr.fin td { background: #5b3a1e !important; color: #fff; font-weight: 700; font-size: 10.5pt; }
.sommaire .notes { flex: 1; font-size: 8pt; line-height: 1.5; color: #3d2c1f; }
.sommaire .notes ul { margin: 0; padding-left: 12pt; }
.sommaire .notes li { margin-bottom: 5pt; }
.signature { margin-top: 20pt; display: flex; gap: 40pt; font-size: 8.5pt; page-break-inside: avoid; }
.signature div { flex: 1; border-top: 0.8pt solid #5b3a1e; padding-top: 4pt; color: #4a3322; }
.saut { page-break-before: always; }
"""


def _couleurs_du_profil(css):
    """Les deux couleurs maîtresses, celles du profil de l'entreprise s'il les donne (« couleurs » : « principale »
    pour les filets, les titres et les en-têtes ; « accent » pour les liserés), en « #rrggbb ». Sans elles, ou mal
    écrites, la palette de la trousse reste."""
    import re
    voulues = entreprise.profil().get("couleurs") or {}
    if not isinstance(voulues, dict):
        return css
    for cle, defaut in (("principale", "#5b3a1e"), ("accent", "#c8984f")):
        valeur = str(voulues.get(cle) or "").strip().lower()
        if re.fullmatch(r"#[0-9a-f]{6}", valeur) and valeur != defaut:
            css = css.replace(defaut, valeur)
    return css


CSS = _couleurs_du_profil(CSS)


def argent(x, signe=False):
    """Le montant à la française (« 0,00 $ ») : espace fine insécable pour les milliers, virgule décimale, « $ »
    après, le vrai signe « − » ; avec signe=True, « + » ou « − » devant, sauf pour zéro."""
    x = Decimal(str(x))
    s = "{:,.2f}".format(abs(x)).replace(",", NNBSP).replace(".", ",")
    if signe:
        if x == 0:
            return "0,00" + NBSP + "$"
        return ("+" if x > 0 else "\u2212") + NBSP + s + NBSP + "$"
    return ("\u2212" if x < 0 else "") + s + NBSP + "$"


def logo_base64(taille=560):
    """Le logo, réduit et encodé pour être intégré à la page."""
    from PIL import Image
    if not LOGO or not os.path.exists(LOGO):
        raise SystemExit("logo introuvable : aucune image (%s) dans %s ; y déposer le logo de l'entreprise"
                         % (", ".join(IMAGES), DOSSIER_LOGO))
    im = Image.open(LOGO).convert("RGBA")
    im.thumbnail((taille, taille))
    tampon = io.BytesIO()
    im.save(tampon, "PNG", optimize=True)
    return base64.b64encode(tampon.getvalue()).decode()


def entete():
    """Le logo à gauche, les coordonnées à droite, sur un filet brun. Les coordonnées viennent du profil : une case
    vide ne laisse ni ligne blanche ni séparateur orphelin."""
    e = html.escape
    lignes = ["<strong>%s</strong>" % e(ENTREPRISE), e(ADRESSE),
              "  ·  ".join(e(x) for x in (TELEPHONE, COURRIEL) if x), e(RBQ)]
    return ('<div class="entete"><img src="data:image/png;base64,%s" alt="%s">'
            '<div class="coord">%s</div></div>\n'
            % (logo_base64(), e(entreprise.NOM), "<br>".join(l for l in lignes if l)))


def titre(texte, sous=None):
    return "<h1>%s</h1>\n%s" % (texte, '<div class="sous">%s</div>\n' % sous if sous else "")


def cartes(*paires):
    """Les cartes à liseré or : (étiquette, valeur en HTML), une carte par paire."""
    return '<div class="bloc">%s</div>\n' % "".join(
        '<div class="carte"><div class="lbl">%s</div><div class="val">%s</div></div>' % p for p in paires)


def encadre(html_):
    """L'encadré crème à filet or — une explication, une mise en garde."""
    return '<div class="lecture">%s</div>\n' % html_


def section(texte, etiquette=None, muette=False):
    """Un titre de section, avec au besoin son étiquette (« Courriel du AAAA-MM-JJ »)."""
    tag = ('<span class="etiquette%s">%s</span>' % (" muette" if muette else "", etiquette)) if etiquette else ""
    return "<h2>%s%s</h2>\n" % (texte, tag)


def sommaire(lignes, notes=None):
    """Le tableau du sommaire, et ses notes à droite.
    lignes : (libellé, montant en texte, genre) — genre '' (ligne simple), 'sep' (sous-total) ou 'fin' (le solde).
    """
    rangs = "".join('<tr class="%s"><td>%s</td><td class="n">%s</td></tr>' % (g, l, m) for l, m, g in lignes)
    notes_h = '<div class="notes"><ul>%s</ul></div>' % "".join("<li>%s</li>" % n for n in notes) if notes else ""
    return '<div class="sommaire"><table>%s</table>%s</div>\n' % (rangs, notes_h)


def signature(date, par=None):
    """« Préparé par » et la date. `par` est du HTML ; sans lui, le Dirigeant du profil (PREPARE_PAR), échappé."""
    if par is None:
        par = html.escape(PREPARE_PAR)
    return '<div class="signature"><div>Préparé par : %s</div><div>Date : %s</div></div>\n' % (par, date)


def saut_de_page():
    return '<div class="saut"></div>\n'


def document(corps, titre_onglet, paysage=False, taille="9pt"):
    """La page HTML complète, autonome."""
    css = (CSS.replace("__ORIENTATION__", "landscape" if paysage else "portrait")
           .replace("__PIED__", PIED.replace('"', "'")).replace("__TAILLE__", taille))
    return ('<!doctype html>\n<html lang="fr"><head><meta charset="utf-8">\n<title>%s</title>\n<style>%s</style>'
            '</head><body>\n%s</body></html>\n' % (titre_onglet, css, corps))


def _edge():
    for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"):
        if os.path.exists(p):
            return p
    raise SystemExit("Microsoft Edge introuvable : il imprime les PDF de ce module.")


def pdf(corps, sortie, titre_onglet, paysage=False, taille="9pt", remplacer=False):
    """Imprime le document en PDF à `sortie`. Le HTML et le PDF de travail restent dans le dossier
    temporaire ; le PDF n'est copié à sa place qu'une fois imprimé. Rend le chemin du HTML de travail.
    """
    if os.path.exists(sortie) and not remplacer:
        raise SystemExit("existe déjà, rien n'est remplacé : %s" % sortie)
    travail = os.path.join(tempfile.gettempdir(), "EquipeIA_presentation")
    os.makedirs(travail, exist_ok=True)
    base = os.path.splitext(os.path.basename(sortie))[0]
    page_html = os.path.join(travail, base + ".html")
    page_pdf = os.path.join(travail, base + ".pdf")
    with open(page_html, "w", encoding="utf-8") as fh:
        fh.write(document(corps, titre_onglet, paysage, taille))
    if os.path.exists(page_pdf):
        os.remove(page_pdf)
    subprocess.run([_edge(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    "--print-to-pdf-no-header", "--user-data-dir=" + os.path.join(travail, "edge_profil"),
                    "--print-to-pdf=" + page_pdf, "file:///" + page_html.replace("\\", "/")],
                   check=True, timeout=180, capture_output=True)
    if not os.path.exists(page_pdf) or os.path.getsize(page_pdf) == 0:
        raise SystemExit("Edge n'a rien imprimé : %s" % page_pdf)
    shutil.copyfile(page_pdf, sortie)
    return page_html
