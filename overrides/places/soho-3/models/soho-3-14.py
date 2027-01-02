from q_h2 import *

B, R, C = "brick", "brick:red", "stone"
h = Block("14", BASE | {B: (0xb3a582, 0, .9), R: (0x8a5a48, 0, .9), "brick:head": (0x978a6a, 0, .9), "sash:black": (0x1b1d1f, 0, .45),
                        "sash:gold": (0xd0ac58, .2, .5), "sash:green": (0x4d7038, 0, .8), "sash:pink": (0xc0485c, 0, .7),
                        "wood": (0x6a4428, 0, .7), "stucco:in": (0x8a6448, 0, .9), "lamp": (0xffc060, 0, .4)},
          [(232, 586, 850, 120), (135, 555, 800, 40)])
K, G, A, P, IN_ = "sash:black", "sash:gold", "sash:green", "sash:pink", "stucco:in"
H = h.H
h.keep = ("sash:gold",)
head_ = 3.9
h.body(B, head_, inner=IN_, floor="wood")
for i in (0, 1):
    h.use(i)
    f, X, Y, W = h.f, h.X, h.Y, h.W
    if i == 0:
        cols, rows = [(305, 380), (472, 533)], [(235, 312), (392, 466), (528, 612)]
        panes = [(325, 408), (443, 538)]
        doorx, posts = (248, 290), [(232, 250), (292, 322), (410, 440), (541, 586)]
    else:
        cols, rows = [(205, 272), (353, 460)], [(112, 208), (285, 383), (452, 560)]
        panes = [(203, 300), (345, 458)]
        doorx, posts = (468, 522), [(137, 198), (305, 340), (460, 468), (525, 555)]
    ws = [seg(h, a, b, y0, y1) for y0, y1 in rows for a, b in cols]
    h.face(B, head_, H, [])
    for k, w in enumerate(ws):
        win(h, w, B, 3 if w.bounds[2] - w.bounds[0] > 1.2 else 2, 2, d=.005, sill=K)
        if k >= len(cols):
            head(h, "brick:head", w, .3, .14)
    for y0, y1 in rows:
        quad(h.f, R, 0, W, h.Y(y1) - .45, h.Y(y1) - .33, .01)
    holes = [s.box(X(a), .75, X(b), 2.85) for a, b in panes] + [s.box(X(doorx[0]), .02, X(doorx[1]), 2.85)]
    h.face(K, DEEP, head_, holes, .02)
    for w in holes[:2]:
        shop(h, w, K, K, 2, True)
    door(h, *doorx, h.Y(0) * 0 + h.y0 - 2.85 / h.ky, K, K, light=.5, glazed=True)
    for a, b in posts:
        f.box(K, max(X(a), 0), min(X(b), W), 0, 3.0, .02, .11, (0, 1, 4))
    f.box(K, 0, W, 3.0, 3.55, 0, .12, (4,))
    f.cornice(K, 0, W, 3.55, head_ + .1, .15, ends=False)
    words(h, "THE WHITE HORSE", (0, W, 3.02, 3.53), G, .3, .9, .122)
    for a, _ in (posts[1], posts[2]):
        c = X(a) + .2
        f.bump(A, c, 2.45, .24, .1, .05, 5)
        f.bump(P, c + .06, 2.52, .12, .13, .03, 4)
    f.cornice(C, 0, W, H - .45, H - .1, .14, ends=False)
    for k in range(9):
        quad(f, C, (k + .3) * W / 9, (k + .6) * W / 9, H - .68, H - .45, .03)
    h.parapet(B, H)
    for w in holes[:2]:
        h.cafe((w.bounds[0] + w.bounds[2]) / 2, -.9)
    h.lights(.5, W - .5, 2.6, -.8, 2)
h.use(0)
pipe(h, 236, H)
h.use(1)
h.counter(1.5, 4.5, "wood", K)
h.goods(1.5, 4.5, (1.6,), ("sash:gold", "sash"), 5)
h.save()
