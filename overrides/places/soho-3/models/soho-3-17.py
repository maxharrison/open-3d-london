from big_r1 import *

B, C, K, W2, Q = "brick", "stucco", "sash:black", "wood", "stone"
h = Big("17", BASE | {B: (0x70483d, 0, .9), "brick:pale": (0x8f6351, 0, .9), C: (0xe2dccf, 0, .8), K: (0x202225, 0, .5), W2: (0x4a2a22, 0, .6),
                      Q: (0xb9ab90, 0, .85), "gold": (0xb88a3c, .4, .4), "lamp": (0xffc060, 0, .4)},
        {"a": ("17a", "17a", 35, 1680), "b": ("17b", "17b", 165, 1045), "c": ("17c", "17c", 148, 877)})
L, T, F = 13.7, 16.4, 15.0
k0 = h.use("a") and h.X(475)
h.mass([(h.zone("b", -9, 40, -2, 3), F - .3, C, "slate"), (h.zone("a", -5, k0, -2, 9.4), L - .3, B, "slate"), (h.zone("a", k0, 60, -2, 11), T - .3, B, "slate"), (None, 15.5, B, "slate")])
# Archer Street, the back.
f = h.use("a")
X, W = h.X, h.W
Y = lambda p: (950 - p) / 50 * .89
ws = [h.R(a, b, Y(c), Y(d)) for a, b in ((112, 174), (360, 420)) for c, d in ((330, 248), (530, 425), (708, 600))] + [h.R(300, 322, 1.2, 2.5)]
doors = [h.R(117, 165, 0, 3.2), h.R(370, 440, 0, 2.3)]
big = [h.R(812, 946, 0, 3.1)]
side = [h.R(633, 670, Y(640), Y(568)), h.R(1467, 1503, Y(640), Y(575)), h.R(1577, 1650, 0, 2.5)]
h.face(B, DEEP, L, ws[6:] + doors, 0, 0, k0)
arches = [h.arch(a, b, 8.35, 13.1, 7) for a, b in ((550, 751), (845, 1042), (1132, 1326), (1415, 1617))]
h.face(B, DEEP, T, big + side + arches, 0, k0, W)
for w in ws:
    h.pane(w, "sash", 2 if w.area > 1 else 1, 2, -.1, sill="sash", flush=w is not ws[6])
for w in arches:
    f.reveal(B, w, -.2, 0)
    f.relief("brick:pale", w, -.2, -.2, "none")
for d in doors:
    h.leaves(d, B, K, 1, glass=None)
for a, b in ((325, 366), (442, 482)):
    f.box(W2, X(a), X(b), 0, 2.25, .0, .08, (4,))
f.box("lamp", X(336), X(417), 3.5, 3.85, 0, .12, (4,))
f.box(K, X(365), X(450), 2.35, 2.9, 0, .05, (4,))
for d in side:
    h.leaves(d, B, K, 1, glass=None)
h.leaves(big[0], B, K, 1, glass=None)
for k in range(1, 5):
    f.box("iron", big[0].bounds[0], big[0].bounds[2], k * .6, k * .6 + .04, -.24, -.21, (0, 1, 3, 4, 5))
f.cornice(Q, 0, k0 - .1, 10.1, 10.7, .5)
f.box(B, 0, k0, L, L + .08, -.45, .06)
for y, t, o in ((13.75, .15, .1), (14.5, .2, .12), (14.95, .25, .15), (16.35, .1, .1)):
    f.box(B, k0, W, y, y + t, 0, o, (4,))
f.box(Q, k0, W, T, T + .08, -.45, .1)
f.box(K, k0, W, 7.0, 7.08, 0, .08, (4,))
f.box(K, 0, W, 3.9, 3.96, 0, .06, (4,))
for a in (257, 342, 470):
    f.box(K, X(a), X(a) + .14, .1, 10.1 if a < 400 else T, 0, .14, (0, 1, 4))
for a, b in ((555, 700), (1435, 1650)):
    f.box(K, X(a), X(b), 5.35, 5.5, 0, 1.0)
    f.railing(K, X(a), X(b), 5.5, 6.4, .98, .32)
    for q in (X(a) + .03, X(b) - .03):
        f.box(K, q - .03, q + .03, 5.1, 5.35, 0, .7, (1, 2, 4))
h.flue(B, "a", X(235), X(340), .5, 1.6, L - .5, 15.0, 3)
# Rupert Street.
f = h.use("c")
X, W = h.X, h.W
Y = lambda p: (850 - p) / 50 * 1.13
t = 1.13
ws = [h.R(203, 238, Y(513), Y(385)), h.R(296, 333, Y(452), Y(363)), h.R(392, 430, Y(446), Y(357)), h.R(392, 430, Y(590), Y(522))]
ws += [h.R(a, b, Y(c), Y(d)) for a, b in ((577, 620), (675, 718), (776, 820)) for c, d in ((370, 308), (510, 430), (638, 560))]
ws += [h.R(a, b, 1.75, 3.5) for a, b in ((580, 622), (675, 720), (776, 820))]
ws += [h.R(500, 528, Y(c), Y(d)) for c, d in ((470, 426), (572, 524), (670, 626))]
rnd = [h.oculus(X(c), 4.3, .4, B, None, 8) for c in (222, 411)]
ent = [h.R(a, b, 0, 2.9) for a, b in ((188, 215), (243, 280), (303, 343), (362, 408), (420, 472))]
h.face(B, DEEP, L, rnd + ent)
for w in ws:
    h.pane(w, "sash", 2, 1, -.1, sill="sash", flush=True)
for w in rnd:
    h.pane(w, B, 1, 1, -.1, sill=None)
for w in ent:
    h.leaves(w, C, K, 1, -.5, low=1.1, top=.5)
f.relief(C, s.box(X(150), 0, X(490), 3.4).difference(s.union_all(ent)), 0, .05)
for a, b in ((150, 188), (215, 243), (280, 303), (343, 362), (408, 420), (472, 490)):
    f.box(K, X(a), X(b), 0, .75, .05, .08, (0, 4))
f.box(C, X(273), X(354), Y(611), Y(508), 0, .08, (4,))
f.relief(C, s.Polygon([(X(285), 4.0), (X(341), 4.0), (X(333), 4.6), (X(293), 4.6)]), 0, .1)
for word, a, b, y in (("APOLLO", 168, 237, 6.05), ("THEATRE", 168, 248, 5.4)):
    f.box("sash", X(a), X(b), y, y + .42, 0, .04, (4,))
    h.sign(word, X(a) + .08, X(b) - .08, y + .07, y + .35, .04, K, .17)
h.awning("slate", 0, X(810), 3.95, 3.6, 1.8, .18)
f.cornice(Q, X(452), W + .1, 10.1, 10.7, .5)
f.box(B, 0, W, L, L + .08, -.45, .06)
f.box(Q, X(490), W, 0, .6, 0, .06, (4,))
for q in range(5):
    f.box(Q, W - (.45 if q % 2 else .3), W, .7 + q * 1.9, 1.6 + q * 1.9, 0, .03, (4,))
for a in (490, 551, 650, 750):
    f.box(K, X(a), X(a) + .12, .1, 12.5, 0, .14, (0, 1, 4))
h.flue(B, "c", X(470), X(550), .1, 1.0, L - .4, 15.0, 3)
h.flue(B, "c", W - .9, W - .1, .6, 2.4, L - .4, 15.2, 2)
# Shaftesbury Avenue, the white front.
f = h.use("b")
X, W = h.X, h.W
tower = [h.R(a, b, y0, y1) for a, b in ((222, 250), (290, 318), (882, 914), (948, 980)) for y0, y1 in ((10.0, 11.4), (7.2, 8.7))]
tower += [h.R(a, b, 5.4, 6.4) for a, b in ((222, 250), (290, 318))]
mid = [h.R(a, b, 9.7, 11.0) for a, b in ((474, 516), (600, 642), (724, 768))] + [h.R(a, b, 7.0, 8.4) for a, b in ((474, 516), (600, 642), (724, 768))]
ground = [h.R(430, 468, 0, 2.9), h.R(580, 815, 0, 2.9), h.R(858, 905, 0, 2.6), h.R(165 + 15, 250, .5, 2.5), h.R(272, 320, .5, 2.5)]
h.face(C, DEEP, F, tower + mid + ground)
for w in tower:
    h.pane(w, C, 2, 2, -.15, sill=None)
    x0, y0, x1, y1 = w.bounds
    f.box(C, x0 - .15, x1 + .15, y1 + .12, y1 + .3, 0, .14, (4,))
for w in mid:
    h.pane(w, C, 2, 2, -.15, sill=None)
    x0, y0, x1, y1 = w.bounds
    f.box(C, x0 - .2, x1 + .2, y1 + .1, y1 + .28, 0, .18, (4,))
    if y0 < 8:
        f.gable(C, x0 - .35, x1 + .35, y1 + .28, .7, 0, .25)
# Oval niches beside the middle.
for c in (375, 840):
    f.relief(Q, h.oculus(X(c), 9.9, .3, C, None, 8), .02, .02, "none")
    f.relief(C, s.Polygon([(X(c) - .4, 9.0), (X(c) + .4, 9.0), (X(c), 8.6)]), 0, .12)
for c in (840, 1020):
    f.box(Q, X(c) - .14, X(c) + .14, 7.2, 8.2, 0, .04, (4,))
f.box(C, X(385), X(800), 6.05, 7.0, 0, 1.2)
f.box(C, X(380), X(805), 6.9, 7.05, 0, 1.3)
for c in (430, 510, 590, 670, 750):
    f.box(C, X(c) - .12, X(c) + .12, 5.6, 6.05, 0, .15, (1, 3, 4, 5))
f.box(C, 0, W, 12.7, 12.85, 0, .1, (4,))
h.sign("APOLLO THEATRE", X(440), X(745), 13.05, 13.6, .01, "gold", .15)
f.cornice(C, 0, W, 13.9, F, .6)
f.row(C, 0, W, 1.3, .4, 14.0, 14.35, .1, .4)
# Attic with round windows, and a curved gable over each end.
at = [h.oculus(X(c), 15.95, .45, C, C, 7) for c in (494, 620, 745)]
h.face(C, F, 16.9, at, -.3, X(345), X(820))
for w in at:
    f.reveal(C, w, -.5, -.3)
    f.relief("glass", w, -.45, -.45, "none")
f.box(C, X(345), X(820), 16.9, 17.1, -.8, -.1)
f.box(C, X(345), X(820), F - .3, 16.9, -1.6, -.74, (0,))
for a, b in ((165, 345), (820, 1045)):
    a, b = max(X(a), 0), min(X(b), W)
    c = (a + b) / 2
    u = np.linspace(0, np.pi, 7)
    dome = s.Polygon([(a, F), *[(c - (b - a) / 2 * np.cos(q), F + .9 + 2.4 * np.sin(q)) for q in u], (b, F)])
    o = h.oculus(c, 15.9, .5, C)
    f.relief(C, dome.difference(o), 0, 0, "none")
    f.relief(C, dome, -2.5, 0, "all", False)
    f.relief(C, dome.difference(dome.buffer(-.3, join_style="mitre")).intersection(s.box(0, F + .9, W, 99)), 0, .25)
    f.relief(C, o.buffer(.16, join_style="mitre").difference(o), 0, .1)
    f.reveal(C, o, -.25, 0)
    f.relief("glass", o, -.25, -.25, "none")
    for q in (-1, 1):
        for y, r in ((15.8, .5),):
            f.bump(C, c + q * (1.0 - (y - 15.5) * .2), y, r, 0, .3, 5)
# Dark canopy.
f.box(K, 0, W, 4.0, 4.5, 0, 2.2)
for k, (a, b, y) in enumerate(((330, 830, 4.72), (400, 760, 4.9))):
    f.box(K, X(a), X(b), 4.5 if k == 0 else 4.72, y, 0, 2.0 - k * .2, (0, 4))
for c in (168, 1035):
    q = min(max(X(c), .1), W - .1)
    f.m.beam("iron", f.at(q, 2.6, 0), f.at(q, 4.0, 1.5), .08, .08, [0, 1, 0])
h.leaves(ground[1], C, W2, 8, -.4, low=1.7, top=.8)
h.leaves(ground[0], C, W2, 1, -.4, low=1.7, top=.8)
h.leaves(ground[2], C, W2, 1, -.25, None)
for w in ground[3:]:
    h.pane(w, C, 1, 1, -.35, sash=K, glass=K, sill=None)
for a, b in ((475, 560), (920, 1025)):
    f.box("gold", X(a), X(b), .55, 2.35, 0, .05, (4,))
    f.box(K, X(a) + .07, X(b) - .07, .62, 2.28, .05, .07, (0, 1, 3, 4, 5))
# The large advert stays a plain board.
q0, q1 = X(415), X(685)
f.m.hexa(K, [f.at(q0, 7.3, .3), f.at(q0, 7.3, 2.6), f.at(q0 + .3, 7.3, 2.6), f.at(q1, 7.3, .3), f.at(q0, 12, .3), f.at(q0, 12.2, 2.6), f.at(q0 + .3, 12.2, 2.6), f.at(q1, 11, .3)])
h.save()
