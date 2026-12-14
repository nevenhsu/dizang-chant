# Buddhist Chant Recitation Audio Toolkit (dizang-chant)

![Dizang Pusa: a temple hall at dawn with a Ksitigarbha statue and a singing bowl](docs/img/cover.jpg)

[中文](README.md) ｜ **English** ｜ [日本語](README.ja.md)

This project makes Buddhist name-recitation audio with AI. The audio is meant for group practice (共修): listeners chant along and gradually settle into focus. The goal is for the AI voices to sound like a group of real people chanting together in a temple hall, so the recording holds up over long listening.

The repo demonstrates the whole method with **1,000 recitations of the name of Ksitigarbha Bodhisattva (「地藏菩薩」, *Dìzàng Púsà*)**. It holds the code, the aesthetic principles, the measurement methods, and every pitfall hit along the way, so you can reuse it for other chants (e.g. Amitābha 「阿彌陀佛」, Avalokiteśvara 「觀世音菩薩」).

> The detailed docs under `docs/` are written in Traditional Chinese. AI assistants can read them directly.

## Listen

- **YouTube video**: [Ksitigarbha 1,000 recitations](https://youtu.be/7wQwbNA7Tf4) (20 min 47 s, with an on-screen counter)
- **Finished audio (version 2)**: [Ksitigarbha 1,000 recitations (MP3, 20 min 47 s, ~50 MB)](https://github.com/nevenhsu/dizang-chant/releases/download/v2/dizang-chant-1000-v2.mp3)
- **Before and after optimization** (same passages):

  | Passage | Original | Optimized |
  |---|---|---|
  | Opening, 0–45 s | [v1-open](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v1-open.mp3) | [v2-open](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v2-open.mp3) |
  | Line 100 (chime, group change) | [v1-line100](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v1-line100.mp3) | [v2-line100](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v2-line100.mp3) |
  | Ending, last 50 s | [v1-end](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v1-end.mp3) | [v2-end](https://github.com/nevenhsu/dizang-chant/releases/download/listening-trials/v2-end.mp3) |

- **Every optimization trial**: [listening-trials](https://github.com/nevenhsu/dizang-chant/releases/tag/listening-trials), 205 clips of about 30–50 s each. The codes match the decisions in [docs/LESSONS.md](docs/LESSONS.md), and `-ref` marks the comparison clip of each round.

## The demo

- **Voices**: 1,000 recitations of 「地藏菩薩」. Four women lead and sing; three men join an octave below. It is unison, not harmony.
- **Space**: every voice sits in the same temple hall, and each singer is at a different distance.
- **Instruments**: a singing bowl tuned to 432 Hz rings underneath and gets sparser over time. A small hand chime (引磬) marks every 100th recitation.
- **Structure**:
  1. A slow start where singers join one by one.
  2. The lead group changes every 100 recitations.
  3. The sound gradually deepens.
  4. The last syllable is sung at full level, then the hall's reverb, the bowl and the chime ring out into silence.

The voices are AI-generated:
1. Generate one spoken recitation.
2. Lay out the melody and rhythm in code.
3. Convert it to a natural singing voice.
4. Clean up each layer.
5. Mix everything into one hall.

The melody follows the four-line unison style of Dharma Drum Mountain's (法鼓山) [four-character Amitābha chant 「阿彌陀佛四字佛號」](https://youtu.be/lbHBOmmYDmY).

> The audio contains only the chant. The sources are AI-generated (Higgsfield Seed Audio and open-source models). Please label it as AI-generated when publishing.

## Making another chant

- **Tutorial for AI assistants**: [docs/NEW_CHANT.md](docs/NEW_CHANT.md). It covers what to ask the creator, which files to change, and in what order.
- **Aesthetics and optimization logic**: [docs/CRAFT.md](docs/CRAFT.md). It explains how to turn listener words like "noisy", "robotic" or "buzzy" into things you can measure and fix.
- **Pitfalls**: [docs/LESSONS.md](docs/LESSONS.md). Every direction that was tried, dropped or chosen is listed with numbers.

## Video counter

For an on-screen "recitation N" counter, use the timestamps in [docs/video/](docs/video/):

| File | Contents |
|---|---|
| `counter.csv` | Start time (seconds and timecode) of every recitation. Line 1 starts at 15.000 s and line 1,000 at 1215.600 s. Show N from its start until the next line starts. |
| `counter.srt` | The same counter as subtitles ("n / 1000"). Most video editors can import it. |
| `events.csv` | Times of the bowl strikes and chimes. |

`scripts/timestamps.py` generates them from the mix timeline. They use the same grid that `verify.py` checks against the audio.

## Video

The audio is turned into a YouTube video: 5 views of the same temple hall, each a very quiet seamless loop with only small motion (incense smoke, candle flames, dust in the light, leaves outside the window). Scenes change at the chime, the recitation number sits in the lower left, and the first frame is the cover.

```
AI stills (one temple hall; each image uses the previous one as reference)
  → check fingers, smoke and light rays; fix mistakes with inpainting
  → cover: a still + calligraphy title, also used as the video's first frame
  → generate 15 s clips (same first and last frame) → measure hidden camera zoom; regenerate if any
  → upscale to 1080p → freeze the statue, restore the halo → add very faint air, drifting mist and dust
  → composite: opening slowly brightens → 5 scenes → ending dims (statue stays brighter) + counter + audio
```

Pipeline, aesthetics, rules, pitfalls and a YouTube description template: [docs/VIDEO.md](docs/VIDEO.md) (Traditional Chinese).

## What was fixed

After version 1, the creator listened section by section on headphones and raised the problems below. For each one, we first measured the source, then made 2–3 options for the creator to choose from.

| What was heard | Cause | Fix |
|---|---|---|
| Telephone / radio / cheap-mic sound | Harshness at 2–6 kHz from AI voice conversion (Seed-VC) | Seed-VC with 100 steps and cfg 0; SRS vocal restoration at the end |
| "Electric" buzz, robotic | Gaps between harmonics too deep and clean, like a synthesizer | SRS applied twice; harmonic-gap cleaning turned off; no consonant cutting after the mix |
| Clicks and chirps | Isolated small spikes left by processing; SRS regrows the highs | Low-pass again after SRS; de-blip every output and report before/after |
| Breath noise on 「菩薩」 (*pú-sà*) | High-frequency aspiration of the consonants, boosted again later | −10 dB in unvoiced frames per layer; in the slow opening, 「菩」's highs −8 dB more |
| Men's voices too buzzy | Each glottal pulse too sharp | All-pass filter smears each pulse over 4 ms; men 3 dB quieter |
| Unison sounds "fuzzy" | Layers glide differently in pitch and beat against each other | Pull each layer halfway to the note; drop the least steady singer |
| Too close, dull | Voices too dry, too little high end | Add "air" and place the voices in the hall |
| Reverbs blur together, dizzy | Several different reverbs stacked | One hall for everything (voices, bowl, chime) |
| Everyone at the same distance | Same level, tone and reverb for every layer | Distance sets each singer's direct level, high end and reverb send |
| Opening feels sudden | Tempo too fast (not volume) | First 5 recitations sung slowly; singers join one or two per line |
| Repetitive over time | The same passage looping | 5 lead groups rotate every 100 lines; three takes alternate; bowl strength varies |
| Ending too quiet | Instrument and reverb levels drifted after the hall change | Recalibrate the closing bowl, chime and reverb across the whole piece |

Failed directions matter just as much:
- **Slowing down the mixed opening** → obviously post-processed, because the consonants and reverb stretch too.
- **Stretching vowels after voice conversion** → mechanical hum. Lay out the slow rhythm *before* conversion instead.
- **Cutting the highs of 「菩薩」 after the mix** → exposes the electric buzz.
- **Cleaning between harmonics** → more synthetic.
- **Low-passing the men** → rougher, not smoother.
- **A separate reverb per part** → dizzy.
- **Comparing noise after de-blipping** → picks the wrong version.

## Pipeline

```
One spoken recitation (AI-generated)
  → melody and rhythm (stretch vowels only, consonants untouched)
  → Seed-VC: natural singing voice
  → back to the melody, just intonation, A=432
  → denoise → SRS restoration ×2 → clean up its side effects (highs, consonants, men's pulses)
  → each singer placed by distance in one hall; 5 lead groups
  → timeline: slow opening, bowl, chime, deepening, ending
  → de-blip, loudness −16 LUFS → final
```

## Rebuild

```bash
uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt
brew install ffmpeg
```

`work/` holds all audio sources and intermediate files and is not in git. With an existing `work/` you can start at the mixing step:

```bash
scripts/build_all_variants.sh          # 5 lead groups + solo lead → work/var/f*.wav
scripts/build_intro.sh                 # slow opening → work/var/intro_f.wav
.venv/bin/python scripts/render.py OUT.wav 0 45      # render a passage (seconds); then de-blip and normalize, see WORKFLOW §8
scripts/build_full.sh                  # full output + checks → work/out/
```

Rebuilding the voices (`scripts/clean_layers.sh`) needs Seed-VC, DeepFilterNet and SRS environments. See [docs/WORKFLOW.md](docs/WORKFLOW.md).

## Docs

- [AGENTS.md](AGENTS.md): working rules for AI assistants (read first)
- [docs/NEW_CHANT.md](docs/NEW_CHANT.md): making another chant with this project (for AI assistants)
- [docs/CRAFT.md](docs/CRAFT.md): aesthetics, sound-optimization logic, and how to turn what is heard into numbers
- [docs/WORKFLOW.md](docs/WORKFLOW.md): full pipeline, commands and parameters, to-dos
- [docs/VIDEO.md](docs/VIDEO.md): the video (stills, cover, generating and fixing clips, compositing, YouTube description): pipeline, aesthetics and pitfalls
- [docs/LESSONS.md](docs/LESSONS.md): pitfalls, and every decision of the creator with numbers

## Third-party tools

No third-party code is bundled. Each tool is used under its own license:

- [Seed-VC](https://github.com/Plachtaa/seed-vc): singing voice conversion. This project's changes are in `patches/`.
- [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet): denoising
- [Smule Renaissance Small](https://huggingface.co/smulelabs/Smule-Renaissance-Small): vocal restoration
- [pyworld](https://github.com/JeremyCCHsu/Python-Wrapper-for-World-Vocoder): pitch analysis
- ffmpeg
