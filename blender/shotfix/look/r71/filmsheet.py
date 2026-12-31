"""filmsheet.py <film> <out.jpg> <width> <cols> <frame>...: frames of a guide film"""
import sys,cv2,numpy as np
v=cv2.VideoCapture(f'assets/gen/m5/ref71/{sys.argv[1]}.mp4'); F=[]
while True:
    ok,x=v.read()
    if not ok: break
    F.append(x[4:1084])
w,c=int(sys.argv[3]),int(sys.argv[4]); T=[]
for f in map(int,sys.argv[5:]):
    a=cv2.resize(F[f],(w,w*9//16),interpolation=cv2.INTER_AREA); cv2.putText(a,str(f),(6,22),0,.6,(0,255,255),2); T.append(a)
while len(T)%c: T.append(T[0]*0)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]),[1,90]); print(len(F))
