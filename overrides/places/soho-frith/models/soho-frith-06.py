from block_high2 import *

B, C, IN = "brick", "stucco", "stucco:in"
h = Block("06", BASE | {B: (0x644f43, 0, .9), C: (0xdedbd2, 0, .85), IN: (0xcdb594, 0, .8), "wood": (0x6e4a30, 0, .7),
                        "sash:navy": (0x1d2c55, 0, .7), "sash:dark": (0x202226, 0, .6), "red": (0xc0402c, 0, .6),
                        "green": (0x3f6236, 0, .8), "lamp": (0xffc070, 0, .4)}, [(181, 795, 578, 5)], H=12.4)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(412)
h.body(B, head, inner=IN, floor="wood", cap=2.2)
xs = [(238, 278), (323, 364), (409, 451), (497, 538), (593, 633), (672, 712)]
top = h.wins(xs, 63, 120)
mid = h.wins([(233, 275), (321, 363), (409, 451), (498, 540), (596, 640), (678, 721)], 178, 252)
low = h.wins([(230, 270), (319, 361), (408, 451), (499, 541)], 303, 382) + h.wins([(601, 645), (684, 729)], 300, 387)
bays = [s.box(X(a), .05, X(b), Y(c)) for a, b, c in ((224, 296, 470), (323, 366, 470), (397, 560, 470), (597, 712, 440))]
h.face(B, DEEP, H, top + mid + low + bays)
h.glaze(top, B, 1, 2)
h.glaze(mid, B, 1, 2)
h.glaze(low, B, 2, 1, wood="sash:dark")
for w in top + mid:
    h.lintel("brick", w, .18, .025, .04)
for py in (145, 280):
    h.band(B, py, .08, .04)
f.box("stone", 0, W, H - .06, H + .1, -.5, .07)
f.box(B, X(565), W, H + .1, H + .3, -.5, .02)
# Terrace with its railing above the shop.
f.box("stone", X(182), X(792), Y(404), Y(385), 0, .14)
f.cornice("stone", X(182), X(792), Y(385), Y(380), .14, ends=False)
f.railing("sash:dark", X(183), X(584), Y(384), Y(336), .1, .19)
h.pots(X(260), X(270) + .2, Y(383), 1, .04)
for a in (375, 490):
    h.pots(X(a) - .2, X(a) + .2, Y(383), 1, .04)
# Ground floor: white piers, dark fascia, three blue awnings and the black entrance on the right.
f.box("sash:dark", 0, W, head, Y(404), -.05, .06)
for a, b in ((190, 223), (297, 322), (367, 396), (561, 596), (713, 793)):
    f.box(C, X(a), X(b), 0, head, -.05, .08)
h.sign("BURGER & LOBSTER", X(393), X(490), Y(432), Y(416), .062, "red", .14)
for a, b, py in ((186, 292, 437), (302, 362, 437), (390, 562, 437)):
    h.awning("sash:navy", X(a) if a > 190 else .02, X(b), Y(py), Y(493), 1.0, .2)
    h.sign("BURGER & LOBSTER", X(a + 10) if a > 190 else .1, X(a + 10) + 1.1, Y(510), Y(494) - .04, 1.002, "sash", .14)
h.door(bays[0], B, "sash:dark", .5, -.3, True, "sash:dark")
h.shopwin(bays[1], B, 2, "sash:dark")
x0, y0, x1, y1 = bays[2].bounds
f.reveal("sash:dark", bays[2], -.35, 0)
for a in np.linspace(x0, x1, 5):
    f.box("sash:dark", a - .04, a + .04, 0, y1, -.4, -.32, (0, 1))
f.box("sash:dark", x0, x1, y1 - .35, y1, -.4, -.32)
h.door(bays[3], B, "sash:dark", .45, -.25, True, "sash:dark")
f.box("sash:dark", X(585), X(620), Y(465), Y(432), .05, .14)
for a in (384, 578):
    h.lamp(a, 470, "lamp")
f.box("iron", X(372), X(388), Y(525), Y(503), .08, .1)
f.box("sash", X(374), X(386), Y(523), Y(505), .1, .108)
for a in (300, 598):
    h.pots(X(a) - .3, X(a) + .3, .02, 2, .06)
    f.box("red", X(a) - .22, X(a) + .22, .05, .7, .09, .12)
# Inside.
for k, c in enumerate((2.2, 4.4, 7.5)):
    h.cafe(c, -.9 - .5 * (k % 2))
h.counter(5.0, 8.2, "stone", "wood")
h.goods(4.6, 8.8, (1.5, 2.0), ("wood", "green", "red", "sash"), 9)
h.lights(1.0, W - 1.0, 2.6, -.8, 9)
# The set-back top storey.
for k in range(4):
    c = X(280) + k * 1.9
    f.box(C, c - .55, c + .55, H - .3, H + 1.2, -2.0, -1.3, (0,))
    f.box("glass", c - .4, c + .4, H + .25, H + 1.05, -1.31, -1.28, (4,))
    f.box("sash", c - .02, c + .02, H + .25, H + 1.05, -1.29, -1.26, (4,))
    f.box("slate", c - .62, c + .62, H + 1.2, H + 1.3, -2.05, -1.22)
h.keep = ("sash:navy",)
h.save()
