from block import *

seg = lambda x0, x1, y0, sp, rise, n=6: s.Polygon([(x0, y0), (x1, y0), *((x1 + (x0 - x1) * k / n, sp + rise * (1 - (2 * k / n - 1) ** 2)) for k in range(n + 1))])
ring = lambda w, t, low: w.buffer(t, join_style="mitre", mitre_limit=2).difference(w).intersection(s.box(-99, low, 99, 99))


def pane(f, w, wall, cols=1, rows=2, d=-.14, wood="sash", glass="glass", sill="stone", bar=.05, frame=.07):
    """A window of few triangles: a light plate with the panes laid on it."""
    x0, y0, x1, y1 = w.bounds
    if wall:
        f.reveal(wall, w, d, 0)
    f.relief(wood, w, d, d, "none")
    inner = w.buffer(-frame, join_style="mitre")
    a, b, c, e = inner.bounds
    for i in range(cols):
        for j in range(rows):
            p = s.box(a + (c - a) * i / cols + bar / 2 * (i > 0), b + (e - b) * j / rows + bar / 2 * (j > 0),
                      a + (c - a) * (i + 1) / cols - bar / 2 * (i < cols - 1), b + (e - b) * (j + 1) / rows - bar / 2 * (j < rows - 1))
            f.relief(glass, p.intersection(inner), d + .02, d + .02, "none")
    if sill:
        f.box(sill, x0 - .08, x1 + .08, y0 - .11, y0, -.02, .08, (0, 3, 4, 5))


B, D, R, C, K = "brick", "brick:dark", "brick:red", "stucco", "iron"
h = Block("135", BASE | {B: (0xa0977d, 0, .9), D: (0x75654a, 0, .9), R: (0x7c4234, 0, .9), C: (0xc4bfb0, 0, .8), "red": (0xa8201c, 0, .5),
                         "wood": (0x75654a, 0, .9), "lamp": (0xffd488, 0, .4)}, [(118, 1890, 1020, 215)], 17.9)
del h.m.materials["stone"], h.m.tris["stone"]
h.m.materials["stone"], h.m.tris["stone"] = h.m.materials[C], []
H, head = h.H, 4.85
h.body(B, head, floor=K)

def sign(word, x0, x1, h0, h1, d, name="sash", thick=.15):
    """Letters whose corners are kept in step with their height."""
    h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.07 * (h1 - h0)), d + .015, d + .015, "none")


h.sign = sign

f, W = h.f, h.W
bays = [(1.24, 3.05), (4.19, 6.3)] + [(7.8 + 3.6 * k, 10.1 + 3.6 * k) for k in range(7)]
end = (33.4, 34.9)
tall = [s.box(a, 5.45, b, 12.5) for a, b in bays]
lows = [s.box(end[0], 5.6, end[1], 8.8), s.box(end[0], 10.0, end[1], 12.1)]
top = [seg(a + .15, b - .15, 14.65, 15.2, .45, 6) for a, b in bays] + [seg(end[0] + .2, end[1] - .2, 14.65, 15.2, .35, 5)]
h.face(B, head, H, tall + lows + top)
for w in tall:
    x0, y0, x1, y1 = w.bounds
    f.reveal(B, w, -.4, 0)
    pane(f, s.box(x0, y0, x1, 9.5), None, 3, 4, -.4, sill=None)
    pane(f, s.box(x0, 9.9, x1, 11.95), None, 3, 2, -.4, sill=None)
    f.box("sash", x0, x1, 9.5, 9.9, -.4, -.25, (3, 4, 5))
    f.box(C, x0, x1, 11.95, 12.5, -.4, -.36, (1, 3, 4, 5))
for w in lows:
    pane(f, w, B, 2, 2, -.2, sill=C)
for w in top:
    pane(f, w, B, 3, 1, -.3, sill=None)
    f.relief(D, ring(w, .36, 14.65), .03, .03, "none")
f.box(C, 0, W, 12.5, 13.5, 0, .05, (4,))
f.cornice(R, 0, W, 13.55, 14.6, .2, ends=False)
f.box(D, 0, W, 13.72, 13.84, .03, .1, (4,))
f.box(R, 0, W, 17.35, H, 0, .1, (4,))
h.parapet(R, H, R)
f.box(C, 0, W, head, 5.35, 0, .12, (4,))
# Ground floor: brick piers on a black base.
kinds = "kwrwwwrww"
holes = []
for (a, b), k in zip(bays, kinds):
    holes.append(s.box(a, {"k": .03, "w": 1.2, "r": .05}[k], b, 4.55))
last = s.box(end[0] - .2, .05, end[1] + .2, 4.3)
h.face(B, DEEP, head, holes + [last])
edge = 0
for w in holes + [last]:
    f.box(K, edge, w.bounds[0], 0, .8, 0, .07, (0, 4))
    edge = w.bounds[2]
f.box(K, edge, W, 0, .8, 0, .07, (0, 4))
for w, k in zip(holes, kinds):
    x0, y0, x1, y1 = w.bounds
    if k == "w":
        h.shopwin(w, B, 3, K)
        f.box(K, x0, x1, .0, 1.2, -.05, .02, (0, 3, 4, 5))
        for y in (1.75, 2.4):
            f.box(K, x0, x1, y, y + .04, .06, .1, (4,))
        for j in range(4):
            c = x0 + (j + .5) * (x1 - x0) / 4
            f.box(K, c - .015, c + .015, 1.3, 2.6, .065, .09, (0, 1, 3, 4, 5))
    elif k == "k":
        pane(f, w, B, 1, 1, -.8, K, K, None)
        f.relief("slate", s.box(x0 + .8, .05, x1 - .1, 3.0), -.77, -.77, "none")
    else:
        f.reveal(B, w, -.3, 0)
        pane(f, s.box(x0, 3.15, x1, 4.55), None, 4, 1, -.3, K, sill=None)
        f.relief("red", s.box(x0, y0, x1, 3.15), -.3, -.3, "none")
        m_ = (x0 + x1) / 2
        for p in (s.box(x0 + .06, .3, x0 + .36, 2.5), s.box(x1 - .36, .3, x1 - .06, 2.5), *(s.box(c - .32, lo, c + .32, hi)
                  for c in (m_ - .38, m_ + .38) for lo, hi in ((.3, 1.05), (1.2, 2.45)))):
            f.relief("red", p.difference(p.buffer(-.05, join_style="mitre")), -.3, -.26, "none")
        for c in (m_ - .1, m_ + .1):
            f.box("lamp", c - .03, c + .03, 1.05, 1.15, -.3, -.22, (4,))
        f.box(K, x0 + .15, x1 - .15, 2.62, 3.1, -.3, -.24, (4,))
        if x0 < 9:
            h.sign("ALEX EAGLE", x0 + .28, x1 - .28, 2.76, 2.97, -.235, "sash", .16)
pane(f, last, B, 2, 2, -.4, K, "glass", None)
h.chimneys(B, H)
h.goods(4.5, 31, (1.5, 2.1), ("sash", "lamp", "red", "slate"), 8)
h.lights(4, 31, 3.4, -1.0, 9)
for a, b in (("wood", D), ("stone", C)):
    h.m.tris[b] += h.m.tris[a]
    h.m.tris[a] = []
h.save()
