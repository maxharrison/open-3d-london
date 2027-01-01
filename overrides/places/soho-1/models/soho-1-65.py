from big_r1 import *

B, S, D = "brick", "stone", "sash:dark"
h = Big("65", BASE | {B: (0x774637, 0, .9), S: (0xbdb3a3, 0, .85), D: (0x35332f, .2, .5), "in": (0xe2d9c6, 0, .8), "sash:white": (0xe9e6de, 0, .6),
                      "red": (0xb02a44, 0, .5), "wood": (0x8a6a4c, 0, .7), "green": (0x4b7040, 0, .7), "slate": (0x63625e, .1, .7)}, 21.3)
arches = [3.0, 8.9, 13.6, 19.5, 25.4, 30.1]
h.use(0)
h.room(1.2, 31.9, 3.6, 3)
h.use(1)
h.room(3.2, 9.9, 3.6, 2.6)
h.room(17.5, 25.9, 3.5, 3)
h.plan = h.plan.simplify(.45)
far = h.band_of(0, 16.6, 99)
near = h.band_of(0, -1, 16.6)
h.solid([(near, 21.0, B, "slate"), (far, 17.2, B, "slate")])
h.prism("slate", near.buffer(-2.3, join_style="mitre"), 20.9, 24.6)
h.prism("slate", far.difference(near.buffer(.1)).buffer(-1.6, join_style="mitre"), 17.1, 21.2)
floors = [(9.2, 11.7), (13.0, 15.5), (16.8, 19.3)]


def oriel(c):
    faces = h.bay(c, 1.6, .85, .8, 8.8, 21.2, S, "slate", S, 1.0)
    for k, w in enumerate(faces):
        L = w.length
        for a, b in floors:
            if k == 1:
                w.relief(D, s.box(.02, a - .15, L - .02, b + .75), .02, .02, "none")
                w.relief("glass", s.box(.16, a, L - .16, b), .05, .05, "none")
            else:
                w.relief("glass", s.box(.14, a + .38, L - .14, b + .47), .05, .05, "none")
        w.relief(B, s.box(0, 20.3, L, 21.1), .03, .03, "none")


def dormer(c):
    f = h.f
    o, i = curve(c, 1.45, 21.0, 22.2, 1.45, 5), curve(c, 1.2, 21.0, 22.2, 1.2, 5)
    f.relief(S, o, -.5, -.5, "none")
    f.relief("slate", o, -3.2, -.5, "all", False)
    f.relief("glass", i, -.47, -.47, "none")
    for x in (0,):
        f.relief(D, s.box(c + x - .035, 21, c + x + .035, 23.3), -.44, -.44, "none")


def piers(xs):
    """Brick piers on stone ones."""
    for a in xs:
        h.strip(S, a - .48, a + .48, 0, 8.7, .1)
        h.f.box(S, a - .55, a + .55, 8.5, 8.85, 0, .22, (0, 1, 4))
        h.strip(B, a - .42, a + .42, 8.85, 21.7, .16)


# Shaftesbury Avenue.
h.use(0)
f, W = h.f, h.W
low = [s.box(c - 1.5, 0, c + 1.5, 3.55) for c in arches]
high = [curve(c, 1.5, 4.35, 5.8, 1.5, 5) for c in arches]
h.face(S, DEEP, 8.8, low + high)
h.face(B, 8.8, 21.3, [])
slits = [5.95, 16.55, 22.45]
piers([.75, 5.15, 6.75, 11.25, 15.75, 17.35, 21.65, 23.25, 27.75, 32.3])
for y in (12.35, 16.2, 20.0):
    h.course(S, y, y + .28, .2, 0, 32.8)
f.box(S, 0, 32.8, 21.3, 21.42, -.5, .08, (0,))
h.course(S, 4.3, 4.55, .18, 0, 32.8)
for c in slits:
    for a, b in floors:
        f.relief("glass", s.box(c - .2, a, c + .2, b + .4), .03, .03, "none")
    h.pane(s.box(c - .24, 4.7, c + .24, 7.1), D, 1, 1, .03, .04)
    h.pane(s.box(c - .24, .3, c + .24, 2.9), D, 1, 1, .03, .04)
for c in arches:
    oriel(c)
    dormer(c)
for o in high:
    f.reveal(S, o, -.3, 0)
    f.relief("glass", o, -.3, -.3, "none")
    x = o.centroid.x
    for a in (-.48, .48):
        f.relief(D, s.box(x + a - .04, 4.35, x + a + .04, 7.1).intersection(o), -.27, -.27, "none")
for k, (c, w) in enumerate(zip(arches, low)):
    h.shop(w, S, D, 3, -.3, .06, 2.45)
    name = ["red", None, None, "sash:white", "sash:white", "sash:white"][k]
    if name:
        f.box(name, c - 1.5, c + 1.5, 3.62, 4.3, 0, .12, (4,))
    else:
        f.relief(D, s.box(c - 1.5, 3.55, c + 1.5, 4.35), .03, .03, "none")
    a = c - .5 if k in (0, 3, 4) else c - .1
    h.leaf(a, a + 1.0, 2.4, D, d=-.26)
h.sign("BEA", 2.3, 3.7, 3.74, 4.18, .12, "sash:white", .17)
h.sign("77", 13.1, 14.1, 3.68, 4.24, .03, "sash:white", .2)
h.sign("M&S FOOD", 24.1, 26.7, 3.74, 4.18, .12, D, .2)
for k, n in enumerate(("green", "wood", "red")):
    f.box(n, 18 + k * 3.4, 21 + k * 3.4, .05, 1.5, -2.8, -2.3, (0, 4))
f.box("wood", 7.5, 14.5, .05, 1.05, -2.6, -2.1, (0, 4))
# The glass corner tower.
f.box(S, 33.0, W, 4.4, 24.2, -.3, .24, (4,))
for a, b in [(5.3, 7.7)] + floors + [(20.9, 23.5)]:
    f.relief(D, s.box(33.15, a - .1, W - .1, b + .5), .26, .26, "none")
    f.relief("glass", s.box(33.3, a, W - .25, b + .3), .29, .29, "none")
o = curve(34.4, .85, 0, 2.5, .85, 6)
f.relief(D, o, .03, .03, "none")
f.relief("glass", o.buffer(-.12, join_style="mitre"), .05, .05, "none")
f.box(D, 34.37, 34.43, 0, 2.5, .05, .1, (0, 1, 4))
h.prism(S, h.plan.intersection(h.band_of(0, .3, 2.6, 33.0, 99)).intersection(h.band_of(1, .3, 99)), 20.9, 24.2, "slate")
# Frith Street.
h.use(1)
f, W = h.f, h.W
arch2 = [4.6, 8.6]
low = [s.box(c - 1.35, 0, c + 1.35, 3.55) for c in arch2]
high = [curve(c, 1.35, 4.35, 5.8, 1.35, 5) for c in arch2]
pret = [s.box(17.6, 0, 20.9, 3.4), s.box(22.5, 0, 25.8, 3.4)]
door = s.box(12.3, 0, 13.8, 3.45)
h.face(S, DEEP, 4.6, low + pret + [door] + [o.intersection(s.box(0, 0, 30, 4.6)) for o in high])
f.relief(S, s.box(0, 4.6, 16.2, 8.8).difference(s.union_all(high)), 0, 0, "none")
h.face(B, 8.8, 21.3, [], 0, 0, 16.2)
h.face(B, 4.6, 17.3, [], 0, 16.2, W)
f.box(S, 0, 2.4, 4.4, 24.2, -.3, .24, (4,))
for a, b in [(5.3, 7.7)] + floors + [(20.9, 23.5)]:
    f.relief(D, s.box(.15, a - .1, 2.25, b + .5), .26, .26, "none")
    f.relief("glass", s.box(.3, a, 2.1, b + .3), .29, .29, "none")
piers([2.75, 6.6, 10.65, 15.1])
for y in (12.35, 16.2, 20.0):
    h.course(S, y, y + .28, .2, 2.5, 16.2)
f.box(S, 2.4, 16.2, 21.3, 21.42, -.5, .08, (0,))
for c in arch2:
    oriel(c)
    dormer(c)
for o in high:
    f.reveal(S, o, -.3, 0)
    f.relief("glass", o, -.3, -.3, "none")
    x = o.centroid.x
    for a in (-.48, .48):
        f.relief(D, s.box(x + a - .04, 4.35, x + a + .04, 7.1).intersection(o), -.27, -.27, "none")
for c, w in zip(arch2, low):
    h.shop(w, S, D, 3, -.3, .06, 2.45)
    f.box("sash:white", c - 1.35, c + 1.35, 3.62, 4.3, 0, .12, (4,))
# The tall window of the stair.
h.pane(s.box(11.5, 4.9, 14.3, 20.3), D, 3, 5, .03, .08)
f.box(S, 11.5, 14.3, 8.3, 8.9, 0, .1, (4,))
f.reveal(S, door, -.25, 0)
h.pane(s.box(12.3, 0, 13.8, 3.45), D, 2, 1, -.25, .1)
f.box(S, 12.3, 13.8, 2.35, 2.5, -.25, -.15, (4,))
f.box(S, 13.1, 13.14, .9, 1.3, -.2, -.14, (4,))
# The plainer part with wide windows.
for a in (16.9, 21.7, 26.1):
    h.strip(B, a - .38, a + .38, 4.6, 17.0, .16)
    f.box(S, a - .5, a + .5, 4.3, 4.65, 0, .2, (4,))
for y in (8.4, 12.4):
    h.course(S, y, y + .28, .2, 16.2, W)
f.box(S, 16.2, W, 16.9, 18.0, -.5, .5, ())
for c in (19.25, 24.0):
    for a, b in ((4.9, 8.1), (8.9, 12.1), (12.9, 16.1)):
        f.relief(S, s.box(c - 1.7, a, c + 1.7, b), .03, .03, "none")
        h.pane(s.box(c - .9, a, c + .9, b), D, 1, 1, .05, .09)
        for x in (c - 1.32, c + 1.32):
            f.relief("glass", s.box(x - .32, a + .6, x + .32, b - .7), .05, .05, "none")
for k, w in enumerate(pret):
    h.shop(w, S, D, 3, -.25, .06, 2.4)
    a, _, b, _ = w.bounds
    f.relief(D, s.box(a, 2.45, b, 3.4), -.1, -.1, "none")
    h.leaf(a + .9, a + 1.9, 2.4, D, d=-.2)
h.sign("PRET A MANGER", 22.6, 25.7, 2.75, 3.1, -.1, "sash:white", .2)
f.box("wood", 18, 25.5, .05, 1.1, -2.8, -2.3, (0, 4))
h.save()
