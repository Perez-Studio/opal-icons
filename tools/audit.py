"""Audit every icon in icons.json for size, centring and stroke spacing.

Known exceptions (mostly small glyphs such as carets and maths signs) are recorded in
tools/audit-baseline.json, so CI fails only on new or changed problems.

  python3 -I tools/audit.py                    check against the baseline
  python3 -I tools/audit.py --write-baseline   record the current problems as accepted
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv.insert(1, HERE)  # gaps.py reads argv[1] as its folder
import gaps  # noqa: E402
from bounds import bounds  # noqa: E402

BASELINE = os.path.join(HERE, 'audit-baseline.json')


def problems(fill, stroke):
    x0, y0, x1, y1 = bounds(fill, stroke)
    w, h = x1 - x0, y1 - y0
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    out = []
    if max(w, h) < 15:
        out.append('small')
    if max(w, h) > 19.6:
        out.append('large')
    if abs(cx - 12) > .75 or abs(cy - 12) > .75:
        out.append('off-centre')
    subs = gaps.subpaths(stroke)
    if any(.15 < gaps.min_dist(subs[a], subs[b]) < 2.24 for a in range(len(subs)) for b in range(a + 1, len(subs))):
        out.append('tight-gap')
    return out


def main():
    icons = json.load(open(os.path.join(os.path.dirname(HERE), 'icons.json')))['icons']
    found = {i['name']: problems(i['fill'], i['stroke']) for i in icons}
    found = {k: v for k, v in found.items() if v}
    if '--write-baseline' in sys.argv:
        json.dump(dict(sorted(found.items())), open(BASELINE, 'w'), indent=1)
        print(f'Recorded {len(found)} accepted exceptions in {BASELINE}')
        return
    base = json.load(open(BASELINE)) if os.path.exists(BASELINE) else {}
    new = {k: [p for p in v if p not in base.get(k, [])] for k, v in found.items()}
    new = {k: v for k, v in new.items() if v}
    fixed = sorted(k for k in base if k not in found)
    print(f'{len(icons)} icons audited; {len(found)} known exceptions; {len(new)} new problems.')
    if fixed:
        print('No longer failing (can be removed from the baseline):', ', '.join(fixed))
    for k, v in sorted(new.items()):
        print(f'  NEW  {k}: {", ".join(v)}')
    sys.exit(1 if new else 0)


if __name__ == '__main__':
    main()
