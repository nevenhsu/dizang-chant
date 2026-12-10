# harmclean.py IN OUT [cut_db] : remove breath / hiss between the harmonics of sung vowels.
# No resynthesis (WORLD sounds electronic): the original STFT is kept and only bins that lie
# between harmonics of the measured f0 are turned down. Consonants and gaps (unvoiced) are untouched.
import sys,os,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pyworld as pw,soundfile as sf
from seg2 import load,FS
def clean(x,male=False,cut=20.0):
  fl,fh=(60,300) if male else (120,600)
  f0,t=pw.harvest(x,FS,f0_floor=fl,f0_ceil=fh,frame_period=5); f0=pw.stonemask(x,f0,t,FS)
  n=4096 if male else 2048; h=n//8; win=np.hanning(n); f=np.fft.rfftfreq(n,1/FS)
  floor=10**(-cut/20); LO=300; HI=7000                 # leave the fundamental region and the (already low-passed) top alone
  X=np.concatenate([np.zeros(n),x,np.zeros(n)]); y=np.zeros_like(X); ws=np.zeros_like(X)
  starts=range(0,len(X)-n,h); G=np.ones((len(starts),len(f)))
  for j,i in enumerate(starts):                         # 1) gain mask per frame (in dB)
      c=(i+n/2-n)/FS; k=int(round(c*200))
      lo,hi=max(0,k-4),min(len(f0),k+5); fv=f0[lo:hi]
      if len(fv) and (fv>0).all():                      # steadily voiced around this frame
          f0c=f0[min(max(k,0),len(f0)-1)]; d=np.abs(f/f0c-np.round(f/f0c))*f0c   # Hz to nearest harmonic
          tol=np.maximum(0.2*f0c,0.012*f)                 # harmonic half-width: window main lobe + pitch drift at high harmonics
          g=np.clip(1-(d-tol)/(0.5*tol),0,1); g=floor+(1-floor)*g
          g[(f<LO)|(f>HI)]=1.0; G[j]=g
  # 2) smooth the mask over time (~70 ms) and a little over frequency: a mask that flickers frame to frame
  #    is heard as chirping "musical noise" (MSMOOTH frames; 0 = off, the first FG-b version)
  M=int(os.environ.get("MSMOOTH","24"))
  if M>1:
      L=20*np.log10(G); kt=np.hanning(M+2)[1:-1]; kt/=kt.sum()
      L=np.apply_along_axis(lambda v:np.convolve(np.pad(v,M,mode='edge'),kt,'same')[M:-M],0,L)
      kf=np.array([.25,.5,.25]); L=np.apply_along_axis(lambda v:np.convolve(v,kf,'same'),1,L); G=10**(L/20)
  for j,i in enumerate(starts):                         # 3) apply
      S=np.fft.rfft(X[i:i+n]*win)*G[j]
      y[i:i+n]+=np.fft.irfft(S,n)*win; ws[i:i+n]+=win**2
  y=(y/np.maximum(ws,1e-6))[n:n+len(x)]
  return y
if __name__=="__main__":   # used by layer_filters.py post (women, 20 dB); CLI for tests
    inp,o=sys.argv[1],sys.argv[2]; x=load(inp)
    sf.write(o,clean(x,"seed_" in os.path.basename(inp),float(sys.argv[3]) if len(sys.argv)>3 else 20.0),FS,subtype="PCM_24")
