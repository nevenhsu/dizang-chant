#!/bin/zsh
# build_full.sh : the full 1,000-line output -> work/out/地藏菩薩聖號1000聲.{wav,mp3}, then programmatic checks.
# render -> stereo balance (PAD=1: not a loop) -> deblip (strong, FR-c) -> finalize: fixed gain to -16 LUFS, peaks to -1.5 dBTP
# (not ffmpeg loudnorm: it falls back to dynamic mode here and flattens the planned fade-in / deepening)
set -e
cd "$(dirname "$0")/.."
PY=.venv/bin/python; O=work/out; N="$O/地藏菩薩聖號1000聲"; mkdir -p $O
$PY scripts/render.py $O/full_raw.wav
PAD=1 $PY scripts/fixstereo.py $O/full_raw.wav $O/full_fs.wav
$PY scripts/deblip.py $O/full_fs.wav $O/full_clean.wav
$PY scripts/noise.py $O/full_fs.wav $O/full_clean.wav
$PY scripts/finalize.py $O/full_clean.wav "$N.wav"             # one fixed gain to -16 LUFS + few-ms true-peak limiter at -1.5
$PY scripts/noise.py "$N.wav"
ffmpeg -hide_banner -loglevel error -y -i "$N.wav" -c:a libmp3lame -b:a 320k "$N.mp3"
$PY scripts/verify.py "$N.wav"
rm -f $O/full_raw.wav $O/full_fs.wav   # full_clean.wav kept so finalize.py can be re-run alone
