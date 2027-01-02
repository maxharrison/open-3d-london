from block import *

Y_, ST, IN, D, J, BR = "stone:yellow", "stone", "stucco:in", "sash:dark", "stone:joint", "brick"
h = Block("65", BASE | {Y_: (0xcdb88c, 0, .8), ST: (0xdccfb8, 0, .8), IN: (0xb58a62, 0, .8), D: (0x26211f, 0, .5), J: (0x9a8763, 0, .9),
                        BR: (0x4c4540, 0, .9), "red": (0xb01a55, 0, .5), "lamp": (0xffd080, 0, .4), "wood": (0x6b452c, 0, .7)}, [(0, 1, 0, -1)] * 2, 17.4)
R = lambda x0, x1, y0, y1: s.box(x0, y0, x1, y1)
h.j["roofs"] = [dict(from_front=a, to=b, height=c) for a, b, c in ((0, 1.9, 17.1), (1.9, 4.5, 20.2), (4.5, 15, 22.9), (15, 23.6, 15.8))]
h.body(BR, 3.5, inner=IN)
h.keep = ("red", "lamp")
# body() leaves out the ends of the back wall of each room.
for i in range(len(h.sides)):
    h.use(i)
    for a, b in ((.14, 1.02), (h.W - 1.02, h.W - .14)):
        h.f.box(IN, a, b, .04, 3.5, -2.48, -2.45, (0, 1, 3, 4, 5))
h.use(0)
f, W, H = h.f, h.W, 17.4
xs = ((1.0, 2.15), (3.34, 4.49), (5.69, 6.84))
rows = ((4.6, 6.75), (8.1, 9.95), (11.35, 13.15), (14.95, 16.3))
ups = [R(a, b, c, d) for a, b in xs for c, d in rows]
shop, door, flat = R(1.05, 4.3, .1, 2.95), R(4.45, 5.5, .05, 2.95), R(5.7, 6.8, .05, 2.95)
h.face(Y_, DEEP, H, ups + [R(1.0, 6.84, DEEP + .1, 3.45)])
for w in ups:
    h.win(w, Y_, 3, 4, -.12, "sash")
# Smooth pale panels between the floors, and block joints at the sides.
for a, b in ((3.5, 4.45), (6.95, 7.95), (10.15, 11.2), (13.35, 13.9)):
    f.box(ST, .95, 6.89, a, b, 0, .03, (4,))
    if a > 5:
        f.box(ST, .95, 6.89, a - .08, a + .04, .03, .1, (4,))
for k in range(37):
    y = .5 + k * .45
    if y < 17 and not 14.0 < y < 14.7:
        for a, b in ((0, .93), (6.91, W)):
            f.relief(J, R(a, b, y, y + .035), .01, .01, "none")
        if any(c - .1 < y < d for c, d in rows):
            for a, b in ((2.25, 3.24), (4.59, 5.59)):
                f.relief(J, R(a, b, y, y + .035), .01, .01, "none")
f.cornice(ST, 0, W, 14.05, 14.55, .35)
f.cornice(ST, 0, W, H - .25, H, .2)
h.parapet(Y_, H)
for a in (.05, 6.95):
    f.box(ST, a, a + .85, 3.35, 4.4, 0, .08, (4,))
# The slate roof with its dormers.
f.sweep("slate", [(-.4, H - .05), (-1.95, 20.2)], 0, W, False)
for x in (0, W):
    t = [f.at(x, H - .05, -.4), f.at(x, 20.2, -1.95), f.at(x, H - .05, -1.95)]
    n = np.cross(t[1] - t[0], t[2] - t[0]) @ (f.at(1, 0, 0) - f.at(0, 0, 0))
    h.m.add("slate", [t if (n > 0) == (x > 0) else t[::-1]])
for a, b in xs:
    f.box("sash", a, b, 17.6, 19.3, -1.9, -.75, (0, 4))
    f.box("slate", a - .08, b + .08, 19.3, 19.4, -1.9, -.65)
    w = R(a + .12, b - .12, 17.95, 19.15)
    f.relief("glass", w, -.74, -.74, "none")
    f.relief("sash", R((a + b) / 2 - .02, (a + b) / 2 + .02, 17.95, 19.15), -.73, -.73, "none")
    f.relief("sash", R(a + .12, b - .12, 18.5, 18.56), -.73, -.73, "none")
# The restaurant: a dark front with the glazed door set in the middle.
h.face(D, DEEP, 3.45, [shop, door, flat, R(-1, 1, -9, 9), R(6.84, 9, -9, 9)], -.05)
for k in range(3):
    f.relief(J, R(1.05, 6.8, 3.05 + k * .12, 3.07 + k * .12), -.04, -.04, "none")
h.shopwin(shop, D, 2, D)
h.door(door, D, D, 0, -.25, True, D, "lamp")
h.door(flat, D, D, 0, -.15, True, D, "lamp")
f.box("sash", 2.35, 5.4, 3.62, 4.14, .03, .12, (4,))
h.sign("ARANG", 3, 4.9, 3.69, 4.07, .125, "red", .17)
for c, d in ((1.8, -.8), (3.3, -1.0), (2.5, -1.8), (5.7, -1.6)):
    h.cafe(c, d)
h.goods(1, 6.8, (1.5,), ("lamp", "sash", "red", "wood"), 8)
h.lights(1, 6.8, 2.7, -1.1, 4)

# The back in Bridle Lane: dark brick over a white painted ground floor.
h.use(1)
f, W, H = h.f, h.W, 16.1
ups = [R(W - a, W - b, c, d) for a, b in ((4.65, 3.5), (2.65, 1.35)) for c, d in ((6.1, 8.7), (11.2, 13.3))]
bar, dr = R(W - 2.6, W - 1.3, 1.5, 4.2), R(W - 4.5, W - 3.4, .05, 2.9)
h.face("sash", DEEP, 4.8, [bar, dr])
h.face(BR, 4.8, H, ups)
for w in ups:
    h.win(w, BR, 3, 4)
h.win(bar, "sash", 2, 2, -.2, "sash", "iron")
for k in range(1, 7):
    x = bar.bounds[0] + k * 1.3 / 7
    f.relief("iron", R(x - .015, x + .015, 1.5, 4.2), -.05, -.05, "none")
h.door(dr, "sash", "iron", 0, -.3, frame="iron")
f.relief(BR, R(0, W, 0, .6).difference(dr), .01, .01, "none")
h.parapet(BR, H)
h.save()
