import copy

from block import *


def step(h, d):
    """Draw on a plane that stands d metres in front of the wall."""
    g = copy.copy(h.f)
    g.a, g.b = g.a + g.out * d, g.b + g.out * d
    h.f = g
    return g


def flat(f, name, x0, x1, h0, h1, d=.012):
    f.relief(name, s.box(x0, h0, x1, h1), d, d, "none")


def win(self, w, wall, cols=2, rows=2, d=-.14, sill="sash", wood="sash", split=True, glass="glass"):
    """A light window: a pane on a plate of the colour of the frame, with its bars on top."""
    f = self.f
    x0, h0, x1, h1 = w.bounds
    f.reveal(wall, w, d, 0)
    if glass == "clear":
        f.relief(wood, w.difference(w.buffer(-.06, join_style="mitre")), d, d + .03, "none")
        f.relief(glass, w, d, d, "none")
    else:
        flat(f, wood, x0, x1, h0, h1, d)
        flat(f, glass, x0 + .06, x1 - .06, h0 + .06, h1 - .06, d + .012)
    for k in range(1, cols):
        c = x0 + (x1 - x0) * k / cols
        flat(f, wood, c - .018, c + .018, h0 + .05, h1 - .05, d + .025)
    for k in range(1, rows):
        c = h0 + (h1 - h0) * k / rows
        flat(f, wood, x0 + .05, x1 - .05, c - .018, c + .018, d + .025)
    if sill:
        f.box(sill, x0 - .07, x1 + .07, h0 - .1, h0, -.02, .09, (0, 3, 4, 5))


Block.win = win


def awning(self, name, x0, x1, top, low, out, drop=.18, stripes=None, n=12):
    """An awning without arms: a sloping sheet with its valance and flat stripes."""
    f = self.f
    f.m.hexa(name, [f.at(x0, top - .04, .02), f.at(x0, low - .04, out), f.at(x1, low - .04, out), f.at(x1, top - .04, .02),
                    f.at(x0, top, .02), f.at(x0, low, out), f.at(x1, low, out), f.at(x1, top, .02)])
    f.box(name, x0, x1, low - drop, low, out - .025, out, (1, 3, 5))
    for i in range(1, n if stripes else 0, 2):
        a, b = x0 + i * (x1 - x0) / n, x0 + (i + 1) * (x1 - x0) / n
        p = [f.at(a, top + .006, .02), f.at(a, low + .006, out), f.at(b, low + .006, out), f.at(b, top + .006, .02)]
        f.m.add(stripes, [t if np.cross(t[1] - t[0], t[2] - t[0])[1] > 0 else t[::-1] for t in ([p[0], p[1], p[2]], [p[0], p[2], p[3]])])


Block.awning = awning


B, T, G, Wt = "brick", "slate:tile", "stone:tile", "stucco"
WA, WB = 28.46, 28.45
h = Block("71", {k: v for k, v in BASE.items() if k not in ("stone", "slate", "in")} | {B: (0x6d3b31, 0, .9), T: (0x43474b, 0, .7), G: (0x9a9891, 0, .8), Wt: (0xe4e1d8, 0, .8), "brick:brown": (0x8c7560, 0, .9),
                        "sash": (0xe9e6dd, 0, .6), "iron": (0x25282b, .2, .5), "sash:blue": (0x25375c, 0, .7), "lamp": (0xffb85a, 0, .4), "wood": (0x6e4a30, 0, .7),
                        },
          [(0, WA, 0, -23.5), (0, WB, 0, -23.5)], 23.5)
H, head, base = 23.5, 4.45, 5.0
h.keep = ("lamp", "sash:blue")
h.j["roofs"] = [{"from_front": 0, "to": 60, "height": H}]
h.body(G, head, T, Wt, T)
# Diadem Court and Fareham Street have no photo: plain tiles over the brick of the ground floor.
o = h.j["origin"]
for fr in h.j["fronts"][2:]:
    a, b = ((q[0] - o[0], q[1] - o[1]) for q in (fr["left"], fr["right"]))
    g = Front(h.m, a, b, inside=h.mid)
    flat(g, B, .5, g.length - .5, DEEP, base - .3, .02)
    g.box(Wt, 0, g.length, base - .3, base, 0, .1)
# Great Chapel Street: a narrow brown house and the white wall of the station.
f = h.f
J = 3.1
bw = [s.box(a, y, a + .85, y + 2.1) for y in (5.6, 8.7, 11.8, 14.9) for a in (.5, 1.85)]
bt = [s.box(a, 19.6, a + .85, 20.5) for a in (.5, 1.85)]
gap = s.box(.7, .05, 2.6, 3.7)
h.face("brick:brown", DEEP, H - 1.0, bw + bt + [gap], 0, 0, J)
for w in bw + bt:
    h.win(w, "sash", 1, 1, -.25, None)
f.reveal("brick:brown", gap, -.35)
f.relief("iron", gap, -.35, -.35, "none")
f.box(Wt, 0, J, 18.2, 18.45, 0, .1, (4,))
cs = [(4.65, 2.1), (9.0, 2.1), (13.6, 2.3), (18.6, 2.5), (24.3, 2.9)]
lv = [(5.4, 10.1), (11.1, 16.0), (17.2, 21.9)]
vents = [(c, v, s.box(c - v / 2, a, c + v / 2, b)) for c, v in cs for a, b in lv]
h.face(Wt, base, H, [w for *_, w in vents], 0, J, WA)
for c, v, w in vents:
    x0, y0, x1, y1 = w.bounds
    f.reveal(Wt, w, -.3)
    f.relief("iron" if y0 < 17 else G, w, -.3, -.3, "none")
    n = 4
    for k in range(n):
        y = y0 + (k + .7) * (y1 - y0) / n
        flat(f, T if y0 < 17 else Wt, x0, x1, y, y + .3, -.27)
    f.box(G, x0 - .35, x1 + .35, y1, y1 + .12, 0, .06, (1, 3, 4, 5))
    f.box(Wt, x0 - .35, x1 + .35, y0 - .35, y0 - .05, 0, .06, (0, 3, 4, 5))
f.box(Wt, J, WA, 16.5, 16.85, 0, .12, (4,))
f.box(Wt, J, WA, H - .3, H + .05, -.5, .12)
doors = [s.box(c - v / 2 - .1, .05, c + v / 2 + .1, 3.7) for c, v in cs]
h.face(B, DEEP, base - .35, doors, 0, J, WA)
f.box(Wt, 0, WA, base - .35, base, -.1, .2)
for i, w in enumerate(doors):
    x0, y0, x1, y1 = w.bounds
    c = (x0 + x1) / 2
    f.reveal(B, w, -.25)
    f.relief(G if 0 < i < 4 else "iron", w, -.25, -.25, "none")
    if i == 4:
        for k in range(9):
            flat(f, T, x0, x1, .25 + k * .38, .32 + k * .38, -.24)
        continue
    f.box("iron", c - .02, c + .02, y0, y1, -.25, -.23, (0, 1, 4))
    if i:
        for a in (1, -1):
            for b in (1, -1):
                m = 1.95
                f.relief(Wt, s.Polygon([(c + a * .15, m), (c + a * (x1 - c) * .95, m + b * .35), (c + a * (x1 - c) * .95, m + b * 1.0)]), -.24, -.24, "none")
                f.relief(T, s.Polygon([(c + a * .1, m + b * .15), (c + a * .35, m + b * 1.65), (c + a * .85, m + b * 1.65)]), -.24, -.24, "none")
for c in (6.9, 11.3, 16.2, 21.6):
    f.box("iron", c - .2, c + .2, base + .25, base + .4, 0, .5)
# Dean Street: dark and grey tiles with deep white frames.
h.use(1)
f = h.f
mid = [3.15, 6.75, 11.2, 14.1, 17.2, 20.8, 23.4, 26.1]
ws = [s.box(c - .85, 5.55 + 3.4 * k, c + .85, 7.95 + 3.4 * k) for c in mid for k in range(5)]
E = 9.5
for name, a, b in ((T, 0, E), (G, E, WB)):
    h.face(name, base, H, [w for w in ws if a < w.bounds[0] < b and w.bounds[1] < 10], 0, a, b)
    for k in range(6):
        for q0, q1 in ((a, mid[0] - 1) if a == 0 else (E, mid[2] - 1),):
            flat(f, "iron" if a == 0 else T, q0, q1, 5.6 + k * 3.3, 5.65 + k * 3.3)
for w in ws:
    x0, y0, x1, y1 = w.bounds
    if y0 > 10:  # High up the frames are flat.
        flat(f, "sash", x0 - .12, x1 + .12, y0 - .12, y1 + .12, .03)
        flat(f, "glass", x0 + .2, x1 - .2, y0, y1 - .25, .045)
        flat(f, "iron", x0 + .2, x1 - .2, y0, y0 + .8, .06)
        continue
    f.relief("sash", w.buffer(.12, join_style="mitre").difference(w), .04, .04, "none")
    f.reveal("sash", w, -.33, .04)
    f.relief("glass", w, -.33, -.33, "none")
    flat(f, G, (x0 + x1) / 2 - .05, (x0 + x1) / 2 + .05, y0, y1, -.32)
    flat(f, "iron", x0, x1, y0, y0 + .85, -.29)
f.box(Wt, 0, WB, base - .35, base, -.1, .2)
f.box(Wt, 0, WB, H, H + .07, -.55, .05)
bays = [(1.1, 8.9), (10.2, 18.2), (19.5, 27.4)]
op = [s.box(a, .05, b, 3.6) for a, b in bays]
h.face(B, DEEP, base - .35, op)
for i, ((a, b), w) in enumerate(zip(bays, op)):
    f.reveal(B, w, -.2)
    f.relief("clear", w, -.2, -.2, "none")
    n = 5
    for k in range(n + 1):
        c = a + .03 + k * (b - a - .06) / n
        f.box("iron", c - .035, c + .035, .05, 3.6, -.2, -.14, (0, 1, 4))
    f.box("iron", a, b, 2.5, 2.57, -.2, -.14, (4,))
    c = a + 2.5 * (b - a) / n
    flat(f, "iron", c - .6, c - .5, .05, 2.5, -.13)
    flat(f, "iron", c + .5, c + .6, .05, 2.5, -.13)
    flat(f, "iron", c - .6, c + .6, .05, .4, -.13)
    h.awning("sash", a - .1, b + .1, 3.75, 3.1, 1.5, .25, "sash:blue", 22)
    f.box("sash:blue", a - .1, b + .1, 2.85, 3.1, 1.5, 1.52)
    for k in range(3):
        c = a + (k + .5) * (b - a) / 3
        f.box("lamp", c - .15, c + .15, 2.5, 2.78, -.95, -.65, (0, 1, 4))
    if i != 1:
        h.cafe(b - 1.9, -.95)
    f.box("iron" if i < 2 else Wt, (a + b) / 2 - 1.75, (a + b) / 2 + 1.75, 3.88, 4.48, 0, .05)
h.sign("PIZZERIA", 3.6, 6.4, 4.0, 4.36, .052, "sash", .2)
h.sign("FATTO A MANO", 12.6, 15.8, 4.0, 4.36, .052, "sash", .17)
h.counter(11, 16, Wt, "wood", -2.2)
h.save()
