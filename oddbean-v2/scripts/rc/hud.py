"""Screen-space layer drawn after the 3D frame and before the captions: game-style chips (PAID, 1 TON, $0, HILL 2,
GRIP, LAP 30/30), a small elevation / progress strip, a gauge, and cheap post effects (motion blur, speed vignette).

    S.hud.chip(t0, t1, "1 TON", pos=(0.5, 0.16), color="#ffd23a")
    S.hud.strip(t0, t1, "HILL", values=[...], marker=lambda t: 0..1, pos=(0.5, 0.09))
    S.hud.blur(t0, t1, amount=0.6, dir="h")       # directional motion blur (speed)
    S.hud.vignette(t0, t1, amount=0.5)
pos is a fraction of the frame (x from left, y from top). Chips pop in over 5 frames and avoid the caption band
(70 % from the top) automatically: keep y between 0.05 and 0.6."""
import math

import cv2
import numpy as np
from PIL import Image, ImageDraw

from .core import FPS, rgb
from .pen import get_font


def _ease_out_back(u):
    u = max(0.0, min(1.0, u))
    c1 = 1.7
    return 1 + (c1 + 1) * (u - 1) ** 3 + c1 * (u - 1) ** 2


class Hud:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.items = []
        self.posts = []
        self.cache = {}

    # ---------------------------------------------------------------- api
    def chip(self, t0, t1, text, pos=(0.5, 0.16), color="#ffd23a", icon=None, size=1.0, fg="#14101c"):
        self.items.append(dict(kind="chip", t0=t0, t1=t1, text=text, pos=pos, color=color, icon=icon, size=size, fg=fg))

    def strip(self, t0, t1, label, values, marker, pos=(0.5, 0.09), color="#ffd23a"):
        self.items.append(dict(kind="strip", t0=t0, t1=t1, label=label, values=list(values), marker=marker, pos=pos, color=color))

    def blur(self, t0, t1, amount=0.6, dir="h"):
        self.posts.append(dict(kind="blur", t0=t0, t1=t1, amount=amount, dir=dir))

    def vignette(self, t0, t1, amount=0.5):
        self.posts.append(dict(kind="vig", t0=t0, t1=t1, amount=amount))

    # ---------------------------------------------------------------- drawing
    def _chip_sprite(self, it):
        key = (it["text"], it["color"], it["icon"], it["size"], it["fg"])
        sp = self.cache.get(key)
        if sp is not None:
            return sp
        S = self.H / 1920.0
        fs = 54 * S * it["size"]
        f = get_font("Nunito-Black", fs)
        d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
        tw = d0.textlength(it["text"], font=f)
        ic = (fs * 1.1) if it["icon"] else 0
        padx, pady = fs * 0.55, fs * 0.32
        w = int(tw + ic + 2 * padx)
        h = int(fs * 1.25 + 2 * pady)
        pad = 10
        im = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        r = h // 2
        dr.rounded_rectangle((pad + 3, pad + 5, pad + w + 3, pad + h + 5), r, fill=(0, 0, 0, 90))
        dr.rounded_rectangle((pad, pad, pad + w, pad + h), r, fill=rgb(it["color"]) + (255,), outline=(20, 16, 28, 255), width=max(3, int(fs * 0.09)))
        x = pad + padx
        if it["icon"]:
            cx, cy, rr = x + ic * 0.42, pad + h / 2, fs * 0.42
            dr.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(255, 255, 255, 255), outline=(20, 16, 28, 255), width=max(2, int(fs * 0.07)))
            dr.text((cx, cy), it["icon"], font=get_font("Nunito-Black", fs * 0.62), fill=rgb(it["fg"]) + (255,), anchor="mm")
            x += ic
        dr.text((x, pad + h / 2), it["text"], font=f, fill=rgb(it["fg"]) + (255,), anchor="lm")
        a = np.asarray(im, np.uint8)
        al = a[..., 3:4].astype(np.uint16)
        pm = np.dstack([(a[..., :3].astype(np.uint16) * al // 255).astype(np.uint8), a[..., 3]])
        self.cache[key] = pm
        return pm

    def _blit(self, frame, spr, cx, cy, s=1.0, alpha=1.0):
        h, w = spr.shape[:2]
        M = np.array([[s, 0, cx - w * s / 2], [0, s, cy - h * s / 2]], np.float64)
        x0, y0 = int(max(0, M[0, 2] - 2)), int(max(0, M[1, 2] - 2))
        x1, y1 = int(min(self.W, M[0, 2] + w * s + 2)), int(min(self.H, M[1, 2] + h * s + 2))
        if x1 <= x0 or y1 <= y0:
            return
        M[:, 2] -= [x0, y0]
        src = cv2.warpAffine(spr, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        if alpha < 1.0:
            src = (src.astype(np.float32) * alpha).astype(np.uint8)
        dst = frame[y0:y1, x0:x1]
        inv = cv2.subtract(255, src[..., 3])
        dst[:] = cv2.add(cv2.multiply(dst, cv2.merge([inv, inv, inv]), scale=1 / 255.0), src[..., :3])

    def _strip(self, frame, it, t):
        S = self.H / 1920.0
        w, h = int(self.W * 0.62), int(120 * S)
        cx, cy = self.W * it["pos"][0], self.H * it["pos"][1]
        x0, y0 = int(cx - w / 2), int(cy - h / 2)
        ov = frame.copy()
        cv2.rectangle(ov, (x0, y0), (x0 + w, y0 + h), (28, 22, 40), -1)
        cv2.addWeighted(ov, 0.72, frame, 0.28, 0, frame)
        v = np.array(it["values"], float)
        v = (v - v.min()) / max(1e-6, v.max() - v.min())
        pts = [(x0 + 14 * S + (w - 28 * S) * i / (len(v) - 1), y0 + h - 14 * S - (h - 44 * S) * vv) for i, vv in enumerate(v)]
        cv2.polylines(frame, [np.array(pts, np.int32)], False, rgb(it["color"])[::-1][::-1], max(2, int(6 * S)), cv2.LINE_AA)
        m = max(0.0, min(1.0, float(it["marker"](t))))
        k = m * (len(pts) - 1)
        i = int(min(len(pts) - 2, k))
        px = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * (k - i)
        py = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * (k - i)
        cv2.circle(frame, (int(px), int(py)), max(4, int(11 * S)), (255, 255, 255), -1, cv2.LINE_AA)
        cv2.circle(frame, (int(px), int(py)), max(4, int(11 * S)), (20, 16, 28), max(2, int(3 * S)), cv2.LINE_AA)
        cv2.rectangle(frame, (x0, y0), (x0 + w, y0 + h), (20, 16, 28), max(2, int(4 * S)))

    def draw(self, frame, t):
        for p in self.posts:
            if not (p["t0"] <= t < p["t1"]):
                continue
            u = min(1.0, (t - p["t0"]) / 0.25, (p["t1"] - t) / 0.25)
            if p["kind"] == "blur":
                k = int(self.W * 0.06 * p["amount"] * max(0.0, u)) | 1
                if k > 3:
                    kern = np.zeros((k, k), np.float32)
                    if p["dir"] == "h":
                        kern[k // 2, :] = 1.0 / k
                    else:
                        kern[:, k // 2] = 1.0 / k
                    mix = cv2.filter2D(frame, -1, kern)
                    ys = np.abs(np.linspace(-1, 1, self.H))[:, None, None]
                    w = np.clip((ys - 0.15) * 1.2, 0, 1) * 0.85
                    frame[:] = (frame * (1 - w) + mix * w).astype(np.uint8)
            else:
                ys, xs = np.mgrid[0:self.H // 4, 0:self.W // 4].astype(np.float32)
                r = np.sqrt(((xs / (self.W / 4) - 0.5) * 1.6) ** 2 + ((ys / (self.H / 4) - 0.5) * 1.0) ** 2)
                v = np.clip(1 - (r - 0.35) * p["amount"] * max(0.0, u) * 1.6, 0.35, 1.0)
                v = cv2.resize(v, (self.W, self.H))[..., None]
                frame[:] = (frame * v).astype(np.uint8)
        for it in self.items:
            if not (it["t0"] <= t < it["t1"]):
                continue
            if it["kind"] == "chip":
                spr = self._chip_sprite(it)
                f = (t - it["t0"]) * FPS
                s = _ease_out_back(f / 5.0) if f < 5 else 1.0
                fade = min(1.0, (it["t1"] - t) / 0.15)
                self._blit(frame, spr, self.W * it["pos"][0], self.H * it["pos"][1], max(0.05, s), fade)
            else:
                self._strip(frame, it, t)
