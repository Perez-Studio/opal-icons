"""Batch 14 drawings. Rules: 24 grid, 1.6 stroke, full shapes <= 18 units, centred, strokes >= 2.25 apart."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
from opal_shapes import (n, circ, rr, rotate, transform, star, T, C, pt, arc_seg, spark, arrowhead,  # noqa: E402
                         dots_ring, ICONS, S, F, PAGE, PAGE_S, CURSOR, FRAME)

REPO = os.path.dirname(os.path.dirname(HERE))
HINT = {b['name']: b['sf'] for b in json.load(open(os.path.join(REPO, 'icons.json')))['batch14']}


def star5(cx, cy, ro, ri):
    p = [pt(cx, cy, ro if i % 2 == 0 else ri, -90 + 36 * i) for i in range(10)]
    return 'M' + 'L'.join(f'{n(x)} {n(y)}' for x, y in p) + 'Z'


def edge_dots(x0, y0, x1, y1, k):
    pts = set()
    for i in range(k + 1):
        t = i / k
        pts |= {(x0 + (x1 - x0) * t, y0), (x0 + (x1 - x0) * t, y1), (x0, y0 + (y1 - y0) * t), (x1, y0 + (y1 - y0) * t)}
    return ''.join(f'M{n(x)} {n(y)}v.01' for x, y in sorted(pts))


CORNERS = S('scan').rsplit('M7 12h10', 1)[0]
CURS = lambda s, x, y: T(CURSOR, s, x - 6.5 * s, y - 4 * s)

# Admiral
FOCUS_DOT = circ(12, 12, 2)
STEP_CUR = CURS(.5, 12.25, 8)
STEP = FRAME + 'M7 8v.01M7 12v.01M7 16v.01M10 8v8' + STEP_CUR
NDRIVE_F = rr(4, 5, 16, 8, 2)
NDRIVE = NDRIVE_F + 'M7 9h4M17 9v.01M12 13v5.5M3.5 18.5h17'
KEY = circ(9.5, 12, 2.25) + 'M11.75 12h5M15.5 12v2.25'
LAPTOP = S('laptop')
LT_SCREEN = rr(5, 4, 14, 11, 1.5)
UNLOCK = T(LT_SCREEN + 'M3.5 18.5h17' + rr(9.5, 9, 5, 3.25, 1) + 'M10.5 9V8a1.5 1.5 0 0 1 2.9-.55', 1, 0, .8)
LOCK_F = rr(5, 10.5, 14, 10, 2)
LOCKW = LOCK_F + 'M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5M12 12.9v3M12 18.15v.01'
TOWER_F = rr(13, 3.5, 7, 17, 1.5) + rr(3.5, 5, 7.25, 7, 1)
TOWER = TOWER_F + 'M7.13 12v3M5 15h4.25M15.5 7h2M16.5 16.5v.01'
PIPSWAP = FRAME + rr(12, 12, 6, 5, 1) + 'M7 11.5a3.5 3.5 0 0 1 3.5-3.5H12M10.75 6.75 12 8l-1.25 1.25'
RUN_TRI = 'M10.5 7.5v5.5l4.5-2.75Z'
CLIP = 'M15 9v6a3 3 0 0 1-6 0V8.5a1.5 1.5 0 0 1 3 0V14'
ATTACH = edge_dots(3.5, 3.5, 20.5, 20.5, 5) + CLIP
SHAREBOX = 'M8.5 9H7a1.5 1.5 0 0 0-1.5 1.5v8A1.5 1.5 0 0 0 7 20h10a1.5 1.5 0 0 0 1.5-1.5v-8A1.5 1.5 0 0 0 17 9h-1.5'
FOLDER_S = 'M4 6a1.5 1.5 0 0 1 1.5-1.5h3l1.75 2h8.25a1.5 1.5 0 0 1 1.5 1.5V14a1.5 1.5 0 0 1-1.5 1.5h-13A1.5 1.5 0 0 1 4 14Z'
WDOC_F = rr(4, 3.5, 9.5, 17, 2) + 'M16 16V5a1 1 0 0 1 1-1h1.5a1 1 0 0 1 1 1v11Z'
WDOC = WDOC_F + 'M6.75 8h4M6.75 11.5h4M6.75 15h2.5M16 16l1.75 3.5L19.5 16M16 6.75h3.5'
PEN_F = 'M15.6 3.9a2.1 2.1 0 0 1 3 3L8.5 17l-4 1 1-4Z'
PENMORE = PEN_F + 'M13.8 5.7l3 3M13 19.5v.01M16 19.5v.01M19 19.5v.01'
SCREEN_F = rr(3.5, 5, 17, 10, 2)
SPEAKER = 'M4.5 9.5h3l4.5-4v13l-4.5-4h-3a1 1 0 0 1-1-1v-3a1 1 0 0 1 1-1Z'
AUDIOW = T(SPEAKER + 'M16.5 7.5v5.5M16.5 16.5v.01', 1, 1.4, 0)

# Downballot
CLOUD = 'M8.5 19.5a3.5 3.5 0 0 1-.6-6.95A5 5 0 0 1 17.6 11.6 4 4 0 0 1 17 19.5Z'
SUN_PC = circ(9, 9, 2.75)
PCLOUD = SUN_PC + CLOUD + ''.join(f'M{n(pt(9, 9, 5, a)[0])} {n(pt(9, 9, 5, a)[1])}L{n(pt(9, 9, 6.25, a)[0])} {n(pt(9, 9, 6.25, a)[1])}' for a in (180, 225, 270, 315))
WCLOUD = T(F('weather'), 1, 0, -.65)
HRAIN = WCLOUD + T('M7.5 16.5l-1.25 3M11 16.5l-1.25 3M14.5 16.5l-1.25 3M18 16.5l-1.25 3', 1, 0, .85)
RAYS = ''.join(f'M{n(pt(12, 15, 7.25, a)[0])} {n(pt(12, 15, 7.25, a)[1])}L{n(pt(12, 15, 9, a)[0])} {n(pt(12, 15, 9, a)[1])}' for a in (-90, -135, -45))
SUNRISE_F = 'M7 15a5 5 0 0 1 10 0Z'
SUNRISE = SUNRISE_F + 'M3.5 15h17M7 18.5h10' + RAYS
RAINBOW = arc_seg(12, 16, 8.25, 180, 360) + arc_seg(12, 16, 5.75, 180, 360) + arc_seg(12, 16, 3.25, 180, 360)
GUITAR_BODY = 'M12 7.5a3 3 0 0 1 2.6 4.5 4 4 0 1 1-5.2 0A3 3 0 0 1 12 7.5Z'
GUITAR_V = GUITAR_BODY + circ(12, 15.04, 1.25) + 'M12 7.5V2M10.75 2h2.5'
GUITAR_F = rotate(GUITAR_BODY, 40, tx=-.72, ty=1.07)
GUITAR = rotate(GUITAR_V, 40, tx=-.72, ty=1.07)
SKATE_F = circ(7.5, 15, 1.75) + circ(16.5, 15, 1.75)
SKATE = T('M3.5 9.5c0 1 .5 1.5 1.5 1.5h14c1 0 1.5-.5 1.5-1.5' + SKATE_F, 1, 0, -1)
COURT_F = rr(3.5, 5, 17, 14, 1.5)
COURT = COURT_F + 'M12 5v14' + circ(12, 12, 2.75) + 'M3.5 9.5h3v5h-3M20.5 9.5h-3v5h3'
TRUCK_F = 'M4.5 6h9a1 1 0 0 1 1 1v2h3.5l2.5 3v4h-17V7a1 1 0 0 1 1-1Z'
TRUCK = T(TRUCK_F + 'M14.5 9v4.5' + circ(7.5, 17.5, 1.75) + circ(16.5, 17.5, 1.75), 1, 0, -.6)
EXT_F = rr(8, 8, 7, 12.5, 2.5)
EXT = T(EXT_F + 'M11.5 8V5M9 5h5.5M14.5 5c2 0 3 1 3 3v3M8 11.5h7', 1, -.75, -.75)
TORCH_F = 'M7.5 3.5h9l-2 5h-5Z' + rr(9.5, 8.5, 5, 12, 1.5)
TORCH = TORCH_F + 'M12 12v2M4 8.5l16 11'
SPOON_F = 'M12 11a3.5 4.5 0 1 1 0 9 3.5 4.5 0 0 1 0-9Z'
SPOON = rotate(SPOON_F + 'M12 11V3', 40)
MASK_F = rr(6, 7.5, 12, 9, 2)
MASK = MASK_F + 'M8.5 10.5h7M8.5 13.5h7M6 9.5c-1.75 0-2.5 1-2.5 2.5s.75 2.5 2.5 2.5M18 9.5c1.75 0 2.5 1 2.5 2.5s-.75 2.5-2.5 2.5'
EV_BODY = rr(4, 3.5, 10, 17, 2)
EV_BOLT = 'M9.25 7 6.75 12H9.5l-.75 5 2.5-5.5H8.5Z'
EV = EV_BODY + EV_BOLT + 'M14 9h1.5a2 2 0 0 1 2 2v5.5a1.5 1.5 0 0 0 3 0V8.5'
ROAD = 'M4 20.5 9 3.5M20 20.5 15 3.5M12 18v2.5M12 12.5V15M12 7.5v2M12 3.5v1'
QB = 'M5.5 4.5h13a2 2 0 0 1 2 2V15a2 2 0 0 1-2 2H10l-4 3.5V17h-.5a2 2 0 0 1-2-2V6.5a2 2 0 0 1 2-2Z'
QUOTES = circ(9, 12, 1.5) + 'M7.5 12c0-2 1-3.5 3-4.25' + circ(15, 12, 1.5) + 'M13.5 12c0-2 1-3.5 3-4.25'
SKIS = rotate('M3.5 10h15c1.5 0 2-1 2-2M3.5 14.5h15c1.5 0 2-1 2-2', -30)
MOTO_F = circ(6.1, 15.5, 2.9) + circ(17.9, 15.5, 2.9)
MOTO_TANK = 'M9.5 10.5h4.25l-.75 2h-2.5Z'
MOTO = T(MOTO_F + 'M6.1 15.5 9.5 10.5' + MOTO_TANK + 'M13.75 10.5l1.75-3h2M15.5 7.5l2.4 8', 1, 0, -1)
GLASS_F = T(rr(3.5, 9, 7, 6, 2) + rr(13.5, 9, 7, 6, 2), 1, 0, 1.25)
GLASSES = GLASS_F + T('M10.5 11.5c1-1 2-1 3 0M5.5 9 4.5 6.5M18.5 9l1-2.5', 1, 0, 1.25)

# Shared
AT = C('M14 12v1a1.75 1.75 0 0 0 3.5 0V12a5.5 5.5 0 1 0-2.2 4.4' + circ(12, 12, 2), .9)
ENV_F = rr(3.5, 5, 12, 9.5, 1.5)
SMAIL = ENV_F + 'M3.5 6.5l6 4.25 6-4.25' + circ(16.5, 16, 3) + 'M18.6 18.1l1.9 1.9'
STOP = ('M8.5 12V6a1.5 1.5 0 0 1 3 0v5.5V5a1.5 1.5 0 0 1 3 0v6.5V6a1.5 1.5 0 0 1 3 0v6.5V8a1.5 1.5 0 0 1 3 0v7.5'
        'c0 3-2.4 5-5.5 5h-2c-1.9 0-3.1-.7-4.2-2l-3.3-4a1.4 1.4 0 0 1 2.1-1.8L8.5 15Z')
ANG_A = math.degrees(math.atan2(-13.5, 11))
ANGLE = T('M4 19.5h16M4 19.5 15 6' + arc_seg(4, 19.5, 6, ANG_A, 0), 1, 0, -.75)
BOOK_F = rr(5, 3.5, 14, 17, 2)
BOOK = BOOK_F + 'M8 3.5v17M11 8h5M11 11h5'
BD_HEAD = arrowhead((18, 12.5), math.degrees(math.atan2(7.5, 11)), 3)
BARSD = 'M6 19.5V8M10 19.5V11M14 19.5v-4M18 19.5v-2.5M3.5 19.5h17M7 5 18 12.5' + BD_HEAD
SIDEB = 'M5.5 3.5v17M5.5 7h9M5.5 12h13M5.5 17h6'
CLIPB = S('clipboard').split('M8.5 11h7')[0]
CHREP = CLIPB + 'M8 16.5l2.5-3 2 1.5 3.5-4'


def hexo(cx, cy, r=4):
    p = [pt(cx, cy, r, -90 + 60 * i) for i in range(6)]
    return 'M' + 'L'.join(f'{n(x)} {n(y)}' for x, y in p) + 'Z'


HEX = T(hexo(12, 8.5) + hexo(12 - 3.464, 14.5) + hexo(12 + 3.464, 14.5), 1, 0, .5)
LOUPE_F = circ(11, 11, 7)
LOUPE = LOUPE_F + circ(11, 11, 4.5) + 'M15.95 15.95l4 4'
PYR_F = 'M12 3.5 20.5 19.5h-17Z'
PYR = PYR_F + 'M8.81 9.5h6.38M6.16 14.5h11.68'
STAR_F = star5(12, 12, 3.5, 1.5)
FEAT = STAR_F + 'M3.5 12h2.75M17.75 12h2.75'
FIST_F = 'M6 9.5h4l2 2h7.5a1.25 1.25 0 0 1 0 2.5h-5a1.25 1.25 0 0 1 0 2.5h-.5a1.25 1.25 0 0 1 0 2.5H6a2 2 0 0 1-2-2v-5.5a2 2 0 0 1 2-2Z'
POINT = FIST_F + 'M14.5 14H12M14 16.5H12'
PINCH_THUMB = rr(12.75, 6.5, 6.75, 2.75, 1.375)
FINGER = rr(10.25, 5, 3.5, 12.5, 1.75)
PINCH_F = rotate(FINGER, 28, 12, 6.75, ty=2) + rotate(FINGER, -28, 12, 6.75, ty=2)
SWY = circ(9.5, 7.75, 3) + 'M3.5 19a6 6 0 0 1 12 0M21 12h-5.5M18 9.5 15.5 12 18 14.5'
MOSAIC_F = rr(3.5, 3.5, 17, 17, 2)
MOSAIC = MOSAIC_F + 'M3.5 11h17M10 3.5V11M14 11v9.5'
SHADOW_F = rr(8, 8, 12.5, 12.5, 2)
SHADOW = rr(3.5, 3.5, 12, 12, 2) + 'M15.5 8h3a2 2 0 0 1 2 2v8.5a2 2 0 0 1-2 2H10a2 2 0 0 1-2-2v-3'

I = {
    'focus-point': ('Focus point', FOCUS_DOT, CORNERS + FOCUS_DOT),
    'step-pointer': ('Step pointer', STEP_CUR, STEP),
    'issue-on-screen': ('Issue on screen', '', CORNERS + 'M12 8v5M12 16v.01'),
    'network-drive': ('Network drive', NDRIVE_F, NDRIVE),
    'scan-key': ('Scan key', circ(9.5, 12, 2.25), CORNERS + KEY),
    'laptop-warning': ('Laptop warning', F('laptop'), LAPTOP + 'M12 8v3M12 13.25v.01'),
    'unlocked-laptop': ('Unlocked laptop', T(LT_SCREEN, 1, 0, .8), UNLOCK),
    'lock-warning': ('Lock warning', LOCK_F, LOCKW),
    'tower-pc': ('Tower PC', TOWER_F, TOWER),
    'swap-mini-window': ('Swap mini window', rr(12, 12, 6, 5, 1), PIPSWAP),
    'run-on-desktop': ('Run on desktop', F('display') + RUN_TRI, S('display') + RUN_TRI),
    'attach-area': ('Attach area', '', ATTACH),
    'share-failed': ('Share failed', rr(5.5, 9, 13, 11, 1.5), SHAREBOX + 'M12 3.5v8M12 14.5v.01'),
    'folder-label': ('Folder label', FOLDER_S, FOLDER_S + 'M7 19h10'),
    'write-doc': ('Write document', WDOC_F, WDOC),
    'pencil-more': ('Pencil more', PEN_F, PENMORE),
    'connected-screen': ('Connected screen', SCREEN_F, SCREEN_F + 'M12 15v4.5M3.5 19.5h17'),
    'text-page': ('Text page', rr(5, 3.5, 14, 17, 2), rr(5, 3.5, 14, 17, 2) + 'M8 8h8M8 11.5h8M8 15h5'),
    'audio-warning': ('Audio warning', C(T(SPEAKER, 1, 1.4, 0), 1.1, .65, 0), C(AUDIOW, 1.1, .65, 0)),
    'partly-cloudy': ('Partly cloudy', T(CLOUD, 1, .25, .88), T(PCLOUD, 1, .25, .88)),
    'heavy-rain': ('Heavy rain', WCLOUD, HRAIN),
    'sunrise': ('Sunrise', SUNRISE_F, SUNRISE),
    'rainbow': ('Rainbow', '', RAINBOW),
    'guitar': ('Guitar', GUITAR_F, GUITAR),
    'skate-park': ('Skate park', T(SKATE_F, 1, 0, -1), SKATE),
    'sports-court': ('Sports court', COURT_F, COURT),
    'moving-truck': ('Moving truck', T(TRUCK_F, 1, 0, -.6), TRUCK),
    'fire-safety': ('Fire safety', T(EXT_F, 1, -.75, -.75), EXT),
    'flashlight-off': ('Flashlight off', TORCH_F, TORCH),
    'potluck': ('Potluck', rotate(SPOON_F, 40), SPOON),
    'mask': ('Mask', MASK_F, MASK),
    'ev-charger': ('EV charger', EV_BODY, EV),
    'road': ('Road', '', ROAD),
    'quote-bubble': ('Quote bubble', QB, QB + QUOTES),
    'ski-trip': ('Ski trip', '', SKIS),
    'motorcycle': ('Motorcycle', T(MOTO_F + MOTO_TANK, 1, 0, -1), MOTO),
    'sunglasses': ('Sunglasses', GLASS_F, GLASSES),
    'mention-box': ('Mention box', FRAME, FRAME + AT),
    'search-mail': ('Search mail', ENV_F, SMAIL),
    'stop-hand': ('Stop hand', T(STOP, 1, -.9, 0), T(STOP, 1, -.9, 0)),
    'angle': ('Angle', '', ANGLE),
    'guidebook': ('Guidebook', BOOK_F, BOOK),
    'bars-down': ('Bars down', '', BARSD),
    'side-bars': ('Side bars', '', SIDEB),
    'chart-report': ('Chart report', F('clipboard'), CHREP),
    'hex-grid': ('Hex grid', T(hexo(12, 8.5), 1, 0, .5), HEX),
    'loupe': ('Loupe', LOUPE_F, LOUPE),
    'pyramid': ('Pyramid', PYR_F, PYR),
    'featured-divider': ('Featured divider', STAR_F, FEAT),
    'point-down': ('Point down', rotate(FIST_F, 90, tx=2.2, ty=-.4), rotate(POINT, 90, tx=2.2, ty=-.4)),
    'point-left': ('Point left', rotate(FIST_F, 0, mirror=True, ty=-2), rotate(POINT, 0, mirror=True, ty=-2)),
    'pinch': ('Pinch', T(FIST_F + PINCH_THUMB, 1, 0, -.8), T(POINT + PINCH_THUMB, 1, 0, -.8)),
    'shared-with-you': ('Shared with you', circ(9.5, 7.75, 3), SWY),
    'mosaic': ('Mosaic', MOSAIC_F, MOSAIC),
    'shadow': ('Shadow', SHADOW_F, SHADOW),
}
assert set(I) == set(HINT), set(I) ^ set(HINT)
out = os.path.join(HERE, 'batch14_icons.json')
json.dump({'icons': {k: list(v) + [HINT[k]] for k, v in I.items()}}, open(out, 'w'), indent=1)
print(len(I), 'icons ->', out)
