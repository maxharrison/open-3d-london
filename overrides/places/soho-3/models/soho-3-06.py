from common import *

B, R, D, E = "brick", "brick:red", "iron:dark", "stucco:in"
h = House("06", BASE | {B: (0x675840, 0, .9), R: (0x6c342a, 0, .85), D: (0x1e2022, .2, .6), E: (0xe0b470, 0, .8),
                        "sash:grey": (0x54585a, 0, .6), "wood": (0x8a603c, 0, .7), "gold": (0xcdb47c, .3, .4)}, (140, 1063, 945, -265, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(-265), Y(730)
h.shell(B, head, H, inner=E, floor="wood")
rows = [(540, 668), (310, 440), (82, 208), (-150, -25)]
bays = [(208, 410), (492, 716), (812, 1025)]
wins = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in bays]
left, win = h.rect(213, 412, 765, 962), h.rect(580, 725, 800, 940)
door = h.rect(502, 574, 815, 945)
h.face(B, Y(825), H, wins + [left, win, door])
h.face(R, DEEP, Y(825), [left, win, door])
for w in wins:
    x0, y0, x1, y1 = w.bounds
    f.reveal(B, w, -.14, 0)
    f.relief("glass", w, -.14, -.14, "none")
    f.relief("sash", w.difference(w.buffer(-.07, join_style="mitre")), -.14, -.11, "none")
    for k, t in ((1, .05), (2, .05)):
        c = x0 + (x1 - x0) * k / 3
        f.box("sash", c - t, c + t, y0, y1, -.14, -.06, (0, 1, 4))
    for k in (1, 2):
        c = y0 + (y1 - y0) * k / 3
        f.box("sash", x0, x1, c - .02, c + .02, -.14, -.12, (0, 1, 2, 3, 4))
    f.box("stone", x0 - .1, x1 + .1, y0 - .12, y0, 0, .08, (0, 4))
    f.box(D, x0 - .18, x1 + .18, y1 + .08, y1 + .24, 0, .07, (4,))
h.win(left, R, 4, 2, -.18, None, D, False, "clear")
h.win(win, R, 2, 1, -.16, None, "sash:grey", False, "clear")
h.door(door, R, "sash:grey", .35, -.18, False, "sash:grey")
f.box(D, X(497), X(728), Y(798), Y(750), -.1, .07)
h.sign("VAISU BEAUTY", X(530), X(695), Y(784), Y(766), .07, "gold", .17)
f.box(D, X(340), X(885), Y(728), Y(680), 0, .05)
h.sign("ARCHER STREET STUDIOS", X(355), X(870), Y(722), Y(687), .05, "sash", .15)
f.box(D, X(200), X(420), Y(760), Y(745), 0, .08)
f.box("iron", X(792), X(798), 0, Y(790), 0, .07)
h.goods(1.2, 4.0, (1.4, 2.0), ("wood", "sash", "gold"), 3)
h.goods(6.0, 8.5, (1.6,), ("wood", "sash"), 3)
h.table(2.5, -1.0)
h.parapet(B, H)
h.chimneys(B, H)
for a, b in (("gold", "stone"),):
    h.m.tris[b] += h.m.tris[a]
    h.m.tris[a] = []
h.save()
