"""Camera keys -> camera state for every frame.

key = { t, pos, look, fov=38, roll=0, glide=0, move="push"|"pull"|"locked", push, ease="smooth", path=[[x,y,z],...],
        transition="whip"|"flash"|"dissolve", tframes, whip_dir=1, aerial=False, light, lens={"focus": name|[x,y,z], "px": 12} }
Every key is a new shot (a hard cut at t) unless glide > 0 (the camera travels to it over glide frames).
A shot of at least one second that is not an aerial gets a slow push-in (0.08 % of the distance per frame,
stopping once the distance has changed ~18%). move="pull" widens, move="locked" holds still.
"""
import math

import numpy as np

from .core import EASE, FPS, clamp, smoother
from .world import Camera, norm, v3

PUSH = 0.0008


def aim(point, dist=4.0, yaw=0.0, height=0.0, fov=38.0, pitch=None):
    """frame a point: camera dist metres away, yaw degrees around it (0 = from +z), height above the point"""
    p = v3(point)
    a = math.radians(yaw)
    off = np.array([math.sin(a), 0, math.cos(a)]) * dist
    pos = p + off + np.array([0, height, 0])
    return {"pos": pos.tolist(), "look": p.tolist(), "fov": fov}


def aerial(point, height=14.0, fov=38.0, tilt=8.0, yaw=0.0):
    """top-down shot over a point (tilt = degrees away from straight down)"""
    p = v3(point)
    a = math.radians(yaw)
    back = math.tan(math.radians(tilt)) * height
    pos = p + np.array([math.sin(a) * back, height, math.cos(a) * back])
    return {"pos": pos.tolist(), "look": p.tolist(), "fov": fov, "aerial": True}


def _catmull(pts, u):
    n = len(pts) - 1
    if n <= 0:
        return pts[0]
    s = clamp(u) * n
    i = min(int(s), n - 1)
    f = s - i
    p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(n, i + 2)]
    return 0.5 * ((2 * p1) + (-p0 + p2) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f * f + (-p0 + 3 * p1 - 3 * p2 + p3) * f ** 3)


class Plan:
    def __init__(self, keys, end, resolve_focus=None, lights=None, default_light="day", kicks=None, warnings=None):
        if not keys:
            raise SystemExit("story.py returned no camera keys")
        self.keys = sorted([dict(k) for k in keys], key=lambda k: k["t"])
        self.end = end
        self.resolve = resolve_focus or (lambda f, t: v3(f))
        self.kicks = sorted(kicks or [], key=lambda k: k["t"])
        self.warn = warnings if warnings is not None else []
        light = default_light
        for i, k in enumerate(self.keys):
            k.setdefault("fov", 38.0)
            k.setdefault("roll", 0.0)
            k.setdefault("glide", 0)
            k.setdefault("ease", "smooth")
            k["pos"], k["look"] = v3(k["pos"]), v3(k["look"])
            light = k.get("light", light)
            k["light"] = light
            t1 = self.keys[i + 1]["t"] if i + 1 < len(self.keys) else end
            k["t_end"] = t1
            dur = t1 - k["t"]
            if "push" in k:
                pass
            elif k.get("move") == "pull":
                k["push"] = -PUSH
            elif k.get("move") == "locked" or k.get("aerial"):
                k["push"] = 0.0
            elif k.get("move") == "push" or dur >= 1.0:
                k["push"] = PUSH
            else:
                k["push"] = 0.0
            if k.get("move") in ("push", "pull") and dur < 1.0:
                self.warn.append(f"camera check: a {dur:.2f} s shot at {k['t']:.2f} s moves; quick shots should be locked")
            if lights is not None and light not in lights:
                self.warn.append(f"camera check: light '{light}' at {k['t']:.2f} s is not defined; using 'day'")
                k["light"] = "day"
        self.keys[0]["glide"] = 0

    def shot_index(self, t):
        idx = 0
        for i, k in enumerate(self.keys):
            if k["t"] <= t + 1e-9:
                idx = i
        return idx

    def shot_times(self):
        return [k["t"] for k in self.keys]

    def _key_state(self, k, t, start=None):
        """camera of key k at time t (push applied from `start`, default the key time)"""
        t0 = k["t"] if start is None else start
        n = max(0.0, (t - t0) * FPS)
        pos, look = k["pos"].copy(), k["look"].copy()
        if k["push"]:
            f = (1 - k["push"]) ** n
            f = clamp(f, 0.82, 1.22)
            pos = look + (pos - look) * f
        return {"pos": pos, "look": look, "fov": k["fov"], "roll": k["roll"]}

    def state(self, t):
        """-> dict(pos, look, fov, roll, light, lens, idx, glide_u, trans)"""
        i = self.shot_index(t)
        k = self.keys[i]
        g = k.get("glide", 0)
        if g and i > 0 and t < k["t"] + g / FPS:
            prev = self.keys[i - 1]
            a = self._key_state(prev, k["t"])
            b = self._key_state(k, k["t"])
            u = EASE.get(k.get("ease", "smooth"), smoother)((t - k["t"]) / (g / FPS))
            path = [a["pos"]] + [v3(p) for p in k.get("path", [])] + [b["pos"]]
            pos = _catmull(path, u) if len(path) > 2 else a["pos"] + (b["pos"] - a["pos"]) * u
            look = a["look"] + (b["look"] - a["look"]) * u
            st = {"pos": pos, "look": look, "fov": a["fov"] + (b["fov"] - a["fov"]) * u, "roll": a["roll"] + (b["roll"] - a["roll"]) * u}
        else:
            st = self._key_state(k, t, k["t"] + (g / FPS if g else 0))
        # v2 "breath": a slow sideways + vertical sway that never stops, so the camera is never completely still.
        # The reference shorts have the camera above 2 %/s about 90 % of the time; v1 shots rested after the push stopped.
        if k.get("breath", 1.0):
            amp = float(k.get("breath", 1.0))
            fwd = st["look"] - st["pos"]
            d = float(np.linalg.norm(fwd))
            if d > 1e-6:
                f_ = fwd / d
                right = np.cross(f_, np.array([0.0, 1.0, 0.0]))
                nr = float(np.linalg.norm(right))
                if nr > 1e-6:
                    right = right / nr
                    ph = 1.7 * i + 0.6
                    sx = math.sin(2 * math.pi * 0.43 * t + ph)
                    sy = math.sin(2 * math.pi * 0.31 * t + ph * 1.9)
                    kk = max(0.0, min(1.0, (t - k["t"]) / 0.4))      # ramps in after a cut so the first frames are clean
                    sz = math.sin(2 * math.pi * 0.27 * t + ph * 0.7)
                    off = (right * (0.0085 * d * sx) + np.array([0.0, 1.0, 0.0]) * (0.0040 * d * sy) + f_ * (0.014 * d * sz)) * (amp * kk)
                    st["pos"] = st["pos"] + off
        st["light"] = k["light"]
        st["idx"] = i
        lens = k.get("lens")
        if lens:
            f = lens.get("focus")
            try:
                fp = self.resolve(f, t) if f is not None else st["look"]
            except Exception:
                fp = st["look"]
            dist = float(np.linalg.norm(v3(fp) - st["pos"]))
            st["lens"] = {"px": float(lens.get("px", 12)), "dist": max(0.3, dist)}
        else:
            st["lens"] = None
        return st

    def kick_shift(self, t, H):
        """impact shake: flips every frame, decays over 7 frames -> screen shift in px"""
        sx = sy = 0.0
        for kk in self.kicks:
            f = (t - kk["t"]) * FPS
            if 0 <= f < 7:
                amp = kk.get("amp", 0.06) * (1 - f / 7) * H * 0.25
                s = 1 if int(f) % 2 == 0 else -1
                sx += s * amp * 0.6
                sy += -s * amp
        return sx, sy

    def transition_at(self, t):
        """(kind, u, prev_idx, idx) when t is inside a transition window, else None"""
        for i, k in enumerate(self.keys):
            tr = k.get("transition")
            if not tr or i == 0:
                continue
            tf = k.get("tframes", 9 if tr == "whip" else 6 if tr == "flash" else 8)
            if tr == "dissolve":
                a, b = k["t"], k["t"] + tf / FPS
            else:
                a, b = k["t"] - tf / 2 / FPS, k["t"] + tf / 2 / FPS
            if a <= t < b:
                return tr, (t - a) / (b - a), i - 1, i
        return None

    def camera(self, t, W, H, extra_yaw=0.0):
        st = self.state(t)
        pos, look = st["pos"], st["look"]
        if extra_yaw:
            d = look - pos
            a = math.radians(extra_yaw)
            c, s = math.cos(a), math.sin(a)
            d = np.array([d[0] * c + d[2] * s, d[1], -d[0] * s + d[2] * c])
            look = pos + d
        shift = self.kick_shift(t, H)
        return Camera(pos, look, st["fov"], st["roll"], W, H, shift), st

    def camera_of(self, idx, t, W, H, extra_yaw=0.0):
        """camera of shot idx at time t even outside its window (for transitions)"""
        k = self.keys[idx]
        st = self._key_state(k, t, k["t"] + (k.get("glide", 0) / FPS))
        st["light"] = k["light"]
        lens = k.get("lens")
        st["lens"] = None
        if lens:
            try:
                fp = self.resolve(lens.get("focus"), t) if lens.get("focus") is not None else st["look"]
            except Exception:
                fp = st["look"]
            st["lens"] = {"px": float(lens.get("px", 12)), "dist": max(0.3, float(np.linalg.norm(v3(fp) - st["pos"])))}
        pos, look = st["pos"], st["look"]
        if extra_yaw:
            d = look - pos
            a = math.radians(extra_yaw)
            c, s = math.cos(a), math.sin(a)
            look = pos + np.array([d[0] * c + d[2] * s, d[1], -d[0] * s + d[2] * c])
        return Camera(pos, look, st["fov"], st["roll"], W, H, self.kick_shift(t, H)), st
