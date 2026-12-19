import asyncio, sys
from playwright.async_api import async_playwright
TS=[float(x) for x in sys.argv[1:]]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=['--allow-file-access-from-files'])
        pg=await b.new_page(viewport={'width':1080,'height':1920})
        errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
        await pg.goto('file:///tmp/reel/reel.html'); await pg.evaluate('window.ready')
        for t in TS:
            await pg.evaluate(f'render({t})')
            await pg.screenshot(path=f'/tmp/reel/still_{t:05.2f}.jpg',type='jpeg',quality=80)
        print('errs',errs, await pg.evaluate("[document.fonts.check('600 50px \"Cormorant Garamond\"'),document.fonts.check('500 20px \"DM Sans\"')]"))
        await b.close()
asyncio.run(main())
