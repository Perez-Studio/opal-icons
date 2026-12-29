"""Brand logos, redrawn as Opal line icons. Rules: 24 grid, 1.6 stroke, full shapes <= 18 units, centred, strokes >= 2.25 apart.

These have no SF Symbols family, so they sit in their own "brands" section instead of a numbered batch.
The marks belong to their owners: use them only to link to a profile on that service.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from opal_shapes import circ, rr  # noqa: E402

LI_F = rr(3.5, 3.5, 17, 17, 3)
LINKEDIN = LI_F + 'M8 11v5.5M8 7.75v.01M11.75 16.5V11M11.75 13.5a2.25 2.25 0 0 1 4.5 0v3'

CAT = ('c-2.9-.4-5.2-2-5.2-5.7 0-1.4.4-2.6 1.3-3.6-.4-1.2-.4-2.6.2-4 1.6 0 2.9.7 3.9 1.6a10.5 10.5 0 0 1 4.4 0'
       'c1-.9 2.3-1.6 3.9-1.6.6 1.4.6 2.8.2 4 .9 1 1.3 2.2 1.3 3.6 0 3.7-2.3 5.3-5.2 5.7')
GH_F = 'M9.6 16.9' + CAT + 'Z'
GITHUB = 'M9 20.5v-1.6c0-.8.2-1.5.6-2' + CAT + 'c.4.5.6 1.2.6 2v1.6M9 19c-2.4.6-3.3-1.2-4.8-2'

DR_F = circ(12, 12, 8.5)
# Each seam is split where it crosses another, so the crossings share an exact point.
DRIBBBLE = DR_F + ('M9.2 4C10.75 5.76 12.03 7.52 13.06 9.29C13.71 10.42 14.27 11.55 14.73 12.68C15.6 14.83 16.15 17 16.4 19.2'
                   'M3.6 10.8C6.86 10.93 10.12 10.58 13.06 9.29C14.81 8.53 16.44 7.43 17.9 5.9'
                   'M6.4 18.4C8.3 15.28 11.12 13.31 14.73 12.68C16.44 12.38 18.34 12.38 20.4 12.7')

X_F = 'M4 4h4.2L20 20h-4.2Z'
X = 'M4 4h4.2L13.07 10.6L20 20h-4.2L10.93 13.4ZM4.4 20l6.53-6.6M13.07 10.6 19.6 4'

I = {
    'logo-linkedin': ('LinkedIn logo', LI_F, LINKEDIN),
    'logo-github': ('GitHub logo', GH_F, GITHUB),
    'logo-dribbble': ('Dribbble logo', DR_F, DRIBBBLE),
    'logo-x': ('X logo', X_F, X),
}
out = os.path.join(HERE, 'brands_icons.json')
json.dump({'icons': {k: list(v) + [''] for k, v in I.items()}}, open(out, 'w'), indent=1)
print(len(I), 'icons ->', out)
