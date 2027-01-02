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
B, R, P = "brick", "brick:dark", "stucco"
h = Block("60", BASE | {"wood": (0x6a4c33, 0, .7), "lamp": (0xffc060, 0, .4), B: (0x8c3f2e, 0, .9), R: (0x6c2f24, 0, .9), P: (0xdbd8cc, 0, .8), "iron:door": (0x17191c, .1, .4)}, [(184, 742, 999, 208)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(800)
h.body(B, head)
cols = [(238, 291), (363, 417), (490, 547), (625, 681)]
rows = [(290, 365, 2), (430, 518, 3), (592, 730, 4)]
ups = [(h.wins(cols, a, b), n) for a, b, n in rows]
wide = [s.box(X(a), Y(927), X(b), Y(810)) for a, b in ((216, 310), (342, 438), (470, 570))]
door = s.box(X(601), .25, X(704), Y(807))
h.face(B, Y(766), H, [w for r, _ in ups for w in r])
h.face(P, DEEP, Y(766), wide + [door], .03)
for r, n in ups:
    for w in r:
        h.win(w, B, 3, n, -.1, "stone")
        h.lintel(R, w, .22, .01, .02)
for a in (260, 390, 520, 655):
    for py in (410, 567):
        f.box(R, X(a - 6), X(a + 6), Y(py + 5), Y(py - 5), 0, .03)
h.band(R, 555, .07, .03)
f.cornice(B, 0, W, Y(262), Y(245), .12, ends=False)
h.parapet(B, H, "stone")
f.cornice(P, 0, W, Y(778), Y(763), .14, ends=False)
for a, b in ((180, 213), (310, 339), (440, 468), (573, 599), (712, 741)):
    x0, x1 = max(X(a), 0), min(X(b), W)
    f.box(P, x0, x1, 0, Y(810), .03, .09)
    f.box(P, x0, x1, Y(810), Y(799), .03, .12)
for w in wide:
    h.win(w, P, 5, 4, -.1, "stone", "sash", False)
h.door(door, P, "iron:door", door.bounds[3] - Y(853), -.16)
f.box("iron:door", X(650), X(655), .25, Y(853), -.16, -.12)
f.box("stone", X(716), X(730), Y(900), Y(884), .09, .11)
# Drain pipes at both ends.
for a in (182, 730):
    f.box("iron", X(a), X(a + 7), Y(750 if a > 500 else 762), Y(235), 0, .09)
f.box("iron", X(728), X(760), Y(497), Y(481), 0, .12)
f.railing("iron", 0, X(598), 0, 1.15, .11, .16)
h.save()
