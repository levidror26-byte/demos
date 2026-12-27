"""Planche de relecture de l'hébreu écrit par l'atelier (à montrer à Levi avec l'aperçu final).
Usage : python3 heproof.py sortie.jpg   (après capture.py)"""
import sys, pathlib
from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve().parent
LIGNES = [  # (hébreu, sens en français, visible dans le carrousel ?)
    ("עברית", "bouton de langue (déjà validé sur le reel du 24.12)", True),
    ("אנחנו מתחתנים", "« On se marie »", True),
    ("יעל & אדם", "Yaël & Adam", True),
    ("יום חמישי · 24 · יוני 2027", "Jeudi 24 juin 2027", False),
    ("י״ט בסיוון תשפ״ז", "19 Sivan 5787", False),
    ("אחוזת הזיתים", "Domaine des Oliviers (lieu inventé)", False),
    ("זכרון יעקב · קבלת פנים ב־18:30", "Zikhron Yaakov · Accueil à 18h30", False),
    ("אישור הגעה", "bouton « Je confirme ma venue »", False),
    ("מקום, לוח זמנים ואישור הגעה בהמשך", "« Lieu, programme et réponse plus bas »", False),
]
rows = "".join(f'<tr class="{"v" if v else "c"}"><td class="he">{h}</td><td>{f}</td><td>{"visible (image 5)" if v else "caché par le cadrage"}</td></tr>' for h, f, v in LIGNES)
html = f"""<!doctype html><meta charset="utf-8"><style>
@font-face{{font-family:"DM Sans";font-weight:400;src:url({(HERE/'fonts/dm-sans-latin-400-normal.woff2').as_uri()})}}
@font-face{{font-family:"DM Sans";font-weight:600;src:url({(HERE/'fonts/dm-sans-latin-600-normal.woff2').as_uri()})}}
@font-face{{font-family:"AssistantHe";font-weight:600;src:url({(HERE/'fonts/assistant-hebrew-600-normal.woff2').as_uri()})}}
body{{margin:0;width:1800px;height:1300px;background:#F3EFE5;font-family:"DM Sans",sans-serif;color:#1D3C2C;position:relative}}
h1{{position:absolute;left:60px;top:40px;font-size:40px;font-weight:600;margin:0}}
p{{position:absolute;left:60px;top:100px;font-size:24px;margin:0;color:#6d6b5e}}
img{{position:absolute;left:60px;top:170px;width:500px;border-radius:44px;border:8px solid #2a2c2a}}
table{{position:absolute;left:620px;top:170px;width:1120px;border-collapse:collapse;font-size:25px}}
td{{padding:22px 16px;border-bottom:1px solid #d9d2c0;vertical-align:middle}}
td.he{{font-family:"AssistantHe",sans-serif;font-weight:600;font-size:40px;direction:rtl;text-align:right;white-space:nowrap}}
tr.c{{color:#8a8778}} tr.v td:last-child{{color:#A08043;font-weight:600}}
</style><h1>Hébreu à relire — carrousel invitations du 29.12</h1>
<p>Écrit par l'atelier. Seules les 3 premières lignes se voient dans le carrousel (image 5) ; les autres sont dans l'écran mais coupées par le cadrage.</p>
<img src="{(HERE/'captures/accueil-he.png').as_uri()}"><table>{rows}</table>"""
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1800, "height": 1300})
    f = HERE / "captures" / "_heproof.html"; f.write_text(html, encoding="utf-8")
    pg.goto(f.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
    pg.screenshot(path=sys.argv[1], type="jpeg", quality=92); b.close()
print("ok", sys.argv[1])
