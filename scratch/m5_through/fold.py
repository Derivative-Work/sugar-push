"""The thumb folded against the side of his index finger: bone-local basis turns for RightHandThumb1..3, solved in his hand's own frame on the index as it is in the hold."""
import sys,types,json; sys.path.insert(0,"scripts/m5"); import numpy as np, skin_through as T
from scipy.optimize import minimize; from scipy.spatial.transform import Rotation as Ro
T.ARGS=types.SimpleNamespace(px=25.0); bake,k,f=sys.argv[1],sys.argv[2],float(sys.argv[3]); T.load(bake); B=T.B; P=B["P"][k]; i=int(np.argmin(abs(B["times"]-f))); K=B["K"][k][i].astype(float)
R=P.rest; bi=P.bi; N=lambda b: "RightHand"+b
def head(b): return (K[bi[b]]@R[bi[b]])[:3,3]
Hm=K[bi["RightHand"]]@R[bi["RightHand"]]; H=np.linalg.inv(Hm)
loc=lambda p: (H@np.r_[p,1])[:3]
pose=lambda b: K[bi[b]]@R[bi[b]]
def basis(b):
    p=P.par[bi[b]]; L=np.linalg.inv(R[p])@R[bi[b]]; return np.linalg.inv(pose(P.bones[p])@L)@pose(b)
idx=[loc(head(N(f"Index{j}"))) for j in (1,2,3)]; mid1,pin1=loc(head(N("Middle1"))),loc(head(N("Pinky1"))); th=[loc(head(N(f"Thumb{j}"))) for j in (1,2,3)]
# tip of Thumb3: along its Y by the length of Thumb2 (the bone's own length isn't stored)
tip0=loc((pose(N("Thumb3"))@np.array([0,np.linalg.norm(th[2]-th[1])*0.8,0,1]))[:3])
y=(idx[0]+mid1)/2; y/=np.linalg.norm(y); side=idx[0]-pin1; side-=y*(side@y); side/=np.linalg.norm(side); nrm=np.cross(side,y)
print("now, hand frame, cm: index1 side/along/normal",[[round(100*float(v@a),1) for a in (side,y,nrm)] for v in idx]); print("thumb",[[round(100*float(v@a),1) for a in (side,y,nrm)] for v in th+[tip0]])
for j in (1,2,3): b=basis(N(f"Thumb{j}")); print("basis now",j,np.round(Ro.from_matrix(b[:3,:3]/np.linalg.norm(b[:3,:3],axis=0)).as_rotvec(degrees=True),1))
def chain(x):
    """x: rotvec1 (deg,3), flex2, flex3 about X (deg): heads and tip in the hand frame"""
    M=np.eye(4); pts=[]
    par=np.linalg.inv(R[bi["RightHand"]])
    for j,q in ((1,Ro.from_rotvec(np.radians(x[:3]))),(2,Ro.from_euler("x",x[3],degrees=True)),(3,Ro.from_euler("x",x[4],degrees=True))):
        b=N(f"Thumb{j}"); p=P.par[bi[b]]; L=np.linalg.inv(R[p])@R[bi[b]]; Q=np.eye(4); Q[:3,:3]=q.as_matrix(); M=M@L@Q; pts.append(M[:3,3].copy())
    pts.append((M@np.array([0,np.linalg.norm(th[2]-th[1])*0.8,0,1]))[:3]); return pts
def seg(p,a,b): d=b-a; u=np.clip(((p-a)@d)/(d@d),0,1); return np.linalg.norm(p-a-u*d)
def cost(x):
    p=chain(x); c=0.0
    for q,w,gap in ((p[2],1.0,0.020),(p[3],1.5,0.0175)):                       # the last joint and the tip by the index, a skin's thickness off its line, on its thumb side
        d=min(seg(q,idx[0]*0+loc(head(N("Index1")))*0.35,idx[0]),seg(q,idx[0],idx[1]),seg(q,idx[1],idx[2])); c+=w*((d-gap)/0.004)**2
        c+=w*(((q-idx[0])@nrm)/0.010)**2                                       # in the palm's plane, neither in front nor behind
        c+=3*max(0,0.010-((q-idx[0])@side))**2/0.004**2                         # still on the index's thumb side
    c+=0.4*(max(0,np.linalg.norm(x[:3])-45)/6)**2+0.0015*(x[:3]@x[:3])/10+0.01*((x[3]+x[4])/10)**2+(max(0,abs(x[3])-35)/5)**2+(max(0,abs(x[4])-25)/5)**2
    return c
best=min((minimize(cost,x0,method="Nelder-Mead",options={"maxiter":8000,"xatol":1e-3,"fatol":1e-6}) for x0 in (np.zeros(5),np.array([0,0,30,-10,-5.]),np.array([0,0,-30,-10,-5.]),np.array([20,20,0,-5,0.]),np.array([-20,-20,0,0,0.]))),key=lambda r:r.fun); x=best.x
p=chain(x); print("cost",round(best.fun,3),"turns",np.round(x,1)); print("thumb folded side/along/normal cm",[[round(100*float(v@a),1) for a in (side,y,nrm)] for v in p]); print("to the index line, mm",[round(1000*min(seg(q,loc(head(N('Index1')))*0.35,idx[0]),seg(q,idx[0],idx[1]),seg(q,idx[1],idx[2])),1) for q in p[2:]])
q=[Ro.from_rotvec(np.radians(x[:3])),Ro.from_euler("x",x[3],degrees=True),Ro.from_euler("x",x[4],degrees=True)]
out={f"RightHandThumb{j+1}":[round(float(v),6) for v in np.roll(q[j].as_quat(),1)] for j in range(3)}; json.dump({"basis":out,"rotvec1_deg":[round(float(v),2) for v in x[:3]],"flex2_deg":round(float(x[3]),2),"flex3_deg":round(float(x[4]),2)},open(f"scratch/m5_through/fold_{k.replace('.','_')}.json","w"),indent=1); print(out)
