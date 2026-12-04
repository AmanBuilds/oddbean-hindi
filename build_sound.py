#!/usr/bin/env python3
"""usage: python build_sound.py SHORT_DIR   (needs SHORT/audio/sound_spec.json, SHORT/words.json, SHORT/voice/final.wav)
Same as sound.json of the skill, but every time may be a word anchor: {"at": "word", "after": 0.0, "off": 0.0} or "$end".
Plain numbers still work ("t": 3.2). Writes audio/sound.json and runs make_sound.py -> audio/mix.wav."""
import json, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent / "oddbean-v2" / "scripts"
sys.path.insert(0, str(HERE))
from rc.story import Clock
short = Path(sys.argv[1]); words = json.loads((short / "words.json").read_text(encoding="utf-8")); clock = Clock(words)
spec = json.loads((short / "audio" / "sound_spec.json").read_text(encoding="utf-8"))
def res(item):
    if "at" in item:
        a = item.pop("at"); after = float(item.pop("after", 0.0)); off = float(item.pop("off", 0.0))
        item["t"] = round((clock.end if a == "$end" else 0.0 if a == "$start" else clock.at(a, after)) + off, 3)
    return item
for sec in spec.get("music", {}).get("sections", []): res(sec)
spec["sfx"] = [res(x) for x in spec.get("sfx", [])]
(short / "audio" / "sound.json").write_text(json.dumps(spec, ensure_ascii=False, indent=1), encoding="utf-8")
subprocess.run([sys.executable, str(HERE / "make_sound.py"), str(short / "audio" / "sound.json"), str(short / "voice" / "final.wav"), str(short / "audio")], check=True)
