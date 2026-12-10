# clicks.py files... : count click-like transients (2nd-difference spikes vs local level) and HF noise share
import sys,warnings;warnings.filterwarnings("ignore"); sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import numpy as np
from seg2 import load,FS
for f in sys.argv[1:]:
    x=load(f); x=x/ (np.abs(x).max()+1e-9)
    d2=np.abs(np.diff(x,2)); w=int(0.01*FS)
    loc=np.sqrt(np.convolve(x**2,np.ones(w)/w,'same'))[1:-1]+1e-4
    r=d2/loc; spikes=np.where(r>6)[0]
    # merge spikes within 5 ms
    ev=0; last=-10**9
    for s in spikes:
        if s-last>int(0.005*FS): ev+=1
        last=s
    S=np.abs(np.fft.rfft(x))**2; fq=np.fft.rfftfreq(len(x),1/FS)
    print(f"{f.split('/')[-2]+'/'+f.split('/')[-1]:38s} clicks/10s {ev/(len(x)/FS)*10:6.1f}   HF>8k {100*S[fq>8000].sum()/S.sum():5.2f}%")
