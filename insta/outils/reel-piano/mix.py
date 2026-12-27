"""Son : le vrai souffle de la prise qui monte + grave, coupure nette avant le choc, coup du reel de l'œuf sur chaque mot et le logo,
et un accord de piano écrasé quand le mini piano tombe sur « beautiful. ». python3 mix.py CUT TOTAL"""
import sys, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
CUT,TOTAL=float(sys.argv[1]),float(sys.argv[2]); SR=48000; N=int(SR*TOTAL); L=np.zeros(N); rng=np.random.default_rng(5)
ld=lambda n: wavfile.read(f'sfx/{n}.wav')[1].astype(float)/32768
def put(s,t,g=1.0): i=int(t*SR); s=s[:max(0,N-i)]*g; L[i:i+len(s)]+=s
def fade(s,a=.01,b=.03): s=s.copy(); i,j=int(a*SR),int(b*SR); s[:i]*=np.linspace(0,1,i); s[-j:]*=np.linspace(1,0,j); return s
bp=lambda s,a,b: sosfilt(butter(2,[a,b],'bp',fs=SR,output='sos'),s)
n=int(CUT*SR); p=np.arange(n)/n; v=ld('piano')[int((3.67-CUT)*SR):][:n]; env=np.sqrt(np.convolve(v**2,np.ones(9601)/9601,'same'))+1e-4; v=v/env*(.22+.78*p**1.4); v/=np.abs(v).max()   # souffle présent dès la 1re image
no=rng.standard_normal(n); q=.38+.62*p; air=sum(bp(no,f,f*2)*np.exp(-((q-c)/.22)**2) for f,c in ((300,.25),(700,.5),(1500,.75),(3200,1.0)))*q**1.6; air/=np.abs(air).max()
sub=np.sin(2*np.pi*np.cumsum(38+70*p**2)/SR)*p**2.2
put(fade(v*.42+air*.34+sub*.30,.02,.004),0,.72)
e=ld('oeuf'); w=e[int(4.05*SR):int(4.85*SR)]; i0=np.nonzero(np.abs(w)>.08)[0][0]; hit=fade(w[max(0,i0-24):i0+int(.72*SR)],.0002,.03); hit/=np.abs(hit).max()
for h,g in zip([0,.85,1.7,2.55,3.4,5.15],[1,.95,.95,.95,.95,.85]): put(hit,CUT+h,g*.89)
u=np.arange(int(.58*SR))/SR; ch=np.zeros_like(u)
for f0 in (65.4,69.3,98,103.8,146.8,155.6,233,247):          # touches écrasées : notes voisines, un peu fausses
    f0*=1+rng.normal(0,.002)
    for k in range(1,9): ch+=np.sin(2*np.pi*f0*k*np.sqrt(1+.0004*k*k)*u+rng.uniform(0,6))*np.exp(-u*(2.2+k*1.1))/k**1.15
ch=ch/np.abs(ch).max()+.5*np.sin(2*np.pi*(95*u-60*u*u))*np.exp(-u*26); put(fade(ch,.002,.12),CUT+1.7+.24,.46)
L=np.clip(L,-.97,.97); wavfile.write('out/son.wav',SR,(np.stack([L,L],1)*32767).astype(np.int16))
