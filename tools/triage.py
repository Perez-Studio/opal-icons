"""Sort the SF Symbols families Opal hasn't drawn into relevant, maybe and out of scope.

Writes a "scope" (and, for relevant families, a "theme") onto every todo family in
sf-symbols.json and sf-symbols.csv, and writes docs/triage.md with the proposed batches. Rules are below; hand corrections go in
tools/triage-overrides.json as {"family.base": "relevant" | "maybe" | "twin" | "out"}.

  python3 -I tools/triage.py            apply and print a summary
  python3 -I tools/triage.py --check    fail if the stored triage is out of date (for CI)
"""
import csv
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SFJ = os.path.join(REPO, 'sf-symbols.json')
SFC = os.path.join(REPO, 'sf-symbols.csv')
OVERRIDES = os.path.join(HERE, 'triage-overrides.json')

# Families whose first name part is never useful to Admiral or Downballot.
OUT_FIRST = set('''
figure car carseat convertible suv windshield steeringwheel axle beats earbuds iphone ipad ipod airpod airpods airpodpro
airpodspro airpodsmax homepod homepodmini appletv applewatch macpro macmini macbook visionpro vision arcade dpad
gamecontroller playstation xbox l r lb rb lt rt zl zr lm rm pl pr lsb rsb button moonphase poweroutlet fan fanblades
blinds curtains dishwasher washer dryer oven stove cooktop microwave refrigerator sprinkler spigot shower toilet bathtub
sink heater humidifier dehumidifier humidity air lamp lamps chandelier fireplace sofa cabinet roller roman platter
mediastick av hifireceiver hifispeaker sensor headlight taillight wiper tire engine brakesignal transmission fluid oilcan
paddleshifter pedal mirror suspension tow abs auto automatic kph mph parkinglight glowplug exclamationmark.warninglight
warninglight electronic entry pedestrian robotic vent window door shades shade fossil lizard ladybug candybarphone
flipphone esim simcard sim tsa allergens inhaler ivfluid cross stethoscope pills pill syringe bandage staroflife
lungs brain ear hearingdevice nose mouth mustache eyebrow comb facemask dumbbell american soccerball baseball basketball
football tennisball volleyball cricket rugby hockey skis snowboard surfboard skateboard sportscourt
'''.split())
OUT_CATEGORIES = {'automotive', 'gaming', 'fitness', 'indices'}
CURRENCY = re.compile(r'^(?!dollarsign)[a-z]+sign(\.|$)')
# Partial fills, insets and halves are layout glyphs the set doesn't need yet.
LAYOUT_VARIANT = re.compile(r'(^inset\.|half|third|quarter|\.inset|^squareshape|^capsule|^oval|^diamond\.|^hexagon\.|^octagon\.|^pentagon\.|^rhombus|^triangleshape|^righttriangle|^torus|^pyramid)')

THEMES = [
    ('Files and text', r'doc|document|folder|text|note|book|pencil|highlighter|signature|paragraph|quote|list|checklist|tray|archivebox|paperclip|clipboard|richtext|character|textformat|bold|italic|underline|strikethrough|append|page'),
    ('Windows, layout and pointer', r'window|sidebar|rectangle|square|macwindow|uiwindow|menubar|dock|pip|cursor|pointer|keyboard|command|option|control|return|delete|escape|capslock|slider|switch|platter|app\b|apps|widget|grid|squares'),
    ('People and communication', r'person|people|bubble|message|envelope|mail|phone|megaphone|hand|bell|at\b|quote|signature|video'),
    ('Places, maps and events', r'map|mappin|location|signpost|building|house|tent|flag|calendar|ticket|globe|airplane|bus|tram|ferry|bicycle|scooter'),
    ('Security and status', r'lock|key|shield|checkmark|xmark|exclamationmark|questionmark|plus|minus|nosign|hourglass|clock|timer|alarm|stopwatch|gauge|battery|bolt|wifi|network|antenna|dot\.radiowaves|icloud|cloud|server|externaldrive|internaldrive|cpu|memorychip'),
    ('Media', r'play|pause|stop|record|forward|backward|goforward|gobackward|speaker|music|waveform|mic|camera|photo|film|tv|headphones|radio|repeat|shuffle'),
    ('Arrows and navigation', r'arrow|chevron|arrowshape|arrowtriangle|location\.north|point'),
    ('Charts and data', r'chart|function|sum|percent|number|divide|multiply|equal|lessthan|greaterthan|plusminus|x\.squareroot|tablecells|tablecells|cylinder'),
    ('Weather and nature', r'sun|moon|cloud|snow|wind|tornado|hurricane|thermometer|drop|flame|leaf|tree|mountain|water|sparkle|star|rainbow|smoke|bird|fish|pawprint|tortoise|hare|ant'),
    ('Objects and tools', r'.'),
]
RELEVANT = re.compile(r'doc|document|folder|text|note|book|pencil|list|checklist|tray|archivebox|paperclip|clipboard|window|sidebar|menubar|dock|pip|cursor|pointer|keyboard|command|return|delete|slider|person|bubble|message|envelope|mail|phone|megaphone|bell|at\b|map|mappin|location|signpost|building|house|flag|calendar|ticket|globe|lock|key|shield|checkmark|xmark|exclamationmark|questionmark|hourglass|clock|timer|alarm|wifi|network|antenna|icloud|cloud|server|externaldrive|play|pause|record|speaker|music|waveform|mic|camera|photo|film|video|arrow|chevron|chart|tablecells|eye|magnifyingglass|link|square\.and|rectangle\.and|sun|moon|bolt|battery|hand|star|heart|tag|bookmark|cart|bag|creditcard|banknote|dollarsign|gift|trophy|medal|newspaper|printer|scanner|qrcode|barcode|wand|sparkles|gear|wrench|hammer|screwdriver|paintbrush|eyedropper|ruler|scissors|trash|bin|square\.grid|rectangle\.grid|terminal|apple\.terminal|swift|curlybraces|chevron\.left\.forwardslash')


TWIN_SWAPS = [('pointer.arrow', 'cursorarrow'), ('document', 'doc'), ('trianglehead', 'triangle'), ('.filled', '.fill'),
              ('forward', 'right'), ('backward', 'left'), ('leading', 'left'), ('trailing', 'right'), ('arrowtriangle', 'arrowtriangle')]


def norm(b):
    for a, z in TWIN_SWAPS:
        b = b.replace(a, z)
    return b


def scope_of(f, overrides, covered_norm=None):
    b = f['base']
    if b in overrides:
        return overrides[b]
    if covered_norm and norm(b) in covered_norm:
        return 'twin'

    first = b.split('.')[0]
    if first in OUT_FIRST or CURRENCY.match(b) or set(f['categories']) & OUT_CATEGORIES or re.match(r'^(camera\.metering|suit\.)', b):
        return 'out'
    if any(v.get('appleOnly') for v in f.get('variants', [])) and all(v.get('appleOnly') for v in f['variants']):
        return 'out'
    if LAYOUT_VARIANT.search(b):
        return 'maybe'
    if re.match(r'^\d', b) or 'scurvepath' in b:
        return 'maybe'  # numbered dates and skip intervals, long gesture paths
    return 'relevant' if RELEVANT.search(b) else 'maybe'


def theme_of(b):
    for name, pat in THEMES:
        if re.search(pat, b):
            return name
    return 'Objects and tools'


def batches(relevant, first=15, size=55):
    """Group relevant families into batches of about 50, keeping each theme together where it fits."""
    by_theme = {}
    for b, th in relevant:
        by_theme.setdefault(th, []).append(b)
    out, mixed = [], []
    for th, names in sorted(by_theme.items(), key=lambda kv: -len(kv[1])):
        names.sort()
        if len(names) >= 30:
            k = max(1, round(len(names) / 50))
            per = -(-len(names) // k)
            for i in range(k):
                part = names[i * per:(i + 1) * per]
                out.append((th + (f' ({i + 1} of {k})' if k > 1 else ''), part))
        else:
            mixed.append((th, names))
    cur, label = [], []
    for th, names in mixed:
        if cur and len(cur) + len(names) > size:
            out.append(('Mixed: ' + ', '.join(label), cur)); cur, label = [], []
        cur += names; label.append(th)
    if cur:
        out.append(('Mixed: ' + ', '.join(label), cur))
    return [(first + i, t, n) for i, (t, n) in enumerate(out)]


def doc(sfj):
    fams = [f for f in sfj['families'] if f.get('scope')]
    c = Counter(f['scope'] for f in fams)
    rel = [(f['base'], f['theme']) for f in fams if f['scope'] == 'relevant']
    picked = sorted({f['batch'] for f in sfj['families'] if f.get('batch')})
    runs = []  # [first, last] runs of consecutive batch numbers: batches can land out of order
    for k in picked:
        if runs and k == runs[-1][1] + 1:
            runs[-1][1] = k
        else:
            runs.append([k, k])
    spans = [f'{a}–{b}' if b > a else str(a) for a, b in runs]
    spans = ', '.join(spans[:-1]) + ' and ' + spans[-1] if len(spans) > 1 else spans[0]
    # Number proposed batches after the first unbroken run of picked ones, skipping
    # numbers already used by a batch that landed out of order.
    free = (k for k in range(runs[0][1] + 1, 10**6) if k not in picked)
    plan = [(next(free), t, n) for _, t, n in batches(rel)]
    lines = ['<!-- Generated by tools/triage.py. Do not edit; change the rules or tools/triage-overrides.json. -->',
             '# Remaining SF Symbols families', '',
             f'Opal covers {sum(1 for f in sfj["families"] if f["status"] == "covered")} of {len(sfj["families"])} SF Symbols families '
             f'(batches {spans} picked). Of the {len(fams)} families still to draw:', '',
             f'- **Relevant: {c["relevant"]}**, ideas Admiral or Downballot use. They are grouped into the {len(plan)} proposed batches below.',
             f'- **Maybe: {c["maybe"]}**, possibly useful later: layout variants (insets, halves, thirds), numbered dates and intervals, and anything no rule recognised.',
             f'- **Twins: {c["twin"]}**, renamed copies of families Opal already covers (SF Symbols renamed `cursorarrow` to `pointer.arrow`, `doc` to `document`, `triangle` to `trianglehead` and `fill` to `filled`). Map them to the existing icon instead of drawing them again; each one\'s `theme` field names its covered twin.',
             f'- **Out of scope: {c["out"]}**: vehicles, figure poses, game controllers, Apple hardware, home appliances, health, sports and currency signs other than the dollar.', '',
             'To move a family, add it to `tools/triage-overrides.json` (for example `"tropicalstorm": "relevant"`) and run `python3 -I tools/triage.py`.', '',
             '## Proposed batches', '',
             '| Batch | Theme | Families |', '| --- | --- | --- |']
    lines += [f'| {k} | {t} | {len(n)} |' for k, t, n in plan]
    lines.append('')
    for k, t, n in plan:
        lines += [f'### Batch {k}: {t}', '', ', '.join(f'`{b}`' for b in n), '']
    twins = sorted((f['base'], f['theme']) for f in fams if f['scope'] == 'twin')
    lines += ['## Twins of covered families', '', '| Family | Same as |', '| --- | --- |'] + [f'| `{a}` | `{b}` |' for a, b in twins] + ['']
    for sc, title in (('maybe', 'Maybe'), ('out', 'Out of scope')):
        groups = Counter(f['base'].split('.')[0] for f in fams if f['scope'] == sc)
        lines += [f'## {title}, by first name part', '',
                  ', '.join(f'`{g}` {v}' for g, v in sorted(groups.items(), key=lambda kv: (-kv[1], kv[0]))), '']
    return '\n'.join(lines)


def main():
    check = '--check' in sys.argv
    overrides = json.load(open(OVERRIDES)) if os.path.exists(OVERRIDES) else {}
    sfj = json.load(open(SFJ))
    covered = {norm(f['base']): f['base'] for f in sfj['families'] if f['status'] == 'covered'}
    want = {}
    for f in sfj['families']:
        if f['status'] == 'todo' and not f.get('batch'):
            s = scope_of(f, overrides, covered)
            th = theme_of(f['base']) if s == 'relevant' else (covered[norm(f['base'])] if s == 'twin' else None)
            want[f['base']] = (s, th)
        else:
            want[f['base']] = (None, None)
    stale = [f['base'] for f in sfj['families'] if (f.get('scope'), f.get('theme')) != want[f['base']]]
    DOC = os.path.join(REPO, 'docs', 'triage.md')
    if check:
        if not stale and (not os.path.exists(DOC) or open(DOC).read() != doc(sfj)):
            stale = ['docs/triage.md']
        if stale:
            print(f'{len(stale)} families have out-of-date triage, e.g. {stale[:5]}. Run python3 -I tools/triage.py')
            sys.exit(1)
        print('Triage is up to date.')
        return
    for f in sfj['families']:
        f['scope'], f['theme'] = want[f['base']]
    json.dump(sfj, open(SFJ, 'w'), indent=1)
    rows = list(csv.DictReader(open(SFC, newline='')))
    for r in rows:
        r['scope'], r['theme'] = (v or '' for v in want[r['base']])
    with open(SFC, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    open(DOC, 'w').write(doc(sfj))
    c = Counter(s for s, _ in want.values() if s)
    t = Counter(th for s, th in want.values() if s == 'relevant')
    print(f"Todo families: {sum(c.values())}. Relevant {c['relevant']}, twins {c['twin']}, maybe {c['maybe']}, out of scope {c['out']}.")
    for k, v in t.most_common():
        print(f'  {v:4d}  {k}')


if __name__ == '__main__':
    main()
