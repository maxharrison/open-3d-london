from big_r1 import *

C, B, D = "stucco:conc", "brick", "sash:dark"
h = Big("67", BASE | {C: (0xaea597, 0, .9), B: (0x4b4038, 0, .9), D: (0x26282b, .2, .5), "red": (0xc83a34, 0, .5), "in": (0xd2b08c, 0, .8),
                      "wood": (0x7c5034, 0, .7), "lamp": (0xf0d8a8, 0, .5)}, 23.4)
h.use(0)
h.room(.6, 37.8, 3.1, 3)
h.room(38.7, 43.5, 6.3, 3)
slab = h.band_of(0, .3, 16)
h.solid([(slab, 23.1, C, "slate"), (h.band_of(0, 16, 99), 12.0, B, "slate")])
inner = slab.buffer(-.02, join_style="mitre").simplify(.05)
h.prism(C, inner.intersection(h.band_of(0, 3.2, 16)), 23.0, 27.6, "slate")
h.prism(C, inner.intersection(h.band_of(0, 6.2, 13)), 27.5, 30.4, "slate")
P, rows = 1.716, [8.0 + 3.0 * k for k in range(5)]


def grid_wall(s0, n, base=6.5):
    """Concrete fins and ledges over long strips of glass and dark brick."""
    f, s1 = h.f, s0 + n * P
    f.relief("glass", s.box(s0, base, s1, 22.0), .02, .02, "none")
    for k in range(n):
        x = s0 + k * P
        f.relief(D, s.box(x + .72, base, x + .79, 22), .05, .05, "none")
    for y in rows:
        f.relief(D, s.box(s0, y + 1.4, s1, y + 1.46), .05, .05, "none")
        f.relief(D, s.box(s0, y + .1, s1, y + .17), .05, .05, "none")
        f.relief(B, s.box(s0, y - 1.2, s1, y), .08, .08, "none")
        h.course(C, y - .02, y + .1, .17, s0, s1)
        h.course(C, y - 1.27, y - 1.13, .17, s0, s1)
    h.course(C, 21.75, 22.1, .18, s0, s1)
    for k in range(n + 1):
        h.strip(C, s0 + k * P - .1, s0 + k * P + .1, base, 22.1, .2)


def brise(s0, s1):
    """The open roof edge that leans out over the street."""
    f = h.f
    f.m.hexa(C, [f.at(s0, 22.55, 0), f.at(s1, 22.55, 0), f.at(s1, 23.7, 1.7), f.at(s0, 23.7, 1.7), f.at(s0, 22.8, 0), f.at(s1, 22.8, 0), f.at(s1, 23.95, 1.7), f.at(s0, 23.95, 1.7)])
    y = lambda d: 22.53 + 1.15 * d / 1.7
    h.quad("lamp", [f.at(s0 + .3, y(.15), .15), f.at(s1 - .3, y(.15), .15), f.at(s1 - .3, y(1.55), 1.55), f.at(s0 + .3, y(1.55), 1.55)], [0, -1, 0])
    n = round((s1 - s0) / 1.9)
    for k in range(n + 1):
        c = s0 + .1 + (s1 - s0 - .2) * k / n
        h.quad(D, [f.at(c - .1, y(.1) - .03, .1), f.at(c + .1, y(.1) - .03, .1), f.at(c + .1, y(1.65) - .03, 1.65), f.at(c - .1, y(1.65) - .03, 1.65)], [0, -1, 0])
    for d in (.5, .85, 1.2):
        h.quad(D, [f.at(s0, y(d) - .03, d), f.at(s1, y(d) - .03, d), f.at(s1, y(d + .05) - .03, d + .05), f.at(s0, y(d + .05) - .03, d + .05)], [0, -1, 0])


# Shaftesbury Avenue.
h.use(0)
f, W = h.f, h.W
shops = [s.box(.8, 0, 7.0, 3.0), s.box(7.5, 0, 13.0, 3.0), s.box(13.5, 0, 17.5, 3.0), s.box(18.1, 0, 22.4, 3.0), s.box(22.9, 0, 29.9, 3.0), s.box(30.3, 0, 37.6, 3.0)]
way = s.box(38.7, 0, 43.5, 6.2)
h.face(C, DEEP, 6.6, shops + [way])
h.face(C, 6.6, 23.4, [])
grid_wall(.5, 25)
brise(0, W - .2)
f.box(C, 0, W, 23.4, 23.55, -.5, .08, (0,))
for w in shops:
    h.shop(w, D, D, round((w.bounds[2] - w.bounds[0]) / 2), -.2, .07, 2.3)
for a in (4.0, 9.0, 10.0, 15.0, 20.2, 27.0, 33.0):
    h.leaf(a, a + 1.0, 2.3, D, d=-.17)
# Cinema: the canopy over the pavement, the board with its name and the upright sign.
f.box(C, -.9, 17.8, 3.15, 3.95, 0, 1.9)
f.box("red", -.9, 17.8, 3.95, 4.05, 0, 1.95, (0,))
f.box(D, 14.0, 17.8, 3.2, 3.9, 1.85, 1.93, (4,))
h.pane(s.box(.5, 4.2, 17.7, 5.9), C, 10, 1, .03, .12)
f.box(D, 8.9, 13.9, 4.2, 5.5, .05, .25, (0,))
h.sign("CURZON", 9.1, 13.7, 4.4, 5.3, .25, "sash", .15)
g = h.front((.35, 1.25), (.35, .2))
g.box(D, 0, 1.05, 6.1, 12.3, -.25, 0)
e = lambda p, q: h.f.a + h.f.along * p + h.f.out * q
faces = []
for p, inside in ((.35, e(5, 0)), (.6, e(-5, 0))):
    for one, two in ((1.25, .2), (.2, 1.25)):
        side = type(h.f)(h.m, e(p, one), e(p, two), inside=inside)
        if side.flip == h.f.flip:
            faces.append(side)
for g, k, ch in ((g, k, ch) for g in faces for k, ch in enumerate("CURZON")):
    g.relief("sash", letters.text(ch, .2, .85, 11.35 - k * 1.0, 12.1 - k * 1.0, .16).simplify(.035), .02, .02, "none")
f.box("wood", 1.5, 12, .05, 1.1, -2.6, -2.1, (0, 4))
# Casino windows on the first floor, and the shops and the bank below.
h.pane(s.box(17.9, 4.1, 37.9, 6.45), D, 12, 1, .04, .09)
f.box(D, 17.9, 37.9, 4.45, 5.15, .05, .09, (4,))
h.sign("GENTING CASINO", 30.5, 37.3, 4.55, 5.05, .09, "sash", .15)
f.box("slate", 17.95, 22.6, 3.1, 3.95, 0, .15, (4,))
h.sign("HEYTEA", 18.9, 21.7, 3.28, 3.78, .15, "sash", .17)
f.box("sash", 22.75, 37.9, 3.15, 3.9, 0, .13, (4,))
h.sign("BANK OF CHINA", 27.6, 33.0, 3.34, 3.72, .13, D, .17)
f.box("wood", 19, 22, .05, 1.1, -1.8, -1.3, (0, 4))
f.box(D, 24, 37, .05, 1.1, -2.5, -2.0, (0, 4))
# The tall office entrance.
f.box("sash:dark", 38.2, 44.3, 6.25, 6.95, 0, 1.2)
h.sign("THE WINGATE", 39.8, 44.0, 6.43, 6.77, 1.2, "sash", .15)
h.shop(way, D, D, 4, -.3, .08, 2.7)
h.leaf(40.2, 41.1, 2.6, D, d=-.26)
h.leaf(41.1, 42.0, 2.6, D, d=-.26)
h.pane(s.box(44.3, 4.2, 45.7, 6.1), D, 1, 1)
f.box("red", 44.0, W, 3.45, 3.85, 0, .2, (4,))
f.relief(D, s.box(44.4, 0, 46.2, 3.1), .03, .03, "none")
# Frith Street.
h.use(1)
f, W = h.f, h.W
h.face(C, DEEP, 23.4, [])
grid_wall(.1, 7)
brise(0, W)
h.pane(s.box(.3, 4.3, 12.0, 6.2), D, 7, 1, .03, .09)
f.box(C, 0, W, 3.15, 3.95, 0, .24, (4,))
f.box("red", 0, W, 3.95, 4.05, 0, .26, (4,))
h.pane(s.box(.5, .1, W - .5, 3.05), D, 6, 1, .03, .08)
h.leaf(7.1, 8.1, 2.4, D, d=.06)
# Greek Street has no picture.
h.use(2)
h.face(C, DEEP, 23.4, [])
h.save()
