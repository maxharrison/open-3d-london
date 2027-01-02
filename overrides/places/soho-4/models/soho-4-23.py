from block import *

P, T = "stucco", "stucco:trim"
h = Block("23", BASE | {P: (0xd99884, 0, .85), T: (0xe4ded3, 0, .8), "wood": (0x2a201b, 0, .6), "stone": (0x58342d, 0, .6),
                        "red": (0x6e2a28, 0, .6), "gold": (0xc9a24a, .3, .4), "green": (0x42602f, 0, .9), "in": (0x8a6444, 0, .8),
                        "lamp": (0xffc870, 0, .4)}, [(155, 502, 582, 90)], 9.3)
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = h.H, Y(408)
h.body(P, head, inner="in", floor="wood")
first = [h.rect(a, b, y, 378) for a, b, y in ((211, 255, 298), (305, 355, 285), (404, 450, 298))]
second = h.wins([(211, 259), (309, 361), (408, 455)], 142, 211)
h.face(P, head, H, first + second)
for w in first + second:
    h.win(w, P, 2, 2, sill=None)
    f.box(T, w.bounds[0] - .1, w.bounds[2] + .1, w.bounds[1] - .1, w.bounds[1], 0, .09, (0, 4))
    f.surround(T, w, .13, 0, .05, False)
    x0, _, x1, y1 = w.bounds
    f.box(T, x0 - .2, x1 + .2, y1 + .16, y1 + .27, 0, .11)
for w in (first[0], first[2]):
    x0, _, x1, y1 = w.bounds
    for c in (x0 - .1, x1 + .1):
        f.box(T, c - .05, c + .05, y1 - .1, y1 + .16, 0, .1)
x0, _, x1, y1 = first[1].bounds
f.pediment(T, x0 - .22, x1 + .22, y1 + .34, .5, 0, .08)
f.box(T, 0, W, Y(218), Y(211), 0, .06)
f.row(T, 0, W, .55, .18, Y(118), Y(106), 0, .14)
f.cornice(T, 0, W, Y(106), H, .28, ends=False)
f.box(P, 0, W, H, H + .15, -.4, .03)
# The dark pub front with three arched openings.
def arch(a, b, y0, top):
    x0, x1 = X(a), X(b)
    t = np.linspace(0, np.pi, 6)
    return s.Polygon([(x0, y0), (x1, y0), *zip((x0 + x1) / 2 + (x1 - x0) / 2 * np.cos(t), Y(top) - .3 + .3 * np.sin(t))])
w1 = arch(176, 247, Y(532), 430)
w2 = arch(269, 390, Y(532), 430)
door = arch(411, 473, .04, 428)
h.face("wood", DEEP, head, [w1, w2, door])
for w, n in ((w1, 3), (w2, 4)):
    h.win(w, "wood", n, 2, -.18, None, "wood", False, "clear")
    f.surround("wood", w, .07, 0, .04, False)
f.reveal("wood", door, -.4, 0)
f.surround("wood", door, .08, 0, .04, False)
f.box("red", 0, W, -.1, .3, 0, .04) if False else None
for a, b in ((158, 175), (248, 268), (392, 410), (475, 499)):
    f.box("stone", X(a), X(b), .35, Y(465), 0, .09)
    f.box("red", X(a) - .03, X(b) + .03, 0, .35, 0, .11)
    f.box("gold", X(a) - .04, X(b) + .04, Y(465), Y(453), 0, .12)
for a in (401, 487):
    f.box("red", X(a) - .13, X(a) + .13, Y(535), Y(478), .09, .11)
for a, b in ((176, 247), (269, 390)):
    f.box("red", X(a), X(b), 0, .4, 0, .03)
# The board, then the ledge full of plants.
f.box("wood", 0, W, Y(428), Y(401), 0, .07)
House.sign(h, "THE OLD COFFEE HOUSE", X(195), X(470), Y(415) - .13, Y(415) + .13, .075, "gold", .15)
f.cornice("wood", 0, W, Y(401), Y(390), .14, ends=False)
for k in range(11):
    c = .15 + k * (W - .3) / 10
    f.bump("green", c, Y(386) + .06 * (k % 3), .17 + .04 * (k % 2), .03, .11, 5)
    if k % 3 == 1 and k < 8:
        f.beam("green", (c, Y(390)), (c + .05, Y(415 + 5 * (k % 2))), .09, .03, .13)
for a in (212, 250, 478):
    c, y = X(a), Y(380)
    for dx, dy in ((-.4, .35), (-.22, .65), (0, .75), (.24, .62), (.42, .32)):
        f.beam("green", (c, y), (c + dx, y + dy), .06, .02, .1)
for a in (160, 490):
    f.box("iron", X(a) - .06, X(a) + .06, Y(452), Y(434), .06, .14)
    f.box("lamp", X(a) - .04, X(a) + .04, Y(450), Y(437), .14, .148)
# Inside: bar, bottles and tables.
h.goods(.5, 4.1, (1.6,), ("green", "gold", "red"), 3)
h.lights(.3, W - .3, head - .4, -1.0, 2)
h.save()
