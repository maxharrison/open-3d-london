from common import *

B, L, A, C, D = "brick", "brick:low", "brick:arch", "stucco", "iron:dark"
h = House("10", BASE | {B: (0x9a8c62, 0, .9), L: (0x6c5e46, 0, .9), A: (0x584a38, 0, .9), C: (0xe4e2da, 0, .85),
                        D: (0x1a1c1e, .2, .5), "green": (0x36503a, 0, .6)}, (210, 1345, 900, -128, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(-128), Y(500)
h.shell(B, Y(690), H)
cols = [(295, 357), (470, 526), (562, 620), (912, 967), (1021, 1077), (1192, 1254)]
rows = [(733, 832), (533, 628), (336, 420), (144, 240), (-48, 44)]
wins = [(h.rect(a, b, y0, y1), a > 900 and y0 > 700) for y0, y1 in rows for a, b in cols]
bay = [h.rect(708, 812, y0, y1) for y0, y1 in ((385, 478), (188, 268), (-22, 60))]
porch, over = h.rect(678, 870, 660, 900), h.rect(714, 806, 558, 652)
door = f.opening((X(722) + X(808)) / 2, (X(808) - X(722)) / 2, .05, Y(752), True, 6)
holes = [w for w, _ in wins] + bay + [over, door]
h.face(L, DEEP, Y(497), holes)
h.face(B, Y(497), H, holes)
for i, (w, dark) in enumerate(wins):
    x0, y0, x1, y1 = w.bounds
    wall = L if y1 < Y(497) else B
    f.reveal(D if dark else "sash", w, -.14, 0)
    f.relief("glass", w, -.14, -.14, "none")
    f.box(D if dark else "sash", x0, x1, (y0 + y1) / 2 - .03, (y0 + y1) / 2 + .03, -.14, -.11, (0, 1, 2, 3, 4))
    f.box(A, x0 - .06, x1 + .06, y0 - .12, y0, 0, .07, (0, 3, 4, 5, None))
    f.box(A, x0 - .1, x1 + .1, y1 + .05, y1 + .3, 0, .04, (0, 3, 4, 5, None))
for w in bay:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 3, 2, -.12, "iron")
    f.box(A, x0 - .12, x1 + .12, y1 + .05, y1 + .34, 0, .06, (4,))
for py, m in ((497, A), (272, A), (74, A), (742, A)):
    for a, b in ((210, 678), (870, 1345)) if py > 700 else ((210, 1345),):
        f.box(m, X(a), X(b), Y(py) - .05, Y(py) + .05, 0, .05, (0, 4))
# The white porch and the window over it.
f.relief(C, porch.difference(door), -.02, .09)
f.reveal(C, door, -.6, 0)
f.box(D, X(722), X(808), .04, Y(752), -.62, -.6, (0,))
for a, b in ((678, 722), (808, 870)):
    f.box(D, X(a), X(b), 0, Y(870), .09, .12)
h.sign("ARCHERS'", X(732), X(798), Y(726), Y(713), .09, D, .14)
h.sign("CHAMBERS", X(724), X(806), Y(743), Y(730), .09, D, .14)
f.box("stone", X(722), X(808), -.1, .08, -.6, .1)
f.box(C, X(668), X(882), Y(668), Y(655), 0, .15)
hood = s.Polygon([(X(692), Y(655)), (X(848), Y(655)), (X(835), Y(620)), (X(835), Y(535)), (X(790), Y(522)), (X(735), Y(522)),
                  (X(695), Y(540)), (X(708), Y(620))])
f.relief(C, hood.difference(over), -.02, .07)
h.win(over, C, 4, 2, -.1, None)
for a, py in ((292, 618), (280, 628), (470, 612), (285, 425)):
    f.box("green", X(a), X(a + 55), Y(py), Y(py) + .22, .05, .14, (0, 4))
f.box("iron", X(196), X(206), 0, H, 0, .1)
h.parapet(B, H)
h.chimneys(B, H)
h.save()
