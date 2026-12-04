#!/usr/bin/env python3
"""Measure a short the way the reference shorts were measured (camera grammar numbers).

    python3 measure.py VIDEO.mp4 [VIDEO2.mp4 ...]  [--json out.json]

Per video: duration, hard cuts / edits and average take length, how much of the time the camera moves (global motion of
the image, speed as % of the frame per second), the split into push-in / pull-back / pan-tilt / sideways, static share and
fast share. Uses 15 fps, 360 px wide, tracked features + a similarity transform with RANSAC (people moving do not count)."""
import json
import subprocess
import sys

import cv2
import numpy as np


def frames(path, fps=15, w=360):
    h = 640
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={fps},scale={w}:{h},format=gray", "-f", "rawvideo", "-"]
    raw = subprocess.run(cmd, capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, h, w)


def measure(path, fps=15):
    fr = frames(path, fps)
    n = len(fr)
    dur = n / fps
    feat = dict(maxCorners=140, qualityLevel=0.01, minDistance=8, blockSize=7)
    lk = dict(winSize=(21, 21), maxLevel=3, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 20, 0.03))
    W = fr.shape[2]
    mot = np.zeros(n - 1)
    kind = ["none"] * (n - 1)
    cuts = []
    soft = []
    prev_hist = None
    diffs = []
    for i in range(n - 1):
        a, b = fr[i], fr[i + 1]
        d = float(np.abs(a.astype(np.int16) - b.astype(np.int16)).mean())
        ha = cv2.calcHist([a], [0], None, [32], [0, 256]).ravel()
        hb = cv2.calcHist([b], [0], None, [32], [0, 256]).ravel()
        hd = float(0.5 * np.abs(ha / ha.sum() - hb / hb.sum()).sum())
        diffs.append(d)
        med = float(np.median(diffs[-8:-1])) if len(diffs) > 2 else d
        if d > max(26.0, 3.5 * med) and hd > 0.30:
            cuts.append(i / fps)
            mot[i] = 0
            kind[i] = "cut"
            continue
        p0 = cv2.goodFeaturesToTrack(a, mask=None, **feat)
        if p0 is None or len(p0) < 12:
            continue
        p1, st, _ = cv2.calcOpticalFlowPyrLK(a, b, p0, None, **lk)
        ok = st.ravel() == 1
        if ok.sum() < 10:
            continue
        M, inl = cv2.estimateAffinePartial2D(p0[ok], p1[ok], method=cv2.RANSAC, ransacReprojThreshold=2.0)
        if M is None:
            continue
        s = float(np.hypot(M[0, 0], M[1, 0]))
        tx, ty = float(M[0, 2]), float(M[1, 2])
        # translation of the image centre (so a zoom does not read as a pan)
        cx, cy = W / 2, fr.shape[1] / 2
        ex = M[0, 0] * cx + M[0, 1] * cy + M[0, 2] - cx
        ey = M[1, 0] * cx + M[1, 1] * cy + M[1, 2] - cy
        pan = np.hypot(ex, ey) / W * fps * 100.0            # % of the frame width per second
        zoom = abs(np.log(max(s, 1e-3))) * fps * 100.0       # % per second
        mot[i] = max(pan, zoom)
        if zoom >= pan * 0.8 and zoom > 2:
            kind[i] = "push" if s > 1 else "pull"
        elif abs(ey) > abs(ex) * 1.2:
            kind[i] = "tilt"
        else:
            kind[i] = "side"
    valid = np.array([k != "cut" for k in kind])
    m = mot[valid]
    edits = len(cuts)
    asl = dur / (edits + 1)
    ks = np.array(kind)[valid]
    mv = m > 10
    out = dict(path=path.split("/")[-1][:60], dur=round(dur, 1), hard_cuts=edits, asl=round(asl, 1),
               moving10=round(float(mv.mean()) * 100), moving2=round(float((m > 2).mean()) * 100),
               static=round(float((m < 1).mean()) * 100), fast30=round(float((m > 30).mean()) * 100),
               push=round(float(((ks == "push") & mv).sum() / max(1, mv.sum())) * 100),
               pull=round(float(((ks == "pull") & mv).sum() / max(1, mv.sum())) * 100),
               tilt=round(float(((ks == "tilt") & mv).sum() / max(1, mv.sum())) * 100),
               side=round(float(((ks == "side") & mv).sum() / max(1, mv.sum())) * 100),
               median_speed=round(float(np.median(m)), 1))
    # one move every ... : count runs of moving frames
    runs = []
    cur = 0
    for x in mv:
        if x:
            cur += 1
        elif cur:
            runs.append(cur / fps)
            cur = 0
    if cur:
        runs.append(cur / fps)
    out["moves_per_10s"] = round(len(runs) / dur * 10, 1)
    out["median_move_s"] = round(float(np.median(runs)), 1) if runs else 0.0
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    jo = None
    if "--json" in sys.argv:
        jo = sys.argv[sys.argv.index("--json") + 1]
        args = [a for a in args if a != jo]
    res = []
    hdr = "video | dur | cuts | avg take s | moving>10%/s | moving>2%/s | static | push/pull/tilt/side % of moves | moves per 10 s | median move s"
    print(hdr)
    for p in args:
        r = measure(p)
        res.append(r)
        print(f"{r['path']} | {r['dur']} | {r['hard_cuts']} | {r['asl']} | {r['moving10']}% | {r['moving2']}% | {r['static']}% | "
              f"{r['push']}/{r['pull']}/{r['tilt']}/{r['side']} | {r['moves_per_10s']} | {r['median_move_s']}")
    if jo:
        json.dump(res, open(jo, "w"), indent=1)


if __name__ == "__main__":
    main()
