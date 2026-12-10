#!/bin/bash
# seedvc_batch.sh : convert PSOLA layers (work/nat2) to natural voices with Seed-VC, keeping the source pitch
ROOT=$(cd "$(dirname "$0")/.." && pwd); S=${WORK:-$ROOT/work}; SVC=${SEEDVC:-$ROOT/ext/seed-vc}
cd "$SVC"
while read src ref; do
  "$ROOT/.venv-svc/bin/python" inference.py --source $S/nat2/$src.wav --target $S/ref/$ref.wav --output $S/svc/out \
     --diffusion-steps 40 --f0-condition True --auto-f0-adjust False --fp16 False > $S/svc/log_$src.txt 2>&1 \
     && echo "ok $src" || echo "fail $src"
done <<LIST
fem_Elena Elena
fem_Evie Evie
fem_Faye Faye
fem_Isla Isla
fem_Una Una
seed_Nolan Nolan
seed_Ian Ian
seed_Dylan Leo
LIST
