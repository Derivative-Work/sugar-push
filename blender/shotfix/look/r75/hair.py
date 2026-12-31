import cv2,numpy as np
O='renders/m5/look/out/S4.5at_st_s138/'
Q={1796:(440,[(180,220),(250,130),(360,115),(480,145),(610,220),(622,262),(555,280),(500,315),(470,350),(440,385),(400,376),(345,382),(322,420),(316,480),(325,522),(270,548),(222,532),(192,470),(178,350)]),
   1850:(420,[(165,370),(165,260),(200,170),(290,108),(420,103),(530,138),(612,200),(642,260),(628,300),(560,300),(500,330),(470,390),(400,383),(345,372),(322,420),(316,500),(300,548),(240,562),(205,500)])}
P={f:[[round(x/8+x0,1),round(y/8+85,1)] for x,y in q] for f,(x0,q) in Q.items()}; print(P)
T=[]
for f,p in P.items():
    a=cv2.imread(O+f'{f}.png').astype(np.float32); k=np.zeros(a.shape[:2],np.float32); cv2.fillPoly(k,[(np.array(p)*16).astype(np.int32)],1.0,shift=4); k=cv2.GaussianBlur(k,(0,0),1.5)[:,:,None]
    n=a*(1-k)+np.clip((a@np.float32([.11,.59,.30]))[:,:,None]*np.float32([.27,.42,.66]),0,255)*k
    x0,y0=440 if f==1796 else 420,85
    c=[cv2.resize(np.clip(q,0,255).astype(np.uint8)[y0:y0+90,x0:x0+110],None,fx=8,fy=8,interpolation=cv2.INTER_CUBIC) for q in (a,n)]
    o=c[0].copy(); cv2.polylines(o,[((np.array(p)-[x0,y0])*8).astype(np.int32)],True,(0,255,0),1); T.append(np.hstack([o,c[1]]))
cv2.imwrite('scratch/m5_review/r75/pick/hair.png',np.vstack(T))
