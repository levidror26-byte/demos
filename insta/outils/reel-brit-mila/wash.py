# Watercolor washes, drawn once (numpy + PIL), used as images in the page.
import numpy as np
from PIL import Image, ImageFilter
def hexc(h): h=h.lstrip('#'); return [int(h[i:i+2],16) for i in (0,2,4)]
def blob(name,w,h,color,seed,irr=0.28,alpha=0.62,soft=10,stretch=1.0,grain=0.10,cell=24,var=0.5,edgek=0.30,RAD=0.36):
    r=np.random.default_rng(seed); W,H=w*2,h*2
    yy,xx=np.mgrid[0:H,0:W]; cx,cy=W/2,H/2
    dx=(xx-cx)/(W*RAD); dy=(yy-cy)/(H*RAD)*stretch
    th=np.arctan2(dy,dx); d=np.hypot(dx,dy)
    rad=np.ones_like(th)
    for k in range(1,7):
        rad+=irr/k*r.normal()*np.cos(k*th+r.uniform(0,6.28))
    m=(d<rad).astype(np.float32)
    M=Image.fromarray((m*255).astype(np.uint8))
    a=np.asarray(M.filter(ImageFilter.GaussianBlur(soft)),dtype=np.float32)/255
    e1=np.asarray(M.filter(ImageFilter.GaussianBlur(3)),dtype=np.float32)/255
    e2=np.asarray(M.filter(ImageFilter.GaussianBlur(16)),dtype=np.float32)/255
    edge=np.clip(e1-e2,0,1)*a
    # pigment: large soft variation + fine grain
    lo=np.asarray(Image.fromarray((r.random((H//cell+2,W//cell+2))*255).astype(np.uint8)).resize((W,H),Image.BICUBIC),dtype=np.float32)/255
    fine=np.asarray(Image.fromarray((r.random((H//2,W//2))*255).astype(np.uint8)).resize((W,H),Image.BILINEAR),dtype=np.float32)/255
    A=a*alpha*(1-var/2+var*lo)*(1-grain+2*grain*fine)+edge*edgek
    win=np.clip(np.minimum.reduce([xx,W-1-xx,yy,H-1-yy])/(0.10*min(W,H)),0,1)
    A=np.clip(A*win,0,1)
    c=np.array(hexc(color),dtype=np.float32)
    dark=c*0.86
    rgb=c[None,None,:]*(1-edge[...,None]*0.5)+dark[None,None,:]*(edge[...,None]*0.5)
    out=np.dstack([rgb,A[...,None]*255]).astype(np.uint8)
    Image.fromarray(out,'RGBA').save(f'assets/{name}.png')
blob('w1',320,280,'#b3d1ec',1,soft=26,grain=0.02,cell=70,var=0.3,edgek=0.06,RAD=0.25)
blob('w2',280,320,'#c9dff2',2,alpha=0.6,soft=26,grain=0.02,cell=70,var=0.3,edgek=0.06,RAD=0.25)
blob('w3',340,290,'#bcd7ee',3,soft=26,grain=0.02,cell=70,var=0.3,edgek=0.06,RAD=0.25)
blob('w4',300,260,'#d3e6d6',4,alpha=0.42,soft=26,grain=0.02,cell=70,var=0.3,edgek=0.05,RAD=0.25)
blob('w5',320,300,'#aecbe8',5,alpha=0.55,soft=26,grain=0.02,cell=70,var=0.3,edgek=0.06,RAD=0.25)
blob('dot',84,84,'#77a4d1',11,irr=0.07,alpha=0.95,soft=3,grain=0.03,cell=44,var=0.28,edgek=0.22)
blob('dot8',96,96,'#4f7dab',12,irr=0.07,alpha=1.0,soft=3,grain=0.03,cell=50,var=0.22,edgek=0.2)
blob('stroke',270,92,'#93bbe2',21,irr=0.10,alpha=0.96,soft=3,grain=0.03,cell=60,var=0.3,edgek=0.2)
blob('tile',64,72,'#d2e4f4',31,irr=0.08,alpha=0.9,soft=3,grain=0.03,cell=40,var=0.25,edgek=0.2)
print('ok')
