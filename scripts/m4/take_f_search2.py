"""Part F camera search, round 2 (decisions 64): balcony_28 nudged over a grid (dx, dy, z 6.1-6.5 m, 28/30/32 mm, aim
and pitch), every 8th frame of the take on take_b4's skeletons. A camera passes when the clock, the arch top and the
screen are in frame and the main couple is fully in frame with no bulb glow and occlusion at most 0.1 at every frame
tested; it is scored by the least occluded glow-free mid-frame couple that could be a woman leading a man and the
next that could be same-sex. -> renders/m4/crowd/take_f/search2.json (top 40).

Run: .venv/bin/python -I scripts/m4/take_f_search2.py [frame step, default 8]  (about 10 min on one core)
"""
import sys, json, itertools, numpy as np
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "scripts" / "m4"))
import take_f as T, crowd_layout as CL
J,names,frames=T.joints()
L=json.load(open(T.TB/'layout.json')); cs={c['id']:c for c in L['couples']}
S=CL.sizes()
feas={k:{p:CL.feasible(p,c['src'],S) for p in ('WM','WW','MM')} for k,c in cs.items()}
targets={"main":T.MAIN, **{cid:[f"{cid}:lead",f"{cid}:follow"] for cid in cs}}
B=T.bulbs(); base=T.CR["probe_c"]["cameras"]["balcony_28"]
fr=list(range(1696,1817,int(sys.argv[1]) if len(sys.argv)>1 else 8))
res=[]
grid=itertools.product([-1.0,-0.5,0.0,0.5,1.0],[0.0,0.3],[6.1,6.3,6.5],[28,30,32],[-3,-1.5,0,1.5,3],[-3,-1.5,0])
for dx,dy,z,lens,daz,dp in grid:
    loc=[base['loc'][0]+dx, base['loc'][1]+dy, z]
    C=T.cam_from(loc, base['aim_deg'][0]+daz, base['aim_deg'][1]+dp, lens, base['fstop'])
    lm=T.landmarks_in(C)
    if not (lm['clock'] and lm['arch_top'] and lm['screen']): continue
    # quick main check at 1720 first
    ev=T.frame_eval(C,J,names,frames,1720,{"main":T.MAIN},B)
    if ev['main'] is None or ev['main']['glow']>0 or ev['main']['in_frame']<1: continue
    worst={k:{"occ":0,"glow":0,"in":1,"px":0,"x":[],"dist":0} for k in targets}
    for f in fr:
        ev=T.frame_eval(C,J,names,frames,f,targets,B)
        for k,v in ev.items():
            w=worst[k]
            if v is None: w["in"]=0; continue
            w["occ"]=max(w["occ"],v["occ"]); w["glow"]=max(w["glow"],v["glow"]); w["in"]=min(w["in"],v["in_frame"]); w["px"]=max(w["px"],v["px"]); w["x"].append(v["x"]); w["dist"]=v["dist"]
    m=worst['main']
    if m['glow']>0 or m['in']<1 or m['occ']>0.1: continue
    def good(k):
        w=worst[k]; return w['in']>=1 and w['glow']==0 and w['dist']<=16 and 150<np.mean(w['x'])<1130
    wm=[(worst[k]['occ'],k,cs[k]['pattern']) for k in cs if good(k) and (cs[k]['pattern']=='WM' or (cs[k]['pattern']=='MW' and feas[k]['WM']))]
    ss=[(worst[k]['occ'],k,cs[k]['pattern']) for k in cs if good(k) and (cs[k]['pattern'] in ('WW','MM') or (cs[k]['pattern']=='MW' and (feas[k]['WW'] or feas[k]['MM'])))]
    wm.sort(); ss.sort()
    if not wm or not ss: continue
    best_wm=wm[0]; best_ss=next((x for x in ss if x[1]!=best_wm[1]),None)
    if best_ss is None: continue
    score=best_wm[0]+best_ss[0]+0.5*m['occ']+0.3*(best_wm[2]!='WM')+0.3*(best_ss[2]=='MW')
    res.append((round(score,3),dict(dx=dx,dy=dy,z=z,lens=lens,daz=daz,dp=dp),round(m['occ'],3),best_wm,best_ss,C))
res.sort(key=lambda r:r[0])
for r in res[:12]: print(r[:5])
json.dump([{"score":r[0],"params":r[1],"main_occ":r[2],"wm":r[3],"ss":r[4],"cam":r[5]} for r in res[:40]], open(T.TF/'search2.json','w'), indent=1)
print(len(res),'cameras pass the main-couple test')
