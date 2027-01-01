from block import *
B, G, IN = "brick", "stucco:green", "stucco:in"
h = Block("60", BASE | {B: (0x574a40, 0, .9), "stone:dull": (0x8c8274, 0, .9), G: (0x1f4e36, 0, .6), "stucco:black": (0x1c211f, 0, .6),
                        IN: (0xb8905c, 0, .8), "wood": (0x6e4428, 0, .7), "gold": (0xd8bc74, .3, .4)}, [(173, 430, 700, 30)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
K = "stucco:black"
head = Y(492)
h.body(B, head, inner=IN, floor="wood")
rows = [h.wins([(219, 269), (325, 377)], 107, 162), h.wins([(220, 268), (324, 375)], 237, 315), h.wins([(221, 269), (322, 373)], 380, 473)]
flat = [w for r in rows for w in r]
h.face(B, head, H, flat)
for k, r in enumerate(rows):
    h.glaze(r, B, 2 + (k > 0), 2 if k == 0 else 4, "sash")
    for w in r:
        h.lintel("stone:dull", w, .26, .025, .08)
h.parapet(B, H)
f.box("sash", X(179), X(218), Y(470), Y(449), 0, .03)
w1 = s.box(X(194), Y(634), X(224), Y(568))
w2 = s.box(X(228), Y(634), X(278), Y(566))
w3 = s.box(X(298), Y(634), X(334), Y(566))
door = s.box(X(350), .05, X(395), Y(566))
h.face(K, DEEP, head, [w1, w2, w3, door], .02)
for w in (w1, w2, w3):
    h.shopwin(w, K, 1, "wood" if w is not w2 else K)
h.door(door, K, K, .35, -.18, True, K)
f.box(K, 0, W, head - .05, head + .15, 0, .12)
# Green awning with the name on its slope.
x0, x1 = X(188), X(440)
top, low, out = Y(496), Y(566), .6
h.awning(G, x0, min(x1, W), top, low, out, .06)
f.box(G, x0, min(x1, W), low - .34, low, out - .025, out)
House.sign(h, "Q BEEF NOODLES", X(240), X(392), low - .27, low - .06, out, "gold", .17)
for px in (178, 235, 296, 354, 413):
    h.lamp(px, 480, "sash")
h.cafe(X(250), -.9)
h.cafe(X(385), -1.3)
h.goods(.6, W - .6, (1.5, 2.0), ("sash", "gold", "wood"), 6)
h.lights(.4, W - .4, 2.35, -.9, 4, "gold")
h.chimneys(B, H)
h.keep = (G,)
h.save()
