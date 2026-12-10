# mensoft.py FILE... : in place, men layers only. Spreads each glottal pulse over a few ms with a flat-magnitude
# all-pass (quadratic phase: group delay rising DISP_MS over 0-4 kHz), so the voice keeps its timbre and level but
# loses the sharp pulse-per-period buzz ("磁性太麻"). Optional MEN_LP (Hz): extra low-pass (0 = none).
import os,sys,numpy as np,soundfile as sf
D=float(os.environ.get("DISP_MS","0"))/1000; LP=float(os.environ.get("MEN_LP","0"))
for p in sys.argv[1:]:
    x,fs=sf.read(p); X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/fs)
    if D>0: X=X*np.exp(-1j*np.pi*(D/4000)*np.minimum(f,4000)**2)   # tau(f)=D*f/4000 up to 4 kHz, constant above
    if LP>0: X=X/np.sqrt(1+(f/LP)**8)
    y=np.fft.irfft(X,len(x)); sf.write(p,y,fs,subtype="PCM_24")
