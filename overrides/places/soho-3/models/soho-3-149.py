from big_r1 import *

B, C, K, W2, S = "brick", "stucco", "sash:black", "wood", "stone"
P0, P1, P2, P3 = (529650.37, 180842.66), (529651.19, 180841.82), (529652.82, 180841.68), (529654.33, 180842.23)
h = Big("149", BASE | {B: (0x7f473b, 0, .9), "brick:brown": (0x6a473f, 0, .9), C: (0xded9ca, 0, .8), S: (0xc2b39c, 0, .85), K: (0x202124, 0, .5),
                       W2: (0x4d2c20, 0, .6), "lamp": (0xffb050, 0, .4), "stucco:board": (0xcfcfcd, 0, .7)},
        {"a": ("149a", "149a", 35, 1870), "b": ("149b", "149b", 222, 1250), "t1": (P0, P1, 0, 1), "t2": (P1, P2, 0, 1), "t3": (P2, P3, 0, 1), "c": ("149c", "149c", 0, 11.59)})
H, T = 15.6, 17.6
f = h.use("a")
X, W = h.X, h.W
k0 = X(1437)
h.mass([(h.zone("a", k0, 70, -5, 12).union(h.zone("c", -9, 20, -5, 6)), T - .3, S, "slate"), (None, H - .3, B, "slate")])
# Rupert Street, red brick. The pixels are those of the picture at 2000 wide.
cols = [(103, 150), (232, 277), (357, 403), (487, 533), (617, 663), (751, 797), (884, 932), (1022, 1070), (1164, 1214), (1308, 1360)]
up = [h.R(a - 5, b + 5, 11.9, 14.0) for a, b in cols]
md = [h.R(a - 5, b + 5, 7.75, 10.2) for a, b in cols]
blank = md[:3]
lo = [h.R(a, b, 4.75 if i else 4.1, 5.45) for i, (a, b) in enumerate(cols[3:])]
gate = h.R(90, 222, 0, 4.8)
doors = [h.R(a, b, .1, 2.75) for a, b in ((692, 760), (775, 845), (860, 932))]
win = [h.R(1020, 1063, 1.5, 2.7)]
h.face(B, DEEP, H, up + md[3:] + lo + [gate] + doors + win, 0, 0, k0)
for w in up + md[3:]:
    h.pane(w, C, 2, 2, -.3, .16, sill=None, split=.66)
    x0, y0, x1, y1 = w.bounds
for w in md:
    x0, y0, x1, y1 = w.bounds
    f.box(C, x0 - .16, x1 + .16, y1 + .16, 10.9, 0, .03, (0, 1, 4))
for w in blank:
    x0, y0, x1, y1 = w.bounds
    f.box(C, x0 - .16, x1 + .16, y0, y1 + .16, 0, .03, (0, 1, 4))
for w in lo:
    h.pane(w, C, 2, 1, -.2, .1, sill=None)
for y, t, o in ((5.5, .25, .12), (6.6, .25, .12), (6.85, .25, .17), (7.45, .2, .12), (11.0, .2, .12), (11.2, .22, .17), (11.65, .2, .12), (14.5, .25, .12), (14.75, .2, .17)):
    f.box(C, 0, k0, y, y + t, 0, o, (4,))
f.box(C, 0, k0, H, H + .1, -.45, .08)
for p in (45, 178, 305, 437, 555, 700, 835, 970, 1117, 1258, 1408):
    a, b = max(X(p) - .32, 0), min(X(p) + .32, k0)
    f.box(B, a, b, 7.65, H + .25, 0, .1, (0, 4))
    f.box(C, a - .03, b + .03, 6.85, 7.1, .1, .22, (1, 3, 4, 5))
    f.box(C, a - .03, b + .03, 11.2, 11.42, .1, .22, (1, 3, 4, 5))
for p in (462, 580, 955, 1236):
    f.box(K, X(p), X(p) + .12, 6.7 if p < 600 else 4.9, H, 0, .16, (0, 1, 4))
f.relief(C, s.box(gate.bounds[0] - .15, 0, gate.bounds[2] + .35, 5.05).difference(gate), 0, .06)
h.leaves(gate, C, K, 2, -.8, None)
f.box(C, X(245), X(455), .8, 4.3, 0, .05, (4,))
f.relief(C, s.box(X(678), 0, X(942), 3.65).difference(s.union_all(doors)), 0, .06)
for w in doors:
    h.leaves(w, C, K, 2, -.3, None)
h.pane(win[0], C, 2, 2, -.1, sill="stucco")
f.box(C, X(1008), X(1075), 1.35, 1.5, 0, .1, (4,))
f.box(C, X(1005), X(1078), 2.85, 3.65, 0, .05, (4,))
f.box(C, X(1145), X(1218), 1.3, 3.65, 0, .05, (4,))
for a, b, y0, y1 in ((948, 1000, 1.4, 2.9), (1087, 1141, 1.4, 2.9), (622, 650, .7, 2.7), (1238, 1420, .9, 3.6)):
    f.box(K, X(a), X(b), y0, y1, 0, .08, (4,))
for p in (678, 762, 1215):
    f.box("lamp", X(p) - .08, X(p) + .08, 3.3, 3.6, .1, .25, (1, 4))
h.blade(K, X(70), 7.2, 13.2, .25, 1.75, [("GIELGUD", .5, "sash", .85)], .3)


# The stone corner: one way to draw a bay for each front.
def storey(w, hood=True, arch=False):
    x0, y0, x1, y1 = w.bounds
    h.pane(w, S, 2 if x1 - x0 > .7 else 1, 2, -.3, sill=None, split=.66)
    if hood:
        f.box(S, x0 - .22, x1 + .22, y1 + .2, y1 + .36, 0, .15, (4,))


def courses(f, a, b):
    for y, t, o in ((5.75, .25, .12), (8.75, .2, .12), (8.95, .2, .2), (9.4, .15, .1), (12.6, .2, .12)):
        f.box(S, a, b, y, y + t, 0, o, (4,))
    f.cornice(S, a, b, 16.3, T, .5, ends=False)
    f.box(S, a, b, T, T + .06, -.45, .5)


rows = ((6.15, 8.2), (9.75, 11.8), (13.2, 15.2))
ws = [h.R(c - 25, c + 25, *r) for c in (1575, 1710, 1800) for r in rows]
open_ = [s.box(k0 + .6, 0, k0 + 1.7, 2.9), s.box(k0 + 2.2, 0, k0 + 3.3, 2.9), s.box(k0 + 5, 0, k0 + 7.4, 2.9), s.box(k0 + 8, .5, k0 + 9.8, 2.9)]
h.face(S, DEEP, T, ws + open_, 0, k0, W)
for w in ws:
    storey(w)
for w in open_:
    h.leaves(w, S, W2, 2, -.35)
courses(f, k0, W)
f = h.use("c")
W = h.W
ws = [s.box(c - .62, a, c + .62, b) for c in (4.9, 8.9) for a, b in rows]
ent = s.box(3.2, 0, 9.8, 2.75)
h.face(S, DEEP, T, ws + [ent])
for w in ws:
    storey(w)
for c in (3.0, 6.9, 10.8):
    f.box(S, c - .3, c + .3, 6.0, 16.3, 0, .1, (0, 1, 4))
courses(f, 0, W)
h.leaves(ent, S, W2, 6, -.4, low=.9, top=.9)
f.box("lamp", 3.3, 9.7, 2.1, 2.14, -.38, -.34, (4,))
for a, b in ((.6, 2.1), (10.1, 11.4)):
    f.box("stucco:board", a, b, .1, 2.7, 0, .1, (4,))
# Round turret with a tall window on each side.
for n in ("t1", "t2", "t3"):
    f = h.use(n)
    W = h.W
    a, b = W * .2, W * .8
    w = [f.opening(W / 2, W * .3, 6.15, 8.1, True, 4), s.box(a, 9.75, b, 11.8), s.box(a, 13.2, b, 15.2)]
    door = s.box(a, 0, b, 2.8)
    h.face(S, DEEP, T, w + [door])
    for x in w:
        h.pane(x, S, 2, 1, -.25, sill=None)
    h.leaves(door, S, K, 1, -.3)
region = h.plan.buffer(3).intersection(h.zone("t2", -.9, 2.6, -4, 1.6))
for y, t, o in ((5.75, .25, .12), (8.75, .35, .35), (12.6, .2, .15), (16.6, 1.0, .55)):
    h.ring(S, o, y, y + t, region)
# A low lead roof on the turret.
f = h.use("t2")
f.lathe("slate", h.W / 2, -1.3, [(1.9, T), (1.5, T + .8), (.5, T + 1.4), (.05, T + 2)], 6)
# Canopy round the corner, with the wide board on Shaftesbury Avenue.
h.ring(K, 2.0, 4.0, 4.75, h.zone("a", h.use("a") and h.X(575), h.W + .1, -3, .1), "slate")
h.ring("stucco:board", 2.2, 3.0, 5.6, h.zone("c", 0, h.sides["c"][0].length, -3, .1), K)
h.ring("stucco:board", 2.2, 3.0, 5.6, h.zone("t2", -3.4, h.sides["t2"][0].length + 3.4, -6, .3).difference(h.zone("c", -.001, 12, -6, 6)).difference(h.zone("a", -5, 45.64, -6, 6)), K)
f = h.use("a")
for k in range(8):
    q = h.X(590) + k * (h.W - h.X(590)) / 8
    f.box("slate", q, q + 1.5, 4.15, 4.6, 2.12 - .1, 2.16, (0, 1, 3, 4, 5))
h.use("c")
h.f.box(K, 0, h.W, 5.55, 5.9, .1, 2.15, (0,))
h.f.box(K, 0, h.W, 2.95, 3.12, 2.1, 2.36, (4,))
# Winnett Street, brown brick.
BB = "brick:brown"
f = h.use("b")
X, W = h.X, h.W
ws = [h.R(a, b, *r) for a, b in ((268, 338), (450, 520), (634, 712), (742, 796), (828, 914), (1036, 1128)) for r in ((10.5, 12.4), (7.4, 9.35), (4.4, 6.25))]
ws += [h.R(a, b, 1.65, 3.45) for a, b in ((276, 345), (452, 523), (634, 712), (742, 796), (828, 912))]
door = [h.R(1035, 1080, 0, 2.5), h.R(1140, 1190, 1.0, 2.5)]
h.face(BB, DEEP, 13.9, door)
for w in ws:
    h.pane(w, C, 2, 1, -.3, .2, sill=C, flush=True)
h.leaves(door[0], C, K, 1, -.5, None)
h.pane(door[1], C, 1, 1, -.1, sill=C)
f.relief(C, h.R(1028, 1200, 0, 3.1).difference(s.union_all(door)), 0, .05)
f.box(C, X(1020), W, 3.3, 3.6, 0, .15, (4,))
f.box(C, X(222), X(780), 13.7, 14.0, -.45, .1)
f.box(C, X(1030), W, 13.7, 14.0, -.45, .1)
f.box(BB, X(775), X(1030), 13.9, 15.6, -.45, 0, (0,))
f.box(C, X(770), X(1032), 15.5, 15.75, -.5, .1)
for p in (224, 563, 1012):
    f.box(K, X(p), X(p) + .13, 0, 13.9, 0, .15, (0, 1, 4))
for p in (390, 608, 985):
    f.box("lamp", X(p) - .09, X(p) + .09, 4.7, 5.05, .08, .25, (1, 4))
h.save()
