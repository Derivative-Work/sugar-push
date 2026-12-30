import cv2,numpy as np,glob,sys
S='/tmp/claude-1000/s/302920549350/scratchpad/st/'; A=[]
for s in sys.argv[3:]:
    q=sorted(glob.glob(f'renders/m5/look64/{sys.argv[1]}/{s}/codex/*/*.png')); a=cv2.resize(cv2.imread(q[0])[:,:,:3],(960,540),interpolation=cv2.INTER_AREA) if q else np.zeros((540,960,3),np.uint8); cv2.putText(a,s,(8,24),0,.7,(255,255,255),2); A.append(a)
if len(A)%2: A.append(A[0]*0)
cv2.imwrite(S+sys.argv[2],np.vstack([np.hstack(A[i:i+2]) for i in range(0,len(A),2)]),[1,88])
