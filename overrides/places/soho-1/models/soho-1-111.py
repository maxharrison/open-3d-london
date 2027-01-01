from block import *

C, D = "stucco", "sash:door"
h = Block("111", BASE | {C: (0xdbd9d3, 0, .85), D: (0x364144, 0, .5), "stucco:shade": (0xc9c7c0, 0, .85)}, [(0, 1000, 1000, 0)], 15.5)
f, W, H = h.f, h.W, h.H
head = 4.6
h.body(C, head, floor="in", cap=0)
bays = (1.85, 4.45, 7.3, 10.1, 12.95)
rows = ((2.35, 4.15, 4), (5.75, 7.75, 4), (9.4, 10.85, 3), (12.35, 13.65, 3))
door = s.box(6.8, .55, 8.35, 4.15)
holes = [door]
for k, (h0, h1, n) in enumerate(rows):
    for i, c in enumerate(bays):
        if k or i != 2:
            w = s.box(c - .5, h0, c + .5, h1)
            holes.append(w)
            h.win(w, C, 3, n, -.2, None)
            f.box(C, c - .6, c + .6, h0 - .1, h0, 0, .09, (0, 3, 4, 5))
h.face(C, DEEP, H, holes)
# String courses, cornice and the raised middle of the parapet.
for y, t in ((4.62, .1), (5.5, .12), (8.35, .08), (11.3, .08)):
    f.box(C, 0, W, y, y + t, 0, .06, (4,))
f.cornice(C, 0, W, 14.6, H, .42)
f.box(C, 0, W, H - .02, H + .12, -.55, .1)
f.box(C, 3.8, 11.3, H - .35, 16.8, -2.4, -.9, (0,))
f.box(C, 5.9, 8.9, 16.8, 17.15, -2.3, -1.0, (0,))
h.chimneys(C, H)
# The porch, as deep as the plan allows, with its steps and the door far back.
h.door(door, C, D, .65, -.38, frame="sash")
f.box(D, 7.56, 7.59, .7, 3.4, -.38, -.33, (0, 1, 4))
for a, b in ((6.05, 6.7), (8.45, 9.1)):
    f.box(C, a, b, 0, 4.3, 0, .2, (4,))
    f.box(C, a - .05, b + .05, 0, .75, 0, .25, (1, 4))
    f.box(C, a - .05, b + .05, 4.15, 4.35, 0, .25, (4,))
f.box(C, 5.98, 9.17, 4.35, 5.05, 0, .22, (4,))
f.cornice(C, 5.9, 9.25, 5.05, 5.4, .3, .1)
f.box("stone", 6.7, 8.45, DEEP, .2, -.05, .27, (0, 4))
f.box("stone", 6.75, 8.4, .2, .38, -.05, .2, (0, 4))
f.box("stone", 6.8, 8.35, .38, .55, -.38, .12, (0, 4))
# Railings on a dark kerb, with the heads of the basement windows behind them.
for a, b in ((.05, 5.95), (9.2, W - .05)):
    f.box("iron", a, b, 0, .3, .13, .26, (0, 4))
    f.railing("iron", a, b, .3, 1.6, .2, .28)
for c in (1.85, 4.45, 10.1, 12.95):
    f.relief("glass", s.box(c - .5, .4, c + .5, 1.0), .01, .01, "none")
f.box(C, 5.5, 5.6, 1.0, 14.1, 0, .1, (0, 1, 4))
f.box(C, 5.42, 5.68, 14.1, 14.5, 0, .17, (4,))
h.m.beam("iron", f.at(7.4, 17.1, -1.6), f.at(7.4, 21.5, -1.6), .07, .07, f.normal)
# Nobody can look into the room behind the door.
h.m.tris["in"] = []
h.save()
