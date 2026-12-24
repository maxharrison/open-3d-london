"""Lancaster House, OSM way 4266524. Plan turned 33 degrees along Stable Yard.
The EA surface gives 16 m at the porch, 19 to 21 m round the perimeter and
24.2 m on the central lantern. Bays and orders follow photos 20, 21, 26 and 30.
"""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

m = Model({"stone": (0xd9c5a5, 0, .82), "trim": (0xead9ba, 0, .8), "ashlar": (0xbba88b, 0, .84),
           "sash": (0xf5eee0, 0, .6), "glass": (0x566675, .58, .13), "lead": (0x656d6e, .2, .68),
           "iron": (0x292827, .38, .54), "copper": (0x82968d, .22, .7)})
DEEP = -3
box = s.box
foot = [(-20.22, -18.87), (23.19, -18.87), (23.19, 20.3), (-20.22, 20.3), (-22.78, 18.53), (-22.78, -15.06)]
walls = [Front(m, a, b, (0, 0)) for a, b in zip(foot, foot[1:]+foot[:1])]
south, east, north, nw, west, sw = walls
core = s.Polygon(foot).buffer(-1.37, join_style="mitre")
m.prism("stone", core.exterior.coords[:-1], DEEP, 18.64, "lead")


def panel(f, colour, shape, d):
    f.relief(colour, shape, d, d, "none")


def rail(f, a, b, h, d, height=1.0, pitch=.435):
    # Profiled balusters between continuous coping and foot. Each upright has a narrow neck.
    f.box("trim", a, b, h, h+.17, d-.18, d+.18, (0,))
    f.box("trim", a, b, h+height-.15, h+height, d-.2, d+.2)
    count = round((b-a)/pitch)
    for x in np.linspace(a, b, 2*count+1)[1::2]:
        f.lathe("trim", x, d, [(.14, h+.17), (.058, h+height-.34), (.115, h+height-.15)], 3)


def parapet(f, a, b, d, piers):
    f.sweep("trim", [(d, 18.28), (d+.13, 18.32), (d+.17, 18.49), (d+.4, 18.63),
                     (d+.4, 18.79), (d-.55, 18.79)], a, b)
    marks = [a+.42, *piers, b-.42]
    for x in marks:
        f.box("stone", x-.42, x+.42, 18.78, 19.88, d-.49, d+.15, (0,))
        f.box("trim", x-.46, x+.46, 19.88, 20, d-.53, d+.19, (0,))
    for x, y in zip(marks, marks[1:]):
        if y-x > 1:
            rail(f, x+.4, y-.4, 18.78, d-.16, 1.12)


def string(f, a, b, d):
    f.sweep("trim", [(d, 5.26), (d+.09, 5.34), (d+.09, 5.5), (d+.14, 5.56),
                     (d+.14, 5.69), (d, 5.69)], a, b, False)
    f.box("trim", a, b, 6.34, 6.45, d-.05, d+.13, (4,))
    f.sweep("trim", [(d, 12.87), (d+.13, 12.99), (d+.13, 13.17), (d+.21, 13.23),
                     (d+.21, 13.64), (d+.49, 13.78), (d+.49, 13.94), (d+.61, 14.02),
                     (d+.61, 14.18), (d, 14.18)], a, b)
    for x in np.arange(a+.16, b-.08, .34):
        panel(f, "ashlar", box(x-.056, 13.61, x+.056, 13.77), d+.305)


def glazing(f, shape, d, rows=4):
    a, b, c, t = shape.bounds
    panel(f, "sash", shape, d-.25)
    pane = shape.buffer(-.068, join_style="mitre")
    panel(f, "glass", pane, d-.227)
    x = (a+c)/2
    panel(f, "sash", box(x-.029, b, x+.029, t).intersection(shape), d-.194)
    for y in np.linspace(b, t, rows+1)[1:-1]:
        panel(f, "sash", box(a, y-.027, c, y+.027).intersection(shape), d-.19)


def light(f, c, level, d, pavilion=False, arch=False):
    b, t = [(1.06, 4.12), (6.46, 10.8), (14.65, 17.35)][level]
    r = (.76, .81, .75)[level]
    if f is north and level == 2 and abs(c-f.width/2) < 4.5:
        b, t = 16.31, 17.94
    if arch:
        t = 4.52
    p = f.opening(c, r, b, t, arch, 8)
    glazing(f, p, d, (4, 5, 3)[level])
    if level:
        frame = p.buffer(.137, join_style="mitre").difference(p)
        f.relief("trim", frame, d, d+.087, "holes")
        if level == 1:
            f.box("trim", c-r-.24, c+r+.24, t+.34, t+.47, d-.01, d+.26, (4,))
            if pavilion:
                f.pediment("trim", c-1.21, c+1.21, t+.51, .44, d, d+.34, inner="stone")
    return p


def leaf(f, x, d, r):
    # Each leaf curls out from the neck and folds along a raised centre.
    points = f.map([(x, 12.11), (x+r, 12.56), (x+.76*r, 12.73),
                    (x-.76*r, 12.73), (x-r, 12.56)], d)
    apex = f.at(x, 12.61, d+.145)
    tris = np.array([[a, b, apex] for a, b in zip(points, np.roll(points, -1, axis=0))])
    m.add("trim", tris[:, ::-1] if f.flip else tris)


def order(f, x, d, width=.73):
    r = width/2
    f.box("stone", x-r, x+r, 5.68, 12.0, d-.12, d+.18, (0, 1, 4))
    f.box("trim", x-r-.07, x+r+.07, 5.65, 5.98, d-.12, d+.27, (4,))
    f.box("ashlar", x-r-.06, x+r+.06, 12, 12.78, d-.07, d+.24, (4,))
    for q in (-.26, 0, .26):
        leaf(f, x+q, d+.25, .14)
    f.box("trim", x-r-.15, x+r+.15, 12.77, 13.04, d-.12, d+.35, (4,))
    f.box("stone", x-r, x+r, 14.16, 18.45, d-.06, d+.12, (4,))


def elevation(f, a, b, d, bays, pavilion=False, middle=False):
    holes = []
    balcony = pavilion and f is south
    for c in bays:
        for level in range(3):
            if middle and f is north and level == 0 and abs(c-f.width/2) < 1:
                continue
            arch = level == 0 and middle and f in (north, south)
            holes.append(light(f, c, level, d, pavilion, arch))
            if balcony and level < 2:
                for x in (c-1.31, c+1.31):
                    p = box(x-.22, holes[-1].bounds[1], x+.22, holes[-1].bounds[3])
                    holes.append(p)
                    glazing(f, p, d)
    if middle and f is north:
        c = f.width/2+.48
        door = box(c-1.18, .34, c+1.18, 4.44)
        holes.append(door)
        panel(f, "iron", door, d-.26)
        panel(f, "glass", box(c-1.03, 3.4, c+1.03, 4.3), d-.23)
        for x in (c-.55, c+.55):
            for y in (1.14, 2.55):
                p = box(x-.43, y-.54, x+.43, y+.54)
                f.relief("iron", p.difference(p.buffer(-.08, join_style="mitre")), d-.26, d-.17)
        for k in range(3):
            f.box("trim", c-1.38, c+1.38, DEEP, .45-.15*k, d-.29, d+.32+k*.34, (0, 4))
    openings = s.union_all(holes)
    wall = box(a, DEEP, b, 18.73).difference(openings)
    panel(f, "stone", wall, d)
    for p in holes:
        f.reveal("ashlar", p, d-.27, d)
    # The end returns and the lead flat behind the parapet.
    f.box("lead", a, b, 18.56, 18.71, -1.57, d-.01, (0, 2, 4))
    for h in np.arange(.64, 5.26, .51):
        panel(f, "ashlar", box(a, h, b, h+.025).difference(openings), d+.014)
    f.box("trim", a, b, DEEP, .61, d-.03, d+.084, (0, 4))
    string(f, a, b, d)
    parapet(f, a, b, d, [(x+y)/2 for x, y in zip(bays, bays[1:])] if middle else [])
    if pavilion or middle:
        for x in (a+.48, b-.48):
            order(f, x, d)
            if balcony:
                order(f, x+(.86 if x < (a+b)/2 else -.86), d)
    if balcony:
        c = bays[0]
        f.box("trim", c-2.16, c+2.16, 6.06, 6.46, d-.02, d+1.05)
        rail(f, c-2.08, c+2.08, 6.46, d+.86, .93, .29)
        for x in (c-1.9, c-1.2, c+1.2, c+1.9):
            f.box("ashlar", x-.12, x+.12, 5.84, 6.06, d, d+.84, (4,))


def facade(f):
    c = f.width/2
    r = 7.73 if f in (south, north) else 7.05
    end = 7.5 if f is south else 5.45 if f is north else 4.54
    count = 3 if f is north else 5
    step = 3.48 if f is north else 2.74 if f is south else 2.45
    bays = [c+(.48 if f is north else 0)+(k-count//2)*step for k in range(count)]
    sections = [(0, end, 0), (end, c-r, -.67), (c-r, c+r, -.91 if f in (south, west) else -.25),
                (c+r, f.width-end, -.67), (f.width-end, f.width, 0)]
    for i, (a, b, d) in enumerate(sections):
        centres = [[(a+b)/2], [a+.26*(b-a), b-.26*(b-a)], bays][min(i, 4-i)]
        elevation(f, a, b, d, centres, i in (0, 4), i == 2)
        if i:
            f.box("stone", a-.022, a+.022, DEEP, 18.71, -1.51, max(d, sections[i-1][2])-.003, (0, 2, 4))
    if f in (south, west):
        loggia(f, c, step)
    if f is east:
        for k in range(-2, 4):
            order(f, c+(k-.5)*step, -.247)


def column(f, x, r, d):
    # Tapered shaft with a moulded foot and two tiers of lobed leaves.
    f.box("trim", x-r*1.32, x+r*1.32, 5.83, 5.99, d-r*1.32, d+r*1.32)
    f.lathe("stone", x, d, [(r*1.23, 5.99), (r*1.25, 6.11), (r, 6.22), (.87*r, 12.22)], 10)
    f.lathe("ashlar", x, d, [(.87*r, 12.22), (1.23*r, 12.5), (.98*r, 12.54), (1.44*r, 12.94)], 5, True)
    for q in (-.79, 0, .79):
        leaf(f, x+q*r, d+r*(.96-.36*abs(q)), .39*r)
    for q in (-1, 1):
        f.bump("trim", x+q*r, 12.802, .136, d+r*.83, .12, 4)
    f.box("trim", x-r*1.42, x+r*1.42, 12.94, 13.11, d-r*1.42, d+r*1.42)


def loggia(f, c, step):
    # Six free shafts. The west arcade has deep round-headed recesses.
    a, b = c-2.5*step-.53, c+2.5*step+.53
    if f is west:
        arches = [f.opening(c+i*step, .94, DEEP-.1, 4.94, True, 10) for i in range(-2, 3)]
        wall = box(a, DEEP, b, 5.41).difference(s.union_all(arches))
        f.relief("stone", wall, -.96, .008)
        for h in np.arange(.64, 5.26, .51):
            panel(f, "ashlar", wall.intersection(box(a, h, b, h+.025)), .022)
    else:
        for x in np.linspace(c-2*step, c+2*step, 5):
            for y in (5.98, 6.86):
                f.box("iron", x-1, x+1, y, y+.055, -.02, .07)
            for q in np.linspace(x-.95, x+.95, 11):
                panel(f, "iron", box(q-.023, 6, q+.023, 6.88), .03)
    f.box("trim", a, b, 5.41, 5.85, -1.03, .125)
    for x in np.linspace(c-2.5*step, c+2.5*step, 6):
        column(f, x, .365, -.22)
    f.box("stone", a, b, 13.05, 14.02, -1.1, .36)
    f.cornice("trim", a-.1, b+.1, 13.59, 14.21, .62, .21)


for f in (south, east, north, west):
    facade(f)
for f in (nw, sw):
    elevation(f, 0, f.width, 0, [f.width/2])

# Stable Yard porch. Three square openings with the door and fanlights
# recessed behind. The outside pairs of shafts are much closer together.
f = north
c = f.width/2+.48
a, b = c-5.76, c+5.76
for x, y in ((a, c-3.86), (c-1.8, c-1.04), (c+1.04, c+1.8), (c+3.86, b)):
    f.box("stone", x, y, DEEP, 5.56, 5.81, 7.26, (0, 1))
    f.box("trim", x-.06, y+.06, DEEP, .88, 5.76, 7.34, (0,))
    for h in np.arange(.94, 5.33, .5):
        panel(f, "ashlar", box(x, h, y, h+.028), 7.275)
for x in (a, b-1.7):
    f.box("stone", x, x+1.7, DEEP, 5.52, -.35, 1.25, (0, 1))
    f.box("stone", x, x+1.7, 4.5, 5.54, 1.2, 5.85)
for x in (c-2.83, c+2.83):
    rail(f, x-1.03, x+1.03, .13, 6.52, .99, .25)
f.box("stone", a, b, 4.49, 5.67, 5.67, 7.29)
f.box("trim", a-.07, b+.07, 5.47, 5.83, -.35, 7.36)
for x in (a+.57, a+1.73, c-1.36, c+1.36, b-1.73, b-.57):
    column(f, x, .4, 6.69)
for x in (a+.57, b-.57):
    column(f, x, .4, .61)
    side = Front(m, (f.a[0]-x, 20.92), (f.a[0]-x, 26.96), (1, 21))
    rail(side, .39, 5.65, 5.83, 0, .89)
rail(f, a+1.9, b-1.9, 5.83, 6.49, .89, .29)
f.box("stone", a, b, 13.1, 14.3, -.37, 7.32)
f.box("trim", a-.14, b+.14, 14.16, 14.45, -.4, 7.53)
f.cornice("trim", a-.14, b+.14, 13.94, 14.47, .43, 7.17)
f.pediment("trim", a-.19, b+.19, 14.53, 1.7, 7.2, 7.59, inner="stone")
f.gable("lead", a-.19, b+.19, 14.44, 1.72, -.3, 7.22)
for x in np.arange(a, b, .225):
    panel(f, "trim", box(x, 13.89, x+.115, 14.05), 7.49)
for y, h, d in ((3.22, 5.47, 3.4), (10.22, 13.1, 3.8)):
    f.lathe("iron", c, d, [(.04, y-.09), (.19, y), (.29, y+.61), (.34, y+.69), (.05, y+.85), (.023, h)], 6)
    f.lathe("trim", c, d, [(.18, y+.06), (.285, y+.56)], 6)

# Low green roofs around the square lantern. Its nearly level top reads
# 31.6 m above datum, with the four slopes breaking near 28 m.
def roof(x, y, rx, ry, h, u, v, top, colour):
    rings = [np.array([[x-i, z, -y+j], [x+i, z, -y+j], [x+i, z, -y-j], [x-i, z, -y-j]])
             for i, j, z in ((rx, ry, h), (u, v, top))]
    for k in range(4):
        a, b = rings[0][k-1], rings[0][k]
        c, d = rings[1][k], rings[1][k-1]
        m.add(colour, [[a, b, c], [a, c, d]])
    m.add("lead", [rings[1][[0, 1, 2]], rings[1][[0, 2, 3]]])


roof(0, 1, 20.92, 17.91, 18.6, 14.2, 11, 20.45, "copper")
roof(.51, -1, 7.55, 7.05, 20.41, 5.1, 4.33, 24.22, "glass")
for x in (-14, 15.1):
    roof(x, 0, 2.07, 11.38, 20.04, .94, 10.15, 21.84, "lead")
for f in (Front(m, (-7.04, -8.05), (8.06, -8.05), (0, 0)), Front(m, (8.06, 6.05), (-7.04, 6.05), (0, 0)),
          Front(m, (8.06, -8.05), (8.06, 6.05), (0, 0)), Front(m, (-7.04, 6.05), (-7.04, -8.05), (0, 0))):
    side = f.width < 15
    for t in np.linspace(-1, 1, 11):
        x = f.width/2
        m.beam("lead", f.at(x+x*t, 20.42, 0), f.at(x+(4.33 if side else 5.1)*t, 24.26, -2.45 if side else -2.72), .09, .12, f.normal)

a = np.deg2rad(33)
for parts in m.tris.values():
    for v in parts:
        v[..., [0, 2]] = v[..., [0, 2]] @ [[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]
m.save(Path(__file__).with_suffix(".glb"))
