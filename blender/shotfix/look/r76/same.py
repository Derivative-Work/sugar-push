"""same.py: is the upload file cut G? 60 frames spread over the film from both files, compared (mean difference of 8-bit values), and the sound's sample difference"""
import subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
A,B='renders/m5/look/reel/rough_g.mp4','renders/release/sugar-push_1080p.mp4'
def fr(j):
    p,t=j; r=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.4f}','-i',p,'-frames:v','1','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout; return np.frombuffer(r,np.uint8).astype(np.float32)
T=[(f+.5)/30 for f in np.linspace(3,8440,60).astype(int)]
with ThreadPoolExecutor(6) as ex: a=list(ex.map(fr,[(A,t) for t in T])); b=list(ex.map(fr,[(B,t) for t in T]))
d=[float(np.abs(x-y).mean()) for x,y in zip(a,b)]; print('frames',len(d),'mean difference %.2f, largest %.2f at %.1f s'%(np.mean(d),max(d),T[int(np.argmax(d))]))
s=[np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-vn','-ac','1','-ar','8000','-f','s16le','-'],capture_output=True).stdout,np.int16).astype(np.float32) for p in (A,B)]; n=min(map(len,s)); print('sound: correlation %.5f, length %d and %d'%(np.corrcoef(s[0][:n],s[1][:n])[0,1],len(s[0]),len(s[1])))
