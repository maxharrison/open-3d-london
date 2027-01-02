from block import *

B, K, S, C, N = "brick", "brick:dark", "iron:steel", "stone", "sash:navy"
h = Block("121", BASE | {B: (0x8d7450, 0, .9), K: (0x4a3d33, 0, .92), S: (0x545c62, .5, .45), C: (0xb9bcb8, 0, .8), N: (0x1d2348, 0, .55),
                         "sash:dark": (0x33363c, 0, .6), "sash": (0xb9b3a6, 0, .6), "lamp": (0xffc060, 0, .4), "wood": (0x6e5234, 0, .7)},
          [(305, 913, 750, 60)])
G = "sash:dark"
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = 3.5
h.body(B, head)
a, b = 2.5, 6.9      # dark brick, then the steel balconies, then the yellow brick bay
# The yellow brick bay with three windows.
c = b + .25 + (W - b - .25) * .52
yel = [s.box(c - .6, y0, c + .6, y1) for y0, y1 in ((4.5, 6.3), (7.6, 9.3), (10.5, 11.9))]
h.face(B, head, H, yel, 0, b, W)
for w in yel:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 1, 2, -.18, None)
    f.box(K, x0 - .06, x1 + .06, y1, y1 + .32, 0, .02, (4,))
    f.box("stone", x0 - .1, x1 + .1, y0 - .14, y0, -.02, .08, (4,))
    f.box("sash", x0 + .06, x1 - .06, y0 + .5, y0 + .58, -.16, -.1)
f.box(C, b, W, 10.05, 10.22, 0, .04, (4,))
# The balconies: a pale frame, deep glazing and folded steel screens.
floors = (3.75, 6.75, 9.65, H - .1)
glz = s.box(a + .3, head, b - .3, H - .2)
h.face(B, head, H, [glz], 0, a, b)
f.reveal(C, glz, -.4, 0)
f.relief("glass", glz, -.4, -.4, "none")
for x in (a + .22, (a + b) / 2, b - .22):
    f.box(C, x - .12, x + .12, head, H - .2, -.4, .06, (0, 4))
for y0, y1 in zip(floors, floors[1:]):
    f.box(C, a, b, y0 - .12, y0 + .1, -.4, .1, (4,))
    for p, q in ((a + .4, (a + b) / 2 - .2), ((a + b) / 2 + .2, b - .4)):
        f.box("sash", p, p + .45, y0 + .1, y1 - .2, -.4, -.25, (4,))
        f.m.hexa(S, [f.at(p + .15, y0 + .15, .02), f.at(q - .2, y0 + .15, .14), f.at(q - .15, y0 + .15, .1), f.at(p + .2, y0 + .15, -.02),
                     f.at(p + .15, y0 + 1.15, .02), f.at(q - .2, y0 + 1.15, .14), f.at(q - .15, y0 + 1.15, .1), f.at(p + .2, y0 + 1.15, -.02)])
        f.box(S, p, q, y1 - .45, y1 - .33, -.4, .15)
    f.railing("iron", a + .35, b - .35, y0 + .1, y0 + 1.1, .02, .3)
f.box(C, a, b, H - .22, H, -.4, .08)
# The dark brick part with the door to the flats.
way = s.box(.65, 0, 1.75, 2.7)
slit = [s.box(.55, y, 1.85, y + 1.5) for y in (4.4, 7.4)]
h.face(K, head, H, slit, 0, 0, a)
for w in slit:
    h.win(w, K, 2, 2, -.25, None, "iron")
h.face(K, DEEP, head, [way], 0, 0, a)
h.door(way, K, "wood", .45, frame="iron", d=-.35)
f.box("lamp", 1.95, 2.15, 2.0, 2.3, 0, .06)
# The closed dark blue shutters between brick piers.
piers = ((a, a + .5), (b - .25, b + .3), (W - .45, W))
for p, q in ((a + .5, b - .25), (b + .3, W - .45)):
    m = (p + q) / 2
    holes = [s.box(p + .15, .35, m - .55, 2.6), s.box(m - .45, .05, m + .45, 2.6), s.box(m + .55, .35, q - .15, 2.6)]
    h.face(G, DEEP, head, holes, -.05, p, q)
    for i, w in enumerate(holes):
        x0, y0, x1, y1 = w.bounds
        f.reveal(G, w, -.14, -.05)
        f.relief(N, w, -.14, -.14, "none")
        if i == 1:
            h.door(s.box(x0, 0, x1, y1), N, N, .4, d=-.14, glazed=False, frame=G)
    f.box(G, p, q, 2.75, 3.4, -.05, .09, (4,))
for p, q in piers:
    f.box(K, p, q, 0, head, -.1, .05, (0, 4))
f.box(C, a, W, 3.45, 3.8, 0, .1, (4,))
h.parapet(B, H, "stone")
h.save()
