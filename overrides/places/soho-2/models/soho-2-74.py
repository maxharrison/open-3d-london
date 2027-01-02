from block import *

# Fewer triangles: trim without the ends that nobody sees, and coarser letters and goods.
_box, _goods = Front.box, Block.goods
def _thin(f, name, s0, s1, h0, h1, d0, d1, skip=()):
    if not skip and d0 >= -.17 and d1 <= .16:
        skip = (4, 3, 5) if h1 - h0 < .2 else (4, 0, 1) if s1 - s0 < .3 and h1 - h0 > .6 else ()
    _box(f, name, s0, s1, h0, h1, d0, d1, skip)
def _sign(h, word, x0, x1, h0, h1, d, name="sash", thick=.15):
    h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.05), d + .015, d + .015, "none")
Front.box, Block.sign = _thin, _sign
Block.goods = lambda h, x0, x1, shelves, names, n=8, *a: _goods(h, x0, x1, shelves, names, max(3, n // 2), *a)
B, R = "brick", "brick:arch"
h = Block("74", BASE | {B: (0x6b5a40, 0, .9), R: (0x4f3e30, 0, .9), "sash:door": (0xd5d4ca, 0, .6)}, [(40, 848, 799, 0)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(520)
h.body(B, head)
def seg(a, b, top, bot, rise=.2):
    x0, x1 = X(a), X(b)
    t = np.linspace(0, 1, 5)
    return s.Polygon([(x0, Y(bot)), (x1, Y(bot)), *[(x1 + (x0 - x1) * q, Y(top) - rise + rise * (1 - (2 * q - 1) ** 2)) for q in t]])
ups = [seg(a, b, 72, 196) for a, b in ((116, 256), (392, 536), (672, 814))] + [seg(a, b, 318, 462) for a, b in ((110, 251), (388, 530), (667, 806))]
def bay(a, b, top):
    return f.opening((X(a) + X(b)) / 2, (X(b) - X(a)) / 2, .02, Y(top), True, 10)
arches = [bay(58, 282, 556), bay(348, 562, 566), bay(624, 844, 568)]
h.face(B, DEEP, H, ups + arches)
for w in ups:
    h.win(w, B, 2, 3, -.14, None, "sash", False)
    x0, y0, x1, y1 = w.bounds
    for q in (.24, .76):
        c = x0 + (x1 - x0) * q
        line(f, "sash", (c, y0), (c, y1 - .18), .14, -.1)
    f.relief(R, w.buffer(.28, join_style="mitre").difference(w).intersection(s.box(0, y1 - .22, W, 99)), .012, .012, "none")
for w in arches:
    x0, _, x1, y1 = w.bounds
    r = (x1 - x0) / 2
    f.relief(R, w.buffer(.3, quad_segs=2).difference(w).intersection(s.box(0, y1 - r, W, 99)), 0, .05)
    f.reveal(B, w, -.3, 0)
h.band("stone", 470, .24, .1)
h.parapet(B, H, "stone")
for a, b in ((40, 74), (284, 348), (562, 628), (836, 848)):
    for py in (608, 695) if a > 100 and a < 800 else (608,):
        f.box("stone", X(a), X(b), Y(py + 16), Y(py), 0, .07)
# Left arch: a door and a window in brick.
x0, _, x1, y1 = arches[0].bounds
door = s.box(X(93), .05, X(157), Y(620))
win = s.box(X(173), Y(700), X(253), Y(625))
f.relief(B, arches[0].difference(s.union_all([door, win])), -.3, -.3, "none")
f.door = None
h.f.box("sash:door", X(93), X(157), .05, Y(650), -.3, -.26)
f.relief("glass", s.box(X(97), Y(648), X(153), Y(622)), -.28, -.28, "none")
for a, b in ((.15, .8), (1.0, 2.0)):
    f.box("sash:door", X(103), X(147), a, b, -.26, -.23)
h.win(win, B, 3, 2, -.28, None, "sash", False)
# Middle arch: the iron gate of the loading bay, with its two plates.
f.relief("iron", arches[1], -.3, -.3, "none")
for a in range(370, 560, 45):
    f.box("iron", X(a), X(a + 4), .02, Y(610), -.3, -.26, (0, 1, 4))
for a in (378, 460):
    f.box("sash", X(a), X(a + 74), Y(686), Y(636), -.25, -.22)
# Right arch: a fanlight over white double doors.
x0, _, x1, _ = arches[2].bounds
c, r, sp = (x0 + x1) / 2, (x1 - x0) / 2 - .1, Y(650)
half = s.Point(c, sp).buffer(r, quad_segs=3).intersection(s.box(x0, sp, x1, 9))
door = s.box(X(685), .15, X(765), Y(662))
f.relief(B, arches[2].difference(s.union_all([half, door])), -.28, -.28, "none")
f.relief("glass", half, -.28, -.28, "none")
f.relief("sash", half.difference(half.buffer(-.07)), -.25, -.25, "none")
for a in np.linspace(0, np.pi, 7)[1:-1]:
    line(f, "sash", (c, sp), (c + r * np.cos(a), sp + r * np.sin(a)), .04, -.255)
in_ = s.Point(c, sp).buffer(r * .55, quad_segs=3).intersection(s.box(x0, sp, x1, 9))
f.relief("sash", in_.difference(in_.buffer(-.05)), -.25, -.25, "none")
f.box("stone", x0, x1, sp - .12, sp, -.28, -.1)
f.box("sash:door", X(685), X(765), .15, Y(662), -.3, -.26)
f.box("iron", X(724), X(726), .15, Y(662), -.26, -.25)
for a in (689, 729):
    for lo, hi in ((.35, 1.0), (1.2, 2.2)):
        f.box("sash:door", X(a), X(a + 32), lo, hi, -.26, -.23)
f.railing("iron", X(90), X(330), 0, Y(700), .11, .25)
f.box("iron", W - .1, W, 0, H, 0, .1)
h.chimneys(B, H)
h.save()
