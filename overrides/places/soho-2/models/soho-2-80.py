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

def _fine(h, word, x0, x1, h0, h1, d, name="sash", thick=.15):
    h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.018), d + .015, d + .015, "none")
Block.sign = _fine
Block.goods = lambda h, x0, x1, shelves, names, n=8, *a: _goods(h, x0, x1, shelves, names, max(3, n // 2), *a)
B, R, A = "brick", "brick:red", "stucco:red"
h = Block("80", BASE | {"wood": (0x6a4c33, 0, .7), "lamp": (0xffc060, 0, .4), B: (0x705641, 0, .9), R: (0x8c4536, 0, .9), A: (0x8f2630, 0, .6), "iron:door": (0x1a1c1f, .1, .5)},
          [(170, 478, 699, 235), (135, 445, 699, 190)])
H = h.H
head = h.use(0).Y(528)
h.body(B, head, floor="stone")
# Dean Street.
f, X, Y, W = h.f, h.X, h.Y, h.W
ups = h.wins([(236, 277), (378, 420)], 298, 369) + h.wins([(238, 280), (379, 420)], 422, 498)
midw = h.wins([(307, 349)], 296, 366) + h.wins([(308, 350)], 424, 498)
w1 = s.box(X(181), .55, X(262), Y(552))
dr = s.box(X(269), .05, X(303), Y(552))
w2 = s.box(X(310), .55, X(418), Y(552))
d86 = s.box(X(432), .05, X(470), Y(540))
h.face(B, DEEP, H, ups + midw + [w1, dr, w2, d86])
for w in ups + midw:
    h.win(w, B, 2, 2, -.1, None)
    x0, y0, x1, _ = w.bounds
    line(f, "stone", (x0 - .05, y0 - .04), (x1 + .05, y0 - .04), .08, .02)
for w in ups:
    h.lintel(R, w, .24, .01, .06)
for w in midw:
    x0, y0, x1, y1 = w.bounds
    f.surround("stone", w, .14, 0, .07, False)
    f.box("stone", x0 - .16, x1 + .16, y1 + .14, y1 + .3, 0, .07)
    f.pediment("stone", x0 - .25, x1 + .25, y1 + .38, .42, 0, .1)
h.parapet(B, H, "stone")
f.box("sash", X(176), X(427), 0, .55, -.02, .06)
f.box("sash", X(176), X(427), Y(552), Y(528), 0, .08)
for a, b in ((176, 181), (262, 269), (303, 310), (418, 427)):
    f.box("sash", X(a), X(b), .55, Y(552), 0, .08)
for w in (w1, w2):
    h.shopwin(w, B, 3, "sash", 2)
h.door(dr, B, "sash", .3, -.2, True)
h.door(d86, B, "iron:door", .4, -.25)
f.box(A, X(170), X(429), Y(528), Y(509), 0, .14)
h.sign("ARTISAN COFFEE", X(185), X(325), Y(525), Y(513), .145, "sash", .18)
h.sign("BAGELS", X(340), X(415), Y(525), Y(513), .145, "sash", .18)
h.cafe(X(222), -.8)
for c in (283, 394):
    f.dormer("sash", X(c), .33, H, H + 1.1, -1.9, -.7, "slate", "flat", .1, 2, 1)
# St Anne's Court.
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
ups = h.wins([(171, 222), (343, 394)], 262, 338) + h.wins([(164, 213), (333, 383)], 396, 487)
bay = s.box(X(272), .55, X(440), Y(548))
h.face(B, DEEP, H, ups + [bay])
for w in ups:
    h.win(w, B, 2, 2, -.1, None)
    x0, y0, x1, _ = w.bounds
    line(f, "stone", (x0 - .05, y0 - .04), (x1 + .05, y0 - .04), .08, .02)
    h.lintel(R, w, .24, .01, .06)
for a, b, t, u in ((258, 310, 255, 340), (248, 298, 398, 489)):
    f.box(R, X(a), X(b), Y(u), Y(t), 0, .012)
h.parapet(B, H, "stone")
f.box("iron:door", X(137), X(254), 0, Y(522), 0, .05)
f.railing("iron", X(140), X(245), 0, 1.1, .11, .3)
f.box("sash", X(260), W, 0, .55, -.02, .1)
f.box("sash", X(260), X(272), .55, Y(548), 0, .1)
f.box("sash", X(440), W, .55, Y(548), 0, .1)
f.box("sash", X(260), W, Y(548), Y(500), 0, .1)
h.shopwin(bay, B, 4, "sash", 2)
f.box(A, X(260), W, Y(502), Y(483), .06, .15)
h.sign("BAGELS", X(300), X(420), Y(499), Y(486), .155, "sash", .18)
f.box("sash", X(385), X(438), Y(470), Y(447), 0, .03)
h.save()
