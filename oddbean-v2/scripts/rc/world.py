"""The toon 3D world: a real pinhole camera, textured planes (floors, walls, box faces, signs) drawn with exact
perspective homographies, and camera-facing cards (characters, animals, props, effects) drawn with the pen at
their on-screen size. Painter's order with plane-side tests, mipmapped textures, even ink outlines.

Units are metres, y is up, the ground is y = 0. Objects face +z unless rotated (ry in degrees).
"""
import math

import cv2
import numpy as np
from PIL import Image

from .core import INK, rgb

NEAR = 0.08
INK_RGB = rgb(INK)


# ---------------------------------------------------------------- vectors
def v3(a):
    return np.asarray(a, np.float64).reshape(3)


def norm(a):
    a = v3(a)
    n = np.linalg.norm(a)
    return a / n if n > 1e-12 else a


def rot_y(deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


# ---------------------------------------------------------------- camera
class Camera:
    def __init__(self, pos, look, fov=38.0, roll=0.0, W=1080, H=1920, shift=(0.0, 0.0)):
        self.pos, self.look, self.fov, self.roll = v3(pos), v3(look), float(fov), float(roll)
        self.W, self.H = W, H
        self.f = (H / 2) / math.tan(math.radians(self.fov) / 2)
        self.cx, self.cy = W / 2 + shift[0], H / 2 + shift[1]
        fwd = norm(self.look - self.pos)
        up = np.array([0.0, 1.0, 0.0])
        if abs(fwd @ up) > 0.985:          # straight down / up: use -z as the screen up
            up = np.array([0.0, 0.0, -1.0]) if fwd[1] < 0 else np.array([0.0, 0.0, 1.0])
        right = norm(np.cross(fwd, up))
        upv = np.cross(right, fwd)
        if self.roll:
            a = math.radians(self.roll)
            right, upv = right * math.cos(a) + upv * math.sin(a), -right * math.sin(a) + upv * math.cos(a)
        self.R = np.stack([right, upv, fwd])     # world -> camera rows
        self.K = np.array([[self.f, 0, self.cx], [0, -self.f, self.cy], [0, 0, 1.0]])
        self.fwd, self.right, self.up = fwd, right, upv

    def to_cam(self, P):
        P = np.asarray(P, np.float64)
        return (P - self.pos) @ self.R.T

    def project(self, P):
        """world points (N,3) -> screen (N,2), depth (N,)"""
        c = self.to_cam(np.atleast_2d(P))
        z = c[:, 2]
        zz = np.where(np.abs(z) < 1e-6, 1e-6, z)
        u = self.cx + self.f * c[:, 0] / zz
        v = self.cy - self.f * c[:, 1] / zz
        return np.stack([u, v], 1), z

    def depth(self, P):
        return float((v3(P) - self.pos) @ self.fwd)

    def px_per_m(self, depth):
        return self.f / max(depth, NEAR)

    def side(self, n, p0):
        """True if the camera is on the side of the plane (normal n through p0) the normal points to"""
        return float((self.pos - v3(p0)) @ v3(n)) > 0


# ---------------------------------------------------------------- textures
class Tex:
    """Premultiplied RGBA texture with lazy mipmaps. pad = transparent border (anti-aliased plane edges)."""
    PAD = 2

    def __init__(self, img, opaque=False, repeat=False):
        if isinstance(img, Image.Image):
            img = np.asarray(img.convert("RGBA"))
        a = np.ascontiguousarray(img, np.uint8)
        if a.shape[2] == 3:
            a = np.dstack([a, np.full(a.shape[:2], 255, np.uint8)])
        if opaque:
            a = a.copy()
            a[..., 3] = 255
        h, w = a.shape[:2]
        self.w, self.h = w, h
        self.repeat = repeat
        p = self.pad = 0 if repeat else self.PAD
        out = np.zeros((h + 2 * p, w + 2 * p, 4), np.uint8)
        al = a[..., 3:4].astype(np.uint16)
        out[p:p + h, p:p + w, :3] = (a[..., :3].astype(np.uint16) * al // 255).astype(np.uint8)
        out[p:p + h, p:p + w, 3] = a[..., 3]
        self.levels = [out]
        self.opaque = opaque

    def level(self, L):
        while len(self.levels) <= L:
            prev = self.levels[-1]
            if min(prev.shape[:2]) < 8:
                break
            self.levels.append(cv2.pyrDown(prev, borderType=cv2.BORDER_WRAP if self.repeat else cv2.BORDER_DEFAULT))
        return min(L, len(self.levels) - 1)


def tex_from_pen(pen_img, opaque=False):
    return Tex(pen_img, opaque)


# ---------------------------------------------------------------- blending
def blend_into(dst, src, mode="normal", opacity=1.0):
    """dst: uint8 HxWx3 (view), src: premultiplied uint8 HxWx4 of the same size."""
    if opacity < 0.999:
        src = cv2.multiply(src, (opacity, opacity, opacity, opacity))
    a = src[..., 3]
    if mode == "normal":
        inv = cv2.subtract(255, a)
        inv3 = cv2.merge([inv, inv, inv])
        dst[:] = cv2.add(cv2.multiply(dst, inv3, scale=1 / 255.0), src[..., :3])
    elif mode == "add":
        dst[:] = cv2.add(dst, src[..., :3])
    elif mode == "screen":
        s = src[..., :3]
        dst[:] = cv2.subtract(cv2.add(dst, s), cv2.multiply(dst, s, scale=1 / 255.0))
    elif mode == "multiply":
        # src rgb = the tint colour premultiplied: dst * (1 - a + rgb)
        inv = cv2.subtract(255, a)
        k = cv2.add(cv2.merge([inv, inv, inv]), src[..., :3])
        dst[:] = cv2.multiply(dst, k, scale=1 / 255.0)


def clip_poly_near(cpts, near=NEAR):
    """Sutherland-Hodgman clip of a camera-space polygon against z >= near"""
    out = []
    n = len(cpts)
    for i in range(n):
        a, b = cpts[i], cpts[(i + 1) % n]
        ina, inb = a[2] >= near, b[2] >= near
        if ina:
            out.append(a)
        if ina != inb:
            t = (near - a[2]) / (b[2] - a[2])
            out.append(a + (b - a) * t)
    return out


# ---------------------------------------------------------------- drawables
class Item:
    """Base: anything drawn in painter's order."""
    layer = 3           # 1 ground, 2 walls/ceilings, 3 objects
    name = ""
    shadow = False
    collide = None      # (x, z, half_w, half_d, ry) footprint for checks
    visible_fn = None

    def visible(self, t):
        return self.visible_fn(t) if self.visible_fn else True


class Quad(Item):
    """Textured parallelogram: corner P0, edge vectors U (along texture x) and V (along texture y, top->bottom)."""

    def __init__(self, P0, U, V, tex, *, layer=3, ink=None, ink_edges=(1, 1, 1, 1), shade=True, two_sided=True,
                 glow=0.0, blend="normal", opacity=1.0, subdiv=None, name="", normal=None, haze=True, repeat=(1, 1)):
        self.P0, self.U, self.V = v3(P0), v3(U), v3(V)
        self.tex = tex
        self.layer = layer
        self.ink = ink
        self.ink_edges = ink_edges
        self.shade = shade
        self.two_sided = two_sided
        self.glow = glow
        self.blend = blend
        self.opacity = opacity
        self.name = name
        self.haze = haze
        self.repeat = repeat
        n = np.cross(self.U, self.V) if normal is None else v3(normal)
        self.n = norm(-n) if normal is None else norm(n)   # U x V points into the face for a front-facing quad
        self.centre = self.P0 + self.U / 2 + self.V / 2
        self.corners = np.array([self.P0, self.P0 + self.U, self.P0 + self.U + self.V, self.P0 + self.V])
        if subdiv is None:
            L = max(np.linalg.norm(self.U), np.linalg.norm(self.V))
            subdiv = (1, 1) if L < 4 else (int(min(8, math.ceil(np.linalg.norm(self.U) / 2.5))), int(min(8, math.ceil(np.linalg.norm(self.V) / 2.5))))
        self.subdiv = subdiv
        self.decals = []        # quads drawn right after this one (posters on a wall, patches on a floor)

    def sort_point(self):
        return self.centre


def quad_from_rect(centre, w, h, ry=0.0, tex=None, axis="v", **kw):
    """axis 'v': upright rectangle facing +z (rotated by ry). axis 'h': flat on the ground, top edge toward -z."""
    c = v3(centre)
    R = rot_y(ry)
    if axis == "v":
        U = R @ np.array([w, 0, 0.0])
        V = R @ np.array([0, -h, 0.0])
        P0 = c - U / 2 - V / 2
        n = R @ np.array([0, 0, 1.0])
    else:
        U = R @ np.array([w, 0, 0.0])
        V = R @ np.array([0, 0, h])
        P0 = c - U / 2 - V / 2
        n = np.array([0, 1.0, 0])
    return Quad(P0, U, V, tex, normal=n, **kw)


class Box(Item):
    """Axis box rotated by ry around y. faces: dict side -> Tex (front back left right top bottom) or one Tex."""
    SIDES = ("front", "back", "left", "right", "top", "bottom")

    def __init__(self, x, y, z, w, h, d, faces, ry=0.0, ink=1.0, name="", shadow=True, collide=True, glow=0.0, haze=True):
        self.c = np.array([x, y + h / 2, z], np.float64)
        self.w, self.h, self.d, self.ry = w, h, d, ry
        self.name = name
        self.ink = ink
        self.shadow = shadow
        self.glow = glow
        self.haze = haze
        R = rot_y(ry)
        ex, ey, ez = R @ np.array([w / 2, 0, 0]), np.array([0, h / 2, 0]), R @ np.array([0, 0, d / 2])
        c = self.c
        if not isinstance(faces, dict):
            faces = {s: faces for s in self.SIDES}
        self.quads = []
        spec = {
            "front": (c + ez - ex + ey, 2 * ex, -2 * ey, ez),
            "back": (c - ez + ex + ey, -2 * ex, -2 * ey, -ez),
            "right": (c + ex + ez + ey, -2 * ez, -2 * ey, ex),
            "left": (c - ex - ez + ey, 2 * ez, -2 * ey, -ex),
            "top": (c + ey - ex - ez, 2 * ex, 2 * ez, ey),
            "bottom": (c - ey - ex + ez, 2 * ex, -2 * ez, -ey),
        }
        for s in self.SIDES:
            t = faces.get(s)
            if t is None:
                continue
            P0, U, V, n = spec[s]
            q = Quad(P0, U, V, t, normal=n, two_sided=False, ink=None, haze=haze)
            q.side = s
            self.quads.append(q)
        self.corners = np.array([c + sx * ex + sy * ey + sz * ez for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)])
        if collide:
            self.collide = (x, z, w / 2, d / 2, ry)

    def sort_point(self):
        return self.c


class Card(Item):
    """Camera-facing card. painter(scale_px_per_m, t) -> (PIL RGBA, foot_x_frac, foot_y_frac) or a static PIL image.
    pos = foot point (x, y, z); h = height of the card image in metres (whole image)."""

    def __init__(self, pos, h, painter, *, name="", shadow=True, glow=0.0, blend="normal", opacity=1.0,
                 anchor=(0.5, 1.0), lean_ok=True, collide=None, flip=False, haze=True, ink_ok=True):
        self.pos = v3(pos)
        self.h = h
        self.painter = painter
        self.name = name
        self.shadow = shadow
        self.glow = glow
        self.blend = blend
        self.opacity = opacity
        self.anchor = anchor
        self.flip = flip
        self.haze = haze
        self._cache = {}
        self.collide = collide
        self.dynamic = callable(painter) and not isinstance(painter, Image.Image)

    def sort_point(self):
        return self.pos

    def sprite(self, ppm, t):
        """cached sprite for a pixels-per-metre bucket (static painters only)"""
        if isinstance(self.painter, Image.Image):
            return self.painter, self.anchor
        b = 2 ** (round(math.log2(max(ppm, 1.0)) * 12) / 12)
        key = b
        if key not in self._cache:
            if len(self._cache) > 6:
                self._cache.pop(next(iter(self._cache)))
            self._cache[key] = self.painter(b, t)
        img = self._cache[key]
        return img, self.anchor


# ---------------------------------------------------------------- the world
class World:
    def __init__(self, W=1080, H=1920, ink_px=8.0):
        self.W, self.H = W, H
        self.S = H / 1920.0
        self.ink_px = ink_px
        self.planes = []        # big planes: ground (layer 1), walls / ceilings (layer 2)
        self.items = []         # boxes, quads, cards (layer 3)
        self.dynamic = []       # objects with frame(t) -> list of items (characters, animals, effects)
        self.colliders = []
        self.names = {}
        self.signs = []         # quads with text: mirrored-text check
        self.floor_decals = []  # light patches and pools on the floor
        self.warnings = []

    def add(self, obj, name=None, foreground=False):
        objs = obj if isinstance(obj, (list, tuple)) else [obj]
        for o in objs:
            if isinstance(o, Quad) and o.layer in (1, 2):
                self.planes.append(o)
            elif hasattr(o, "frame"):
                self.dynamic.append(o)
            else:
                self.items.append(o)
            if getattr(o, "collide", None):
                self.colliders.append({"name": name or getattr(o, "name", ""), "box": o.collide, "foreground": foreground})
            if name:
                o.name = name
                self.names[name] = o
        return obj

    def decal(self, parent, quad):
        parent.decals.append(quad)
        return quad
