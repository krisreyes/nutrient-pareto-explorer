from pathlib import Path
import os
from playwright.sync_api import sync_playwright
import json
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get("CHROMIUM_EXECUTABLE"),headless=True,args=["--no-sandbox"])
    page=browser.new_page(viewport={"width":1440,"height":900},device_scale_factor=1)
    errors=[]; requests=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("request",lambda r:requests.append(r.url))
    page.goto(Path("index.html").resolve().as_uri())
    page.wait_for_timeout(400)
    print(page.locator("#total").inner_text(),page.locator("#visibleCount").inner_text(),page.locator("#frontCount").inner_text())
    assert int(page.locator("#total").inner_text().replace(",",""))==7756
    stats=page.evaluate("({foods:foods.length,front:front.length,visible:displayPoints.length})")
    print(stats)
    # check mathematical frontier against direct dominance over the same dataset
    check=page.evaluate("filtered.every(d=>frontIds.has(d.id)===!filtered.some(a=>dominates(a,d)))")
    assert check
    page.screenshot(path="/tmp/nutrient-pareto-desktop.png",full_page=True)
    page.locator("#search").fill("chicken leg")
    page.wait_for_timeout(150)
    assert int(page.locator("#visibleCount").inner_text().replace(",",""))>0
    page.locator("#tabResults").click()
    page.locator("[data-food]").first.click()
    assert page.locator(".detail").count()==1
    page.locator("#tabResults").click()
    page.locator("[data-food]").nth(1).click(modifiers=["Control"])
    assert page.locator(".detail").count()==2
    page.locator("#tabDetails").click()
    ids=page.locator(".detail").evaluate_all("(e)=>e.map(x=>x.dataset.id)")
    # Ensure selection remains after rotation, pan, zoom, filter, axis changes
    bounds=page.locator("#canvas").bounding_box()
    page.mouse.move(bounds["x"]+bounds["width"]*.55,bounds["y"]+bounds["height"]*.45)
    page.mouse.down();page.mouse.move(bounds["x"]+bounds["width"]*.63,bounds["y"]+bounds["height"]*.52,steps=8);page.mouse.up()
    assert page.locator(".detail").count()==2
    page.mouse.wheel(0,-200)
    assert page.locator(".detail").count()==2
    page.locator("#ratio").select_option("mass")
    assert page.locator(".detail").count()==2
    page.locator("#frontOnly").check()
    assert page.locator(".detail").count()==2
    page.locator("#frontOnly").uncheck()
    page.locator("#search").fill("salmon")
    assert page.locator(".detail").count()==2
    assert page.locator(".badge.hidden").count()==2
    page.locator("[data-remove]").first.click()
    assert page.locator(".detail").count()==1
    page.locator("#clear").click()
    assert page.locator(".detail").count()==0
    page.locator("#reset").click()
    page.locator("#search").fill("cod, pacific")
    page.wait_for_timeout(100)
    # Click visible plotted data point using its actual projected coordinates.
    coords=page.evaluate("lastProjected.map(p=>({id:p.d.id,x:p.x,y:p.y})).filter(p=>p.x>10&&p.y>10&&p.x<W-10&&p.y<H-10)")
    assert coords
    page.locator("#canvas").click(position={"x":coords[0]["x"],"y":coords[0]["y"]})
    assert page.locator(".detail").count()==1
    page.screenshot(path="/tmp/nutrient-pareto-selection.png",full_page=True)
    # Mobile viewport and multi select control
    page.set_viewport_size({"width":390,"height":844})
    page.wait_for_timeout(200)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.screenshot(path="/tmp/nutrient-pareto-mobile.png",full_page=True)
    assert not errors, errors
    assert not [r for r in requests if r.startswith("http")],requests
    print("PASS: full dominance equivalence; search, selection, Ctrl multi-select, persistent details, deselect, filters, rotate, zoom, plot hit testing, mobile, zero runtime network requests.")
    browser.close()
