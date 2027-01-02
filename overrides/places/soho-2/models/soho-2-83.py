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


def win(self, w, wall, cols=2, rows=2, d=-.14, sill="stone", wood="sash", split=True, glass="glass"):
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


P, K = "sash:panel", "sash:joint"
h = Block("83", BASE | {P: (0xc9c8c2, 0, .5), K: (0x86878a, 0, .7), "iron": (0x1e2022, .2, .5), "pink": (0xe85ab8, 0, .5), 
                        "wood": (0x9c6b3d, 0, .7), "gold": (0xe9a93c, 0, .6), "in": (0xd8cfc0, 0, .9)},
          [(164, 1185, 797, 97), (185, 1042, 840, 125)], 14.3)
H, head, CUT = h.H, 3.55, .9
LOW = 11.1
fa, fb = h.sides[0][0], h.sides[1][0]
# The round corner: a curve between the two fronts.
p0, p2 = fb.a + fb.along * (fb.length - CUT), fa.a + fa.along * CUT
t = np.linalg.solve(np.array([fb.along, -fa.along]).T, fa.a - fb.a)
pc = fb.a + fb.along * t[0]
curve = [(1 - u) ** 2 * p0 + 2 * u * (1 - u) * pc + u * u * p2 for u in np.linspace(0, 1, 7)]
h.plan = max(s.get_parts(h.plan.difference(s.LineString(curve).buffer(.42, cap_style="flat"))), key=lambda g: g.area)
h.j["roofs"] = [{"from_front": 0, "to": 60, "height": LOW}]
h.H = LOW
h.body(P, head)
h.H = H
T1 = h.use(0).X(375)
q = lambda a, d: fa.a + fa.along * a - fa.out * d
ledge = s.Polygon([q(T1, -2), q(60, -2), q(60, 2.6), q(T1, 2.6)])
h.prism(P, h.plan.difference(h.strips(.42)).difference(ledge), LOW - .4, H - .3, "slate")
# The storeys that step back.
for back, y0, y1 in ((2.6, H - .4, 16.9), (6.0, 16.8, 21.5)):
    g = h.plan.difference(h.strips(back))
    h.prism(P, g, y0, y1, "slate")
    h.prism("glass", g.buffer(.04, join_style="mitre"), y1 - 1.7, y1 - .5)
rows = [(4.95, 6.25), (8.2, 9.5), (11.35, 12.7)]


def joints(f, xs, h0, h1):
    for x in xs:
        flat(f, K, x - .02, x + .02, h0, h1, .01)


def lights(f, ws):
    for w in ws:
        f.reveal("iron", w, -.08)
        f.relief("glass", w, -.08, -.08, "none")


for i in (0, 1):
    h.use(i)
    f, X, Y, W = h.f, h.X, h.Y, h.W
    if i == 0:
        main = [(207, 318), (378, 702), (763, 812)]
        far = [(930, 1090)]
        ws = [s.box(X(a), *(r[0], X(b), r[1])) for r in rows[:2] for a, b in main + (far if r is rows[1] else [])]
        tower = [s.box(X(a), rows[2][0], X(b), rows[2][1]) for a, b in main[:1]]
        h.face(P, head, LOW, ws, 0, T1, W)
        h.face(P, head, H, [w for w in ws if w.bounds[0] < T1] + tower, 0, CUT, T1)
        ws += tower
        joints(f, [X(x) for x in (260, 320)], head, H)
        joints(f, [X(x) for x in (376, 430, 485, 538, 593, 648, 704, 761, 815, 870, 925, 982, 1036, 1092)], head, LOW)
        spans = ((CUT, T1, H), (T1, W, LOW))
    else:
        main = [(263, 421), (482, 818), (883, 999)]
        ws = [s.box(X(a), r[0], X(b), r[1]) for r in rows for a, b in main]
        h.face(P, head, H, ws, 0, 0, W - CUT)
        joints(f, [X(x) for x in (210, 261, 317, 370, 423, 480, 535, 591, 648, 705, 762, 820, 881, 939)], head, H)
        spans = ((0, W - CUT, H),)
    lights(f, ws)
    for a, b, top in spans:
        for r in rows:
            for y in r:
                if y < top:
                    flat(f, K, a, b, y - .02, y + .02, .01)
        f.box("sash", a, b, top, top + .07, -.55, .04)
    # The ground floor stands back behind round columns.
    if i == 0:
        bays = [(250, 413), (452, 610), (665, 732), (736, 780), (880, 935)]
        cs = (232, 433, 637, 845)
    else:
        bays = [(360, 530), (560, 738), (772, 950)]
        cs = (342, 544, 755, 975)
    ops = [s.box(X(a), .15, X(b), 3.3) for a, b in bays]
    a, b = (CUT, W) if i == 0 else (0, W - CUT)
    h.face(P, DEEP, head, ops, -.12, a, b)
    flat(f, K, a, b, head - .06, head, .012)
    for k, w in enumerate(ops):
        x0, y0, x1, y1 = w.bounds
        f.reveal("iron", w, -.35, -.12)
        if i == 0 and k > 1:
            f.relief("in" if k == 2 else "iron", w, -.35, -.35, "none")
            continue
        f.relief("clear", w, -.35, -.35, "none")
        for j in range(3):
            c = x0 + .04 + j * (x1 - x0 - .08) / 2
            f.box("iron", c - .04, c + .04, y0, y1, -.35, -.27, (0, 1, 4))
        f.box("iron", x0, x1, y0, y0 + .12, -.35, -.27, (4,))
        h.lights(x0, x1, 3.1, -1.1, 2, "sash")
    for c in cs:
        f.lathe(P, X(c), -.14, [(.3, DEEP), (.3, head)], 5, half=True)
    runs = ((CUT, X(1180)),) if i == 0 else ((X(262), X(340)), (X(772), W - CUT))
    for r0, r1 in runs:
        f.box("stone", r0, r1, DEEP, .3, -.1, .25)
        n = max(1, round((r1 - r0) / 1.5))
        f.box("iron", r0, r1, 1.2, 1.26, .18, .23)
        f.box("iron", r0, r1, .38, .42, .18, .23)
        for j in range(n + 1):
            x = r0 + j * (r1 - r0) / n
            f.box("iron", x - .025, x + .025, .3, 1.26, .18, .23, (0, 1, 4))
            if j < n:
                e = x + (r1 - r0) / n
                line(f, "iron", (x, .4), (e, 1.2), .03, .2)
                line(f, "iron", (x, 1.2), (e, .4), .03, .2)
# The curve itself, in six flat pieces.
for a, b in zip(curve, curve[1:]):
    g = Front(h.m, a, b, inside=h.mid)
    L = g.length
    y = head
    for r0, r1 in rows + [(H, H)]:
        flat(g, P, 0, L, y, r0, 0)
        if r1 > r0:
            flat(g, "glass", 0, L, r0, r1, -.03)
            flat(g, K, 0, L, r0 - .03, r0 + .01, .008)
            flat(g, K, 0, L, r1 - .01, r1 + .03, .008)
        y = r1
    g.box("sash", 0, L, H, H + .07, -.5, .04)
    flat(g, P, 0, L, DEEP, .3, 0)
    flat(g, "clear", 0, L, .3, head, -.3)
h.m.prism(P, [*(tuple(q) for q in curve), tuple(fa.a + fa.along * 1.5 - fa.out * 1.5), tuple(fb.a + fb.along * (fb.length - 1.5) - fb.out * 1.5)], head - .03, head)
h.m.prism("slate", [*(tuple(q) for q in curve), tuple(fa.a + fa.along * 1.5 - fa.out * 1.5), tuple(fb.a + fb.along * (fb.length - 1.5) - fb.out * 1.5)], H - .32, H - .3)
# Dean Street: Kaspa's, the lobby, and the shop on the corner.
h.use(1)
f, X = h.f, h.X
f.box("iron", X(405), X(525), 2.72, 3.22, -.27, -.05)
h.sign("KASPA'S", X(412), X(518), 2.82, 3.12, -.048, "sash", .17)
f.box("iron", X(292), X(318), 1.25, 3.3, -.12, .1)
for k, c in enumerate("KASPAS"):
    h.sign(c, X(305) - .1, X(305) + .1, 2.9 - k * .3, 3.12 - k * .3, .102, "pink", .2)
f.box("pink", X(360), X(530), 3.2, 3.3, -.5, -.4)
h.counter(X(430), X(525), "sash", "pink", -2.1)
h.cafe(X(385), -1.0)
h.cafe(X(620), -1.2, "gold")
h.counter(X(660), X(725), "stone", "wood", -2.2)
f.box("wood", X(562), X(600), .1, 3.1, -2.3, -1.9, (0,))
for a, b in ((790, 840), (870, 925)):
    f.box("gold", X(a), X(b), .15, 1.0, -1.5, -.9, (0,))
for k in range(2):
    f.box("stone", X(345), X(760), DEEP, .15 - k * .07, -.35, .12 + k * .13)
for a, b in ((335, 480), (518, 778)):
    f.box("clear", X(a), X(b), 3.72, 3.76, 0, 1.0)
    for c in (X(a) + .3, X(b) - .3):
        h.m.beam("iron", f.at(c, 4.2, 0), f.at(c, 3.76, .9), .03, .03, f.normal)
# St Anne's Court: plain shelves in the lit shop.
h.use(0)
f, X = h.f, h.X
h.goods(X(255), X(410), (1.0, 1.7), ("gold", "iron", "sash"), 6)
h.goods(X(455), X(605), (1.0, 1.7), ("gold", "iron", "sash"), 6)
for x0, x1, n in ((T1 + .2, X(1080), 6),):
    f.box("sash", x0, x1, LOW + .6, LOW + .65, -.3, -.25)
    for j in range(n + 1):
        c = x0 + j * (x1 - x0) / n
        f.box("sash", c - .025, c + .025, LOW, LOW + .65, -.3, -.25, (0, 1, 4))
h.save()
