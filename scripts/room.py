# room.py : the one temple hall every sound is placed in (voices in mix.py / intro_nat.py, bowl + yinqing + space in render.py).
#   hall_ir: discrete wall/pillar reflections 12-90 ms + a warm pre-delayed tail (highs die faster), RT = ROOM_RT s.
#   ROOM=hall uses it everywhere; ROOM=old keeps the earlier separate reverbs (mix 1.8 s, HALL 3.0 s, SPACE 2.4 s, bowl 1.8 s).
import os,numpy as np
FS=44100
ROOM=os.environ.get("ROOM","hall"); ROOM_RT=float(os.environ.get("ROOM_RT","3.0"))   # hall: GO-a/GP-b chosen; old = earlier stacked reverbs
def warm_ir(rt=2.2,seed=5,lp=4500):
    n=int(rt*1.5*FS); t=np.arange(n)/FS; Z=np.fft.rfft(np.random.default_rng(seed).standard_normal(n)); fz=np.fft.rfftfreq(n,1/FS)
    r=np.zeros(n); edges=[0,250,500,1000,2000,4000,8000,22050]
    for a,b in zip(edges[:-1],edges[1:]):
        fc=np.sqrt(max(a,60)*b); rtb=rt*min(1.0,(1000/fc)**0.45) if fc>1000 else rt
        r+=np.fft.irfft(Z*((fz>=a)&(fz<b)),n)*np.exp(-6.9*t/rtb)
    R=np.fft.rfft(r); R/=np.sqrt(1+(fz/lp)**4); r=np.fft.irfft(R,n); r[:int(0.02*FS)]=0; return r/np.sqrt(np.sum(r**2))
ROOM_ER=float(os.environ.get("ROOM_ER","0.8"))   # weight of the discrete early reflections (12-90 ms) in the voice hall; 0 = tail only
def hall_ir(seed,rt=None,er_w=None):
    er_w=ROOM_ER if er_w is None else er_w
    rt=rt or ROOM_RT; rng=np.random.default_rng(seed); n=int(rt*1.5*FS); er=np.zeros(n)
    for tt in np.sort(rng.uniform(0.012,0.09,16)):
        er[int(tt*FS)]+=rng.choice([-1,1])*np.exp(-tt/0.045)*rng.uniform(0.6,1)
    k=np.hanning(int(0.0008*FS)+2); er=np.convolve(er,k/k.sum(),'same'); er/=np.sqrt(np.sum(er**2))
    tail=np.roll(warm_ir(rt=rt,seed=seed),int(0.015*FS)); tail[:int(0.035*FS)]=0; tail/=np.sqrt(np.sum(tail**2))
    r=er_w*er+tail
    H=np.abs(np.fft.rfft(r,1<<18))**2; f=np.fft.rfftfreq(1<<18,1/FS)
    return r/np.sqrt(H[(f>=200)&(f<4000)].mean())   # unit gain in the voice band (unit energy alone gave ~+10 dB on voices and bowl)
SEEDS=(53,71)   # L, R
def conv(x,h):
    N=len(x)+len(h); M=1<<(N-1).bit_length(); return np.fft.irfft(np.fft.rfft(x,M)*np.fft.rfft(h,M),M)[:len(x)]
