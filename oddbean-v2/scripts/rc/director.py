"""Director helpers (v2): write the camera as TAKES that land on words, not as a list of separate shots.

A take is one continuous camera that visits several subjects. Every stop has a subject, a shot size and the WORD it lands on.
The camera travels between stops with a push-in, pull-back, arc or pan (never a cut), the move ends exactly on the landing time,
and between moves it keeps creeping. Rules measured on the reference shorts (references/camera-grammar.md):
average shot about 4 s, camera moving about 77 % of the time, one move every ~2.2 s, median move 1.3 s, speed peak at 40 % of the move.

    keys = []
    keys += take(S, 0.0, [
        stop(look=catcher.eyes(2.0), size="MS", land=0.0, az=10, el=2),
        stop(look=rat_point, size="CU", land=S.at("rat"), az=-20, why="push in on the noun"),
        stop(look=(0, 4, -3), size="WS", land=S.at("sewer", 0), move="pullback"),
    ])
"""
import math

from .camera import aim

# distance from the subject for each shot size, for a subject about 1.7 m tall at fov 42 (scale with `scale` for objects)
SIZE_DIST = {"ECU": 1.9, "CU": 2.8, "MCU": 3.8, "MS": 5.2, "FS": 7.5, "WS": 13.0, "EWS": 26.0}
MOVES = ("push", "pullback", "arc", "pan", "tilt", "whip")


def stop(look, size="MS", land=None, az=0.0, el=0.0, fov=42.0, scale=1.0, move=None, arc=0.0, roll=0.0, why="", dur=None, light=None, ease="peak40"):
    """one stop of a take. look = world point of the subject; land = time (s) the move reaches this framing"""
    return dict(look=tuple(look), size=size, land=land, az=az, el=el, fov=fov, scale=scale, move=move, arc=arc, roll=roll, why=why, dur=dur, light=light, ease=ease)


def _dist(st):
    return SIZE_DIST.get(st["size"], 5.2) * st["scale"]


def take(S, t0, stops, first="cut", min_move=0.8, max_move=2.6, creep=True, trans=None):
    """build the camera keys of one take starting at t0. first = "cut" | "dissolve" | "whip" (how we arrive at the first stop).
    Each later stop becomes a glide that ENDS on its `land` time; the glide length is clamped to [min_move, max_move] seconds."""
    keys = []
    prev_land = t0
    for i, st in enumerate(stops):
        d = _dist(st)
        k = aim(st["look"], d, yaw=st["az"], height=st["el"], fov=st["fov"])
        k["roll"] = st["roll"]
        if st.get("light"):
            k["light"] = st["light"]
        if i == 0:
            k["t"] = t0
            if first == "dissolve":
                k.update({"transition": "dissolve", "tframes": 6})
            elif first == "whip":
                k.update({"transition": "whip", "tframes": 8})
            if trans:
                k.update(trans)
            if not creep:
                k["move"] = "locked"
        else:
            land = st["land"] if st["land"] is not None else prev_land + 2.0
            span = land - prev_land
            dur = st["dur"] if st["dur"] else min(max_move, max(min_move, span * 0.92))
            dur = min(dur, max(0.3, span - 0.05))
            start = land - dur
            k["t"] = round(start, 3)
            k["glide"] = max(6, int(round(dur * 30)))
            k["ease"] = st.get("ease", "peak40")
            if st["move"] == "whip":
                k["ease"] = "in"
                k["glide"] = max(6, int(round(min(dur, 0.5) * 30)))
            if st["arc"]:
                # an arc: route the camera through a waypoint swung sideways around the midpoint of the two subjects
                a, b = keys[-1], k
                pa, pb = a["pos"], k["pos"]
                mid = [(pa[j] + pb[j]) / 2 for j in range(3)]
                look_mid = [(a["look"][j] + k["look"][j]) / 2 for j in range(3)]
                vx, vz = mid[0] - look_mid[0], mid[2] - look_mid[2]
                ang = math.radians(st["arc"])
                mid[0] = look_mid[0] + vx * math.cos(ang) - vz * math.sin(ang)
                mid[2] = look_mid[2] + vx * math.sin(ang) + vz * math.cos(ang)
                k["path"] = [mid]
            if not creep:
                k["move"] = "locked"
        k["why"] = st.get("why", "")
        keys.append(k)
        prev_land = st["land"] if (st["land"] is not None and i > 0) else prev_land
    return keys


def anchor(S, word, after=0.0, lead=0.05):
    """time a move should LAND on a spoken word: the word starts, the subject is already there (lead seconds early).
    after = only look for the word after this time (to pick the 2nd or 3rd occurrence)."""
    return S.at(word, after) - lead
