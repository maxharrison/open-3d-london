from big_r3 import *

B, R, C, G = "brick", "brick:red", "stone", "green"
h = Big("106", BASE | EXTRA | {B: (0x5f4d45, 0, .9), R: (0x8a4c3a, 0, .9), C: (0xa39c92, 0, .85), G: (0x4f9a78, 0, .6), "sash": (0xddd8cf, 0, .6),
                             "gold": (0xd6c264, 0, .7), "iron": (0x26292b, .3, .5), "metal": (0xaab4bb, .2, .5)})
h.keep = (G, "gold")
h.cut(0, 1.25, .45), h.cut(1, .45)
H, base = 10.3, 3.45
f = h.use(0, 165, 1180, 715, .0228)
X, Y, W = h.X, h.Y, h.W
d = -.75
# Ground floor: shops between red brick piers. The van hides the left end.
skin = (X(685), X(868))
blank = (X(910), X(1138))
yellow = (X(425), X(640))
h.face(B, DEEP, base, [box_(*[a, 0, b, 3.1]) for a, b in (skin, blank, yellow)])
for (a, b), door, n in ((skin, (X(757), X(820)), 3), (blank, None, 3)):
    f.box(G, a, b, 2.75, 3.4, -.2, .06)
    h.shop(a, b, 0, 2.75, B, G, n, -.15, door, .45, "metal", transom=2.4, goods=4)
h.sign("SKINWORK", X(745), X(840), 2.93, 3.21, .065, "sash", .18)
h.shop(*yellow, 0, 3.1, B, "iron", 3, -.2, (X(600), X(636)), .8, None, goods=5, names=("gold", "sash", "wood"))
h.awning("gold", X(420), X(645), 3.3, 2.55, 1.0, .2)
# Upper floors: the wall stands back, and the corner bays come forward.
f.box(C, 0, W, base - .05, base + .1, -1.2, .1)
one, two = (Y(512), Y(452)), (Y(376), Y(337))
small = [box_(X(a), r[0], X(b), r[1]) for a, b in ((601, 638), (682, 720)) for r in (one, two)]
h.face(B, base, H, small, d, back=.5)
for w in small:
    f.reveal(B, w, d - .12, d)
    h.panes(w, "sash", 2, 1, d - .12, .05)
    f.box("iron", w.bounds[0] - .05, w.bounds[2] + .05, w.bounds[1] - .08, w.bounds[1], d - .05, d + .07, (0, 4))
for p in (447, 330):
    f.box(R, 0, W, Y(p), Y(p - 11), d, d + .03)
for a, b in ((165, 190), (408, 417), (428, 436), (648, 657), (667, 676), (880, 888), (898, 905), (1142, 1160), (1165, 1180)):
    f.box(R, X(a), X(b), 0 if a not in (408, 428) else base, Y(297), d, d + .14, (0, 4)) if a > 400 and a < 1100 else f.box(R, X(a), X(b), base, Y(290), d, d + .6, (4,))
for a, b in ((646, 680), (872, 906), (1140, 1180), (165, 190)):
    f.box(R, max(X(a), 0), min(X(b), W), 0, base, 0, .08, (4, 0))
for p in (422, 892):
    f.box("sash", X(p) - .06, X(p) + .06, base, Y(280), d, d + .22, (4, 0))
f.box("slate", 0, W, H - .15, H + .05, -1.2, d + .15)
at = lambda x, e: tuple(f.a + f.along * x + f.out * e)


def bay(x0, x1, slant, right):
    """A bay with one slanted side. slant is where that side meets the wall."""
    o = .2
    p = [(x0, d - .1), (x0, o), (x1, o), (slant, d), (slant, d - .1)] if right else [(x1, d - .1), (x1, o), (x0, o), (slant, d), (slant, d - .1)]
    shape = s.Polygon([at(*q) for q in p])
    fat = s.Polygon([at(*q) for q in [(p[0][0], d - .1), *[(a + (.1 if (a == x1) == right and a in (x0, x1) else -.1 if a in (x0, x1) else (.1 if right else -.1)), e + (.07 if e == o else 0)) for a, e in p[1:4]], (p[4][0], d - .1)]])
    h.prism(C, shape, 3.5, 4.0)
    for name, sh, y0, y1, top in ((B, shape, 4.0, 5.3, "iron"), ("sash", shape, 5.3, 7.05, C), (C, shape, 7.05, 7.5, None), (B, shape, 7.5, 8.6, "iron"),
                                  ("sash", shape, 8.6, 10.25, None), ("metal", fat, 10.25, 10.85, "metal")):
        h.walls(name, sh, y0, y1, top if name in ("metal",) else None)
    h.m.add(C, [[(q[0], 3.5, -q[1]) for q in list(s.geometry.polygon.orient(t).exterior.coords)[:3]][::-1] for t in s.get_parts(s.constrained_delaunay_triangles(shape))])
    for a, b in ((p[1], p[2]), (p[2], p[3])):
        a, b = np.array(at(*a)), np.array(at(*b))
        w = Front(h.m, a, b, inside=tuple(shape.centroid.coords[0]))
        keep, h.f = h.f, w
        n, L = 2, w.length
        for y0, y1 in ((5.3, 7.05), (8.6, 10.25)):
            for k in range(n):
                h.quad("glass", .1 + k * (L - .1) / n, (k + 1) * (L - .1) / n, y0 + .12, y1 - .1, .02)
            w.box("iron", 0, L, y0 - .07, y0, 0, .06, (3, 4, 5))
        h.f = keep


bay(X(200), X(290), X(365), True)
bay(X(455), X(540), X(580), True)
bay(X(775), X(858), X(742), False)
bay(X(1012), X(1098), X(940), False)
# Two balconies between the bays.
for a, b in ((X(290), X(455)), (X(858), X(1012))):
    f.box(C, a, b, 7.1, 7.4, d, .1)
    f.railing("sash", a, b, 7.4, 8.5, .05, .14)
    h.panes((a + .5, 7.42, a + 1.9, 9.4), "sash", 2, 1, d + .02, .08)
# Green's Court
f = h.use(1, 255, 1115, 690, .0207, .1)
X, Y, W = h.X, h.Y, h.W
shop = (X(322), X(484))
dark = (X(860), min(X(1100), W - .2))
doors = [box_(X(535), .1, X(617), 2.45), box_(X(670), .1, X(797), 2.5)]
ws = [box_(X(a), y0, X(b), y1) for a, b, y0, y1 in ((388, 468, 5.25, 6.85), (388, 468, 8.15, 9.65), (973, 1088, 5.25, 6.85), (973, 1088, 8.45, 10.05))]
mids = [box_(X(a), y, X(b), y + 1.5) for a, b in ((602, 637), (682, 800)) for y in (3.95, 7.1, 10.2)]
up0, up1 = X(598), X(832)
T = 10.6
shape = s.Polygon([(0, DEEP), (W, DEEP), (W, T), (up1, T), (up1, 13.4), (up0, 13.4), (up0, T), (0, T)])
f.relief(B, shape.difference(s.union_all(ws + mids + doors + [box_(shop[0], .1, shop[1], 3.2), box_(dark[0], .1, dark[1], 3.0)])), 0, 0, "none")
f.relief(B, shape, -.48, 0, "all", False)
h.behind(B, box_(0, base, 1.3, T), -.48)
for w in ws + mids:
    f.reveal(B, w, -.16, 0)
    n = max(1, round((w.bounds[2] - w.bounds[0]) / .8))
    h.panes(w, "sash", n, 1 if n > 1 else 3, -.16, .06)
    f.box("iron", w.bounds[0] - .07, w.bounds[2] + .07, w.bounds[1] - .1, w.bounds[1], -.05, .08, (0, 4))
h.shop(*shop, .1, 3.2, B, G, 3, -.15, (X(325), X(372)), .5, G, transom=2.75, deep=.5)
f.box(G, *shop, 3.2, 3.75, 0, .06)
h.shop(*dark, .1, 3.0, B, "iron", 3, -.15, None, .7, "iron", goods=4)
f.box("iron", *dark, 3.0, 3.7, 0, .08)
for w in doors:
    f.reveal(B, w, -.25, 0)
f.relief("iron", doors[0], -.25, -.25, "none")
h.panes(doors[1], "iron", 3, [.2], -.25, .1)
for p0, p1 in ((3.78, 3.95), (6.9, 7.1), (10.05, 10.2)):
    for a, b in ((0, W),) if p0 < 10 else ((0, X(600)), (X(810), X(970))):
        if p0 < 5:
            a, b = X(487), X(857)
        if p0 > 10:
            a, b = a, b
        f.box(R, a, b, p0, p1, 0, .02)
f.box(R, 0, X(305), 0, T, 0, .1, (4, 0))
f.box("sash", X(276), X(283), .2, T - .3, .1, .2, (4, 0))
f.box("iron", X(735), X(750), 2.75, 3.05, 0, .15)
f.box("metal", X(311), X(347), 5.2, 5.6, 0, .03)
f.box("slate", 0, up0, T, T + .08, -.5, .06)
f.box("slate", up1, W, T, T + .08, -.5, .06)
f.box("slate", up0, up1, 13.4, 13.48, -.5, .06)
tower = h.band_of(-1, 3.5, h.fronts[1], up0, up1)
back = h.plan.difference(h.band_of(-1, 2.2)).difference(h.band_of(-1, 1.5, h.fronts[1]))
h.body(B, [(h.plan, H), (back, 12.3, "slate", H), (tower, 13.3)])
h.save()
