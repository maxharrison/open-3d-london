from shared_h5 import *
MATS = {"brick": (0x93584a, 0, .9), "stone": (0xcfc4ae, 0, .8), "in": (0xe4d8c4, 0, .9), "wood:black": (0x24211f, 0, .6)}


def house(h, rows, cols, gx, gable_top, ped, shop_y, pil):
    """One half of the pink house of 1897. gx is the middle of the gable in pixels."""
    f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
    B, C = "brick", "stone"
    sh = Y(shop_y)
    wins = [R(h, a, b, y0, y1) for y0, y1 in rows for a, b in cols]
    h.face(B, sh, H, wins)
    for w in wins:
        h.win(w, B, 2, 2, -.14, C, "wood:black")
        x0, y0, x1, y1 = w.bounds
        f.relief(C, s.box(x0 - .1, y1, x1 + .1, y1 + .24), .02, .02, "none")
    # Cornices between the floors and stripes beside the first floor.
    for a, b, out in ((rows[0][1], rows[1][0], .14), (rows[1][1], rows[2][0], .12)):
        y = Y((a + b) / 2)
        f.box(C, 0, W, y, y + .18, 0, out, (4,))
    y0, y1 = Y(rows[2][1]), Y(rows[2][0])
    edges = [0, *[v for a, b in cols for v in (X(a) - .02, X(b) + .02)], W]
    for a, b in zip(edges[::2], edges[1::2]):
        for k in range(3):
            lo = y0 + (y1 - y0) * (k + .3) / 3
            f.box(C, a, b, lo, lo + .18, 0, .02, (4,))
    # Brick piers at both ends.
    for a, b in ((0, .16), (W - .16, W)):
        f.box(B, a, b, Y(rows[1][1]), H, 0, .06, (4,))
    f.box(C, 0, W, H - .18, H, 0, .09, (4,))
    h.parapet(B, H, C)
    # The small curved gable.
    c, top = X(gx), H + (gable_top)
    f.box(B, c - .75, c + .75, H, H + .45, -.4, .03)
    f.box(C, c - .9, c + .9, H + .45, H + .55, -.45, .12)
    f.gable(C, c - .6, c + .6, H + .55, .55, -.4, .05, True)
    f.bump(C, c, H + 1.05, .22, .05, .1, 8)
    for q in (-.7, .7):
        f.box(C, c + q - .1, c + q + .1, H + .55, H + .8, -.3, .06)
    # The curved pediment with the date panel over the first floor.
    p = X(ped[0])
    f.pediment(C, p - .9, p + .9, Y(ped[1]), .55, 0, .1, True)
    f.bump(C, p, Y(ped[1]) + .22, .17, .06, .09, 8)
    # Roof rail.
    for a in np.linspace(.1, W - .1, 3):
        f.box("iron", a - .02, a + .02, H, H + 1.15, -.5, -.46, (0,))
    f.box("iron", .1, W - .1, H + 1.12, H + 1.16, -.5, -.46)


def capitals(h, pil, top):
    f = h.f
    for a, b in pil:
        x0, x1 = max(h.X(a), 0), min(h.X(b), h.W)
        pier(h, "stone", x0, x1, top)
        f.box("stone", x0, x1, top, top + .42, 0, .11)
        f.bump("stone", (x0 + x1) / 2, top + .5, .2, .03, .12, 8)
