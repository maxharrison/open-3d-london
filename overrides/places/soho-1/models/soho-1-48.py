from big_r1 import *

B, C, T, D = "brick", "stone", "sash:teal", "sash:dark"
h = Big("48", BASE | {B: (0x66453a, 0, .9), C: (0xaba497, 0, .9), T: (0x2b9a9c, 0, .7), D: (0x3a3530, .1, .5), "sash:blue": (0x1d4f8c, 0, .5), "sash:grey": (0x8d9190, .1, .5)}, 20.7)
f, W = h.f, h.W
h.solid([(h.plan, 20.4, B, "slate")])
h.prism("slate", h.plan.buffer(-2.5, join_style="mitre"), 20.3, 22.8)
a, b = [1.1, 2.9, 4.6], [6.0, 7.4, 8.9, 10.45, 12.1]
rows = [(4.9 + 3.15 * k, 7.0 + 3.15 * k) for k in range(5)]
wins = grid(a, rows, 1.15) + grid(b, rows, .85)
h.face(B, 4.5, 20.7, wins)
h.deep(wins, B, "sash", 1, 1, -.12, b=.07)
for w in wins:
    x0, y0, x1, y1 = w.bounds
    f.relief(D, s.box(x0 + .07, y0 + .07, x1 - .07, y0 + .5), -.06, -.06, "none")
    f.relief("sash", s.box(x0 + .03, y0 + .5, x1 - .03, y0 + .6), -.05, -.05, "none")
for k in range(1, 5):
    h.course(C, 4.35 + 3.15 * k, 4.7 + 3.15 * k, .06)
f.box(C, 0, W, 20.7, 20.85, -.5, .05, (0,))
h.strip("iron", 5.3, 5.38, 4.5, 20.5, .06)
# Ground floor: a concrete beam over stone piers, with painted boards between them.
door, hq = s.box(.15, 0, 1.3, 2.9), s.box(8.3, 0, 9.15, 2.55)
boards = [s.box(2.7, 0, 5.1, 2.75), s.box(5.7, 0, 6.4, 3.0), s.box(6.8, 0, 7.8, 3.0), s.box(9.7, 0, 12.7, 3.0)]
h.face(C, DEEP, 4.5, [door, hq] + boards)
for w in boards:
    f.reveal(C, w, -.2, 0)
    f.relief(T, w, -.2, -.2, "none")
f.relief("iron", s.box(3.88, 0, 3.91, 2.7), -.18, -.18, "none")
f.box(C, 0, W, 3.25, 4.45, 0, .25, (4,))
h.deep([door], C, D, 2, 1, -.36, b=.08)
f.box(C, .95, 1.0, .9, 1.4, -.33, -.26, (4,))
h.door(hq, C, "sash:grey", .55, -.2, False, "sash:grey")
f.relief("glass", s.box(8.45, .9, 9.0, 1.85), -.16, -.16, "none")
f.box("sash:blue", 8.15, 9.3, 2.62, 3.15, 0, .05, (4,))
h.sign("HQ", 8.4, 9.05, 2.7, 3.07, .05, "sash", .2)
for x0, x1 in ((7.85, 8.25), (9.2, 9.65)):
    f.relief("sash:grey", s.box(x0, 0, x1, 3.1), .02, .02, "none")
# The curved glass hood at the door.
pts = [(7.5, 3.65), (8.1, 3.6), (8.7, 3.75), (9.3, 3.95), (9.8, 3.95)]
for p, q in zip(pts, pts[1:]):
    line(f, "iron", p, q, .1, .265)
h.save()
