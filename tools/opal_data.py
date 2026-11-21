"""Icon data: drawings live in svg/<name>.svg, metadata lives in icons.json.

svg/<name>.svg is the source for each drawing. It is a plain 24x24 SVG with up to two paths:
  - the fill layer: fill="currentColor" fill-opacity="0.12" (optional)
  - the outline:    stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"
icons.json holds everything else: label, category, status, sources, notes, aliases and batch picks.

load() merges the two so tools see each icon with "fill" and "stroke" paths, as before.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SVG_DIR = os.path.join(REPO, 'svg')
META = os.path.join(REPO, 'icons.json')
STROKE_WIDTH = 1.6
FILL_OPACITY = 0.12
PATH_RE = re.compile(r'<path\b([^>]*)/?>')
ATTR_RE = re.compile(r'([\w:-]+)\s*=\s*"([^"]*)"')
SVG_RE = re.compile(r'<svg\b([^>]*)>')


def svg_text(fill, stroke):
    f = f'<path d="{fill}" fill="currentColor" fill-opacity="{FILL_OPACITY}"/>' if fill else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none">'
            f'{f}<path d="{stroke}" stroke="currentColor" stroke-width="{STROKE_WIDTH}" '
            f'stroke-linecap="round" stroke-linejoin="round"/></svg>\n')


def read_svg(name):
    """Returns (fill, stroke, problems). Problems list anything that breaks the one-weight rules."""
    text = open(os.path.join(SVG_DIR, f'{name}.svg')).read()
    problems = []
    root = SVG_RE.search(text)
    root_attrs = dict(ATTR_RE.findall(root.group(1))) if root else {}
    if root_attrs.get('viewBox') != '0 0 24 24':
        problems.append(f'viewBox is {root_attrs.get("viewBox")!r}, not "0 0 24 24"')
    if re.search(r'<(g|use|circle|rect|line|polyline|polygon|ellipse)\b|transform=', text):
        problems.append('uses shapes, groups or transforms; draw everything as the two paths')
    fills, strokes = [], []
    for m in PATH_RE.finditer(text):
        a = dict(ATTR_RE.findall(m.group(1)))
        d = a.get('d', '').strip()
        if a.get('stroke', 'none') != 'none':
            strokes.append(d)
            if a.get('stroke-width') != str(STROKE_WIDTH):
                problems.append(f'stroke-width {a.get("stroke-width")!r}, must be {STROKE_WIDTH}')
            if a.get('stroke-linecap') != 'round' or a.get('stroke-linejoin') != 'round':
                problems.append('stroke caps and joins must be round')
            if a.get('fill', 'none') != 'none':
                problems.append('the outline path must not be filled')
        elif a.get('fill', 'none') != 'none':
            fills.append(d)
            if a.get('fill-opacity') not in (str(FILL_OPACITY), '.12'):
                problems.append(f'fill-opacity {a.get("fill-opacity")!r}, must be {FILL_OPACITY}')
    if not strokes:
        problems.append('no outline path')
    return ''.join(fills), ''.join(strokes), problems


def write_svg(name, fill, stroke):
    os.makedirs(SVG_DIR, exist_ok=True)
    open(os.path.join(SVG_DIR, f'{name}.svg'), 'w').write(svg_text(fill, stroke))


def load_meta():
    return json.load(open(META))


def save_meta(data):
    for i in data['icons']:
        i.pop('fill', None)
        i.pop('stroke', None)
    json.dump(data, open(META, 'w'), indent=2)
    open(META, 'a').write('\n')


def load():
    """icons.json with each icon's fill and stroke filled in from svg/."""
    data = load_meta()
    for i in data['icons']:
        f, s, _ = read_svg(i['name'])
        # keep the old key order: name, label, category, status, fill, stroke, ...
        items = list(i.items())
        pos = next((k for k, (key, _) in enumerate(items) if key == 'status'), len(items) - 1) + 1
        rest = [(k, v) for k, v in items if k not in ('fill', 'stroke')]
        pos = min(pos, len(rest))
        i.clear()
        i.update(rest[:pos] + [('fill', f), ('stroke', s)] + rest[pos:])
    return data
