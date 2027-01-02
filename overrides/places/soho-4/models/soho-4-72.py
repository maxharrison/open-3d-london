from util_h4 import *

L, M, T, Y_, R, K, P = "green", "green:mid", "green:dark", "green:yellow", "red", "iron:black", "stucco"
h = Block("72", BASE | {P: (0xc2beb2, 0, .9), T: (0x1f2f1a, 0, .95), M: (0x3c5526, 0, .95), L: (0x627a30, 0, .95), Y_: (0x8f8d34, 0, .95), R: (0x6e3626, 0, .95),
                        K: (0x131416, .1, .6), "in": (0x2a2c2a, 0, .9), "lamp": (0xffd890, 0, .4), "sash": (0xeeeeea, 0, .6),
                        "wood": (0x5a4632, 0, .7)}, [(60, 610, 900, 212)], 15.3)
h.keep = ("lamp", Y_, R)
fr = h.j["fronts"][1]
o = h.j["origin"]
a, b = ((q[0] - o[0], q[1] - o[1]) for q in (fr["left"], fr["right"]))
h.sides = [(Front(h.m, *inset(a, b, h.mid, IN), inside=h.mid), (60, 610, 900, 212))]
h.use(0)
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
h.body(P, .1, inner=T, floor="slate")
frames = [(118, 198, 265, 360), (257, 340, 265, 360), (362, 450, 265, 360), (470, 564, 265, 360),
          (118, 200, 405, 473), (256, 564, 405, 470), (118, 198, 517, 535), (256, 564, 501, 529), (105, 198, 596, 668), (270, 609, 596, 668)]
wins = [px(h, a, b, c, d) for a, b, c, d in frames]
door = s.box(X(91), .05, X(162), Y(735))
h.face(T, 0, H, wins + [door])
for w, (a, b, c, d) in zip(wins, frames):
    x0, y0, x1, y1 = w.bounds
    f.reveal("sash", w, -.25, 0)
    f.relief("sash", w.buffer(.1, join_style="mitre").difference(w), 0, .15)
    if y1 - y0 < .6:
        f.relief("sash", w, -.04, -.04, "none")
        continue
    glass = s.box(x0 + .08, y0 + .03, x1 - .08, y1 - (y1 - y0) * .35)
    f.relief("sash", w.difference(glass), -.25, -.25, "none")
    h.win(glass, "sash", max(2, round((x1 - x0) / .33)), 1, -.3, None, K)
# The planted wall: clumps in relief.
free = s.box(0, Y(690), W, H - .05).difference(s.union_all([w.buffer(.18, join_style="mitre") for w in wins]))
ledge = Y(540)
def patch(x0, x1, y0, y1):
    return px(h, x0, x1, y0, y1)
yellow = s.union_all([patch(258, 322, 214, 262), patch(362, 500, 468, 502), patch(295, 345, 550, 590), patch(75, 178, 550, 592)])
red = s.union_all([s.LineString([(X(p), Y(q)) for p, q in pts]).buffer(.2) for pts in
                   ([(470, 300), (455, 355), (395, 398)], [(180, 545), (232, 598), (268, 640)], [(100, 480), (160, 535)], [(315, 472), (285, 510)])])
rng = np.random.default_rng(72)
z, row = Y(690), 0
while z < H - .15:
    x = (row % 2) * .14
    while x < W - .05:
        cx, cz = x + rng.uniform(-.07, .07), z + rng.uniform(-.08, .08)
        p = s.Point(cx, cz)
        if free.contains(p):
            name = R if red.contains(p) else Y_ if yellow.contains(p) else (T, M, M, L)[rng.integers(4)]
            r = rng.uniform(.21, .31)
            d = rng.uniform(.04, .14)
            c = f.at(cx, cz + r * .2, d)
            ring_ = [f.at(max(0, min(W, cx + r * np.cos(q))), cz + r * 1.3 * np.sin(q), 0) for q in (0.3, 1.9, 3.5, 5.0)]
            tris = [[c, ring_[i], ring_[(i + 1) % 4]] for i in range(4)]
            tris = [t if np.dot(np.cross(t[1] - t[0], t[2] - t[0]), f.normal) > 0 else [t[0], t[2], t[1]] for t in tris]
            h.m.add(name, tris)
        x += .48
    z += .5
    row += 1
f.box(K, 0, W, ledge - .06, ledge + .02, 0, .15)
f.box(K, 0, W, H - .05, H + .15, -.4, .1)
for c, n in ((.5, 4), (W - .6, 5)):
    for k in range(n):
        f.beam(M, (c + k * .1, H), (c + k * .17 - .1, H + 1.0 + .25 * (k % 3)), .05, .05, -.2)
# Black entrance with its glazed door, and the black hoarding.
h.face(K, DEEP, Y(692), [door], .03)
h.win(door, K, 3, 5, -.3, None, K, False, "clear")
x0, y0, x1, y1 = door.bounds
f.box("lamp", x0 + .1, x1 - .1, .1, y1 - .2, -.41, -.4, (0, 1, 3, 4, 5))
h.sign("3 CARNABY", X(63), X(170), Y(728), Y(702), .04, "sash", .18)
f.box(K, X(172), W, 0, Y(662), .03, .15)
f.box(K, X(178), W, Y(662), Y(640), .03, .13)
h.save()
