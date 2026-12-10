# noise.py FILE... : noise report for a stereo file. Run on every listening file, before and after a change.
#   blips/s  short isolated time-frequency peaks in 1.5-7 kHz (chirps, "吱吱喳喳")
#   clicks/s sample-step outliers (clicks, pops)
#   hiss>7k  energy above 7 kHz relative to the whole (dB)
#   gap      "electric buzz" (電磁聲): how deep the gaps between harmonics are on sung vowels, 3-6 kHz (95th vs 20th
#            percentile, dB). Deeper = too clean, synth-like. Matches the creator's ear (GW/GY): Seed-VC alone 27-29,
#            SRS once 23.9, SRS twice 23.3 (more natural). On dry layers use 1-3 kHz (GAP=1-3): reverb fills the gaps.
#   Report blips BEFORE deblip: deblip uses the same detector, so after it every file reads ~2/s.
import sys,os,numpy as np,soundfile as sf
def blips(x,fs,lo=1500,hi=7000):
    n=1024;h=256;w=np.hanning(n);f=np.fft.rfftfreq(n,1/fs); sel=(f>=lo)&(f<hi)
    L=20*np.log10(np.array([np.abs(np.fft.rfft(x[i:i+n]*w))[sel] for i in range(0,len(x)-n,h)])+1e-9)
    nb=np.maximum(np.roll(L,2,0),np.roll(L,-2,0)); fn=np.maximum(np.roll(L,3,1),np.roll(L,-3,1))
    return ((L-nb>12)&(L-fn>12)&(L>np.percentile(L,99)-60)).sum()/(len(x)/fs)
GLO,GHI=[float(v)*1000 for v in os.environ.get("GAP","3-6").split("-")]
def gap(x,fs):
    n=2048;h=256;w=np.hanning(n);f=np.fft.rfftfreq(n,1/fs)
    F=np.array([np.abs(np.fft.rfft(x[i:i+n]*w))**2 for i in range(0,len(x)-n,h)]); lo=F[:,(f>=100)&(f<1000)].sum(1); v=lo>np.percentile(lo,60)
    L=10*np.log10(F[v][:,(f>=GLO)&(f<GHI)]+1e-12); return np.mean(np.percentile(L,95,1)-np.percentile(L,20,1))
for p in sys.argv[1:]:
    x,fs=sf.read(p,always_2d=True); m=x.mean(1)
    d=np.abs(np.diff(m)); med=np.convolve(d,np.ones(441)/441,'same'); clicks=((d>8*med+1e-4)&(d>0.01)).sum()/(len(m)/fs)
    X=np.abs(np.fft.rfft(m))**2; f=np.fft.rfftfreq(len(m),1/fs); hiss=10*np.log10(X[f>7000].sum()/X[f>80].sum())
    print(f"{p.split('/')[-1]:24s} blips/s {blips(m,fs):5.1f}  clicks/s {clicks:5.2f}  hiss>7k {hiss:6.1f} dB  gap {gap(m,fs):5.1f} dB")
