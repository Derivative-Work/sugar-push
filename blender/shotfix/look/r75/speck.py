import cv2, numpy as np
from pathlib import Path
D=Path('renders/m5/look/render/S4.5a/codex/S4.5a'); out={}; T=[]
for f in range(1796,1916):
    im=cv2.imread(str(D/f'{f}.png'))[:,:,:3]; h,w=im.shape[:2]; q=w/1280; g=im.max(2).astype(np.float32)
    x0,y0,x1,y1=[int(v*q) for v in (420,430,620,545)]; c=g[y0:y1,x0:x1]
    med=cv2.medianBlur(c.astype(np.uint8),int(25*q)//2*2+1).astype(np.float32)
    m=((c>med+38)&(med<48)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3)))
    n,l,s,ce=cv2.connectedComponentsWithStats(m)
    b=[(int(s[i][4]),[round(float(v),1) for v in ((ce[i][0]+x0)/q,(ce[i][1]+y0)/q)]) for i in range(1,n) if s[i][4]>=6*q*q]
    if b: out[f]=sorted(b,reverse=True)[:3]
    if f%10==6: T.append(cv2.resize(im[int(420*q):int(560*q),int(400*q):int(640*q)],(480,280),interpolation=cv2.INTER_CUBIC))
for f in out: print(f,out[f])
cv2.imwrite('scratch/m5_review/r75/speck.png',np.vstack([np.hstack(T[i:i+4]) for i in range(0,12,4)]))
