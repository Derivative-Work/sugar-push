# the new master against the last one: lag, level per 2 s, and what changed (the difference signal)
import sys, numpy as np, soundfile as sf, json
a,sr=sf.read('audio/track/sugar-push-master-2026-12-29.wav'); b,_=sf.read(sys.argv[1]); print(a.shape,b.shape,sr,'peak',20*np.log10(abs(a).max()),20*np.log10(abs(b).max()))
A=a.mean(1);B=b.mean(1); lags=[]
for t in range(4,250,12):
    x=A[t*sr:(t+4)*sr]; y=B[t*sr:(t+4)*sr]; n=2*len(x); c=np.fft.irfft(np.fft.rfft(y,n)*np.conj(np.fft.rfft(x,n))); k=int(c.argmax()); lags.append(k if k<n//2 else k-n)
print('lags',lags)
db=lambda s:20*np.log10(np.sqrt((s**2).mean())+1e-9)
prev=[]
for t in np.arange(0,256,.5):
    i=slice(int(t*sr),int((t+.5)*sr)); g=(A[i]@B[i])/((A[i]@A[i])+1e-12); r=B[i]-g*A[i]
    prev.append((t,db(A[i]),db(B[i]),db(r)-db(B[i]),20*np.log10(abs(g)+1e-9)))
prev=np.array(prev); print('gain of the common part, median dB',np.median(prev[:,4])); 
ch=prev[prev[:,3]>-20]; print('half seconds that differ by more than -20 dB:'); print([ (float(r[0]),round(r[3],1),round(r[2]-r[1],1)) for r in ch])
