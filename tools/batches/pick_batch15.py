"""Batch 15 picks: Windows, layout and pointer (1 of 2), from issue #5 and docs/triage.md.

Records the kept families as `batch15` in icons.json, sets batch/batchName (and the CSV's product and why) in
sf-symbols.json/.csv, and files the dropped families in tools/triage-overrides.json. Safe to run again.
Afterwards run `python3 -I tools/triage.py`.
"""
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
REPO = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
import opal_data  # noqa: E402

K = 15

# (name, sfFamily, sf, product, why)
PICKS = [
    ('install-failed', 'arrow.down.app.dashed.trianglebadge.exclamationmark',
     'arrow.down.app.dashed.trianglebadge.exclamationmark', 'Admiral', 'Install failed'),
    ('typing-focus', 'cursor.rays', 'cursor.rays', 'Admiral', 'Where the agent will type'),
    ('drag-between', 'cursorarrow.and.square.on', 'cursorarrow.and.square.on.square.dashed', 'Admiral',
     'Drag between windows'),
    ('resize-corner', 'cursorarrow.resize.north.east.south.east', 'cursorarrow.resize.north.east.south.east', 'Admiral',
     'Drag a window corner'),
    ('snap-window', 'interface.window.on', 'interface.window.on.rectangle.dashed', 'Admiral', 'Move a window into place'),
    ('private-sessions', 'lock.rectangle.stack', 'lock.rectangle.stack', 'Admiral', 'Sessions kept private'),
    ('show-toolbar', 'menubar.arrow.down', 'menubar.arrow.down.rectangle', 'Admiral', 'Show the toolbar'),
    ('hide-toolbar', 'menubar.arrow.up', 'menubar.arrow.up.rectangle', 'Admiral', 'Hide the toolbar'),
    ('close-mini-window', 'pip.remove', 'pip.remove', 'Admiral', 'Close the mini window'),
    ('pointer-off', 'pointer.arrow.ipad', 'pointer.arrow.ipad.slash', 'Admiral', 'Agent let go of the pointer'),
    ('workspace-chat', 'rectangle.3.group.bubble', 'rectangle.3.group.bubble', 'Admiral', 'Chat about a workspace'),
    ('share-contact', 'arrow.up.and.person.rectangle.turn.right', 'arrow.up.and.person.rectangle.turn.right',
     'Downballot', 'Pass a voter to a teammate'),
    ('multiple-choice', 'circle.grid.2x2.topleft.checkmark.filled', 'circle.grid.2x2.topleft.checkmark.filled',
     'Downballot', 'Survey question'),
    ('teams', 'person.2.square.stack', 'person.2.square.stack', 'Downballot', 'Volunteer teams'),
    ('email-contact', 'person.crop.square.filled.and.at', 'person.crop.square.filled.and.at.rectangle', 'Downballot',
     "Voter's email"),
    ('duplicate-contact', 'person.crop.square.on.square.angled', 'person.crop.square.on.square.angled', 'Downballot',
     'Possible duplicate record'),
    ('water-main', 'pipe.and.drop', 'pipe.and.drop', 'Downballot', 'Water and sewer issue tag'),
    ('video-library', 'play.square.stack', 'play.square.stack', 'Downballot', 'Campaign videos'),
    ('fit-to-frame', 'rectangle.arrowtriangle.2.inward', 'rectangle.arrowtriangle.2.inward', 'Shared', 'Scale to fit'),
    ('fill-frame', 'rectangle.arrowtriangle.2.outward', 'rectangle.arrowtriangle.2.outward', 'Shared', 'Scale to fill'),
    ('rows', 'rectangle.grid.1x3', 'rectangle.grid.1x3', 'Shared', 'Stacked rows layout'),
    ('grid-3x2', 'rectangle.grid.3x2', 'rectangle.grid.3x2', 'Shared', 'Six-tile layout'),
]

# Dropped families and why. "out": Opal already has the idea, or neither product needs it.
# "maybe": a plausible idea nobody needs yet.
DROPS = {
    'arrow.trianglehead.rectanglepath': ('out', 'same as repeat and loop'),
    'arrow.up.and.person.rectangle.turn.left': ('out', 'mirror of share-contact'),
    'interface.window.and.pointer.arrow': ('out', 'same as computer-use'),
    'keyboard.chevron.compact.left': ('out', 'iPad keyboard control'),
    'keyboard.interface.window': ('out', 'same as shortcuts'),
    'keyboard.onehanded.left': ('out', 'iPhone keyboard mode'),
    'keyboard.onehanded.right': ('out', 'iPhone keyboard mode'),
    'macwindow.on': ('out', 'same as snap-window'),
    'person.2.crop.square.stack': ('out', 'same as teams'),
    'person.crop.square.fill.and.at': ('out', 'older name of email-contact'),
    'photo.on.rectangle.angled': ('out', 'same as gallery and stacked-cards'),
    'pointer.arrow.and.square.on': ('out', 'renamed drag-between'),
    'pointer.arrow.ipad.and.square.on': ('out', 'same as drag-between'),
    'pointer.arrow.ipad.rays': ('out', 'same as cursor-highlight'),
    'rectangle.3.group.bubble.left': ('out', 'mirror of workspace-chat'),
    'rectangle.and.arrow.up.right.and.arrow.down.left': ('out', 'same as expand-panel'),
    'rectangle.and.hand.point.up.left.filled': ('out', 'same as kiosk'),
    'rectangle.filled.and.hand.point.up.left': ('out', 'same as kiosk'),
    'rectangle.grid.1x2': ('out', 'same as split-horizontal'),
    'rectangle.grid.3x1': ('out', 'same as columns'),
    'app.gift': ('maybe', 'gifting an app'),
    'app.grid.2x2.and.person': ('maybe', 'apps for a person'),
    'appwindow.swipe': ('maybe', 'swipe between windows'),
    'hand.raised.square.on': ('maybe', 'blocked content'),
    'lock.rectangle.on': ('maybe', 'close to private-sessions'),
    'lock.square.stack': ('maybe', 'close to private-sessions'),
    'play.rectangle.on': ('maybe', 'close to video-library'),
    'rectangle.3.offgrid.bubble.left': ('maybe', 'close to workspace-chat'),
}


def main():
    meta = opal_data.load_meta()
    sfp, csvp, ovp = (os.path.join(REPO, 'sf-symbols.json'), os.path.join(REPO, 'sf-symbols.csv'),
                      os.path.join(TOOLS, 'triage-overrides.json'))
    sfj = json.load(open(sfp))
    fams = {f['base']: f for f in sfj['families']}

    # Sanity: names are new, families are undrawn, and every family is either picked or dropped exactly once.
    taken = {i['name'] for i in meta['icons']} | {a['alias'] for a in meta['aliases']}
    for name, fam, sf, *_ in PICKS:
        assert name not in taken, f'{name} is already an Opal icon or alias'
        assert fams[fam]['status'] == 'todo', fam
        assert sf in [v['name'] for v in fams[fam]['variants']], sf
    picked = [p[1] for p in PICKS]
    assert len(set(picked)) == len(picked) and not set(picked) & set(DROPS)
    assert len({p[0] for p in PICKS}) == len(PICKS)

    # icons.json: batch15 straight after batch14
    rec = [dict(zip(('name', 'sfFamily', 'sf', 'product', 'why'), p)) for p in PICKS]
    items = [(k, v) for k, v in meta.items() if k != f'batch{K}']
    at = next(i for i, (k, _) in enumerate(items) if k == f'batch{K - 1}') + 1
    meta = dict(items[:at] + [(f'batch{K}', rec)] + items[at:])
    opal_data.save_meta(meta)

    # sf-symbols.json and .csv
    by_fam = {p[1]: p for p in PICKS}
    for f in sfj['families']:
        if f['base'] in by_fam:
            f['batch'], f['batchName'] = K, by_fam[f['base']][0]
    json.dump(sfj, open(sfp, 'w'), indent=1)
    rows = list(csv.DictReader(open(csvp, newline='')))
    for r in rows:
        if r['base'] in by_fam:
            name, _, _, product, why = by_fam[r['base']]
            r.update(batch=str(K), opal_name=name, product=product, why=why)
    with open(csvp, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # triage overrides
    ov = json.load(open(ovp)) if os.path.exists(ovp) else {}
    ov.update({b: scope for b, (scope, _) in DROPS.items()})
    json.dump(dict(sorted(ov.items())), open(ovp, 'w'), indent=1)
    open(ovp, 'a').write('\n')

    print(f'Batch {K}: picked {len(PICKS)}, dropped {len(DROPS)} '
          f'({sum(1 for s, _ in DROPS.values() if s == "out")} out, {sum(1 for s, _ in DROPS.values() if s == "maybe")} maybe).')


if __name__ == '__main__':
    main()
