"""despeck2.py: as despeck.py, with the first half from half2 (the corrected far arms), dissolved into the first render over 1846-1855: S4.5a's guide and its plain render without the bit of the kit's leg that shows through his trousers (1796-1814, 1836-1872): the pale spot nearest its path is filled in from the cloth round it"""
import cv2, numpy as np
from pathlib import Path
R=Path('renders/m5/look75'); G,L=R/'guide_clean2',R/'plain_clean2'
SRC=(R/'guide_ab',R/'plain/codex/S4.5a')
K={1796:(455.9,507.9),1805:(453.6,507.7),1814:(453,508)},{1836:(474,496),1842:(475.4,493.5),1845:(481,491.4),1848:(488.7,493.3),1851:(494.3,498.3),1854:(496.4,503.7),1860:(499.7,505.1),1866:(503.7,506.6),1872:(507,507)}
for d in (G,L): d.mkdir(exist_ok=True)
n=0
for f in range(1796,1916):
    k=next((k for k in K if min(k)<=f<=max(k)),None); I=[cv2.imread(str(s/f'{f}.png'))[:,:,:3] for s in SRC]; m=None
    if f<=1855:
        w=min(max((f-1845)/11,0),1); N=[cv2.imread(str(p))[:,:,:3] for p in (R/f"half2/{'ga' if f<1826 else 'gb'}/codex/S4.5a/{f}.png",R/f'half2/plain/codex/S4.5a/{f}.png')]
        I=[np.clip(n*(1-w)+o.astype(np.float32)*w+.5,0,255).astype(np.uint8) for n,o in zip(N,I)]
    if k:
        t=sorted(k); q=I[0].shape[1]/1280; x,y=[float(np.interp(f,t,[k[i][j] for i in t]))*q for j in (0,1)]
        yy,xx=np.mgrid[:I[0].shape[0],:I[0].shape[1]]; near=np.hypot(xx-x,yy-y)<11*q
        c=I[0].astype(np.float32); pale=(c.max(2)>70)&(c.max(2)-c.min(2)<62)&near                      # (skin in shade is pale; the shoe and the floor are orange)
        n_,l,s,_=cv2.connectedComponentsWithStats(pale.astype(np.uint8)); m=np.isin(l,[i for i in range(1,n_) if s[i][4]<160*q*q]).astype(np.uint8)
        if m.sum(): m=cv2.dilate(m,np.ones((2*int(2*q)+3,)*2,np.uint8)); n+=1
        else: m=None
    for im,d in zip(I,(G,L)):
        if m is not None: im=cv2.inpaint(im,cv2.resize(m,im.shape[1::-1],interpolation=cv2.INTER_NEAREST),4,cv2.INPAINT_TELEA)
        cv2.imwrite(str(d/f'{f}.png'),im,[cv2.IMWRITE_PNG_COMPRESSION,1])
print('painted',n)
T=[]
for d in (G,L):
    for f in (1796,1808,1840,1848,1856,1864):
        im=cv2.imread(str(d/f'{f}.png')); q=im.shape[1]/1280; T.append(cv2.resize(im[int(430*q):int(560*q),int(420*q):int(560*q)],(420,390),interpolation=cv2.INTER_CUBIC))
cv2.imwrite('scratch/m5_review/r75/despeck2.png',np.vstack([np.hstack(T[:6]),np.clip(np.hstack(T[6:]).astype(int)*2,0,255).astype(np.uint8)]))
