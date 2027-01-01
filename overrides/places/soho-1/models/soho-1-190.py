from block import *

B, C, K = "brick", "stone", "iron"
IN = "stucco:in"


class Wide(Block):
    def slab(self, d0, d1):
        """Like the one in common.py, which ends 19 m along the front."""
        f = self.f
        far = lambda q, d: f.a + f.along * q - f.out * (d - .12)
        return self.plan.intersection(s.Polygon([far(-9, d0), far(40, d0), far(40, d1), far(-9, d1)]))


h = Wide("190", BASE | {B: (0x8f7a58, 0, .9), C: (0xd3d2cc, 0, .8), IN: (0xd0a95c, 0, .8), "lamp": (0xfff3d0, 0, .4), "green": (0x3c5a34, 0, .8),
                        "sash:frost": (0x94a59c, .1, .35), "stone:joint": (0xa3a29d, 0, .9)}, [(0, 1000, 1000, 0)], 23.5)
f, W, H = h.f, h.W, h.H
BASE_TOP, head = 6.75, 6.35
h.body(B, head, inner=IN, floor="slate")
bays = [1.97 + k * (W - 3.94) / 6 for k in range(7)]
# Five floors of square windows with a white panel above two panes.
wins = []
for h0 in (7.5, 10.65, 13.8, 16.95, 20.1):
    for c in bays:
        w = s.box(c - .78, h0, c + .78, h0 + 2.2)
        wins.append(w)
        f.reveal("sash", w, -.16)
        f.relief("glass", s.box(c - .78, h0, c + .78, h0 + 1.65), -.16, -.16, "none")
        f.relief("sash", s.box(c - .78, h0 + 1.65, c + .78, h0 + 2.2), -.15, -.15, "none")
        f.relief("sash", s.box(c - .03, h0, c + .03, h0 + 1.65), -.14, -.14, "none")
h.face(B, BASE_TOP, H, wins)
h.parapet(B, H)
f.box(K, 0, W, H + .07, H + .2, -.25, -.1, (0, 4))
# The pale stone base: the tall glazed entrance on the left, then four bays.
big, tall = s.box(1.05, .1, 6.0, 6.1), s.box(6.45, .1, 8.35, 6.1)
up = [s.box(c - .98, 3.65, c + .98, 6.1) for c in bays[3:]]
low = [s.box(c - .98, .5, c + .98, 2.75) for k, c in enumerate(bays) if k in (3, 4, 6)]
door = s.box(bays[5] - .98, .06, bays[5] + .98, 2.75)
h.face(C, DEEP, BASE_TOP, [big, tall, door, *up, *low])
for w, xs in ((big, (3.9,)), (tall, (7.2,))):
    x0, y0, x1, y1 = w.bounds
    f.reveal(K, w, -.3)
    f.relief("clear", w, -.3, -.3, "none")
    f.relief(K, w.difference(w.buffer(-.1, join_style="mitre")), -.24, -.24, "none")
    for y in (2.6, 3.4):
        f.box(K, x0, x1, y, y + .09, -.3, -.22, (3, 4, 5))
    for x in xs:
        f.box(K, x - .05, x + .05, y0, y1 if w is big else 2.6, -.3, -.22, (0, 1, 4))
f.box(K, 8.02, 8.06, .9, 1.7, -.22, -.17, (4,))
for w in up:
    x0, y0, x1, y1 = w.bounds
    f.reveal(C, w, -.25)
    f.relief("glass", w, -.25, -.25, "none")
    f.relief("sash", s.box(x0, 4.5, x1, 4.56), -.22, -.22, "none")
    f.relief("sash", s.box((x0 + x1) / 2 - .04, y0, (x0 + x1) / 2 + .04, 4.5), -.22, -.22, "none")
for k, w in enumerate(low):
    x0, y0, x1, y1 = w.bounds
    f.reveal(C, w, -.25)
    f.relief("glass" if k == 0 else "sash:frost", w, -.25, -.25, "none")
    f.relief("sash", s.box(x0, 2.2, x1, 2.25), -.22, -.22, "none")
x0, y0, x1, y1 = door.bounds
f.reveal(K, door, -.25)
f.relief("sash:frost", door, -.25, -.25, "none")
f.relief(K, door.difference(door.buffer(-.07, join_style="mitre")), -.22, -.22, "none")
f.box(K, bays[5] - .06, bays[5] + .06, y0, y1, -.25, -.2, (0, 1, 4))
f.box("sash", bays[5] + .1, bays[5] + .14, .9, 2.0, -.2, -.15, (0, 4))
# Joints between the stone panels.
mids = [(a + b) / 2 for a, b in zip(bays[3:], bays[4:])]
for x in mids:
    line(f, "stone:joint", (x, .1), (x, BASE_TOP), .03, .006)
for a, b in [(8.5, up[0].bounds[0])] + [(p.bounds[2], q.bounds[0]) for p, q in zip(up, up[1:])] + [(up[3].bounds[2], W)]:
    line(f, "stone:joint", (a, 4.5), (b, 4.5), .03, .005)
for a, b in ((8.5, bays[5] - 1.1), (bays[5] + 1.1, W - .05)):
    f.box(K, a, b, 0, .12, .12, .26, (0, 4))
    f.railing(K, a, b, .12, 1.4, .2, .3)
# Inside the entrance: rows of lights, plants and a desk.
for d in (-.9, -1.8):
    for a, b in ((1.4, 3.4), (4.2, 5.7), (6.6, 8.1)):
        f.box("lamp", a, b, 6.2, 6.27, d - .04, d + .04, (1, 2, 3, 4, 5))
for c in (1.8, 2.9, 4.6):
    f.box("stone:joint", c - .16, c + .16, .04, .55, -.95, -.65, (0, 4))
    f.box(K, c - .02, c + .02, .55, 1.2, -.82, -.78, (0, 1, 4))
    f.bump("green", c, 1.4, .45, -.8, .2, 5)
f.box("sash", 3.6, 5.6, .04, 1.05, -2.2, -1.7, (0, 4))
h.save()
