# mix.py OUT wet rt file:gain:pan ...   (each file = 3 cycles of 4.8s; outputs a seamless 14.4 s loop of all three, or FULL=0: the middle cycle)
import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import numpy as np,soundfile as sf
from seg2 import load,FS
from depth import place
import room
out,wet,rt=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); CY=int(4.8*FS)
L=np.zeros(3*CY);R=np.zeros(3*CY); SL=np.zeros(3*CY);SR=np.zeros(3*CY); rng=np.random.default_rng(7)
for spec in sys.argv[4:]:
    parts=spec.split(":"); f,g,p=parts[0],float(parts[1]),float(parts[2]); lead=len(parts)>3 and parts[3]=="lead"
    x=load(f)[:3*CY]; x=np.pad(x,(0,3*CY-len(x))); x=x/np.sqrt(np.mean(x[CY:2*CY]**2))
    if not lead:  # duck unvoiced consonants (hiss) by ~15 dB
        hop=441; nfr=len(x)//hop; gain=np.ones(nfr)
        for i in range(nfr):
            fr=x[i*hop:i*hop+1024]
            if len(fr)<1024: break
            S=np.abs(np.fft.rfft(fr*np.hanning(1024)))**2; fq=np.fft.rfftfreq(1024,1/FS)
            lo=S[(fq>80)&(fq<1000)].sum(); hi=S[fq>3000].sum()
            gain[i]=float(__import__("os").environ.get("DUCK","0.18")) if hi>lo*0.25 else 1.0
        gain=np.convolve(gain,np.ones(5)/5,'same'); x=x*np.repeat(gain,hop)[:len(x)] if len(np.repeat(gain,hop))>=len(x) else x*np.pad(np.repeat(gain,hop),(0,len(x)-len(gain)*hop),constant_values=1)
    x=np.roll(x,int(rng.uniform(-0.01,0.01)*FS))
    dx,sx=place(x,f,lead,FS)   # DEPTH: near/far per singer (direct vs reverb send)
    L+=dx*g*(1-p)/2; R+=dx*g*(1+p)/2; SL+=sx*g*(1-p)/2; SR+=sx*g*(1+p)/2
import os
FULL=os.environ.get("FULL","1")=="1"   # 1: loop all three sung cycles (14.4 s, less repetition); 0: middle cycle only (4.8 s)
if FULL: L,R,SL,SR=[np.tile(v,2) for v in (L,R,SL,SR)]   # two copies -> the reverb tail of the end wraps into the start
else:                                    # circular: replace outer cycles with copies of the middle so the loop is seamless
    mid=lambda s: np.tile(s[CY:2*CY],3)
    L,R,SL,SR=mid(L),mid(R),mid(SL),mid(SR)
n=int(rt*1.2*FS); t=np.arange(n)/FS; env=np.exp(-6.9*t/rt); res=[]
for ch,snd,s in ((L,SL,11),(R,SR,23)):
    import os
    if os.environ.get("WARM"):   # frequency-dependent decay: highs die faster, wet band-limited ~5 kHz
        nz=np.random.default_rng(s).standard_normal(n); Z=np.fft.rfft(nz); fz=np.fft.rfftfreq(n,1/FS)
        # build via STFT-free approach: sum of bands with own RT
        r=np.zeros(n); edges=[0,250,500,1000,2000,4000,8000,22050]
        for a,b in zip(edges[:-1],edges[1:]):
            fc=np.sqrt(max(a,60)*b); rtb=rt*min(1.0,(1000/fc)**0.45) if fc>1000 else rt
            bz=np.fft.irfft(Z*((fz>=a)&(fz<b)),n); r+=bz*np.exp(-6.9*t/rtb)
        R_=np.fft.rfft(r); R_*=1/np.sqrt(1+(fz/5000)**4); r=np.fft.irfft(R_,n)
        r[:int(0.025*FS)]=0
    else:
        r=np.random.default_rng(s).standard_normal(n)*env; r=np.convolve(r,np.ones(6)/6,'same'); r[:int(0.02*FS)]=0
    r/=np.sqrt(np.sum(r**2))
    if room.ROOM=="hall":   # one temple hall for everything: equal-power send, per-singer amount comes from depth.place
        w=room.conv(snd,room.hall_ir(room.SEEDS[s==23])); res.append(ch+w); continue   # reverb amount per singer set in depth.place
    m=len(ch)+n; N=1<<(m-1).bit_length(); w=np.fft.irfft(np.fft.rfft(snd,N)*np.fft.rfft(r,N),N)[:len(ch)]
    res.append((1-wet)*ch+wet*w)
st=np.stack([res[0][3*CY:6*CY],res[1][3*CY:6*CY]],1) if FULL else np.stack([res[0][2*CY:3*CY],res[1][2*CY:3*CY]],1)
# de-ess: gentle high shelf cut above ~5 kHz
F=np.fft.rfftfreq(len(st),1/FS); H=np.where(F>5000,10**(-6/20),1.0); H=np.where((F>3500)&(F<=5000),10**(-6*(F-3500)/1500/20),H)
st=np.stack([np.fft.irfft(np.fft.rfft(st[:,c])*H,len(st)) for c in range(2)],1); st=st/np.abs(st).max()*0.8
sf.write(out,st,FS,subtype="PCM_24"); print(out,len(st)/FS)
