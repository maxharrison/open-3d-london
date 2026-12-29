"""The west side of Bedford Square, nos 28 to 39, with the Architectural Association in nos 34 to 36. terrace.py draws the houses.
No 39 got a new front in the 19th century and has its own function here."""

from pathlib import Path

import shapely as s

from terrace import BRICK, DARK, FOOT, GLASS, IRON, SLATE, STONE, WHITE, House, Size, build, head

LEVEL = 27.2                                # where the entry puts y = 0
ORIGIN = 529778, 181606
SMALL = Size(low=(28.55, 30.85), first=(32.4, 34.9), second=(36.2, 38.15), parapet=39.55, chimney=45.2, stacks=(3.4, 9.6), door=(.78, 30.2),
             roof=((.35, 39.55), (.35, 39.1), (.7, 39.1), (1.3, 41.7), (3.3, 43.2), (6.3, 41.8), (9.4, 43.2), (12.8, 41)))
PALACE = Size(parapet=41.2)
HOUSES = [  # from south to north, which is from no 38 to no 28
    House(0, 7.2, (2,), (27.23, 27.22), ((7.2, 13), (0, 13)), size=SMALL, balcony="whole"),
    House(7.2, 14.6, (2,), (27.32, 27.29), ((14.6, 13), (7.2, 13)), size=SMALL, front=BRICK, arch=DARK),
    House(14.6, 23.6, (2,), (27.38, 27.37), ((23.6, 15.6), (14.6, 15.6)), crown="balustrade", balcony="each", wide=.85),
    House(23.6, 32.3, (2,), (27.36, 27.36), ((32.3, 15.5), (23.6, 15.5)), balcony="each", wide=.85),
    House(32.3, 41.1, (2,), (27.28, 27.28), ((41.1, 15.6), (32.3, 15.5)), balcony="each", wide=.85),
    House(41.1, 49.36, (2,), (27.29, 27.25), ((49.36, 16.1), (47.9, 15.8), (46.9, 16.3), (45.1, 16.9), (43.2, 16.7), (41.1, 15.6)), balcony="whole"),
    House(49.36, 58.9, (2,), (27.32, 27.38), ((58.9, 16), (56.3, 17), (54.7, 18), (52.3, 18), (49.36, 15.9)), size=PALACE, columns=(49.85, 52.54, 55.72, 58.41), rise=2.1),
    House(58.9, 68.55, (0,), (27.19, 27.31), ((68.55, 14.5), (66.7, 15.9), (64, 16.2), (62.8, 14.8), (58.9, 15.9))),
    House(68.55, 77.1, (0,), (27.37, 27.33), ((77.1, 14.3), (75, 15.9), (73.2, 15.9), (71.6, 14.6), (68.55, 14.5)), balcony="each"),
    House(77.1, 85.67, (0,), (27.32, 27.27), ((85.67, 14.4), (83.3, 15.9), (81, 15.8), (79.9, 14.7), (79, 15.4), (78.9, 17.4), (77.1, 17.4)), balcony="each"),
    House(85.67, 94.23, (0,), (27.28, 27.24), ((94.23, 16.3), (92.5, 17.2), (90.5, 17.5), (88.8, 16.7), (87.8, 15.9), (87.3, 18.5), (85.67, 18.5)), crown="balustrade"),
]
PARTS = [(19.5, 26.7, 15.4, 24, 35), (37.3, 41.1, 15.4, 24, 32.2), (14.6, 41.3, 24, 32.9, 38.9, 43), (56.2, 59.6, 16.5, 22.4, 34), (59.7, 62.8, 15.6, 17.9, 38),
         (68.55, 71.5, 14.3, 18, 36.5), (85.8, 94.2, 16, 24.7, 31.9), (85.5, 94.1, 24.7, 32.8, 36, 38)]


def ends(t):
    t.side(94.23, 1, HOUSES[-1].size)
    a, b, floor = -8.5, 0, 27.95            # no 39
    f = t.face((0, 0), (1, 0), (0, 1))
    line = [(.35, 42.8), (.35, 42.4), (.7, 42.4), (1.2, 44.5), (2.6, 45.6), (13.5, 45.5), (15.9, 44.6)]
    t.sweep(SLATE, a, b, [(0, 42.8), *line[3:]] if t.simple else line)
    for u, look in ((a, -1), (b, 1)):
        t.section(BRICK, u, [(0, 42.8), *line], look)
        t.stack(u - look * .45, 3.2, 47.4, 3, .9)
        t.stack(u - look * .45, 11, 47.4, 3, .9)
    t.block(BRICK, [(a, 15.6), (b, 15.6), (b, 15.9), (a, 15.9)], 44.6)
    places, porch, bows = (-7.05, -5.4, -3.77, -1.58), -2.1, (-7.1, -4.6)
    floors = ((32.5, 34.6), (36.15, 38), (39.45, 41.1))
    if t.simple:
        f.relief(WHITE, s.box(a, FOOT, b, 31.6), 0, 0, "none")
        f.relief(BRICK, s.box(a, 31.6, b, 42.8), 0, 0, "none")
        f.box(WHITE, a, b, 41.5, 42.1, 0, .45, (0, 4))
        for z in (35.1, 38.8):
            f.relief(WHITE, s.box(a, z, b, z + .35), .03, .03, "none")
        for c in places:
            for z0, z1 in floors:
                f.relief(WHITE, s.box(c - .6, z0 - .2, c + .6, z1 + .25), .02, .02, "none")
                f.relief(GLASS, s.box(c - .42, z0, c + .42, z1), .04, .04, "none")
        for c in bows:
            f.relief(GLASS, s.box(c - .5, 28.6, c + .5, 30.6), .04, .04, "none")
        f.relief(IRON, head(porch, .62, floor, 30, steps=3), .04, .04, "none")
    else:
        holes = [t.window(f, c, .48, *z, 4) for c in places for z in floors]
        low = [head(c, .95, 28.3, 30.2) for c in bows] + [head(porch, 1.05, floor, 30.1)]
        f.relief(WHITE, s.box(a, FOOT, b, 31.6).difference(s.union_all(low)), -.5, 0, "holes")
        f.relief(BRICK, s.box(a, 31.6, b, 42.8).difference(s.union_all(holes)), -.1, 0, "holes")
        for c in bows:                      # the windows stand back below two arches
            f.relief(WHITE, head(c, .95, 28.3, 30.2), -.5, -.5, "none")
            t.plain(f.back(.5), c, 28.6, 30.6, .42)
        t.leaf(f, porch, floor, .75, 29.9, IRON, -.5)
        t.fan(f, porch, .75, 30.14, -.48)
        f.relief(WHITE, head(porch, 1.05, floor, 30.1).difference(head(porch, .75, floor, 30.14)), -.45, -.45, "none")
        for c in (-8.25, -5.85, -3.4, -.85):  # short red columns below the arches
            for x in (c - .13, c + .13):
                f.lathe(BRICK, x, .1, [(.11, 28.6), (.12, 29.1), (.09, 29.85)], 6)
            f.box(WHITE, c - .3, c + .3, 29.85, 30.2, 0, .28)
            f.box(WHITE, c - .3, c + .3, FOOT, 28.6, 0, .28, (0, 4))
        f.relief(WHITE, head(porch, 1.2, 30.2, 30.2).difference(head(porch, 1.02, 30.2, 30.2)), 0, .7)
        t.balcony(f, a + .05, b - .05, 31.6, .85, .95, WHITE)
        for c in places:
            for z0, z1 in floors:
                f.relief(WHITE, s.box(c - .68, z0 - .12, c + .68, z1 + .28).difference(s.box(c - .48, z0, c + .48, z1)), 0, .07)
                f.box(WHITE, c - .1, c + .1, z1 + .05, z1 + .42, 0, .14, (4,))
        for x in (a + .18, b - .18):        # the corners have long and short white blocks
            for k in range(22):
                w = .18 if k % 2 else .3
                f.box(WHITE, max(a, x - w), min(b, x + w), 31.7 + k * .45, 32.15 + k * .45, 0, .06, (0, 1, 4))
        f.cornice(WHITE, a, b, 34.95, 35.45, .4)
        f.box(WHITE, a, b, 38.75, 38.95, 0, .12, (4,))
        f.box(WHITE, a, b, 39.15, 39.3, 0, .1, (4,))
        f.cornice(WHITE, a, b, 41.45, 42, .55)
        f.row(WHITE, a, b, .45, .16, 41.45, 41.65, 0, .3)
        f.box(STONE, a, b, 42.75, 42.88, -.36, .04, (0, 4))
        for c in (-7.1, -4.4, -1.4):
            t.dormer(c, 42.85, 43.9, .42)
            g = t.face((0, .7), (1, .7), (0, 2))
            g.relief(WHITE, head(c, .52, 44, 44, .5, 6), -1.2, .05)
    t.area(a, porch - 1.05, -1.4, 0, 27.05, ("left", "front", "right"))
    t.path(porch - 1.05, b, 1.4, 26.9, floor)


build(Path(__file__), (529807.44 - ORIGIN[0], 181570.90 - ORIGIN[1]), (-.56475, .82526), LEVEL, HOUSES, PARTS, 2.55, wrap=(0, 1.5),
      areas=[(94.23, 95.7, 0, 32.8, 27.3, ("right", "back"))], extra=ends)
