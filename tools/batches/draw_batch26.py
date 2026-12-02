"""Batch 26 drawings: Hacienda money icons (issue #25).

Rules: 24 grid, 1.6 stroke, full shapes <= 18 units, centred, strokes >= 2.25 apart. Groups, tiles and cards keep the
12% tint; a card cut open for a badge keeps its tint on the closed part only.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from opal_shapes import n, circ, rr, T, C, pt, arc_seg, arrowhead, spark, S, F, PAGE, PAGE_S  # noqa: E402

REPO = os.path.dirname(os.path.dirname(HERE))
HINT = {b['name']: b['sf'] or '' for b in json.load(open(os.path.join(REPO, 'icons.json')))['batch26']}


def rounded_poly(pts, r):
    """Open polyline through pts with each inner corner rounded to radius r (clockwise turns). From draw_batch15."""
    d = f'M{n(pts[0][0])} {n(pts[0][1])}'
    for p, v, q in zip(pts, pts[1:], pts[2:]):
        a = math.atan2(p[1] - v[1], p[0] - v[0]); b = math.atan2(q[1] - v[1], q[0] - v[0])
        theta = abs((a - b + math.pi) % (2 * math.pi) - math.pi)
        t = r / math.tan(theta / 2)
        s0 = (v[0] + t * math.cos(a), v[1] + t * math.sin(a)); s1 = (v[0] + t * math.cos(b), v[1] + t * math.sin(b))
        d += f'L{n(s0[0])} {n(s0[1])}A{n(r)} {n(r)} 0 0 1 {n(s1[0])} {n(s1[1])}'
    return d + f'L{n(pts[-1][0])} {n(pts[-1][1])}'


# The dollar sign from `bank`, moved to centre on (12, 12): 6.29 tall with its stems, 4.27 without.
_BANK_DOL = 'M13.35 12.93' + S('bank').split('M13.35 12.93')[1]
_DOL = T(_BANK_DOL, 1, 0, -2.495)
_DOL_S = _DOL.split('M12 ')[0]  # the S curve alone


def dollar(cx, cy, h, stems=True):
    """Dollar sign centred on (cx, cy), h tall (stems included when drawn)."""
    if stems:
        return C(_DOL, h / 6.29, cx - 12, cy - 12)
    return C(_DOL_S, h / 4.27, cx - 12, cy - 12)


def arc_arrow(cx, cy, r, a0, a1, head=2.25):
    """Clockwise arc from a0 to a1 (degrees) with an arrowhead at a1."""
    return arc_seg(cx, cy, r, a0, a1) + arrowhead(pt(cx, cy, r, a1), a1 + 90, head)


# Budget: a dial in three segments with a dollar sign where the needle would be (performance has a needle).
G_C, G_R = (12, 13.6), 8.25
BUDGET_F = 'M%s %sA%s %s 0 1 1 %s %sZ' % (*map(n, pt(*G_C, G_R, 150)), n(G_R), n(G_R), *map(n, pt(*G_C, G_R, 30)))
BUDGET = (''.join(arc_seg(*G_C, G_R, a0, a1) for a0, a1 in ((150, 212), (231, 309), (328, 390)))
          + dollar(12, 13.6, 7))

# Cash flow: money in (up) and money out (down) either side of a dollar sign. swap is two horizontal arrows.
CASH_FLOW = ('M5.75 19.5V4.5' + arrowhead((5.75, 4.5), -90, 2.75) + 'M18.25 4.5v15' + arrowhead((18.25, 19.5), 90, 2.75)
             + dollar(12, 12, 11))

# Recurring bill: a bill with a zig-zag foot, cut open for a repeat badge at the lower right.
RB_C, RB_R = (16.75, 16.5), 3.75
BILL = 'M15.5 10.5V5.5a2 2 0 0 0-2-2h-8a2 2 0 0 0-2 2v15l2-1.5 2 1.5 2-1.5'
BILL_F = 'M15.5 10.5V5.5a2 2 0 0 0-2-2h-8a2 2 0 0 0-2 2v15l2-1.5 2 1.5 2-1.5L12.75 13.5Z'
BADGE = arc_arrow(*RB_C, RB_R, 200, 330, 2) + arc_arrow(*RB_C, RB_R, 20, 150, 2)
RECURRING_BILL = BILL + 'M6.5 8h6M6.5 11.5h4' + BADGE

# Card payoff: a small card inside two turning arrows (recurring-donation has a dollar sign inside).
PO_C, PO_R = (12, 12), 8
CARD_SM = rr(7.75, 9, 8.5, 6, 1.25)
CARD_PAYOFF = (arc_arrow(*PO_C, PO_R, 200, 320, 2.5) + arc_arrow(*PO_C, PO_R, 20, 140, 2.5)
               + CARD_SM + 'M7.75 11.4h8.5')

# Card over limit: the payment card, cut open for a warning triangle at the lower right.
TX, TY = 15.6, 15.6  # centre of the warning triangle: alert's triangle at 0.62
TRI = C(S('alert').split('M12 9.5')[0], .62, TX - 12, TY - 12.05)
TRI_MARK = f'M{n(TX)} {n(TY - 1.6)}v1.1M{n(TX)} {n(TY + 1.75)}v.01'
CARD_PTS = [(8.25, 16.5), (3.5, 16.5), (3.5, 3.5), (18.5, 3.5), (18.5, 8.75)]
CARD_OL = rounded_poly(CARD_PTS, 2)
CARD_OL_F = CARD_OL + 'L13 9.5Z'
CARD_OVER = CARD_OL + 'M3.5 7.5h15M6.5 12.5h3' + TRI + TRI_MARK

# Savings: a piggy bank with a coin dropping in.
P_C, P_RX, P_RY = (11.25, 14.25), 7, 4.5
_ex = lambda y, side=1: P_C[0] + side * P_RX * math.sqrt(1 - ((y - P_C[1]) / P_RY) ** 2)
_ey = lambda x, side=-1: P_C[1] + side * P_RY * math.sqrt(1 - ((x - P_C[0]) / P_RX) ** 2)
PIG_BODY = (f'M{n(_ex(12.5))} 12.5A{n(P_RX)} {n(P_RY)} 0 1 0 {n(_ex(16))} 16'
            f'H19.5a1 1 0 0 0 1-1v-1.5a1 1 0 0 0-1-1Z')
PIG = (PIG_BODY + f'M7.5 {n(_ey(7.5, 1) - .6)}V20.5M15.1 {n(_ey(15.1, 1) - .6)}V20.5'
       + f'M7.75 {n(_ey(7.75))}L8.25 8.25 10.75 {n(_ey(10.75))}' + 'M14.25 12.75v.01' + circ(14, 5.5, 2))
PIG, SAVINGS_F = T(PIG, 1, -.4), T(PIG_BODY + circ(14, 5.5, 2), 1, -.4)  # centre it

# Loan: an open hand held out under a coin.
COIN_L = circ(14, 7.5, 4) + dollar(14, 7.5, 3.45)
HAND = ('M3.5 14.5h3l3.75-.25h2.75a1.5 1.5 0 0 1 0 3H9.5'
        'M3.5 20h9.25l6.65-4.6a1.55 1.55 0 0 0-1.8-2.5L13.5 15.75')
LOAN = HAND + COIN_L
LOAN_F = circ(14, 7.5, 4)

# Paycheck: a cheque with a dollar sign, the amount line and a signature line.
CHECK_F = rr(3.5, 5.5, 17, 13, 2)
PAYCHECK = CHECK_F + dollar(8, 12, 7) + 'M12 9.75h5.5M12 14.5h5.5'

# Statement: a page with a dollar sign and lines of amounts.
STATEMENT = PAGE_S + dollar(8.75, 8.75, 4.5) + 'M8 13.5h7.5M8 17h7.5'

# Money transfer: a coin with a dollar sign and an arrow sending it on.
MT_C, MT_R = (8.75, 12), 5.25
MONEY_TRANSFER = circ(*MT_C, MT_R) + dollar(*MT_C, 5.6) + 'M16.5 12h4' + arrowhead((20.5, 12), 0, 3)
MT_F = circ(*MT_C, MT_R)

# Personal care: an open hand with two sparkles.
HAND_O = C(S('stop-hand'), .74, -2.25, 2.4)
SPARKS = spark(17.75, 5.75, 2.5) + spark(20, 11, 1.25)
PERSONAL_CARE = HAND_O + SPARKS
PC_F = C(F('stop-hand'), .74, -2.25, 2.4)

# Net worth: a balance whose post is the dollar sign's stem.
PANS = 'M3.5 12.75a2.25 2.25 0 0 0 4.5 0M16 12.75a2.25 2.25 0 0 0 4.5 0'  # open bowls: the strings meet the rims
NW = ('M12 4.25v15.25M8.5 19.5h7M4 6.25h16'
      'M5.75 6.25 3.5 12.75M5.75 6.25 8 12.75M18.25 6.25 16 12.75M18.25 6.25l2.25 6.5'
      + PANS + dollar(12, 12.75, 5, stems=False))
NW_F = PANS.replace('0 0 4.5 0', '0 0 4.5 0Z')

I = {
    'budget': ('Budget', BUDGET_F, BUDGET),
    'cash-flow': ('Cash flow', '', CASH_FLOW),
    'recurring-bill': ('Recurring bill', BILL_F, RECURRING_BILL),
    'card-payoff': ('Card payoff', CARD_SM, CARD_PAYOFF),
    'card-over-limit': ('Card over limit', CARD_OL_F, CARD_OVER),
    'savings': ('Savings', SAVINGS_F, PIG),
    'loan': ('Loan', LOAN_F, LOAN),
    'paycheck': ('Paycheck', CHECK_F, PAYCHECK),
    'statement': ('Statement', PAGE, STATEMENT),
    'money-transfer': ('Money transfer', MT_F, MONEY_TRANSFER),
    'personal-care': ('Personal care', PC_F, PERSONAL_CARE),
    'net-worth': ('Net worth', NW_F, NW),
}
assert set(I) == set(HINT), set(I) ^ set(HINT)
out = os.path.join(HERE, 'batch26_icons.json')
json.dump({'icons': {k: list(v) + [HINT[k]] for k, v in I.items()}}, open(out, 'w'), indent=1)
print(len(I), 'icons ->', out)
