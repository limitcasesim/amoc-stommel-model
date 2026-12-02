"""Music bed for episode 1, synthesized from scratch (no samples, no licensing).

Key of D minor. The score follows the edit:
- every section starts on a new chord exactly at a scene change, and the bar length flexes
  per section so a whole number of bars fits (harmony marks the cut, not volume)
- the experiment builds (arpeggio, brightening pads) into the cliff, then one bar of
  near-silence on "It falls", then a cold drone for the collapse
- the 5,000 runs get a soft ticking "machine" pulse
- the critical-slowing-down section gets a heartbeat whose gap keeps getting longer
- the ending resolves to D major

Writes build/audio/music.wav (48 kHz stereo).
"""
import json
import os
import sys

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "render"))
from make import TAIL, find, load_words  # noqa: E402

SR = 48000
BUILD = os.path.join(ROOT, "build")
tl = {s["fn"]: s["start"] for s in json.load(open(os.path.join(BUILD, "timings.json")))}
words, dur = load_words()
TOTAL = dur + TAIL
N = int(TOTAL * SR) + SR


def word_t(phrase, after=0.0):
    i0 = next(i for i, w in enumerate(words) if w[1] >= after)
    i = find(words, phrase, i0)
    return words[i][1]


T_FALLS = word_t("It falls", tl["s_cliff"])
T_GOOD = word_t("Good", tl["s_validation"])

# ---------------------------------------------------------------- pitch helpers
A4 = 440.0


def hz(n):  # MIDI note number -> Hz
    return A4 * 2 ** ((n - 69) / 12)


# chord = list of MIDI notes (low to high), root used for bass
CH = {
    "Dm9": [50, 57, 60, 65, 64 + 12 - 12, 69],   # D A C F E A
    "Dm": [50, 57, 62, 65, 69],
    "Bbmaj7": [46, 53, 57, 62, 65],
    "Fmaj7": [53, 57, 60, 64, 69],
    "C": [48, 55, 60, 64, 67],
    "Csus2": [48, 55, 60, 62, 67],
    "Gm9": [43, 50, 57, 58, 62, 65],
    "A7sus": [45, 52, 57, 62, 67],
    "A": [45, 52, 57, 61, 64],
    "Am": [45, 52, 57, 60, 64],
    "Bb": [46, 53, 58, 62, 65],
    "F": [41, 53, 57, 60, 65],
    "D": [50, 57, 62, 66, 69],
    "Ebmaj7#11": [51, 58, 62, 65, 69],  # a darker colour for the collapse
}

PROG = {
    "calm": ["Dm9", "Bbmaj7", "Fmaj7", "Csus2"],
    "model": ["Dm", "Bbmaj7", "Gm9", "A7sus"],
    "test": ["Dm", "Fmaj7", "Bbmaj7", "C"],
    "build": ["Dm", "Dm", "Bbmaj7", "A7sus"],
    "cold": ["Dm9", "Gm9", "Bbmaj7", "A7sus"],
    "drone": ["Dm", "Ebmaj7#11", "Dm", "A7sus"],
    "research": ["Dm9", "Bbmaj7", "Gm9", "Am"],
    "end": ["Bbmaj7", "F", "C", "D"],
}

# (start time, end time, progression, settings)
# pad: level; bright: harmonic rolloff; arp: None/"8"/"16"; sub: bass level; tick; bell; heart
S = []


def sec(t0, t1, prog, **kw):
    S.append((t0, t1, prog, kw))


sec(0.0, tl["s_paradox_map"], "build", pad=0.8, bright=3.0, arp="8", arp_lvl=0.35, sub=0.6, rise=True)
sec(tl["s_paradox_map"], tl["s_rapid"], "calm", pad=0.75, bright=2.5, sub=0.5, bell=True)
sec(tl["s_rapid"], tl["s_two_box"], "calm", pad=0.8, bright=3.0, arp="8", arp_lvl=0.2, sub=0.5)
sec(tl["s_two_box"], tl["s_theory"], "model", pad=0.75, bright=3.0, arp="8", arp_lvl=0.3, sub=0.6)
sec(tl["s_theory"], T_GOOD, "test", pad=0.75, bright=3.0, arp="8", arp_lvl=0.3, sub=0.6, end_on="F")
sec(T_GOOD, T_FALLS, "build", pad=0.85, bright=2.5, arp="8", arp_lvl=0.4, sub=0.7, rise=True, tick=0.4)
sec(T_FALLS, T_FALLS + 3.5, None)  # the break
sec(T_FALLS + 3.5, tl["s_nahosmip"], "drone", pad=0.7, bright=1.6, sub=0.8)
sec(tl["s_nahosmip"], tl["s_sliders"], "research", pad=0.7, bright=2.2, sub=0.5)
sec(tl["s_sliders"], tl["s_same_shape"], "model", pad=0.75, bright=3.2, arp="16", arp_lvl=0.25, sub=0.6, tick=1.0)
sec(tl["s_same_shape"], tl["s_whatchanges"], "research", pad=0.7, bright=2.2, sub=0.5, bell=True)
sec(tl["s_whatchanges"], tl["s_back_runs"], "cold", pad=0.75, bright=1.8, sub=0.6, bell=True)
sec(tl["s_back_runs"], tl["s_lesson"], "model", pad=0.65, bright=2.0, sub=0.5, heart=True)
sec(tl["s_lesson"], TOTAL, "end", pad=0.5, bright=2.4, arp="8", arp_lvl=0.12, sub=0.35, fade_end=True)

rng = np.random.default_rng(1961)
HP_TICK = butter(4, 2800, "highpass", fs=SR, output="sos")
L = np.zeros(N)
R = np.zeros(N)


def add(sig, t0, pan=0.0, gain=1.0):
    i = int(t0 * SR)
    if i >= N or len(sig) == 0:
        return
    sig = sig[: N - i] * gain
    L[i:i + len(sig)] += sig * np.sqrt(0.5 * (1 - pan))
    R[i:i + len(sig)] += sig * np.sqrt(0.5 * (1 + pan))


def env(n, a, r, sustain_len):
    """attack a s, hold, release r s; total n samples."""
    t = np.arange(n) / SR
    e = np.minimum(1.0, t / max(a, 1e-3))
    rel_start = sustain_len
    e = np.where(t > rel_start, e * np.exp(-(t - rel_start) / max(r, 1e-3) * 3), e)
    return e


def pad_voice(f, length, bright, detune):
    n = int((length + 2.5) * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for k in range(1, 9):
        w = (1 / k) * np.exp(-(k - 1) / bright)
        ph = rng.uniform(0, 2 * np.pi)
        out += w * np.sin(2 * np.pi * f * k * (1 + detune) * t + ph)
    lfo = 1 + 0.08 * np.sin(2 * np.pi * rng.uniform(0.05, 0.12) * t + rng.uniform(0, 6))
    return out * env(n, 1.4, 2.0, length) * lfo


def pluck(f, bright=1.0):
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t + 0.6 * bright * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t * 6))
    return s * np.exp(-t * 3.2) * np.minimum(1, t / 0.004)


def bell(f):
    n = int(5 * SR)
    t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t * 0.9) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 1.8)
         + 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 3.5))
    return s * np.minimum(1, t / 0.003)


def sub(f, length):
    n = int((length + 1.5) * SR)
    t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * env(n, 0.6, 1.2, length)


def tick():
    n = int(0.03 * SR)
    x = rng.standard_normal(n)
    x = sosfilt(HP_TICK, x)
    return x * np.exp(-np.arange(n) / SR * 160)


def heart():
    n = int(0.45 * SR)
    t = np.arange(n) / SR
    f = 62 * np.exp(-t * 4)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
    return s


for (t0, t1, prog, kw) in S:
    if prog is None:
        continue
    length = t1 - t0
    nb = max(1, int(round(length / 3.0)))
    bar = length / nb
    chords = [PROG[prog][b % 4] for b in range(nb)]
    if kw.get("end_on"):
        chords[-1] = kw["end_on"]
    elif nb > 1 and prog not in ("end",):
        chords[-1] = "A7sus"  # walk home to the dominant before the next section's tonic
    if prog == "end":
        chords = [PROG["end"][min(b, 3)] if b < nb - 1 else "D" for b in range(nb)]
    for b, cn in enumerate(chords):
        tb = t0 + b * bar
        notes = CH[cn]
        prog_f = b / max(1, nb - 1)
        bright = kw.get("bright", 2.5) * ((0.7 + 0.8 * prog_f) if kw.get("rise") else 1.0)
        # pads: upper chord tones, two detuned voices each
        for j, nn in enumerate(notes[1:]):
            for det in (-0.0018, 0.0021):
                add(pad_voice(hz(nn), bar, bright, det), tb, pan=(j - 2) * 0.25 + det * 80,
                    gain=0.05 * kw.get("pad", 0.7))
        # sub bass on the root
        add(sub(hz(notes[0] - 12 if notes[0] > 45 else notes[0]), bar), tb, gain=0.16 * kw.get("sub", 0.5))
        # arpeggio
        if kw.get("arp") and not (t0 == 0.0 and b == 0):
            steps = 8 if kw["arp"] == "8" else 16
            seq = notes[1:] + notes[1:-1][::-1]
            lvl = kw.get("arp_lvl", 0.3) * ((0.5 + 0.7 * prog_f) if kw.get("rise") else 1.0)
            for k in range(steps):
                nn = seq[k % len(seq)] + 12
                add(pluck(hz(nn), bright / 5), tb + k * bar / steps + rng.normal(0, 0.006), pan=0.35 * np.sin(k),
                    gain=0.034 * lvl * rng.uniform(0.85, 1.15))
        if kw.get("tick"):
            for k in range(16):
                add(tick(), tb + k * bar / 16, pan=0.3 * (1 if k % 2 else -1),
                    gain=0.04 * kw["tick"] * (1.0 if k % 4 == 0 else 0.55))
        if kw.get("bell") and b % 2 == 0:
            add(bell(hz(notes[-1] + 12)), tb + 0.02, pan=-0.3 if b % 4 else 0.3, gain=0.035)
    if kw.get("heart"):
        tt, gap = t0 + 0.8, 0.85
        while tt < t1 - 0.5:
            add(heart(), tt, gain=0.22)
            add(heart(), tt + 0.22, gain=0.13)
            gap *= 1.07  # the gap between beats keeps growing: critical slowing down
            tt += gap

t = np.arange(N) / SR
b0, b1 = T_FALLS - 0.45, T_FALLS + 3.5
gd = np.ones(N)
gd = np.where((t > b0) & (t < b1), np.clip(1 - (t - b0) / 0.2, 0.0, 1), gd)
sw = np.clip((t - b1) / 4.0, 0, 1) ** 2  # 4 s swell from silence
gd = np.where(t >= b1, 0.3 + 0.7 * sw, gd) * np.where(t >= b1, np.clip((t - b1) / 0.5, 0, 1), 1)
L *= gd; R *= gd

# reverb: exponentially decaying noise, 2.8 s
ir_n = int(2.8 * SR)
ti = np.arange(ir_n) / SR
irL = rng.standard_normal(ir_n) * np.exp(-ti * 2.6)
irR = rng.standard_normal(ir_n) * np.exp(-ti * 2.6)
irL /= np.sqrt((irL ** 2).sum()); irR /= np.sqrt((irR ** 2).sum())
wetL = fftconvolve(L, irL)[:N]
wetR = fftconvolve(R, irR)[:N]
L2 = 0.75 * L + 0.55 * wetL
R2 = 0.75 * R + 0.55 * wetR

# gentle fade-in; exponential fade-out over the tail
g = np.clip(t / 3.0, 0, 1) ** 1.5
g *= np.where(t > TOTAL - 5.0, np.exp(-np.clip(t - (TOTAL - 5.0), 0, None) / 1.4), 1.0)
L2 *= g; R2 *= g



def peaking(f0, gain_db, q):
    a = 10 ** (gain_db / 40); w0 = 2 * np.pi * f0 / SR; al = np.sin(w0) / (2 * q)
    b = np.array([1 + al * a, -2 * np.cos(w0), 1 - al * a]); aa = np.array([1 + al / a, -2 * np.cos(w0), 1 - al / a])
    return np.hstack([b / aa[0], aa / aa[0]])[None, :]


for f0, gdb, q in [(1500, -3.0, 0.9), (200, -2.0, 1.0)]:  # leave room where the voice sits
    sos = peaking(f0, gdb, q)
    L2 = sosfilt(sos, L2); R2 = sosfilt(sos, R2)
st = np.stack([L2, R2], 1)[: int(TOTAL * SR)]
st /= np.abs(st).max() / 0.89
import soundfile as sf  # noqa: E402
sf.write(os.path.join(BUILD, "audio", "music.wav"), st.astype(np.float32), SR)
json.dump({"sections": [(a, b, p) for a, b, p, _ in S], "break": [b0, b1]},
          open(os.path.join(BUILD, "audio", "music_cues.json"), "w"), indent=1)
print(f"music: {TOTAL:.1f}s, {len(S)} sections, break at {T_FALLS:.2f}s")
