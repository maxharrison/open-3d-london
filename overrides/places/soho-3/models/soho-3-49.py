from block import *

B, C, R, O = "brick", "stone", "brick:brown", "stucco:orange"
h = Block("49", BASE | {B: (0x94856a, 0, .9), R: (0x74483a, 0, .9), C: (0xb9ae98, 0, .8), O: (0xc4601c, 0, .7),
                        "sash:dark": (0x1b1c1e, 0, .6), "sash:teal": (0x3f7a78, 0, .6), "in": (0xd8c4a4, 0, .8), "wood": (0x8a5a34, 0, .7)},
          [(170, 380, 695, 66), (0, 863, 695, 66)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(525)
h.body(B, head, floor="wood")
rows = [(420, 497), (290, 363), (147, 224)]
ups = [h.rect(233, 297, a, b) for a, b in rows]
h.face(B, head, H, ups)
for w, (a, _) in zip(ups, rows):
    h.win(w, B, 2, 2, -.15)
    x0, y0, x1, y1 = w.bounds
    f.relief(R, s.Polygon([(x0 - .25, y1), (x1 + .25, y1), (x1 + .25, y1 + .25), ((x0 + x1) / 2, y1 + .52), (x0 - .25, y1 + .25)]), 0, .035)
    f.box(R, 0, W, Y(a + 15), Y(a + 15) + .13, 0, .025, (4,))
f.box(C, (ups[2].bounds[0] + ups[2].bounds[2]) / 2 - .08, (ups[2].bounds[0] + ups[2].bounds[2]) / 2 + .08, Y(147), Y(147) + .5, .035, .07)
for py in (447, 310, 170):
    h.band(R, py, .11, .03)
for a, b, py in ((180, 220, 465), (318, 365, 465), (185, 225, 325), (320, 360, 325)):
    f.box(R, X(a), X(b), Y(py), Y(py) + .12, 0, .02, (4,))
d = ups[0].bounds
f.relief("sash:teal", s.Point((d[0] + d[2]) / 2, d[1] + .5).buffer(.33, quad_segs=3), -.13, -.125, "none")
h.band(R, 98, .16, .06)
f.cornice(C, 0, W, Y(86), Y(68), .16, ends=False)
h.parapet(B, H, "sash:dark")
win = s.box(X(220), .6, X(338), Y(595))
door = s.box(X(347), .04, X(376), Y(575))
h.face(O, DEEP, head, [win, door])
h.shopwin(win, O, 3, O)
h.door(door, O, "wood", .3, -.22, True, O)
for a in (176, 340):
    f.box(O, X(a), X(a) + .2, 0, Y(522), 0, .08)
f.box(O, X(176) - .05, X(176) + .25, Y(522), Y(500), 0, .1)
f.box(O, X(196), W, Y(525), Y(515), 0, .12)
h.awning(O, X(182), X(345), Y(525), Y(590), .7, .18)
h.sign("CUTTER & SQUIDGE", X(184), X(343), Y(590) - .14, Y(590) + .09, .72, "sash", .14)
h.counter(X(225), X(330), "stone", O, -1.9)
h.goods(X(220), X(340), (1.6, 2.1), ("sash", "wood", O), 6)
h.cafe(X(260), -.9)
h.use(1)
h.face(B, DEEP, H, [])
h.parapet(B, H, "sash:dark")
h.use(0)
h.chimneys(B, H)
h.save()
