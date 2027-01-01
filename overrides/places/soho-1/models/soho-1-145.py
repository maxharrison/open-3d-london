from more_r3 import *

B, C, G, D = "brick", "stucco:cream", "stucco:grey", "sash:slate"
K.keep = ("gold", "lamp", "brick:dark")
h = K("145", BASE | {"brick:dark": (0x6a3326, 0, .9), B: (0x8a4634, 0, .9), C: (0xd9ceb2, 0, .8), G: (0xb9bec2, 0, .8), D: (0x33383c, 0, .5), "wood": (0x84502e, 0, .7), "gold": (0xe0a032, 0, .5),
                     "lamp": (0xffd088, 0, .4)}, [(140, 922, 800, 145)], 13.4)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head, top = Y(655), Y(600)
h.body(B, head, floor="wood")
A = lambda a, b, p, q: h.arch(X(a), X(b), Y(q), Y(p), None, 8)
strips = [A(203, 285, 160, 585), A(760, 848, 160, 585)]
rows = ((478, 562), (341, 426), (207, 289))
slits = [h.rect(a, b, p, q) for a, b in ((324, 388), (632, 705)) for p, q in ((493, 517), (357, 380), (221, 246))]
mids = [A(464, 566, p, q) for p, q in ((548, 592), (418, 490), (287, 355))]
mids[0] = s.Polygon([(X(466), Y(595)), *ell(X(515), X(566) - X(515), Y(595), Y(545) - Y(595), 8), (X(566), Y(595))]).buffer(0)
h.face(B, top, H, strips + slits + mids)
for w in slits:
    h.win(w, B, 2, 1, -.12, None, D)
for w in mids:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 1, 1, -.25, None, D)
    c = (x0 + x1) / 2
    p = s.box(c - .46, y0 + .05, c + .46, y0 + (y1 - y0) * .8)
    f.relief(D, p.difference(p.buffer(-.08, join_style="mitre")), -.25, -.18, "none")
    half = (x1 - x0) / 2
    h.ring("brick:dark", c, half, y1 - min(half, y1 - y0), min(half, y1 - y0), .28, .06, 10)
    f.box("slate", x0 - .05, x1 + .05, y0 - .06, y0, -.05, .05, (4,))
# Two tall shallow niches with a round head, each with three windows.
front = h.f
back = Front(h.m, *inset(front.a, front.b, h.mid, .2), inside=h.mid)
for strip, (a, b) in zip(strips, ((220, 268), (776, 834))):
    x0, _, x1, y1 = strip.bounds
    front.reveal("brick:dark", strip, -.2, 0)
    h.ring("brick:dark", (x0 + x1) / 2, (x1 - x0) / 2, y1 - (x1 - x0) / 2, (x1 - x0) / 2, .2, .05, 8)
    h.f = back
    wins = [h.rect(a, b, p, q) for p, q in rows]
    back.relief(B, strip.difference(s.union_all(wins)), 0, 0, "none")
    for w in wins:
        h.win(w, B, 1, 2, -.12, "slate", D)
    h.f = front
# Shallow piers, the raised middle and small dark vents.
for a, b in ((400, 432), (585, 612)):
    f.box(B, X(a), X(b), top, H, 0, .05, (0, 4))
f.box(B, X(432), X(570), H - .1, H + .5, -.5, .0)
f.box("slate", X(430), X(572), H + .5, H + .56, -.55, .04)
h.parapet(B, H, "slate")
for p in (190, 302, 415, 605, 735, 872):
    for y in (250, 380, 520):
        h.flat("slate", [s.box(X(p) - .11, Y(y) - .06, X(p) + .11, Y(y) + .06)], .055)
for p in (265, 362):
    f.dormer(C, X(p), .5, H - .3, H + .65, -2.2, -.9, "slate", "flat", cols=1, rows=1)
h.chimneys(B, H)
# Three ground floors: a cream shop, the entrance of number 47 and a grey shop.
l, r = X(456), X(581)
w1, d1 = h.rect(195, 393, 670, 776), h.rect(415, 453, 677, 797)
gate = h.rect(468, 572, 652, 797)
d2, w2, d3 = h.rect(588, 629, 662, 797), h.rect(648, 765, 655, 774), h.rect(785, 842, 655, 797)
h.face(C, DEEP, top, [w1, d1], 0, 0, l)
h.face(D, DEEP, top, [gate], 0, l, r)
h.face(G, DEEP, top, [d2, w2, d3], 0, r, X(880))
h.face(B, DEEP, top, [], 0, X(880), W)
h.shopwin(w1, C, 2, C)
h.shopwin(w2, G, 2, G)
h.door(d1, C, "wood", .35, -.2, True, "wood")
h.door(d2, G, G, .45, -.2, True, G)
h.door(d3, G, D, .45, -.2, True, D)
x0, y0, x1, y1 = gate.bounds
f.reveal(D, gate, -.35, 0)
for a, b in ((x0, (x0 + x1) / 2), ((x0 + x1) / 2, x1)):
    f.relief("iron", s.box(a, y0, b, y1), -.35, -.35, "none")
    for k in range(1, 5):
        q = a + k * (b - a) / 5
        h.flat(D, [s.box(q - .03, .2, q + .03, y1 - .5)], -.33)
f.box(D, x0, x1, y1 - .5, y1 - .42, -.35, -.25, (4,))
f.box(C, 0, l, head - .1, top, 0, .1, (4,))
f.box(G, r, W, head + .05, top + .08, 0, .14, (4,))
f.box(D, X(437), X(580), head - .05, top + .08, 0, .26)
h.sign("47", X(535), X(562), Y(631), Y(612), .26, G, .17)
h.sign("PUFFY", X(372), X(434), Y(648), Y(615), .1, "wood", .24)
h.sign("JUNK", X(790), X(855), Y(641), Y(612), .14, "wood", .2)
f.box("gold", X(142), X(160), Y(655), Y(628), .1, .26)
f.box("gold", X(896), X(914), Y(630), Y(600), .14, .26)
for k in range(5):
    h.flat("slate", [s.box(X(862), .5 + k * .45, X(877), .75 + k * .45)], .02)
h.cafe(1.9, -.9)
h.counter(3.0, 5.0, "wood", C)
h.goods(1.2, 5.6, (1.5, 2.0), ("wood", "gold", "sash"), 8)
h.counter(10.6, 12.6, "stone", "wood")
h.goods(9.8, 14.2, (1.5, 2.0), ("gold", "sash", "wood"), 7)
h.lights(.8, 6, 2.6, -1.0, 4)
h.lights(9.5, 14.4, 2.6, -1.0, 4)
h.save()
