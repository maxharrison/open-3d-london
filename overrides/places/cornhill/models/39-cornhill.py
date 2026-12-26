"""39 Cornhill, a painted stucco bank of the 19th century. Footprint from OSM way/166437375.
Proportions measured on the 2011 photo by Stephen Richards, straightened to the 13.4 m front.
Heights from LiDAR: the cornice at 13.6 m, the roof at 20 m behind it and 23 m at the back."""

from pathlib import Path

import shapely as s
from kit import Front, Model, inset

DEEP = -2
m = Model({"stucco": (0xe9dfca, 0, .8), "stucco:red": (0xab626b, 0, .8), "stone:brown": (0x94837d, 0, .75), "slate": (0x59606a, .1, .7),
           "sash": (0xd9d6cc, 0, .6), "wood": (0x5a3826, 0, .55), "glass": (0x5f7680, .7, .08), "iron": (0x24272a, .4, .5)})
foot = [(6.25, -.86), (5.93, -6.07), (9.57, -5.91), (9.77, -21.97), (8.1, -35.2), (.85, -33.25), (1.24, -31.72), (3.45, -21.77),
        (-3.89, -20.86), (-2.98, -11.8), (-5.25, -11.66), (-4.55, -1.44), (-6.68, -1.5), (-6.71, 3.15), (-6.46, 6.58), (-4.36, 6.77), (6.85, 7.75)]
f = Front(m, *inset(foot[-1], foot[-3], (0, 0), .45), inside=(0, 0), unit=.7216)
W = f.width

# The body behind the front: walls to the cornice, then a slate slope up to the roof.
back = lambda d: s.Polygon(foot).intersection(s.Polygon([f.a + f.along * -5 - f.out * d, f.b + f.along * 5 - f.out * d,
                                                         f.b + f.along * 5 - f.out * 60, f.a + f.along * -5 - f.out * 60]))
m.prism("stucco", back(.6).exterior.coords[:-1], DEEP, 13.8, "slate")
m.prism("stucco", back(3.4).exterior.coords[:-1], 13.8, 20.3, "slate")
m.prism("stucco", back(8).exterior.coords[:-1], 20.3, 23.5, "slate")
f.sweep("slate", [(-.55, 19), (-3.4, 28.1)], 0, W)

bays, arches = (2.2, 5.85, 9.4, 12.8, 16.2), (0, 2, 4)
piers = ((0, .95), (3.45, 4.45), (7.1, 8.05), (10.7, 11.6), (14, 14.95), (17.5, W))
granite = "stone:brown"

# Ground floor: arches between granite piers.
hall = [f.opening(c, 1.02, 1.9, 6.7, True, 14) for c in bays[:4]] + [f.opening(bays[4], 1.02, 4.75, 6.7, True, 14), s.box(bays[4] - 1.05, 0, bays[4] + 1.05, 3.9)]
f.relief("stucco:red", s.box(0, 1.9, W, 8.7).difference(s.union_all(hall)), 0, 0, "none")
f.relief(granite, s.box(0, DEEP / f.unit, W, 1.9).difference(hall[5]), -.45, -.2, "none")
for shape in hall:  # Cream reveals.
    f.reveal("stucco", shape, -.42)
for c, shape in zip(bays, hall):
    f.window(shape, -.38, 3, 5, .035, .08, wood="iron")
    ring = f.opening(c, 1.42, 1.9, 7.1, True, 14).difference(f.opening(c, 1.02, 0, 6.7, True, 14))
    f.relief("stucco", ring, 0, .12)
    inner = f.opening(c, 1.22, 1.9, 6.9, True, 14).difference(f.opening(c, 1.02, 0, 6.7, True, 14))
    f.relief("stucco", inner, .12, .19)
    for q in (-1, 1):  # Imposts where the arch springs.
        f.box("stucco", c + q * 1.22 - .26, c + q * 1.22 + .26, 5.5, 5.75, 0, .24)
    f.relief("stucco", s.Polygon([(c - .14, 6.6), (c + .14, 6.6), (c + .22, 7.2), (c - .22, 7.2)]), .1, .3)
door = hall[5]
f.relief("wood", s.box(bays[4] - 1.05, 0, bays[4] + 1.05, 3.2), -.4, -.36, "none")
f.relief("glass", s.box(bays[4] - 1.05, 3.2, bays[4] + 1.05, 3.9), -.4, -.38, "none")
for q in (-1, 1):  # Panelled double door.
    for h0, h1 in ((.25, 1.2), (1.4, 2.0), (2.2, 3.0)):
        f.relief("wood", s.box(bays[4] + q * .53 - .36, h0, bays[4] + q * .53 + .36, h1), -.36, -.31)
f.box("iron", bays[4] - .02, bays[4] + .02, 0, 3.2, -.36, -.33)
f.surround("stucco", door, .3, 0, .1, sill=False)
f.box("stucco", bays[4] - 1.35, bays[4] + 1.35, 4.2, 4.6, 0, .22)
f.box("stucco", bays[4] - 1.2, bays[4] + 1.2, 3.9, 4.75, 0, .1)
for c in bays[:4]:
    f.box("stucco", c - 1.45, c + 1.45, 1.75, 1.95, 0, .2)
    f.railing("iron", c - 1.4, c + 1.4, 0, 1.75, .25)
for a, b in piers:
    f.box(granite, a - .1, b + .1, DEEP / f.unit, 1.9, 0, .42)
    f.box("stucco", a - .14, b + .14, 1.9, 2.05, 0, .46)
    f.pilaster(granite, a, b, 2.05, 7.05, .32, cap="stucco", order="ionic", head=.5)

# Entablature with triglyphs, and pediments over the end bays.
f.box("stucco", 0, W, 7.05, 7.3, 0, .36)
f.box("stucco", 0, W, 7.3, 8.05, 0, .3)
f.row("stucco", 3.6, 14.2, 1.0, .34, 7.35, 7.95, .3, .37)
for k in range(11):
    f.bump("stucco", 4.1 + k * .98, 7.65, .1, .3, .05)
f.row("stucco", 0, W, .3, .16, 8.05, 8.2, .3, .42)
f.cornice("stucco", -.1, W + .1, 8.2, 8.65, .62, .1)
for a, b in ((-.1, 4.5), (13.95, W + .1)):
    f.box("stucco", a, b, 7.05, 8.2, .3, .48)
    f.garland("stucco", a + .8, b - .8, 7.75, .18, .48, .08, 9)
    f.pediment("stucco", a - .1, b + .1, 8.65, 1.15, .05, .72, inner="stucco:red")


def upper(floor, h0, h1, sill, top, half, order, head):
    """The red wall of one upper floor, with its windows and pilasters."""
    shapes = [s.box(c - half, sill, c + half, top) for c in bays]
    f.relief("stucco:red", s.box(0, h0, W, h1).difference(s.union_all(shapes)), 0, 0, "none")
    for shape in shapes:
        f.reveal("stucco", shape, -.3)
    for shape in shapes:
        f.window(shape, -.24, 3 if floor == 1 else 2, 4 if floor == 1 else 2, .03, .08, split=(sill + top) / 2)
    for a, b in piers:
        f.pilaster(granite, a + .08, b - .08, h0, h1, .16, "stucco", order, head)
    return shapes


for i, shape in enumerate(upper(1, 8.65, 14.05, 9.75, 12.15, .7, "corinthian", 1.0)):
    c = bays[i]
    f.surround("stucco", shape, .34, 0, .12, sill=False)
    f.box("stucco", c - 1.08, c + 1.08, 12.49, 12.8, 0, .14)
    for q in (-1, 1):  # Consoles under the pediment.
        f.box("stucco", c + q * 1.12 - .14, c + q * 1.12 + .14, 12.1, 12.8, 0, .28)
    f.pediment("stucco", c - 1.4, c + 1.4, 12.88, .72, 0, .36, arc=i in arches, inner="stucco:red")
    if 0 < i < 4:
        f.box("stucco", c - 1.45, c + 1.45, 8.65, 8.85, 0, .5)
        f.balustrade("stucco", c - 1.4, c + 1.4, 8.85, 9.65, .36, .2, .07)

# Main cornice, with a patterned frieze.
f.box("stucco", 0, W, 14.05, 14.3, 0, .24)
f.box("stucco", 0, W, 14.3, 15, 0, .16)
for a, b in zip([p[1] for p in piers], [p[0] for p in piers[1:]]):
    f.relief("stucco:red", s.box(a + .15, 14.42, b - .15, 14.88), .16, .165, "none")
    n = 9
    for k in range(n):  # Greek key, simplified to linked hooks.
        q = a + .2 + (k + .5) * (b - a - .4) / n
        f.box("stucco", q - .1, q + .1, 14.76, 14.84, .16, .2, (4,)); f.box("stucco", q + .04, q + .1, 14.46, 14.76, .16, .2, (4,)); f.box("stucco", q - .1, q + .02, 14.46, 14.54, .16, .2, (4,))
for a, b in piers:
    f.box("stucco", a, b, 14.3, 15, .16, .26)
f.row("stucco", 0, W, .22, .11, 15, 15.12, .1, .26)
f.row("stucco", 0, W, .46, .2, 15.16, 15.36, .1, .52)
f.cornice("stucco", -.1, W + .1, 15.1, 15.75, .72, .05)

for shape in upper(2, 15.75, 18.1, 15.9, 17.15, .66, "tuscan", .25):
    f.surround("stucco", shape, .36, 0, .12)
    x0, _, x1, y1 = shape.bounds
    f.box("stucco", x0 - .45, x1 + .45, y1 + .36, y1 + .5, 0, .2)

# Top frieze with swags, the parapet and the dormers.
f.box("stucco", 0, W, 18.05, 18.65, 0, .16)
for a, b in zip([p[1] for p in piers], [p[0] for p in piers[1:]]):
    f.garland("stucco", a + .15, b - .15, 18.5, .2, .16, .08, 9)
f.cornice("stucco", -.1, W + .1, 18.62, 19.05, .5, .05)
f.box("stucco", 0, W, 19, 19.2, -.5, .12)
for i, c in enumerate(bays):
    f.dormer("stucco", c, .58, 19.1, 20.75, -2.2, .1, "slate", "arc" if i % 2 else "gable", .55, 2, 2)
for a, b in zip(bays, bays[1:]):
    f.box("stucco", (a + b) / 2 - .2, (a + b) / 2 + .2, 19.2, 20.15, -.2, .12)
    for x0, x1 in ((a + .95, (a + b) / 2 - .22), ((a + b) / 2 + .22, b - .95)):
        f.balustrade("stucco", x0, x1, 19.2, 20.1, -.03, .2, .06)
f.box("stucco", 0, bays[0] - .95, 19.2, 20.1, -.3, .1)
f.box("stucco", bays[4] + .95, W, 19.2, 20.1, -.3, .1)
f.railing("iron", 0, W, 27.6, 28.9, -3.3, .9)
for c in (1.9, 10.4, 14.3):  # Flagpoles.
    m.beam("stucco", f.at(c, 9.2, .3), f.at(c - 1.6, 13.4, 2.6), .07, .07, f.normal)
m.save(Path(__file__).with_suffix(".glb"))
