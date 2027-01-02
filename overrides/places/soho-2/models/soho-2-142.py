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


def rail(f, name, s0, s1, h0, h1, d, pitch=.14):
    """A railing of flat bars."""
    for h in (h0 + .08, h1 - .05):
        f.box(name, s0, s1, h, h + .05, d - .02, d + .02, (0, 3, 5))
    n = max(2, round((s1 - s0) / pitch / 1.6))
    for k in range(n):
        c = s0 + (k + .5) * (s1 - s0) / n
        f.relief(name, s.box(c - .014, h0, c + .014, h1), d, d, "none")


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


B, C, K = "brick", "stucco:concrete", "iron"
h = Block("142", BASE | {B: (0x8a7060, 0, .9), C: (0x86837a, 0, .9), "brick:dark": (0x62463c, 0, .9), "sash:steel": (0x777d7e, 0, .6), "iron:shutter": (0x6e6e69, .2, .6),
                         "green": (0x50663a, 0, .9), "stone": (0xa39c8e, 0, .8), "brick:red": (0x96543e, 0, .9)},
          [(6.9, 32.3, 0, 16)], 16.1)
reg, low = setup(h)
f, X, W, H = h.f, h.X, h.W, h.H
Y = lambda p: 2.9 + (p - 3.05) * .974          # the picture is stretched, so the floors are fitted to the survey
roofs, head, tower, top = h.j["roofs"], 2.9, X(10.25), 19.4
low(B, head, "brick:dark", "stone")
core = h.plan.difference(h.strips(.42))
for k, r in enumerate(roofs):
    h.prism(B, core.intersection(reg(-60, 60, r["from_front"] - (k == 0), 60 if r is roofs[-1] else r["to"])), head, H - .3 if k == 0 else r["height"], "slate")
h.prism(B, core.intersection(reg(-9, tower, -1, 2.5)), H - .4, top - .3, "slate")
xs = [(7.15, 8.05), (9.05, 10.1), (11.5, 12.2), (13, 14), (14.7, 15.7), (16.4, 17.4), (18.2, 19.2), (20, 21), (21.55, 22.1), (23.9, 25.4), (26.9, 28.2), (29.4, 30.8)]
deep = {0, 1, 3, 7, 9, 10}
holes = []
for i, (a, b) in enumerate(xs):
    a, b = X(a), X(b)
    for j, (y0, y1) in enumerate(((4.5, 6), (7, 8.65), (9.8, 11.8), (12.9, 14.9))):
        y0 = Y(y0) - (.5 if (i in deep if j == 0 else (i * 3 + j) % 5 == 0) and j < 3 else 0)
        holes.append((seg(a, b, y0, Y(y1), .16, 3) if j < 3 else s.box(a, y0, b, Y(y1)), j))
small = [s.box(X(c) - .4, 16.2, X(c) + .4, 17.8) for c in (7.5, 8.5, 9.5)]
# The ground floor: a concrete frame with shutters and a glazed door.
G = lambda a, b, y0=0, y1=2.35: s.box(X(a), y0, X(b), y1)
shut = [G(11.7, 12.9), G(13.4, 16.2), G(20, 22.7), G(23.7, 26.5)]
deepg = [G(7.9, 10.1), G(27.9, 29.6)]
vent = G(10.4, 11.2, .1)
door = seg(X(16.7), X(19.5), 0, 2.95, .45, 6)
h.face(C, DEEP, head, [*shut, *deepg, vent, door.intersection(s.box(0, 0, 99, head))])
h.face(B, head, H, [w for w, _ in holes], s0=0)
h.face(B, H, top, small, s1=tower)
for w, j in holes:
    jamb(h, w, B, -.2)
    f.relief("glass", w, -.2, -.2, "none")
    x0, y0, x1, y1 = w.bounds
    n = 3 if x1 - x0 > 1.3 else 2
    for k in range(1, n):
        c = x0 + k * (x1 - x0) / n
        f.relief("sash:steel", s.box(c - .025, y0, c + .025, y1 - (.12 if j < 3 and n == 3 else 0)), -.18, -.18, "none")
    for y in (y0 + (y1 - y0) * .36, y0 + (y1 - y0) * .7):
        f.relief("sash:steel", s.box(x0, y, x1, y + .05), -.18, -.18, "none")
    if j < 3:
        a, b = x0 + (x1 - x0) / 3, x1 - (x1 - x0) / 3
        f.relief("brick:dark", s.Polygon([(x0 - .1, y1 - .2), (x0, y1 - .16), (a, y1 - .018), (b, y1 - .018), (x1, y1 - .16), (x1 + .1, y1 - .2), (x1 + .12, y1 + .02), (b, y1 + .2), (a, y1 + .2), (x0 - .12, y1 + .02)]), .012, .012, "none")
    else:
        f.relief("brick:dark", s.box(x0 - .1, y1, x1 + .1, y1 + .25), .012, .012, "none")
for w in small:
    jamb(h, w, B, -.2)
    f.relief("glass", w, -.2, -.2, "none")
for w in shut:
    shutter(h, w, C, "iron:shutter", K, -.35, .35)
    f.box(K, w.bounds[0], w.bounds[2], 2.1, 2.35, -.35, -.25, (1, 4))
shutter(h, vent, C, "iron:shutter", K, -.1, .4)
for w, side in zip(deepg, (1, -1)):
    x0, y0, x1, y1 = w.bounds
    f.reveal(C, w, -1.6, 0)
    f.relief(C, w, -1.6, -1.6, "none")
    m = (x0 + x1) / 2 + side * .4
    f.box("sash", m - .5, m + .5, .05, 2.05, -1.6, -1.55, (0, 4))
    f.box(K, x0, x1, 2.1, 2.35, -1.0, -.9)
x0, _, x1, _ = door.bounds
f.reveal(C, door, -.4, 0)
f.relief("clear", door, -.4, -.4, "none")
f.relief("sash:steel", door.difference(door.buffer(-.08, join_style="mitre")), -.4, -.34, "none")
f.box("sash:steel", x0, x1, 2.15, 2.3, -.4, -.3, (4,))
for k in range(1, 8):
    c = x0 + k * (x1 - x0) / 8
    f.box("sash:steel", c - (.05 if k % 4 == 0 else .02), c + (.05 if k % 4 == 0 else .02), .0, 2.75, -.4, -.35, (0, 1, 4))
for y in (.5, 1.05, 1.6):
    f.relief("sash:steel", s.box(x0, y, x1, y + .05), -.35, -.35, "none")
h.lights(x0 + .3, x1 - .3, 2.3, -1.4, 2, "sash")
f.box(C, 0, W, head - .22, head + .05, -.05, .1)
for a, b in ((6.9, 7.8), (12.95, 13.35), (16.25, 16.6), (19.6, 19.95), (22.8, 23.6), (26.6, 27.8), (29.7, 31.4)):
    f.box(C, X(a), X(b), DEEP, head - .2, 0, .09, (0, 4))
for a in (12.9, 16.4, 19.85, 23.7):
    f.box("sash", X(a) - .13, X(a) + .13, 2.38, 2.6, .09, .15, (1, 4))
# The newer bricks above the door, pipes, parapet and roof garden.
f.relief("brick:red", s.union_all([s.box(X(a), Y(4.45), X(b), Y(5.35)) for a, b in ((14.05, 14.65), (15.75, 16.35), (17.45, 18.15))]), .008, .008, "none")
for a in (10.5, 22.45, 26.3):
    f.beam(K, (X(a), 3.6), (X(a), H - .3), .2, .14, .075)
    f.box(K, X(a) - .28, X(a) + .28, H - .75, H - .3, 0, .3)
f.beam(K, (X(10.5), 3.65), (X(13.2), 3.55), .14, .12, .07)
for s0, s1, y in ((tower, W, H), (0, tower, top)):
    f.box("stone", s0, s1, y - .1, y + .08, -.5, .08)
f.box("brick:dark", tower, W, H - .75, H - .65, 0, .05)
rail(f, K, tower, W, H, H + 1.1, -.4, 1.2)
h.save()
