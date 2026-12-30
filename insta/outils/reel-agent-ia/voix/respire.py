"""Ajoute des respirations à la ponctuation d'une prise, sans la régénérer (0 crédit).
Usage : python3 respire.py resultat.json prise nouvelle   -> nouvelle.mp3 + /tmp/nouvelle.json (à donner à decoupe.py)
PAUSES : (mot avant, mot après, silence total voulu en s)."""
import json,sys,re,subprocess,pathlib,wave
import numpy as np
H=pathlib.Path(__file__).resolve().parent; res,a,b=sys.argv[1:4]
PAUSES=[('business','là',.46),('là','maintenant',.30),('site','lien',.34),('prix','ici',.60),('clic','ton',.38),('seul','et',.32),('site','la',.42),('plu','on',.62),('site','on',.60)]
d=json.load(open(res)); W=d['media'][0]['words']; n=lambda s:re.sub(r"[^\wàâçéèêëîïôûùüÿœ]","",s.lower())
T=[w for w in W if w.get('type','word')=='word' and n(w['text'])]
w=wave.open(str(H/f'{a}.wav')); sr=w.getframerate(); x=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768
def rms(i,l=.012): k=int(l*sr/2); return 20*np.log10(np.sqrt((x[max(0,i-k):i+k]**2).mean())+1e-6)
ins=[]; j=0
for p,q,tot in PAUSES:
    while not(n(T[j]['text'])==p and n(T[j+1]['text'])==q): j+=1
    t0,t1=T[j]['end']-.10,T[j+1]['start']+.10; g=np.arange(t0,t1,.004); v=np.array([rms(int(t*sr)) for t in g]); m=int(v.argmin()); c=g[m]
    l=r=m
    while l>0 and v[l-1]<-38:l-=1
    while r<len(v)-1 and v[r+1]<-38:r+=1
    deja=g[r]-g[l]; add=max(0,tot*.92-deja); ins.append((c,add)); print(f'{p}|{q}: {c:.2f}s niveau {v[m]:.0f} dB, silence {deja:.2f} -> +{add:.2f}'); j+=1
out=[];prev=0;f=int(.012*sr)
for c,add in ins:
    i=int(c*sr); s=x[prev:i].copy(); s[-f:]*=np.linspace(1,0,f)
    if prev: s[:f]*=np.linspace(0,1,f)
    out+=[s,np.zeros(int(add*sr))]; prev=i
s=x[prev:].copy(); s[:f]*=np.linspace(0,1,f); out.append(s); y=np.concatenate(out)
o=wave.open('/tmp/r.wav','wb'); o.setnchannels(1);o.setsampwidth(2);o.setframerate(sr);o.writeframes((y*32767).astype(np.int16).tobytes());o.close()
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/r.wav','-b:a','320k',str(H/f'{b}.mp3')],check=True)
sh=lambda t:t+sum(k for c,k in ins if t>=c-.03)
for q in W:
    e=q['end']; q['start']=sh(q['start']); q['end']=max(q['start']+.03,e+sum(k for c,k in ins if e>c+.12))
json.dump(d,open(f'/tmp/{b}.json','w'),ensure_ascii=False); print('durée',round(len(x)/sr,2),'->',round(len(y)/sr,2))
