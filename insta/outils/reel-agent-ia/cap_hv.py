"""Films the real assistant on Haim Vico's live site (haimvicotransport.com). One question, the real answer, nothing mocked.
Le passage « chez un vrai client » du reel : depuis le 26.12 c'est le site de Haim Vico (avant : L'Émeraude, voir cap_em.py)."""
import asyncio, time, random, json, sys
from playwright.async_api import async_playwright
from commun import *
from rec import *
OUT=sys.argv[1] if len(sys.argv)>1 else 'prises/em'
Q="Bonjour, vous faites les transferts aéroport ?"
rnd=random.Random(5)
jit=lambda a,b: a+(b-a)*rnd.random()
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        ctx=await new_ctx2(b, h=712)
        pg=await ctx.new_page()
        posts=[]
        pg.on('response',lambda r: posts.append((round(time.time(),2),r.status,r.url[:90])) if r.request.method=='POST' and 'haimvicotransport.com' in r.url else None)
        await pg.goto('https://haimvicotransport.com/',wait_until='domcontentloaded',timeout=60000)
        await pg.wait_for_timeout(5000)
        await pg.locator('button').filter(has_text=__import__('re').compile('n[ée]cessaires',__import__('re').I)).first.evaluate('e=>e.click()')
        await pg.wait_for_timeout(700)
        print(await pg.evaluate('''()=>{const e=document.querySelector('[aria-label="Ouvrir l\\'assistant"]'); if(!e) return 'absent'; e.click(); return 'chat opened by script'}'''))
        await pg.wait_for_timeout(900)
        inp=pg.locator('input[placeholder="Votre message"]')
        await inp.evaluate('e=>e.focus()')
        await pg.set_viewport_size({'width':780,'height':528*2})     # the keyboard is up
        await pg.wait_for_timeout(500)
        await pg.keyboard.type(Q, delay=30)
        await pg.wait_for_timeout(600)
        sleep=asyncio.sleep
        async def rect(loc): return await loc.evaluate('e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.width,r.height]}')
        r=Rec(ctx,pg,OUT); await r.start()
        await pg.evaluate("document.body.style.outline='0px solid transparent'")   # forces a first frame
        r.ev('mark', name='start'); await sleep(0.2)
        await inp.evaluate("e=>{e.setSelectionRange(e.value.length,e.value.length)}")
        await sleep(1.0)
        panel='''()=>{const i=document.querySelector('input[placeholder="Votre message"]'); return i.closest('[role=dialog]').innerText}'''
        before=await pg.evaluate(panel)
        send=pg.get_by_role('button',name='Envoyer')
        x,y,w,h=await rect(send); hold=0.11
        r.ev('tap', x=x+w*0.5+jit(-3,3), y=y+h*0.5+jit(-2,3), dur=hold, name='send'); await sleep(hold)
        await send.evaluate('e=>e.click()'); r.ev('sent'); t0=time.time()
        await sleep(0.1)
        await pg.evaluate('document.activeElement && document.activeElement.blur()'); r.ev('kbdown')
        await sleep(0.16)
        await pg.set_viewport_size({'width':780,'height':712*2}); r.ev('resized')
        ans=None; last=before
        while time.time()-t0<30:
            await sleep(0.05)
            s=await pg.evaluate(panel)
            if s!=last:
                r.ev('change', n=len(s)); last=s
            if len(s)>len(before)+len(Q)+30: ans=s; break
        r.ev('answer', wait=time.time()-t0)
        await sleep(4.5)
        r.ev('mark', name='end')
        info=await pg.evaluate('''()=>{const i=document.querySelector('input[placeholder="Votre message"]'); const p=i.closest('[role=dialog]'); const sc=[...p.querySelectorAll('*')].find(e=>e.scrollHeight>e.clientHeight+10&&getComputedStyle(e).overflowY!='visible'); if(!sc) return 'pas de défilement'; const r=sc.getBoundingClientRect(); return {top:r.top,h:r.height,sh:sc.scrollHeight,st:sc.scrollTop, cls:sc.className}}''')
        print(info)
        await r.stop()
        txt=await pg.evaluate(panel)
        open(f'{OUT}/chat.txt','w').write(txt)
        print(txt[-1500:]); print('frames',len(r.frames),'dur',r.frames[-1]['t']-r.frames[0]['t'])
        for e in r.events: print(round(e['t']-r.events[0]['t'],2), e['k'], {k:v for k,v in e.items() if k not in('t','k')})
        print(posts)
        await pg.screenshot(path=f'{OUT}/final.png')
        await b.close()
asyncio.run(main())
