#!/bin/bash
cd "${WORK:-$(cd "$(dirname "$0")/../.." && pwd)/work}"
n=$1; id=$2; st=$3
r=$(higgsfield generate create seed_audio_1_5 --prompt "南無地藏王菩薩。願以此功德，普及於一切，我等與眾生，皆共成佛道。地藏菩薩，地藏菩薩。" --voice_id $id --voice_type preset --voice_style "$st" --format wav --sample_rate 44100 --wait --json 2>/dev/null)
u=$(printf '%s' "$r" | grep -o '"result_url": "[^"]*"' | head -1 | cut -d'"' -f4)
[ -n "$u" ] && curl -fsSL "$u" -o "ref/$n.wav" && echo "ok $n $(ffprobe -v error -show_entries format=duration -of csv=p=0 ref/$n.wav)" || echo "fail $n"
