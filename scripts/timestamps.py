# timestamps.py : chant-counter timing for the video -> docs/video/{counter.csv,counter.srt,events.csv}
#   counter.csv  line n (1-1000), start of its 地 (s), timecode, next line's start: show "n" from start to next
#   counter.srt  the same as subtitles ("n / 1000"), importable by most video editors
#   events.csv   bowl and yinqing strikes (s, timecode, kind)
# Same grid as verify.py (which checks every planned start against the audio).
import os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.argv=sys.argv[:1]
import render as R, timing
st=np.concatenate([R.T0+np.concatenate([[0],np.cumsum(timing.INTRO_DUR)])[:5],R.T0+R.EXTRA+np.arange(5,R.LINES)*R.LINE])
end=np.append(st[1:],R.TEND); O="docs/video"; os.makedirs(O,exist_ok=True)
def tc(t,sep="."):
    ms=int(round(t*1000)); return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d}{sep}{ms%1000:03d}"
with open(f"{O}/counter.csv","w") as f:
    f.write("count,start_s,start_tc,end_s\n")
    for i,(a,b) in enumerate(zip(st,end)): f.write(f"{i+1},{a:.3f},{tc(a)},{b:.3f}\n")
with open(f"{O}/counter.srt","w") as f:
    for i,(a,b) in enumerate(zip(st,end)): f.write(f"{i+1}\n{tc(a,',')} --> {tc(b,',')}\n{i+1} / {R.LINES}\n\n")
with open(f"{O}/events.csv","w") as f:
    f.write("time_s,time_tc,kind\n")
    for t,a in sorted(R.EV,key=lambda e:e[0]): f.write(f"{t:.3f},{tc(t)},{'yinqing' if (a is R.MK14 or a is R.MK16) else 'bowl'}\n")
print(f"{len(st)} lines, first {st[0]:.3f}s, last {st[-1]:.3f}s, chant ends {R.TEND:.3f}s, total {R.TOTAL:.3f}s")
