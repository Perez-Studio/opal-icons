"""Drawing helpers for Opal icons: 24 grid, stroke 1.6, round caps and joins, fill at 12%.

Paths are plain SVG path strings. The transforms rewrite a path to absolute
commands and apply scale, rotation, mirror and offset, so arcs stay arcs.
"""
import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
TOK = re.compile(r'[MmLlHhVvCcSsQqTtAaZz]|-?(?:\d*\.\d+|\d+\.?)(?:e-?\d+)?')
ARGS = {'M': 2, 'L': 2, 'H': 1, 'V': 1, 'C': 6, 'S': 4, 'Q': 4, 'T': 2, 'A': 7, 'Z': 0}


def n(v):
    v = round(v + 0.0, 2)
    if v == 0:
        return '0'
    s = f'{v:.2f}'.rstrip('0').rstrip('.')
    return s


def circ(cx, cy, r):
    return f'M{n(cx)} {n(cy - r)}a{n(r)} {n(r)} 0 1 1 0 {n(2 * r)} {n(r)} {n(r)} 0 0 1 0-{n(2 * r)}Z'


def rr(x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    if r <= 0:
        return f'M{n(x)} {n(y)}h{n(w)}v{n(h)}h{n(-w)}Z'
    return (f'M{n(x + r)} {n(y)}h{n(w - 2 * r)}a{n(r)} {n(r)} 0 0 1 {n(r)} {n(r)}v{n(h - 2 * r)}'
            f'a{n(r)} {n(r)} 0 0 1 {n(-r)} {n(r)}h{n(-(w - 2 * r))}a{n(r)} {n(r)} 0 0 1 {n(-r)} {n(-r)}'
            f'v{n(-(h - 2 * r))}a{n(r)} {n(r)} 0 0 1 {n(r)} {n(-r)}Z')


def absolute(d):
    """Parse a path into absolute segments: (cmd, [numbers]) with cmd in M L C Q A Z."""
    toks = TOK.findall(d)
    i, cmd = 0, None
    x = y = sx = sy = 0.0
    out = []
    lc = None  # last control point for S/T
    while i < len(toks):
        if re.match(r'[A-Za-z]', toks[i]):
            cmd = toks[i]; i += 1
            if cmd in 'Zz':
                out.append(('Z', [])); x, y = sx, sy; lc = None
                continue
        C, rel = cmd.upper(), cmd.islower()
        a = [float(t) for t in toks[i:i + ARGS[C]]]; i += ARGS[C]
        if C == 'M':
            x, y = (x + a[0], y + a[1]) if rel else (a[0], a[1]); sx, sy = x, y
            out.append(('M', [x, y])); cmd = 'l' if rel else 'L'; lc = None
        elif C in 'LHV':
            if C == 'H':
                x = x + a[0] if rel else a[0]
            elif C == 'V':
                y = y + a[0] if rel else a[0]
            else:
                x, y = (x + a[0], y + a[1]) if rel else (a[0], a[1])
            out.append(('L', [x, y])); lc = None
        elif C in 'CS':
            if C == 'S':
                c1 = (2 * x - lc[0], 2 * y - lc[1]) if lc and lc[2] == 'C' else (x, y)
                p = [(x + a[k], y + a[k + 1]) if rel else (a[k], a[k + 1]) for k in (0, 2)]
                pts = [c1] + p
            else:
                pts = [(x + a[k], y + a[k + 1]) if rel else (a[k], a[k + 1]) for k in (0, 2, 4)]
            out.append(('C', [v for p in pts for v in p])); lc = (*pts[1], 'C'); x, y = pts[2]
        elif C in 'QT':
            if C == 'T':
                c1 = (2 * x - lc[0], 2 * y - lc[1]) if lc and lc[2] == 'Q' else (x, y)
                e = (x + a[0], y + a[1]) if rel else (a[0], a[1]); pts = [c1, e]
            else:
                pts = [(x + a[k], y + a[k + 1]) if rel else (a[k], a[k + 1]) for k in (0, 2)]
            out.append(('Q', [v for p in pts for v in p])); lc = (*pts[0], 'Q'); x, y = pts[1]
        elif C == 'A':
            ex, ey = (x + a[5], y + a[6]) if rel else (a[5], a[6])
            out.append(('A', [a[0], a[1], a[2], a[3], a[4], ex, ey])); x, y = ex, ey; lc = None
    return out


def _apply(d, fn, s, rot, mirror):
    """fn maps a point; s, rot, mirror describe the linear part for arcs."""
    parts = []
    for c, a in absolute(d):
        if c == 'Z':
            parts.append('Z'); continue
        if c == 'A':
            rx, ry, phi, fa, fs, ex, ey = a
            nphi = (-phi if mirror else phi) + rot
            nfs = (1 - int(fs)) if mirror else int(fs)
            px, py = fn(ex, ey)
            parts.append(f'A{n(rx * s)} {n(ry * s)} {n(nphi % 360)} {int(fa)} {nfs} {n(px)} {n(py)}')
            continue
        pts = [fn(a[k], a[k + 1]) for k in range(0, len(a), 2)]
        parts.append(c + ' '.join(f'{n(px)} {n(py)}' for px, py in pts))
    return ''.join(parts)


def rotate(d, deg, cx=12, cy=12, s=1.0, mirror=False, tx=0.0, ty=0.0):
    """Mirror left-right about cx (optional), rotate by deg about (cx, cy), scale by s, then shift."""
    c, sn = math.cos(math.radians(deg)), math.sin(math.radians(deg))

    def fn(x, y):
        if mirror:
            x = 2 * cx - x
        dx, dy = (x - cx) * s, (y - cy) * s
        return cx + dx * c - dy * sn + tx, cy + dx * sn + dy * c + ty
    return _apply(d, fn, s, deg, mirror)


def transform(d, s, dx=0.0, dy=0.0, ox=12, oy=12):
    """Scale by s about (ox, oy), then shift by (dx, dy)."""
    return _apply(d, lambda x, y: (ox + (x - ox) * s + dx, oy + (y - oy) * s + dy), s, 0, False)


def star(cx, cy, R, r, k, start=-90):
    pts = [(cx + (R if i % 2 == 0 else r) * math.cos(math.radians(start + i * 180 / k)),
            cy + (R if i % 2 == 0 else r) * math.sin(math.radians(start + i * 180 / k))) for i in range(2 * k)]
    return 'M' + 'L'.join(f'{n(x)} {n(y)}' for x, y in pts) + 'Z'


T = lambda d, s=1, dx=0, dy=0: transform(d, s, dx - 12 + 12 * s, dy - 12 + 12 * s)  # scale from the origin
C = lambda d, s=1, dx=0, dy=0: transform(d, s, dx, dy)  # scale about the centre


def pt(cx, cy, r, deg):
    return cx + r * math.cos(math.radians(deg)), cy + r * math.sin(math.radians(deg))


def arc_seg(cx, cy, r, a0, a1):
    x0, y0 = pt(cx, cy, r, a0); x1, y1 = pt(cx, cy, r, a1)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f'M{n(x0)} {n(y0)}A{n(r)} {n(r)} 0 {large} 1 {n(x1)} {n(y1)}'


def spark(cx, cy, r):
    k = r * .18
    return (f'M{n(cx)} {n(cy - r)}Q{n(cx + k)} {n(cy - k)} {n(cx + r)} {n(cy)}'
            f'Q{n(cx + k)} {n(cy + k)} {n(cx)} {n(cy + r)}Q{n(cx - k)} {n(cy + k)} {n(cx - r)} {n(cy)}'
            f'Q{n(cx - k)} {n(cy - k)} {n(cx)} {n(cy - r)}Z')


def arrowhead(tip, deg, size=2.5):
    out = ''
    for s in (135, -135):
        x, y = pt(tip[0], tip[1], size, deg + s)
        out += f'M{n(x)} {n(y)}L{n(tip[0])} {n(tip[1])}'
    return out


def dots_ring(cx, cy, r, step=45):
    return ''.join(f'M{n(pt(cx, cy, r, a)[0])} {n(pt(cx, cy, r, a)[1])}v.01' for a in range(0, 360, step))


import sys as _sys
_sys.path.insert(0, HERE)
import opal_data  # noqa: E402
ICONS = {i['name']: i for i in opal_data.load()['icons']}
S = lambda k: ICONS[k]['stroke']
F = lambda k: ICONS[k]['fill']
PAGE = 'M7 3.5h7l4.5 4.5v10.5a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-13a2 2 0 0 1 2-2Z'
PAGE_S = PAGE + 'M14 3.5V8h4.5'
CURSOR = 'M6.5 4v14l3.8-3.5 2.7 5.5 2.5-1.2-2.7-5.4H18Z'
FRAME = rr(3.5, 4.5, 17, 15, 2)
