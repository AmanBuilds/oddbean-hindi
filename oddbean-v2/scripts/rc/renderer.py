"""Draw one frame of the world: sky, ground and walls with exact perspective, cast shadows, objects in painter's
order (plane-side tests), haze with distance, soft depth blur on backgrounds, bloom on glowing things, and the
warm-highlight / cool-shadow grade. Pure function of (world, camera, light, t)."""
import math

import cv2
import numpy as np

from .core import INK, rgb
from .lights import card_factor, face_factor
from .world import NEAR, Box, Card, Quad, clip_poly_near, norm, v3, blend_into

INK_BGR = rgb(INK)


class Ctx:
    def __init__(self, W, H, light, cam, world, t, lens=None):
        self.W, self.H, self.L, self.cam, self.world, self.t = W, H, light, cam, world, t
        self.S = H / 1920.0
        self.ink = world.ink_px * self.S
        self.glow = np.zeros((H // 4 + 1, W // 4 + 1, 3), np.float32)
        self.lens = lens
        self.flushed = False
        self.faces = []          # screen positions of character faces (caption dodge)
        self.sun = norm(light["sun"]["dir"])
        self.haze_rgb = np.array(rgb(light.get("haze", "#000000")), np.float32)
        self.haze_k = float(light.get("haze_k", 0.0))
        self.cardf = card_factor(light)


# ---------------------------------------------------------------- sky
def draw_sky(frame, cam, L, t=0.0):
    H, W = frame.shape[:2]
    top, hor = np.array(rgb(L["sky"][0]), np.float32), np.array(rgb(L["sky"][1]), np.float32)
    # elevation of the view ray per pixel (linear in screen coords for the y component of the direction)
    h4, w4 = H // 8 + 1, W // 8 + 1
    ys, xs = np.mgrid[0:h4, 0:w4].astype(np.float32)
    u, v = xs * 8, ys * 8
    R = cam.R
    dx, dy = (u - cam.cx) / cam.f, (cam.cy - v) / cam.f
    dirx = R[0, 0] * dx + R[1, 0] * dy + R[2, 0]
    diry = R[0, 1] * dx + R[1, 1] * dy + R[2, 1]
    dirz = R[0, 2] * dx + R[1, 2] * dy + R[2, 2]
    el = diry / np.sqrt(dirx ** 2 + diry ** 2 + dirz ** 2)
    k = np.clip(el / 0.55, 0, 1) ** 0.75
    img = hor[None, None, :] * (1 - k[..., None]) + top[None, None, :] * k[..., None]
    below = el < 0
    img[below] = hor * 0.92
    if L.get("sun_disc") or L.get("moon"):
        s = norm(L["sun"]["dir"])
        dd = np.stack([dirx, diry, dirz], -1)
        dd /= np.linalg.norm(dd, axis=-1, keepdims=True)
        cosang = dd @ s
        glow = np.clip((cosang - 0.94) / 0.06, 0, 1) ** 2
        col = np.array(rgb(L["sun"]["color"]), np.float32)
        img = img * (1 - 0.45 * glow[..., None]) + col * 0.45 * glow[..., None]
    out = cv2.resize(img.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    frame[:] = np.clip(out, 0, 255).astype(np.uint8)
    if L.get("stars"):
        rng = np.random.default_rng(7)
        pts = rng.uniform(0, 1, (220, 3)) * 2 - 1
        pts[:, 1] = np.abs(pts[:, 1]) * 0.9 + 0.1
        pts = pts / np.linalg.norm(pts, axis=1, keepdims=True)
        P = cam.pos + pts * 500
        scr, z = cam.project(P)
        for (x, y), zz, i in zip(scr, z, range(len(z))):
            if zz > 0 and 0 <= x < W and 0 <= y < H and frame[int(y), int(x)].mean() < 140:
                r = max(1, int(cam.H / 960 * (1 + (i % 3 == 0))))
                tw = 0.6 + 0.4 * math.sin(t * 3 + i)
                cv2.circle(frame, (int(x), int(y)), r, (int(255 * tw), int(250 * tw), int(225 * tw)), -1, cv2.LINE_AA)
    if L.get("moon"):
        s = norm(L["sun"]["dir"])
        scr, z = cam.project(cam.pos + s * 400)
        if z[0] > 0:
            x, y = scr[0]
            r = int(55 * cam.H / 1920)
            if -r < x < W + r and -r < y < H + r:
                cv2.circle(frame, (int(x), int(y)), int(r * 2.2), (70, 90, 150), -1, cv2.LINE_AA)
                cv2.circle(frame, (int(x), int(y)), r, (250, 246, 225), -1, cv2.LINE_AA)
                cv2.circle(frame, (int(x), int(y)), r, INK_BGR, max(2, int(4 * cam.H / 1920)), cv2.LINE_AA)


# ---------------------------------------------------------------- planes
def _homography(cam, q, tex, L):
    """texture pixel (level L) -> screen"""
    p = tex.pad
    s = 2.0 ** L
    ru, rv = q.repeat
    A = np.stack([cam.R @ q.U / (tex.w * ru), cam.R @ q.V / (tex.h * rv), cam.R @ (q.P0 - cam.pos)], 1)
    Hm = cam.K @ A
    T = np.array([[s, 0, -p], [0, s, -p], [0, 0, 1.0]])
    return Hm @ T


def _poly_screen(cam, P):
    c = cam.to_cam(P)
    if (c[:, 2] < NEAR).all():
        return None, False
    clipped = (c[:, 2] < NEAR).any()
    if clipped:
        c = np.array(clip_poly_near(list(c)))
        if len(c) < 3:
            return None, False
    z = c[:, 2]
    u = cam.cx + cam.f * c[:, 0] / z
    v = cam.cy - cam.f * c[:, 1] / z
    return np.stack([u, v], 1), clipped


def _shade_haze(roi_src, factor, haze, haze_rgb):
    """apply light factor (3,) and haze amount to a premultiplied RGBA ROI in place"""
    if factor is not None:
        f = (float(factor[0]), float(factor[1]), float(factor[2]), 1.0)
        roi_src[:] = cv2.multiply(roi_src, f)
    if haze > 0.004:
        a = roi_src[..., 3:4].astype(np.float32) / 255.0
        rgbv = roi_src[..., :3].astype(np.float32)
        roi_src[..., :3] = np.clip(rgbv * (1 - haze) + haze_rgb[None, None, :] * a * haze, 0, 255).astype(np.uint8)


def draw_quad(frame, ctx, q, factor=None, opacity=None, ink=True):
    cam = ctx.cam
    tex = q.tex
    if tex is None:
        return False
    if not q.two_sided and not cam.side(q.n, q.P0):
        return False
    poly, clipped = _poly_screen(cam, q.corners)
    if poly is None:
        return False
    H, W = frame.shape[:2]
    x0, y0 = np.floor(poly.min(0)).astype(int) - 2
    x1, y1 = np.ceil(poly.max(0)).astype(int) + 2
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0:
        return False
    if factor is None and q.shade:
        factor = face_factor(ctx.L, q.n if cam.side(q.n, q.P0) else -q.n)
    haze = 0.0
    if q.haze and ctx.haze_k > 0:
        d = max(0.0, np.linalg.norm(q.centre - cam.pos))
        haze = 1 - math.exp(-ctx.haze_k * d)
    nu, nv = q.subdiv
    cells = [(i, j) for i in range(nu) for j in range(nv)]
    drawn = False
    for (i, j) in cells:
        if nu * nv > 1:
            Pc = np.array([q.P0 + q.U * (i / nu) + q.V * (j / nv), q.P0 + q.U * ((i + 1) / nu) + q.V * (j / nv),
                           q.P0 + q.U * ((i + 1) / nu) + q.V * ((j + 1) / nv), q.P0 + q.U * (i / nu) + q.V * ((j + 1) / nv)])
            cpoly, cclip = _poly_screen(cam, Pc)
            if cpoly is None:
                continue
            cx0, cy0 = np.floor(cpoly.min(0)).astype(int) - 2
            cx1, cy1 = np.ceil(cpoly.max(0)).astype(int) + 2
            cx0, cy0, cx1, cy1 = max(x0, cx0), max(y0, cy0), min(x1, cx1), min(y1, cy1)
            if cx1 <= cx0 or cy1 <= cy0:
                continue
            area_s = max(1.0, abs(_area(cpoly)))
            area_t = tex.w * tex.h * q.repeat[0] * q.repeat[1] / (nu * nv)
        else:
            cpoly, cclip = poly, clipped
            cx0, cy0, cx1, cy1 = x0, y0, x1, y1
            area_s = max(1.0, abs(_area(poly)))
            area_t = tex.w * tex.h * q.repeat[0] * q.repeat[1]
        ratio = math.sqrt(area_t / area_s)
        L = 0 if ratio < 1.6 else int(math.floor(math.log2(ratio / 1.15)))
        L = tex.level(max(0, L))
        Hm = _homography(cam, q, tex, L)
        M = np.array([[1, 0, -cx0], [0, 1, -cy0], [0, 0, 1.0]]) @ Hm
        rw, rh = cx1 - cx0, cy1 - cy0
        if tex.repeat:
            src = cv2.warpPerspective(tex.levels[L], M, (rw, rh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        else:
            src = cv2.warpPerspective(tex.levels[L], M, (rw, rh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
        if nu * nv > 1 or cclip or tex.repeat:
            m = np.zeros((rh, rw), np.uint8)
            cv2.fillPoly(m, [np.round((cpoly - [cx0, cy0]) * 16).astype(np.int32)], 255, lineType=cv2.LINE_8, shift=4)
            if nu * nv > 1 and not tex.repeat:
                m = cv2.dilate(m, np.ones((3, 3), np.uint8))
            src = cv2.bitwise_and(src, cv2.merge([m, m, m, m]))
        _shade_haze(src, factor, haze, ctx.haze_rgb)
        blend_into(frame[cy0:cy1, cx0:cx1], src, q.blend, q.opacity if opacity is None else opacity)
        if q.glow > 0:
            _add_glow(ctx, src, cx0, cy0, q.glow)
        drawn = True
    if drawn and ink and q.ink:
        edges = [(0, 1), (1, 2), (2, 3), (3, 0)]
        for k, (a, b) in enumerate(edges):
            if q.ink_edges[k]:
                ink_segment(frame, ctx, q.corners[a], q.corners[b], q.ink)
    return drawn


def _area(p):
    x, y = p[:, 0], p[:, 1]
    return 0.5 * (np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def ink_segment(frame, ctx, A, B, ink=1.0, color=INK_BGR):
    cam = ctx.cam
    c = cam.to_cam(np.array([A, B]))
    if (c[:, 2] < NEAR).all():
        return
    if (c[:, 2] < NEAR).any():
        a, b = c
        t = (NEAR - a[2]) / (b[2] - a[2])
        p = a + (b - a) * t
        c = np.array([p, b]) if a[2] < NEAR else np.array([a, p])
    u = cam.cx + cam.f * c[:, 0] / c[:, 2]
    v = cam.cy - cam.f * c[:, 1] / c[:, 2]
    th = max(1, int(round(ctx.ink * ink)))
    pts = np.round(np.stack([u, v], 1) * 8).astype(np.int64)
    if np.abs(pts).max() > 2 ** 28:
        return
    cv2.line(frame, tuple(int(x) for x in pts[0]), tuple(int(x) for x in pts[1]), color, th, cv2.LINE_AA, shift=3)


def _add_glow(ctx, src_pm, x0, y0, strength, color=None):
    """accumulate a glowing ROI into the quarter-res bloom buffer"""
    h, w = src_pm.shape[:2]
    if w < 4 or h < 4:
        return
    sw, sh = max(1, w // 4), max(1, h // 4)
    small = cv2.resize(src_pm[..., :3], (sw, sh), interpolation=cv2.INTER_AREA).astype(np.float32)
    if color is not None:
        a = cv2.resize(src_pm[..., 3], (sw, sh), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None]
        small = a * (np.array(color, np.float32)[None, None, :] / 255.0) * 0.6 + small * 0.4
    gy, gx = y0 // 4, x0 // 4
    G = ctx.glow
    ey, ex = min(G.shape[0], gy + sh), min(G.shape[1], gx + sw)
    if ey <= gy or ex <= gx:
        return
    G[gy:ey, gx:ex] += small[:ey - gy, :ex - gx] * strength


# ---------------------------------------------------------------- boxes
def draw_box(frame, ctx, b):
    cam = ctx.cam
    vis = [q for q in b.quads if cam.side(q.n, q.P0)]
    if not vis:
        return
    # far faces first (they cannot overlap for a convex box, but this keeps ink consistent)
    vis.sort(key=lambda q: -cam.depth(q.centre))
    drawn = False
    for q in vis:
        drawn |= draw_quad(frame, ctx, q, ink=False)
    if drawn and b.ink:
        seen = set()
        for q in vis:
            C = q.corners
            for a, c in ((0, 1), (1, 2), (2, 3), (3, 0)):
                key = tuple(sorted([tuple(np.round(C[a], 4)), tuple(np.round(C[c], 4))]))
                if key in seen:
                    continue
                seen.add(key)
                ink_segment(frame, ctx, C[a], C[c], b.ink)


# ---------------------------------------------------------------- cards
def card_geometry(ctx, pos, h_m, img_w, img_h, anchor=(0.5, 1.0)):
    """affine map sprite px -> screen for a camera-facing card standing at pos (foot)"""
    cam = ctx.cam
    P = v3(pos)
    d = cam.depth(P + np.array([0, h_m * 0.5, 0]))
    if d < NEAR * 2:
        return None
    ppm = cam.f / d
    scr, z = cam.project(np.array([P, P + np.array([0, h_m, 0])]))
    if (z < NEAR).any():
        return None
    foot, head = scr[0], scr[1]
    vec = head - foot
    L = np.linalg.norm(vec)
    sph = h_m * ppm
    if L < 0.55 * sph:
        upv = np.array([math.sin(math.radians(cam.roll)), -math.cos(math.radians(cam.roll))]) if L < 1e-3 else vec / L
        vec = upv * 0.55 * sph
        L = 0.55 * sph
    up = vec / L
    rightv = np.array([-up[1], up[0]])
    sy = L / img_h            # screen px per sprite px along the card's height
    sx = sph / img_h          # and across it (no squash sideways)
    ax, ay = anchor[0] * img_w, anchor[1] * img_h
    # sprite (x, y) -> foot + rightv*(x-ax)*sx + up*(ay-y)*sy
    M = np.array([[rightv[0] * sx, -up[0] * sy, foot[0] - rightv[0] * sx * ax + up[0] * sy * ay],
                  [rightv[1] * sx, -up[1] * sy, foot[1] - rightv[1] * sx * ax + up[1] * sy * ay]])
    return M, ppm, d


def draw_sprite(frame, ctx, img_pm, M, blend="normal", opacity=1.0, factor=None, haze=0.0, glow=0.0, glow_color=None):
    H, W = frame.shape[:2]
    h, w = img_pm.shape[:2]
    corners = np.array([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]], np.float64) @ M.T
    x0, y0 = np.floor(corners.min(0)).astype(int) - 1
    x1, y1 = np.ceil(corners.max(0)).astype(int) + 1
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0:
        return None
    M2 = M.copy()
    M2[:, 2] -= [x0, y0]
    a = abs(M[0, 0] * M[1, 1] - M[0, 1] * M[1, 0])
    src_img = img_pm
    if a < 0.45:   # strong minification: pre-shrink to avoid aliasing
        k = math.sqrt(a)
        src_img = cv2.resize(img_pm, (max(1, int(w * k * 1.6)), max(1, int(h * k * 1.6))), interpolation=cv2.INTER_AREA)
        sxk, syk = w / src_img.shape[1], h / src_img.shape[0]
        M2 = M2 @ np.array([[sxk, 0, 0], [0, syk, 0], [0, 0, 1.0]])
    src = cv2.warpAffine(src_img, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    _shade_haze(src, factor, haze, ctx.haze_rgb)
    blend_into(frame[y0:y1, x0:x1], src, blend, opacity)
    if glow > 0:
        _add_glow(ctx, src, x0, y0, glow, glow_color)
    return (x0, y0, x1, y1)


def _on_screen(M, w, h, W, H, margin=0.05):
    c = np.array([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]], np.float64) @ M.T
    return not (c[:, 0].max() < -W * margin or c[:, 0].min() > W * (1 + margin) or c[:, 1].max() < -H * margin or c[:, 1].min() > H * (1 + margin))


def premul(pil_img):
    a = np.asarray(pil_img.convert("RGBA") if pil_img.mode != "RGBA" else pil_img, np.uint8)
    al = a[..., 3]
    rgbp = cv2.multiply(a[..., :3], cv2.merge([al, al, al]), scale=1 / 255.0)
    return np.ascontiguousarray(np.dstack([rgbp, al]))


class SpriteCache:
    """premultiplied sprites by key (LRU)"""

    def __init__(self, n=160):
        self.n, self.d = n, {}

    def get(self, key, make):
        v = self.d.get(key)
        if v is None:
            v = make()
            if len(self.d) >= self.n:
                self.d.pop(next(iter(self.d)))
            self.d[key] = v
        else:
            self.d[key] = self.d.pop(key)
        return v


SPRITES = SpriteCache()


def card_sprite(ctx, c, t):
    """(premultiplied sprite, affine M, depth) for a static card, or None when it is not in view"""
    cam = ctx.cam
    d = cam.depth(c.pos + np.array([0, c.h * 0.5, 0]))
    if d < NEAR * 2:
        return None
    ppm = cam.f / d
    asp = getattr(c, "w", c.h) / max(c.h, 1e-6)
    g0 = card_geometry(ctx, c.pos, c.h, 1000 * asp, 1000, c.anchor)
    if g0 is None or not _on_screen(g0[0], 1000 * asp, 1000, ctx.W, ctx.H, 0.25):
        return None
    ppm = min(ppm, 2.6 * ctx.H / max(c.h, 1e-3), 4096 / max(c.h * asp, c.h, 1e-3))
    b = 2 ** (round(math.log2(max(ppm, 2.0)) * 12) / 12)
    key = (id(c), b, round(t * 30) if getattr(c, 'anim', False) else 0)

    def make():
        img = c.painter if not callable(c.painter) else c.painter(b, t)
        if isinstance(img, tuple):
            img = img[0]
        return premul(img)
    spr = SPRITES.get(key, make)
    if c.flip:
        spr = spr[:, ::-1].copy()
    g = card_geometry(ctx, c.pos, c.h, spr.shape[1], spr.shape[0], c.anchor)
    if g is None:
        return None
    return spr, g[0], g[2]


def draw_card(frame, ctx, c, t):
    r = card_sprite(ctx, c, t)
    if r is None:
        return None
    spr, M, d = r
    if not _on_screen(M, spr.shape[1], spr.shape[0], ctx.W, ctx.H):
        return None
    haze = (1 - math.exp(-ctx.haze_k * d)) if (c.haze and ctx.haze_k > 0) else 0.0
    return draw_sprite(frame, ctx, spr, M, c.blend, c.opacity, ctx.cardf if getattr(c, "lit", True) else None, haze,
                       c.glow, getattr(c, "glow_color", None) and rgb(c.glow_color))


# ---------------------------------------------------------------- shadows
def shadow_strength(ctx):
    return float(ctx.L.get("shadow", 0.35))


def draw_contact_shadow(frame, ctx, pos, radius, strength=0.5):
    cam = ctx.cam
    P = v3(pos)
    if P[1] > 0.6:
        return
    n = 24
    pts = np.array([[P[0] + math.cos(a) * radius, 0.003, P[2] + math.sin(a) * radius * 0.8] for a in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    scr, z = cam.project(pts)
    if (z < NEAR).any():
        return
    _soft_poly(frame, ctx, scr, strength * (1 - min(1, P[1] / 0.6)), blur=0.35)


def _soft_poly(frame, ctx, scr, strength, blur=0.25, col=None):
    H, W = frame.shape[:2]
    x0, y0 = np.floor(scr.min(0)).astype(int)
    x1, y1 = np.ceil(scr.max(0)).astype(int)
    size = max(x1 - x0, y1 - y0, 2)
    m = int(size * blur) + 3
    x0, y0, x1, y1 = x0 - m, y0 - m, x1 + m, y1 + m
    cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if cx1 <= cx0 or cy1 <= cy0:
        return
    k = 4 if size > 240 else 2 if size > 60 else 1
    hh, ww = (y1 - y0) // k + 1, (x1 - x0) // k + 1
    if hh * ww > 4_000_000:
        return
    mask = np.zeros((hh, ww), np.uint8)
    cv2.fillPoly(mask, [np.round((scr - [x0, y0]) / k * 16).astype(np.int32)], 255, cv2.LINE_AA, shift=4)
    sig = max(0.8, size * blur / 3 / k)
    mask = cv2.GaussianBlur(mask, (0, 0), sig)
    if k > 1:
        mask = cv2.resize(mask, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
    mask = mask[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
    _apply_shadow(frame[cy0:cy1, cx0:cx1], mask, strength, ctx, col)


def _apply_shadow(dst, mask, strength, ctx, col=None):
    col = np.array(rgb(col or ctx.L.get("shadow_col", "#40306a")), np.float32) / 255.0
    # multiply toward the cool shadow colour: dst * (1 - a + a * col), in 8-bit
    a = cv2.multiply(mask, (float(strength),)) if strength != 1 else mask
    k = [cv2.subtract(255, cv2.multiply(a, (float(1 - col[i]),))) for i in range(3)]
    dst[:] = cv2.multiply(dst, cv2.merge(k), scale=1 / 255.0)


def draw_card_shadow(frame, ctx, pos, h_m, sprite_pm, width_m, anchor=(0.5, 1.0), strength=None):
    """the card's silhouette laid on the ground away from the sun (soft)"""
    cam = ctx.cam
    s = ctx.sun
    if s[1] < 0.15:
        return
    P = v3(pos)
    if P[1] > 2.5:
        return
    right = cam.right.copy()
    right[1] = 0
    right = norm(right)
    hgt = sprite_pm.shape[0]
    wid = sprite_pm.shape[1]
    # ground length of the shadow, capped so low suns do not throw endless shadows
    horiz = np.array([s[0], 0, s[2]])
    k = min(1.6, 1.0 / max(s[1], 0.3) * math.hypot(s[0], s[2]))
    shift = -norm(horiz) * k * h_m if np.linalg.norm(horiz) > 1e-6 else np.zeros(3)
    ax = anchor[0] * wid
    base = np.array([P[0], 0.004, P[2]])
    FL = base - right * (ax / hgt * h_m)
    FR = base + right * ((wid - ax) / hgt * h_m)
    TL, TR = FL + shift, FR + shift
    scr, z = cam.project(np.array([TL, TR, FR, FL]))
    if (z < NEAR).any():
        return
    src = np.float32([[0, 0], [wid, 0], [wid, hgt * anchor[1]], [0, hgt * anchor[1]]])
    Mh = cv2.getPerspectiveTransform(src, scr.astype(np.float32))
    H, W = frame.shape[:2]
    x0, y0 = np.floor(scr.min(0)).astype(int) - 8
    x1, y1 = np.ceil(scr.max(0)).astype(int) + 8
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0 or (x1 - x0) * (y1 - y0) > 3_000_000:
        return
    alpha = sprite_pm[..., 3]
    small = cv2.resize(alpha, (max(2, wid // 3), max(2, hgt // 3)), interpolation=cv2.INTER_AREA)
    Ms = Mh @ np.diag([3.0 * wid / (small.shape[1] * 3), 3.0 * hgt / (small.shape[0] * 3), 1.0]) if False else Mh @ np.diag([wid / small.shape[1], hgt / small.shape[0], 1.0])
    q = 3   # the shadow is soft: build it at a third of the resolution
    rw, rh = max(2, (x1 - x0) // q + 1), max(2, (y1 - y0) // q + 1)
    M2 = np.array([[1 / q, 0, -x0 / q], [0, 1 / q, -y0 / q], [0, 0, 1.0]]) @ Ms
    m = cv2.warpPerspective(small, M2, (rw, rh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    m = cv2.GaussianBlur(m, (0, 0), max(0.6, 0.012 * (x1 - x0 + y1 - y0) / q))
    m = cv2.resize(m, (x1 - x0, y1 - y0), interpolation=cv2.INTER_LINEAR)
    _apply_shadow(frame[y0:y1, x0:x1], m, (strength if strength is not None else shadow_strength(ctx)) * 0.85, ctx)


def draw_box_shadow(frame, ctx, b):
    s = ctx.sun
    if s[1] < 0.15:
        return
    k = min(1.6, 1.0 / max(s[1], 0.3) * math.hypot(s[0], s[2]))
    horiz = np.array([s[0], 0, s[2]])
    shift = -norm(horiz) * k if np.linalg.norm(horiz) > 1e-6 else np.zeros(3)
    pts = []
    for C in b.corners:
        g = np.array([C[0], 0.004, C[2]]) + shift * C[1]
        pts.append(g)
        pts.append(np.array([C[0], 0.004, C[2]]))
    pts = np.array(pts)
    hull = cv2.convexHull(pts[:, [0, 2]].astype(np.float32))[:, 0, :]
    P = np.array([[x, 0.004, z] for x, z in hull])
    scr, z = ctx.cam.project(P)
    if (z < NEAR).any():
        return
    _soft_poly(frame, ctx, scr, shadow_strength(ctx) * 0.8, blur=0.06)


# ---------------------------------------------------------------- haze on the ground, depth blur, bloom, grade
def ground_haze(frame, ctx):
    if ctx.haze_k <= 0:
        return
    cam = ctx.cam
    H, W = frame.shape[:2]
    h8, w8 = H // 8 + 1, W // 8 + 1
    ys, xs = np.mgrid[0:h8, 0:w8].astype(np.float32)
    dx, dy = (xs * 8 - cam.cx) / cam.f, (cam.cy - ys * 8) / cam.f
    R = cam.R
    vx = R[0, 0] * dx + R[1, 0] * dy + R[2, 0]
    vy = R[0, 1] * dx + R[1, 1] * dy + R[2, 1]
    vz = R[0, 2] * dx + R[1, 2] * dy + R[2, 2]
    n = np.sqrt(vx ** 2 + vy ** 2 + vz ** 2)
    vy = vy / n
    hc = max(0.05, cam.pos[1])
    dist = np.where(vy < -1e-3, hc / np.maximum(-vy, 1e-3), 400.0)
    h = 1 - np.exp(-ctx.haze_k * np.minimum(dist, 400))
    hm = cv2.resize(h.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
    frame[:] = np.clip(frame.astype(np.float32) * (1 - hm) + ctx.haze_rgb[None, None, :] * hm, 0, 255).astype(np.uint8)


def background_blur(frame, ctx):
    """soft depth blur on everything drawn so far (backgrounds); ground rows near the focus stay sharp"""
    if not ctx.lens or ctx.lens.get("px", 0) <= 0:
        return
    px = ctx.lens["px"] * ctx.S
    H, W = frame.shape[:2]
    k = 4
    small = cv2.resize(frame, (W // k, H // k), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), max(0.6, px / k / 2))
    blur = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    fd = ctx.lens.get("dist", 5.0)
    cam = ctx.cam
    # per-row weight from the ground depth at that row (sharp near the focus distance)
    ys = np.arange(0, H, 8, dtype=np.float32)
    dy = (cam.cy - ys) / cam.f
    R = cam.R
    vy = R[1, 1] * dy + R[2, 1]
    vz = R[1, 2] * dy + R[2, 2]
    vx = R[1, 0] * dy + R[2, 0]
    nn = np.sqrt(vx ** 2 + vy ** 2 + vz ** 2)
    vy = vy / nn
    hc = max(0.05, cam.pos[1])
    dist = np.where(vy < -1e-3, hc / np.maximum(-vy, 1e-3) * (vz / nn), 1e3)
    coc = np.clip(np.abs(1.0 / np.maximum(dist, 0.1) - 1.0 / fd) * fd * 1.6, 0, 1)
    w = cv2.resize(coc[:, None].astype(np.float32), (1, H), interpolation=cv2.INTER_LINEAR)
    w = np.repeat(w, W, axis=1)[..., None]
    frame[:] = np.clip(frame.astype(np.float32) * (1 - w) + blur.astype(np.float32) * w, 0, 255).astype(np.uint8)


def apply_bloom(frame, ctx):
    G = ctx.glow
    if G.max() <= 1.0:
        return
    s = float(ctx.L.get("bloom", 0.7))
    H, W = frame.shape[:2]
    g1 = cv2.GaussianBlur(G, (0, 0), 2.5 * ctx.S + 1)
    small = cv2.resize(G, (G.shape[1] // 4 + 1, G.shape[0] // 4 + 1), interpolation=cv2.INTER_AREA)
    g2 = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3.0 * ctx.S + .6), (G.shape[1], G.shape[0]), interpolation=cv2.INTER_LINEAR)
    g = np.clip((g1 * 0.6 + g2 * 0.8) * s, 0, 255).astype(np.uint8)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)
    # screen blend so highlights do not clip harshly
    frame[:] = cv2.subtract(cv2.add(frame, g), cv2.multiply(frame, g, scale=1 / 255.0))


_LUTS = {}
_VIG = {}


def grade(frame, L):
    gd = L.get("grade", {})
    key = (gd.get("warm", 0.07), gd.get("cool", 0.07), gd.get("contrast", 0.08))
    lut = _LUTS.get(key)
    if lut is None:
        warm, cool, con = key
        x = np.arange(256, dtype=np.float32) / 255
        s = x + con * (x - 0.5) * (1 - np.abs(2 * x - 1))          # gentle S-curve
        hi = np.clip((x - 0.5) * 2, 0, 1) ** 1.3                  # highlights weight
        lo = np.clip((0.5 - x) * 2, 0, 1) ** 1.1                  # shadows weight
        r = s + warm * 0.10 * hi - cool * 0.05 * lo
        g = s + warm * 0.04 * hi - cool * 0.01 * lo
        b = s - warm * 0.08 * hi + cool * 0.14 * lo
        lut = [np.clip(c * 255, 0, 255).astype(np.uint8) for c in (r, g, b)]
        _LUTS[key] = lut
    ch = cv2.split(frame)
    frame[:] = cv2.merge([cv2.LUT(ch[i], lut[i]) for i in range(3)])
    sat = float(gd.get('saturation', 1.38))
    if abs(sat - 1.0) > 0.01:     # colour richness: blend with the grey version of the frame
        grey = cv2.cvtColor(cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
        frame[:] = cv2.addWeighted(frame, sat, grey, 1.0 - sat, 0)
    H, W = frame.shape[:2]
    v = _VIG.get((W, H))
    if v is None:
        ys, xs = np.mgrid[0:H // 8 + 1, 0:W // 8 + 1].astype(np.float32)
        rx, ry = (xs * 8 / W - 0.5) * 2, (ys * 8 / H - 0.5) * 2
        r2 = rx ** 2 * 0.8 + ry ** 2 * 0.55
        m = 1 - 0.13 * np.clip(r2 - 0.25, 0, 1.5)
        v = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)
        v = np.clip(v * 255, 0, 255).astype(np.uint8)
        v = cv2.merge([v, v, v])
        _VIG[(W, H)] = v
    frame[:] = cv2.multiply(frame, v, scale=1 / 255.0)
