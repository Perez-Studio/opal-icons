"""Add a drawn batch to the repo data and rebuild both pages.

Usage:
  python3 -I tools/update.py drawn 14 "Section blurb for the Opal Icons page."
      Reads tools/batches/batch14_icons.json, writes svg/<name>.svg and adds the icons' metadata to icons.json, marks the
      batch's SF families covered in sf-symbols.json/.csv, and rewrites both pages in tools/pages.
  python3 -I tools/update.py section brands Brands "Section blurb for the Opal Icons page."
      Adds or refreshes a section with no SF Symbols families (such as brand logos) from tools/batches/brands_icons.json.
  python3 -I tools/update.py verify
      Checks that the pages' embedded data matches the repo JSON (no changes made).

The pages live in tools/pages and are published as-is (opal-icons.html, sf-symbols.html).
"""
import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import opal_data  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
PAGES = os.path.join(HERE, 'pages')
OPAL_PAGE = os.path.join(PAGES, 'opal-icons.html')
SF_PAGE = os.path.join(PAGES, 'sf-symbols.html')
ICONS = os.path.join(REPO, 'icons.json')
SFJ = os.path.join(REPO, 'sf-symbols.json')
SFC = os.path.join(REPO, 'sf-symbols.csv')
DATA_RE = re.compile(r'^const DATA = (.*);$', re.M)
D_RE = re.compile(r'^const D = (.*);$', re.M)


def page_data(icons):
    return {k: v for k, v in icons.items() if not re.fullmatch(r'batch\d+', k)}


def dumps(o):
    return json.dumps(o, separators=(',', ':'))


def load():
    return (opal_data.load(), json.load(open(SFJ)), open(OPAL_PAGE).read(), open(SF_PAGE).read())


def verify():
    icons, sfj, opal, sf = load()
    data = json.loads(DATA_RE.search(opal).group(1))
    d = json.loads(D_RE.search(sf).group(1))
    ok = data == page_data(icons)
    print('Opal page data matches icons.json:', ok)
    drawn = {i['name'] for i in icons['icons']}
    print('SF page drawings:', len(d['opal']), 'icons in icons.json:', len(drawn), 'missing:', sorted(drawn - set(d['opal']))[:10])
    st = {f['base']: f['status'] for f in sfj['families']}
    diff = [r['b'] for r in d['rows'] if st.get(r['b']) != r['s']]
    print('SF rows whose status differs from sf-symbols.json:', len(diff), diff[:10])
    return ok and not diff


def drawn(k, blurb):
    icons, sfj, opal, sf = load()
    cat = f'batch{k}'
    batch = json.load(open(os.path.join(HERE, 'batches', f'{cat}_icons.json')))['icons']
    picks = {p['name']: p for p in icons[cat]}
    assert set(batch) == set(picks), set(batch) ^ set(picks)

    # icons.json
    icons['icons'] = [i for i in icons['icons'] if i['category'] != cat]
    for name, (label, f, o, _sf) in batch.items():
        opal_data.write_svg(name, f, o)
        icons['icons'].append({'name': name, 'label': label, 'category': cat, 'status': 'draft', 'fill': f, 'stroke': o,
                               'sources': [f'Batch {k}'], 'note': f'Batch {k} draft, ready for design review'})
    opal_data.save_meta(json.loads(json.dumps(icons)))

    # sf-symbols.json and .csv
    fam_to_name = {p['sfFamily']: p['name'] for p in picks.values()}
    for fam in sfj['families']:
        if fam['base'] in fam_to_name:
            fam['status'] = 'covered'
            if fam_to_name[fam['base']] not in fam['opalDrawn']:
                fam['opalDrawn'].append(fam_to_name[fam['base']])
    json.dump(sfj, open(SFJ, 'w'), indent=1)
    rows = list(csv.DictReader(open(SFC, newline='')))
    for r in rows:
        if r['base'] in fam_to_name:
            r['status'] = 'covered'
            names = [x for x in r['opal_drawn'].split() if x]
            if fam_to_name[r['base']] not in names:
                names.append(fam_to_name[r['base']])
            r['opal_drawn'] = ' '.join(names)
    with open(SFC, 'w', newline='') as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)

    # Opal Icons page: data, section and category lists
    opal = DATA_RE.sub(lambda m: 'const DATA = ' + dumps(page_data(icons)) + ';', opal, count=1)
    if f'id="s-{cat}"' not in opal:
        # After the highest batch section below this one (batches can land out of order)
        prev = 'batch%d' % max(int(b) for b in re.findall(r'id="s-batch(\d+)"', opal) if int(b) < k)
        m = re.search(r'^.*id="s-%s".*$' % prev, opal, re.M)
        sec = (f'  <details class="sec" id="s-{cat}" data-key="{cat}" open><summary class="sec-head"><span class="chev" aria-hidden="true"></span>'
               f'<h2 id="h-{cat}">Batch {k} drafts <span class="cnt" id="c-{cat}"></span></h2><p>{blurb}</p></summary>'
               f'<div class="grid" id="g-{cat}"></div></details>')
        opal = opal[:m.end()] + '\n' + sec + opal[m.end():]
        n_lists = opal.count(f"'{prev}'")
        assert n_lists == 2, n_lists
        opal = opal.replace(f"'{prev}'", f"'{prev}', '{cat}'")
    open(OPAL_PAGE, 'w').write(opal)

    # SF Symbols page: rows, drawings and the batch tile
    d = json.loads(D_RE.search(sf).group(1))
    for r in d['rows']:
        if r['b'] in fam_to_name:
            r['s'] = 'covered'
            if fam_to_name[r['b']] not in r['od']:
                r['od'].append(fam_to_name[r['b']])
    for i in icons['icons']:
        d['opal'][i['name']] = [i['fill'], i['stroke']]
    sf = D_RE.sub(lambda m: 'const D = ' + dumps(d) + ';', sf, count=1)
    sf = sf.replace(f"'Batch {k} · Picked'", f"'Batch {k} · Drafts drawn'")
    sf = re.sub(r"The newest drawn batch opens first; Batch \d+ is picked and waiting to be drawn, so its rows have no drawings yet\.",
                'The newest batch opens first; the drafts still need a design review before they join the set.', sf)
    sf = re.sub(r"s: 'b\d+'", f"s: 'b{k}'", sf, count=1)
    key = re.search(r"sf-cov(\d+)", sf).group(1)
    sf = sf.replace(f'sf-cov{key}', f'sf-cov{int(key) + 1}')
    open(SF_PAGE, 'w').write(sf)
    cov = sum(1 for f in sfj['families'] if f['status'] == 'covered')
    todo = sum(1 for f in sfj['families'] if f['status'] == 'todo')
    print(f'Batch {k}: {len(batch)} icons. icons.json now {len(icons["icons"])} icons; SF covered {cov}, to draw {todo}.')


def section(cat, title, blurb):
    """Adds icons that have no SF Symbols family. The section sits after the mockups, ahead of the numbered batches."""
    icons, _, opal, sf = load()
    batch = json.load(open(os.path.join(HERE, 'batches', f'{cat}_icons.json')))['icons']
    taken = {i['name'] for i in icons['icons'] if i['category'] != cat} & set(batch)
    assert not taken, f'names already used: {taken}'
    status = {i['name']: i['status'] for i in icons['icons'] if i['category'] == cat}
    rest = [i for i in icons['icons'] if i['category'] != cat]
    new = []
    for name, (label, f, o, _sf) in batch.items():
        opal_data.write_svg(name, f, o)
        new.append({'name': name, 'label': label, 'category': cat, 'status': status.get(name, 'draft'), 'fill': f, 'stroke': o,
                    'sources': [title], 'note': f'{title} draft, ready for design review'})
    at = next(k for k, i in enumerate(rest) if i['category'] == 'batch1')
    icons['icons'] = rest[:at] + new + rest[at:]
    opal_data.save_meta(json.loads(json.dumps(icons)))

    opal = DATA_RE.sub(lambda m: 'const DATA = ' + dumps(page_data(icons)) + ';', opal, count=1)
    if f'id="s-{cat}"' not in opal:
        sec = (f'  <details class="sec" id="s-{cat}" data-key="{cat}" open><summary class="sec-head"><span class="chev" aria-hidden="true"></span>'
               f'<h2 id="h-{cat}">{title} <span class="cnt" id="c-{cat}"></span></h2><p>{blurb}</p></summary>'
               f'<div class="grid" id="g-{cat}"></div></details>\n')
        m = re.search(r'^.*id="s-batch1".*$', opal, re.M)
        opal = opal[:m.start()] + sec + opal[m.start():]
        assert opal.count("'batch1',") == 2, opal.count("'batch1',")
        opal = opal.replace("'batch1',", f"'{cat}', 'batch1',")
    open(OPAL_PAGE, 'w').write(opal)

    d = json.loads(D_RE.search(sf).group(1))
    for i in new:
        d['opal'][i['name']] = [i['fill'], i['stroke']]
    sf = D_RE.sub(lambda m: 'const D = ' + dumps(d) + ';', sf, count=1)
    open(SF_PAGE, 'w').write(sf)
    print(f'{title}: {len(batch)} icons. icons.json now {len(icons["icons"])} icons.')


if __name__ == '__main__':
    if sys.argv[1] == 'verify':
        sys.exit(0 if verify() else 1)
    if sys.argv[1] == 'section':
        section(*sys.argv[2:5])
    else:
        drawn(int(sys.argv[2]), sys.argv[3])
