# dyneq.py IN OUT : STFT dynamic EQ (circular, seamless). Tames 2-3.5k peaks and 4.5-10k sibilance.
import sys,numpy as np,soundfile as sf
x,fs=sf.read(sys.argv[1]); N=len(x); n=2048; h=512
X=np.concatenate([x[-n:],x,x[:n]])           # circular padding keeps the loop seamless
win=np.hanning(n); f=np.fft.rfftfreq(n,1/fs)
out=np.zeros_like(X); norm=np.zeros(len(X))
B1=(f>=2000)&(f<3600); B2=(f>=4500)&(f<10000); BA=f<10000
def soft(r,thr,maxcut): # gain in dB when band share r exceeds thr
    over=10*np.log10(max(r,1e-9)/thr); return -min(maxcut,max(0,over)*0.8)
for i in range(0,len(X)-n,h):
    fr=X[i:i+n]*win[:,None]; S=np.fft.rfft(fr,axis=0); P=(np.abs(S)**2).sum(1)
    tot=P[BA].sum()+1e-12
    g=np.ones(len(f))
    g1=10**(soft(P[B1].sum()/tot,0.015,7)/20); g2=10**(soft(P[B2].sum()/tot,0.003,9)/20)
    g[B1]=g1; g[B2]=g2; g[f>=10000]=min(g2,10**(-4/20))
    g=np.convolve(g,np.ones(9)/9,'same')
    out[i:i+n]+=np.fft.irfft(S*g[:,None],n,axis=0)*win[:,None]; norm[i:i+n]+=win**2
y=(out/np.maximum(norm,1e-6)[:,None])[n:n+N]
sf.write(sys.argv[2],y,fs,subtype="PCM_24")
