from block import *

ST, IN, D, J = "stone", "stucco:in", "sash:dark", "stone:shade"
h = Block("178", BASE | {ST: (0xd6cfc4, 0, .8), IN: (0x8a5c3c, 0, .8), D: (0x23262b, 0, .5), J: (0xbdb5a8, 0, .9), "lamp": (0xffc470, 0, .4),
                         "wood": (0x6a4730, 0, .7), "sash": (0xf0eee8, 0, .7)}, [(0, 1, 0, -1)], 17.2)
R = lambda x0, x1, y0, y1: s.box(x0, y0, x1, y1)
F = h.f
at = lambda q, d: F.a + F.along * q - F.out * (d - .12)
h.slab = lambda d0, d1: h.plan.intersection(s.Polygon([at(-60, d0), at(60, d0), at(60, d1), at(-60, d1)]))
h.body(ST, 3.6, inner=IN)
f, W, H = h.f, h.W, 17.2
# Groups of three tall windows between flat pillars. Photos show the first two groups; the other three repeat them.
cols = [.97 + 4.83 * g + 1.44 * k for g in range(5) for k in range(3)]
strips = [R(x, x + .95, 4.1, 16.45) for x in cols]
side = [R(.72, 1.5, .1, 2.85), R(4.2, 4.95, .1, 2.85)]
door, shop = R(2.15, 3.6, .05, 2.85), R(5.6, 9.85, .45, 2.95)
h.face(ST, DEEP, H, strips + side + [door, shop])
for w in strips:
    x0, _, x1, _ = w.bounds
    f.reveal(ST, w, -.2)
    f.relief("glass", w, -.2, -.2, "none")
    c = (x0 + x1) / 2
    for a, b in ((x0, x0 + .06), (c - .035, c + .035), (x1 - .06, x1)):
        f.relief(D, R(a, b, 4.1, 16.45), -.17, -.17, "none")
    for k in range(4):
        y = 4.1 + 3.4 * k
        f.relief(D, R(x0, x1, y + 1.42, y + 1.48), -.165, -.165, "none")
        if k < 3:
            f.box(ST, x0, x1, y + 2.15, y + 3.33, -.2, -.07, (4, 3, 5))
            f.relief(J, R(x0 + .06, x1 - .06, y + 2.65, y + 3.15), -.06, -.06, "none")
            f.box(ST, x0 - .04, x1 + .04, y + 3.28, y + 3.4, -.2, .05, (0, 4))
f.cornice(J, 0, W, 3.75, 4.1, .15)
f.cornice(ST, 0, W, 16.7, H, .4)
h.parapet(ST, H)
for g in range(1, 5):
    x = 4.83 * g + .3
    f.box(ST, x - .28, x + .28, 4.1, 16.7, 0, .06, (0, 1, 4))
# The entrance to the offices, with a slim window on each side.
for w in side:
    h.win(w, ST, 1, 1, -.25, None, D, False, "clear")
frame = R(1.75, 4.0, 0, 3.25)
f.relief(ST, frame.difference(R(2.0, 3.75, -1, 3.0)), 0, .1)
f.box(J, 1.7, 4.05, 3.25, 3.37, 0, .18, (4,))
f.reveal(ST, door, -.45)
h.win(door, ST, 2, 1, -.45, None, D, False, "clear")
f.relief(D, R(2.15, 3.6, 2.15, 2.25), -.4, -.4, "none")
f.box("lamp", 2.55, 3.2, 2.7, 2.78, -.35, -.2)
# The restaurant: dark windows, lamps and tables, under a white awning.
h.shopwin(shop, ST, 3, D)
f.relief(D, R(5.6, 9.85, 1.95, 2.03), -.13, -.13, "none")
f.box(ST, 5.6, 9.85, .35, .45, -.1, .1)
h.awning("sash", 5.5, 9.95, 3.68, 3.2, .9)
# The blade sign is blank, because no photo shows its name clearly.
f.box(D, 5.16, 5.24, 2.95, 3.65, .02, .26)
f.box("lamp", 5.0, 5.18, 1.7, 1.88, 0, .1, (4,))
for c, d in ((6.3, -.9), (7.7, -.9), (9.1, -.9), (7, -1.8), (8.6, -1.8)):
    h.cafe(c, d)
h.lights(5.7, 9.8, 2.2, -.9, 5)
# No photo shows the ground floor further right. Its windows are a guess, as wide as the groups above.
for g in range(2, 5):
    x = .97 + 4.83 * g
    f.surround(ST, R(x - .1, x + 3.95, 0, 3.0), .12, 0, .05, False)
    f.relief("glass", R(x, x + 3.83, .6, 2.9), .02, .02, "none")
    for c in (x + .03, x + 1.28, x + 2.55, x + 3.8):
        f.relief(D, R(c - .03, c + .03, .6, 2.9), .03, .03, "none")
h.save()
