"""Audit drawn icons: size, centring and stroke spacing.

Usage: python3 -I tools/check.py tools/batches/batch14_icons.json [--all]
The JSON maps name -> [label, fill, stroke, sf_hint]. Prints only problems unless --all.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv.insert(1, os.path.dirname(os.path.abspath(__file__)))  # gaps.py reads argv[1] as its folder
import gaps  # noqa: E402
from bounds import bounds  # noqa: E402

path = sys.argv[2]
show_all = '--all' in sys.argv
icons = json.load(open(path))['icons']
problems = 0
for name, (label, f, o, sf) in icons.items():
    x0, y0, x1, y1 = bounds(f, o)
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    notes = []
    if max(w, h) < 15:
        notes.append(f'SMALL {max(w, h):.1f}')
    if max(w, h) > 19.6:
        notes.append(f'LARGE {max(w, h):.1f}')
    if abs(cx - 12) > .75 or abs(cy - 12) > .75:
        notes.append(f'OFF-CENTRE {cx:.2f},{cy:.2f}')
    subs = gaps.subpaths(o)
    worst = None
    for a in range(len(subs)):
        for b in range(a + 1, len(subs)):
            d = gaps.min_dist(subs[a], subs[b])
            if .15 < d < 2.24 and (worst is None or d < worst):
                worst = d
    if worst is not None:
        notes.append(f'GAP {worst:.2f}')
    if notes:
        problems += 1
    if notes or show_all:
        print(f'{name:22s} {w:5.1f} x {h:5.1f}  c {cx:5.2f},{cy:5.2f}  {"  ".join(notes)}')
print(f'{len(icons)} icons, {problems} with problems')
