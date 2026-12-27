"""Accroche « le piano » (prise Gemini/Veo de Levi, src/piano.mp4) : plan fixe unique, 0,50 -> 3,67 s, coupe juste avant l'impact.
Le trépied dessiné par l'IA est effacé (masque fixe, remplissage ligne par ligne depuis le capot). Écrit aussi piano.png (découpe pour la fin)."""
import cv2, subprocess, numpy as np
from scipy.interpolate import PchipInterpolator as P
from scipy.ndimage import label
cap=cv2.VideoCapture('src/piano.mp4'); sf=cap.get(5); F=[]
for _ in range(90): F.append(cap.read()[1])
# masque du trépied : sombre et peu coloré dans la zone centrale, sur plusieurs images (il ne bouge pas)
H,W=1280,720; votes=np.zeros((H,W),np.float32)
for i in range(0,60,6): votes+=(F[i].max(2)<120)
m=(votes>=6).astype(np.uint8); m[:905]=0; m[:,:255]=0; m[:,475:]=0
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)); lab,_n=label(m); big=np.argmax(np.bincount(lab.ravel())[1:])+1; m=(lab==big).astype(np.uint8)
m[925:1010,318:412]=np.maximum(m[925:1010,318:412],0); m=cv2.dilate(m,cv2.getStructuringElement(2,(15,15)))
soft=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.6)[...,None]; soft=np.maximum(soft,m[...,None].astype(np.float32))
runs=[]
for y in range(900,H):
    r=np.flatnonzero(np.diff(np.r_[0,m[y],0]))
    for a,b in zip(r[::2],r[1::2]): runs.append((y,a,b))
rng=np.random.default_rng(1)
def clean(f):
    g=cv2.GaussianBlur(f,(1,7),0).astype(np.float32); o=f.astype(np.float32).copy()
    for y,a,b in runs:
        l=g[y,max(0,a-7):a-1].mean(0); r=g[y,b+1:b+7].mean(0); u=np.linspace(0,1,b-a)[:,None]; u=u*u*(3-2*u); o[y,a:b]=l*(1-u)+r*u
    fill=cv2.GaussianBlur(o,(0,0),2.2)+rng.normal(0,1.1,(H,W,1)); return np.clip(f*(1-soft)+fill*soft,0,255).astype(np.uint8)
cv2.imwrite('/tmp/c1.png',np.hstack([clean(F[i]) for i in (12,72,84,88)]))
# découpe du piano sur le ciel blanc
for i in range(54,-1,-2):      # la plus grande découpe où le piano ne touche aucun immeuble
    g=F[i][:700].min(2).astype(np.float32); al=np.clip((205-g)/90,0,1); lab,_n=label(al>.25)
    c=lab[190:470,300:430]; c=c[c>0]
    if not len(c): continue
    k=(lab==np.bincount(c).argmax())
    if not (k[0].any() or k[:,0].any() or k[:,-1].any() or k[-1].any()): break
print('image de découpe',i)
ys,xs=np.nonzero(k); y0,y1,x0,x1=ys.min()-3,ys.max()+4,xs.min()-3,xs.max()+4; a=al*cv2.dilate(k.astype(np.uint8),np.ones((3,3)))
cv2.imwrite('piano.png',np.dstack([F[i][y0:y1,x0:x1],(a[y0:y1,x0:x1]*255).astype(np.uint8)])); print('découpe',x0,x1,y0,y1)
FPS=30; D=2.4; f2s=P([0,.9,1.7,D],[.50,2.00,3.05,3.67]); n=round(D*FPS)
ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv',
 '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:v','libx264','-preset','veryfast','-crf','12','-pix_fmt','yuv420p','out/clip.mp4'],stdin=subprocess.PIPE)
for k in range(n):
    t=k/FPS; p=t/D; z=1.03+.07*p**2; w=W/z; h=H/z; amp=5.5*p**4; x=(W-w)/2+amp*np.sin(t*61); y=(H-h)*.55+amp*np.sin(t*53+1)
    x=min(max(0,x),W-w); y=min(max(0,y),H-h)
    o=cv2.warpAffine(clean(F[int(round(float(f2s(t))*sf))]),np.float32([[1080/w,0,-x*1080/w],[0,1920/h,-y*1920/h]]),(1080,1920),flags=cv2.INTER_CUBIC)
    ff.stdin.write(cv2.addWeighted(o,1.3,cv2.GaussianBlur(o,(0,0),2),-.3,0).tobytes())
ff.stdin.close(); assert ff.wait()==0; print('clip',n/FPS)
