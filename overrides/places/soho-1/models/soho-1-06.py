from big_r1 import *

B, N, P, K = "brick", "sash:navy", "stucco:red", "sash:dark"
h = Big("06", BASE | {B: (0x94805a, 0, .9), "brick:low": (0x6a5040, 0, .9), N: (0x223a66, 0, .5), P: (0x6a2f24, 0, .7), K: (0x24272c, .2, .5),
                      "in": (0xd8a868, 0, .8), "wood": (0xb9a988, 0, .7), "stone": (0xd6d3ca, 0, .8)}, 10.6)
f, W = h.f, h.W
h.room(6, 42, 3.5, 3.2, floor="wood")
h.solid([(h.band_of(0, 0, 7.1), 10.3, B, "slate"), (h.band_of(0, 7.1, 99), 6.8, B, "slate")])
cols = [2.1 + 3.27 * k for k in range(14)]
door = 7
top = [s.box(c - 1.15, 7.8, c + 1.15, 9.5) for c in cols]
shops = [s.box(c - 1.2, .5, c + 1.2, 2.8) for k, c in enumerate(cols) if 2 <= k <= 11 and k != door]
way = s.box(cols[door] - 1.2, 0, cols[door] + 1.2, 2.9)
gate = s.box(1.0, 0, 2.9, 2.6)
h.face(B, 3.6, 10.6, top)
h.face("brick:low", DEEP, 3.6, shops + [way, gate])
h.deep(top, B, "sash", 3, 2, -.16)
for k, c in enumerate(cols):
    a, b = c - 1.15, c + 1.15
    f.relief("stone", s.box(a, 6.7, b, 7.68), .03, .03, "none")
    f.box("stone", a - .05, b + .05, 7.68, 7.8, 0, .08, (4,))
    # A low rooflight behind the parapet.
    f.m.hexa("slate", [f.at(c - 1.1, 10.3, -1.2), f.at(c + 1.1, 10.3, -1.2), f.at(c + 1.1, 10.3, -4.6), f.at(c - 1.1, 10.3, -4.6),
                       f.at(c - .8, 12.1, -2.6), f.at(c + .8, 12.1, -2.6), f.at(c + .8, 12.1, -3.2), f.at(c - .8, 12.1, -3.2)], (0,))
    if not 2 <= k <= 11 or k == 2:
        h.pane(s.box(a, 4.5, b, 6.5), "sash", 2, 2)
f.box("stone", 0, W, 10.6, 10.7, -.5, .06, (0, 3, 5))
h.strip("iron", 5.0, 5.13, .1, 10.4, .12)
h.strip("iron", 40.0, 40.13, 6, 10.4, .12)
# The passage at the left end.
f.reveal("brick:low", gate, -.4, 0)
f.relief(K, gate, -.4, -.4, "none")
f.relief("sash", s.box(2.0, .05, 2.8, 2.4), -.37, -.37, "none")
f.box("stone", .6, 3.3, 2.65, 3.1, 0, .06, (4,))
# The restaurant: red panels between brick piers, with arched windows.
for w in shops:
    a, _, b, _ = w.bounds
    f.relief(P, s.box(a - .12, 0, b + .12, 3.55).difference(w), .04, .04, "none")
    h.shop(w, P, K, 3, -.14, .07, 2.1)
    f.box("wood", a + .5, b - .5, .05, .78, -1.3, -.7, (0, 4))
a, b = way.bounds[0], way.bounds[2]
f.reveal(P, way, -.5, 0)
f.relief(P, s.box(a - .12, 0, b + .12, 3.55).difference(way), .04, .04, "none")
f.relief("clear", way, -.5, -.5, "none")
h.leaf(a + .1, a + 1.2, 2.5, P, d=-.48)
h.leaf(a + 1.2, a + 2.3, 2.5, P, d=-.48)
f.box(K, a, b, 2.5, 2.9, -.5, -.1, (4,))
h.sign("MANZI'S", a + .2, b - .2, 2.58, 2.82, -.1, "sash", .17)
f.box(P, 8, 40, .05, 1.5, -3.1, -2.8, (0, 4))
for k in range(2, 13):
    c = cols[k] - 1.63
    f.box("in", c - .1, c + .1, 2.2, 2.55, .0, .2, (4,))
# The canopy: a glass roof on navy beams, with a dark front board.
x0, x1, out, lo, hi = 6.0, 43.0, .85, 4.6, 4.1
h.quad("sash", [f.at(x0, hi, .02), f.at(x1, hi, .02), f.at(x1, lo, out), f.at(x0, lo, out)], [0, -1, 0])
h.quad(K, [f.at(x0, hi + .1, .02), f.at(x1, hi + .1, .02), f.at(x1, lo + .1, out), f.at(x0, lo + .1, out)], [0, 1, 0])
for k in range(29):
    c = x0 + (x1 - x0) * k / 28
    h.quad(N, [f.at(c - .05, hi - .04, .02), f.at(c + .05, hi - .04, .02), f.at(c + .05, lo - .04, out), f.at(c - .05, lo - .04, out)], [0, -1, 0])
f.box(K, x0, x1, 4.7, 5.5, out - .1, out)
f.box(N, x0 - .05, x1 + .05, 5.5, 5.62, out - .2, out + .08)
f.box(N, x0 - .05, x1 + .05, 4.6, 4.7, out - .12, out + .04)
for k in range(44):
    a = x0 + .4 + (x1 - x0 - .8) * k / 44
    f.relief("slate", s.box(a + .08, 4.85, a + .7, 5.1), out + .02, out + .02, "none")
arch = s.Polygon([(33, 5.62), (41.5, 5.62), (41.2, 6.1), (39.5, 6.75), (37.25, 7.0), (35, 6.75), (33.3, 6.1)])
f.relief(K, arch, out - .12, out)
f.relief(K, arch, out - .12, out - .12, "none")
for k in range(5):
    c = x0 + .2 + (x1 - x0 - .4) * k / 4
    f.box(N, c - .1, c + .1, 4.3, 5.9, out - .05, out + .1)
    f.lathe("in", c, out - .05, [(.05, 4.3), (.17, 4.15), (.04, 3.95)], 5)
# The blue name board that stands out from the wall at the north end.
g = h.front((5.9, 1.25), (5.9, .05))
g.box(N, 0, 1.2, 6.1, 10.2, -.1, 0)
word = letters.text("MANZI'S", 6.2, 10.1, -1.0, -.2, .17).simplify(.03)
g.relief("sash", s.affinity.affine_transform(word, [0, -1, 1, 0, 0, 0]), .02, .02, "none")
h.save()
