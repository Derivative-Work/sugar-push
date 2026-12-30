import os,sys,cv2,numpy as np
sys.path.insert(0,'scripts/m5'); os.environ['M5_LOOK']='config/m5_look.json'
import look as L
T="/tmp/claude-1000/s/302920549350/scratchpad"; f=int(sys.argv[1]); q=L.C["shots"]["S8.3"]["melt"]; O=L.O/"render"
rd=lambda p:cv2.resize(cv2.imread(str(p))[:,:,:3],(1920,1080),interpolation=cv2.INTER_CUBIC)
g=lambda m: rd(O/f"S8.3{m}/codex/S8.3{m}/{f}.png"); P,Q=(g("") if f<4725 else g("m2")),(g("m2") if f<4725 else g("m3"))
m=L.melt_head("S8.3",q,f); r=[]
for i,s in enumerate((0,.15,.3,.4,.5,.6,.7,.85,1)):
    z=np.clip(L.melt_mix(P,Q,q,m,s,f/30+i*.09),0,255).astype(np.uint8); x,y=int(m[0]),int(m[1]); r.append(cv2.resize(z[max(0,y-260):max(0,y-260)+620,x-330:x+430],(640,522)))
cv2.imwrite(T+"/mix.png",np.vstack([np.hstack(r[k:k+3]) for k in (0,3,6)]))
