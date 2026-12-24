"""St James's Palace. OSM relation 545040 including Clock and Ambassadors' Courts.
The plan is turned 32.5 degrees to follow Pall Mall. Heights are from the 1 m
EA surface, relative to the stand-in ground of 7.4 m. Details follow photos 00 to 16.
"""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

m = Model({"brick": (0xa77a68, 0, .88), "brick:brown": (0xa48879, 0, .9), "stone": (0xd6c3a1, 0, .83),
           "lead": (0x626a70, .18, .65), "sash": (0xeee7d6, 0, .6), "glass": (0x465660, .6, .14),
           "oak": (0x22232a, 0, .65), "gold": (0xd8b367, .4, .38)})
DEEP = -3
brown = "brick:brown"
box = s.box
outer = [(-83.61, -10.93), (-65.83, -10.59), (-65.78, -13.23), (-62.6, -13.12), (-62.5, -17.53), (-55.16, -17.39), (-54.69,
         -39.86), (31.74, -44.7), (41.16, -44.72), (46.48, -44.86), (49.97, -44.93), (50.32, -34.55), (46.76, -34.57), (15.41,
         -33.1), (14.93, -30.79), (8.1, -30.11), (8.36, -7.76), (36.23, -8.65), (36.65, -6.67), (47.36, -6.71), (52.53, -6.91),
         (55.09, -6.95), (55.41, 23.89), (54.07, 24.08), (52.78, 24.48), (52.5, 46.26), (33.75, 45.98), (-5.21, 44.75), (-8.6,
         42.78), (-84.96, 40.67), (-88.66, 38.14), (-90.68, 34.6), (-89.77, 12.75), (-74.9, 12.55), (-75.47, 26.81), (-62.78,
         27.29), (-29.96, 27.05), (-29.95, 30.97), (-25.75, 30.76), (-26.12, 35.41), (-5.86, 35.44), (-7.25, 8.11), (-37.34,
         9.53), (-37.66, 6.85), (-41.46, 7.07), (-41.6, 2.06), (-43.12, 2.43), (-44.73, 2.62), (-45.06, 5.16), (-57.4, 5.29),
         (-58.35, 1.65), (-61.39, 1.47), (-61.43, 5.65), (-73.32, 5.66), (-75.91, 5.33)]
clock = [(13.32, 33.84), (44.48, 32.55), (44.48, 8.84), (19.68, 10.14), (19.07, -1.01), (10.8, -0.82), (11.29, 15.8), (14.21,
         15.87)]
ambassadors = [(-19.1, -5.33), (-9.35, -5.63), (-11.3, -29.76), (-44.64, -28.47), (-44.6, -11.65), (-43.69, -11.7), (-39.09, -12.12),
               (-19.45, -12.71)]


def front(a, b):
    # Follow the walls with the building to the left.
    return Front(m, a, b, np.array(a) + [a[1] - b[1], b[0] - a[0]])


def panel(f, name, shape, d):
    f.relief(name, shape, d, d, "none")


def flat(shape, h, ceiling=False):
    triangles = [np.array(s.geometry.polygon.orient(t).exterior.coords)[:3]
                 for t in s.get_parts(s.constrained_delaunay_triangles(shape))]
    v = np.array(triangles)
    t = np.stack([v[..., 0], v[..., 0] * 0 + h, -v[..., 1]], axis=-1)
    m.add("lead", t[:, ::-1] if ceiling else t)


def sash(f, c, r, bottom, top, cols=3, rows=4, d=0, trim="stone", deep=False):
    # A pale reveal and glazing set back from the hood mould.
    p = box(c - r, bottom, c + r, top)
    if deep:
        f.relief(trim, p.buffer(.135, join_style="mitre").difference(p), d, d + .135)
        f.window(p, d + .023, cols, rows, .031, .065, split=(bottom + top) / 2)
        f.box(trim, c-r-.22, c+r+.22, top+.09, top+.19, d, d+.149, (4,))
    else:
        panel(f, trim, p.buffer(.09, join_style="mitre"), d+.065)
        f.reveal(trim, p, d+.067, d+.105)
        panel(f, "glass", p, d+.071)
        for x in np.linspace(c-r, c+r, cols+1)[1:-1]:
            panel(f, "sash", box(x-.024, bottom, x+.024, top), d+.094)
        for y in np.linspace(bottom, top, rows+1)[1:-1]:
            panel(f, "sash", box(c-r, y-.023, c+r, y+.023), d+.097)


def battlements(f, h, material, pitch=1.95, cap=False):
    n = max(1, round(f.width / pitch))
    w = f.width / n
    f.sweep("lead", [(0, h-.66), (.09, h-.6), (.09, h-.51), (0, h-.51)], 0, f.width, False)
    for i in range(n):
        a, b = (i+.17)*w, (i+.83)*w
        f.box(material, a, b, h-.025, h+.58, -.42, .01, (0,))
        if cap:
            f.box("stone", a-.03, b+.03, h+.58, h+.66, -.45, .05, (0,))


def tudor(c, r, bottom, spring, rise):
    arc = [(-1, 0), (-.96, .27), (-.83, .51), (-.58, .71), (0, 1),
           (.58, .71), (.83, .51), (.96, .27), (1, 0)]
    return s.Polygon([(c-r, bottom), *[(c+x*r, spring+y*rise) for x, y in arc], (c+r, bottom)])


def gate(f, c, r, height, d, depth):
    opening = tudor(c, r, DEEP, height*.75, height*.25)
    panel(f, "oak", opening, d+.012)
    f.relief("stone", opening.buffer(.13*r, join_style="mitre").difference(opening), d, d+depth)
    for x in np.linspace(c-r, c+r, 9)[1:-1]:
        panel(f, "lead", opening.intersection(box(x-.019, 0, x+.019, height)), d+.034)
    for y in (.32, .64):
        f.box("oak", c-r, c+r, height*y, height*y+.1, d+.01, d+.10, (4,))
    f.box("oak", c-.055, c+.055, 0, height-.035, d+.01, d+.11, (4,))


# Both cuts come from the ground-level rows of the generated stand-in.
# The road extends beyond its two end nodes. The walk widens to the south.
foot = s.Polygon(outer, [clock, ambassadors])
road = s.Polygon([(-45.57, 5.08), (-46.34, -14.15), (-41.14, -14.36), (-40.47, 4.88)])
walk = s.Polygon([(51.13, -7), (52.74, 25.55), (58, 25.55), (58, -7)])
# The five-arch screen has a recessed two-storey wall behind it.
court = s.Polygon([(5.48, -30.11), (8.1, -30.11), (8.36, -7.76), (5.74, -7.76)])
body = foot.difference(s.union_all([court, walk]))
flat(road.intersection(body), 3.31, True)
flat(foot.intersection(walk), 3.0, True)
flat(foot.intersection(walk), 4.55)
flat(court, 4.24, True)
flat(court, 4.48)
# Boxes separate the ranges at steps in the DSM. Their intersections with
# the surveyed plan keep the long slanting garden wall and both inner courts.
ranges = [
    (box(10.7, 32, 22.6, 50), 17.35, brown),
    (box(51, 24.45, 56, 50), 11.3, brown),
    (box(43, -7, 56, 50), 11.15, brown),
    (box(11, 30, 56, 50), 10.85, brown),
    (box(-6, 16, 15, 50), 10.15, brown),
    (box(-27, 28, -6, 50), 10.75, "brick"),
    (box(-95, 12, -26, 50), 12.3, brown),
    (box(36.23, -10, 43, -2), 4.55, brown),
    (box(22, -10, 37, -2), 8.65, brown),
    (box(8, -10, 43, 15), 10.15, "brick"),
    (box(34, -50, 55, -30), 3.95, brown),
    (box(16, -50, 34, -30), 6.75, brown),
    (box(-56, -50, 16, -29.8), 12.65, "brick"),
    (box(-56, -30, -44, -14), 8.65, brown),
    (box(-90, -28, -45, 8), 9.85, brown),
    (box(-45, -15, -19, 11), 11.9, "brick"),
    (box(-19, -13, 1, 8), 13.8, "brick"),
    (box(-12, -31, 9, -7), 10.25, "brick"),
    (box(-100, -60, 60, 60), 10.55, "brick"),
]


def elevation(f, h, material):
    x, y = (f.a + f.b) / 2
    w = f.width
    if w < 1.2 or (x < -54 and y < -10 and y > -39.8 and f.out[1] < .1):
        return
    if 36.2 < x < 51.2 and -7 < y < -6:
        if h > 10 and w > 3:
            battlements(f, h, material, 1.58)
            sash(f, w/2, .72, 6.32, 8.04, 2, 2, deep=True)
            f.box(brown, .07, .38, 4.51, h-.54, -.16, .125, (4,))
            f.box("stone", 0, .47, h-.8, h-.55, -.16, .133, (4,))
            f.box("oak", w-.22, w-.12, 4.56, h-.55, -.05, .095)
        return
    if y > 43 and -6 < x < 22.7 or 5 < x < 6 and y < -8:
        return
    if h > 16 and y > 40:
        return
    if y < -29 and x > 34:
        if w > 5:
            for c in np.linspace(1.6, w-1.6, max(2, round(w/3.8))):
                sash(f, c, .79, 1.02, 2.62, 3, 2, deep=True)
        battlements(f, h, brown, 1.45)
        f.box("stone", 0, w, h-.15, h-.05, -.32, .09)
        return
    battlements(f, h, material, 1.78 if h < 10 else 2.12, -35 < y < -7 and x > 7)
    if x < 51 or y > 25:
        f.box(brown, 0, w, DEEP, .54, -.1, .075, (0, 4))
    if w < 2.25 or (14 < x < 16 and -33 < y < -30):
        return
    if x > 50 and y < 24 and w > 26:
        for c in (4.4, 11, 18.1, 24.6):
            gate(f, c, 1.15, 3.05, 0, .13)
        for c in (1.05, 12.62, 25.5):
            f.box("oak", c-.08, c+.08, 4.5, h-.59, -.05, .135)
            f.box("lead", c-.21, c+.21, h-.99, h-.64, -.04, .22)
        for c in (14.2, 15.1, 16):
            panel(f, "oak", box(c-.17, 8.75, c+.17, 9.09), .022)
        for c in (3.5, 7, 20, 23.4, 27.2):
            sash(f, c, .85, 6.45, 8.5, 3, 2, deep=True)
        return
    if 8 < x < 37 and -9 < y < -7:
        if x < 22:
            sash(f, 7, 1.3, 4.65, 8.72, 4, 7, deep=True)
            for c in (3.6, 7):
                sash(f, c, .93, .85, 3.15, deep=True)
            for c in (1.1, 10.2):
                f.box(brown, c-.17, c+.17, DEEP, h-.6, -.08, .14)
        else:
            for c in (3, 8.6, 12.5):
                sash(f, c, .94, 1.1, 2.95, 3, 2, deep=True)
                sash(f, c, .73, 5.3, 6.85, 2, 2, deep=True)
        return
    if 15 < x < 34 and -35 < y < -33:
        for c in np.linspace(1.75, w-1.75, 5):
            sash(f, c, .95, 1.02, 2.6, 3, 2, deep=True)
            sash(f, c, .78, 4.05, 5.46, 2, 2, deep=True)
        f.box("stone", 0, w, 3.45, 3.55, -.15, .11)
        return
    if 7 < x < 16 and -33 < y < -30 and w > 4:
        sash(f, w*.48, .44, 1.85, 3.2, 1, 2, deep=True)
        return
    n = max(1, round(w / 3.75))
    levels = 1 if h < 7 else 2 if h < 11.5 else 3
    for i in range(n):
        c = (i+.5)*w/n
        for j in range(levels):
            b = .95+j*(h-1)/levels
            if j == 0 and w > 14 and i == n//2:
                gate(f, c, .91, 2.84, 0, .12)
            else:
                sash(f, c, .73 if j < 2 else .62, b, b+(1.94 if j < 2 else 1.5), 2, 3)
    if w > 7:
        f.box("lead", 0, w, 3.45, 3.54, -.06, .07, (4,))
        for c in np.arange(1, w, 13):
            f.box("oak", c-.056, c+.056, .05, h-.55, .01, .13, (0, 1, 4))


remaining = body
for region, h, material in ranges:
    part = remaining.intersection(region)
    remaining = remaining.difference(region)
    for poly in s.get_parts(part):
        if poly.area < .001:
            continue
        flat(poly, h)
        for shape, lo, hi in ((poly.difference(road), DEEP, 3.31), (poly, 3.31, h)):
            for p in s.get_parts(shape):
                if p.area < .001:
                    continue
                p = s.geometry.polygon.orient(p)
                for ring in [p.exterior, *p.interiors]:
                    for a, b in zip(ring.coords, ring.coords[1:]):
                        f = front(a, b)
                        panel(f, material, box(0, lo, f.width, hi), 0)
                        if hi == h and body.boundary.distance(s.Point((f.a+f.b)/2)) < .001:
                            # Cut plinths, pipes and windows at both passage mouths too.
                            for line in s.get_parts(s.LineString([a, b]).difference(road)):
                                if line.length > .01:
                                    elevation(front(*line.coords), h, material)


def arcade(f, edges, spring, rise, h, material, depth):
    holes = [tudor((a+b)/2, (b-a)/2, DEEP-.2, spring, rise) for a, b in edges]
    screen = box(0, DEEP, f.width, h).difference(s.union_all(holes))
    f.relief(material, screen, -depth, 0)
    # The backs of the spandrels are visible from inside the walk.
    back = Front(m, f.a, f.b, f.a+f.out)
    panel(back, material, screen, depth)
    for p in holes:
        rim = p.buffer(.18, join_style="mitre").difference(p).intersection(box(0, DEEP, f.width, h))
        f.relief("stone", rim, 0, .06)
    for a, b in zip([0]+[b for a, b in edges], [a for a, b in edges]+[f.width]):
        if b-a > .05:
            f.box("stone", a-.03, b+.03, DEEP, .66, -depth-.04, .085, (0,))
    battlements(f, h, material, 1.23, True)


# Friary Court. Narrow first arch, one broad and two narrower upstairs bays.
f = front(outer[15], outer[16])
edges = [(.42, 2.88), (3.79, 7.52), (8.45, 12.2), (13.1, 16.9), (17.84, 21.6)]
arcade(f, edges, 2.55, 1.08, 4.84, brown, .94)
# The ribs turn in under the walk to meet the piers on the back wall.
for a, b in zip(edges, edges[1:]):
    c = (a[1]+b[0])/2
    f.box(brown, c-.34, c+.34, DEEP, 4.24, -2.63, -2.31, (0, 1, 4))
    f.box("stone", c-.41, c+.41, DEEP, .56, -2.63, -2.26, (0, 4))
    f.box(brown, c-.22, c+.22, 3.59, 4.24, -2.36, -.91, (1, 2, 4))
    f.box("lead", c-.36, c+.36, 3.48, 3.59, -2.59, -2.23, (4,))
f.sweep("lead", [(0, 4.11), (.09, 4.16), (.09, 4.23), (0, 4.26)], 0, f.width, False)
f = front((5.48, -30.11), (5.74, -7.76))
for a, b in edges[1:]:
    c = (a+b)/2
    # Shadowed sash boxes behind the arches, with a deep reveal and stone sill.
    pane = box(c-.94, .8, c+.94, 3.09)
    recess = tudor(c, 1.64, .42, 2.6, .97)
    panel(f, "oak", recess, .012)
    f.surround(brown, recess, .12, .01, .24, False)
    f.surround("lead", pane, .13, 0, .21, False)
    f.window(pane, .025, 4, 4, .031, .08, "glass", "stone", 1.95)
    f.box("lead", c-1.15, c+1.15, .66, .8, -.02, .29, (4,))
gate(f, 1.67, .98, 3.23, 0, .14)
for c, r in ((5.55, 1.31), (13.65, 1.02), (17.32, .96)):
    d = .54 if c < 15 else 0
    if d:
        f.box("brick", c-r-.48, c+r+.48, 4.38, 9.44, 0, d, (4,))
        f.box("lead", c-r-.52, c+r+.52, 9.44, 9.55, -.03, d+.05)
        for q in (-1, 1):
            f.box("sash", c+q*(r+.19)-.08, c+q*(r+.19)+.08, 5.12, 8.25, .05, d+.07)
    sash(f, c, r, 5.16, 8.13, 5 if c < 6 else 4, 5, d, "sash", True)
battlements(f, 10.25, "brick", 1.18, True)
f.sweep("stone", [(0, 9.28), (.1, 9.34), (.1, 9.42), (0, 9.42)], 0, f.width)
for c in np.arange(.63, f.width, 1.18):
    f.box(brown, c-.135, c+.135, 9.41, 9.74, 0, .16, (4,))
for c in (1.15, 10.4, 15.42, 21.26):
    f.box("oak", c-.06, c+.06, 4.48, 9.7, -.05, .12)

# Marlborough Road. The six bays front the covered footway. The southern
# return spans the same path, with no pier in the middle of it.
f = front(outer[21], outer[22])
pitch = f.width/6
arcade(f, [(i*pitch+.62, (i+1)*pitch-.62) for i in range(6)], 2.48, 1.06, 4.66, brown, .57)
f = front(outer[19], outer[21])
arcade(f, [(.42, 3.28), (3.95, f.width-.58)], 2.49, 1.07, 4.66, brown, .54)
# The other return bay backs onto a closed door, west of the path.
gate(f, 1.85, 1.29, 3.25, .047, .089)
f = front(outer[22], outer[24])
panel(f, brown, box(0, 3, f.width, 4.67), 0)
battlements(f, 4.67, brown, 1.25, True)
f = front(outer[18], outer[19])
battlements(f, 4.55, brown, 1.27, True)
gate(f, 6.8, 1.75, 3.23, 0, .145)
sash(f, 1.65, .75, 1.05, 2.83, 2, 2, deep=True)

# Pall Mall gatehouse. The two wicket doors sit in the turret bases.
g = front((22.6, 45.628), (10.7, 45.252))
C = g.width/2
gate(g, C, 1.88, 5.23, .025, .57)
for c in (C-1.91, C+1.91):
    g.box("stone", c-.21, c+.21, DEEP, .73, .08, .65)
for x in np.linspace(C-1.7, C+1.7, 17):
    g.box("oak", x-.023, x+.023, 3.64, 5.11-.48*abs(x-C), .07, .14, (4,))
for x in np.linspace(C-1.68, C+1.68, 9):
    g.box("lead", x-.031, x+.031, .18, 4.59-.4*abs(x-C), .06, .13, (4,))
for h in (.28, 1.69, 3.23):
    g.box("lead", C-1.84, C+1.84, h, h+.065, .06, .148)
for c in (C-.86, C+.86):
    for h in (1.17, 2.66):
        p = box(c-.72, h-.6, c+.72, h+.6)
        g.relief("oak", p.difference(p.buffer(-.09, join_style="mitre")), .065, .139)
for b, t, r, n in ((6.13, 8.48, 1.48, 3), (10.78, 12.29, 1.27, 3), (13.08, 14.62, 1.26, 2)):
    sash(g, C, r, b, t, n, 3, .025, deep=True)
    for x in np.linspace(C-r, C+r, n+1)[1:-1]:
        g.box("stone", x-.073, x+.073, b, t, .05, .19, (4,))
    for x in np.linspace(C-r, C+r, n+1)[:-1]:
        half = r/n
        arch = tudor(x+half, half-.062, b, t-.3, .25)
        panel(g, "stone", box(x+.052, b, x+2*half-.052, t).difference(arch), .115)
    for x in (C-r, C+r):
        for y in (b+.12, t-.34):
            g.box("stone", x-.19, x+.19, y, y+.23, 0, .16, (4,))
g.box(brown, 2, C*2-2, 17.34, 18.17, -1.1, .01)
g.box(brown, C-2.23, C+2.23, 18.17, 18.88, -1.1, .01)
g.box(brown, C-1.2, C+1.2, 18.88, 19.56, -1.1, .01)
for h in (4.95, 9.32):
    g.box(brown, 0, g.width, h, h+.14, -.05, .165)
# Diamond clock case, dial, chapter ring, markers and hands.
H = 17.14
case = s.Polygon([(C-1.97, H), (C, H+1.97), (C+1.97, H), (C, H-1.97)])
g.relief("gold", case, -.08, .13)
panel(g, "oak", case.buffer(-.07, join_style="mitre"), .15)
for r, colour, d in ((1.36, "gold", .17), (1.29, "sash", .19), (.99, "oak", .21), (.94, "stone", .23)):
    panel(g, colour, s.Point(C, H).buffer(r, quad_segs=8), d)
for a in np.arange(12)*np.pi/6:
    g.beam("oak", (C+np.cos(a), H+np.sin(a)), (C+1.24*np.cos(a), H+1.24*np.sin(a)), .07, .04, .24)
for x, y in ((.39, .69), (-.27, -1.02)):
    g.beam("oak", (C, H), (C+x, H+y), .093, .06, .29)
g.bump("gold", C, H, .13, .31)


def tower(x, y, radius, height, material, face):
    a = np.arange(8)*np.pi/4+np.pi/8
    ring = np.c_[x+radius*np.cos(a), y+radius*np.sin(a)]
    m.prism(material, ring, DEEP, height, "lead")
    for i, (p, q) in enumerate(zip(ring, np.roll(ring, -1, axis=0))):
        f = front(p, q)
        w = f.width
        battlements(f, height, material, 2)
        for h in (4.94, 9.34, height-2.87):
            f.sweep("lead", [(0, h), (.1, h+.08), (.1, h+.16), (0, h+.2)], 0, w, False)
        if i == face:
            if height > 18:
                # Square hood over each pointed wicket, with stepped jambs and finials.
                gate(f, w/2, .63, 2.62, 0, .14)
                arch = tudor(w/2, .63, DEEP, 1.965, .655)
                f.relief("stone", box(-.15, DEEP, w+.15, 2.86).difference(arch), -.08, .095)
                f.sweep("stone", [(.09, 2.77), (.23, 2.84), (.23, 2.96), (.1, 3.01)], -.14, w+.14)
                for c, q in ((-.095, 1), (w+.095, -1)):
                    f.box("stone", c-.22, c+.22, DEEP, .73, -.26, .29, (0,))
                    f.box("sash", c-.176, c+.176, .73, 3.56, -.22, .23)
                    f.box("sash", c-.14, c+.14, 3.56, 5.28, -.2, .19)
                    for h, r in ((.73, .213), (3.56, .177), (5.28, .17)):
                        f.sweep("stone", [(-.18, h-.08), (r+.07, h-.08), (r+.07, h), (r, h+.1),
                                          (-.18, h+.1)], c-r, c+r)
                    f.lathe("stone", c, .02, [(.21, 5.36), (.14, 5.5), (.16, 5.62),
                                              (.09, 5.87), (0, 6.02)], 8)
                    f.box("stone", c+.32*q-.075, c+.32*q+.075, 2.51, 2.89, .097, .17)
                    # Stepped stone returns on the splayed faces of the turret.
                    j = i-q
                    side = front(ring[j], ring[j+1])
                    start = w if q == 1 else 0
                    for r, lo, hi in ((.36, 3.52, 3.83), (.66, 3.83, 4.21), (.88, 4.21, 4.65)):
                        left, right = sorted((start, start-q*r))
                        side.box("stone", left, right, lo, hi, -.05, .084, (4,))
                    for h in (1.02, 1.84):
                        f.box("stone", c-.206, c+.206, h, h+.24, -.21, .215, (4,))
                for h in (3.95, 6.53, 8.96, 11.72, 14.58, 17.64):
                    if x < 16 and h == 14.58:
                        continue
                    sash(f, w/2, .36, h, h+1.24, 2, 3, deep=True)
            else:
                for h in (4.65, 8.38):
                    sash(f, w/2, .38, h, h+1.17, 2, 2, deep=True)


for x, y in ((12.45, 44.46), (20.85, 44.72)):
    tower(x, y, 1.99, 20.03, brown if x > 16 else "brick", 1)
tower(51.25, 26.67, 1.77, 13.44, "brick", 7)
# The white lantern peeps out to the left of the stepped clock gable.
bell, recess = C-1.46, -2.44
g.lathe("sash", bell, recess, [(1.03, 17.3), (1.03, 19.42), (1.12, 19.54), (1.12, 19.65),
                              (1.03, 19.68), (1.03, 20.68), (1.16, 20.76), (1.16, 20.86)], 8)
ring = [g.at(bell+1.03*np.cos(a), 0, recess+1.03*np.sin(a))[[0, 2]]*[1, -1] for a in np.arange(8)*np.pi/4]
for p, q in zip(ring, np.roll(ring, 1, axis=0)):
    f = front(p, q)
    light = f.opening(f.width/2, .246, 19.68, 20.57, True, 6)
    panel(f, "oak", light, .012)
    f.surround("sash", light, .06, 0, .058, False)
g.lathe("lead", bell, recess, [(1.02, 20.85), (1.22, 20.85), (1.22, 20.96), (1.06, 21.23), (.82, 21.43),
                               (.42, 21.63), (.23, 21.9), (.17, 22.14), (0, 22.21)], 16)
g.lathe("gold", bell, recess, [(.12, 22.09), (.26, 22.25), (.23, 22.38), (.046, 22.5),
                               (.046, 23.3), (0, 23.48)], 8)
g.beam("gold", (bell-.93, 23.05), (bell+.89, 23.05), .057, .057, recess)
for profile in [[(-1.03, .14), (-.26, .14), (-.26, -.14), (-1.03, -.14), (-.85, 0)],
                [(.68, .12), (1.04, 0), (.68, -.12)]]:
    vane = s.Polygon([(bell+x, 23.05+h) for x, h in profile])
    g.relief("gold", vane, recess-.035, recess+.035)
    panel(Front(m, g.a, g.b, g.a+g.out), "gold", vane, .035-recess)

# Chapel Royal. Three groups of leaded lights, each three tiers high.
f = front((10.7, 45.252), outer[27])
battlements(f, 10.15, brown, 2)
for c, r, n in ((4.79, .76, 2), (7.83, 1.64, 5), (10.87, .76, 2)):
    sash(f, c, r, 1.97, 7.55, n, 9, .012, deep=True)
    for x in np.linspace(c-r, c+r, n+1)[1:-1]:
        f.box("stone", x-.047, x+.047, 1.93, 7.56, .027, .14)
    for x in np.linspace(c-r, c+r, n+1)[:-1]:
        half = r/n
        for y in (3.86, 5.71, 7.52):
            arch = tudor(x+half, half-.041, y-.45, y-.22, .19)
            panel(f, "stone", box(x+.04, y-.45, x+2*half-.04, y).difference(arch), .12)
    for y in (3.86, 5.71):
        f.box("stone", c-r-.13, c+r+.13, y-.075, y+.075, .025, .145)
    sash(f, c, .28, 8.34, 9.42, 1, 2, deep=True)
for c in (1.78, 13.75):
    for b in (1.01, 4.32):
        sash(f, c, 1, b, b+1.88, 3, 3, deep=True)


def hip(a, b, width, eave, ridge, end=2.5):
    f = front(a, b)
    r, w = width/2, f.width
    p, q, u, v = [f.at(x, eave-.03, y) for x, y in ((0, r), (w, r), (w, -r), (0, -r))]
    l, t = f.at(end, ridge, 0), f.at(w-end, ridge, 0)
    m.add("lead", [[p, q, t], [p, t, l], [q, u, t], [u, v, l], [u, l, t], [v, p, l]])
    f.box("lead", end, w-end, ridge-.13, ridge+.065, -.1, .1)


# Hipped and double-pitched lead roofs. The long garden range follows
# the shallower bearing of the south wall.
hip((-88.5, 33.4), (-28, 34.75), 10.75, 12.3, 13.52)
hip((-82.1, 13.2), (-82.66, 35), 11.9, 12.3, 13.66)
hip((-26, 38.85), (-5, 39.36), 5.9, 10.75, 12.14)
hip((-2, 20.4), (-2, 43.25), 7.25, 10.15, 12.44)
hip((6.3, 17), (6.3, 44.5), 8.2, 10.15, 11.1)
hip((16.58, 33.9), (16.58, 44.55), 9.6, 17.35, 19.51)
hip((22.6, 39.15), (51.5, 39.25), 10.9, 10.85, 12.89)
hip((48.13, -5.55), (48.48, 38), 6.63, 11.15, 13.12)
hip((19.8, 4.22), (44.7, 3.63), 9.2, 10.15, 11.72)
hip((1.73, 16.25), (1.48, -29.7), 7.85, 10.25, 12.54)
hip((-6.03, -6.05), (-6.57, -29.7), 6.49, 10.25, 11.53)
hip((-54.4, -34.3), (15.36, -36.69), 9.1, 12.65, 15.04)
hip((16.25, -38.76), (33.8, -39.29), 8.12, 6.75, 7.55)
hip((-18.8, .46), (.7, .52), 10.52, 13.8, 16.7)
hip((-40.36, -5.15), (-19.46, -6.1), 10.57, 11.9, 13.83)
hip((-37, 4.38), (-19.2, 4.38), 6.97, 11.9, 13.37)
for x in (-70, -63.7, -51):
    hip((x, -10.39), (x, 4.84), 5.6, 9.85, 11.22)


def stack(x, y, b, h, pots, across=False):
    f = front((x, y), (x, y+1) if across else (x+1, y))
    r = .235*pots+.1
    f.box(brown, -r, r, b, h, -.51, .51, (0, 1))
    f.box("brick", -r-.08, r+.08, h-.8, h-.64, -.59, .59)
    f.box("lead", -r-.13, r+.13, h-.14, h+.025, -.64, .64)
    for c in np.linspace(-r+.3, r-.3, pots):
        f.lathe("brick", c, 0, [(.16, h), (.125, h+.42), (.17, h+.49), (.17, h+.58)], 5)
        f.lathe("oak", c, 0, [(.17, h+.58), (0, h+.58)], 5)


for x, y, b, h, n in [
        (-84, 20, 12, 15.04, 4), (-80, 36, 12, 15.52, 4), (-66, 34, 12, 15.42, 5), (-49, 37, 12, 15.82, 4),
        (-37, 33, 12, 15.1, 3), (-26, 39, 10, 14.58, 3), (-10, 39, 10, 14.4, 4), (-3.9, 42, 10, 13.92, 4),
        (24, 42, 10, 13.6, 5), (32, 37, 10, 14.7, 4), (44, 42, 10, 14.2, 3), (46, -5.6, 10, 15.15, 2),
        (31, -6, 8, 12.1, 3), (23.1, -6.4, 8, 11.87, 3), (18, -6, 9, 13.83, 2), (10, -6.42, 9, 13.5, 2),
        (10.49, -30.85, DEEP, 15.45, 5), (4, -37, 12, 16.64, 5), (-12, -33, 12, 17.58, 4),
        (-26, -31, 12, 17.27, 5), (-42, -36, 12, 17.1, 4), (-53, -33, 12, 16.88, 3),
        (-61, -3, 9, 13, 3), (-70, -1, 9, 13.63, 4), (-50, -6, 9, 13.12, 3), (-33, -8, 11, 15, 5),
        (-24, -6, 11, 15.13, 4), (-15, 3, 13, 17.19, 4), (-7, 4, 13, 17.6, 4)]:
    stack(x, y, b, h, n)
for x, y, b, h, n in [(3.6, -24.56, 10, 14.02, 4), (3.6, -16, 10, 14.12, 4),
                      (50, 7.2, 11, 15.32, 6), (50, 19.5, 11, 14.6, 3), (49, 32, 11, 15.12, 3)]:
    stack(x, y, b, h, n, True)

# Paired chimney shafts with white sloping shoulders seen from Friary Court.
f = front(outer[13], outer[14])
for c in (.61, f.width-.61):
    f.box(brown, c-.54, c+.54, DEEP, 9.5, -.47, .14, (0, 4))
    f.box("lead", c-.55, c+.55, DEEP, .5, -.01, .148, (0, 4))
    f.box(brown, c-.39, c+.39, 9.5, 14.36, -1.15, .12, (0,))
    for q in (-1, 1):
        x = c+q*.38
        stone = s.Polygon([(x, 9.46), (x+q*.28, 9.46), (x+q*.28, 9.65), (x, 10.32)])
        f.relief("sash", stone, -.92, .18)
    f.box(brown, c-.45, c+.45, 14.13, 14.38, -1.22, .18)
    f.box("lead", c-.5, c+.5, 14.38, 14.47, -1.28, .22)
    for d in (-.92, -.33):
        f.lathe("brick", c, d, [(.17, 14.46), (.135, 14.85), (.18, 14.88), (.18, 14.97)], 6)
        f.lathe("oak", c, d, [(.18, 14.97), (0, 14.97)], 6)
f = front(outer[14], outer[15])
f.box(brown, 3.19, 5.68, DEEP, 9.64, -1.4, .105, (0,))
for c in (.85, 6.37):
    f.box("brick", c-.25, c+.25, DEEP, 12.09, -.1, .14, (0, 4))
# Narrow raised seams across the lead roof visible over the Friary Court battlements.
f = front((1.48, -29.7), (1.73, 16.25))
for c in np.arange(3, 21.8, .83):
    m.beam("lead", f.at(c, 10.28, 3.88), f.at(c, 12.56, 0), .052, .065, f.normal)

# Rotate the whole plan back into British National Grid before saving.
a = np.deg2rad(32.5)
for parts in m.tris.values():
    for v in parts:
        v[..., [0, 2]] = v[..., [0, 2]] @ [[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]
m.save(Path(__file__).with_suffix(".glb"))
