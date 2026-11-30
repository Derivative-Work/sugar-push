# Lead agent's review of the dance rig's round 41 part D (production log 118): in every class whip's closed hold, which arm is on top, his right or her
# left? Nearest points of the two arms' bone lines (shoulder to wrist): their distance, the share of hold frames under 7 cm, the share with his above
# hers, his elbow's height less hers, and her wrist to his shoulder. His arm should go UNDER hers (hers rests on his), 6 cm or more apart.
# Usage: .venv/bin/python scripts/m5/whip_arms.py name=root [name=root ...]   (from the repo root; default round 40 and the installed class)
import numpy as np,json,os,sys
sys.path.insert(0,'blender'); import dance_steps as DS
g=DS.Grid(swing=json.load(open('config/dance.json'))['swing'])
def seg(p,q,r,s,n=24):
    t=np.linspace(0,1,n); A=p[None]+t[:,None]*(q-p); B=r[None]+t[:,None]*(s-r)
    D=np.linalg.norm(A[:,None]-B[None],axis=-1); i,j=np.unravel_index(D.argmin(),D.shape); return D[i,j],A[i],B[j],t[i],t[j]
R=dict(a.split('=',1) for a in sys.argv[1:]) or {'r40':'renders/m3/dance_round40','inst':'renders/m3/dance'}
for s in ('verse1','rotation1','chorus1','chorus1_tail','verse2','rotation2','chorus2','verse3'):
    c=json.load(open(f'renders/m3/dance/{s}/checks.json')); Z={k:np.load(f'{r}/{s}/joints.npz') for k,r in R.items()}
    for w in [i for i in c['connection']['instances'] if i['pattern']=='WHIP']:
        row=f"{s:12s} {w['lead']}/{w['follow']} b{w['b0']}{' *' if w['main'] else ''}"
        for k,z in Z.items():
            L=z['kp_'+w['lead']].astype(float);F=z['kp_'+w['follow']].astype(float); b=np.array([g.beat_at(f/30.) for f in z['frames']])-w['b0']+1
            hip=(F[:,8]+F[:,11])/2;u=F[:,1]-hip;u/=np.linalg.norm(u,axis=1)[:,None];lat=F[:,2]-F[:,5];fwd=np.cross(u,lat);fwd/=np.linalg.norm(fwd,axis=1)[:,None];fwd*=np.where(((F[:,0]-F[:,1])*fwd).sum(1)<0,-1,1)[:,None]
            p=L[:,45:66][:,[0,5,9,13,17]].mean(1)-hip; m=(b>=3)&(b<=4.8)&(-(p*fwd).sum(1)>.06)
            d=[];over=[];hh=[];he=[]
            for i in np.where(m)[0]:
                best=min((seg(L[i,a],L[i,a+1],F[i,e],F[i,e+1]) for a in (2,3) for e in (5,6)),key=lambda x:x[0])
                d.append(best[0]);over.append(best[1][2]-best[2][2]);hh.append(L[i,3,2]-F[i,6,2]); he.append(np.linalg.norm(F[i,7]-L[i,2]))
            if m.sum(): row+=f" | {k}: n{int(m.sum())} gap med {100*np.median(d):.1f} min {100*min(d):.1f} cm, frames under 7 cm {np.mean(np.array(d)<.07)*100:.0f}%, his arm above hers at the nearest {np.mean(np.array(over)>0)*100:.0f}%, his elbow minus hers {100*np.median(hh):.0f}, her wrist to his shoulder {100*np.median(he):.0f}"
        print(row,flush=True)
