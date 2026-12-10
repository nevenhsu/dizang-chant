# intro_nat.py : natural slow-start intro. Stretch only voiced vowels of each DRY layer (TD-PSOLA),
# consonants untouched, then mix + hall exactly like variant v0. Output var/intro_raw.wav (pre-432) + var/intro_map.npy
import sys,os,warnings;warnings.filterwarnings("ignore")
sys.path.insert(0,__import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import numpy as np,soundfile as sf,pyworld as pw
from seg2 import load,FS
from depth import place
import room
from paths import WORK; D=WORK+"/"
DUR=[2.0,1.7,1.5,1.35,1.25]; NORM=2          # slow lines, then normal lines kept for the crossfade
LINE=1.2; CY=int(4.8*FS)
P=np.array([0.22,0.31,0.20,0.27]); od=P/P.sum()*1.08; ost=np.concatenate([[0],np.cumsum(od)])
W=np.array([0.20,0.30,0.15,0.35])            # share of the extra time per syllable (薩, 藏 sustain most)
MG=float(os.environ.get("MEN_G","0.25"))   # men level (HC: 0.25; was FK-c 0.35), same as build_all_variants.sh
SPEC=[("w_fem_Elena",0.9,-0.45,True),("w_fem_Isla",0.9,0.45,True),("w_fem_Faye",0.85,-0.15,False),("w_fem_Una",0.85,0.15,False),("w_seed_Nolan",MG,-0.25,False),("w_seed_Ian",MG,0.25,False),("w_seed_Dylan",MG,0,False)]
NATIVE=os.environ.get("NATIVE","1")=="1"   # 1: use natively sung intro layers (dfn/w_i_*); 0: old PSOLA stretch after Seed-VC
# voices join one line at a time (0-based line index); everyone is in before the loop takes over at line 6
ENTRY={"Elena":0,"Isla":1,"Faye":2,"Una":3,"Nolan":4,"Ian":4,"Dylan":4}   # 4 women (FJ-b)
for kv in filter(None,os.environ.get("ENTRY_SET","").split(",")): k,v=kv.split(":"); ENTRY[k]=int(v)   # listening aid: "Una:2,Evie:99" (99 = leave out)
FADEIN=os.environ.get("FADEIN","1")=="1"   # 1 (chosen, FH-b): a newcomer swells in over its first line; 0: enters at the line start
ALL=DUR+[LINE]*NORM; NL=len(ALL); TGT=np.concatenate([[0],np.cumsum(ALL)])
def stretch_line(x,dur,fl,fh):
    """x: one dry line (1.2 s). Return line of length dur: consonants 1:1, voiced part of each syllable slowed."""
    f0,t=pw.harvest(x,FS,f0_floor=fl,f0_ceil=fh,frame_period=5); v=f0>0
    def fv(s): i=min(len(f0)-1,int(s*200)); return f0[i]
    # anchors: per syllable (slot start -> voiced onset -> slot end)
    src=[0.0]; tgt=[0.0]; extra=dur-LINE
    for k in range(4):
        a=ost[k]; b=ost[k+1] if k<3 else LINE
        fr=np.arange(int(a*200),min(len(v),int(b*200))); vo=fr[v[fr]] if len(fr) else []
        on=(vo[0]/200) if len(vo) else a; on=min(max(on,a),b-0.02)
        src+= [on,b]; tgt+= [tgt[-1]+(on-a), tgt[-1]+(on-a)+(b-on)+extra*W[k]]
    src=np.array(src); tgt=np.array(tgt)
    # TD-PSOLA time-scale: synthesis marks at local period, grains from nearest analysis mark
    ph=np.cumsum(np.where(v,f0,0)/200.0)         # cycles elapsed (per 5 ms frame)
    marks=[]; c=1.0
    for i in range(len(ph)):
        while v[i] and ph[i]>=c: marks.append(i/200.0); c+=1
        if not v[i]: c=np.floor(ph[i])+1
    marks=np.array(marks)
    n=int(round(dur*FS)); y=np.zeros(n); wsum=np.zeros(n); ts=0.0
    while ts<dur:
        s=np.interp(ts,tgt,src); i=min(len(f0)-1,int(s*200))
        if v[i] and len(marks):
            T=1.0/f0[i]; m=marks[np.argmin(np.abs(marks-s))]; L=int(2*T*FS)
            seg_c=m; hop=T
        else:
            L=int(0.01*FS); seg_c=s; hop=0.005
        w=np.hanning(L); a0=int(round(seg_c*FS))-L//2; b0=int(round(ts*FS))-L//2
        g=np.zeros(L); lo=max(0,-a0); hi=min(L,len(x)-a0)
        if hi>lo: g[lo:hi]=x[a0+lo:a0+hi]
        lo2=max(0,-b0); hi2=min(L,n-b0)
        if hi2>lo2: y[b0+lo2:b0+hi2]+=(g*w)[lo2:hi2]; wsum[b0+lo2:b0+hi2]+=w[lo2:hi2]
        ts+=hop
    return y/np.maximum(wsum,0.3)
def warm_ir(seed,rt=1.8):
    n=int(rt*1.2*FS); t=np.arange(n)/FS; Z=np.fft.rfft(np.random.default_rng(seed).standard_normal(n)); fz=np.fft.rfftfreq(n,1/FS)
    r=np.zeros(n); edges=[0,250,500,1000,2000,4000,8000,22050]
    for a,b in zip(edges[:-1],edges[1:]):
        fc=np.sqrt(max(a,60)*b); rtb=rt*min(1.0,(1000/fc)**0.45) if fc>1000 else rt
        r+=np.fft.irfft(Z*((fz>=a)&(fz<b)),n)*np.exp(-6.9*t/rtb)
    R=np.fft.rfft(r); R*=1/np.sqrt(1+(fz/5000)**4); r=np.fft.irfft(R,n); r[:int(0.025*FS)]=0; return r/np.sqrt(np.sum(r**2))
N=int(round(TGT[-1]*FS))+int(2.5*FS); Lc=np.zeros(N); Rc=np.zeros(N); SLc=np.zeros(N); SRc=np.zeros(N); rng=np.random.default_rng(7)
ONLY=os.environ.get("ONLY")   # listening aid: keep only layers whose name contains this (e.g. fem_, seed_, Elena)
for name,g,p,lead in SPEC:
    if ONLY and ONLY not in name: continue
    x=load(D+f"dfn/{name}.wav")[:3*CY]; x=np.pad(x,(0,3*CY-len(x))); x=x/np.sqrt(np.mean(x[CY:2*CY]**2))
    if NATIVE:   # layer already sung in intro timing (build_intro_layers.sh): level-match its normal lines to the loop layer
        xi=load(D+f"dfn/{name.replace('w_','w_i_')}.wav"); xi=np.pad(xi,(0,max(0,int(TGT[-1]*FS)-len(xi))))
        a5,a7=int(TGT[5]*FS),int(TGT[7]*FS); xi=xi*np.sqrt(np.mean(x[CY:CY+a7-a5]**2)/np.mean(xi[a5:a7]**2))
    fl,fh=(150,500) if "fem" in name else (70,260)
    out=np.zeros(N)
    for L in range(NL):
        base=CY+(L%4)*int(LINE*FS); ln=x[base:base+int(LINE*FS)]
        if L<ENTRY[name.split("_")[-1]]: continue           # not joined yet (line 1: cantor alone)
        if NATIVE:
            seg=xi[int(round(TGT[L]*FS)):int(round(TGT[L+1]*FS))].copy()
            if L<5: seg*=np.sqrt(np.mean(xi[a5:a7]**2)/np.mean(seg**2))   # long vowels carry more energy: keep slow lines at normal-line level
        else: seg=stretch_line(ln,ALL[L],fl,fh) if ALL[L]!=LINE else ln.copy()
        if L==ENTRY[name.split("_")[-1]] and L>0:
            if FADEIN: seg*=0.5-0.5*np.cos(np.pi*np.linspace(0,1,len(seg)))
            else: seg[:int(0.015*FS)]*=np.linspace(0,1,int(0.015*FS))
        a=int(round(TGT[L]*FS)); k=int(0.004*FS)            # tiny crossfade between consecutive lines
        if a>0: seg[:k]*=np.linspace(0,1,k); out[a-k:a]*=np.linspace(1,0,k)
        out[a:a+len(seg)]+=seg
    if not lead:   # same consonant ducking as the loop mix
        hop=441; nfr=len(out)//hop; gain=np.ones(nfr)
        for i in range(nfr):
            fr=out[i*hop:i*hop+1024]
            if len(fr)<1024: break
            S=np.abs(np.fft.rfft(fr*np.hanning(1024)))**2; fq=np.fft.rfftfreq(1024,1/FS)
            gain[i]=0.05 if S[fq>3000].sum()>S[(fq>80)&(fq<1000)].sum()*0.25 else 1.0
        gain=np.convolve(gain,np.ones(5)/5,'same'); gg=np.repeat(gain,hop); gg=np.pad(gg,(0,max(0,N-len(gg))),constant_values=1)[:N]; out*=gg
    out=np.roll(out,int(rng.uniform(-0.01,0.01)*FS))
    dx,sx=place(out,name,lead,FS)   # DEPTH: near/far per singer
    Lc+=dx*g*(1-p)/2; Rc+=dx*g*(1+p)/2; SLc+=sx*g*(1-p)/2; SRc+=sx*g*(1+p)/2
    if os.environ.get("DUMP"): sf.write(os.environ["DUMP"]+f"/{name}.wav",dx*g,FS,subtype="FLOAT")   # analysis aid: each singer's direct sound as mixed
res=[]
for ch,snd,s in ((Lc,SLc,11),(Rc,SRc,23)):
    r=warm_ir(s); M=1<<(len(ch)+len(r)-1).bit_length(); w=np.fft.irfft(np.fft.rfft(snd,M)*np.fft.rfft(r,M),M)[:len(ch)]
    if room.ROOM=="hall": w=room.conv(snd,room.hall_ir(room.SEEDS[s==23])); res.append(ch+w); continue
    res.append(0.78*ch+0.22*w)
st=np.stack(res,1)
F=np.fft.rfftfreq(len(st),1/FS); H=np.where(F>5000,10**(-6/20),1.0); H=np.where((F>3500)&(F<=5000),10**(-6*(F-3500)/1500/20),H)
st=np.stack([np.fft.irfft(np.fft.rfft(st[:,c])*H,len(st)) for c in range(2)],1)
st=st/np.abs(st).max()*0.8   # like mix.py: later stages write PCM_24 and would hard-clip (render.py re-levels by RMS)
sf.write(D+"var/intro_raw.wav",st,FS,subtype="FLOAT")
# 薩 slot starts in intro time (for the same 薩 softening as the loop)
sa=[TGT[L]+ (ost[3] if ALL[L]==LINE else None or 0) for L in range(NL)]
np.save(D+"var/intro_tgt.npy",TGT); print("intro",TGT[-1],"s, lines",NL)
