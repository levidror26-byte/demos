"""Découpe une prise de voix ElevenLabs phrase par phrase.
Usage : python3 decoupe.py resultat.json nom   (resultat.json = réponse de l'outil, avec le minutage mot par mot)
Écrit nom.mp3 (la prise), nom.wav, et nom.js : pour chaque phrase, son début et sa fin dans la prise (repérés dans les
silences), et l'instant du mot « Ici » dans la phrase de l'exemple."""
import json, sys, subprocess, wave, pathlib, urllib.request, re
import numpy as np
HERE=pathlib.Path(__file__).resolve().parent
res, name = sys.argv[1], sys.argv[2]
LIGNES=[l for l in (HERE/'texte.txt').read_text().split('\n---\n')[1].strip().split('\n') if l.strip()]
d=json.load(open(res)); m=d['media'][0]
assert d.get('all_completed'), 'prise pas finie'
mp3=HERE/f'{name}.mp3'
if not mp3.exists():
    subprocess.run(['curl','-s','-m','90','-o',str(mp3),m['url']],check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(mp3),'-ac','1','-ar','44100',str(HERE/f'{name}.wav')],check=True)
w=wave.open(str(HERE/f'{name}.wav')); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768
W=int(sr*0.01); n=len(x)//W; db=20*np.log10(np.sqrt((x[:n*W].reshape(n,W)**2).mean(1))+1e-6)
words=[q for q in m['words'] if q.get('type','word')=='word']
norm=lambda s: re.sub(r"[^\wàâçéèêëîïôûùüÿœ']","",s.lower())
toks=[q for q in words if norm(q['text'])]
segs={}; i=0; ici=None; mots={}
for k,l in enumerate(LIGNES):
    lw=[t for t in (norm(t) for t in l.split()) if t]
    grp=toks[i:i+len(lw)]
    assert [norm(g['text']) for g in grp]==lw, (lw,[g['text'] for g in grp])
    i+=len(lw); segs[f's{k+1}']=[grp[0]['start'],grp[-1]['end']]; mots[f's{k+1}']=[[norm(g['text']),g['start']] for g in grp]
    for g in grp:
        if norm(g['text'])=='ici': ici=g['start']
assert i==len(toks)
keys=list(segs); out={}
def quiet(a,b):   # l'endroit le plus calme entre deux phrases
    i0=max(0,int((a-0.12)/0.01)); i1=min(n,int((b+0.12)/0.01)); j=i0+int(db[i0:i1].argmin()); return j*0.01, db[j]
cuts=[0.0]
for a,b in zip(keys,keys[1:]):
    c,v=quiet(segs[a][1],segs[b][0]); cuts.append(c); print(f'{a}|{b}: coupe à {c:.2f} s, niveau {v:.0f} dB')
cuts.append(len(x)/sr)
for k,(a,b) in zip(keys,zip(cuts,cuts[1:])):
    i0=int(a/0.01); i1=int(b/0.01)
    while i0<i1 and db[i0]<-42: i0+=1          # on retire le silence au début et à la fin
    while i1>i0 and db[i1-1]<-42: i1-=1
    out[k]=[round(max(a,i0*0.01-0.02),3), round(min(b,i1*0.01+0.06),3)]
ici_off=round(ici-out['s4'][0],3)
mots={k:[[w,round(t-out[k][0],3)] for w,t in v] for k,v in mots.items()}   # début de chaque mot dans sa phrase
(HERE/f'{name}.js').write_text('window.VOICE='+json.dumps({'name':name,'voice':m['voice']['name'],'seg':out,'ici':ici_off,'mots':mots},ensure_ascii=False)+';')
print(name, m['voice']['name'], 'durée', round(len(x)/sr,2), 's'); print({k:round(b-a,2) for k,(a,b) in out.items()}, 'ici', ici_off)
