from block import *
B, M, G = "brick", "brick:new", "stone:grey"
h = Block("94", BASE | {B: (0x6e4c3b, 0, .9), M: (0x73503f, 0, .9), G: (0x77756f, 0, .7), "iron:dark": (0x17181a, .2, .6),
                        "sash:blue": (0x1f2638, 0, .6), "green": (0x35543a, 0, .8), "wood": (0x7a5434, 0, .7), "lamp": (0xffc060, 0, .4)}, [(236, 800, 600, 0)], 15.9)
H = h.H
cut = h.X(470); head = h.Y(385)
h.parts(head, [(0, cut, 16.4, M, "slate"), (cut, h.W, 15.9, B, "slate")], floor="slate")
h.use(0)
f, X, Y, W = h.f, h.X, h.Y, h.W
mod = [h.wins([(266, 297), (330, 360), (394, 424)], a, b) for a, b in ((315, 377), (207, 268), (93, 160), (12, 55))]
geo = [h.wins([(526, 565), (611, 654), (701, 745)], a, b) for a, b in ((302, 382), (188, 255), (64, 140))]
passage = s.box(X(270), 0, X(443), Y(420))
shop = [s.box(X(490), .45, X(583), Y(422)), s.box(X(640), .45, X(742), Y(422))]
door = s.box(X(590), .15, X(632), Y(428))
right = s.box(X(752), .3, X(795), Y(440))
mw = [w for r in mod for w in r]; gw = [w for r in geo for w in r]
h.face(M, DEEP, 16.4, [passage] + mw[:3], s1=cut)
h.face(B, DEEP, H, gw + shop + [door, right], s0=cut)
for w in mw:
    x0, y0, x1, y1 = w.bounds
    if w in mw[:3]:
        h.win(w, M, 2, 1, -.25, None, "iron:dark")
    else:
        f.relief("glass", w, .012, .012, "none")
    f.relief(G, s.box(x0, y0 - .4, x1 + .35, y1).difference(w), .01, .01, "none")
for w in gw:
    h.win(w, B, 3, 4, -.12, "stone")
    h.lintel(M, w, .2, .015, .05)
f.box(M, 0, cut, 16.4, 16.5, -.4, .04)
f.box("stone", cut, W, H, H + .07, -.4, .05)
# The open passage.
x0, _, x1, y1 = passage.bounds
f.reveal(M, passage, -.3, 0)
for a, b in ((x0 - .12, x0), (x1, x1 + .12)):
    f.box("iron:dark", a, b, 0, y1, -2.45, -.3)
f.box("iron:dark", x0, x1, 0, y1, -2.43, -2.38, (0, 1))
f.box("iron:dark", x0, x1, y1, y1 + .05, -2.45, -.3)
f.box("clear", x1 - 1.1, x1 - .15, .05, 2.4, -2.37, -2.36, (0, 1, 2, 3, 5))
# Be At One: black shopfront.
f.box("iron:dark", X(478), X(800), Y(416), Y(383), 0, .12, (4,))
for a, b in ((478, 490), (583, 590), (632, 640), (742, 752), (794, 800)):
    f.box("iron:dark", X(a), X(b), 0, Y(416), 0, .06, (4,))
for w in shop:
    h.shopwin(w, "iron:dark", 5, "iron:dark", 3)
    x0, y0, x1, y1 = w.bounds
    f.box("iron:dark", x0, x1, 0, y0, -.1, .02)
    f.box("iron:dark", x0 - .1, x1 + .1, .85, .92, .07, .12)
h.door(door, "iron:dark", "sash:blue", .5, glazed=True, frame="iron:dark", knob="stone")
h.door(right, B, "sash:blue", .4, glazed=True, frame="iron:dark", knob="stone")
f.box("sash:blue", X(730), W - .02, Y(462), Y(426), 0, .14)
House.sign(h, "BE AT ONE", X(735), W - .06, Y(455), Y(436), .142, "sash", .09)
for k in range(0, 9, 2):
    f.bump("green", X(748 + k * 6), Y(420 - (k % 3) * 5), .2, .03, .12, 4)
h.counter(X(500), X(740), "stone", "sash:blue")
h.lights(X(490), X(740), 2.6, -.8, 3)
h.save()
