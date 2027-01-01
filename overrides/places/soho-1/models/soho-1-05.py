from big_r1 import *

B, S, D = "brick", "stone", "sash:dark"
h = Big("05", BASE | {B: (0x80523f, 0, .9), S: (0xcfc6ae, 0, .8), D: (0x3a2a2a, 0, .5), "in": (0xd9b98a, 0, .8), "slate": (0x6a6562, .1, .7)}, 20.3)
h.use(1)
h.room(5.9, 14.4, 3.0, 3.5)
h.solid([(h.band_of(0, -1, 99, -99, 15.2), 14.5, B, "slate"), (h.band_of(0, -1, 99, 15.2, 99), 15.3, B, "slate")])


def flat(xs, rows, w=.95, f=None):
    """Upper windows: a stone frame laid on the brick, the pane on it."""
    for g in grid(xs, rows, w):
        h.f.relief(S, g.buffer(.24, join_style="mitre"), .03, .03, "none")
        h.pane(g, D, 2, 1, .05)


def framed(shapes, clip=None):
    for g in shapes:
        ring = g.buffer(.26, join_style="mitre").difference(g)
        h.f.relief(S, ring, .03, .03, "none")
    h.deep(shapes, S, D, 2, 1, -.22)


G, R1, R2, R3, R4, R5 = (.9, 2.6), (4.2, 6.4), (8.1, 9.9), (11.9, 13.5), (16.2, 17.4), (19.3, 20.6)
# Bateman's Buildings: the long side, and the lower wing with its own gable.
h.use(0)
f, W = h.f, h.W
left, wing = [1.3, 3.9, 6.6, 9.35, 12.2], [17.4, 20.5]
low = grid(left, [R1], 1.0) + grid(wing, [R1], 1.0)
gate = s.box(19.6, 0, 21.7, 2.45)
side = s.box(0, DEEP, 15.2, 20.0)
gab = s.Polygon([(15.2, DEEP), (W, DEEP), (W, 15.9), (22.3, 16.0), (21.2, 16.7), (19.7, 18.4), (18.5, 18.4), (15.9, 16.1), (15.2, 15.9)])
for shape in (side, gab):
    f.relief(B, shape.difference(s.union_all(low + [gate])), 0, 0, "none")
    f.relief(B, shape, -.45, 0, "all", False)
framed(low)
flat(left, [G, R2, R3, R4])
flat(wing, [R2, R3])
flat(wing[:1], [G])
f.reveal(S, gate, -.25, 0)
f.relief(D, gate, -.25, -.25, "none")
f.box("iron", 20.63, 20.67, 0, 2.45, -.25, -.2, (0, 1, 4))
for a, b in ((15.3, 15.8), (22.2, 22.75)):
    h.strip(S, a, b, 0, 3.5, .06)
h.course(S, 3.5, 3.72, .1)
h.course(S, 10.8, 11.0, .1)
f.cornice(S, 0, 15.2, 19.6, 20.2, .35, ends=False)
f.relief(S, gab.difference(gab.buffer(-.2, join_style="mitre")).intersection(s.box(15, 15.6, 23, 19)), .04, .04, "none")
for a in (13.9, 15.1):
    h.strip("iron", a, a + .12, .1, 19.5 if a < 14 else 15.5, .12)
for x in left + wing:
    h.rails("iron", x - .72, x + .72, 3.95, 4.75, .2, .33)
h.extrude(f, "slate", gab.intersection(s.box(15.4, 15, W - .3, 18.2)), -8.2, -.4, B)
# Soho Square: the tall stepped gable.
h.use(1)
f, W = h.f, h.W
out = s.Polygon([(0, DEEP), (W, DEEP), (W, 20.2), (20.2, 19.9), (17.4, 23.3), (16.7, 23.3), (16.7, 24.0), (16.1, 24.0), (16.1, 25.6), (14.8, 25.6),
                 (14.5, 26.5), (12.3, 27.3), (8.2, 27.3), (6.0, 26.3), (5.8, 25.2), (4.5, 25.2), (4.5, 18.7), (3.9, 18.7), (3.7, 17.9), (.9, 14.8), (0, 15.0)])
mid = [6.24, 8.17, 10.14, 12.1, 14.1]
open_ = s.box(5.9, 0, 14.4, 3.0)
big = grid(mid, [R1, R2, R3], 1.0) + grid([3.04, 17.6], [R1, R2], 1.0)
f.relief(B, out.difference(s.union_all(big + [open_])), 0, 0, "none")
f.relief(B, out, -.45, 0, "all", False)
framed(big)
flat([3.04, 17.6], [G, R3])
flat([17.6], [R4])
flat(mid, [R4, R5])
# The stone field that steps up over the door.
step = s.union_all([s.box(7.2, 4.3, 13.1, 7.3), s.box(8.0, 7.3, 12.3, 7.9), s.box(8.9, 7.9, 11.4, 9.6)]).difference(s.union_all([g.buffer(.26, join_style="mitre") for g in big]))
f.relief(S, step, .03, .03, "none")
bar = s.union_all([s.box(4.5, 10.95, 16.1, 11.5), s.box(7.2, 10.6, 13.1, 11.0)])
f.relief(S, bar, 0, .07)
h.course(S, 18.9, 19.25, .1, 4.5, 16.1)
for a, b in ((0, 4.45), (16.1, W)):
    h.course(S, 10.75, 10.95, .1, a, b)
    h.course(S, 3.65, 3.85, .1, a, b)
f.relief(S, out.difference(out.buffer(-.22, join_style="mitre")).intersection(s.union_all([s.box(0, 14.4, 4.6, 19), s.box(5, 24.7, 15.8, 28), s.box(16.2, 19, W, 24)])), .05, .05, "none")
f.relief(S, s.union_all([s.box(9.1, 22.6, 11.2, 24.4), s.box(9.6, 22.1, 10.7, 25), s.box(8.6, 22.6, 11.7, 23.0)]), 0, .08)
for c, y in ((9.55, 24.1), (10.15, 24.7), (10.75, 24.1)):
    h.pane(s.box(c - .2, 23.0, c + .2, y), D, 1, 1, .1, .03)
for a in (4.4, 16.1):
    h.strip("iron", a, a + .12, .1, 18.5, .12)
for x in [3.04, 6.24, 14.1, 17.6]:
    h.rails("iron", x - .72, x + .72, 4.0, 4.8, .2, .33)
for a, b in ((4.55, 5.9), (14.4, 16.05)):
    f.box(S, a, b, 0, 4.0, 0, .08, (0, 4))
    h.sign("27", a + .2, b - .2, 1.9, 2.3, .08, D, .2)
h.shop(open_, S, D, 6, -.6, .07, 2.3)
h.leaf(9.0, 10.15, 2.3, D, d=-.57)
h.leaf(10.15, 11.3, 2.3, D, d=-.57)
f.box(S, 6.6, 13.8, 4.3, 5.0, 0, .26, (4,))
f.box(S, 6.9, 13.5, 3.7, 4.3, 0, .2, (4,))
f.box("iron", 7.2, 13.2, 3.1, 3.7, 0, .24, (4,))
h.sign("27", 9.6, 10.8, 3.2, 3.6, .24, S, .2)
for a in (6.5, 13.3):
    f.box(S, a, a + .6, 3.5, 5.2, .0, .27, (4,))
for a, b in ((0, 4.4), (16.3, W)):
    h.rails("iron", a, b, 0, 1.1, .24, .45)
f.box("in", 6.5, 9.0, .05, 1.1, -3.1, -2.6, (0, 4))
h.extrude(f, "slate", s.Polygon([(.45, 14), (W - .45, 14), (W - .45, 19.6), (17.2, 23.0), (15.8, 23.4), (15.8, 25.3), (12.2, 27), (8.3, 27), (6.1, 25), (4.8, 25), (4.8, 18.4), (3.8, 17.6), (.9, 14.6)]), -13.1, -.4, B)
# Greek Street.
h.use(2)
f, W = h.f, h.W
cols = [1.0, 3.45, 5.9, 8.4, 10.9]
low = grid(cols, [R1], 1.0)
h.face(B, DEEP, 15.1, low)
framed(low)
flat(cols, [G, R2, R3])
for y in (3.6, 10.8):
    h.course(S, y, y + .22, .1)
f.cornice(S, 0, W, 14.7, 15.2, .35, ends=False)
h.strip("iron", 12.1, 12.25, .1, 14.7, .12)
for x in cols:
    h.rails("iron", x - .72, x + .72, 3.95, 4.75, .2, .33)
h.rails("iron", 0, W, 0, 1.1, .24, .5)
h.save()
