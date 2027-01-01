from lib8_h8 import *

h = start("161", {"brick": (0x726243, 0, .9), "dark": (0x232426, 0, .6), "timber": (0x8c6c48, 0, .7), "white": (0xe9e7df, 0, .7), "green": (0x47663a, 0, .9)}, (118, 500, 900, 60), 15.5)
cols = [(180, 238), (280, 335), (378, 436)]
up = [(170, 224), (268, 321), (364, 420)]
rows = [h.wins(up, 140, 214), h.wins(up, 265, 355), h.wins(cols, 428, 510), h.wins(cols, 565, 650)]
wins = [w for r in rows for w in r]
head = h.Y(660)
base(h, "brick", head, wins)
h.glaze(wins, "brick", 2, 2)
for w in wins:
    h.lintel("white", w, .24)
for y in (120, 250, 405):
    h.band("white", y, .12, .07)
for a, b in ((185, 240), (282, 338), (385, 462)):
    x0, x1 = h.X(a), h.X(b)
    h.f.box("timber", x0, x1, h.Y(664), h.Y(650), 0, .13, (4,))
    for k in range(3):
        h.f.bump("green", x0 + (k + .5) * (x1 - x0) / 3, h.Y(645), .16, .08, .06, 4)
ground(h, "dark", head, [(245, 420, .6, 2.55, 4)], [(170, 235, 2.6, "iron", True), (430, 485, 2.6, "iron", True)])
board(h, "timber", h.Y(728), h.Y(668), h.X(150), h.X(490))
h.sign("EAT TOKYO", h.X(225), h.X(420), h.Y(714), h.Y(714) + .32, .09, "dark", .17)
h.f.box("dark", h.X(148), h.X(492), h.Y(748), h.Y(730), 0, .5, (4,))
for a, b, c, d in ((152, 174, 775, 865), (325, 383, 768, 795)):
    h.f.box("white", h.X(a), h.X(b), h.Y(d), h.Y(c), .01, .03, (4,))
h.keep = ("timber",)
finish(h)
