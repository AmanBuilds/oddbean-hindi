"""Text helpers shared by the word-timing step: script tokens, how numbers are spoken, and digits for captions.

Kept from the original fix_words.py (numbers that the script spells as words become digits in the captions:
"text" is the caption text ("50"), "spoken" keeps the script's own words ("fifty")).
"""
import re
from pathlib import Path


def norm(s):
    return re.sub(r"[^a-z0-9']", "", s.lower().replace("’", "'"))


def script_tokens(path):
    txt = Path(path).read_text(encoding="utf-8")
    m = re.search(r"```(?:text)?\n(.*?)```", txt, re.S)  # script.md keeps the script in one code block
    if m:
        txt = m.group(1)
    return [t for t in re.split(r"\s+", txt) if norm(t)]


ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def num_words(n, year_style=False):
    if year_style and 1100 <= n <= 1999 or year_style and 2010 <= n <= 2099:
        hi, lo = divmod(n, 100)
        return num_words(hi) + (["hundred"] if lo == 0 else (["oh"] + num_words(lo) if lo < 10 else num_words(lo)))
    if n < 20:
        return [ONES[n]]
    if n < 100:
        t, o = divmod(n, 10)
        return [TENS[t]] + ([ONES[o]] if o else [])
    if n < 1000:
        h, r = divmod(n, 100)
        return [ONES[h], "hundred"] + (num_words(r) if r else [])
    if n < 1_000_000:
        th, r = divmod(n, 1000)
        return num_words(th) + ["thousand"] + (num_words(r) if r else [])
    m, r = divmod(n, 1_000_000)
    return num_words(m) + ["million"] + (num_words(r) if r else [])


def spoken(tok):
    """How a token is spoken, as a list of plain words ("1831," -> eighteen thirty one, "seventy-four" -> seventy four)."""
    out = []
    for part in re.split(r"[-\u2013\u2014/]", tok):
        t = part.replace(",", "") if re.fullmatch(r"[\d,]+[.!?;:]*", part.strip("\"'()")) else part
        digits = re.fullmatch(r"\W*(\d+)(st|nd|rd|th|s)?\W*", t)
        if digits:
            n = int(digits.group(1))
            out += num_words(n, year_style=len(digits.group(1)) == 4)
        else:
            k = norm(part)
            if k:
                out.append(k)
    return out or [norm(tok)]


def respell(words, tokens):
    """Give the script's spelling to the timed words. Both sides are compared in spoken form, so
    "1831" in the script matches "eighteen thirty one" from the recogniser and keeps the real times."""
    units, owner = [], []
    for ti, tok in enumerate(tokens):
        for u in spoken(tok):
            units.append(u); owner.append(ti)
    heard, htime = [], []
    for w in words:
        sp = spoken(w["text"])
        L = sum(len(x) for x in sp) or 1
        t = w["start"]
        for x in sp:
            d = (w["end"] - w["start"]) * len(x) / L
            heard.append(x); htime.append((t, t + d)); t += d
    sm = difflib.SequenceMatcher(a=units, b=heard, autojunk=False)
    times = [None] * len(units)
    for i, j, n in sm.get_matching_blocks():
        for k in range(n):
            times[i + k] = htime[j + k]
    # unmatched units: fill between the known neighbours
    known = [i for i, t in enumerate(times) if t]
    for i in range(len(units)):
        if times[i]:
            continue
        prev = max([k for k in known if k < i], default=None)
        nxt = min([k for k in known if k > i], default=None)
        s = times[prev][1] if prev is not None else 0.0
        e = times[nxt][0] if nxt is not None else s + 0.25 * (i - (prev or 0))
        gap = [k for k in range(prev + 1 if prev is not None else 0, nxt if nxt is not None else len(units))]
        pos = gap.index(i)
        times[i] = (s + (e - s) * pos / len(gap), s + (e - s) * (pos + 1) / len(gap))
    out = []
    for ti, tok in enumerate(tokens):
        idx = [i for i, o in enumerate(owner) if o == ti]
        out.append({"text": tok, "start": float(times[idx[0]][0]), "end": float(times[idx[-1]][1])})
    return out, sm.ratio()


# ---------- captions show numbers as digits ----------
_ONES = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
_TENS = {w: i * 10 for i, w in enumerate("_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()) if w != "_"}
_SCALE = {"hundred": 100, "thousand": 1000, "million": 1000000}
_UNITS = set("feet foot inch inches minute minutes second seconds hour hours mile miles percent dollar dollars buck bucks pound pounds yard yards year years day days week weeks month months kilometer kilometers metre metres meter meters kilogram kilograms degrees cents am pm oclock".split())


def _parts(tok):
    """'Seventy-four,' -> (['seventy', 'four'], trailing punctuation, leading punctuation) or None if not number words."""
    m = re.fullmatch(r"([\"'(\[]*)([A-Za-z]+(?:[-\u2013][A-Za-z]+)*)([.,!?;:\"')\]]*)", tok)
    if not m:
        return None
    ws = [w.lower() for w in re.split(r"[-\u2013]", m.group(2))]
    if not all(w in _ONES or w in _TENS or w in _SCALE for w in ws):
        return None
    return ws, m.group(3), m.group(1)


def _value(ws):
    total, cur = 0, 0
    for w in ws:
        if w in _ONES:
            cur += _ONES[w]
        elif w in _TENS:
            cur += _TENS[w]
        elif w == "hundred":
            cur = (cur or 1) * 100
        else:
            total += (cur or 1) * _SCALE[w]; cur = 0
    return total + cur


def to_digits(words):
    """Merge number words into digits for the caption text. Keeps the script's words in 'spoken'."""
    out, i, n = [], 0, len(words)
    while i < n:
        p = _parts(words[i]["text"])
        if not p:
            out.append(words[i]); i += 1; continue
        group, ws_all, j = [words[i]], list(p[0]), i
        trail = p[1]
        while not trail and j + 1 < n:
            bridge = 0
            if re.sub(r"[^a-z]", "", words[j + 1]["text"].lower()) == "and" and not re.search(r"[.,!?;:]$", words[j + 1]["text"]) and ws_all[-1] in _SCALE and j + 2 < n:
                bridge = 1  # "three hundred AND five": the "and" belongs to the number
            q = _parts(words[j + 1 + bridge]["text"])
            if not q:
                break
            nxt = q[0]
            # a number phrase continues only in a valid way: tens + ones, "<n> hundred/thousand", scale + smaller
            last = ws_all[-1]
            ok = (last in _TENS and len(nxt) == 1 and nxt[0] in _ONES and 0 < _ONES[nxt[0]] < 10) \
                or (nxt[0] in _SCALE) \
                or (last in _SCALE and (nxt[0] in _ONES or nxt[0] in _TENS) and _ONES.get(nxt[0], 1) != 0) \
                or (last in _ONES and nxt[0] in _SCALE)
            if not ok:
                break
            ws_all += nxt; group += words[j + 1:j + 2 + bridge]; trail = q[1]; j += 1 + bridge
        val = _value(ws_all)
        is_year = False
        # spoken years: "eighteen ninety one" -> 1891, "twenty twenty four" -> 2024 (a teen or twenty, then 10-99)
        if not trail and 11 <= val <= 20 and len(ws_all) == 1 and j + 1 < n:
            q = _parts(words[j + 1]["text"])
            if q:
                yw, ytrail, k = list(q[0]), q[1], j + 1
                if not ytrail and yw[-1] in _TENS and len(yw) == 1 and k + 1 < n:
                    q2 = _parts(words[k + 1]["text"])
                    if q2 and len(q2[0]) == 1 and q2[0][0] in _ONES and 0 < _ONES[q2[0][0]] < 10:
                        yw += q2[0]; ytrail = q2[1]; k += 1
                yv = _value(yw) if all(w in _ONES or w in _TENS for w in yw) else -1
                if 10 <= yv <= 99:
                    group += words[j + 1:k + 1]; ws_all += yw; trail = ytrail; j = k
                    val = val * 100 + yv; is_year = True
        nxt_tok = re.sub(r"[^a-z]", "", words[j + 1]["text"].lower()) if j + 1 < n else ""
        a_prefix = out and out[-1]["text"].lower() == "a" and ws_all[0] in _SCALE
        if val >= 10 or nxt_tok in _UNITS or a_prefix:
            if a_prefix:
                prev = out.pop(); group = [prev] + group
            text = f"{p[2]}{val}{trail}" if is_year else f"{p[2]}{val:,}{trail}"
            out.append({"text": text, "spoken": " ".join(g["text"] for g in group), "start": group[0]["start"], "end": group[-1]["end"]})
        else:
            out.extend(group)
        i = j + 1
    return out
