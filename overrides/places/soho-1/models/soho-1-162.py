from lib8_h8 import *

h = start("162", {"stucco": (0xdfe3e6, 0, .85), "navy": (0x2f4258, 0, .6), "dark": (0x1b1e21, 0, .6), "lamp": (0xe8a44a, 0, .5)}, (106, 368, 850, 15), 14.8)
W = h.W
flat = h.wins([(155, 205), (258, 312)], 32, 100) + h.wins([(155, 205), (258, 312)], 172, 258)
arch = [h.f.opening((h.X(a) + h.X(b)) / 2, (h.X(b) - h.X(a)) / 2, h.Y(y1), h.Y(y0), True, 5) for y0, y1 in ((290, 440), (455, 603)) for a, b in ((155, 205), (258, 312))]
head = h.Y(610)
base(h, "stucco", head, flat + arch)
h.glaze(flat, "stucco", 1, 2, wood="navy")
h.glaze(arch, "stucco", 1, 3, wood="navy")
for w in arch:
    r = w.buffer(.17, quad_segs=3).difference(w.buffer(.07, quad_segs=3))
    h.f.relief("stucco", r.intersection(s.box(0, w.bounds[3] - .65, W, 99)), 0, .06)
for y in (330, 478):
    h.band("stucco", y, .09, .05)
h.f.cornice("stucco", 0, W, h.Y(140), h.Y(112), .25, ends=False)
for k in range(7):
    x = (k + .5) * W / 7
    h.f.relief("navy", s.Polygon([(x - .12, h.Y(160)), (x + .12, h.Y(160)), (x, h.Y(142))]), .03, .03, "none")
ground(h, "dark", head, [(188, 296, .8, 2.75, 3)], [(124, 174, 2.75, "dark", False), (305, 352, 2.75, "iron", True)], inside=False)
h.cafe(h.X(240), -1.1)
board(h, "sash", h.Y(668), h.Y(634), h.X(195), h.X(358))
h.sign("SWIFT", h.X(235), h.X(320), h.Y(663), h.Y(663) + .34, .09, "dark", .17)
h.f.box("sash", h.X(196), h.X(292), .15, .65, -.14, -.1, (4,))
for x in (262,):
    h.lamp(x, 615, "lamp")
finish(h, "stucco")
