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


B, C, D, FR = "brick", "stucco", "iron", "green"
h = Block("134", BASE | {B: (0x744839, 0, .9), "brick:board": (0x4a2c24, 0, .9), C: (0xd6cfbb, 0, .85), D: (0x2b2f32, .2, .5), FR: (0x7f9f95, 0, .4),
                         "red": (0xa8402c, 0, .6), "slate": (0x6a6d70, .1, .7), "in": (0xe0d8c8, 0, .9)}, [(40, 1975, 735, 168)], 14.6)
H, head = h.H, 3.2
h.body(B, head)
f, W = h.f, h.W
bays = [(7.9 + 4.29 * k, 11.2 + 4.29 * k) for k in range(8)]
L, R = 5.1, 41.4
rows = ((4.7, 6.6), (8.15, 9.95), (11.5, 13.3))
ends = ((1.0, 4.2), (42.3, 45.5))
side = [s.box(a, y0, b, y1) for a, b in ends for y0, y1 in rows]
long = [s.box(L, y0, R, y1) for y0, y1 in rows]
h.face(B, head, H, side + long)
for w in side:
    pane(f, w, B, 2, 3, -.25, D, sill=C)
for w in long:
    y0, y1 = w.bounds[1::2]
    f.reveal(B, w, -.25, 0)
    edge = 5.3
    for a, b in [(5.3, 7.0), *bays]:
        f.box(C, edge if a > 5.4 else L, a, y0, y1, -.25, -.08, (0, 1, 4))
        pane(f, s.box(a, y0, b, y1), None, 1 if a < 6 else 2, 3, -.25, D, sill=None)
        edge = b
    f.box(C, edge, R, y0, y1, -.25, -.08, (0, 1, 4))
    f.box(C, L - .3, R + .3, y1, y1 + .3, 0, .14, (4,))
    f.box(C, L - .1, R + .1, y0 - .12, y0, -.02, .1, (4,))
h.parapet(B, H, C)
f.box(C, 0, W, head, 3.5, 0, .06, (4,))
f.box(C, 0, W, 3.5, 3.75, 0, .13, (4,))
a, b = bays[2][0] + .2, bays[4][1] - .3
f.box("brick:board", a, b, 3.92, 4.48, 0, .03, (4,))
c = a + (b - a) * .57
h.sign("L E X I N G T O N", a + .2, c + .5, 4.0, 4.4, .035, C, .13)
h.sign("H O U S E", c + 1.1, b - .2, 4.0, 4.4, .035, C, .13)
# Ground floor: pale piers and large panes that are frosted from inside.
holes = [s.box(a, .25 if k != 1 else .03, b, head - .05) for k, (a, b) in enumerate(bays)]
left = [s.box(.8, .03, 2.3, head - .05), s.box(2.5, .25, 4.6, head - .05), s.box(4.7, .25, 7.0, head - .05)]
right = [s.box(42.3, .03, 43.5, head - .05), s.box(43.6, .03, 45.7, head - .05)]
h.face(C, DEEP, head, holes + left + right)
for k, w in enumerate(holes):
    if k == 1:
        continue
    pane(f, w, C, 1, 1, -.2, D, FR, D)
pane(f, left[1], C, 1, 1, -.2, D, "glass", D)
pane(f, left[2], C, 1, 1, -.2, D, "slate", D)
pane(f, left[0], C, 1, 1, -.5, D, D, None)
pane(f, right[0], C, 1, 2, -.3, D, "slate", None)
for w in (holes[1], right[1]):
    x0, y0, x1, y1 = w.bounds
    f.reveal(C, w, -.6, 0)
    f.relief(D, w, -.6, -.6, "none")
    for k in range(10):
        f.box("slate", x0, x1, y0 + .05 + k * .31, y0 + .09 + k * .31, -.6, -.57, (0, 3, 4, 5))
for k in (3, 4, 5):
    c = sum(bays[k]) / 2
    h.sign("AESC", c - 1.0, c + 1.0, 1.75, 2.2, -.17, "red", .17)
# The row of dormers.
for a, b in [ends[0], (5.1, 7.2), *bays, ends[1]]:
    f.box(C, a, b, H - .3, 16.55, -5.1, -1.2, (0, 2, 4))
    f.box(C, a - .1, b + .1, 16.55, 16.68, -5.1, -1.05, (4,))
    pane(f, s.box(a, H - .3, b, 16.55), None, 2, 2, -1.2, C, sill=None, frame=.12)
h.save()
