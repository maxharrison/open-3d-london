from big_r6 import *


def sign(self, word, x0, x1, h0, h1, d, name="sash", thick=.15):
    """Letters with as few corners as their size allows."""
    shape = letters.text(word, x0, x1, h0, h1, thick)
    self.f.relief(name, shape.simplify((h1 - h0) * .11), d + .015, d + .015, "none")


Big.sign = sign

B, N, R, D, S, W_ = "brick", "brick:brown", "brick:dark", "sash:dark", "stone:dark", "sash"
P, G = "sash:pink", "green"
h = Big("52", BASE | {B: (0x96513a, 0, .9), N: (0x72503f, 0, .9), R: (0x6e3829, 0, .9), D: (0x201b1e, 0, .6), S: (0x584844, 0, .85),
                      P: (0xd83c68, 0, .5), "in": (0xd8c4a4, 0, .8), G: (0x47663c, 0, .8), "wood": (0x584844, 0, .85)},
        {"a": ("52a", "52a", 0, 1), "b": ("52b", "52b", 0, 1)})
H, head, L = 18.35, 3.1, 41.04
bz, az = h.zone("b", -10, 50, -2, 2.6), h.zone("a", -1, 3.3, -2, 2.6)
back = h.plan.difference(bz.union(az)).simplify(.5)
for d0, d1, high in ((-2, 9, 17.9), (9, 60, 16.9)):
    h.prism(B, back.intersection(h.zone("b", -20, 50, d0, d1)), DEEP, high, "slate")
h.prism(B, h.plan.intersection(bz.union(az)).difference(h.strips()).simplify(.2), head, 17.9, "slate")
# The shop rooms: a floor, a ceiling, back walls and partitions.
for n, a, b, inner in (("a", 0, 3.0, "in"), ("b", -.3, 14.3, "in"), ("b", 14.3, 26.75, D), ("b", 26.75, 41.0, "in")):
    f = h.use(n)
    f.box("slate" if inner == D else "in", a, b, -.5, .04, -2.58, -.03, (0, 2, 3, 4, 5))
    f.box(inner, a, b, head - .03, head, -2.58, -.03, (1, 2, 3, 4, 5))
    f.box(inner, a, b, 0, head, -2.6, -2.56, (0, 1, 3, 4, 5))
f = h.use("b")
for c, inner in ((1.4, "in"), (5.5, "in"), (8.8, "in"), (14.3, D), (18.2, D), (26.75, D), (35.45, "in")):
    f.box(inner, c - .05, c + .05, 0, head, -2.58, -.03, (0, 1, 2, 4))


def mould(name, s0, s1, h0, h1, out):
    """A plain cornice in three faces."""
    t = h1 - h0
    h.f.sweep(name, [(0, h0), (out * .4, h0 + t * .35), (out, h0 + t * .6), (out, h1), (0, h1)], s0, s1, False)


def sill(name, a, b, y, high=.16, out=.11):
    """A dark sill, seen from below as one sloping face."""
    h.f.sweep(name, [(0, y - high), (out, y)], a, b, False)


def row(name, s0, s1, a, b, d, xs, bars):
    """The windows of one floor: the white frames, the cross bar and the head of the opening run behind the wall from end to end."""
    f = h.f
    long = lambda n, y0, y1, e: f.relief(n, s.box(s0, y0, s1, y1), e, e, "none")
    long("sash", a, b, d)
    long("sash", (a + b) / 2 - .03, (a + b) / 2 + .03, d + .04)
    f.box(name, s0, s1, b, b + .05, d, 0, (1, 2, 3, 4, 5))
    for (p, q), n in zip(xs, bars):
        for x, k in ((p, 3), (q, 5)) if a < 11 else ():     # nobody sees the cheeks of the high windows from the street
            f.box(name, x - (.05 if k == 3 else 0), x + (.05 if k == 5 else 0), a, b, d, 0, tuple({0, 1, 2, 3, 4, 5} - {k}))
        f.relief("glass", s.box(p + .07, a + .07, q - .07, b - .07), d + .02, d + .02, "none")
        for i in range(1, n):
            x = p + (q - p) * i / n
            f.relief("sash", s.box(x - .025, a, x + .025, b), d + .04, d + .04, "none")


def wall(name, s0, s1, rows, h0, h1):
    """A wall with its windows in rows, from few triangles: rows is a list of (bottom, top, [(left, right)])."""
    f, y = h.f, h0
    plate = lambda *q: f.relief(name, s.box(*q), 0, 0, "none")
    for a, b, xs in rows:
        plate(s0, y, s1, a)
        x = s0
        for p, q in xs:
            plate(x, a, p, b)
            x = q
        plate(x, a, s1, b)
        y = b
    plate(s0, y, s1, h1)


def orange(s0, s1, cs, rich=None):
    """The orange brick part: curved heads with a key stone, and dark sills and cornices."""
    f = h.f
    rows = [(4.95, 7.0), (8.5, 10.45), (11.8, 13.6), (15.15, 16.9)]
    wide = lambda c: .98 if c == rich else .6
    wall(B, s0, s1, [(a, b, [(c - wide(c), c + wide(c)) for c in cs]) for a, b in rows], head, H)
    for k, (a, b) in enumerate(rows):
        row(B, s0 + .02, s1 - .02, a, b, -.16, [(c - wide(c), c + wide(c)) for c in cs], [3 if c == rich else 2 for c in cs])
        for c in cs:
            w = wide(c)
            sill(S, c - w - .12, c + w + .12, a)
            if k == 2 or c == rich and k < 3:
                continue
            for q in (-1, 1):       # the corners of the curved head
                f.relief(B, s.Polygon([(c + q * w, b), (c + q * w, b - .17), (c + q * w * .4, b)]), 0, .005, "none")
            f.relief(R, s.Polygon([(c - w - .1, b - .02), (c + w + .1, b - .02), (c + w * .4, b + .18), (c - w * .4, b + .18)]), .02, .02, "none")
            f.relief(R, s.box(c - .09, b, c + .09, b + .4), .05, .05, "none")
    for y in (7.9, 11.3):
        f.box(R, s0, s1, y, y + .07, 0, .02)
    mould(R, s0, s1, 14.25, 14.8, .25)
    mould(S, s0, s1, 17.75, H, .28)


def pilaster(a, b, top=14.2):
    f = h.f
    f.box(R, a, b, 4.45, top, 0, .06, (0, 1, 4))
    for k in range(10):
        y = 4.6 + k * .97
        f.relief(B, s.box(a, y, b, y + .66), .1, .1, "none")


def board(name, a, b, y0=3.1, y1=4.25, top=D):
    h.f.box(name, a, b, y0, y1, .0, .09, (1, 2 + 1, 4, 5))
    h.f.box(top, a, b, y1, 4.5, 0, .15)


# The narrow end, with the white shop of Ace & Tate round its corner.
f = h.use("a")
W = h.W
orange(0, W, [W * .52])
win = s.box(.25, .45, W - .15, 2.85)
h.face(W_, DEEP, head, [win])
h.shopwin(win, W_, 2, W_)
board(W_, 0, W, top=W_)
h.sign("ACE & TATE", .3, W - .3, 3.5, 3.85, .09, D, .17)
h.goods(.6, 2.5, (1.2, 1.7), (D, B, P), 3)

f = h.use("b")
orange(0, 2.0, [1.05])
for name, y, e in ((W_, DEEP, 4.4), (B, 4.4, 17.9)):       # the joint with the other front
    f.relief(name, s.box(-.06, y, .03, e), -.012, -.012, "none")
wall(B, 2.0, 2.7, [], head, H)
pilaster(2.0, 2.7)
bs = [(4.0, .52), (6.5, .52), (9.0, .93), (11.3, .52), (13.15, .5), (16.0, .93)]
rows = [(4.8, 6.7), (8.5, 10.35), (12.0, 13.85), (15.2, 16.95)]
wall(N, 2.7, 17.5, [(a, b, [(c - w, c + w) for c, w in bs]) for a, b in rows], head, H)
for a, b in rows:
    row(N, 2.72, 17.48, a, b, -.12, [(c - w, c + w) for c, w in bs], [1 if w < .6 else 3 for c, w in bs])
    for c, w in bs:
        sill(S, c - w - .08, c + w + .08, a, .1, .08)
        f.relief(B, s.box(c - w - .1, b, c + w + .1, b + .24), .01, .01, "none")
f.box(S, 2.7, 17.5, H - .1, H + .06, -.45, .08)
for k in range(17):
    f.relief(B, s.box(14.35, 4.7 + k * .8, 14.9, 5.25 + k * .8), .04, .04, "none")
wall(B, 17.5, 18.2, [], head, H)
pilaster(17.5, 18.2)
orange(18.2, 30.9, [19.5, 22.1, 24.7, 27.45, 29.6], 24.7)
wall(B, 30.9, 31.6, [], head, H)
pilaster(30.9, 31.6)
orange(31.6, 40.3, [33.1, 35.1, 37.1, 39.1])
wall(B, 40.3, L, [], head, H)
pilaster(40.3, L)
for a, b in ((2.0, 2.7), (17.5, 18.2), (30.9, 31.6), (40.3, L)):
    f.box(S, a - .08, min(b + .08, L), 14.2, 14.95, 0, .3, (4,))
    f.box(R, a, b, 14.95, H, 0, .1, (0, 1, 4))
    f.box(S, a - .05, min(b + .05, L), H, H + .3, -.4, .15, (0,))
f.box(R, 30.95, 31.55, H + .3, 19.5, -.4, .08, (0,))
f.box(S, 30.88, 31.62, 19.5, 19.7, -.45, .14)
# The rich middle bay.
for q in (-1, 1):
    for a, b in ((4.8, 7.15), (8.35, 10.6)):
        x = 24.7 + q * 1.15
        f.box(R, x - .15, x + .15, a, b, 0, .09, (0, 1, 4))
mould(S, 23.3, 26.1, 7.15, 7.75, .22)
mould(S, 23.3, 26.1, 10.6, 11.0, .22)
f.gable(S, 23.25, 26.15, 11.0, .65, 0, .2)
f.relief(R, s.Polygon([(23.9, 11.08), (25.5, 11.08), (24.7, 11.47)]), .21, .21, "none")
for c in (11.3, 13.15, 19.5, 22.1, 33.1, 35.1, 37.1, 39.1):
    f.box(G, c - .5, c + .5, 4.97, 5.22, -.03, .13, (0, 3, 4, 5))
f.box(G, 14.95, 17.1, 4.75, 4.95, 0, .14, (0, 4))
f.box(G, 36.6, 37.6, 11.82, 12.1, -.03, .13, (0, 3, 4, 5))
# The mansard and its white dormers.
h.mansard("slate", .4, L, 17.9, 19.1, .55, 1.5, 8.9)
for c, w in [bs[0], bs[1], bs[2], bs[4], bs[5]] + [(c, .55) for c in (19.5, 22.1, 27.45, 29.6, 33.1, 35.1, 37.1, 39.1)]:
    w = min(w, .8)
    f.box(W_, c - w, c + w, 18.0, 19.25, -2.0, -.75, (0, 4))
    f.relief("glass", s.box(c - w + .12, 18.45, c + w - .12, 19.1), -.74, -.74, "none")
h.flue(B, "b", .5, 1.1, 4.2, 6.8, 17.9, 20.0, 0)
h.flue(B, "b", 40.3, 40.95, 3.3, 4.7, 17.9, 20.0, 0)

# The shops.
shops = [(0, 1.35, W_, [s.box(.15, 0, 1.05, 2.85)]), (1.35, 5.5, "slate", [s.box(1.6, .5, 2.4, 2.85), s.box(2.6, 0, 3.55, 2.85), s.box(3.7, .5, 5.2, 2.85)]),
         (5.5, 8.8, D, [s.box(5.9, .45, 7.5, 2.75), s.box(7.65, 0, 8.55, 2.75)]),
         (8.8, 14.3, D, [s.box(9.9, .5, 10.8, 2.75), s.box(11.05, .5, 11.95, 2.75), s.box(12.2, 0, 13.05, 2.75), s.box(13.25, .5, 14.05, 2.75)]),
         (18.2, 26.75, D, [s.box(18.75, .6, 20.05, 2.6), s.box(20.2, 0, 21.2, 2.6), s.box(21.35, .6, 22.6, 2.6), s.box(23.3, 0, 26.1, 2.6)]),
         (26.75, 35.45, D, [s.box(27.2, .6, 28.05, 2.9), s.box(28.3, .6, 30.75, 2.9), s.box(30.95, 0, 31.75, 2.9), s.box(31.95, .6, 34.3, 2.9), s.box(34.45, .6, 35.2, 2.9)]),
         (35.45, L, D, [s.box(36.0, .55, 37.4, 2.8), s.box(37.55, 0, 38.4, 2.8), s.box(38.55, .55, 40.25, 2.8)])]
for a, b, name, holes in shops:
    top = holes[0].bounds[3]
    xs = [(w.bounds[0], w.bounds[2]) for w in holes]
    wall(name, a, b, [(0, top, xs)], DEEP, head)
    for w in holes:
        x0, y0, x1, y1 = w.bounds
        frame = W_ if a == 0 or a > 35.4 else "slate" if name == D else D
        for x, k in ((x0, 3), (x1, 5)) if name != D or a > 35.4 else ():
            f.box(name, x - .05 * (k == 3), x + .05 * (k == 5), 0, y1, -.16, 0, tuple({0, 1, 2, 3, 4, 5} - {k}))
        f.box(name, x0, x1, 0, y0 or .25, -.16, 0 if y0 else -.12, (0, 1, 3, 4, 5))
        f.relief("clear", s.box(x0, y0, x1, y1), -.16, -.16, "none")
        bars = [(x0, x1, y1 - .07, y1)] + ([(x0, x1, 2.1, 2.18), (x1 - .2, x1 - .15, .85, 1.35)] if y0 == 0 else [])
        if x1 - x0 > 1.3 and y0:
            bars.append(((x0 + x1) / 2 - .03, (x0 + x1) / 2 + .03, y0, y1))
        for p, q, c, e in bars:
            f.relief(frame, s.box(p, c, q, e), -.14, -.14, "none")
    if a != 0 and name != "slate":
        board(D, a, b)
board(W_, 0, 1.35, top=W_)
board("slate", 1.35, 5.5)
# Number 23, the gateway of St James's Residences. The way through stays dark and open.
t = np.linspace(0, np.pi, 7)
gate = s.Polygon([(15.1, DEEP), (17.45, DEEP), *[(16.275 + 1.175 * np.cos(q), 2.3 + .7 * np.sin(q)) for q in t]])
h.face(W_, DEEP, 3.3, [gate], .05, 14.3, 18.2)
f.reveal(W_, gate, -.4, .05)
f.box(W_, 14.3, 18.2, 3.3, 4.3, -.02, .07)
mould(W_, 14.25, 18.25, 4.25, 4.6, .15)
h.sign("ST JAMES'S RESIDENCES", 14.4, 18.1, 3.6, 3.95, .07, D, .15)
h.sign("SPLASH", 6.1, 8.4, 3.5, 3.95, .09, W_, .2)
h.sign("TWOJEYS", 11.3, 13.6, 3.6, 3.95, .09, W_, .2)
h.sign("EL CAMION", 20.0, 25.2, 3.4, 4.0, .09, P, .2)
h.sign("SIMPLY PLEASURE", 27.9, 34.3, 3.42, 3.95, .09, W_, .13)
h.sign("CARHARTT", 37.0, 39.6, 3.5, 3.85, .09, W_, .17)
f.box(W_, 5.8, 8.6, 2.85, 3.05, 0, .5)
h.awning(P, 18.6, 22.75, 3.15, 2.65, .8, .2, B, 7)
for a, b, c, e in ((23.05, 23.3, 0, 3.05), (26.1, 26.4, 0, 3.05), (23.3, 26.1, 2.6, 3.05)):
    f.box(P, a, b, c, e, 0, .07)
h.goods(1.8, 5.0, (1.3,), (W_, P, D), 3)
h.goods(5.9, 8.2, (1.2,), (W_, P, D), 3)
h.goods(9.5, 13.8, (1.3,), (W_, B, G), 4)
h.goods(27.4, 35.0, (.9, 1.7), (P, W_, D), 4)
for k in range(9):       # a rail with clothes
    q = 36.2 + k * .45
    f.box((D, B, G, W_, S)[k % 5], q, q + .3, .6, 1.5, -1.5, -1.2, (0, 1, 3, 4, 5))
h.m.tris[S] += h.m.tris.pop("wood")
h.save()
