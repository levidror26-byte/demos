"""Sort le téléphone seul (png transparent) à l'instant t du reel, pour la couverture : python3 phone_png.py 18.6 sortie.png"""
import os, asyncio, sys, pathlib
from playwright.async_api import async_playwright
HERE=pathlib.Path(__file__).resolve().parent
t=float(sys.argv[1]); out=sys.argv[2]
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        pg=await b.new_page(viewport={'width':1080,'height':1920})
        await pg.goto((HERE/'reel.html').as_uri()+'?v='+os.environ.get('VOIX_NOM','punchy')); await pg.evaluate('window.ready')
        await pg.evaluate(f'render({t})')
        await pg.evaluate("""()=>{for(const id of ['hook','card','outro','end'])document.getElementById(id).style.display='none';
          const d=document.getElementById('day');d.style.background='transparent';d.style.clipPath='none';
          document.documentElement.style.background='transparent';document.body.style.background='transparent';
          const p=document.getElementById('phone');p.style.transform='none';p.style.boxShadow='0 0 0 2px #53564f inset,0 0 0 3px #1b1c1a';
          document.getElementById('touch').style.opacity=0}""")
        await pg.locator('#phone').screenshot(path=out, omit_background=True)
        await b.close()
asyncio.run(main())
