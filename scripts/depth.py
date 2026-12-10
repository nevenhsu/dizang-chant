# depth.py : near/far placement of each singer in the hall (used by mix.py and intro_nat.py).
#   Each singer stands at a distance d (0 near .. 1 far); a lead cantor steps forward (d x 0.3).
#   Farther = quieter direct sound + duller direct sound (air, off-axis), same reverb send -> less direct, more room.
#   DEPTH (env, default 2 = GN-b; 0 = off) scales it: per unit up to -6 dB direct and -6 dB above 2.5 kHz for the farthest.
import os,numpy as np
import room
DEPTH=float(os.environ.get("DEPTH","2"))   # GN-b (chosen); 0 = everyone at the same distance
# ROOM=hall: each singer's own reverb level (dB re. their nominal level), near -> far. Near singers dry and clear, far ones mostly room.
REV_NEAR=float(os.environ.get("REV_NEAR","-9")); REV_FAR=float(os.environ.get("REV_FAR","-6"))   # GP-b
DIST={"Elena":0.1,"Isla":0.35,"Faye":0.6,"Una":0.85,"Evie":0.5,"Nolan":0.45,"Ian":0.7,"Dylan":0.95}
def dist(name,lead): d=DIST.get(name.split("_")[-1].split(".")[0],0.5); return d*0.3 if lead else d
def place(x,name,lead,fs):
    """-> (direct, reverb send) for one singer's mono track."""
    if DEPTH<=0: return (x,x*10**(REV_NEAR/20)) if room.ROOM=="hall" else (x,x)
    d=dist(name,lead); X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/fs)
    hf=np.clip(np.log2(np.maximum(f,1)/2500)+1,0,1)          # shelf: 0 below 1.25 kHz, full from 2.5 kHz
    direct=np.fft.irfft(X*10**(-DEPTH*6*d*hf/20),len(x))*10**(-DEPTH*6*d/20)
    if room.ROOM=="hall": return direct, x*10**((REV_NEAR+(REV_FAR-REV_NEAR)*d)/20)
    return direct, x*10**(DEPTH*2*d/20)
