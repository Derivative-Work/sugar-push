"""textlook.py <out.jpg> <width> <cols> <frame>...: the new text layers over the finished pictures of a cut whose text is older (rough_b), for a look before the cut is made; the old text shows through where it changed"""
import sys,json,subprocess,cv2,numpy as np
from concurrent.futures import ThreadPoolExecutor
out,w,c=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); F=list(map(int,sys.argv[4:])); SL=[('slice1',0),('slice2',2397),('slice3',4467),('slice4',5782)]
def rd(p,t,fmt,n):
    r=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.4f}','-i',p,'-frames:v','1','-f','rawvideo','-pix_fmt',fmt,'-'],capture_output=True).stdout; return np.frombuffer(r,np.uint8).reshape(1080,1920,n).astype(np.float32)
def g(f):
    k,s0=[x for x in SL if x[1]<=f][-1]; im=rd('renders/m5/look/reel/rough_b.mp4',f/30,'bgr24',3); o=rd(f'renders/m5/animatic/overlays_full/{k}_overlay.mov',(f-s0)/30,'bgra',4); a=o[:,:,3:]/255
    im=cv2.resize(np.clip(im*(1-a)+o[:,:,:3]*a,0,255).astype(np.uint8),(w,w*9//16),interpolation=cv2.INTER_AREA); cv2.putText(im,str(f),(6,18),0,.5,(0,255,255),1); return im
with ThreadPoolExecutor(6) as ex: T=list(ex.map(g,F))
while len(T)%c: T.append(T[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(T[i:i+c]) for i in range(0,len(T),c)]),[1,90])
