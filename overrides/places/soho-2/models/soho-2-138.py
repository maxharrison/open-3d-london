from block import *

# Small trim shows only its front and top, to keep within the triangles.
_trim = Front.box
def trim(f, name, s0, s1, h0, h1, d0, d1, skip=()):
    if d0 >= -.2 and d1 - d0 <= .12 and s1 - s0 < 3 and h1 - h0 < .5:
        skip = (0, 3, 4, 5) if s1 - s0 > .12 else (0, 1, 3, 4, 5)
    _trim(f, name, s0, s1, h0, h1, d0, d1, skip)
Front.box = trim
# An opening shows its top and sides, not its sill.
def reveal(f, name, shape, d0, d1=0):
    x0, y0, x1, y1 = shape.bounds
    for p, q in (((x0, y0), (x0, y1)), ((x0, y1), (x1, y1)), ((x1, y1), (x1, y0))):
        a, b, c, e = f.at(*p, d0), f.at(*q, d0), f.at(*q, d1), f.at(*p, d1)
        n = np.cross(b - a, c - a)
        inward = f.at((x0 + x1) / 2, (y0 + y1) / 2, (d0 + d1) / 2) - (a + c) / 2
        t = [[a, b, c], [a, c, e]]
        f.m.add(name, t if np.dot(n, inward) > 0 else [u[::-1] for u in t])
Front.reveal = reveal

B, R, IN = "brick", "brick:red", "stucco:in"
D = "sash:dark"
h = Block("138", BASE | {B: (0x8a7048, 0, .9), R: (0x8e5240, 0, .9), IN: (0xcfc2a4, 0, .8), D: (0x24262a, .2, .5),
                         "stone:grey": (0x5b5a5c, 0, .8), "wood": (0x6e4428, 0, .7), "lamp": (0xffd890, 0, .4)},
          [(150, 885, 895, -10)])
G = "stone:grey"
f, X, Y, W, H = h.f, h.X, h.Y, h.W, h.H
head = Y(675)
h.body(B, head, inner=IN)
L, Rt = ((190, 238), (299, 350), (410, 464)), ((566, 625), (688, 745), (810, 866))
rows = ((30, 140), (182, 298), (345, 473), (512, 664), (708, 838))
px = [(a, b, y0, y1) for k, (y0, y1) in enumerate(rows) for a, b in (L if k < 3 else L + Rt if False else L)]
px = [(a, b, y0, y1) for y0, y1 in rows for a, b in L]
px += [(a, b, y0, y1) for y0, y1 in rows[:3] for a, b in Rt]
px += [(a, b, y0, y1) for y0, y1 in rows[3:] for a, b in Rt[1:]] + [(582, 638, 470, 638)]
wins = [h.rect(*p) for p in px]
door = s.box(X(556), .6, X(624), Y(690))
h.face(B, DEEP, H, wins[:0] + [door])
for w, p in zip(wins, px):
    x0, y0, x1, y1 = w.bounds
    f.relief(D, w.buffer(.07, join_style="mitre"), .008, .008, "none")
    f.relief("glass", w, .016, .016, "none")
    f.box(D, (x0 + x1) / 2 - .025, (x0 + x1) / 2 + .025, y0, y1, .02, .024, (0, 1, 3, 4, 5))
    f.box(R, x0 - .08, x1 + .08, y1, y1 + .22, 0, .01, (1, 3, 4, 5))
    # The iron guard in the lower half.
    top = y0 + (y1 - y0) * .5
    f.box(D, x0, x1, top, top + .05, -.03, .02, (0, 1, 3, 4, 5))
    for k in range(3):
        c = x0 + (k + .5) * (x1 - x0) / 3
        f.box(D, c - .014, c + .014, y0, top, -.005, .005, (0, 1, 3, 4, 5))
h.band(G, 318, .22, .06)
h.parapet(B, H, G)
f.box(D, X(512), X(512) + .12, Y(640), H, 0, .12, (0, 4))
# Entrance: canopy, door and steps.
h.door(door, B, D, .4, -.25, True, D)
f.box(D, X(515), X(720), Y(692), Y(640), 0, .75)
f.box("stone", X(550), X(635), 0, .6, -.25, .1, (0,))
f.box("sash", X(632), X(680), Y(743), Y(727), 0, .03)
h.sign("12-13", X(636), X(676), Y(740), Y(722) + .06, .035, D, .18)
for a, b in ((150, 535), (712, 885)):
    f.railing(D, X(a), X(b), 0, 1.3, .12, .3)
h.lights(X(550), X(640), 2.8, -1.0, 2)
h.chimneys(B, H)
h.save()
