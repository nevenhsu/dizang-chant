import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import numpy as np
from seg2 import load,bands,FS
def syl3(x):
    """returns [(start, voiced_onset, end)]*4 in seconds, or None"""
    L,H=bands(x); n=len(L)
    act=np.where(L>L.max()-40)[0]; on,off=act[0],act[-1]+1
    r=np.convolve(H-L,np.ones(3)/3,'same')
    cand=(r>-6)&(np.arange(n)>on+5)&(np.arange(n)<off-3)
    regs=[];i=0
    while i<n:
        if cand[i]:
            j=i
            while j<n and cand[j]: j+=1
            regs.append((i,j,r[i:j].max())); i=j
        else: i+=1
    # merge close regions
    m=[]
    for a,b,v in regs:
        if m and a-m[-1][1]<=2: m[-1]=(m[-1][0],b,max(v,m[-1][2]))
        else: m.append((a,b,v))
    m=[g for g in m if g[1]-g[0]>=2]
    if len(m)<3: return None
    m=sorted(sorted(m,key=lambda g:-g[2])[:3])
    st=[on]+[g[0] for g in m]; vo=[on]+[g[1] for g in m]; en=[g[0] for g in m]+[off]
    return [(st[k]*0.01,vo[k]*0.01,en[k]*0.01) for k in range(4)]
if __name__=="__main__":
    for f in sys.argv[1:]:
        s=syl3(load(f)); 
        if s is None: print("bad",f.split('/')[-1]); continue
        d=[round(e-a,2) for a,v,e in s]; c=[round(v-a,2) for a,v,e in s]
        ok=all(0.1<=x<=0.55 for x in d)
        print("OK " if ok else "bad", f.split('/')[-1], "syl",d,"cons",c)
