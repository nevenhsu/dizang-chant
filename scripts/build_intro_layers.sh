#!/bin/zsh
# build_intro_layers.sh : sing the slow intro natively. The slow rhythm is laid out BEFORE Seed-VC
# (psola2 INTRO=1), so Seed-VC re-voices the long vowels naturally; no stretching after it.
#   hf/X -> nat2/i_X -> Seed-VC -> clean/p_i_X -> clean/i_X -> clean/v_i_X -> dfn/i_X -> dfn/w_i_X
# ~2.7 min per layer on CPU. Env: SEEDVC (seed-vc dir), SVCPY (its python), default ext/seed-vc and .venv-svc
ROOT=${0:A:h:h}; PY=$ROOT/.venv/bin/python; S=$ROOT/scripts; W=${WORK:-$ROOT/work}
SVC=${SEEDVC:-$ROOT/ext/seed-vc}; SVCPY=${SVCPY:-$ROOT/.venv-svc/bin/python}
mkdir -p $W/svc/intro
for pair in fem_Elena:Elena fem_Isla:Isla fem_Evie:Evie fem_Faye:Faye fem_Una:Una seed_Nolan:Nolan seed_Ian:Ian seed_Dylan:Leo; do
  n=${pair%%:*}; ref=${pair##*:}; [[ $n == fem_* ]] && oct=1.0 || oct=0.5
  INTRO=1 $PY $S/psola2.py $W/nat2/i_$n.wav $W/hf/$n.wav $oct >/dev/null
  (cd $SVC && $SVCPY inference.py --source $W/nat2/i_$n.wav --target $W/ref/$ref.wav --output $W/svc/intro \
     --diffusion-steps 40 --f0-condition True --auto-f0-adjust False --fp16 False > $W/svc/intro/log_$n.txt 2>&1) || { echo "fail $n"; continue; }
  INTRO=1 $PY $S/psola4ji.py $W/svc/intro/vc_i_${n}_${ref}_1.0_40_0.7.wav $W/clean/p_i_$n.wav $W/nat2/i_$n.wav >/dev/null
  $PY $S/declick.py $W/clean/p_i_$n.wav $W/clean/i_$n.wav >/dev/null && echo "ok $n"
done
PREFIX=i_ $PY $S/layer_filters.py pre
args=(); for n in fem_Elena fem_Isla fem_Evie fem_Faye fem_Una seed_Nolan seed_Ian seed_Dylan; do args+=($W/clean/v_i_$n.wav $W/dfn/i_$n.wav); done
$SVCPY $S/dfn.py $args >/dev/null
PREFIX=i_ $PY $S/layer_filters.py post && echo "intro layers done"
