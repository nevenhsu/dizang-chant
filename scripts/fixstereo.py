# fixstereo.py IN OUT : circular (seamless) L/R spectral balance + side-channel HF reduction
# PAD=1 (for renders, not loops): pad 1 s of silence each side so the end does not wrap into the start (click)
import sys,os,numpy as np,soundfile as sf
x,fs=sf.read(sys.argv[1]); PAD=fs if os.environ.get("PAD")=="1" else 0
x=np.pad(x,((PAD,PAD),(0,0))); N=len(x)
F=[np.fft.rfft(x[:,c]) for c in (0,1)]; f=np.fft.rfftfreq(N,1/fs)
# 1) L/R balance: 1/3-octave smoothed power ratio above 1 kHz, bring both channels to their mean
PL=np.abs(F[0])**2; PR=np.abs(F[1])**2; gl=np.ones_like(f); gr=np.ones_like(f)
edges=1000*2**(np.arange(0,4.6,1/3))
for a,b in zip(edges[:-1],edges[1:]):
    m=(f>=a)&(f<b); 
    if not m.any(): continue
    l=PL[m].sum(); r=PR[m].sum(); mean=(l+r)/2
    gl[m]=np.sqrt(mean/l); gr[m]=np.sqrt(mean/r)
k=np.ones(int(len(f)/2000)+1); k/=k.sum(); gl=np.convolve(gl,k,'same'); gr=np.convolve(gr,k,'same')
L=F[0]*gl; R=F[1]*gr
# 2) mid/side: side above 2.5 kHz -6 dB (smooth ramp 2-3 kHz)
M=(L+R)/2; S=(L-R)/2; ramp=np.clip((f-2000)/1000,0,1); S*=10**(-6*ramp/20)
y=np.stack([np.fft.irfft(M+S,N),np.fft.irfft(M-S,N)],1)[PAD:N-PAD]
sf.write(sys.argv[2],y,fs,subtype="PCM_24")
