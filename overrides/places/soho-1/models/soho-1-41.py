from rich_r2 import *

B, C, IN, P = "brick", "stone", "stucco:in", "stucco:cream"
h = Rich("41", {B: (0x7f4a38, 0, .9), C: (0xc4bba6, 0, .85), P: (0xd6c9a4, 0, .8), IN: (0xe2b27a, 0, .8), "sash:dark": (0x3a3230, 0, .6),
                "orange": (0xb0562c, 0, .6), "green": (0x38423f, 0, .6), "wood": (0x4a2c20, 0, .7)}, [(143, 547, 1168, 455)], 17.8)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
D = "sash:dark"
head = Y(978)
h.body(B, head, inner=IN, floor="wood", cap=0)
h.prism("slate", h.slab(2.2, 60), H - .35, 21.8)
ROWS = [(Y(b), Y(a)) for a, b in ((508, 586), (628, 716), (760, 840), (892, 974))]
L, R, S0, S1 = (X(180), X(230)), (X(465), X(513)), X(250), X(455)
mid = [(X(284), X(315)), (X(322), X(381)), (X(389), X(419))]
rec = lambda q: s.box(q[0] - .06, head, q[1] + .06, Y(500))
h.face(B, head, H, [rec(L), rec(R), s.box(S0, head, S1, H)])
# The stone bay in the middle stands a little forward and rises above the brick.
trip = s.box(mid[0][0], head, mid[2][1], Y(492))
f.relief(C, s.box(S0, head, S1, H + .25).difference(trip), -.45, .1)
f.box(C, S0, S1, H - .35, H + .25, -.8, -.44, (0,))
h.bar(C, S0 + .5, S1 - .5, H - .9, H - .78, .14, .08)
for a, b, cols in [(*L, 3), (*R, 3), (*mid[0], 2), (*mid[1], 3), (*mid[2], 2)]:
    deep = -.2
    f.relief(P, s.box(a - .07, head, b + .07, Y(492)), deep, deep, "none")
    for k, (lo, hi) in enumerate(ROWS):
        h.flat(f, s.box(a, lo, b, hi), cols, 2, deep + .01, D)
        top = ROWS[k - 1][0] if k else None
        if top:
            f.box(P, a + .04, b - .04, hi + .25, top - .2, deep, deep + .07, (4,))
            f.box(P, a - .05, b + .05, top - .12, top, deep, deep + .12, (4,))
            f.box(D, a - .05, b + .05, hi, hi + .1, deep, deep + .1, (4,))
for q in (rec(L), rec(R)):
    f.reveal(B, q, -.2, 0)
f.reveal(C, trip, -.2, .1)
for a, b in ((mid[0][1], mid[1][0]), (mid[1][1], mid[2][0])):
    f.box(C, a, b, head, Y(492), -.2, 0, (0, 1, 4))
for a, b in (L, R):
    h.bar(D, a - .1, b + .1, Y(500), Y(490), .05)
h.bar(C, 0, S0, H - .12, H + .03, .05, -.45)
h.bar(C, S1, W, H - .12, H + .03, .05, -.45)
# Ground floor.
top = head
h.ends(C, top)
bh = Y(1028)
h.zone(0, X(226), C, top, doors=[(X(176), X(216), "wood", False, .9)], wt=Y(1034), frame=D)
h.zone(X(226), X(482), "orange", top, [(X(236), X(322)), (X(372), X(470))], [(X(328), X(366), "orange", True, .0)], wt=Y(1060), stall=.55, board=(Y(1056), Y(1032), "orange"),
       word="CHAHALO", lh=.38, frame="orange", cols=2)
h.zone(X(482), W, "green", top, doors=[(X(492), X(535), "green", False, 0)], wt=Y(1068), frame="green")
for k in range(4):
    f.box(D, X(486), X(538), Y(1062) + k * .15, Y(1062) + k * .15 + .09, 0, .05, (4,))
f.box(C, 0, W, bh, top, -.1, .1, (4,))
f.box(C, 0, W, top - .1, top + .06, -.05, .15, (4,))
for k in range(12):
    f.box("orange", X(228) + k * .52, X(228) + k * .52 + .3, bh - .07, bh, .1, .15, (4,))
h.counter(4.0, 7.2, "sash", "orange")
h.goods(2.6, 7.8, (1.5, 2.1), ("orange", "sash", "green"), 8)
h.lights(2.6, 7.8, 2.7, -1.0, 4, "sash")
h.stacks(21.8)
h.save()
