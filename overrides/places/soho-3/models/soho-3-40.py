from util_h3 import *

B, L, S, D = "brick", "brick:light", "stucco", "sash:dark"
h = House("40", BASE | {B: (0x5c463a, 0, .9), L: (0x98815a, 0, .9), S: (0xe6e4dd, 0, .85), D: (0x24262b, 0, .7),
                        "brick:yellow": (0x8a744e, 0, .9), "red": (0xb03a34, 0, .6), "sash:violet": (0x8a4fc0, 0, .5), "wood": (0x8a6a45, 0, .7),
                        "lamp": (0xffc060, 0, .4)}, (95, 482, 750, -35, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head, split = Y(-35), Y(520), Y(140)
h.shell(B, head, H)
rows = [(378, 502), (180, 280), (2, 92)]
wins = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in ((156, 214), (270, 331), (385, 447))]
h.face(B, head, split, wins[:6])
h.face(L, split, H, wins[6:])
for i, w in enumerate(wins):
    h.win(w, "sash", 1, 2, -.15, "stone")
    if i < 3:
        h.lintel("brick:yellow", w, .28, .02, .1)
f.box("stone", 0, W, H, H + .08, -.3, .05)
# The stone doorway with its columns, and the white shop beside it.
arch = arched(X(163), X(252), .05, Y(590), (X(252) - X(163)) / 2, 10)
win = s.box(X(302), .55, X(396), Y(601))
door = s.box(X(408), .05, X(450), Y(598))
h.face(S, DEEP, head, [s.box(X(142), .05, X(262), Y(558)), win, door])
dark = s.box(X(142), .05, X(262), Y(558))
f.relief(D, dark.difference(arch), -.06, -.06, "none")
f.reveal(S, dark, -.06, 0)
f.relief("brick:yellow", arch.buffer(.14).difference(arch).intersection(dark), -.045, -.045, "none")
f.reveal("brick:yellow", arch, -.45, -.06)
f.relief(D, arch, -.45, -.45, "none")
x0, y0, x1, y1 = arch.bounds
for k in range(8):
    c = x0 + (k + .5) * (x1 - x0) / 8
    f.box("iron", c - .018, c + .018, .1, y1 - .12 - abs(k - 3.5) * .08, -.3, -.27, (0, 3, 4))
for yy in (.35, 1.9):
    f.box("iron", x0, x1, yy, yy + .05, -.3, -.26, (4,))
for a in (124, 278):
    c = X(a)
    f.lathe(S, c, .12, [(.17, .35), (.14, Y(580))], 10)
    f.box(S, c - .23, c + .23, 0, .35, 0, .26)
    f.box(S, c - .22, c + .22, Y(580), Y(558), 0, .26)
f.box(S, X(100), X(300), Y(558), Y(522), 0, .22)
f.box(S, X(92), X(308), Y(522), Y(512), 0, .27)
f.relief(S, s.Polygon([(X(92), Y(512)), (X(308), Y(512)), (X(200), Y(478))]), 0, .18, "all")
f.beam("slate", (X(92), Y(510)), (X(200), Y(476)), .09, .1, .2)
f.beam("slate", (X(200), Y(476)), (X(308), Y(510)), .09, .1, .2)
h.shopwin(win, S, 4, "sash")
x0, y0, x1, y1 = win.bounds
for k in (1, 2):
    yy = y0 + k * (y1 - y0) / 3
    f.box("sash", x0, x1, yy - .015, yy + .015, -.16, -.13)
f.box("sash:violet", x0 + .1, x0 + .75, 1.75, 1.85, -.2, -.18)
f.box(S, x0, x1, .15, .4, 0, .03)
h.door(door, S, "sash", .45, -.22)
f.box("red", X(288), X(297), 1.6, 2.2, 0, .03)
f.box(S, X(296), W, Y(522), head + .08, 0, .12)
h.sign("BEAUTY BOX", X(300), X(474), Y(568), Y(545), .015, "iron", .15)
h.goods(2.7, 4.3, (.9, 1.5), ("sash:violet", "sash", "red", "wood"), 5)
h.table((x0 + x1) / 2, -.9)
h.lights(2.6, 4.4, 2.4, -.8, 2)
h.chimneys(L, H)
h.save()
