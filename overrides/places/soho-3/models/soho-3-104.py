from big_r2 import *

Block.keep = ("gold", "copper", "red", "brick", "iron", "stucco", "stone", "wood", "brick:back")

B, C, K = "brick", "stucco", "iron"
h = Big("104", {B: (0x8c4530, 0, .9), C: (0xcbc3b6, 0, .85), K: (0x1f2023, .2, .5), "brick:back": (0x6b5f50, 0, .9), "stone": (0xe0dacd, 0, .8),
                "red": (0xe0342a, 0, .5), "gold": (0xc9a66a, .2, .5), "copper": (0x86b79c, .1, .7), "lamp": (0xffa94e, 0, .4), "wood": (0x6b3c28, 0, .7),
                "in": (0x8a4a38, 0, .9)}, 22.7, [0])
f, W = h.use(0).f, h.W
S = "stone"
A, Z = 12.8, 21.3
# the red and white part
bays = [(3.0, 5.3), (6.0, 8.5), (9.3, 11.9)]
first = []
for a, b in bays:
    first.append(R(a, 6.2, b, 7.6).union(s.Polygon([(a, 7.55), (b, 7.55), (b - .5, 7.95), ((a + b) / 2, 8.05), (a + .5, 7.95)])))
pair = [R(a, lo, a + .65, hi) for a in (.55, 1.5) for lo, hi in ((5.5, 7.1), (8.95, 10.3), (12.0, 13.6))]
low = [w for w in pair if w.bounds[1] < 8]
shop, door, flats = R(3.05, .55, 8.2, 4.05), R(9.4, .05, 11.8, 4.05), R(.35, .05, 1.9, 3.3)
h.face(C, DEEP, 8.9, first + low + [shop, door, flats], 0, 0, A)
h.face(B, 8.9, 15.1, [w for w in pair if w not in low], 0, 0, A)
h.face(S, 15.1, 19.3, [], 0, 0, A)
for w in first:
    x0, y0, x1, y1 = w.bounds
    h.pane(w, C, 3, 2, -.2)
    f.relief(S, w.buffer(.14, join_style="mitre").difference(w).intersection(R(0, 7.45, 99, 9)), .07, .07, "none")
    f.box(S, x0 - .15, x1 + .15, y0 - .12, y0, 0, .1, (4,))
for w in pair:
    x0, y0, x1, y1 = w.bounds
    h.pane(w, S, 1, 2, -.18)
    f.box(S, x0 - .1, x1 + .1, y1, y1 + .28, 0, .06, (4,))
f.box(S, 0, A, 8.8, 9.0, 0, .14, (4,))
f.box(S, 2.5, A - .2, 5.25, 5.35, 0, .08, (4,))
for a, b in bays:
    for lo, hi in ((9.7, 11.65), (13.0, 14.8)):
        h.bay(a, b, .6, .45, lo - .95, lo, S)
        h.bay(a - .05, b + .05, .68, .45, lo - .08, lo + .04, S)
        h.bayglass(a, b, .6, .45, lo + .04, hi, mid=3)
    f.gable(S, a - .1, b + .1, 14.9, .35, 0, .6, True)
    f.box(S, a - .1, b + .1, 11.8, 12.05, 0, .1, (4,))
f.cornice(S, 0, A, 16.5, 17.3, .7)
f.box(S, 0, A, 15.1, 15.3, 0, .15, (4,))
for c in (2.6, 5.65, 8.9, 12.35):
    f.box(S, c - .35, c + .35, 15.1, 17.35, 0, .3, (4,))
    f.box(B, c - .33, c + .33, 9.0, 15.1, 0, .1, (4,))
for a in (3.1, 6.3, 9.6):
    for k in range(3):
        h.pane(R(a + k * .8, 17.55, a + k * .8 + .6, 18.5), None, 2, 2, .02, t=.05)
f.box(S, 2.6, A, 19.1, 19.35, -.4, .15)
# the round window in its own gable at the left
f.box(S, 0, 2.5, 19.3, 19.9, -.5, .05)
f.gable(S, 0, 2.5, 19.9, .5, -.5, .05, True)
ring = s.Point(1.25, 18.9).buffer(.62, quad_segs=3)
f.relief("glass", ring, .07, .07, "none")
f.relief(S, ring.buffer(.16).difference(ring).simplify(.02), .15, .15, "none")
# the glass roof
p = [f.at(2.8, 19.35, -.4), f.at(A - .1, 19.35, -.4), f.at(A - .1, 21.6, -2.6), f.at(2.8, 21.6, -2.6)]
tri = [[p[0], p[1], p[2]], [p[0], p[2], p[3]]]
f.m.add("glass", tri if not f.flip else [t[::-1] for t in tri])
for k in range(8):
    x = 2.8 + k * (A - 2.95) / 7
    q = [f.at(x - .05, 19.4, -.38), f.at(x + .05, 19.4, -.38), f.at(x + .05, 21.65, -2.58), f.at(x - .05, 21.65, -2.58)]
    q = q if not f.flip else q[::-1]
    f.m.add("sash", [[q[0], q[1], q[2]], [q[0], q[2], q[3]]])
# Sophie's
for a, b in ((2.15, 3.05), (8.2, 9.4), (11.8, 12.6)):
    f.box("sash", a, b, 0, 4.1, 0, .06, (4,))
f.box(K, 2.0, 12.7, 4.1, 4.85, 0, .12, (4,))
f.cornice(K, 1.9, A, 4.85, 5.15, .15)
h.flat(K, 0, 2.1, 0, 4.1, .012)
f.reveal(K, flats, -.2, 0)
h.pane(flats, None, 2, 2, -.2, K, glass="brick:back")
h.room(3.05, 8.2, 4.05)
h.room(9.4, 11.8, 4.05)
f.reveal("wood", shop, -.35, 0)
f.relief("wood", shop.difference(shop.buffer(-.1, join_style="mitre")), -.3, -.3, "none")
f.box(S, 3.05, 8.2, .55, .65, -.4, .08, (0, 4))
f.box(K, 3.15, 8.1, 3.25, 3.95, -.36, -.28, (4,))
h.word("BAR GRILL STEAKHOUSE", 5.6, 4.35, .28, .12, "red", 5)
h.word("SOPHIE'S", 5.6, 3.38, .42, -.28, "red", 2.8)
h.pane(door, "wood", 2, 1, -.9, "wood", glass="clear", t=.1, rim=True)
h.flat("wood", 9.4, 11.8, 2.9, 3.05, -.85)
h.lights(3.6, 7.8, 2.8, -1, 3)
h.lights(9.9, 11.3, 2.9, -.6, 1)
h.counter(3.6, 7.6, S, "wood", -2.2)
# the cream part
wins = [R(a, lo, b, hi) for a, b in ((15.0, 16.1), (18.1, 19.25)) for lo, hi in ((4.9, 7.1), (8.35, 10.4))]
bar = R(14.9, .9, 20.0, 2.75)
T = 12.2
h.face(C, DEEP, T, wins + [bar], 0, A, Z)
f.box(S, A, Z, T - .05, T + .12, -.5, .12)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    h.pane(w, C, 1, 2, -.2, "sash", rim=True)
    f.box(S, x0 - .25, x1 + .25, y1 + .15, y1 + .27, 0, .12, (4,))
    f.box(S, x0 - .3, x1 + .3, y0 - .15, y0, -.05, .12, (0, 4))
    f.relief(S, w.buffer(.12, join_style="mitre").difference(w), .04, .04, "none")
f.relief(K, R(A, 0, Z, 4.0).difference(bar), .03, .03, "none")
f.reveal(K, bar, -.3, .03)
f.box(K, A, Z + .3, 3.0, 3.85, 0, .14, (4,))
f.box(S, A, Z + .3, 3.85, 3.95, 0, .18, (4,))
h.word("JACK SOLOMONS", 17.1, 3.24, .36, .14, "gold", 4.6)
h.room(14.9, 20.0, 2.75)
h.pane(bar, None, 4, 1, -.3, "wood", glass="clear", t=.1, rim=True)
f.box("wood", 14.9, 20, .05, .85, .03, .1, (4,))
h.counter(15.4, 19.5, "wood", K)
h.goods(15.4, 19.5, (1.5, 2.0), ("gold", "lamp", "red"), 5)
h.pane(R(13.5, .05, 14.5, 2.5), None, 1, 1, .04, K, glass="wood", rim=True)
f.box("red", 13.35, 13.95, 4.45, 6.35, 0, .2, (4,))
for k, ch in enumerate("BAR"):
    h.sign(ch, 13.38, 13.92, 5.77 - k * .6, 6.22 - k * .6, .2, "gold", .2)
# the narrow tower at the right
arch = R(22.3, 5.0, 25.0, 6.3).union(s.Point(23.65, 6.25).buffer(1.35, quad_segs=3).intersection(R(20, 6.25, 27, 9)))
gate, gate2 = R(21.8, .05, 23.3, 4.0), R(23.6, .05, 25.7, 4.0)
h.face(C, DEEP, 10.4, [arch, gate, gate2], 0, Z, W)
h.pane(arch, C, 5, 1, -.3)
h.flat("sash", 22.3, 25, 6.2, 6.28, -.27)
f.relief(S, arch.buffer(.18).difference(arch).simplify(.03), .06, .06, "none")
f.box(S, 22.0, 25.3, 4.85, 5.0, 0, .14, (4,))
h.pane(gate, K, 2, 3, -.3, K, glass="wood")
h.pane(gate2, K, 2, 1, -.3, K, glass="brick:back")
for y, a, b in ((9.3, 22.1, 25.4), (8.55, 22.5, 25.0)):
    f.box(S, a, b, y, y + .35, 0, .06, (4,))
f.box(S, Z, W, 10.3, 10.5, 0, .14, (4,))
h.face(B, 10.4, 16.2, [], 0, Z, W)
h.bay(22.3, 24.9, .6, .4, 12.5, 14.0, S)
for lo, hi in ((10.5, 12.5), (14.0, 15.6)):
    h.bayglass(22.3, 24.9, .6, .4, lo, hi, mid=2)
h.bay(22.2, 25.0, .68, .4, 15.6, 15.85, S)
f.gable(S, 22.2, 25.0, 15.85, .5, 0, .5, True)
h.face(S, 16.2, 19.6, [], 0, Z, W)
f.cornice(S, Z, W, 16.6, 17.2, .55)
ring = s.Point(23.65, 18.4).buffer(.75, quad_segs=3)
f.relief("glass", ring, .05, .05, "none")
f.relief(S, ring.buffer(.18).difference(ring).simplify(.02), .13, .13, "none")
for q in (0, 1):
    line(f, "sash", (23.65 - .53, 18.4 - .53 + q * 1.06), (23.65 + .53, 18.4 + .53 - q * 1.06), .06, .07)
f.cornice(S, Z, W, 19.3, 19.7, .4)
n = 6
xs = [(Z + W) / 2 - (W - Z) / 2 * np.cos(np.pi * k / n) for k in range(n + 1)]
ys = [19.7 + 2.9 * np.sin(np.pi * k / n) for k in range(n + 1)]
f.relief(S, s.Polygon(list(zip(xs, ys))), -.3, -.05, "none")
for k in range(n):
    q = [f.at(xs[k], ys[k], 0), f.at(xs[k + 1], ys[k + 1], 0), f.at(xs[k + 1], ys[k + 1], -7), f.at(xs[k], ys[k], -7)]
    tri = [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
    f.m.add("copper", tri if np.cross(tri[0][1] - tri[0][0], tri[0][2] - tri[0][0])[1] > 0 else [v[::-1] for v in tri])
h.mass(4.1, [(h.zone(0, -9, 2.7, 9, -3), 19.3, S, "slate"), (h.zone(0, -9, A, 9, -2.6), 19.3, S, "slate"), (h.zone(0, A, Z, 9, -5), T - .1, "brick:back", "slate"),
             (h.zone(0, Z, 40, 9, -7), 19.6, "brick:back", "slate"), (h.near(0, 28), 22.6, "brick:back", "slate"), (None, 19.8, "brick:back", "slate")], "brick:back")
f.box("brick:back", .05, .6, 22.5, 24.2, -7, -6)
h.save()
