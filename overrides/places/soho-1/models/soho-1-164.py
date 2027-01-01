from lib8_h8 import *

h = start("164", {"brick": (0x76493a, 0, .9), "brick:pale": (0x948078, 0, .6), "white": (0xe9e8e2, 0, .7), "dark": (0x35302e, 0, .6), "green": (0x2f7a55, 0, .6)}, (212, 522, 850, 215), 14.4)
cols = [(276, 319), (339, 384), (404, 447)]
rows = [h.wins(cols, 292, 340), h.wins(cols, 420, 486), h.wins(cols, 562, 640)]
wins = [w for r in rows for w in r]
frame = h.rect(255, 478, 232, 645)
head = h.Y(650)
base(h, "brick", head, wins)
h.f.relief("brick:pale", frame.difference(s.union_all(wins)), .04, .04, "holes")
h.glaze(wins, "brick:pale", 1, 2)
for w in wins:
    h.lintel("white", w, .24, .07, 0)
for y0, y1 in ((255, 278), (372, 397), (515, 542)):
    for a, b in cols:
        for k in range(2):
            y = h.Y(y1) + k * (h.Y(y0) - h.Y(y1)) / 2
            h.f.box("dark", h.X(a), h.X(b), y, y + .1, .03, .07, (4,))
for y in (351, 490, 645):
    h.f.box("dark", h.X(252), h.X(480), h.Y(y) - .08, h.Y(y) + .06, 0, .13, (4,))
h.f.box("iron", h.X(505), h.X(512), 0, h.Y(240), 0, .09, (4,))
ground(h, "white", head, [(292, 432, .7, 2.65, 6)], [(250, 288, 2.75, "white", True), (437, 490, 2.75, "white", True)])
board(h, "white", h.Y(698), h.Y(660))
h.sign("EYEMAZY", h.X(325), h.X(420), h.Y(690), h.Y(690) + .34, .09, "dark", .16)
h.f.box("green", h.X(226), h.X(247), h.Y(645), h.Y(612), 0, .14, (4,))
finish(h)
