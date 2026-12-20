# Original music-box lullaby, synthesized (no sample, no existing melody).
import numpy as np, wave
import json
EV=json.load(open('/tmp/brit3/events.json'))
SR=44100; DUR=EV['dur']; N=int(SR*DUR); out=np.zeros(N)
def note(freq, t, dur=1.6, vol=0.2, bell=True):
    n=int(SR*dur); i0=int(SR*t)
    if i0>=N: return
    x=np.arange(n)/SR
    env=np.exp(-x*(3.2 if bell else 1.2))*np.minimum(1,x/0.004)
    s=np.sin(2*np.pi*freq*x)+0.42*np.sin(2*np.pi*freq*2.0*x)*np.exp(-x*5)+0.18*np.sin(2*np.pi*freq*3.01*x)*np.exp(-x*8)+0.08*np.sin(2*np.pi*freq*5.4*x)*np.exp(-x*14)
    seg=(s*env*vol)[:N-i0]; out[i0:i0+len(seg)]+=seg
def pad(freqs, t, dur, vol=0.035):
    n=int(SR*dur); i0=int(SR*t); x=np.arange(n)/SR
    if i0>=N: return
    env=np.minimum(1,x/0.9)*np.minimum(1,(dur-x)/1.2)
    s=sum(np.sin(2*np.pi*f*x)+0.3*np.sin(2*np.pi*f*2*x) for f in freqs)/len(freqs)
    seg=(s*np.clip(env,0,1)*vol)[:N-i0]; out[i0:i0+len(seg)]+=seg
m=lambda k: 440*2**((k-69)/12)
BEAT=60/76   # 3/4 waltz feel
# bars (F major): chord roots + melody, 3 beats per bar
loop=[ ('F',[72,None,69],[77]), ('F',[72,74,None],[]), ('Bb',[70,None,74],[]), ('F',[72,None,None],[81]),
       ('Dm',[74,77,None],[]), ('Bb',[74,None,70],[]), ('C',[72,None,67],[79]), ('F',[69,None,None],[]),
       ('Dm',[77,None,74],[]), ('Bb',[70,74,77],[]), ('F',[81,None,77],[84]), ('C',[76,None,72],[]) ]
nb=int((EV['end']+0.55-0.25)/(BEAT*3))          # bars before the end card
bars=[loop[i%len(loop)] for i in range(nb-1)]+[('C',[76,None,72],[]),('F',[77,None,None],[84]),('F',[None,None,None],[])]
ch={'F':[53,57,60],'Bb':[46,53,58],'Dm':[50,57,62],'C':[48,55,60]}
t=0.25
for b,(c,mel,hi) in enumerate(bars):
    r=ch[c]
    pad([m(r[0]),m(r[1]),m(r[2])], t, BEAT*3+0.6)
    note(m(r[0]), t, 2.2, 0.11, bell=False)
    note(m(r[1]+12), t+BEAT, 1.2, 0.05); note(m(r[2]+12), t+2*BEAT, 1.2, 0.05)
    for i,k in enumerate(mel):
        if k: note(m(k+12), t+i*BEAT, 1.8, 0.17)
    for k in hi: note(m(k+12), t+0.5*BEAT, 1.4, 0.05)
    t+=BEAT*3
# soft chimes on the visit's moments (reveals, confirmation)
for i,(tt,k) in enumerate(zip(EV['dayOn'],[77,79,81,82,84,86,88,89])):
    note(m(k+12), tt, 1.2, 0.055 if i<7 else 0.09)
for tt,ks in [(EV['tap']+0.1,[84,89]),(EV['pTap']+0.22,[91,86]),(EV['send']+0.4,[84,89,93,96]),(EV['lang']+0.18,[89,93])]:
    for j,k in enumerate(ks): note(m(k+12), tt+j*0.09, 1.6, 0.07)
# gentle room
d=int(SR*0.19); e=np.copy(out)
for g,dl in [(0.28,d),(0.16,int(d*1.9)),(0.09,int(d*3.1))]: e[dl:]+=out[:-dl]*g
out=e
fo=int(SR*1.6); out[-fo:]*=np.linspace(1,0,fo)**1.5; out[:int(SR*0.05)]*=np.linspace(0,1,int(SR*0.05))
out=out/np.max(np.abs(out))*0.8
st=np.stack([out, np.roll(out,int(SR*0.011))*0.96],1)
w=wave.open('/tmp/brit3/out/music.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype('<i2').tobytes()); w.close()
print('music ok', t)
