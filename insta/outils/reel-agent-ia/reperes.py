"""Exporte les repères du montage pour le son : python3 reperes.py  ->  out/<voix>/reperes.json"""
import os, asyncio, json, pathlib
from playwright.async_api import async_playwright
HERE=pathlib.Path(__file__).resolve().parent; V=os.environ.get('VOIX_NOM','punchy')
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); pg=await b.new_page()
        await pg.goto((HERE/'reel.html').as_uri()+'?v='+V); await pg.evaluate('window.ready')
        r=await pg.evaluate('window.REPERES()'); await b.close()
    d=HERE/'out'/V; d.mkdir(parents=True,exist_ok=True); json.dump(r,open(d/'reperes.json','w'),ensure_ascii=False)
    print(V,'total',r['T']['total'],'s ·',len(r['taps']),'appuis ·',len(r['keys']),'touches · réponses à',[round(x,2) for x in r['answers']])
asyncio.run(main())
