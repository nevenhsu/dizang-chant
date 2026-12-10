#!/bin/bash
# Natural singing bowl (Seed Audio, ~0.1 credit). Chosen take: work/bowl/b1.wav (fundamental ~250 Hz, retuned x0.864 -> 216 Hz)
cd "${WORK:-$(cd "$(dirname "$0")/../.." && pwd)/work}/bowl"
higgsfield generate create seed_audio --sample_rate 48000 --wait --json --prompt "A single gentle strike of a large Tibetan singing bowl with a soft mallet, recorded close in a quiet wooden meditation hall. Warm deep fundamental tone with natural shimmering beating overtones, a long resonance that slowly fades out completely over about 20 seconds. Only the bowl, no music, no voice, no other sounds." > job.json
