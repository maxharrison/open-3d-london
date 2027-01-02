from block import *

C, T, K, IN = "stucco", "stone", "sash:black", "stucco:in"
h = Block("50", BASE | {C: (0xcbc1aa, 0, .85), T: (0xd8d0bc, 0, .8), K: (0x151618, .1, .5), IN: (0x9a7448, 0, .8),
                        "wood": (0x6e4a2c, 0, .7), "lamp": (0xffc25c, 0, .4), "green": (0x8a9a36, 0, .7)},
          [(168, 575, 925, 200), (147, 398, 555, -44)])
H = h.H
head = 4.6
h.body(C, head, inner=IN, floor="wood")
M1, M2, M3 = (5.4, 7.4), (8.6, 10.9), (13.2, 14.8)
for i in (0, 1):
    h.use(i)
    f, X, W = h.f, h.X, h.W
    if i == 0:
        wide, small = [(218, 322), (377, 502)], [(218, 255), (280, 320), (377, 423), (452, 500)]
        piers = [(168, 198), (338, 364), (522, 575)]
    else:
        wide, small = [(192, 350)], [(197, 233), (251, 291), (305, 341)]
        piers = [(147, 180), (362, 398)]
    big = [s.box(X(a), lo, X(b), hi) for lo, hi in (M1, M2) for a, b in wide]
    little = [s.box(X(a), M3[0], X(b), M3[1]) for a, b in small]
    h.face(C, head, H, big + little)
    for w in big:
        h.win(w, C, 3 if i == 0 else 4, 1, -.2, None)
        x0, y0, x1, y1 = w.bounds
        f.box("sash", x0, x1, y1 - .55, y1 - .47, -.2, -.14, (4,))
        pass
    for w in little:
        h.win(w, C, 1, 1, -.18, None)
        pass
    for a, b in wide:
        f.box(T, X(a) - .1, X(b) + .1, 7.85, 8.15, 0, .07, (4,))
    for a, b in piers:
        x0, x1 = max(X(a), 0), min(X(b), W)
        f.box(C, x0, x1, 5.0, 12.0, 0, .09, (0, 1, 3, 4, 5) if x0 < .1 or x1 > W - .1 else (0, 1, 4))
        f.box(T, x0 - (.04 if x0 > .1 else 0), x1 + (.04 if x1 < W - .1 else 0), 11.25, 11.55, 0, .15, (4,))
        pass
    f.box(T, 0, W, 11.9, 12.2, 0, .1, (4,))
    f.row(T, 0, W, 1.1, .3, 12.2, 12.42, 0, .25)
    f.cornice(T, 0, W, 12.42, 12.8, .45, ends=False)
    f.box(T, 0, W, 15.3, 15.5, 0, .1, (4,))
    h.parapet(C, H, T)
    if i == 0:
        for a, b in ((215, 285), (390, 470)):
            f.relief(C, s.Polygon([(X(a), H), (X(b), H), (X(b) - .15, H + .35), ((X(a) + X(b)) / 2, H + .55), (X(a) + .15, H + .35)]), -.4, -.1)
    # Ground floor
    if i == 0:
        win = s.box(X(178), 1.6, X(285), 3.1)
        door = s.box(X(470), .05, X(538), 2.9)
        fan = f.opening(X(504), (X(538) - X(470)) / 2, 2.95, 3.9, True, 8)
        h.face(K, DEEP, head, [win, door, fan], .02)
        f.relief(C, s.box(X(448), 0, W, head).difference(s.union_all([door, fan])), .04, .04, "none")
        f.reveal(C, fan, -.2, .04)
        f.relief("lamp", fan, -.2, -.2, "none")
        f.relief(T, fan.buffer(.2, quad_segs=3).difference(fan).intersection(s.box(0, 2.95, W, 9)), .04, .1)
        h.door(door, C, K, 0, -.25, True, K)
        h.win(win, K, 2, 1, -.16, None, K, False, "clear")
        h.sign("CARBON", X(222), X(292), 3.6, 3.95, .04, "sash", .14)
        f.box("green", X(245), X(280), 1.9, 2.4, -.25, -.22, (4,))
        pass
    else:
        win = s.box(X(170), .8, X(298), 3.0)
        door = s.box(X(304), .05, X(364), 2.9)
        h.face(K, DEEP, head, [win, door], .02)
        h.win(win, K, 3, 1, -.16, None, "stone", False, "clear")
        x0, _, x1, _ = win.bounds
        pass
        h.door(door, K, K, .5, -.22, True, "stone")
        h.sign("CARBON", X(180), X(245), 3.6, 3.95, .04, "sash", .14)
        for a in ():
            h.lamp(a, 555 - 4.35 * (555 + 44) / H)
    f.box(T, 0, W, head, head + .18, 0, .1, (4,))
    f.box(T, 0, W, head + .18, head + .45, 0, .13, (4,))
h.use(0)
h.counter(1.2, 3.2, "wood", K)
h.goods(1.2, 4.0, (1.7,), ("wood", "sash", "green"), 3)
h.lights(1.2, 4.0, 2.6, -1.0, 3)
h.use(1)
h.lights(1.0, 4.5, 2.6, -1.0, 1)
h.save()
