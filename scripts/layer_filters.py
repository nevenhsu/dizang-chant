# layer_filters.py pre|post : per-layer cleanup around DeepFilterNet
#   pre : clean/X.wav -> clean/v_X.wav   men low-passed at 4 kHz, Evie gated (her gaps had a high noise floor)
#   post: dfn/X.wav   -> dfn/w_X.wav     women low-passed 6 kHz, men 4 kHz, every layer gated between syllables,
#                                        women: breath between harmonics -20 dB (harmclean)
#   lp  : dfn/w_X.wav in place          low-pass again after SRS (SRS regrows the highs the earlier low-pass removed;
#                                        men 6-9k -59 -> -21 dB, heard as noise when turned up). LP_FEM / LP_MEN Hz (0 = skip)
#   cons: dfn/w_X.wav in place          consonant hiss (s of 薩, aspiration of 菩) down CONS_DB above 2.5 kHz, only in unvoiced
#                                        frames (3-12k energy > 100-1000 Hz); SRS made it 4-11 dB louder than before. 0 = skip
import sys,os,numpy as np,soundfile as sf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from seg2 import load,FS
from paths import WORK
from harmclean import clean
PRE=os.environ.get("PREFIX","")   # "i_" = intro layers (built with INTRO=1)
LAYERS=[PRE+n for n in "fem_Elena fem_Isla fem_Evie fem_Faye fem_Una seed_Nolan seed_Ian seed_Dylan".split()]
def lp(y,fc):
    Y=np.fft.rfft(y); f=np.fft.rfftfreq(len(y),1/FS); return np.fft.irfft(Y/np.sqrt(1+(f/fc)**8),len(y))
def gate(y,thr_db,floor,smooth):
    w=int(0.02*FS); e=np.sqrt(np.convolve(y**2,np.ones(w)/w,'same')); ref=np.percentile(e,90)
    g=np.clip((20*np.log10(e/ref+1e-12)-thr_db)/10,0,1); g=np.convolve(g,np.ones(smooth*w)/(smooth*w),'same'); return y*(floor+(1-floor)*g)
stage=sys.argv[1]
for n in LAYERS:
    if stage=="pre":
        y=load(f"{WORK}/clean/{n}.wav")
        if "seed_" in n: y=lp(y,4000)
        if n.endswith("fem_Evie"): y=gate(y,-38,0.1,1)
        sf.write(f"{WORK}/clean/v_{n}.wav",y,FS,subtype="PCM_24")
    elif stage=="cons":
        cd=float(os.environ.get("CONS_DB","0")); CONS_R=float(os.environ.get("CONS_R","0.25"))
        if cd>0:
            y=load(f"{WORK}/dfn/w_{n}.wav"); N=1024; H=256; w=np.hanning(N); f=np.fft.rfftfreq(N,1/FS)
            pad=np.concatenate([np.zeros(N),y,np.zeros(N)]); idx=np.arange(0,len(pad)-N,H)
            S=np.stack([np.fft.rfft(pad[i:i+N]*w) for i in idx]); P=np.abs(S)**2
            unv=(P[:,(f>=3000)&(f<12000)].sum(1)>CONS_R*P[:,(f>=100)&(f<1000)].sum(1)).astype(float)   # CONS_R 0.25: same test as the mix ducking (catches aspiration over a vowel onset)
            unv=np.convolve(unv,np.hanning(9)/np.hanning(9).sum(),'same')            # ~25 ms smoothing: no gain flicker
            shelf=np.clip(np.log2(np.maximum(f,1)/2500)+1,0,1)                       # 0 below 1.25 kHz, full from 2.5 kHz
            g=10**(-cd*unv[:,None]*shelf[None,:]/20)
            Y=np.fft.irfft(S*g,N,axis=1)*w; out=np.zeros(len(pad)); nrm=np.zeros(len(pad))
            for k,i in enumerate(idx): out[i:i+N]+=Y[k]; nrm[i:i+N]+=w**2
            sf.write(f"{WORK}/dfn/w_{n}.wav",(out/np.maximum(nrm,1e-6))[N:N+len(y)],FS,subtype="PCM_24")
    elif stage=="lp":
        fc=float(os.environ.get("LP_FEM" if "fem_" in n else "LP_MEN","0"))
        if fc>0: y=load(f"{WORK}/dfn/w_{n}.wav"); sf.write(f"{WORK}/dfn/w_{n}.wav",lp(y,fc),FS,subtype="PCM_24")
    else:
        y=load(f"{WORK}/dfn/{n}.wav"); y=gate(lp(y,6000 if "fem_" in n else 4000),-35,0.05,2)
        hc=float(os.environ.get("HARM_CUT","0"))   # HA-b: off (was FG-b 20 dB); deepens the gaps between harmonics = "electric" buzz (see LESSONS)
        if "fem_" in n and hc>0: y=clean(y,cut=hc)     # breath between harmonics down hc dB; men skipped: pitch too unsteady
        sf.write(f"{WORK}/dfn/w_{n}.wav",y,FS,subtype="PCM_24")
