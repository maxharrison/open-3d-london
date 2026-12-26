"""Grosvenor Bridge and its north approach over Grosvenor Road.

Distances along the railway run north from N177813. The three OSM pier
outlines give the pier centres and cap widths. Track level is from the EA
first return DSM. Steelwork proportions follow the side elevation in photo 04.
"""

from pathlib import Path

import numpy as np
from kit import Model, Wall

COLOURS = {"white": (0xE1E2E0, .1, .6), "steel": (0x868F97, .17, .63),
           "shadow": (0x41484C, .14, .75), "concrete": (0xA9A498, 0, .85),
           "tide": (0x787667, 0, .9), "ballast": (0x574F4B, 0, .94),
           "rail": (0xB6AC96, .2, .52), "red": (0x963B39, .12, .72)}
SUPPORTS = (-116.7, -59.5, -2.2, 54.95, 112.1)
SOUTH, NORTH = -139.95, 140.6
SIDES = (-1, 1)
# South and north offsets of the nine OSM running lines. The tenth bay is empty.
TRACKS = ((-22.4, -22.1), (-18.04, -17.73), (-12.06, -12.15),
          (-7.94, -7.66), (-3.11, -3.09), (2.79, 2.97),
          (7.66, 7.65), (12.35, 12.23), (16.81, 16.54))


def pier(m, s, far):
    # Round ends and a flared cap above the tidal staining.
    angles = np.linspace(-np.pi/2, np.pi/2, 4 if far else 13)

    def ring(r, h):
        return np.array([(q*(26.05+r*np.cos(a)), h, -s-q*r*np.sin(a))
                         for q in SIDES for a in angles])

    bottom = ring(3.32, -6.5)
    profile = (("tide", 3.32, 3.52), ("concrete", 3.32, 4.78)) if far else (
        ("tide", 3.32, .35), ("concrete", 3.18, 1.32), ("tide", 3.14, 1.4),
        ("concrete", 2.86, 2.78), ("tide", 3.51, 3.63), ("concrete", 3.08, 4.78))
    for material, r, h in profile:
        top = ring(r, h)
        a, b = np.roll(bottom, -1, 0), np.roll(top, -1, 0)
        m.add(material, np.concatenate((np.stack([bottom, a, b], 1), np.stack([bottom, b, top], 1))))
        bottom = top
    for points in (ring(3.32, -6.5)[::-1], top):
        m.add("concrete", [[points[0], a, b] for a, b in zip(points[1:], points[2:])])


def pier_head(f, s, q):
    # Raised landing and the guard rail around the rounded cutwater.
    x = q*26.05
    f.box("tide", s-1.92, s+1.92, 4.77, 5.31, x-1.25, x+1.25)
    f.box("concrete", s-1.22, s+1.22, 4.76, 5.48, q*24.43-.96, q*24.43+.96)
    run = [(s-1.64, 24), (s-1.64, 26.53), (s-1.06, 27.16),
           (s+1.06, 27.16), (s+1.64, 26.53), (s+1.64, 24)]
    for u, d in run:
        f.box("ballast", u-.052, u+.052, 4.76, 6.29, q*d-.052, q*d+.052, (0, 1))
    for (u, d), (v, e) in zip(run, run[1:]):
        for h in (5.77, 6.23):
            f.m.beam("tide", f.at(u, h, q*d), f.at(v, h, q*e), .1, .1, (0, 1, 0))
    f.box("steel", s-.81, s+.81, 9.13, 9.67, q*23.1-1.21, q*23.1+1.21)


def rib(f, a, b, x, far):
    count, width = (12, 50.58) if far else (24, 1.28)
    stations = np.linspace(a+3.28, b-3.28, count+1)
    heights = 8.62 - 5.05*np.linspace(-1, 1, count+1)**2
    for i in range(count):
        # Suppress both internal faces at each seam of the curved box.
        skip = ([0] if i else []) + ([1] if i < count-1 else [])
        corners = [f.at(stations[k], heights[k]+h, x+d) for k in (i, i+1)
                   for d, h in ((-width/2, 0), (width/2, 0), (width/2, 1.15), (-width/2, 1.15))]
        if far:
            # In the distance the shadowed inner ribs merge into one ceiling.
            skip.append(2)
            a0, a1, b0, b1 = (corners[j] for j in (0, 1, 4, 5))
            f.m.add("steel", [[a0, b0, b1], [a0, b1, a1]])
        f.m.hexa("white" if abs(x) > 23 or far else "steel", corners, skip)


def tracks(f):
    for start, end in TRACKS:
        for q in SIDES:
            f.m.beam("steel", f.at(SOUTH, 10.99, start+q*.718), f.at(NORTH, 10.99, end+q*.718),
                     .13, .16, (0, 1, 0))
        # Just the upper face of each sleeper breaks through the ballast.
        for s in np.arange(SOUTH+.35, NORTH, .74):
            x = start+(end-start)*(s-SOUTH)/(NORTH-SOUTH)
            a, b, c, d = [f.at(s+i, 10.915, x+j) for i, j in
                          ((-.135, -1.29), (-.135, 1.29), (.135, 1.29), (.135, -1.29))]
            f.m.add("shadow", [[a, b, c], [a, c, d]])
    for x in (-24.06, -15.17, -.3, 19.17, 23.8):
        f.box("steel", SOUTH, NORTH, 10.88, 11.05, x-.19, x+.19)


def deck(f, far):
    # A thin slab above the road keeps the 4.8 m bus envelope clear.
    # Split its top into bands in the distance so the tracks still show.
    if far:
        left = -25.32
        for x in [a+q*.718 for a, _ in TRACKS for q in SIDES]:
            f.box("shadow", SOUTH, NORTH, 10.38, 10.89, left, x-.27, (2, 4) if left > -25 else (2,))
            f.box("steel", SOUTH, NORTH, 10.38, 10.89, x-.27, x+.27, (2, 4))
            left = x+.27
        f.box("shadow", SOUTH, NORTH, 10.38, 10.89, left, 25.32, (4,))
    else:
        f.box("ballast", SOUTH, 112.1, 10.38, 10.89, -25.32, 25.32)
        f.box("ballast", 112.1, NORTH, 10.52, 10.89, -25.32, 25.32)
        for x in np.linspace(-24, 24, 21):
            f.box("steel", 114.15, 139.6, 10.38, 10.53, x-.21, x+.21, (1,))
        tracks(f)
    f.box("shadow", SOUTH+.14, -116.7, 9.18 if far else 9.46, 10.39, -25.27, 25.27)
    f.box("shadow", -116.7, 112.1, 9.65, 10.39, -25.27, 25.27)
    if far:
        return
    # Longitudinal beams and their cross frames over the riverside path.
    for d in np.linspace(-24, 24, 21):
        f.box("shadow", -136.65, -119.84, 9.18, 9.48, d-.13, d+.13, (1,))
    for s in (-134, -130, -126, -122):
        f.box("steel", s-.105, s+.105, 9.24, 9.47, -25.3, 25.3, (1,))


def edge(f, q, far):
    x = q*25.12
    # Projecting fascia, pale toe plate and the four horizontal handrails.
    for a, b, low in ((SOUTH+.03, -116.7, 9.46), (-116.7, 112.1, 9.69), (112.1, NORTH-.03, 10.38)):
        f.box("steel", a, b, low, 10.9, x-.29, x+.29)
    if far:
        f.box("steel", SOUTH, NORTH, 10.89, 12.15, x-.26, x+.26)
        return
    f.box("white", SOUTH+.01, NORTH-.01, 10.63, 10.95, x-.35, x+.35)
    f.box("white", -116.7, 112.1, 9.67, 9.8, x-.33, x+.33)
    for h in (11.24, 11.51, 11.78, 12.09):
        f.box("rail", SOUTH, NORTH, h-.054, h+.054, x-.06, x+.06)
    for s in np.linspace(SOUTH+.06, NORTH-.06, 135):
        f.box("rail", s-.06, s+.06, 10.93, 12.05, x-.08, x+.08, (0, 1))
    for a, b in ((SOUTH, -116.7), (112.1, NORTH)):
        for s in np.arange(a+.75, b, 1.8):
            f.box("white", s-.065, s+.065, 9.47 if a == SOUTH else 10.39, 10.67, x-.38, x+.38, (1,))
    # The fine grille reads as grey, with bright vertical strips in the sun.
    for u in np.arange(-116.5, 112, .3):
        a, b, c, d = [f.at(u+i*q, h, q*25.43) for i, h in
                      ((0, 9.8), (.105, 9.8), (.105, 10.63), (0, 10.63))]
        f.m.add("concrete", [[a, b, c], [a, c, d]])


def span(f, a, b, far):
    if far:
        # The simple soffit follows the bottom flanges across all ten bays.
        rib(f, a, b, 0, far)
    else:
        for x in np.linspace(-24.65, 24.65, 11):
            rib(f, a, b, x, far)
            f.box("shadow", a, b, 9.42, 9.66, x-.29, x+.29, (1,))
    for s in np.linspace(a, b, 17)[1:-1]:
        # Posts come down to the crown of each rib. At the middle the
        # cross girders sit directly on the arch.
        h = 9.77 - 5.05*((2*s-a-b)/(b-a-6.56))**2
        if not far:
            f.box("shadow", s-.15, s+.15, 9.31, 9.66, -25.18, 25.18, (1,))
        if h < (8.6 if far else 9.4):
            for x in ([-24.65, 24.65] if far else np.linspace(-24.65, 24.65, 11)):
                w = .25 if far else .115
                f.box("steel" if far else ("white" if abs(x) > 23 else "shadow"), s-w, s+w, h-.1, 9.68,
                      x-w, x+w, () if far else (0, 1))
        if far:
            continue
        for q in SIDES:
            # Folded blue-grey gussets and stiffeners on the outer girder.
            x = q*25.4
            f.box("white", s-.07, s+.07, 9.72, 10.68, x-.1, x+.1)
            if h < 9.4:
                f.m.hexa("shadow", [f.at(u, z, q*d) for u in (s-.1, s+.1)
                                   for d, z in ((24.5, 9), (24.82, 9), (25.46, 9.73), (24.5, 9.73))])
    if not far:
        # Centre seam with a pair of navigation light housings (04 and 15).
        mid = (a+b)/2
        for q in SIDES:
            x = q*25.44
            f.box("shadow", mid-.06, mid+.06, 8.65, 11.48, x-.065, x+.065)
            for offset in (-.35, .35):
                u = mid+offset
                f.box("shadow", u-.17, u+.17, 9.7, 10.02, x-.19, x+.19)
                f.box("rail", u-.095, u+.095, 9.77, 9.93, x+.19*q-.055, x+.19*q+.055)
        for s in np.linspace(a+4, b-4, 14):
            h = 8.62 - 5.05*((2*s-a-b)/(b-a-6.56))**2
            f.box("shadow", s-.11, s+.11, h+.72, h+.96, -24.55, 24.55)


def dolphin(f, x, far):
    # Each group in photos 06 to 09 has two raking piles and an upright.
    s = -90
    if far:
        for dx, ds in ((-1, -.7), (1, -.7), (0, 1)):
            f.box("red", s+ds-(1.76 if ds < 0 else .45), s+ds+.45, -6.5, 5.68, x+dx-.45, x+dx+.45)
        f.box("ballast", s-1.55, s+1.44, 5.64, 7.96, x-1.42, x+1.42)
        return
    angles = np.arange(16)*np.pi/8
    legs = []
    for dx, ds in ((-1, -.65), (1, -.65), (0, 1)):
        def centre(h):
            return f.at(s+ds+(.16*(h-7.95) if ds < 0 else 0), h, x+dx)

        legs.append((centre(5.83), centre(7.51)))
        for material, lo, hi, r in (("red", -6.5, 5.68, .42), ("ballast", 5.63, 7.97, .46),
                                     ("shadow", 5.56, 5.69, .47), ("tide", 7.91, 8.02, .47)):
            ring = np.stack((r*np.cos(angles), np.zeros(16), -r*np.sin(angles)), axis=1)
            lower, upper = ring+centre(lo), ring+centre(hi)
            a, b = np.roll(lower, -1, 0), np.roll(upper, -1, 0)
            f.m.add(material, np.concatenate((np.stack([lower, a, b], 1), np.stack([lower, b, upper], 1))))
            f.m.add(material, [[upper[0], u, v] for u, v in zip(upper[1:], upper[2:])])
        # Long patches of exposed metal below the collars and a faded white
        # stripe on one pile, as seen from Battersea in photos 06 to 08.
        for i in range(16):
            h = 5.4 - (i*7+int(dx)*3) % 13*.095
            strip = []
            for j, z in ((i, h), (i+1, h-.13), (i+1, 5.62), (i, 5.62)):
                t = j*np.pi/8
                strip.append(centre(z)+[.433*np.cos(t), 0, -.433*np.sin(t)])
            f.m.add("ballast", [strip[:3], [strip[0], strip[2], strip[3]]])
        if dx == 1:
            for i in (12, 13):
                strip = [centre(z)+[.444*np.cos(t), 0, -.444*np.sin(t)] for t, z in
                         ((angles[i], 3.98), (angles[i+1], 4.1), (angles[i+1], 5.5), (angles[i], 5.5))]
                f.m.add("concrete", [strip[:3], [strip[0], strip[2], strip[3]]])
    for (a, b), (c, d) in zip(legs, legs[1:]+legs[:1]):
        for p, r in ((a, c), (b, d), (a, d)):
            axis = (r-p)/np.linalg.norm(r-p)
            side = np.cross(axis, [0, 1, 0])
            side /= np.linalg.norm(side)
            t = np.arange(8)*np.pi/4
            ring = .17*(np.cos(t[:, None])*side + np.sin(t[:, None])*np.cross(axis, side))
            for u, v in zip(ring, np.roll(ring, -1, 0)):
                f.m.add("ballast", [[p+u, p+v, r+v], [p+u, r+v, r+u]])


def build(m, far):
    f = Wall(m, (0, 0), (0, 1), (-1, 0))
    deck(f, far)
    # Recess the walls behind the exposed deck ends. Leave the edge of
    # the Arches Lane pavement free at the south-east corner.
    for a, b, end in ((SOUTH+.09, -136.6, 24.15), (-119.9, -113.3, 25.3),
                       (108.75, 114.2, 25.3), (139.55, NORTH-.09, 25.3)):
        f.box("concrete", a, b, -6.5, 10.54, -25.3, end)
        if not far:
            f.box("tide", a-.06, b+.06,
                  8.91 if a < 0 else 9.91, 9.45 if a < 0 else 10.36, -25.36, end+.06)
    for q in SIDES:
        edge(f, q, far)
    for x in (41, 75):
        dolphin(f, x, far)
    for s in SUPPORTS[1:-1]:
        pier(m, s, far)
        if not far:
            for q in SIDES:
                pier_head(f, s, q)
        for x in ([-23, 0, 23] if far else np.linspace(-23, 23, 11)):
            f.box("tide", s-.63, s+.63, 4.75, 9.7, x-1.04, x+1.04)
    for a, b in zip(SUPPORTS, SUPPORTS[1:]):
        span(f, a, b, far)


for far in (False, True):
    m = Model(COLOURS)
    build(m, far)
    # OSM west edge runs 4.59 m west in 252.45 m north. The offset includes 1.7 m to the west, because
    # the sizes above were read from outlines that were converted without the survey grid.
    c, t = .999835, .01818
    for name, parts in m.tris.items():
        if parts:
            m.tris[name] = [np.concatenate(parts) @ [[c, 0, -t], [0, 1, 0], [t, 0, c]] + [-1.6, 0, .15]]
    path = Path(__file__)
    m.save(path.with_name(path.stem + ("-far" if far else "") + ".glb"))
