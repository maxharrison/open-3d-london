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
B, R, P, A = "brick", "brick:dark", "stucco", "iron:awning"
h = Block("62", BASE | {B: (0x80614d, 0, .9), P: (0xbdbbb4, 0, .8), A: (0x18191b, 0, .7), "wood": (0x6a5138, 0, .6), "lamp": (0xffa840, 0, .4), "in:bar": (0x6e4a34, 0, .8)},
          [(232, 1300, 599, -376)], 19.5)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(440)
h.body(B, head, inner="in:bar", floor="wood")
cols = [(305, 376), (432, 560), (623, 686), (752, 882), (949, 1082), (1153, 1223)]
y = lambda m: m
ups = []
for sill in (4.85, 7.85, 10.65, 13.6, 16.5):
    ups.append([s.box(X(a), sill, X(b), sill + 1.65) for a, b in cols])
garage = s.box(X(262), .02, X(357), Y(442))
door = s.box(X(406), .02, X(480), Y(442))
shop = s.box(X(556), .35, X(1035), Y(474))
side = s.box(X(1046), .02, X(1115), Y(460))
h.face(B, DEEP, H, [w for r in ups for w in r] + [garage, door, shop, side])
for r in ups:
    for i, w in enumerate(r):
        f.relief("glass", w, -.1, -.1, "none")
        if i < 1: f.reveal(B, w, -.1, 0)
        for e in ((x0 + .04 for x0 in [w.bounds[0]]), (w.bounds[2] - .04 for _ in [0])):
            c = next(e); line(f, "sash", (c, w.bounds[1]), (c, w.bounds[3]), .08, -.075)
        line(f, "sash", (w.bounds[0], w.bounds[3] - .04), (w.bounds[2], w.bounds[3] - .04), .08, -.075)
        x0, y0, x1, y1 = w.bounds
        if i in (1, 3, 4):
            line(f, "sash", ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1), .06, -.07)
        line(f, "sash", (x0, y0 + 1.08), (x1, y0 + 1.08), .06, -.07)
        if i < 3: f.box("stone", x0, x1, y0 - .09, y0, 0, .05, (0, 3, 4, 5))
h.parapet(B, H, "stone")
# The pale ground floor with the flat canopy, and the white wall at the mews.
for a, b, top in ((237, 262, 360), (357, 406, 440), (480, 515, 360), (262, 480, 360)):
    f.box(P, X(a), X(b), Y(442) if a == 262 else 0, Y(top) if a != 357 else Y(442), 0, .04)
f.box(P, X(1170), W, 0, Y(425), 0, .05)
f.box(P, X(128) if X(128) > 0 else 0, X(478), Y(437), Y(405), 0, .9)
h.door(garage, B, A, 0, -.3)
h.door(door, B, "sash", .5, -.2, True)
# Japes: lattice board, black awnings and an open dark front.
x0, x1 = X(515), X(1135)
f.box(A, x0, x1, Y(428), Y(365), 0, .06)
for k in range(8):
    c = x0 + k * .86
    line(f, "wood", (c, Y(425)), (c + .6, Y(368)), .04, .065)
    line(f, "wood", (c + .6, Y(425)), (c, Y(368)), .04, .07)
f.box(A, X(925), X(1120), Y(425), Y(367), .07, .1)
h.sign("JAPES", X(940), X(1105), Y(415), Y(378), .105)
for a, b in ((515, 800), (805, 1045)):
    h.awning(A, X(a), X(b), Y(427), Y(455), .9, .42)
    h.sign("JAPES", X(a + 70), X(b - 70), Y(455) - .36, Y(455) - .05, .9)
h.shopwin(shop, B, 6, A)
h.door(side, B, A, .4, -.25, True, A)
f.box(A, X(1130), X(1170), 0, Y(360), 0, .04)
f.box(A, X(1142), X(1192), Y(405), Y(372), .04, .14)
for a in (578, 773, 975, 1088):
    f.box("iron", X(a) - .02, X(a) + .02, Y(355), Y(350), 0, .14)
    f.box("lamp", X(a) - .11, X(a) + .11, Y(368), Y(355), .06, .15, (4,))
f.box("stone", X(1014), X(1040), Y(538), Y(494), 0, .05)
h.counter(X(950), X(1030), "stone", "wood")
h.lights(X(570), X(1020), 2.2, -.7, 1)
h.save()
