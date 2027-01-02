from block import *

R, C, IN = "brick", "stone:white", "stucco:in"
# Both fronts are laid out in metres: (0, width, 0, -H).
h = Block("128", BASE | {R: (0x693426, 0, .9), C: (0xe2e0d8, 0, .8), IN: (0xd8c8a8, 0, .8), "wood": (0x7a5434, 0, .7),
                         "sash:black": (0x17181a, 0, .5), "red": (0x7a5a48, 0, .6)},
          [(0, 9.89, 0, -16.2), (0, 5.54, 0, -16.2)])
H = h.H
head = 4.2
h.body(R, head, inner=IN, floor="wood")
rows = [(4.9, 7.2), (8.0, 10.1), (11.9, 13.7), (14.3, 15.7)]
for i in (0, 1):
    h.use(i)
    f, W = h.f, h.W
    if i == 0:
        bays, piers = [(.75, 3.25), (3.95, 6.45), (7.65, 8.85)], [(0, .65), (3.3, 3.9), (6.5, 7.4), (9.1, W)]
        shop = [s.box(.75, .75, 3.2, 3.55), s.box(3.95, .75, 6.4, 3.55)]
        door = s.box(7.6, .06, 8.9, 3.55)
    else:
        bays, piers = [(1.5, 4.55)], [(0, 1.3), (4.75, W)]
        shop = [s.box(1.55, .75, 4.5, 3.55)]
        door = None
    ups = [s.box(a, y0, b, y1) for y0, y1 in rows for a, b in bays]
    h.face(R, head, H, ups)
    for w in ups:
        x0, y0, x1, y1 = w.bounds
        h.win(w, R, 3 if x1 - x0 > 2 else 2, 1 if y0 > 14 else 2, -.18, None)
        f.box(C, x0 - .06, x1 + .06, y1, y1 + .16, 0, .08, (4,))
        if y0 > 7:
            f.box(C, x0 - .1, x1 + .1, y0 - .4, y0, 0, .12, (4,))
    h.face(C, DEEP, head, shop + ([door] if door else []))
    for w in shop:
        h.shopwin(w, C, 2, "sash")
        x0, _, x1, _ = w.bounds
        f.box("sash", x0, x1, 2.75, 2.85, -.16, -.11, (4,))
        f.box(C, x0 + .15, x1 - .15, .2, .55, 0, .03, (4,))
    if door:
        h.door(door, C, "sash:black", .9, -.22)
    f.box(C, 0, W, head - .05, head + .35, 0, .12, (4,))
    for a, b in piers:
        f.box(R, a, b, head + .35, 10.7, 0, .1, (4,))
        f.box(R, a, b, 11.4, H - .4, 0, .1, (4,))
        f.box(R, a - (.06 if a > 0 else 0), b + (.06 if b < W else 0), 10.4, 10.8, 0, .15, (4,))
        f.box(R, a, b, 0, head - .05, 0, .06, (4,))
        f.box(C, a, b, 0, 1.0, .06, .09, (4,))
        f.box(R, a, b, 3.55, 3.75, .06, .1, (4,))
    f.box(R, 0, W, 10.8, 11.35, 0, .2, (4,))
    f.box(R, 0, W, H - .45, H - .15, 0, .22, (4,))
    h.parapet(R, H, C)
    for a, b in bays[:2]:
        h.table((a + b) / 2, -1.2) if a < 1 else None
h.use(1)
h.f.box("sash", .2, 1.7, 3.2, 3.6, .09, .14, (4,))
h.sign("AMERICAN", .3, 1.6, 3.41, 3.61, .142, "iron", .16)
h.sign("VINTAGE", .35, 1.55, 3.19, 3.39, .142, "iron", .16)
h.use(0)
h.goods(1.2, 6.0, (1.4, 1.9), ("sash", "red", "wood"), 4)
h.f.box("sash", 7.9, 8.6, 2.0, 2.25, -.2, -.17)
h.sign("36", 8.05, 8.45, 2.03, 2.22, -.165, "iron", .16)
h.chimneys(R, H)
h.save()
