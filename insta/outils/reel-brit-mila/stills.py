import asyncio, sys
from playwright.async_api import async_playwright
times=[float(x) for x in sys.argv[1:]]
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        pg=await b.new_page(viewport={'width':1080,'height':1920})
        msgs=[]
        pg.on('console', lambda m: msgs.append(m.text)); pg.on('pageerror', lambda e: msgs.append('ERR '+str(e)))
        await pg.goto('file:///tmp/brit3/reel.html')
        await pg.evaluate('window.ready')
        print(await pg.evaluate('JSON.stringify(window.LAYOUT)'))
        for t in times:
            await pg.evaluate(f'render({t})')
            await pg.screenshot(path=f'/tmp/brit3/still_{t:05.2f}.jpg', type='jpeg', quality=88)
        print(msgs)
        await b.close()
asyncio.run(main())
