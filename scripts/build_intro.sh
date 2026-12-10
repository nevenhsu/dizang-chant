#!/bin/zsh
# build_intro.sh : natural slow-start intro (lines 1-5 slower, vowels sustained) -> work/var/intro_f.wav
ROOT=${0:A:h:h}; PY=$ROOT/.venv/bin/python; S=$ROOT/scripts
cd ${WORK:-$ROOT/work}
$PY $S/intro_nat.py && $PY $S/intro_proc.py
r=0.981818; inv=$(python3 -c "print(1/$r)"); AF="asetrate=44100*$r,aresample=44100,atempo=$inv"; [[ ${PRE432:-1} == 1 ]] && AF=anull   # default: already tuned to 432 in psola4ji (FM-b); PRE432=0 = old asetrate+atempo
ffmpeg -loglevel error -y -i var/intro_s.wav -af "$AF" -ar 44100 -c:a pcm_f32le var/intro_t.wav
$PY $S/dyneq.py var/intro_t.wav var/intro_e.wav && $PY $S/fixstereo.py var/intro_e.wav var/intro_f.wav && echo "intro done"
