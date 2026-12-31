"""ball.py <in> <out>: S4.5a, 1885-1908: a man's head in the background that the generator drew as a pale ball with dark hollows (it read as a skull) taken out: the dark wall behind it, with the frame's own grain. Outlines by eye, in a crop of 5 x from (740, 175) at 1280 x 720"""
import sys, cv2, numpy as np, shutil
from pathlib import Path
K={1885:[(100,165),(95,130),(100,90),(110,75),(122,80),(122,110),(115,150)],1888:[(140,212),(118,150),(142,83),(185,55),(230,62),(230,120),(192,188)],1891:[(172,224),(132,150),(157,83),(225,54),(292,76),(303,122),(280,152)],
   1894:[(200,216),(150,145),(172,83),(230,56),(297,68),(298,118),(306,146)],1897:[(205,224),(172,145),(192,88),(245,60),(291,68),(291,112),(314,150)],1900:[(236,214),(198,145),(219,90),(265,62),(291,68),(291,112),(318,151)],
   1903:[(256,208),(218,150),(236,90),(270,68),(283,76),(288,118),(318,151)],1906:[(262,204),(240,165),(244,115),(256,85),(264,92),(268,118),(294,148)],1908:[(270,200),(252,165),(256,118),(264,95),(268,98),(272,118),(290,148)]}
A,O=Path(sys.argv[1]),Path(sys.argv[2]); O.mkdir(parents=True,exist_ok=True); t=sorted(K)
for p in sorted(A.glob('*.png')):
    f=int(p.stem)
    if not t[0]<=f<=t[-1]: shutil.copy(p,O/p.name); continue
    im=cv2.imread(str(p)).astype(np.float32); q=im.shape[1]/1280; g=np.array([[np.interp(f,t,[K[k][i][j] for k in t]) for j in (0,1)] for i in range(7)]); P1,P2=g[0].copy(),g[1].copy(); g[0]+=[-13,8]; g[1]+=[-9,2]; g=np.insert(g,1,(P1+P2)/2+[-19,8],0); g=np.insert(g,3,(g[2]+g[3])/2+[-6,-4],0); g=(g/5+[740,175])*q      # (a little outside its bright rim)
    if f>1907: shutil.copy(p,O/p.name); continue
    c=np.vstack([g,g[:1]]); m=np.zeros(im.shape[:2],np.float32); cv2.fillPoly(m,[np.round(g*16).astype(np.int32)],1.,shift=4); ring=(cv2.dilate(m,np.ones((13,13)))>0)&(cv2.dilate(m,np.ones((5,5)))==0)
    x0=g[:,0].min(); y0=g[:,1].min(); yy,xx=np.mgrid[:im.shape[0],:im.shape[1]]; wall=ring&((xx<x0+8*q)|(yy<y0+3*q))&(yy<y0+16*q); v=im[wall]; v=v[v.max(1)<=np.percentile(v.max(1),70)]; col=np.median(v,0)
    n=np.random.default_rng([41,f]).normal(0,1.,im.shape[:2]); n=cv2.GaussianBlur(n,(0,0),.8); n=n/n.std()*min(float((v-col).mean(1).std()),2.5); m=cv2.GaussianBlur(m,(0,0),.9*q)[...,None]
    cv2.imwrite(str(O/p.name),np.clip(im*(1-m)+(col+n[...,None])*m+.5,0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
