from pink_h5 import *
P = "wood:maroon"
h = Block("91", BASE | MATS | {P: (0x6a201c, 0, .5), "wood": (0x4a2c22, 0, .6), "brick:red": (0x9c2a22, 0, .7)}, [(122, 388, 733, 150)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
h.body("brick", Y(591) + .05, inner="in")
house(h, ((201, 270), (337, 413), (466, 547)), ((146, 190), (221, 276), (307, 353)), 252, 1.1, (252, 441), 567, None)
sh = Y(567)
g = lambda a, b, n=1: (R(h, a, b, 597, 712), n)
doors = [(s.box(X(208), .05, X(282), Y(600)), "wood", .55, True)]
shopfront(h, "wood", sh, [g(137, 203), g(289, 361, 2)], doors, P, (Y(591), sh), "wood")
capitals(h, ((117, 134), (367, 388)), Y(593))
h.sign("MUJI", X(180), X(320), Y(590), Y(569), .1, "sash", .2)
f.beam("iron", (X(132), Y(470)), (X(132), Y(525)), .05, .05, .15)
for a in (160, 184):
    f.box("sash", X(a) - .13, X(a) + .13, .5, 1.6, -.7, -.5, (0,))
    f.lathe("stone", X(a), -.6, [(.07, 1.6), (.1, 1.75), (.02, 1.85)], 6)
f.box("brick:red", X(325), X(358), .6, 2.0, -.6, -.5)
h.goods(.4, 4.7, (1.0, 1.6), ("sash", "stone", "brick:red", "wood"), 5)
h.table(2.6, -1.4)
h.lights(.4, 4.7, 2.5, -.8, 3, "sash")
h.chimneys("brick", H)
h.save()
