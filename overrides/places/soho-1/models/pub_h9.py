from u_h9 import *


def pub(key, view, cols, rows, word, wx, lamps, lamp, pipe, fins, doors, wins):
    h = make(key, {"brick": (0x8a422c, 0, .9), "sash:dark": (0x1c1a18, 0, .5), "gold": (0xc8a460, .3, .4), "green": (0x3c5c30, 0, .7),
                   "stucco": (0xd0ccc0, 0, .8)}, view, 11.7)
    f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
    B, D = "brick", "sash:dark"
    head = Y(555)
    h.body(B, head, inner=IN, floor="wood", cap=-.2)
    ws = [w for a, b in rows for w in h.wins(cols, a, b)]
    h.face(B, head, H, ws)
    sashes(h, B, ws, 4, 4, "stone")
    for w in ws:
        x0, y0, x1, y1 = w.bounds
        f.box(B, x0 - .08, x1 + .08, y1 + .02, y1 + .24, 0, .03, (4,))
    h.parapet(B, H)
    # attic storey behind a rail
    top = h.j["fronts"][0]["height"]
    h.prism("slate", h.slab(1.1, 5.5), H - .35, top)
    for k in range(4):
        a = W * .24 + k * W * .13
        f.box("sash", a, a + W * .12, H + .25, H + 1.15, -1.1, -1.07)
        f.box("glass", a + .07, a + W * .12 - .07, H + .32, H + 1.08, -1.07, -1.06)
    f.box("sash", W * .22, W * .79, H + 1.15, H + 1.3, -1.15, -.95)
    f.box("iron", 0, W, H + .9, H + .95, -.28, -.24)
    for k in range(9):
        a = .3 + k * (W - .6) / 8
        f.box("iron", a - .015, a + .015, H, H + .9, -.275, -.245, (0, 1))
    for side in fins:
        a = 0 if side == "left" else W - .42
        f.box(B, a, a + .42, H, H + 2.0, -2.2, -.1)
        f.box(B, a + .05, a + .37, H + 2.0, H + 2.7, -2.2, -1.2)
        f.box("stone", a + .03, a + .39, H + 2.7, H + 2.8, -2.22, -1.18)
    f.box("iron", X(pipe), X(pipe) + .1, head, Y(250), 0, .11)
    f.box("iron", X(pipe) - .05, X(pipe) + .15, Y(262), Y(245), 0, .14)
    # lamp on an iron arm
    c = X(lamp)
    f.box("iron", c - .03, c + .03, Y(545), Y(440), 0, .06)
    f.beam("iron", (c, Y(450), .03), (c + .25, Y(462), .14), .03, .03, f.normal) if False else None
    f.lathe("lamp", c + .16, .1, [(.06, Y(500)), (.14, Y(490)), (.14, Y(478)), (.06, Y(468))], 8)
    ds = [px(h, a, b, .05, 2.7) for a, b in doors]
    gs = [px(h, a, b, 1.0, 2.7) for a, b in wins]
    h.face(D, DEEP, head, ds + gs)
    for d in ds:
        h.door(d, D, D, .5, -.3, True, D)
    for g in gs:
        h.shopwin(g, D, 3, D)
        x0, y0, x1, y1 = g.bounds
        f.box("gold", x0, x1, y0 - .06, y0, 0, .03)
    # cornice and the black board with gold letters
    f.cornice(D, 0, W, Y(578), Y(555), .14, ends=False)
    f.box(D, 0, W, Y(625), Y(578), 0, .08)
    f.box("gold", 0, W, Y(629), Y(625), 0, .1)
    h.sign(word, X(wx[0]), X(wx[1]), Y(613), Y(590), .085, "gold", .13)
    for a in lamps:
        c = X(a)
        f.box("iron", c - .02, c + .02, Y(668), Y(662), 0, .14)
        f.lathe("lamp", c, .14, [(.08, Y(664)), (.13, Y(638))], 4)
        f.lathe("iron", c, .14, [(.15, Y(638)), (.02, Y(628))], 4)
    for a in (.4, W - .9):
        f.box(D, a, a + .5, .2, .8, -.02, .03, (4,))
    h.counter(1.2, W - 1.0, "wood", D)
    h.goods(1.0, W - .8, (1.5, 1.95), ("sash", "gold", "green", "wood"), 7)
    h.cafe(1.4, -.8); h.cafe(W - 1.4, -.8)
    h.lights(.6, W - .6, 2.4, -.9, 3)
    h.save()
