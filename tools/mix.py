"""Mix voice + music with ducking, then master to -14 LUFS / -1 dBTP.

in:  build/audio/vo_master.wav (mono), build/audio/music.wav (stereo)
out: build/audio/mix_master.wav (stereo 48 kHz)
"""
import json
import os
import subprocess

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, "build", "audio")
MUSIC_DB = -14.0   # music level in the gaps, relative to its own render
DUCK_DB = -6.5     # extra reduction while the narrator talks

vo, sr = sf.read(os.path.join(A, "vo_master.wav"))
mu, sr2 = sf.read(os.path.join(A, "music.wav"))
assert sr == sr2 == 48000
n = max(len(vo), len(mu))
vo = np.pad(vo, (0, n - len(vo)))
mu = np.pad(mu, ((0, n - len(mu)), (0, 0)))

# voice activity from a 50 ms RMS, then attack 80 ms / release 600 ms smoothing
rms = np.sqrt(uniform_filter1d(vo ** 2, int(0.05 * sr)))
active = (20 * np.log10(rms + 1e-9) > -45).astype(float)
target = 10 ** ((MUSIC_DB + DUCK_DB * active) / 20)
# one-pole smoother, decimated for speed
hop = 48
tg = target[::hop]
out = np.empty_like(tg)
g = tg[0]
a_att = np.exp(-hop / (0.08 * sr))
a_rel = np.exp(-hop / (0.6 * sr))
for i, x in enumerate(tg):
    a = a_att if x < g else a_rel
    g = a * g + (1 - a) * x
    out[i] = g
gain = np.repeat(out, hop)[:n]

mix = np.stack([vo, vo], 1) + mu * gain[:, None]
pre = os.path.join(A, "mix_pre.wav")
sf.write(pre, mix.astype(np.float32), sr)


def measure(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "loudnorm=I=-14:TP=-1:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    return json.loads(r[r.rindex("{"):r.rindex("}") + 1])


m = measure(pre)
af = (f"loudnorm=I=-14:TP=-1.2:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
      f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:linear=true")
if float(m["input_tp"]) - float(m["input_i"]) > 13.5:  # peaks too high for a linear gain: limit first
    af = "alimiter=limit=0.8:attack=3:release=60:level=false," + af
subprocess.check_call(["ffmpeg", "-hide_banner", "-y", "-v", "error", "-i", pre, "-af", af, "-ar", "48000",
                       os.path.join(A, "mix_master.wav")])
f = measure(os.path.join(A, "mix_master.wav"))
print(f"mix: {f['input_i']} LUFS, {f['input_tp']} dBTP (pre: {m['input_i']} LUFS)")
