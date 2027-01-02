from big_r1 import *

C, K, V, R = "stucco", "sash:black", "stucco:shade", "sash:red"
Q = [(529481.7, 180742.2), (529483.56, 180741.08), (529485.65, 180740.49), (529487.56, 180740.2)]
h = Big("72", BASE | {C: (0xdcd9cf, 0, .85), V: (0xc6bfb0, 0, .85), K: (0x1e2022, 0, .5), R: (0xb02626, 0, .5), "sash:gold": (0xf0c040, 0, .4), "lamp": (0xffd890, 0, .4), "wood": (0x4a2c20, 0, .6)},
        {"a": ("72a", "72a", 245, 1250), "c1": (Q[0], Q[1], 0, 1), "c2": (Q[1], Q[2], 0, 1), "c3": (Q[2], Q[3], 0, 1), "b": ("72b", "72b", 0, 1)})
M, A = 11.4, 13.4
back = h.zone("a", -5, 60, 18, 24)
far = h.zone("a", -60, 90, 24, 36)
turn = h.zone("a", -5, 33, -9, 1.6).union(h.zone("c2", -3, 6, -9, 1.6)).union(h.zone("b", -1, 4, -9, 1.6))
h.mass([(turn, A - .2, C, "slate"), (back, 19.1, C, "slate"), (far, 17.7, C, "slate"), (None, 15.2, C, "slate")])
pic = h.zone("a", -.05, 25.06, -9, .6)
bend = h.plan.buffer(3).intersection(h.zone("c2", -3.5, 7, -9, 2.5)).difference(h.zone("a", -50, 25.06, -20, 50))
whole = pic.union(bend)


def grooves(f, a, b, hs):
    for y in hs:
        f.box(V, a, b, y, y + .05, 0, .012, (0, 1, 3, 4, 5))


f = h.use("a")
X, W = h.X, h.W
tall = [h.arch(a, b, .9, 3.0, 5) for a, b in ((287, 330), (383, 430), (485, 533), (960, 1028))]
lun = h.arch(825, 895, 2.3, 3.3, 6)
big = [h.R(602, 755, 0, 2.65), h.arch(1105, 1205, 0, 3.4, 7), h.R(828, 893, 1.1, 2.1)]
small = [h.R(a, b, 1.1, 2.1) for a, b in ((337, 366), (437, 462), (543, 575), (783, 815), (907, 950), (1057, 1095), (1217, 1245))]
mid = [h.R(a, b, 5.0, 6.3) for a, b in ((300, 328), (392, 420), (497, 527), (600, 630), (717, 750), (835, 873), (963, 1002))]
bay = [h.R(1105, 1155, 5.0, 6.7), h.R(1105, 1155, 8.3, 9.9)]
at = [h.R(c - 9, c + 9, 12.2, 12.75) for c in (303, 330, 397, 424, 830, 865, 957, 994, 1097, 1142)]
h.face(C, DEEP, A, tall + [lun] + big + small + mid + bay + at)
for w in tall:
    h.pane(w, C, 1, 1, -.2, .07, sash="wood", sill=None)
h.pane(lun, C, 3, 1, -.2, .05, sash="wood", sill=None)
for w in small + big[2:]:
    h.pane(w, C, 1, 1, -.08, .06, sash="sash", glass=K, sill=None)
for w in mid:
    h.pane(w, C, 2, 2, -.2, sill=None)
for w in bay:
    h.pane(w, C, 3, 3, -.2, sill=None)
    f.box(C, w.bounds[0] - .15, w.bounds[2] + .15, w.bounds[1] - .15, w.bounds[1], 0, .12, (4,))
for w in at:
    f.reveal(C, w, -.3, 0)
    f.relief(K, w, -.3, -.3, "none")
h.leaves(big[0], C, K, 4, -.5, None)
h.leaves(big[1], C, "wood", 2, -.6, low=.8, top=1.0)
# Arched tops over the small panels, and the wide arch over the main doors.
for w in small:
    c = w.centroid.x
    f.relief(V, f.opening(c, (w.bounds[2] - w.bounds[0]) / 2 + .08, 2.35, 3.25, True, 5), .012, .012, "none")
f.relief(V, h.segment(X(585), X(772), 2.75, .7, .2, 7), 0, .06)
solid = [(245, 287), (330, 337), (366, 383), (462, 485), (575, 602), (755, 783), (950, 960), (1028, 1057), (1205, 1217)]
for a, b in solid:
    f.box(K, X(a), X(b), 0, .75, 0, .05, (0, 4))
for a, b in ((287, 383), (383, 485), (485, 575), (783, 960), (960, 1105)):
    f.box(K, X(a), X(b), 0, .7, 0, .05, (0, 4))
grooves(f, 0, W, (3.55,))
for a, b in ((245, 300), (880, 960), (1005, 1030)):
    grooves(f, X(a), X(b), [5.5 + k * .8 for k in range(6)])
# Flat piers with small cornices.
for c in (345, 445, 555, 675, 795, 920):
    a, b = X(c) - .55, X(c) + .55
    f.box(C, a, b, 5.0, 9.4, 0, .1, (0, 1, 4))
    f.box(C, a - .12, b + .12, 9.4, 9.75, 0, .15, (4,))
for a, b in ((1030, 1095), (1180, 1245)):
    f.box(C, X(a), X(b), 5.0, 9.9, 0, .14, (0, 1, 4))
    f.box(C, X(a) - .12, X(b) + .12, 9.9, 10.3, 0, .2, (4,))
f.box(V, X(1100), X(1160), 7.0, 7.9, 0, .06, (4,))
for c in (350, 375, 450, 590, 765, 800, 900, 930, 1030, 1060, 1180):
    f.box(C, X(c) - .22, X(c) + .22, 11.9, 12.95, 0, .08, (0, 1, 4))


# The round corner.
def corner(n, kind):
    f = h.use(n)
    W = h.W
    a, b = W * .17, W * .83
    door = f.opening(W / 2, W * .33, 0 if kind else 1.0, 3.3, True, 6)
    w = [s.box(W / 2 - .6, 5.0, W / 2 + .6, 6.7), s.box(W / 2 - .6, 8.3, W / 2 + .6, 9.9)] if kind else []
    h.face(C, DEEP, A, [door] + w)
    if kind:
        h.leaves(door, C, "wood", 2, -.4, low=.8, top=1)
    else:
        h.pane(door, C, 2, 1, -.2, sash="wood", sill=None)
    for x in w:
        h.pane(x, C, 3, 3, -.2, sill=None)
    if kind:
        f.box(V, W / 2 - .7, W / 2 + .7, 7.0, 7.9, 0, .06, (4,))
    else:
        grooves(f, 0, W, [5.5 + k * .8 for k in range(6)])
    f.box(K, 0, a, 0, .7, 0, .05, (0, 4))
    f.box(K, b, W, 0, .7, 0, .05, (0, 4))


corner("c1", False)
corner("c2", True)
corner("c3", False)
corner("b", True)
# Cornices that run round the bend.
for o, y0, y1 in ((.35, 10.5, 10.75), (1.0, 10.75, 11.1), (1.15, 11.1, M), (.3, 12.95, 13.15), (.55, 13.15, A)):
    h.ring(C, o, y0, y1, whole)
f = h.use("a")
f.row(C, 0, h.W, 1.0, .35, 10.5, 10.75, .2, .85)
inner = h.plan.buffer(-.35)
# Sloping slate at the top of the front.
h.mansard("slate", 0, W, A - .1, 15.2, .5, 1.5, 2)
# Stepped block over the main doors.
a, b = X(490), X(715)
f.box(C, a, b, 11.5, 13.9, -3, .7, (4,))
f.box(C, a - .2, b + .2, 13.9, 14.2, -3, .95)
f.box(C, a + .3, b - .3, 14.2, 16.2, -3, .35, (0,))
f.box(C, a, b, 16.2, 16.6, -3.2, .65)
for p, q, y in ((405, 490, 14.6), (715, 850, 15.3)):
    f.box(C, X(p), X(q), A - .1, y, -3, -.25, (0,))
# Canopy with a plain board and rows of lamps below it.
h.ring(K, 2.3, 4.05, 4.85, whole, "slate")
h.ring(R, 2.36, 4.0, 4.06, whole)
for k in range(16):
    for d in (.8, 1.7):
        q = (k + .5 + (d > 1) * .5) * h.W / 17
        f.m.add("lamp", [[f.at(q - .07, 3.98, d - .06), f.at(q + .07, 3.98, d - .06), f.at(q, 3.98, d + .08)][::1 if False else -1]])
# The advert above the canopy stays a plain board on an iron frame.
a, b = X(335), X(940)
f.box(R, a, b, 6.1, 8.3, .9, 1.0)
for y in (5.9, 8.4):
    f.box("iron", a, b, y, y + .1, .8, .9)
for k in range(6):
    q = a + k * (b - a - .1) / 5
    f.box("iron", q, q + .1, 4.85, 8.9, .78, .9, (0,))
    f.box("iron", q, q + .1, 8.5, 8.6, 0, .8, (4,))
h.blade(K, .5, 5.0, 10.2, .2, 1.75, [("PICCADILLY", .3, "sash:gold", .5), ("THEATRE", .74, "sash", .5)], .35)
h.save()
