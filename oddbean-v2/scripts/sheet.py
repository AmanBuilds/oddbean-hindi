#!/usr/bin/env python3
"""Watch the WHOLE video: contact sheets of every 0.5 s (24 frames per sheet, time printed on each frame).

    python3 sheet.py VIDEO.mp4 [OUT_DIR] [--every 0.5]

Writes OUT_DIR/sheet_00.jpg, sheet_01.jpg ... Look at every sheet before you deliver (a few stills are not enough:
cropped heads, hidden subjects, empty stretches and static runs only show when you see all of the video)."""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    every = 0.5
    if "--every" in sys.argv:
        every = float(sys.argv[sys.argv.index("--every") + 1])
        a = [x for x in a if x != str(every) and x != sys.argv[sys.argv.index("--every") + 1]]
    video = a[0]
    out = Path(a[1] if len(a) > 1 else Path(video).with_suffix("") .as_posix() + "_sheets")
    out.mkdir(parents=True, exist_ok=True)
    w, h = 180, 320
    cmd = ["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={1 / every},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    per = 24
    n_sheets = (len(fr) + per - 1) // per
    for s in range(n_sheets):
        sheet = np.zeros((3 * h, 8 * w, 3), np.uint8)
        for i in range(per):
            j = s * per + i
            if j >= len(fr):
                break
            f = fr[j].copy()
            cv2.putText(f, f"{j * every:.1f}s", (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 0), 3, cv2.LINE_AA)
            cv2.putText(f, f"{j * every:.1f}s", (6, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
            r, c = divmod(i, 8)
            sheet[r * h:(r + 1) * h, c * w:(c + 1) * w] = f
        cv2.imwrite(str(out / f"sheet_{s:02d}.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 82])
    print(f"{n_sheets} sheets in {out}")


if __name__ == "__main__":
    main()
