"""Blackfriars station and the surviving piers of its predecessor.

Plan dimensions in metres from 531700 E, 180000 N. Levels are above OD.
OSM gives the axes of the stone feet and the outlines of the concourses.
The DSM resolves the seven metre roof pitch and the 12.7 m column heads.
"""

import sys
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tower-bridge/models"))
from bridge import block, drum, loft, solid

IRON = {"steel": (0x99AEBD, .17, .57), "trim": (0xD0D5D3, .18, .5),
        "stone": (0xCFBFA4, 0, .85), "stone:foot": (0x807C69, 0, .9),
        "shadow": (0x414C54, .1, .68), "glass": (0x679696, .1, .34),
        "solar": (0x495463, .18, .47), "frame": (0x79878B, .19, .56)}
RED = {"iron": (0xB8524B, .12, .56), "rim": (0xA1473C, .13, .59),
       "cap": (0x514B43, .13, .7), "stone": (0xC9B99F, 0, .83),
       "stone:foot": (0x8A806B, 0, .86), "tide": (0x565C43, 0, .92)}
SIDES = (-1, 1)
PIERS = (610.6, 670.1, 733.3, 791.9)
OLD = ((-5.83, 610.30), (2.64, 610.45), (-5.82, 669.75), (2.60, 669.90),
       (-5.96, 732.44), (2.27, 732.52), (-6.14, 791.89), (2.01, 791.96))


def box(m, name, a, b, c, d, lo, hi, glazed=False):
    corners = [(x, h, -y) for h in (lo, hi) for x, y in ((a, c), (b, c), (b, d), (a, d))]
    m.hexa(name, corners, (2, 3, 4, 5) if glazed else ())
    if glazed:
        m.hexa("glass", corners, (0, 1))


def old_piers(m, far):
    for x, y in OLD:
        drum(m, "tide", x, y, [(2.71, -6.5), (2.71, 3.47)], 10 if far else 28)
        drum(m, "stone:foot", x, y, [(2.63, 3.47), (2.63, 4.05)], 8 if far else 24)
        # Four lobes. Looking along the river, the front shaft hides the rear one.
        for dx, dy in ((0, 1.26), (0, -1.26), (1.26, 0), (-1.26, 0)):
            u, v = x+dx, y+dy
            drum(m, "iron", u, v, [(.91, 4.05), (.91, 11.86)], 6 if far else 18)
            if not far:
                drum(m, "rim", u, v, [(1.19, 4.04), (1.2, 4.16), (1.13, 4.31),
                                       (.96, 4.46), (1.04, 4.55), (.93, 4.67)], 20)
                drum(m, "rim", u, v, [(.93, 11.28), (1.04, 11.38), (.99, 11.5),
                                       (1.22, 12.07), (1.42, 12.25)], 20)
                # Four scrolled brackets and an arched recess on each exposed face.
                for side in SIDES:
                    angle = np.arctan2(dy, dx) + side*np.pi/4
                    a, b = np.cos(angle), np.sin(angle)
                    f = Front(m, (u, v), (u-b, v+a), (u-a, v-b))
                    for k in SIDES:
                        f.sweep("iron", [(.78, 11.5), (.9, 11.63), (1.04, 11.83),
                                         (1.26, 11.97), (1.33, 12.08), (1.33, 12.21)],
                                k*.62-.115, k*.62+.115)
                    f.relief("iron", f.opening(0, .35, 11.52, 12.05, True, 6), .91, 1.04)
                    f.relief("rim", f.opening(0, .26, 11.52, 11.96, True, 6), 1.03, 1.06)
                    # A rosette at the centre of each flared casting.
                    for t in np.arange(6)*np.pi/3:
                        u0, v0 = .15*np.cos(t), 11.97+.15*np.sin(t)
                        petal = s.Point(u0, v0).buffer(.092, quad_segs=1)
                        f.relief("iron", petal, 1.12, 1.255)
                    f.relief("rim", s.Point(0, 11.97).buffer(.1, quad_segs=2), 1.17, 1.31)
                for mat, lo, hi, w in (("iron", 12.15, 12.51, 1.59), ("cap", 12.51, 12.7, 1.62)):
                    block(m, mat, [(u-w, v), (u, v-w), (u+w, v), (u, v+w)], lo, hi)
        if far:
            block(m, "rim", [(x-2.89, y), (x, y-2.89), (x+2.89, y), (x, y+2.89)], 11.82, 12.7)
    box(m, "stone", -8.85, -2.73, 550, 558.65, -6.4, 12.4)
    box(m, "stone:foot", -9.1, -2.48, 549.85, 558.9, 12.4, 13.12)

    # Back-to-back crest boards on the old south abutment, without arms.
    for q in SIDES:
        f = Front(m, (-5.79, 554.3), (-5.79, 555.3), (-5.79-q, 554.3))
        shield = s.Polygon([(-2.7, 13.1), (-2.25, 15.5), (-1.2, 16.6), (0, 16.95),
                            (1.2, 16.6), (2.25, 15.5), (2.7, 13.1)])
        solid(f, "rim", shield, 0, .59)
        if not far:
            f.relief("iron", shield.buffer(-.28), .57, .68)
            f.box("stone", -3.44, 4.57, 5.1, 5.52, 2.96, 3.32)
            for t in np.linspace(-4, 4, 13):
                f.box("stone", t-.17, t+.17, 11.8, 12.42, 3.01, 3.28)


def centre(y):
    return 25.35 - .004*(y-553)


def pier(m, y, far):
    x = centre(y)
    # Long granite cutwaters with a battered plinth and narrower ashlar cheeks.
    east = 49.5 if y == PIERS[-1] else x+14.6

    def ring(r):
        a = np.linspace(-np.pi/2, np.pi/2, 5 if far else 13)
        return [(u+q*r*np.cos(t), y+q*r*np.sin(t)) for u, q in ((east, 1), (x-14.4, -1)) for t in a]
    loft(m, "stone:foot", [(-6.5, ring(3.45)), (4.4, ring(3.45))])
    loft(m, "stone", [(4.4, ring(3.06)), (12.8, ring(3.06))])
    if not far:
        for lo, hi, r in ((3.9, 4.55, 3.65), (5.85, 6.13, 3.21),
                          (11.94, 12.18, 3.22), (12.42, 12.78, 3.39)):
            loft(m, "stone", [(lo, ring(r)), (hi, ring(r))])
        loft(m, "stone:foot", [(4.55, ring(3.58)), (5.9, ring(3.1))])


def span(m, a, b, far):
    # Measure the rise against the seven metre bays in the north arch photo.
    # Shorten the haunches above the bank paths and Blackfriars Passage.
    south, north = (7.9 if a == 552 else 4.9), (9.35 if b == 851 else 4.9)

    def level(y):
        t = (y-a)/(b-a)
        return south*(1-t) + north*t + (10.9-(south+north)/2)*4*t*(1-t)

    x = centre((a+b)/2)
    f = Front(m, (x, 0), (x, 1), (x-1, 0))
    base = [(y, level(y)) for y in np.linspace(a, b, 9 if far else 21)]
    if far:
        solid(f, "steel", s.Polygon([*base, (b, 12.77), (a, 12.77)]), -16.52, 16.52)
        # Dark recesses stand in for the open iron grid at viewing distance.
        for q in SIDES:
            face = Front(m, (x, 0), (x, 1), (x-q, 0))
            for end in (base, base[::-1]):
                points = [(y, min(h+1.22, 12.25)) for y, h in end[:4]]
                face.relief("frame", s.Polygon([*points, (points[-1][0], 12.4),
                                                (points[0][0], 12.4)]), 16.54, 16.54, "none")
        return

    def strip(points, lo, hi):
        return s.Polygon([(y, h+lo) for y, h in points] + [(y, h+hi) for y, h in reversed(points)])

    # Parallel ribs and transverse floor beams visible from the foreshore.
    inner = strip(base[::2], 0, 1.25)
    for d in np.linspace(-16.27, 16.27, 15)[1:-1]:
        solid(f, "steel", inner, d-.24, d+.24)
    for y in np.linspace(a+3, b-3, 17):
        f.box("shadow", y-.14, y+.14, level(y)+.7, level(y)+1.15, -16.28, 16.28)
    for q in SIDES:
        face = Front(m, (x, 0), (x, 1), (x-q, 0))
        solid(face, "steel", strip(base, 0, 1.22), 16.03, 16.52)
        for h in (0, 1.16):
            face.relief("trim", strip(base, h, h+.105), 16.49, 16.63)
        face.box("steel", a, b, 12.27, 12.69, 15.94, 16.69)
        face.box("shadow", a, b, 12.7, 12.89, 16.45, 16.75)
        # Narrow webs meet at chamfered corners. The openings get shorter
        # towards the crown, then taper out against the top flange.
        for i, y in enumerate(np.linspace(a+2.9, b-2.9, 39)):
            h = level(y)
            if not i % 3:
                face.box("trim", y-.066, y+.066, h+.05, h+1.22, 16.48, 16.63, (0, 1, 4))
            if h > 10.65:
                continue
            face.box("trim", y-.095, y+.095, h+1.17, 12.39, 16.03, 16.56, (0, 1))
            for z in (8.55, 10.42):
                if h+1.33 < z:
                    end = y+1.55 if y < (a+b)/2 else y-1.55
                    face.box("trim", *sorted((y, end)), z-.095, z+.095, 16.04, 16.57, (3, 5))
                    face.relief("trim", s.Polygon([(y-.31, z), (y, z+.31), (y+.31, z),
                                                   (y, z-.31)]), 16.58, 16.58, "none")


def canopy(m, far):
    # The two wings rise gently to a narrow central spine. The tips alternate
    # in plan and each panel bank faces south, with north lights between bays.
    box(m, "frame", 23.62, 25.87, 535.35, 880, 18.79, 20.42)
    for i in range(49):
        y = 535.4 + 7.03*i
        x = centre(y)
        w, v = (19.2, 17.85) if i % 2 == 0 else (17.85, 19.2)
        if far:
            top = np.array([(centre(n)+u, h, -n) for u, h, n in
                            ((-w, 18.85, y), (w, 18.85, y), (v, 20.08, y+7.03), (-v, 20.08, y+7.03))])
            bottom = top.copy()
            bottom[:, 1] = 18.33
            m.hexa("frame", [*bottom, *top], (1,))
            a, b, c, d = top
            j, k = .88*c+.12*b, .88*d+.12*a
            m.add("solar", [[a, b, j], [a, j, k]])
            m.add("frame", [[k, j, c], [k, c, d]])
            continue
        box(m, "glass", x-16.4, x+16.4, y-.1, y+.045, 18.68, 20.01)
        for q in SIDES:
            u = x+q*16.35
            drum(m, "trim", u, y+.24, [(.18, 13.25), (.18, 18.3), (.32, 18.74)], 6)
            m.hexa("frame", [(x+q*d, h+t, -n) for t in (-.2, 0)
                             for d, h, n in ((0, 19.18, y), (w, 18.81, y),
                                             (v, 19.85, y+7.03), (0, 20.4, y+7.03))])
            # Individual photovoltaic modules, with the silver bed showing
            # between them. Leave the last pair of strips clear at the hall.
            def panel(d, t):
                h = 19.18 + t*1.22 - d*(.37+.18*t)/(w+(v-w)*t)
                return (x+q*d, h+.065, -y-7.03*t)

            for j in range(8 if i == 48 else 9):
                for k in range(5):
                    d, t = 1.03+j*1.81, .045+k*.18
                    p, r, l, z = panel(d, t), panel(d+1.76, t), panel(d+1.76, t+.174), panel(d, t+.174)
                    m.add("solar", [[p, r, l], [p, l, z]] if q == 1 else [[p, l, r], [p, z, l]])


def platforms(m, far):
    for q in SIDES:
        f = Front(m, (25.35, 553), (24.04, 880), (25.35-q, 553))
        f.box("glass", -17, 327, 13.43, 16.45, 15.12, 15.76)
        f.box("shadow", -17, 327, 16.45, 17.08, 15.12, 15.76)
        f.box("steel", -17, 327, 13.26, 13.85, 15.71, 17.02)
        if far:
            for y in np.arange(-17.36, 327, 7.03):
                f.relief("trim", s.box(y-.25, 13.8, y+.25, 18.36), 16.52, 16.52, "none")
            continue
        for h in (14.06, 14.76):
            f.box("trim", -17, 327, h, h+.11, 16.82, 16.98)
        f.box("trim", -17, 327, 16.33, 16.46, 15.75, 15.86)
        f.box("trim", -17, 327, 12.94, 13.12, 16.47, 16.77)
        for y in np.arange(-17.36, 327, 7.03):
            f.box("steel", y-.21, y+.21, 12.36, 13.34, 16.43, 16.88, (0, 1, 4))
            f.box("trim", y-.23, y+.23, 18.47, 18.64, 0, 16.52)
            for t in (y, y+3.515):
                f.box("frame", t-.055, t+.055, 13.82, 14.79, 16.79, 16.94, (0, 1))
                f.box("frame", t-.055, t+.055, 13.48, 16.42, 15.69, 15.87, (0, 1, 4))
    if far:
        return
    for a, b in ((-15.2, -11.6), (-4.8, 2.6), (10.1, 15.2)):
        box(m, "frame", 25+a, 25+b, 535.5, 880, 13.42, 14.21)
    for x in (15.15, 18.55, 29.85, 33.25):
        for q in SIDES:
            u = x+q*.718
            box(m, "shadow", u-.08, u+.08, 519.5, 807 if x < 20 else 880, 13.44, 13.64)


def banks(m, far):
    # The station outline includes the two halls. Keep the lower storeys open
    # on the mapped passages, including the route through the south ticket hall.
    # At distance the hall walls stand in for the glazed bands below.
    box(m, "frame", -5.8, 7.75, 833.1, 881.15, 10.5, 18.31, glazed=far)
    box(m, "frame", 7.6, 49.1, 851, 880.1, 10.55, 13.48)
    box(m, "frame", 41, 49, 855.8, 896.2, 9.8, 18.44, glazed=far)
    block(m, "frame", [(21.8, 879.4), (41.2, 879.4), (41.2, 896), (50.5, 896),
                       (50.5, 913.3), (31.3, 913.3), (31.3, 906), (25.5, 903), (20.1, 903)], 10.52, 18.65)
    box(m, "glass", 21.5, 48.8, 892, 902, 18.64, 22.63)
    for a, b, c, d in ((-5.8, -3.25, 843, 871), (3, 6, 843, 870), (17, 21, 851, 870),
                       (41, 48.9, 852, 896), (23, 26, 853, 870), (22, 30, 880, 902), (40, 49, 895, 913)):
        box(m, "stone", a, b, c, d, 1, 10.6)
    block(m, "frame", [(9, 519.4), (34, 519.25), (36.4, 531.8), (42.25, 531.8),
                       (42, 552.1), (8.65, 552.1)], 10.15, 13.45)
    for a, b, c, d in ((9, 21.5, 519.5, 527.7), (9, 19, 530, 534), (40.5, 41.9, 532, 536),
                       (11.2, 18.3, 546, 551.8), (35, 38, 546, 551.8), (26.6, 28.5, 545, 552)):
        box(m, "stone", a, b, c, d, 1, 10.25)
    hall = [(42.1, 535.3), (51, 534.5), (61, 536.6), (66.3, 540.5), (68.7, 545),
            (68.2, 548.5), (64.4, 551.9), (59.8, 553.2), (50, 552.3), (42.1, 549.2)]
    block(m, "trim", hall, 8.87, 9.52)
    box(m, "glass", 43, 57, 536.7, 541, 2, 8.94)
    for a, b in ((-1.4, 8.8), (41.95, 53.35)):
        box(m, "frame", a, b, 549.25, 556, 10.15, 15.06)
    # Bearing beams tie the ribs to the end halls above the riverside walks.
    box(m, "frame", 8.6, 42.1, 550.2, 552.25, 7.82, 10.3)
    box(m, "frame", 7.55, 41.2, 850.8, 853.6, 9.28, 10.65)
    for x, y in ((11.1, 538), (22.3, 534.8), (39.1, 534.9)):
        box(m, "trim", x-1.72, x+1.72, y-1.26, y+1.26, 10.22, 18.93)
    box(m, "glass", 6, 9, 539.7, 545.7, 9.7, 10.26)
    box(m, "frame", 48.9, 52.15, 852.5, 857.2, 10.44, 14.61)
    if far:
        return
    # Glazed bands of the north hall, the stair enclosures over the Thames
    # Path and the rounded roof of the south entrance.
    for a, b, c, d, lo, hi in ((-5.8, 7.75, 833.1, 881.15, 11.53, 17.53),
                              (41, 49, 855.8, 896.2, 11.43, 17.63),
                              (-1.4, 8.8, 549.25, 556, 11.05, 14.4),
                              (41.95, 53.35, 549.25, 556, 11.05, 14.4)):
        for q in SIDES:
            y = c if q == -1 else d
            x = a if q == -1 else b
            for f in (Front(m, (a, y), (b, y), (x, y-q)), Front(m, (x, c), (x, d), (x-q, y))):
                f.box("glass", .32, f.width-.32, lo, hi, -.05, .12, (4,))
                f.box("trim", -.06, f.width+.06, hi+.3, hi+.52, -.06, .27)
                f.box("steel", .25, f.width-.25, lo-.17, lo, -.04, .24)
                for t in np.arange(.43, f.width-.27, 2.45):
                    f.box("trim", t-.065, t+.065, lo, hi, .11, .22, (0, 1, 4))
    for a, b in zip(hall, hall[1:]):
        f = Front(m, a, b, (53, 543))
        f.box("frame", 0, f.width, 8.93, 9.28, -.02, .16)
    for x, y in ((60, 539), (64, 542), (53, 550), (48, 548)):
        drum(m, "frame", x, y, [(.24, 2), (.24, 8.9)], 8)


def railway(m, far):
    for y in PIERS:
        pier(m, y, far)
    ends = (552, *PIERS, 851)
    for a, b in zip(ends, ends[1:]):
        span(m, a, b, far)
    # The eastern ledge widens beyond the third pier.
    block(m, "frame", [(8.65, 552), (42, 552), (41.15, 743), (49.33, 795.6),
                       (49.1, 851.1), (7.6, 851.1)], 12.54, 13.49)
    box(m, "frame", 40.9, 49.26, 795, 851, 11.85, 12.6)
    platforms(m, far)
    canopy(m, far)
    banks(m, far)


for name, build, e, n, palette in (("blackfriars-railway", railway, 25, 716, IRON),
                                    ("blackfriars-old-piers", old_piers, -2, 671, RED)):
    for far in (False, True):
        m = Model(palette)
        build(m, far)
        # Register the reference plan to the built OSTN15 outline (SW corner
        # 531706.93, 180552.41) rather than the uncorrected photo kit grid.
        for mat, parts in m.tris.items():
            if parts:
                m.tris[mat] = [np.concatenate(parts) + [-e-1.77, 0, n+.215]]
        m.save(Path(__file__).with_name(name + ("-far" if far else "") + ".glb"))
