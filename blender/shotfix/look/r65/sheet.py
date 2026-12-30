import sys,cv2,numpy as np
T='/tmp/claude-1000/s/302920549350/scratchpad/'; F=[int(x) for x in sys.argv[2].split(',')]; n=int(sys.argv[3]) if len(sys.argv)>3 else 5
r=[]
for f in F:
    a=cv2.imread(f"renders/m5/look/final/S8.3/{f}.png")[40:640,340:1140]; a=cv2.resize(a,(1920//n,int(1920/n*.75)),interpolation=cv2.INTER_AREA); a=np.clip((a/255.)**.75*255,0,255).astype(np.uint8); cv2.putText(a,str(f),(6,16),0,.5,(255,255,255),1); r.append(a)
while len(r)%n: r.append(r[-1]*0)
cv2.imwrite(T+sys.argv[1],np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]))
