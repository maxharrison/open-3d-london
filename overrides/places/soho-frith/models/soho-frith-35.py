from common_low2 import *

C, G, IN = "stucco", "stucco:green", "stucco:in"
h = House("35", BASE | {C: (0xe8e0d2, 0, .85), G: (0x2c4a38, 0, .7), "orange": (0xe2601f, 0, .7), IN: (0x9a7a55, 0, .8),
                        "wood": (0x4a3020, 0, .7), "red": (0xd03a3a, 0, .5)}, (122, 615, 800, 105, None))
f, X, Y, W = h.f, h.X, h.Y, h.W
H, head = Y(105), Y(552)
h.shell(C, head, H, inner=IN, floor="wood")
top = [h.rect(a, b, 182, 274) for a, b in ((190, 247), (348, 404), (507, 559))]
mid = [h.rect(a, b, 383, 507) for a, b in ((188, 245), (345, 400), (505, 557))]
h.face(C, head, H, top + mid)
for w in top + mid:
    h.win(w, C, 2, 3 if w.bounds[1] < 8 else 2, -.18, "stone", "iron", False)
    f.relief(C, w.buffer(.11, join_style="mitre").difference(w).intersection(s.box(0, w.bounds[1], W, 99)), 0, .035)
for w in mid:
    x0, _, x1, y1 = w.bounds
    f.cornice(C, x0 - .22, x1 + .22, y1 + .3, y1 + .6, .14)
f.cornice(C, 0, W, Y(150), Y(132), .12, ends=False)
h.parapet(C, H)
h.chimneys(C, H)
# Green shop front and the orange awning.
win = s.box(X(170), .45, X(470), Y(690))
door = s.box(X(535), .25, X(585), Y(640))
h.face(G, DEEP, head, [win, door])
h.win(win, G, 5, 1, -.18, None, G, False, "clear")
h.door(door, G, "wood", .35, -.25, True, G)
f.box(G, 0, W, Y(600), head, 0, .08)
f.cornice(G, 0, X(470), head - .06, head + .12, .14, ends=False)
h.awning("orange", X(122), X(515), Y(603), Y(676), 1.0, .3)
# The name on the slope of the awning.
p0, p1 = f.at(0, Y(603), .02), f.at(0, Y(676), 1.0)
word = letters.text("L'ESCARGOT", X(222), X(405), 0, .6, .17).simplify(.022)
for poly in s.get_parts(word):
    for t in s.get_parts(s.constrained_delaunay_triangles(poly)):
        q = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
        v = []
        for x, y in q:
            u = .18 + y / .6 * .52
            v.append(f.at(x, Y(676) + u * (Y(603) - Y(676)) + .015, 1.0 + u * (.02 - 1.0)))
        v = np.array(v)
        if np.cross(v[1] - v[0], v[2] - v[0])[1] < 0:
            v = v[::-1]
        f.m.add("iron", [v])
# Snail plaque, lamps, neon blade and the green canopy over the door.
f.relief("stone", s.Point(X(300), Y(515)).buffer(.6, quad_segs=3).intersection(s.box(0, Y(548), W, 99)), 0, .08)
f.bump("orange", X(305), Y(523), .22, .08, .06, 7)
f.bump("wood", X(285), Y(505), .17, .08, .05, 6)
for x in (217, 401):
    f.box("iron", X(x) - .03, X(x) + .03, Y(530), Y(505), .02, .1)
    f.lathe("iron", X(x), .01, [(.14, Y(550)), (.04, Y(522))], 6)
for a in (139, 160):
    f.box("iron", X(a), X(a) + .03, Y(478), Y(130), .06, .1)
for y0, y1, m in ((140, 240, "glass"), (245, 350, "sash"), (355, 465, "red")):
    f.box(m, X(145), X(158), Y(y1), Y(y0), .05, .14)
ring = s.Point(X(545), 0).buffer(X(615) - X(545), quad_segs=5)
g = s.Polygon([f.at(x, 0, y * .9)[[0, 2]] * [1, -1] for x, y in ring.intersection(s.box(0, 0, W, 9)).exterior.coords])
h.prism(G, g, Y(600), Y(532))
h.sign("Bienvenue", X(500), X(590), Y(575), Y(555), .93 * (X(615) - X(545)), "sash", .1)
f.box("iron", X(556), X(580), Y(635), Y(608), 0, .12)
f.box("stone", X(525), X(605), 0, .25, -.25, .1)
f.box("sash", X(460), X(515), Y(735), Y(703), .09, .13)
f.railing("iron", X(125), X(165), 0, 1.1, .11, .14)
f.railing("iron", X(455), X(515), 0, 1.1, .11, .14)
h.goods(.8, W - 2, (1.7,), ("sash", "red", "wood"), 4)
for c in (1.6, 4.0):
    h.table(c, -.6, "stone")
h.save()
