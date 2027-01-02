from block import *

B, R, D, G = "brick", "brick:dark", "sash:dark", "stone:dark"
h = Block("53", BASE | {B: (0x96513a, 0, .9), R: (0x6e3829, 0, .9), D: (0x18191b, 0, .6), G: (0x584844, 0, .85),
                        "sash:grey": (0x8e8c86, 0, .6), "in": (0xd8d0c0, 0, .8), "red": (0xb02c28, 0, .6), "wood": (0x8a5a34, 0, .7), "lamp": (0xffd8a0, 0, .4)}, [(75, 405, 1048, 150)])
f, X, W, H = h.f, h.X, h.W, h.H
head = 3.4
h.body(B, head)
def w(c, a, b, arch):
    if not arch:
        return s.box(c - .55, a, c + .55, b)
    return s.Polygon([(c - .55, a), (c + .55, a), (c + .55, b - .18), (c + .25, b), (c - .25, b), (c - .55, b - .18)])
rows = [(4.95, 7.0, True), (8.5, 10.45, True), (11.8, 13.6, False), (15.15, 16.9, False)]
cs = (W * .26, W * .71)
ups = [w(c, *r) for r in rows for c in cs]
h.face(B, head, H, ups)
for k, o in enumerate(ups):
    h.win(o, B, 2, 2, -.16, G)
    x0, y0, x1, y1 = o.bounds
    if k < 4:
        f.relief(R, o.buffer(.16, join_style="mitre").difference(o).intersection(s.box(0, y1 - .3, W, y1 + 1)), 0, .03)
        f.box(R, (x0 + x1) / 2 - .09, (x0 + x1) / 2 + .09, y1, y1 + .42, .03, .06)
f.cornice(R, 0, W, 14.25, 14.75, .22, ends=False)
for y in (7.9, 11.35):
    f.box(R, 0, W, y, y + .08, 0, .02, (4,))
f.cornice(G, 0, W, 17.75, 18.35, .28, ends=False)
h.parapet(B, H, G)
f.box(D, W * .88, W * .88 + .1, 4.4, 17.7, 0, .11)
# The rusticated pier with the finial at the right end, shared with number 52.
for k in range(27):
    y = 4.45 + k * .5
    if y < 14.0:
        f.box(R, W - .42, W, y, y + .4, 0, .09, (3, 4))
f.box(B, W - .38, W, 14.75, 18.6, 0, .08, (4,))
f.box(G, W - .36, W - .04, 18.6, 19.5, -.4, .05)
shop = s.box(X(80), .4, X(122), 2.75)
door = s.box(X(135), .04, X(228), 2.75)
win = s.box(X(236), .55, X(288), 2.75)
flat = s.box(X(306), .04, X(358), 2.35)
h.face(D, DEEP, head, [shop, door, win, flat])
h.shopwin(shop, D, 1, "sash:grey")
h.shopwin(win, D, 1, "sash:grey")
h.door(door, D, D, .35, -.45, True, "sash:grey")
h.door(flat, D, D, 0, -.18, False, D)
f.box("sash:grey", X(68), X(286), 3.05, 4.15, .02, .13)
f.box(D, X(65), X(405), 4.15, 4.4, 0, .14)
h.sign("MACHINE-A", X(112), X(235), 3.45, 3.78, .14, "sash", .13)
for a in (X(372), X(68)):
    f.box(D, a, a + .35, 0, 4.15, 0, .09)
x = (win.bounds[0] + win.bounds[2]) / 2
f.box("red", x - .22, x + .22, 1.4, 2.25, -.7, -.65)
h.goods(.5, W - 1.5, (1.5,), ("sash", "red", D, "sash:grey"), 7)
h.lights(.5, W - 1.5, 2.9, -1.0, 3)
h.chimneys(B, H)
h.save()
