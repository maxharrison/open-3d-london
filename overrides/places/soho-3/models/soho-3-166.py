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


C, D, K = "stone", "stone:shade", "iron"
h = Block("166", BASE | {C: (0xcfcabd, 0, .8), D: (0x9d988c, 0, .8), K: (0x2b3236, .3, .5), "lamp": (0xffb850, 0, .4), "wood": (0x6e4428, 0, .7),
                         "red": (0x8c2c28, 0, .6), "green": (0x55803c, 0, .7)}, [(195, 1125, 1240, 170)], 22.2)

def sign(word, x0, x1, h0, h1, d, name="sash", thick=.15):
    """Letters whose corners are kept in step with their height."""
    h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.07 * (h1 - h0)), d + .015, d + .015, "none")


h.sign = sign

h.j["roofs"] = h.j["roofs"][:1]
H, head = h.H, 4.3
h.body(C, head, floor="wood")
for a, b, y in ((3, 14, 26.0), (14, 60, 23.3)):
    h.prism("slate", h.slab(a, b).intersection(h.plan.buffer(-.3, join_style="mitre")), H - .35, y)
f, W = h.f, h.W
c, r = W / 2, 3.34
SP = 14.06
arch = f.opening(c, r, 5.6, SP + r, True, 14)
rows = ((5.4, 7.3), (8.2, 10.6), (12.2, 13.6), (16.3, 17.4), (19.0, 20.1))
ws = [s.box(a, y0, a + 1.2, y1) for a in (1.6, W - 2.8) for y0, y1 in rows]
h.face(C, head, H, ws + [arch])
for k, w in enumerate(ws):
    pane(f, w, C, 3, 1 if k % 5 > 2 else 3, -.3, K, sill=C, bar=.04, frame=.05)
    x0, y0, x1, y1 = w.bounds
    if k % 5 < 3:
        f.relief(C, ring(w, .2, y0), 0, .05)
    if k % 5 == 1:
        f.gable(C, x0 + .2, x1 - .2, y1 + .35, .35, 0, .1)
# The great window of dark metal.
f.reveal(C, arch, -.36, 0)
f.relief(K, arch, -.36, -.36, "none")
cols = [(c - r + .08, c - 1.72, 2), (c - 1.45, c + 1.45, 4), (c + 1.72, c + r - .08, 2)]
inner = arch.buffer(-.1, join_style="mitre")
for a, b, n in cols:
    for lo, hi, m_ in ((5.7, 7.0, 2), (7.95, 10.2, 3), (11.35, 13.45, 3), (14.6, 17.3, 3)):
        for i in range(n):
            for j in range(m_):
                x, y = (b - a) / n, (hi - lo) / m_
                f.relief("glass", s.box(a + i * x + .03, lo + j * y + .03, a + (i + 1) * x - .03, lo + (j + 1) * y - .03).intersection(inner), -.34, -.34, "none")
    for lo, hi in ((7.1, 7.85), (13.6, 14.45)):
        p = s.box(a + .1, lo + .12, b - .1, hi - .12)
        f.relief(K, p.difference(p.buffer(-.06, join_style="mitre")), -.36, -.3)
f.box(K, c - r, c + r, 10.35, 11.15, -.36, -.2, (3, 4, 5))
f.box(K, c - r, c + r, 11.0, 11.2, -.36, -.08, (3, 4, 5))
for x in (c - 1.585, c + 1.585):
    f.box(K, x - .13, x + .13, 5.6, 16.95, -.36, -.2, (0, 1, 4))
# The arch round it: a moulding, a row of brackets and the hood.
circle = lambda q, n=14: f.opening(c, q, SP, SP + q, True, n)
f.relief(D, arch.buffer(.22, join_style="mitre", mitre_limit=1.3).difference(arch).intersection(s.box(0, 5.6, W, 99)), 0, .08, "none")
hood = f.opening(c, 5.05, 15.0, 20.05, True, 14)
f.relief(C, hood.difference(f.opening(c, 4.6, 14.9, 19.6, True, 14)), 0, .5)
for k in range(17):
    t = np.pi * (k + .5) / 17
    u = lambda q, e: (c + q * np.cos(t) - e * np.sin(t), 15.0 + q * np.sin(t) + e * np.cos(t))
    f.relief(D, s.Polygon([u(4.15, -.12), u(4.6, -.12), u(4.6, .12), u(4.15, .12)]), 0, .3)
for a, b in ((0, c - 4.6), (c + 4.6, W)):
    f.cornice(C, a, b, 14.95, 15.85, .5)
    f.row(D, a, b, .62, .2, 14.6, 14.97, 0, .32)
    f.cornice(C, a, b, 17.85, 18.5, .3)
    for p, q in ((.1, 1.3), (3.0, a + 3.65)) if a < 1 else ((a + .03, W - 3.0), (W - 1.3, W - .1)):
        for y in (13.35, 13.6, 13.85):
            f.box(C, p, q, y, y + .14, 0, .08 + (y - 13.35) * .1, (4,))
        f.box(C, p, q, 5.7, 13.35, 0, .05, (0, 1, 4))
f.cornice(C, 0, W, 21.2, H, .5, ends=True)
h.parapet(C, H)
# Balustrade and ground floor.
f.cornice(C, 0, W, 4.25, 4.75, .25, ends=False)
f.box(C, 0, W, 5.45, 5.6, 0, .18, (4,))
for a, b in [(x0, x1) for x0, x1, _ in cols]:
    f.relief(D, s.box(a, 4.8, b, 5.45), .01, .01, "none")
    n = round((b - a) / .24)
    for k in range(n):
        x = a + (k + .5) * (b - a) / n
        f.box(C, x - .06, x + .06, 4.75, 5.45, .01, .12, (0, 1, 4))
shop = [s.box(a, .55, b, 3.45) for a, b, _ in cols]
ins = [seg(x - .8, x + .8, .05, 2.95, .3, 5) for x in (2.2, W - 2.2)]
h.face(C, DEEP, head, shop + ins)
for w in ins:
    pane(f, w, C, 2, 1, -.35, K, "glass", None, .08, .08)
f.box(K, 1.42, 2.98, 2.6, 3.0, -.33, -.1, (4,))
h.sign("BANANATREE", 1.5, 2.9, 2.69, 2.91, -.095, "sash", .2)
for x in (2.2, W - 2.2):
    f.box(C, x - .22, x + .22, 3.4, 4.0, 0, .12, (4,))
for w in shop:
    h.shopwin(w, C, 1 if w.bounds[2] - w.bounds[0] < 2 else 2, K)
h.awning(K, c - r - .5, c + r + .5, 4.05, 3.75, 1.0, .12)
f.box(K, c - r, c + r, 0, .5, 0, .03, (0, 4))
for x in (7.5,):
    h.cafe(x, -.9, "wood")
h.goods(5, 11.6, (1.5, 2.1), ("red", "green", "lamp", "wood"), 5)
h.lights(5, 11.6, 2.8, -.9, 6)
h.save()
