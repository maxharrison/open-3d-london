from block import *
import cheap_h3 as cheap
B, G, IN = "brick", "stucco", "stucco:in"
H = 12.7
h = Block("55", BASE | {B: (0x584a3a, 0, .9), "brick:dark": (0x453a2e, 0, .9), G: (0x2c4844, 0, .7), IN: (0x8a5a38, 0, .8), "red": (0x5e1f1e, 0, .6),
                        "gold": (0xd8b868, .3, .4), "green": (0x3c6030, 0, .9), "stucco:pink": (0xc0506a, 0, .8), "wood": (0x5a3820, 0, .7),
                        "sash:blue": (0x2c4466, 0, .6), "lamp": (0xffc060, 0, .4)}, [(190, 748, 735, 200), (118, 428, 750, 160)], H)
head = 3.4
h.keep = ("green", "gold", "red")
h.body(B, head, inner=IN, floor="wood")

def board(f, x0, x1, n):
    f.box("red", x0, x1, 3.35, 3.95, 0, .1)
    f.box(G, x0, x1, 3.95, 4.05, 0, .14)
    for k in range(3):
        c = x0 + (k + .5) * (x1 - x0) / 3
        f.box("sash", c - .08, c + .08, 3.9, 4.02, .1, .15, (0, 1, 3, 4, 5))

def vert(word, c, top, bg, ink):
    f = h.f
    f.box(bg, c - .24, c + .24, top - len(word) * .36 - .1, top + .08, 0, .09)
    for i, ch in enumerate(word):
        h.sign(ch, c - .16, c + .16, top - i * .36 - .29, top - i * .36 - .03, .09, ink, .16)

# Dean Street
f, X, Y, W = h.use(0).f, h.X, h.Y, h.W
top = h.wins([(262, 308), (367, 418), (499, 550), (619, 668)], 272, 352)
mid = h.wins([(266, 312), (370, 420), (499, 550), (618, 665)], 425, 500)
arch = lambda a, b: f.opening((X(a) + X(b)) / 2, (X(b) - X(a)) / 2, .85, 2.95, True, 5)
sq = lambda a, b: s.box(X(a), .85, X(b), 2.9)
door = s.box(X(258), .05, X(298), 2.9)
shop = [sq(318, 352), arch(356, 414), sq(418, 446), sq(476, 534), sq(570, 598), arch(603, 669), sq(673, 706)]
h.face(B, 3.4, H, top + mid)
h.face(G, DEEP, 3.4, shop + [door], .02)
for w in top + mid:
    h.win(w, B, 1, 2, -.15, None)
    f.box("stone", w.bounds[0] - .08, w.bounds[2] + .08, w.bounds[1] - .1, w.bounds[1], 0, .09, (0, 3, 4, 5))
    x0, y0, x1, y1 = w.bounds
    if x0 > X(600):
        f.box("stone", x0 - .1, x1 + .1, y1, y1 + .24, 0, .02, (1, 3, 4, 5))
for w in shop:
    h.shopwin(w, G, 1, G)
h.door(door, G, G, .5, -.3, False, G)
for a in (195, 232, 452, 545, 727):
    f.box(G, X(a), X(a + 20), 0, 3.35, .02, .09, (0, 1, 4))
for a, b in ((318, 446), (570, 706)):
    f.box(G, X(a), X(b), .2, .7, .02, .05, (0, 3, 4, 5))
board(f, .05, W - .05, 3)
h.sign("THE NELLIE DEAN OF SOHO", 1.6, W - 1.6, 3.48, 3.82, .1, "gold", .15)
None and h.sign("NO 89", W - 1.3, W - .25, 3.55, 3.77, .1, "gold", .15)
for k in range(7):
    x = .3 + k * (W - .6) / 6
    f.box("green", x - .44, x + .44, 4.05, 4.4 + .12 * (k % 2), .02, .13, (0, 3, 4, 5))
    if k % 3:
        f.relief("stucco:pink", s.Point(x + .1, 4.38).buffer(.1, quad_segs=1), .145, .145, "none")
vert("WINES", X(732), 7.9, "sash:blue", "gold")
# The hanging sign, above 6 m, read from both sides.
for sgn in (1, -1):
    c = X(478)
    q = lambda t, d: tuple(f.a + f.along * t + f.out * d)
    a, b = q(c, .08), q(c, 1.08)
    g = Front(h.m, a, b, inside=q(c - sgn, .5))
    if g.flip:
        g = Front(h.m, b, a, inside=q(c - sgn, .5))
    g.box("red", 0, 1.0, 6.1, 7.1, 0, .03, (4,))
    for word, y in (("NELLIE DEAN", 6.6),):
        h.f, old = g, h.f; h.sign(word, .08, .92, y - .11, y + .11, .025, "gold", .16); h.f = old
f.box("iron", X(478) - .03, X(478) + .03, 7.15, 7.22, 0, 1.1)
# Carlisle Street: blind windows
f, X, Y, W = h.use(1).f, h.X, h.Y, h.W
blind = h.wins([(154, 201), (249, 298), (344, 392)], 232, 322) + h.wins([(158, 206), (253, 302), (350, 399)], 394, 508)
shop = [s.box(X(192), .85, X(290), 2.9), s.box(X(306), .85, X(402), 2.9)]
door = s.box(X(128), .05, X(166), 2.9)
h.face(B, 3.4, H, blind)
h.face(G, DEEP, 3.4, shop + [door], .02)
for w in blind:
    f.relief("brick:dark", w, .008, .008, "none")
    x0, y0, x1, y1 = w.bounds
    f.box("stone", x0 - .1, x1 + .1, y0 - .13, y0, 0, .08, (0, 3, 4, 5))
for w in shop:
    h.shopwin(w, G, 3, G)
h.door(door, G, G, .5, -.3, True, G)
for a in (118, 170, 292, 408):
    f.box(G, X(a), X(a + 14), 0, 3.35, .02, .09, (0, 1, 4))
board(f, .05, W - .05, 3)
h.sign("NELLIE DEAN OF SOHO", .45, W - .35, 3.5, 3.8, .1, "gold", .15)
vert("BEERS", X(139), 7.7, "sash:blue", "gold")
f.box("sash", X(208), X(255), Y(490), Y(466), 0, .04)
None and h.sign("CARLISLE ST", X(210), X(253), Y(486), Y(470), .04, "iron", .15)
f.box("iron", X(385), X(394), 4.2, H - .6, .02, .1)
for i in (0, 1):
    f = h.use(i).f
    f.box("sash", 0, h.W, H - .45, H, 0, .12, (3, 4, 5))
    h.parapet(B, H)
    for x0, x1 in ((1.0, h.W / 2 - .5), (h.W / 2 + .5, h.W - 1.0)):
        pass
h.use(0); f = h.f; f.box("wood", 2.5, 8.5, .04, 1.05, -1.9, -1.4, (0,)); None
h.lights(1.5, 9.5, 2.5, -.8, 4)
h.use(1); h.lights(1.0, 4.3, 2.5, -.8, 2)
h.use(0)
f = h.use(0).f; f.box(B, 0, .45, H - .35, 14.9, -3.5, -1.5, (0,))
h.save()
