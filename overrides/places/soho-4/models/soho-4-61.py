from block import *

ST, IN, BACK, BLUE, LV = "stone", "stucco:in", "stucco:back", "sash:blue", "iron:louvre"
h = Block("61", BASE | {"brick": (0xa3573d, 0, .9), ST: (0xd6cfc0, 0, .8), IN: (0xe6e2d8, 0, .9), BACK: (0x8d877d, 0, .9), BLUE: (0x8f9eb0, 0, .6),
                        LV: (0x55555a, .2, .6), "lamp": (0xffe0a8, 0, .4), "wood": (0x7a5a3c, 0, .7)}, [(0, 1, 0, -1)] * 2, 16.8)
R = lambda x0, x1, y0, y1: s.box(x0, y0, x1, y1)
F = h.sides[0][0]
at = lambda q, d: F.a + F.along * q - F.out * (d - IN_)
IN_ = .12
h.slab = lambda d0, d1: h.plan.intersection(s.Polygon([at(-60, d0), at(60, d0), at(60, d1), at(-60, d1)]))
# The survey finds open ground 14 to 20 m behind the lane: a court with a low roof.
for r, v in zip(h.j["roofs"], (17, 20.2, 24.9, 26.9, 4.9, 23.1)):
    r["height"] = v
h.body(BACK, 4.3, inner=IN)
h.keep = (BLUE,)
# body() leaves out the ends of the back wall of each room.
for i in range(len(h.sides)):
    h.use(i)
    for a, b in ((.14, 1.02), (h.W - 1.02, h.W - .14)):
        h.f.box(IN, a, b, .04, 4.3, -2.48, -2.45, (0, 1, 3, 4, 5))
h.use(0)

# The back in Bridle Lane.
f, W, H = h.f, h.W, 16.8
xs, ys = [W - 2.9 - 3.25 * k for k in range(4)], (3.9, 7.2, 10.5, 13.85)
up = [R(x, x + 2.3, y, y + 2.5) for x in xs for y in ys]
g1, g2, lv = R(W - 6.3, W - 1.45, .1, 3.2), R(W - 12.5, W - 7.7, .1, 3.2), [R(W - 7.6, W - 6.4, .05, 3.2), R(W - 1.35, W - .15, .05, 3.2)]
h.face(BACK, DEEP, H, up + [g1, g2])
for w in up:
    x, y, x1, y1 = w.bounds
    f.reveal(BACK, w, -.16)
    panes = [R(x + .5, x + 1.33, y + .68, y1 - .1), R(x + 1.42, x1 - .08, y + .68, y1 - .1)]
    f.relief(BLUE, w, -.16, -.16, "none")
    for p in panes:
        f.relief("glass", p, -.145, -.145, "none")
    f.relief(LV, R(x - .03, x1 + .03, y - .07, y), .01, .01, "none")
for g in (g1, g2):
    h.win(g, BACK, 3, 1, -.14, None, LV, False)
for v in lv:
    f.relief(LV, v, .02, .02, "none")
    for k in range(1, 8):
        f.relief(BACK, R(v.bounds[0], v.bounds[2], k * .4, k * .4 + .05), .03, .03, "none")
h.parapet(BACK, H, BACK)

# The front on the square.
h.use(1)
f, W, H = h.f, h.W, 23.4
xs, w_ = (.78, 4.28, 7.83, 11.38), 2.25


def seg(x0, x1, y0, y1, rise, n=6):
    t = np.linspace(0, 1, n + 1)
    return s.Polygon([(x0, y0), (x1, y0), *((x1 + (x0 - x1) * q, y1 - rise * (2 * q - 1) ** 2) for q in t)])


first = [seg(x, x + w_, 4.95, 7.05, .45) for x in xs]
rows = ((8.1, 10.1), (11.2, 13.0), (14.35, 16.15), (18.25, 19.1), (20.35, 21.8))
ups = [R(x, x + w_, a, b) for x in xs for a, b in rows]
doors, shop = [R(.65, 1.95, .05, 3.6), R(W - 1.95, W - .65, .05, 3.6)], R(2.5, 12.1, 1.1, 3.75)
h.face(ST, DEEP, H, first + ups + doors + [shop])
for w in first + ups:
    h.win(w, ST, 2, 1, -.18, None)
    x0, y0, x1, y1 = w.bounds
    y = y0 + .66 * (y1 - y0)
    f.relief("sash", R(x0 + .05, x1 - .05, y - .03, y + .03), -.15, -.15, "none")
# Brick between the stone window frames.
edge = [0] + [q for x in xs for q in (x - .28, x + w_ + .28)] + [W]
for a, b in zip(edge[::2], edge[1::2]):
    for c, d in ((8.1, 10.55), (10.75, 13.5), (13.75, 16.5), (18.25, 19.5), (20.25, 22.3)):
        f.relief("brick", R(a, b, c, d), .01, .01, "none")
# Joints and keystones of the first floor.
for a, b in zip(edge[::2], edge[1::2]):
    for y in (5.5, 6.2):
        f.relief(BACK, R(a, b, y, y + .03), .01, .01, "none")
for x in xs:
    c = x + w_ / 2
    f.relief(ST, s.Polygon([(c - .17, 7.03), (c + .17, 7.03), (c + .27, 7.95), (c - .27, 7.95)]), 0, .08)
    f.gable(ST, x - .25, x + w_ + .25, 10.35, .6, 0, .22, True)
    f.box(ST, x - .28, x + w_ + .28, 10.25, 10.37, 0, .24, (4,))
    f.box(ST, x - .2, x + w_ + .2, 13.75, 14.25, 0, .16, (4,))
f.box(ST, 0, W, 7.95, 8.1, 0, .12)
f.box(ST, 0, W, 20.2, 20.32, 0, .08)
f.cornice(ST, 0, W, 17.1, 18.15, .5)
f.row(ST, .1, W - .1, 2.9, .5, 16.95, 17.25, 0, .2)
for c in (.35, W / 2, W - .35):
    f.box(ST, c - .2, c + .2, 16.2, 17.2, 0, .25, (4,))
f.box("slate", 0, W, H - .2, H, 0, .3, (4,))
h.parapet(ST, H, "slate")
# Ground floor: two doors with hoods, and the office window behind railings.
f.box(ST, 0, W, 4.7, 4.9, 0, .15)
for w in doors:
    x0, _, x1, _ = w.bounds
    h.door(w, ST, "iron", .75, -.3, frame="iron", knob="lamp")
    f.box(ST, x0 - .4, x1 + .4, 2.72, 2.85, -.02, .25)
    f.box(ST, x0 - .45, x1 + .45, 3.9, 4.02, 0, .2, (4,))
    f.gable(ST, x0 - .45, x1 + .45, 4.0, .75, 0, .2, True)
h.shopwin(shop, ST, 4)
f.box("iron", 2.5, 12.1, 0, 1.1, 0, .04)
f.box("iron", 5.95, 6.25, 1.1, 3.75, -.15, .03, (0, 1))
f.railing("iron", 2.3, 12.3, 0, 1.25, .22, .7)
h.cafe(8, -1.3)
h.lights(3, 11.6, 3.6, -1.2, 3)
h.save()
