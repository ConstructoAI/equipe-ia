"""Page autonome à onglets (Plan, 3D, Estimation). Adapté de la trousse : encodage explicite (Windows), 11 feuilles,
page constructible sans estimation (l'estimation reste proposée à la fin, sur confirmation)."""
import base64, json, os, re, io
from PIL import Image
from feuille import LAY, INDEX_FEUILLES

NOMS = {"A-000": "A-000_perspectives", "A-101": "A-101_plan-rez-de-chaussee", "A-102": "A-102_plan-etage", "A-103": "A-103_plan-fondations",
        "A-104": "A-104_plan-toiture-charpente", "A-201": "A-201_elevations-ouest-est", "A-202": "A-202_elevations-sud-nord",
        "A-301": "A-301_coupe-1", "A-302": "A-302_coupe-2", "A-303": "A-303_details", "A-401": "A-401_tableaux"}
LIB = {"A-000": "A-000 Garde", "A-101": "A-101 RDC", "A-102": "A-102 Étage", "A-103": "A-103 Fondations", "A-104": "A-104 Toiture",
       "A-201": "A-201 Ouest, est", "A-202": "A-202 Sud, nord", "A-301": "A-301 Coupe 1", "A-302": "A-302 Coupe 2", "A-303": "A-303 Détails", "A-401": "A-401 Tableaux"}
FEUILLES = [(NOMS[c], LIB[c]) for (_n, c, _t) in INDEX_FEUILLES]
ACTIF = 1
W, H = 1408.0, 1088.0


def img_svg(fichier, x, y, larg, vbw, vbh):
    im = Image.open(fichier).convert("RGB")
    haut = larg * im.height / im.width
    im2 = im.resize((1000, int(1000 * im.height / im.width)))
    b = io.BytesIO(); im2.save(b, "JPEG", quality=80)
    sx, sy = vbw / W, vbh / H
    return (f'<image x="{x*sx:.0f}" y="{(H-(y+haut))*sy:.0f}" width="{larg*sx:.0f}" height="{haut*sy:.0f}" '
            f'preserveAspectRatio="none" href="data:image/jpeg;base64,{base64.b64encode(b.getvalue()).decode()}"/>')


svgs, css = [], []
COUL_CALQUES = {"#%02x%02x%02x" % c for (c, _lw, _d) in LAY.values() if not isinstance(c, int)} - {"#ffffff"}
COUL_CALQUES |= {"#00ffff"}                                       # cotes (ACI 4)
ECRAN_FOND, ECRAN_TRAIT = "#1b1f24", "#e9ece9"


def regle(i, cls, prop, val):
    p = val if (val in ("#ffffff", "none") or val not in COUL_CALQUES) else "#000000"
    e = ECRAN_TRAIT if val == "#000000" else (ECRAN_FOND if val == "#ffffff" else val)
    if val == "none":
        return
    css.append(f'#feuille .f{i}C{cls} {{{prop}: {p}}}')
    css.append(f'#feuille[data-mode="ecran"] .f{i}C{cls} {{{prop}: {e}}}')


def reduire(s, k=10):
    """Divise les coordonnées entières du SVG par k (une décimale de moins, même rendu) pour alléger la page."""
    num = lambda m: str(round(int(m.group(0)) / k))
    s = re.sub(r' d="([^"]*)"', lambda m: ' d="' + re.sub(r'-?\d+', num, m.group(1)) + '"', s)
    s = re.sub(r'viewBox="([^"]+)"', lambda m: 'viewBox="' + " ".join(str(round(float(v) / k)) for v in m.group(1).split()) + '"', s)
    s = re.sub(r'stroke-width: (\d+)', lambda m: f"stroke-width: {max(1, round(int(m.group(1)) / k))}", s)
    s = re.sub(r'<rect fill="#ffffff" x="0" y="0" width="(\d+)" height="(\d+)"',
               lambda m: f'<rect fill="#ffffff" x="0" y="0" width="{round(int(m.group(1)) / k)}" height="{round(int(m.group(2)) / k)}"', s)
    return fusion(s)


def fusion(s):
    """Fusionne les éléments <path> consécutifs de même classe en un seul (même rendu, page plus légère)."""
    pat = re.compile(r'<path d="([^"]*)" class="([^"]+)" />')
    out, i, prec = [], 0, None
    for m in pat.finditer(s):
        if prec is not None and m.start() == prec[1] and m.group(2) == prec[2]:
            prec[0].append(m.group(1)); prec[1] = m.end()
            continue
        if prec is not None:
            out.append(f'<path d="{" ".join(prec[0])}" class="{prec[2]}" />')
        out.append(s[i if prec is None else prec[1]:m.start()])
        prec = [[m.group(1)], m.end(), m.group(2)]
        i = m.end()
    if prec is not None:
        out.append(f'<path d="{" ".join(prec[0])}" class="{prec[2]}" />')
        out.append(s[prec[1]:])
    else:
        out.append(s)
    return "".join(out)


for i, (n, lab) in enumerate(FEUILLES):
    s = open(f"out/{n}.svg", encoding="utf-8").read()
    s = re.sub(r'<\?xml[^>]*\?>', '', s)
    s = reduire(s)
    for m in re.finditer(r'\.C([0-9A-Za-z]+) \{stroke: ([^;]+);.*?fill: ([^;]+);', s):
        regle(i, m.group(1), "stroke", m.group(2).strip()); regle(i, m.group(1), "fill", m.group(3).strip())
    s = re.sub(r'\.C([0-9A-Za-z]+) \{', lambda m: f'.f{i}C{m.group(1)} {{', s)
    s = re.sub(r'class="C([0-9A-Za-z]+)"', lambda m: f'class="f{i}C{m.group(1)}"', s)
    s = s.replace('<rect fill="#ffffff"', '<rect class="fond" fill="#ffffff"', 1)
    vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', s).group(1).split()]
    s = re.sub(r'<svg ([^>]*?)width="[^"]*" height="[^"]*"', r'<svg \1', s, count=1)
    if n == "A-000_perspectives":
        imgs = "".join(img_svg("out/" + d["fichier"], d["x"], d["y"], d["larg"], vb[2], vb[3]) for d in json.load(open("out/images_A-000.json", encoding="utf-8")))
        s = s.replace('</svg>', imgs + '</svg>')
    s = s.replace('<svg ', f'<svg role="img" aria-label="Feuille {lab}" preserveAspectRatio="xMidYMid meet" class="{"" if i == ACTIF else "cachee"}" ', 1)
    svgs.append(s)
boutons = "\n".join(f'            <button type="button" data-f="{i}" aria-pressed="{"true" if i == ACTIF else "false"}">{lab}</button>'
                    for i, (n, lab) in enumerate(FEUILLES))
tpl = open('page.html.tpl', encoding="utf-8").read()
zipb = open('plan-test_livrables.zip', 'rb').read()
zipl = open('plan-test_livrables_sans-pdf.zip', 'rb').read()
meta = json.load(open('out/meta3d.json', encoding="utf-8"))
est = None
if os.path.exists('out/estimation.json'):
    est = json.load(open('out/estimation.json', encoding="utf-8"))
    for z in est['zones']:
        z[3] = float(z[3])
out = (tpl.replace('__SVGS__', '\n'.join(svgs)).replace('__CSSFEUILLES__', '\n'.join(css)).replace('__BOUTONS__', boutons).replace('__ACTIF__', str(ACTIF))
       .replace('__GLB64__', base64.b64encode(open('out/plan-test.glb', 'rb').read()).decode())
       .replace('__ZIP64__', base64.b64encode(zipl).decode()).replace('__META__', json.dumps(meta, ensure_ascii=False))
       .replace('__EST__', json.dumps(est, ensure_ascii=False)).replace('__ZIPSIZE__', f"{len(zipb)/1e6:.1f} Mo".replace('.', ',')))
open('plan-test.html', 'w', encoding="utf-8").write(out)
print(round(len(out.encode("utf-8")) / 1e6, 2), 'Mo')
