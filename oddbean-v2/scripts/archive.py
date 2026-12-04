#!/usr/bin/env python3
"""Keep every version of a short (never overwrite, never delete).

    python3 archive.py /tmp/oddbean/short-N [note...]

Copies final.mp4, story.py, objects.py, flow.md, words.json, audio/sound.json and the measured numbers into
SHORT/versions/vN/ (N = next number) and writes versions/vN/NOTES.md with the note. Compare versions with measure.py numbers."""
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def main():
    short = Path(sys.argv[1]).resolve()
    note = " ".join(sys.argv[2:]) or "(no note)"
    vdir = short / "versions"
    vdir.mkdir(exist_ok=True)
    n = 1
    while (vdir / f"v{n}").exists():
        n += 1
    d = vdir / f"v{n}"
    d.mkdir()
    for name in ("final.mp4", "story.py", "objects.py", "flow.md", "words.json", "script.md", "seo.md", "facts.md"):
        p = short / name
        if p.exists():
            shutil.copy2(p, d / name)
    if (short / "audio" / "sound.json").exists():
        shutil.copy2(short / "audio" / "sound.json", d / "sound.json")
    meas = ""
    if (d / "final.mp4").exists():
        r = subprocess.run([sys.executable, str(Path(__file__).parent / "measure.py"), str(d / "final.mp4")], capture_output=True, text=True)
        meas = r.stdout.strip()
    (d / "NOTES.md").write_text(f"# v{n}  {datetime.now():%Y-%m-%d %H:%M}\n\n{note}\n\n```\n{meas}\n```\n")
    print(f"saved as {d}")


if __name__ == "__main__":
    main()
