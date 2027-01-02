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


B, C, K = "brick", "stone", "stone:line"
h = Block("46", BASE | {B: (0x85704f, 0, .9), C: (0xdcd8cc, 0, .8), K: (0x8d887c, 0, .9), "brick:dark": (0x5f4f38, 0, .9), "sash": (0xd9d2c0, 0, .6),
                        "gold": (0xf0a040, 0, .5), "stucco:in": (0xd8b98c, 0, .8), "in": (0xd8b98c, 0, .8)},
          [(103, 1924, 676, 113), (62, 690, 890, 165)], 14.0)
H, head = h.H, 3.35
h.j["roofs"] = [{"from_front": 0, "to": 6, "height": H}, {"from_front": 6, "to": 10, "height": 9.8}, {"from_front": 10, "to": 60, "height": 3.6}]
h.body(B, head)
f, X, Y, W = h.f, h.X, h.Y, h.W
q = lambda t, d: f.a + f.along * t - f.out * d
# The block along Sheraton Street has its full height to the back.
h.prism(B, h.plan.difference(h.strips(.42)).intersection(s.Polygon([q(37, 5.9), q(60, 5.9), q(60, 30), q(37, 30)])), head, H - .3, "slate")
# The slate storey.
f.box("slate", .5, 43, H - .3, 15.7, -5.5, -.7, (0,))
c0, c1 = X(888), X(1168)
# Brick wings beside the entrance.
small = h.wins([(855, 872)], 198, 216) + h.wins([(857, 873)], 318, 334) + h.wins([(860, 876)], 445, 462)
side = s.box(X(855), .05, X(884), Y(592))
h.face(B, DEEP, H, small + [side], 0, 0, c0)
for w in small:
    h.win(w, B, 1, 1, sill=None)
h.door(side, B, "sash", .5, -.2, True)
right = [w for a, b in ((183, 248), (305, 368), (435, 503)) for w in h.wins([(1260, 1305), (1342, 1372)], a, b)]
low = h.wins([(1280, 1308), (1350, 1374)], 560, 655)
h.face(B, DEEP, H, right + low, 0, c1, W)
for w in right + low:
    h.win(w, B, 2, 1, sill="stone")
for a, b in ((X(818), c0), (c1, X(1376))):
    f.cornice(C, a, b, Y(134), Y(113), .16, ends=False)
    f.box(C, a, b, Y(384), Y(374), 0, .08, (4,))
    f.box(C, a, b, Y(518), Y(512), 0, .06, (4,))
    for y in (535, 552):
        flat(f, "brick:dark", a, b, Y(y), Y(y) + .05)
rail(f, X(1178), X(1376), .1, Y(606), .2, .2)
f.box(B, X(1178), X(1376), DEEP, .35, 0, .24)
for a, b in ((1196, 1228), (1253, 1288)):
    w = h.rect(a, b, 82, 118)
    f.box("sash", w.bounds[0] - .08, w.bounds[2] + .08, H - .1, w.bounds[3] + .1, -.8, -.45, (0,))
    f.relief("glass", w, -.44, -.44, "none")
    flat(f, "sash", (w.bounds[0] + w.bounds[2]) / 2 - .03, (w.bounds[0] + w.bounds[2]) / 2 + .03, w.bounds[1], w.bounds[3], -.43)
# The white entrance.
g = step(h, .12)
door = s.box(X(943), .05, X(1118), Y(556))
pair = h.wins([(930, 1002), (1060, 1130)], 437, 512)
cols = [(920, 962), (1003, 1046), (1087, 1128)]
up = h.wins(cols, 308, 368) + h.wins(cols, 183, 246)
h.face(C, DEEP, H, [door, *pair, *up], 0, c0, c1)
for w in pair:
    h.win(w, C, 4, 1, sill=None, wood="iron")
for w in up:
    h.win(w, C, 2, 1, sill=None)
for y in (160, 176, 192, 208, 224, 240, 256, 270, 284, 298, 314, 330, 346, 362):
    gaps = [w for w in up if w.bounds[1] < Y(y) < w.bounds[3]]
    g.relief(K, s.box(c0, Y(y), c1, Y(y) + .035).difference(s.union_all(gaps) if gaps else s.Point(0, 0)), .012, .012, "none")
for y in (462, 490, 518, 546, 574, 602, 630):
    for a, b in ((888, 926), (1134, 1168)):
        flat(g, K, X(a), X(b), Y(y), Y(y) + .045)
g.cornice(C, c0 - .25, c1 + .25, Y(386), Y(367), .3)
g.cornice(C, c0 - .35, c1 + .35, Y(134), Y(104), .5)
g.box(C, c0 - .1, c1 + .1, H - .3, Y(108), -1.2, .2)
# The attic with its pediment.
att = h.wins([(922, 953), (1003, 1037), (1087, 1115)], 68, 102)
top = Y(48)
g.relief(C, s.box(c0, Y(108), c1, top).difference(s.union_all(att)), -.25, -.25, "none")
g.box(C, c0, c1, Y(108), top, -5.3, -.45, (0,))
for a in (c0, c1 - .01):
    g.box(C, a, a + .01, Y(108), top, -.46, -.25)
for w in att:
    h.win(w, C, 2, 1, -.4, None)
    g.reveal(C, w, -.4, -.25)
g.pediment(C, c0 - .2, c1 + .2, top + .1, Y(8) - Y(44), -5.3, 0)
# The bronze winged figure on its bracket, and the lit name.
m = X(1033)
g.box("iron", m - .9, m + .9, Y(522), Y(514), 0, .5)
g.lathe("iron", m, .28, [(.5, Y(514)), (.16, Y(490)), (.2, Y(450)), (.13, Y(428)), (.24, Y(412)), (.1, Y(404)), (.13, Y(397)), (.02, Y(390))], 5)
for k in (-1, 1):
    for a, b in ((.95, .0), (.72, -.35)):
        g.relief("iron", s.Polygon([(m, Y(412) + b), (m + k * 1.35 * a, Y(398) + b), (m + k * 1.3 * a, Y(412) + b), (m + k * .3, Y(420) + b)]), .2, .24)
g.box("gold", m - 1.0, m + 1.0, Y(544), Y(523), 0, .06)
h.sign("RESIDENT", m - .85, m + .85, Y(540), Y(540) + .26, .062, "iron", .17)
# The lobby with its revolving door.
g.reveal(C, door, -.3, 0)
x0, _, x1, y1 = door.bounds
d = -.3
g.relief("clear", door, d, d, "none")
for a in (x0, x0 + 1.15, x1 - 1.22, x1 - .07):
    g.box("iron", a, a + .07, .05, y1, d, d + .06, (4,))
g.box("iron", x0, x1, y1 - .35, y1, d, d + .07)
g.lathe("iron", (x0 + x1) / 2, d - .5, [(.9, 2.55), (.9, 2.75)], 10)
for k in range(2):
    (g.box("iron", (x0 + x1) / 2 - .03, (x0 + x1) / 2 + .03, .05, 2.55, d - 1.3, d + .05) if k else g.box("clear", (x0 + x1) / 2 - .85, (x0 + x1) / 2 + .85, .1, 2.5, d - .52, d - .5))
h.counter(x0 + .2, x0 + 1.6, "stone", "brick:dark", -2.2)
h.lights(x0, x1, 2.75, -1.6, 4, "gold")
# Sheraton Street.
h.use(1)
f, W = h.f, h.W
up = [w for a, b in ((270, 340), (423, 495), (588, 675)) for w in h.wins([(150, 256), (522, 638)], a, b)]
win = h.rect(143, 256, 750, 868)
door = s.box(X(435), .05, X(497), Y(750))
gate = s.box(X(532), .05, X(648), Y(742))
h.face(B, DEEP, H, [*up, win, door, gate])
for w in up + [win]:
    h.win(w, B, 4, 1, sill="stone")
h.door(door, B, "sash", .5, -.3, True)
f.reveal(B, gate, -.3)
f.relief("iron", gate, -.3, -.3, "none")
a, _, b, t = gate.bounds
for k in range(1, 4):
    f.box("slate", a + k * (b - a) / 4 - .03, a + k * (b - a) / 4 + .03, .05, t, -.3, -.27, (0, 1, 4))
f.cornice(C, 0, W, Y(205), Y(165), .4, ends=False)
h.band(C, 505, .22, .14)
h.band(C, 685, .12, .08)
holes = s.union_all([win, door, gate])
for y in (712, 745, 775, 805, 835):
    f.relief("brick:dark", s.box(0, Y(y), W, Y(y) + .06).difference(holes), .012, .012, "none")
f.box("iron", X(380), X(388), .1, Y(212), 0, .1, (4,))
f.box("iron", X(374), X(394), Y(222), Y(200), 0, .2)
f.box(B, X(115), X(650), H - .3, 15.3, -4, -.5, (0,))
f.cornice(B, X(112), X(653), 14.7, 15.0, .2, -.5)
f.box("brick:dark", X(76), X(214), Y(574), Y(538), 0, .03)
h.sign("RESIDENT", X(98), X(209), Y(568), Y(544), .032, C, .15)
h.save()
