"""Camera moves for the oddbean flow style (from rc.api import *).

The reference shorts are continuous: the camera is almost always travelling and places change by a glide, a ghost
dissolve or a whip, not by a hard cut. These helpers return ready camera keys; put them in the "camera" list.

  from rc.api import *
  cam = [ {"t": 0, **aerial(P, 22), "light": "dawn"},
          go(1.0, aim(hero.eyes(1.0), 3.8), 90, path=[...]),                 # glide, 90 frames
          orbit(4.4, centre, 4.2, a0=-20, a1=120, frames=110, height=1.6),    # arc around a point
          dissolve(8.0, aim(P2, 5), tframes=7, light="night"),                # ghost crossfade to a far place
          whip(12.0, aim(P3, 4), tframes=8),                                  # whip pan to a far place
          *follow(hero, 13.0, 19.0, dist=3.6, yaw=-15) ]                      # track a walking character

A key with glide=n starts moving at its t and arrives n frames later; the next key takes over from there.
Characters and animals are camera-facing cards, so keep orbits under about 120 degrees and prefer glides, dollies
and cranes when a character is the subject.
"""
import math

import numpy as np

from .camera import aim, aerial  # noqa: F401
from .world import v3

FPS = 30


def _key(t, a, **extra):
    k = {"t": t, "pos": list(map(float, a["pos"])), "look": list(map(float, a["look"])), "fov": float(a.get("fov", 38.0))}
    if a.get("aerial"):
        k["aerial"] = True
    k.update(extra)
    return k


def go(t, a, frames, path=None, ease="smooth", roll=0.0, **extra):
    """glide to the framing `a` (an aim()/aerial() dict) over `frames` frames, through optional waypoints `path`"""
    k = _key(t, a, glide=int(frames), ease=ease, roll=roll, move="locked", **extra)
    if path:
        k["path"] = [list(map(float, p)) for p in path]
    return k


def cut(t, a, move="push", **extra):
    """a hard cut (use rarely: at most about 2 per 10 s, mostly for impacts and reveals)"""
    return _key(t, a, move=move, **extra)


def dissolve(t, a, tframes=7, move="push", **extra):
    """ghost crossfade into a new place; the old picture fades out while the new one starts moving"""
    return _key(t, a, transition="dissolve", tframes=int(tframes), move=move, **extra)


def whip(t, a, tframes=8, direction=1, move="push", **extra):
    return _key(t, a, transition="whip", tframes=int(tframes), whip_dir=direction, move=move, **extra)


def flash(t, a, tframes=6, move="push", **extra):
    return _key(t, a, transition="flash", tframes=int(tframes), move=move, **extra)


def orbit_points(centre, radius, a0, a1, height=1.6, n=6):
    """n waypoints on an arc around `centre` from yaw a0 to a1 (degrees, 0 = +z side), at a height above the floor"""
    c = v3(centre)
    pts = []
    for i in range(1, n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append([c[0] + radius * math.sin(a), height, c[2] + radius * math.cos(a)])
    return pts


def orbit(t, centre, radius, a0, a1, frames, height=1.6, look_height=None, fov=36.0, roll=0.0, ease="smooth", **extra):
    """arc around a point; the camera must already be at yaw a0 (the previous key) or this key hard-cuts there"""
    c = v3(centre)
    pts = orbit_points(c, radius, a0, a1, height, n=max(3, int(abs(a1 - a0) // 20)))
    look = [c[0], look_height if look_height is not None else c[1], c[2]]
    return {"t": t, "pos": pts[-1], "look": look, "fov": fov, "glide": int(frames), "ease": ease, "roll": roll,
            "move": "locked", "path": pts[:-1], **extra}


def orbit_start(centre, radius, a0, height=1.6, look_height=None, fov=36.0):
    """the framing at the start of an orbit (use it for the key before orbit())"""
    c = v3(centre)
    a = math.radians(a0)
    return {"pos": [c[0] + radius * math.sin(a), height, c[2] + radius * math.cos(a)],
            "look": [c[0], look_height if look_height is not None else c[1], c[2]], "fov": fov}


def rise(t, point, dist, yaw, h_from, h_to, frames, fov=38.0, **extra):
    """crane up or down while looking at a point (the previous key should be at h_from)"""
    a = aim(point, dist=dist, yaw=yaw, height=h_to, fov=fov)
    return go(t, a, frames, **extra)


def truck(t, p_from, p_to, dist, frames, yaw=0.0, height=0.0, fov=38.0, **extra):
    """slide sideways: the camera moves parallel to the line p_from -> p_to while its subject moves along it"""
    return go(t, aim(p_to, dist=dist, yaw=yaw, height=height, fov=fov), frames, **extra)


def follow(actor, t0, t1, dist=3.6, yaw=0.0, height=0.1, step=0.6, fov=38.0, first_glide=18, **extra):
    """track a walking character: one glide key per `step` seconds, each aiming at actor.eyes(t)"""
    keys = []
    t = t0
    n = 0
    while t < t1 - 1e-6:
        a = aim(actor.eyes(min(t + step, t1)), dist=dist, yaw=yaw, height=height, fov=fov)
        fr = int(step * FPS)
        keys.append(go(t, a, fr if n else max(first_glide, fr), **extra))
        t += step
        n += 1
    return keys


def pov(t, pos, look, fov=62.0, glide=0, **extra):
    """first-person / vehicle view"""
    k = {"t": t, "pos": list(map(float, pos)), "look": list(map(float, look)), "fov": fov, "move": "locked", **extra}
    if glide:
        k["glide"] = int(glide)
    return k


def shake(t, amp=0.05):
    return {"t": t, "amp": amp}
