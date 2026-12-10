import sys,numpy as np,soundfile as sf
from paths import WORK; D=WORK+"/var/"
x,fs=sf.read(D+"intro_raw.wav"); N=len(x)
DUR=[2.0,1.7,1.5,1.35,1.25]; ALL=DUR+[1.2]*2; TGT=np.concatenate([[0],np.cumsum(ALL)])
P=np.array([0.22,0.31,0.20,0.27]); od=P/P.sum()*1.08; ost=np.concatenate([[0],np.cumsum(od)]); W=[0.20,0.30,0.15,0.35]
SA=[TGT[L]+ost[3]+(ALL[L]-1.2)*sum(W[:3]) for L in range(len(ALL))]
SA+= [TGT[-1]+k*1.2+ost[3] for k in range(2)]
n=1024; h=256; X=np.concatenate([np.zeros((n,2)),x,np.zeros((n,2))]); win=np.hanning(n); f=np.fft.rfftfreq(n,1/fs)
out=np.zeros_like(X); norm=np.zeros(len(X)); hf=np.clip((f-2500)/1000,0,1)
for i in range(0,len(X)-n,h):
    t=(i+n/2-n)/fs; d=min((t-s for s in SA),key=abs)
    a=np.clip(min((d+0.08)/0.04,(0.30-d)/0.05),0,1); g=10**(-10*a*hf/20)
    S=np.fft.rfft(X[i:i+n]*win[:,None],axis=0); out[i:i+n]+=np.fft.irfft(S*g[:,None],n,axis=0)*win[:,None]; norm[i:i+n]+=win**2
y=(out/np.maximum(norm,1e-6)[:,None])[n:n+N]; sf.write(D+"intro_s.wav",y,fs,subtype="FLOAT")
