from block import *

ST, IN, D, J, LET = "stone", "stucco:in", "sash:dark", "stone:shade", "iron:letters"
h = Block("142", BASE | {ST: (0xd3c6b2, 0, .8), IN: (0xd8cdb8, 0, .8), D: (0x24272b, .1, .5), J: (0xa2947f, 0, .9), LET: (0x54483c, 0, .8),
                         "lamp": (0xffd24a, 0, .4), "wood": (0x6b3d2a, 0, .7), "green": (0x4a6b3a, 0, .9)}, [(0, 1, 0, -1)] * 2, 18.9)
R = lambda x0, x1, y0, y1: s.box(x0, y0, x1, y1)
h.body(ST, 3.6, inner=IN)
H = 18.9
rows = ((8.65, 10.75), (12.1, 14.1), (15.3, 16.95))


def sides():
    f, W = h.f, h.W
    f.cornice(ST, 0, W, 7.95, 8.35, .3, 0, False)
    f.cornice(ST, 0, W, 17.9, H, .6)
    f.row(ST, .15, W - .15, 1.9, .5, 17.55, 18.1, 0, .35)
    h.parapet(ST, H, "slate")


def piers(spans, y1=7.0):
    for a, b in spans:
        h.f.box(ST, a, b, 0, y1, 0, .06, (0, 1, 4))
        for k in range(1, 7):
            h.f.relief(J, R(a, b, k, k + .045), .07, .07, "none")
        h.f.box(ST, a + .1, b - .1, 6.9, 7.9, 0, .2, (4,))


def glass(w, n, seat=.55):
    """One tall opening: shop window, dark panel with a ring, and the window over it."""
    f = h.f
    x0, _, x1, _ = w.bounds
    f.reveal(ST, w, -.2)
    top = R(x0, x1, 4.85, 7.0)
    h.win(top, ST, n, 1, -.2, None, D, False)
    f.relief(D, R(x0 + .05, x1 - .05, 6.2, 6.27), -.16, -.16, "none")
    f.box(D, x0, x1, 3.55, 4.85, -.2, -.02, (3, 5, 4))
    for y in (3.55, 4.75):
        f.relief(J, R(x0, x1, y + .03, y + .06), -.01, -.01, "none")
    c = (x0 + x1) / 2
    ring = s.Point(c, 4.2).buffer(.36, quad_segs=2)
    f.relief(J, ring.difference(ring.buffer(-.07)), -.005, -.005, "none")
    if seat:
        h.win(R(x0, x1, seat, 3.55), ST, n, 1, -.2, None, D, False, "clear")
        f.box(D, x0, x1, 0, seat, -.2, .03, (0, 4))


# The long side on Lower John Street.
f, W = h.f, h.W
cols = ((1.66, 3.7), (4.75, 6.8), (7.85, 9.9))
ups = [R(a, b, c, d) for a, b in cols for c, d in rows]
tall = [R(a, b, DEEP + .2, 7.0) for a, b in ((1.45, 3.9), (4.55, 7.0), (7.65, 10.1))]
stair = [R(11.95, 12.65, c, d) for c, d in ((4.0, 5.5), (6.2, 6.9), (10.2, 11.5), (13.0, 14.1))]
rounds = [s.Point(12.3, y).buffer(.38, quad_segs=3) for y in (8.95, 15.9)]
t = np.linspace(0, np.pi, 7)
door = s.Polygon([(11.55, .3), (13.05, .3), *((12.3 + .75 * np.cos(q), 2.2 + .7 * np.sin(q)) for q in t)])
h.face(ST, DEEP, H, ups + tall + stair + rounds + [door])
for w in ups:
    h.win(w, ST, 2, 1, -.22, None, D)
    x0, y0, x1, y1 = w.bounds
    f.relief(D, R(x0, x1, y1 - .6, y1 - .53), -.18, -.18, "none")
    f.box(ST, x0 - .1, x1 + .1, y0 - .14, y0, -.03, .1, (4,))
for w in stair + rounds:
    f.reveal(ST, w, -.2)
    f.relief("glass", w, -.2, -.2, "none")
for w in stair:
    f.box(ST, w.bounds[0] - .15, w.bounds[2] + .15, w.bounds[1] - .12, w.bounds[1], 0, .12, (4,))
for w in tall:
    glass(w, 2)
for a, b in ((0, 1.5), (3.95, 4.5), (7.05, 7.6), (10.2, 11.2), (13.5, W)):
    f.box(ST, a, b, 8.35, 17.6, 0, .07, (0, 1, 4))
sides()
piers(((.02, 1.35), (10.2, 11.3), (13.3, W - .02)))
for a, b in ((3.95, 4.5), (7.05, 7.6)):
    f.box(ST, a, b, 0, 7.0, 0, .08, (0, 1, 4))
    f.box(ST, a - .06, b + .06, 6.8, 7.0, .05, .16, (4,))
h.sign("FINTEX OF LONDON", 2.6, 8.9, 7.35, 7.75, .01, LET, .16)
# The arched door to the offices under a curved hood.
f.reveal(ST, door, -.35)
f.relief("wood", door, -.35, -.35, "none")
f.relief(D, R(12.28, 12.32, .3, 2.85), -.34, -.34, "none")
for a in (11.7, 12.45):
    for y in (.5, 1.4):
        f.relief(D, R(a, a + .45, y, y + .7), -.34, -.34, "none")
hood = s.Polygon([(11.25, 2.75), *((12.3 - 1.15 * np.cos(q), 2.75 + .75 * np.sin(q)) for q in t), (13.35, 2.75), *((12.3 + .85 * np.cos(q), 2.75 + .5 * np.sin(q)) for q in t)])
f.relief(ST, hood.buffer(0), 0, .27)
f.box("stone", 11.4, 13.2, 0, .3, -.35, .2)
f.railing("iron", .1, 11.3, 0, 1.0, .22, 1.1)
f.box(D, .55, .63, 2.9, 3.4, .06, .26)

# The narrow front on the square.
h.use(1)
f, W = h.f, h.W
ups = [R(a, b, c, d) for a, b in ((1.45, 2.35), (2.75, 4.92), (5.32, 6.22)) for c, d in rows]
big = R(1.3, W - 1.3, DEEP + .2, 7.0)
h.face(ST, DEEP, H, ups + [big])
for w in ups:
    h.win(w, ST, 1, 1, -.22, None, D)
for c, d in rows:
    for a, b in ((c - .17, c - .03), (d + .2, d + .36)):
        f.box(ST, 1.3, 6.37, a, b, 0, .12, (4,))
glass(big, 3, 0)
sides()
piers(((.02, 1.2), (W - 1.2, W - .02)))
for c in (.65, W - .65):
    f.box(ST, c - .35, c + .35, 16.1, 17.5, 0, .18, (4,))
    f.bump(ST, c, 16.9, .32, .18, .1, 6)
h.sign("FINTEX OF LONDON", 1.5, W - 1.5, 7.3, 7.72, .01, LET, .16)
x0, x1 = 2.95, 4.72
for w in (R(1.3, x0, .6, 3.55), R(x1, W - 1.3, .6, 3.55)):
    h.shopwin(w, D, 1, D)
    f.box(D, w.bounds[0], w.bounds[2], 0, .6, -.2, .02)
h.door(R(x0, x1, .05, 3.0), D, D, 0, -.3, True, D, "lamp")
f.box("wood", x0, x1, 3.0, 3.5, -.2, .03)
h.sign("YOLK", x0 + .1, x1 - .1, 3.07, 3.43, .04, "lamp", .18)
# The attic set back on the roof.
f.box(ST, 1.1, W - 1.1, H - .3, 21.2, -6, -.8)
f.box("slate", .95, W - .95, 21.2, 21.35, -6.1, -.6)
a = R(1.9, W - 1.9, 19.25, 20.75)
f.relief("glass", a, -.78, -.78, "none")
f.relief(D, a.difference(a.buffer(-.09, join_style="mitre")), -.76, -.76, "none")
for x in (2.95, W - 2.95):
    f.relief(D, R(x - .1, x + .1, 19.25, 20.75), -.76, -.76, "none")
# Inside: the counter and tables of the sandwich shop.
h.counter(2.2, 5.4, "wood", "sash")
h.lights(1.5, 6.2, 2.8, -.9, 3)
h.use(0)
h.cafe(5.8, -.9)
h.save()
