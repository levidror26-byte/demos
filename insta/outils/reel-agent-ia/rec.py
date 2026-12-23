import asyncio, base64, json, os, time, pathlib
SCROLL_JS = (pathlib.Path(__file__).resolve().parent/'scroll.js').read_text()
RUN_JS = "(() => {" + SCROLL_JS + r"""
window.__Q = { T0: 0, q: 1, log: [] };
window.__tau = () => Date.now() / 1000 - __Q.T0;
window.__run = (s) => new Promise((res) => {
  const q = __Q.q, j0 = Math.ceil(__tau() / q), y0 = window.scrollY, dur = scrollDur(s);
  s.t = j0 * q; s.sy0 = y0; __Q.log.push(s); window.__stop = false;
  function step() {
    const j = Math.floor(__tau() / q + 1e-6), tt = Math.max(0, j * q - s.t);
    window.scrollTo({ top: Math.round(y0 + scrollOff(s, Math.min(tt, dur))), behavior: 'instant' });
    if (tt < dur && !window.__stop) requestAnimationFrame(step); else { s.tEnd = j * q; s.syEnd = window.scrollY; window.__stop = false; res(); }
  }
  requestAnimationFrame(step);
});
})()"""
class Rec:
    def __init__(self, ctx, pg, outdir):
        self.ctx, self.pg, self.dir = ctx, pg, outdir
        os.makedirs(outdir, exist_ok=True)
        self.frames=[]; self.events=[]; self.n=0
    async def start(self, quality=93):
        self.cdp = await self.ctx.new_cdp_session(self.pg)
        self.cdp.on('Page.screencastFrame', lambda p: asyncio.ensure_future(self._frame(p)))
        await self.cdp.send('Page.startScreencast', {'format':'jpeg','quality':quality,'everyNthFrame':1})
    async def _frame(self, p):
        ts=p['metadata']['timestamp']; name=f'{self.n:05d}.jpg'; self.n+=1
        open(os.path.join(self.dir,name),'wb').write(base64.b64decode(p['data']))
        self.frames.append({'t':ts,'f':name,'sy':p['metadata'].get('scrollOffsetY',0),'h':p['metadata'].get('deviceHeight')})
        try: await self.cdp.send('Page.screencastFrameAck', {'sessionId':p['sessionId']})
        except Exception: pass
    def ev(self, _k, **kw):
        e={'t':kw.pop('t',None) or time.time(),'k':_k,**kw}; self.events.append(e); return e
    async def stop(self):
        try: await self.cdp.send('Page.stopScreencast')
        except Exception: pass
        await asyncio.sleep(0.3)
        self.events.sort(key=lambda e:e['t'])
        json.dump({'frames':self.frames,'events':self.events}, open(os.path.join(self.dir,'log.json'),'w'), ensure_ascii=False, indent=0)
