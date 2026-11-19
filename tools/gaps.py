"""Find separate strokes that sit close together, so the gap between them closes as the line gets heavier.
Gap seen on screen = centreline distance - line width. Flags anything that closes before weight 2.0."""
import json, math, re, sys
sys.path.insert(0, sys.argv[1])
from bounds import TOK, arc_pts


def subpaths(d):
    toks = TOK.findall(d)
    i, cmd = 0, None
    x = y = sx = sy = 0.0
    subs, cur, lc = [], [], None

    def num():
        nonlocal i
        v = float(toks[i]); i += 1
        return v

    def line_to(nx, ny):
        nonlocal x, y
        steps = max(1, int(math.hypot(nx - x, ny - y) / .2))
        for k in range(1, steps + 1):
            cur.append((x + (nx - x) * k / steps, y + (ny - y) * k / steps))
        x, y = nx, ny
    while i < len(toks):
        if re.match(r'[A-Za-z]', toks[i]):
            cmd = toks[i]; i += 1
            if cmd in 'Zz':
                line_to(sx, sy); continue
        rel, C = cmd.islower(), cmd.upper()
        if C == 'M':
            nx, ny = num(), num()
            x, y = (x + nx, y + ny) if rel else (nx, ny)
            if cur:
                subs.append(cur)
            cur = [(x, y)]
            sx, sy = x, y
            cmd = 'l' if rel else 'L'
        elif C == 'L':
            nx, ny = num(), num(); line_to(*((x + nx, y + ny) if rel else (nx, ny)))
        elif C == 'H':
            nx = num(); line_to(x + nx if rel else nx, y)
        elif C == 'V':
            ny = num(); line_to(x, y + ny if rel else ny)
        elif C in 'CSQT':
            k = {'C': 3, 'S': 2, 'Q': 2, 'T': 1}[C]
            ps = []
            for _ in range(k):
                px, py = num(), num()
                ps.append((x + px, y + py) if rel else (px, py))
            if C in 'ST':
                ps = [(2 * x - lc[0], 2 * y - lc[1]) if lc else (x, y)] + ps
            ctrl = [(x, y)] + ps
            for t in [j / 24 for j in range(1, 25)]:
                pp = ctrl[:]
                while len(pp) > 1:
                    pp = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(pp, pp[1:])]
                cur.append(pp[0])
            lc = ps[-2]; x, y = ps[-1]
            continue
        elif C == 'A':
            rx, ry, ph, fa, fs = num(), num(), num(), num(), num()
            nx, ny = num(), num()
            ex, ey = (x + nx, y + ny) if rel else (nx, ny)
            cur += arc_pts(x, y, rx, ry, ph, int(fa), int(fs), ex, ey, n=48)
            x, y = ex, ey
        lc = None
    if cur:
        subs.append(cur)
    return subs


def min_dist(a, b):
    best = 1e9
    for p in a[::1]:
        for q in b:
            d = (p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2
            if d < best:
                best = d
    return math.sqrt(best)


if __name__ == '__main__':
    icons = json.load(open(sys.argv[2]))['icons']
    out = []
    for ic in icons:
        subs = subpaths(ic['stroke'])
        worst = None
        for a in range(len(subs)):
            for b in range(a + 1, len(subs)):
                d = min_dist(subs[a], subs[b])
                if .15 < d < 2.4 and (worst is None or d < worst[0]):
                    worst = (d, a, b)
        if worst:
            d = worst[0]
            out.append((d, ic['name'], ic['category']))
    out.sort()
    print(f'{"icon":22s} {"category":10s} centre-gap  seen@1.3  seen@1.6  seen@2.0')
    for d, nme, cat in out:
        print(f'{nme:22s} {cat:10s} {d:7.2f}   {d-1.3:7.2f}   {d-1.6:7.2f}   {d-2.0:7.2f}')
    json.dump([[n, d] for d, n, c in out], open(sys.argv[3], 'w'))
