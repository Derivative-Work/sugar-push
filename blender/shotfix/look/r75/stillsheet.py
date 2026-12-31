"""stillsheet.py <seed>: the stills of a seed side by side, whole, then the couple's heads, hands and feet large"""
import cv2,numpy as np,sys
from pathlib import Path
O=Path(f'renders/m5/look/out/S4.5at_st_s{sys.argv[1]}'); C=[]
B={1796:((430,90,580,190),(600,190,700,290),(425,470,875,560)),1850:((430,90,680,215),(480,235,600,315),(410,470,730,570)),1892:((490,90,640,190),(640,230,740,290),(480,480,830,570))}
for f,b in B.items():
    p=O/f'{f}.png'
    if not p.exists(): continue
    a=cv2.imread(str(p)); r=[a]
    for x0,y0,x1,y1 in b: c=a[y0:y1,x0:x1]; k=min(640/(x1-x0),360/(y1-y0)); t=np.zeros((360,640,3),np.uint8); c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)[:360,:640]; t[:c.shape[0],:c.shape[1]]=c; r.append(t)
    C.append(np.hstack([cv2.resize(r[0],(1280,720)),np.vstack([np.hstack(r[1:3]),np.hstack([r[3],np.zeros_like(r[3])])])]))
cv2.imwrite(f'scratch/m5_review/r75/pick/still_{sys.argv[1]}.png',np.vstack(C)); print(len(C))
