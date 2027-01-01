from block import *

_box = Front.box


def lean(f, name, s0, s1, h0, h1, d0, d1, skip=()):
    """Thin trim keeps only the faces that are seen."""
    if not skip and d0 >= -.05:
        skip = (4, 0 if h1 < 2.2 else 1) + ((3, 5) if s1 - s0 > 4 * (h1 - h0) else ())
    _box(f, name, s0, s1, h0, h1, d0, d1, skip)


def win(h, shape, wall, cols=2, rows=2, d=-.14, sill="stone", wood="sash", split=True, glass="glass"):
    f = h.f
    x0, h0, x1, h1 = shape.bounds
    f.reveal(wall, shape, d, 0)
    f.relief(glass, shape, d, d, "none")
    f.relief(wood, shape.difference(shape.buffer(-.07, join_style="mitre")), d + .02, d + .02, "none")
    if cols > 1:
        f.relief(wood, s.box((x0 + x1) / 2 - .02, h0, (x0 + x1) / 2 + .02, h1).intersection(shape), d + .02, d + .02, "none")
    if rows > 1:
        f.relief(wood, s.box(x0, (h0 + h1) / 2 - .025, x1, (h0 + h1) / 2 + .025).intersection(shape), d + .025, d + .025, "none")
    if sill:
        f.box(sill, x0 - .07, x1 + .07, h0 - .1, h0, -.05, .09, (0, 3, 4, 5))


def flat(h, shape, wall, cols=2, rows=2, d=-.14, sill="stone", wood="sash", split=True, glass="glass"):
    """Upper windows lie on the whole wall, which saves the triangles of the openings."""
    x0, h0, x1, h1 = shape.bounds
    if h0 < 4:
        return win(h, shape, wall, cols, rows, d, sill, wood, split, glass)
    f = h.f
    f.relief(wood, shape, .008, .008, "none")
    f.relief(glass, shape.buffer(-.07, join_style="mitre"), .016, .016, "none")
    if cols > 1:
        f.relief(wood, s.box((x0 + x1) / 2 - .025, h0, (x0 + x1) / 2 + .025, h1).intersection(shape), .024, .024, "none")
    if rows > 1:
        f.relief(wood, s.box(x0, (h0 + h1) / 2 - .03, x1, (h0 + h1) / 2 + .03).intersection(shape), .028, .028, "none")
    if sill:
        f.box(sill, x0 - .07, x1 + .07, h0 - .1, h0, -.05, .09, (0, 3, 4, 5))


_face = Block.face


def face(h, name, h0, h1, holes, *a, **k):
    _face(h, name, h0, h1, [q for q in holes if q.bounds[1] < 4], *a, **k)


Block.face = face
Front.box = lean
Block.win = flat

B, K, C = "brick", "sash:grey", "stone"
h = Block("52", BASE | {B: (0xa8844c, 0, .9), "brick:dark": (0x86643e, 0, .9), K: (0x3c464c, 0, .6), C: (0xbdb39c, 0, .8),
                        "wood": (0x8a6440, 0, .7)}, [(168, 948, 800, 40)], 14.0)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = 3.9
h.body(B, head, floor="wood", cap=0)
h.prism("slate", h.slab(2.2, 12), H - .35, 16.2)
def arched(a, b, top, bottom, rise=16):
    t = np.linspace(0, 1, 5)
    return s.Polygon([(X(a), Y(bottom)), (X(b), Y(bottom))] + [(X(b - (b - a) * q), Y(top + rise - rise * (1 - (2 * q - 1) ** 2))) for q in t])
wins = []
for top, bottom, xs in ((88, 208, ((213, 315), (391, 498), (576, 687), (770, 882))), (260, 368, ((215, 320), (392, 500), (577, 688), (772, 885))),
                        (420, 538, ((218, 320), (394, 500), (578, 689), (772, 886)))):
    wins += [arched(a, b, top, bottom) for a, b in xs]
h.face(B, Y(570), H, wins)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    h.win(w, B, 3, 2, -.17, None, K, False)
    f.box(C, x0 - .06, x1 + .06, y0 - .11, y0, -.02, .07, (4,))
    f.relief("brick:dark", w.buffer(.22, join_style="mitre").difference(w).intersection(s.box(x0 - .22, y1 - .35, x1 + .22, 99)), .015, .015, "none")
for a, b in ((232, 238), (205, 212)):
    f.box("brick:dark", 0, W, Y(a), Y(b) if b > a else Y(b), 0, .06, (4,))
f.cornice("brick:dark", 0, W, H - .25, H, .14, ends=False)
h.parapet(B, H, K)
glass = [arched(a, b, t, 772, r) for a, b, t, r in ((196, 243, 622, 1), (265, 456, 600, 1), (480, 683, 600, 1), (707, 926, 598, 1))]
h.face(K, DEEP, Y(570), glass, .02)
h.shopwin(glass[0], K, 5, "iron")
for w in glass[1:]:
    h.shopwin(w, K, 3, K)
    x0, y0, x1, y1 = w.bounds
    f.box(K, x0, x1, Y(645), Y(636), -.16, -.11, (4,))
    f.box(K, x0, x1, y0, y0 + .6, -.16, -.12, (4,))
for c in (362, 580, 808):
    ring = s.Point(X(c), Y(642)).buffer((X(c + 38) - X(c)), quad_segs=3)
    f.relief(K, ring.difference(ring.buffer(-.09)).intersection(s.box(0, Y(642), W, 99)), -.14, -.14, "none")
d = h.rect(548, 610, 645, 770)
f.relief(K, d.difference(d.buffer(-.1, join_style="mitre")), -.1, -.1, "none")
for a in (172, 246, 458, 686, 928):
    f.box(K, X(a), X(a + 18), 0, Y(590), .02, .12, (4,))
    f.box(K, X(a) - .05, X(a + 18) + .05, Y(605), Y(590), .02, .14, (4,))
f.cornice(K, 0, W, Y(590), Y(565), .14, ends=False)
for c in (3.5, 10.5):
    h.table(c, -1.1)
h.goods(5, 10, (1.7,), ("sash", "wood", K), 6)
h.lights(2, W - 2, 3.3, -1, 5, "sash")
h.save()
