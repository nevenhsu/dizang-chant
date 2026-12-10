import sys,warnings; warnings.filterwarnings("ignore")
import numpy as np, subprocess
FS=44100
def load(f,fs=FS):
    raw=subprocess.run(["ffmpeg","-loglevel","error","-i",f,"-ac","1","-ar",str(fs),"-f","f64le","-"],capture_output=True).stdout
    return np.frombuffer(raw,dtype=np.float64).copy()
def bands(x,hop=441,win=1024):
    n=(len(x)-win)//hop
    w=np.hanning(win); fr=np.fft.rfftfreq(win,1/FS)
    lo=(fr>80)&(fr<1000); hi=fr>3000
    L=np.zeros(n);H=np.zeros(n)
    for i in range(n):
        s=np.abs(np.fft.rfft(x[i*hop:i*hop+win]*w))**2
        L[i]=s[lo].sum(); H[i]=s[hi].sum()
    return 10*np.log10(L+1e-12),10*np.log10(H+1e-12)
def syllables(x,k=4):
    L,H=bands(x); Ls=np.convolve(L,np.ones(3)/3,'same')
    act=np.where(Ls>Ls.max()-40)[0]; on,off=act[0],act[-1]
    # local maxima
    pk=[i for i in range(1,len(Ls)-1) if Ls[i]>=Ls[i-1] and Ls[i]>=Ls[i+1] and Ls[i]>Ls.max()-25]
    pk=sorted(pk,key=lambda i:-Ls[i]); sel=[]
    for p in pk:
        if all(abs(p-q)>=8 for q in sel): sel.append(p)
        if len(sel)==k: break
    sel=sorted(sel)
    if len(sel)<k: return None
    b=[on]+[a+int(np.argmin(Ls[a:c])) for a,c in zip(sel[:-1],sel[1:])]+[off+1]
    return [(b[i]*0.01,b[i+1]*0.01) for i in range(k)], [round(Ls[p]-Ls[bb],1) for p,bb in zip(sel[1:],b[1:-1])]
if __name__=="__main__":
    for f in sys.argv[1:]:
        r=syllables(load(f))
        print(f.split('/')[-1], r if r is None else ([(round(a,2),round(b,2)) for a,b in r[0]], "dip dB",r[1]))
