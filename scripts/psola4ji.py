# psola.py IN OUT octave : TD-PSOLA retune to melody on 0.3s grid (no vocoder resynthesis)
import sys,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import numpy as np,pyworld as pw,soundfile as sf
from seg2 import load,FS
FP=5.0
mel=[["A3","A3","A3","F#3"],["A3","A3","A3","B3"],["C#4","C#4","E4","C#4"],["B3","B3","C#4","B3"]]
NN={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
hz=lambda n:440*2**(((int(n[-1])+1)*12+NN[n[:-1]]-69)/12)
seq=[hz(n) for l in mel for n in l]
inp,out,refp=sys.argv[1],sys.argv[2],sys.argv[3]
x=load(inp); N=len(x); r=load(refp)
f0,t=pw.harvest(x,FS,f0_floor=60,f0_ceil=600,frame_period=FP)
fr,_=pw.harvest(r,FS,f0_floor=60,f0_ceil=600,frame_period=FP)
n=min(len(f0),len(fr)); f0=f0[:n]; fr=fr[:n]
both=(f0>0)&(fr>0); LG=np.log(2)
d=np.zeros(n); d[both]=np.log(fr[both]/f0[both])
g=np.median(d[both])
d[both]=d[both]-np.round((d[both]-g)/LG)*LG          # fold octave errors
d[both]=np.clip(d[both],g-0.15,g+0.15)
d[~both]=g
from scipy.signal import medfilt
d=medfilt(d,7); kk=np.hanning(7); kk/=kk.sum(); d=np.convolve(d,kk,'same')
mel_names=[n[:-1] for l in mel for n in l]
JI={'A':0.0,'B':3.9,'C#':-13.7,'E':2.0,'F#':-15.6}
from timing import lines as layout                    # line starts + syllable lengths (loop, or INTRO=1)
LAY=layout(); starts=np.array([l[0] for l in LAY])
tt=np.arange(n)*FP/1000; li=np.clip(np.searchsorted(starts,tt,side='right')-1,0,len(LAY)-1)
sk=np.array([min(3,max(0,np.searchsorted(np.concatenate([[0],np.cumsum(LAY[L][2])]),tt[i]-starts[L],side='right')-1)) for i,L in enumerate(li)])
cents=np.array([JI[mel_names[LAY[L][1]*4+k]] for L,k in zip(li,sk)])
kk2=np.hanning(9); kk2/=kk2.sum(); cents=np.convolve(cents,kk2,'same')
tg=np.where(f0>0,f0*np.exp(d)*2**(cents/1200),1.0)
# TIGHT<1: pull 藏菩薩 toward the note (keeps the speech-tone glide at TIGHT of its depth) so the layers agree in pitch
# and stop beating against each other; 地 keeps its natural fall (flattening it sounded electronic)
import os; TIGHT=float(os.environ.get("TIGHT","0.5"))   # 0.5 chosen (FI-a); 1 = untouched
MALE="seed_" in os.path.basename(out)
if MALE: TIGHT=float(os.environ.get("MEN_TIGHT","0.25"))   # men: their Seed-VC pitch wobbles more, pull harder
if TIGHT<1:
    nt=np.log2(np.array([seq[LAY[L][1]*4+k] for L,k in zip(li,sk)]))+cents/1200
    v=f0>0; nt+=np.round(np.median(np.log2(tg[v])-nt[v]))          # octave of this layer
    kk3=np.hanning(9); kk3/=kk3.sum(); nt=np.convolve(nt,kk3,'same'); a_=np.convolve(np.where(sk==0,1.0,TIGHT),kk3,'same')
    tg=np.where(v,2**(nt+(np.log2(np.maximum(tg,1e-3))-nt)*a_),1.0)
# men: smooth the target pitch (removes the 3-9 Hz shimmer heard as vibrato in the choir); MEN_SMOOTH in ms
SM=int(float(os.environ.get("MEN_SMOOTH","150"))/FP) if MALE else 0
if SM>1:
    v=f0>0; r=np.log2(np.maximum(tg,1e-3))-nt; idx=np.arange(len(r)); r=np.interp(idx,idx[v],r[v])   # deviation from the note
    kk4=np.hanning(SM); kk4/=kk4.sum(); r=np.convolve(np.pad(r,SM,mode='edge'),kk4,'same')[SM:-SM]   # note changes stay crisp
    tg=np.where(v,2**(nt+r),1.0)
if os.environ.get("PRE432","1")=="1": tg=np.where(f0>0,tg*0.981818,1.0)   # tune to A=432 here (no asetrate+atempo later: atempo added chirps)
# analysis pitch marks
marks=[]; i=0
while i<N:
    fi=min(int(i/FS*1000/FP),len(f0)-1)
    if f0[fi]>0:
        T=int(FS/f0[fi]); w=x[i:i+T]
        if len(w)<2: break
        m=i+int(np.argmax(w)) if not marks or i-marks[-1]>T*0.5 else i
        if marks and m-marks[-1]<T*0.6: m=marks[-1]+T
        marks.append(m); i=m+int(T*0.8)
        # snap next to local peak handled next iteration
    else:
        i+=int(FS*FP/1000)
marks=np.array(marks)
y=np.zeros(N+FS); wsum=np.zeros(N+FS)
t_out=0.0
while t_out<N:
    fi=min(int(t_out/FS*1000/FP),len(f0)-1)
    if f0[fi]>0 and len(marks):
        j=int(np.argmin(np.abs(marks-t_out))); a=marks[j]
        Ta=int(FS/f0[fi]); L=int(Ta*1.25)
        seg=x[max(0,a-L):a+L]; w=np.hanning(len(seg))
        st=int(t_out)-(a-max(0,a-L))
        if st>=0: y[st:st+len(seg)]+=seg*w; wsum[st:st+len(seg)]+=w
        t_out+=FS/tg[fi]
    else:
        H=int(FS*0.008); L=H*2; a=int(t_out)
        seg=x[a:a+L]; w=np.hanning(len(seg)); y[a:a+len(seg)]+=seg*w; wsum[a:a+len(seg)]+=w
        t_out+=H
y=y[:N]; ws=wsum[:N]; y=np.where(ws>0.1,y/np.maximum(ws,0.1),y)
y=y/np.abs(y).max()*0.7
sf.write(out,y,FS,subtype="PCM_16"); print(out)
