# psola2.py OUT IN octave  -> 3-cycle file: 16 lines (4.8s cycle) from one natural phrase; consonants unstretched
import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import numpy as np,pyworld as pw,soundfile as sf
from seg2 import load,FS
from seg3 import syl3
from timing import lines as layout,total
FP=5.0; LINE=1.2; FILL=1.08
DEV=[0.5,0.4,0.35,0.35]; CLIP=[0.12,0.07,0.05,0.05]
PROP=np.array([0.22,0.31,0.20,0.27])   # natural syllable proportions (avg of sources)
mel=[["A3","A3","A3","F#3"],["A3","A3","A3","B3"],["C#4","C#4","E4","C#4"],["B3","B3","C#4","B3"]]
NN={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
hz=lambda n:440*2**(((int(n[-1])+1)*12+NN[n[:-1]]-69)/12)
out,inp,octv=sys.argv[1],sys.argv[2],float(sys.argv[3])
x=load(inp); S=syl3(x)
f0,t=pw.harvest(x,FS,f0_floor=60,f0_ceil=600,frame_period=FP)
v=f0>0; idx=np.where(v)[0]
gi=np.interp(np.arange(len(f0)),idx,f0[idx]); i=0
while i<len(f0):
    if not v[i]:
        j=i
        while j<len(f0) and not v[j]: j+=1
        if i>0 and j<len(f0) and (j-i)*FP<=60: f0[i:j]=gi[i:j]
        i=j
    else: i+=1
F=lambda tau: f0[min(int(tau*1000/FP),len(f0)-1)]
# pitch marks (peaks, one per period) over voiced regions
marks=[]; p=0; N=len(x)
while p<N-1:
    fv=F(p/FS)
    if fv>0:
        T=int(FS/fv); a=p if not marks else marks[-1]+int(T*0.8); b=a+int(T*0.4)+1
        if b>=N: break
        if not marks or p-marks[-1]>2*T: a,b=p,p+T
        m=a+int(np.argmax(x[a:b])); marks.append(m); p=m+1
    else: p+=int(FS*0.002)
marks=np.array(marks)
# output syllable layout
def mapping(to,od,ost):  # output time within line -> (input time, syllable k); consonants 1:1, vowels absorb the rest
    k=min(int(np.searchsorted(ost,to,side='right')-1),3); s,vo,e=S[k]; u=to-ost[k]
    c=min(vo-s,od[k]*0.5)
    if u<c: return s+u,k
    return vo+(u-c)/(od[k]-c)*(e-vo),k
def dev_at(tau,k):
    s,vo,e=S[k]; a,b=int(vo*1000/FP),max(int(e*1000/FP),int(vo*1000/FP)+2)
    seg=f0[a:b]; seg=seg[seg>0]
    if len(seg)<3 or F(tau)<=0: return 1.0
    ref=np.median(seg)
    return float(np.exp(np.clip(DEV[k]*np.log(F(tau)/ref),-CLIP[k],CLIP[k])))
lines=[[hz(n)*octv for n in l] for l in mel]
NOUT=int(total()*FS); y=np.zeros(NOUT+FS); ws=np.zeros_like(y)
for base,li,od in layout():
    notes=lines[li]; ost=np.concatenate([[0],np.cumsum(od)])[:-1]; fill=od.sum(); to=0.0
    while to<fill:
        tau,k=mapping(to,od,ost)
        # glide: blend toward next syllable target in last 30ms
        tgt=notes[k]
        if k<3 and ost[k+1]-to<0.03: w=(0.03-(ost[k+1]-to))/0.06; tgt=tgt**(1-w)*notes[k+1]**w
        if k>0 and to-ost[k]<0.03: w=(0.03-(to-ost[k]))/0.06; tgt=tgt**(1-w)*notes[k-1]**w
        tin=int(tau*FS)
        if F(tau)>0 and len(marks):
            j=int(np.argmin(np.abs(marks-tin))); a=marks[j]; L=int(FS/F(tau))
            seg=x[max(0,a-L):a+L]; w_=np.hanning(len(seg)); st=int((base+to)*FS)-(a-max(0,a-L))
            if st>=0: y[st:st+len(seg)]+=seg*w_; ws[st:st+len(seg)]+=w_
            to+=1.0/(tgt*dev_at(tau,k))
        else:
            H=int(FS*0.004); seg=x[tin:tin+2*H]; w_=np.hanning(len(seg)); st=int((base+to)*FS)
            y[st:st+len(seg)]+=seg*w_; ws[st:st+len(seg)]+=w_; to+=H/FS
y=np.where(ws>0.1,y/np.maximum(ws,0.1),y)[:NOUT]
y=y/np.abs(y).max()*0.7
sf.write(out,y,FS,subtype="PCM_16"); print(out)
