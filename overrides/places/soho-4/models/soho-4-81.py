from util_h4 import *
import letters

letters.GLYPHS["?"] = (.5, [*letters.arc(.25, .75, .25, .25, 170, -90, 7), (.25, .28)], [(.25, 0), (.25, .1)])
C, O, B, K = "stone", "brick:orange", "brick", "sash:black"
h = start("81", {C: (0xd6cebc, 0, .85), O: (0xa85a40, 0, .9), B: (0x73503c, 0, .9), K: (0x17181a, 0, .6), "red": (0xd8301c, 0, .6),
                 "green": (0x2c421e, 0, .95), "green:light": (0x466028, 0, .95), "wood": (0x4c342a, 0, .7), "stucco:in": (0xe6e0d0, 0, .85)},
          (207, 1010, 795, 80), 13.8)
h.keep = ("lamp", "red", "brick", "wood")
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
split, HB, head = X(752), Y(120), Y(590)
h.H = head
h.body(O, head, inner="stucco:in", floor="wood", cap=0)
h.H = H
h.use(0)
core = h.plan.difference(h.strips(.42))
q = lambda t, d: f.a + f.along * t + f.out * d
for a, b, high, wall in ((-60, split, H, O), (split, 90, HB, B)):
    h.prism(wall, core.intersection(s.Polygon([q(a, 9), q(b, 9), q(b, -90), q(a, -90)])), head - .3, high - .3, "slate")
sides = [(262, 335), (610, 690)]
mids = [px(h, 378, 561, a, b) for a, b in ((473, 555), (312, 405), (160, 243))]
pairs = [px(h, a, b, c, d) for c, d in ((473, 555), (160, 250)) for a, b in sides]
arches = [arched(h, a + k * 39, a + 35 + k * 39, 312, 412) for a, b in sides for k in (0, 1)]
h.face(O, head, H, mids + pairs + arches, 0, 0, split)
for w in mids:
    h.win(w, C, 4, 1, -.18, None)
    x0, y0, x1, y1 = w.bounds
    f.box("sash", x0, x1, y1 - (y1 - y0) * .33, y1 - (y1 - y0) * .33 + .07, -.18, -.12)
for w in pairs:
    h.win(w, C, 2, 1, -.18, None)
    x0, y0, x1, y1 = w.bounds
    f.box("sash", x0, x1, y1 - (y1 - y0) * .33, y1 - (y1 - y0) * .33 + .06, -.18, -.12)
for w in arches:
    h.win(w, C, 1, 2, -.18, None)
    ring(h, C, w, .09, .05)
# Stone between the bays, and pale bands across the orange piers.
for a, b in sides:
    for c, d in ((418, 470), (255, 295), (115, 158)):
        f.box(C, X(a - 7), X(b + 7), Y(d), Y(c), 0, .03, (4,))
for c, d in ((418, 465), (262, 295), (115, 150)):
    f.box(C, X(372), X(567), Y(d), Y(c), 0, .04, (4,))
for a, b in ((208, 254), (338, 372), (566, 601), (697, 748)):
    for py in (520, 360, 210):
        f.box(C, X(a), X(b), Y(py), Y(py - 14), 0, .02, (4,))
    f.box(C, X(a), X(b), Y(312), Y(298), 0, .08)
for z0, z1, out in ((295, 262, .25), (122, 92, .35)):
    f.cornice(C, 0, split, Y(z0), Y(z1), out, ends=False)
f.box(C, 0, split, Y(92), H, 0, .05)
f.box(C, 0, split, Y(422), Y(408), 0, .1, (4,))
h.parapet(C, H, C)
f.relief(C, s.Polygon([(X(360), H), (X(590), H), (X(475), Y(0))]), -.4, -.1)
for p, q in (((X(356), H + .06), (X(475), Y(0))), ((X(475), Y(0)), (X(594), H + .06))):
    f.beam(C, p, q, .18, .18, -.02)
for a in (232, 345, 595, 722):
    f.box(C, X(a) - .25, X(a) + .25, H, H + .8, -.5, -.05)
    f.lathe(C, X(a), -.27, [(.14, H + .8), (.22, H + 1.05), (.04, H + 1.45)], 4)
h.chimneys(B, H)
# The brick house on the right.
bw = [px(h, a, b, c, d) for c, d, cs in ((465, 540, ((772, 820), (885, 935))), (312, 385, ((778, 824), (888, 933))),
                                         (176, 216, ((783, 828), (898, 932)))) for a, b in cs]
h.face(B, head, HB, bw, 0, split, W)
for w in bw:
    h.win(w, B, 2, 1, -.16, None)
    sill(h, w, C)
    h.lintel(O, w, .22, .05, .06)
f.cornice(C, split, W, Y(245), Y(225), .18, ends=False)
f.box(O, split, W, Y(445), Y(436), 0, .05)
f.cornice(O, split, W, HB - .3, HB, .2, ends=False)
f.box("slate", split, W, HB, HB + .07, -.5, .05)
for a in (760, 955):
    f.box(B, X(a), min(X(a + 35), W), head, Y(240), 0, .07, (0, 4))
# Black shop front.
door = s.box(X(482), .05, X(570), Y(642))
w1 = s.box(X(300), .45, X(475), Y(642))
w2 = s.box(X(576), .45, X(696), Y(642))
side = s.box(X(238), .05, X(288), Y(660))
dark = s.box(X(766), .1, X(1002), Y(632))
h.face(K, DEEP, head, [door, w1, w2, side, dark])
h.door(door, K, "iron", .55, -.25, True, K)
x0, y0, x1, y1 = door.bounds
f.box(K, (x0 + x1) / 2 - .03, (x0 + x1) / 2 + .03, y0, y1 - .55, -.25, -.2)
h.shopwin(w1, K, 2, K)
h.shopwin(w2, K, 2, K)
h.door(side, K, "iron", .35)
f.reveal(K, dark, -.12, 0)
f.relief("wood", dark, -.12, -.12, "none")
for a in (842, 924):
    f.box(K, X(a), X(a + 6), .1, Y(632), -.12, -.07)
f.box(K, 0, W, head, head + .1, 0, .14)
h.sign("SIZE?", X(455), X(595), Y(640), Y(600), .06, "red", .22)
for a, b in ((222, 335), (340, 590), (595, 725), (790, 1008)):
    foliage(h, X(a), X(b), Y(590), max(2, int((X(b) - X(a)) / .9)), .07, r=.5, high=.3)
f.beam("iron", (X(585), Y(500)), (X(600), Y(460)), .16, .16, .3)
f.box("green", X(360), X(410), .6, 2.3, -1.0, -.95)
f.box("red", X(598), X(655), .7, 2.4, -.7, -.65)
for c in (X(325), X(680)):
    f.box("sash", c - .25, c + .25, .04, .45, -.9, -.4, (0,))
    f.box("iron", c - .12, c + .12, .45, 1.6, -.7, -.55)
h.goods(X(300), X(700), (1.5,), ("sash", "iron"), 4)
h.lights(X(300), X(700), 2.5, -.9, 3)
h.save()
