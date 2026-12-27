"""Découpe du piano image par image (prise fixe) : différence avec un décor propre + réseau de découpe isnet s'il est là. -> /tmp/matte.npz (images 10-88)"""
import cv2, numpy as np, os
from scipy.ndimage import label, binary_fill_holes
cap=cv2.VideoCapture('src/piano.mp4'); F=[cap.read()[1] for _ in range(90)]
bg=np.percentile(np.array(F[0:66:3]),88,axis=0).astype(np.float32)
net=None
if os.path.exists(os.path.expanduser('~/.u2net/isnet-general-use.onnx')) and os.path.getsize(os.path.expanduser('~/.u2net/isnet-general-use.onnx'))>1e8:
    from rembg import new_session, remove; net=new_session('isnet-general-use')
A={}
for i in range(10,89):
    f=F[i].astype(np.float32); d=cv2.GaussianBlur(np.abs(f-bg).max(2),(0,0),.8); d[905:]=0
    hard=d>30; hard=cv2.morphologyEx(hard.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3))); lab,n=label(hard); s=np.bincount(lab.ravel()); s[0]=0; core=lab==s.argmax()
    x0,x1=np.flatnonzero(core.any(0))[[0,-1]]; y0,y1=np.flatnonzero(core.any(1))[[0,-1]]
    a=np.clip((d-16)/30,0,1)*cv2.dilate(core.astype(np.uint8),np.ones((7,7)))
    if net is not None:
        p=40; X0,X1,Y0,Y1=max(0,x0-p),min(720,x1+p),max(0,y0-p),min(1280,y1+p)
        m=np.array(remove(cv2.cvtColor(F[i][Y0:Y1,X0:X1],4),session=net,only_mask=True)).astype(np.float32)/255; M=np.zeros((1280,720),np.float32); M[Y0:Y1,X0:X1]=m
        dark=(F[i].max(2)<70)&(M>.35); a=np.maximum(a,np.where(dark,M,0)); a=np.maximum(a,np.where(M>.9,np.where(d>9,1,a),0)); a=a*np.clip(cv2.dilate(M,np.ones((9,9)))*3,0,1)
    A[i]=a.astype(np.float32)
np.savez_compressed('/tmp/matte.npz',bg=bg.astype(np.uint8),**{f'a{i}':(A[i]*255).astype(np.uint8) for i in A})
g=np.array([80,200,80],np.float32); T=[]
for i in (12,40,64,76,84,88): a=A[i][...,None]; T.append((F[i]*a+g*(1-a)).astype(np.uint8)[60:960])
cv2.imwrite('/tmp/mt.jpg',cv2.resize(np.hstack(T),None,fx=.45,fy=.45,interpolation=3)); print('réseau' if net else 'différence seule')
