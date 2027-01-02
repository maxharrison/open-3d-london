from big_r3 import *

B, R, C = "brick", "brick:red", "stucco"
h = Big("117", BASE | EXTRA | {B: (0x6f604b, 0, .9), R: (0x84503f, 0, .9), C: (0xd6ccb4, 0, .85)})
pts = {k: v for k, v in zip(("sw", "se", "n1", "e0", "w0", "w1"),
       ((529526.95, 180953.95), (529521.37, 180950.44), (529515.03, 180946.41), (529534.15, 180957.37), (529527.44, 180953.19), (529513.28, 180945.27)))}
# The long wall to the yard, seen over the street wall of Peter Street, and the end of the front part beside it.
yard = h.edge(pts["w1"], (529526.22, 180953.44))
side = h.edge(pts["w0"], pts["e0"])
a, b = h.fronts[0], h.fronts[1]
for f in (a, b, side, yard):
    h.cut(f)
TOP, LOW = 16.9, 15.55
ground, mid, up = (2.6, 5.35), (7.1, 10.2), (12.1, 14.95)


def arch(x0, x1, y0, y1, rise=.38):
    t = np.linspace(0, 1, 6)
    return s.Polygon([(x0, y0), (x1, y0), *[(x1 - (x1 - x0) * q, y1 - rise * (2 * q - 1) ** 2) for q in t]])


def window(w, kind):
    f = h.f
    x0, y0, x1, y1 = w.bounds
    f.reveal(B, w, -.14, 0)
    f.relief("sash", w, -.14, -.14, "none")
    m, t = (x0 + x1) / 2, y1 - .72
    for p, q in ((x0 + .11, m - .1), (m + .1, x1 - .11)):
        for r0, r1 in ((y0 + .1, (y0 + t) / 2 - .05), ((y0 + t) / 2 + .03, t - .06)):
            h.quad("glass", p, q, r0, r1, -.12)
            h.quad("sash", (p + q) / 2 - .016, (p + q) / 2 + .016, r0, r1, -.105)
    f.relief("glass", w.buffer(-.1, join_style="mitre").intersection(box_(x0, t + .03, x1, y1)), -.12, -.12, "none")
    h.quad("sash", m - .3, m - .26, t, y1 - .1, -.105), h.quad("sash", m + .26, m + .3, t, y1 - .1, -.105)
    if kind == 0:
        o = arch(x0 - .17, x1 + .17, y0, y1 + .3).difference(arch(x0, x1, y0 - 1, y1)).intersection(box_(x0 - 1, y1 - .36, x1 + 1, y1 + 1))
        f.relief(R, o, 0, .03, "none")
    else:
        f.box(R, x0 - .08, x1 + .08, y1, y1 + .32, 0, .03)
        f.box("sash", x0 - .05, x1 + .05, y0 - .1, y0, 0, .08, (0, 4))
        if kind == 1:
            f.box(R, x0, x1, y0 - .65, y0 - .1, 0, .03)


def wall(f, xs, width=1.75, top=TOP, blind=False, more=(), ext=.1):
    """xs: the middle of each window for the three floors."""
    h.use(f)
    W = h.W
    ws = []
    for k, (r, row) in enumerate(zip((ground, mid, up), xs)):
        ws += [(arch(x - width / 2, x + width / 2, *r) if k == 0 else box_(x - width / 2, r[0], x + width / 2, r[1]), k) for x in row]
    h.face(B, DEEP, top, [w for w, _ in ws] + [w for w, _ in more])
    for w, k in ws:
        window(w, k)
    f.box(R, 0, W, 11.1, 11.5, 0, .07)
    f.box(R, 0, W, 11.2, 11.38, .07, .1)
    if blind:
        for x in xs[2]:
            o = arch(x - width / 2 - .45, x + width / 2 + .45, 11.5, top - .05, .9)
            f.relief(R, o.difference(arch(x - width / 2 - .25, x + width / 2 + .25, 11.4, top - .25, .8)), 0, .05, "none")
    out = .75
    h.eaves(C, [(0, top), (.12, top + .05), (.2, top + .5), (.45, top + 1.0), (out, top + 1.35), (out, top + 1.5)], -ext, W + ext)
    h.eaves("slate", [(out, top + 1.5), (out + .08, top + 1.55), (out + .08, top + 1.68), (-.5, top + 1.85)], -ext - .05, W + ext + .05)


pipe = lambda x, top=TOP, y0=0: h.f.box("iron", x - .06, x + .06, y0, top, 0, .13, (4, 0))
# Hopkins Street
K = a.length / 925
X = lambda p: (p - 125) * K
wall(a, ([X(509), X(649), X(797)], [X(502), X(643)], [X(496), X(638)]), ext=.7)
for p in (158, 1003):
    pipe(X(p))
pipe(X(590), TOP, 2.2)
a.box("sash", X(178), X(238), 4.7, 5.0, 0, .03)
for x0, x1 in ((0, .3), (a.length - .3, a.length)):
    a.box(R, x0, x1, 0, TOP, 0, .03, (4, 0))
# Ingestre Place
K2 = b.length / 440
Z = lambda p: (p - 75) * K2
c = [Z(205), Z(373)]
wall(b, (c, c, c), 1.5, blind=True)
b.box(R, Z(274), Z(297), 7.1, 13.6, 0, .09)
b.box(R, Z(490), Z(503), 0, TOP, 0, .04, (4, 0))
pipe(Z(510))
# The end beside the yard, over Peter Street
wall(side, ([1.9, 4.3],) * 3, 1.5, blind=True)
side.box(R, 3.02, 3.2, 7.1, 13.6, 0, .09)
pipe(.1)
# The long wall: windows and a stair bay, at the lower height that the survey gives.
L = yard.length
ups = [L - 1.35, L - 3.8, L - 6.3]
st = L - 8.7
stair = [(box_(st - .75, y0, st + .75, y1), 9) for y0, y1 in ((4.0, 5.3), (6.9, 8.2), (9.2, 10.5), (12.4, 13.7))]
wall(yard, (ups, ups, ups), 1.5, LOW, True, stair)
for w, _ in stair:
    yard.reveal(B, w, -.14, 0)
    h.panes(w, "sash", 2, 1, -.14, .08)
wing = h.plan.intersection(s.Polygon([h.pt(q) for q in ((529521.37, 180950.44), (529526.22, 180953.44), (529529.03, 180949.06), (529523.98, 180946.06))]))
out = s.Polygon([yard.at(t, 0, d)[[0, 2]] * [1, -1] for t, d in ((-1, .13), (L + .3, .13), (L + .3, 9), (-1, 9))])
main = h.plan.difference(out)
front = h.band_of(-1, 8).intersection(main)
rest = main.difference(h.band_of(-1, 8))
h.walls(B, h.plan.intersection(out), DEEP, 3.2, "slate")
h.plan = main
far = h.band_of(27, 60)
h.body(B, [(front, TOP + 1.7), (rest.difference(far), LOW + 1.7), (far, 8.3)])
h.save()
