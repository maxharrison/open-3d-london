from more_r3 import *

S, C, R, N, D = "stone:sand", "stucco", "sash:red", "brick:teal", "sash:black"
H = 13.2
h = K("129", BASE | {S: (0xb9a68a, 0, .85), C: (0xe4e3df, 0, .85), R: (0xc02128, 0, .5), N: (0x5d8583, 0, .6), D: (0x22242a, 0, .5), "wood": (0x6a4a32, 0, .7)},
      [(185, 660, 850, 232), (110, 590, 850, 230)], H)
h.keep = (N, R, S, "lamp")
head, top = 4.45, 5.75
h.body(S, head)
h.prism(S, h.plan, H - .1, H)
h.prism("slate", h.plan.buffer(-1.2, join_style="mitre"), H - .35, 14.2)
data = [dict(up=[(242, 285), (372, 417), (497, 540)], hoods=((205, 313), (347, 588)), arch=(355, 545), one=(240, 283), y=(470, 568), tile=(195, 625), corner=(627, 660)),
        dict(up=[(222, 265), (345, 390), (462, 508)], hoods=((172, 422), (437, 552)), arch=(212, 415), one=(467, 511), y=(475, 574), tile=(150, 560), corner=(110, 148))]
for i, v in enumerate(data):
    f, X, Y, W = h.use(i).f, h.X, h.Y, h.W
    up = h.wins(v["up"], 329, 383)
    one = h.rect(*v["one"], v["y"][0] + 5, v["y"][1])
    big = h.arch(X(v["arch"][0]), X(v["arch"][1]), Y(v["y"][1]), Y(v["y"][0]), 1.75, 10)
    c = (X(v["arch"][0]) + X(v["arch"][1])) / 2
    half = (X(v["arch"][1]) - X(v["arch"][0])) / 2
    t = Y(412)
    h.face(S, t, H, up)
    h.face(N, top, t, [one, big])
    h.glaze(up, S, 2, 2, None, d=-.2)
    h.win(one, S, 2, 2, -.25, None, D)
    h.win(big, S, 6, 3, -.25, None, D)
    f.box(D, big.bounds[0], big.bounds[2], Y(v["y"][1] - 48) - .05, Y(v["y"][1] - 48) + .05, -.25, -.1, (4,))
    for w in up:
        h.teeth(S, w, .1, .12, 5, .08, .22)
        m = (w.bounds[0] + w.bounds[2]) / 2
        h.keystone(S, m, w.bounds[3], w.bounds[3] + .6, .28, .14)
    h.teeth(S, one, .14, .14, 5, .1, .2)
    m = (one.bounds[0] + one.bounds[2]) / 2
    for k, high in ((-1, .75), (0, 1.1), (1, .75)):
        f.relief(S, s.Polygon([(m + k * .2 - .09, one.bounds[3]), (m + k * .2 + .09, one.bounds[3]), (m + k * .36 + .13, one.bounds[3] + high), (m + k * .36 - .13, one.bounds[3] + high)]), .08, .08, "none")
    spring = Y(v["y"][0]) - 1.75
    h.crown(S, c, half, spring, 1.75, .25, .22, 13, .12)
    # Three long wedges hold the ledge above the arch.
    for q in (-38, 0, 38):
        a = np.radians(q)
        u, n = np.array([np.sin(a), np.cos(a)]), np.array([np.cos(a), -np.sin(a)])
        o = np.array([c, spring])
        r0, r1 = 1.78 + .1 * abs(np.sin(a)), (Y(408) - spring) / np.cos(a)
        f.relief(S, s.Polygon([o + u * r0 - n * .13, o + u * r0 + n * .13, o + u * r1 + n * .22, o + u * r1 - n * .22]), .1, .1, "none")
    for a, b in v["hoods"]:
        f.cornice(S, X(a), X(b), Y(413), Y(385), .32)
    # The big cornice on brackets.
    f.box(S, 0, W, Y(298), Y(290), 0, .08, (4,))
    f.row(S, 0, W, .8, .28, Y(290), Y(262), 0, .24)
    f.cornice(S, 0, W, Y(264), H, .34)
    h.parapet(S, H, S)
    h.rough(S, max(X(v["corner"][0]), 0), min(X(v["corner"][1]), W), top, Y(298), .08, "slate", .7)
    # White stone and red boards on the ground floor.
    if i == 0:
        gate, shop = h.rect(223, 288, 655, 848), h.rect(333, 589, 652, 772)
        piers, board, words, hood = ((185, 221), (290, 328), (594, 660)), (0, W), (355, 595), (0, W)
        extra = [gate]
    else:
        shop, door, fan = h.rect(190, 422, 668, 800), h.rect(478, 535, 712, 848), h.arch(X(466), X(530), Y(690), Y(662), .5, 6)
        piers, board, words, hood = ((110, 187), (426, 474), (539, 590)), (0, X(495)), (178, 402), (0, W)
        extra = [door, fan]
    h.face(C, DEEP, top, extra + [shop])
    for a, b in piers:
        h.rough(C, max(X(a), 0), min(X(b), W), 0, head, .07, "slate", .56)
    f.box(R, *board, head + .05, top - .22, 0, .12, (4,))
    f.box(D, *hood, top - .22, top + .06, 0, .15, (4,))
    h.sign("CHEATMEALS", X(words[0]), X(words[1]), head + .24, head + .86, .12, C, .25)
    x0, y0, x1, y1 = shop.bounds
    h.win(shop, R, 4, 1, -.14, None, R, False, "clear")
    for q in (y1 - .75, y0 + .35):
        f.box(R, x0, x1, q - .05, q + .05, -.14, -.04, (4,))
    f.box(R, x0 - .05, x1 + .05, .15, y0, 0, .05, (4,))
    for k in range(5):
        u = x0 + k * (x1 - x0) / 4
        f.box(R, u - .05, u + .05, y0, y1, -.14, .03, (0, 1, 4))
    if i == 0:
        f.reveal(C, gate, -.3, 0)
        f.relief(D, gate, -.3, -.3, "none")
        h.flat("iron", [s.box(gate.bounds[0] + k * .16 + .05, .05, gate.bounds[0] + k * .16 + .08, 3.3) for k in range(8)], -.1)
        f.box("iron", gate.bounds[0], gate.bounds[2], 3.25, 3.33, -.12, -.06, (4,))
    else:
        h.door(door, C, R, 0, -.2, True, R)
        h.win(fan, C, 4, 1, -.15, None, D)
        c = (fan.bounds[0] + fan.bounds[2]) / 2
        h.ring(C, c, .78, Y(692), .78, .45, .14, 8)
        h.keystone(C, c, Y(640), Y(592), .36, .15)
        for a in (c - 1.0, c + 1.0):
            f.box(C, a - .28, a + .28, Y(706), Y(692), 0, .14, (4,))
    for x in (x0 + 1.5,):
        f.box("wood", x - .5, x + .5, .04, .9, -1.6, -1.1, (0, 4))
# The narrow end has no picture: a plain wall with the cornice and the red board that go round it.
o = h.j["origin"]
p, q = ((a - o[0], b - o[1]) for a, b in h.j["open"][0])
g = Front(h.m, *inset(p, q, h.mid, .0), inside=h.mid)
g.cornice(S, 0, g.length, h.sides[0][0].at(0, 12.5, 0)[1], H, .22)
g.box(C, 0, g.length, 0, head, 0, .02, (4,))
g.box(R, 0, g.length, head + .05, top - .22, 0, .03, (4,))
g.box(D, 0, g.length, top - .22, top + .06, 0, .05, (4,))
h.use(0)
h.stacks(S, H)
h.save()
