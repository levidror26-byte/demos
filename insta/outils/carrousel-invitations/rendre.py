"""Rend les 7 images du carrousel (1080 x 1350, jpg).
Usage : python3 rendre.py <dossier de sortie> [préfixe] [guide]
Avant : python3 capture.py (vraies captures de l'invitation)."""
import sys, pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
prefixe = sys.argv[2] if len(sys.argv) > 2 else "2026-12-29-carrousel-invitations"
guide = "&guide=1" if len(sys.argv) > 3 else ""
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
    for n in range(1, 8):
        pg.goto((HERE / "carrousel.html").as_uri() + f"?n={n}{guide}")
        pg.wait_for_selector("body[data-pret='1']")
        pg.wait_for_timeout(250)
        f = out / f"{prefixe}-{n:02d}.jpg"
        pg.screenshot(path=str(f), type="jpeg", quality=93)
        print("ok", f.name)
    b.close()
