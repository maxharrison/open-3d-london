from h6_h6 import *
B, C, D, G = "brick", "stucco", "sash:dark", "sash:green"
h = start("135", {B: (0x8c4630, 0, .9), C: (0xbcb09c, 0, .85), D: (0x26282c, 0, .6), G: (0x2a8a50, 0, .6), "sash:blue": (0x1f3f8a, 0, .6),
                  "sash:cyan": (0x2a90c0, 0, .6), "sash:red": (0x9a3530, 0, .6), "stone:paint": (0xa8b070, 0, .8)}, (125, 310, 595, 135), 9.5)
H = h.H
head = body(h, B, 440, cap=0)
f, X, Y, W = h.f, h.X, h.Y, h.W
ws = [h.rect(171, 233, 308, 386), h.rect(169, 230, 166, 244)]
h.face(B, head, H, ws)
for w in ws:
    h.win(w, B, 3, 2, sill="stone")
    h.lintel(C, w, .14, .04, .06)
f.box(C, X(167), X(234), Y(304), Y(250), 0, .03, (4,))
f.relief("sash", s.Polygon([(X(200), Y(260)), (X(212), Y(277)), (X(200), Y(294)), (X(188), Y(277))]), .04, .04, "none")
f.box(C, 0, W, Y(150), Y(133), 0, .06)
f.cornice(D, 0, W, H - .06, H + .14, .16, ends=False)
# Mansard with its dormer.
f.m.hexa("slate", [f.at(0, H, 0), f.at(W, H, 0), f.at(W, H, -2.5), f.at(0, H, -2.5), f.at(.1, 11.7, -.7), f.at(W - .1, 11.7, -.7), f.at(W - .1, 11.7, -2.5), f.at(.1, 11.7, -2.5)])
f.box(C, X(160), X(244), Y(112), Y(22), -.9, -.15)
f.window(s.box(X(168), Y(106), X(236), Y(30)), -.13, 2, 1, .06, .07)
f.box(D, X(156), X(248), Y(22), Y(12), -.95, -.05)
w1 = shop(h, 154, 272, 586, 462, "stone:paint", 3, "sash")
d1 = door(h, 276, 297, 462, "stone:paint", D, glazed=True)
h.face("stone:paint", DEEP, head, [w1, d1])
f.box("sash:cyan", X(156), X(232), 0, Y(522), -.15, -.12)
board(h, 126, 320, 405, 441, "sash", None)
h.sign("BIG", X(132), X(172), Y(435), Y(414), .095, G, .18)
h.sign("BITE", X(174), X(216), Y(435), Y(418), .095, "sash:cyan", .18)
h.sign("TOBACCO", X(236), X(298), Y(423), Y(413), .095, "sash:blue", .17)
h.sign("SNACK BAR", X(230), X(303), Y(437), Y(426), .095, "sash:blue", .17)
h.awning("sash", X(140), X(298), Y(447), Y(456), .3, .05)
f.box("sash", X(108), X(138), Y(470), Y(447), .02, .14)
store(h, 156, 270, ("sash:red", "sash", "sash:cyan", G), 7)
h.counter(1.8, 3.0)
h.save()
