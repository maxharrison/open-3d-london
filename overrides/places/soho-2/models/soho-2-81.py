from block import *

B, ST, W_, IN = "brick", "stucco", "wood", "stucco:in"
h = Block("81", BASE | {B: (0x7c5242, 0, .9), ST: (0xc4bdae, 0, .85), W_: (0x86562f, 0, .7), IN: (0xb8905c, 0, .8),
                        "lamp": (0xffb050, 0, .4)}, [(170, 990, 878, 48)])
f, X, Y, W = h.f, h.X, h.Y, h.W
H = Y(48)
head = Y(690)
h.shell(B, head, H, inner=IN, floor=W_)
cols = [(297, 346), (387, 436), (477, 527), (569, 619), (661, 711), (755, 805), (865, 915)]
wins = [h.rect(a, b, y0, y1) for y0, y1 in ((133, 197), (278, 355), (431, 508), (583, 660)) for a, b in cols]
h.face(B, head, H, wins)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    c = (x0 + x1) / 2
    f.reveal(B, w, -.13, 0)
    f.relief("glass", w, -.13, -.13, "none")
    f.relief("sash", w.difference(w.buffer(-.07, join_style="mitre")), -.11, -.11, "none")
    f.relief("sash", s.box(c - .03, y0 + .07, c + .03, y1 - .07), -.11, -.11, "none")
    f.relief(ST, s.box(x0 - .04, y0 - .09, x1 + .04, y0), .03, .03, "none")
h.parapet(B, H)
vent = s.box(X(218), .05, X(280), Y(745))
entry = s.box(X(284), .05, X(522), Y(747))
win = s.box(X(570), .05, X(805), Y(747))
door = s.box(X(852), .05, X(900), Y(745))
h.face(ST, DEEP, head, [vent, entry, win, door], .03)
f.box(ST, 0, W, head - .1, head, .02, .09)
h.door(vent, ST, W_, 0, -.15, False, W_)
for k in range(2):
    f.box("iron", X(220), X(278), Y(768) + k * .13, Y(768) + k * .13 + .06, -.1, -.06, (0, 4))
h.door(door, ST, W_, .55, -.18, True, W_)
# Timber screens with panes, the middle of the entry open.
for shape, cuts, gap in ((entry, (320, 357, 455, 488), (357, 455)), (win, (617, 665, 712, 758), None)):
    x0, y0, x1, y1 = shape.bounds
    f.reveal(ST, shape, -.15, .03)
    pane = s.box(x0, .65, x1, y1)
    if gap:
        pane = pane.difference(s.box(X(gap[0]), 0, X(gap[1]), Y(768)))
    f.relief("clear", pane, -.15, -.15, "none")
    for a, b in ((x0, X(gap[0])), (X(gap[1]), x1)) if gap else ((x0, x1),):
        f.box(W_, a, b, .05, .65, -.17, -.1, (0,))
    for p in [x0 + .04, x1 - .04] + [X(c) for c in cuts]:
        f.box(W_, p - .045, p + .045, .05, y1, -.16, -.09, (0, 1, 4))
    for z in (y1 - .04, Y(768)):
        f.box(W_, x0, x1, z - .05, z + .05, -.16, -.09, (4,))
for a in (190, 548, 830):
    f.box("lamp", X(a) - .07, X(a) + .07, Y(780), Y(760), .03, .12, (4,))
h.goods(1.5, 7.0, (1.6,), ("sash", "lamp", W_), 1)
h.table(3.0, -1.0, W_)
h.chimneys(B, H)
h.save()
