from rich_r2 import *

B, C, P, IN, D = "brick", "stone", "stucco", "stucco:in", "sash:dark"
h = Rich("175", {B: (0x6b5640, 0, .9), C: (0x8f8880, 0, .85), P: (0xdcd8cf, 0, .8), IN: (0xe8dcc4, 0, .8), D: (0x2f3436, 0, .5), "dark": (0x1b2224, 0, .5),
                 "orange": (0xd05a1e, 0, .6), "pink": (0xc92c68, 0, .6), "green": (0x35503f, 0, .6), "wood": (0x7d5836, 0, .7), "gold": (0xcdb486, 0, .6)},
         [(112, 1560, 1185, 195)], 19.0, alias={"stucco:in": "stucco", "dark": D, "iron": D, "gold": "sash"})
h.slim = True
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
x = lambda *q: tuple(X(p) for p in q)
head = Y(905)
h.body(B, head, inner=IN, floor="wood", cap=0)
h.back(head, IN)
h.prism("slate", h.slab(2.0, 60), H - .35, 20.9)
ROWS = [(Y(888), Y(738)), (Y(655), Y(532)), (Y(455), Y(355))]
COLS = [(200, 254, 1), (360, 478, 2), (590, 715, 2), (811, 877, 1), (978, 1033, 1), (1108, 1322, 4), (1402, 1452, 1)]
PIERS = [(114, 150), (275, 320), (502, 548), (745, 778), (913, 965), (1060, 1098), (1346, 1392), (1492, 1556)]
q = [(s.box(X(a), lo, X(b), hi), n) for a, b, n in COLS for lo, hi in ROWS]
h.face(B, head, H - 1.9, [w for w, _ in q])
for w, n in q:
    h.w(w, B, n * 2 if n < 4 else 4, 2, d=-.22, frame=D)
    x0, h0, x1, h1 = w.bounds
    for k in range(1, n):
        c = x0 + (x1 - x0) * k / n
        f.box(D, c - .07, c + .07, h0, h1, -.22, -.08, (0, 1, 4))
    if n > 1 or h0 > 9:
        f.box(D, x0 - .3, x1 + .3, h1, h1 + .13, -.05, .05, (4,))
for a, b in PIERS:
    h.post(B, *x(a, b), head, H - 1.9, .13)
    a, b = x(a, b)
    f.box(C, max(a - .1, 0), min(b + .1, W), Y(478), Y(450), .1, .24, (4,))
    f.box(C, max(a - .05, 0), min(b + .05, W), Y(662), Y(652), .1, .18, (4,))
for (_, a), (b, _) in zip(PIERS, PIERS[1:]):
    a, b = x(a, b)
    for y in (656, 458):
        f.box(C, a, b, Y(y + 7), Y(y), 0, .1, (3, 4, 5))
    for lo, hi in ((702, 680), (503, 478)):
        f.box(C, a + .3, b - .3, Y(lo), Y(hi), 0, .02, (4,))
# The great cornice, its teeth and the white parapet.
h.bar(C, 0, W, H - 1.95, H - 1.7, .1)
h.lip("dark", 0, W, H - 1.7, H - 1.55, .1)
for k in range(54):
    f.relief(C, s.box((k + .25) * W / 54, H - 1.7, (k + .75) * W / 54, H - 1.55), .2, .2, "none")
f.cornice(C, 0, W, H - 1.55, H - 1.05, .42, ends=True)
h.face(P, H - 1.9, H, [], -.02)
h.bar("slate", 0, W, H - .06, H + .05, .05, -.5)
k = (W - .2) / (1594 - 60)
for a, b, n in ((150, 245, 2), (320, 480, 2), (570, 732, 2), (808, 910, 2), (990, 1083, 2), (1130, 1390, 4)):
    h.dorm((a - 60) * k, (b - 60) * k, H - .2, 20.75, "slate", n, d1=-1.1, d0=-2.3, rows=1, low=.5)
# Ground floor: four shops and two doors.
h.ends(P, head)
h.zone(0, X(506), P, head, [x(124, 240), x(375, 470)], [(*x(303, 372), P, True, 0)], wt=3.5, stall=.25, board=(3.65, 4.95, P), bx=(0.02, X(502)), word="BOBA", ink="pink", lh=.75,
       cols=1, frame=D)
h.zone(X(506), X(757), "orange", head, [x(612, 738)], [(*x(545, 607), "orange", True, 0)], wt=3.75, stall=.3, board=(4.1, 4.85, "orange"), word="RUA RUA PANDA", lh=.36,
       cols=2, frame="orange")
f.box(D, *x(508, 755), 3.85, 4.05, 0, .14, (4,))
h.zone(X(757), X(1088), "dark", head, doors=[(*x(810, 876), "wood", False, .5), (*x(988, 1030), "wood", False, 0)], wt=3.4)
f.box("dark", *x(759, 1086), 4.1, 5.0, 0, .12, (4,))
h.zone(X(1088), W, C, head, [x(1115, 1365), x(1462, 1535)], [(*x(1385, 1452), "green", True, .5)], wt=3.5, stall=.6, board=(4.0, 5.0, "green"), word="BELLA ITALIA", ink="gold", lh=.6,
       cols=2, frame="green")
h.awning("green", X(1092), W - .1, 3.95, 3.1, 1.2, .2, "sash", 21)
h.bar(C, 0, W, head - .3, head + .02, .1)
f.cornice(C, 0, W, head, head + .22, .15, ends=True)
h.goods(.6, 6.4, (1.3, 2.0), ("pink", "sash", "gold"), 10)
h.goods(8.6, 11.4, (.9, 1.5, 2.1), ("orange", "sash", "dark", "pink"), 6)
h.counter(.8, 2.4, "pink", "pink")
for c in (5.2, 20.6):
    h.cafe(c, -.9)
h.lights(19.5, 26.0, 2.7, -.9, 4, "gold")
h.stacks(20.9)
h.save()
