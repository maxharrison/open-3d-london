from block import *

WH, IN, D, GR = "stucco", "stucco:in", "sash:dark", "stucco:grey"
h = Block("62", BASE | {WH: (0xe9e7de, 0, .85), IN: (0x8a6a50, 0, .8), D: (0x24272c, 0, .5), GR: (0x9a9d9c, 0, .9), "red": (0xff3a30, 0, .4),
                        "wood": (0x5f4030, 0, .7), "lamp": (0xffc070, 0, .4), "green": (0x3f6a34, 0, .9), "sash:white": (0xf0eee6, 0, .6)},
          [(0, 1, 0, -1)] * 2, 26.8)
R = lambda x0, x1, y0, y1: s.box(x0, y0, x1, y1)
h.j["roofs"][-1]["height"] = 11.5
h.body(WH, 3.75, inner=IN)
# body() leaves out the ends of the back wall of each room.
for i in range(len(h.sides)):
    h.use(i)
    for a, b in ((.14, 1.02), (h.W - 1.02, h.W - .14)):
        h.f.box(IN, a, b, .04, 3.75, -2.48, -2.45, (0, 1, 3, 4, 5))
h.use(0)
f, W, H = h.f, h.W, 26.8
rows = ((5.1, 6.8), (8.25, 10.05), (11.4, 13.2), (14.5, 16.3), (17.65, 19.45), (20.8, 22.7))
side = [R(a, b, c, d) for a, b in ((1.3, 2.26), (5.67, 6.63)) for c, d in rows]
mid = [R(2.48, 5.42, c, d) for c, d in rows]
attic = [R(a, a + .92, 24.15, 25.2) for a in (1.95, 3.5, 5.05)]
bays = [R(.55, 2.15, .05, 3.5), R(2.55, 5.25, .05, 3.5), R(5.55, 7.45, .05, 3.5)]
h.face(WH, 4.8, H, side + mid + attic)
for w in side + attic:
    h.win(w, WH, 1, 2, -.12, None, D)
for w in mid:
    h.win(w, WH, 3, 2, -.12, None, D)
# Two shallow ribs beside the wide windows, the sill under the attic and the stepped parapet.
for a in (1.15, 2.3, 5.47, 6.66):
    f.box(WH, a, a + .13, 4.95, 23.6, 0, .05, (0, 4))
f.box(WH, 1.2, 6.75, 23.95, 24.1, 0, .14, (4,))
f.box(WH, 2.7, 5.2, H, H + .3, -.4, 0)
h.parapet(WH, H, WH)
# The bar: dark front with three openings.
h.face(D, DEEP, 4.8, bays, .03)
f.cornice(D, 0, W, 4.7, 4.95, .15, .03, False)
f.box(D, 0, W, 3.5, 3.68, .03, .2)
for a in (.1, 2.2, 5.28, 7.5):
    f.box(D, a, a + .3, 0, 3.5, .03, .12, (0, 4))
h.shopwin(bays[0], D, 2, D)
h.shopwin(bays[1], D, 3, D)
h.door(R(5.55, 6.55, .05, 3.5), D, D, .9, -.2, True, D, "lamp")
h.shopwin(R(6.55, 7.45, .05, 3.5), D, 1, D)
h.sign("SIMMONS", 4.6, 7.6, 3.95, 4.45, .035, "red", .17)
for c, d in ((1.35, -.9), (3.3, -.8), (4.6, -1.3), (6.5, -1.7)):
    h.cafe(c, d)
h.counter(2.6, 5.4, "wood", D)
h.goods(2.3, 5.8, (1.5, 2.0), ("lamp", "green", "red", "sash:white"), 7)
h.lights(.6, 7.4, 2.9, -1, 5)

# The back in Bridle Lane.
h.use(1)
f, W, H = h.f, h.W, 11.8
ups = [R(a, b, c, d) for a, b in ((.5, 3.3), (3.9, 7.45)) for c, d in ((4.6, 6.4), (7.9, 9.8))]
h.face(GR, DEEP, 3.7, [])
h.face(WH, 3.7, H, ups)
for w in ups:
    h.win(w, WH, 3, 2, -.15, WH, D)
f.box(D, 3.56, 3.64, 0, H, 0, .1, (0, 4))


def louvre(x0, x1, y0, y1):
    f.relief(D, R(x0, x1, y0, y1), .02, .02, "none")
    n = int((y1 - y0) / .16)
    for k in range(1, n):
        y = y0 + k * (y1 - y0) / n
        f.relief(GR, R(x0, x1, y, y + .05), .03, .03, "none")


for x0, x1 in ((2.2, 3.3), (5.2, 6.2)):
    f.surround(GR, R(x0, x1, .03, 3.1), .06, 0, .05, False)
    louvre(x0 + .05, x1 - .05, 2.1, 3.05)
    f.box(D, x0, x1, 2.02, 2.06, 0, .03, (4,))
    f.box(D, x1 - .15, x1 - .1, 1, 1.1, 0, .06, (4,))
louvre(3.8, 4.7, 2.4, 3.05)
louvre(4.2, 4.7, 1, 1.5)
louvre(6.35, 6.85, .9, 2.2)
for x0, x1 in ((.65, 1.75), (3.75, 4.8), (6.3, 7.55)):
    f.surround(GR, R(x0, x1, .8, 3.1), .05, 0, .04, False)
    f.box(WH, x0 - .1, x1 + .1, .7, .8, 0, .12, (4,))
h.parapet(WH, H, GR)
h.save()
