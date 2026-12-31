# upcmp.py <out> <name>:<shot folder>:<frame>:<x0,y0,w,h in 1080p pixels> ... : each row: ours enlarged (Lanczos), SeedVR2, at the big size's own pixels
import sys, cv2, numpy as np
R=[]
for j in sys.argv[2:]:
    n,d,f,b=j.split(':'); x,y,w,h=map(int,b.split(',')); a=cv2.imread(f'renders/m5/look/final/{d}/{int(f):04d}.png')[:,:,:3]; u=cv2.imread(f'renders/m5/upscale/{n}/{int(f):04d}.png'); k=u.shape[1]/a.shape[1]
    l=cv2.resize(a,(u.shape[1],u.shape[0]),interpolation=cv2.INTER_LANCZOS4); c=[z[int(y*k):int((y+h)*k),int(x*k):int((x+w)*k)] for z in (l,u)]
    if '--lift' in sys.argv[0]: pass
    c=[np.clip((z/255.)**(1/1.5)*255,0,255).astype(np.uint8) for z in c]          # brighter, only to judge the detail
    r=np.hstack([c[0],np.full((c[0].shape[0],8,3),255,np.uint8),c[1]]); cv2.putText(r,f'{n} {f}   left ours x{k:.2f}, right SeedVR2 (brightened to judge)',(12,28),0,.7,(255,255,255),2); R.append(r)
W=max(r.shape[1] for r in R); cv2.imwrite(sys.argv[1],np.vstack([cv2.copyMakeBorder(r,0,8,0,W-r.shape[1],cv2.BORDER_CONSTANT) for r in R]))
