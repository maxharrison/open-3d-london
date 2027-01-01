from big_r1 import *

P, S, D = "stucco", "stone", "sash:dark"
h = Big("49", BASE | {P: (0xd9cfb4, 0, .85), S: (0xbdb39c, 0, .85), D: (0x2b2a28, .2, .5), "brick": (0x8c8474, 0, .9), "sash": (0xc9c4b4, 0, .6), "in": (0xcdb88e, 0, .8)}, 28.0)
f, W = h.f, h.W
h.solid([(h.plan, 27.6, "brick", "slate")])
cols = [2.5, 5.35, 8.2, 11.05, 13.9, 16.75]
rows = [(9.5, 10.7), (12.5, 14.5), (15.9, 17.9), (19.3, 21.3)]
wins = grid(cols, rows[1:], 1.4)
attic = grid(cols, [(22.7, 24.2)], 1.4)
ways = [s.box(c - 1.35, 0, c + 1.35, 7.9) for c in (3.93, 9.63, 15.33)]
h.face(S, DEEP, 9.4, ways)
h.face(P, 9.4, 28, wins + attic)
h.deep(wins, P, "sash", 2, 2, -.28, S)
h.deep(attic, P, D, 2, 1, -.28)
for g in grid(cols, rows[:1], 1.4):
    h.pane(g, D, 2, 1, .02)
for c in cols:
    for _, y in rows:
        f.box(S, c - .17, c + .17, y + .02, y + .62, 0, .16, (4,))
        f.relief(S, s.box(c - .75, y + .32, c + .75, y + .42), .04, .04, "none")
# The attic piers under the deep cornice.
for a, b in zip([0] + [c + .75 for c in cols], [c - .75 for c in cols] + [W]):
    h.strip(S, a + .1, b - .1, 22.5, 24.6, .1)
    f.box(S, a + .05, b - .05, 24.3, 24.9, 0, .25, (4,))
h.course(S, 21.95, 22.4, .2)
f.cornice(S, 0, W, 24.9, 26.6, 1.3)
f.row(S, 0, W, 1.5, .45, 25.45, 25.85, .2, 1.05)
f.box(S, 0, W, 28, 28.15, -.5, .08, (0,))
# The two-storey porch: half columns between three dark bronze screens.
for w in ways:
    x0, _, x1, y1 = w.bounds
    f.reveal(S, w, -.36, 0)
    f.relief(D, w, -.36, -.36, "none")
    t = (x1 - x0 - .2) / 4
    for k in range(4):
        a = x0 + .13 + k * t
        for y0, yb in ((6.1, 7.7), (2.9, 4.3)):
            f.relief("glass", s.box(a, y0, a + t - .06, yb), -.33, -.33, "none")
        f.relief(D, s.box(a, 4.6, a + t - .1, 5.8), -.32, -.32, "none")
        if k in (0, 3):
            f.relief("glass", s.box(a, .5, a + t - .06, 2.75), -.33, -.33, "none")
    c = (x0 + x1) / 2
    f.box(D, c - .75, c + .75, 2.55, 2.85, -.36, -.2, (4,))
    for a in (c - .68, c + .04):
        f.relief("glass", s.box(a + .08, .35, a + .56, 2.4), -.32, -.32, "none")
        f.box(S, a + (.5 if a < c else .08), a + (.54 if a < c else .12), .9, 1.4, -.33, -.27, (4,))
    f.box(S, c - .8, c + .8, -.1, .06, -.36, .2, (0, 4))
for c in (1.75, 6.05, 7.4, 11.9, 13.2, 17.45):
    f.box(S, c - .5, c + .5, 0, .35, -.15, .27, (0, 4))
    f.lathe(S, c, -.16, [(.42, .35), (.42, 2.5), (.35, 7.3), (.42, 7.45), (.42, 7.55)], 8, half=True)
    f.box(S, c - .46, c + .46, 7.55, 7.85, -.15, .27, (4,))
for a, b in ((0, 1.05), (18.2, W)):
    for k in range(5):
        f.box(S, a, b, .1 + k * 1.55, 1.55 + k * 1.55, 0, .1, (4,))
h.course(S, 7.9, 8.1, .2)
f.cornice(S, 0, W, 8.75, 9.5, .95)
f.row(S, 0, W, 1.3, .4, 8.5, 8.8, 0, .6)
for a, b in ((6.75, 6.85), (12.55, 12.65)):
    h.rails("iron", a - .3, b + .2, 0, 1.0, .25, .2)
h.save()
