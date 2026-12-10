#!/bin/zsh
# Five lead-rotation choir variants, 4 women (Evie left out: most pitch wobble, FJ-b) (each used for 100 lines; mirrored L/R for lines 501-1000) + solo cantor (line 1)
ROOT=${0:A:h:h}; B=$ROOT/scripts/build_variant.sh; D=dfn
E=$D/w_fem_Elena.wav; I=$D/w_fem_Isla.wav; F=$D/w_fem_Faye.wav; U=$D/w_fem_Una.wav
MG=${MEN_G:-0.25}   # men level (HC: 0.25; was FK-c 0.35)
M="$D/w_seed_Nolan.wav:$MG:-0.25 $D/w_seed_Ian.wav:$MG:0.25 $D/w_seed_Dylan.wav:$MG:0"   # men, an octave below
# spec = file:gain:pan[:lead]  (lead keeps its consonants; others' s/sh hiss ducked to 5%)
$B 0 "$E:0.9:-0.45:lead $I:0.9:0.45:lead $F:0.85:-0.15 $U:0.85:0.15 $M" &
$B 1 "$F:0.9:-0.4:lead $U:0.9:0.4:lead $E:0.85:0.15 $I:0.85:-0.15 $M" &
$B 2 "$U:0.9:0.35:lead $E:0.9:-0.35:lead $I:0.85:0.15 $F:0.85:-0.15 $M" &
$B 3 "$I:0.9:-0.4:lead $F:0.9:0.45:lead $E:0.85:0.1 $U:0.85:-0.2 $M" &
$B 4 "$I:0.9:0.4:lead $U:0.9:-0.4:lead $E:0.85:-0.15 $F:0.85:0.2 $M" &
$B 9 "$E:0.9:0:lead" &
wait
