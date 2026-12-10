#!/bin/zsh
# clean_layers.sh : step 5 for all 8 layers, loop (w_) and intro (w_i_), from the Seed-VC outputs.
#   psola4ji (melody + just intonation, TIGHT) -> declick -> layer_filters pre -> DeepFilterNet -> layer_filters post -> SRS (GK-c)
# Env: TIGHT (default 0.5, chosen in FI-a; 1 = untouched speech-tone glides), SVCPY (python with DeepFilterNet; default .venv-svc)
#      VC (Seed-VC outputs: default svc/s3 = 100 steps, cfg 0.0, chosen S3; VC=old = svc/out|test|intro 40/0.7)
#      SRS (default 1: Smule Renaissance Small on every w_ layer, chosen GK-c; SRS_PASSES default 2, GY), SRSPY (python with torch/torchaudio), SRS_DIR (see srs.py)
ROOT=${0:A:h:h}; PY=$ROOT/.venv/bin/python; S=$ROOT/scripts; W=${WORK:-$ROOT/work}
SVCPY=${SVCPY:-$ROOT/.venv-svc/bin/python}
LAYERS=(fem_Elena:Elena fem_Isla:Isla fem_Evie:Evie fem_Faye:Faye fem_Una:Una seed_Nolan:Nolan seed_Ian:Ian seed_Dylan:Leo)
for pair in $LAYERS; do
  n=${pair%%:*}; ref=${pair##*:}
  if [[ ${VC:-s3} == old ]]; then vc=$W/svc/out/vc_${n}_${ref}_1.0_40_0.7.wav; [[ -f $vc ]] || vc=$W/svc/test/vc_${n}_${ref}_1.0_40_0.7.wav; vi=$W/svc/intro/vc_i_${n}_${ref}_1.0_40_0.7.wav   # Elena's old loop output lives in svc/test
  else vc=$W/svc/s3/vc_${n}_${ref}_1.0_100_0.0.wav; vi=$W/svc/s3/vc_i_${n}_${ref}_1.0_100_0.0.wav; fi
  ( $PY $S/psola4ji.py $vc $W/clean/p_$n.wav $W/nat2/$n.wav >/dev/null && $PY $S/declick.py $W/clean/p_$n.wav $W/clean/$n.wav >/dev/null ) &
  ( INTRO=1 $PY $S/psola4ji.py $vi $W/clean/p_i_$n.wav $W/nat2/i_$n.wav >/dev/null \
    && $PY $S/declick.py $W/clean/p_i_$n.wav $W/clean/i_$n.wav >/dev/null ) &
done; wait
$PY $S/layer_filters.py pre && PREFIX=i_ $PY $S/layer_filters.py pre
args=(); for pair in $LAYERS; do n=${pair%%:*}; args+=($W/clean/v_$n.wav $W/dfn/$n.wav $W/clean/v_i_$n.wav $W/dfn/i_$n.wav); done
$SVCPY $S/dfn.py $args >/dev/null 2>&1
$PY $S/layer_filters.py post && PREFIX=i_ $PY $S/layer_filters.py post || exit 1
if [[ ${SRS:-1} == 1 ]]; then   # last step (GK-c): vocal restoration, lowers the 2-6k "radio" harshness; in place on w_ files
  args=(); for pair in $LAYERS; do n=${pair%%:*}; args+=($W/dfn/w_$n.wav $W/dfn/w_$n.wav $W/dfn/w_i_$n.wav $W/dfn/w_i_$n.wav); done
  for k in $(seq ${SRS_PASSES:-2}); do   # GY: a second pass weakens the Seed-VC "electric" buzz further
    ${SRSPY:?set SRSPY (python for srs.py) or SRS=0} $S/srs.py $args >/dev/null || exit 1
  done
  export LP_FEM=${LP_FEM:-6000} LP_MEN=${LP_MEN:-4000}   # GM-a: SRS regrows the highs (men 6-9k -59 -> -21 dB): low-pass again
  $PY $S/layer_filters.py lp && PREFIX=i_ $PY $S/layer_filters.py lp || exit 1
  export CONS_DB=${CONS_DB:-10}   # GQ-b: SRS also made consonant hiss 4-11 dB louder; down 10 dB above 2.5 kHz in unvoiced frames
  $PY $S/layer_filters.py cons && PREFIX=i_ $PY $S/layer_filters.py cons || exit 1
fi
DISP_MS=${DISP_MS:-4} $PY $S/mensoft.py $W/dfn/w_seed_*.wav $W/dfn/w_i_seed_*.wav || exit 1   # HC-b: smear each men's glottal pulse 4 ms ("磁性太麻")
(cd $S/.. && MODE=${PU_MODE:-hf} PU_DB=${PU_DB:-8} $PY $S/pu_intro.py $W/dfn/w_i_*.wav) || exit 1   # HD-b: intro 菩 aspiration, -8 dB above 2.5k inside 菩
echo "layers done (TIGHT=${TIGHT:-0.5} VC=${VC:-s3} SRS=${SRS:-1})"
