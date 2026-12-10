# deblip.py IN OUT [T_DB=6, FR-c] : final noise clean-up, run on every output (preview or full).
# Finds short isolated time-frequency peaks ("chirps", musical noise) in 1.2-9 kHz that stand T_DB above
# both their time neighbours (+-2 frames, ~12 ms) and frequency neighbours (+-3 bins, ~130 Hz) and lowers
# each one to its neighbours' level. Phase is kept; steady tones (bowls, voice harmonics) and broadband
# attacks (yinqing) are not isolated in both directions, so they pass. Processed in blocks to bound memory.
import sys,numpy as np,soundfile as sf
N=1024; H=256; LO,HI=1200,9000
def clean(x,fs,T=6.0):   # FR-c (strong)
    w=np.hanning(N); f=np.fft.rfftfreq(N,1/fs); sel=(f>=LO)&(f<HI)
    pad=np.concatenate([np.zeros(N),x,np.zeros(N)])
    idx=np.arange(0,len(pad)-N,H)
    S=np.stack([np.fft.rfft(pad[i:i+N]*w) for i in idx])
    M=np.abs(S); L=20*np.log10(M+1e-9)
    tn=np.maximum(np.roll(L,2,0),np.roll(L,-2,0))           # +-2 frames: +-1 overlaps the peak itself
    fn=np.maximum(np.roll(L,3,1),np.roll(L,-3,1))           # +-3 bins: closer bins are inside the window main lobe
    ref=np.percentile(L[:,sel],99)-60
    hit=(L-tn>T)&(L-fn>T)&(L>ref); hit[:,~sel]=False
    tgt=np.maximum(tn,fn)                                   # neighbours' level
    g=np.where(hit,10**((tgt-L)/20),1.0)
    out=np.zeros(len(pad)); nrm=np.zeros(len(pad))
    Y=np.fft.irfft(S*g,N,axis=1)*w
    for k,i in enumerate(idx): out[i:i+N]+=Y[k]; nrm[i:i+N]+=w**2
    return (out/np.maximum(nrm,1e-6))[N:N+len(x)], hit.sum()
def run(x,fs,T=6.0,B=1<<20):
    y=np.zeros_like(x); P=8*N; tot=0
    for c in range(x.shape[1]):
        for a in range(0,len(x),B):
            s=max(0,a-P); e=min(len(x),a+B+P)
            z,n=clean(x[s:e,c],fs,T); y[a:min(a+B,len(x)),c]=z[a-s:a-s+min(B,len(x)-a)]; tot+=n
    return y,tot
if __name__=="__main__":
    x,fs=sf.read(sys.argv[1],always_2d=True); T=float(sys.argv[3]) if len(sys.argv)>3 else 6.0
    y,n=run(x,fs,T); info=sf.info(sys.argv[1])
    sf.write(sys.argv[2],y,fs,subtype=info.subtype)
    print(f"deblip: {n} peaks lowered ({n/(len(x)/fs)/x.shape[1]:.1f}/s per channel)")
