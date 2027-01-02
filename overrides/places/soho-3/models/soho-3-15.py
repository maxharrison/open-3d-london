from q_h2 import *

B, C = "brick", "stone"
h = Block("15", BASE | {B: (0x9a4a35, 0, .9), C: (0xbdb39e, 0, .85), "brick:sill": (0x7c4134, 0, .9), "sash:black": (0x18191b, 0, .45),
                        "sash:gold": (0xc8a868, .2, .5), "wood": (0x5a3a24, 0, .7), "stucco:in": (0x8a6448, 0, .9),
                        "lamp": (0xffc060, 0, .4)},
          [(145, 1220, 950, 115), (55, 570, 945, 85)])
K, G, S, IN_ = "sash:black", "sash:gold", "brick:sill", "stucco:in"
H = h.H
head_ = 4.35
h.body(B, head_, inner=IN_, floor="wood")
for i in (0, 1):
    h.use(i)
    f, X, Y, W = h.f, h.X, h.Y, h.W
    if i == 0:
        cols = [(212, 275), (365, 416), (502, 573), (648, 700), (768, 845), (936, 988), (1092, 1165)]
        rows = [(245, 320), (408, 498), (588, 686)]
        dormers = (230, 540, 812, 1135)
    else:
        cols, rows = [(86, 164), (236, 327), (405, 492)], [(200, 288), (368, 478), (566, 678)]
        dormers = (125, 460)
    ws = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in cols]
    h.face(B, head_, H, [])
    for w in ws:
        win(h, w, B, 2, 2, d=.005, sill=None)
    for k, (y0, y1) in enumerate(rows):
        lo, hi = Y(y1), Y(y0)
        f.box(S, 0, W, lo - .14, lo, 0, .09, (0, 3, 4, 5))
        if k:
            quad(f, C, 0, W, hi + .03, hi + .34, .04)
            for a, b in cols:
                c = (X(a) + X(b)) / 2
                f.box(C, c - .11, c + .11, hi, hi + .6, 0, .09, (0, 1, 4))
    f.box(C, 0, W, H - 1.5, H - 1.05, 0, .04, (4,))
    f.cornice(C, 0, W, H - .7, H, .15, ends=False)
    for k in range(int(W / .9)):
        quad(f, C, k * .9 + .3, k * .9 + .55, H - .95, H - .7, .04)
    h.parapet(B, H)
    for d in dormers:
        dormer(h, X(d), .75, H, H + 1.4, B, C)

    # the bar
    if i == 0:
        panes = [(205, 320), (350, 470), (500, 600), (625, 735), (760, 880), (920, 1010)]
    else:
        panes = [(145, 200), (210, 300), (320, 372), (395, 478)]
    holes = [s.box(X(a), .65, X(b), 2.95) for a, b in panes]
    if i:
        holes.append(s.box(X(80), .02, X(132), 3.0))
    h.face(K, DEEP, head_, holes, .02)
    for w in holes[:len(panes)]:
        shop(h, w, K, K, 2, False)
    if i:
        door(h, 80, 132, h.y0 - 3.0 / h.ky, K, K, light=.45)
    for a, b in panes:
        f.box(K, X(a) - .28, X(a) - .08, 0, 3.15, .02, .11, (0, 4))
    f.box(K, 0, W, 3.15, 4.1, 0, .12, (4,))
    f.cornice(K, 0, W, 4.1, head_, .15, ends=False)
    f.box(C, 0, W, head_, head_ + .35, 0, .05, (4,))
    if i:
        words(h, "RUPERT ST", (X(95), X(260), 3.3, 3.95), G, .34, 0, .122)
    h.lights(1, W - 1, 2.8, -.9, 4)
h.use(0)
pipe(h, 607, H - .6, head_)
h.counter(3, 9, "wood", K)
h.goods(3, 9, (1.6,), ("sash:gold", "sash"), 7)
for c in (11.5, 15):
    h.cafe(c, -.9)
h.use(1)
pipe(h, 358, H - .6, head_)
h.save()
