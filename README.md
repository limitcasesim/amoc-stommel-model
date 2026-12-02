# I Simulated an AMOC Collapse 5,000 Times

Code and data for the video. Everything in it comes out of this repository: the model, the 5,000-run ensemble, the animation, the music and the captions.

To check the numbers without rendering anything, install the requirements and run `python -m pytest model` and `python model/run_experiments.py`. The results land in `build/model/results.json`, which is already committed so you can compare.

## Layout

- `model/stommel.py`: the Stommel (1961) two-box model in nondimensional form (Dijkstra 2005). dT/dt = η1 − T(1+|T−S|), dS/dt = η2 − S(η3+|T−S|), flow q = T − S, scaled so the strong state is 17 Sv.
- `model/test_stommel.py`: 6 tests (steady states, bistability, fold, unstable middle branch, recovery fold = η1·η3).
- `model/run_experiments.py`: validation sweep, experiment 1 ramp, nudge test, 5,000-run ensemble. Writes `build/model/*.npz` and `results.json`.
- `tools/tts.py`: ElevenLabs voiceover (custom Voice Design voice, `eleven_v4_turbo`) with word timestamps. `--only=0,2` regenerates single chunks. Needs `ELEVENLABS_API_KEY` in `.env`; never commit it.
- `tools/thumbs.py`: four text-free thumbnail backgrounds.
- `render/engine.py`, `render/scenes.py`, `render/make.py`: frame renderer. Each scene is a function of time, anchored to words in the voiceover.
- `tools/music.py`: the soundtrack, synthesized in numpy and timed to the scenes. `tools/mix.py`: ducks it under the voice and masters to -14 LUFS.
- `tools/exports.py`: captions and chapters.

The voiceover audio and the video files are not in the repository. `build/audio/alignment.json` holds the word timings, so the animation can be re-rendered without ElevenLabs.

## Rebuild

```
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt
.venv/Scripts/python -m pytest model
.venv/Scripts/python model/run_experiments.py
.venv/Scripts/python tools/tts.py            # costs ElevenLabs characters
.venv/Scripts/python render/make.py preview  # 1280x720
.venv/Scripts/python render/make.py final    # 1920x1080
.venv/Scripts/python tools/music.py
.venv/Scripts/python tools/mix.py
.venv/Scripts/python tools/exports.py
```

`NPROC` sets the number of render workers (default 12; 24 runs out of memory on 32 GB).

## Key numbers (from build/model/results.json)

- Validation: 39 solved steady states vs. the analytic curve, max error 1.5e-14.
- Collapse fold at dial 1.22 (flow 5.1 Sv → −1.8 Sv). Recovery only below dial 0.90.
- 5,000 runs: tipping point from 0.64 to 2.25, middle half 1.08–1.49, median 1.27.
- Recovery time after a nudge: 0.66 at 10% of the way to the fold, 6.04 at 99% (9.2×). The stopwatch in the video times the actual nudge until it has faded to 1/e: 0.35 vs 3.15 (9.0×).

## Not a forecast

Two boxes have no geography and no calendar. Regional numbers in the video come from van Westen & Baatsen (2025), Goddard et al. (2015) and Ben-Yami et al. (2024), named on screen.

Do not commit `.env` or the key document.
