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


B, S_, D, WD = "brick", "stone", "stone:dark", "wood"
h = Block("43", BASE | {B: (0x95482f, 0, .9), S_: (0xa08373, 0, .8), D: (0x4a403c, 0, .8), WD: (0x47201a, 0, .5), "gold": (0xd8b050, .3, .4),
                        "in": (0xd8b88c, 0, .9), "lamp": (0xffc060, 0, .4)}, [(195, 645, 965, 281), (100, 520, 945, 262)], 15.3)
H, head = h.H, 4.45
o = h.j["origin"]
g = Front(h.m, *inset((529528.98 - o[0], 180866.04 - o[1]), (529528.72 - o[0], 180863.02 - o[1]), h.mid, IN), inside=h.mid)
h.sides.append((g, (0, g.length, H, 0)))
h.body(B, head, floor="wood")
rows = ((4.95, 7.5), (8.95, 10.7), (12.6, 13.7))

def sign(word, x0, x1, h0, h1, d, name, thick):
    """Letters with fewer corners."""
    h.f.relief(name, letters.text(word, x0, x1, h0, h1, thick).simplify(.07 * (h1 - h0)), d + .015, d + .015, "none")


h.sign = sign


def upper(cols, narrow, piers, rust):
    f, X, W = h.f, h.X, h.W
    ws = []
    for a, b in cols + narrow:
        for k, (y0, y1) in enumerate(rows):
            ws.append((k, seg(X(a), X(b), y0, y1 - .12, .12, 4) if k == 1 else s.box(X(a), y0, X(b), y1), (a, b) in narrow))
    h.face(B, head, H, [w for _, w, _ in ws])
    for k, w, thin in ws:
        pane(f, w, B, 1, 2, sill=D)
        x0, y0, x1, y1 = w.bounds
        if k == 0 and not thin:
            for a, b in ((x0 - .22, x0), (x1, x1 + .22)):
                f.box(D, a, b, y0, y1 + .25, 0, .07, (0, 1, 4))
            f.box(D, x0 - .3, x1 + .3, y1 + .25, y1 + .42, 0, .13, (4,))
            f.gable(D, x0 - .3, x1 + .3, y1 + .42, .42, 0, .11)
            f.box(D, x0, x1, y1, y1 + .25, 0, .05, (1, 3, 4, 5))
        elif k == 1:
            f.relief(D, ring(w, .16, y1 - .12), .03, .03, "none")
    for a, b in piers + rust:
        out = .1 if (a, b) in piers else .05
        f.box(B, X(a), X(b), 4.75, 11.95, 0, out, (0, 1, 4))
        for k in range(9):
            y = 5.3 + k * .74
            f.relief(D, s.box(X(a), y, X(b), y + .05), out + .01, out + .01, "none")
        f.box(B, X(a), X(b), 12.45, 14.4, 0, .07, (0, 4))
    f.cornice(D, 0, W, 11.95, 12.45, .2, ends=False)
    f.box(B, 0, W, 14.35, 14.65, 0, .12, (4,))
    f.box(D, 0, W, 4.42, 4.72, 0, .2, (4,))
    h.parapet(B, H, S_)


def pub(shop, doors, arches, piers, word):
    """The dark wooden pub front between two stone piers, under the name board."""
    f, X, W = h.f, h.X, h.W
    ss = [s.box(X(a), 1.0, X(b), 2.75) for a, b in shop]
    lights = [s.box(X(a), 2.85, X(b), 3.45) for a, b in shop]
    ds = [s.box(X(a), .05, X(b), 3.45) for a, b in doors]
    aw = [f.opening((X(a) + X(b)) / 2, (X(b) - X(a)) / 2, y, 3.35, True, 6) for a, b, y in arches]
    lo, hi = X(min(a for a, _ in shop + doors)) - .1, X(max(b for _, b in shop + doors)) + .1
    h.face(S_, DEEP, head, aw + [s.box(lo, 0, hi, head)])
    h.face(WD, DEEP, 3.6, ss + ds, 0, lo, hi)
    f.box("iron", lo, hi, 3.6, 4.4, 0, .06, (4,))
    h.sign(word, X(word_at[0]), X(word_at[1]), 3.83, 4.15, .065, "gold", .18)
    for w in ss:
        h.shopwin(w, WD, 1, WD)
    for w in lights:
        pane(f, w, None, 2, 1, .005, WD, "glass", None)
    for w in ds:
        pane(f, w, WD, 1, 3, -.2, WD, "glass", None, .2, .12)
    for (a, b, y), w in zip(arches, aw):
        if y > .5:
            h.shopwin(w, S_, 1, WD)
        else:
            pane(f, w, S_, 1, 2, -.25, WD, WD, None, .1, .1)
        f.relief(S_, ring(w, .2, 2.4), 0, .09)
    for a, b in piers:
        f.box(S_, X(a), X(b), 0, 3.6, 0, .11, (0, 4))
        f.box(D, X(a) - .05, X(b) + .05, 3.6, 4.0, 0, .15, (4,))


h.use(0)
word_at = (316, 462)
upper([(312, 358), (432, 480)], [(562, 604)], [(252, 280), (526, 555)], [(200, 250)])
pub([(330, 384), (390, 438)], [(272, 324), (446, 500)], [(200, 234, 1.2), (549, 585, .05)], [(240, 264), (510, 542), (592, 640)], "DUKE OF ARGYLL")
h.lights(1.8, 7, 2.5, -.7, 3)
h.use(1)
word_at = (181, 334)
upper([(180, 222), (314, 360)], [], [(103, 133), (398, 428)], [(434, 512)])
pub([(180, 219), (223, 296), (355, 388)], [(130, 176), (301, 351)], [(440, 485, 1.0)], [(100, 122), (394, 424)], "DUKE OF ARGYLL")
h.lights(1.2, 7.5, 2.5, -.7, 3)
# The slanting corner: a stone bay of four floors over the corner door.
h.use(2)
f, W = h.f, h.W
T = 16.75
c = W / 2
door = f.opening(c, .72, .05, 3.5, True, 6)
ws = [s.box(a, y0, b, y1) for y0, y1 in (*rows, (14.75, 15.95)) for a, b in ((.22, .62), (.85, W - .85), (W - .62, W - .22))]
wide = [w for w in ws if w.area > 1.5]
h.face(S_, DEEP, T, wide + [door])
for w in ws:
    pane(f, w, *((S_, 1, 2) if w in wide else (None, 1, 2, .005)), sill=None)
for y0, y1 in ((4.4, 4.75), (8.2, 8.6), (11.95, 12.45), (14.15, 14.5)):
    f.box(D, -.08, W + .08, (y0 + y1) / 2, y1, -.1, .22, (4,))
    f.box(D, -.04, W + .04, y0, (y0 + y1) / 2, -.1, .1, (1, 4))
f.gable(D, .8, W - .8, 8.6, .35, 0, .15, True)
f.gable(D, .8, W - .8, 14.45, .25, 0, .12)
f.reveal(S_, door, -.4, 0)
pane(f, door, None, 2, 2, -.4, WD, "clear", None, .2, .14)
f.relief(D, ring(door, .18, 2.7), 0, .1)
f.box(S_, -.1, W + .1, H - .8, T, -2.6, -.02, (0, 2))
f.box("slate", -.25, W + .25, T, T + .16, -2.8, .25)
# The slate roof and the chimneys.
r = h.plan.buffer(-.7, join_style="mitre").minimum_rotated_rectangle.intersection(h.plan.buffer(-.6, join_style="mitre"))
h.prism("slate", r, H - .4, 16.2)
h.use(0).f.box(B, 1.35, 1.95, H, 17.9, -1.5, -.1, (0,))
h.f.box(S_, 1.27, 2.03, 17.9, 18.1, -1.6, 0)
h.use(1).f.box(B, 6.0, 6.7, H, 17.9, -1.5, -.1, (0,))
h.f.box(S_, 5.92, 6.78, 17.9, 18.1, -1.6, 0)
h.save()
