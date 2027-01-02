from block import *

C, M, D, B = "stucco", "stucco:mid", "stucco:dark", "wood"
h = Block("149", BASE | {C: (0x66a3cc, 0, .85), M: (0x3f7fb4, 0, .85), D: (0x2a568f, 0, .85), B: (0x1d3f86, 0, .6),
                         "green": (0x3f6b35, 0, .8), "stone:pale": (0x8cc2e0, 0, .85)}, [(138, 457, 749, 95)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(532)
h.body(C, head)
top = [h.rect(272, 335, 176, 226)]
mid = h.wins([(248, 292), (339, 386)], 309, 380)
low = h.wins([(246, 290), (339, 386)], 440, 508)
h.face(C, head, H, top + mid + low)
h.glaze(top, C, 2, 1, C, d=-.16)
h.glaze(mid + low, C, 2, 2, None)
# Raised surrounds with keystones and sills.
for w in top + mid + low:
    f.surround(C, w, .14, 0, .06, False)
for w in mid + low:
    x0, y0, x1, y1 = w.bounds
    f.box(M, x0 - .2, x1 + .2, y0 - .14, y0, 0, .12, (4,))
    f.box(C, (x0 + x1) / 2 - .09, (x0 + x1) / 2 + .09, y1 + .06, y1 + .27, 0, .1, (4,))
# Painted shapes in two blues.
wall = s.box(X(188), Y(520), X(420), Y(250)).difference(s.union_all([w.buffer(.15, join_style="mitre") for w in mid + low]))
paint = lambda name, pts, d: f.relief(name, s.Polygon([(X(a), Y(b)) for a, b in pts]).intersection(wall), d, d, "none")
paint(D, [(188, 250), (300, 250), (188, 380)], .006)
paint(M, [(300, 250), (352, 250), (188, 450), (188, 380)], .008)
paint(D, [(420, 330), (420, 420), (330, 520), (260, 520)], .006)
paint(M, [(420, 250), (420, 330), (260, 520), (222, 520)], .008)
# The great blind arch of the top floor.
cx, base, rx = X(303), Y(232), (X(420) - X(188)) / 2
t = np.linspace(0, np.pi, 15)
arc = lambda r, rise: [(cx + r * np.cos(a), base + rise * np.sin(a)) for a in t]
rise = Y(130) - base
outer = s.Polygon(arc(rx, rise))
inner = s.Polygon(arc(rx - .18, rise - .18))
f.relief(C, outer.difference(inner), 0, .09)
f.relief(M, inner.difference(top[0].buffer(.16, join_style="mitre")), .006, .006, "none")
for a, b in ((190, 235), (375, 420)):
    f.relief(D, s.Polygon([(X(a), Y(130)), (X(b), Y(130)), (X(a if a < 300 else b), Y(190))]), .008, .008, "none")
# Cornices and the two pilasters.
f.cornice(D, 0, W, Y(248), Y(222), .25, ends=False)
f.cornice(C, 0, W, Y(122), Y(96), .22, ends=False)
h.parapet(C, H, C)
for a, b in ((150, 184), (422, 449)):
    f.box("stone:pale", X(a), X(b), head, Y(290), 0, .11, (4,))
    f.box(M, X(a) - .08, X(b) + .08, head, head + .22, 0, .16, (4,))
    f.box(C, X(a) - .06, X(b) + .06, Y(290), Y(272), 0, .15, (4,))
    f.box("stone:pale", X(a) - .13, X(b) + .13, Y(272), Y(252), 0, .19, (4,))
    for q in (X(a) - .02, X(b) + .02):
        f.bump(C, q, Y(282), .1, .14, .07, 6)
    f.box(C, X(a), X(b), Y(222), Y(122), 0, .07, (4,))
# Plants on the shop cornice.
f.cornice(B, 0, W, Y(548), Y(532), .16, ends=False)
for a, b in ((214, 286), (320, 392)):
    f.box("iron", X(a), X(b), Y(532), Y(520), .02, .14)
    for k in range(5):
        f.bump("green", X(a) + (k + .5) * (X(b) - X(a)) / 5, Y(514) + .05 * (k % 2), .2, .08, .1, 5)
# The blue shop front.
win = s.box(X(204), Y(696), X(325), Y(594))
door = s.box(X(342), .04, X(410), Y(612))
h.face(B, DEEP, head, [win, door])
h.win(win, B, 4, 1, -.15, None, B, False, "clear")
f.box(B, X(204), X(325), Y(615), Y(609), -.15, -.1)
h.door(door, B, "iron", 0, -.35, False, B)
f.box(B, X(200), X(330), Y(706), Y(697), 0, .09)
for a, b in ((184, 198), (328, 340), (420, 452)):
    f.box(B, X(a), X(b), 0, Y(548), 0, .07, (4,))
f.box("iron", X(428), X(447), Y(672), Y(640), .07, .09)
h.goods(1.0, 3.6, (1.4, 1.9), (M, "stone", "green", "iron"), 8)
h.counter(3.9, 5.7, "stone", "iron")
h.cafe(1.6, -1.0, "iron")
h.cafe(3.0, -1.2, "iron")
h.lights(1.0, 5.6, head - .4, name="sash")
h.pots(X(240), X(320), Y(696) + .02, 2, -.4, "stone", "sash")
h.save()
