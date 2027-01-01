from mine_h4 import *

C, IN, R, K = "stucco", "stucco:in", "sash:red", "sash:black"
h = Block("91", BASE | {C: (0xe2dcc4, 0, .85), "stucco:trim": (0xece7d2, 0, .8), IN: (0xd8b8a8, 0, .8), R: (0xc02620, 0, .5),
                        K: (0x2a2623, 0, .7), "wood": (0x6e4428, 0, .7), "green": (0x2f5b35, 0, .8), "red:pink": (0xd86878, 0, .6)},
          [(172, 915, 1035, 300)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
T = "stucco:trim"
head = Y(845)
h.body(C, head, inner=IN, floor="wood")
xs = (222, 314, 409, 503, 599, 706, 815)
rows = [[h.rect(c - 18, c + 18, a, b) for c in xs] for a, b in ((408, 496), (568, 648), (722, 815))]
h.face(C, head, H, sum(rows, []))
for row in rows:
    for w in row:
        lite(h, w, C, up=True)
        x0, y0, x1, y1 = w.bounds
        flat(h, T, x0 - .24, x1 + .24, y1 + .22, y1 + .34, .05)
        flat(h, T, x0 - .16, x1 + .16, y0 - .1, y0, .04)
        for c in (x0 - .11, x1 + .11):
            flat(h, T, c - .06, c + .06, y0, y1 + .22, .015)
for py in (525, 678):
    f.cornice(T, 0, W, Y(py + 5), Y(py - 14), .2, ends=False)
f.cornice(T, 0, W, Y(845), Y(822), .24, ends=False)
f.cornice(T, 0, W, Y(355), Y(322), .35, ends=False)
h.parapet(C, H, T)
fr = [s.box(X(a), .15, X(b), Y(900)) for a, b in ((200, 247), (291, 340))]
red = s.box(X(418), .05, X(478), Y(915))
a, b, spring, top = X(558), X(652), Y(927), Y(875)
arch = s.Polygon([(a, .05), (b, .05), *[((a + b) / 2 + (b - a) / 2 * np.cos(t), spring + (top - spring) * np.sin(t)) for t in np.linspace(0, np.pi, 9)]])
# The way to the yard is not here: build.py cuts it where the map has it, from 12.7 to 15.5 m.
h.face(C, DEEP, head, fr + [red, arch])
for w in fr:
    h.door(w, C, "sash", 0, -.18, True, knob="sash")
    x0, _, x1, y1 = w.bounds
    f.box("iron", (x0 + x1) / 2 - .02, (x0 + x1) / 2 + .02, .5, y1 - .1, -.17, -.13)
    for k in (2,):
        f.box("sash", x0 + .1, x1 - .1, .5 + k * (y1 - .6) / 4, .53 + k * (y1 - .6) / 4, -.17, -.15, (0, 4))
h.door(red, C, R, 0, -.5, True, R, "sash")
f.surround(R, red, .09, 0, .04, False)
f.reveal(C, arch, -.25, 0)
f.relief("clear", arch, -.25, -.25, "none")
f.relief("sash", arch.difference(arch.buffer(-.08)), -.25, -.21, "none")
f.box("sash", a, b, spring - .05, spring + .05, -.25, -.19)
f.box("sash", (a + b) / 2 - .04, (a + b) / 2 + .04, .05, spring, -.25, -.2)
for t in np.linspace(.25, .75, 3) * np.pi:
    line(f, "sash", ((a + b) / 2, spring), ((a + b) / 2 + (b - a) / 2 * .95 * np.cos(t), spring + (top - spring) * .95 * np.sin(t)), .04, -.22)
h.sign("JAMES COURT", 12.95, 15.3, Y(868), Y(852), .012, K, .17)
for k in range(2, 7, 2):
    y = k * .42
    for p, q in ((520, 553), (657, 698)):
        flat(h, T, X(p), X(q), y, y + .05)
for p in (352, 515):
    f.box(T, X(p), X(p + 24), 0, Y(845), 0, .06, (4,))
f.lathe("slate", X(366), .02, [(.22, Y(895)), (.16, Y(887))], 8)
f.box("slate", X(366) - .2, X(366) + .2, Y(895) - .2, Y(895) + .2, 0, .07, (4,))
for p in (398,):
    flat(h, "iron", X(p) - .06, X(p) + .06, Y(950), Y(925), .08)
    f.lathe("green", X(p - 2), .06, [(.15, .35), (.02, 1.4)], 4)
    f.box("iron", X(p - 2) - .12, X(p - 2) + .12, 0, .35, 0, .12, (0,))
h.goods(.6, 4.0, (1.5,), ("red:pink", "sash", "wood"), 3)
f.box("red:pink", 1.7, 2.3, .72, .76, -1.2, -.6, (0,))
h.save()
