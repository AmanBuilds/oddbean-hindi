"""Render a short with the Python 2.5D engine.

Usage
  python render.py check  SHORT                       build the world, print the plan and every [rc] check line
  python render.py stills SHORT --at 1.5,8,20         single frames -> SHORT/qa/stills/tNNN.NN.jpg (+ contact.jpg)
  python render.py video  SHORT [--budget 230]        render in 3-second chunks, resumable; run again until "complete"
  options: --quality 1080|720 (default from settings.json), --draft (720p, quick look), --frames A-B (test clip),
           --restart (forget finished chunks)

The video step renders as many chunks as fit in --budget seconds, then exits with a JSON line
{"done": .., "total": .., "complete": false, "eta_s": ..}. Call it again: it continues where it stopped. When the
last chunk is done it joins the chunks, adds SHORT/audio/mix.wav (or SHORT/voice/final.wav) and writes
SHORT/final.mp4. 30 fps, H.264 yuv420p BT.709, AAC 192 kbps, faststart.
"""
import json
import math
import os
import subprocess
import sys
import time
from pathlib import Path

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import cv2  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from rc.captions import Captions  # noqa: E402
from rc.core import FPS, ease_in, ease_out, smoother  # noqa: E402
from rc.frame import render_frame  # noqa: E402
from rc.lights import LIGHTS  # noqa: E402
from rc.story import faces_at_fn, load_story  # noqa: E402

CHUNK = 90


def args_of(a):
    opt = {"--budget": "230", "--quality": None, "--at": "", "--frames": None}
    flags = set()
    pos = []
    i = 0
    while i < len(a):
        if a[i] in opt and i + 1 < len(a):
            opt[a[i]] = a[i + 1]
            i += 2
        elif a[i].startswith("--"):
            flags.add(a[i])
            i += 1
        else:
            pos.append(a[i])
            i += 1
    return pos, opt, flags


class Renderer:
    def __init__(self, short, quality=None):
        self.short = Path(short)
        self.S, self.plan, self.lines, (self.Wp, self.Hp), self.q = load_story(self.short, quality)
        st = self.S.settings
        self.caps = Captions(self.S.words, self.Wp, self.Hp, st.get("captions", True), st.get("caption_lowercase", False))
        self.caps.plan_dodge(faces_at_fn(self.S, self.plan))
        self.end = self.S.end
        self.nframes = int(math.ceil(self.end * FPS))
        self._gain = {}

    def light(self, name):
        return self.S.lights.get(name) or LIGHTS.get(name) or LIGHTS["day"]

    def _shot(self, idx, t, yaw=0.0):
        cam, st = self.plan.camera_of(idx, t, self.Wp, self.Hp, yaw)
        fr, ctx = render_frame(self.S.W, cam, self.light(st["light"]), t, st["lens"])
        return fr

    def frame(self, f):
        t = f / FPS
        tr = self.plan.transition_at(t)
        if tr is None:
            cam, st = self.plan.camera(t, self.Wp, self.Hp)
            fr, ctx = render_frame(self.S.W, cam, self.light(st["light"]), t, st["lens"])
        else:
            kind, u, a, b = tr
            if kind == "dissolve":
                old = self._shot(a, t)
                cam, st = self.plan.camera(t, self.Wp, self.Hp)
                new, _ = render_frame(self.S.W, cam, self.light(st["light"]), t, st["lens"])
                k = smoother(u)
                fr = cv2.addWeighted(new, k, old, 1 - k, 0)
            elif kind == "whip":
                d = self.plan.keys[b].get("whip_dir", 1)
                if u < 0.5:
                    fr = self._shot(a, t, -d * 60 * ease_in(u * 2))
                else:
                    fr = self._shot(b, t, d * 60 * (1 - ease_out((u - 0.5) * 2)))
                k = int(self.Wp * 0.22 * math.sin(math.pi * u)) | 1
                if k > 3:
                    fr = cv2.blur(fr, (k, 1))
            else:  # flash
                fr = self._shot(a if u < 0.5 else b, t)
                ys, xs = np.mgrid[0:self.Hp // 8 + 1, 0:self.Wp // 8 + 1].astype(np.float32)
                diag = (xs * 8 / self.Wp * 0.6 + ys * 8 / self.Hp) / 1.6
                c = -0.35 + 1.7 * u
                band = np.exp(-((diag - c) / 0.16) ** 2) * (1 - abs(u - 0.5) * 1.2)
                band = cv2.resize(band, (self.Wp, self.Hp))[..., None]
                fr = np.clip(fr.astype(np.float32) * (1 - band) + 255 * band, 0, 255).astype(np.uint8)
        self.S.hud.W, self.S.hud.H = self.Wp, self.Hp
        self.S.hud.draw(fr, t)
        self.caps.draw(fr, t)
        return fr


def stills(R, times, out_dir):
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    thumbs = []
    t0 = time.time()
    for t in times:
        f = int(round(min(max(t, 0), R.end - 1 / FPS) * FPS))
        fr = R.frame(f)
        p = out_dir / f"t{f / FPS:06.2f}.jpg"
        Image.fromarray(fr).save(p, quality=90)
        paths.append(str(p))
        thumbs.append(Image.fromarray(fr).resize((270, 480)))
    if thumbs:
        cols = min(6, len(thumbs))
        rows = (len(thumbs) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * 270, rows * 480), (20, 18, 28))
        for i, im in enumerate(thumbs):
            sheet.paste(im, ((i % cols) * 270, (i // cols) * 480))
        sheet.save(out_dir / "contact.jpg", quality=86)
    return paths, (time.time() - t0) / max(1, len(times))


def encode_chunk(R, f0, f1, path):
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{R.Wp}x{R.Hp}", "-r", str(FPS), "-i", "-",
           "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "faster", "-crf", "17",
           "-g", "60", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
           "-an", str(path) + ".part.mp4"]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(R.frame(f).tobytes())
    p.stdin.close()
    if p.wait() != 0:
        raise SystemExit("ffmpeg failed while encoding a chunk")
    os.replace(str(path) + ".part.mp4", path)


def finish(R, rdir, n_chunks, out, f_lo=0, f_hi=None):
    lst = rdir / "chunks.txt"
    lst.write_text("".join(f"file '{rdir / f'chunk_{i:04d}.mp4'}'\n" for i in range(n_chunks)))
    audio = R.short / "audio" / "mix.wav"
    if not audio.exists():
        audio = R.short / "voice" / "final.wav"
    f_hi = R.nframes if f_hi is None else f_hi
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst)]
    if audio.exists():
        cmd += ["-ss", f"{f_lo / FPS:.3f}", "-i", str(audio), "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-ar", "48000"]
    cmd += ["-c:v", "copy", "-t", f"{(f_hi - f_lo) / FPS:.3f}", "-movflags", "+faststart", str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit("ffmpeg could not join the chunks: " + r.stderr[-500:])


def main():
    pos, opt, flags = args_of(sys.argv[1:])
    if len(pos) < 2 or pos[0] not in ("check", "stills", "video"):
        raise SystemExit(__doc__)
    mode, short = pos[0], Path(pos[1]).resolve()
    quality = "720" if "--draft" in flags else opt["--quality"]
    t_build = time.time()
    R = Renderer(short, quality)
    build_s = time.time() - t_build
    info = {"quality": R.q, "width": R.Wp, "height": R.Hp, "seconds": round(R.end, 3), "frames": R.nframes,
            "shots": [round(k["t"], 2) for k in R.plan.keys], "build_s": round(build_s, 1),
            "engine_lines": R.lines + [f"[rc] caption check: {w}" for w in R.caps.warnings]}
    if mode == "check":
        print(json.dumps(info, indent=1))
        return
    if mode == "stills":
        times = [float(x) for x in opt["--at"].split(",") if x.strip()] or [k["t"] + 0.2 for k in R.plan.keys]
        paths, per = stills(R, times, short / "qa" / "stills")
        info.update(stills=paths, contact=str(short / "qa" / "stills" / "contact.jpg"), s_per_frame=round(per, 3),
                    estimate_video_min=round(per * R.nframes * 1.15 / 60, 1))
        info["engine_lines"] += [f"[rc] caption check: {w}" for w in R.caps.warnings if f"[rc] caption check: {w}" not in info["engine_lines"]]
        print(json.dumps(info, indent=1))
        return
    # ---- video
    budget = float(opt["--budget"])
    rdir = short / "render" / (R.q + ("-test" if opt["--frames"] else ""))
    if "--restart" in flags and rdir.exists():
        for p in rdir.glob("chunk_*"):
            p.unlink()
    rdir.mkdir(parents=True, exist_ok=True)
    f_lo, f_hi = 0, R.nframes
    if opt["--frames"]:
        a, b = opt["--frames"].split("-")
        f_lo, f_hi = int(a), min(R.nframes, int(b))
    chunks = [(f, min(f + CHUNK, f_hi)) for f in range(f_lo, f_hi, CHUNK)]
    # a changed story invalidates old chunks
    sig = json.dumps([(short / "story.py").stat().st_mtime, (short / "words.json").stat().st_mtime if (short / "words.json").exists() else 0, R.Wp, f_lo, f_hi])
    sp = rdir / "signature.json"
    if sp.exists() and sp.read_text() != sig:
        for p in rdir.glob("chunk_*"):
            p.unlink()
    sp.write_text(sig)
    t0 = time.time()
    done_now = 0
    spent = []
    for i, (a, b) in enumerate(chunks):
        path = rdir / f"chunk_{i:04d}.mp4"
        if path.exists():
            continue
        if time.time() - t0 + (np.mean(spent) if spent else 0) > budget - build_s and done_now > 0:
            break
        c0 = time.time()
        encode_chunk(R, a, b, path)
        spent.append(time.time() - c0)
        done_now += 1
    done = sum(1 for i in range(len(chunks)) if (rdir / f"chunk_{i:04d}.mp4").exists())
    per_chunk = np.mean(spent) if spent else None
    res = {"done": done, "total": len(chunks), "complete": done == len(chunks), "chunks_this_run": done_now,
           "s_per_frame": round(per_chunk / CHUNK, 3) if per_chunk else None,
           "eta_s": round(per_chunk * (len(chunks) - done) + build_s, 0) if per_chunk else None, **info}
    if done == len(chunks):
        out = short / ("final.mp4" if not opt["--frames"] else "test_clip.mp4")
        finish(R, rdir, len(chunks), out, f_lo, f_hi)
        res["output"] = str(out)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
