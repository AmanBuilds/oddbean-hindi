#!/usr/bin/env python3
"""Object gallery: build every object of a story at once and look at them before the real build.

    python3 gallery.py /tmp/oddbean/short-N [--quality 720]

SHORT/objects.py defines  OBJECTS = {"name": fn(W, x, z)}  (fn builds the object with sc.* / sc.assemble / sc.sprite / kit.*).
Writes SHORT/gallery/ (story.py, words.json), renders one still per object and 3 angles of the first 4, and prints the
contact sheet path. Fix every object that looks wrong, flat or tiny, then import objects.py from the real story.py."""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    args = sys.argv[1:]
    short = Path(args[0]).resolve()
    q = "720"
    if "--quality" in args:
        q = args[args.index("--quality") + 1]
    names = []
    # discover object names without importing rc (cheap import of objects.py is done inside story.py)
    src = (short / "objects.py").read_text()
    import re
    names = re.findall(r'^\s*["\'](\w+)["\']\s*:', src[src.find("OBJECTS"):], re.M)
    n = max(1, len(names))
    g = short / "gallery"
    g.mkdir(exist_ok=True)
    (g / "settings.json").write_text(json.dumps({"quality": q, "captions": False, "caption_lowercase": False, "ink_px": 8}))
    words = [{"text": f"w{i}", "start": i * 2.0, "end": i * 2.0 + 1.0} for i in range(n + 2)]
    (g / "words.json").write_text(json.dumps(words))
    story = f'''from rc.api import *
import importlib.util, math
SEED = 3
LIGHT = "gold"
spec = importlib.util.spec_from_file_location("story_objects", r"{short / 'objects.py'}")
M = importlib.util.module_from_spec(spec)
spec.loader.exec_module(M)


def build(S):
    W = S.W
    pal = make_palette(S.rand.fork(1), family="blue", accent="orange")
    L = obj.lights_pack(S, pal, pal)
    obj.world_base(W)
    kit.ground(W, "slabs", size=400, centre=(0, 0), tile=4.0)
    cam = []
    for i, (name, fn) in enumerate(M.OBJECTS.items()):
        x = i * 30.0
        fn(W, x, 0.0)
        t = i * 2.0
        c = getattr(M, "CAM", {{}}).get(name, {{}})
        lk = c.get("look", (0.0, 1.6, 0.0))
        look = (x + lk[0], lk[1], lk[2])
        dist = c.get("dist", getattr(M, "DIST", {{}}).get(name, 10.0))
        k = aim(look, dist, yaw=c.get("yaw", -25), height=c.get("height", 1.2), fov=c.get("fov", 48))
        if i == 0:
            k["light"] = L["gold"]
        cam.append({{"t": t, **k}} if i == 0 else cut(t, k))
    return {{"camera": cam, "kicks": []}}
'''
    (g / "story.py").write_text(story)
    times = ",".join(f"{i * 2.0 + 1.0:.1f}" for i in range(n))
    r = subprocess.run([sys.executable, str(HERE / "render.py"), "stills", str(g), "--at", times, "--quality", q],
                       capture_output=True, text=True)
    out = r.stdout + r.stderr
    print(out[-1500:])
    print("objects:", ", ".join(names))
    print("contact sheet:", g / "qa" / "stills" / "contact.jpg")


if __name__ == "__main__":
    main()
