"""Cannon Street Railway Bridge. Across east and along north in the frame
of the four OSM pier outlines. Heights are metres OD. The LiDAR track bed
is at 13.8 to 14 m, rising to 15 m on the station platforms."""

from pathlib import Path

import numpy as np
from kit import Model, Wall

MATERIALS = {"screen": (0x858E74, .12, .73), "girder": (0xDBD9BF, .15, .69),
             "stone": (0xBBB3AA, 0, .88), "shaft": (0xAEAB89, .04, .81),
             "tide": (0x736F53, 0, .93), "iron": (0x393939, .2, .67),
             "steel": (0xACAFAD, .25, .6), "ballast": (0x70665F, 0, .94)}
PIERS = (-67.35, -22.3, 22.9, 68.05)
# The outer walkways spread apart where the tracks fan into the station.
WEST = [(-15.66, -128.28), (-17.44, -122.29), (-20.4, -121.93),
        (-19.5, -70.3), (-19.46, 65), (-20.48, 71.58), (-24.86, 106.99)]
EAST = [(20.93, -127.62), (19.05, -106.26), (19.3, 26), (19.5, 53.04),
        (20.96, 71.15), (37.28, 108.81)]


def block(m, name, ring, lo, hi, top=None):
    m.prism(name, ring, lo, hi, top)
    bottom = m.tris[top or name][-1][:, ::-1].copy()
    bottom[..., 1] = lo
    m.add(name, bottom)


def box(m, name, x0, x1, y0, y1, lo, hi):
    m.hexa(name, [(x, h, -y) for h in (lo, hi)
                  for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))])


def column(m, x, y, far):
    # Six shafts per row in photo 10. Scale the haunch and the drum from
    # the shaft diameter and the 6.3 m wide crosshead in photos 00 and 09.
    outer = abs(x) > 15
    n = (8 if outer else 6) if far else 20
    a = (np.arange(n)+.5)*2*np.pi/n

    def ring(radius, h, angle=a):
        return np.column_stack((x+radius*np.cos(angle), np.full(len(angle), h), -y-radius*np.sin(angle)))

    def join(name, low, high):
        b, c = np.roll(low, -1, 0), np.roll(high, -1, 0)
        m.add(name, np.concatenate((np.stack((low, b, c), 1), np.stack((low, c, high), 1))))

    base, neck, cap = ring(1.98, -6.5), ring(1.98, 4.94), ring(3.02, 8.04)
    foot = ring(1.98, 3.45 if far else 1.25)
    if far:
        if outer:
            join("tide", base, foot)
        join("shaft", foot if outer else base, neck)
    else:
        join("tide", base, foot)
        # A narrow land between each pair of concave flutes. Fade each
        # groove into the round lower casing just above the high water mark.
        angles = (a[:, None] + [0, .05, .182]).ravel()
        radii = np.tile([1.98, 1.98, 1.835], n)
        low = ring(radii, 1.49, angles)
        high = ring(radii, 4.91, angles)
        tide = ring(radii, 3.46+.11*np.sin(angles*7+x), angles)
        join("tide", low, tide)
        join("shaft", tide, high)
        for row, ends, flip in ((foot, low, False), (neck, high, True)):
            for i in range(n):
                p, q = row[i], row[(i+1)%n]
                u, v, w = ends[i*3:i*3+3]
                t = np.array([[p, v, u], [p, w, v], [p, q, w], [q, ends[(i*3+3)%len(ends)], w]])
                m.add("shaft" if flip else "tide", t[:, ::-1] if flip else t)
        if outer:
            for h in (.25, 1.12, 4.03):
                join("tide" if h < 2 else "shaft", ring(2.015, h), ring(2.015, h+.16))
    shoulder = ring(3.02, 5.98)
    join("stone", neck, shoulder)
    join("stone", shoulder, cap)
    for row, name in ((base[::-1], "tide" if outer or not far else "shaft"), (cap, "stone")):
        m.add(name, [[row[0], row[i], row[i+1]] for i in range(1, n-1)])
    if far:
        return
    # Cast pads on the concrete casing and raised joints on the quarter lines.
    for i in range(4):
        d = i*np.pi/2
        w = Wall(m, (x, y), (x+np.cos(d), y+np.sin(d)), (x-np.sin(d), y+np.cos(d)))
        w.box("stone", -.078, .078, 5.97, 8, 2.94, 3.04, (0, 1, 4))
        if outer or i%2 == 0:
            for u in (-.64, .64):
                w.box("stone", u-.24, u+.24, 6.83, 7.31, 2.78, 3.015, (4,))


def railing(w, a, b, h, d):
    for rise in (.55, 1.07):
        w.box("steel", a, b, h+rise, h+rise+.1, d-.05, d+.05)
    for u in np.linspace(a+.06, b-.06, round((b-a)/2.55)+1):
        w.box("steel", u-.055, u+.055, h, h+1.1, d-.055, d+.055, (0, 1))


def pier(m, y, far):
    for x in (-16.8, -10.08, -3.36, 3.36, 10.08, 16.8):
        column(m, x, y, far)
    box(m, "steel", -20.43, 20.43, y-3.08, y+3.08, 8, 9.02)
    box(m, "iron", -17.65, 17.65, y-1.6, y+1.6, 8.99, 11.35)
    for side in (-1, 1):
        if far:
            box(m, "screen", side*18.85, side*20.45, y-3.1, y+3.1, 9, 15.24)
            continue
        box(m, "screen", side*17.52, side*20.45, y-3.1, y+3.1, 9, 13.65)
        box(m, "screen", side*19.09, side*20.45, y-3.1, y+3.1, 13.65, 15.24)
        w = Wall(m, (0, y), (1, y), (0, y-side))
        railing(w, -17.58, 17.58, 9.01, 2.95)
        for u in np.arange(-16, 17, 3.2):
            w.box("ballast", u-.064, u+.064, 8.05, 9, 3.06, 3.16, (4,))
        w = Wall(m, (0, y), (0, y+1), (-side, y))
        w.box("girder", -3.12, 3.12, 13.28, 13.39, 20.42, 20.54)
        for u in np.linspace(-3, 3, 29):
            w.box("screen", u-.055, u+.055, 9.06, 15.19, 20.44, 20.51, (0, 1, 4))


def signals(w, u):
    # Hanging navigation light cage at midspan.
    w.box("iron", u-1.08, u+1.08, 10.59, 10.73, -1.38, .57)
    for x in (u-.94, u+.94):
        w.box("steel", x-.065, x+.065, 10.7, 13.4, .14, .27)
        w.box("steel", x-.062, x+.062, 10.72, 11.83, -1.2, -1.07)
        for h in (11.17, 11.72):
            w.box("steel", x-.055, x+.055, h, h+.1, -1.17, .23)
    for h in (11.17, 11.72):
        w.box("steel", u-.96, u+.96, h, h+.1, .16, .27)
    w.box("iron", u-.7, u+.7, 10.76, 11.58, .24, .49)
    for x in (u-.34, u+.34):
        w.box("shaft", x-.115, x+.115, 11.04, 11.27, .48, .56)


def girder(w, far):
    length = w.length
    # Walkway, closed corrugated parapet and a recessed plate girder.
    w.box("screen", -.04, length+.04, 13.18, 15.12, -.55 if far else -.17, .02)
    if far:
        return
    w.box("iron", -.04, length+.04, 13.04, 13.23, -1.95, 0)
    w.box("girder", -.04, length+.04, 10.55, 13.15, -1.94, -1.39)
    w.box("ballast", 0, length, 10.55, 10.68, -2, -1.22)
    w.box("steel", 0, length, 15.09, 15.2, -.2, .053)
    if length > 15:
        w.box("steel", 0, length, 14.2, 14.31, -.32, -.17)
    for u in np.arange(.35, length, 1.2):
        w.box("screen", u-.053, u+.053, 13.22, 15.08, .01, .084, (0, 1, 4))
    for u in np.linspace(.2, length-.2, round(length/1.95)+1):
        w.box("girder", u-.067, u+.067, 10.66, 13.08, -1.41, -1.23, (0, 1, 4))
        w.box("girder", u-.085, u+.085, 12.91, 13.07, -1.39, -.055, (1,))
        w.m.beam("girder", w.at(u, 10.94, -1.32), w.at(u, 13, -.12),
                 .155, .155, (w.along[0], 0, -w.along[1]))


def railway(m, far):
    # Platform ends and track centres from the OSM platforms and switches.
    for a, b, u, k, v, r in ((24, 107.28, -10.24, -11.9, -9.83, 2.22), (23.4, 107.55, -.63, -1.21, 1.7, 1.88),
                          (54.8, 107.95, 8.62, 9.92, 12.68, 1.85), (54.9, 108.26, 17.62, 19.23, 22.64, 1.69)):
        mid = (a+b)/2
        edge = [(u-1, a), (k-r, mid), (v-r, b), (v+r, b), (k+r, mid), (u+1, a)]
        block(m, "stone", edge, 13.62, 14.9)
        if not far:
            for side in (-1, 1):
                for p, q in zip(edge[::side][:2], edge[::side][1:3]):
                    w = Wall(m, p, q, (k, mid))
                    w.box("steel", 0, w.length, 14.85, 14.95, -.25, .05)
    tracks = [[(-127.9, -10.1), (-97, -13.9), (-64, -12.3), (-14, -9.5), (13, -10.9),
               (34, -14.4), (62, -15.65), (107.2, -14.1)],
              [(-127.8, -.2), (-95, -4.15), (-14, -9.5)],
              [(-127.8, 4.7), (-108, 1.3), (-31, -3.5), (23, -7), (66, -8.5), (107.3, -5.6)],
              [(-127.7, 9.5), (-108, 5), (-27, -.2), (23, -3.6), (52, -5.2), (72, -4.8), (107.4, -2.25)],
              [(-27, -.2), (23, 2.6), (67, 2.2), (107.6, 5.17)],
              [(-127.6, 14), (-92, 9), (-7, 7.7), (36, 7), (55, 5.6), (69, 5.7), (107.8, 8.62)],
              [(-127.5, 17.5), (-105, 13.5), (-62, 11.9), (-12, 11.1), (4, 10.3), (36, 10.3),
               (54, 11.3), (108, 16.09)], [(-12, 11.1), (29, 14.1), (55, 14.9), (108, 19.54)]]
    if far:
        # Broad bands set into the ballast keep the track fan visible from the air.
        for line in tracks:
            a, b, c = line[0], line[len(line)//2], line[-1]
            strip = [(x-.53, y) for y, x in (a, b, c)]+[(x+.53, y) for y, x in (c, b, a)]
            block(m, "iron", strip, 13.13, 13.72)
        return
    crossovers = [[(-64, -12.3), (-96, -10.4), (-127.8, -5.1)], [(-31, -3.5), (13, -10.9)],
                  [(-84, -.5), (-50, 1.1)], [(-84, 3.1), (-50, -2.4)], [(-62, 8.5), (-27, 11.5)],
                  [(-62, 11.9), (-27, 8)], [(4, 10.3), (36, 7)], [(4, 7.4), (36, 10.3)]]
    for line in tracks+crossovers:
        for (a, u), (b, v) in zip(line, line[1:]):
            w = Wall(m, (u, a), (v, b), (u-1, a))
            for d in (-.718, .718):
                w.box("steel", -.02, w.length+.02, 13.705, 13.87, d-.07, d+.07)
            if line in tracks or line == crossovers[0]:
                for i in np.arange(.36, w.length, .76):
                    w.box("iron", i-.14, i+.14, 13.68, 13.72, -1.25, 1.25, (0, 2, 3, 4, 5))


def build(m, far):
    if far:
        # Allow for the shadow of the omitted walkway on the girder web.
        m.materials["girder"] = (0xB2B39F, .15, .69)
        block(m, "girder", WEST+EAST[::-1], 10.55, 13.68, "ballast")
    else:
        ring = [(x+1.7, y) for x, y in WEST]+[(x-1.7, y) for x, y in EAST[::-1]]
        block(m, "iron", ring, 11.27, 13.24)
        block(m, "ballast", WEST+EAST[::-1], 13.2, 13.68)
        for x in np.linspace(-16.6, 16.6, 17):
            box(m, "iron", x-.15, x+.15, -126, 106.9, 10.61, 11.31)
            box(m, "ballast", x-.36, x+.36, -126, 106.9, 10.55, 10.7)
        for y in np.arange(-113, 106, 6.5):
            box(m, "iron", -17.9, 17.8, y-.14, y+.14, 10.75, 11.3)
    railway(m, far)
    for edge in (WEST, EAST):
        for a, b in zip(edge, edge[1:]):
            w = Wall(m, a, b, (0, a[1]) if b[1]-a[1] > 1 else (0, 0))
            girder(w, far)
            if not far:
                if a != edge[0]:
                    # Close the recessed web at the bends in the walkway.
                    w.box("girder", -.39, .39, 10.56, 13.05, -1.88, -1.37)
                for y in (-88, -44.8, .3, 45.5, 87):
                    if a[1] < y < b[1]:
                        signals(w, (y-a[1])/w.along[1])
    for y in PIERS:
        pier(m, y, far)
    # The north seat laps the station base. The west half of the south
    # seat rests on the existing building, leaving its river front clear.
    block(m, "ballast", [(-24.6, 105.9), (36.6, 107.6), (37.27, 108.8),
                         (-24.85, 106.98)], 8.2, 11.46)
    block(m, "ballast", [(-15.6, -128.22), (-.32, -127.9), (-.32, -126.6),
                         (-15.9, -126.95)], 6.1, 11.46)
    block(m, "ballast", [(-.34, -127.88), (20.88, -127.59), (20.7, -126.3),
                         (-.34, -126.62)], -1, 11.46)
    if not far:
        # Stone coping and the courses of the viaduct abutment.
        for h in (4.65, 7.5, 10.12):
            box(m, "stone", .54, 20.64, -126.58, -126.12, h, h+.18)
        for x in (1, 7.35, 13.7, 20.05):
            box(m, "ballast", x-.42, x+.42, -126.75, -125.92, 2.1, 10.46)
            box(m, "stone", x-.56, x+.56, -126.8, -125.81, 9.77, 10.13)
        for x in (-17.35, 17.2):
            for y in (-105, -76, -49, -26, -4, 24, 47, 72, 97):
                if x > 0 and y > 40:
                    continue
                box(m, "steel", x-.074, x+.074, y-.074, y+.074, 13.66, 20.54)
                box(m, "steel", x-.62, x+.62, y-.2, y+.2, 20.49, 20.7)
                box(m, "iron", x-.52, x+.52, y-.19, y+.19, 20.39, 20.5)
        # Platform light standards and the pale screen on the eastern edge.
        for x, y in ((-11.9, 57), (-10.8, 83), (-1.14, 56), (.46, 85), (9.9, 80), (13, 102)):
            box(m, "steel", x-.09, x+.09, y-.09, y+.09, 14.85, 19.48)
            box(m, "steel", x-.92, x+.92, y-.21, y+.21, 19.4, 19.65)
        w = Wall(m, (18.85, 55), (24.56, 108.25), (0, 85))
        w.box("steel", 0, w.length, 14.03, 16.03, -.14, .06)
    for x, y in ((-15.75, 4.55), (15.3, -15.55)):
        box(m, "steel", x-1.24, x+1.24, y-4.72, y+4.72, 13.63, 16.65)
        if not far:
            box(m, "ballast", x-1.33, x+1.33, y-4.81, y+4.81, 16.59, 16.78)
            for side in (-1, 1):
                w = Wall(m, (x, y), (x, y+1), (x-side, y))
                w.box("ballast", -3.65, -2.6, 13.7, 15.86, 1.23, 1.33)
                for u in (.26, 2, 3.74):
                    w.box("iron", u-.52, u+.52, 15.12, 15.65, 1.23, 1.33)


for far in (False, True):
    model = Model(MATERIALS.copy())
    build(model, far)
    # OSM way 96718195 in the build's OSTN15 grid. Local (0,0) is
    # 532519.221, 180551.791. Positive glTF Z points south.
    t = .282
    c = np.sqrt(1-t*t)
    for name, parts in model.tris.items():
        if parts:
            model.tris[name] = [np.concatenate(parts) @ [[c, 0, t], [0, 1, 0], [-t, 0, c]] + [.221, 0, .209]]
    path = Path(__file__)
    model.save(path.with_name(path.stem + ("-far" if far else "") + ".glb"))
