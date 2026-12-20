import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1920})
        await pg.goto('file:///tmp/brit3/reel.html'); await pg.evaluate('window.ready')
        await pg.evaluate('render(T.lang+1.0)')
        H=await pg.evaluate('page.offsetHeight'); print(H)
        ys=[0, 700, 1230, 1640, 2150, 2760]
        for i,y in enumerate(ys):
            await pg.evaluate(f'page.style.transform="translateY(-{y}px)"; document.getElementById("touch").style.opacity=0; document.getElementById("confetti").style.display="none"')
            await pg.screenshot(path=f'/tmp/brit3/he_{i}.png', clip={'x':154,'y':120,'width':771,'height':1634})
        await b.close()
asyncio.run(main())
