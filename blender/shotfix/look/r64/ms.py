import cv2,numpy as np
r=lambda f,d='final': cv2.imread(f'renders/m5/look/{d}/S9.8/{f}.png')[:,:,:3]
c=lambda a,x0,y0,w: cv2.resize(a[y0:y0+w*9//16,x0:x0+w],(960,540),interpolation=cv2.INTER_CUBIC)
g=lambda a: np.clip(a.astype(np.float32)*1.5,0,255).astype(np.uint8)
A=[]
for f in (5542,5548,5554,5560,5566,5573,5578,5583,5588,5594,5600,5607):
    q=cv2.resize(g(c(r(f),620,360,560)),(640,360)); cv2.putText(q,str(f),(6,18),0,.5,(255,255,255),1); A.append(q)
cv2.imwrite('/tmp/claude-1000/s/302920549350/scratchpad/st/ms.jpg',np.vstack([np.hstack(A[i:i+3]) for i in (0,3,6,9)]),[1,92])
