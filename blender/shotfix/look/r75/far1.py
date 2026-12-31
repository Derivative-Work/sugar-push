import sys,numpy as np; sys.path.insert(0,'scripts/m5'); import fkposes as FK
import glob,json
P=FK.P; X=sys.argv[2]
for w in ('19.1_25.1','25.1_31.1'):
    z=np.load(f'{X}/{w}/joints.npz',allow_pickle=True); F=z['frames']; print(w,F[0],F[-1])
D=sys.argv[1]
for w in ('19.1_25.1','25.1_31.1'):
    S=FK.Span(f'{X}/{w}/rec15.pkl',D)
    if 1850 not in S.fi: continue
    print(w); 
    for f in list(range(1772,1850,4))+list(range(1850,1916,10)):
        if f not in S.fi: continue
        i=S.fi[f]; L=S.fk('lead2',i); G=S.fk('follow3',i); c=(S.head(L,'Hips')+S.head(G,'Hips'))/2; u=S.head(G,'Hips')-S.head(L,'Hips'); u[2]=0; d=np.linalg.norm(u); u/=d; n=np.cross([0,0,1],u)
        q=lambda p:((p-c)@u*100,(p-c)@n*100,p[2]*100); o=[]
        for M,s in ((L,'Right'),(L,'Left'),(G,'Left'),(G,'Right')): o.append(' '.join('%4.0f'%v for b in ('ForeArm','Hand') for v in q(S.head(M,s+b))))
        print(f,'%3.0f'%(d*100),' | '.join(o))
