from h6_h6 import *
B, A, D = "brick", "brick:arch", "sash:dark"
h = start("131", {B: (0x55422f, 0, .9), A: (0xa08850, 0, .9), D: (0x161514, 0, .5), "sash:red": (0x8a3030, 0, .6),
                  "sash:green": (0x3f8a50, 0, .6), "sash:gold": (0xc89a40, 0, .6)}, (136, 440, 745, 150), 12.1)
H = h.H
head = body(h, B, 565)
f, X, Y, W = h.f, h.X, h.Y, h.W
ws = []
ws += windows(h, B, [(155, 197), (253, 294), (354, 395)], [(225, 275)], 3, 2, "stone", A)
ws += windows(h, B, [(159, 202), (257, 298), (358, 398)], [(335, 409), (470, 553)], 3, 4, "stone", A, .3)
h.face(B, head, H, ws)
h.parapet(B, H)
bays = [f.opening((X(a) + X(b)) / 2, (X(b) - X(a)) / 2, y0, Y(595), True, 8) for a, b, y0 in ((148, 242, .45), (251, 295, .05), (304, 404, .45))]
h.face(D, DEEP, head, bays)
for k, a in enumerate(bays):
    x0, y0, x1, y1 = a.bounds
    c, t = (x0 + x1) / 2, Y(625)
    if k == 1:
        h.door(s.box(x0, .05, x1, t), D, D, 0, -.25, True, D)
        top = a.difference(s.box(0, 0, W, t))
        f.reveal(D, top, -.2, 0); f.relief("glass", top, -.2, -.2, "none")
    else:
        h.win(a, D, 4, 1, -.14, None, D, False, "clear")
        f.box(D, x0, x1, t - .06, t + .06, -.15, -.07)
        for j in range(3):
            f.box("sash", c - .75 + j * .55, c - .35 + j * .55, t - .04, t + .03, -.08, -.06, (4,))
    r = y1 - t
    for q in (-.9, -.45, 0, .45, .9):
        line(f, "sash", (c, t + .05), (c + (x1 - x0) / 2 * np.sin(q), t + np.cos(q) * r * .92), .025, -.12)
board(h, 137, 441, 562, 588, D, "BASIC MART", "sash", .02, (205, 348), .12)
for a in (190, 365):
    h.lamp(a, 556)
board(h, 405, 442, 578, 615, D)
store(h, 150, 240, ("sash:red", "sash:green", "sash:gold", "sash"), 7)
store(h, 306, 402, ("sash:gold", "sash:red", "sash", "sash:green"), 7)
h.counter(X(160), X(220))
h.chimneys(B, H)
h.save()
