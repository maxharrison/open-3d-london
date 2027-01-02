from big_r2 import *


def quoin(a, b, y0, y1, n, d=.12, name="stone", dark="stone:dark"):
    """A strip of blocks: one box with dark joints."""
    h.f.box(name, a, b, y0, y1, 0, d, (0, 1, 4))
    for k in range(1, n):
        y = y0 + k * (y1 - y0) / n
        h.f.relief(dark, s.box(a, y - .025, b, y + .025), d + .012, d + .012, "none")


C, B, K, D = "stone", "brick", "iron", "stone:dark"
h = Big("137", BASE | {C: (0xb5aea4, 0, .8), B: (0x7d3f33, 0, .9), D: (0x807a72, 0, .9), "sash:blind": (0xb9bcb5, 0, .5)},
        {"a": ("137a", "137a", 3.9, 24.3), "b": ("137b", "137b", 1.8, 17.4)})
BANDS = (4.6, 8.7, 12.8)
T = 17.0
f = h.use("a")
X, W = h.X, h.W
M0, M1 = X(8.1), X(16.4)        # the lower middle of Upper John Street
S1, S2 = 1.7, 3.2               # the steps of the roof, behind that street
WB = h.sides["b"][0].length
BL = h.use("b") and h.X(4.3)
z = h.zone
h.mass([(z("a", -9, 40, S2, 60).intersection(z("b", BL, 40, -2, 60)), 25.2, C, "slate"),
        (z("a", -9, 40, S2, 60), 21.2, C, "slate"),
        (z("a", M0, M1, S1, S2), T, C, "slate"), (z("a", M0, M1, -2, S1), 12.7, B, "slate"), (None, T, B, "slate")])


def band(a, b, y, out=.24, t=.42):
    f = h.f
    f.relief(D, s.box(a, y - .12, b, y + .08), .05, .05, "none")
    f.box(C, a, b, y + .08, y + t, 0, out, (4,))


def tall(c, half, y, frame=True):
    """A tall window with a cross bar."""
    w = s.box(c - half, y, c + half, y + 2.45)
    h.pane(w, B, 2, 2, -.2, sill=None, split=.78)
    h.f.box(C, c - half - .1, c + half + .1, y - .5, y, 0, .08, (4,))
    if frame:
        for k in (-1, 1):
            a = c + k * (half + .17)
            h.f.relief(C, s.box(a - .15, y - .5, a + .15, y + 2.8), .07, .07, "none")
            for q in (.9,):
                h.f.relief(D, s.box(a - .15, y + q, a + .15, y + q + .05), .085, .085, "none")
    return w


def glassfloor(d, s0, s1, y0, y1, n):
    """A row of panes on a wall that stands back d metres."""
    f = h.f
    f.relief("sash", s.box(s0, y0, s1, y1), -d + .03, -d + .03, "none")
    p = (s1 - s0) / n
    for k in range(n):
        for a, b in ((y0 + .06, y1 - .55), (y1 - .48, y1 - .06)):
            f.relief("glass", s.box(s0 + k * p + .05, a, s0 + (k + 1) * p - .05, b), -d + .05, -d + .05, "none")


# Upper John Street.
f = h.use("a")
cs = [X(c) for c in (7.15, 9.4, 11.95, 14.8, 18.0, 21.6)]
piers = [X(c) for c in (6.15, 8.1, 10.55, 13.3, 16.4, 19.75)] + [W - .4]
ST = X(5.85)
holes = []
for i, c in enumerate(cs):
    for k, y in enumerate((5.6, 9.7, 13.75)):
        if k < 2 or i in (0, 4, 5):
            holes.append(tall(c, .5, y, False))
slits = []
for y in (5.6, 9.7, 13.75):
    w = s.box(X(4.75), y, X(5.1), y + 1.6)
    slits.append(w)
    h.pane(w, C, 1, 1, -.2, sill=None)
h.face(C, 4.6, T, slits, 0, 0, ST)
for a, b, top in ((ST, M0, T), (M0, M1, 12.8), (M1, W, T)):
    h.face(B, 4.6, top, [q for q in holes if a < q.centroid.x < b], 0, a, b)
for i, c in enumerate(piers):
    for k in range(3 if i in (0, 1, 4, 5, 6) else 2):
        quoin(c - .33, c + .33, BANDS[k] + .4, (BANDS + (T,))[k + 1] - .1, 4)
for y in BANDS:
    band(ST if y > 5 else 0, W, y, .24 if y < 6 else .4)
for a, b in ((0, M0), (M1, W)):
    band(a, b, T - .1, .75, .5)
# The brick slopes beside the glass floors.
f.relief(B, s.Polygon([(M0, 13.2), (X(10.3), 13.2), (M0, 15.6)]), -.3, 0)
f.relief(B, s.Polygon([(X(13.7), 13.2), (M1, 13.2), (M1, 16.4)]), -.3, 0)
f.box(C, X(10.3), X(13.7), 13.2, 13.75, -.3, .05, (0,))
for a, b in ((8.9, 11.0), (11.3, 13.3), (13.6, 15.7)):
    glassfloor(S1, X(a), X(b), 14.0, 16.2, 3)
f.box(D, M0, M1, 16.5, T + .1, -S1, -S1 + .8, (4,))
for a, b in ((4.5, 8.0), (8.8, 12.2), (12.6, 15.9), (16.8, 19.6), (20.2, 23.4)):
    glassfloor(S2, X(a), X(b), 17.9, 20.2, 1)
f.box(D, 0, W, 20.7, 21.2, -S2, -S2 + .8, (4,))
# The ground floor: wide office windows under flat curves, and the glass door.
wide = [h.R(a, b, 1.25, 3.7) for a, b in ((6.45, 7.8), (8.5, 10.15), (13.75, 15.95), (16.9, 19.3), (20.25, 23.1))]
sides = [h.R(10.95, 11.45, 1.0, 3.7), h.R(12.35, 12.85, 1.0, 3.7)]
door = h.R(11.52, 12.28, .1, 3.7)
little = h.R(4.3, 4.9, 1.4, 2.5)
h.face(C, DEEP, 4.6, wide + sides + [door, little])


def office(w, n=2):
    h.pane(w, C, n, 2, -.2, sill=C, split=.8)
    x0, _, x1, y1 = w.bounds
    f.relief(D, h.segment(x0 - .1, x1 + .1, y1 + .1, .3, .1, 3), .03, .03, "none")


for w in wide:
    office(w)
for w in sides:
    h.pane(w, C, 1, 2, -.2, sill=None, split=.8)
h.pane(little, C, 1, 1, -.2, sill=None)
h.leaves(door, C, "sash", 1, low=.5, top=.85)
f.relief("glass", s.box(door.bounds[0] + .08, 3.0, door.bounds[2] - .08, 3.62), -.21, -.21, "none")
for c in piers:
    quoin(c - .33, c + .33, 0, 4.45, 5, .14)
for y in np.arange(.6, 4.3, 1.0):
    f.relief(D, s.box(0, y, X(4.2), y + .04), .015, .015, "none")
for a, b in ((0, X(10.5)), (X(13.3), W)):
    f.railing(K, a, b, .05, 1.6, .25, .65)

# Golden Square.
f = h.use("b")
X, W = h.X, h.W
Y0, Y1 = X(7.05), X(11.65)
cs = [X(c) for c in (3.75, 5.75, 13.1, 15.3)]
holes = [tall(c, .5, y) for c in cs for y in (5.6, 9.7, 13.75)]
h.face(B, 4.6, T, [q for q in holes if q.centroid.x < Y0], 0, 0, Y0)
h.face(B, 4.6, T, [q for q in holes if q.centroid.x > Y1], 0, Y1, W)
bay = []
for y in (5.5, 9.6, 13.7, 17.8):
    w, v = h.R(7.5, 10.2, y, y + 2.75), h.R(10.65, 11.45, y, y + 2.75)
    bay += [w, v]
    h.pane(w, C, 2, 2, -.1, sill=None, split=.82)
    h.pane(v, C, 1, 2, -.1, sill=None, split=.82)
h.face(C, 4.6, 21.4, bay, 0, Y0, Y1)
for a in (Y0 + .15, X(10.43), Y1 - .1):
    f.box(C, a - .15, a + .15, 4.9, 21.2, 0, .24, (0, 1, 4))
for c in (.4, W - .4):
    for k in range(3):
        quoin(c - .4, c + .4, BANDS[k] + .4, (BANDS + (T,))[k + 1] - .1, 4)
for a, b in ((0, Y0), (Y1, W)):
    for y in BANDS:
        band(a, b, y, .24 if y < 6 else .4)
    band(a, b, T - .1, .75, .5)
for y in (*BANDS, T - .1):
    band(Y0, Y1, y, .26 if y < 6 else .55)
band(Y0 - .1, Y1 + .1, 21.1, 1.0, .5)
# The floors above the cornice.
up = [h.R(4.75, 6.85, 17.9, 20.4), h.R(12.0, 14.5, 17.9, 20.4), h.R(15.1, 15.9, 17.9, 20.0), h.R(5.3, 6.35, 22.0, 23.9), h.R(12.75, 13.75, 22.0, 23.9), h.R(15.1, 15.9, 22.0, 23.6),
      h.R(8.2, 10.6, 22.0, 24.6)]
for w, n in zip(up, (3, 4, 1, 2, 2, 1, 3)):
    h.pane(w, C, n, 2, -.2, sill=None, split=.75)
h.face(C, T, 21.3, [up[0]], 0, BL, Y0)
h.face(C, T, 21.3, up[1:3], 0, Y1, W)
h.face(C, 21.2, 25.2, up[3:], 0, BL, W)
for a, b, w in ((4.75, 6.95, up[3]), (11.9, 14.6, up[4])):
    f.relief(B, h.R(a, b, 21.7, 24.5).difference(w), .03, .03, "none")
f.relief(B, s.Polygon([(.8, T + .4), (BL, T + .4), (BL, 19.6), (BL * .7, 19.2), (.8, 18.3)]), -.3, 0)
f.box(C, 0, .8, T + .4, 18.4, -.3, .1, (0,))
band(BL, Y0, 21.1, .6)
band(Y1, X(14.9), 21.1, .6)
band(BL, W, 24.9, .7, .5)
for a, b in ((BL, BL + .45), (X(14.6), X(14.95))):
    quoin(a, b, T + .4, 21.0, 4, .1)
    quoin(a, b, 21.6, 24.8, 5, .1)
# The ground floor with the entrance at the right.
win, mid_, slim = h.R(2.5, 4.9, 1.25, 3.7), h.R(8.1, 10.3, 1.25, 3.7), h.R(10.65, 11.25, 1.25, 3.7)
door = h.R(13.85, 16.25, .1, 3.6)
h.face(C, DEEP, 4.6, [win, mid_, slim, door])
office(win)
office(mid_)
h.pane(slim, C, 1, 2, -.2, sill=C, split=.8)
h.leaves(door, C, "sash", 4, low=.3, top=.8)
f.relief(D, h.segment(door.bounds[0] - .1, door.bounds[2] + .1, 3.7, .35, .1, 3), .03, .03, "none")
for a, b in ((0, 2.35), (5.05, 7.9), (11.45, 13.6), (16.5, 17.4)):
    for y in np.arange(.6, 4.3, 1.0):
        f.relief(D, s.box(max(X(a), 0), y, X(b), y + .04), .015, .015, "none")
f.railing(K, 0, X(12.0), .05, 1.6, .25, .65)
h.save()
