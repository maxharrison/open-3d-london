from u_h9 import *
h = Block("183", BASE | {IN: (0xe8dcc2, 0, .8), "wood": (0x7a5434, 0, .7), "lamp": (0xffd890, 0, .4), "stone:grey": (0x9c968c, 0, .85),
                         "stone:dark": (0x35363a, 0, .7), "iron:frame": (0x6a6a6c, .4, .4)},
          [(115, 1260, 895, 85), (128, 537, 880, 30)], 15.5)
S, D, F = "stone:grey", "stone:dark", "iron:frame"
head = 5.4
h.body(S, head, inner=IN, floor="wood")


def office(wall, cols, rows):
    f = h.f
    ws = []
    for a, b in cols:
        for lo, hi in rows:
            ws.append(px(h, a, b, lo, hi))
    h.face(wall, head, h.H, [])
    for w in ws:
        flat(h, w, F, 1, 1, F)
        x0, y0, x1, y1 = w.bounds
        if y0 < 8:
            strip(h, F, x0, x1, y0 + .05, y0 + .75, .035)


def base(holes, glass_rows=True):
    h.face(D, DEEP, 5.9, holes, .02)
    for w in holes:
        h.shopwin(w, D, 1, F)


rows = [(6.4, 9.2), (10.2, 12.3), (13.1, 14.5)]
h.use(0)
f, X, W = h.f, h.X, h.W
office(S, [(173, 198), (305, 338), (428, 470), (655, 712), (842, 913)], rows)
shutter = px(h, 185, 250, .05, 3.6)
door = px(h, 625, 752, .05, 2.5)
side = px(h, 530, 580, .05, 2.5)
gl = [px(h, a, b, .15, 2.0) for a, b in ((285, 368), (408, 503), (795, 960))]
up = [px(h, a, b, 3.3, 4.9) for a, b in ((305, 366), (422, 505), (622, 757), (796, 962))]
base(gl + up + [door, side, shutter])
h.door(door, D, "iron", .35, -.4, True, F)
h.door(side, D, "iron", 0, -.4, True, F)
f.reveal(D, shutter, -.25, .02)
f.relief(F, shutter, -.25, -.25, "none")
for k in range(2, 12, 3):
    f.box(F, shutter.bounds[0], shutter.bounds[2], k * .3, k * .3 + .05, -.25, -.22, (4,))
f.box(F, X(545), X(775), 2.85, 3.1, 0, .15)
for a in (250, 370, 505, 585, 757):
    f.box("stone", X(a), X(a + 25), 0, .6, .02, .06, (4,))
f.box("stone:grey", 0, W, 12.65, 12.85, 0, .1, (4,))
f.box("stone:grey", X(530), X(548), 5.9, 15.5, 0, .08)
f.box("iron", X(235), X(245), 5.9, 15.0, 0, .08)
h.parapet(S, h.H, F)
# The glazed bay that stands out above the entrance side.
a, b = X(1000), W - .04
f.box(F, a, b, 3.9, 6.4, 0, .15) if False else None
f.box(F, a, b, 6.0, 6.6, 0, .5)
for lo, hi, n in ((6.6, 8.9, "glass"), (8.9, 10.7, F), (10.7, 13.0, "glass"), (13.0, 14.6, F), (14.6, 15.5, "glass")):
    f.box(n, a + .05, b - .05, lo, hi, 0, .4, (0, 1, 4))
    strip(h, "stone:grey", a, b, hi - .04, hi + .04, .42)
for c in (a, (a + b) / 2, b - .07):
    f.box("stone:grey", c, c + .07, 6.6, 15.5, .4, .46)
h.lights(2, 20, 2.6, -1.0, 3)
h.lights(2, 20, 4.9, -1.0, 3)
h.use(1)
f, X, W = h.f, h.X, h.W
office(S, [(180, 235), (308, 362), (435, 487)], [(6.4, 9.2), (10.2, 12.2)])if False else None
ws = [px(h, a, b, lo, hi) for a, b in ((180, 235), (308, 362), (435, 487)) for lo, hi in ((6.4, 9.2), (10.2, 12.3))]
top = [px(h, 178, 235, 13.5, 15.1), px(h, 308, 365, 13.5, 15.1), px(h, 434, 488, 13.5, 15.1)]
h.face(S, head, h.H, [])
for w in ws + top:
    flat(h, w, F, 1, 1, F)
    if w.bounds[1] < 8:
        strip(h, F, w.bounds[0], w.bounds[2], 6.45, 7.15, .035)
f.box("stone:grey", 0, W, 12.65, 12.85, 0, .1, (4,))
h.parapet(S, h.H, F)
gl = [px(h, 163, 258, .2, 2.4), px(h, 290, 383, .2, 2.4), px(h, 413, 452, .2, 2.4)]
up = [px(h, a, b, 3.5, 5.2) for a, b in ((162, 260), (288, 383), (413, 505))]
door = px(h, 462, 503, .05, 2.4)
base(gl + up + [door])
h.door(door, D, "iron", 0, -.35, True, F)
f.box("sash", X(130), X(178), 6.1, 6.6, 0, .03)
h.lights(1, 6.5, 2.6, -.9, 2)
# Lead roof storey seen above the square.
h.prism("slate", h.slab(.6, 6), 15.2, 17.8)
for a, b in ((180, 300), (375, 500)):
    f.box(F, X(a), X(b), 15.7, 16.8, -.6, -.55)
    f.box("glass", X(a) + .1, X(b) - .1, 15.8, 16.7, -.55, -.54)
h.save()
