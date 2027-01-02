from q_h2 import *

B, C = "brick", "stone"
h = Block("19", BASE | {B: (0xa2946f, 0, .9), C: (0xc4bca6, 0, .85), "brick:dark": (0x63503a, 0, .9), "sash:navy": (0x17222b, 0, .45),
                        "sash:green": (0x3f5c30, 0, .9), "sash:red": (0xa83c30, 0, .7), "stucco:in": (0xece0c4, 0, .9),
                        "wood": (0x9a7048, 0, .7), "lamp": (0xffd080, 0, .4)},
          [(135, 648, 900, 140)])
K, N, G, R, IN_ = "brick:dark", "sash:navy", "sash:green", "sash:red", "stucco:in"
H = h.H
head_ = 3.9
h.body(B, head_, inner=IN_, floor="wood")
f, X, Y, W = h.f, h.X, h.Y, h.W
cols = [(188, 225), (282, 323), (390, 437), (475, 524), (563, 611)]
rows = [(253, 320), (398, 484), (550, 628)]


def arch(a, b, y0, y1):
    return f.opening((X(a) + X(b)) / 2, (X(b) - X(a)) / 2, Y(y1), Y(y0), True, 4)


ws = [arch(a, b, y0, y1) for y0, y1 in rows for a, b in cols]
h.face(B, head_, H, [])
for w in ws:
    win(h, w, B, 1, 2, d=.005, sill=C)
    x0, _, x1, y1 = w.bounds
    r = (x1 - x0) / 2
    t = np.linspace(0, np.pi, 4)
    ring = [((x0 + x1) / 2 + (r + .18) * np.cos(a), y1 - r + (r + .18) * np.sin(a)) for a in t]
    inner = [((x0 + x1) / 2 + r * np.cos(a), y1 - r + r * np.sin(a)) for a in t[::-1]]
    f.relief(K, s.Polygon(ring + inner), .03, .03, "none")
for a, b in cols:
    f.relief(C, s.Point((X(a) + X(b)) / 2, Y(348)).buffer(.18, quad_segs=2), .03, .03, "none")
f.cornice(K, 0, W, Y(520), Y(488), .14, ends=False)
for k in range(20):
    quad(f, C, (k + .25) * W / 20, (k + .65) * W / 20, Y(532), Y(520), .02)
f.box(K, 0, W, Y(330), Y(322), 0, .05, (4,))
for k in range(22):
    quad(f, C, (k + .25) * W / 22, (k + .65) * W / 22, Y(215), Y(190), .03)
f.cornice(C, 0, W, Y(190), Y(150), .15, ends=False)
h.parapet(B, H)
for a, b, top in ((193, 300, 95), (420, 560, 30)):
    f.box(B, X(a), X(b), H, Y(top), -.8, -.1, (0,))
    f.box(C, X(a) - .08, X(b) + .08, Y(top), Y(top) + .18, -.85, -.02)
pipe(h, 358, H - .5, head_)

# shop
g = lambda a, b, y0, y1=692: s.box(X(a), y0, X(b), Y(y1))
d1 = g(158, 210, .02, 748)
d2 = g(252, 335, .02, 722)
w1 = g(385, 532, .35, 718)
w2 = g(555, 628, .35, 718)
h.face(N, DEEP, head_, [d1, d2, w1, w2], .02)
door(h, 158, 210, 722, N, N, light=.5)
shop(h, d2, N, N, 2, True)
shop(h, w1, N, N, 2, True)
shop(h, w2, N, N, 1, True)
for a, b in ((135, 152), (218, 245), (340, 377), (535, 552), (632, 648)):
    f.box(N, X(a), min(X(b), W), 0, Y(695), .02, .11, (0, 4))
bx = board(h, N, 135, 648, 668, 712)
words(h, "PAUL SMITH", (X(390), X(620), bx[2], bx[3]), "sash", .28, 0)
f.cornice(N, 0, W, Y(668), Y(652), .14, ends=False)
for k in range(11):
    f.bump(G, .45 + k * (W - .9) / 10, Y(647) + .05 * (k % 3), .46, 0, .14 + .02 * (k % 2), 4)
h.goods(X(390), X(525), (.8, 1.5), ("sash:red", "sash", "wood"), 5)
h.goods(X(558), X(625), (.8, 1.3), ("sash:red", "sash", "wood"), 3)
for px, col in ((437, "stone"), (590, "sash:red")):
    c = X(px)
    f.lathe("iron", c, -.8, [(.04, .04), (.03, .9)], 4)
    f.lathe(col, c, -.8, [(.14, .9), (.22, 1.45), (.07, 1.55)], 6)
    f.bump("wood", c, 1.7, .11, -.8, .08, 5)
h.lights(X(388), X(628), 2.9, -.9, 4)
h.save()
