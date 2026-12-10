import sys,warnings;warnings.filterwarnings("ignore"); sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import numpy as np,pyworld as pw
from seg2 import load,FS
x=load(sys.argv[1]); f0,t=pw.harvest(x,FS,f0_floor=150,f0_ceil=500,frame_period=5)
P=np.array([0.22,0.31,0.20,0.27]); od=P/P.sum()*1.08; ost=np.concatenate([[0],np.cumsum(od)])
out=[]
for li in range(4):
  for k in range(4):
    a=li*1.2+ost[k]+0.2*od[k]; b=li*1.2+ost[k]+0.8*od[k]; g=f0[int(a*200):int(b*200)]; g=g[g>0]
    out.append(f"{np.median(g):.0f}" if len(g) else ".")
print(" ".join(out))
