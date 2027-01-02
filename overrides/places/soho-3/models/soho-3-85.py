from block import *

C, S, IN = "stucco", "stone", "stucco:in"
D = "sash:black"
h = Block("85", BASE | {C: (0xd8d0bc, 0, .85), S: (0xc4b89c, 0, .8), IN: (0xd8cdb4, 0, .8), D: (0x151618, 0, .5),
                        "gold": (0xb8934a, .4, .4), "wood": (0x6a4a30, 0, .7)}, [(537, 1048, 1105, 10)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(830)
h.body(C, head, inner=IN, floor="wood")
rows = [([(600, 690), (775, 852), (927, 996)], 588, 778), ([(598, 686), (773, 850), (925, 995)], 300, 478 - 20),
        ([(600, 682), (775, 848), (930, 992)], 75, 180)]
ups = [h.rect(a, b, y0, y1) for xs, y0, y1 in rows for a, b in xs]
h.face(C, head, H, ups)
for i, w in enumerate(ups):
    x0, y0, x1, y1 = w.bounds
    h.win(w, C, 3, 2, -.16, None)
    f.box("sash", x0, x1, (y0 + y1) / 2 - .04, (y0 + y1) / 2 + .04, -.15, -.11, (4,))
    f.relief(C, w.buffer(.1, join_style="mitre").difference(w), 0, .04)
    f.box(C, x0 - .16, x1 + .16, y1 + .1, y1 + .18, 0, .1)
    if i >= 3:
        f.box(S, x0 - .2, x1 + .2, y0 - .14, y0 - .04, 0, .12)
        for c in (x0 - .1, x1 + .1):
            f.box(S, c - .05, c + .05, y0 - .34, y0 - .14, 0, .08, (1, 4))
h.band(S, 812, .18, .12)
f.row(S, 0, W, W / 6, .22, Y(812) - .3, Y(812) - .09, 0, .08)
h.parapet(C, H)
f.cornice(C, 0, W, H - .3, H - .02, .22, ends=False)
# Ground floor: the black door and two sash windows.
door = s.box(X(592), .1, X(682), Y(895))
wins = [s.box(X(a), Y(1048), X(b), Y(898)) for a, b in ((772, 852), (920, 996))]
h.face(C, DEEP, head, [door, *wins])
h.door(door, C, D, .6, -.25, False, D, "gold")
for c in (570, 702):
    f.box(C, X(c - 16), X(c + 16), 0, Y(888), 0, .1)
    f.box(S, X(c - 20), X(c + 20), Y(900), Y(882), 0, .14)
f.cornice(S, X(540), X(722), Y(878), Y(848), .22)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    h.win(w, C, 1, 2, -.16, S)
    f.cornice(S, x0 - .2, x1 + .2, y1 + .25, y1 + .45, .14)
f.box("gold", X(617), X(658), Y(1070), Y(1062), -.2, -.17)
h.sign("35", X(620), X(655), Y(1003), Y(985), -.2, "gold", .16)
f.railing("iron", X(700), W - .02, .02, 1.1, .12, .15)
f.box("iron", W - .16, W - .08, 0, H - .3, 0, .1)
h.save()
