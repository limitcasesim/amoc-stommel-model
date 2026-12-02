"""Generate the voiceover with ElevenLabs (with character timestamps).

Reads voiceover.txt, writes build/voiceover.mp3 and build/alignment.json
(word list with start/end seconds). Key from ../.env (ELEVENLABS_API_KEY).
"""
import base64
import json
import os
import re
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUILD = os.path.join(ROOT, "build", "audio")
os.makedirs(BUILD, exist_ok=True)

# custom voice made with ElevenLabs Voice Design (see build/voice_design/previews.json)
args = [a for a in sys.argv[1:] if not a.startswith("--only=")]
VOICE_ID = args[0] if args else "tSsbDKz7YeJQZaxfbQ5u"
# --only=0,2 regenerates just those chunks and reuses the others (part files + alignment)
ONLY = next((set(map(int, a.split("=")[1].split(","))) for a in sys.argv[1:] if a.startswith("--only=")), None)
MODEL = "eleven_v4_turbo"
MAX_CHARS = 2400

key = None
for p in [os.path.join(ROOT, ".env"), os.path.join(os.path.dirname(ROOT), ".env")]:
    if os.path.exists(p):
        for line in open(p, encoding="utf-8"):
            if line.startswith("ELEVENLABS_API_KEY="):
                key = line.strip().split("=", 1)[1]
if not key:
    sys.exit("no ELEVENLABS_API_KEY found")


def api(path, body=None):
    req = urllib.request.Request("https://api.elevenlabs.io" + path,
                                 data=json.dumps(body).encode() if body else None,
                                 headers={"xi-api-key": key, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=300))


voice = api(f"/v1/voices/{VOICE_ID}")
print("voice:", voice["name"], voice["voice_id"])

# spoken-form substitutions (TTS only; captions use the original words)
SAY = [("AMOC", "Aymock"), ("St. Anthony", "Saint Anthony"), ("Drijfhout", "Drife-howt"),
       ("Baatsen", "Bahtsen")]

paras = [p.strip() for p in open(os.path.join(ROOT, "voiceover.txt"), encoding="utf-8").read().split("\n\n") if p.strip()]

# chunk at paragraph boundaries
chunks, cur = [], []
for p in paras:
    if cur and len("\n\n".join(cur + [p])) > MAX_CHARS:
        chunks.append(cur); cur = []
    cur.append(p)
chunks.append(cur)


def tts_text(s):
    s = s.replace("[pause]", '<break time="0.7s" />')
    for a, b in SAY:
        s = s.replace(a, b)
    return s


def probe_dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", p]).strip())


old = None
if ONLY is not None:
    old = json.load(open(os.path.join(BUILD, "alignment.json")))
    old_off, acc = [], 0.0
    for ci in range(len(chunks)):
        old_off.append(acc)
        acc += probe_dur(os.path.join(BUILD, f"part{ci:02d}.mp3"))

words, offset, parts = [], 0.0, []
for ci, ch in enumerate(chunks):
    text = "\n\n".join(ch)
    if old is not None and ci not in ONLY:
        part = os.path.join(BUILD, f"part{ci:02d}.mp3")
        parts.append(part)
        for w in old["words"]:
            if w["chunk"] == ci:
                words.append({**w, "s": round(w["s"] - old_off[ci] + offset, 3),
                              "e": round(w["e"] - old_off[ci] + offset, 3)})
        dur = probe_dur(part)
        print(f"chunk {ci}: reused, {dur:.1f}s")
        offset += dur
        continue
    body ={"text": tts_text(text), "model_id": MODEL,
            "voice_settings": {"stability": 0.5, "similarity_boost": 0.8, "style": 0.15,
                               "use_speaker_boost": True, "speed": 1.0}}
    if ci > 0:
        body["previous_text"] = tts_text("\n\n".join(chunks[ci - 1])[-600:])
    if ci < len(chunks) - 1:
        body["next_text"] = tts_text("\n\n".join(chunks[ci + 1])[:400])
    out = api(f"/v1/text-to-speech/{voice['voice_id']}/with-timestamps?output_format=mp3_44100_192", body)
    part = os.path.join(BUILD, f"part{ci:02d}.mp3")
    with open(part, "wb") as f:
        f.write(base64.b64decode(out["audio_base64"]))
    parts.append(part)
    al = out.get("normalized_alignment") or out["alignment"]
    chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    # rebuild words from characters
    w, ws, we = "", None, None
    in_tag = False
    for c, s0, e0 in zip(chars, st, en):
        # the alignment echoes <break .../> tags as text; they are not spoken
        if c == "<":
            in_tag = True
        if in_tag:
            in_tag = c != ">"
            c = " "
        if c.isspace():
            if w:
                words.append({"w": w, "s": round(ws + offset, 3), "e": round(we + offset, 3), "chunk": ci})
            w, ws = "", None
            continue
        if ws is None:
            ws = s0
        w += c; we = e0
    if w:
        words.append({"w": w, "s": round(ws + offset, 3), "e": round(we + offset, 3), "chunk": ci})
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                         "-of", "csv=p=0", part]).strip())
    print(f"chunk {ci}: {len(text)} chars, {dur:.1f}s")
    offset += dur

with open(os.path.join(BUILD, "concat.txt"), "w") as f:
    for p in parts:
        f.write(f"file '{os.path.basename(p)}'\n")
subprocess.check_call(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i",
                       os.path.join(BUILD, "concat.txt"), "-ar", "48000", "-ac", "1",
                       os.path.join(BUILD, "voiceover.wav")])
json.dump({"voice": voice["name"], "voice_id": voice["voice_id"], "model": MODEL,
           "duration": offset, "words": words, "chunks": [len(c) for c in chunks]},
          open(os.path.join(BUILD, "alignment.json"), "w"), indent=1)
print("total", round(offset, 1), "s,", len(words), "words")
