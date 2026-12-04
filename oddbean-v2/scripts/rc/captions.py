"""Word-by-word captions from words.json: 1-2 words at a time, Nunito Black, white fill, solid black outline about
8 px at 1080 wide (outside the letters), no shadow, no box. Font 88 px at 1920 high (x-height about 45 px),
centre 70.6 % from the top, pop-in over 4 frames (0.8, 1.08, 1.03, 1.0). A caption that would cover a face
when it starts moves up to 44 % from the bottom (decided per caption)."""
import math
import re

import cv2
import numpy as np
from PIL import Image, ImageDraw

from .core import FPS
from .pen import get_font as _get_font
import os
from PIL import ImageFont

_HI_PATHS = ["/usr/share/fonts/truetype/freefont/FreeSansBold.ttf", "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
             "/usr/share/fonts/truetype/lohit-devanagari/Lohit-Devanagari.ttf"]
_HI_CACHE = {}


def get_font(name, px):
    """Nunito for Latin text; a Devanagari font when the caption contains Hindi (Nunito has no Devanagari glyphs)."""
    if name == "Nunito-Black" and getattr(get_font, "hindi", False):
        k = int(px)
        if k not in _HI_CACHE:
            path = next((q for q in _HI_PATHS if os.path.exists(q)), None)
            _HI_CACHE[k] = ImageFont.truetype(path, max(4, k)) if path else _get_font(name, px)
        return _HI_CACHE[k]
    return _get_font(name, px)

STYLE = dict(font="Nunito-Black", size=88, stroke=8, centre_from_top=0.706, alt_from_bottom=0.44, max_w=0.86,
             pop=(0.8, 1.08, 1.03, 1.0))


def chunk_words(words):
    out = []
    i = 0
    short = lambda w: len(re.sub(r"[^\w']", "", w["text"])) <= 4
    while i < len(words):
        a = words[i]
        b = words[i + 1] if i + 1 < len(words) else None
        ends = re.search(r"[.,!?;:]$", a["text"])
        if b and short(a) and short(b) and not ends and b["start"] - a["end"] < 0.12 and b["end"] - a["start"] < 0.6:
            out.append({"text": a["text"] + " " + b["text"], "start": a["start"], "words": [a, b]})
            i += 2
        else:
            out.append({"text": a["text"], "start": a["start"], "words": [a]})
            i += 1
    for k, c in enumerate(out):
        c["end"] = out[k + 1]["start"] if k + 1 < len(out) else c["words"][-1]["end"] + 0.3
    return out


class Captions:
    def __init__(self, words, W, H, enabled=True, lowercase=False):
        self.W, self.H = W, H
        self.S = H / 1920.0
        self.enabled = enabled
        self.lower = lowercase
        self.chunks = chunk_words(words) if enabled else []
        self.cache = {}
        self.warnings = []

    def sprite(self, text):
        sp = self.cache.get(text)
        if sp is not None:
            return sp
        get_font.hindi = bool(re.search(r"[\u0900-\u097F]", text))
        size = STYLE["size"] * self.S * (1.18 if get_font.hindi else 1.0)
        stroke = max(2, int(round(STYLE["stroke"] * self.W / 1080)))
        f = get_font(STYLE["font"], size)
        d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
        tw = d0.textlength(text, font=f)
        maxw = STYLE["max_w"] * self.W
        if tw + 2 * stroke > maxw:
            size *= maxw / (tw + 2 * stroke)
            f = get_font(STYLE["font"], size)
            self.warnings.append(f'caption "{text}" is wider than 86 % of the frame (shrunk; rephrase if it reads badly)')
            tw = d0.textlength(text, font=f)
        pad = stroke * 2 + 8
        Wc, Hc = int(tw + 2 * pad), int(size * 1.6 + 2 * pad)
        im = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
        dr = ImageDraw.Draw(im)
        dr.text((Wc / 2, Hc / 2), text, font=f, fill=(255, 255, 255, 255), anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0, 255))
        a = np.asarray(im, np.uint8)
        al = a[..., 3:4].astype(np.uint16)
        pm = np.dstack([(a[..., :3].astype(np.uint16) * al // 255).astype(np.uint8), a[..., 3]])
        self.cache[text] = pm
        return pm

    def plan_dodge(self, faces_at):
        """faces_at(t) -> [(x, y, r)] screen faces; decide per caption whether it moves up"""
        cy = self.H * STYLE["centre_from_top"]
        half = STYLE["size"] * self.S * 0.75
        for c in self.chunks:
            fs = faces_at(c["start"] + 0.05) or []
            c["dodge"] = any(abs(y - cy) < half + r + self.H * 0.02 and -0.1 * self.W < x < 1.1 * self.W for x, y, r in fs)

    def at(self, t):
        for c in self.chunks:
            if c["start"] <= t < c["end"]:
                return c
        return None

    def draw(self, frame, t):
        if not self.enabled:
            return
        c = self.at(t)
        if c is None:
            return
        text = c["text"].lower() if self.lower else c["text"]
        spr = self.sprite(text)
        f = int(math.floor((t - c["start"]) * FPS + 1e-6))
        s = STYLE["pop"][min(max(f, 0), len(STYLE["pop"]) - 1)]
        cy = self.H * ((1 - STYLE["alt_from_bottom"]) if c.get("dodge") else STYLE["centre_from_top"])
        h, w = spr.shape[:2]
        M = np.array([[s, 0, self.W / 2 - w * s / 2], [0, s, cy - h * s / 2]], np.float64)
        x0, y0 = int(max(0, M[0, 2] - 2)), int(max(0, M[1, 2] - 2))
        x1, y1 = int(min(self.W, M[0, 2] + w * s + 2)), int(min(self.H, M[1, 2] + h * s + 2))
        M[:, 2] -= [x0, y0]
        src = cv2.warpAffine(spr, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        dst = frame[y0:y1, x0:x1]
        inv = cv2.subtract(255, src[..., 3])
        dst[:] = cv2.add(cv2.multiply(dst, cv2.merge([inv, inv, inv]), scale=1 / 255.0), src[..., :3])
