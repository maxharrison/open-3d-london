from lib_h9 import *

B, P, G = "brick", "stucco", "stucco:grey"
h = Block("214", mats({B: (0x897250, 0, .9), P: (0xd8d6ce, 0, .85), G: (0xbfc2bd, 0, .75), "wood": (0xc9a878, 0, .7)}), [(130, 445, 790, 135)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(628)
h.body(B, head, inner=IN, floor="wood")
top = h.wins([(178, 247), (310, 382)], 190, 272)
seg = lambda a, b, spring, apex, low, n=8: s.Polygon([(X(a), Y(low)), (X(b), Y(low))] + [
    (X(b + (a - b) * q), Y(spring - (spring - apex) * np.sin(np.pi * q) ** .8)) for q in np.linspace(0, 1, n + 1)])
mid = [seg(178, 249, 347, 333, 415), seg(310, 383, 345, 328, 413)]
big = seg(156, 418, 522, 489, 579, 12)
h.face(B, Y(435), H, top + mid)
for w in top:
    h.win(w, B, 1, 2, -.15, "stone")
    f.surround(P, w, .11, 0, .035, False)
for w in mid:
    h.win(w, B, 1, 2, -.15, "stone")
    f.surround(P, w, .13, 0, .04, False)
    x0, _, x1, y1 = w.bounds
    f.box(P, (x0 + x1) / 2 - .08, (x0 + x1) / 2 + .08, y1, y1 + .27, 0, .07)
d0, d1 = h.rect(161, 206, 688, 790), h.rect(379, 422, 680, 790)
shops = h.wins([(218, 262), (268, 315), (320, 365)], 685, 781)
lights = h.wins([(159, 205), (218, 262), (268, 315), (320, 365), (378, 420)], 648, 677)
h.face(P, Y(590), Y(435), [big])
h.face(G, DEEP, Y(590), [d0, d1, big] + shops + lights)
h.win(big, P, 6, 2, -.18, None, "sash", False)
for a in (238, 332):
    f.box("sash", X(a), X(a + 10), Y(579), Y(492), -.18, -.11)
f.relief("stone", big.buffer(.07, join_style="mitre").difference(big).intersection(s.box(0, Y(560), W, 99)), 0, .04)
f.cornice("stone", 0, W, Y(446), Y(430), .12, ends=False)
f.cornice("stone", 0, W, Y(600), Y(582), .12, ends=False)
for a, b in ((133, 153), (423, 443)):
    f.box(P, X(a), X(b), Y(590), Y(446), 0, .05)
    f.box("stone", X(a) - .03, X(b) + .03, Y(612), Y(578), .05, .14)
    f.box(P, X(a), X(b), 0, Y(612), 0, .06)
f.box("sash:dark", X(390), X(430), Y(492), Y(461), 0, .06)
f.box("sash", X(392), X(428), Y(486), Y(466), .06, .065)
f.cornice(P, 0, W, H - .25, H, .14, ends=False)
h.parapet(B, H)
for w in lights:
    h.win(w, G, 3, 2, -.1, None, "sash", False)
h.door(d0, G, "sash", 0, -.2, True)
h.door(d1, G, "sash", 0, -.2, False)
for w in shops:
    h.shopwin(w, G, 1, "sash")
    x0, y0, x1, _ = w.bounds
    f.box(G, x0, x1, 0, y0, -.16, -.12)
h.goods(1.2, W - 1.3, (.9,), ("wood", "sash", "iron"), 5, -1.6)
for c in (240, 290, 343):
    f.box("iron", X(c) - .015, X(c) + .015, 0, 1.6, -.8, -.77, (0, 1))
    f.box("wood", X(c) - .2, X(c) + .2, .8, 1.55, -.85, -.72)
h.lights(.8, W - .8, 2.3, -1.0, 4)
f.box("iron", X(122), X(128), 0, Y(170), 0, .12)
h.save()
