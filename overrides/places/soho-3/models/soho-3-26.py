from big_r3 import *

B, C, P = "brick", "stone", "stucco"
h = Big("26", BASE | EXTRA | {B: (0x8f7c68, 0, .9), C: (0xbdb6ab, 0, .85), P: (0xc6c0b6, 0, .85), "iron": (0x2f3236, .3, .5), "panel": (0x4a4f86, 0, .6),
                            "red": (0xa84a40, 0, .6), "metal": (0x3b332c, .4, .45)})
h.cut(0), h.cut(1)
# Hopkins Street: dark metal doors between brick piers, windows with patterned panels above.
f = h.use(0, 275, 1500, 620, .02)
X, Y, W = h.X, h.Y, h.W
H = 10.8
wins = [(322, 378, 422, "panel"), (575, 632, 682, "red"), (862, 912, 968, "red"), (1185, 1235, None, 0), (1345, 1400, None, 0)]
rows = ((4.35, 6.65), (7.3, 9.6))
holes = [box_(X(a), y0, X(c or b), y1) for a, b, c, _ in wins for y0, y1 in rows]
bays = [(325, 528), (578, 810), (862, 1115), (1172, 1450)]
holes_low = [box_(X(a), 0, X(b), 3.45) for a, b in bays]
h.face(B, DEEP, H, holes + holes_low, 0)
for w in holes + holes_low:
    f.reveal(B, w, -.2, 0)
for a, b in bays:
    a, b = X(a), X(b)
    h.quad("iron", a, b, 0, 3.45, -.2)
    for k in range(4):
        e = (b - a) / 4
        for y0, y1 in ((.04, 2.1), (2.14, 3.41)):
            h.quad("metal", a + k * e + .02, a + (k + 1) * e - .02, y0, y1, -.18)
    f.box("sash", a + (b - a) * .27, a + (b - a) * .28, .9, 1.3, -.18, -.12)
    f.box(C, a, b, 3.5, 4.3, 0, .04)
for a, b, c, col in wins:
    for k, (y0, y1) in enumerate(rows):
        h.panes((X(a), y0, X(b), y1), "iron", 1, 1, -.2)
        if c:
            x0, x1 = X(b), X(c)
            h.quad(col, x0, x1, y0, y1, -.16)
            for q in range(2):
                h.ring(C, (x0 + x1) / 2, y0 + .62 + 1.06 * q, .44, -.15, .07)
    f.box(C, X(a), X(c or b), 6.7, 7.28, 0, .04)
xs = [0, *[X(q) for p in bays for q in p], W]
for a, b in zip(xs[::2], xs[1::2]):
    f.box(B, a, b, 0, 9.9, 0, .1, (4, 0))
    f.box("sash", (a + b) / 2 - .13, (a + b) / 2 + .13, 2.35, 2.5, .1, .2)
f.box(C, 0, W, 10.0, H, 0, .1)
# Berwick Street podium.
f = h.use(1, 177, 915, 1948, .0254, .73)
X, Y, W = h.X, h.Y, h.W
T, g = 12.1, .73
up, one = (Y(1678), Y(1577)), (Y(1798), Y(1697))
holes, wi = [], [(261, 307), (355, 401), (688, 732), (785, 868)]
holes = [box_(X(a), *r[:1], X(b), r[1]) for a, b in wi for r in (up, one)]
mid = box_(X(481), Y(1820), X(600), Y(1570))
door = box_(X(481), g, X(600), Y(1825))
shops = [(225, 440, (262, 292)), (647, 868, (826, 862))]
sh = [box_(X(a), g, X(b), Y(1822)) for a, b, _ in shops]
h.face(B, DEEP, T, holes + [mid, door] + sh)
for w in holes + [mid, door]:
    f.reveal(B, w, -.2, 0)
for w in holes[:6]:
    h.panes(w, "iron", 1, [.25] if w.bounds[0] < X(500) else 1, -.2)
for r in (up, one):
    h.panes((X(785), r[0], X(826), r[1]), "iron", 1, 1, -.2)
    h.quad("red", X(826), X(868), *r, -.14)
    for q in range(2):
        h.ring(B, X(847), r[0] + .65 + 1.1 * q, .38, -.13, .06)
h.panes(mid, "iron", 3, [.3, .68], -.2)
for k in range(3):
    e = (X(600) - X(481)) / 3
    h.quad("iron", X(481) + k * e + .05, X(481) + (k + 1) * e - .05, Y(1650), Y(1573), -.17)
h.panes((X(481), g, X(600), Y(1870)), "iron", 3, 1, -.2, .07)
h.quad(C, X(483), X(598), Y(1862), Y(1828), -.17)
h.sign("KEMP HOUSE", X(487), X(594), Y(1857), Y(1835), -.165, "iron", .16)
for i, (a, b, d) in enumerate(shops):
    top = Y(1857)
    h.shop(X(a), X(b), g, top, B, "iron", 4, -.2, (X(d[0]), X(d[1])), .45, "iron", goods=4, names=("red", "sash", "panel"))
    f.box("iron", X(a), X(b), top, Y(1822), -.25, .03)
    f.box(C, X(a), X(b), Y(1822), Y(1801), 0, .05)
h.sign("WOLF & BADGER", X(262), X(405), Y(1850), Y(1832), .035, "sash", .17)
for a, b in ((261, 307), (355, 401), (688, 732), (785, 868)):
    f.box(C, X(a), X(b), Y(1693), Y(1680), 0, .03)
for a, b in ((177, 222), (443, 481), (600, 647), (868, 915)):
    f.box(B, X(a), X(b), g - .3, T - 1.2, 0, .1, (4, 0))
f.box(B, 0, W, T - 1.2, T - .05, 0, .1)
for a, b in ((222, 443), (647, 868)):
    f.box(C, X(a), X(b), Y(1570), Y(1553), 0, .05)
f.box(C, 0, W, T - .05, T + .05, -.4, .14)
h.body(B, [(h.band_of(-1, 8.6), H), (h.band_of(8.6, 60), T)])
# The tower stands on a core over the podium.
low, step, n, deep = 13.9, 2.9, 13, 10.6
top = low + n * step
TW = h.band_of(0, deep, h.fronts[1])
h.walls(P, TW, low, top, "slate")
h.walls(P, h.band_of(1.6, deep - 1, h.fronts[1], X(440), X(640)), T - .1, low)
h.m.add(C, [[(q[0], low, -q[1]) for q in list(s.geometry.polygon.orient(t).exterior.coords)[:3]][::-1] for t in s.get_parts(s.constrained_delaunay_triangles(TW))])
h.walls(C, h.band_of(4, 8, h.fronts[1], 9, 15), top, top + 1.6, "slate")
q = lambda f, t, d: f.a + f.along * t + f.out * d
back = Front(h.m, q(f, W, -deep + IN), q(f, 0, -deep + IN), inside=tuple(q(f, W / 2, -5)))
for i, F in enumerate((f, back)):
    h.f = F
    o = .12 if i == 0 else 0
    L = F.length
    a0, a1, b0, b1 = ((.25, X(475), X(627), L - .25) if i == 0 else (.25, L - X(627), L - X(475), L - .25))
    for k in range(n):
        y = low + k * step
        F.box("iron", -.1, L + .1, y - .12, y + .14, 0, .35, (4,))
        for a, b in ((a0, a1), (b0, b1)):
            h.quad("sash", a, b, y + .85, y + 2.7, o + .01)
            h.quad("glass", a, b, y + .97, y + 2.55, o + .03)
        h.quad("glass", a1 + .2, a1 + 2.3, y + .5, y + 2.5, o + .02)
    F.box("iron", -.1, L + .1, top - .1, top + .25, -.3, .35)
    for a, b in ((a0, a1), (b0, b1)):
        for k in range(6):
            x = a + (b - a) * k / 5
            h.quad("sash", x - .17, x + .17, low, top, o + .05)
            F.box("iron", x - .04, x + .04, low, top, o + .05, o + .13, (0, 1, 4))
    h.quad("iron", a1 + 2.45, a1 + 2.95, low, top, o + .03)
h.save()
