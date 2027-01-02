from block import *


class Long(Block):
    def slab(self, d0, d1):
        f = self.sides[0][0]
        q = lambda t, d: f.a + f.along * t - f.out * (d - IN)
        return self.plan.intersection(s.Polygon([q(-60, d0), q(90, d0), q(90, d1), q(-60, d1)]))


def flat(name, x0, x1, y0, y1, d):
    h.f.relief(name, s.box(x0, y0, x1, y1), d, d, "none")


def pane(w, wall, cols=1, cuts=(), d=-.15, wood="sash", glass="glass", ring=.06, bar=.05, out=0):
    """A window with flat bars. cuts are the heights of the cross bars, from 0 to 1."""
    f, (x0, h0, x1, h1) = h.f, w.bounds
    if out is not None:
        f.reveal(wall, w, d, out)
    f.relief(glass, w, d, d, "none")
    z = d + .03
    if ring:
        f.relief(wood, w.difference(w.buffer(-ring, join_style="mitre")), z, z, "none")
    for k in range(1, cols):
        c = x0 + (x1 - x0) * k / cols
        f.relief(wood, s.box(c - bar / 2, h0, c + bar / 2, h1).intersection(w), z, z, "none")
    for q in cuts:
        c = h0 + (h1 - h0) * q
        f.relief(wood, s.box(x0, c - bar / 2, x1, c + bar / 2).intersection(w), z, z, "none")


def arch(x0, x1, h0, h1, rise, n=4):
    t = np.linspace(-1, 1, n + 1)
    return s.Polygon([(x0, h0)] + [((x0 + x1) / 2 + (x1 - x0) / 2 * q, h1 - rise * q * q) for q in t] + [(x1, h0)])


B, C, D, M = "brick", "stone", "sash:dark", "stucco"
h = Long("84", BASE | {B: (0xa04f33, 0, .9), C: (0xdcdcd6, 0, .7), D: (0x26292b, .1, .5), M: (0x8e9193, 0, .7), "in": (0x858c8a, 0, .9),
                       "wood": (0x8a7558, 0, .7)}, [(0, 1, 1, 0)] * 2, 16.2)
H, head = h.H, 3.1
h.j["roofs"] = [{"from_front": 0, "to": 60, "height": H}]
# The pavement behind is 0.67 m lower.
h.body(B, head)
h.prism(C, h.plan.difference(h.strips(2.5)), H - .35, 19.4, "slate")
h.prism(C, h.slab(6, 12).difference(h.strips(5)), 19.3, 21.6, "slate")
f, W = h.f, h.W
strips = [s.box(1.1 + k * 2.49, 4.0, 2.65 + k * 2.49, 12.0) for k in range(13)]
ribbon = s.box(1.4, 13.5, W - .02, 14.85)
h.face(B, 3.1, H, strips + [ribbon])
for k, w in enumerate(strips):
    x0, _, x1, _ = w.bounds
    f.reveal(C, w, -.12, .02)
    f.relief(C, w, -.12, -.12, "none")
    f.relief(C, w.buffer(.05, join_style="mitre").difference(w), .02, .02, "none")
    for y0, y1 in ((4.0, 6.05), (6.6, 9.0), (9.6, 12.0)):
        if k in (2, 3) and y0 == 4.0:
            flat(D, x0, x1, y0, y1, -.1)            # an open loggia
            continue
        for a, b in ((y0 + .1, y0 + .6), (y0 + .74, y1 - .08)):
            flat("glass", x0 + .09, x1 - .09, a, b, -.1)
f.reveal(C, ribbon, -.15, .02)
f.relief(C, ribbon, -.15, -.15, "none")
n = 15
for k in range(n):
    a = 1.45 + k * (35.6 - 1.45) / n
    flat("glass", a + .05, a + (35.6 - 1.45) / n - .05, 13.58, 14.78, -.13)
shop = s.box(9.5, .35, 32.8, 2.98)
dark = s.box(1.1, 0, 4.5, 2.95)
h.face(B, DEEP, 3.1, [shop, dark])
pane(shop, C, 10, (.27,), -.12, C, "clear", .07, .07)
f.reveal(C, dark, -.3, 0)
flat(D, 1.1, 4.5, 0, 2.95, -.3)
flat(M, 5.1, 9.2, 0, 2.95, .02)                     # what the hoarding hides
for x in (6.4, 7.8):
    flat(D, x, x + .04, 0, 2.95, .03)
for k in range(6):
    h.table(11.5 + k * 3.8, -1.2)
f.box(C, 0, W, H - .06, H + .06, -.45, .05)
for y in (H + .55, H + .95):
    f.box("iron", .3, W - .3, y, y + .04, -.5, -.46, (3, 4, 5))
for k in range(13):
    c = .4 + k * (W - .8) / 12
    f.box("iron", c - .02, c + .02, H, H + .98, -.5, -.46, (0, 1, 4))
# Lexington Street.
h.use(1)
f, W, g = h.f, h.W, -.67
ribs = [s.box(.9, a, W - .5, b) for a, b in ((3.75, 7.2), (8.1, 11.4), (12.5, 14.9))]
h.face(B, 2.65, H, ribs)
for w in ribs:
    x0, y0, x1, y1 = w.bounds
    f.reveal(C, w, -.15, .02)
    f.relief("glass", w, -.15, -.15, "none")
    rows = 5 if y1 - y0 > 3 else 3
    for k in range(rows + 1):
        y = y0 + k * (y1 - y0 - .06) / rows
        flat(M, x0, x1, y, y + .06, -.13)
    for k in range(13):
        c = x0 + .05 + k * (x1 - x0 - .1) / 12
        if k % 2:
            flat(C, c - .05, c + .05, y0, y1, -.12)
        else:
            f.box(C, c - .05, c + .05, y0, y1, -.15, .12, (0, 1, 4))
gar, door, glz = s.box(2.9, g, 6.35, 2.55), s.box(6.95, g, 7.95, 2.5), s.box(9.25, g + .55, W - .6, 2.55)
h.face(M, DEEP, 2.65, [gar, door, glz])
f.box(C, 0, W, 2.55, 2.67, 0, .06, (4,))
for w, rows in ((gar, 9), (door, 9)):
    x0, y0, x1, y1 = w.bounds
    f.reveal(C, w, -.25, 0)
    f.relief(M, w, -.25, -.25, "none")
    for k in range(rows):
        flat("slate", x0, x1, y0 + k * .34, y0 + .05 + k * .34, -.24)
flat("slate", 1.0, 2.05, g, 2.5, .01)
for k in range(8):
    flat(M, 1.0, 2.05, g + .15 + k * .37, g + .3 + k * .37, .02)
flat(C, 2.1, 2.85, g, 2.55, .02)
flat(C, 6.4, 6.9, g, 2.55, .02)
pane(glz, C, 9, (.27,), -.12, C, "clear", .07, .07)
for k in range(3):
    flat("slate", 9.25, W - .6, g + .08 + k * .16, g + .16 + k * .16, .01)
f.box(C, 0, W, H - .06, H + .06, -.45, .05)
h.save()
