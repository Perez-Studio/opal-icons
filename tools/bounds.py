"""Measure the drawn bounds of every icon (stroke path + fill path) by sampling the SVG path geometry."""
import json, math, re, sys
from collections import Counter

TOK = re.compile(r'[MmLlHhVvCcSsQqTtAaZz]|-?(?:\d*\.\d+|\d+\.?)(?:e-?\d+)?')


def arc_pts(x1, y1, rx, ry, phi, fa, fs, x2, y2, n=24):
    if rx == 0 or ry == 0:
        return [(x2, y2)]
    phi = math.radians(phi)
    c, s = math.cos(phi), math.sin(phi)
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    x1p, y1p = c * dx + s * dy, -s * dx + c * dy
    rx, ry = abs(rx), abs(ry)
    lam = x1p ** 2 / rx ** 2 + y1p ** 2 / ry ** 2
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx ** 2 * ry ** 2 - rx ** 2 * y1p ** 2 - ry ** 2 * x1p ** 2
    den = rx ** 2 * y1p ** 2 + ry ** 2 * x1p ** 2
    co = math.sqrt(max(0, num / den)) if den else 0
    if fa == fs:
        co = -co
    cxp, cyp = co * rx * y1p / ry, -co * ry * x1p / rx
    cx, cy = c * cxp - s * cyp + (x1 + x2) / 2, s * cxp + c * cyp + (y1 + y2) / 2

    def ang(ux, uy, vx, vy):
        a = math.atan2(ux * vy - uy * vx, ux * vx + uy * vy)
        return a
    t1 = ang(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dt = ang((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not fs and dt > 0:
        dt -= 2 * math.pi
    elif fs and dt < 0:
        dt += 2 * math.pi
    out = []
    for i in range(1, n + 1):
        t = t1 + dt * i / n
        out.append((cx + rx * math.cos(t) * c - ry * math.sin(t) * s, cy + rx * math.cos(t) * s + ry * math.sin(t) * c))
    return out


def points(d):
    toks = TOK.findall(d)
    i, cmd = 0, None
    x = y = sx = sy = 0.0
    lc = None
    pts = []

    def num():
        nonlocal i
        v = float(toks[i]); i += 1
        return v
    while i < len(toks):
        if re.match(r'[A-Za-z]', toks[i]):
            cmd = toks[i]; i += 1
            if cmd in 'Zz':
                x, y = sx, sy; pts.append((x, y)); continue
        rel = cmd.islower()
        C = cmd.upper()
        if C == 'M':
            nx, ny = num(), num()
            x, y = (x + nx, y + ny) if rel else (nx, ny)
            sx, sy = x, y; pts.append((x, y)); cmd = 'l' if rel else 'L'
        elif C == 'L':
            nx, ny = num(), num(); x, y = (x + nx, y + ny) if rel else (nx, ny); pts.append((x, y))
        elif C == 'H':
            nx = num(); x = x + nx if rel else nx; pts.append((x, y))
        elif C == 'V':
            ny = num(); y = y + ny if rel else ny; pts.append((x, y))
        elif C in 'CSQT':
            k = {'C': 3, 'S': 2, 'Q': 2, 'T': 1}[C]
            ps = []
            for _ in range(k):
                px, py = num(), num()
                ps.append((x + px, y + py) if rel else (px, py))
            if C == 'S':
                ps = [(2 * x - lc[0], 2 * y - lc[1]) if lc else (x, y)] + ps
            if C == 'T':
                ps = [(2 * x - lc[0], 2 * y - lc[1]) if lc else (x, y)] + ps
            p0 = (x, y)
            ctrl = [p0] + ps
            for t in [j / 16 for j in range(1, 17)]:
                pp = ctrl[:]
                while len(pp) > 1:
                    pp = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(pp, pp[1:])]
                pts.append(pp[0])
            lc = ps[-2]
            x, y = ps[-1]
            continue
        elif C == 'A':
            rx, ry, ph, fa, fs = num(), num(), num(), num(), num()
            nx, ny = num(), num()
            ex, ey = (x + nx, y + ny) if rel else (nx, ny)
            pts += arc_pts(x, y, rx, ry, ph, int(fa), int(fs), ex, ey)
            x, y = ex, ey
        lc = None
    return pts


def bounds(f, o, sw=1.6):
    p = points(o) + (points(f) if f else [])
    xs, ys = [a for a, _ in p], [b for _, b in p]
    h = sw / 2
    return min(xs) - h, min(ys) - h, max(xs) + h, max(ys) + h


if __name__ == '__main__':
    d = json.load(open(sys.argv[1]))
    rows = []
    for i in d['icons']:
        x0, y0, x1, y1 = bounds(i['fill'], i['stroke'])
        w, hgt = x1 - x0, y1 - y0
        rows.append({'name': i['name'], 'cat': i['category'], 'w': round(w, 1), 'h': round(hgt, 1), 'max': round(max(w, hgt), 1),
                     'cx': round((x0 + x1) / 2, 1), 'cy': round((y0 + y1) / 2, 1), 'box': [round(v, 1) for v in (x0, y0, x1, y1)]})
    json.dump(rows, open(sys.argv[2], 'w'), indent=1)
    mx = sorted(r['max'] for r in rows)
    print('n', len(rows), 'median max', mx[len(mx) // 2], 'p10', mx[len(mx) // 10], 'p90', mx[9 * len(mx) // 10])
    print('\nSMALL (max < 15):')
    for r in sorted(rows, key=lambda r: r['max']):
        if r['max'] < 15:
            print(f"  {r['name']:22s} {r['cat']:9s} {r['w']:5} x {r['h']:5}  centre {r['cx']},{r['cy']}")
    print('\nLARGE (max > 19.5):')
    for r in sorted(rows, key=lambda r: -r['max']):
        if r['max'] > 19.5:
            print(f"  {r['name']:22s} {r['cat']:9s} {r['w']:5} x {r['h']:5}  box {r['box']}")
    print('\nOFF-CENTRE (> 0.75 from 12,12):')
    for r in rows:
        if abs(r['cx'] - 12) > .75 or abs(r['cy'] - 12) > .75:
            print(f"  {r['name']:22s} {r['cat']:9s} centre {r['cx']},{r['cy']}  box {r['box']}")
