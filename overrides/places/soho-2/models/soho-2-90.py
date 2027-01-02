from block import *

B, BD, BR, C, IN = "brick", "brick:dark", "brick:red", "stucco", "stucco:in"
h = Block("90", BASE | {B: (0x55483f, 0, .9), BD: (0x43332e, 0, .9), BR: (0x74483a, 0, .9), C: (0xdcdad0, 0, .85),
                        IN: (0xd8c8a8, 0, .8), "wood": (0x68705c, 0, .7)}, [(222, 735, 820, 172)])
f, X, Y, W = h.f, h.X, h.Y, h.W
H = Y(172)
head = Y(640)
h.j["roofs"] = [dict(r, height=max(r["height"], 4.2)) for r in h.j["roofs"]]
h.shell(B, head, H, inner=IN, floor="wood")


def arch(a, b, y0, y1, rise):
    x0, x1, lo, hi = X(a), X(b), Y(y1), Y(y0)
    n = 6
    return s.Polygon([(x0, lo), (x1, lo)] + [((x0 + x1) / 2 + (x1 - x0) / 2 * np.cos(t), hi - rise + rise * np.sin(t))
                                             for t in np.linspace(0, np.pi, 4)])


top = [arch(a, b, 221, 281, .15) for a, b in ((279, 326), (395, 443), (498, 547), (602, 651))]
mid = [arch(a, b, 342, 420, .12) for a, b in ((282, 331), (396, 444), (497, 545), (599, 648))]
first = [arch(292, 335, 514, 601, .1), arch(390, 442, 495, 601, .5), arch(498, 540, 514, 601, .1), arch(596, 638, 514, 601, .1)]
h.face(B, head, H, top + mid + first)
for w in top + mid:
    h.win(w, C, 2, 2, -.09)
    f.relief(BR, w.buffer(.14, join_style="mitre", mitre_limit=1.5).difference(w).intersection(s.box(0, w.bounds[3] - .25, W, 99)), .008, .008, "none")
for i, w in enumerate(first):
    x0, y0, x1, y1 = w.bounds
    h.win(w, C, 2, 3, -.12, None)
    ring = [w.buffer(.2, join_style="mitre", mitre_limit=1.5).difference(w).intersection(s.box(0, y0, W, 99))]
    # The blocks of the surround stand out on both sides, and a key block on top.
    for k in range(3):
        z = y0 + .12 + k * (y1 - y0 - .3) / 3
        ring += [s.box(x0 - .33, z, x0, z + .22), s.box(x1, z, x1 + .33, z + .22)]
    ring.append(s.box((x0 + x1) / 2 - .14, y1, (x0 + x1) / 2 + .14, y1 + .34))
    f.relief(C, ring[0], .045, .045, "all")
    for block in ring[1:]:
        f.relief(C, block, .06, .06, "none")
    f.box(C, x0 - .36, x1 + .36, y0 - .14, y0, -.05, .09, (4,))
f.cornice(C, 0, W, Y(325), Y(285), .14, ends=False)
f.box(C, 0, W, Y(645), Y(632), 0, .07)
h.parapet(B, H, C)
for a, b in ((222, 248), (690, 735)):
    f.box(C, X(a), min(X(b), W), 0, H + .1, 0, .07, (0, 4))
f.box(C, X(682), W, H + .1, H + .35, -.4, .12)
gw = [arch(292, 337, 663, 748, .08), arch(400, 445, 663, 748, .08), arch(592, 638, 665, 748, .08)]
door = s.box(X(507), .1, X(562), Y(682))
h.face(BD, DEEP, head, gw + [door])
for w in gw:
    h.win(w, C, 2, 2, -.1)
h.door(door, C, "wood", .45, -.22, False, C)
for a in (490, 565):
    f.box(C, X(a), X(a + 14), 0, Y(678), 0, .09, (0, 4))
f.box(C, X(487), X(583), Y(678), Y(665), 0, .11, (4,))
f.box(C, X(483), X(587), Y(665), Y(660), 0, .15, (4,))
# Railings in front.
for a, b in ((252, 488), (585, 688)):
    f.box("iron", X(a), X(b), 1.16, 1.2, .09, .13)
    f.box("stone", X(a), X(b), 0, .15, .04, .14, (0, 4))
    n = int((X(b) - X(a)) / .7)
    for k in range(n + 1):
        c = X(a) + k * (X(b) - X(a)) / n
        f.relief("iron", s.box(c - .015, .15, c + .015, 1.3), .11, .11, "none")
h.chimneys(B, H)
h.save()
