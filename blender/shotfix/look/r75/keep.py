"""keep.py <render dir> <take dir>...: is the recorded dance kept? Optical flow of the render against the take, frame by frame, where the render moves: the share of its movement kept (projection), the share added across it, for the couple and for the crowd; and the couple's heads: the render's head followed in both (template), how far apart they drift and shake, in pixels at 1280"""
import sys, cv2, numpy as np
from concurrent.futures import ProcessPoolExecutor
F=list(range(1796,1916))
def g(d,f): i=cv2.resize(cv2.cvtColor(cv2.imread(f'{d}/{f:04d}.png')[:,:,:3],cv2.COLOR_BGR2GRAY),(1280,720),interpolation=cv2.INTER_AREA); return cv2.GaussianBlur(cv2.createCLAHE(3,(8,8)).apply(i),(0,0),1)
def one(a):
    d,f=a; dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); return dis.calc(g(d,f),g(d,f+2),None)
def fl(ex,d): return list(ex.map(one,[(d,f) for f in F[:-2:2]],chunksize=4))
if __name__=='__main__':
    cv2.setNumThreads(1)
    with ProcessPoolExecutor(12) as ex:
        A=fl(ex,sys.argv[1])
        for t in sys.argv[2:]:
            B=fl(ex,t); r={}
            for n,(x0,x1,y0,y1) in {'couple':(400,880,85,575),'crowd left':(0,400,100,480),'crowd right':(880,1280,100,520)}.items():
                k=[];o=[]
                for a,b in zip(A,B):
                    a_,b_=a[y0:y1,x0:x1],b[y0:y1,x0:x1]; m=np.hypot(*np.moveaxis(a_,2,0)); w=m>1.0
                    if w.sum()<400: continue
                    s=(a_[w]*b_[w]).sum()/(a_[w]**2).sum(); k.append(s); o.append(np.sqrt(((b_[w]-s*a_[w])**2).sum()/(a_[w]**2).sum()))
                r[n]=(round(float(np.median(k)),2),round(float(np.median(o)),2))
            print(t,'kept, off:',r)
