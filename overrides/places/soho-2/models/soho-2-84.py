from block import *

B, D, G, IN = "brick", "sash:dark", "sash:green", "stucco:in"
h = Block("84", BASE | {B: (0xa89478, 0, .9), D: (0x322e2d, 0, .6), G: (0x1f4433, 0, .8), IN: (0x8a5c3c, 0, .8),
                        "wood": (0x6e4428, 0, .7), "red": (0xd8582c, 0, .6), "lamp": (0xffc060, 0, .4)},
          [(80, 820, 1035, 190), (75, 1045, 1100, -343)])
H = h.H
head = 3.7
h.body(B, head, inner=IN, floor="wood")
rows = ((4.5, 7.1), (7.8, 10.4), (11.15, 13.85), (14.55, 17.35))
for i in (0, 1):
    h.use(i)
    f, X, W = h.f, h.X, h.W
    cols = ((143, 240), (312, 411), (483, 588), (661, 771)) if i == 0 else ((125, 305), (418, 727), (855, 1030))
    wins = [s.box(X(a), lo, X(b), hi) for lo, hi in rows for a, b in cols]
    h.face(B, head, H, wins)
    for w in wins:
        x0, y0, x1, y1 = w.bounds
        f.reveal(D, w, -.3, 0)
        f.relief("glass", w, -.3, -.3, "none")
        n = 2 if x1 - x0 < 2 else 3
        for k in range(1, n):
            c = x0 + k * (x1 - x0) / n
            f.relief(D, s.box(c - .035, y0, c + .035, y1 - .5), -.28, -.28, "none")
        for a, b, c, d in ((x0 - .07, x0, y0, y1), (x1, x1 + .07, y0, y1)) if i == 0 else ():
            f.relief("stone", s.box(a, c, b, d), .006, .006, "none")
        f.relief("iron", s.box(x0, y0 + 1.05, x1, y0 + 1.12), .02, .02, "none")
        m = max(3, int((x1 - x0) / .8))
        for k in range(1, m):
            c = x0 + k * (x1 - x0) / m
            f.relief("iron", s.box(c - .015, y0, c + .015, y0 + 1.05), .02, .02, "none")
    h.parapet(B, H)
    if i == 0:
        shops = [s.box(X(150), .05, X(232), 2.7), s.box(X(300), .45, X(775), 2.9)]
        h.face(D, DEEP, head, shops, .02)
        h.door(shops[0], D, "wood", .45, -.2, True, D)
        h.shopwin(shops[1], D, 4, D)
        for a, b, mid in ((65, 248, 123), (290, 790, 532)):
            h.awning(G, X(a), X(b), 3.65, 3.1, .85, .55)
            if mid > 500:
                h.sign("GRASSO", X(mid - 65), X(mid + 65), 2.62, 3.02, .852, "red", .22)
        pass
    else:
        shops = [s.box(X(215), .05, X(318), 2.7), s.box(X(388), .6, X(600), 2.7), s.box(X(750), .6, X(850), 2.7)]
        h.face(D, DEEP, head, shops, .02)
        h.door(shops[0], D, D, .45, -.25, True, "iron")
        for w in shops[1:]:
            h.shopwin(w, D, 3, "iron")
        f.box(D, 0, W, head - .2, head + .35, 0, .12)
        for a in (120, 338, 700):
            f.box("iron", X(a) - .22, X(a) + .22, 0, head - .2, .02, .12, (0, 1, 4))
h.save()
