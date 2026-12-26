"""The Royal Exchange. OSM way/367646970 v42, EA 1 m DSM and the photos in models.geojson.
Plan coordinates are metres east along the portico axis and north across it, from
the middle of the west wall. The steps and colonnade stand outside the OSM wall."""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

m = Model({"stone": (0xd9d1c2, 0, .8), "carving": (0xeee5d4, 0, .76), "ashlar": (0x958b7c, 0, .85),
           "lead": (0x555958, .15, .66), "glass": (0x43525b, .6, .12), "iron": (0x222424, .4, .5),
           "gold": (0xd6a447, .42, .36), "skylight": (0x68888b, .32, .34)})
DEEP = -2.5
east = np.array([.97874348, .20508827])
north = np.array([-east[1], east[0]])


def plan(x, y):
    return np.array([-38.845, -8.93]) + x * east + y * north


def wall(a, b):
    return Front(m, plan(*a), plan(*b), (0, 0))


def slab(name, points, bottom, top, roof=None):
    m.prism(name, [plan(*p) for p in points], bottom, top, roof)


def panel(w, name, shape, d):
    w.relief(name, shape, d, d, "none")


def ring(w, name, x, y, r, width, d, n=5):
    disc = s.Point(x, y).buffer(r, quad_segs=n)
    panel(w, name, disc.difference(disc.buffer(-width)), d)


# The gate, round-headed windows and festoons behind the columns. The wall
# retreats into each opening, with one deep central arch and two fanlights.
f = wall((.1, 0), (.1, -1))
arches = [f.opening(c, 2.8, .16, 11.85, True, 16) for c in (-8.05, 0, 8.05)]
f.relief("stone", s.box(-17.35, DEEP, 17.4, 16.6).difference(s.union_all(arches)), -.03, -.03, "none")
for c, arch in zip((-8.05, 0, 8.05), arches):
    f.reveal("ashlar", arch, -.84, -.03)
    f.surround("carving", arch, .32, -.03, .12, False)
    band = f.opening(c, 3.55, 9.05, 12.6, True, 16).difference(f.opening(c, 3.15, 8, 12.2, True, 16))
    f.relief("ashlar", band, -.03, .04)
    for a in np.linspace(.18, np.pi - .18, 9):
        f.bump("carving", c + 3.36 * np.cos(a), 9.05 + 3.36 * np.sin(a), .18, .04, .12)
    for q in (-1, 1):
        x = c + q * 3.2
        f.box("carving", x - .49, x + .49, 8.9, 9.1, -.04, .24)
        f.garland("carving", x - 1.45, x + 1.45, 14.28, .62, -.04, .21, 10)
    f.medallion("carving", c, 13.16, .51, -.03, .2)
    panel(f, "ashlar", arch, -.83)
    if c:
        fan = f.opening(c, 1.88, 9.07, 11, True, 12)
        f.window(fan, -.65, 3, 1, .08, .14, wood="carving")
        ring(f, "carving", c, 10, .84, .115, -.55)
        for i in range(-2, 3):
            x = c + i * 1.04
            f.window(f.opening(x, .475, .24, 8.45, True, 6), -.64, 1, 4, .06, .055, wood="carving")
        for x in (c - 1.66, c + 1.66):
            f.pilaster("carving", x - .18, x + .18, .27, 8.8, .10)
            f.box("stone", x - .18, x + .18, .27, 8.8, -.83, .005, (0, 1, 2, 4))
        for h in (5.08, 8.58):
            f.box("carving", c - 2.8, c + 2.8, h, h + .33, -.83, -.12)
    else:
        gate = f.opening(c, 2.12, .22, 8.4, True, 16)
        f.surround("stone", gate, .4, -.83, -.47, False)
        panel(f, "glass", gate, -.76)
        for x in np.linspace(-2, 2, 21):
            panel(f, "iron", s.box(x - .037, .22, x + .037, 8.4).intersection(gate), -.67)
        for h in (.5, 1.15, 4.9, 5.2, 6.21):
            f.box("iron", -2.12, 2.12, h, h + .1, -.76, -.6)
        for x in (-1, 1):
            for h in (2, 3.71, 5.75):
                ring(f, "iron", x, h, .69, .108, -.56, 3)
            f.bump("gold", x, 3.71, .17, -.58)
        # The paired iron scrolls turn back towards the join of the leaves.
        for q in (-1, 1):
            for h in (1.2, 2.77, 4.54, 6.22):
                curl = [(q * x, h + z) for x, z in ((.06, -.31), (.23, .04), (.64, .21), (1.12, .18),
                                                      (1.7, -.11), (1.86, .03), (1.79, .19), (1.64, .14))]
                panel(f, "lead", s.LineString(curl).buffer(.042, join_style="mitre", cap_style="flat"), -.515)
            ring(f, "gold", q, 3.71, .35, .039, -.5, 3)
        ring(f, "gold", 0, 7.13, .48, .075, -.56)
        f.cornice("carving", -2.8, 2.8, 8.5, 9.02, .68, -.83)
        f.medallion("stone", 0, 10.19, 1.08, -.83, .28)

# Rustication and relief panels on the two end piers.
for q in (-1, 1):
    x = 15.8 * q
    f.box("ashlar", x - 1.58, x + 1.58, DEEP, 1.54, -.35, .045, (0, 4))
    f.box("stone", x - 1.6, x + 1.6, 1.54, 1.83, -.2, .12)
    for i in range(12):
        f.box("stone", x - 1.1, x + 1.1, 1.83 + i * .62, 2.4 + i * .62, -.03, .07, (4,))
    f.surround("carving", s.box(x - .85, 10.12, x + .85, 12.5), .13, -.03, .1)
    f.medallion("stone", x, 11.34, .7, -.03, .18)
    f.garland("carving", x - 1.36, x + 1.36, 14.52, .68, -.03, .21, 11)
    f.pilaster("stone", x - .62 + q, x + .62 + q, 1.83, 15.18, .13, "carving", "corinthian")

for y in (-17.4, 17.35):
    f.box("stone", y - .06, y + .06, DEEP, 15.2, -.05, .12, (0, 1))

f = wall((0, 0), (0, -1))
# Flight between the cheek walls. Its run follows ways 357204434 to 357204437.
f.box("stone", -11.5, 11.5, DEEP, .38, -1, 7.68, (0, 4))
for i in range(8):
    h, d = .26 - .12 * i, 8.14 + .46 * i
    f.box("stone", -11.5, 11.5, DEEP, h, d - .46, d, (0, 3, 4, 5))
    panel(f, "ashlar", s.box(-11.5, h - .11, 11.5, h - .035), d + .006)
for q in (-1, 1):
    x = q * 12.47
    f.box("ashlar", x - .97, x + .97, DEEP, 1.12, -.35, 11.42, (0, 4))
    f.box("stone", x - 1, x + 1, 1.12, 1.36, -.35, 11.49)


def column(x, d):
    # Smooth tapered drum with torus mouldings and two courses of spreading leaves.
    f.box("stone", x - .94, x + .94, -.7, 1.37, d - .94, d + .94, (0,))
    f.box("carving", x - 1, x + 1, 1.37, 1.57, d - 1, d + 1)
    f.lathe("stone", x, d, [(.87, 1.57), (.94, 1.68), (.76, 1.79), (.85, 1.88), (.74, 1.98),
                            (.735, 5.2), (.61, 13.48), (.68, 13.54), (.63, 13.65)], 12)
    f.lathe("carving", x, d, [(.63, 13.65), (.83, 13.98), (.68, 14.03), (.96, 14.47),
                              (.77, 14.52), (1.02, 14.98)], 8, True)
    # A pointed leaf folds out from each face of the bell.
    for i, angle in enumerate(np.arange(16) * np.pi / 8):
        y = 13.66 + .44 * (i % 2)
        r = .64 + .14 * (i % 2)
        def leaf(a, h, radius):
            return f.at(x + radius * np.cos(angle + a), y + h, d + radius * np.sin(angle + a))
        base, left, tip, right, rib = (leaf(0, 0, r), leaf(-.24, .49, r + .15), leaf(0, .72, r + .39),
                                       leaf(.24, .49, r + .15), leaf(0, .48, r + .42))
        m.add("carving", [[base, left, rib], [left, tip, rib], [tip, right, rib], [right, base, rib]])
    for q in (-1, 1):
        f.bump("carving", x + q * .77, 14.81, .24, d + .52, .36, 7)
        f.bump("stone", x + q * .77, 14.81, .125, d + .83, .1)
    f.box("carving", x - 1.04, x + 1.04, 14.98, 15.2, d - 1.04, d + 1.04)


for x in np.linspace(-12.47, 12.47, 8):
    column(x, 7.68)
for x in (-12.47, -4, 4, 12.47):
    column(x, 3.45)

# Entablature and coffered soffit. The cornice returns along both sides.
f.box("ashlar", -13.44, 13.44, 15.2, 17.64, -5.3, 8.61)
for x in (-12.47, -4, 4, 12.47):
    f.box("stone", x - .8, x + .8, 15.11, 15.23, 0, 8.64)
for d in (1, 3.48, 5.62, 7.7):
    f.box("stone", -13.4, 13.4, 15.13, 15.25, d - .21, d + .21)
f.sweep("stone", [(8.6, 15.2), (8.75, 15.2), (8.75, 15.42), (8.86, 15.49), (8.86, 15.64),
                  (8.71, 15.64), (8.71, 16.66), (8.84, 16.72), (8.84, 16.91), (8.61, 16.91)], -13.48, 13.48)
f.row("carving", -13.52, 13.52, .72, .32, 16.91, 17.35, 8.6, 9.19)
f.cornice("carving", -13.94, 13.94, 17.2, 17.74, .85, 8.57)
for q in (-1, 1):
    w = wall((-8.61, q * 13.44), (5.3, q * 13.44))
    w.row("carving", 0, 8.6, .73, .32, 16.9, 17.35, 0, .42)
    w.cornice("stone", 0, w.width, 17.2, 17.74, .5)
    w.box("stone", 0, 8.6, 15.2, 15.55, 0, .15)

# Pediment with a recessed field, raking cornices and a standing central figure.
tympanum = s.Polygon([(-13.95, 17.68), (13.95, 17.68), (0, 22.15)])
f.relief("ashlar", tympanum, -5.4, 8.69)
m.add("ashlar", f.map(list(tympanum.exterior.coords)[:3], -5.4)[::-1])
for q in (-1, 1):
    for h, half, width, depth, d in ((17.51, 13.59, .21, .42, 8.88), (17.78, 13.91, .32, .73, 9.01),
                                    (18.03, 14, .14, .92, 9.02)):
        f.beam("carving", (q * half, h), (0, h + 4.36), width, depth, d)
    m.beam("lead", f.at(q * 13.95, 17.76, 1.62), f.at(0, 22.24, 1.62), .12, 13.98, f.normal)
f.box("carving", -13.91, 13.91, 17.67, 17.84, 8.66, 9.44)
f.box("stone", -.95, .95, 17.84, 18.48, 8.66, 9.17)


def figure(w, x, y, height, d, gesture):
    # Gathered robe, shoulders, head and arms in relief.
    def robe(points, depth):
        w.relief("carving", s.Polygon([(x + a * height, y + b * height) for a, b in points]), d, d + depth)
    lean = gesture * .25
    robe([(-.18, 0), (.13, 0), (.09, .48), (.155 + lean, .76), (.04 + lean, .85),
          (-.15 + lean, .79), (-.12, .48)], .29)
    w.bump("carving", x + lean * height, y + .91 * height, .102 * height, d + .04, .36, 6)
    w.bump("stone", x + lean * height, y + .72 * height, .154 * height, d + .24, .18, 5)
    # Sloping ridges across the drapery, gathered at the waist.
    for i in range(3):
        a = -.17 + i * .098
        b = -.105 + i * .065
        hem = w.at(x + a * height, y, d + .28)
        knee = w.at(x + (a + .055) * height, y + .19 * height, d + .47 - .04 * i)
        edge = w.at(x + (a + .1) * height, y, d + .28)
        waist = w.at(x + b * height, y + .56 * height, d + .31)
        faces = np.array([[hem, edge, knee], [knee, edge, waist], [hem, knee, waist]])
        m.add("carving", faces[:, ::-1] if w.flip else faces)
    for q in (-1, 1):
        arm = .59 + gesture * q
        w.beam("carving", (x + (lean + q * .12) * height, y + .74 * height), (x + (lean + q * .26) * height, y + arm * height),
               .098 * height, .24, d + .31)


figure(f, 0, 18.48, 2.65, 8.69, -.34)
f.beam("carving", (-.91, 20.92), (-.97, 21.39), .13, .16, 9.02)
for q in (-1, 1):
    for i, (x, h) in enumerate(((1.6, 2.58), (2.84, 2.28), (4.03, 1.97), (5.14, 1.62), (6.19, 1.36), (7.26, 1.02))):
        figure(f, x * q, 17.84, h, 8.69, (.08, -.23, -.1, .16, -.29, .07)[i] * q)
        f.bump("stone", q * (x + .48), 18.13, .32, 8.69, .34)
    for i in range(5):
        f.bump("carving", (8.05 + i * .49) * q, 18.02, .32 - .034 * i, 8.69, .32)
f.lathe("lead", 0, 8.31, [(.056, 22.06), (.045, 27.8)], 6)

# The pilaster centres follow the projections of the OSM outline. Each return
# at the east end has three narrow bays on chords of the round corner.
south = [(0, -17.4), (74.3, -25.77)]
se = [south[-1], (78.03, -24.38), (80.7, -21.48), (81.26, -17.86)]
end = [se[-1], (80.53, 18.72)]
ne = [end[-1], (79.98, 22.86), (77.17, 25.85), (73.15, 26.93)]
thread = [(0, 17.35), (49.65, 24.14), ne[-1]]
outline = [*south, *se[1:], *ne, thread[1], thread[0]]


def bay(w, c, span, entrance):
    r = min(1.52, .5 * span - .83)
    arch = w.opening(c, r, -.9, 7.63, True, 8)
    light = s.box(c - .82, 9.27, c + .82, 13.45)
    # Shop below a fanlight, stone imposts and a projecting key.
    for p in (arch, light):
        w.reveal("ashlar", p, -.36, .055 if p is light else .12)
        panel(w, "iron" if entrance else "glass", p, -.35)
    spring = 7.63 - r
    rim = w.opening(c, r + .27, spring - .02, 7.9, True, 8).difference(arch)
    w.relief("carving", rim, 0, .12, "none")
    w.relief("stone", s.Polygon([(c - .16, 7.45), (c + .16, 7.45), (c + .26, 8.12), (c - .26, 8.12)]), 0, .2)
    for q in (-1, 1):
        x = c + q * (r + .18)
        w.box("carving", x - .25, x + .25, spring - .18, spring + .04, 0, .10, (4,))
        x = c + q * r * .46
        panel(w, "lead", s.box(x - .05, -.9, x + .05, spring), -.26)
    for h, top in ((-.9, .67), (3.8, 4.48), (spring - .14, spring)):
        w.box("iron", c - r, c + r, h, top, -.36, -.15, (3, 4, 5))
    panel(w, "gold", s.box(c - r, 4.39, c + r, 4.43), -.14)
    if entrance:
        for x in np.linspace(c - r + .1, c + r - .1, 13):
            panel(w, "lead", s.box(x - .023, .67, x + .023, spring), -.12)
        ring(w, "gold", c, 5.26, .51, .06, -.1, 3)
    # Recessed sash and hood, with a deep sill.
    for h in (10.42, 12.45):
        panel(w, "carving", s.box(c - .82, h, c + .82, h + .09), -.27)
    panel(w, "carving", s.box(c - .048, 9.27, c + .048, 13.45), -.26)
    panel(w, "carving", light.buffer(.21, join_style="mitre").difference(light), .055)
    w.box("stone", c - 1.16, c + 1.16, 9.05, 9.27, 0, .23, (4,))
    w.box("carving", c - 1.21, c + 1.21, 13.65, 13.93, 0, .25, (4,))
    return arch, light


def pilaster(w, x, depth):
    # Broad bases and flared capitals under the continuous architrave.
    for width, low, high, d, material in ((1.47, DEEP, 1.56, depth, "ashlar"), (1.62, 1.56, 1.84, depth + .04, "stone"),
                                          (1.21, 1.84, 13.94, depth - .04, "stone"), (1.57, 14.91, 15.2, depth + .17, "carving")):
        w.box(material, x - width / 2, x + width / 2, low, high, -.04, d, (0, 1, 4) if low == 1.84 else (4,))
    w.relief("carving", s.Polygon([(x - .6, 13.94), (x + .6, 13.94), (x + .81, 14.91), (x - .81, 14.91)]), 0, depth + .06)
    for a in (-.48, 0, .48):
        w.relief("stone", s.Polygon([(x + a, 14.06), (x + a + .18, 14.73), (x + a - .18, 14.73)]), depth + .06, depth + .18)


def frontage(a, b, piers, doors=(), depth=.49):
    w = wall(a, b)
    holes = []
    for i, (x, y) in enumerate(zip(piers, piers[1:])):
        holes.extend(bay(w, (x + y) / 2, y - x, i in doors))
    panel(w, "stone", s.box(0, DEEP, w.width, 15.2).difference(s.union_all(holes)), 0)
    w.box("stone", 0, w.width, 8.42, 8.7, -.04, .29, (4,))
    for x in piers:
        pilaster(w, x, depth)
        w.box("stone", x - .52, x + .52, 18.03, 19.99, -.46, .32, (0,))
    # Narrow-necked stone balusters. The rails cover their end faces.
    for x, y in zip(piers, piers[1:]):
        for c in np.arange(x + .75, y - .54, .44):
            m.hexa("stone", [w.at(c + i * r, h, j * r) for h, r in ((18.88, .165), (19.63, .078))
                             for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))], (0, 1))
    for low, high, d in ((18.2, 18.89, .22), (19.62, 19.86, .28)):
        w.box("stone", 0, w.width, low, high, -.44, d, (0,) if low == 18.2 else ())


frontage(*south, [1.94, 8.81, 14.06, 19.39, 24.68, 29.87, 35.12, 40.68, 46.08, 51.43, 56.46, 61.93, 67.4, 73.45], (5,))
frontage(*thread[:2], [1.69, 7.31, 11.4, 15.56, 19.86, 24.61, 29.23, 34.62, 39.03, 43.76, 48.64], (5,))
frontage(*thread[1:], [1.06, 5.33, 9.65, 14, 18.27, 22.23], depth=.12)
frontage(*end, [.14, 4.8, 10.5, 15.7, 20.93, 26.21, 31.75, 36.43], (3,), .59)
for corner in (ne, se):
    for a, b in zip(corner, corner[1:]):
        w = wall(a, b)
        holes = bay(w, w.width / 2, w.width, False)
        panel(w, "stone", s.box(0, DEEP, w.width, 15.2).difference(s.union_all(holes)), 0)
        w.box("stone", 0, w.width, 8.42, 8.7, -.04, .14, (4,))
        if a != corner[0]:
            pilaster(w, 0, .09)
        w.box("stone", -.03, w.width + .03, 18.2, 19.84, -.52, .11, (0,))
        w.medallion("carving", w.width / 2, 19.13, .48, .11)

# Mitred cornice all the way round, including the rounded ends.
foot = s.Polygon([plan(*p) for p in outline])
for d, h, top, name in ((.58, 15.2, 15.62, "carving"), (.37, 15.62, 17.05, "stone"), (.56, 17.05, 17.43, "carving"),
                        (.77, 17.43, 17.78, "ashlar"), (.91, 17.78, 18.2, "stone")):
    lip = foot.buffer(d, join_style="mitre")
    m.prism(name, lip.exterior.coords[:-1], h, top, "lead" if top == 18.2 else name)
    for tri in s.get_parts(s.constrained_delaunay_triangles(lip)):
        m.add(name, [[x, h, -y] for x, y in s.geometry.polygon.orient(tri, -1).exterior.coords[:-1]])
for q in (-1, 1):
    x = q * 15.58
    f.box("stone", x - 2.08, x + 2.08, 18.2, 19.85, -.56, .18, (0,))
    f.garland("carving", x - 1.55, x + 1.55, 19.64, .84, .18, .225, 13)
    f.box("carving", x - 2.14, x + 2.14, 19.85, 20.06, -.62, .24)

# The tall attic is set back behind the balustrade. Two light wells flank
# the tower, and the west face steps in behind the pediment.
attic = [(5.1, -11.6), (10.8, -11.6), (11.4, -15.05), (71.4, -22.3), (74.1, -20.2), (77.7, -19.5),
         (77.7, -12), (75.2, -10.9), (73.7, -7.4), (68.5, -7.4), (68.5, 9), (73.7, 9),
         (75.2, 12.6), (77, 13.6), (77, 21), (73.9, 21.6), (71.6, 23.6), (11.2, 15.36),
         (10.75, 12.25), (5.1, 12.25)]
slab("stone", attic, 18.2, 25.37, "lead")
for a, b in zip(attic, attic[1:] + attic[:1]):
    w = wall(a, b)
    w.box("carving", -.1, w.width + .1, 25.16, 25.56, -.24, .24)
    if w.width > 50 or 6 < w.width < 8:
        for x in np.arange(2.2, w.width - 1.2, 4.8):
            for h, top in ((19.3, 21.95), (22.94, 24.47)):
                panel(w, "ashlar", s.box(x - .87, h - .16, x + .87, top + .16), .03)
                panel(w, "glass", s.box(x - .68, h, x + .68, top), .065)
                panel(w, "stone", s.box(x - .055, h, x + .055, top), .11)
                panel(w, "stone", s.box(x - .68, top - .51, x + .68, top - .42), .105)
            w.box("stone", x - 2.35, x - 1.82, 18.22, 25.16, 0, .19, (0, 1, 4))
        w.box("stone", -.1, w.width + .1, 22.4, 22.66, 0, .16, (4,))
for q in (-1, 1):
    x = 8.62 * q
    w = wall((5.1, 0), (5.1, -1))
    w.surround("stone", w.opening(x, 1.48, 19.78, 24.09, True), .18, 0, .17)
    for c in (x - 2.03, x + 2.03):
        w.box("stone", c - .77, c + .77, 19.3, 26.31, -1.26, .34)
        w.box("ashlar", c - .94, c + .94, 26.31, 26.6, -1.45, .5)


def vault(a, b, width, rise, count):
    # Glazed barrel, shallow crown, tightly curved shoulders and metal ribs.
    t = np.linspace(-np.pi / 2, np.pi / 2, 13)
    section = np.column_stack((width * np.sin(t) - .8, 25.35 + rise * np.cos(t) ** .66))
    for x, side in ((a, 1), (b, -1)):
        endwall = Front(m, plan(x, 0), plan(x, -1), plan(x + side, 0))
        panel(endwall, "skylight", s.Polygon(section), 0)
        for y, h in section[1:-1:2]:
            panel(endwall, "lead", s.box(y - .07, 25.35, y + .07, h), .035)
    for i, ((y, h), (v, k)) in enumerate(zip(section, section[1:])):
        def strip(name, x0, x1, lift):
            p, q, r, t = [f.at(u, z + lift, -x) for u, z, x in ((y, h, x0), (v, k, x0), (v, k, x1), (y, h, x1))]
            m.add(name, [[p, q, r], [p, r, t]])
        strip("skylight" if i < 4 or i > 7 or count > 10 else "glass", a, b, 0)
        for x in np.linspace(a + .07, b - .07, count + 1):
            strip("iron", x - .075, x + .075, .055)
        if i in (2, 5, 7, 10):
            f.box("iron", y - .175, y + .175, h - .1, h + .12, -b, -a, (0,))


vault(20.3, 55.5, 10.18, 4.58, 21)
vault(57.12, 67.45, 9.72, 3.88, 6)
for q in (-1, 1):
    # Raised seams and access lights along the flat lead roofs.
    w = wall(attic[2 if q == -1 else 17], attic[3 if q == -1 else 16])
    w.box("ashlar", 0, w.width, 25.36, 25.48, -3.75, -3.58, (0, 3, 5))
    for x in (3, 15, 27, 39, 51):
        w.box("ashlar", x, x + .24, 25.37, 25.46, -5, 0, (0, 2, 4))
    for x in (6, 9, 53, 56):
        w.box("ashlar", x, x + 1.55, 25.37, 25.69, -2.93, -1.53, (0,))
        w.box("skylight", x + .14, x + 1.41, 25.69, 25.79, -2.8, -1.66, (0,))

# East tower. A niched pedestal supports the clock, open belfry and cupola.
tx, ty = 78.15, .84
tower = Front(m, plan(tx, ty), plan(tx, ty + 1), plan(tx - 1, ty))
for r, low, high, name in ((3.6, 18.2, 20.27, "stone"), (3.12, 20.27, 28.27, "stone"),
                           (3.75, 28.27, 28.91, "carving"), (3.57, 28.91, 29.26, "lead"),
                           (2.81, 29.26, 34.65, "stone"), (3.05, 34.65, 35.07, "carving")):
    tower.box(name, -r, r, low, high, -r, r)
for q in (-1, 1):
    wing = [(3.1, 19.85), (7.28, 19.85), (7.28, 21.23), (5.92, 21.34), (4.75, 21.75),
            (4.06, 22.47), (3.62, 23.93), (3.1, 26.83)]
    tower.relief("stone", s.Polygon([(x * q, h) for x, h in wing]), 2.01, 2.93)
    back = Front(m, plan(tx, ty), plan(tx, ty + 1), plan(tx + 1, ty))
    panel(back, "stone", s.Polygon([(x * q, h) for x, h in wing]), -2.01)
    tower.box("stone", 6.14 * q - .56, 6.14 * q + .56, 19.71, 22.16, 2.03, 3.19)
    tower.lathe("carving", 6.14 * q, 2.63, [(.48, 22.16), (.32, 22.74), (.56, 23.32), (.12, 24.19)], 6)
    tower.medallion("carving", 4.64 * q, 20.36, .66, 2.93, .18)
for a in np.arange(4) * np.pi / 2:
    u, v = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
    w = Front(m, plan(tx, ty), plan(*([tx, ty] + v)), plan(*([tx, ty] - u)))
    niche = w.opening(0, 1.35, 21.89, 27.25, True)
    panel(w, "ashlar", niche, 3.14)
    w.surround("carving", niche, .19, 3.12, 3.36)
    if a == 0:
        figure(w, 0, 22.05, 3.87, 3.16, .16)
    else:
        for h in np.arange(22.3, 26, .34):
            panel(w, "lead", s.box(-1.14, h, 1.14, h + .19), 3.17)
    for q in (-1, 1):
        x = 2.59 * q
        w.box("stone", x - .46, x + .46, 20.27, 28.27, 3.12, 3.51, (0, 1, 4))
        w.box("carving", x - .6, x + .6, 27.62, 28.1, 3.1, 3.68)
        w.box("carving", x - .23, x + .23, 29.28, 34.65, 2.8, 2.98, (4,))
    w.cornice("stone", -3.63, 3.63, 28, 28.76, .71, 3.1, False)
    # Bezel, gilt hour indices and hands.
    disc = s.Point(0, 32.08).buffer(1.98, quad_segs=6)
    w.relief("carving", disc, 2.8, 3.05)
    panel(w, "iron", disc.buffer(-.26), 3.075)
    for angle in np.arange(12) * np.pi / 6:
        mark = [(r * np.sin(angle), 32.08 + r * np.cos(angle)) for r in (1.24, 1.57)]
        panel(w, "gold", s.LineString(mark).buffer(.052, cap_style="flat"), 3.12)
    for point in ((-.83, 32.54), (1.0, 33.02)):
        w.beam("gold", (0, 32.08), point, .11, .07, 3.16)
    w.bump("gold", 0, 32.08, .15, 3.12)
    w.lathe("carving", 2.98, 2.98, [(.51, 29.26), (.44, 29.9), (.27, 30.1), (.44, 30.6), (.12, 31.31)], 6)
    w.box("iron", -.49, .49, 35.66, 40.95, 1.45, 1.58)
    w.pediment("carving", -1.66, 1.66, 42.77, .56, 2.04, 2.86, arc=True, inner="stone")

tower.lathe("stone", 0, 0, [(2.95, 35.07), (2.95, 35.53), (1.53, 35.53), (1.53, 41.8),
                             (2.94, 41.8), (3.1, 42.43), (3.1, 42.75), (2, 42.75), (2, 45.82)], 12)
for a in (np.arange(8) + .5) * np.pi / 4:
    x, d = 2.46 * np.sin(a), 2.46 * np.cos(a)
    tower.lathe("carving", x, d, [(.46, 35.47), (.46, 35.8), (.36, 35.94), (.29, 41.07), (.5, 41.38), (.52, 41.82)], 7)
    w = Front(m, plan(tx, ty), plan(tx - np.sin(a), ty + np.cos(a)), plan(tx - np.cos(a), ty - np.sin(a)))
    w.box("iron", -.24, .24, 43.63, 45.09, 1.89, 2.035)
    w.beam("stone", (.69, 42.68), (.69, 45.69), .26, .46, 2.01)
tower.lathe("stone", 0, 0, [(2, 45.75), (2.56, 45.92), (2.65, 46.3), (2.37, 46.46),
                            (2.26, 47.56), (1.82, 48.51), (1.23, 49.17), (.62, 49.53)], 16)
tower.lathe("gold", 0, 0, [(.68, 49.47), (.4, 49.78), (.17, 51.1), (.33, 51.36), (.07, 51.7), (.055, 54.64)], 8)
# The grasshopper vane.
tower.beam("gold", (-.84, 54.21), (.74, 54.47), .23, .17, 0)
tower.beam("gold", (-.68, 54.23), (-.21, 54.71), .1, .1, 0)
tower.beam("gold", (-.21, 54.71), (.19, 54.25), .1, .1, 0)
tower.bump("gold", .72, 54.55, .19, -.09, .21)

m.save(Path(__file__).with_suffix(".glb"))
