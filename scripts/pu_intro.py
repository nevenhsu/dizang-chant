# pu_intro.py FILE... : in place, intro layers (w_i_*) only. Chosen HD-b: MODE=hf PU_DB=8.
# extra cut on the aspiration of 菩 in the intro layers (w_i_*), only inside each line's 菩 syllable
# MODE=mask: unvoiced-frame mask (CONS_R 0.1) -PU_DB above 2.5k ; MODE=hf: whole syllable -PU_DB above 2.5k
import os,sys,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import timing
db=float(os.environ.get("PU_DB","8")); mode=os.environ.get("MODE","hf")
for p in sys.argv[1:]:
    y,FS=sf.read(p); N=1024;H=256;w=np.hanning(N);f=np.fft.rfftfreq(N,1/FS)
    pad=np.concatenate([np.zeros(N),y,np.zeros(N)]); idx=np.arange(0,len(pad)-N,H); tc=(idx+N/2-N)/FS
    S=np.stack([np.fft.rfft(pad[i:i+N]*w) for i in idx]); P=np.abs(S)**2
    win=np.zeros(len(idx))
    for t0,_,d in timing.lines(True):
        st=t0+np.concatenate([[0],np.cumsum(d)]); win[(tc>=st[2]-0.03)&(tc<st[3])]=1
    m=(P[:,(f>=3000)&(f<12000)].sum(1)>0.1*P[:,(f>=100)&(f<1000)].sum(1)).astype(float) if mode=="mask" else np.ones(len(idx))
    m=np.convolve(m*win,np.hanning(9)/np.hanning(9).sum(),'same')
    shelf=np.clip(np.log2(np.maximum(f,1)/2500)+1,0,1); g=10**(-db*m[:,None]*shelf[None,:]/20)
    Y=np.fft.irfft(S*g,N,axis=1)*w; out=np.zeros(len(pad)); nrm=np.zeros(len(pad))
    for k,i in enumerate(idx): out[i:i+N]+=Y[k]; nrm[i:i+N]+=w**2
    sf.write(p,(out/np.maximum(nrm,1e-6))[N:N+len(y)],FS,subtype="PCM_24")
