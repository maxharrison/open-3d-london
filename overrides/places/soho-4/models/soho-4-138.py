from big_r2 import *


def quoin(a, b, y0, y1, n, d=.12, name="stone", dark="stone:dark"):
    """A strip of blocks: one box with dark joints."""
    h.f.box(name, a, b, y0, y1, 0, d, (0, 1, 4))
    for k in range(1, n):
        y = y0 + k * (y1 - y0) / n
        h.f.relief(dark, s.box(a, y - .025, b, y + .025), d + .012, d + .012, "none")


def dormer(name, a, b, h0, h1, d0, d1, rise, n=2):
    f = h.f
    f.box(name, a, b, h0, h1, d0, d1, (0, 4))
    f.relief("sash", s.box(a + .18, h0 + .3, b - .18, h1 - .15), d1 + .02, d1 + .02, "none")
    p = (b - a - .5) / n
    for k in range(n):
        f.relief("glass", s.box(a + .27 + k * p, h0 + .38, a + .23 + (k + 1) * p, h1 - .23), d1 + .04, d1 + .04, "none")
    if rise:
        f.gable(name, a - .1, b + .1, h1, rise, d0, d1 + .1)
    else:
        f.box(name, a - .12, b + .12, h1, h1 + .15, d0, d1 + .15, (3, 4, 5))


C, K, D, O = "stone", "iron", "stone:dark", "wood"
h = Big("138", BASE | {C: (0xc6bcad, 0, .8), D: (0x8f887d, 0, .9), O: (0x8a5a30, 0, .6)}, {"a": ("138a", "138a", 4.5, 40.2)})
z = lambda a, b: h.zone("a", -20, 60, a, b)
h.mass([(z(17, 37), 28.2, C, "slate"), (z(3, 17), 25.4, "slate", "slate"), (z(37, 60), 23.8, C, "slate"), (None, 17.5, C, "slate")])
f = h.use("a")
X, W = h.X, h.W
P0, P1 = X(24.8), X(35.1)
wing = [X(c) for c in (6.5, 9.1, 11.8, 14.5, 17.25, 20.05, 23.0)] + [X(36.2)]
holes = []


def win(c, half, y0, y1, cols, frame=.24, sill=True, split=.68, rows=2):
    w = s.box(c - half, y0, c + half, y1)
    holes.append(w)
    h.pane(w, C, cols, rows, -.28, sill=C if sill else None, split=split)
    if frame:
        f.relief(C, s.box(c - half - frame, y0, c + half + frame, y1 + frame).difference(w), .07, .07, "none")
        f.box(C, c - half - frame, c + half + frame, y1 + frame, y1 + frame + .12, 0, .15, (1, 4))


for i, c in enumerate(wing):
    win(c, .74, 6.95, 9.15, 3, sill=False)
    win(c, .74, 10.6, 12.8, 3)
    win(c, .66, 15.2, 16.5, 2, 0, False, None, 1)
    if i:
        win(c, .78, 2.35, 5.0, 3, 0)
        w = s.box(c - .72, .25, c + .72, 1.6)
        f.relief("glass", w, .02, .02, "none")
        for k in (0, 4):          # the fan of stones over the window
            q = c + (k - 2) * .42
            f.relief(D, s.Polygon([(q - .2, 5.05), (q - .17, 5.05), (q - .17 + (k - 2) * .1, 5.75), (q - .2 + (k - 2) * .1, 5.75)]), .02, .02, "none")
# The side door.
side = s.box(wing[0] - .65, 1.2, wing[0] + .65, 5.0)
holes.append(side)
h.leaves(side, C, O, 1, glass=None)
f.relief("glass", s.box(wing[0] - .55, 4.0, wing[0] + .55, 4.9), -.2, -.2, "none")
f.box(C, wing[0] - .8, wing[0] + .8, 0, 1.2, 0, .24, (4,))
# The entrance bay.
mid = X(29.7)
for c, half, n in ((X(26.5), .58, 2), (mid, 1.1, 4), (X(32.95), .58, 2)):
    win(c, half, 7.0, 9.3, n, .2, False)
    win(c, half, 10.8, 13.0, n, .2)
    win(c, half, 15.95, 17.1, n, 0, False, None, 1)
for c in (X(26.5), X(32.75)):
    win(c, .42, 2.2, 4.15, 2, .1)
door = s.box(mid - 1.2, .5, mid + 1.2, 4.7)
holes.append(door)
h.leaves(door, C, O, 2, d=-.3, low=.9, top=1.5)
f.relief("glass", s.box(mid - .75, 3.5, mid + .75, 4.45), -.26, -.26, "none")
for k in (-1, 1):
    f.relief("glass", s.box(mid + k * 1.03 - .08, 1.3, mid + k * 1.03 + .08, 3.2), -.24, -.24, "none")
f.box(C, mid - 1.5, mid + 1.5, 0, .25, 0, .26, (0, 4))
f.box(C, mid - 1.4, mid + 1.4, .25, .5, 0, .16, (0, 4))
f.relief(C, door.buffer(.18, join_style="mitre").intersection(s.box(0, .5, W, 9)).difference(door), .06, .06, "none")
h.face(C, DEEP, 17.6, holes)
h.face(C, 17.4, 18.9, [], 0, P0, P1)
for c in (X(25.9), X(27.9), X(31.5), X(33.9)):
    f.box(C, c - .33, c + .33, 0, .95, 0, .26, (4,))
    f.lathe(C, c, 0, [(.25, .95), (.23, 4.85), (.26, 4.95)], 4, half=True)
    f.box(C, c - .33, c + .33, 4.95, 5.2, 0, .26, (4,))
f.box(C, P0 + .5, P1 - .5, 5.2, 5.9, 0, .26, (4,))
f.cornice(C, P0 + .2, P1 - .2, 5.95, 6.4, .6)
h.balusters(C, P0 + .3, P1 - .3, 6.4, 7.05, .42, 1.1)
for a, b in ((P0, P0 + .55), (P1 - .55, P1)):
    f.box(C, a, b, 6.4, 18.2, 0, .2, (0, 1, 4))
for c in (X(28.1), X(31.35)):
    f.box(C, c - .2, c + .2, 7.1, 13.2, 0, .12, (0, 1, 4))
    f.box(C, c - .2, c + .2, 13.1, 14.1, 0, .32, (4,))
    f.box(C, c - .24, c + .24, 14.1, 14.85, 0, .55, (4,))
# The rusticated ground floor.
for a, b in [(0, wing[0] - .8)] + [(p + .85, q - .85) for p, q in zip(wing[:6], wing[1:7])] + [(wing[6] + .85, P0), (P1, wing[7] - .85), (wing[7] + .85, W)]:
    for y in np.arange(2.5, 5.6, .95):
        f.relief(D, s.box(a, y, b, y + .045), .015, .015, "none")
for a, b in ((0, P0), (P1, W)):
    f.box(C, a or wing[0] + .7, b, 1.85, 2.1, 0, .12, (4,))
    f.box(C, a, b, 5.85, 6.05, 0, .2, (4,))
    f.box(C, a, b, 6.75, 6.95, 0, .18, (4,))
    f.cornice(C, a, b, 13.9, 14.95, .7, ends=False)
    f.row(C, a, b, 1.6, .5, 14.1, 14.3, .05, .5)
    f.cornice(C, a, b, 17.05, 17.6, .4, ends=False)
    h.balusters(C, a, b, 17.6, 18.5, .0, 1.1)
    f.railing(K, a + .1, b - .1, .05, 1.75, .25, .5)
for a, b in zip(wing[:6], wing[1:7]):
    c = (a + b) / 2
    f.box(C, c - .45, c + .45, 17.6, 18.55, -.14, .14, (0, 4))
f.cornice(C, P0, P1, 14.65, 15.7, .8)
f.row(C, P0, P1, 1.6, .5, 14.85, 15.05, .05, .6)
f.cornice(C, P0, P1, 18.1, 18.9, .5)
h.balusters(C, P0, P1, 18.9, 19.7, .1, 1.1)
# The slate roof with dormers, and a stone gable over the entrance.
h.mansard("slate", 0, W, 17.5, 23.5, 1.0, 2.7, 3.2)
for c in wing:
    dormer(C, c - .85, c + .85, 18.0, 19.9, -2.6, -.9, 0)
dormer(C, mid - 1.6, mid + 1.6, 18.8, 21.6, -2.8, -.5, 1.1, 3)
h.flue(C, "a", 0, .8, .9, 2.6, 17.4, 21.4, 1)
h.save()
