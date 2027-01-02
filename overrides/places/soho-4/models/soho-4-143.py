from block import *

Y_, ST, IN, D, J = "stone:yellow", "stone", "stucco:in", "sash:dark", "stone:shade"
h = Block("143", BASE | {Y_: (0xbfa781, 0, .8), ST: (0xdad5ca, 0, .8), IN: (0xe8e6df, 0, .9), D: (0x2a3434, 0, .5), J: (0x8a7a5e, 0, .9),
                         "lamp": (0xfff0d0, 0, .4), "wood": (0x8a6a4a, 0, .7)}, [(0, 1, 0, -1)], 18.9)
R = lambda x0, x1, y0, y1: s.box(x0, y0, x1, y1)
h.j["roofs"] = [dict(from_front=0, to=4, height=18.6), dict(from_front=4, to=14.8, height=21.8)]
h.body(Y_, 3.8, inner=IN)
f, W = h.f, h.W
C = W / 2
xs = ((.68, 1.42), (1.95, 2.94), (3.47, 4.21))


def bow(a, b, y0, left, right):
    return s.Polygon([(a, y0), (b, y0), (b, right), (a, left)])


ups = [R(a, b, c, d) for a, b in xs for c, d in ((5.25, 7.3), (8.85, 10.7), (16.3, 17.1))]
ups += [bow(*xs[0], 12.3, 13.4, 13.9), R(*xs[1], 12.3, 14.05), bow(*xs[2], 12.3, 13.9, 13.4), R(1.95, 2.94, 18.9, 20.3)]
door, shop = R(.85, 1.85, .05, 3.5), R(2.35, 3.95, .45, 3.35)
t = np.linspace(0, np.pi, 7)
top = [(0, 19.3), (.45, 19.3), (.8, 19.5), (1.3, 20.7), (1.45, 20.9), (1.45, 21.15), *((C - (C - 1.45) * np.cos(q), 21.15 + .95 * np.sin(q)) for q in t[1:-1]),
       (W - 1.45, 21.15), (W - 1.45, 20.9), (W - 1.3, 20.7), (W - .8, 19.5), (W - .45, 19.3), (W, 19.3)]
wall = s.Polygon([(0, 5), (W, 5), *top[::-1]])
f.relief(Y_, wall.difference(s.union_all(ups)), 0, 0, "none")
f.relief(Y_, s.LineString(top).buffer(.09, join_style="mitre", cap_style="flat"), -.5, .1)
h.face(ST, DEEP, 5, [door, shop])
f.relief(Y_, R(0, W, 5, 19.3), -.45, 0, "all", False)
for w in ups:
    h.win(w, Y_, 1, 2, -.18, None)
    x0, y0, x1, _ = w.bounds
    if y0 < 16:
        f.box(Y_, x0 - .06, x1 + .06, y0 - .1, y0, -.03, .08, (4,))
# Flat pillars, the blind arch and the cornice with its small blocks.
for a, b in ((1.55, 1.8), (3.09, 3.34)):
    f.box(Y_, a, b, 5.2, 14.3, 0, .07, (0, 4))
for c in (.28, W - .28):
    f.lathe(Y_, c, .02, [(.2, 5.2), (.2, 15.2)], 6)
    for y in (8.8, 12.2):
        f.box(Y_, c - .24, c + .24, y, y + .12, 0, .25, (4,))
    f.box(Y_, c - .24, c + .24, 15.9, 20.3, -.5, .1, (0,))
    f.box(J, c - .28, c + .28, 20.3, 20.5, -.55, .15)
for y, r in ((14.15, .5), (14.65, .3)):
    q = np.linspace(-1, 1, 7)
    line_ = s.LineString([(C + k * (C - .5), y + .2 - r * k * k) for k in q])
    f.relief(Y_, line_.buffer(.08, cap_style="flat", join_style="mitre"), 0, .12)
f.cornice(Y_, 0, W, 15.35, 16.15, .5)
f.row(J, .1, W - .1, .42, .17, 15.3, 15.6, 0, .25)
# Small hoods, and the carving at the gable.
for y in (8.75, 18.7):
    f.gable(Y_, 1.8, 3.09, y - .05, .22, 0, .18, True)
    f.relief(Y_, s.Polygon([(C - .1, y - 1.2), (C + .1, y - 1.2), (C + .25, y - .05), (C - .25, y - .05)]), 0, .12)
f.gable(Y_, 1.7, 3.19, 20.5, .35, 0, .2, True)
for c in (1.05, W - 1.05):
    for y, r in ((18.2, .28), (18.65, .3), (19.05, .22)):
        f.bump(Y_, c, y, r, 0, .12, 5)
    f.box(Y_, c - .45, c + .45, 17.2, 17.32, 0, .12, (4,))
    f.bump(Y_, c, 17.5, .2, 0, .12, 4)
# The roof behind the gable.
f.relief("slate", s.Polygon([(0, 18.5), (W, 18.5), (W - 1.3, 20.6), (C, 21.8), (1.3, 20.6)]), -4, -.4, "all", False)
# The gallery.
f.cornice(ST, 0, W, 4.95, 5.25, .22)
for a in (.03, W - .5):
    f.box(ST, a, a + .47, 0, 5.0, 0, .1, (0, 1, 4))
    f.box(ST, a - .02, a + .49, 4.2, 4.95, .08, .22, (4,))
    f.bump(ST, a + .235, 4.6, .2, .22, .05, 4)
f.relief(J, letters.text("FRITH STREET GALLERY", .55, W - .55, 3.75, 4.1, .14).simplify(.012), .02, .02, "none")
h.door(door, ST, D, 0, -.3, True, D, "lamp")
h.shopwin(shop, ST, 1, D)
for x, y, n in ((2.6, 1.4, Y_), (3.7, 1.5, J)):
    f.box(n, x - .35, x + .35, y, y + .8, -2.44, -2.4, (4,))
f.box(ST, 2.7, 3.2, .04, 1.0, -1.5, -1.0, (0,))
h.lights(.8, 4.1, 3.3, -1.2, 3)
h.save()
