from lib8_h8 import *

h = start("154", {"stucco": (0xe4dfcd, 0, .85), "dark": (0x2a2c2e, 0, .6), "pink": (0xd8606a, 0, .5), "red": (0x7c2130, 0, .7)}, (175, 712, 900, 185), 15.0)
C = "stucco"
xs = [(210, 243), (306, 343), (392, 430), (484, 520), (605, 640)]
a, b, c = h.wins(xs, 568, 642), h.wins(xs, 425, 490), h.wins([(212, 240), (315, 345), (404, 436), (500, 530), (612, 640)], 320, 356)
head = h.Y(645)
base(h, C, head, a + b + c)
h.glaze(a, C, 1, 2)
h.glaze(b, C, 1, 2, sill=None)
for w in c:
    h.f.reveal(C, w, -.14, 0)
    h.f.relief("glass", w, -.14, -.14, "none")
for w in a[1:4]:
    h.hood(C, w)
for w in (a[0], a[4], *b):
    h.lintel(C, w)
for y, t, o in ((495, .2, .1), (380, .18, .12), (300, .12, .08)):
    h.band(C, y, t, o)
for x0, x1 in ((175, 188), (262, 275), (575, 588), (698, 712)):
    h.f.box(C, h.X(x0), h.X(x1), head, h.Y(300), 0, .07, (4,))
h.f.cornice(C, 0, h.W, h.Y(282), h.Y(225), .4, ends=False)
ground(h, "dark", head, [(285, 380, .6, 2.6, 2), (440, 560, .6, 2.6, 2)],
       [(190, 265, 2.6, "dark", True), (390, 432, 2.7, "iron", True), (575, 650, 2.7, "dark", True)], inside=False)
h.counter(h.X(300), h.X(540))
board(h, "dark", head - h.Y(860) + h.Y(900) - .1 if False else h.Y(712), head, 0, None, .1)
h.f.box("dark", 0, h.W, h.Y(715), h.Y(700), .1, .9, (4,))
h.sign("BAR SOHO", h.X(335), h.X(490), h.Y(690), h.Y(662), .11, "pink", .17)
h.awning("red", h.X(176), h.X(265), h.Y(737), h.Y(760), .8)
h.keep = ("red", "pink")
finish(h, C)
