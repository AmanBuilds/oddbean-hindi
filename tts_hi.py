#!/usr/bin/env python3
"""Hindi voice + word timing for the oddbean engine.
usage: python tts_hi.py script_hi.txt SHORT_DIR [--estimate]
  writes SHORT_DIR/voice/final.wav, SHORT_DIR/words.json, SHORT_DIR/script.md
  --estimate : no network, silent wav + estimated word times (for stills / camera planning in chat)
env: EDGE_VOICE (default hi-IN-MadhurNeural), EDGE_RATE (default +8%), EDGE_PITCH (default +0Hz)
Script file: one sentence per line (or sentences ending with । ? !)."""
import asyncio, json, os, re, subprocess, sys, time, unicodedata
from pathlib import Path
import numpy as np

SR = 48000

def sentences(path):
    out = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = re.sub(r"[*`#]", "", line).strip()
        for s in re.split(r"(?<=[।?!])\s+", line):
            if s.strip(): out.append(s.strip())
    return out

def weight(w):
    n = sum(1 for c in w if "\u0904" <= c <= "\u0939" or "\u0958" <= c <= "\u095f" or c.isascii() and c.isalnum())
    return max(1, n)

def clean(w):
    return w.replace("।", "").replace("|", "").strip() or w

def gap_after(i, s):
    return 0.55 if i == 0 else (0.40 if s.rstrip().endswith("?") else 0.26)

def spread(words, dur):
    w = [weight(x) + 0.6 for x in words]; tot = sum(w); t = 0.0; res = []
    for x, wt in zip(words, w):
        d = dur * wt / tot; res.append((t, t + d * 0.9)); t += d
    return res

def estimate(sents):
    words, t = [], 0.0
    for i, s in enumerate(sents):
        ws = s.split(); dur = sum(0.12 * weight(x) + 0.10 for x in ws)
        for x, (a, b) in zip(ws, spread(ws, dur)): words.append({"text": clean(x), "start": round(t + a, 3), "end": round(t + b, 3)})
        t += dur + gap_after(i, s)
    return words, t + 0.15, None

async def tts_one(text, voice, rate, pitch, mp3):
    import edge_tts
    try: comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    except TypeError: comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch)
    ev = []
    with open(mp3, "wb") as f:
        async for ch in comm.stream():
            if ch["type"] == "audio": f.write(ch["data"])
            elif ch["type"] == "WordBoundary": ev.append((ch["offset"] / 1e7, ch["duration"] / 1e7))
    return ev

def decode(mp3):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", mp3, "-ar", str(SR), "-ac", "1", "-f", "s16le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0

def trim(x):
    a = np.abs(x); k = int(0.01 * SR); env = np.convolve(a, np.ones(k) / k, mode="same"); idx = np.where(env > 0.012)[0]
    if len(idx) == 0: return x, 0.0
    lo = max(0, idx[0] - int(0.03 * SR)); hi = min(len(x), idx[-1] + int(0.05 * SR))
    return x[lo:hi], lo / SR

def real(sents):
    voice, rate, pitch = os.environ.get("EDGE_VOICE", "hi-IN-MadhurNeural"), os.environ.get("EDGE_RATE", "+8%"), os.environ.get("EDGE_PITCH", "+0Hz")
    words, chunks, t, used = [], [], 0.0, 0
    for i, s in enumerate(sents):
        mp3 = f"/tmp/sent_{i}.mp3"; ev = None
        for tr in range(4):
            try: ev = asyncio.run(tts_one(s, voice, rate, pitch, mp3)); x = decode(mp3); break
            except Exception as e: print("tts retry", i, tr + 1, e); time.sleep(5 * (tr + 1))
        else: sys.exit("TTS failed for sentence %d (edge-tts blocked?)" % i)
        x, lead = trim(x); dur = len(x) / SR; ws = s.split()
        ok = len(ev) == len(ws) and all(ev[k][0] <= ev[k + 1][0] for k in range(len(ev) - 1)) and ev and ev[-1][0] - lead < dur + 0.3
        if ok:
            used += 1; tm = [(max(0.0, a - lead), min(dur, max(0.0, a - lead) + d)) for a, d in ev]
        else: tm = spread(ws, dur)
        for x_, (a, b) in zip(ws, tm): words.append({"text": clean(x_), "start": round(t + a, 3), "end": round(t + b, 3)})
        gap = gap_after(i, s); chunks.append(x); chunks.append(np.zeros(int(gap * SR), dtype=np.float32)); t += dur + gap
    chunks.append(np.zeros(int(0.15 * SR), dtype=np.float32))
    print(f"word boundaries from Edge for {used}/{len(sents)} sentences, rest estimated")
    return words, t + 0.15, np.concatenate(chunks)

def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; est = "--estimate" in sys.argv
    sents = sentences(a[0]); out = Path(a[1]); (out / "voice").mkdir(parents=True, exist_ok=True)
    words, total, audio = estimate(sents) if est else real(sents)
    for k in range(len(words) - 1): words[k]["end"] = round(min(words[k]["end"], words[k + 1]["start"] - 0.01), 3)
    if audio is None: audio = np.zeros(int(total * SR), dtype=np.float32)
    tmp = out / "voice" / "raw.wav"
    import wave
    with wave.open(str(tmp), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
    af = "anull" if est else "loudnorm=I=-16:TP=-1.5:LRA=11"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af", af, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(out / "voice" / "final.wav")], check=True); tmp.unlink()
    (out / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "script.md").write_text("```\n" + "\n".join(sentences(a[0])) + "\n```\n", encoding="utf-8")
    print(f"sentences={len(sents)} words={len(words)} length={total:.1f}s ({len(words)/total:.2f} words/s){' [estimate]' if est else ''}")

if __name__ == "__main__": main()
