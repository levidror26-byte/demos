"""Capture les écrans de l'invitation concept (390 x 844, x3) dans captures/.
Usage : python3 capture.py            (tous les écrans)
Les vraies captures servent ensuite dans carrousel.html (jamais d'écran redessiné)."""
import pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "captures"
OUT.mkdir(exist_ok=True)
# nom du fichier : paramètres de l'adresse
ECRANS = {
    "accueil-fr": "s=accueil&lang=fr",
    "accueil-he": "s=accueil&lang=he",
    "accueil-he-touch": "s=accueil&lang=he&touch=335,82",
    "lieu": "s=lieu&lang=fr",
    "lieu-touch": "s=lieu&lang=fr&touch=184,476",
    "programme": "s=programme&lang=fr",
    "reponse": "s=reponse&lang=fr",
    "reponse-touch": "s=reponse&lang=fr&touch=262,246",
}
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 390, "height": 844}, device_scale_factor=3)
    for nom, params in ECRANS.items():
        pg.goto((HERE / "invitation.html").as_uri() + "?" + params)
        pg.wait_for_selector("body[data-pret='1']")
        pg.wait_for_timeout(150)
        pg.screenshot(path=str(OUT / f"{nom}.png"))
        print("ok", nom)
    b.close()
