"""Load SHORT/story.py, build the world, and check the plan.

story.py:
    from rc.api import *
    SEED = 12
    LIGHT = "day"                      # default light preset (a key without light keeps the previous one)
    def build(S):
        at, end, W = S.at, S.end, S.W
        ...
        return {"camera": [ {...}, ... ], "kicks": [ {"t": .., "amp": 0.06} ]}
"""
import importlib.util
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

from .camera import Plan, aerial, aim
from .cast import Cast, Character
from .core import FPS, Rand
from .fx import Fx
from .lights import LIGHTS, tint_light
from .world import World, v3

DEFAULT_SETTINGS = {"quality": "1080", "captions": True, "caption_lowercase": False, "ink_px": 8}
SIZES = {"1080": (1080, 1920), "720": (720, 1280)}


def load_settings(work):
    p = Path(work) / "settings.json"
    s = dict(DEFAULT_SETTINGS)
    if p.exists():
        try:
            s.update(json.loads(p.read_text()))
        except Exception:
            pass
    return s


def _norm(w):
    """letters, vowel signs (Devanagari matras are marks) and digits only; works for Hindi and English"""
    import unicodedata
    w = unicodedata.normalize("NFC", w.lower().replace("’", "'"))
    return "".join(c for c in w if c == "'" or unicodedata.category(c)[0] in "LMN")


class Clock:
    def __init__(self, words):
        self.words = words
        self.end = (words[-1]["end"] + 0.25) if words else 10.0

    def at(self, word, after=0.0):
        """start time of the first word matching `word` at or after `after` seconds (exact case first)"""
        w = str(word)
        cands = [x for x in self.words if x["start"] >= after - 1e-6]
        for test in (lambda x: _norm(x["text"]) == _norm(w) != "",
                     lambda x: _norm(x["text"]) == _norm(w),
                     lambda x: _norm(x.get("spoken", "")).startswith(_norm(w)) or _norm(w) in _norm(x.get("spoken", "")).split(),
                     lambda x: _norm(w) in _norm(x.get("spoken", x["text"])).replace(" ", "")):
            for x in cands:
                if test(x):
                    return x["start"]
        # several words: "you see"
        parts = [_norm(p) for p in w.split()]
        if len(parts) > 1:
            for i in range(len(self.words) - len(parts) + 1):
                if self.words[i]["start"] >= after - 1e-6 and all(_norm(self.words[i + k]["text"]) == parts[k] for k in range(len(parts))):
                    return self.words[i]["start"]
        raise SystemExit(f'at("{word}", {after}): no such word in words.json after {after:.2f} s')

    def word_end(self, word, after=0.0):
        t = self.at(word, after)
        for x in self.words:
            if abs(x["start"] - t) < 1e-6:
                return x["end"]
        return t


class Short:
    """the context handed to build(S)"""

    def __init__(self, short_dir, settings, W_px, H_px, seed=1):
        self.dir = Path(short_dir)
        wp = self.dir / "words.json"
        self.words = json.loads(wp.read_text()) if wp.exists() else []
        self.clock = Clock(self.words)
        self.at, self.end = self.clock.at, self.clock.end
        self.word_end = self.clock.word_end
        self.settings = settings
        self.W = World(W_px, H_px, float(settings.get("ink_px", 8)))
        self.rand = Rand(seed)
        self.cast = Cast(self.W, self.rand.fork(99))
        self.fx = Fx(self.W)
        from .hud import Hud
        self.hud = Hud(0, 0)
        self.lights = {k: dict(v) for k, v in LIGHTS.items()}
        self.aim, self.aerial = aim, aerial

    def light(self, name, base="day", pal=None, **over):
        """define a light preset for keys: S.light("lab", "interior", pal, sun_dir=(-.6, .55, .25))"""
        b = self.lights.get(base, LIGHTS.get(base, LIGHTS["day"]))
        L = tint_light(b, pal, **over) if pal is not None else dict(b, **over)
        self.lights[name] = L
        return name


def load_story(short_dir, quality=None, work=None):
    short_dir = Path(short_dir)
    work = Path(work) if work else short_dir.parent
    settings = load_settings(work)
    q = str(quality or settings.get("quality", "720")).replace("p", "")
    W_px, H_px = SIZES.get(q, SIZES["720"])
    sp = short_dir / "story.py"
    if not sp.exists():
        raise SystemExit(f"{sp} does not exist")
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    spec = importlib.util.spec_from_file_location("story_" + short_dir.name.replace("-", "_"), sp)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    S = Short(short_dir, settings, W_px, H_px, getattr(mod, "SEED", 1))
    default_light = getattr(mod, "LIGHT", "day")
    S.W.light_dir = np.array(S.lights.get(default_light, LIGHTS["day"])["sun"]["dir"], float)
    out = mod.build(S) or {}
    cam_keys = out.get("camera") or []

    def resolve(f, t):
        if isinstance(f, str):
            m = S.cast.members.get(f)
            if m is None:
                raise KeyError(f)
            return m.eyes(t)
        return v3(f)
    plan = Plan(cam_keys, S.end, resolve, S.lights, default_light, out.get("kicks"), S.W.warnings)
    lines = check_plan(S, plan)
    return S, plan, lines, (W_px, H_px), q


# ---------------------------------------------------------------- checks
def _in_box(x, z, b, margin=0.0):
    cx, cz, hw, hd, ry = b
    a = math.radians(ry)
    dx, dz = x - cx, z - cz
    lx = dx * math.cos(a) - dz * math.sin(a)
    lz = dx * math.sin(a) + dz * math.cos(a)
    return abs(lx) < hw + margin and abs(lz) < hd + margin


def check_plan(S, plan):
    lines = []
    W = S.W
    keys = plan.keys
    end = S.end
    # editing numbers (oddbean): hard cuts, glides, dissolves and whips are counted separately
    def kind(k):
        if k.get("glide"):
            return "glide"
        tr = k.get("transition")
        if tr == "dissolve":
            return "dissolve"
        if tr in ("whip", "flash"):
            return "whip"
        return "cut"
    kinds = [kind(k) for k in keys[1:]]
    nc, ng, nd, nw = (kinds.count(x) for x in ("cut", "glide", "dissolve", "whip"))
    changes = len(keys) - 1
    per10 = nc / max(end, 1e-6) * 10
    tot10 = changes / max(end, 1e-6) * 10
    lines.append(f"[rc] plan check: {len(keys)} shots, {nc} hard cuts ({per10:.1f} per 10 s), {ng} glides, {nd} dissolves, {nw} whips, "
                 f"{tot10:.1f} scene changes per 10 s, length {end:.2f} s")
    if per10 > 2.5:
        lines.append(f"[rc] plan check: too many hard cuts ({per10:.1f} per 10 s, oddbean rule at most 2.5); reach the next place with a glide, a dissolve or a whip")
    if end >= 20 and not (1.4 <= tot10 <= 4.5):
        lines.append(f"[rc] plan check: {tot10:.1f} scene changes per 10 s; the reference range is 1.4 to 4.5")
    if changes >= 6 and (ng + nd + nw) / changes < 0.6:
        lines.append(f"[rc] plan check: only {(ng + nd + nw) / changes * 100:.0f} % of the scene changes are soft; the reference shorts change place with glides, dissolves and whips (at least 60 %)")
    locked = sum((k["t_end"] - k["t"]) for k in keys if k.get("move") == "locked" and not k.get("glide") and not k.get("aerial"))
    if locked / max(end, 1e-6) > 0.35:
        lines.append(f"[rc] plan check: {locked / end * 100:.0f} % of the runtime is on locked cameras (at most 35 %); the reference camera is almost always moving")
    for k in keys:
        if k.get("move") == "locked" and not k.get("glide") and (k["t_end"] - k["t"]) > 5.0:
            lines.append(f"[rc] plan check: a locked shot holds {k['t_end'] - k['t']:.1f} s at {k['t']:.2f} s; give it a glide, an orbit or a push")
    if keys[0]["t"] > 0.001:
        lines.append("[rc] plan check: the first camera key must be at t = 0 (frame 0 is the hook image)")
    # ---- v2 takes statistics (measured on the reference shorts: average take 3.4-5.0 s, camera moving ~77 % of the time)
    edits = [k["t"] for k in keys[1:] if not k.get("glide")]
    bounds = [0.0] + edits + [end]
    asl = (end / max(1, len(bounds) - 1))
    travel = 0.0
    for k in keys:
        g = k.get("glide", 0)
        if g:
            travel += min(g / FPS, k["t_end"] - k["t"])
    lines.append(f"[rc] takes check: {len(bounds) - 1} takes, average take {asl:.1f} s (reference 3.4 to 5.0 s), camera travelling {travel / max(end, 1e-6) * 100:.0f} % of the runtime on glides (reference: moving 77 %)")
    n_moves = sum(1 for k in keys if k.get("glide"))
    lines.append(f"[rc] takes check: {n_moves / max(end, 1e-6) * 10:.1f} camera moves per 10 s (reference 7.6 to 13, median 10.5)")
    if end >= 12 and n_moves / end * 10 < 7.0:
        lines.append("[rc] takes check: too few camera moves; add a stop to take() about every 2 s so a move lands on each important word")
    if end >= 20 and asl < 2.5:
        lines.append(f"[rc] takes check: average take {asl:.1f} s is short; merge neighbouring shots of one place into a take with director.take() (target 3.4 to 5.0 s)")
    if end >= 20 and travel / max(end, 1e-6) < 0.45:
        lines.append(f"[rc] takes check: the camera travels only {travel / end * 100:.0f} % of the time; the reference moves about 77 %. Use more push-ins and pull-backs that land on words")
    holds = [k for k in keys if (not k.get("glide")) and k.get("move") == "locked" and (k["t_end"] - k["t"]) > 1.5]
    for k in holds:
        lines.append(f"[rc] takes check: the camera is locked for {k['t_end'] - k['t']:.1f} s at {k['t']:.2f} s; the reference never holds longer than about 0.4 s")
    # ---- gates (v2): head cut by the frame, face under the caption band, camera too close to a head
    from .world import Camera
    Wp, Hp = 1080, 1920
    n_cut = 0
    n_cap = 0
    n_close = 0
    tt = 0.0
    while tt < end - 1e-3:
        st = plan.state(tt)
        cam = Camera(st["pos"], st["look"], st["fov"], st.get("roll", 0.0), W=Wp, H=Hp)
        for m in S.cast.members.values():
            if not m.visible(tt):
                continue
            try:
                ex, ey, ez = m.eyes(tt)
            except Exception:
                continue
            dep = cam.depth((ex, ey, ez))
            if dep <= 0.2 or dep > 14.0:
                continue
            r = 0.30
            pts = [(ex, ey + r, ez), (ex, ey - r * 1.1, ez), (ex - r * 0.9, ey, ez), (ex + r * 0.9, ey, ez)]
            sp, zz = cam.project(pts)
            ins = [(0 <= u <= Wp and 0 <= v <= Hp) for u, v in sp]
            if any(ins) and not all(ins) and dep < 9.0:
                n_cut += 1
                if n_cut <= 6:
                    lines.append(f"[rc] gate: '{m.name}' head is cut by the frame edge at {tt:.2f} s")
            cu, cv = cam.project([(ex, ey, ez)])[0][0]
            if 0 <= cu <= Wp and 0.64 * Hp <= cv <= 0.78 * Hp and dep < 9.0:
                n_cap += 1
                if n_cap <= 4:
                    lines.append(f"[rc] check: '{m.name}' face sits under the caption band at {tt:.2f} s")
            if dep < 1.2 and 0 <= cu <= Wp and 0 <= cv <= Hp:
                n_close += 1
                if n_close <= 3:
                    lines.append(f"[rc] gate: camera is only {dep:.1f} m from the head of '{m.name}' at {tt:.2f} s")
        tt += 0.2
    if n_cut > 6:
        lines.append(f"[rc] gate: {n_cut} head-cut samples in total (0 wanted)")
    if n_cap > 4:
        lines.append(f"[rc] check: {n_cap} face-under-caption samples in total")
    # camera inside or very close to props
    for k in keys:
        for tt in (k["t"], (k["t"] + k["t_end"]) / 2):
            st = plan.state(min(tt, end - 1e-3))
            p = st["pos"]
            for c in W.colliders:
                if c["foreground"]:
                    continue
                b = c["box"]
                if _in_box(p[0], p[2], b) and p[1] < 3.5:
                    lines.append(f"[rc] camera check: camera inside '{c['name'] or 'a prop'}' at {tt:.2f} s")
                elif _in_box(p[0], p[2], b, 0.5) and p[1] < 2.5:
                    lines.append(f"[rc] camera check: camera within 0.5 m of '{c['name'] or 'a prop'}' at {tt:.2f} s (huge cut-off blob?)")
    # walks through props
    for m in S.cast.members.values():
        for w in m.walks:
            if w.get("teleport"):
                continue
            for k in range(1, 30):
                tt = w["t0"] + (w["t1"] - w["t0"]) * k / 30
                x, z = m.pos_at(tt)
                for c in W.colliders:
                    if _in_box(x, z, c["box"], -0.05):
                        lines.append(f"[rc] check: '{m.name}' walks through '{c['name'] or 'a prop'}' at {tt:.2f} s")
                        break
                else:
                    continue
                break
        # appearing in frame without a cut
        for tt, on in m.vis[1:]:
            if on and not any(abs(tt - k["t"]) < 2.5 / FPS for k in keys):
                lines.append(f"[rc] check: '{m.name}' appears at {tt:.2f} s without a cut (show() at a shot start)")
    # mirrored signs
    for q in W.signs:
        for k in keys:
            st = plan.state(min(k["t"] + 0.05, end - 1e-3))
            cam_pos = st["pos"]
            fwd = st["look"] - cam_pos
            to = q.centre - cam_pos
            if np.dot(fwd, to) <= 0 or np.linalg.norm(to) > 25:
                continue
            ang = math.degrees(math.acos(np.clip(np.dot(fwd, to) / (np.linalg.norm(fwd) * np.linalg.norm(to)), -1, 1)))
            if ang < 25 and np.dot(cam_pos - q.P0, q.n) < 0:
                lines.append(f"[rc] check: sign '{q.name or 'text'}' is seen from behind (mirrored) in the shot at {k['t']:.2f} s")
    # interiors: the camera must stay inside (or just in front of) a room, or the empty outside shows
    info = getattr(W, "set_info", None)
    if info and info.rooms:
        for k in keys:
            L = S.lights.get(k["light"], {})
            if L.get("kind") != "interior" or k.get("aerial"):
                continue
            p = plan.state(min(k["t"] + 0.05, end - 1e-3))["pos"]
            best = 1e9
            for rm in info.rooms.values():
                x0, z0, x1, z1 = rm["bounds"]
                dx = max(x0 - p[0], 0, p[0] - x1)
                dz = max(z0 - p[2], 0, p[2] - (z1 + 1.0))
                best = min(best, math.hypot(dx, dz) + max(0, p[1] - rm["h"]))
            if best > 0.05:
                lines.append(f"[rc] camera check: the camera is {best:.1f} m outside the room at {k['t']:.2f} s (the empty outside may show)")
    for wmsg in W.warnings:
        lines.append("[rc] check: " + wmsg)
    last = keys[-1]
    if last["t_end"] < end - 0.05:
        lines.append("[rc] plan check: the last shot ends before the voice")
    return lines


def faces_at_fn(S, plan):
    def faces_at(t):
        cam, st = plan.camera(min(t, S.end - 1e-3), S.W.W, S.W.H)
        out = []
        for m in S.cast.members.values():
            if not isinstance(m, Character) or not m.visible(t):
                continue
            e = m.eyes(t)
            scr, z = cam.project(np.array([e]))
            if z[0] > 0.2:
                r = m.h * 0.5 / m.look.get("heads", 3.5) * cam.f / z[0]
                out.append((float(scr[0][0]), float(scr[0][1]), r))
        return out
    return faces_at
