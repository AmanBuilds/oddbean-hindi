"""Pen: anti-aliased vector drawing on Pillow with one even ink outline.

Everything (characters, animals, props, signs, effects) is drawn with this pen, at the size it will have
on screen, so lines stay crisp at any distance. Coordinates are in design units; `scale` turns them into
output pixels. Outline widths are in INK units: 1.0 = the full ink width (settings.ink_px on screen).

    pen = Pen(w, h, scale=1.0, ink_px=8)
    pen.ellipse(100, 100, 40, 30, fill="#ffeecc")          # filled and outlined
    pen.shape(bez((0, 0), (40, -30), (80, 30), (120, 0)), fill=None, ink=0.6, closed=False)
    with pen.clip(rrect(10, 10, 200, 100, 20)):
        pen.grad(rrect(10, 10, 200, 100, 20), "#ffffff80", "#ffffff00", (0, 10), (0, 110))
    img = pen.image()   # PIL RGBA, straight alpha
"""
import math
from contextlib import contextmanager

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .core import INK, font_path, rgba

_FONT_CACHE = {}


def get_font(name, px):
    key = (name, int(px))
    f = _FONT_CACHE.get(key)
    if f is None:
        f = ImageFont.truetype(font_path(name), max(4, int(px)))
        _FONT_CACHE[key] = f
    return f


def _col(c, alpha=None):
    if c is None:
        return None
    if isinstance(c, str) and len(c.lstrip("#")) == 8:
        h = c.lstrip("#")
        r, g, b, a = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), int(h[6:8], 16)
        return (r, g, b, a if alpha is None else int(alpha))
    if isinstance(c, (tuple, list)) and len(c) == 4:
        return tuple(int(v) for v in c)
    return rgba(c, 255 if alpha is None else alpha)


# ---------------------------------------------------------------- path helpers (design units)
def ell(cx, cy, rx, ry, a0=0.0, a1=360.0, rot=0.0, n=None):
    if n is None:
        n = max(16, int(abs(a1 - a0) / 360 * 6 * math.sqrt(max(rx, ry, 1)) + 12))
    cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        x, y = math.cos(a) * rx, math.sin(a) * ry
        out.append((cx + x * cr - y * sr, cy + x * sr + y * cr))
    return out


def bez(p0, p1, p2, p3, n=None):
    if n is None:
        L = math.dist(p0, p1) + math.dist(p1, p2) + math.dist(p2, p3)
        n = max(6, int(L / 4) + 4)
    out = []
    for i in range(n + 1):
        t = i / n
        a, b, c, d = (1 - t) ** 3, 3 * (1 - t) ** 2 * t, 3 * (1 - t) * t * t, t ** 3
        out.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
    return out


def qbez(p0, p1, p2, n=None):
    return bez(p0, (p0[0] + 2 / 3 * (p1[0] - p0[0]), p0[1] + 2 / 3 * (p1[1] - p0[1])),
               (p2[0] + 2 / 3 * (p1[0] - p2[0]), p2[1] + 2 / 3 * (p1[1] - p2[1])), p2, n)


def rrect(x, y, w, h, r=0.0):
    r = max(0.0, min(r, w / 2, h / 2))
    if r <= 0:
        return [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    out = []
    for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        out += ell(cx, cy, r, r, a0, a0 + 90, n=8)
    return out


def star(cx, cy, r1, r2, n=5, rot=-90):
    out = []
    for i in range(2 * n):
        r = r1 if i % 2 == 0 else r2
        a = math.radians(rot + i * 180 / n)
        out.append((cx + math.cos(a) * r, cy + math.sin(a) * r))
    return out


def capsule(x0, y0, x1, y1, r):
    """rounded bar between two points"""
    a = math.degrees(math.atan2(y1 - y0, x1 - x0))
    return ell(x1, y1, r, r, a - 90, a + 90, n=10) + ell(x0, y0, r, r, a + 90, a + 270, n=10)


def trap(cx, y0, y1, s, b, r):
    """capsule-like trapezoid: shoulder half width s at y0, hem half width b at y1, corner radius r"""
    r = min(max(r, min(s, b) * 0.9), (y1 - y0) / 2)
    pts = [(cx - s + r, y0), (cx + s - r, y0)]
    pts += qbez((cx + s - r, y0), (cx + s, y0), (cx + s, y0 + r), 6)[1:]
    pts += [(cx + b, y1 - r)] + qbez((cx + b, y1 - r), (cx + b, y1), (cx + b - r, y1), 6)[1:]
    pts += [(cx - b + r, y1)] + qbez((cx - b + r, y1), (cx - b, y1), (cx - b, y1 - r), 6)[1:]
    pts += [(cx - s, y0 + r)] + qbez((cx - s, y0 + r), (cx - s, y0), (cx - s + r, y0), 6)[1:]
    return pts


def capsule(x0, y0, x1, y1, r):
    """rounded bar between two points"""
    a = math.degrees(math.atan2(y1 - y0, x1 - x0))
    return ell(x1, y1, r, r, a - 90, a + 90, n=10) + ell(x0, y0, r, r, a + 90, a + 270, n=10)


def trap(cx, y0, y1, s, b, r):
    """capsule-like trapezoid: shoulder half width s at y0, hem half width b at y1, corner radius r"""
    r = min(max(r, min(s, b) * 0.9), (y1 - y0) / 2)
    pts = []
    pts += qbez((cx - s + r, y0), (cx + s, y0), (cx + s, y0 + r), 6)[:1]
    pts += [(cx + s - r, y0)] + qbez((cx + s - r, y0), (cx + s, y0), (cx + s, y0 + r), 6)
    pts += [(cx + b, y1 - r)] + qbez((cx + b, y1 - r), (cx + b, y1), (cx + b - r, y1), 6)
    pts += [(cx - b + r, y1)] + qbez((cx - b + r, y1), (cx - b, y1), (cx - b, y1 - r), 6)
    pts += [(cx - s, y0 + r)] + qbez((cx - s, y0 + r), (cx - s, y0), (cx - s + r, y0), 6)
    return pts


# ---------------------------------------------------------------- the pen
class Pen:
    def __init__(self, w, h, scale=1.0, ink_px=8.0, ss=2, origin=(0.0, 0.0)):
        """w, h = output size in PIXELS. scale = pixels per design unit. origin = design point at pixel (0, 0)."""
        self.W, self.H = int(max(1, math.ceil(w))), int(max(1, math.ceil(h)))
        self.ss = ss
        self.k = scale * ss
        self.scale = scale
        self.ox, self.oy = origin
        self.ink_px = ink_px
        self.base = Image.new("RGBA", (self.W * ss, self.H * ss), (0, 0, 0, 0))
        self.layers = [self.base]
        self.d = ImageDraw.Draw(self.base, "RGBA")

    # coordinates
    def P(self, p):
        return ((p[0] - self.ox) * self.k, (p[1] - self.oy) * self.k)

    def Ps(self, pts):
        k, ox, oy = self.k, self.ox, self.oy
        return [((x - ox) * k, (y - oy) * k) for x, y in pts]

    def inkw(self, ink):
        """ink units -> canvas pixels (supersampled)"""
        return max(1.0, ink * self.ink_px * self.ss)

    # ---------------- primitives
    def _stroke(self, xy, width, color, closed):
        if len(xy) < 2 or width <= 0:
            return
        c = _col(color)
        w = int(round(width))
        if w < 1:
            return
        pts = list(xy) + ([xy[0], xy[1]] if closed and len(xy) > 2 else [])
        self.d.line(pts, fill=c, width=w, joint="curve")
        r = width / 2
        if not closed:
            for (x, y) in (xy[0], xy[-1]):
                self.d.ellipse((x - r, y - r, x + r, y + r), fill=c)

    def shape(self, pts, fill=None, ink=1.0, color=INK, closed=True, alpha=None):
        xy = self.Ps(pts)
        if fill is not None and closed and len(xy) >= 3:
            self.d.polygon(xy, fill=_col(fill, alpha))
        if ink:
            self._stroke(xy, self.inkw(ink), color, closed)

    def line(self, pts, w, color=INK):
        """coloured line, width in DESIGN units, round caps and joins"""
        self._stroke(self.Ps(pts), w * self.k, color, False)

    def ink_line(self, pts, ink=1.0, color=INK, closed=False):
        """line with an ink width (constant on screen)"""
        self._stroke(self.Ps(pts), self.inkw(ink), color, closed)

    def ellipse(self, cx, cy, rx, ry, fill=None, ink=1.0, rot=0.0, color=INK, alpha=None):
        self.shape(ell(cx, cy, rx, ry, rot=rot), fill, ink, color, True, alpha)

    def circle(self, cx, cy, r, fill=None, ink=1.0, color=INK, alpha=None):
        self.ellipse(cx, cy, r, r, fill, ink, 0, color, alpha)

    def rect(self, x, y, w, h, fill=None, ink=1.0, r=0.0, color=INK, alpha=None):
        self.shape(rrect(x, y, w, h, r), fill, ink, color, True, alpha)

    def dot(self, x, y, r, color=INK, alpha=None):
        X, Y = self.P((x, y))
        R = r * self.k
        self.d.ellipse((X - R, Y - R, X + R, Y + R), fill=_col(color, alpha))

    def fill(self, pts, color, alpha=None):
        self.shape(pts, color, 0, closed=True, alpha=alpha)

    def text(self, x, y, s, size, font="Nunito-Black", fill="#ffffff", anchor="mm", ink=0.0, color=INK,
             max_w=None, spacing=0):
        """size in design units (font px); ink = outline width in ink units (drawn outside the letters)."""
        px = size * self.k
        f = get_font(font, px)
        if max_w is not None:
            tw = self.d.textlength(s, font=f)
            if tw > max_w * self.k:
                px = px * max_w * self.k / tw
                f = get_font(font, px)
        X, Y = self.P((x, y))
        sw = int(round(self.inkw(ink))) if ink else 0
        self.d.text((X, Y), s, font=f, fill=_col(fill), anchor=anchor, stroke_width=sw, stroke_fill=_col(color) if sw else None)

    def text_width(self, s, size, font="Nunito-Black"):
        f = get_font(font, size * self.k)
        return self.d.textlength(s, font=f) / self.k

    # ---------------- gradients and clipping
    def _bbox(self, xy, pad=2):
        xs = [q[0] for q in xy]
        ys = [q[1] for q in xy]
        W, H = self.base.size
        x0, y0 = max(0, int(min(xs)) - pad), max(0, int(min(ys)) - pad)
        x1, y1 = min(W, int(max(xs)) + pad + 1), min(H, int(max(ys)) + pad + 1)
        return x0, y0, x1, y1

    def _mask_bbox(self, pts):
        xy = self.Ps(pts)
        x0, y0, x1, y1 = self._bbox(xy)
        if x1 <= x0 or y1 <= y0:
            return None, 0, 0
        m = Image.new("L", (x1 - x0, y1 - y0), 0)
        ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in xy], fill=255)
        return m, x0, y0

    def _mask(self, pts):
        m = Image.new("L", self.base.size, 0)
        ImageDraw.Draw(m).polygon(self.Ps(pts), fill=255)
        return m

    def grad(self, pts, c0, c1, p0, p1):
        """linear gradient fill inside pts, from colour c0 at p0 to c1 at p1 (colours may carry alpha #rrggbbaa)"""
        m, x0, y0 = self._mask_bbox(pts)
        if m is None:
            return
        A, B = self.P(p0), self.P(p1)
        dx, dy = B[0] - A[0], B[1] - A[1]
        L2 = dx * dx + dy * dy or 1.0
        h, w = m.size[1], m.size[0]
        yy, xx = np.mgrid[y0:y0 + h, x0:x0 + w].astype(np.float32)
        u = np.clip(((xx - A[0]) * dx + (yy - A[1]) * dy) / L2, 0, 1)[..., None]
        a, b = np.array(_col(c0), np.float32), np.array(_col(c1), np.float32)
        g = (a + (b - a) * u)
        g[..., 3] *= np.asarray(m, np.float32) / 255
        self.base.alpha_composite(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), "RGBA"), (x0, y0))

    def radial(self, cx, cy, r, c0, c1, pts=None):
        """radial gradient from c0 at the centre to c1 at radius r (optionally clipped to pts)"""
        X, Y = self.P((cx, cy))
        R = r * self.k
        x0, y0 = int(max(0, X - R)), int(max(0, Y - R))
        x1, y1 = int(min(self.base.size[0], X + R + 1)), int(min(self.base.size[1], Y + R + 1))
        if x1 <= x0 or y1 <= y0:
            return
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        u = np.clip(np.hypot(xx - X, yy - Y) / max(R, 1e-3), 0, 1)[..., None]
        a, b = np.array(_col(c0), np.float32), np.array(_col(c1), np.float32)
        g = a + (b - a) * u
        if pts is not None:
            g[..., 3] *= np.asarray(self._mask(pts).crop((x0, y0, x1, y1)), np.float32) / 255
        self.base.alpha_composite(Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), "RGBA"), (x0, y0))

    @contextmanager
    def clip(self, pts):
        """draw inside pts only (works on the bounding box of pts, so it stays cheap)"""
        xy = self.Ps(pts)
        x0, y0, x1, y1 = self._bbox(xy)
        old = (self.base, self.d, self.ox, self.oy)
        if x1 <= x0 or y1 <= y0:
            x0, y0, x1, y1 = 0, 0, 1, 1
        layer = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
        self.base, self.d = layer, ImageDraw.Draw(layer, "RGBA")
        self.ox, self.oy = self.ox + x0 / self.k, self.oy + y0 / self.k
        try:
            yield self
        finally:
            m = Image.new("L", layer.size, 0)
            ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in xy], fill=255)
            a = np.asarray(layer, np.uint8).copy()
            a[..., 3] = (a[..., 3].astype(np.uint16) * np.asarray(m, np.uint16) // 255).astype(np.uint8)
            self.base, self.d, self.ox, self.oy = old
            self.base.alpha_composite(Image.fromarray(a, "RGBA"), (x0, y0))

    def blur_layer(self, radius_units):
        """soft-blur everything drawn so far (for glows)"""
        self.base = self.base.filter(ImageFilter.GaussianBlur(radius_units * self.k))
        self.d = ImageDraw.Draw(self.base, "RGBA")

    def paste(self, img, x, y, w=None, h=None):
        """paste a PIL RGBA image at design point (x, y) top-left, optional design size"""
        X, Y = self.P((x, y))
        if w is not None:
            img = img.resize((max(1, int(w * self.k)), max(1, int(h * self.k))), Image.LANCZOS)
        elif self.ss > 1:   # an image given in output pixels covers ss x as many canvas pixels
            img = img.resize((img.size[0] * self.ss, img.size[1] * self.ss), Image.BILINEAR)
        self.base.alpha_composite(img.convert("RGBA"), (int(round(X)), int(round(Y))))

    # ---------------- result
    def image(self):
        img = self.base
        if self.ss > 1:
            img = img.reduce(self.ss)
        return img
