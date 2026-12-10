# verify.py FINAL.wav : programmatic checks of the full output
#   - chant lines: in a voice-only render, the 地 onset rise at every planned line start, and silence before/after
#   - yinqing / bowl strikes: in an events-only render, the rise at every scheduled strike, and no unscheduled rises
#   - total length, loudness/true peak of FINAL (ffmpeg ebur128), noise report
import sys,subprocess,numpy as np,soundfile as sf
sys.path.insert(0,"scripts"); final=sys.argv[1]; sys.argv=["x"]
import render as R
FS=R.FS
def rises(m,frame,before,after,min_db,min_gap):
    """times where the energy of the next `after` s exceeds the mean of the previous `before` s by min_db"""
    h=int(frame*FS); e=np.array([np.mean(m[i:i+h]**2) for i in range(0,len(m)-h,h)])+1e-12
    nb=int(before/frame); na=int(after/frame); c=np.concatenate([[0],np.cumsum(e)])
    out=[];last=-1e9
    for i in range(nb,len(e)-na):
        r=10*np.log10((c[i+na]-c[i])/na/((c[i]-c[i-nb])/nb))
        t=i*frame
        if r>min_db and t-last>=min_gap: out.append(t); last=t
        elif r>min_db and out and t-last<min_gap: pass
    return np.array(out)
def chunks(fn):
    out=[];t=0.0
    while t<R.TOTAL: e=min(R.TOTAL,t+60); out.append(fn(t,e)); t=e
    return np.concatenate(out)
# voice only: one 地 onset per line, on the planned grid (5 slow intro lines, then 1.2 s)
import timing
st=np.concatenate([R.T0+np.concatenate([[0],np.cumsum(timing.INTRO_DUR)])[:5],R.T0+R.EXTRA+np.arange(5,R.LINES)*R.LINE])
v=chunks(lambda a,b: R.render(a,b,events=False)).mean(1)
def rise_at(m,t,pre,post,gap=0.02):
    """dB rise around t: mean energy in [t+gap, t+post] over [t-pre, t-gap], best within +-0.06 s"""
    best=-99
    for d in np.arange(-0.06,0.061,0.01):
        u=t+d; a=m[int((u-pre)*FS):int((u-gap)*FS)]; b=m[int((u+gap)*FS):int((u+post)*FS)]
        best=max(best,10*np.log10((np.mean(b**2)+1e-12)/(np.mean(a**2)+1e-12)))
    return best
rs=np.array([rise_at(v,t,0.12,0.14) for t in st])
fake=np.array([rise_at(v,t+0.6,0.12,0.14) for t in st[5:]])   # mid-line (藏 / 王 area): what a non-onset looks like
lvl=lambda a,b: 10*np.log10(np.mean(v[int(a*FS):int(b*FS)]**2)+1e-12)
print(f"chant: 地 onset rise at the {R.LINES} planned line starts: min {rs.min():.1f} dB, median {np.median(rs):.1f} dB, {(rs>3).sum()} above 3 dB (mid-line reference median {np.median(fake):.1f} dB)")
print(f"       level before first line {lvl(R.T0-3,R.T0-0.05):.0f} dB, during {lvl(R.T0+60,R.T0+120):.0f} dB, from 0.1 s after line 1000 {lvl(R.TEND+0.1,R.TEND+3):.0f} dB (voice reverb only, 地 would be ~-30)")
print(f"       weakest line starts (index: dB): {', '.join(f'{i+1}: {rs[i]:.1f}' for i in np.argsort(rs)[:5])}")
# events only (voice zeroed): sudden rises = strikes
vo=R.voice; R.voice=lambda t: np.zeros((len(t),2)); R.make_tail=lambda: (0.0,np.zeros((1,2)))
ev=chunks(lambda a,b: R.render(a,b)).mean(1); R.voice=vo
yq=[t for t,a in R.EV if a is R.MK14 or a is R.MK16]; bw=[t for t,a in R.EV if not(a is R.MK14 or a is R.MK16)]
rq=np.array([rise_at(ev,t,0.2,0.05,0.002) for t in yq]); rb=np.array([rise_at(ev,t,0.2,0.05,0.002) for t in bw])
al=np.array(sorted(t for t,_ in R.EV)); eo=rises(ev,0.01,0.2,0.03,6,1.0)
print(f"strikes: yinqing {(rq>3).sum()} of {len(yq)} scheduled (rise min {rq.min():.1f} dB), bowls {(rb>3).sum()} of {len(bw)} (rise min {rb.min():.1f} dB); unscheduled sudden rises (>6 dB) {sum(np.min(np.abs(al-t))>=0.1 for t in eo)}")
# final file
info=sf.info(final); print(f"final: {info.duration:.2f} s ({int(info.duration//60)} min {info.duration%60:.1f} s), {info.samplerate} Hz, {info.channels} ch, {info.subtype}")
r=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",final,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
tail=r[r.rfind("Summary:"):]; print(" | ".join(l.strip() for l in tail.splitlines() if any(k in l for k in ("I:","LRA:","Peak:"))))
