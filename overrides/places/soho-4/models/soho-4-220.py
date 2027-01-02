from extra_r6 import *

B, P, K = "brick", "stone", "brick:dark"
h = Big("220", BASE | {B: (0x5f3a33, 0, .9), K: (0x45302c, 0, .9), P: (0xbdb8ae, 0, .8), "sash": (0xd9d6cc, 0, .7), "wood": (0x1b1a1a, 0, .6),
                       "red": (0x8c2226, 0, .6), "stucco": (0xc9bd9c, 0, .7), "gold": (0xc8b070, .4, .4)}, [(125, 833, 735, .0205)], 11.9)
f, X, Y, W = h.f, h.X, h.Y, h.W
H, M = 11.9, Y(182)
h.mass(B, 4, [(-1, 2.5, 11.5), (2.5, 60, 12.4)], rec=.35, room=False)
f.relief(B, s.box(0, DEEP, W, H), -.85, 0, "all", False)
C0, C1 = X(270), X(680)
def arch(a, b, y0, y1, n=8):
    c, r = (X(a) + X(b)) / 2, (X(b) - X(a)) / 2
    return ell(c, r, Y(y0), Y(y1) - r, Y(y1), n)
def doorway(a, b, y0, y1, fan0, fan1, fy, fh, step):
    """A door in a white frame with a blind or glazed arch above it."""
    d = s.box(X(a), step, X(b), Y(y1))
    c, r = (X(fan0) + X(fan1)) / 2, (X(fan1) - X(fan0)) / 2
    return d, ell(c, r, Y(fy), Y(fy) + .02, Y(fh), 8)
left, right, mid = doorway(178, 222, 0, 600, 172, 234, 578, 543, .3), doorway(725, 775, 0, 605, 715, 780, 578, 545, .15), doorway(425, 507, 0, 590, 418, 512, 563, 519, .1)
wl, wr = arch(182, 234, 432, 260), arch(720, 778, 432, 250)
h.face(B, DEEP, H, [*left, wl], s1=C0)
h.face(B, DEEP, H, [*right, wr], s0=C1)
for w in (wl, wr):
    h.mwin(w, B, (), (.47,), "sash", .06, .05, -.2, (3, 6))
def door(pair, pilaster, y):
    d, fan = pair
    f = h.f
    x0, h0, x1, h1 = d.bounds
    f.reveal(B, d, -.25, 0)
    h.flat("wood", d, -.25)
    for a, b in ((.3, 1.0), (1.15, h1 - h0 - .2)):
        for q in (.27, .73):
            c, r = x0 + (x1 - x0) * q, (x1 - x0) * .17
            h.flat(K, s.box(c - r, h0 + a, c + r, h0 + b), -.235)
    f.reveal(B, fan, -.18, 0)
    h.flat("glass" if pilaster > .24 else K, fan, -.18)
    if pilaster > .24:
        c = (x0 + x1) / 2
        for q in (-.55, 0, .55):
            line(f, "sash", (c, fan.bounds[1]), (c + q * 1.1, fan.bounds[3] - .05 - abs(q) * .35), .03, -.16)
    for a, b in ((x0 - pilaster, x0), (x1, x1 + pilaster)):
        f.box("sash", a, b, 0, h1, -.05, .1, (0, 4))
    f.box("sash", x0 - pilaster, x1 + pilaster, h1, h1 + .24, -.05, .1, (4,))
    f.box("sash", x0 - pilaster - .1, x1 + pilaster + .1, h1 + .24, h1 + .36, -.05, .2, (4,))
    f.box(P, x0 - pilaster - .1, x1 + pilaster + .1, 0, h0, -.25, .15, (0, 4))
door(left, .2, 578)
door(right, .2, 578)
f.box(P, 0, C0, Y(437), Y(430), 0, .1, (4,))
f.box(P, C1, W, Y(437), Y(430), 0, .1, (4,))
for a, b in ((0, C0), (C1, W)):
    f.box(K, a, b, Y(205), Y(198), 0, .1, (4,))
    f.box(P, a, b, H, H + .12, -.85, .14)
for a in (147, 820):
    h.pipe(a, 0, Y(260), .1)
    f.box("iron", X(a) - .17, X(a) + .17, Y(262), Y(235), 0, .25)
# The middle stands out a little.
f = h.step(-.1)
niches = [arch(a, b, 428, y, 10) for a, b, y in ((322, 384, 250), (430, 505, 243), (558, 622, 248))]
wins = [h.rect(a, b, 495, 627) for a, b in ((320, 380), (555, 617))]
h.face(B, DEEP, M, [*mid, *niches, *wins], s0=C0, s1=C1)
door(mid, .26, 563)
for w in niches:
    f.reveal(B, w, -.6, 0)
    h.flat(K, w, -.6)
    x0, h0, x1, h1 = w.bounds
    ring = w.buffer(.2, join_style="mitre").difference(w).intersection(s.box(0, h1 - (x1 - x0) / 2, W, 99))
    h.flat(K, ring, .015)
for w in wins:
    h.mwin(w, B, (), (.5,), "iron", .05, .05, -.2, (5, 3), "iron")
    f.box("sash", w.bounds[0] - .1, w.bounds[2] + .1, w.bounds[1] - .18, w.bounds[1] - .02, 0, .08, (4,))
f.box("red", X(316), X(382), Y(680), Y(643), 0, .05, (4,))
f.box("red", X(556), X(620), Y(684), Y(643), 0, .05, (4,))
f.box(P, C0 + .02, X(412), 0, Y(714), 0, .04, (0, 4))
f.box(P, X(522), C1 - .02, 0, Y(714), 0, .04, (0, 4))
f.box(P, C0, C1, Y(437), Y(427), 0, .1, (4,))
f.box(K, C0, C1, Y(213), Y(206), 0, .08, (4,))
# Plain figures in the niches: an angel, and one that kneels. The middle one stands nearly hidden by a blur.
def figure(w, tall, wings, lean=0):
    x0, h0, x1, _ = w.bounds
    c, y = (x0 + x1) / 2, h0 + .35
    f.box(P, c - .32, c + .32, y - .16, y, -.55, -.05, (4,))
    f.lathe("stucco", c, -.32, [(.25, y), (.2, y + tall * .3), (.17, y + tall * .55), (.2, y + tall * .76), (.07, y + tall * .85)], 7)
    f.lathe("stucco", c + lean, -.28, [(.02, y + tall * .82), (.1, y + tall * .9), (.02, y + tall)], 6)
    if wings:
        for q in (-1, 1):
            f.relief("stucco", s.Polygon([(c + q * .1, y + tall * .4), (c + q * .36, y + tall * .55), (c + q * .38, y + tall * .88), (c + q * .12, y + tall * .78)]), -.46, -.38)
    f.beam("stucco", (c - .2, y + tall * .7), (c + .16, y + tall * .55), .09, .1, -.12)
figure(niches[0], 1.35, True)
figure(niches[2], 1.05, False, .06)
# The low gable and its cross.
f.cornice(P, C0 - .05, C1 + .05, M - .12, M + .08, .2)
mid_x, top = (C0 + C1) / 2, Y(95)
h.pitch(B, "slate", C0, C1, M + .08, top - M - .08, -3.2, .0)
f.relief(P, s.Polygon([(C0 - .05, M + .08), (mid_x, top + .05), (C1 + .05, M + .08), (C1 - .8, M + .08), (mid_x, top - .2), (C0 + .8, M + .08)]), 0, .16)
f.box(P, mid_x - .12, mid_x + .12, top - .05, top + .2, -.2, .1)
f.box("gold", mid_x - .05, mid_x + .05, top + .2, top + 1.6, -.1, 0)
f.box("gold", mid_x - .42, mid_x + .42, top + 1.1, top + 1.2, -.1, 0)
h.use(0)
h.chimneys(B, 12.4)
h.save()
