# declick.py IN OUT : repair short spikes (interpolate), gentle >9 kHz shelf
import sys,warnings;warnings.filterwarnings("ignore"); sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import numpy as np,soundfile as sf
from seg2 import load,FS
x=load(sys.argv[1]); y=x.copy()
d2=np.abs(np.diff(x,2)); w=int(0.01*FS)
loc=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same'))[1:-1]+1e-4
bad=np.where(d2/loc>6)[0]+1
mask=np.zeros(len(x),bool)
for b in bad: mask[max(0,b-12):b+12]=True
idx=np.arange(len(x)); good=~mask
y[mask]=np.interp(idx[mask],idx[good],x[good])
S=np.fft.rfft(y); f=np.fft.rfftfreq(len(y),1/FS)
H=np.where(f>9000,10**(-9/20),1.0); H=np.where((f>7000)&(f<=9000),10**(-9*(f-7000)/2000/20),H)
y=np.fft.irfft(S*H,len(y)); y=y/np.abs(y).max()*0.7
sf.write(sys.argv[2],y,FS,subtype="PCM_16")
