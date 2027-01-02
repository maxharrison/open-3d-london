from block import *

U, P, D = "stucco:blue", "stucco:pale", "slate"
h = Block("118", BASE | {U: (0x7f9bb8, 0, .85), P: (0xd5dadd, 0, .8), "sash:blue": (0x1f43b0, 0, .5), 
                         "sash": (0xe8e8e2, 0, .6), "wood": (0x7a5a3a, 0, .7), "green": (0x46622a, 0, .9), 
                         }, [(160, 397, 650, 60)])
S, R = "sash:blue", "wood"
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(465)
h.body(U, head, floor="slate")
attic = h.wins([(232, 270), (278, 317)], 90, 138)
arch = f.opening(X(281), (X(311) - X(251)) / 2, Y(288), Y(150), True, 12)
bay = s.box(X(258), Y(398), X(317), Y(355))
h.face(U, head, H, attic + [arch, bay])
for w in attic:
    h.win(w, U, 2, 2, -.14, "stone")
    f.relief(P, w.buffer(.1, join_style="mitre").difference(w), 0, .05)
h.win(arch, U, 2, 3, -.18, None)
f.relief(P, arch.buffer(.2, join_style="mitre").difference(arch).intersection(s.box(0, Y(290), W, 99)), 0, .07)
f.box(P, X(277), X(285), Y(158), Y(145), .07, .12, (4,))
f.box(P, X(252), X(311), Y(215), Y(207), -.17, -.08)
for a in (226, 318):
    f.column(P, X(a), Y(290), Y(205), .09, .05, sides=8)
    f.box(P, X(a) - .16, X(a) + .16, Y(205), Y(190), 0, .12, (4,))
h.win(bay, U, 3, 1, -.16, None)
for a in (238, 325):
    f.box(P, X(a), X(a + 13), Y(405), Y(352), 0, .1, (4,))
# The panelled apron under the arched window.
f.box(P, X(224), X(338), Y(348), Y(292), 0, .09, (4,))
for a in (232, 265, 300):
    f.box(D, X(a), X(a + 22), Y(322), Y(308), .09, .095, (4,))
f.cornice(P, X(218), X(344), Y(352), Y(340), .15)
f.cornice(P, X(218), X(344), Y(296), Y(285), .15)
h.band(P, 170, .16, .06)
h.band(P, 72, .14, .08)
f.cornice(D, 0, W, H - .15, H + .25, .16, ends=False)
# The blue shop.
top = Y(465)
d1 = s.box(X(213), .05, X(239), Y(508))
win = s.box(X(247), Y(603), X(327), Y(508))
d2 = s.box(X(340), .05, X(373), Y(527))
h.face(S, DEEP, top, [d1, win, d2], .02)
h.door(d1, S, S, .3, glazed=True, frame=S)
h.door(d2, S, S, frame=S, knob="stone")
h.shopwin(win, S, 1, S)
f.box(S, X(244), X(330), Y(628), Y(607), .02, .07, (4,))
for a in (163, 207, 331, 381):
    f.box(S, max(X(a), 0), min(X(a + 13), W), 0, Y(495), .02, .09, (0, 4))
f.cornice(S, 0, W, Y(497), Y(489), .14, ends=False)
f.box(S, 0, W, Y(489), top, .02, .1)
h.sign("HAPPY SOCKS", X(196), X(362), Y(487), Y(470), .11, "sash", .19)
# The plants and the lantern.
for k in range(12):
    c = .15 + k * (W - .3) / 11
    f.bump("green", c, Y(440) + .16 * ((k * 5) % 3 - 1), .33 + .07 * (k % 3), 0, .14, 6)
    if k % 2:
        f.bump("green", c - .2, Y(405), .28, -.02, .14, 5)
f.beam("iron", (X(390), Y(380)), (X(352), Y(305)), .04, .04, .08)
f.box("iron", X(340), X(372), Y(290), Y(282), 0, .15)
f.lathe("sash", X(356), .07, [(.08, Y(282) - .55), (.15, Y(282))], 4)
for k, n in enumerate(("sash", R, "stone", S, R, "sash")):
    c = 1.9 + k * .27
    f.box(n, c - .1, c + .1, Y(603), Y(603) + .25 + .07 * (k % 3), -.7, -.5)
f.box("sash", 2.0, 2.9, 1.65, 2.05, -.5, -.47)
h.goods(.5, 4.1, (1.0, 1.6, 2.1), ("sash", R, "stone", S, "green"), 10)
h.lights(.6, 4.0, 2.5, -.8, 3, "sash")
h.chimneys(U, H)
h.save()
