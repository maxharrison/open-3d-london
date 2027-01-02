from block import *

ST, IN, D, BR = "stone", "stucco:in", "sash:dark", "brick:brown"
h = Block("63", BASE | {"brick": (0x9c513a, 0, .9), BR: (0x7d654b, 0, .9), ST: (0xd3cbbb, 0, .8), IN: (0xdcd8c8, 0, .9), D: (0x2b2f35, 0, .5),
                        "stone:joint": (0x8f887b, 0, .9), "lamp": (0xffe0a0, 0, .4), "wood": (0x7a5a3c, 0, .7)}, [(0, 1, 0, -1)] * 2, 10.6)
R = lambda x0, x1, y0, y1: s.box(x0, y0, x1, y1)
F = h.sides[0][0]
at = lambda q, d: F.a + F.along * q - F.out * (d - .12)
h.slab = lambda d0, d1: h.plan.intersection(s.Polygon([at(-60, d0), at(60, d0), at(60, d1), at(-60, d1)]))
h.j["roofs"][-1]["height"] = 21.2
h.body(BR, 3.4, inner=IN)
# body() leaves out the ends of the back wall of each room.
for i in range(len(h.sides)):
    h.use(i)
    for a, b in ((.14, 1.02), (h.W - 1.02, h.W - .14)):
        h.f.box(IN, a, b, .04, 3.4, -2.48, -2.45, (0, 1, 3, 4, 5))
h.use(0)

# The back in Bridle Lane: three bays of wide dark windows.
f, W, H = h.f, h.W, 10.6
bays = (.9, 8.7, 16.9)
ups = [R(x, x + 6.2, a, b) for x in bays for a, b in ((4.5, 7.2), (8.2, 10.0))]
low = [R(x, x + (6.2 if x < 16 else 4.1), 1.1, 2.65) for x in bays]
h.face(BR, DEEP, H, ups + low)
for w in ups + low:
    x0, y0, x1, y1 = w.bounds
    f.reveal(BR, w, -.2)
    f.relief("glass", w, -.2, -.2, "none")
    for k in range(6):
        q = x0 + .03 + (x1 - x0 - .06) * k / 5
        f.relief(D, R(q - .03, q + .03, y0, y1), -.17, -.17, "none")
    f.relief(D, R(x0, x1, (y0 + y1) / 2 - .03, (y0 + y1) / 2 + .03), -.17, -.17, "none")
    f.relief(D, R(x0, x1, y1, y1 + .22), .01, .01, "none")
    if y0 > 4:
        f.box(ST, x0 - .05, x1 + .05, y0 - .1, y0, -.1, .1, (0, 4))
        for q in (.27, .68):
            f.relief(D, R(x0 + 6.2 * q - .16, x0 + 6.2 * q + .16, y0, y1), -.15, -.15, "none")
    else:
        f.relief(D, R(x0, x1, .15, 1.1), .01, .01, "none")
        f.relief(ST, R(x0, x1, 0, .15), .01, .01, "none")
for a, b in ((0, .85), (7.15, 8.6), (14.95, 16.8), (23.15, W)):
    f.relief(D, R(a, b, 0, .75), .01, .01, "none")
f.box(D, 21.1, 23.1, 0, 3.0, 0, .05, (0, 4))
for k in range(1, 9):
    f.relief("stone:joint", R(21.2, 22.6, k * .32, k * .32 + .04), .06, .06, "none")
f.box(D, 20.9, 23.1, 3.0, 3.45, 0, .27, (4,))
f.box(D, 15.75, 15.83, 0, H, 0, .1, (0, 4))
h.parapet(BR, H, ST)

# The front on the square: three gabled houses over one stone ground floor.
h.use(1)
f, W = h.f, h.W
cuts, V, TOP = (0, 7.2, 15.0, W), 21.5, 25.2
EN = lambda t, d: tuple(f.a + f.along * t + f.out * d)


def slab(name, pts, y0, y1, grow=0):
    """An upright block on the front with an underside. pts are (along, out)."""
    p = s.Polygon([(pts[0][0], -.1), *pts, (pts[-1][0], -.1)]).buffer(grow, join_style="mitre")
    q = [EN(*c) for c in list(p.exterior.coords)[:-1]]
    h.m.prism(name, q, y0, y1)
    v = [np.array([e, y0, -n]) for e, n in q]
    t = [[v[0], v[i], v[i + 1]] for i in range(1, len(v) - 1)]
    h.m.add(name, [k if np.cross(k[1] - k[0], k[2] - k[0])[1] < 0 else k[::-1] for k in t])


def bay(c, pts, wall, rows, lights):
    slab(wall, pts, 7.5, 18.1)
    slab(ST, pts, 7.0, 7.75, .14)
    for a, b in rows:
        for k, (p, q) in enumerate(zip(pts, pts[1:])):
            g = Front(h.m, EN(*p), EN(*q), inside=EN(c, -4))
            L = g.length
            g.relief(ST, R(0, L, a - .12, b + .15), .01, .01, "none")
            g.relief("glass", R(.1, L - .1, a, b), .025, .025, "none")
            n = lights if k == len(pts) // 2 - 1 and lights > 1 else 1
            for i in range(1, n):
                g.relief(ST, R(L * i / n - .06, L * i / n + .06, a, b), .04, .04, "none")
            g.relief(ST, R(.1, L - .1, a + .66 * (b - a), a + .66 * (b - a) + .1), .04, .04, "none")
        if b < 15:
            slab(ST, pts, b + .15, b + .33, .1)
    x0, x1 = pts[0][0] + .35, pts[-1][0] - .35
    f.railing("iron", x0, x1, 18.1, 18.75, .7, .6)


def seg(x0, x1, y0, y1, rise, n=6):
    t = np.linspace(0, 1, n + 1)
    return s.Polygon([(x0, y0), (x1, y0), *((x1 + (x0 - x1) * q, y1 - rise * (2 * q - 1) ** 2) for q in t)])


arches, narrow = [], ((7.7, 9.7), (10.95, 13.15), (14.25, 16.5), (18.2, 19.8))
for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
    c, wall = (a + b) / 2, ST if i == 0 else "brick"
    if i == 0:
        t = np.linspace(0, np.pi, 6)
        edge = [(a, V), (a + .6, V), (c - .95, 24.0), (c - .95, 24.5), *((c - .95 * np.cos(q), 24.5 + .7 * np.sin(q)) for q in t[1:-1]), (c + .95, 24.5), (c + .95, 24.0), (b - .7, V), (b, V)]
    else:
        edge = [(a, V), (a + .7, V), (c, TOP), (b - .7, V), (b, V)]
    thin = [R(x, x + .5, p, q) for x in (a + .75, b - 1.25) for p, q in narrow]
    three = R(c - 1.15, c + 1.15, 18.6, 20.0)
    shape = s.Polygon([(a, 7.4), (b, 7.4), *edge[::-1]])
    f.relief(wall, shape.difference(s.union_all(thin + [three])), 0, 0, "none")
    f.relief(ST, s.LineString(edge).buffer(.13, join_style="mitre", cap_style="flat"), -.5, .12)
    h.win(three, wall, 3, 1, -.14, None, ST, False)
    for w in thin:
        f.reveal(ST, w, -.14)
        f.relief("glass", w, -.14, -.14, "none")
        x0, y0, x1, y1 = w.bounds
        f.relief(ST, R(x0 - .12, x1 + .12, y1, y1 + .2), .05, .05, "none")
    if i:
        for y in (10.0, 10.65, 13.5, 14.0, 16.8, 17.5, 18.1, 20.1):
            f.relief(ST, R(a, b, y, y + .14).difference(three), .015, .015, "none")
        f.box(ST, c - .25, c + .25, 21.6, 23.2, 0, .1, (4,))
        pts = [(c - 1.95, 0), (c - 1.25, .8), (c + 1.25, .8), (c + 1.95, 0)]
    else:
        ring = s.Point(c, 22.5).buffer(.42, quad_segs=2)
        f.relief(ST + ":joint", ring.difference(ring.buffer(-.1)), .03, .03, "none")
        pts = [(c + 1.7 * np.cos(q), .85 * np.sin(q)) for q in np.linspace(np.pi, 0, 6)]
    bay(c, pts, wall, ((7.95, 10.1), (11.35, 13.8), (15.0, 17.5)), 3)
    for q in (-.75, .75):
        f.box(ST, c + q - .12, c + q + .12, 6.55, 7.0, 0, .5, (4,))
    # The roof behind the gable.
    f.relief("slate", s.Polygon([(a, V - .35), (b, V - .35), (c, TOP - .15)]), -12.3, -.3, "all", False)
    back = [f.at(a, V - .35, -12.3), f.at(b, V - .35, -12.3), f.at(c, TOP - .15, -12.3)]
    n = np.cross(back[1] - back[0], back[2] - back[0])
    h.m.add("slate", [back if np.dot(n, f.normal) < 0 else back[::-1]])
    arches.append(seg(c - 2.6, c + 2.6, .25, 6.1, 1.0))
r = R(0, W, DEEP, 7.4)
f.relief(ST, r.difference(s.union_all(arches)), 0, 0, "none")
f.relief(ST, R(0, W, DEEP, V), -.45, 0, "all", False)
f.cornice(ST, 0, W, 7.05, 7.5, .3)
for x in cuts[1:3]:
    f.box("iron", x - .06, x + .06, 0, V, 0, .14, (0, 4))
for i, w in enumerate(arches):
    x0, y0, x1, _ = w.bounds
    f.reveal(ST, w, -.35)
    for name, part in (("glass", w.intersection(R(x0, x1, 3.6, 7))), (D, R(x0, x1, 3.0, 3.6)), ("clear", R(x0, x1, y0, 3.0))):
        f.relief(name, part, -.35, -.35, "none")
    for q in (x0 + 1.65, x1 - 1.65):
        f.relief(D, R(q - .04, q + .04, y0, 5.95), -.31, -.31, "none")
    f.relief(D, R(x0, x1, 4.35, 4.43), -.31, -.31, "none")
    if i:
        f.relief(D, R(x0, x1, 1.45, 1.52), -.31, -.31, "none")
for y in (.9, 1.6, 2.3, 3.0, 3.7, 4.4, 5.1):
    for a, b in ((0, 1.0), (6.2, 8.5), (13.7, 16.56), (21.76, W)):
        f.relief("stone:joint", R(a, b, y, y + .04), .01, .01, "none")
# The glass door of number 5 under a thin canopy.
c = 3.6
f.box(D, c - 2.3, c + 2.3, 3.0, 3.1, -.3, .25)
for q in (-.95, 0, .95):
    f.box(D, c + q - .05, c + q + .05, .05, 2.7, -.35, -.25, (0, 1))
f.box(D, c - 1, c + 1, 2.65, 2.78, -.35, -.25)
h.sign("5", 1.3, 2.2, 1.9, 2.5, -.33, ST, .17)
f.railing("iron", 6.25, W - .1, 0, 1.5, .22, 1.2)
h.counter(1.3, 3.4)
h.save()
