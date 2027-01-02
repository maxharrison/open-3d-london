from mod_r3 import *

P, R, D, C = "stone", "brick:red", "brick", "stucco"
h = Mod("114", LAMP | {P: (0xcfccc6, 0, .85), R: (0x7e4a3d, 0, .9), D: (0x5e352c, 0, .9), C: (0xc9bba6, 0, .8), "iron": (0x1f2023, .3, .5), "grey": (0x8b9297, .2, .5),
                       "gold": (0xb08a48, .3, .5), "red": (0xa03a6a, 0, .6)}, "ab")
h.table = h.lamps = False
h.keep = ("gold", "grey", R, D)
f = h.use("a")
W, H, N = h.W, 21.0, 24.2
X = lambda p: (p - 4.8) * W / 59.8
rows = ((7.4, 10.3), (11.7, 14.7), (16.1, 19.1))


def part(name, a, b, pairs, low, top=H, rows=rows):
    """One of the fronts of the row: its windows in dark frames, and its openings below."""
    a, b = X(a), X(b)
    w = h.column([(X(p), X(q)) for p, q in pairs], rows, name, -.22, .1)
    h.wall(name, max(a, 0), min(b, W), DEEP, top, w + low, ends=a in (X(7.6), X(60.2)))


def lattice(a, b, h0, h1, name, d, step):
    """Crossing bars."""
    w = s.box(a, h0, b, h1)
    t = h1 - h0
    for k in range(int((b - a + t) / step) + 1):
        x = a - t + k * step
        for u, v in (((x, h0), (x + t, h1)), ((x, h1), (x + t, h0))):
            l = s.LineString([u, v]).intersection(s.box(a, h0, b, h1))
            if l.length > .2:
                f.relief(name, l.buffer(.03, cap_style="flat"), d, d, "none")


def shop(a, b, head=4.2, **k):
    return h.shop("a", X(a), X(b), head, "iron", "iron", goods=("red", "sash", "gold"), inner=k.pop("inner", "in"), **k)


# The white part, with a glazed corner.
w1, w2, w3 = shop(9.4, 13.1, 5.4, cols=2, count=3), shop(13.5, 18.0, 5.4, cols=3, count=3, door=(X(15.7), X(16.4))), shop(22.7, 25.0, 5.4, cols=2, count=2)
e1 = s.box(X(18.7), 0, X(22.0), 5.6)
part(P, 7.6, 25.2, ((9, 11.9), (14.4, 17.9), (20.3, 21.4), (22.7, 25.1)), [w1, w2, w3, e1])
h.dark(e1, "iron")
for k in range(4):
    x = X(18.9) + k * .95
    line(f, "grey", (x, 3.6), (x + .8, 5.3), .05, -.34), line(f, "grey", (x + .8, 3.6), (x, 5.3), .05, -.34)
h.quad("grey", X(18.9), X(21.8), .1, 3.3, -.33)
f.relief("iron", s.box(X(9), 0, X(25.2), 6.5).difference(s.union_all([w1, w2, w3, e1])), .04, .04, "none")
h.wall(P, 0, X(7.6), DEEP, H)
f.relief("grey", s.Polygon([(X(5.1), H - .3), (X(7.5), H - .3), (X(7.5), 11.8), (X(6.7), 11.8)]), .02, .02, "none")
for y0, y1, a in ((12.3, 16.0, 6.75), (16.5, 20.3, 6.0)):
    f.relief("glass", s.Polygon([(X(a) - (y1 - y0) * .2, y1), (X(7.4), y1), (X(7.4), y0), (X(a), y0)]), .04, .04, "none")
# A grey joint, then the red and brown parts.
v1 = shop(25.3, 27.2, 6.0, cols=1, count=2, trans=2.2)
part("grey", 25.2, 27.5, ((25.3, 27.2),), [v1])
v2, v3 = shop(28.3, 30.2, 3.6, cols=2, count=2), shop(30.7, 32.9, 3.6, cols=2, count=2, door=(X(31.3), X(32.3)))
part(D, 27.5, 33.5, ((28.6, 29.7), (30.3, 33)), [v2, v3])
v4, v5 = shop(34.9, 39.3, 3.4, cols=3, count=4), None
part(R, 33.5, 40.2, ((34.8, 35.6), (36.6, 37.6), (38.8, 39.9)), [v4])
for k in range(13):
    f.box(R, X(33.6), X(40.1), 10.5 + k * .8, 10.58 + k * .8, 0, .05, (0, 3, 5)) if 10.35 < 10.5 + k * .8 < 11.6 or 14.8 < 10.5 + k * .8 < 16 or k > 10 else None
gate = s.box(X(40.5), 0, X(49.5), 5.9)
part(D, 40.2, 49.9, ((40.5, 41.0), (41.6, 42.5), (43.7, 45.2), (46.5, 48.9)), [gate])
v6 = shop(50.7, 54.8, 4.0, cols=3, count=3, door=(X(52.8), X(53.5)))
part(R, 49.9, 55.6, ((51.8, 54.3),), [v6])
v7 = shop(55.8, 60.1, 3.4, cols=3, count=3)
part(D, 55.6, 60.2, ((55.7, 56.2), (57.1, 57.9), (58.6, 59.5)), [v7], rows=rows[:2], top=15.4)
up = s.box(X(56), 16.1, X(59.7), 19.6)
h.wall("grey", X(55.6), X(60.2), 15.4, H, [up])
h.pane(up, "grey", 2, 1, sash="iron", sill=None, d=-.22)
v8 = shop(60.5, 64.3, 3.2, cols=3, count=2, door=(X(61.9), X(63.9)))
part(R, 60.2, 64.7, ((61.5, 63.9),), [v8])
for a, b, y, v in ((28.2, 33.0, 3.6, (v2, v3)), (34.5, 40.0, 3.4, (v4,)), (50.5, 55.2, 4.0, (v6,)), (55.7, 60.2, 3.4, (v7,)), (60.5, 64.5, 3.2, (v8,))):
    f.relief("iron", s.box(X(a), 0, X(b), 6.0).difference(s.union_all(v)), .03, .03, "none")
    lattice(X(a) + .1, X(b) - .1, y + .2, 5.8, "grey", .05, 1.6)
# The gate of golden lattice.
h.dark(gate, D, d=-.36)
h.quad("lamp", X(41), X(49), 4.1, 4.25, -.34), h.quad("lamp", X(41), X(49), 4.9, 5.05, -.34)
lattice(X(40.6), X(49.4), 2.9, 5.4, "gold", -.3, 1.7)
lattice(X(40.6), X(49.4), .1, 2.8, "grey", -.3, 2.0)
for k in range(5):
    x = X(40.6) + k * (X(49.4) - X(40.6)) / 4
    h.quad("gold", x - .05, x + .05, .05, 5.5, -.27)
f.box("grey", X(40.3), X(49.8), 5.9, 6.25, 0, .1)

# Glasshouse Street: pale stone with piers, figures and balconies.
f = h.use("b")
W2, HB = h.W, 18.0
Y = lambda p: (p - .6) * W2 / 17.9
office = h.shop("b", Y(1.0), Y(6.0), 4.8, C, "iron", 2, riser=1.0, count=3, goods=("sash", "gold"), inner="grey")
b1 = h.shop("b", Y(8.05), Y(9.6), 3.95, C, "iron", 1, door=(Y(8.1), Y(9.5)), count=2, goods=("gold", "sash"), inner="iron")
b2 = h.shop("b", Y(10.65), Y(13.8), 3.95, C, "iron", 3, riser=.9, count=3, goods=("gold", "sash"), inner="iron")
b3 = h.shop("b", Y(14.95), Y(17.1), 3.95, C, "iron", 2, door=(Y(15.0), Y(16.2)), count=2, goods=("gold", "sash"), inner="iron")
low = h.wins([(Y(a), Y(b)) for a, b in ((1.2, 2.3), (3.0, 4.1), (4.7, 5.8), (8.1, 9.55), (10.6, 13.7), (15.1, 16.3))], ((6.0, 8.6),))
top = h.wins([(Y(a), Y(b)) for a, b in ((1.2, 2.3), (3.0, 4.1), (4.7, 5.8), (8.1, 9.3), (10.7, 11.1), (11.5, 12.6), (13.1, 13.5), (15, 16.1))], ((10.9, 12.9),))
h.wall(C, 0, W2, DEEP, HB, low + top + [office, b1, b2, b3])
for w in low:
    if w.bounds[2] - w.bounds[0] > 2:
        h.cheeks(C, w, -.2)
        a, y0, b, y1 = w.bounds
        h.quad("sash", a, b, y0, y1, -.2)
        m = (a + b) / 2
        arc = f.opening(m, .72, y0 + .08, y1 - .15, True, 6)
        f.relief("glass", arc, -.17, -.17, "none")
        for p, q in ((a + .07, m - .85), (m + .85, b - .07)):
            h.quad("glass", p, q, y0 + .08, y0 + 1.5, -.17), h.quad("glass", p, q, y0 + 1.6, y1 - .08, -.17)
        f.gable("sash", m - .95, m + .95, y1 - .05, .4, 0, .08)
    else:
        h.pane(w, C, 2, 2, split=.62, sill=None)
for w in top:
    h.pane(w, C, 2 if w.bounds[2] - w.bounds[0] > .6 else 1, 1, sill=None)
f.box(C, 0, Y(7), 5.75, 5.95, 0, .12), f.box(C, Y(7), W2, 5.0, 5.2, 0, .14)
f.box(C, 0, Y(7), 10.0, 10.3, 0, .25)
for a, b in ((6.9, 7.95), (17.15, 18.4)):
    f.box(C, Y(a), min(Y(b), W2), .85, 9.8, 0, .13, (0, 1, 4))
    for k in range(6):
        h.quad("grey", Y(a), min(Y(b), W2), 1.6 + k * 1.25, 1.67 + k * 1.25, .14)
    f.box("grey", Y(a), min(Y(b), W2), 0, .85, 0, .14)
for c in (10.15, 14.6):
    x = Y(c)
    f.box(C, x - .33, x + .33, 5.2, 10, 0, .12, (0, 1, 4))
    # A figure that carries the board: a tapering post, a cloth, a chest and a head.
    f.m.hexa(C, [f.at(x - .16, .9, .13), f.at(x + .16, .9, .13), f.at(x + .16, .9, 0), f.at(x - .16, .9, 0),
                 f.at(x - .28, 2.3, .13), f.at(x + .28, 2.3, .13), f.at(x + .28, 2.3, 0), f.at(x - .28, 2.3, 0)], (0, 4))
    h.quad("grey", x - .3, x + .3, 2.2, 2.6, .135)
    f.bump(C, x, 3.0, .38, .03, .12, 6), f.bump(C, x, 3.6, .2, .03, .12, 6)
    f.box(C, x - .33, x + .33, 3.85, 4.05, 0, .14)
# Brackets and balconies.
for c in (7.4, 10.2, 14.7, 17.8):
    x = Y(c)
    f.m.hexa(C, [f.at(x - .28, 8.3, .15), f.at(x + .28, 8.3, .15), f.at(x + .28, 8.3, 0), f.at(x - .28, 8.3, 0),
                 f.at(x - .36, 9.9, .95), f.at(x + .36, 9.9, .95), f.at(x + .36, 9.9, 0), f.at(x - .36, 9.9, 0)], (1, 4))
f.box(C, Y(6.9), W2, 9.9, 10.15, 0, 1.0)
h.balusters(C, Y(6.9), W2, 10.15, 10.9, .88, .75)
for a, b in ((7.7, 9.6), (15.4, 17.4)):
    x, r = (Y(a) + Y(b)) / 2, (Y(b) - Y(a)) / 2
    t = np.linspace(0, np.pi, 6)
    for (p, d), (q, e) in zip(*(lambda v: (v, v[1:]))([(x - r * np.cos(u), .95 + .45 * np.sin(u)) for u in t])):
        f.m.add(C, [[f.at(p, 9.9, d), f.at(q, 9.9, e), f.at(q, 10.9, e)], [f.at(p, 9.9, d), f.at(q, 10.9, e), f.at(p, 10.9, d)]])
        f.m.add(C, [[f.at(x, 9.9, .9), f.at(q, 9.9, e), f.at(p, 9.9, d)], [f.at(x, 10.9, .9), f.at(p, 10.9, d), f.at(q, 10.9, e)]])
x = Y(12.4)
f.box("iron", x - 1.15, x + 1.15, 4.1, 4.85, 0, .14)
h.sign("BLACK TAP", x - 1.0, x + 1.0, 4.35, 4.65, .145, "sash", .18)
z = h.zone
h.finish([(z("a", X(25.2), X(60), 4, 11), N, "grey", "slate"), (z("b", -3, 25, -1, 12), HB, C, "slate"), (z("a", -9, X(25.2), -1, 60), H, P, "slate"), (None, H - .1, D, "slate")])
