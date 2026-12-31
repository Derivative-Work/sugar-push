import cv2,numpy as np,glob,json,os
O='renders/m5/look58/ringid/'; F=("Index","Middle","Ring","Pinky"); T={}
for l in open('scratch/m5_review/r58/ringshots.txt'):
    s=l.split()[0]; P=sorted(glob.glob(f'{O}{s}/ids/{s}/*.png'))
    if not P: print(s,'none'); continue
    A=np.zeros((2,8,len(P)))
    for i,p in enumerate(P):
        im=cv2.imread(p); im=im[:,:,:3]; b=im[...,0]>150
        for w,g in ((0,110),(1,220)):
            m=b&(np.abs(im[...,2].astype(int)-g)<25); v=im[...,1][m].astype(int)
            for k in range(8): A[w,k,i]=((np.abs(v-(40+25*k))<9).sum())
    A*=(1920/im.shape[1])**2; T[s]=A
    for w,n in ((1,'his'),(0,'hers')):
        print(f'{s:6s} {n:5s}',' '.join(f'{"LR"[k//4]}{F[k%4][:3]} {np.sort(A[w,k])[-3:].mean():4.0f}/{(A[w,k]>=25).mean()*100:3.0f}%' for k in range(8)))
