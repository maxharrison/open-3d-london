from util_h3 import *

B, G, N, R = "brick", "sash:green", "sash:navy", "red"
h = House("36", BASE | {B: (0x935440, 0, .9), "brick:dark": (0x6c3c30, 0, .9), G: (0x6f9455, 0, .7), N: (0x222c44, 0, .6),
                        R: (0x6e2a34, 0, .7), "wood": (0x6e4428, 0, .7), "lamp": (0xffc060, 0, .4)}, (80, 500, 848, 118, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(118), Y(590)
h.shell(B, head, H, floor="wood")
wins, curved = [], []
for y0, y1, ym in ((508, 604, 490), (338, 440, 318)):
    wins += [h.rect(128, 185, y0, y1), h.rect(352, 413, y0 - 14, y1 - 24) if False else h.rect(350, 413, y0 - 12, y1 - 12)]
    curved.append(arched(X(216), X(314), Y(y1 - 8), Y(ym), .28))
wins += [h.rect(124, 181, 192, 243), h.rect(346, 409, 162, 212)]
curved.append(arched(X(213), X(311), Y(230), Y(166), .28))
h.face(B, head, H, wins + curved)
for w in wins + curved:
    x0, y0, x1, y1 = w.bounds
    mid = w in curved
    h.win(w, B, 4 if mid else 2, 2, -.12, "stone")
    if mid:
        f.box("sash", (x0 + x1) / 2 - .05, (x0 + x1) / 2 + .05, y0, y1 - .03, -.12, -.07)
        u = np.linspace(0, 1, 7)
        pts = [(x0 + (x1 - x0) * q, y1 - .28 + .28 * np.sin(np.pi * q)) for q in u]
        for (a0, h0), (a1, h1) in zip(pts, pts[1:]):
            quad(f, "brick:dark", [(a0, h0, .014), (a1, h1, .014), (a1, h1 + .24, .014), (a0, h0 + .24, .014)])
    else:
        f.box("brick:dark", x0 - .08, x1 + .08, y1, y1 + .24, 0, .014, (0, 1, 2, 3, 4) if False else (4,))
    f.box("stone", (x0 + x1) / 2 - .08, (x0 + x1) / 2 + .08, y1 - .01, y1 + .33, 0, .05, (4,))
# Aprons of darker brick under the second floor.
for a, b in ((216, 314),):
    f.box("brick:dark", X(a), X(b), Y(482), Y(447), 0, .012, (4,))
# The great cornice with its blocks.
f.box("stone", 0, W, Y(278), Y(262), 0, .08)
f.box("brick:dark", 0, W, Y(262), Y(248), 0, .06)
f.row("stone", .05, W - .05, 1.0, .16, Y(248), Y(232), 0, .25)
f.box("stone", 0, W, Y(232), Y(221), 0, .42)
f.box("iron", 0, W, Y(221), Y(214), 0, .46)
# The curved top.
cap = arched(0, W, H - .3, H + .45, .6, 8)
f.relief(B, arched(X(185), X(340), H, H + .42, .38, 6), -.3, 0, "all")
for a, b, up in ((80, 190, 0), (335, 500, 0)):
    f.box("stone", X(a), min(W, X(b)), H, H + .14, -.35, .2)
f.relief("stone", arched(X(180), X(345), H + .1, H + .62, .45, 6).difference(arched(X(192), X(333), H - .2, H + .46, .42, 6)), -.35, .2, "all")
for a in (150, 380):
    f.box("stone", X(a) - .09, X(a) + .09, H - .5, H + .05, 0, .16)
# Shop: flats door, bow window and shop door in green.
flat = s.box(X(108), .05, X(166), 3.0)
win = s.box(X(190), .6, X(372), 2.95)
door = s.box(X(416), .05, X(458), 3.05)
h.face(G, DEEP, head, [flat, win, door])
h.door(flat, G, G, .55, -.25, False, G)
h.door(door, G, G, .55, -.35, True, G)
f.reveal(G, win, -.16, 0)
bow(f, G, X(190), X(372), .6, 2.95, .14, -.15, .35, 3, 3)
for a, b in ((86, 106), (168, 188), (385, 412), (468, 490)):
    f.box(G, X(a), X(b), 0, 3.35, 0, .08)
    f.box(G, X(a) - .02, X(b) + .02, 2.85, 3.35, .08, .17)
f.box(R, X(188), X(385), 3.02, 3.38, 0, .04)
f.box(G, 0, W, 3.4, 3.55, 0, .2)
f.box(N, 0, W, 3.55, head - .12, 0, .11)
f.box(G, 0, W, head - .12, head + .03, 0, .2)
h.sign("THAMES MMXX.", X(190), X(385), 3.65, head - .2, .125, "sash", .15)
h.goods(1.6, 4.6, (1.5,), ("wood", "sash", "red"), 4)
h.table((X(190) + X(372)) / 2, -.9)
h.lights(1.4, 4.6, 2.5, -.8, 1)
h.save()
