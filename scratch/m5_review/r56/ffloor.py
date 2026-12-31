"""ffloor.py <cut> <a>-<b> name=dir ...: flicker on the floor alone (steady.py's plane): each frame against its two neighbours carried to it; thousandths of the light there; sparkle = the share of floor pixels that jump by over 12 %"""
import sys,cv2,numpy as np; from pathlib import Path
sys.path.insert(0,'scripts/m5'); av=sys.argv; import steady as S
s,ab=av[1:3]; a,b=(int(x) for x in ab.split('-')); FW,FH=S.FW,S.FH; Y=np.array([.0722,.7152,.2126],np.float32); L=Path(f'renders/m5/look/light/{s}'); dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); G=np.stack(np.meshgrid(np.arange(FW),np.arange(FH)),-1).astype(np.float32)
rd=lambda d,f:(cv2.resize(cv2.imread(f'{d}/{f:04d}.png')[:,:,:3],(FW,FH),interpolation=cv2.INTER_AREA).astype(np.float32)/255)@Y
D=dict(x.split('=',1) for x in av[3:]); R={k:[] for k in D}; sh=[]
for f in range(a+1,b,2):
    I={g:S.ref(L/f'{g:04d}.png') for g in (f-1,f,f+1)}; c=[S.chain(I,f,q,1,None,dis,G)[0] for q in (-1,1)]; m=np.minimum(*[np.minimum(S.plane(p,t.copy(),G),t) for _,p,t in c])>.8; sh.append(m.mean())
    if m.sum()<2000: continue
    for k,d in D.items():
        v=rd(d,f); e=v-sum(cv2.remap(rd(d,g),p,None,cv2.INTER_LINEAR) for g,p,_ in c)/2; l=float(v[m].mean()); R[k].append((np.abs(cv2.GaussianBlur(e,(0,0),2))[m].mean()/l*1000,(np.abs(e)[m]>.12*np.maximum(v[m],l*.5)).mean()*100))
print(s,'floor',round(float(np.mean(sh))*100),'% of the picture |',' | '.join(f'{k} {np.mean(v,0)[0]:.1f}, sparkle {np.mean(v,0)[1]:.2f} %' for k,v in R.items() if v))
