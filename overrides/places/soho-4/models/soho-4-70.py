from mod_r3 import *

B, K, V = "brick", "stone:concrete", "stone:groove"
h = Mod("70", LAMP | {B: (0x94897e, 0, .9), K: (0xa39d90, 0, .9), V: (0x55524c, 0, .9), "sash": (0xd6d2c8, 0, .7), "iron": (0x26272a, .2, .6),
                      "red": (0xe2483a, 0, .5), "blue": (0x3a44d8, 0, .5)}, "abcd")
h.table = False
h.keep = ("red", "blue", "lamp", V, "in")
T, L, LOW = 20.6, 10.6, 16.8
R1, R2 = (10.6, 13.0), (15.5, 17.9)


def ribs(f, a, b, courses, pitch=1.4):
    """Upright ribs of concrete on a darker wall, with dark joints between the courses."""
    n = round((b - a) / pitch)
    p = (b - a) / n
    for i in range(n):
        x = a + i * p
        h.quad(K, x + .1, x + p - .1, .95, L, .11)
        f.m.hexa(V, [f.at(x + .1, .95, .11), f.at(x + p - .1, .95, .11), f.at(x + p, .95, 0), f.at(x, .95, 0),
                     f.at(x + .1, L, .11), f.at(x + p - .1, L, .11), f.at(x + p, L, 0), f.at(x, L, 0)], (0, 1, 2, 4))
    for y in courses:
        f.relief(V, s.box(a, y, b, y + .13), .115, .115, "none")


def bands(f, a, b):
    for y in (8.25, 13.1, 18.0):
        f.box("sash", a, b, y, y + .4, 0, .1)


def back(f, pairs, y0, y1, cols):
    """Windows on a wall that is set back."""
    h.f = f
    for a, b in pairs:
        h.pane(s.box(a, y0, b, y1), B, cols, 1, flush=True, sill=None)
        f.box("sash", a - .1, b + .1, y1, y1 + .35, 0, .25, (4, 3, 5))


# Ganton Street: ribbed concrete, the stair tower, then wide openings over the garage and the shop.
f = h.use("a")
W = h.W
C1, C2 = 20.8, 23.4
h.wall(V, 0, C1, DEEP, L)
ribs(f, 0, C1, (2.9, 4.8, 6.7, 8.5))
h.quad("slate", 0, C1, 0, .9, .05)
for i in range(22):
    x = 5.7 + i * .68
    c = ("red", "sash", "blue")[(i * 2 + i // 4) % 3]
    h.quad(c, x - .05, x + .05, 6.0, 8.3, .15)
slot = s.box(C1 + .4, 5.6, C1 + 1.4, 20.4)
ent = s.box(C1 + .2, 0, C2, 5.3)
h.wall(B, C1, C2, DEEP, 22.6, [slot, ent])
h.pane(slot, B, 1, 7, sill=None)
h.dark(ent, B, d=-.2)
for k in range(6):
    h.quad(V, C1 + .35 + k * .4, C1 + .43 + k * .4, .1, 5.1, -.17)
holes = [s.box(a, *r, ) if 0 else s.box(a, r[0], b, r[1]) for r in (R1, R2) for a, b in ((23.6, 27.3), (28.6, 38.5))]
glass = h.column(((39.0, 43.6), (44.3, 48.9), (49.8, 51.5)), (R1, R2), B, cols=lambda w: 3 if w > 3 else 2)
mezz = h.wins(((34.3, 38.5), (39.2, 43.5), (44.3, 48.9), (49.8, 51.5)), ((6.0, 7.9),))
gate = s.box(23.9, 0, 33.7, 7.0)
low = s.box(34.3, 0, 43.5, 5.2)
shops = [(44.5, 48.9, None), (49.8, 51.5, None)]
sh = [h.shop("a", a, b, 3.0, "sash", cols=c, riser=.25, count=n, goods=("slate", "red", "sash")) for (a, b, _), c, n in zip(shops, (3, 2), (4, 3))]
h.wall(B, C2, W, DEEP, T, holes + glass + mezz + [gate, low] + sh)
for w in holes:
    h.dark(w, B, low=K)
for w in mezz:
    h.pane(w, "iron", 3 if w.bounds[2] - w.bounds[0] > 3 else 1, 1, sash="iron", sill=None, d=-.25)
bands(f, C2, W)
# The garage: a dark gate of bars, a door with a light in it, and lamps under the ceiling.
h.dark(gate, "iron")
for k in range(18):
    x = 24.1 + k * .55
    if not 26.2 < x < 28.4:
        h.quad(V, x, x + .07, .1, 4.4, -.33)
h.quad(V, 23.9, 33.7, 4.4, 4.55, -.32)
h.quad("lamp", 24.9, 25.9, .1, 2.3, -.31)
for x in (25, 28.5, 31.5):
    h.quad("lamp", x, x + .35, 6.55, 6.7, -.33)
h.dark(low, "iron")
h.quad("sash", 39.2, 43.5, 2.9, 5.2, -.2)
for a, b in ((35.3, 36.9), (37.2, 38.6)):
    h.quad("glass", a, b, .5, 2.8, -.33)
for a, b in ((39.5, 41.1), (41.6, 43.3)):
    for k in range(5):
        h.quad(V, a, b, .3 + k * .5, .5 + k * .5, -.33)
f.box("sash", 44.0, W, 3.0, 5.5, 0, .08)
h.quad("sash", 44.0, 44.5, 0, 3.0, .03), h.quad("sash", 48.9, 49.8, 0, 3.0, .03)
h.sign("OFFICE", 47.0, 51.6, 3.95, 4.7, .085, "blue", .2)

# Carnaby Street: narrow windows at both ends, and a middle that stands out with bands of glass.
f = h.use("b")
W, g = h.W, -1.1
M0, M1 = 13.2, 35.2
nar = [(.5, 2.9), (4.2, 5.5), (6.6, 7.9), (9.2, 10.5)] + [(36.6 + q, 37.4 + q) for q in (0, 1.6, 3.1, 4.9, 6.5)] + [(46.0, 46.8)]
up = h.column(nar, (R1, R2), B, -.34)
mz = h.wins(((.5, 2.9), (4.4, 10.8), (13.4, 20), (21, 27), (28, 34.5), (36.2, 40), (41.6, 46.3)), ((5.9, 7.7),))
sh = [(4.4, 10.8, 3, None), (13.2, 20.3, 4, (16, 18)), (36.5, 40.3, 2, None), (42.0, 46.4, 2, None)]
sh = [h.shop("b", a, b, 2.1, B, cols=c, door=d, g=g, riser=.25, count=3, goods=("slate", "red", "sash")) for a, b, c, d in sh]
blur = h.wins(((21.4, 27), (28, 34.8)), ((g, 2.3),))
h.wall(B, 0, W, DEEP - 1.1, T, up + mz + sh + blur)
for w in mz:
    h.pane(w, "iron", max(1, round((w.bounds[2] - w.bounds[0]) / 2)), 1, sash="iron", sill=None, d=-.25)
for w in blur:
    h.pane(w, "iron", 3, 1, sash="iron", sill=None, d=-.25)
for a, b in ((0, M0), (M1, W)):
    bands(f, a, b)
f.box(B, M0, M1, 9.0, T, -.05, .9)
f.box("iron", M0 + .1, M1 - .1, 8.9, 9.0, -.05, .85, (1, 4))
e = h.sub("b", -.9)
h.f = e
for r in (R1, R2):
    for a, b in ((13.5, 20.3), (20.9, 27.6), (28.2, 34.9)):
        h.pane(s.box(a, r[0], b, r[1]), B, 4, 1, flush=True, sill=None, sash="iron")
for y in (13.1, 18.0):
    e.box("sash", M0, M1, y, y + .4, 0, .1)
h.f = f
f.box("sash", 0, 23, 2.7, 4.8, 0, .1)
h.sign("OFFICE", 4.6, 10.6, 3.2, 4.15, .105, "blue", .2)
for a, b in ((3.2, 4.2), (11.1, 13.0)):
    f.box("sash", a, b, g, 2.7, 0, .06)
for a, b in ((36.4, 40.4), (41.9, 46.5)):
    f.box("sash", a, b, 2.3, 3.7, 0, .1)
for a, b in ((35.3, 36.3), (40.5, 41.7), (46.5, W)):
    h.quad("iron", a, b, g, 7.9, .03)
h.quad("iron", 23, 35.2, 2.5, 5.7, .03)

# Marshall Street: a dark brick corner, then three blocks of ribbed concrete with gaps.
f = h.use("c")
W = h.W
X = lambda p: (p - 4.4) * W / 34.8
q = X(8.7)
rows = ((6.9, 8.9), (10.4, 12.5), (13.9, 16.0))
cor = [s.box(.4, a, 3.3, b) for a, b in rows] + [s.box(.4, 3.0, 3.3, 5.0)]
door = s.box(.4, 0, 3.3, 2.8)
h.wall("iron:brick" if 0 else "slate", 0, q, DEEP, LOW, cor + [door])
for w in cor:
    h.pane(w, "sash", 2, 1, sash="iron", sill=None, d=-.3)
h.leaves(door, "sash", "iron", 3, d=-.3, low=.1)
for a, b in rows:
    f.box("sash", .3, 3.4, b, b + .25, 0, .1)
f.box("sash", 0, 3.4, 5.0, 5.9, 0, .08)
gaps = [(X(15), X(16.1)), (X(27.9), X(29.2))]
h.wall(V, q, W, DEEP, L, [s.box(a, 0, b, L - .3) for a, b in gaps])
for a, b in gaps:
    h.dark(s.box(a, 0, b, L - .3), V, "iron", K)
    h.quad("iron", a + .05, b - .05, .1, 2.6, -.3)
for a, b in ((q, gaps[0][0]), (gaps[0][1], gaps[1][0]), (gaps[1][1], W)):
    ribs(f, a, b, (2.9, 4.8, 6.7, 8.5))
    h.quad("slate", a, b, 0, .9, .05)
S = 2.2
back(h.sub("c", S), [(X(a), X(b)) for a, b in ((10.4, 15.4), (17, 21.5), (24, 30), (31.5, 36.5))], 13.3, 15.3, 4)
back(h.sub("a", S), ((2.7, 7), (8.5, 12.8), (15, 19.4)), 13.3, 15.3, 4)

# Broadwick Street: bands of glass over a dark shop front that lies back under a ceiling with lamps.
f = h.use("d")
W, g = h.W, -1.0
ups = h.column(((.5, 7.2), (8.2, 14.2), (14.8, 15.4)), (R1, R2), B, -.32, cols=lambda w: 4 if w > 2 else 1)
rec = s.box(.5, g, 15.2, 6.9)
h.wall(B, 0, W, DEEP - 1, T, ups + [rec])
bands(f, 0, W)
h.cheeks("iron", rec, -.4)

# build.py opens the space below the overhang, 3.7 m deep, and puts a wall behind it. The shop front stands flat on that wall.
o = np.array(h.j["origin"], float)
p, q = np.array([529280.368, 180960.889]) - o, np.array([529294.624, 180968.681]) - o
away = np.array([p[1] - q[1], q[0] - p[0]]) / np.hypot(*(q - p))
e = Front(h.m, p + away * .032, q + away * .032, inside=(p + q) / 2 + away * 9)
W = e.length
e.relief("iron", s.box(0, g, W, 6.9), 0, 0, "none")
e.relief(B, s.box(0, 6.9, W, 10.2), 0, 0, "none")
for a, b in ((1.2, 6.2), (7.0, 10.6), (12.4, 15.4)):
    e.relief("in", s.box(a, g + .35, b, 2.1), .008, .008, "none")
    n = round((b - a) / .9)
    for k in range(n):
        c = a + (k + .5) * (b - a) / n
        for y in (-.1, .8):
            e.relief(("red", "slate", "sash")[(k + int(y > 0)) % 3], s.box(c - .22, y, c + .22, y + .5), .012, .012, "none")
    e.relief("clear", s.box(a, g + .35, b, 2.1), .024, .024, "none")
    for k in range(round((b - a) / 1.25)):
        e.relief("glass", s.box(a + .1 + k * 1.25, 3.9, a + 1.2 + k * 1.25, 5.2), .01, .01, "none")

z = h.zone
shelf = z("c", -1, 40, -1, S)
h.finish([(z("b", 8, 38, 5, 15), 23.6, "glass", "slate"), (z("a", C1, C2, 0, 5), 22.6, B, "slate"), (z("a", C1, 80, 0, 80), T, B, "slate"),
          (z("c", -2, q, -1, S), LOW, "slate", "slate"), (z("a", -6, C1, S, 80).difference(shelf), LOW, B, "slate"), (None, L, K, "slate")])
