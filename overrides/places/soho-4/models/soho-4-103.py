from block import *

G, D, L = "stucco:green", "stucco:dark", "stucco:light"
h = Block("103", BASE | {G: (0x33452a, 0, .95), D: (0x4c6630, 0, .95), L: (0x7b8a34, 0, .95), "stucco:red": (0x7a3a2a, 0, .95),
                         "sash": (0xe6e4dc, 0, .6), "iron": (0x17181b, .2, .6), "in": (0xd8d2c4, 0, .9)},
          [(40, 392, 900, 235)])
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = 3.6
h.body(G, head)
rows = [([(55, 132), (152, 228), (278, 355)], 298, 381, (2, 1)), ([(35, 228)], 425, 490, (9, 1)), ([(280, 355)], 432, 493, (2, 1)),
        ([(36, 228), (280, 355)], 530, 552, (1, 1)), ([(36, 246)], 603, 690, (6, 1)), ([(308, 395)], 607, 690, (2, 1))]
wins = []
for xs, a, b, g in rows:
    for x0, x1 in xs:
        w = s.box(max(X(x0), .08), Y(b), min(X(x1), W - .08), Y(a))
        wins.append((w, g))
h.face(G, head, H, [w for w, g in wins])
h.face("iron", DEEP, head, [])
for w, (c, r) in wins:
    x0, y0, x1, y1 = w.bounds
    h.win(w, "sash", c, r, -.2, None, "iron")
    ring = s.box(x0 - .1, y0 - .1, x1 + .1, y1 + .1).difference(w).intersection(s.box(0, head, W, H))
    f.relief("sash", ring, 0, .12)
# The hoarding in front of the lowest windows.
f.box("iron", 0, W, 0, Y(672), .0, .13, (4,))
for a, b in ((.1, 2.1), (2.6, 4.4), (4.6, 6.8)):
    f.box("iron", a, min(b, W - .05), Y(672), Y(637), .02, .14, (4,))
# Plates of other greens.
blobs = [(D, 60, 258, 62, 22), (L, 250, 262, 55, 16), (D, 300, 285, 70, 12), (L, 133, 300, 16, 55), (D, 232, 330, 40, 62), (D, 362, 320, 24, 90),
         (L, 245, 395, 30, 24), (D, 160, 405, 80, 16), (D, 300, 400, 60, 22), ("stucco:red", 100, 398, 30, 22), ("stucco:red", 136, 352, 13, 34),
         (L, 62, 492, 66, 33), (L, 140, 498, 45, 22), (D, 232, 470, 40, 55), (D, 358, 510, 22, 40), (D, 40, 560, 80, 30), (L, 300, 566, 60, 28),
         (D, 170, 580, 70, 18), (L, 355, 590, 30, 14), ("stucco:red", 368, 525, 16, 22), (D, 255, 640, 40, 20)]
open_ = s.union_all([w.buffer(.14, join_style="mitre") for w, g in wins])
for i, (m, x, y, a, b) in enumerate(blobs):
    cx, cy, rx, ry = X(x), Y(y), a * h.kx / 1.3, b * h.ky / 1.3
    p = s.Polygon([(cx + rx * np.cos(t) * (1 + .35 * ((k * 5 + i) % 3 - 1)), cy + ry * np.sin(t) * (1 + .3 * ((k * 7 + i) % 3 - 1)))
                   for k, t in enumerate(np.linspace(0, 2 * np.pi, 10)[:-1])])
    f.relief(m, p.difference(open_).intersection(s.box(.02, Y(672), W - .02, H)), 0, .03 + .012 * (i % 4))
f.box(G, 0, W, Y(548), Y(548) + .16, 0, .15, (4,))
f.box("iron", 0, W, H, H + .12, -.3, .08)
for k, (x, t) in enumerate(((185, 150), (200, 130), (212, 165), (228, 178))):
    f.beam(D, (X(190 + k * 6), H), (X(x), Y(t)), .03, .03, -.2)
h.save()
