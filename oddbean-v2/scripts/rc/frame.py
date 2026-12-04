"""Assemble one frame: sky -> ground planes + floor decals -> haze on the ground -> cast shadows -> walls with
the objects behind them -> background blur -> near objects -> bloom -> grade."""
import math

import numpy as np

from .renderer import (Ctx, apply_bloom, background_blur, card_sprite, draw_box, draw_box_shadow, draw_card, draw_card_shadow,
                       draw_contact_shadow, draw_quad, draw_sky, draw_sprite, grade, ground_haze)
from .world import NEAR, Box, Card, Quad, v3


class Prepared:
    """a dynamic item ready to draw: sprite (premultiplied), affine M, depth, flags"""

    def __init__(self, pos, depth, draw, shadow=None, name="", face=None):
        self.pos, self.depth, self.draw, self.shadow, self.name, self.face = pos, depth, draw, shadow, name, face


def _behind(cam, plane, p):
    """True if point p is on the other side of the plane than the camera"""
    sc = float((cam.pos - plane.P0) @ plane.n)
    sp = float((v3(p) - plane.P0) @ plane.n)
    return sc * sp < 0 and abs(sp) > 0.02


def _in_view(cam, P, margin=0.3):
    scr, z = cam.project(np.atleast_2d(P))
    if (z < NEAR).all():
        return False
    ok = z > NEAR
    s = scr[ok]
    W, H = cam.W, cam.H
    return not (s[:, 0].max() < -W * margin or s[:, 0].min() > W * (1 + margin) or s[:, 1].max() < -H * margin or s[:, 1].min() > H * (1 + margin))


def render_frame(world, cam, L, t, lens=None, frame=None):
    W, H = cam.W, cam.H
    ctx = Ctx(W, H, L, cam, world, t, lens)
    if frame is None:
        frame = np.empty((H, W, 3), np.uint8)
    draw_sky(frame, cam, L, t)

    # ---- ground planes (largest first), their decals, the floor decals
    grounds = [p for p in world.planes if p.layer == 1 and p.visible(t)]
    grounds.sort(key=lambda p: (-np.linalg.norm(np.cross(p.U, p.V)), -cam.depth(p.centre)))
    for g in grounds:
        if _in_view(cam, g.corners, 2.0):
            draw_quad(frame, ctx, g)
            for dcl in g.decals:
                draw_quad(frame, ctx, dcl)
    for dcl in getattr(world, "floor_decals", []):
        if dcl.visible(t):
            draw_quad(frame, ctx, dcl)
    ground_haze(frame, ctx)

    # ---- collect objects
    statics = [i for i in world.items if i.visible(t)]
    prepared = []
    for dyn in world.dynamic:
        prepared += dyn.frame(t, ctx) or []
    # visible check + depth for statics
    entries = []
    for it in statics:
        sp = it.sort_point()
        d = cam.depth(sp)
        if isinstance(it, Box):
            if not _in_view(cam, it.corners, 0.2):
                continue
        elif isinstance(it, Quad):
            if not _in_view(cam, it.corners, 0.2):
                continue
            if getattr(it, "is_fx", False):
                d = d - 0.01
        elif isinstance(it, Card):
            if d < NEAR * 2 or d > 400:
                continue
        entries.append((d, it))
    for p in prepared:
        if p.depth > NEAR * 2:
            entries.append((p.depth, p))

    # ---- cast shadows on the ground (before walls, so walls cover any spill)
    shadows_on = L.get("shadow", 0) > 0.01
    for d, it in entries:
        if not shadows_on:
            break
        if isinstance(it, Box) and it.shadow:
            draw_box_shadow(frame, ctx, it)
        elif isinstance(it, Prepared) and it.shadow:
            it.shadow(frame, ctx)
        elif isinstance(it, Card) and it.shadow and d < 60 and it.pos[1] < 0.05:
            r = card_sprite(ctx, it, t)
            if r is not None:
                spr = r[0]
                w_m = it.h * spr.shape[1] / spr.shape[0]
                draw_contact_shadow(frame, ctx, it.pos, min(0.6, max(0.12, w_m * 0.32)), 0.32)
                if it.h > 0.5:
                    draw_card_shadow(frame, ctx, it.pos, it.h, spr, None, it.anchor, L.get("shadow", .35) * .7)

    # ---- walls / ceilings, each preceded by the objects behind it
    walls = [p for p in world.planes if p.layer == 2 and p.visible(t) and _in_view(cam, p.corners, 0.5)]
    walls.sort(key=lambda p: -cam.depth(p.centre))
    entries.sort(key=lambda e: -e[0])
    done = set()
    for w in walls:
        for k, (d, it) in enumerate(entries):
            if k in done:
                continue
            sp = it.pos if isinstance(it, Prepared) else it.sort_point()
            if _behind(cam, w, sp):
                _draw(frame, ctx, it, t)
                done.add(k)
        draw_quad(frame, ctx, w)
        for dcl in w.decals:
            if dcl.visible(t):
                draw_quad(frame, ctx, dcl)

    # ---- remaining objects far -> near, with the background flush before the in-focus zone
    flush_d = None
    if lens and lens.get("px", 0) > 0:
        flush_d = lens.get("dist", 5.0) * 1.3
    flushed = flush_d is None
    for k, (d, it) in enumerate(entries):
        if k in done:
            continue
        if not flushed and d < flush_d:
            background_blur(frame, ctx)
            flushed = True
        _draw(frame, ctx, it, t)
    if not flushed:
        background_blur(frame, ctx)
    apply_bloom(frame, ctx)
    grade(frame, L)
    return frame, ctx


def _draw(frame, ctx, it, t):
    if isinstance(it, Prepared):
        it.draw(frame, ctx)
        if it.face is not None:
            ctx.faces.append(it.face)
    elif isinstance(it, Box):
        draw_box(frame, ctx, it)
    elif isinstance(it, Quad):
        draw_quad(frame, ctx, it)
        for dcl in it.decals:
            draw_quad(frame, ctx, dcl)
    elif isinstance(it, Card):
        draw_card(frame, ctx, it, t)
