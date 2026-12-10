#!/bin/bash
# usage: gen.sh name id
cd "${WORK:-$(cd "$(dirname "$0")/../.." && pwd)/work}/hf"
n=$1; id=$2
r=$(higgsfield generate create seed_audio_1_5 --prompt "地藏菩薩" --voice_id $id --voice_type preset --voice_style "成熟男聲，低沉、穩重、溫和，緩慢莊嚴地念誦佛號" --format wav --sample_rate 44100 --wait --json 2>/dev/null)
u=$(printf '%s' "$r" | grep -o '"result_url": "[^"]*"' | head -1 | cut -d'"' -f4)
[ -n "$u" ] && curl -fsSL "$u" -o "seed_$n.wav" && echo "ok $n" || echo "fail $n"
