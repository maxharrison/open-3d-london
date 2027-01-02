from block import *

ST, IN, D, J = "stone", "stucco:in", "sash:dark", "stone:shade"
h = Block("66", BASE | {ST: (0xd2c4ae, 0, .8), IN: (0x8c3a30, 0, .8), D: (0x23292e, 0, .5), J: (0xa8987f, 0, .9), "red": (0xff5f95, 0, .5),
                        "lamp": (0xffc870, 0, .4), "wood": (0xe4b6c4, 0, .7)}, [(0, 1, 0, -1)] * 2, 20.6)
# There is no picture of the back in Bridle Lane: it stays plain.
h.sides = h.sides[:1]
R = lambda x0, x1, y0, y1: s.box(x0, y0, x1, y1)
h.body(ST, 3.7, inner=IN)
f, W, H = h.f, h.W, 20.6
EN = lambda t, d: tuple(f.a + f.along * t + f.out * d)
C = W / 2


def slab(name, pts, y0, y1, grow=0):
    """An upright block on the front with an underside. pts are (along, out)."""
    p = s.Polygon([(pts[0][0], -.1), *pts, (pts[-1][0], -.1)]).buffer(grow, join_style="mitre")
    q = [EN(*c) for c in list(p.exterior.coords)[:-1]]
    h.m.prism(name, q, y0, y1)
    v = [np.array([e, y0, -n]) for e, n in q]
    t = [[v[0], v[i], v[i + 1]] for i in range(1, len(v) - 1)]
    h.m.add(name, [k if np.cross(k[1] - k[0], k[2] - k[0])[1] < 0 else k[::-1] for k in t])


t = np.linspace(0, np.pi, 9)
arch = s.Polygon([(.95, 4.65), (W - .95, 4.65), *((C + (C - .95) * np.cos(q), 5.5 + 1.55 * np.sin(q)) for q in t)])
side = [R(a, a + .75, c, d) for a in (.8, W - 1.55) for c, d in ((8.35, 10.15), (11.75, 13.5), (14.75, 16.6), (17.9, 19.4))]
shop = R(.65, W - .75, DEEP + .1, 3.5)
h.face(ST, DEEP, H, side + [arch, shop])
for w in side:
    h.win(w, ST, 1, 1, -.16, None)
    x0, y0, x1, y1 = w.bounds
    y = y0 + .55 * (y1 - y0)
    f.box(ST, x0, x1, y, y + .1, -.16, -.04, (4,))
    f.box(ST, x0 - .08, x1 + .08, y1 + .04, y1 + .16, 0, .09, (4,))
# The arched window over the shop, with a smaller arch in its bars.
h.win(arch, ST, 1, 1, -.25, None, "sash", False)
for x in (2.0, 2.95, W - 2.95, W - 2.0):
    f.relief("sash", R(x - .04, x + .04, 4.7, 6.95).intersection(arch), -.21, -.21, "none")
f.relief("sash", R(1, W - 1, 5.75, 5.85).difference(R(2.95, W - 2.95, 0, 9)), -.21, -.21, "none")
ring = s.Polygon([(2.95, 5.8), (W - 2.95, 5.8), *((C + (C - 2.95) * np.cos(q), 5.8 + .8 * np.sin(q)) for q in t[::2])])
f.relief("sash", ring.difference(ring.buffer(-.09, join_style="mitre")).intersection(R(0, W, 5.85, 9)), -.21, -.21, "none")
f.relief(ST, arch.buffer(.2, join_style="mitre", mitre_limit=1.3).difference(arch).intersection(R(0, W, 5.3, 9)), 0, .09)
# Pilasters, string courses and the great cornice.
for a, b in ((.02, .6), (1.68, 2.2), (W - 2.2, W - 1.68), (W - .6, W - .02)):
    f.box(ST, a, b, 8.1, 19.9, 0, .12, (0, 1, 4))
    for y in (10.9, 16.9):
        f.bump(ST, (a + b) / 2, y, .2, .12, .12, 6)
for a, b in ((.05, .6), (W - .6, W - .05)):
    f.box(ST, a, b, 0, 8.0, 0, .14, (0, 1, 4))
    f.box(ST, a - .04, b + .04, 7.1, 7.75, .1, .25, (4,))
    f.bump(ST, (a + b) / 2, 7.4, .24, .24, .1, 6)
f.cornice(ST, 0, W, 4.3, 4.6, .15)
f.cornice(ST, 0, W, 7.8, 8.2, .3)
f.box(ST, 0, W, 11.4, 11.55, 0, .18)
f.cornice(ST, 0, W, 14.0, 14.35, .3)
f.cornice(ST, 0, W, 17.3, 17.7, .35)
for a, b in ((0, 2.3), (W - 2.3, W)):
    f.cornice(ST, a, b, 19.9, H, .55)
# The round bay with three rows of windows.
pts = [(C + 1.5 * np.cos(q), .8 * np.sin(q)) for q in np.linspace(np.pi, 0, 6)]
slab(ST, pts, 8.0, 17.75)
slab(ST, pts, 7.75, 8.3, .14)
slab(ST, [(C + 1.1 * np.cos(q), .45 * np.sin(q)) for q in np.linspace(np.pi, 0, 4)], 7.3, 7.75)
f.box(J, C - .12, C + .12, 6.95, 7.75, 0, .4, (4,))
for a, b in ((8.55, 10.75), (12.1, 13.95), (15.1, 17.1)):
    for p, q in zip(pts, pts[1:]):
        g = Front(h.m, EN(*p), EN(*q), inside=EN(C, -4))
        L = g.length
        g.relief("sash", R(0, L, a - .1, b + .1), .01, .01, "none")
        g.relief("glass", R(.08, L - .08, a, b), .025, .025, "none")
        g.relief(ST, R(.08, L - .08, a + .55 * (b - a), a + .55 * (b - a) + .13), .05, .05, "none")
for y, e in ((11.0, .06), (14.15, .14), (17.35, .2)):
    slab(ST, pts, y, y + .25, e)
for k in range(4):
    p = .55 * (k - 1.5)
    f.bump(ST, C + p, 11.6, .2, .8 * np.sqrt(1 - (p / 1.5) ** 2) - .03, .1, 4)
# The half dome over the bay, the carving and the pointed gable.
dome = lambda r, y: [f.at(C + 1.5 * r * np.cos(q), y, .85 * r * np.sin(q)) for q in np.linspace(np.pi, 0, 7)]
v = []
for lo, hi in ((dome(1, 17.6), dome(.82, 18.35)), (dome(.82, 18.35), dome(.3, 18.9))):
    for k in range(6):
        v += [[lo[k], lo[k + 1], hi[k + 1]], [lo[k], hi[k + 1], hi[k]]]
h.m.add(ST, [q if np.cross(q[1] - q[0], q[2] - q[0]) @ (f.normal + [0, 1, 0]) > 0 else q[::-1] for q in map(np.array, v)])
PK = 22.7
tri = s.Polygon([(1.6, H - .3), (W - 1.6, H - .3), (C, PK)])
f.relief(ST, tri, -.9, .05)
f.relief(ST, s.LineString([(1.35, H - .25), (C, PK + .05), (W - 1.35, H - .25)]).buffer(.16, join_style="mitre", cap_style="flat"), -.95, .5)
for k in (-1.5, -1, -.5, .5, 1, 1.5):
    y = PK - .35 - abs(k) * 1.02
    f.box(J, C + k - .08, C + k + .08, y - .25, y, .05, .35, (1, 4))
for x, y, r in ((C, 20.6, .4), (C - .5, 20.1, .28), (C + .5, 20.1, .28), (C, 19.9, .3)):
    f.bump(ST, x, y, r, .05, .18, 5)
for x in (.35, 1.9, W - 1.9, W - .35):
    f.box(ST, x - .22, x + .22, H, H + .55, -.35, .15, (0,))
    f.lathe(ST, x, -.1, [(.2, H + .55), (.22, H + .95), (.02, H + 1.5)], 5)
h.parapet(ST, H)
# The restaurant: an open door, the long window and the door of number 10.
d0, win, d1 = R(.75, 1.95, .05, 3.35), R(2.1, 5.45, .75, 2.8), R(5.65, 6.75, .05, 3.35)
h.face(D, DEEP, 3.5, [d0, win, d1, R(-1, .65, -9, 9), R(W - .75, 9, -9, 9)], -.05)
h.door(d0, D, D, .8, -.25, True, D, "lamp")
h.shopwin(win, D, 2, D)
h.door(d1, D, D, .8, -.2, False, D, "lamp")
f.box(D, 2.1, 5.45, 2.9, 3.4, -.05, .03)
h.sign("MUKBANG POCHA", 2.15, 5.4, 2.97, 3.33, .035, "red", .17)
f.box(D, 2.1, 5.45, .1, .75, -.05, 0)
for c, d in ((2.8, -.9), (4.5, -.9), (3.6, -1.8), (1.4, -1.9)):
    h.cafe(c, d)
h.goods(1, 6.5, (1.7,), ("lamp", "sash", "red", "wood"), 8)
h.lights(.8, 6.6, 2.7, -1, 4)
h.save()
