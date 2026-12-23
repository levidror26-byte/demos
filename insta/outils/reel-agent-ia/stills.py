"""Images fixes de contrôle : python3 stills.py 1.5,4.2,...  (ou sans argument : une planche de tout le reel)."""
import os, asyncio, sys, pathlib
from playwright.async_api import async_playwright
HERE=pathlib.Path(__file__).resolve().parent
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        pg=await b.new_page(viewport={'width':1080,'height':1920})
        pg.on('console',lambda m: print('console:',m.text[:300]))
        pg.on('pageerror',lambda e: print('pageerror:',str(e)[:400]))
        await pg.goto((HERE/'reel.html').as_uri()+'?v='+os.environ.get('VOIX_NOM','punchy')); await pg.evaluate('window.ready')
        T=await pg.evaluate('window.T'); print(T); print('VOIX', await pg.evaluate('window.VOIX'))
        ts=[float(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else [i*T['total']/15 for i in range(16)]
        (HERE/'stills').mkdir(exist_ok=True)
        for t in ts:
            await pg.evaluate(f'render({t})')
            await pg.screenshot(path=str(HERE/'stills'/f'{t:06.2f}.jpg'),type='jpeg',quality=88)
        await b.close()
asyncio.run(main())
