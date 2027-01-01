from meard_x1 import *

P = "sash:black"
h = Terrace("123", 1.45, {P: (0x1d1e21, 0, .5), "stucco:curtain": (0xc3ccd2, 0, .9)})
h.blind = (0,)
f, W = h.f, h.W
bays = (1.3, 2.9, 4.45)
TOP = 3.3
# The black shopfront: a window with small panes and a white curtain, and the door on the right.
win, door = s.box(.78, .95, 3.35, 2.75), s.box(3.85, .1, 4.8, 2.8)
h.face(P, DEEP, TOP, [win, door])
h.shopwin(win, P, 5, P, 3)
n = 12
for k in range(n):
    a, b = .8 + 2.53 * k / n, .8 + 2.53 * (k + 1) / n
    p = [f.at(a, .9, -.3 - .06 * (k % 2)), f.at(b, .9, -.3 - .06 * ((k + 1) % 2)), f.at(b, 2.8, -.3 - .06 * ((k + 1) % 2)), f.at(a, 2.8, -.3 - .06 * (k % 2))]
    t = np.array([[p[0], p[1], p[2]], [p[0], p[2], p[3]]])
    h.m.add("stucco:curtain", t[:, ::-1] if f.flip else t)
h.door(door, P, P, .45, -.18, frame=P)
for a in (4.02, 4.37):
    f.relief("glass", s.box(a, 1.5, a + .26, 2.15), -.14, -.14, "none")
f.box(P, .7, 3.45, .85, .95, -.05, .12, (4,))
for a, b in ((0, .6), (3.45, 3.75), (4.95, W)):
    f.box(P, a, b, 0, TOP - .4, 0, .06, (4,))
f.cornice(P, 0, W, TOP, TOP + .2, .2, ends=False)
f.railing("iron", .5, 3.6, 0, 1.0, .2)
h.pipe(3.68, TOP + .2)
h.finish(11.6, bays, [s.box(0, DEEP, W, TOP)], head=TOP + .05, low=TOP)
