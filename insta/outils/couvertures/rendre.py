"""Rend une couverture 1080 x 1920 en jpg.
Usage : python3 rendre.py verte.html sortie.jpg ["l1=Invitation&l2=Brit Mila&sub=..."] [guide]
"""
import sys, pathlib, urllib.parse
from playwright.sync_api import sync_playwright

page_html, sortie = sys.argv[1], sys.argv[2]
params = dict(urllib.parse.parse_qsl(sys.argv[3])) if len(sys.argv) > 3 and sys.argv[3] else {}
if len(sys.argv) > 4:
    params["guide"] = "1"
url = pathlib.Path(page_html).resolve().as_uri()
if params:
    url += "?" + urllib.parse.urlencode(params)
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    pg.goto(url)
    pg.wait_for_selector("body[data-pret='1']")
    pg.wait_for_timeout(300)
    if sortie.lower().endswith(".png"):
        pg.screenshot(path=sortie)
    else:
        pg.screenshot(path=sortie, type="jpeg", quality=95)
    b.close()
print("ok", sortie)
