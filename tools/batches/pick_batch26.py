"""Batch 26 picks: Hacienda money icons, from issue #25.

Hacienda (the household budget tool) draws its icons from Opal. Eleven of its uses have only a stand-in today, and the
issue adds `net-worth` as a nice-to-have; `calculator` came out of the budget review. Three of the twelve match an SF Symbols family; the rest are custom
(`sfFamily: null`).

Records the picks as `batch26` in icons.json, sets batch/batchName (and the CSV's product and why) on the four
families in sf-symbols.json/.csv, and marks them as picked on the SF Symbols page. Also records every Opal icon
Hacienda uses as an alias with `usedIn: "Hacienda"`: `ok` where the icon works as is, `weak` with `replaceWith` where
it is a stand-in for one of these picks. Safe to run again.
"""
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.dirname(HERE)
REPO = os.path.dirname(TOOLS)
sys.path.insert(0, TOOLS)
import opal_data  # noqa: E402

K = 26
SF_PAGE = os.path.join(TOOLS, 'pages', 'sf-symbols.html')

# (name, sfFamily, sf, product, why). Each replaces the stand-in named in issue #25.
PICKS = [
    ('budget', None, None, 'Hacienda', 'Budget tab (stand-in: adjust)'),  # a donut chart, not the dollar gauge
    ('calculator', None, None, 'Hacienda', 'Planning amounts; drawn as a second budget idea'),
    ('cash-flow', None, None, 'Hacienda', 'Money in and out over a month (stand-in: swap)'),
    ('recurring-bill', None, None, 'Hacienda', 'Recurring bills tab and checklist (stand-in: done-list)'),
    ('card-payoff', 'creditcard.arrow.trianglehead.2.clockwise.rotate.90',
     'creditcard.arrow.trianglehead.2.clockwise.rotate.90', 'Hacienda', 'Paying down card debt (stand-in: payment)'),
    ('card-over-limit', 'creditcard.trianglebadge.exclamationmark', 'creditcard.trianglebadge.exclamationmark',
     'Hacienda', 'Card at or over its limit (no stand-in)'),
    ('savings', None, None, 'Hacienda', 'Savings accounts (stand-in: bank)'),
    ('loan', None, None, 'Hacienda', 'Loan accounts and loan payments (stand-in: bank)'),
    ('paycheck', None, None, 'Hacienda', 'Income rows and the next paycheck (no stand-in)'),
    ('statement', None, None, 'Hacienda', 'Add statements tab (stand-in: import-file)'),
    ('money-transfer', None, None, 'Hacienda', 'Money transfers category (stand-in: send)'),
    ('personal-care', 'hands.sparkles', 'hands.sparkles', 'Hacienda', 'Personal care category (stand-in: sparkles)'),
    ('net-worth', None, None, 'Hacienda', 'Net total on the Accounts tab (no stand-in)'),
]

# Hacienda's name for a use -> the Opal icon it uses today. All work as is (issue #25).
ALIASES_OK = [
    ('logo', 'wallet'), ('accounts', 'bank'), ('transactions', 'receipt'), ('categories', 'tag'), ('housing', 'home'),
    ('utilities', 'energy'), ('groceries', 'basket'), ('dining out', 'food'), ('insurance', 'insurance'),
    ('shopping', 'store'), ('subscriptions', 'repeat'), ('software', 'laptop'), ('health', 'public-health'),
    ('kids and baby', 'childcare'), ('entertainment', 'film'), ('travel', 'travel'), ('gift', 'gift'),
    ('fees and interest', 'percent'), ('other', 'more'), ('close', 'close'), ('add', 'add'), ('back', 'arrow-left'),
    ('forward', 'arrow-right'), ('dashboard', 'performance'), ('transportation', 'drive'),
]
# Stand-ins until the drafts above are reviewed: (use, stand-in, replaceWith)
ALIASES_WEAK = [
    ('budget tab', 'adjust', 'budget'), ('cash flow', 'swap', 'cash-flow'),
    ('recurring bills', 'done-list', 'recurring-bill'), ('card payoff', 'payment', 'card-payoff'),
    ('savings accounts', 'bank', 'savings'), ('loans', 'bank', 'loan'), ('add statements', 'import-file', 'statement'),
    ('money transfers', 'send', 'money-transfer'), ('personal care', 'sparkles', 'personal-care'),
]


def main():
    meta = opal_data.load_meta()
    sfp, csvp = os.path.join(REPO, 'sf-symbols.json'), os.path.join(REPO, 'sf-symbols.csv')
    sfj = json.load(open(sfp))
    fams = {f['base']: f for f in sfj['families']}

    # Sanity: names are new and families are undrawn.
    taken = {i['name'] for i in meta['icons']} | {a['alias'] for a in meta['aliases'] if a.get('usedIn') != 'Hacienda'}
    for name, fam, sf, *_ in PICKS:
        assert name not in taken, f'{name} is already an Opal icon or alias'
        if fam:
            assert fams[fam]['status'] == 'todo', fam
            assert sf in [v['name'] for v in fams[fam]['variants']], sf
    assert len({p[0] for p in PICKS}) == len(PICKS)
    by_fam = {p[1]: p for p in PICKS if p[1]}

    # icons.json: batch26 straight after the highest batch below it
    rec = [dict(zip(('name', 'sfFamily', 'sf', 'product', 'why'), p)) for p in PICKS]
    items = [(k, v) for k, v in meta.items() if k != f'batch{K}']
    prev = max((int(k[5:]) for k, _ in items if re.fullmatch(r'batch\d+', k) and int(k[5:]) < K))
    at = next(i for i, (k, _) in enumerate(items) if k == f'batch{prev}') + 1
    meta = dict(items[:at] + [(f'batch{K}', rec)] + items[at:])

    # Hacienda aliases
    drawn = {i['name'] for i in meta['icons']}
    assert all(i in drawn for _, i in ALIASES_OK) and all(i in drawn for _, i, _ in ALIASES_WEAK)
    assert {r for *_, r in ALIASES_WEAK} <= {p[0] for p in PICKS}
    meta['aliases'] = ([a for a in meta['aliases'] if a.get('usedIn') != 'Hacienda']
                       + [{'alias': a, 'icon': i, 'usedIn': 'Hacienda', 'verdict': 'ok'} for a, i in ALIASES_OK]
                       + [{'alias': a, 'icon': i, 'usedIn': 'Hacienda', 'verdict': 'weak', 'replaceWith': r}
                          for a, i, r in ALIASES_WEAK])
    opal_data.save_meta(meta)

    # sf-symbols.json and .csv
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

    # SF Symbols page: mark the picked rows and add the batch tile (update.py drawn renames it to "Drafts drawn")
    page = open(SF_PAGE).read()
    m = re.search(r'^const D = (.*);$', page, re.M)
    d = json.loads(m.group(1))
    for r in d['rows']:
        if r['b'] in by_fam:
            name, _, _, product, why = by_fam[r['b']]
            r['b1'] = {'n': name, 'p': product, 'w': why, 'new': 1, 'k': K}
    page = page[:m.start(1)] + json.dumps(d, separators=(',', ':')) + page[m.end(1):]
    tile = f"['b{K}', D.rows.filter(r => r.b1 && r.b1.k === {K}).length, 'Batch {K} · Picked']"
    if f"['b{K}'," not in page:
        last = max(int(k) for k in re.findall(r"\['b(\d+)', D\.rows\.filter", page))
        page = re.sub(r"(\['b%d', D\.rows\.filter[^\]]*\])" % last, lambda mm: mm.group(1) + ', ' + tile, page, count=1)
    # the batch filter only knew batches 1-14
    page = page.replace("/^b([1-9]|1[0-4])$/", "/^b\\d+$/")
    open(SF_PAGE, 'w').write(page)

    print(f'Batch {K}: picked {len(PICKS)} ({len(by_fam)} with an SF Symbols family); '
          f'{len(ALIASES_OK) + len(ALIASES_WEAK)} Hacienda aliases.')


if __name__ == '__main__':
    main()
