from block import *

B, K, D, P = "brick", "brick:dark", "sash:dark", "sash:gold"
h = Block("124", BASE | {B: (0x7c4e3e, 0, .9), K: (0x563529, 0, .9), D: (0x171b1a, 0, .5), P: (0xc29a6a, .2, .5), "stone": (0xa8a198, 0, .8),
                         "sash": (0xdcdad2, 0, .6), "green": (0x35502a, 0, .9), "wood": (0x6a4628, 0, .7),
                         "in": (0x8a6444, 0, .9)}, [(150, 688, 950, 140)], H=14.3)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
h.keep = ("in",)
head = Y(755)
h.body(B, head, floor="wood")
first = h.wins([(272, 312), (376, 421)], 588, 690) + h.wins([(473, 500), (541, 564), (611, 636)], 580, 672)
second = h.wins([(270, 312), (531, 568)], 392, 468) + h.wins([(176, 197)], 415, 468)
third = h.wins([(268, 313), (497, 542), (568, 612)], 218, 297) + h.wins([(176, 196)], 235, 287)
wins = first + second + third
h.face(B, head, H, wins)
for i, w in enumerate(wins):
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 2 if x1 - x0 > .6 else 1, 2, -.22, None)
    f.box(K, x0 - .08, x1 + .08, y1, y1 + .26, 0, .025, (4,))
for py, t in ((525, .22), (462, .3), (290, .18), (140, .24)):
    f.cornice(K, 0, W, Y(py) - t / 2, Y(py) + t / 2, .13, ends=False)
    f.box("stone", 0, W, Y(py) + t / 2, Y(py) + t / 2 + .04, 0, .14, (4,))
h.parapet(B, H, "stone")
# The stair turret at the corner and the tall part on the right.
for a, b, top_ in ((150, 230, 16.4), (438, 665, 16.7)):
    p, q = X(a), X(b)
    f.box(B, p, q, H, top_, -2.2, 0, (0,))
    f.box("stone", p - .03, q + .03, top_, top_ + .12, -2.25, .07)
    f.box("stone", p, q, H + 1.0, H + 1.1, 0, .06, (4,))
for a, b, y0, y1 in ((530, 578, Y(97), Y(40)), (172, 197, Y(75), Y(35))):
    w = s.box(X(a), max(y0, H + .15), X(b), y1)
    f.window(w, .015, 2, 2)
    f.box(K, X(a) - .08, X(b) + .08, y1, y1 + .2, 0, .04, (4,))
for x in (447, 667, 681):
    f.box("stone", X(x), X(x) + .1, Y(690) if x > 500 else Y(600), Y(130) if x < 500 else H, 0, .12, (4,))
# The pub front.
top = Y(690)
opens = [(250, 300, .6), (306, 372, 0), (378, 425, .6), (455, 520, .6), (528, 590, 0), (596, 655, .6)]
holes = [s.box(X(a), y, X(b), Y(810)) for a, b, y in opens]
lights = [s.box(X(a), Y(803), X(b), Y(770)) for a, b, y in opens]
h.face(D, DEEP, top, holes + lights, .02)
for (a, b, y), w, l in zip(opens, holes, lights):
    if y == 0:
        h.door(w, D, D, glazed=True, frame=D, knob=P)
    else:
        h.shopwin(w, D, 2, D, 2)
    h.shopwin(l, D, 1, D)
for x in (155, 238, 440, 670):
    f.box(D, X(x), min(X(x + 14), W), 0, Y(755), .02, .1, (0, 4))
f.box(D, 0, W, Y(760), Y(750), 0, .15, (4,))
f.box(D, 0, W, Y(750), Y(705), .02, .08, (4,))
h.sign("THE BLUE POSTS", X(345), X(560), Y(739), Y(717), .09, P, .16)
f.cornice(D, 0, W, Y(705), top + .05, .15, ends=False)
for x in (368, 427, 490, 549):
    h.lamp(x, 690, P)
for x in (160, 438, 530, 600, 672):
    f.lathe("wood", X(x), .06, [(.05, Y(668)), (.08, Y(645))], 5)
    for k in (-.16, .16):
        f.beam("green", (X(x), Y(648)), (X(x) + k * 2, Y(595) + abs(k)), .07, .04, .08)
# The hanging sign, left blank.
f.beam(D, (X(170), Y(470)), (X(240), Y(560)), .04, .04, .1)
f.box(D, X(188), X(238), Y(665), Y(540), .02, .13)
f.box("sash:dark", X(193), X(233), Y(655), Y(550), .13, .15, (4,))
f.box("sash", X(318), X(370), Y(672), Y(652), 0, .03, (4,))
h.goods(1.0, 8.6, (1.5, 2.0), ("sash", "wood", P), 6)
h.counter(2.0, 7.0, "wood", D)
h.lights(1.0, 8.6, 2.5, -.8, 4, P)
for c in (2.2, 7.2):
    h.table(c, -.9)
h.save()
