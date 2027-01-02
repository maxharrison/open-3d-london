from block import *


class Long(Block):
    def slab(self, d0, d1):
        f = self.sides[0][0]
        q = lambda t, d: f.a + f.along * t - f.out * (d - IN)
        return self.plan.intersection(s.Polygon([q(-60, d0), q(90, d0), q(90, d1), q(-60, d1)]))


def flat(name, x0, x1, y0, y1, d):
    h.f.relief(name, s.box(x0, y0, x1, y1), d, d, "none")


def pane(w, wall, cols=1, cuts=(), d=-.15, wood="sash", glass="glass", ring=.06, bar=.05, out=0):
    """A window with flat bars. cuts are the heights of the cross bars, from 0 to 1."""
    f, (x0, h0, x1, h1) = h.f, w.bounds
    if out is not None:
        f.reveal(wall, w, d, out)
    f.relief(glass, w, d, d, "none")
    z = d + .03
    if ring:
        f.relief(wood, w.difference(w.buffer(-ring, join_style="mitre")), z, z, "none")
    for k in range(1, cols):
        c = x0 + (x1 - x0) * k / cols
        f.relief(wood, s.box(c - bar / 2, h0, c + bar / 2, h1).intersection(w), z, z, "none")
    for q in cuts:
        c = h0 + (h1 - h0) * q
        f.relief(wood, s.box(x0, c - bar / 2, x1, c + bar / 2).intersection(w), z, z, "none")


def arch(x0, x1, h0, h1, rise, n=4):
    t = np.linspace(-1, 1, n + 1)
    return s.Polygon([(x0, h0)] + [((x0 + x1) / 2 + (x1 - x0) / 2 * q, h1 - rise * q * q) for q in t] + [(x1, h0)])


def clothes(x0, x1, names, y=1.9, d=-1.3):
    """Coats on a rail, only their fronts."""
    f = h.f
    f.box(D, x0, x1, y, y + .04, d - .02, d + .02, (3, 4, 5))
    n = int((x1 - x0) / .42)
    for k in range(n):
        if k % 5 != 4:
            x = x0 + k * .42
            flat(names[k % len(names)], x, x + .32, y - .75 - .1 * (k % 3), y, d + .1)


B, D, Z, C = "brick", "sash:dark", "stone:bronze", "sash"
h = Long("30", BASE | {B: (0x45474d, 0, .8), D: (0x17181a, 0, .5), Z: (0xa38a68, .1, .6), "in": (0xb3a58c, 0, .9), "red": (0xa03a30, 0, .6),
                       "sash:pink": (0xf2788a, 0, .4), "wood": (0x5a4030, 0, .7), "green": (0x3f6a38, 0, .9), "sash:lime": (0x6fe070, 0, .4), "sash": (0xe8e5dc, 0, .6)},
         [(0, 1, 1, 0)] * 3, 14.0)
H, head = h.H, 3.65
h.j["roofs"] = [{"from_front": 0, "to": 60, "height": H}]
h.body(B, head, inner="in")
h.prism(B, h.plan.difference(h.strips(2.6)), H - .35, 16.9, "slate")
ROWS = ((4.25, 6.35), (7.3, 9.4), (10.3, 12.45))


def jambs(w, d=-.35):
    """The bronze sides and head of a deep window."""
    f, (x0, y0, x1, y1) = h.f, w.bounds
    mid, p = f.at((x0 + x1) / 2, (y0 + y1) / 2, d / 2), [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]
    for a, b in zip(p, p[1:]):
        q = [f.at(*a, d), f.at(*a, .0), f.at(*b, .0), f.at(*b, d)]
        t = np.array([[q[0], q[1], q[2]], [q[0], q[2], q[3]]])
        f.m.add(Z, t if np.dot(np.cross(t[0][1] - t[0][0], t[0][2] - t[0][0]), mid - q[0]) > 0 else t[:, ::-1])


def grid(bays, blind=()):
    holes = []
    for i, (a, b) in enumerate(bays):
        for k in range(4):
            x = a + k * (b - a - 1.07) / 3
            for r, (y0, y1) in enumerate(ROWS):
                w = s.box(x, y0, x + 1.07, y1)
                if r < 2 and (i, k) in blind:
                    continue
                holes.append(w)
                jambs(w)
                h.f.relief("glass", w, -.35, -.35, "none")
                if r == 0:
                    flat(Z, x, x + 1.07, y0, y0 + .95, .01)
                    for q in range(4):
                        c = x + .17 + q * .23
                        flat(D, c, c + .045, y0 + (.14, .5)[q % 2], y0 + (.45, .82)[q % 2], .02)
    return holes


def piers(xs):
    for a, b in xs:
        h.f.box(B, a, b, 3.7, H, 0, .1, (0, 1, 4))


def mele(x0, x1, y0, y1, d):
    """The neon name of the restaurant, half pink and half green."""
    m = x0 + (x1 - x0) * .55
    h.sign("MELE", x0, x0 + (x1 - x0) * .42, y0, y1, d, "sash:pink", .2)
    h.sign("E", m - .2 * (y1 - y0) - .1, m + .2 * (y1 - y0) + .1, y0, y1, d, "sash", .2)
    h.sign("PERE", x1 - (x1 - x0) * .4, x1, y0, y1, d, "sash:lime", .2)


f, W = h.f, h.W
bays = ((.4, 5.3), (6.0, 11.25), (12.05, 17.65), (18.55, 24.75))
h.face(B, 3.7, H, grid(bays, ((0, 1), (3, 2))))
piers(((0, .3), (5.42, 5.9), (11.37, 11.95), (17.77, 18.45), (24.87, W)))
low = [s.box(.1, 0, 2.3, 3.5), s.box(2.5, .75, 5.3, 3.0), s.box(6.1, .8, 11.3, 3.0), s.box(12.2, .05, 14.1, 3.0), s.box(14.2, .8, 17.6, 3.0),
       s.box(18.7, .6, 22.5, 2.95), s.box(22.8, 0, W - .1, 3.5)]
h.face(B, DEEP, 3.7, low)
for w in (low[0], low[6]):
    f.reveal(B, w, -1.1, 0)
    f.box(D, w.bounds[0], w.bounds[2], 0, 3.5, -1.2, -1.1, (0, 1, 3, 4, 5))
f.lathe(C, .75, -.35, [(.38, 0), (.38, 3.5)], 8)
f.lathe("red", 24.5, -.35, [(.4, 0), (.4, 3.5)], 8)
pane(low[1], B, 1, (), -.2, D, "clear")
pane(low[2], B, 2, (), -.2, D, "clear")
pane(low[3], B, 2, (), -.3, D, "clear", .1)
pane(low[4], B, 2, (), -.2, D, "clear")
f.box(C, 2.45, 5.35, 3.05, 3.68, 0, .15, (4,))
for a, b in ((6.05, 11.3), (12.1, 17.7)):
    f.box(D, a, b, 3.05, 3.68, 0, .15, (4,))
    h.sign("CHAMPION", (a + b) / 2 - 1.3, (a + b) / 2 + 1.3, 3.18, 3.54, .16, "sash", .18)
flat(D, 6.05, 11.3, .55, .8, .01)
flat(D, 14.2, 17.65, .55, .8, .01)
pane(low[5], "red", 3, (.33, .66), -.15, "red", "clear", .12, .12)
mele(19.0, 22.2, 3.22, 3.6, .03)
f.box("green", 18.2, 18.6, 0, 3.2, 0, .14, (4,))
f.box("red", 18.7, 22.5, .12, .45, 0, .25, (4,))
for k in range(5):
    f.bump("green", 19.05 + k * .78, .6, .34, .02, .22, 4)
clothes(6.3, 11.2, ("sash", D, "red"))
clothes(14.4, 17.5, (D, "sash", "red"))
clothes(2.7, 5.2, ("sash:pink", "sash", "sash"))
h.goods(18.8, 22.4, (1.8,), ("green", "red", "sash"), 6)
f.box(B, 0, W, H - .05, H + .07, -.45, .06)
# Bridle Lane has no picture.
h.use(1)
h.face(B, DEEP, H, [])
h.f.box(B, 0, h.W, H - .05, H + .07, -.45, .06)
# Great Pulteney Street: the restaurant on the corner and the entrance of number 41.
h.use(2)
f, W, g = h.f, h.W, .29
h.face(B, 3.7, H, grid(((.5, 5.8), (6.8, 12.1))))
piers(((0, .38), (5.95, 6.6), (12.25, W)))
low = [s.box(.1, 0, 1.0, 3.3), s.box(1.2, g + .6, 5.1, 2.9), s.box(8.3, g, 11.6, 3.3)]
h.face(B, DEEP, 3.7, low)
f.reveal(B, low[0], -1.1, 0)
f.box(D, .1, 1.0, 0, 3.3, -1.2, -1.1, (0, 1, 3, 4, 5))
pane(low[1], "red", 3, (.6,), -.15, "red", "clear", .1, .08)
flat("red", 1.2, 5.1, g, g + .6, .01)
f.box("green", 5.3, 6.0, g, 3.1, 0, .14, (4,))
h.awning("sash", 1.0, 5.2, 3.25, 2.75, 1.0, .25, "red", 16)
for k in range(1, 16, 2):
    flat("red", 1.0 + k * .2625, 1.2625 + k * .2625, 2.5, 2.75, 1.005)
mele(1.5, 4.7, 3.36, 3.7, .03)
flat(D, 7.0, 7.7, 1.2, 3.0, .01)
for k in range(6):
    flat(B, 7.04, 7.66, 1.3 + k * .28, 1.42 + k * .28, .02)
f.reveal(Z, low[2], -.35, .14)
f.relief(Z, s.box(7.95, g, 11.95, 3.68).difference(low[2]), 0, .14)
flat(C, 8.3, 9.8, g, 3.3, -.3)
h.sign("41", 8.5, 9.6, 1.5, 2.2, -.29, "slate", .2)
flat("clear", 9.8, 11.6, g, 3.3, -.3)
for x in (9.8, 10.68, 11.52):
    flat(D, x, x + .08, g, 3.3, -.28)
flat(D, 9.8, 11.6, 2.5, 2.58, -.28)
f.box(B, 0, W, H - .05, H + .07, -.45, .06)
h.save()
