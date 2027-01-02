from block import *


def setup(h):
    """Regions of the plan by metres along a front and behind it, and a ground floor without the upper body."""
    def reg(s0, s1, d0, d1, i=0):
        f = h.sides[i][0]
        q = lambda t, d: f.a + f.along * t - f.out * (d - .12)
        return h.plan.intersection(s.Polygon([q(s0, d0), q(s1, d0), q(s1, d1), q(s0, d1)]))

    def low(wall, head, inner, floor):
        h.slab, h.j["roofs"], H = (lambda a, b: reg(-60, 60, a, b)), [{"from_front": 0, "to": 9, "height": 0}], h.H
        h.H = head + .6
        h.body(wall, head, inner=inner, floor=floor)
        h.H = H
        h.use(0)
    return reg, low


def seg(x0, x1, h0, h1, rise, n=4):
    """An opening with a flat curved head."""
    t = np.linspace(1, -1, n + 1)
    return s.Polygon([(x0, h0), (x1, h0), *[((x0 + x1) / 2 + q * (x1 - x0) / 2, h1 - rise * q * q) for q in t]])


def jamb(h, w, wall, d):
    """The head and sides of an opening over the street. Nobody sees its bottom."""
    f, mid = h.f, h.f.at(w.centroid.x, w.centroid.y, d / 2)
    low, pts = w.bounds[1], list(w.exterior.coords)
    for a, b in zip(pts, pts[1:]):
        if a[1] == b[1] == low:
            continue
        p, q, r, t = f.at(*a, 0), f.at(*b, 0), f.at(*b, d), f.at(*a, d)
        f.m.add(wall, [v if np.dot(np.cross(v[1] - v[0], v[2] - v[0]), mid - v[0]) > 0 else v[::-1] for v in ([p, q, r], [p, r, t])])


def shutter(h, w, wall, name, line=None, d=-.2, step=.3):
    """A closed roller door."""
    h.f.reveal(wall, w, d, 0)
    h.f.relief(name, w, d, d, "none")
    x0, y0, x1, y1 = w.bounds
    for k in range(1, int((y1 - y0) / step) if line else 0):
        h.f.relief(line, s.box(x0, y0 + k * step, x1, y0 + k * step + .04), d + .01, d + .01, "none")


S, K, D = "stone", "iron", "stone:dark"
h = Block("144", BASE | {S: (0xcfc8ba, 0, .8), D: (0x5a5c58, 0, .8), "stucco:in": (0xb98d5e, 0, .8), "sash:steel": (0x33373c, .2, .5), "iron:shutter": (0x3b3d3e, .2, .6),
                         "sash:tile": (0x27452f, .1, .3), "lamp": (0xffc878, 0, .4), "wood": (0xa86a38, 0, .7), "sash": (0xdedad2, 0, .8)},
          [(3.5, 44.6, 0, 15), (2.1, 29.3, 0, 15)], 15.0)
h.keep = ("lamp",)
reg, low = setup(h)
f, X, W, H = h.f, h.X, h.W, h.H
head, e, lt, tower = 4.5, X(20.95), 11.4, 18.1
low(S, head, "stucco:in", "wood")
core = h.plan.difference(h.strips(.42))
east = reg(-60, e, -5, 7)
h.prism(S, core.intersection(east), head, lt - .3, "slate")
h.prism("slate", core.intersection(reg(-60, e, 1.9, 7)), lt - .3, 13.2)
h.prism(S, core.difference(east), head, H - .3, "slate")
h.prism(S, h.plan.difference(h.strips(3)).difference(reg(-60, e, -5, 7)), H - .3, 18.0, "slate")
h.prism("slate", h.plan.difference(h.strips(7)).intersection(reg(-60, 60, 7, 27)), 17.9, 20.9)
rows = ((5.5, 7.4), (8.6, 10.6), (12.05, 13.7))


def glazed(shapes):
    """Steel windows of three lights with one bar across."""
    for w in shapes:
        x0, y0, x1, y1 = w.bounds
        jamb(h, w, S, -.3)
        h.f.relief("glass", w, -.3, -.3, "none")
        for k in ((.22, .78) if x1 - x0 > 1.2 else ()):
            h.f.relief("sash:steel", s.box(x0 + k * (x1 - x0) - .025, y0, x0 + k * (x1 - x0) + .025, y1), -.265, -.265, "none")
        m = y0 + (y1 - y0) * .52
        if x1 - x0 > 1.2:
            h.f.relief("sash:steel", s.box(x0, m, x1, m + .05), -.265, -.265, "none")


def ledge(s0, s1, at):
    """The dark cornice over the ground floor, with its stepped brackets."""
    h.f.box(D, s0, s1, 4.95, 5.25, 0, .14)
    for p in at:
        for k, (half, y) in enumerate(((.34, 4.7),)):
            h.f.box(D, h.X(p) - half, h.X(p) + half, y, y + .25, 0, .14 - k * .03, (1, 3, 4, 5))


def eaves(s0, s1, gaps):
    """The top floor lies back under a ledge, with paired brackets between its windows."""
    h.f.box(S, s0, s1, 11.65, 11.9, 0, .14)
    h.f.box(S, s0, s1, 14.0, 14.2, 0, .12)
    for p in gaps:
        h.f.box(S, h.X(p) - .2, h.X(p) + .2, 13.5, 14.0, 0, .12, (1, 3, 4, 5))


# Sheraton Street.
R = lambda a, b, y0, y1: s.box(h.X(a), y0, h.X(b), y1)
left = [R(a, b, *r) for r in rows[:2] for a, b in ((11.35, 12.8), (13.9, 15.45), (16.5, 18.2), (19.15, 20.75))]
bays = ((22.1, 23.85), (24.8, 26.75), (27.8, 29.75), (30.85, 32.8), (34, 35.9), (37.3, 39.2), (40.5, 42.3))
right = [R(a, b, *r) for r in rows for a, b in bays]
load, shut, ent1, ent2 = R(5, 9.6, 0, 3.0), R(11.1, 15.05, 0, 3.1), R(16.8, 20.75, 0, 3.1), R(22.1, 26.6, 0, 3.2)
show = [R(27.95, 35.75, .25, 3.3), R(37.4, 42.1, .25, 3.3)]
h.face(S, head, lt, left, s1=e)
h.face(S, head, H, right, s0=e)
h.face(S, DEEP, head, [load, shut, ent1, ent2, *show])
glazed(left + right)
for a, b, y0, y1 in [(p, p + .28, 8.9, 10.4) for p in (4.4, 5.1, 5.7, 6.6, 7.2, 8.05, 8.7, 9.3)] + [(p, p + .28, 6.3, 7.3) for p in (4.8, 5.3, 5.8, 8.1, 8.75, 9.35)]:
    f.relief("sash:steel", R(a, b, y0, y1), .01, .01, "none")
ledge(X(10.1), W, (15.6, 21.4, 27.5, 33.7, 40))
f.box(D, 0, X(10.1), 5.0, 5.08, 0, .04)
eaves(e, W, (24.3, 27.3, 30.3, 33.4, 36.6, 39.85))
f.box(S, e, X(21.9), head, H + .5, -.5, .1)
for p in (7.5, 9.9, 12.4, 14.9, 17.5, 20):
    c = X(p)
    f.box("slate", c - .75, c + .75, lt - .2, 13.0, -2.4, -.5, (0, 4))
    w = s.box(c - .55, lt + .15, c + .55, 12.8)
    f.relief("glass", w, -.49, -.49, "none")
    f.relief(S, s.box(c - .68, lt, c + .68, 12.93).difference(w), -.48, -.48, "none")
f.box("slate", 0, e, lt, lt + .1, -.6, .08, (0, 4, 5))
f.box(S, e, W, H, H + .08, -.55, .05)
f.reveal("sash", load, -2.2, 0)
f.relief("sash", load, -2.2, -2.2, "none")
f.box(K, X(7.5), X(9.1), .05, 2.7, -2.2, -2.15, (0, 4))
shutter(h, shut, S, "iron:shutter", K, -.2, .3)
for w, doors in ((ent1, (17.9, 18.9)), (ent2, (24.5, 26.5))):
    h.shopwin(w, S, 3, K)
    x0, _, x1, _ = w.bounds
    f.box("iron:shutter", x0, x1, 2.6, w.bounds[3], -.16, -.1, (4,))
    a, b = X(doors[0]), X(doors[1])
    r = s.box(a, .05, b, 2.5)
    f.relief(K, r.buffer(.08, join_style="mitre").difference(r), -.1, -.1, "none")
    for q in (-.1, .07):
        f.box("lamp", (a + b) / 2 + q, (a + b) / 2 + q + .03, .5, 2.1, -.1, -.05, (0, 1, 3, 4, 5))
for w in show:
    h.shopwin(w, S, 2, K)
    x0, _, x1, _ = w.bounds
    f.box("sash:tile", x0, x1, .25, .5, -.5, -.2, (0, 4))
for a, b in ((28.5, 35),):
    f.box("wood", X(a) + 1, X(b) - 1, .04, .5, -1.5, -1.0, (0, 3, 4, 5))
# Wardour Street, with the tower over the door.
h.use(1)
f, X, W = h.f, h.X, h.W
t0, t1 = X(11.75), X(17.55)
side = ((3.6, 5.3), (6.3, 8.3), (9.45, 11.4), (18.0, 20.0), (21.3, 23.5), (25, 27.1))
mid = ((13.15, 13.65), (14.1, 15.1), (15.6, 16.1))
wl = [R(a, b, *r) for r in rows for a, b in side]
wt = [R(a, b, *r) for r in (*rows[:2], (11.95, 13.9), (15.2, 16.9)) for a, b in mid]
shops = [R(3.3, 11.4, .35, 3.3), R(18, 27.6, .35, 3.5)]
door = R(12.9, 16.4, 0, 3.7)
h.face(S, DEEP, head, [*shops, door])
h.face(S, head, H, wl + [w for w in wt if w.bounds[3] < H])
h.face(S, H, tower, wt[-3:], s0=t0, s1=t1)
h.prism(S, core.intersection(reg(t0, t1, -1, 3.4, 1)), H - .4, tower - .3, "slate")
glazed(wl + wt)
ledge(0, t0, (4, 7, 10.2))
ledge(t1, W, (19.2, 23, 27))
f.box(D, t0, t1, 5.1, 5.25, 0, .14)
eaves(0, X(11.6), (5.8, 8.9, 11.5))
eaves(X(17.7), W, (17.9, 20.7, 24.3))
for a, b in ((11.75, 12.9), (16.4, 17.55)):
    f.box(S, X(a), X(b), DEEP, 4.9, 0, .1, (0, 4))
    for k in range(3):
        c = X((a + b) / 2) - .15 + k * .12
        f.relief(D, s.box(c, 2.9, c + .05, 3.5), .105, .105, "none")
    f.box(S, X(a), X(b) if a < 12 else X(b), 5.25, tower, 0, .06, (0, 4))
for p in (13.87, 15.35):
    f.box(S, X(p) - .12, X(p) + .12, 5.25, tower, 0, .1, (0, 4))
f.box(S, t0 - .05, t1 + .05, tower - .1, tower + .1, -.6, .12)
f.box(S, X(13.3), X(16), tower, tower + .7, -.6, .06)
for a, b in ((0, t0), (t1, W)):
    f.box(S, a, b, H, H + .08, -.55, .05)
h.sign("FILM HOUSE", X(13.0), X(16.3), 4.2, 4.72, .01, D, .2)
f.reveal("sash:tile", door, -1.2, 0)
x0, _, x1, _ = door.bounds
f.relief(K, s.box(x0, 2.5, x1, 3.7), -1.2, -1.2, "none")
m = (x0 + x1) / 2
for a, b in ((x0, m - 1.05), (m + 1.05, x1)):
    f.relief("sash:tile", s.box(a, 0, b, 2.5), -1.2, -1.2, "none")
for a, b in ((m - 1.05, m), (m, m + 1.05)):
    w = s.box(a, 0, b, 2.5)
    f.relief("clear", w, -1.2, -1.2, "none")
    f.relief(K, w.difference(w.buffer(-.09, join_style="mitre")), -1.2, -1.14, "none")
for w, n in zip(shops, (2, 3)):
    h.shopwin(w, S, n, K)
    a, _, b, _ = w.bounds
    f.box("sash:tile", a, b, .35, .55, -.5, -.2, (0, 3, 4, 5))
    f.box("wood", b - 2.4, b - .6, .04, .5, -1.5, -1.0, (0, 3, 4, 5))
h.save()
