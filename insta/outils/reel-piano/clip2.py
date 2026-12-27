"""Accroche « le piano » v2 : le piano découpé (matte.py) tombe sur la voiture entière (src/voiture.png, retouche Nano Banana de la fin de la prise).
Ombre portée qui se resserre sur la voiture, reflet sombre sur le capot, coupe quand les pieds arrivent au toit."""
import cv2, subprocess, numpy as np, sys
from scipy.interpolate import PchipInterpolator as P
from scipy.ndimage import label
cap=cv2.VideoCapture('src/piano.mp4'); F=[cap.read()[1] for _ in range(90)]; Z=np.load('/tmp/matte.npz'); bg=Z['bg'].astype(np.float32)
W,H=1080,1920; car=cv2.resize(cv2.imread('src/voiture.png'),(W,H),interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
poly=(np.array([[300,792],[340,784],[450,777],[560,779],[620,795],[660,835],[690,885],[719,930],[719,1070],[560,1110],[500,1165],[440,1130],[330,1130],[60,1095],[22,1060],[25,985],[62,940],[90,905],[205,872],[250,830]],np.float32)*1.5).astype(np.int32)
hull=np.zeros((H,W),np.uint8); cv2.fillPoly(hull,[poly],1); hull=cv2.GaussianBlur(hull.astype(np.float32),(0,0),9)      # contour de la voiture, pour l'ombre
# dernières images : sous le clavier, seuls les pieds et les pédales sont gardés (les vitrines sombres derrière se confondent avec le piano)
G4={85:(84,88,[(93,148,168),(218,290,176),(358,412,189)]),86:(96,104,[(88,138,182),(220,290,190),(362,412,180),(384,412,206)]),
    87:(107,123,[(92,135,196),(222,292,206),(376,424,217)]),88:(123,146,[(92,136,212),(218,292,223),(376,432,234)])}
def gate(i):
    m=np.zeros((1280,720),np.uint8); l,r,B=G4[i]; X=lambda v:int(30+v/.75); Y=lambda v:int(600+v/.75)
    cv2.fillPoly(m,[np.array([[0,0],[719,0],[719,Y(r+18)],[X(430),Y(r)],[X(30),Y(l)],[0,Y(l)]])],1)
    for a,b,c in B: m[Y(l)-14:Y(c),X(a):X(b)]=1
    return cv2.GaussianBlur(m.astype(np.float32),(0,0),1)
def alpha(i):
    a=Z[f'a{i}'].astype(np.float32)/255; d=cv2.GaussianBlur(np.abs(F[i].astype(np.float32)-bg).max(2),(0,0),.8)
    ys=np.flatnonzero((a>.5).any(1)); xs=np.flatnonzero((a>.5).any(0)); y1=ys[-1]; mid=(ys[0]+3*y1)//4      # bas du piano : pieds et pédales repris sur la différence
    low=np.clip((d-20)/30,0,1); low[:mid]=0; low[y1+6:]=0; low[:,:xs[0]]=0; low[:,xs[-1]+1:]=0; low[905:]=0; low*=(F[i].max(2)<115)
    h=y1-ys[0]; lx=np.flatnonzero((a>.5)[int(y1-.13*h):y1].any(0)); low[int(y1-.30*h):,:max(0,lx[0]-6)]*=(i in G4); a=np.maximum(a,low)   # rien à gauche du pied gauche (lampadaire)
    if i>=80: u0,u1=int(y1-.42*h),y1-4; a[u0:u1,lx[0]:lx[-1]]=np.maximum(a[u0:u1,lx[0]:lx[-1]],(F[i][u0:u1,lx[0]:lx[-1]].max(2)<78).astype(np.float32))      # dessous du clavier
    b=cv2.morphologyEx((a>.45).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5))); lab,n=label(b); s=np.bincount(lab.ravel()); s[0]=0; keep=np.isin(lab,np.flatnonzero(s>max(60,.02*s.max())))
    inv,n=label(~(b.astype(bool)&keep)); s2=np.bincount(inv.ravel()); hole=np.isin(inv,np.flatnonzero(s2<900)); sky=F[i].max(2)>=(235 if i<80 else 190); sky[:0 if i<80 else int(y1-.27*h)]=False; hole&=~sky; hole|=(F[i].max(2)>120)&(cv2.morphologyEx((a>.45).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((25,25)))>0)&(np.arange(1280)[:,None]<y1-.27*h)&(np.arange(1280)[:,None]>y1-.52*h) if i>=80 else False
    if i in G4: g4=gate(i); a=a*g4; b=(b*(g4>.5)).astype(np.uint8); hole=hole&(g4>.5)
    a=np.maximum(a*cv2.dilate(keep.astype(np.uint8),np.ones((3,3))),(hole|((b>0)&keep&(a>.2))).astype(np.float32))
    a=cv2.erode(a,cv2.getStructuringElement(2,(3,3))); return cv2.GaussianBlur(a,(0,0),.7)
FPS=30; D=2.4; f2s=P([0,.9,1.7,D],[.50,2.00,3.05,3.67]); n=round(D*FPS); out=[]
geo={}
for i in sorted({int(round(float(f2s(k/FPS))*24)) for k in range(n)}):
    a=alpha(i); ys=np.flatnonzero((a>.5).any(1)); xs=np.flatnonzero((a>.5).any(0)); geo[i]=(a,ys[0],ys[-1],(xs[0]+xs[-1])/2)
ids=np.array(sorted(geo)); sm=lambda v: cv2.GaussianBlur(np.array(v,np.float32)[None],(0,0),1.6,borderType=cv2.BORDER_REPLICATE)[0]
CX=dict(zip(ids,sm([geo[i][3] for i in ids]))); BT=dict(zip(ids,sm([geo[i][2] for i in ids]))); HT=dict(zip(ids,sm([geo[i][2]-geo[i][1] for i in ids])))
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv',
 '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p','out/clip2.mp4'],stdin=subprocess.PIPE)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); rng=np.random.default_rng(2)
for k in range(n):
    t=k/FPS; p=t/D; i=int(round(float(f2s(t))*24)); a=geo[i][0]; f=F[i].astype(np.float32)
    fg=np.clip((f-(1-a[...,None])*bg)/np.maximum(a[...,None],.25),0,255); fg=np.where(a[...,None]>.92,f,fg)
    S=1.5*(1.0-.03*p)                                                   # échelle vers 1080
    # trajectoire : bas du piano de 330 px (haut de l'image) jusqu'au toit (1190), avec l'accélération de la prise
    b0,b1=BT[ids[0]],BT[ids[-1]]; e=(BT[i]-b0)/(b1-b0); by=330+(1205-330)*e; cx=560-22*e
    M=np.float32([[S,0,cx-S*CX[i]],[0,S,by-S*BT[i]]]); A=cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC); A=np.clip((cv2.GaussianBlur(A,(0,0),1.9)-.5)*1.9+.5,0,1)[...,None]; G=cv2.warpAffine(fg,M,(W,H),flags=cv2.INTER_CUBIC)
    # ombre : large et faible au début, serrée et dense à la fin, sur la voiture (et un peu la route)
    sw=620-230*e; sh=330-150*e; sh_=np.exp(-(((xx-(cx+40))/sw)**2+((yy-(1290+20*e))/sh)**2)*1.4)*(.06+.74*e**2); bgk=car*(1-(sh_*hull)[...,None])*(1-.05*e)
    o=bgk*(1-A)+np.clip(G*1.04+2,0,255)*A
    z=1.02+.05*p**2; amp=8*p**4; w=W/z; h=H/z; x=min(max(0,(W-w)*.5+amp*np.sin(t*61)),W-w); y=min(max(0,(H-h)*.55+amp*np.sin(t*53+1)),H-h)
    o=cv2.warpAffine(o.astype(np.float32),np.float32([[z,0,-x*z],[0,z,-y*z]]),(W,H),flags=cv2.INTER_CUBIC)
    o=o*1.18-cv2.GaussianBlur(o,(0,0),1.6)*.18+cv2.resize(rng.normal(0,2.2,(H//2,W//2)).astype(np.float32),(W,H))[...,None]      # même grain partout
    o=np.clip(o,0,255).astype(np.uint8); ff.stdin.write(o.tobytes()); out.append(o)
ff.stdin.close(); assert ff.wait()==0
sel=[0,14,28,40,50,58,65,71]; cv2.imwrite('/tmp/v2.jpg',np.hstack([cv2.resize(out[j],(250,444),interpolation=3) for j in sel])); cv2.imwrite('/tmp/v3.jpg',np.hstack([cv2.resize(out[j],(720,1280),interpolation=3) for j in (56,71)])); print('ok',n)
