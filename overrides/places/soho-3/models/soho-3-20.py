from q_h2 import *

B, C = "brick", "stone"
h = Block("20", BASE | {B: (0x844536, 0, .9), C: (0xd2ccbd, 0, .85), "brick:dark": (0x4e2c27, 0, .9), "brick:ring": (0xa86a50, 0, .9),
                        "sash:black": (0x1c1e20, 0, .45), "sash:gold": (0xe0b040, .2, .5), "stucco:marble": (0x6a3a34, 0, .35),
                        "stucco:in": (0x9a7450, 0, .9), "wood": (0x5a3a24, 0, .7), "lamp": (0xffc060, 0, .4)},
          [(148, 645, 800, 145), (170, 500, 850, 150)])
K, R, Bk, G, M, IN_ = "brick:dark", "brick:ring", "sash:black", "sash:gold", "stucco:marble", "stucco:in"
H = h.H
head_ = 4.15
h.body(B, head_, inner=IN_, floor="wood")


def pointed(a, b, base, top):
    """A pointed arch in metres."""
    c, w = (a + b) / 2, (b - a) / 2
    up = top - base
    t = (0, .4, .75)
    right = [(c + w * (1 - q ** 2), base + up * np.sin(q * np.pi / 2)) for q in t]
    left = [(2 * c - x, y) for x, y in right]
    return s.Polygon([*right, (c, top), *left[::-1]])


def gable(a, b, peak, win_px):
    f, X, Y = h.f, h.X, h.Y
    x0, x1 = X(a), X(b)
    c = (x0 + x1) / 2
    top = Y(peak)
    base = H
    f.box(B, x0, x1, H, H + .45, -.45, 0, (0,))
    f.relief(B, s.Polygon([(x0, H + .45), (x1, H + .45), (x1 - .15, H + 1.0), (c, top + .2), (x0 + .15, H + 1.0)]), -.35, 0)
    out = pointed(x0 + .25, x1 - .25, base, top - .1)
    for k, (name, shrink) in enumerate(((C, 0), (R, .14), (K, .45))):
        f.relief(name, out.buffer(-shrink, join_style="mitre").difference(s.box(-9, -9, 99, base)), .015 + .008 * k, .015 + .008 * k, "none")
    w = pointed(X(win_px[0]), X(win_px[1]), H - .2, H + .95)
    f.relief("sash", w.buffer(.07, join_style="mitre"), .06, .06, "none")
    f.relief("glass", w, .068, .068, "none")
    f.box("sash", c - .03, c + .03, H - .2, H + .9, .068, .08, (0, 1, 4))


def panel_date(a, b, y0, y1):
    bx = board(h, K, a, b, y0, y1, .06)
    return bx


for i in (0, 1):
    h.use(i)
    f, X, Y, W = h.f, h.X, h.Y, h.W
    if i == 0:
        ws = [h.rect(233, 341, 293, 372), h.rect(491, 541, 293, 372), h.rect(233, 341, 448, 541), h.rect(477, 553, 448, 541)]
        left = (150, 420)
    else:
        ws = [h.rect(265, 380, 300, 377), h.rect(265, 380, 468, 548)]
        left = (175, 495)
    h.face(B, head_, H, [])
    for k, w in enumerate(ws):
        x0, y0, x1, y1 = w.bounds
        win(h, w, B, 4 if x1 - x0 > 1.4 else 2, 2, d=.005, sill=C if k < len(ws) / 2 else None)
        quad(f, K, x0 - .18, x1 + .18, y1, y1 + .25, .02)
        if k >= len(ws) / 2:
            quad(f, K, x0 - .18, x0 - .02, y0, y1, .02)
            quad(f, K, x1 + .02, x1 + .18, y0, y1, .02)
            f.box(Bk, x0 - .25, x1 + .25, y0 + .68, y0 + .75, .08, .13)
            for j in range(6):
                quad(f, Bk, x0 - .2 + j * (x1 - x0 + .4) / 5 - .015, x0 - .2 + j * (x1 - x0 + .4) / 5 + .015, y0, y0 + .7, .11)
    # bands
    f.cornice(K, 0, W, H - .25, H, .13, ends=False)
    f.box(C, 0, W, H - .06, H + .06, 0, .15, (4,))
    f.box(C, 0, W, H - .95, H - .82, 0, .1, (4,))
    h.parapet(B, H + .06, C)
    if i == 0:
        gable(150, 420, 8, (262, 318))
        words(h, "1882", (X(250), X(325), H - .75, H - .35), "sash", .3, 0, .03)
        plaque = board(h, Bk, 210, 358, 374, 420, .08)
        f.box("sash", plaque[0] - .06, plaque[1] + .06, plaque[3], plaque[3] + .14, 0, .13, (4,))
    else:
        gable(178, 478, 5, (295, 355))
        plaque = board(h, Bk, 248, 412, 378, 425, .08)
        f.box("sash", plaque[0] - .06, plaque[1] + .06, plaque[3], plaque[3] + .14, 0, .13, (4,))
    words(h, "SUN & 13 CANTONS", plaque, "sash", .26, .06, .082)
    for a, b in ((180, 198), (455, 478)) if i == 0 else ((198, 228), (432, 465)):
        f.box(K, X(a), X(b), Y(282), Y(245) if i == 0 else Y(282) + .4, 0, .03, (4,))

    # pub front
    if i == 0:
        panes = [(318, 372), (505, 625)]
        doors = [(248, 300), (385, 470)]
        posts = [(150, 172), (232, 248), (478, 500), (628, 645)]
    else:
        panes = [(282, 372), (385, 480)]
        doors = [(195, 245)]
        posts = [(170, 195), (248, 275), (480, 500)]
    holes = [s.box(X(a), .8, X(b), 2.9) for a, b in panes] + [s.box(X(a), .02, X(b), 2.9) for a, b in doors]
    h.face(Bk, DEEP, head_, holes, .02)
    for w in holes[:len(panes)]:
        shop(h, w, Bk, Bk, 1, False)
    for a, b in doors:
        door(h, a, b, h.y0 - 2.9 / h.ky, Bk, Bk, light=.45, glazed=True)
    for a, b in posts:
        f.box(M, max(X(a), 0), min(X(b), W), 0, 3.0, .02, .11, (0, 4))
    f.box(Bk, 0, W, 3.05, 3.75, 0, .11, (4,))
    f.cornice(Bk, 0, W, 3.75, head_ + .05, .15, ends=False)
    if i == 0:
        words(h, "SUN & 13 CANTONS", (X(168), X(478), 3.1, 3.7), G, .32, .1, .112)
        words(h, "FREE HOUSE", (X(500), X(600), 3.1, 3.7), G, .25, 0, .112)
        words(h, "21", (X(595), X(640), 3.1, 3.7), G, .3, 0, .112)
        pipe(h, 420, H - .3, head_)
    else:
        words(h, "SUN & 13 CANTONS", (X(280), X(492), 3.1, 3.7), G, .3, .02, .112)
        words(h, "21", (X(186), X(245), 3.1, 3.7), G, .3, 0, .112)
h.use(0)
for c in h.j["chimneys"]:
    a, b = (0, .45) if c["side"] == "left" else (h.W - .45, h.W)
    h.f.box(B, a, b, H - .35, c["top"], -max(c["to"], c["from_front"] + .6), -c["from_front"], (0,))
h.save()
