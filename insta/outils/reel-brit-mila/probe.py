import asyncio, json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1920})
        msgs=[]; pg.on('pageerror', lambda e: msgs.append('ERR '+str(e)))
        await pg.goto('file:///tmp/brit3/reel.html'); await pg.evaluate('window.ready')
        ev=await pg.evaluate('window.EVENTS'); json.dump(ev,open('/tmp/brit3/events.json','w'))
        print(json.dumps(ev)[:600]); 
        print(await pg.evaluate('JSON.stringify(G.map(g=>[+g.t0.toFixed(2),+g.td.toFixed(2),Math.round(g.dd),Math.round(g.v0),+Math.min(g.stop,99).toFixed(2)]))'))
        print(await pg.evaluate('JSON.stringify([6,8,10,14,16,18,20,22,24,26,28,30].map(t=>Math.round(scrollAt(t))))'))
        print(await pg.evaluate('JSON.stringify(T, (k,v)=> typeof v==="function"?undefined:(typeof v==="number"?+v.toFixed(2):v))'))
        print(msgs); await b.close()
asyncio.run(main())
