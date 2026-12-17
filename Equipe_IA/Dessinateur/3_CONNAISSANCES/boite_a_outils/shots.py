"""Perspectives du modèle 3D par model-viewer + Playwright (swiftshader), recadrées pour la page de garde.

Avant de lancer : pip install playwright && playwright install chromium ; dans un dossier qui a son propre package.json,
npm install @google/model-viewer@3.5.0 ; puis variable MV = chemin de dist/model-viewer.min.js.
Orbite de model-viewer avec ce modèle : 0deg = depuis le sud, 90deg = est, 180deg = nord, -90deg = ouest ; le 2e angle part de la verticale.
"""
import asyncio, os
from PIL import Image, ImageChops
from playwright.async_api import async_playwright

MV = os.environ.get("MV", "/home/claude/mv/node_modules/@google/model-viewer/dist/model-viewer.min.js")
CHROME = os.environ.get("CHROME")
GLB = "out/maison-exemple.glb"
VUES = [("persp_so.png", "-38deg 72deg 46m"), ("persp_ne.png", "146deg 70deg 46m")]
html = """<html><head><meta name=viewport content="width=device-width"></head><body style='margin:0;background:#fff'><script type=module src='https://mv.local/mv.js'></script>
<model-viewer id=m src='https://mv.local/m.glb' camera-orbit='ORB' field-of-view='26deg' style='width:1800px;height:1050px;background:#fff' shadow-intensity=1.2 shadow-softness=0.6 exposure=1.1 environment-image=neutral tone-mapping=neutral interaction-prompt=none></model-viewer></body></html>"""


async def main():
    if not os.path.exists(MV):
        raise SystemExit(f"model-viewer introuvable : {MV} (variable MV)")
    async with async_playwright() as p:
        opt = {"executable_path": CHROME} if CHROME else {}
        b = await p.chromium.launch(**opt, args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        for fn, orb in VUES:
            pg = await b.new_page(viewport={"width": 1800, "height": 1050})

            def mk(orb):
                async def route(r):
                    u = r.request.url
                    if u.endswith("mv.js"):
                        await r.fulfill(path=MV, content_type="application/javascript")
                    elif u.endswith("m.glb"):
                        await r.fulfill(path=GLB, content_type="model/gltf-binary")
                    else:
                        await r.fulfill(body=html.replace("ORB", orb), content_type="text/html")
                return route
            await pg.route("https://mv.local/**", mk(orb))
            await pg.goto("https://mv.local/i.html")
            await pg.wait_for_function("document.getElementById('m').loaded === true", timeout=120000)
            await pg.wait_for_timeout(4000)
            await pg.screenshot(path="out/" + fn)
            await pg.close()
            im = Image.open("out/" + fn).convert("RGB")               # recadrage sur le dessin, marge de 12 pixels
            x0, y0, x1, y1 = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
            im.crop((max(0, x0 - 12), max(0, y0 - 12), min(im.width, x1 + 12), min(im.height, y1 + 12))).save("out/" + fn.replace(".png", "_c.png"))
            print(fn, "recadrée")
        await b.close()

asyncio.run(main())
