from big_r3 import *

B, S, G, M, R = "brick", "stucco", "stone", "stucco:mint", "red"
h = Big("108", BASE | EXTRA | {B: (0x9a8862, 0, .9), S: (0xd6d2cf, 0, .85), G: (0x6e4c44, 0, .8), M: (0x9fd0bd, 0, .7), R: (0xa52f45, 0, .6),
                             "iron": (0x35383a, .3, .5), "metal": (0x8b8f92, .3, .5)})
h.keep = (R, M)
h.cut(0, 1.05, 1.0)
f = h.use(0, 275, 1275, 870, .0226)
X, Y, W = h.X, h.Y, h.W
base, E = Y(740), X(600)
Hw, Hy, lift = 11.9, 14.85, 1.35
# Ground floor, a little behind the upper floors.
g = -.5
shop = box_(X(385), 0, X(598), Y(757))
shut = [box_(X(a), 0, X(b), y) for a, b, y in ((770, 840, Y(765)), (1115, 1195, Y(780)))]
door = box_(X(985), 0, X(1078), Y(780))
h.face(M, DEEP, base, [shop], g, 0, E)
h.face(G, DEEP, base, shut + [door], g, E, W)
f.box(G, 0, X(335), 0, base, g, g + .1)
for k in range(1, 6):
    f.box("iron", E, X(770), k * .48, k * .48 + .025, g, g + .012, (0, 1, 4))
    f.box("iron", X(840), X(985), k * .48, k * .48 + .025, g, g + .012, (0, 1, 4))
h.shop(X(385), X(598), 0, Y(757), M, R, 2, g - .15, None, .55, M, transom=Y(778), out=g, goods=5)
for k in range(1, 9):
    x = X(385) + k * (X(598) - X(385)) / 9
    h.quad(R, x - .03, x + .03, .05, .5, g - .11)
for w in shut:
    f.reveal(G, w, g - .12, g)
    x0, _, x1, y1 = w.bounds
    h.quad("metal", x0, x1, 0, y1, g - .12)
    for k in range(1, 8):
        h.quad("iron", x0, x1, y1 * k / 8, y1 * k / 8 + .03, g - .11)
f.reveal(G, door, g - .2, g)
h.panes(door, "metal", 3, [.3], g - .2, .09)
f.box("iron", X(1018), X(1022), .95, 1.25, g - .18, g - .1)
arch = [(X(975), Y(780)), (X(1095), Y(780)), (X(1085), Y(766)), (X(1060), Y(757)), (X(1010), Y(757)), (X(985), Y(766))]
f.relief("iron", s.Polygon(arch), g, .12)
for a in (637, 725):
    h.quad("metal", X(a), X(a + 17), Y(775), Y(758), g + .01)
f.box(R, X(877), X(900), Y(832), Y(810), g, g + .12)
# The soffit over the ground floor, with the white drain line.
f.box("sash", E, W, base - .02, base + .12, g - .5, .05, (4,))
f.box(S, 0, E, base - .02, base + .1, -1.0, -.35, (4,))
# Yellow brick house.
Lw = [(680, 730), (765, 815)]
Ly = [(325, 283), (452, 388), (568, 510), (692, 608)]
Ry = [(317, 270), (456, 385), (575, 502), (708, 623)]
Rw = [(915, 965), (1155, 1205)]
Sy = [(368, 340), (480, 452), (595, 567), (710, 680)]
ws = [box_(X(a), Y(p), X(b), Y(q)) for a, b in Lw for p, q in Ly] + [box_(X(a), Y(p), X(b), Y(q)) for a, b in Rw for p, q in Ry]
small = [box_(X(1045), Y(p), X(1072), Y(q)) for p, q in Sy]
wave = [(0, 0), (.25, .1), (.5, .5), (.75, .95), (1, 1)]
x0 = X(1085)
top = [(x0 + (W - x0) * a, Hy + lift * b) for a, b in wave]
shape = s.Polygon([(E, base), (W, base), *top[::-1], (E, Hy)])
f.relief(B, shape.difference(s.union_all(ws + small)), 0, 0, "none")
f.relief(B, shape, -1.06, 0, "all", False)
for w in ws:
    f.reveal(B, w, -.15, 0)
    h.panes(w, "sash", 2, [.33] if w.bounds[3] - w.bounds[1] > 1.1 else 1, -.15, .05)
    f.box("iron", w.bounds[0] - .05, w.bounds[2] + .05, w.bounds[1] - .1, w.bounds[1], -.05, .07, (0, 4))
for w in small:
    f.reveal(B, w, -.15, 0)
    h.panes(w, "sash", 1, 1, -.15, .06)
for p, q in Ly[1:]:
    f.box(S, X(670), X(825), Y(q) + .12, Y(q) + .32, 0, .1)
for a, b in Rw:
    for p, q in Ry:
        f.box(S, X(a) - .2, X(b) + .2, Y(q) + .14, Y(q) + .32, 0, .1)
h.behind(B, shape.intersection(box_(0, Hy - .1, 99, 99)), -1.06)
h.eaves("slate", [(0, Y(268)), (.75, Hy - .25), (.75, Hy + .05)], E - .2, X(858))
f.box("slate", E - .2, X(858), Hy, Hy + .06, -1.06, .75, (0, 4))
cap = [(X(858), Hy), *top]
for (a, p), (b, q) in zip(cap, cap[1:]):
    h.m.hexa("slate", [f.at(a, p - .1, .22), f.at(b, q - .1, .22), f.at(b, q - .1, -1.06), f.at(a, p - .1, -1.06),
                       f.at(a, p + .1, .22), f.at(b, q + .1, .22), f.at(b, q + .1, -1.06), f.at(a, p + .1, -1.06)], (4,))
f.box("sash", X(853), X(861), .2, Hy - 1, .0, .12, (4, 0))
# White house: round balconies in front of the wall.
d = -.55
win = [box_(X(530), Y(p), X(572), Y(q)) for p, q in ((475, 425), (575, 525), (682, 630))]
by = [Y(500), Y(610), Y(725)]
doors = [box_(X(a), y + .15, X(b), y + 2.05) for a, b in ((345, 388), (412, 456)) for y in by]
wv = [(0, Hw - .05), (E * .3, Hw + .25), (E * .5, Hw + .1), (E * .75, Hw - .4), (E, Hw - .5)]
shape = s.Polygon([(0, base), (E, base), *wv[::-1]])
f.relief(S, shape.difference(s.union_all(win + doors)), d, d, "none")
f.relief(S, shape, -1.06, d, "all", False)
h.behind(S, shape.intersection(box_(0, Hw - .6, 99, 99)), -1.06)
for w in win + doors:
    f.reveal(S, w, d - .15, d)
    h.panes(w, "sash", 2, 2 if w in win else 1, d - .15, .05)
for (a, p), (b, q) in zip(wv, wv[1:]):
    h.m.hexa("slate", [f.at(a, p - .08, d + .2), f.at(b, q - .08, d + .2), f.at(b, q - .08, -1.06), f.at(a, p - .08, -1.06),
                       f.at(a, p + .1, d + .2), f.at(b, q + .1, d + .2), f.at(b, q + .1, -1.06), f.at(a, p + .1, -1.06)], (4,))
x0, x1 = .0, X(470)
t = np.linspace(0, np.pi, 8)
curve = [((x0 + x1) / 2 - (x1 - x0) / 2 * np.sign(np.cos(a)) * abs(np.cos(a)) ** .6, d + .78 * np.sin(a) ** .6) for a in t]
def ribbon(name, h0, h1, o=0):
    for (a, p), (b, q) in zip(curve, curve[1:]):
        v = [f.at(a, h0, p + o), f.at(b, h0, q + o), f.at(b, h1, q + o), f.at(a, h1, p + o)]
        tri = np.array([[v[0], v[1], v[2]], [v[0], v[2], v[3]]])
        mid = (v[0] + v[2]) / 2 - f.at((x0 + x1) / 2, (h0 + h1) / 2, d)
        h.m.add(name, tri if np.dot(np.cross(tri[0][1] - tri[0][0], tri[0][2] - tri[0][0]), mid) > 0 else tri[:, ::-1])
for y in by:
    ribbon("iron", y, y + 1.2, -.02)
    h.m.tris["iron"][-7:] = [v[:, ::-1] for v in h.m.tris["iron"][-7:]]
    ring = [f.at(a, y, p) for a, p in curve]
    c = f.at((x0 + x1) / 2, y, d)
    fan = np.array([[c, a, b] for a, b in zip(ring, ring[1:])])
    down = np.cross(fan[0][1] - fan[0][0], fan[0][2] - fan[0][0])[1] < 0
    h.m.add("iron", fan if down else fan[:, ::-1])
    h.m.add("iron", (fan[:, ::-1] if down else fan) + [0, .12, 0])
    ribbon("iron", y, y + 1.2)
    for k in range(4):
        ribbon("metal", y + .22 + .27 * k, y + .32 + .27 * k, .015)
    for a, p in curve[1:-1:2]:
        f.box(S, a - .05, a + .05, y - .1, y + 1.3, p - .03, min(p + .05, .27), (4, 0))
f.box("iron", X(592), X(597), .2, Hw - 1, d, d + .1, (4, 0))
part = lambda a, b: h.band_of(-1, 60, None, a, b)
h.body(B, [(part(-60, E), Hw - .6, S, 3), (part(E, 90), Hy - .1)])
h.save()
