from block import *

B, Y_, R = "brick", "brick:yellow", "stucco:tan"
h = Block("02", BASE | {B: (0x81704f, 0, .9), Y_: (0x9c8250, 0, .9), R: (0xb0a186, 0, .85), "sash:blue": (0x1a2258, 0, .5),
                        "green:dark": (0x3a3a3a, 0, .6), "yellow": (0xe0c81c, 0, .6), "wood": (0x6a4a30, 0, .7)},
          [(105, 560, 710, -79), (172, 455, 890, 290)])
H = h.H
for r in h.j["roofs"]:
    if r["from_front"] >= 18:
        r["height"] = 14.0
core = h.plan.difference(h.strips(.42))
roofs = h.j["roofs"]
for k, r in enumerate(roofs):
    h.prism(B, h.slab(r["from_front"] if k else -1, r["to"] if r is not roofs[-1] else 60).intersection(core), DEEP, H - .3 if k == 0 else r["height"], "slate")

def win(w, sill=True, wood="sash", rail=True):
    x0, y0, x1, y1 = w.bounds
    h.f.reveal(wood, w, -.15, 0)
    h.f.relief("glass", w, -.15, -.15, "none")
    if rail:
        h.f.box(wood, x0, x1, (y0 + y1) / 2 - .03, (y0 + y1) / 2 + .03, -.15, -.12, (3, 4, 5))
    if sill:
        h.f.box("stone", x0 - .08, x1 + .08, y0 - .1, y0, 0, .07, (0, 3, 4, 5))

# Archer Street, the back of the school.
h.use(0)
f, X, Y, W = h.f, h.X, h.Y, h.W
tops = h.wins([(142, 210), (292, 368), (450, 515)], -15, 75)
firsts = h.wins([(142, 214), (294, 369), (450, 525)], 230, 375)
low = h.wins([(298, 370), (450, 520)], 518, 655)
door = s.Polygon([(X(155), .05), (X(222), .05), (X(222), Y(545)), (X(189), Y(520)), (X(155), Y(545))])
h.face(B, DEEP, H, tops + firsts + low + [door])
for w in tops + firsts:
    win(w)
for w in low:
    win(w, wood="iron")
    for k in (1, 2, 3):
        x = w.bounds[0] + (w.bounds[2] - w.bounds[0]) * k / 4
        f.box("iron", x - .02, x + .02, w.bounds[1], w.bounds[3], -.1, -.08, (3, 4, 5))
    f.box(R, w.bounds[0] - .15, w.bounds[2] + .15, w.bounds[3], w.bounds[3] + .3, 0, .03)
f.reveal(B, door, -.22, 0)
f.relief("sash:blue", door, -.22, -.22, "none")
f.relief(R, s.LineString([(X(135), Y(525)), (X(189), Y(497)), (X(243), Y(525))]).buffer(.14, cap_style="flat"), 0, .09)
for a in (125, 232):
    f.box(R, X(a) - .09, X(a) + .09, .4, Y(550), 0, .1, (0, 4))
f.box(R, X(105), X(245), Y(473), Y(460), 0, .12)
f.box(R, X(105), X(560), Y(470), Y(455), 0, .06)
f.box(R, X(135), X(530), Y(165), Y(105), 0, .03)
h.sign("ST PETERS SCHOOLS", X(160), X(510), Y(147), Y(122), .03, "green:dark", .12)
f.box(R, 0, W, Y(182), Y(173), 0, .09)
f.box("yellow", X(245), X(284), Y(650), Y(595), 0, .04, (0, 4))
h.parapet(B, H)

# Great Windmill Street, the gabled front.
h.use(1)
f, X, Y, W = h.f, h.X, h.Y, h.W
E = Y(210)
arches = [f.opening(X(c), X(c + 27) - X(c), Y(775), Y(630), False) for c in ()]
def pointed(a, b, y0, spring, apex):
    return s.Polygon([(X(a), y0), (X(b), y0), (X(b), spring), (X((3 * b + a) / 4), (spring + 3 * apex) / 4), (X((a + b) / 2), apex),
                      (X((3 * a + b) / 4), (spring + 3 * apex) / 4), (X(a), spring)])
ground = [pointed(a, b, Y(y), Y(690), Y(638)) for a, b, y in ((180, 238, 775), (268, 330, 808), (355, 410, 775))]
mid = h.wins([(215, 243), (282, 306), (316, 340), (380, 407)], 470, 545)
small = h.wins([(218, 242), (283, 304), (317, 338), (382, 406)], 430, 462)
up = [f.opening(X(a), (X(30) - X(0)) / 2, Y(318), Y(232), True, 6) for a in (300, 343)] + h.wins([(222, 248), (393, 423)], 250, 310)
holes = ground + mid + small + up
h.face(Y_, DEEP, E, holes)
for w in mid + small + up:
    win(w, False, rail=w in up)
for w in ground:
    f.reveal(Y_, w, -.2, 0)
    f.relief("glass", w, -.2, -.2, "none")
    c = (w.bounds[0] + w.bounds[2]) / 2
    f.box("sash", c - .06, c + .06, w.bounds[1], Y(690), -.2, -.17, (3, 4, 5))
for w in ground:
    f.relief(R, w.buffer(.17, join_style="mitre", mitre_limit=1.5).difference(w).intersection(s.box(0, Y(690), W, 99)), 0, .07)
for a, b in ((170, 268), (330, 455)):
    f.box(R, X(a), X(b), Y(625), Y(612), 0, .08)
ring = s.Point(X(300), Y(590)).buffer(.6, quad_segs=2)
f.relief(R, ring.difference(ring.buffer(-.16, quad_segs=1)), 0, .09)
f.relief("green:dark", ring.buffer(-.16), 0, .01, "none")
f.bump(R, X(300), Y(580), .17, .01, .08, 6)
for a, b in ((212, 246), (278, 344), (377, 411)):
    f.box(R, X(a), X(b), Y(470), Y(462), 0, .06)
for py, o in ((548, .07), (388, .1), (322, .08)):
    f.box(R, 0, W, Y(py) - .06, Y(py) + .06, 0, o, (4,))
arc = s.Point(X(322), Y(232)).buffer(X(372) - X(322), quad_segs=3)
arc = arc.difference(arc.buffer(-.18)).intersection(s.box(0, Y(232), W, 99))
f.relief(R, arc, 0, .08)
eye = s.Point(X(322), Y(207)).buffer(.16, quad_segs=2)
gable = s.Polygon([(0, E), (W, E), (W / 2, Y(80))])
f.relief(Y_, gable, -.3, 0)
f.relief("glass", eye, .005, .008, "none")
f.relief(R, eye.buffer(.08, quad_segs=1).difference(eye), 0, .04)
for a, b in (((0, E), (W / 2, Y(80))), ((W / 2, Y(80)), (W, E))):
    f.beam("slate", a, b, .18, .5, -.15)
f.gable("slate", .05, W - .05, E - .02, Y(80) - E, -6, -.3)
for a, b in ((0, .6), (W - .6, W)):
    f.box(R, a, b, E - .2, E, 0, .1)
f.box(R, W / 2 - .05, W / 2 + .05, Y(80), Y(80) + .75, -.2, -.1)
f.box(R, W / 2 - .24, W / 2 + .24, Y(80) + .42, Y(80) + .53, -.2, -.1)
f.box("sash:blue", X(200), X(255), Y(820), Y(783), 0, .04, (0, 4))
h.chimneys(B, H)
h.save()
