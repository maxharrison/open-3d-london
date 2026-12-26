"""Wellington Barracks. Each range has its own OSM bearing, starting at its NW corner.
Photo 02 sets the floor and sash proportions, 16 the 27 bays, 00 and 13 the orders.
The parade ground is about 0.7 m above the median ground at the sunken basement."""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

m = Model({"paint": (0xeee9df, 0, .82), "trim": (0xf7f2e6, 0, .75), "stone": (0xb8b4aa, 0, .87),
           "slate": (0x64696e, .12, .72), "glass": (0x394954, .55, .12), "sash": (0xe5e6df, 0, .55),
           "iron": (0x212327, .25, .48), "gold": (0xe2bb63, .4, .45)})
DEEP = -2.5
box = s.box
barriers = []


def barrier(f, points, height, base=0):
    line = [list(np.round(f.a + f.along * x + f.out * d + [529360, 179535], 2)) for x, d in points]
    barriers.append(dict(line=line, base=base, height=height))


def panel(f, name, shape, d):
    f.relief(name, shape, d, d, "none")


def sash(f, x, h, top, fancy, front):
    shape = box(x - .65, h, x + .65, top)
    # A deep return, a narrow dark lining, then the painted sliding lights.
    panel(f, "iron", shape, -.255)
    light = shape.buffer(-.045, join_style="mitre")
    panel(f, "sash", light, -.236)
    panel(f, "glass", light.buffer(-.055, join_style="mitre"), -.218)
    for k in (-1, 1):
        panel(f, "sash", box(x + k * .19 - .014, h + .08, x + k * .19 + .014, top - .08), -.203)
    for j in (1, 2, 3):
        y = h + (top - h) * j / 4
        t = .036 if j == 2 else .015
        panel(f, "sash", box(x - .57, y - t, x + .57, y + t), -.195)
    if front:
        f.box("trim", x - .81, x + .81, h - .11, h, -.24, .12, (4,))
        f.box("trim", x - .8, x + .8, top, top + .1, 0, .075, (4,))
        if h > 6:
            for q in (-1, 1):
                a = x + q * .72
                f.box("trim", a - .065, a + .065, h, top, 0, .065, (0, 1, 4))
                if h > 10:
                    f.box("trim", a - .085, a + .085, h - .25, h - .11, 0, .09, (1, 4))
        if fancy and 6 < h < 10:
            f.sweep("trim", [(0, 9.47), (.1, 9.47), (.1, 9.73), (.26, 9.81), (.26, 9.9), (0, 9.93)], x - .99, x + .99)
            for q in (-1, 1):
                a = x + q * .84
                f.box("trim", a - .08, a + .08, 9.18, 9.78, 0, .17, (1, 4))


def column(f, x, d, bottom, top, r):
    # Continuous neck and echinus above the flutes.
    f.box("trim", x - 1.3*r, x + 1.3*r, bottom, bottom + .11, d - 1.3*r, d + 1.3*r, (0,))
    f.lathe("trim", x, d, [(r, bottom + .11), (.84*r, top - .26)], 14, flutes=True)
    f.lathe("trim", x, d, [(.85*r, top - .27), (.96*r, top - .22), (1.18*r, top - .11)], 12)
    f.box("trim", x - 1.3*r, x + 1.3*r, top - .11, top, d - 1.3*r, d + 1.3*r, (1,))
    a = r * 1.1
    barrier(f, [(x - a, d - a), (x + a, d - a), (x + a, d + a), (x - a, d + a), (x - a, d - a)], top)


def porch(f, c, central):
    w, d = (5.82, 4.02) if central else (2.98, 2.65)
    # Platform, three nosed steps, then a panelled door with a fanlight.
    for j in range(4):
        a, b, h = w + .21 - .07*j, d + .91 - .29*j, .89 + .16*j
        f.box("stone", c - a, c + a, DEEP if j == 0 else h - .16, h, -.18, b, (0, 4))
    barrier(f, [(c - w - .21, -.18), (c - w - .21, d + .91), (c + w + .21, d + .91), (c + w + .21, -.18)], 1.37)
    panel(f, "iron", box(c - 1, 1.32, c + 1, 5.04), -.245)
    f.window(box(c - 1, 4.19, c + 1, 5.04), -.225, 3, 1, .045, .09)
    for q in (-1, 1):
        x = c + .49*q
        for y, top in ((1.53, 2.47), (2.64, 4.02)):
            f.relief("iron", box(x - .37, y, x + .37, top), -.24, -.17)
        f.box("gold", c + .1*q - .025, c + .1*q + .025, 2.44, 2.71, -.18, -.125)
        x = c + q * (w - .65)
        column(f, x, d - .65, 1.37, 5.55, .35)
        if central:
            column(f, c + q * 1.91, d - .65, 1.37, 5.55, .35)
            column(f, x, .56, 1.37, 5.55, .35)
        else:
            f.box("paint", x - .38, x + .38, 1.37, 5.55, -.2, d - 1.18)
            barrier(f, [(x - .38, -.18), (x - .38, d - 1.18), (x + .38, d - 1.18), (x + .38, -.18)], 5.55)
            column(f, c + q * 1.37, d - .65, 1.37, 5.55, .34)
    for a, b, h, top, mat in ((.21, .21, 5.55, 6.39, "paint"), (.15, .15, 6.39, 6.5, "trim"),
                               (.08, .08, 6.5, 6.58, "paint"), (0, 0, 6.58, 6.74, "trim"), (.06, .06, 6.74, 6.8, "slate")):
        f.box(mat, c - w + a, c + w - a, h, top, -.23, d - b, (4,))
    barrier(f, [(c - w, -.18), (c - w, d), (c + w, d), (c + w, -.18)], 6.8, 5.55)


def pediment(f, c, w, clock=False):
    h, rise = 14.68, 2.97 if clock else 3.05
    face = s.Polygon([(c - w, h), (c, h + rise), (c + w, h)])
    f.relief("paint", face, -.8, .125)
    back = f.map(list(face.exterior.coords)[:3], -.8)
    m.add("paint", [back if not f.flip else back[::-1]])
    for q in (-1, 1):
        for y, thick, d, mat in ((-.19, .17, .18, "trim"), (0, .23, .29, "trim"), (.14, .07, .31, "slate")):
            f.beam(mat, (c + q*w, h + y), (c, h + rise + y), thick, d + .75, (d - .75)/2)
    f.box("trim", c - w, c + w, h - .11, h + .09, -.1, .25)
    if clock:
        centre = s.Point(c, 15.88)
        rim = centre.buffer(.83, quad_segs=10)
        f.relief("trim", centre.buffer(.99, quad_segs=10).difference(rim), .06, .23)
        panel(f, "iron", rim, .145)
        for a in np.arange(12) * np.pi/6:
            x, y = np.sin(a), np.cos(a)
            f.beam("gold", (c + .61*x, 15.88 + .61*y), (c + .76*x, 15.88 + .76*y), .045, .025, .17)
        for x, y in ((.41, -.09), (-.14, -.61)):
            f.beam("gold", (c, 15.88), (c + x, 15.88 + y), .057, .04, .19)
        f.bump("gold", c, 15.88, .085, .19)


def facade(f, count, side=False, rear=False):
    L = f.length
    pitch = L / count
    main = count == 27
    bays = [(i + .5)*pitch for i in range(count)]
    doors = [] if side or rear else ([6, 13, 20] if main else [1])
    holes = []
    for i, x in enumerate(bays):
        fancy = not main or i < 3 or i >= 24 or abs(i - 13) <= 1
        for h, top in ((2.28, 4.96), (6.95, 9.37), (11.02, 13.36)):
            if h < 3 and i in doors:
                holes.append(box(x - 1, 1.32, x + 1, 5.04))
                porch(f, x, main and i == 13)
            else:
                holes.append(box(x - .65, h, x + .65, top))
                sash(f, x, h, top, fancy, not rear)
        if not rear and i not in doors:
            panel(f, "iron", box(x - .61, .39, x + .61, 1.19), .015)
            panel(f, "sash", box(x - .027, .39, x + .027, 1.19), .032)
    cuts = s.union_all(holes)
    f.relief("paint", box(0, DEEP, L, 16.9).difference(cuts), -.26, 0, "holes")
    if not rear:
        # Incised horizontal joints stop at the openings.
        for h in np.arange(1.66, 6.3, .49):
            panel(f, "stone", box(0, h, L, h + .024).difference(cuts), .012)
        f.box("trim", 0, L, 1.23, 1.35, 0, .11, (4,))
        for i in doors:
            f.surround("trim", box(bays[i] - 1, 1.32, bays[i] + 1, 5.04), .16, 0, .11, False)
        # The attic panels and pilasters break into groups of three.
        groups = ((0, 3), (5, 3), (10, 2), (12, 3), (15, 2), (19, 3), (24, 3)) if main else ((0, 3),)
        for start, size in groups:
            for j in range(size):
                x = bays[start + j]
                for q in (-1, 1):
                    a = x + q * (pitch/2 - .47)
                    f.pilaster("paint", a - .32, a + .32, 6.87, 13.88, .115, "trim", head=.24)
                if main and start != 12:
                    field = box(x - pitch/2, 14.75, x + pitch/2, 16.89)
                    f.relief("paint", field.difference(box(x - .62, 15.31, x + .62, 16.27)), 0, .093, "holes")
            if main and start != 12:
                for a in (start*pitch, (start + size)*pitch - .12):
                    f.box("trim", a, a + .12, 14.71, 16.94, 0, .12, (4,))
        if not side:
            # The light wells have solid parapets on the end bays and white rails between porches.
            ends = [(0, pitch*3), (L - pitch*3, L)] if main else [(0, L/2 - 3.2), (L/2 + 3.2, L)]
            for a, b in ends:
                f.box("paint", a, b, DEEP, 1.72, .38, .73, (0,))
                f.box("stone", a - .04, b + .04, 1.72, 1.84, .33, .79)
                for x in np.linspace(a + .36, b - .36, 4 if main else 2):
                    f.box("trim", x - .26, x + .26, .7, 1.71, .72, .82, (4,))
                barrier(f, [(a, 0), (a, .81), (b, .81), (b, 0)], 1.84)
            if main:
                for a, b in ((pitch*3, bays[6] - 3.2), (bays[6] + 3.2, L/2 - 6.05),
                             (L/2 + 6.05, bays[20] - 3.2), (bays[20] + 3.2, L - pitch*3)):
                    f.box("trim", a, b, 1.48, 1.56, .68, .77)
                    for x in np.linspace(a + .04, b - .04, round((b - a)/1.6) + 1):
                        f.box("trim", x - .035, x + .035, DEEP, 1.48, .69, .76, (0, 1))
                    barrier(f, [(a, .73), (b, .73)], 1.56)
        if side or not main:
            pediment(f, L/2, L/2 + .13)
        else:
            pediment(f, L/2, 5.65, True)
    f.sweep("trim", [(0, 6.36), (.075, 6.41), (.075, 6.53), (.18, 6.59), (.18, 6.74), (.14, 6.78), (0, 6.82)], 0, L)
    f.box("trim", 0, L, 10.07, 10.15, 0, .07, (4,))
    f.box("trim", 0, L, 13.75, 13.94, 0, .19, (4,))
    f.cornice("trim", -.12, L + .12, 14.27, 14.73, .32 if not rear else .21)
    # Run the coping behind the pediment so no dark line cuts across its apex.
    f.box("trim", -.09, L + .09, 16.85, 17.04, -.38, .11)
    f.box("slate", 0, L, 17.04, 17.09, -.38, .105)


def range_block(a, b, depth, count):
    axis = Front(m, a, b, np.array(a) + [0, -5])
    # Inset the walls just enough for the mouldings to meet the mapped perimeter.
    A, B = axis.a + .15*axis.along - .16*axis.out, axis.b - .15*axis.along - .16*axis.out
    D = depth - .31
    C, E = B - D*axis.out, A - D*axis.out
    centre = (A + C)/2
    f = Front(m, A, B, centre)
    facade(f, count)
    facade(Front(m, E, C, centre), count, rear=True)
    for p, q in ((A, E), (B, C)):
        facade(Front(m, p, q, centre), 3, side=True)
    L = f.length
    f.box("paint", .29, L - .29, DEEP, 16.86, -D + .29, -.29, (0,))
    # LiDAR has a long shallow ridge, falling to flat roofs at the ends.
    f.box("slate", .3, L - .3, 16.86, 16.93, -D + .3, -.3, (0,))
    if count == 27:
        f.sweep("slate", [(-.38, 16.92), (-D/2, 18.69), (.38 - D, 16.92)], 6.9, L - 6.9, ends=False)
        for x, direction in ((6.9, -1), (L - 6.9, 1)):
            t = [f.at(x, 16.92, -.38), f.at(x, 18.69, -D/2), f.at(x, 16.92, .38 - D)]
            m.add("slate", [t[::direction]])
        f.box("slate", 6.87, L - 6.87, 18.64, 18.76, -D/2 - .13, -D/2 + .13)
    else:
        for x in (.8, L - 1.7):
            f.box("stone", x, x + .9, 16.92, 17.54, -D/2 - 1.06, -D/2 + 1.06)
            f.box("slate", x - .07, x + .97, 17.54, 17.66, -D/2 - 1.14, -D/2 + 1.14)


def link(a, b):
    f = Front(m, a, b, np.array(a) + [0, -5])
    L = f.length
    for x in (.65, 1.6, 4.08, L - 4.08, L - 1.6, L - .65):
        column(f, x, -.76, .68, 5.4, .348)
        f.box("stone", x - .46, x + .46, DEEP, .68, -1.22, -.3, (0,))
    f.box("paint", -.25, L + .25, 5.4, 6.59, -1.55, .02)
    f.box("trim", -.26, L + .26, 6.59, 6.79, -1.65, .14)
    f.box("slate", -.24, L + .24, 6.79, 6.86, -1.58, .09)
    f.box("paint", -.18, L + .18, 6.86, 8.46, -.46, -.12)
    f.box("trim", -.25, L + .25, 8.46, 8.59, -.54, .015)
    for i in range(5):
        x = (i + .5)*L/5
        field = box(x - L/10, 6.86, x + L/10, 8.46)
        f.relief("paint", field.difference(box(x - .97, 7.18, x + .97, 8.15)), -.12, -.02, "holes")
        f.box("trim", x - 1.03, x + 1.03, 8.15, 8.23, -.07, .045, (4,))
    barrier(f, [(-.2, .14), (L + .2, .14), (L + .2, -1.65), (-.2, -1.65), (-.2, .14)], 6.86, 5.4)


range_block((-40.44, -1.78), (53.45, 16.64), 14.16, 27)
range_block((-67.22, -6.66), (-53.44, -3.85), 15.35, 3)
range_block((66.37, 18.94), (79.87, 21.49), 13.64, 3)
link((-53.44, -3.85), (-40.44, -1.78))
link((53.45, 16.64), (66.37, 18.94))
m.save(Path(__file__).with_suffix(".glb"))
