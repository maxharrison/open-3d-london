from big_r1 import *

P, S, B, R, Y = "stucco:peach", "stone", "brick", "brick:red", "brick:dark"
h = Big("07", BASE | {P: (0xd9b586, 0, .85), S: (0xcfccc0, 0, .85), B: (0x9a8258, 0, .9), R: (0x8a4a38, 0, .9), Y: (0x5f5646, 0, .9),
                      "sash:blue": (0x1f4a78, 0, .5), "in": (0xc8c4b8, 0, .8), "sash:grey": (0x9a9c9a, 0, .6), "wood": (0x7a4826, 0, .6), "slate": (0x58545a, .1, .7)}, 16.2)
h.use(1)
h.room(22.3, 30.4, 3.7, 4)
tall, rest = h.band_of(2, -1, 14.7), h.band_of(2, 14.7, 99)
east = rest.intersection(h.band_of(0, -1, 7))
west = rest.difference(h.band_of(0, -1, 7))
h.solid([(tall, 16.0, P, "slate"), (east.intersection(h.band_of(0, -1, 99, -99, 34.2)), 11.8, B, "slate"),
         (west, 13.2, P, "slate"), (east.intersection(h.band_of(0, -1, 99, 34.2, 99)), 16.0, Y, "slate")])
h.prism("slate", tall.buffer(-2.2, join_style="mitre"), 15.9, 18.6)
h.prism(S, west.buffer(-2.0, join_style="mitre"), 13.1, 15.8, "slate")
G, R1, R2, R3 = (1.5, 3.7), (5.4, 8.0), (9.4, 11.3), (12.9, 14.6)


def sash(xs, rows, w=.95, cols=2):
    for g in grid(xs, rows, w):
        h.pane(g.buffer(.08, join_style="mitre"), "sash", cols, 2, .03, .09)


# Frith Street.
h.use(1)
f, W = h.f, h.W
T = 14.7
way = s.box(22.3, 0, 30.4, 3.75)
h.face(S, DEEP, 4.2, [way])
h.face(P, 4.2, 16.2, [], 0, 0, T)
h.face(P, 4.2, 13.5, [], 0, T, W)
old = [1.65, 5.2, 10.1, 12.5]
sash(old, [G, R1])
sash(old, [R2, R3], .95, 1)
new = [15.9, 20.5, 22.9, 25.1, 30.3, 32.8, 35.4]
sash(new, [R1])
sash(new + [18, 27.7, 39.1, 42], [(10.0, 12.4)], .85, 1)
sash([16, 18.2, 20.5, 32.7, 35.4, 38.1, 41], [G])
for a, b in ((0, .9), (6.9, 7.9), (13.5, T)):
    h.strip(S, a, b, 4.2, 12.2, .12)
    f.box(S, a - .05, b + .1, 11.7, 12.2, 0, .3, (4,))
f.cornice(S, 0, T, 12.0, 12.4, .35, ends=False)
f.cornice(S, 0, T, 15.9, 16.3, .3, ends=False)
h.course(S, 13.3, 13.6, .12, T, W)
f.box(S, 3.0, 4.6, 16, 19.2, -2.2, -.3, (0,))
# Stone oriels of the long wing.
for c, half in ((18, 1.45), (27.7, 1.6), (39.1, 1.9)):
    f.box(S, c - half, c + half, 4.5, 9.0, 0, .26, (4,))
    for x, w in ((c, .95), (c - half + .42, .5), (c + half - .42, .5)):
        h.pane(s.box(x - w / 2, 5.5, x + w / 2, 8.1), "sash", 2 if w > .6 else 1, 2, .28, .06)
# Balconies.
f.box(S, 0, T, 4.2, 4.45, 0, .27, (4,))
h.rails("sash", 0, T, 4.45, 5.5, .26, .8)
f.box(S, 15.6, W, 9.05, 9.3, 0, 1.2, (4,))
h.rails("sash", 15.6, 30, 9.3, 10.3, 1.17, .8)
h.course(S, 4.2, 4.5, .15, T, W)
# The entrance with its canopy.
f.reveal(S, way, -.9, 0)
h.shop(s.box(22.3, 0, 26.0, 3.5), S, "iron", 3, -.85, .08, 2.4)
h.shop(s.box(26.6, 0, 30.4, 3.5), S, "iron", 3, -.85, .08, 2.4)
h.leaf(23.5, 24.75, 2.4, "iron", d=-.8)
f.box(S, 26.0, 26.6, 0, 3.75, -.9, -.02, (0, 1, 4))
f.box(S, 28.8, 29.3, 0, 3.75, -.9, -.02, (0, 1, 4))
f.box(S, 22.0, 31.2, 3.75, 4.15, 0, .27, (4,))
f.box("in", 23, 25.5, .05, 1.1, -3.6, -3.0, (0, 4))
for a in (21.5, 31.2):
    f.box("sash:blue", a, a + .6, 2.0, 3.0, 0, .04, (4,))
for a, b in ((0, 22.0), (31.9, W)):
    h.rails("sash:blue", a, b, 0, 1.15, .24, .75, .05)
# Soho Square.
h.use(2)
f, W = h.f, h.W
door = s.box(13.6, .2, 15.1, 3.9)
h.face(S, DEEP, 4.2, [door])
h.face(P, 4.2, 16.2, [])
cols = [2.65, 6.8, 11.1, 13.4, 15.7, 18.1]
sash(cols + [4.6], [R1])
sash(cols + [4.6], [R2, R3], .95, 1)
sash([2.55, 4.65, 6.75, 10.4, 12.0, 16.8, 18.5], [G], .85)
for a, b in ((0, 1.1), (8.3, 9.5), (20.3, W)):
    h.strip(S, a, b, 4.2, 16, .14)
    f.box(S, a - .08 if a else 0, min(b + .1, W), 11.8, 12.3, 0, .32, (4,))
h.course(S, 11.5, 11.8, .1)
f.cornice(S, 0, W, 12.25, 12.55, .3, ends=False)
f.cornice(S, 0, W, 15.9, 16.3, .3, ends=False)
for y in (8.75, 12.0):
    f.box(S, 3.3, 5.9, y, y + .25, 0, 1.1, (4,))
    h.rails("sash", 3.3, 5.9, y + .25, y + 1.2, 1.08, .4)
f.box(S, 0, W, 4.15, 4.45, 0, .27, (4,))
h.rails("sash", 0, W, 4.45, 5.5, .26, .8)
h.door(door, S, "wood", 1.0, -.3)
for a in (13.0, 15.2):
    f.box(S, a, a + .5, 0, 1.3, 0, .26, (0, 4))
for a, b in ((0, 13), (15.7, W)):
    h.rails("sash:blue", a, b, 0, 1.2, .24, .75, .05)
# Bateman's Buildings: round red arches under a deep roof, then the plain back of the tall house.
h.use(0)
f, W = h.f, h.W
E = 34.2
ar = [5.8, 11.9, 18.1, 24.9, 31.2]
holes = [curve(c, 1.15, 0 if k > 2 else 1.1, 3.3, 1.15) for k, c in enumerate(ar)]
h.face(R, DEEP, 1.0, [o.intersection(s.box(0, 0, 60, 1)) for o in holes[3:]], 0, 0, E)
wall = s.box(0, 1.0, E, 6.0).difference(s.union_all(holes))
f.relief(Y, wall, 0, 0, "none")
h.face(B, 5.9, 12, [], 0, 0, E)
for c, o in zip(ar, holes):
    f.reveal(Y, o, -.36, 0)
    f.relief(R, curve(c, 1.75, 3.3, 3.3, 1.75).difference(curve(c, 1.15, 3.3, 3.3, 1.15)), .04, .04, "none")
    if c < 20:
        h.pane(o, "sash", 2, 2, -.36, .08)
    else:
        f.relief("sash:grey" if c > 30 else "iron", o, -.36, -.36, "none")
        if c < 30:
            for k in range(6):
                f.relief(S, s.box(c - 1.1, .2 + k * .5, c + 1.1, .45 + k * .5), -.33, -.33, "none")
    f.box(R, c - 1.9, c - 1.15, 3.1, 3.3, 0, .12, (4,))
    f.box(R, c + 1.15, c + 1.9, 3.1, 3.3, 0, .12, (4,))
up = [curve(c, .5, 7.4, 9.1, .25, 3) for c in ar]
for o, c in zip(up, ar):
    f.relief(Y, o.buffer(.14, join_style="mitre"), .03, .03, "none")
    h.pane(o, "sash", 1, 2, .05, .07)
    f.box(R, c - .75, c + .75, 7.2, 7.38, 0, .12, (4,))
for y in (2.0, 5.1):
    for a, b in zip([0] + [c + 1.9 for c in ar], [c - 1.9 for c in ar] + [E]):
        f.relief(R, s.box(a, y, b, y + .16), .02, .02, "none")
for a in (8.5, 14.6, 21.3, 28.2):
    h.strip(Y, a, a + .7, 0, 6, .2)
    h.strip(B, a, a + .7, 6, 12, .2)
h.course(R, 5.95, 6.3, .24, 0, E)
# The deep eaves and the roof over them.
f.m.hexa("slate", [f.at(0, 11.9, .8), f.at(E, 11.9, .8), f.at(E, 11.7, -6.9), f.at(0, 11.7, -6.9), f.at(0, 12.15, .8), f.at(E, 12.15, .8), f.at(E, 15.2, -4.5), f.at(0, 15.2, -4.5)])
h.face(Y, DEEP, 16.1, [], 0, E, W)
sash([36.3, 40.7, 45.2, 49.6], [G, R1, R2, R3], 1.05, 1)
h.course(S, 16.1, 16.25, .1, E, W)
h.save()
