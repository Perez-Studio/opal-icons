"""Batch 15 drawings. Rules: 24 grid, 1.6 stroke, full shapes <= 18 units, centred, strokes >= 2.25 apart."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from opal_shapes import n, circ, rr, rotate, T, C, pt, arrowhead, S, F, CURSOR  # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
HINT = {b['name']: b['sf'] for b in json.load(open(os.path.join(REPO, 'icons.json')))['batch15']}


def dashed_rr(x, y, w, h, r, period=4.6, dash=2.0, skip=None):
    """A rounded rectangle drawn as dashes, one centred on each corner. `skip(px, py)` drops dashes it returns True for."""
    sw, sh, q = w - 2 * r, h - 2 * r, math.pi * r / 2
    # perimeter pieces, clockwise from the start of the top edge: ('L', len, x0, y0, dx, dy) or ('A', len, cx, cy, a0)
    segs = [('L', sw, x + r, y, 1, 0), ('A', q, x + w - r, y + r, -90), ('L', sh, x + w, y + r, 0, 1),
            ('A', q, x + w - r, y + h - r, 0), ('L', sw, x + w - r, y + h, -1, 0), ('A', q, x + r, y + h - r, 90),
            ('L', sh, x, y + h - r, 0, -1), ('A', q, x + r, y + r, 180)]
    starts, s = [], 0.0
    for g in segs:
        starts.append(s); s += g[1]
    P = s

    def at(t):
        t %= P
        for g, s0 in zip(segs, starts):
            if t <= s0 + g[1] + 1e-9:
                u = t - s0
                if g[0] == 'L':
                    return g[2] + g[4] * u, g[3] + g[5] * u
                return pt(g[2], g[3], r, g[4] + math.degrees(u / r))
        return at(0)

    def piece(t0, t1):
        out, k = f'M{n(at(t0)[0])} {n(at(t0)[1])}', t0
        cuts = sorted({t1} | {s0 + m * P for s0 in starts + [P] for m in (0, 1) if t0 < s0 + m * P < t1})
        for c in cuts:
            mid = (k + c) / 2 % P
            g = next(g for g, s0 in zip(segs, starts) if s0 - 1e-9 <= mid <= s0 + g[1] + 1e-9)
            ex, ey = at(c)
            out += f'L{n(ex)} {n(ey)}' if g[0] == 'L' else f'A{n(r)} {n(r)} 0 0 1 {n(ex)} {n(ey)}'
            k = c
        return out

    corners = [starts[i] + q / 2 for i in (1, 3, 5, 7)]
    centres = []
    for i, c0 in enumerate(corners):
        c1 = corners[(i + 1) % 4] + (P if i == 3 else 0)
        m = max(1, int((c1 - c0) / period))  # never closer than period
        centres += [c0 + (c1 - c0) * j / m for j in range(m)]
    d = ''
    for c in centres:
        mx, my = at(c)
        if skip and skip(mx, my):
            continue
        d += piece(c - dash / 2, c + dash / 2)
    return d


def rounded_poly(pts, r):
    """Open polyline through pts with each inner corner rounded to radius r (clockwise turns)."""
    d = f'M{n(pts[0][0])} {n(pts[0][1])}'
    for p, v, q in zip(pts, pts[1:], pts[2:]):
        a = math.atan2(p[1] - v[1], p[0] - v[0]); b = math.atan2(q[1] - v[1], q[0] - v[0])
        theta = abs((a - b + math.pi) % (2 * math.pi) - math.pi)  # angle between the two edges at v
        t = r / math.tan(theta / 2)
        s0 = (v[0] + t * math.cos(a), v[1] + t * math.sin(a)); s1 = (v[0] + t * math.cos(b), v[1] + t * math.sin(b))
        d += f'L{n(s0[0])} {n(s0[1])}A{n(r)} {n(r)} 0 0 1 {n(s1[0])} {n(s1[1])}'
    return d + f'L{n(pts[-1][0])} {n(pts[-1][1])}'


def outside(x0, y0, x1, y1, m=2.25):
    """skip() helper: drop dashes within m of the box."""
    return lambda px, py: x0 - m < px < x1 + m and y0 - m < py < y1 + m


CURS = lambda s, x, y: T(CURSOR, s, x - 6.5 * s, y - 4 * s)  # cursor scaled by s with its tip at (x, y)

# Admiral
INSTALL = dashed_rr(3.5, 3.5, 17, 17, 4.5, 4.4, 2) + 'M12 6.75v6.5M9.5 10.75 12 13.25l2.5-2.5M12 16.75v.01'
I_BEAM = 'M9.5 7.5c1 0 2.5.25 2.5 1.5v6c0 1.25-1.5 1.5-2.5 1.5M14.5 7.5c-1 0-2.5.25-2.5 1.5M14.5 16.5c-1 0-2.5-.25-2.5-1.5'
TYPING = C(I_BEAM, .82) + ''.join(f'M{n(pt(12, 12, 6.75, a)[0])} {n(pt(12, 12, 6.75, a)[1])}L{n(pt(12, 12, 8.5, a)[0])} {n(pt(12, 12, 8.5, a)[1])}'
                          for a in range(0, 360, 45))
DRAG_F = rr(9.5, 9.5, 11, 11, 2)
DRAG = (dashed_rr(3.5, 3.5, 11, 11, 2, 4.2, 1.8, outside(9.5, 9.5, 20.5, 20.5)) + DRAG_F + CURS(.38, 12.9, 12))
RESIZE = T('M20.5 10.5v7.5a2.5 2.5 0 0 1-2.5 2.5h-7.5M5 5l9 9' + arrowhead((5, 5), 225, 3) + arrowhead((14, 14), 45, 3), 1, -.6, -.6)
WIN_F = rr(9, 3.5, 11.5, 9, 2)
SNAP = dashed_rr(3.5, 8.5, 12.5, 12, 2, 4.6, 1.8, outside(9, 3.5, 20.5, 12.5)) + WIN_F + 'M9 6.75h11.5'
LOCK = rr(9.75, 14, 4.5, 3.75, 1) + 'M10.75 14v-.75a1.25 1.25 0 0 1 2.5 0V14'
PRIV = S('versions') + T(LOCK, 1, 0, -.25)
BAND = 'M5.5 4.5h13a2 2 0 0 1 2 2V9h-17V6.5a2 2 0 0 1 2-2Z'
BAR = S('window').split('M3.5 9h17')[0] + 'M3.5 9h17'
SHOW_TB = BAR + 'M12 11.5v5.5M9.75 14.75 12 17l2.25-2.25'
HIDE_TB = BAR + 'M12 17v-5.5M9.75 13.75 12 11.5l2.25 2.25'
CLOSE_MINI = S('picture-in-picture') + 'M6.75 7.5l3 3M9.75 7.5l-3 3'
POINTER_OFF = C(CURSOR, .95, -.25, 0) + 'M20 4.5 4 19.5'
WS = 'M5.5 4.5h4a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2h-4a2 2 0 0 1-2-2v-11a2 2 0 0 1 2-2Z' + rr(13.75, 4.5, 6.75, 6, 2)
BUBBLE = 'M15.75 12.75h2.75a2 2 0 0 1 2 2v1.75a2 2 0 0 1-2 2h-1.75l-2.5 1.75v-1.95a2 2 0 0 1-.5-1.3v-2.25a2 2 0 0 1 2-2Z'
WS_TALL = 'M5.5 4.5h4a2 2 0 0 1 2 2v11a2 2 0 0 1-2 2h-4a2 2 0 0 1-2-2v-11a2 2 0 0 1 2-2Z'
WSCHAT_F = WS + BUBBLE

# Downballot
CARD_F = rr(3.5, 9, 11, 11.5, 2)
SHARE = CARD_F + circ(9, 13.25, 1.75) + 'M5.75 20.5a3.25 3.25 0 0 1 6.5 0M12 9V7.5a2 2 0 0 1 2-2h6.5' + arrowhead((20.5, 5.5), 0, 2.5)
MC_RINGS = circ(16.75, 7.25, 3.25) + circ(7.25, 16.75, 3.25) + circ(16.75, 16.75, 3.25)
MC = 'M4.25 7.25l2.25 2.25 4-4.25' + MC_RINGS
TEAM_F = rr(3.5, 7.5, 17, 13, 2)
TEAMS = (TEAM_F + 'M6 4.5h12' + circ(9.5, 12.25, 1.75) + 'M5.75 20.5a3.75 3.75 0 0 1 7.5 0M14 10.5a1.75 1.75 0 0 1 0 3.5'
         'M15.75 16.9a3.75 3.75 0 0 1 2.5 3.6')
AT = C('M14 12v1a1.75 1.75 0 0 0 3.5 0V12a5.5 5.5 0 1 0-2.2 4.4' + circ(12, 12, 2), .68, 4.75, 3.75)
EMAIL = circ(8.5, 7.75, 2.75) + 'M3.5 19.5a5 5 0 0 1 7.1-4.53' + AT
DUP_BACK = rounded_poly([(7.14, 9), (8.2, 4), (20.92, 6.7), (18.63, 17.46), (16.1, 16.92)], 2)
DUP_F = rr(3.1, 9, 13, 11, 2)
DUP = DUP_F + DUP_BACK + circ(9.6, 13, 1.75) + 'M6.6 20a3 3 0 0 1 6 0'
PIPE = 'M4.5 3.5v3M4.5 3.5H14a4.5 4.5 0 0 1 4.5 4.5v2.5M4.5 6.5H14a1.5 1.5 0 0 1 1.5 1.5v2.5M14.5 10.5h5'
DROP = C(F('water'), .4, 5, 5.3)
WATER = PIPE + DROP
PLAY = 'M10.5 12.25v5l4.25-2.5Z'
VIDLIB = S('versions') + PLAY

# Shared
FRAME_W = rr(3.5, 5.5, 17, 13, 2)
TRI_IN = 'M6.5 9.5v5l3-2.5ZM17.5 9.5v5l-3-2.5Z'
TRI_OUT = 'M9.5 9.5v5l-3-2.5ZM14.5 9.5v5l3-2.5Z'
ROWS = rr(3.5, 3.5, 17, 4, 1.5) + rr(3.5, 10, 17, 4, 1.5) + rr(3.5, 16.5, 17, 4, 1.5)
GRID32 = ''.join(rr(x, y, 4, 4.5, 1) for y in (6.25, 13.25) for x in (3.5, 10, 16.5))

I = {
    'install-failed': ('Install failed', '', INSTALL),
    'typing-focus': ('Typing focus', '', TYPING),
    'drag-between': ('Drag between', DRAG_F, DRAG),
    'resize-corner': ('Resize corner', '', RESIZE),
    'snap-window': ('Snap window', WIN_F, SNAP),
    'private-sessions': ('Private sessions', F('versions'), PRIV),
    'show-toolbar': ('Show toolbar', BAND, SHOW_TB),
    'hide-toolbar': ('Hide toolbar', BAND, HIDE_TB),
    'close-mini-window': ('Close mini window', F('picture-in-picture'), CLOSE_MINI),
    'pointer-off': ('Pointer off', C(CURSOR, .95, -.25, 0), POINTER_OFF),
    'workspace-chat': ('Workspace chat', WS_TALL + BUBBLE, WSCHAT_F),
    'share-contact': ('Share contact', CARD_F, SHARE),
    'multiple-choice': ('Multiple choice', MC_RINGS, MC),
    'teams': ('Teams', TEAM_F, TEAMS),
    'email-contact': ('Email contact', circ(8.5, 7.75, 2.75), EMAIL),
    'duplicate-contact': ('Duplicate contact', DUP_F, DUP),
    'water-main': ('Water main', DROP, WATER),
    'video-library': ('Video library', F('versions'), VIDLIB),
    'fit-to-frame': ('Fit to frame', FRAME_W, FRAME_W + TRI_IN),
    'fill-frame': ('Fill frame', FRAME_W, FRAME_W + TRI_OUT),
    'rows': ('Rows', ROWS, ROWS),
    'grid-3x2': ('Grid 3x2', GRID32, GRID32),
}
assert set(I) == set(HINT), set(I) ^ set(HINT)
out = os.path.join(HERE, 'batch15_icons.json')
json.dump({'icons': {k: list(v) + [HINT[k]] for k, v in I.items()}}, open(out, 'w'), indent=1)
print(len(I), 'icons ->', out)
