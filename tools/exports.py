"""Write YouTube sidecar files from the voiceover alignment.

build/captions.srt   sentence-based cues, max 2 lines of 42 chars
build/chapters.txt   YouTube chapter list (first at 0:00, >= 10 s apart)
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "render"))
from make import find, load_words  # noqa: E402

BUILD = os.path.join(ROOT, "build")
MAXL = 42

# undo the TTS-only spellings so captions show the real words
UNSAY = {"Aymock": "AMOC", "AY-mock": "AMOC", "Drife-howt": "Drijfhout", "Bahtsen": "Baatsen", "Saint": "St."}


def ts(s):
    h, r = divmod(s, 3600)
    m, r = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(r):02d},{int(round((r % 1) * 1000)) % 1000:03d}"


def wrap(words):
    """Greedy wrap, then rebalance two-line cues so line 2 isn't a lone word."""
    lines = _greedy(words)
    if len(lines) == 2:
        best = min(range(1, len(words)), key=lambda k: max(len(" ".join(words[:k])), len(" ".join(words[k:]))))
        a, b = " ".join(words[:best]), " ".join(words[best:])
        if max(len(a), len(b)) <= MAXL:
            return [a, b]
    return lines


def _greedy(words):
    lines, cur = [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > MAXL:
            lines.append(cur)
            cur = w
        else:
            cur = f"{cur} {w}".strip()
    lines.append(cur)
    return lines


def captions():
    a = json.load(open(os.path.join(BUILD, "audio", "alignment.json")))
    words = []
    for x in a["words"]:
        w = x["w"]
        for k, v in UNSAY.items():
            w = w.replace(k, v)
        if not re.search(r"[A-Za-z0-9]", w):
            continue  # stray punctuation left by the <break> tags
        words.append((w, x["s"], x["e"]))
    cues, cur = [], []
    for i, (w, s, e) in enumerate(words):
        cur.append((w, s, e))
        text = " ".join(c[0] for c in cur)
        end_sentence = re.search(r"[.?!]$", w) is not None and w != "St."
        nxt = words[i + 1][0] if i + 1 < len(words) else ""
        too_long = len(wrap([c[0] for c in cur] + [nxt])) > 2
        soft_break = re.search(r"[,;:]$", w) and len(text) > 50
        if end_sentence or too_long or soft_break or i == len(words) - 1:
            cues.append(cur)
            cur = []
    out = []
    for n, c in enumerate(cues, 1):
        s = c[0][1]
        e = max(c[-1][2], s + 0.8)
        if n < len(cues):
            e = min(e + 0.25, cues[n][0][1] - 0.02)
        out.append(f"{n}\n{ts(s)} --> {ts(e)}\n" + "\n".join(wrap([x[0] for x in c])) + "\n")
    open(os.path.join(BUILD, "captions.srt"), "w", encoding="utf-8").write("\n".join(out))
    return len(cues)


CHAPTERS = [
    ("I built the ocean current", "The experiment"),
    ("Start with a map", "Why London is warmer than Newfoundland"),
    ("So how big is this thing", "17 Sverdrups"),
    ("Now I can't simulate", "Stommel's two-box model"),
    ("Before I trust my code", "Testing the code against theory"),
    ("Experiment one", "Turning up the fresh water"),
    ("Fine, I thought", "Turning it back down"),
    ("Now a fair objection", "What the big climate models show"),
    ("One run is one guess", "5,000 runs"),
    ("And my model can't put a date", "When? What the research says"),
    ("So say it happens", "What changes where you live"),
    ("Now back to my", "The warning sign"),
    ("here's what I take", "What I take from this"),
]


def chapters():
    words, _ = load_words()
    lines, idx, last = [], 0, -99
    for phrase, title in CHAPTERS:
        i = find(words, phrase, idx)
        if i is None:
            raise SystemExit(f"chapter anchor not found: {phrase}")
        t = 0.0 if not lines else words[i][1] - 0.3
        if t - last < 10:
            raise SystemExit(f"chapter too close: {title}")
        last, idx = t, i + 1
        m, s = divmod(int(t), 60)
        lines.append(f"{m}:{s:02d} {title}")
    open(os.path.join(BUILD, "chapters.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    return lines


if __name__ == "__main__":
    print("cues:", captions())
    print("\n".join(chapters()))
