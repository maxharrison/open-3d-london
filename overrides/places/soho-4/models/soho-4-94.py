from shared_h5 import *
B, P = "brick", "stucco:black"
h = Block("94", BASE | {B: (0x93794e, 0, .9), P: (0x17181a, 0, .45), "brick:dark": (0x5e4630, 0, .9), "in": (0xcaa880, 0, .85),
                        "green": (0x435c2e, 0, .8), "brick:red": (0xd0501c, 0, .6), "wood": (0x6a4828, 0, .7)}, [(153, 428, 693, 125)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
sh = Y(498)
h.body(B, Y(546) + .05, inner="in")
cols = ((197, 235), (270, 309), (348, 386))
wins = [R(h, a, b, y0, y1) for y0, y1 in ((180, 237), (286, 360), (413, 483)) for a, b in cols]
upper(h, B, sh, wins, 3, 2)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    f.box("brick:dark", x0, x1, y1, y1 + .24, 0, .02, (4,))
    f.box("brick:dark", x0, x1, y1 - .2, y1, -.13, -.11, (4,))
h.parapet(B, H)
g = lambda a, b, n=1: (R(h, a, b, 558, 650), n)
doors = [(s.box(X(272), .06, X(330), Y(572)), P, .35, True)]
shopfront(h, P, sh, [g(181, 256, 2), g(349, 419, 2)], doors, P, (Y(546), sh), P)
for a, b in ((155, 178), (258, 270), (332, 346), (422, 428)):
    pier(h, P, X(a), X(b), Y(546))
for a, b in ((181, 256), (349, 419)):
    for k in range(5):
        c = X(a) + (k + .5) * (X(b) - X(a)) / 5
        f.box("iron", c - .015, c + .015, .15, .55, .02, .035, (0, 1, 4))
h.sign("OAKLEY", X(200), X(380), Y(539), Y(507), .1, "sash", .23)
for a, b in ((165, 240), (270, 350), (355, 425)):
    plants(h, X(a), X(b), Y(497), 3, True, .36)
f.box("brick:red", X(183), X(197), .9, 2.1, -.5, -.44)
f.box("brick:red", X(349), X(361), .9, 2.1, -.5, -.44)
h.goods(.4, 5.0, (1.0, 1.6), ("iron", "wood", "sash"), 6, -2.35, .12)
h.table(1.4, -1.2)
h.lights(.4, 5.0, 2.45, -.8, 4, "sash")
h.chimneys(B, H)
h.save()
