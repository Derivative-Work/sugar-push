# Lead agent's review of the dance rig's round 41 part C (production log 116): is she in the cup? Her middle and ring fingers' outer
# segments to his middle and ring fingers, bone distance less 12.5 mm (skin); the share of joined frames at 3 mm or less; and any of her
# fingers to his index. 'Nearest skin' counted a touch on his index tip as contact. Usage: .venv/bin/python scripts/m5/seat_check.py
# is she in the cup? her middle+ring (last two segments) to his middle+ring (all segments): bone distance (touch ~12.5 mm), per pattern window, main couple
import numpy as np,os
os.chdir('/home/antiai-aiclub/Projects/sugar-push')
src=open('scripts/m5/grip_gap.py').read().split('for root in ROOTS')[0];ns={};exec(src,ns);segd=ns['segd']
def seg(H,fs,ks): return [(H[:,b+k],H[:,b+k+1]) for b in fs for k in ks]
def dmin(A,B):
    return np.min([segd(a0,a1,b0,b1) for a0,a1 in A for b0,b1 in B],axis=0)
def meas(z,lk,fk,hl=24,hf=45):
    L=z['kp_'+lk].astype(float);F=z['kp_'+fk].astype(float);h=L[:,hl:hl+21];f=F[:,hf:hf+21]
    a=dmin(seg(f,(9,13),(1,2)),seg(h,(9,13),(0,1,2)))   # her mid/ring to his mid/ring
    b=dmin(seg(f,(5,9,13,17),(0,1,2)),seg(h,(5,),(0,1,2)))  # any finger of hers to his index
    # how far in the cup: her mid/ring tips above his middle finger along world z
    tip=f[:,[12,16]].mean(1);cup=h[:,[10,11,14,15]].mean(1)
    pc=lambda X:X[:,[0,5,9,13,17]].mean(1)
    return 1e3*(a-.0125),1e3*(b-.0125),100*(tip-cup)[:,2],100*np.linalg.norm((tip-cup)[:,:2],axis=1),100*np.linalg.norm(pc(h)-pc(f),axis=1)
W=[('rotation1','lead2','follow3',1190,1280,'S3.2 open hold'),('chorus1','lead2','follow3',1445,1500,'S4.2 open'),('verse1','lead4','follow4',850,885,'S2.5 whip (lead4?)'),('chorus1_tail','lead2','follow3',2018,2062,'S4.7 whip'),('chorus1_tail','lead2','follow3',2196,2240,'S4.7b whip'),('chorus2','lead1','follow3',3945,3985,'S6.9 whip'),('verse3','lead1','follow3',4100,4150,'S7.2 whip'),('final','lead1','follow3',7020,7100,'S11.8/S12.1 whip')]
R={'pre-grip':('renders/m3/dance_round40','renders/m3/dance'),'installed':('renders/m3/dance','renders/m3/dance'),'B(41b)':('renders/m3/dance','scratch/m3_dance/r41b/out_palm/dance'),'c3':('scratch/m3_dance/r41c/run_c3cls','scratch/m3_dance/r41c/out2/dance')}
for sp,lk,fk,a,b,lab in W:
    for rn,(rc,rd) in R.items():
        p=f'{rd if sp=="final" else rc}/{sp}/joints.npz'
        if not os.path.exists(p): continue
        z=np.load(p);fr=z['frames'];m=(fr>=a)&(fr<=b)
        if 'kp_'+lk not in z.files: continue
        x=meas(z,lk,fk);ok=m&(x[4]<14)
        if ok.sum()<3: print(lab,rn,'not joined',int(ok.sum()));continue
        q=lambda v:f'{np.median(v[ok]):6.1f} [{np.percentile(v[ok],10):6.1f},{np.percentile(v[ok],90):6.1f}]'
        print(f'{lab:22s} {rn:9s} n{int(ok.sum()):3d} her mid/ring->his mid/ring skin mm {q(x[0])}  on his mid/ring (<=3mm) {100*(x[0][ok]<=3).mean():3.0f}%  any->his index {q(x[1])}  tips above cup cm {q(x[2])} off {np.median(x[3][ok]):.1f}')
