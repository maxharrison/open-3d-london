from block import *

# Fewer triangles: trim without the ends that nobody sees, and coarser letters and goods.
_box, _goods = Front.box, Block.goods
def _thin(f, name, s0, s1, h0, h1, d0, d1, skip=()):
    if d0 == 0 and d1 <= .06:      # low trim is a flat patch
        return f.relief(name, s.box(s0, h0, s1, h1), d1, d1, "none")
    if not skip and d0 >= -.17 and d1 <= .16:
        skip = (4, 3, 5) if h1 - h0 < .2 else (4, 0, 1) if s1 - s0 < .3 and h1 - h0 > .6 else ()
    _box(f, name, s0, s1, h0, h1, d0, d1, skip)
def _sign(h, word, x0, x1, h0, h1, d, name="sash", thick=.15):
    h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.05), d + .015, d + .015, "none")
Front.box, Block.sign = _thin, _sign
Block.goods = lambda h, x0, x1, shelves, names, n=8, *a: _goods(h, x0, x1, shelves, names, max(3, n // 2), *a)
C, Bk, R, P = "stone:pale", "brick", "brick:red", "brick:trim"
h = Block("72", BASE | {C: (0xc6bfae, 0, .85), Bk: (0xb29462, 0, .9), R: (0x552823, 0, .9), P: (0x93503c, 0, .9), "iron:door": (0x232c33, .1, .5)},
          [(180, 655, 949, 30), (50, 575, 949, 35)])
H = h.H
head = h.use(0).Y(725)
h.body(C, head)
# Dean Street: pale stone.
f, X, Y, W = h.f, h.X, h.Y, h.W
bays = [(228, 300), (348, 482), (530, 606)]
ups = [h.wins([(226, 295), (342, 475), (525, 598)], 80, 165), h.wins(bays, 248, 363), h.wins(bays, 420, 530), h.wins(bays, 585, 700)]
door = s.box(X(242), .05, X(316), Y(770))
h.face(C, DEEP, H, [w for r in ups for w in r] + [door])
for r in ups:
    for i, w in enumerate(r):
        h.win(w, C, 3 if i == 1 else 2, 1, -.18, None, "sash", False)
        x0, y0, x1, y1 = w.bounds
        line(f, "stone", (x0 - .05, y0 - .04), (x1 + .05, y0 - .04), .08, .02)
for py in (375, 545):
    for a, b in bays:
        f.box("stone", X(a), X(b), Y(py + 28), Y(py), 0, .05)
ring = s.Point(X(415), Y(553)).buffer(.35, quad_segs=2)
f.relief("stone", ring.difference(ring.buffer(-.1)), .05, .1)
for a, b in ((180, 222), (305, 343), (486, 524), (610, 655)):
    f.box(C, max(X(a), 0), min(X(b), W), Y(700), Y(218), 0, .08)
    if 180 < a < 600:
        line(f, "stone", (X((a + b) / 2), Y(318)), (X((a + b) / 2), Y(268)), .12, .09)
f.box("stone", 0, W, Y(210), Y(190), 0, .3, (3, 4, 5))
f.box("stone", 0, W, Y(52), Y(40), 0, .12, (3, 4, 5))
h.parapet(C, H, "stone")
f.box("iron", 0, W, Y(728), Y(702), 0, .14)
f.box("sash", X(335), W - .05, 0, Y(732), 0, .05)
f.box("stone", X(200), X(242), 0, Y(728), 0, .07)
f.box("stone", X(316), X(335), 0, Y(728), 0, .07)
f.box("stone", X(242), X(316), Y(766), Y(728), 0, .07)
h.door(door, C, "sash", door.bounds[3] - Y(807), -.2, True)
f.box("iron", 0, .12, 0, Y(190), 0, .11)
# Diadem Court: yellow brick above dark red brick and stone.
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
top = h.wins([(87, 162), (217, 293), (390, 466)], 145, 240)
mid = h.wins([(87, 162), (217, 293), (390, 466)], 355, 478)
arch = f.opening(X(436), (X(502) - X(370)) / 2, Y(880), Y(705), True, 6)
door = s.box(X(208), .05, X(293), Y(803))
left = h.wins([(62, 110)], 685, 765) + h.wins([(62, 110)], 792, 875)
h.face(Bk, Y(600), H, top + mid)
h.face(R, DEEP, Y(675), [arch, door] + left)
h.face("stone", Y(675), Y(600), [s.box(X(370), Y(690), X(502), Y(674))])
for w in top + mid:
    h.win(w, Bk, 2, 2, -.14, None)
    x0, y0, x1, _ = w.bounds
    line(f, "stone", (x0 - .05, y0 - .04), (x1 + .05, y0 - .04), .08, .02)
    h.lintel(P, w, .38, .02, .09)
for a, b in ((82, 157), (212, 292), (395, 470)):
    f.box(Bk, X(a), X(b), Y(558), Y(492), 0, .035)
for a in (322, 556):
    for k in range(0, 11, 2):
        w = 17 if k % 2 else 15
        f.relief("stone", s.box(X(a - w), Y(585 - 45 * k), min(X(a + w), W), Y(568 - 45 * k)), .02, .02, "none")
f.cornice("stone", 0, W, Y(607), Y(590), .22, ends=False)
h.parapet(Bk, H, "stone")
f.box(Bk, 0, W, Y(75), Y(55), 0, .1, (3, 4, 5))
h.win(arch, R, 2, 2, -.14, "stone")
ring = arch.buffer(.28, quad_segs=2).difference(arch).intersection(s.box(0, Y(768), W, 99))
f.relief(P, ring, 0, .03)
f.box("stone", X(420), X(452), Y(720), Y(625), 0, .1)
for a, b in ((110, 207), (294, 369), (503, 575)):
    f.box("stone", X(a), X(b), Y(785), Y(765), 0, .06)
    f.box("stone", X(a), X(b), Y(893), Y(880), 0, .05)
h.door(door, R, "iron:door", 0, -.18)
f.box("sash", X(208), X(293), Y(800), Y(682), 0, .03)
f.box("stone", X(200), X(300), Y(802), Y(785), 0, .1)
for w in left:
    h.win(w, R, 1, 2, -.14, None)
f.box("iron", X(176), X(185), Y(590), Y(40), 0, .11)
f.box("iron", X(146), X(154), Y(940), Y(620), 0, .09)
for a, b in ((55, 200), (300, 575)):
    f.railing("iron", X(a), X(b), 0, Y(885), .11, .8)
h.use(0)
f.box(C, 0, .45, H - .35, 19.4, -2.4, -1.5, (0,))
h.save()
