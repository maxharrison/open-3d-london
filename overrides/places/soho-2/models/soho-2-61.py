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


def rail(f, x0, x1, h0, h1, d, pitch=.28):
    """A railing of flat bars."""
    for h in (h0 + .1, h1 - .1):
        f.box("iron", x0, x1, h, h + .05, d - .02, d + .02, (3, 4, 5))
    n = max(2, round((x1 - x0) / pitch))
    for k in range(n):
        c = x0 + (k + .5) * (x1 - x0) / n
        flat(f, "iron", c - .014, c + .014, h0, h1, d)


B, C, D = "brick", "stucco", "brick:dark"
h = Block("61", BASE | {B: (0x6b4a3b, 0, .9), D: (0x3f2d26, 0, .9), C: (0xdedccf, 0, .8), "black": (0x17181a, 0, .4), "wood": (0x7a5434, 0, .7),
                        "gold": (0xf2c684, 0, .5), "in": (0xe6dccb, 0, .9)},
          [(78, 1045, 985, 150), (80, 485, 965, 262)], 15.0)
H, head, R = h.H, 3.85, .3
# The map has no bay, so the long wall steps back and the bay comes out to the line of the map.
step_back = h.sides[0][0]
step_back.a, step_back.b = step_back.a - step_back.out * R, step_back.b - step_back.out * R
h.use(0)
h.j["roofs"] = [{"from_front": 0, "to": 60, "height": H}]
h.body(B, head, floor="wood")
h.prism("slate", h.plan.buffer(-1.3, join_style="mitre"), H - .3, 17.4)
f, X, Y, W = h.f, h.X, h.Y, h.W
rows = [(222, 310), (378, 474), (562, 718), (808, 938)]
blind = [h.rect(190, 247, a, b) for a, b in rows]
near = [h.rect(385, 442, a, b) for a, b in rows]
far = [h.rect(820, 862, a, b) for a, b in rows[:3]] + [h.rect(950, 1000, a, b) for a, b in rows]
door = f.opening(X(844), (X(890) - X(798)) / 2, .2, Y(815), True, 8)
b0, b1 = X(478), X(747)
h.face(B, DEEP, H, blind + near, 0, .12, b0)
h.face(B, DEEP, H, far + [door], 0, b1, W)


def old(w, dark=False):
    f = h.f
    f.relief("sash", w.buffer(.13, join_style="mitre").difference(w).intersection(s.box(-9, w.bounds[1], 99, 99)), .03, .03, "none")
    if dark:
        f.reveal("sash", w, -.1)
        f.relief(B, w, -.1, -.1, "none")
    else:
        h.win(w, "sash", 3 if w.bounds[3] - w.bounds[1] > 2 and w.bounds[2] - w.bounds[0] > .6 else 2, 4 if w.bounds[3] - w.bounds[1] > 2 else 2, -.2, None)
    f.box("sash", w.bounds[0] - .16, w.bounds[2] + .16, w.bounds[1] - .16, w.bounds[1] + .005, 0, .09, (0, 3, 4, 5))


for w in blind:
    old(w, True)
for w in near + far:
    old(w)
for a, b in ((.12, b0), (b1, W)):
    for y in (190, 538, 786):
        flat(f, D, a, b if y < 700 or a < 1 else X(765), Y(y) - .04, Y(y) + .05)
    f.box("stone", a, b, H, H + .07, -.55, .05)
# The canted bay.
wall, out = f, R + .25
p = lambda t, d: tuple(wall.a + wall.along * t + wall.out * d)
k0, k1 = b0 + 1.3, b1 - 1.3
ring = [p(b0, 0), p(k0, out), p(k1, out), p(b1, 0)]
for i, (a, b) in enumerate(zip(ring, ring[1:])):
    h.f = g = Front(h.m, a, b, inside=h.mid)
    L = g.length
    half = .5 if i == 1 else .36
    ws = [s.box(L / 2 - half, Y(y1), L / 2 + half, Y(y0)) for y0, y1 in rows]
    g.relief(B, s.box(0, DEEP, L, H).difference(s.union_all(ws)), 0, 0, "none")
    for w in ws:
        old(w)
    for y in (190, 538, 786):
        flat(g, D, 0, L, Y(y) - .04, Y(y) + .05)
h.m.prism("stone", [p(b0, -.5), *ring, p(b1, -.5)], H, H + .07)
h.use(0)
# The porch.
f = h.f
white = s.box(X(770), .1, X(925), Y(795)).difference(door)
f.relief(C, white, 0, .1, "all")
f.reveal(C, door, -.25, .1)
t = Y(862)
f.relief("glass", door.intersection(s.box(0, t, 99, 99)), -.25, -.25, "none")
leaf = s.box(X(798), .2, X(890), t)
f.relief("black", leaf, -.25, -.25, "none")
for a in (X(803), X(848)):
    for y0, y1 in ((.35, 1.0), (1.12, t - .15)):
        v = s.box(a, y0, a + .58, y1)
        f.relief("iron", v, -.235, -.235, "none")
f.box("sash", X(798), X(890), t - .04, t + .05, -.25, -.15)
for an in (36, 72, 108, 144):
    an = np.radians(an)
    line(f, "sash", (X(844), t), (X(844) + .7 * np.cos(an), t + .7 * np.sin(an)), .035, -.235)
for a in (770, 903):
    f.box(C, X(a), X(a + 22), .1, Y(795), .1, .2)
    f.box(C, X(a) - .05, X(a + 22) + .05, Y(820), Y(795), .1, .26)
f.pediment(C, X(758), X(937), Y(790), .62, 0, .35)
f.box("stone", X(765), X(930), DEEP, .2, -.3, .3)
rail(f, X(935), X(1040), .05, 1.0, .3)
f.box("iron", X(454), X(463), .1, Y(172), 0, .11, (4,))
f.box("iron", X(128), X(137), .1, Y(155), 0, .11, (4,))
# Chimneys.
f.box(B, X(240), X(372), H - .3, 18.9, -1.8, -.7, (0,))
f.box("stone", X(236), X(376), 18.9, 19.0, -1.85, -.65)
f.box(B, W - .5, W, H - .3, 19.6, -6.5, -3.5, (0,))

# Soho Square.
h.use(1)
f, W = h.f, h.W
E = W - R - .12
cols = [(137, 188), (255, 302), (372, 420)]
r3, r2, r1 = h.wins(cols, 367, 428), h.wins(cols, 490, 557), h.wins(cols, 634, 740)
base = Y(745)
h.face(B, base, H, r3 + r2 + r1, 0, 0, E)
for w in r3 + r2 + r1:
    f.relief("sash", w.buffer(.13, join_style="mitre").difference(w).intersection(s.box(-9, w.bounds[1], 99, 99)), .03, .03, "none")
    h.win(w, "sash", 3, 4 if w in r1 else 2, -.16, None)
for w in r3 + r2:
    f.box("sash", w.bounds[0] - .16, w.bounds[2] + .16, w.bounds[1] - .16, w.bounds[1] + .005, 0, .09, (0, 3, 4, 5))
for w in r2:
    f.box("sash", w.bounds[0] - .22, w.bounds[2] + .22, w.bounds[3] + .32, w.bounds[3] + .45, 0, .15, (4,))
for w in r1:
    x0, _, x1, y1 = w.bounds
    f.box("sash", x0 - .28, x1 + .28, y1 + .3, y1 + .44, 0, .16, (4,))
    for c in (x0 - .2, x1 + .2):
        f.box("sash", c - .06, c + .06, y1 - .1, y1 + .3, 0, .1, (0, 1, 4))
f.box(D, 0, E, Y(612), Y(608), 0, .04, (4,))
f.cornice(C, 0, E, Y(332), Y(303), .4)
f.box(C, 0, E, Y(303), H, -.45, .05)
for a, b in ((125, 192), (241, 308), (359, 424)):
    flat(f, "stone", X(a), X(b), Y(298), Y(275), .055)
    for k in range(5):
        c = X(a) + (k + .5) * (X(b) - X(a)) / 5
        flat(f, C, c - .05, c + .05, Y(298), Y(275), .07)
for c in (163, 273, 388):
    f.box("slate", X(c) - .6, X(c) + .6, H - .2, 16.4, -2.2, -1.0, (0,))
    w = s.box(X(c) - .45, H + .25, X(c) + .45, 16.2)
    f.relief("sash", w.buffer(.1, join_style="mitre"), -.985, -.985, "none")
    f.relief("glass", w, -.97, -.97, "none")
# The shop.
w1, w2 = h.rect(128, 202, 808, 915), h.rect(358, 432, 808, 915)
door = f.opening(X(280), (X(315) - X(245)) / 2, .12, Y(806), True, 8)
h.face(C, DEEP, base, [w1, w2, door], 0, 0, E)
for w in (w1, w2):
    h.win(w, C, 4, 4, -.16, C, "sash", False, "clear")
t = Y(848)
f.reveal(C, door, -.3)
f.relief("clear", door.intersection(s.box(0, t, 99, 99)), -.3, -.3, "none")
f.box("sash", X(245), X(315), t - .05, t + .06, -.3, -.2)
for an in (45, 90, 135):
    an = np.radians(an)
    line(f, "sash", (X(280), t), (X(280) + .68 * np.cos(an), t + .68 * np.sin(an)), .035, -.285)
for a, b in ((X(245), X(252)), (X(308), X(315))):
    f.box("sash", a, b, .12, t, -.3, -.2)
    f.box("black", a if a < X(280) else b - .05, (a if a < X(280) else b - .05) + .05, .12, t, -.95, -.3)
for c in (100, 219, 339, 457):
    f.lathe(C, min(X(c), E - .28), .02, [(.25, .1), (.21, Y(808)), (.28, Y(793))], 4, half=True)
f.box(C, 0, E, Y(793), Y(752), 0, .14)
f.cornice(C, 0, E, Y(756), Y(742), .25)
h.sign("POAN", X(241), X(318), Y(783), Y(761), .145, "black", .14)
for a in (84, 438):
    h.sign("37", X(a), X(a + 30), Y(790), Y(774), .145, "black", .15)
f.box("stone", 0, E, DEEP, .12, -.3, .25)
for a, b in ((130, 220), (340, 415)):
    f.box("iron", X(a), X(b), .68, .73, .2, .25, (3, 4, 5))
    for c in (X(a), X(b) - .06):
        f.box("iron", c, c + .06, .1, .8, .2, .26, (0, 4))
for c in (X(145), X(185), X(375), X(415)):
    f.box("iron" if c < 3 else "gold", c - .2, c + .2, 1.1, 2.1, -.8, -.6, (0,))
    f.lathe("sash", c, -.7, [(.11, 2.12), (.09, 2.4)], 4)
h.goods(1.3, W - 1.6, (2.0,), ("iron", "gold", "sash"), 5)
h.lights(1, W - 1.5, 3.5, -1.0, 3, "gold")
h.save()
