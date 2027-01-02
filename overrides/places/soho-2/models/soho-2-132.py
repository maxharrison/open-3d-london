from block import *

B, R, IN, G = "brick", "brick:red", "stucco:in", "sash:green"
D = "sash:dark"
h = Block("132", BASE | {B: (0x796148, 0, .9), R: (0x8c4a38, 0, .9), IN: (0xb89870, 0, .8), D: (0x17191c, 0, .5), G: (0x1c3b34, 0, .7),
                         "wood": (0xa06c38, 0, .7), "lamp": (0xffc060, 0, .4), "stucco": (0xd8d6ce, 0, .85)},
          [(187, 405, 742, 297)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(630)
h.body(B, head, inner=IN, floor="wood")
rows = ((325, 379), (411, 485), (530, 601))
wins = [h.rect(a, b, y0, y1) for y0, y1 in rows for a, b in ((208, 245), (274, 313), (343, 386))]
h.face(B, head, H, wins)
for k, w in enumerate(wins):
    h.win(w, B, 3, 2 if k < 3 else 4, -.12, D)
    if k >= 3:
        x0, _, x1, y1 = w.bounds
        f.box(R, x0 - .12, x1 + .12, y1, y1 + .3, 0, .012, (4,))
h.parapet(B, H, D)
door = s.box(.35, .06, 1.35, 2.7)
win = s.box(1.6, .65, W - .45, 2.7)
h.face(D, DEEP, head, [door, win], .03)
h.door(door, D, D, .4, -.2, True, D)
h.shopwin(win, D, 5, D, 2)
f.box("stucco", 0, .16, 0, head, .03, .08, (0, 4))
f.box("stucco", 0, W, head, head + .14, 0, .1, (4,))
# The green awning with its name on the slope.
top, low, out = head - .02, 2.65, 1.0
h.awning(G, .25, W - .2, top, low, out, .16)
def slope(word, x0, x1, h0, h1, thick):
    shape = letters.text(word, x0, x1, h0, h1, thick).simplify(.03)
    for p in s.get_parts(shape):
        for t in s.get_parts(s.constrained_delaunay_triangles(p)):
            q = [f.at(x, y, .02 + (out - .02) * (top - y) / (top - low) + .025) for x, y in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
            if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), f.normal) < 0:
                q = q[::-1]
            f.m.add("sash", [q])
slope("HONEST", .9, W - .85, low + .24, top - .05, .24)
slope("BURGERS", 1.9, W - 1.85, low + .02, low + .21, .13)
for k in (1.9, 3.5, 4.9):
    h.cafe(k, -.8, "wood")
h.counter(1.2, W - 1.0, "wood", D)
h.lights(1.2, W - .6, 2.4, -.7, 5)
h.chimneys(B, H)
h.save()
