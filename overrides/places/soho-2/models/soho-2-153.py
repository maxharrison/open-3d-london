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

P, Q, C, IN = "stucco", "stucco:top", "stone:cream", "stucco:in"
D, A = "sash:dark", "sash:awning"
h = Block("153", BASE | {P: (0xc9886a, 0, .85), Q: (0xd8b48a, 0, .85), C: (0xded2b4, 0, .8), IN: (0xb09068, 0, .8), D: (0x2a241f, 0, .5),
                         A: (0xa49c8a, 0, .8), "sash:red": (0x8c2c28, 0, .6), "wood": (0x6e4428, 0, .7), "lamp": (0xffb040, 0, .4)},
          [(0, 1404, 1720, 0)])
f, W, H = h.f, h.W, h.H
head = 3.2
h.body(P, head, inner=IN, floor="wood")
thin = [(.6, 1.45), (2.3, 3.15), (4.05, 4.9), (5.85, 6.7)]
right = [(9.15, 10.1), (11.6, 12.65)]
first = [s.box(a, 4.75, b, 6.5) for a, b in thin]
bay = s.box(9.1, 4.75, 12.9, 6.5)
mid = [s.box(a, y, b, y + 1.75) for y in (7.9, 10.8) for a, b in thin + right]
top = [s.box(a, 14.1, b, 15.55) for a, b in thin + right]
h.face(P, head, 13.5, [bay])
h.face(Q, 13.5, H, [])
def pane(w):
    x0, y0, x1, y1 = w.bounds
    f.relief("glass", w, .02, .02, "none")
    f.box("sash", (x0 + x1) / 2 - .03, (x0 + x1) / 2 + .03, y0, y1, .02, .03, (0, 1, 3, 4, 5))
for w in first + mid + top:
    x0, y0, x1, y1 = w.bounds
    f.relief(C, s.box(x0 - .14, y0 - .14, x1 + .14, y1 + .18), .01, .01, "none")
    pane(w)
for w in first + mid:
    x0, y0, x1, y1 = w.bounds
    f.box(C, x0 - .2, x1 + .2, y1 + .22, y1 + .34, 0, .1, (4,))
h.win(bay, P, 4, 2, -.14, None)
f.relief(C, bay.buffer(.16, join_style="mitre").difference(bay), .03, .03, "none")
f.gable(C, 9.6, 12.4, 6.85, .45, 0, .08)
for y, t, o in ((7.6, .16, .08), (10.55, .14, .07), (13.4, .26, .14), (13.0, .08, .05), (16.25, .18, .1), (H - .14, .28, .15)):
    f.box(C, 0, W, y - t / 2, y + t / 2, 0, o, (4,))
f.row(C, 0, W, 2.0, .18, H - .5, H - .28, 0, .1)
f.box(C, 0, W, H, H + .06, -.5, .05)
h.keep = ("stucco:top",)
# The two boards, the awnings and the restaurant.
f.box(C, 0, 9.1, 3.45, 4.3, 0, .1)
h.sign("GOVINDA'S", 2.5, 6.6, 3.6, 4.15, .11, "sash:red", .13)
f.box(C, 9.4, 13.7, 3.4, 4.35, 0, .1)
h.sign("RADHA KRISHNA", 9.65, 13.45, 3.93, 4.25, .11, D, .14)
h.sign("TEMPLE", 10.6, 12.5, 3.5, 3.83, .11, D, .14)
h.awning(A, .05, 9.3, 3.42, 2.9, 1.1, .2)
h.awning(A, 9.5, W - .05, 3.35, 3.0, 1.1, .26)
for x in (1.5, 3.7, 5.6, 7.6, 10.0):
    f.box("lamp", x - .08, x + .08, 4.35, 4.6, .02, .14)
for x0_, x1_ in ((2.4, 4.9), (9.4, 12.6)):
    f.box(D, x0_, x1_, 4.5, 4.75, .02, .13, (4,))
shops = [s.box(.4, .1, 3.0, 2.85), s.box(3.4, .1, 8.9, 2.85), s.box(9.6, .1, 11.0, 2.85), s.box(11.6, .1, 13.6, 2.85)]
h.face(D, DEEP, head, shops, .02)
h.shopwin(shops[0], D, 3, D)
h.door(shops[2], D, D, .4, -.25, True, D)
h.shopwin(shops[1], D, 4, D)
h.door(shops[3], D, D, .4, -.25, True, D)
for x in (1.6, 5.0, 7.2):
    h.cafe(x, -.8)
h.counter(3.8, 8.4, "stone", "wood")
h.lights(.8, 13.2, 2.6, -.8, 6)
h.chimneys(P, H)
h.save()
