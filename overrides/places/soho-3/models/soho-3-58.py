from block import *

B, P, R, C, U, D = "brick", "stucco", "brick:dark", "stone", "sash:blue", "sash:dark"
h = Block("58", BASE | {B: (0x8e513a, 0, .9), R: (0x673426, 0, .9), P: (0xa99ba2, 0, .85), C: (0xd6d0c4, 0, .8),
                        U: (0x1c2a72, 0, .6), D: (0x34353a, 0, .6), "stone:pink": (0x7c6259, 0, .7), "in": (0xb04438, 0, .8), "lamp": (0xffd8a0, 0, .4)},
          [(105, 775, 945, 72), (45, 590, 945, 72), (0, 458, 945, 72)])
H = h.H
head = 3.7
h.body(B, head)
F1, F2, F3 = (5.55, 7.85), (9.85, 11.8), (14.25, 15.75)

def column(f, c, wall, trim, w=.55, mid=True):
    o = [s.box(c - w, *F1[:1], c + w, F1[1]), s.box(c - w, F2[0], c + w, F2[1]), s.box(c - w + .05, F3[0], c + w - .05, F3[1])]
    return o

def dress(f, o, wall, trim, fat):
    for k, q in enumerate(o):
        x0, y0, x1, y1 = q.bounds
        f.reveal(wall, q, -.16, 0)
        f.relief("glass", q, -.16, -.16, "none")
        f.relief("sash", q.difference(q.buffer(-.07, join_style="mitre")), -.14, -.14, "none")
        f.relief("sash", s.box(x0, (y0 + y1) / 2 - .03, x1, (y0 + y1) / 2 + .03), -.135, -.135, "none")
        if k == 0:
            f.relief(trim, q.buffer(.16, join_style="mitre").difference(q), .03, .03, "none")
            f.gable(trim, x0 - .22, x1 + .22, y1 + .45, .55, 0, .1)
        else:
            f.box(trim, x0 - .16, x1 + .16, y1 + .18, y1 + .3, 0, .05, (3, 4, 5))
            f.box(trim, (x0 + x1) / 2 - .09, (x0 + x1) / 2 + .09, y1, y1 + .5, 0, .07, (0, 4))
        if k == 1:
            f.box(trim, x0 - .15, x1 + .15, y0 - .3, y0, 0, .1)
            f.box("iron", x0 - .1, x1 + .1, y0 + .28, y0 + .32, .1, .13, (0, 3, 4, 5))
        if k == 2:
            f.box(trim, x0 - .08, x1 + .08, y0 - .1, y0, 0, .08, (0, 3, 4, 5))

def rustic(f, a, b):
    for k in range(8):
        y = 5.1 + k * 1.38
        if y < 12.5 or 13.9 < y < 15.5:
            f.box(R, a, b, y, y + 1.05, 0, .09, (3, 4, 5))

def cornices(f, s0, s1, trim):
    f.cornice(trim, s0, s1, 13.15, 13.85, .3, ends=False)
    f.cornice(trim, s0, s1, 16.15, 16.75, .22, ends=False)

def fascia(f, s0, s1):
    f.box(U, s0, s1, 3.75, 4.85, -.05, .1)
    f.box(U, s0, s1, 4.85, 5.1, 0, .15)

def shops(f, spans, pane=True):
    holes = [s.box(a, .55, b, 3.45) for a, b in spans]
    h.face(U, DEEP, head, holes)
    for q, (a, b) in zip(holes, spans):
        h.win(q, U, 2, 1, -.14, None, U, False, "clear")
        f.box(U, a, b, 2.55, 2.65, -.14, -.08, (4,))
    return holes

def pier(f, a, b):
    f.box("stone:pink", a, b, 0, 3.7, 0, .1, (0, 4))

# Rupert Street
h.use(0)
f, W = h.f, h.W
split = h.X(405)
cols = [h.X(210), h.X(340), h.X(505), h.X(625)]
ups = [column(f, c, None, None) for c in cols]
h.face(P, head, H, ups[0] + ups[1], s1=split)
h.face(B, head, H, ups[2] + ups[3], s0=split)
for i, o in enumerate(ups):
    dress(f, o, P if i < 2 else B, C if i < 2 else R, i)
cornices(f, 0, split, C)
cornices(f, split, W, R)
rustic(f, W - 1.0, W)
for k in range(8):
    y = 5.1 + k * 1.38
    if y < 12.5:
        f.box(P, 0, .5, y, y + 1.05, 0, .08, (3, 4, 5))
f.box("iron", .55, .65, 5.1, 13.1, 0, .11)
h.parapet(P, H, C)
f.box("sash", split - .45, split + .45, 5.75, 6.25, 0, .03)
shops(f, [(h.X(160), h.X(392)), (h.X(443), h.X(722))])
for a, b in ((110, 150), (398, 437), (728, 773)):
    pier(f, h.X(a), h.X(b))
fascia(f, 0, W)
h.sign("PROWLER", h.X(255), h.X(578), 4.05, 4.65, .12, "sash")

# Tisbury Court
h.use(1)
f, W = h.f, h.W
cols = [h.X(240), h.X(413)]
ups = [column(f, c, None, None) for c in cols]
h.face(B, head, H, sum(ups, []))
for o in ups:
    dress(f, o, B, R, 0)
cornices(f, 0, W, R)
rustic(f, 0, 1.0)
rustic(f, W - .75, W)
h.parapet(B, H, C)
win = s.box(h.X(115), .55, h.X(360), 3.45)
shut = s.box(h.X(392), .04, h.X(455), 3.4)
door = s.box(h.X(475), .04, h.X(535), 2.6)
top = s.box(h.X(475), 2.75, h.X(535), 3.5)
h.face(U, DEEP, head, [win, shut, door, top])
h.win(win, U, 4, 1, -.14, None, U, False, "clear")
f.reveal(U, shut, -.16, 0)
f.relief("sash", shut, -.16, -.16, "none")
for k in range(5):
    f.box(D, h.X(392), h.X(455), .25 + k * .65, .29 + k * .65, -.16, -.145, (0, 4))
h.door(door, U, U, 0, -.2, False, U)
h.win(top, U, 1, 1, -.14, None, U, False, "glass")
for a, b in ((75, 105), (363, 388), (540, 585)):
    pier(f, h.X(a), h.X(b))
fascia(f, 0, W)

# The corner between them, and Brewer Street, which no photo shows.
h.use(2)
h.face(B, DEEP, H, [])
h.parapet(B, H, C)
o = h.j["origin"]
g = Front(h.m, (529609.92 - o[0], 180912.66 - o[1]), (529610.92 - o[0], 180912.28 - o[1]), inside=h.mid)
L = g.length
g.relief(U, s.box(0, DEEP, L, 3.75), .004, .004, "none")
g.box(U, 0, L, 3.75, 4.85, 0, .12)
g.box(U, -.05, L + .05, 4.85, 5.1, 0, .15)
for y0, y1 in (F1, F2):
    g.relief("glass", s.box(L * .3, y0, L * .7, y1), .006, .006, "none")
    g.relief(R, s.box(L * .3, y0, L * .7, y1).buffer(.1, join_style="mitre").difference(s.box(L * .3, y0, L * .7, y1)), .03, .03, "none")
g.relief("clear", s.box(.12, .55, L - .12, 3.45), .01, .01, "none")
g.cornice(R, 0, L, 13.15, 13.85, .3, ends=False)
g.cornice(R, 0, L, 16.15, 16.75, .22, ends=False)
h.use(0)
h.chimneys(B, H)
h.save()
