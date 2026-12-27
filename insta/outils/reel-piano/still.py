import asyncio, sys, pathlib
from playwright.async_api import async_playwright
H=pathlib.Path(__file__).resolve().parent
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1920})
        await pg.goto((H/'fin.html').as_uri()); await pg.evaluate('window.ready')
        await pg.evaluate(f'render({sys.argv[1]})'); await pg.screenshot(path=sys.argv[2],type='jpeg',quality=88)
        await b.close()
asyncio.run(main())
