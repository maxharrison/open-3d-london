from big_r1 import *

S, W2, K, V = "stone", "wood", "sash:black", "sash:wine"
h = Big("151", BASE | {S: (0xbcaa94, 0, .85), W2: (0x5f2e1f, 0, .6), K: (0x33302f, 0, .5), V: (0x5a1e2a, 0, .7), "green": (0x3c4a2c, 0, .9), "cloth": (0xb9a79a, 0, .8),
                       "lamp": (0xffd08a, 0, .4), "sash:cream": (0xe6dcc4, 0, .6)}, {"a": ("151a", "151a", 90, 950)})
f = h.use("a")
X, W = h.X, h.W
L, Z = X(273), X(800)
h.mass([(h.zone("a", -5, 30, -2, 3.7), 17.0, S, "slate"), (None, 20.8, S, "slate")], [("a", X(272), X(915), 4.3, "in", W2)])
mid = ((335, 435), (510, 610), (680, 775))
ends = ((186, 228), (846, 889))
first = [h.R(a - 8, b + 8, 5.5, 7.6) for a, b in mid] + [h.R(182, 222, 5.5, 7.6), h.R(856, 896, 5.5, 7.6)]
second = [h.R(a, b, 8.65, 9.95) for a, b in mid + ends]
third = [h.R(a, b, 11.35, 12.5) for a, b in ((358, 408), (536, 584), (702, 748)) + ends]
oc = [h.oculus(X(c), 16.1, .62, S, None, 8) for c in (384, 560, 726)]
side = [h.R(a, b, 15.55, 16.75) for a, b in ((160, 212), (856, 898))]
bays = [h.R(274, 440, .05, 4.35), h.R(475, 628, .05, 4.35), h.R(658, 812, .05, 4.35), h.R(840, 910, .05, 3.9)]
door = h.R(188, 228, 0, 3.6)
h.face(S, DEEP, 17.7, first + second + third + oc + side + bays + [door])
for w in first[:3]:
    h.pane(w, S, 3, 2, -.35, sill=None, split=.45)
for w in second[:3]:
    h.pane(w, S, 3, 2, -.18, sill=None, split=.6)
for w in first[3:] + second[3:] + third:
    h.pane(w, S, 2, 2, -.2, sill=None, split=.6)
for w in side:
    f.reveal(S, w, -.4, 0)
    f.relief(K, w, -.4, -.4, "none")
for w in oc:
    h.pane(w, S, 1, 1, -.35, sill=None)
    f.relief(S, w.buffer(.16, join_style="mitre").difference(w), 0, .1)
    c, y = w.centroid.x, 16.1
    f.box(S, c - .13, c + .13, y + .6, y + 1.0, 0, .15, (4,))
    for q in (-1, 1):
        f.box(S, c + q * .95 - .2, c + q * .95 + .2, 15.3, 15.75, 0, .1, (4,))
# Frames of the windows.
for w in first + second + third:
    x0, y0, x1, y1 = w.bounds
    f.box(S, x0 - .28, x1 + .28, y1 + .14, y1 + .3, 0, .15, (4,))
    for c in (x0 - .16, x1 + .16):
        f.box(S, c - .07, c + .07, y0 - .1, y1 + .14, 0, .06, (0, 1, 4))
for w in first:
    h.balusters(S, w.bounds[0] - .05, w.bounds[2] + .05, 5.0, 5.48, -.02, .36)
# Courses over the whole width.
for y, t, o in ((4.55, .2, .15), (4.75, .15, .25), (8.05, .2, .2), (8.25, .15, .35), (8.5, .1, .1), (10.35, .12, .1), (11.0, .12, .08), (13.2, .12, .1)):
    f.box(S, 0, W, y, y + t, 0, o, (4,))
f.cornice(S, 0, W, 14.0, 15.2, .75)
f.row(S, 0, W, .8, .28, 14.1, 14.5, .1, .35)
f.cornice(S, 0, W, 17.0, 17.75, .5)
f.box(S, 0, W, 17.7, 17.78, -.45, .5)
# Giant pilasters with carved capitals.
for a, b in ((105, 155), (228, 270), (283, 300), (455, 487), (628, 660), (792, 808), (814, 845), (908, 940)):
    a, b = X(a), X(b)
    f.box(S, a, b, 8.6, 13.3, 0, .15, (0, 1, 4))
    f.box(S, a - .06, b + .06, 8.6, 8.85, 0, .2, (4,))
    f.box(S, a - .08, b + .08, 13.55, 13.75, 0, .25, (4,))
    if b - a > .5:
        f.box(S, a - .1, b + .1, 13.25, 13.55, 0, .3, (1, 4))
        f.box(S, a, b, 15.25, 17.0, 0, .1, (0, 1, 4))
for c in (205, 867):
    f.bump(S, X(c), 13.5, .32, 0, .3, 5)
# Curved gables over both ends, and round knobs between them.
for a, b in ((92, 285), (800, 950)):
    a, b = max(X(a), 0), min(X(b), W)
    g = h.segment(a - .15, b + .15, 17.75, 1.1, 0, 7).buffer(0)
    u = np.linspace(0, 1, 8)
    g = s.Polygon([(a - .15 + (b - a + .3) * q, 17.75 + 1.15 * (1 - (2 * q - 1) ** 2)) for q in u])
    f.relief(S, g, -2.6, .1)
    f.relief(S, h.segment(a - .15, b + .15, 17.95, 1.15, .28, 7), 0, .5)
    c = (a + b) / 2
    for q, y, r in ((0, 19.35, .3), (-.35, 19.15, .2), (.35, 19.15, .2)):
        f.lathe(S, c + q, .1, [(r, y - .3), (.03, y + r * 1.4)], 5)
for c in (471, 644):
    f.lathe(S, X(c), -.1, [(.35, 17.75), (.35, 18.2), (.2, 18.5), (.02, 18.65)], 6)
# Set-back roof.
h.mansard("slate", .2, W - .2, 17.0, 20.9, 3.0, 3.6, 4.2)
h.flue(S, "a", .3, 1.0, 1.2, 2.4, 17, 20.5, 2)
# Ground floor: white pillars, the restaurant between them.
for a, b in ((228, 272), (440, 474), (628, 658), (814, 838), (912, 950)):
    a, b = X(a), min(X(b), W)
    f.box(S, a, b, .25, 4.1, 0, .13, (0, 1, 4))
    f.box(S, a - .04, b + .04, 0, .25, 0, .15, (4,))
    f.box(S, a - .06, b + .06, 4.15, 4.45, 0, .15, (4,))
f.box(S, 0, X(150), .0, 4.4, 0, .1, (4,))
f.box(S, 0, X(228), 3.7, 4.4, 0, .15, (4,))
h.leaves(door, S, W2, 1, -.5, low=.9, top=1.4)
f.box(K, door.bounds[0] - .9, door.bounds[2], 1.75, 2.05, 0, .12, (4,))
for i, w in enumerate(bays[:3]):
    x0, y0, x1, y1 = w.bounds
    f.reveal(W2, w, -.3, 0)
    f.box(V, x0, x1, 3.8, 4.35, -.3, -.02, (1, 4))
    for k in range(4):
        q = x0 + (k + .5) * (x1 - x0) / 4
        f.box("lamp", q - .05, q + .05, 3.78, 3.86, -.02, .02, (1, 4))
    f.box(W2, x0, x1, 1.72, 2.12, -.3, .0, (4,))
    n = 4
    for k in range(n + 1):
        q = x0 + k * (x1 - x0) / n
        f.box(W2, max(x0, q - .05), min(x1, q + .05), .05, 3.8, -.3, -.2, (0, 1, 4))
    for k in range(n):
        a = x0 + k * (x1 - x0) / n
        b = a + (x1 - x0) / n
        f.relief("clear", s.box(a + .05, .3, b - .05, 1.72), -.26, -.26, "none")
        f.relief("clear", s.box(a + .05, 2.12, b - .05, 3.8), -.26, -.26, "none")
    f.box(W2, x0, x1, .0, .3, -.3, -.2, (0, 4))
    if i == 1:
        h.sign("MACELLAIO", x0 + .5, x1 - .5, 1.79, 2.05, 0, "sash:cream", .15)
    for k in range(4):
        q = x0 + k * (x1 - x0) / 4
        f.box("green", q, q + (x1 - x0) / 4, 2.1, 2.32 + .09 * (k * 5 % 3), -.25, .05 + .05 * (k * 7 % 3), (0, 4))
    c = (x0 + x1) / 2
    for q in (-.85, .85):
        f.box("cloth", c + q - .33, c + q + .33, .3, .76, -1.35, -.7, (0, 4))
        f.box(W2, c + q - .2, c + q + .2, .04, .95, -1.85, -1.5, (0, 4))
w = bays[3]
x0, y0, x1, y1 = w.bounds
f.reveal(W2, w, -.3, 0)
f.relief(W2, s.box(x0, .05, x1, 3.9).difference(s.box(x0 + .2, .5, x1 - .2, 1.7)), -.3, -.3, "none")
f.relief("clear", s.box(x0 + .2, .5, x1 - .2, 1.7), -.3, -.3, "none")
f.box(W2, (x0 + x1) / 2 - .05, (x0 + x1) / 2 + .05, .05, 1.75, -.3, -.24, (4,))
f.box(K, x0, x1, 1.75, 2.1, -.3, 0, (4,))
for k in range(4):
    f.box(K, x0 + .1, x1 - .1, 2.25 + k * .15, 2.33 + k * .15, -.3, -.24, (4,))
h.goods(X(300), X(800), (1.5, 2.0), (V, "sash:cream", "green"), 6)
h.lights(X(300), X(800), 2.9, -1.1, 6)
h.save()
