from common_low2 import *

B, K, IN = "brick", "stucco", "stucco:in"
h = House("28", BASE | {B: (0xb9a57c, 0, .9), K: (0x1b1c1d, .1, .55), "stucco:grey": (0x5c6064, 0, .7), IN: (0xcdb28a, 0, .8),
                        "wood": (0x6e4a32, 0, .7), "red": (0xb8332c, 0, .6)}, (122, 685, 900, 195, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(232), Y(692)
h.shell(B, head, H, inner=IN, floor="wood")
wins = [h.rect(a, b, y0, y1) for y0, y1, xs in (
    (283, 356, ((162, 222), (291, 351), (436, 499), (568, 633))),
    (420, 508, ((170, 220), (297, 348), (444, 494), (576, 628))),
    (573, 682, ((172, 222), (298, 350), (445, 497), (576, 628)))) for a, b in xs]
h.face(B, head, H, wins)
for w in wins:
    h.win(w, B, 2, 2, sill="stucco:grey")
    f.relief("stucco:grey", w.buffer(.16, join_style="mitre").difference(w).intersection(s.box(0, w.bounds[1], W, 99)), 0, .04)
# Grey attic band, and four dormers behind it.
f.box("slate", 0, W, H, Y(195), -.4, .05)
for a, b in ((176, 245), (290, 361), (430, 498), (547, 618)):
    c, half = (X(a) + X(b)) / 2, (X(b) - X(a)) / 2
    f.box("slate", c - half, c + half, H, Y(170), -1.6, -.55, (0,))
    f.box("glass", c - half + .18, c + half - .18, Y(195) + .05, Y(176), -.55, -.53, (4,))
    f.box("sash", c - .025, c + .025, Y(195) + .05, Y(176), -.53, -.51, (4,))
    f.box("stucco:grey", c - half - .08, c + half + .08, Y(170), Y(170) + .12, -1.65, -.45)
for ch in h.j["chimneys"]:
    f.box(B, W - .45, W, H - .35, ch["top"], -ch["from_front"] - 1, -ch["from_front"], (0,))
# Black shop front.
w1 = s.box(X(150), .35, X(262), Y(752))
d1 = s.box(X(268), .03, X(300), Y(752))
d2 = s.box(X(332), .03, X(376), Y(752))
w2 = s.box(X(430), .35, X(668), Y(782))
h.face(K, DEEP, head, [w1, d1, d2, w2])
h.win(w1, K, 3, 1, -.16, None, K, False, "clear")
h.win(w2, K, 5, 1, -.16, None, K, False, "clear")
h.door(d1, K, K, .35, -.22, True, K)
h.door(d2, K, K, .35, -.22, True, K)
f.box(K, 0, W, head, head + .12, 0, .12)
f.box(K, 0, W, Y(737), Y(733), 0, .08)
for x in (122, 405, 672):
    f.box(K, X(x), X(x) + .2, 0, Y(737), 0, .07)
h.sign("Little Italy", X(148), X(272), Y(733), Y(706), .01, "sash", .11)
h.awning(K, X(422), X(690), Y(735), Y(775), .85, .16)
f.box("sash", X(392), X(416), Y(815), Y(795), 0, .05)
# Bunting of small flags.
cols = ("red", "sash", "stucco:grey", "wood")
for y, x0, x1, d in ((690, 140, 670, .14), (741, 150, 380, .12), (778, 425, 680, .86)):
    for i, x in enumerate(range(x0, x1, 41)):
        pts = [(X(x), Y(y)), (X(x + 24), Y(y)), (X(x + 12), Y(y + 14))]
        f.relief(cols[i % 4], s.Polygon(pts), d, d, "none")
f.box("wood", .4, W - .4, .04, 1.05, -2.1, -1.7, (0,))
h.goods(.6, W - .6, (1.7,), ("red", "sash", "wood"), 4)
for c in (7.0,):
    h.table(c, -.8)
h.save()
