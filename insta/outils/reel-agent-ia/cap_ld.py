"""Films the real demo https://madebyld.studio/agents-ia like a thumb would use it. Real time, nothing mocked."""
import asyncio, time, random, json, sys
from playwright.async_api import async_playwright
from commun import *
from rec import *
OUT=sys.argv[1] if len(sys.argv)>1 else 'prises/ld'
Q="Une coupe jeudi matin ?"
SPEED=1.15   # the edit plays this take at 1.15x: scrolls are stepped on the edit's frames
rnd=random.Random(27)
jit=lambda a,b: a+(b-a)*rnd.random()
async def main():
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        ctx=await new_ctx2(b, h=712)
        pg=await ctx.new_page()
        await pg.goto('https://madebyld.studio/agents-ia',wait_until='networkidle',timeout=60000)
        await pg.wait_for_timeout(1500)
        await pg.get_by_role('button',name='REFUSER').evaluate('e=>e.click()')
        await pg.evaluate(RUN_JS)
        # where the site's own "Essayer la démo" link scrolls to (measured once, then back to the top)
        await pg.get_by_role('link',name='ESSAYER LA DÉMO').evaluate('e=>e.click()')
        await pg.wait_for_timeout(1600); anchor=await pg.evaluate('scrollY')
        await pg.evaluate("scrollTo({top:0,behavior:'instant'})")
        await pg.wait_for_timeout(5200)       # let the hero phone play its little conversation
        r=Rec(ctx,pg,OUT); await r.start()
        sleep=asyncio.sleep
        async def rect(loc):
            return await loc.evaluate('e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.width,r.height]}')
        async def tap(loc, fx=0.5, fy=0.5, hold=None, act='click', name=''):
            x,y,w,h=await rect(loc); hold=hold or jit(0.09,0.14)
            r.ev('tap', x=x+w*fx+jit(-3,3), y=y+h*fy+jit(-2,3), dur=hold, name=name)
            await sleep(hold)
            if act=='click': await loc.evaluate('e=>e.click()')
            elif act=='focus': await loc.evaluate('e=>e.focus()')
            return (x,y,w,h)
        def run(s): asyncio.ensure_future(pg.evaluate('s=>window.__run(s)', s))
        async def flick(F, td=None, frac=None, x0=None, y0=None):
            td=td or jit(0.21,0.28); frac=frac or jit(0.38,0.46)
            run({'kind':'flick','F':F,'td':td,'frac':frac,'x0':x0 or jit(236,300),'y0':y0 or (jit(470,560) if F>0 else jit(200,280)),'arc':jit(8,20)})
        async def catch():
            await pg.evaluate('window.__stop=true'); await sleep(0.05)
        top=lambda loc: loc.evaluate('e=>e.getBoundingClientRect().top+scrollY')

        T0=time.time(); await pg.evaluate(f'__Q.T0={T0!r}; __Q.q={SPEED}/30')
        r.ev('mark', name='start', t=T0); await sleep(0.85)
        # 1. the hero button: the site scrolls to the demo (same move, replayed frame by frame)
        await tap(pg.get_by_role('link',name='ESSAYER LA DÉMO'), 0.55, 0.55, act='none', name='essayer')
        run({'kind':'anchor','D':anchor,'dur':0.78})
        own=pg.get_by_role('button',name='Essayez avec votre commerce')
        await sleep(1.45)
        # 2. open "Essayez avec votre commerce"
        await tap(own, 0.62, 0.5, name='own'); await sleep(0.5)
        sel=pg.locator('select')
        await flick((await top(sel))-232-(await pg.evaluate('scrollY')), td=0.23)
        await sleep(0.92); await catch()
        # 3. the activity (native select: the iOS menu is drawn over it in the edit)
        x,y,w,h=await rect(sel)
        opts=await sel.evaluate('s=>[...s.options].map(o=>o.text)')
        r.ev('tap', x=x+w*0.6, y=y+h*0.5, dur=0.11, name='select'); await sleep(0.11)
        r.ev('selopen', rect=[x,y,w,h], opts=opts, cur=0)
        await sleep(0.72)
        r.ev('seltap', idx=1, dur=0.12); await sleep(0.12)
        await sel.select_option(label='Institut / salon'); r.ev('selclose', idx=1)
        await sleep(0.5)
        # 4. "Remplir un exemple"
        await tap(pg.get_by_role('button',name='Remplir un exemple'), 0.5, 0.55, name='exemple')
        await sleep(0.8)
        # 5. down to the button, create the agent
        cb=pg.get_by_role('button',name='CRÉER MON AGENT')
        await flick((await top(cb))-452-(await pg.evaluate('scrollY')), td=0.24)
        await sleep(1.0); await catch()
        await tap(cb, 0.55, 0.5, name='creer')
        await sleep(0.5)
        inp=pg.locator('input[placeholder^="Écrivez comme"]')
        label=pg.locator('p', has_text='Écrivez comme un client').first
        F=(await top(label))-84-(await pg.evaluate('scrollY'))
        r.ev('mark', name='created', sy=await pg.evaluate('scrollY'), F=F, inpTop=(await rect(inp))[1])
        if abs(F)>24:
            await flick(F, td=0.26, frac=0.6 if abs(F)<140 else None); await sleep(0.95); await catch()
        else: await sleep(0.4)
        # 6. the question: tap the field, the keyboard comes up and the page follows (as iOS does)
        x,y,w,h=await tap(inp, 0.4, 0.5, act='focus', name='field')
        r.ev('kbup')
        sy0=await pg.evaluate('scrollY'); target=sy0+(y+h)-(528-20)
        if target>sy0: run({'kind':'focus','D':target-sy0,'dur':0.34})
        await sleep(0.55)
        mode='abc'
        for i,ch in enumerate(Q):
            need='num' if ch in '?,.!0123456789' else 'abc'
            if need!=mode and ch!=' ':
                r.ev('kbmode', mode=need, dur=0.09); mode=need; await sleep(jit(0.19,0.25))
            r.ev('key', ch=ch, dur=jit(0.07,0.1))
            await pg.keyboard.type(ch)
            if ch==' ' and mode=='num': mode='abc'; r.ev('kbmode', mode='abc', dur=0, auto=True)
            nxt=Q[i+1] if i+1<len(Q) else ''
            gap=jit(0.075,0.125)
            if ch==' ': gap+=jit(0.02,0.07)
            if nxt==' ': gap-=0.012
            if rnd.random()<0.11: gap+=jit(0.07,0.16)   # a small hesitation
            await sleep(gap)
        await sleep(0.22)
        # 7. send (a real tap on the button takes the focus away: the keyboard goes down)
        box="""()=>{const i=document.querySelector('input[placeholder^="Écrivez comme"]'); let p=i; for(let k=0;k<4;k++)p=p.parentElement; return p.innerText}"""
        before=await pg.evaluate(box)
        await tap(pg.get_by_role('button',name='Envoyer'), 0.5, 0.5, name='send')
        r.ev('sent'); t0=time.time()
        await pg.evaluate('document.activeElement && document.activeElement.blur()'); r.ev('kbdown')
        await sleep(0.42)
        if target>sy0: await flick(-(target-sy0)-6, td=0.24, frac=0.62)
        ans=None
        while time.time()-t0<20:
            await sleep(0.04)
            s=await pg.evaluate(box)
            if len(s)>len(before)+len(Q)+25: ans=s; break
        r.ev('answer', wait=time.time()-t0, sy=await pg.evaluate('scrollY'))
        await sleep(3.0)
        r.ev('mark', name='end')
        for s in await pg.evaluate('__Q.log'):
            s['tEnd']=s.get('tEnd',s['t'])+T0; s['t']+=T0; r.ev('scroll', **s)
        await r.stop()
        txt=await pg.evaluate(box)
        open(f'{OUT}/chat.txt','w').write(txt)
        print(txt); print('frames',len(r.frames),'dur',r.frames[-1]['t']-r.frames[0]['t'])
        for e in r.events:
            if e['k']!='key': print(round(e['t']-T0,2), e['k'], {k:(round(v,2) if isinstance(v,float) else v) for k,v in e.items() if k not in('t','k','opts')})
        await b.close()
asyncio.run(main())
