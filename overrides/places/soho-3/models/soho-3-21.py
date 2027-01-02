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


G, C, S, D = "stucco:green", "stucco", "stone", "sash:dark"
h = Long("21", BASE | {G: (0x8fc29a, 0, .5), C: (0xded5c2, 0, .85), S: (0xb9ae9a, 0, .8), D: (0x1e1f21, 0, .5), "in": (0xc4a884, 0, .9), "wood": (0x8a6a48, 0, .7),
                       "red": (0x9c5a48, 0, .7), "lamp": (0xffd890, 0, .4)}, [(0, 1, 1, 0)] * 3, 14.6)
H, head = h.H, 3.55
h.j["roofs"] = [{"from_front": 0, "to": 60, "height": H}]
h.body(C, head, floor="wood")
h.use(0)
h.prism("slate", h.slab(3, 16).difference(h.strips(2)), H - .35, 16.6)
BAYS = ((1.2, 3.45), (4.6, 6.9), (8.05, 10.4), (11.7, 14.1))
for i in (0, 1):
    h.use(i)
    f, W = h.f, h.W
    g = (0, .35)[i]
    k = W / 15.43
    # The front on Lexington Street is the other one seen in a mirror.
    X = (lambda x: W - x * k) if i == 0 else (lambda x: x * k)
    sp = lambda a, b: tuple(sorted((X(a), X(b))))
    bays = [sp(*b) for b in BAYS]
    low = [s.box(a, 4.65, b, 6.7) for a, b in bays]
    mid = [arch(a, b, 8.1, 10.3, .35) for a, b in bays]
    top = [arch(p, p + .95, 12.3, 13.65, .32, 4) for a, b in bays for p in (a, b - .95)]
    h.face(G, 4.5, H, low + mid)
    for w in low:
        pane(w, C, 3, (.66,), ring=0)
    for w in mid:
        pane(w, C, 3, (.55,), ring=0, out=.04)
    for w in top:
        pane(w, C, 2, (.6,), .01, ring=0, out=None)
        x0, y0, x1, y1 = w.bounds
        f.relief(C, arch(x0 - .25, x1 + .25, 13.1, y1 + .32, .42, 4).difference(w), .04, .04, "none")
    zone = s.union_all([s.box(0, 10.45, W, 11.5)] + [s.box(a - .12, 9.8, b + .12, 10.5) for a, b in bays])
    f.relief(C, zone.difference(s.union_all(mid)), .04, .04, "none")
    for a, b in bays:
        f.box(C, a - .03, b + .03, 6.72, 8.08, 0, .06, (0, 4))
        p = s.box(a + .25, 7.05, b - .25, 7.75)
        f.relief(S, p.difference(p.buffer(-.06, join_style="mitre")), .065, .065, "none")
        c = (a + b) / 2
        for q in (-.6, 0, .6):
            f.relief(S, s.Polygon([(c + q - .26, 7.4), (c + q, 7.28), (c + q + .26, 7.4), (c + q, 7.52)]), .065, .065, "none")
    flat(S, 0, W, 10.85, 10.93, .05)
    for x in (.55, 4.0, 7.48, 11.05, 14.8):
        c = X(x)
        f.box(C, c - .2, c + .2, 9.3, 10.5, 0, .12, (1, 4))
        f.box(C, c - .18, c + .18, 12.3, H - .1, 0, .1, (0, 1, 4))
        f.lathe(C, min(max(c, .2), W - .2), -.05, [(.2, H), (.01, H + .75)], 4)
    f.cornice(C, 0, W, 11.55, 12.25, .42, ends=True)
    for j in range(int(W / .8)):
        flat(S, .25 + j * .8, .6 + j * .8, 11.38, 11.55, .06)
    f.cornice(C, 0, W, 14.2, H, .2, ends=False)
    # Ground floor.
    wins = [s.box(*(lambda q: (q[0], g + .6, q[1], 3.5))(sp(a, b))) for a, b in ((1.65, 3.72), (4.1, 7.28), (7.63, 10.26))]
    doors = [s.box(*(lambda q: (q[0], g, q[1], 3.5))(sp(a, b))) for a, b in ((10.84, 11.95), (12.58, 14.44))]
    h.face(C, DEEP, 4.5, wins + doors)
    for w in wins:
        pane(w, D, 2 if w.bounds[2] - w.bounds[0] > 3 else 1, (), -.2, D, "clear", .07)
        flat(D, w.bounds[0], w.bounds[2], g, g + .6, .02)
    pane(doors[0], C, 2, (.25, .5, .75), -.35, D, "glass", .1)
    pane(doors[1], C, 4, (.25, .5, .75), -.35, D, "glass", .1)
    for a, b in ((.95, 1.6), (3.73, 4.08), (7.3, 7.62), (10.3, 10.8), (12.0, 12.55), (14.48, 15.2)):
        a, b = sp(a, b)
        f.box(C, a, b, 0, 3.6, 0, .1, (0, 4))
    f.cornice(C, 0, W, 4.15, 4.5, .24, ends=False)
    for pts in (((10.35, 4.5), (12.35, 4.5), (12.35, 5.95)), ((13.35, 4.5), (15.4, 4.5), (13.35, 5.95))):
        t = s.Polygon([(X(a), b) for a, b in pts])
        core = t.buffer(-.17, join_style="mitre")
        f.relief(C, t.difference(core), 0, .24)
        f.relief(C, core, .08, .08, "none")
    f.box(C, *sp(12.5, 13.2), 4.5, 5.0, 0, .2, (0, 4))
    f.lathe(C, X(12.85), .08, [(.12, 5.0), (.26, 5.4), (.14, 5.7), (.02, 5.85)], 5)
    a, b = sp(2, 10)
    clothes(a, b, ("red", "wood", "sash", D))
    h.lights(a, b, 2.9, -1, 4)
# Beak Street has no picture: plain wall, with the cornices carried round.
h.use(2)
h.face(C, DEEP, 4.5, [], 0, .13, h.W - .13)
h.face(G, 4.5, H, [], 0, .13, h.W - .13)
h.f.box(C, .12, h.W - .12, 10.45, 11.5, -.1, .04, (4,))
for a, b, d in ((4.15, 4.5, .24), (11.55, 12.25, .42), (14.2, H, .2)):
    h.f.cornice(C, 0, h.W, a, b, d, ends=False)
h.save()
