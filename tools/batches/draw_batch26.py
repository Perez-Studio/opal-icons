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


# Budget: a donut chart in three pieces around a dollar sign, money split across categories.
BUDGET_F = circ(12, 12, 8.25)
BUDGET = (''.join(arc_seg(12, 12, 8.25, a + 10, b - 10) for a, b in ((-90, 60), (60, 165), (165, 270)))
          + dollar(12, 12, 8.5))

# Calculator: a body with a display and two rows of keys. Opal had none; drawn alongside budget.
CALC_F = rr(4.5, 3.5, 15, 17, 2.5)
CALCULATOR = (CALC_F + rr(7.5, 6, 9, 5, 1.25)
              + ''.join(f'M{x} {y}v.01' for y in (14.25, 17.5) for x in (8.5, 12, 15.5)))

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
CARD_OL_F = 'M3.5 7.5V5.5a2 2 0 0 1 2-2h11a2 2 0 0 1 2 2v2Z'  # tint the top band only
CARD_OVER = CARD_OL + 'M3.5 7.5h15M6.5 12.5h3' + TRI + TRI_MARK

# Savings: a jar with a lid and a dollar sign.
JAR_LID = rr(7, 3.5, 10, 2.75, 1)
JAR = ('M8.5 6.25v1.5c-2 .8-3 2.3-3 4.25v6.5a2 2 0 0 0 2 2h9a2 2 0 0 0 2-2V12c0-1.95-1-3.45-3-4.25v-1.5')
SAVINGS_F = JAR_LID + JAR + 'Z'
SAVINGS = JAR_LID + JAR + dollar(12, 14.5, 6.29)

# Loan: an open hand held out under a dollar sign.
CUFF = rr(3.5, 13.25, 2.5, 7.25, 1)
HAND = (CUFF + 'M6 14.25h5.25a1.4 1.4 0 0 1 0 2.8H9'
        + 'M6 19.5h7.5a3 3 0 0 0 2-.8l4.25-4a1.6 1.6 0 0 0-2.2-2.3l-2.1 1.9')
LOAN = HAND + dollar(12.5, 7.25, 8)
LOAN_F = CUFF

# Paycheck: a cheque with a dollar sign, the amount line and a signature line.
CHECK_F = rr(3.5, 5.5, 17, 13, 2)
PAYCHECK = CHECK_F + dollar(8, 12, 7) + 'M12 9.75h5.5M12 14.5h5.5'

# Statement: a page with a dollar sign and lines of amounts.
STATEMENT = PAGE_S + dollar(11.75, 13.5, 7.5)  # just the dollar sign: lines filled in at small sizes

# Money transfer: a dollar sign sent over an arc from one side to the other (send is an up arrow in a circle).
MT_C, MT_R = (11.25, 15), 7.25
MONEY_TRANSFER = T(arc_seg(*MT_C, MT_R, 180, 360) + arrowhead(pt(*MT_C, MT_R, 360), 90, 2.5)
                   + dollar(11.25, 15.5, 8), 1, -.15, -1.6)
MT_F = ''

# Personal care: an open hand with two sparkles.
HAND_O = C(S('stop-hand'), .74, -2.25, 2.4)
SPARKS = spark(17.75, 5.75, 2.5) + spark(20, 11, 1.25)
PERSONAL_CARE = HAND_O + SPARKS
PC_F = C(F('stop-hand'), .74, -2.25, 2.4)

# Net worth: a coin with a dollar sign resting on a stack of coins.
NW_STACK = rr(4, 13.5, 16, 3.5, 1.75) + rr(4, 17, 16, 3.5, 1.75)
NW_COIN = circ(12, 8.5, 5)
NW = NW_STACK + NW_COIN + dollar(12, 8.5, 5.5)
NW_F = NW_STACK + NW_COIN

I = {
    'budget': ('Budget', BUDGET_F, BUDGET),
    'calculator': ('Calculator', CALC_F, CALCULATOR),
    'cash-flow': ('Cash flow', '', CASH_FLOW),
    'recurring-bill': ('Recurring bill', BILL_F, RECURRING_BILL),
    'card-payoff': ('Card payoff', CARD_SM, CARD_PAYOFF),
    'card-over-limit': ('Card over limit', CARD_OL_F, CARD_OVER),
    'savings': ('Savings', SAVINGS_F, SAVINGS),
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
