"""Guards Chapel. OSM way/26637290, measured from its north-west corner.
The DSM gives a 20.5 to 21.8 m OD roof and a bell frame 18 m along the north wall.
The widths of the seven porch openings and the high light come from photo 14."""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

m = Model({"white": (0xf4f1e7, 0, .81), "stone": (0xb7b3a7, 0, .84), "brick": (0x9e805f, 0, .86),
           "lead": (0x70787a, .18, .67), "glass": (0x384550, .55, .1), "iron": (0x292a29, .26, .46),
           "bronze": (0x555b55, .52, .48), "oak": (0x58402d, 0, .62)})
DEEP = -2.5
box = s.box
north = Front(m, (-29.9, 3.53), (24.48, 13.86), (0, 0))
L, W = north.length, 17.23
C = W/2


def plan(x, y):
    return north.a + north.along*x - north.out*y


west = Front(m, plan(0, 0), plan(0, W), (0, 0))
east = Front(m, plan(L, 0), plan(L, W), (0, 0))
south = Front(m, plan(0, W), plan(L, W), (0, 0))
barriers = []


def barrier(points, height):
    line = [list(np.round(plan(x, y) + [529522, 179585], 2)) for x, y in points]
    barriers.append(dict(line=line, height=height))


def panel(f, name, shape, d):
    f.relief(name, shape, d, d, "none")


# A shallow crown with a small lead upstand at the ends and standing seams.
def height(y):
    return 16.61 - 1.26*((y - C)/C)**2


curve = [(y, height(y)) for y in np.linspace(0, W, 25)]
profile = [(-y, h) for y, h in curve]
north.sweep("lead", profile, 0, L, ends=False)
for x in np.linspace(.3, L - .3, 27):
    # Fold the edges of each seam down into the roof.
    rib = [(-y, h + .05) for y, h in curve[::2]]
    north.sweep("lead", rib, x - .032, x + .032, ends=False)
    for dx, direction in ((-.032, 1), (.032, -1)):
        side = [[north.at(x + dx, h - drop, d) for drop in (0, .07)] for d, h in rib]
        for (a, b), (c, d) in zip(side, side[1:]):
            m.add("lead", [[a, b, c][::direction], [b, d, c][::direction]])
for f in (west, east):
    f.relief("white", s.Polygon([(0, 15.32), *curve, (W, 15.32)]), -.24, 0, "none")
    f.relief("lead", s.Polygon([*curve, *[(y, h + .075) for y, h in curve[::-1]]]), -.25, .025)

# West screen. The four tall openings alternate with wider, lower openings.
landing = 1.31
slots = [box(6.82, landing, W - 6.82, 5.24)]
for x, b, h in ((.6, 1.61, 5.84), (2.08, 5, 5.24), (5.45, 6.37, 5.84)):
    slots.extend((box(x, landing, b, h), box(W - b, landing, W - x, h)))
light = box(C - 1.14, 12.14, C + 1.14, 14.42)
screen = box(0, DEEP, W, 15.32).difference(s.union_all([*slots, light]))
west.relief("white", screen, -1.27, 0, "holes")
panel(west, "iron", light, -.23)
west.window(light, -.205, 1, 1, frame=.064, wood="lead")
for x in (-1, 1):
    for y in (-1, 1):
        a, b = C + x*.59, 13.28 + y*.59
        panel(west, "bronze", box(a - .46, b - .46, a + .46, b + .46), -.142)
west.box("white", C - .11, C + .11, 12.44, 14.12, -.21, -.086)
west.box("white", C - .84, C + .84, 13.17, 13.39, -.21, -.09)
west.box("lead", C - 1.17, C + 1.17, 12.09, 12.14, -.23, .035)

# Porch soffit, beams and the recessed doors. A dark glazed return rises on either side.
west.box("white", .55, W - .55, 5.85, 15.34, -5.54, -1.26)
west.box("stone", .55, W - .55, 5.75, 5.85, -5.54, -1.28)
west.box("stone", 0, W, DEEP, 5.86, -5.74, -5.47)
for x in np.linspace(.68, W - .68, 10):
    west.box("white", x - .105, x + .105, 5.22, 5.77, -5.51, -1.26)
    bracket = s.Polygon([(x - .32, 5.24), (x + .32, 5.24), (x + .07, 5), (x - .07, 5)])
    west.relief("white", bracket, -5.49, -4.91)
    west.box("iron", x - .056, x + .056, 4.88, 5.03, -5.34, -5.18)
for x in (C - 2.03, C, C + 2.03):
    west.box("iron", x - .95, x + .95, landing, 4.85, -5.48, -5.35)
    for q in (-1, 1):
        a = x + q*.46
        west.box("oak", a - .439, a + .439, landing, 4.13, -5.37, -5.27)
        west.window(box(a - .34, 1.79, a + .34, 4), -5.25, 2, 3, .025, .055, wood="bronze")
        west.box("bronze", a - .41, a + .41, 1.35, 1.55, -5.28, -5.24)
        west.box("stone", x + q*.135 - .025, x + q*.135 + .025, 2.32, 2.82, -5.28, -5.15)
    west.window(box(x - .91, 4.19, x + .91, 4.82), -5.29, 4, 1, .045, .07, wood="bronze")
for x in (C - 3.08, C - 1.015, C + 1.015, C + 3.08):
    west.box("white", x - .09, x + .09, landing, 4.97, -5.47, -5.12)
    west.box("bronze", x - .085, x + .085, 2.47, 2.75, -5.13, -5.09)
for q in (-1, 1):
    for i in range(5):
        x = C + q*(3.64 + i*1.09)
        west.box("stone", x - .537, x + .537, landing, 4.91, -5.5, -5.41)

# Seven broad risers and the paired metal handrails seen in the frontal photograph.
west.box("stone", -.08, W + .08, DEEP, landing, -5.6, 1.25, (0,))
for i in range(7):
    h, d = landing - .165*(i + 1), 1.25 + .43*(i + 1)
    west.box("stone", -.08, W + .08, DEEP, h, d - .43, d, (0, 4))
    west.box("lead", -.08, W + .08, h - .033, h, d, d + .025, (4,))
barrier([(0, -.08), (-4.29, -.08), (-4.29, W + .08), (0, W + .08)], landing)
for x in (.18, 5.76, 6.24, W - 6.24, W - 5.76, W - .18):
    for d, h in ((.32, landing), (1.24, landing), (2.56, .65), (4.21, .155)):
        top = landing + .96 - max(0, d - 1.24)*.39
        west.box("iron", x - .025, x + .025, h - .04, top, d - .025, d + .025)
    for a, b, y, z in ((.32, 1.24, 2.27, 2.27), (1.24, 4.21, 2.27, 1.11)):
        m.beam("iron", west.at(x, y, a), west.at(x, z, b), .07, .07, [west.along[0], 0, -west.along[1]])
    barrier([(-.3, x), (-4.23, x)], 2.3)


def flank(f):
    # Tall glass behind the front screen, followed by the narrow nave lights.
    opening = box(1.27, landing, 5.52, 14.19)
    slits = [box(x - .245, 3.46, x + .245, 12.83) for start in (22.54, 35.18)
             for x in np.linspace(start, start + 9.7, 11)]
    f.relief("white", box(0, DEEP, L, 15.35).difference(s.union_all([opening, *slits])), -.51, 0, "holes")
    f.window(opening, -.49, 4, 3, .11, .105, wood="bronze")
    for i in range(1, 4):
        x = 1.27 + 4.25*i/4
        f.box("lead", x - .054, x + .054, landing, 14.19, -.5, -.22)
    for y in (5.72, 9.93):
        f.box("lead", 1.27, 5.52, y, y + .13, -.5, -.25)
    for slit in slits:
        f.window(slit, -.485, 1, 5, .04, .049, wood="bronze")
        a, h, b, top = slit.bounds
        f.box("lead", a - .025, b + .025, h - .065, h, -.49, .03)
        f.box("white", a - .11, a, h, top, 0, .09, (4,))
    f.box("lead", 0, L, 15.29, 15.39, -.15, .032)
    f.box("stone", 5.52, L, DEEP, .62, -.05, .035, (0, 4))
    for x in (6.17, 20.65, 33.66, 46.6, 51.75):
        f.box("lead", x, x + .023, .62, 14.02, 0, .017, (4,))


for f in (north, south):
    flank(f)

# The stepped joint in the white panels dips under the bell. The wall cross has
# four splayed arms with a narrow raised edge and an open ring behind it.
c, h = 18, 9.72
for x, b, y in ((6.17, c - 1.27, 14.02), (c - 1.27, c + 1.27, 13.74), (c + 1.27, 51.77, 14.02)):
    north.box("iron", x, b, y, y + .05, 0, .024, (4,))
for x in (c - 1.27, c + 1.27):
    north.box("iron", x - .025, x + .025, 13.74, 14.07, 0, .025, (4,))
disc = s.Point(c, h).buffer(.74, quad_segs=12)
north.relief("bronze", disc.difference(disc.buffer(-.075)), 0, .105)
for a in np.arange(4)*np.pi/2:
    arm = s.Polygon([(c + x*np.cos(a) - y*np.sin(a), h + y*np.cos(a) + x*np.sin(a))
                     for x, y in ((0, 0), (-.145, .16), (-.26, 1.31), (.26, 1.31), (.145, .16))])
    north.relief("bronze", arm, .08, .22)
    north.relief("lead", arm.difference(arm.buffer(-.036, join_style="mitre")), .22, .263)

# The open bell frame and its notched centre blade, scaled from photo 12.
for x in (c - 1.02, c + 1.02):
    north.box("white", x - .227, x + .227, 15.22, 20.27, -.98, .02)
    north.box("lead", x - .24, x + .24, 20.27, 20.31, -1, .04)
    north.box("bronze", x - .14, x + .14, 16.35, 16.76, -.69, -.19)
north.box("white", c - .8, c + .8, 17.48, 18.22, -.89, -.055)
blade = s.Polygon([(c - .4, 18.21), (c + .4, 18.21), (c + .4, 19.69), (c, 19.59), (c - .4, 19.69)])
north.relief("white", blade, -.8, -.12)
back = Front(m, plan(0, .8), plan(L, .8), plan(c, 0))
panel(back, "white", blade, 0)
north.box("iron", c - .89, c + .89, 16.53, 16.64, -.53, -.39)
north.box("bronze", c - .57, c + .57, 16.6, 17.02, -.59, -.33)
for x in (c - .47, c + .47):
    north.box("iron", x - .035, x + .035, 16.55, 17.5, -.52, -.4)
north.lathe("bronze", c, -.46, [(.42, 16.19), (.45, 16.23), (.46, 16.25), (.45, 16.29),
                                  (.36, 16.37), (.31, 16.51), (.28, 16.8), (.24, 16.88),
                                  (.14, 16.92), (.1, 16.94)], 24)
north.lathe("iron", c, -.46, [(.235, 16.76), (.265, 16.52), (.31, 16.38), (.42, 16.19)], 24)
north.lathe("iron", c, -.46, [(.02, 16.07), (.065, 16.12), (.064, 16.18), (.03, 16.22), (.03, 16.81)], 12)

# The east elevation is not photographed. Keep the surviving apse shallow and
# faceted within the rectangular outline, under the continuous roof seen in LiDAR.
opening = box(2, DEEP, W - 2, 12.84)
panel(east, "white", box(0, DEEP, W, 15.32).difference(opening), 0)
east.reveal("white", opening, -1.91)
apse = [(1.9, -1.85), (2, -1.85), (4.8, -.57), (7.2, -.095), (W - 7.2, -.095),
        (W - 4.8, -.57), (W - 2, -1.85), (W - 1.9, -1.85), (W - 1.9, -2.4), (1.9, -2.4)]
for low, top, d, mat in ((DEEP, 1.4, .08, "stone"), (1.4, 10.81, 0, "brick"), (10.81, 11.2, .075, "stone"),
                          (11.2, 12.75, 0, "brick"), (12.75, 12.89, .09, "lead")):
    m.prism(mat, [plan(L + x + d, y) for y, x in apse], low, top)
for y, x in apse[2:6]:
    east.box("stone", y - .18, y + .18, 1.39, 10.83, x - .16, x + .13)

# The low wing beside the memorial garden. The separate entrance at the street
# end lies outside the chapel outline. Blind arched recesses face the garden.
a, b, length = 9.85, 14.6, 14.65
garden = Front(m, plan(a, 0), plan(a, -length), plan(b, 0))
outer = Front(m, plan(b, 0), plan(b, -length), plan(a, 0))
for f in (garden, outer):
    niches = [f.opening(x, .46, 1.54, 3.72, True, 12) for x in np.linspace(1.54, length - 1.54, 5)]
    f.relief("brick", box(0, .84, length, 4.15).difference(s.union_all(niches)), -.24, 0, "holes")
    for shape in niches:
        panel(f, "stone", shape, -.225)
        f.surround("white", shape, .085, 0, .065)
    f.cornice("white", 0, length, 4.14, 4.48, .18)
north.box("stone", a - .06, b + .06, DEEP, .84, -.03, length + .07)
north.box("brick", a + .255, b - .255, .83, 4.45, -.02, length - .14)
north.box("brick", a + .01, b - .01, .84, 4.47, length - .16, length)
north.box("stone", a - .17, b + .17, 4.46, 4.69, -.03, length + .16)
north.box("lead", a - .2, b + .2, 4.69, 4.81, -.035, length + .19)
end = Front(m, plan(a, -length), plan(b, -length), (0, 0))
for x in (.34, b - a - .34):
    end.pilaster("stone", x - .13, x + .13, .84, 4.5, .06)
barrier([(a - .12, 0), (a - .12, -length - .12), (b + .12, -length - .12), (b + .12, 0)], 4.81)

m.save(Path(__file__).with_suffix(".glb"))
