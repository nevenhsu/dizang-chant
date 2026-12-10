# measure note per syllable on actual layout: last 40% of each syllable (landing pitch)
import sys,warnings;warnings.filterwarnings("ignore"); sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import numpy as np,pyworld as pw
from seg2 import load,FS
N=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
P=np.array([0.22,0.31,0.20,0.27]); od=P/P.sum()*1.08; ost=np.concatenate([[0],np.cumsum(od)])
x=load(sys.argv[1]); f0,t=pw.harvest(x,FS,f0_floor=60,f0_ceil=500,frame_period=5)
r=[]
for li in range(4):
  for k in range(4):
    a=4.8+li*1.2+ost[k]+0.2*od[k]; b=4.8+li*1.2+ost[k]+0.8*od[k]
    g=f0[int(a*200):int(b*200)]; g=g[g>0]
    if len(g)<2: r.append("."); continue
    m=round(69+12*np.log2(np.median(g)/440)); r.append(N[m%12]+str(m//12-1))
print(" ".join(f"{x:4}" for x in r))
