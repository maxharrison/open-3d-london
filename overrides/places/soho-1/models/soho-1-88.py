from mine_h4 import *

B, IN, K, BL = "brick", "stucco:in", "sash:black", "sash:blue"
h = Block("88", BASE | {B: (0x74613f, 0, .9), IN: (0x8a3a38, 0, .8), K: (0x17181b, 0, .5), BL: (0x1f62b8, 0, .5), "wood": (0x6e4428, 0, .7),
                        "red": (0xd03030, 0, .5), "green": (0x30b060, 0, .6), "lamp": (0xff6050, 0, .4)},
          [(143, 412, 740, 127)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(550)
h.body(B, head, inner=IN, floor="wood")
rows = [rects(h, [(195, 249), (307, 362)], a, b) for a, b in ((175, 240), (298, 380), (440, 540))]
h.face(B, head, H, sum(rows, []))
for row in rows:
    for w in row:
        h.win(w, B, 2, 2, -.14, "stone")
        trim(f, "sash", w, .05)
        x0, y0, x1, y1 = w.bounds
        f.box(B, x0 - .08, x1 + .08, y1 + .05, y1 + .27, 0, .025, (4,))
h.parapet(B, H, "slate")
f.box("sash", X(380), X(400), Y(432), Y(418), 0, .1)
for a in (170, 385):
    f.box("iron", X(a), X(a + 14), Y(538), Y(522), 0, .12)
opening = s.box(X(160), .05, X(280), Y(628))
win = s.box(X(284), .5, X(340), Y(628))
door = s.box(X(352), .05, X(386), Y(628))
h.face(K, DEEP, head, [opening, win, door])
f.reveal(K, opening, -.4, 0)
h.shopwin(win, K, 2, K)
h.door(door, K, "slate", .4, -.25, False, K, "sash")
h.sign("9", X(362), X(376), Y(650) if False else Y(648), Y(632), -.18, K)
f.box(K, 0, W, Y(594), head, 0, .09, (4,))
f.box(BL, X(155), X(262), Y(590), Y(557), .09, .1, (4,))
h.sign("JAZZ", X(165), X(255), Y(586), Y(561), .103, "sash", .22)
h.sign("AFTER DARK", X(272), X(390), Y(583), Y(566), .095, "sash", .17)
f.box(K, X(145), X(368), Y(620), Y(598), 0, .14, (4,))
for px in (205, 340):
    f.box("lamp", X(px), X(px + 16), Y(625), Y(620), .03, .11)
for a in (285, 345):
    f.box("sash", X(a), X(a + 5), 0, Y(628), 0, .05, (4,))
h.counter(.6, 2.8, "stone", K)
shop(h, (.4, 4.2), ("red", "green", "wood", "sash"))
h.cafe(1.0, -.8)
h.cafe(2.4, -1.1)
h.sign("BAR", X(205), X(260), 2.0, 2.3, -.9, "red")
for a in (172, 262):
    f.box("iron", X(a), X(a + 3), 0, .9, .05, .1)
f.box("red", X(173), X(263), .82, .86, .06, .09)
h.chimneys(B, H)
h.keep = (BL,)
h.save()
