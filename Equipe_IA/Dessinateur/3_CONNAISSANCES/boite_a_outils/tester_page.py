#!/usr/bin/env python3
"""Test Playwright de la page à onglets : bureau clair 1200 x 900 et téléphone sombre 400 x 850.

Usage : python tester_page.py page.html dossier_des_captures. Code de sortie : 0 si tout va, 1 sinon.
Les captures se regardent ensuite : ce test ne dit pas si le dessin est beau. L'onglet 3D charge model-viewer : il faut Internet.
"""
import asyncio, pathlib, sys
from playwright.async_api import async_playwright

PAGE = pathlib.Path(sys.argv[1]).resolve().as_uri()
OUT = pathlib.Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
defauts = 0


async def essai(p, nom, vw, vh, schema):
    global defauts
    b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    ctx = await b.new_context(viewport={"width": vw, "height": vh}, color_scheme=schema)
    pg = await ctx.new_page()
    erreurs = []
    pg.on("pageerror", lambda e: erreurs.append("pageerror: " + str(e)[:200]))
    pg.on("console", lambda m: erreurs.append("console: " + m.text[:200]) if m.type == "error" else None)
    await pg.goto(PAGE, wait_until="load", timeout=120000)
    await pg.wait_for_timeout(2500)
    debord = "document.documentElement.scrollWidth - document.documentElement.clientWidth"
    visibles = "[...document.querySelectorAll('#feuille svg')].filter(s=>getComputedStyle(s).display!=='none')"
    res = {"titre": await pg.title()}
    res["feuilles"] = await pg.locator("#feuilles button").count()
    res["svg"] = await pg.locator("#feuille svg").count()
    res["svg_visibles"] = await pg.evaluate(visibles + ".length")
    res["debord_plan"] = await pg.evaluate(debord)
    await pg.screenshot(path=str(OUT / f"page_{nom}_plan.png"))
    await pg.locator("#feuilles button").last.click()                        # changement de feuille
    await pg.wait_for_timeout(600)
    res["feuille_active"] = await pg.evaluate("[...document.querySelectorAll('#feuille svg')].findIndex(s=>getComputedStyle(s).display!=='none')")
    vb0 = await pg.evaluate(visibles + "[0].getAttribute('viewBox')")
    await pg.locator("#z-plus").click()                                      # zoom
    res["zoom_actif"] = vb0 != await pg.evaluate(visibles + "[0].getAttribute('viewBox')")
    await pg.locator("#z-ajuster").click()
    await pg.locator("#mode-ecran").click()                                  # écran CAO
    await pg.wait_for_timeout(300)
    res["mode_ecran"] = await pg.evaluate("document.getElementById('feuille').dataset.mode || ''")
    await pg.screenshot(path=str(OUT / f"page_{nom}_cao.png"))
    await pg.locator("#mode-ecran").click()
    await pg.locator("#t-3d").click()                                        # 3D
    await pg.wait_for_function("document.getElementById('mv').loaded === true", timeout=120000)
    await pg.wait_for_timeout(4000)
    res["calques"] = await pg.locator("#calques input").count()
    res["panneaux_visibles"] = await pg.evaluate("['p-plan','p-3d','p-estimation'].filter(i=>!document.getElementById(i).hidden)")
    res["debord_3d"] = await pg.evaluate(debord)
    await pg.screenshot(path=str(OUT / f"page_{nom}_3d.png"))
    await pg.locator("#b-toit").click()
    await pg.wait_for_timeout(2500)
    await pg.screenshot(path=str(OUT / f"page_{nom}_3d_sans_toit.png"))
    await pg.locator("#b-toit").click()
    await pg.locator("#t-estimation").click()                                # estimation
    await pg.wait_for_timeout(500)
    res["debord_estimation"] = await pg.evaluate(debord)
    res["montant_affiche"] = await pg.evaluate("/[0-9] ?\\$/.test(document.getElementById('p-estimation').innerText)")
    res["estimation_produite"] = await pg.evaluate("typeof EST !== 'undefined' && EST !== null")
    await pg.screenshot(path=str(OUT / f"page_{nom}_estimation.png"))
    res["telechargement_desactive_hors_claude"] = await pg.locator("#btn-zip").is_disabled()
    await b.close()
    print(nom, res)
    print("  erreurs :", erreurs or "aucune")
    probleme = bool(erreurs) or res["feuilles"] != res["svg"] or res["svg_visibles"] != 1 or res["panneaux_visibles"] != ["p-3d"] or not res["zoom_actif"]
    probleme = probleme or any(res[k] != 0 for k in ("debord_plan", "debord_3d", "debord_estimation"))
    probleme = probleme or res["montant_affiche"] != res["estimation_produite"]      # l'onglet doit dire vrai
    defauts += probleme


async def main():
    async with async_playwright() as p:
        await essai(p, "bureau", 1200, 900, "light")
        await essai(p, "tel", 400, 850, "dark")


asyncio.run(main())
print("BILAN :", "à corriger" if defauts else "aucune anomalie")
sys.exit(1 if defauts else 0)
