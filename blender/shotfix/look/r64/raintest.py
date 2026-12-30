import sys, os, cv2, json, numpy as np
sys.path.insert(0,'/home/antiai-aiclub/Projects/sugar-push/scripts/m5'); os.environ['M5_LOOK']='config/m5_look.json'; sys.argv=['look.py']
from pathlib import Path
import importlib.util
sp=importlib.util.spec_from_file_location('lk','/home/antiai-aiclub/Projects/sugar-push/scripts/m5/look.py'); L=importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
T=Path('/tmp/claude-1000/s/302920549350/scratchpad/rt_'+str(os.getpid())); O=L.O; L.O=T; (T/'clean').mkdir(parents=True); A=[]
for s,d,f0,ev in (('S9.1','S9.1t_sf_s139',4972,-.7),('S9.3','S9.3t_sf_s140',5133,-.8)):
    (T/f'final/{s}').mkdir(parents=True)
    for f in range(f0,f0+9):
        a=cv2.resize(cv2.imread(str(O/f'out/{d}/{f}.png'))[:,:,:3],(1920,1080),interpolation=cv2.INTER_CUBIC); a=((a/255.)**2.2*2**ev)**(1/2.2)*255; cv2.imwrite(str(T/f'final/{s}/{f:04d}.png'),a)
    L.rain(s); a=cv2.imread(str(T/f'final/{s}/{f0+8:04d}.png')); A.append(a); print(s,'ok')
c=lambda a,x0,y0,x1,y1: cv2.resize(a[y0:y1,x0:x1],(960,540),interpolation=cv2.INTER_CUBIC)
cv2.imwrite('/tmp/claude-1000/s/302920549350/scratchpad/st/rn.jpg',np.vstack([np.hstack([cv2.resize(x,(960,540),interpolation=cv2.INTER_AREA) for x in A]),np.hstack([c(A[0],540,440,1220,822),c(A[1],380,560,1060,942)])]),[1,92])
