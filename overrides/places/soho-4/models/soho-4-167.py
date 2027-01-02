from block import *

C, M, D, K = "stucco", "stucco:mid", "stucco:dark", "wood"
h = Block("167", BASE | {C: (0x66a3cc, 0, .85), M: (0x3f7fb4, 0, .85), D: (0x2a568f, 0, .85), K: (0x1b222b, 0, .55),
                         "green": (0x2f6b38, 0, .7), "stone:pale": (0x8cc2e0, 0, .85)}, [(120, 432, 849, 170)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(622)
h.body(C, head)
top = [h.rect(237, 316, 244, 292)]
mid = h.wins([(194, 239), (305, 350)], 383, 456)
low = h.wins([(195, 240), (306, 352)], 527, 598)
h.face(C, head, H, top + mid + low)
h.glaze(top, C, 2, 1, C, d=-.16)
h.glaze(mid + low, C, 2, 2, None)
for w in top + mid + low:
    f.surround(C, w, .11, 0, .06, False)
for w in mid + low:
    x0, y0, x1, y1 = w.bounds
    f.box(M, x0 - .16, x1 + .16, y0 - .13, y0, 0, .12, (4,))
for w in mid:
    x0, _, x1, y1 = w.bounds
    f.box(C, (x0 + x1) / 2 - .08, (x0 + x1) / 2 + .08, y1 + .06, y1 + .25, 0, .1, (4,))
wall = s.box(X(146), Y(610), X(405), Y(352)).difference(s.union_all([w.buffer(.12, join_style="mitre") for w in mid + low]))
paint = lambda name, pts, d: f.relief(name, s.Polygon([(X(a), Y(b)) for a, b in pts]).intersection(wall), d, d, "none")
paint(D, [(240, 352), (320, 352), (405, 450), (405, 540)], .006)
paint(M, [(160, 352), (240, 352), (405, 540), (405, 610), (380, 610)], .008)
paint(D, [(405, 500), (405, 610), (340, 610)], .01)
paint(M, [(146, 440), (146, 530), (220, 610), (290, 610)], .006)
# The blind arch of the top floor.
cx, base, rx = X(272), Y(298), (X(395) - X(150)) / 2
t = np.linspace(0, np.pi, 15)
arc = lambda r, rise: [(cx + r * np.cos(a), base + rise * np.sin(a)) for a in t]
rise = Y(206) - base
outer, inner = s.Polygon(arc(rx, rise)), s.Polygon(arc(rx - .14, rise - .15))
f.relief(C, outer.difference(inner), 0, .09)
f.relief(M, inner.difference(top[0].buffer(.12, join_style="mitre")), .006, .006, "none")
for a, b in ((150, 195), (350, 395)):
    f.relief(D, s.Polygon([(X(a), Y(208)), (X(b), Y(208)), (X(a if a < 270 else b), Y(262))]), .008, .008, "none")
f.cornice(D, 0, W, Y(345), Y(306), .3, ends=False)
f.cornice(C, 0, W, Y(198), Y(174), .2, ends=False)
h.parapet(C, H, C)
for a, b in ((124, 150), (398, 426)):
    f.box("stone:pale", X(a), X(b), head, Y(374), 0, .1, (4,))
    f.box(C, X(a) - .05, X(b) + .05, Y(374), Y(362), 0, .14, (4,))
    f.box(C, X(a) - .08, X(b) + .08, Y(362), Y(347), 0, .18, (4,))
    f.box(C, X(a), X(b), Y(306), Y(198), 0, .07, (4,))
    for q in (X(a), X(b)):
        f.bump(C, q, Y(370), .08, .12, .06, 6)
# Plants over the shop.
f.cornice(D, 0, W, Y(635), Y(620), .16, ends=False)
for a, b in ((170, 240), (295, 368)):
    f.box("iron", X(a), X(b), Y(621), Y(610), .02, .14)
    for k in range(5):
        f.bump("green", X(a) + (k + .5) * (X(b) - X(a)) / 5, Y(604) + .05 * (k % 2), .17, .08, .1, 5)
# The dark shop front with the blue pier, the door 9-11 and the window.
door = s.box(X(176), .04, X(205), Y(722))
w1 = s.box(X(226), Y(822), X(316), Y(704))
w2 = s.box(X(324), Y(822), X(420), Y(704))
h.face(K, DEEP, head, [door, w1, w2])
h.door(door, K, "sash", .35, -.3, True, K)
for w in (w1, w2):
    h.win(w, K, 2, 1, -.16, None, "iron", False, "clear")
f.box(M, X(120), X(168), 0, Y(645), 0, .07, (4,))
for y in (720, 750, 780, 810):
    f.box(C, X(120), X(168), Y(y) - .04, Y(y), .07, .09, (4,))
f.box(M, X(210), X(222), 0, Y(695), 0, .07, (4,))
f.box(K, X(168), X(432), Y(672), head - .05, 0, .08)
House.sign(h, "PIZZA PILGRIMS", X(245), X(402), Y(664), Y(644), .07, "sash", .16)
h.awning("green", X(170), X(430), Y(674), Y(694), .7, .2)
f.box("sash", X(172), X(209), Y(716), Y(696), 0, .05)
House.sign(h, "9-11", X(177), X(204), Y(713), Y(699), .04, "iron", .15)
h.goods(1.2, 3.9, (1.4, 1.9), (M, "stone", C, "sash"), 7)
h.counter(1.8, 3.8, "stone", "iron")
h.cafe(1.9, -.9)
h.cafe(3.3, -1.1)
h.lights(1.2, 4.0, head - .5, name="sash")
h.keep = ("stone:pale",)
h.save()
