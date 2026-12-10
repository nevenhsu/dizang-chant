#!/bin/zsh
# build_variant.sh IDX "layer specs..." -> work/var/f$IDX.wav  (seamless choir loop: 14.4 s = the three sung cycles, or 4.8 s with FULL=0)
ROOT=${0:A:h:h}; PY=$ROOT/.venv/bin/python; S=$ROOT/scripts
cd ${WORK:-$ROOT/work}
i=$1; shift
DUCK=0.05 WARM=1 $PY $S/mix.py var/m$i.wav 0.22 1.8 ${=1} >/dev/null      # mix layers + warm hall
$PY $S/sasoft.py var/m$i.wav var/s$i.wav                                  # soften 薩 sibilance
r=0.981818; inv=$(python3 -c "print(1/$r)"); AF="asetrate=44100*$r,aresample=44100,atempo=$inv"; [[ ${PRE432:-1} == 1 ]] && AF=anull   # default: already tuned to 432 in psola4ji (FM-b); PRE432=0 = old asetrate+atempo                               # A=440 -> A=432
ffmpeg -loglevel error -y -stream_loop 2 -i var/s$i.wav -af "$AF" -ar 44100 var/t$i.wav
$PY - $i <<'PY'
import sys,soundfile as sf,numpy as np
i=sys.argv[1]; t,fs=sf.read(f"var/t{i}.wav"); n=sf.info(f"var/s{i}.wav").frames; k=int(0.02*fs)   # loop length (14.4 s, or 4.8 s with FULL=0)
y=t[n:2*n].copy(); ext=t[2*n:2*n+k]; w=np.linspace(0,1,k)[:,None]; y[:k]=y[:k]*w+ext*(1-w)   # seamless loop seam
sf.write(f"var/r{i}.wav",y,fs,subtype="PCM_24")
PY
$PY $S/dyneq.py var/r$i.wav var/v$i.wav                                   # tame 2-3.5k peaks + sibilance
$PY $S/fixstereo.py var/v$i.wav var/f$i.wav                               # L/R balance, side HF -6 dB
echo "f$i done"
