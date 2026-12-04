"""Word timestamps without a speech model: waveform pause detection + script syllable alignment.

Usage:  python align_words.py <voice.wav> <script.md|script.txt> <out words.json> [--digits]

The voice must say the script (the user records the script that was approved). Steps:
1. Energy envelope (10 ms hop) and a spectral-flux onset curve from the audio (numpy / scipy only).
2. Speech activity with hysteresis -> speech segments separated by pauses (>= 0.11 s).
3. Every script word gets an expected length from its syllables and letters (numbers are expanded the
   way they are spoken: "1891" -> eighteen ninety one).
4. Dynamic programming assigns runs of words to runs of segments. It rewards pauses that fall after
   punctuation, allows a short closure gap inside a word (stops like the "k" in "kept"), and treats short
   isolated noises (breaths, clicks) as empty segments.
5. Inside each group the word boundaries are snapped to real evidence in the audio (energy dips, onsets
   and the gaps themselves) with a second, monotone dynamic programming pass.
6. Order is forced (start < end, no overlaps); with --digits numbers become digits for the captions
   ("text" = "50", "spoken" = "fifty").
Prints a JSON report. "fit" is the median timing misfit of the groups (0 = perfect); "warning" is set when
the recording seems to differ from the script (then listen and check; captions follow the script).
"""
import json
import re
import sys
import wave
from pathlib import Path

import numpy as np
from scipy import ndimage, signal

sys.path.insert(0, str(Path(__file__).resolve().parent))
from textnum import norm, script_tokens, spoken, to_digits  # noqa: E402

HOP = 0.01
PUNCT_STRONG = re.compile(r"[.!?][\"')\]]*$")
PUNCT_MID = re.compile(r"[,;:\u2014\u2013-][\"')\]]*$|\.\.\.$")


# ---------------------------------------------------------------- audio features
def load(path):
    with wave.open(str(path)) as w:
        sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
        raw = w.readframes(w.getnframes())
    if sw != 2:
        raise SystemExit("align_words.py needs 16-bit PCM wav (prep_voice.py writes that)")
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return x, sr


def features(x, sr):
    h, n = int(sr * HOP), int(sr * 0.025)
    pad = np.pad(x, (n // 2, n))
    frames = max(1, (len(x)) // h)
    idx = np.arange(frames)[:, None] * h + np.arange(n)[None, :]
    seg = pad[idx] * np.hanning(n)[None, :]
    rms_db = 10 * np.log10(np.mean(seg ** 2, axis=1) + 1e-12)
    spec = np.abs(np.fft.rfft(seg, axis=1))
    freqs = np.fft.rfftfreq(n, 1 / sr)
    band = (freqs > 150) & (freqs < 6000)
    logs = np.log1p(spec[:, band] * 10)
    flux = np.r_[0.0, np.maximum(0.0, np.diff(logs, axis=0)).sum(axis=1)]
    flux = flux / (np.percentile(flux, 95) + 1e-9)
    # voiced energy (low band) helps tell speech from breaths and hiss
    low = (freqs > 80) & (freqs < 1200)
    voiced_db = 10 * np.log10(np.mean(spec[:, low] ** 2, axis=1) + 1e-12)
    return rms_db, flux, voiced_db


def speech_segments(db, min_gap=0.11, min_seg=0.05):
    loud = db[db > -90]
    floor = float(np.percentile(loud, 8)) if len(loud) else -80.0
    peak = float(np.percentile(loud, 95)) if len(loud) else -20.0
    hi = max(floor + 14.0, peak - 30.0)
    lo = max(floor + 8.0, peak - 38.0)
    act = np.zeros(len(db), bool)
    on = False
    for i, v in enumerate(db):
        if not on and v > hi:
            on = True
        elif on and v < lo:
            on = False
        act[i] = on
    # extend onsets backwards to where the level leaves the floor (soft word starts)
    starts = np.where(np.diff(np.r_[0, act.astype(int)]) == 1)[0]
    for s in starts:
        k = s
        while k > 0 and db[k - 1] > lo - 2 and not act[k - 1]:
            k -= 1
        act[k:s] = True
    # close gaps shorter than min_gap
    g = int(round(min_gap / HOP))
    act = ndimage.binary_closing(np.r_[np.zeros(g, bool), act, np.zeros(g, bool)], structure=np.ones(g))[g:-g]
    lab, n = ndimage.label(act)
    segs = []
    for k in range(1, n + 1):
        ii = np.where(lab == k)[0]
        a, b = ii[0] * HOP, (ii[-1] + 1) * HOP
        if b - a >= min_seg:
            segs.append([a, b, float(db[ii].max())])
    return segs, floor, peak


# ---------------------------------------------------------------- text model
VOW = "aeiouy"


def syllables(word):
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 1
    if len(w) <= 3:
        return 1
    w2 = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w2 = re.sub(r"^y", "", w2)
    n = len(re.findall(r"[aeiouy]{1,2}", w2))
    if re.search(r"[^aeiouy]le$", w):
        n += 1
    return max(1, n)


def word_weight(tok):
    parts = spoken(tok)
    syl = sum(syllables(p) for p in parts)
    letters = sum(len(p) for p in parts)
    cons = sum(1 for p in parts for c in p if c.isalpha() and c not in VOW)
    base = 0.55 * syl + 0.035 * letters + 0.02 * cons + 0.12 * len(parts)
    # phrase-final lengthening: the last word before punctuation is spoken longer
    return base * (1.0 + 0.45 * punct_strength(tok)) + 0.1 * punct_strength(tok)


def punct_strength(tok):
    if PUNCT_STRONG.search(tok):
        return 1.0
    if PUNCT_MID.search(tok):
        return 0.6
    return 0.0


# ---------------------------------------------------------------- alignment
def align(tokens, segs, total_speech):
    n, m = len(tokens), len(segs)
    wts = np.array([word_weight(t) for t in tokens])
    cw = np.r_[0.0, np.cumsum(wts)]
    pst = np.array([punct_strength(t) for t in tokens])
    k_rate = total_speech / max(cw[-1], 1e-6)  # seconds per weight unit
    sd = np.array([b - a for a, b, _ in segs])
    INF = 1e18
    MAXW, MAXMERGE = 60, 6
    # cost[j, b] = best cost having consumed segments < j+1 and words < b
    cost = np.full((m + 1, n + 1), INF)
    back = {}
    cost[0, 0] = 0.0
    # expected word index at the start of each segment (proportional), used to keep the search narrow
    cum_sd = np.r_[0.0, np.cumsum(sd)]
    exp_word = np.interp(cum_sd / max(cum_sd[-1], 1e-9), cw / cw[-1], np.arange(n + 1))
    band = max(25, int(n * 0.35))
    for j in range(m):  # group ends at segment j (inclusive)
        lo_b = max(0, int(exp_word[j + 1]) - band)
        hi_b = min(n, int(exp_word[j + 1]) + band)
        for i in range(max(0, j - MAXMERGE + 1), j + 1):  # group starts at segment i
            prev = cost[i]
            if not np.isfinite(prev).any() or prev.min() >= INF:
                continue
            span_speech = cum_sd[j + 1] - cum_sd[i]
            gaps_inside = [segs[q + 1][0] - segs[q][1] for q in range(i, j)]
            for b1 in range(lo_b, hi_b + 1):
                b0s = np.arange(max(0, b1 - MAXW), b1 + 1)
                pc = prev[b0s]
                ok = pc < INF
                if not ok.any():
                    continue
                b0s, pc = b0s[ok], pc[ok]
                nw = b1 - b0s
                expd = (cw[b1] - cw[b0s]) * k_rate
                c = np.empty(len(b0s))
                empty = nw == 0
                # empty group: a breath or a click. Cheap when short, expensive otherwise.
                c[empty] = 1.2 + 6.0 * span_speech + (0.0 if i == j else 4.0)
                ed = np.maximum(expd[~empty], 0.03)
                r = np.log(np.maximum(span_speech, 0.03) / ed)
                sig = 0.32 + 0.12 / ed  # short groups have a less certain length
                c[~empty] = (r / sig) ** 2 * 0.35 + 0.15
                # gaps inside a group must sit inside a word or between unpunctuated words: penalise length
                for g in gaps_inside:
                    c[~empty] += 2.5 * min(g, 1.0) ** 1.5 + 0.25
                # gap after this group (if any): reward punctuation, small cost without it
                if j < m - 1 and b1 > 0:
                    g = segs[j + 1][0] - segs[j][1]
                    p = pst[b1 - 1]
                    c += -1.2 * p * min(g, 0.7) + 0.9 * (1 - p) * max(0.0, min(g, 1.0) - 0.15)
                tot = pc + c
                k = int(np.argmin(tot))
                if tot[k] < cost[j + 1, b1]:
                    cost[j + 1, b1] = tot[k]
                    back[(j + 1, b1)] = (i, int(b0s[k]))
    if cost[m, n] >= INF:
        return None, None
    groups, j, b = [], m, n
    while j > 0:
        i, b0 = back[(j, b)]
        groups.append((i, j - 1, b0, b))
        j, b = i, b0
    groups.reverse()
    misfit = []
    for i, j2, b0, b1 in groups:
        if b1 > b0:
            sp = sum(sd[i:j2 + 1])
            misfit.append(abs(np.log(sp / max((cw[b1] - cw[b0]) * k_rate, 1e-3))))
    return groups, (float(np.median(misfit)) if misfit else 9.0, wts, k_rate)


def place_words(groups, segs, tokens, wts, k_rate, db, flux):
    out = [None] * len(tokens)
    # smoothed energy for dips
    sm = ndimage.uniform_filter1d(db, 3)
    for i, j, b0, b1 in groups:
        if b1 == b0:
            continue
        parts = [(segs[q][0], segs[q][1]) for q in range(i, j + 1)]
        speech = sum(b - a for a, b in parts)

        def at_speech(s):  # speech-time offset -> clock time (skipping gaps inside the group)
            for a, b in parts:
                if s <= b - a + 1e-9:
                    return a + s
                s -= b - a
            return parts[-1][1]

        w = wts[b0:b1]
        cum = np.r_[0.0, np.cumsum(w)] / w.sum() * speech
        exp_b = [at_speech(c) for c in cum[1:-1]]  # expected internal boundaries
        t0, t1 = parts[0][0], parts[-1][1]
        # candidates: gap edges (strong), energy dips, onset peaks
        cands = []
        for q in range(len(parts) - 1):
            cands.append((parts[q + 1][0], 3.0))
        a_i, b_i = int(t0 / HOP), int(t1 / HOP)
        if b_i - a_i > 4:
            seg = sm[a_i:b_i]
            dips = signal.argrelmin(seg, order=3)[0]
            for d in dips:
                left = seg[max(0, d - 8):d + 1].max(); right = seg[d:min(len(seg), d + 9)].max()
                depth = min(left, right) - seg[d]
                if depth >= 2.5:
                    # the next word starts where the level rises again after the dip
                    k = d
                    while k + 1 < len(seg) and seg[k + 1] < seg[d] + 0.45 * depth:
                        k += 1
                    cands.append(((a_i + k) * HOP, min(2.5, depth / 4.0)))
            fl = flux[a_i:b_i]
            pk = signal.find_peaks(fl, height=0.45, distance=5)[0]
            for p in pk:
                cands.append(((a_i + p) * HOP - 0.01, min(1.5, float(fl[p]))))
        cands.sort()
        bounds = snap_boundaries(exp_b, cands, w / w.sum() * speech)
        st = [t0] + bounds
        en = bounds + [t1]
        # a word that ends right before a gap ends at the segment end, not at the next word start
        for k in range(len(st)):
            s, e = st[k], en[k]
            for a, b in parts[:-1]:
                if s < b < e and e > b + 0.02:
                    e2 = b
                    if e2 - s > 0.08:
                        e = e2
            out[b0 + k] = [s, e]
    # words never placed (only possible if alignment failed) get even spacing
    return out


def snap_boundaries(exp_b, cands, wdur):
    K = len(exp_b)
    if K == 0:
        return []
    C = len(cands)
    sig = [0.06 + 0.25 * min(wdur[k], wdur[k + 1]) for k in range(K)]
    UNM = 1.4
    INF = 1e18
    # dp[k][c] = best cost with boundary k matched to candidate c (or -1 = unmatched)
    best = np.full((K, C + 1), INF)
    arg = np.full((K, C + 1), -2, dtype=int)
    ct = np.array([c[0] for c in cands]) if C else np.zeros(0)
    cs = np.array([c[1] for c in cands]) if C else np.zeros(0)

    def unit(k, c):
        if c == C:  # unmatched
            return UNM
        d = (ct[c] - exp_b[k]) / sig[k]
        if abs(d) > 3.0:
            return INF
        return d * d - cs[c]

    for c in range(C + 1):
        best[0, c] = unit(0, c)
    for k in range(1, K):
        for c in range(C + 1):
            u = unit(k, c)
            if u >= INF:
                continue
            # previous boundary must use an earlier candidate (or be unmatched)
            prev = best[k - 1].copy()
            if c < C:
                prev[c:C] = INF  # strictly earlier candidates only
            pk = int(np.argmin(prev))
            if prev[pk] >= INF:
                continue
            best[k, c] = prev[pk] + u
            arg[k, c] = pk
    c = int(np.argmin(best[K - 1]))
    res = [0.0] * K
    for k in range(K - 1, -1, -1):
        res[k] = exp_b[k] if c == C else float(ct[c])
        c = arg[k, c] if k > 0 else c
    # keep order and a minimum length
    for k in range(1, K):
        res[k] = max(res[k], res[k - 1] + 0.05)
    return res


def tidy(words, dur):
    for i, w in enumerate(words):
        w["start"] = max(0.0, min(w["start"], dur))
        if i:
            w["start"] = max(w["start"], words[i - 1]["start"] + 0.04)
            words[i - 1]["end"] = min(words[i - 1]["end"], w["start"])
            words[i - 1]["end"] = max(words[i - 1]["end"], words[i - 1]["start"] + 0.04)
    if words:
        words[-1]["end"] = min(max(words[-1]["end"], words[-1]["start"] + 0.08), dur)
    for w in words:
        w["start"], w["end"] = round(w["start"], 3), round(w["end"], 3)
    return words


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 3:
        raise SystemExit(__doc__)
    wav, script, out = args
    x, sr = load(wav)
    dur = len(x) / sr
    tokens = script_tokens(script)
    if not tokens:
        raise SystemExit("the script is empty")
    db, flux, _ = features(x, sr)
    segs, floor, peak = speech_segments(db)
    if not segs:
        raise SystemExit("no speech found in the audio")
    total = sum(b - a for a, b, _ in segs)
    groups, info = align(tokens, segs, total)
    if groups is None:
        # fall back: spread the words over all speech
        groups = [(0, len(segs) - 1, 0, len(tokens))]
        info = (9.0, np.array([word_weight(t) for t in tokens]), total)
    misfit, wts, k_rate = info
    spans = place_words(groups, segs, tokens, wts, k_rate, db, flux)
    words = []
    for t, sp in zip(tokens, spans):
        if sp is None:
            sp = [words[-1]["end"] if words else 0.0, (words[-1]["end"] if words else 0.0) + 0.1]
        words.append({"text": t, "start": float(sp[0]), "end": float(sp[1])})
    words = tidy(words, dur)
    if "--digits" in sys.argv:
        words = to_digits(words)
    Path(out).write_text(json.dumps(words, indent=1), encoding="utf-8")
    syl = sum(sum(syllables(p) for p in spoken(t)) for t in tokens)
    sps = syl / max(total, 1e-6)
    empty = sum(1 for g in groups if g[2] == g[3])
    warn = None
    if misfit > 0.45 or not (2.0 <= sps <= 7.5):
        warn = "the recording does not seem to match the script well: listen and check (captions follow the script)"
    print(json.dumps({
        "words": len(words), "script_tokens": len(tokens), "speech_segments": len(segs), "groups": len(groups),
        "noise_segments": empty, "fit": round(misfit, 3), "syllables_per_second": round(sps, 2),
        "first_word_s": words[0]["start"], "audio_seconds": round(dur, 3), "warning": warn,
    }))


if __name__ == "__main__":
    main()
