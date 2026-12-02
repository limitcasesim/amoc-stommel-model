"""Render episode 1.  python render/make.py [preview|final] [--probe] [--only N]"""
from __future__ import annotations

import json
import math
import multiprocessing as mp
import os
import re
import subprocess
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine import ROOT, W, H, FPS  # noqa: E402

BUILD = os.path.join(ROOT, "build")
TAIL = 3.5  # end card holds while the last chord rings out
XFADE = 0.4  # seconds of dissolve at every scene change


def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower().replace("’", "'"))


def load_words():
    a = json.load(open(os.path.join(BUILD, "audio", "alignment.json")))
    words = [(norm(x["w"]), x["s"], x["e"]) for x in a["words"]]
    words = [w for w in words if w[0]]
    return words, a["duration"]


def find(words, phrase, start_idx=0, end_time=None):
    toks = [norm(t) for t in phrase.split() if norm(t)]
    for i in range(start_idx, len(words) - len(toks) + 1):
        if end_time is not None and words[i][1] > end_time:
            return None
        if all(words[i + k][0] == toks[k] for k in range(len(toks))):
            return i
    return None


class Ctx:
    def __init__(self, words, i0, t0, t1):
        self.words, self.i0, self.t0, self.t1 = words, i0, t0, t1
        self.cache = {}
        self.missing = set()

    def at(self, phrase):
        if phrase not in self.cache:
            i = find(self.words, phrase, self.i0, self.t1 + 0.5)
            if i is None:
                self.missing.add(phrase)
                self.cache[phrase] = 1e6
            else:
                self.cache[phrase] = self.words[i][1] - self.t0
        return self.cache[phrase]


def build_timeline():
    import scenes
    words, dur = load_words()
    starts = []
    idx = 0
    for entry in scenes.TIMELINE:
        phrase, fn = entry[0], entry[1]
        off = entry[2] if len(entry) > 2 else 0.0
        i = find(words, phrase, idx)
        if i is None:
            raise SystemExit(f"anchor not found: {phrase!r}")
        starts.append((words[i][1] + off if starts else 0.0, i, fn, phrase))
        idx = i + 1
    total = dur + TAIL
    tl = []
    for k, (s, i, fn, phrase) in enumerate(starts):
        e = starts[k + 1][0] if k + 1 < len(starts) else total
        # start each scene a hair before the word so the cut lands on the syllable
        s2 = max(0.0, s - 0.12) if k else 0.0
        e2 = max(0.0, e - 0.12) if k + 1 < len(starts) else e
        tl.append(dict(start=s2, end=e2, i0=i, fn=fn.__name__, phrase=phrase))
    return tl, total


def render_range(args):
    f0, f1, out, scale, tl = args
    import skia
    import scenes
    words, _ = load_words()
    w, h = int(W * scale), int(H * scale)
    info = skia.ImageInfo.Make(w, h, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType)
    surf = skia.Surface.MakeRaster(info)
    buf = np.empty((h, w, 4), np.uint8)
    enc = ["-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p"] if scale == 1 else \
          ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p"]
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}",
                           "-r", str(FPS), "-i", "-", "-threads", "2"] + enc + [out], stdin=subprocess.PIPE)
    ctxs = {}

    def draw(cv, k, t):
        sc = tl[k]
        if k not in ctxs:
            ctxs[k] = Ctx(words, sc["i0"], sc["start"], sc["end"])
        getattr(scenes, sc["fn"])(cv, t - sc["start"], sc["end"] - sc["start"], ctxs[k])

    for fr in range(f0, f1):
        t = fr / FPS
        k = next(j for j, s in enumerate(tl) if s["start"] <= t < s["end"] or j == len(tl) - 1)
        cv = surf.getCanvas()
        cv.save()
        cv.scale(scale, scale)
        into = t - tl[k]["start"]
        if k > 0 and into < XFADE:
            # dissolve: the outgoing scene keeps running underneath while the new one fades in
            draw(cv, k - 1, t)
            a = into / XFADE
            a = a * a * (3 - 2 * a)
            cv.saveLayerAlpha(None, int(255 * a))
            draw(cv, k, t)
            cv.restore()
        else:
            draw(cv, k, t)
        cv.restore()
        surf.readPixels(info, buf, w * 4, 0, 0)
        ff.stdin.write(buf.tobytes())
    ff.stdin.close()
    ff.wait()
    miss = {tl[k]["fn"]: sorted(c.missing) for k, c in ctxs.items() if c.missing}
    return out, miss


def probe(tl):
    """Render one frame near the end of every scene to catch missing anchors and errors."""
    import skia
    import scenes
    words, _ = load_words()
    surf = skia.Surface(W, H)
    os.makedirs(os.path.join(BUILD, "probe"), exist_ok=True)
    bad = {}
    for k, sc in enumerate(tl):
        X = Ctx(words, sc["i0"], sc["start"], sc["end"])
        d = sc["end"] - sc["start"]
        for frac in (0.25, 0.6, 0.97):
            cv = surf.getCanvas()
            getattr(scenes, sc["fn"])(cv, d * frac, d, X)
        surf.makeImageSnapshot().save(os.path.join(BUILD, "probe", f"{k:02d}_{sc['fn']}.png"), skia.kPNG)
        if X.missing:
            bad[sc["fn"]] = sorted(X.missing)
    return bad


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "preview"
    tl, total = build_timeline()
    json.dump([{k: v for k, v in s.items()} for s in tl], open(os.path.join(BUILD, "timings.json"), "w"), indent=1)
    if "--probe" in sys.argv:
        bad = probe(tl)
        print("missing anchors:", json.dumps(bad, indent=1) if bad else "none")
        return
    scale = 1.0 if mode == "final" else 2 / 3
    nfr = int(math.ceil(total * FPS))
    nproc = int(os.environ.get("NPROC", "12"))
    seg = int(math.ceil(nfr / nproc))
    segdir = os.path.join(BUILD, f"seg_{mode}")
    os.makedirs(segdir, exist_ok=True)
    jobs = [(i * seg, min(nfr, (i + 1) * seg), os.path.join(segdir, f"s{i:03d}.mp4"), scale, tl)
            for i in range(nproc) if i * seg < nfr]
    t0 = time.time()
    with mp.Pool(len(jobs)) as pool:
        results = pool.map(render_range, jobs)
    miss = {}
    for _, m in results:
        miss.update(m)
    print(f"rendered {nfr} frames in {time.time() - t0:.0f}s; missing anchors: {miss or 'none'}")
    with open(os.path.join(segdir, "list.txt"), "w") as f:
        for out, _ in results:
            f.write(f"file '{os.path.basename(out)}'\n")
    silent = os.path.join(BUILD, f"video_{mode}_silent.mp4")
    subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i",
                           os.path.join(segdir, "list.txt"), "-c", "copy", silent])
    print("video:", silent)


if __name__ == "__main__":
    main()
