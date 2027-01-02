from block import *

B, IN, D = "brick", "stucco:in", "sash:dark"
h = Block("100", BASE | {B: (0x6a3f34, 0, .9), "brick:dark": (0x452c27, 0, .9), IN: (0x9c6c46, 0, .8), D: (0x1b1e1c, 0, .5), "stucco": (0xcdb99a, 0, .8),
                         "gold": (0xd0a850, .3, .4), "wood": (0x5a3420, 0, .7), "red": (0xa32c36, 0, .7), "green": (0x2f5a30, 0, .8), "gold": (0xffc060, 0, .4)},
          [(215, 405, 697, 381)], 11.4)
f, X, Y, W = h.f, h.X, h.Y, h.W
H = h.H
h.body(B, Y(598), inner=IN, floor="wood")
low = [f.opening((X(a) + X(b)) / 2, (X(b) - X(a)) / 2, Y(558), Y(507), False) for a, b in ((249, 272), (293, 317), (337, 362))]
top = [s.Polygon([(X(a), Y(464)), (X(b), Y(464)), (X(b), Y(415)), (X(b - 6), Y(408)), (X(a + 6), Y(408)), (X(a), Y(415))]) for a, b in ((249, 276), (293, 320), (337, 367))]
# Two curved bays of the pub, each side of the open porch.
bays = [s.box(X(232), .7, X(272), Y(600)), s.box(X(342), .7, X(376), Y(600))]
porch = s.box(X(278), .05, X(336), Y(600))
h.face(B, DEEP, H, low + top + bays + [porch])
for w in low + top:
    h.win(w, B, 2, 2, -.14, None, "sash")
    x0, y0, x1, y1 = w.bounds
    f.relief("stucco", w.buffer(.1, join_style="mitre").difference(w).intersection(s.box(0, y0, W, 99)), 0, .04)
    f.box("brick:dark", x0 - .12, x1 + .12, y1 + .14, y1 + .3, 0, .09)
for py in (478, 396):
    f.box("brick:dark", 0, W, Y(py + 4), Y(py - 4), 0, .08)
h.parapet(B, H, "brick:dark")
# The stone crest on the parapet.
f.box("brick:dark", X(277), X(340), H, H + .55, -.45, 0)
f.gable("brick:dark", X(272), X(346), H + .55, .45, -.45, .04, True)
f.bump("stucco", X(310), H + .3, .3, 0, .1, 6)
for a in (215, 385):
    f.box("brick:dark", X(a), X(a + 20), H, H + .45, -.45, 0)
# Window boxes with flowers.
for a in (244, 290, 336):
    f.box(D, X(a), X(a + 34), Y(572), Y(562), 0, .13)
    for k in range(3):
        f.bump("red" if k % 2 else "green", X(a + 6 + k * 11), Y(560), .14, .05, .09, 4)
f.box(D, 0, W, Y(600), Y(574), 0, .1)
f.box(D, 0, W, Y(575), Y(571), 0, .14)
h.sign("THE LYRIC", X(262), X(346), Y(594), Y(580), .11, "gold", .16)
for i, w in enumerate(bays):
    x0, y0, x1, y1 = w.bounds
    f.reveal(D, w, -.2, 0)
    pts = [(x0 + (x1 - x0) * t, -.16 + .22 * np.sin(np.pi * t)) for t in np.linspace(0, 1, 4)]
    for (a, da), (b, db) in zip(pts, pts[1:]):
        q = [f.at(a, y0, da), f.at(b, y0, db), f.at(b, y1, db), f.at(a, y1, da)]
        f.m.add("clear", [[q[0], q[1], q[2]], [q[0], q[2], q[3]]])
        for y in (y0 + (y1 - y0) * .72, y1 - .06):
            f.m.beam(D, f.at(a, y + .03, da), f.at(b, y + .03, db), .06, .04, f.normal)
    for a, da in pts:
        f.m.beam(D, f.at(a, y0, da), f.at(a, y1, da), .05, .04, f.normal)
    f.box(D, x0, x1, 0, y0, -.1, .1)
h.door(porch, D, "wood", .45, -.35, True, D)
for a, b in ((215, 231), (272, 278), (336, 342), (376, 405)):
    f.box(D, X(a), X(b), 0, Y(600), 0, .08)
f.box("sash", X(218), X(228), Y(665), Y(636), .08, .11)
for a in (228, 380):
    f.box("gold", X(a), X(a + 5), Y(570), Y(550), .02, .1)
h.counter(.8, 3.4, "wood", "wood", -2.1)
h.goods(.8, 3.4, (1.6,), ("gold", "green", "sash"), 4)
h.keep = (IN,)
h.lights(.5, W - .5, Y(598) - .15, name="gold")
h.save()
