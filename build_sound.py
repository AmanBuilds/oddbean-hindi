#!/usr/bin/env python3
"""usage: python build_sound.py SHORT_DIR   (needs SHORT/audio/sound_spec.json, SHORT/words.json, SHORT/voice/final.wav)
Same as sound.json of the skill, but every time may be a word anchor: {"at": "word", "after": 0.0, "off": 0.0} or "$end".
Add "nth": 2 to pick the 2nd occurrence of the word. Plain numbers still work ("t": 3.2). Writes audio/sound.json and runs make_sound.py -> audio/mix.wav."""
import json, subprocess, sys
from pathlib import Path
_B = Path(__file__).resolve().parent
HERE = next(p for p in (_B / "oddbean-v2" / "scripts", _B.parent / "scripts") if (p / "make_sound.py").exists())   # repo layout, or skill layout (actions/ next to scripts/)
sys.path.insert(0, str(HERE))
from rc.story import Clock, _norm
short = Path(sys.argv[1]); words = json.loads((short / "words.json").read_text(encoding="utf-8")); clock = Clock(words)
(short / "audio").mkdir(exist_ok=True)
sp = short / "audio" / "sound_spec.json"
if not sp.exists(): sp = short / "sound_spec.json"          # also accepted directly inside the short folder
spec = json.loads(sp.read_text(encoding="utf-8"))
def nth_word(word, n):
    hits = [w["start"] for w in words if _norm(w["text"]) == _norm(word)]
    if len(hits) < n: sys.exit(f"build_sound: word '{word}' occurs {len(hits)} times, wanted occurrence {n}")
    return hits[n - 1]
def res(item):
    if "at" in item:
        a = item.pop("at"); after = float(item.pop("after", 0.0)); off = float(item.pop("off", 0.0)); n = item.pop("nth", None)
        base = clock.end if a == "$end" else 0.0 if a == "$start" else (nth_word(a, int(n)) if n else clock.at(a, after))
        item["t"] = round(base + off, 3)
    return item
for sec in spec.get("music", {}).get("sections", []): res(sec)
spec["sfx"] = [res(x) for x in spec.get("sfx", [])]
(short / "audio" / "sound.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
subprocess.run([sys.executable, str(HERE / "make_sound.py"), str(short / "audio" / "sound.json"), str(short / "voice" / "final.wav"), str(short / "audio")], check=True)
