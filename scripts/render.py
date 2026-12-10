# render.py OUT.wav [t0 t1]  : full meditation timeline (or a window of it)
import sys,numpy as np,soundfile as sf
from paths import WORK; D=WORK+"/var/"
V=[sf.read(D+f"f{i}.wav")[0] for i in range(5)]; FS=44100; CYL=len(V[0])
_r=[np.sqrt(np.mean(v**2)) for v in V]; _t=np.exp(np.mean(np.log(_r))); V=[v*_t/r for v,r in zip(V,_r)]   # equal loudness per lead group (were up to 1.8 dB apart)
VAR=[(0,0),(1,0),(2,0),(3,0),(4,0),(0,1),(1,1),(2,1),(3,1),(4,1)]   # (variant, mirrored)
LINE=1.2; LINES=1000; T0=15.0; DUR=[2.0,1.7,1.5,1.35,1.25]   # first 5 lines sung slower (vowels sustained, built from dry layers)
EXTRA=sum(DUR)-len(DUR)*LINE; T1=T0+sum(DUR); XF=1.2
TEND=T0+EXTRA+LINES*LINE; TOTAL=TEND+30.0
vr=float(np.sqrt(np.mean(V[0]**2))); MR=0.981818
VS=sf.read(D+"f9.wav")[0]; VS=VS/np.sqrt(np.mean(VS**2))*vr*10**(-4/20)   # solo cantor, softer
rng=np.random.default_rng(108)
import os
BF=os.environ.get("BOWLFILE",D+"../bowl/b1.wav"); BR=float(os.environ.get("BOWLRATE","0.864"))   # chosen bowl: b1 tuned to 216 Hz (A, 432 tuning)
def _load_bowl():
    import subprocess
    raw=subprocess.run(["ffmpeg","-loglevel","error","-i",BF,"-af",f"asetrate=48000*{BR},aresample={FS}","-ac","1","-f","f64le","-"],capture_output=True).stdout
    x=np.frombuffer(raw,dtype=np.float64).copy(); on=np.argmax(np.abs(x)>0.1*np.abs(x).max()); x=x[max(0,on-int(0.01*FS)):]
    fo=int(2*FS); x[-fo:]*=np.linspace(1,0,fo); return x
BOWL=_load_bowl()
def bowl(gdb,dscale): return BOWL
ref=BOWL; n24=int(24*FS); wr=np.zeros(n24)
for k in range(0,len(ref),n24): seg=ref[k:k+n24]; wr[:len(seg)]+=seg
BN=vr*10**(float(os.environ.get("BOWLDB","-4"))/20)/np.sqrt(np.mean(wr**2))
def marker(db):
    L=int(6*FS); t=np.arange(L)/FS; m=np.zeros(L)
    for r,a,d in [(1.0,1.0,2.5),(2.32,0.6,1.6),(4.25,0.35,0.9),(6.8,0.15,0.5)]:
        m+=a*np.sin(2*np.pi*1320*MR*r*t)*np.exp(-t/d)
    m*=np.minimum(1,t/0.002); return m/np.sqrt(np.mean(m[:FS]**2))*vr*10**(db/20)
import room
ROOM_ER_EV=float(os.environ.get("ROOM_ER_EV","0.8")); ROOM_WET_EV=float(os.environ.get("ROOM_WET_EV","0.35"))   # ROOM=hall: bowl/yinqing early reflections and equal-power send (0.35 ~ the old bowl reverb level)
ROOM_EV_DB=float(os.environ.get("ROOM_EV_DB","-12.6"))   # ROOM=hall: voices no longer get the +~9 dB of the old render HALL (unit-energy IR), so bowl/yinqing come down (measured: -12.6 dB gives the same bowl-to-voice level) to keep the chosen balance (bowl 5 dB under the voice)
END_EV_DB=float(os.environ.get("END_EV_DB","2")); END_MK_DB=float(os.environ.get("END_MK_DB","3")); END_TAIL_DB=float(os.environ.get("END_TAIL_DB","5"))   # ROOM=hall ending, measured against v1 (FT-a): the brighter voice (AIR) sits ~2 dB higher, the hall spreads the yinqing partial
def hall(a,wet=0.25,rt=1.8,keep_level=False):
    out=[]
    if room.ROOM=="hall" and keep_level:   # same hall, but the level of the old (v1, FT-a) version: closing bowl + yinqing
        x=hall(a,wet,rt); room.ROOM="old"; ref=hall(a,wet,rt); room.ROOM="hall"
        return x*np.sqrt(np.mean(ref[:3*FS]**2)/np.mean(x[:3*FS]**2))
    if room.ROOM=="hall":   # bowl + yinqing in the same hall as the voices
        for sd in room.SEEDS:
            r=room.hall_ir(sd,er_w=ROOM_ER_EV); d=np.concatenate([a,np.zeros(len(r))]); out.append(np.sqrt(1-ROOM_WET_EV)*d+np.sqrt(ROOM_WET_EV)*room.conv(d,r))
        return np.stack(out,1)*10**(ROOM_EV_DB/20)
    for seed in (11,23):
        n=int(rt*1.5*FS); t=np.arange(n)/FS; Z=np.fft.rfft(np.random.default_rng(seed).standard_normal(n)); fz=np.fft.rfftfreq(n,1/FS)
        r=np.zeros(n); edges=[0,250,500,1000,2000,4000,8000,22050]
        for lo_,hi_ in zip(edges[:-1],edges[1:]):
            fc=np.sqrt(max(lo_,60)*hi_); rtb=rt*min(1.0,(1000/fc)**0.45) if fc>1000 else rt
            r+=np.fft.irfft(Z*((fz>=lo_)&(fz<hi_)),n)*np.exp(-6.9*t/rtb)
        Rf=np.fft.rfft(r); Rf/=np.sqrt(1+(fz/5000)**4); r=np.fft.irfft(Rf,n); r[:int(0.025*FS)]=0; r/=np.sqrt(np.sum(r**2))
        N=len(a)+n; M=1<<(N-1).bit_length(); w=np.fft.irfft(np.fft.rfft(a,M)*np.fft.rfft(r,M),M)[:N]
        d=np.concatenate([a,np.zeros(n)]); out.append((1-wet)*d+wet*w)
    return np.stack(out,1)
BOWL_H=hall(BOWL); MK16=hall(marker(-16)); MK14=hall(marker(-14))
EV=[]   # (start_s, stereo array)
EV.append((1.0,BOWL_H*BN*10**(1/20)))                       # opening bowl
EV.append((12.0,MK14))                                      # opening yinqing: start chanting
# bowl every 20 lines, gently varied; after line 100 the gap widens along the same slow curve as the deepening,
# up to BOWL_MAX lines by line 800 (always on the first line of a 4-line cycle). BOWL_MAX=20 = fixed every 20 lines
BOWL_MAX=int(os.environ.get("BOWL_MAX","40")); BOWL_LINES=[]; _l=0   # FO-a: up to every 40 lines (48 s)
while _l<=LINES-20:                                          # keep 20 lines clear before the closing bowl
    BOWL_LINES.append(_l); _a=np.clip((_l*LINE-120)/(960-120),0,1); _c=0.5-0.5*np.cos(np.pi*_a)
    _l+=max(4,int(round((20+(BOWL_MAX-20)*_c)/4))*4)
for k in BOWL_LINES:
    rng.uniform(-0.1,0.1); EV.append((T0+(EXTRA if k else 0)+LINE*k,BOWL_H*BN*10**(rng.uniform(-1.5,1.5)/20)))
EV.append((TEND,hall(BOWL,keep_level=True)*BN*10**((1+END_EV_DB*(room.ROOM=="hall"))/20)))     # closing bowl (FT-a level)
for j in range(1,10): EV.append((T0+EXTRA+120*j,MK16))            # every 100 lines
EV.append((TEND,hall(marker(-16),keep_level=True)*10**(END_MK_DB*(room.ROOM=="hall")/20)))               # closing yinqing (FT-a level)
def gain_p(p):
    g=np.ones_like(p)
    a=np.clip(p/120,0,1); g*=10**((-5+5*(0.5-0.5*np.cos(np.pi*a)))/20)            # first 100: -5 -> 0 dB
    b=np.clip((p-(LINES-100)*LINE)/120,0,1); g*=10**((END100_DB*(0.5-0.5*np.cos(np.pi*b)))/20)  # last 100: 0 -> END100_DB
    return g
# ending: the last END_LINES lines settle down to END_DB, then the last line is released over END_REL s
# and a warm hall (TAIL_RT s) carries it on under the closing bowl. Defaults = FT-a: no fade (old: END100_DB -5, END_DB -12, END_AT 0.6, END_REL 0.9)
END_LINES=float(os.environ.get("END_LINES","4")); END_DB=float(os.environ.get("END_DB","0"))
END_REL=float(os.environ.get("END_REL","0.3")); END_AT=float(os.environ.get("END_AT","0.02")); END100_DB=float(os.environ.get("END100_DB","0"))   # FT-a: no fade-out
# END_AT: when the release reaches zero, in s after line 1000 ends. The next 地 would start at +0.04 s, so < 0.04 keeps it out
TAIL_RT=float(os.environ.get("TAIL_RT","3.0")); TAIL_G=float(os.environ.get("TAIL_G","0.5"))
def gain_t(t):
    lo=10**(END_DB/20); fo=np.clip((TEND-t)/(END_LINES*LINE),0,1); g=lo+(1-lo)*(0.5-0.5*np.cos(np.pi*fo))
    return g*np.clip((TEND+END_AT-t)/END_REL,0,1)**2
def vox(k,idx):
    v,mir=VAR[k]; x=V[v][idx]; return x[:,::-1] if mir else x
def warm_ir(rt=2.2,seed=5):
    n=int(rt*1.5*FS); t=np.arange(n)/FS; nz=np.random.default_rng(seed).standard_normal(n); Z=np.fft.rfft(nz); fz=np.fft.rfftfreq(n,1/FS)
    r=np.zeros(n); edges=[0,250,500,1000,2000,4000,8000,22050]
    for a,b in zip(edges[:-1],edges[1:]):
        fc=np.sqrt(max(a,60)*b); rtb=rt*min(1.0,(1000/fc)**0.45) if fc>1000 else rt
        r+=np.fft.irfft(Z*((fz>=a)&(fz<b)),n)*np.exp(-6.9*t/rtb)
    R=np.fft.rfft(r); R/=np.sqrt(1+(fz/4500)**4); r=np.fft.irfft(R,n); r[:int(0.02*FS)]=0; return r/np.sqrt(np.sum(r**2))
def make_tail():
    seg=render(TEND-2.4,TEND+0.6,events=False)            # last two lines as heard (already faded)
    ir=warm_ir(rt=TAIL_RT); out=[]
    for c in range(2):
        N=len(seg)+len(ir); M=1<<(N-1).bit_length()
        out.append(np.fft.irfft(np.fft.rfft(seg[:,c],M)*np.fft.rfft(ir,M),M)[:N])
    w=np.stack(out,1)*TAIL_G
    if room.ROOM=="hall":   # the hall carries the last line on (same room), at the FT-a tail level
        h=np.stack([np.concatenate([room.conv(np.concatenate([seg[:,c],np.zeros(len(w)-len(seg))]),room.hall_ir(sd,rt=TAIL_RT))]) for c,sd in enumerate(room.SEEDS)],1)
        h=h[:len(w)]; w=h*np.sqrt(np.mean(w[len(seg):]**2)/np.mean(h[len(seg):]**2))*10**(END_TAIL_DB/20)
    st=int(2.4*FS)+int(0.3*FS); w[:st]*=np.linspace(0,1,st)[:,None]**2   # only the part that rings past the end matters
    return TEND-2.4,w
def chant_loop(p):
    idx=np.round(p*FS).astype(np.int64)%CYL
    blk=np.clip((p//120).astype(int),0,9); out=np.zeros((len(p),2))
    for k in np.unique(blk): m=blk==k; out[m]=vox(k,idx[m])
    for j in range(1,10):          # 2.4 s crossfade around each block boundary
        c=(p>120*j-1.2)&(p<120*j+1.2)
        if c.any():
            w=(0.5-0.5*np.cos(np.pi*(p[c]-(120*j-1.2))/2.4))[:,None]
            out[c]=vox(j-1,idx[c])*(1-w)+vox(j,idx[c])*w
    s1=p<1.2+0.05
    if s1.any():                   # line 1: solo cantor; chorus joins at line 2
        w=np.clip((p[s1]-(1.2-0.25))/0.25,0,1)[:,None]; w=0.5-0.5*np.cos(np.pi*w)
        solo=VS[idx[s1]]*np.clip((p[s1]+0.01)/0.03,0,1)[:,None]
        out[s1]=solo*(1-w)+out[s1]*w
    return out*gain_p(p)[:,None]
INTRO=None
def build_intro():
    x,_=sf.read(D+"intro_f.wav"); x=x[int(os.environ.get("INTRO_OFS","0")):]; ALL=DUR+[LINE]*2; TGT=np.concatenate([[0],np.cumsum(ALL)])
    tau=np.arange(len(x))/FS; psrc=np.interp(tau,TGT,np.arange(len(ALL)+1)*LINE)
    x=x*gain_p(psrc)[:,None]
    a=int(sum(DUR)*FS); b=a+int(2*LINE*FS); ref=chant_loop(np.arange(len(DUR)*LINE*FS, (len(DUR)+2)*LINE*FS)/FS)
    k=np.sqrt(np.mean(ref**2)/np.mean(x[a:b]**2)); return x*k
# "deepening" over the 20 minutes: after the fade-in (line 100) the voice very slowly gets softer and darker,
# fully by line 800, then holds into the ending. DEEP_DB = level drop of everything, DEEP_HF = extra cut above 2.5 kHz (voice only)
DEEP_DB=float(os.environ.get("DEEP_DB","2")); DEEP_HF=float(os.environ.get("DEEP_HF","4"))   # FN-b (medium); 0 0 = off
def deep(t):
    a=np.clip((t-T0-EXTRA-120)/(960-120),0,1); return 0.5-0.5*np.cos(np.pi*a)
# space: an extra warm hall on the voice whose send follows the same slow curve, up to SPACE (0 = off)
SPACE=float(os.environ.get("SPACE","0.22")); SPACE_RT=float(os.environ.get("SPACE_RT","2.4"))
if room.ROOM=="hall": SPACE_RT=room.ROOM_RT   # FQ-b (medium)
_FIR=None; _SIR=None
# AIR: give back highs lost in Seed-VC / cleaning / mix (dB at 8 kHz, rising from 1.5 kHz; 0 = off)
# HALL: equal-power send to a temple-hall IR (early reflections 12-90 ms + pre-delayed tail, HALL_RT s): voice heard from a distance (0 = off)
AIR=float(os.environ.get("AIR","10")); HALL=0.0 if room.ROOM=="hall" else float(os.environ.get("HALL","0")); HALL_RT=float(os.environ.get("HALL_RT","3.0"))   # ROOM=hall: the hall is already in each layer
AIR_HI=float(os.environ.get("AIR_HI","4500")); HALL_LP=float(os.environ.get("HALL_LP","0"))   # AIR_HI: boost stops rising here; HALL_LP: low-pass the hall send (Hz, 0 = off) so consonant hiss is not smeared over the vowels
_AIRF=None; _HIR=None
# CONS_MIX "地,藏,菩,薩" dB: each syllable's consonant hiss down that much above 2.5 kHz, timed on the known syllable onsets
# (-60..+150 ms), after AIR (AIR lifted every consonant ~7.5 dB; the per-layer `cons` in layer_filters misses the 菩 aspiration)
CONS_DB=[float(c) for c in os.environ.get("CONS_MIX","0,0,0,0").split(",")]; CONS_MIX=max(CONS_DB)   # off: GT-a (HF-only, -60..+150 ms) brought the Seed-VC "electric" buzz back (GW-6)
CONS_ALL=os.environ.get("CONS_ALL","0")=="1"   # 1: turn the whole consonant down (all frequencies), not only its highs
CONS_WIN=[float(c)/1000 for c in os.environ.get("CONS_WIN","60,150").split(",")]   # ms before / after the syllable onset
def _onsets():
    import timing
    od=timing.PROP/timing.PROP.sum()*timing.FILL; on=[]; t=T0
    for d in DUR: st=t+np.concatenate([[0],np.cumsum(od+(d-LINE)*timing.W)])[:4]; on+=[(st[k],CONS_DB[k]) for k in range(4) if CONS_DB[k]>0]; t+=d
    for L in range(LINES-len(DUR)): st=T1+L*LINE+np.concatenate([[0],np.cumsum(od)])[:4]; on+=[(st[k],CONS_DB[k]) for k in range(4) if CONS_DB[k]>0]
    return np.array(on)
_ON=None
def cons_gain(tp):
    global _ON
    if _ON is None: _ON=_onsets()
    g=np.ones(len(tp)); i=np.searchsorted(_ON[:,0],tp)
    for j in (i-1,np.minimum(i,len(_ON)-1)):
        d=tp-_ON[j,0]; w=np.clip(np.minimum((d+CONS_WIN[0])/0.02,(CONS_WIN[1]-d)/0.03),0,1); w=0.5-0.5*np.cos(np.pi*w)   # -60..+150 ms, soft edges
        g=np.minimum(g,1-w*(1-10**(-_ON[j,1]/20)))
    return g
def air_fir():
    N=2048; f=np.fft.rfftfreq(N,1/FS); lf=np.log2(np.maximum(f,1)/1500); g=AIR*np.clip(lf/np.log2(AIR_HI/1500),0,1.15 if AIR_HI>=8000 else 1.0)
    if AIR_HI<8000: g*=np.clip(1-np.log2(np.maximum(f,1)/AIR_HI),0,1)   # presence bump: peaks at AIR_HI, back to 0 an octave above
    h=np.fft.fftshift(np.fft.irfft(10**(g/20),N))[N//2-512:N//2+513]*np.blackman(1025); return h/np.sum(h)*1.0
def hall_ir(seed):
    rng=np.random.default_rng(seed); n=int(HALL_RT*1.5*FS); er=np.zeros(n)
    for tt in np.sort(rng.uniform(0.012,0.09,16)):   # discrete wall/pillar reflections
        er[int(tt*FS)]+=rng.choice([-1,1])*np.exp(-tt/0.045)*rng.uniform(0.6,1)
    k=np.hanning(int(0.0008*FS)+2); er=np.convolve(er,k/k.sum(),'same'); er/=np.sqrt(np.sum(er**2))
    tail=np.roll(warm_ir(rt=HALL_RT,seed=seed),int(0.015*FS)); tail[:int(0.035*FS)]=0; tail/=np.sqrt(np.sum(tail**2))
    r=0.8*er+tail; return r/np.sqrt(np.sum(r**2))
def _conv(x,h):
    N=len(x)+len(h); M=1<<(N-1).bit_length(); return np.fft.irfft(np.fft.rfft(x,M)*np.fft.rfft(h,M),M)[:len(x)]
def render(t0,t1,events=True):
    global _FIR,_SIR,_AIRF,_HIR
    n=int(round((t1-t0)*FS))
    P=512 if (DEEP_HF>0 or AIR>0) else 0; PRE=int(max(SPACE_RT*(SPACE>0),HALL_RT*(HALL>0))*1.5*FS)+FS if (SPACE>0 or HALL>0) else 0   # context: FIR half-length, reverb memory
    tp=t0+np.arange(-PRE-P,n+P)/FS; v=voice(tp)
    if AIR>0:
        if _AIRF is None: _AIRF=air_fir()
        v=np.stack([np.convolve(v[:,c],_AIRF,'same') for c in range(2)],1)
    if CONS_MIX>0:
        if _FIR is None: k=np.arange(-512,513); _FIR=np.sinc(2*2500/FS*k)*2*2500/FS*np.blackman(1025); _FIR/=_FIR.sum()
        g=cons_gain(tp)[:,None]
        if CONS_ALL: v=v*g
        else: lo=np.stack([np.convolve(v[:,c],_FIR,'same') for c in range(2)],1); v=lo+(v-lo)*g
    if HALL>0:
        if _HIR is None: _HIR=[hall_ir(sd) for sd in (53,71)]
        snd=v
        if HALL_LP>0:
            k=np.arange(-512,513); h=np.sinc(2*HALL_LP/FS*k)*2*HALL_LP/FS*np.blackman(1025); h/=h.sum()
            snd=np.stack([np.convolve(v[:,c],h,'same') for c in range(2)],1)
        v=v*np.sqrt(1-HALL)+np.stack([_conv(snd[:,c],_HIR[c]) for c in range(2)],1)*np.sqrt(HALL)
    if SPACE>0:
        if _SIR is None: _SIR=[room.hall_ir(sd) for sd in (31,47)] if room.ROOM=="hall" else [warm_ir(rt=SPACE_RT,seed=sd) for sd in (31,47)]   # ROOM=hall: space grows in the same hall   # different seeds L/R: wide, not phasey
        w=[]
        for c in range(2):
            N=len(v)+len(_SIR[c]); M=1<<(N-1).bit_length()
            w.append(np.fft.irfft(np.fft.rfft(v[:,c],M)*np.fft.rfft(_SIR[c],M),M)[:len(v)])
        ws=SPACE*deep(tp); v=(v+np.stack(w,1)*ws[:,None])*10**(-(1.27*ws+10.25*ws**2)/20)[:,None]   # keep loudness: only the space grows (gain fitted to the measured rise: +0.3/+0.8/+1.7 dB at 0.12/0.22/0.35)
    if DEEP_HF>0:                           # split at 2.5 kHz (linear phase, no delay) and turn the top down with time
        if _FIR is None: k=np.arange(-512,513); _FIR=np.sinc(2*2500/FS*k)*2*2500/FS*np.blackman(1025); _FIR/=_FIR.sum()
        lo=np.stack([np.convolve(v[:,c],_FIR,'same') for c in range(2)],1)
        v=lo+(v-lo)*10**(-DEEP_HF*deep(tp)/20)[:,None]
    y=v[PRE+P:PRE+P+n]
    t=t0+np.arange(n)/FS; y=y*10**(-DEEP_DB*deep(t)/20)[:,None]
    return _events(y,t,t0,n,events)
def voice(t):
    global INTRO
    n=len(t); y=np.zeros((n,2))
    on=(t>=T0)&(t<TEND+0.2)
    if on.any():
        tt=t[on]; out=np.zeros((len(tt),2))
        lm=tt>=T1
        if lm.any(): out[lm]=chant_loop(tt[lm]-T0-EXTRA)
        im=tt<T1+XF
        if im.any():
            if INTRO is None: INTRO=build_intro()
            ii=np.clip(np.round((tt[im]-T0)*FS).astype(np.int64),0,len(INTRO)-1)
            w=np.clip((tt[im]-T1)/XF,0,1)[:,None]; w=np.sin(0.5*np.pi*w)**2
            out[im]=INTRO[ii]*(1-w)+out[im]*w
        y[on]=out*gain_t(tt)[:,None]
    return y
def _events(y,t,t0,n,events):
    if events:
        global TAIL
        if TAIL is None: TAIL=make_tail()
        ts,w=TAIL; i0=int(round((ts-t0)*FS)); lo=max(0,i0); hi=min(n,i0+len(w))
        if hi>lo: y[lo:hi]+=w[lo-i0:hi-i0]
    for s,a in (EV if events else []):
        i0=int(round((s-t0)*FS)); i1=i0+len(a); a0=max(0,-i0); lo=max(0,i0); hi=min(n,i1)
        if hi>lo: y[lo:hi]+=a[a0:a0+hi-lo]*10**(-DEEP_DB*deep(np.array([s]))[0]/20)   # bowl/yinqing follow the slow level drop
    fo=t>TOTAL-6; y[fo]*=np.clip((TOTAL-t[fo])/6,0,1)[:,None]
    return y
TAIL=None
if __name__=="__main__":
    out=sys.argv[1]
    if len(sys.argv)>3: sf.write(out,render(float(sys.argv[2]),float(sys.argv[3])).astype(np.float32),FS,subtype="FLOAT")
    else:
        with sf.SoundFile(out,"w",FS,2,subtype="FLOAT") as f:
            t=0.0
            while t<TOTAL: e=min(TOTAL,t+60); f.write(render(t,e).astype(np.float32)); t=e
    print(out,"TOTAL",TOTAL)
