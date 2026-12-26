"""Turns the two capture logs into data.js for reel.html (times relative to the start of each capture)."""
import json, sys
from PIL import Image
out={}
for key,d in (('LD','prises/ld'),('EM','prises/em')):
    L=json.load(open(f'{d}/log.json')); t0=L['events'][0]['t']
    frames=[]
    for f in L['frames']:
        im=Image.open(f"{d}/{f['f']}").convert('RGB'); w,h=im.size
        row=im.crop((120,3,w-120,5)).resize((1,1))
        frames.append({'t':round(f['t']-t0,4),'f':f"{d}/{f['f']}",'h':h//2,'sy':round(f.get('sy') or 0),'c':list(row.getpixel((0,0)))})
    ev=[]
    for e in L['events']:
        e=dict(e); e['t']=round(e['t']-t0,6)
        if 'tEnd' in e: e['tEnd']=round(e['tEnd']-t0,6)
        ev.append(e)
    if key=='EM' and not any(e['k']=='answerSeen' for e in ev):
        # l'instant où la réponse s'affiche : le plus gros changement d'image après l'envoi
        import numpy as np
        tr=next(e['t'] for e in ev if e['k']=='resized'); prev=None; best=(0,None)
        for f in frames:
            if f['t']<tr+0.5: continue
            a=np.asarray(Image.open(f['f']).convert('L').resize((78,142)),dtype=float)[48:118]  # zone du chat seulement (le haut du site client peut avoir un diaporama)
            if prev is not None:
                dd=float(np.abs(a-prev).mean())
                if dd>best[0]: best=(dd,f['t'])
            prev=a
        ev.append({'t':best[1],'k':'answerSeen'}); print('réponse du site client vue à',best[1],'s')
    out[key]={'frames':frames,'events':ev}
open('data.js','w').write(open('scroll.js').read()+'\nwindow.CAP='+json.dumps(out,ensure_ascii=False)+';')
for k in out: print(k,len(out[k]['frames']),'frames', out[k]['frames'][0]['c'], out[k]['frames'][-1]['c'])
