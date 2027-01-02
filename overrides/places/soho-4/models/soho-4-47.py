from block import *

B, R, G, IN = "brick", "brick:red", "sash:green", "stucco:in"
h = Block("47", BASE | {B: (0x6c473a, 0, .9), R: (0x8d4937, 0, .9), G: (0x24392c, 0, .6), IN: (0x8a8478, 0, .8),
                        "sash:dark": (0x3a3f3c, 0, .6), "sash:gold": (0xc6aa6c, .2, .5), "iron:shutter": (0x2c2e30, .3, .6)},
          [(132, 372, 722, 244)], H=10.3)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(532)
h.body(B, head, inner=IN)
cols = [(171, 224), (273, 323)]
top, low = h.wins(cols, 302, 383), h.wins(cols, 441, 525)
h.face(B, head, H, top + low)
h.glaze(top, B, 4, 4, wood="sash:dark")
h.glaze(low, B, 4, 4, wood="sash:dark")
for row, n in ((top, .18), (low, .34)):
    for w in row:
        x0, _, x1, y1 = w.bounds
        f.relief(R if row is low else B, s.Polygon([(x0 - .04, y1), (x1 + .04, y1), (x1 + .14, y1 + n), (x0 - .14, y1 + n)]), .008, .012, "all")
x0, y0, x1, _ = low[1].bounds
f.box("stone", x0 + .07, x1 - .07, y0 + .03, y0 + .45, -.14, .04, (0,))
for k in range(4):
    f.box("iron", x0 + .1, x1 - .1, y0 + .09 + k * .09, y0 + .12 + k * .09, .04, .05, (4,))
h.parapet(B, H, "slate")
# Set back roof storey, its railing and the pipe
h.prism("slate", h.slab(1.8, 8.5), H - .35, h.j["fronts"][0]["height"])
f.railing("iron", .1, W - .1, H + .05, H + 1.0, -.45, .35)
f.beam("iron", (W - .08, head), (W - .08, Y(270)), .08, .08, .07)
f.box("iron", W - .17, W - .01, Y(280), Y(266), 0, .13)
# Shop: a door and a closed shutter
door = s.box(X(142), .05, X(180), Y(605))
shut = s.box(X(184), .05, X(358), Y(606))
h.face(G, DEEP, head, [door, shut], .02)
f.box(G, 0, W, Y(575), Y(541), .02, .08, (4,))
f.cornice("sash:dark", 0, W, Y(541), head, .14, ends=False)
h.sign("RICE WINE SHOP", X(160), X(345), Y(570), Y(550), .095, "sash:gold", .12)
h.awning(G, .1, W - .06, Y(576), Y(590), .6, .24)
h.sign("JAPANESE FOOD", X(190), X(320), Y(590) - .22, Y(590) - .03, .61, "sash", .14)
h.door(door, G, "sash:dark", .45, -.35, False, G)
f.reveal(G, shut, -.14, 0)
f.relief("iron:shutter", shut, -.14, -.14, "none")
sx0, _, sx1, sy1 = shut.bounds
for k in range(1, int(sy1 / .16)):
    f.box("slate", sx0, sx1, k * .16, k * .16 + .02, -.14, -.125, (0, 1, 3, 4, 5))
for a in (132, 362):
    f.box(G, X(a), min(X(a + 10), W), 0, Y(541), .02, .11, (0, 4))
    f.box("sash:gold", X(a + 2), min(X(a + 8), W), Y(565), Y(545), .11, .13)
h.chimneys(B, H)
h.save()
