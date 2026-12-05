#!/usr/bin/env python3
"""Hindi voice + word timing for the oddbean engine.
usage: python tts_hi.py script_hi.txt SHORT_DIR [--estimate]
  writes SHORT_DIR/voice/final.wav, SHORT_DIR/words.json, SHORT_DIR/script.md
  --audio FILE: use your own voice recording (ElevenLabs mp3/wav); word times are found from its pauses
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

# ------------------------------------------------------------------ own voice file (ElevenLabs etc.): find the words by the pauses
def analyse(x):
    hop = int(0.01 * SR); n = len(x) // hop
    env = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1))
    sp = env > max(np.percentile(env, 98) * 0.03, 1e-4)
    def runs(mask, val):
        out, i = [], 0
        while i < len(mask):
            if mask[i] == val:
                j = i
                while j < len(mask) and mask[j] == val: j += 1
                out.append((i, j)); i = j
            else: i += 1
        return out
    for a, b in runs(sp, False):                       # close tiny dips inside speech
        if 0 < a and b < len(sp) and (b - a) < 6: sp[a:b] = True
    for a, b in runs(sp, True):                        # drop clicks
        if (b - a) < 4: sp[a:b] = False
    sr = runs(sp, True)
    t0, t1 = sr[0][0] * 0.01, sr[-1][1] * 0.01
    pauses = [(a * 0.01, b * 0.01) for a, b in runs(sp, False) if a > sr[0][0] and b < sr[-1][1] and (b - a) >= 11]
    return t0, t1, pauses

def split_dp(counts, pauses, t0, t1):
    k = len(counts)
    if k == 1: return [(t0, t1)]
    pa = [p for p in pauses if p[0] > t0 and p[1] < t1]; m = len(pa); tw = sum(counts); r = (t1 - t0) / tw * 0.9
    if m < k - 1:                                       # not enough pauses: split by word count
        cut = [t0 + (t1 - t0) * sum(counts[:i]) / tw for i in range(1, k)]
        edges = [t0] + cut + [t1]; return [(edges[i], edges[i + 1]) for i in range(k)]
    def cost(s, e, c): return ((e - s) - c * r) ** 2 / (c * r + 0.3) ** 2
    def bonus(i): return 1.3 * min(pa[i][1] - pa[i][0], 0.7)
    INF = 1e18; f = [[INF] * m for _ in range(k)]; back = [[-1] * m for _ in range(k)]
    for i in range(m): f[1][i] = cost(t0, pa[i][0], counts[0]) - bonus(i)
    for j in range(2, k):
        for i in range(m):
            for q in range(i):
                if f[j - 1][q] >= INF: continue
                v = f[j - 1][q] + cost(pa[q][1], pa[i][0], counts[j - 1]) - bonus(i)
                if v < f[j][i]: f[j][i] = v; back[j][i] = q
    best, bi = INF, -1
    for i in range(m):
        if f[k - 1][i] < INF:
            v = f[k - 1][i] + cost(pa[i][1], t1, counts[-1])
            if v < best: best, bi = v, i
    idx = [bi]
    for j in range(k - 1, 1, -1): idx.append(back[j][idx[-1]])
    idx = idx[::-1]
    spans, prev = [], t0
    for i in idx: spans.append((prev, pa[i][0])); prev = pa[i][1]
    spans.append((prev, t1)); return spans

def from_audio(sents, path):
    x = decode(str(path)); t0, t1, pauses = analyse(x)
    counts = [len(s.split()) for s in sents]; sspans = split_dp(counts, pauses, t0, t1); words = []
    for s, (a, b) in zip(sents, sspans):
        ws = s.split(); clauses, cur = [], []
        for w in ws:
            cur.append(w)
            if w.endswith((",", "،")): clauses.append(cur); cur = []
        if cur: clauses.append(cur)
        cspans = split_dp([len(c) for c in clauses], pauses, a, b)
        for c, (ca, cb) in zip(clauses, cspans):
            for w, (u, v) in zip(c, spread(c, cb - ca)): words.append({"text": clean(w), "start": round(ca + u, 3), "end": round(ca + v, 3)})
    print(f"voice file: speech {t0:.1f}-{t1:.1f}s, {len(pauses)} pauses found, {len(sents)} sentences")
    return words, len(x) / SR, x

def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]; est = "--estimate" in sys.argv
    audio_path = sys.argv[sys.argv.index("--audio") + 1] if "--audio" in sys.argv else None
    if audio_path: a = [x for x in a if x != audio_path]
    sents = sentences(a[0]); out = Path(a[1]); (out / "voice").mkdir(parents=True, exist_ok=True)
    words, total, audio = from_audio(sents, audio_path) if audio_path else (estimate(sents) if est else real(sents))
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
