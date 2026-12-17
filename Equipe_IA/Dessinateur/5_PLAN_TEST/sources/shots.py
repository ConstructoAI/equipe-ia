"""Perspectives du modèle 3D par model-viewer + Playwright (swiftshader), recadrées (étape absente de la trousse d'origine)."""
import asyncio, sys, os
from playwright.async_api import async_playwright
from PIL import Image, ImageChops
MV = os.environ["MV"]
GLB = "out/plan-test.glb"
VUES = [("persp_no.png", os.environ.get("ORB1", "-118deg 76deg 44m")), ("persp_se.png", os.environ.get("ORB2", "48deg 72deg 44m"))]
html = """<html><head><meta name=viewport content="width=device-width"></head><body style='margin:0;background:#fff'><script type=module src='https://mv.local/mv.js'></script>
<model-viewer id=m src='https://mv.local/m.glb' camera-orbit='ORB' field-of-view='26deg' style='width:1800px;height:1050px;background:#fff' shadow-intensity=1.2 shadow-softness=0.6 exposure=1.1 environment-image=neutral tone-mapping=neutral interaction-prompt=none></model-viewer></body></html>"""


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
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
            im = Image.open("out/" + fn).convert("RGB")
            bbox = ImageChops.difference(im, Image.new("RGB", im.size, (255, 255, 255))).getbbox()
            m = 12
            bbox = (max(0, bbox[0] - m), max(0, bbox[1] - m), min(im.width, bbox[2] + m), min(im.height, bbox[3] + m))
            im.crop(bbox).save("out/" + fn.replace(".png", "_c.png"))
            print(fn, "recadrée", bbox)
        await b.close()

asyncio.run(main())
