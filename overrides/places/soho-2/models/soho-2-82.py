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


B, R, C, G = "brick", "brick:red", "stone", "stucco"
h = Block("82", BASE | {B: (0x704636, 0, .9), R: (0x794136, 0, .9), "brick:hot": (0x93452f, 0, .9), C: (0xd6d2c4, 0, .8), G: (0xa9aaa7, 0, .9), "mint": (0x83bfae, 0, .7),
                        "black": (0x16181a, 0, .5), "gold": (0xe0a050, 0, .5), "in": (0xd9a561, 0, .8)},
          [(275, 1740, 728, -118), (50, 820, 1030, 105)], 18.0)
HA, HB, head = 16.6, 18.0, 3.5
q = h.j["roofs"]
h.j["roofs"] = [{"from_front": 0, "to": 1.5, "height": HA}, {"from_front": 1.5, "to": 15, "height": 22.5}, {"from_front": 15, "to": 18, "height": 5.3}, {"from_front": 18, "to": 32, "height": 21.5},
                {"from_front": 32, "to": 60, "height": HB - .3}]
h.H = HA
h.body(B, head)
h.H = HB
# Dean Street: four long strips of windows in white frames.
f, X, Y, W = h.f, h.X, h.Y, h.W
rows = [(436, 518), (292, 374), (150, 232), (8, 90)]
strips = [[h.rect(a, b, y0, y1) for a, b in ((380, 472), (543, 1487), (1557, 1693))] for y0, y1 in rows]
rounds = [s.Point(X(322), Y((a + b) / 2)).buffer(.27, quad_segs=2) for a, b in rows]
base = Y(553)
h.face(B, base, HA, [w for r in strips for w in r])
for r in strips:
    for w, n in zip(r, (3, 18, 3)):
        x0, y0, x1, y1 = w.bounds
        frame = w.buffer(.13, join_style="mitre").difference(w)
        f.relief("sash", frame, .3, .3, "none")
        f.relief("sash", w.buffer(.13, join_style="mitre"), 0, .3, "all", False)
        f.reveal("sash", w, -.1, .3)
        f.relief("glass", w, -.1, -.1, "none")
        for k in range(1, n):
            c = x0 + k * (x1 - x0) / n
            flat(f, "sash", c - .035, c + .035, y0, y1, -.07)
        flat(f, "sash", x0, x1, y1 - .48, y1 - .42, -.07)
for c in rounds:
    f.relief(C, c.centroid.buffer(.39, quad_segs=2), 0, .05)
    f.relief("glass", c, .06, .06, "none")
f.box(C, 0, W, HA, HA + .07, -.55, .05)
dark, m1, m2, way, post, end = (s.box(X(a), .1, X(b), Y(y)) for a, b, y in ((415, 490, 592), (548, 610, 587), (687, 773, 587), (852, 943, 585), (1030, 1122, 586), (1537, 1690, 590)))
h.face(G, DEEP, base, [dark, m1, m2, way, post, end])
f.box("slate", 0, W, base - .02, base + .1, 0, .14)
for w, name in ((dark, "glass"), (m1, "mint"), (m2, "mint"), (post, "sash")):
    f.reveal(G, w, -.1)
    f.relief(name, w, -.1, -.1, "none")
    f.relief("slate", w.difference(w.buffer(-.05, join_style="mitre")), -.08, -.08, "none")
x0, y0, x1, y1 = post.bounds
f.box("slate", x0, x1, y1 - .6, y1, -.1, -.05)
f.reveal(G, way, -.35)
f.relief("black", way, -.35, -.35, "none")
x0, y0, x1, y1 = end.bounds
f.reveal(G, end, -.35)
f.relief(G, s.box(x0 + 1.95, y0, x1, y1), -.35, -.35, "none")
f.relief("slate", s.box(x0, y0, x0 + 1.95, y1), -.35, -.35, "none")
for k in range(6):
    flat(f, C, x0, x0 + 1.95, .3 + k * .45, .36 + k * .45, -.33)
for k in range(4):
    flat(f, "slate", X(308), X(340), Y(632) + k * .2, Y(632) + k * .2 + .07)
f.box(G, 0, X(548), .1, .45, 0, .05, (4,))
f.box(G, X(1122), X(1537), .1, .45, 0, .05, (4,))
# Soho Square, number 33.
h.use(1)
f, W = h.f, h.W
mid = [(212, 255), (312, 355), (413, 455), (512, 555), (612, 656)]
side = [(92, 124), (742, 774)]
r4 = h.wins(mid, 226, 297)
r3, r2, r1 = (h.wins(mid + side, *y) for y in ((379, 470), (547, 637), (711, 797)))
g0 = h.wins([(94, 126), (213, 256), (613, 656), (742, 774)], 888, 975)
eyes = [s.Point(X(c), Y(268)).buffer(.32, quad_segs=2) for c in (105, 758)]
door = s.box(X(358), .08, X(512), Y(890))
h.face(R, Y(978), HB, r4 + r3 + r2 + r1 + g0 + [door])
h.face(C, DEEP, Y(978), [door], .12)
for w in r4 + r3 + r2 + r1 + g0:
    h.win(w, R, 3, 2, -.14, C)
for w in r3 + r2 + [r1[k] for k in (0, 1, 3, 4, 5, 6)]:
    x0, _, x1, y1 = w.bounds
    c = (x0 + x1) / 2
    f.relief("brick:hot", s.Polygon([(x0, y1), (x1, y1), (x1 + .16, y1 + .42), (x0 - .16, y1 + .42)]), .015, .015, "none")
    flat(f, C, c - .07, c + .07, y1, y1 + .55, .03)
for e in eyes:
    f.relief(C, e.centroid.buffer(.45, quad_segs=2), 0, .05)
    f.relief("glass", e, .06, .06, "none")
for a, b in ((150, 208), (259, 308), (359, 409), (459, 508), (559, 608), (660, 715)):
    for y in (238, 268):
        flat(f, "brick:hot", X(a), X(b), Y(y), Y(y) + .06)
f.box(C, X(147), X(716), Y(330), Y(302), 0, .12, (4,))
f.box(C, X(150), X(714), Y(207), Y(178), 0, .12, (4,))
# The deep eaves.
f.sweep("slate", [(0, Y(180)), (.25, Y(168)), (.95, Y(128)), (1.0, Y(122)), (1.0, HB), (-.5, HB)], X(118), X(752))
f.box(C, 0, W, Y(848), Y(806), 0, .14)
f.box(C, 0, W, Y(818), Y(806), .14, .22)
f.relief(C, s.box(X(305), Y(978), X(562), Y(848)).difference(door), 0, .12)
f.reveal(C, door, -.35, .12)
f.relief(C, s.box(X(340), .1, X(530), Y(876)).difference(s.box(X(358), 0, X(512), Y(890))), .12, .18)
for a, b in ((245, 352), (518, 625)):
    f.box(C, X(a), X(b), DEEP, .75, .12, .24)
h.sign("33", X(308), X(342), Y(976), Y(934), .123, "black", .13)
h.sign("SS", X(527), X(561), Y(976), Y(934), .123, "black", .13)
# The stone window over the door.
w = r1[2]
x0, y0, x1, y1 = w.bounds
f.relief(C, s.box(X(390), Y(806), X(478), Y(672)).difference(w), 0, .1)
for k, a in ((-1, x0), (1, x1)):
    f.relief(C, s.Polygon([(X(390) if k < 0 else X(478), Y(806)), ((X(390) if k < 0 else X(478)) + k * .22, Y(806)), (X(390) if k < 0 else X(478), Y(760))]), 0, .1)
f.gable(C, X(386), X(482), Y(672), .28, 0, .28)
f.box(C, X(386), X(482), Y(680), Y(672), 0, .26)
x0, y0, x1, y1 = door.bounds
f.relief("black", s.box(x0, y0, x1, y1).difference(s.box(x0 + .42, y0, x1 - .35, y1 - .4)), -.35, -.3)
g = s.box(x0 + .42, y0, x1 - .35, y1 - .4)
f.relief("clear", g, -.33, -.33, "none")
c = (g.bounds[0] + g.bounds[2]) / 2
f.box("black", c - .05, c + .05, y0, y1 - .4, -.33, -.27, (0, 1, 4))
h.lights(x0, x1, 2.8, -1.3, 1, "sash")
f.box("brick", 12.9, 13.9, HB - .5, 19.9, -2.5, -1.5, (0,))
h.save()
