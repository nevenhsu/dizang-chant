# finalize.py IN OUT [LUFS=-16] [TP=-1.5] : one fixed gain to the target loudness (keeps every planned level
# change: fade-in of the first 100 lines, the slow deepening), then a few-ms true-peak limiter that only touches
# the rare short peaks above TP (4x oversampled detection). Replaces ffmpeg loudnorm, which falls back to
# dynamic mode when one gain cannot meet both targets and then flattens the level curve.
import sys,subprocess,re,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from scipy.ndimage import minimum_filter1d
inp,out=sys.argv[1],sys.argv[2]; I=float(sys.argv[3]) if len(sys.argv)>3 else -16.0; TP=float(sys.argv[4]) if len(sys.argv)>4 else -1.5
def lufs(p):
    r=subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",p,"-af","ebur128=peak=true","-f","null","-"],capture_output=True,text=True).stderr
    s=r[r.rfind("Summary:"):]; return float(re.search(r"I:\s+(-?[\d.]+) LUFS",s).group(1)),float(re.search(r"Peak:\s+(-?[\d.]+) dBFS",s).group(1))
i0,p0=lufs(inp); g=10**((I-i0)/20)
x,fs=sf.read(inp); x=x*g; lim=10**((TP-0.1)/20)       # 0.1 dB margin for the 24-bit write
B=fs*30; P=fs; r=np.ones(len(x))
for a in range(0,len(x),B):                             # 4x oversampled peak per sample, in blocks with overlap
    s=max(0,a-P); e=min(len(x),a+B+P)
    y=np.abs(resample_poly(x[s:e],4,1,axis=0)).max(1).reshape(-1,4).max(1)
    r[a:min(a+B,len(x))]=np.minimum(1,lim/np.maximum(y,1e-9))[a-s:a-s+min(B,len(x)-a)]
la=int(0.002*fs); r=minimum_filter1d(r,2*la+1)          # hold +-2 ms around each peak (look-ahead)
k=np.hanning(int(0.004*fs)); k/=k.sum()                 # 4 ms smoothing: no clicks from the gain change
sm=lambda v: np.convolve(np.pad(v,len(k),mode='edge'),k,'same')[len(k):-len(k)]   # edge-padded: no dip at the file ends
r=np.minimum(r,sm(r)); r=sm(r)
touched=(r<0.999).sum()/fs
sf.write(out,x*r[:,None],fs,subtype="PCM_24")
i1,p1=lufs(out)
print(f"finalize: in {i0:.1f} LUFS / {p0:.1f} dBTP -> gain {20*np.log10(g):+.2f} dB -> out {i1:.1f} LUFS / {p1:.1f} dBTP; limiter active {touched:.2f} s in total, max reduction {-20*np.log10(r.min()):.2f} dB")
