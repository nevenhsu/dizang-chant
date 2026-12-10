# sasoft.py IN OUT : soften HF (>3 kHz) around the 薩 onset in every line of a 4.8 s cycle (circular, seamless)
import sys,numpy as np,soundfile as sf
x,fs=sf.read(sys.argv[1]); N=len(x); n=1024; h=256
P=np.array([0.22,0.31,0.20,0.27]); od=P/P.sum()*1.08; ost=np.concatenate([[0],np.cumsum(od)])
X=np.concatenate([x[-n:],x,x[:n]]); win=np.hanning(n); f=np.fft.rfftfreq(n,1/fs)
out=np.zeros_like(X); norm=np.zeros(len(X))
hf=np.clip((f-2500)/1000,0,1)                       # 0 below 2.5k -> 1 above 3.5k
for i in range(0,len(X)-n,h):
    t=((i+n/2-n)/fs)%4.8; u=t%1.2; s0=ost[3]
    d=u-s0                                          # seconds from 薩 slot start
    a=np.clip(min((d+0.08)/0.04,(0.30-d)/0.05),0,1) # ramp in from -80 ms, out by +300 ms
    g=10**(-10*a*hf/20)
    S=np.fft.rfft(X[i:i+n]*win[:,None],axis=0)
    out[i:i+n]+=np.fft.irfft(S*g[:,None],n,axis=0)*win[:,None]; norm[i:i+n]+=win**2
y=(out/np.maximum(norm,1e-6)[:,None])[n:n+N]; sf.write(sys.argv[2],y,fs,subtype="PCM_24")
