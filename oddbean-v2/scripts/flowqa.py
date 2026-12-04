#!/usr/bin/env python3
"""Flow check for oddbean shorts: is the picture continuous like the reference shorts?

usage: python3 flowqa.py final.mp4 [out.json]
Measures (numbers from the seven reference shorts, see references/style-bible.md):
  hard cuts, soft changes (dissolve / whip / fast glide), scene changes per 10 s, mean motion, share of static,
  moving and fast frames.  Prints problems; exit code 0 always (advisory, read the lines).
"""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
TH = json.loads((HERE / "thresholds.json").read_text())


def frames(path, W=72, H=128):
    raw = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(path), "-vf", f"scale={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W, 3)


def measure(path):
    a = frames(path)
    n = len(a)
    af = a.astype(np.float32)
    d = np.abs(np.diff(af, axis=0)).mean(axis=(1, 2, 3))
    hist = []
    for f in a:
        h = cv2.calcHist([f], [0, 1, 2], None, [6, 6, 6], [0, 256] * 3).flatten()
        hist.append(h / h.sum())
    hist = np.array(hist)
    hd = 0.5 * np.abs(np.diff(hist, axis=0)).sum(axis=1)
    cuts = []
    for k in range(len(d)):
        lo, hi = max(0, k - 8), min(len(d), k + 9)
        nb = np.concatenate([d[lo:k], d[k + 1:hi]])
        nbh = np.concatenate([hd[lo:k], hd[k + 1:hi]])
        if len(nb) and d[k] > max(10, 3.0 * np.median(nb)) and d[k] >= 1.08 * nb.max() \
                and hd[k] > max(0.12, 2.5 * np.median(nbh)) and d[k] == d[max(0, k - 2):k + 3].max():
            cuts.append((k + 1) / 30)
    L = 10
    hdl = 0.5 * np.abs(hist[L:] - hist[:-L]).sum(axis=1)
    soft, k = [], 0
    while k < len(hdl):
        if hdl[k] > 0.38 and hd[k:k + L].max() < 0.22:
            soft.append((k + L // 2) / 30)
            k += L * 2
        else:
            k += 1
    dur = n / 30
    m = d[d < 20]
    shots = [y - x for x, y in zip([0] + cuts, cuts + [dur])]
    return {"duration_s": round(dur, 1), "hard_cuts": len(cuts), "hard_cut_times": [round(c, 1) for c in cuts],
            "soft_changes": len(soft), "soft_times": [round(s, 1) for s in soft],
            "scene_changes_per_10s": round((len(cuts) + len(soft)) / dur * 10, 2),
            "hard_cuts_per_10s": round(len(cuts) / dur * 10, 2),
            "soft_share": round(len(soft) / max(1, len(soft) + len(cuts)), 2),
            "motion_mean": round(float(d.mean()), 2),
            "static_share": round(float((m < 2).mean()), 2), "moving_share": round(float(((m >= 2) & (m < 8)).mean()), 2),
            "fast_share": round(float((m >= 8).mean()), 2), "median_shot_s": round(float(np.median(shots)), 1)}


def check(r):
    p = []
    if r["hard_cuts_per_10s"] > TH["hard_cuts_per_10s_max"]:
        p.append(f"{r['hard_cuts_per_10s']} hard cuts per 10 s (reference: 0 to 2.2); use glides, dissolves and whips")
    if not (TH["scene_changes_per_10s_min"] <= r["scene_changes_per_10s"] <= TH["scene_changes_per_10s_max"]):
        p.append(f"{r['scene_changes_per_10s']} scene changes per 10 s (reference 1.6 to 4.0)")
    if r["soft_share"] < TH["soft_share_min"] and r["hard_cuts"] + r["soft_changes"] >= 6:
        p.append(f"only {r['soft_share'] * 100:.0f} % of the changes are soft (reference: most changes are dissolves, glides and whips)")
    if r["motion_mean"] < TH["motion_mean_min"]:
        p.append(f"mean motion {r['motion_mean']} (reference 4 to 10): the camera is too still; add glides, pushes, orbits")
    if r["static_share"] > TH["static_share_max"]:
        p.append(f"{r['static_share'] * 100:.0f} % of the frames are static (reference 10 to 36 %)")
    if r["fast_share"] < TH["fast_share_min"]:
        p.append(f"only {r['fast_share'] * 100:.0f} % fast-moving frames (reference 14 to 43 %)")
    return p


if __name__ == "__main__":
    r = measure(sys.argv[1])
    r["problems"] = check(r)
    r["ok"] = not r["problems"]
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(json.dumps(r, indent=1))
    print(json.dumps(r, indent=1))
