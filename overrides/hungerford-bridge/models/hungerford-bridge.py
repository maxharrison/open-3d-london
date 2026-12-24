"""Hungerford railway bridge. Brunel's towers fix the 51.4 m span spacing.
LiDAR puts the track near 12.6 m, the chords at 16 m and the crowns at 21 m."""

import numpy as np

from thames import BRICK, IRON, SIDES, bar, box, save, tube

COLOURS = {"iron": (0x40575A, .24, .55), "edge": (0x738789, .2, .55),
           "shadow": (0x2B3638, .18, .7), "brick": (0x965642, 0, .87),
           "stone": (0xB9AB94, 0, .81), "base": (0x736F66, 0, .9),
           "ballast": (0x726C64, 0, .9), "rail": (0xA6ACAE, .38, .45)}
SPANS = (-158, BRICK[0], *IRON[:3], BRICK[1], IRON[3], 188.6)


def arch(m, mat, x, y, h, inside, outside, depth, count=16):
    angles = np.linspace(0, np.pi, count+1)
    for a, b in zip(angles, angles[1:]):
        m.hexa(mat, [(x+r*np.cos(t), d, h+r*np.sin(t)) for d in (y-depth/2, y+depth/2)
                     for r, t in ((inside, a), (outside, a), (outside, b), (inside, b))])


def brunel(m, x, far):
    box(m, "base", x-4.1, x+4.1, -17.65, 16.55, -6.5, 3.21)
    box(m, "brick", x-3.8, x+3.8, -17.2, 16, 3.2, 10.85)
    box(m, "stone", x-4, x+4, -17.6, 16.45, 10.5, 11.7)
    for q in SIDES:
        y = -.58 + q*16.1
        box(m, "brick", x-3.3, x+3.3, y-.86, y+.86, 11.68, 17.75)
        box(m, "stone", x-3.55, x+3.55, y-1.05, y+1.05, 17.45, 18.06)
        tube(m, "stone" if far else "brick", (x, y-.76, 18), (x, y+.76, 18), 2.76, 10 if far else 32)
        if far:
            continue
        # The scroll-ended coping, inset lunette and the framed blind panel (photo 16).
        arch(m, "stone", x, y, 18.02, 2.37, 2.89, 1.78)
        for side in SIDES:
            d = y + side*.77
            arch(m, "stone", x, d, 18.4, 1.54, 1.69, .15)
            box(m, "stone", x-1.7, x+1.7, d-.085, d+.085, 18.28, 18.43)
            for z in (12.58, 16.25):
                box(m, "stone", x-2.14, x+2.14, d-.19, d+.19, z, z+.18)
            for j in SIDES:
                u = x+j*2.05
                box(m, "stone", u-.09, u+.09, d-.19, d+.19, 12.75, 16.25)
        for j in SIDES:
            u = x+j*2.72
            tube(m, "stone", (u, y-.92, 18.34), (u, y+.92, 18.34), .36)
            for i in range(13):
                z = 11.72+i*.395
                w = .43 if i % 2 else .79
                box(m, "stone", *sorted((x+j*3.36, x+j*(3.36-w))), y-.93, y+.93, z, z+.37)
        for z, w, d, size in ((16.88, 3.4, .97, .13), (17.27, 3.46, 1, .22),
                              (17.58, 3.66, 1.13, .12), (17.91, 3.75, 1.21, .16)):
            box(m, "stone", x-w, x+w, y-d, y+d, z, z+size)
        # Deep shadow of the bricked-up arch below the corbel table.
        d = -.6+16.65*q
        box(m, "base", x-1.38, x+1.38, d-.11, d+.11, 3.2, 7.86)
        tube(m, "base", (x, d-.13, 7.8), (x, d+.13, 7.8), 1.38, 20)
        arch(m, "stone", x, d, 7.8, 1.35, 1.87, .47)
        for j in SIDES:
            for i in range(10):
                z = 3.21+.46*i
                for u in (x+1.61*j, x+3.52*j):
                    box(m, "stone", u-.28, u+.28, d-.25, d+.25, z, z+.433)
        for u in np.linspace(x-3.62, x+3.62, 11):
            box(m, "stone", u-.19, u+.19, d-.44, d+.44, 10, 10.72)
        box(m, "stone", x-4.15, x+4.15, d-.64, d+.64, 11.32, 11.71)


def tracks(m):
    # OSM centre lines at the switches. The two outer approach lines merge.
    lines = [[(-158, -12.8), (-97, -12.2), (-45, -11.8), (87, -12.6), (188.6, -12.1)],
             [(-158, -5), (-125, -8.7), (-97, -9), (-45, -8.2), (87, -9), (188.6, -8.5)],
             [(-158, -.9), (-125, -4.8), (-45, -3.9), (87, -4.3), (188.6, -3.4)],
             [(-158, 5.4), (-125, 3.2), (-50, 3.3), (14, 5.7), (188.6, 5.4)],
             [(-158, 9), (-125, 6.1), (-68, 6.4), (-15, 8.7), (71, 9.03), (188.6, 8.9)],
             [(-158, 16.5), (-125, 12.4), (-81, 12.5), (-15, 8.7)]]
    for line in lines:
        for (a, u), (b, v) in zip(line, line[1:]):
            for q in SIDES:
                bar(m, "rail", (a, u+q*.718, 12.47), (b, v+q*.718, 12.47), .17, .11)
            for x in np.arange(a+.32, b, .75):
                y = u + (v-u)*(x-a)/(b-a)
                # Only the tops of the sleepers show above the ballast.
                p, r, s, t = [(x+i, y+j, 12.384) for i, j in
                              ((-.14, -1.28), (.14, -1.28), (.14, 1.28), (-.14, 1.28))]
                m.add("shadow", [[p, r, s], [p, s, t]])
    for a, b, u, v in ((-97, -45, -12.2, -8.2), (-97, -45, -9, -11.8),
                       (-68, -5, 6.4, 5.34), (14, 71, 5.7, 9.03), (14, 71, 8.82, 5.59)):
        for q in SIDES:
            bar(m, "rail", (a, u+q*.718, 12.476), (b, v+q*.718, 12.476), .17, .11)


def girder(m, a, b, y0, y1, far):
    outer = abs(y0) > 10
    side = np.sign(y0)
    for z in (12.08, 15.86):
        bar(m, "iron", (a, y0, z), (b, y1, z), .69, .63)
        if not far:
            for h in (z-.31, z+.31):
                bar(m, "iron", (a, y0, h), (b, y1, h), .105, .77)
    if not far and outer:
        bar(m, "iron", (a, y0, 11.45), (b, y1, 11.45), .64, .64)
        bar(m, "edge", (a, y0, 13.08), (b, y1, 13.08), .1, .12)
    if far:
        if outer:
            # One continuous folded band keeps the dark tooth pattern at 1 km.
            n = round((b-a)/6.35)
            def end(k):
                return a+(b-a)*k/n, y0+(y1-y0)*k/n, 12.22 if k%2 else 15.72

            for i in range(n):
                m.hexa("iron", [(x, y+d, z+h) for x, y, z in (end(i), end(i+1))
                                for d, h in ((-.25, -.37), (.25, -.37), (.25, .37), (-.25, .37))],
                       ([0] if i else []) + ([1] if i < n-1 else []))
        return
    count = round((b-a)/3.37)
    for i in range(count):
        u, v = a+(b-a)*i/count, a+(b-a)*(i+1)/count
        j, k = y0+(y1-y0)*i/count, y0+(y1-y0)*(i+1)/count
        # The diagonals pass either side of the pinned joint.
        bar(m, "iron", (u, j+.09, 12.3), (v, k+.09, 15.65), .21, .16)
        bar(m, "edge" if not outer else "iron", (u, j-.09, 15.65), (v, k-.09, 12.3), .21, .16)
        bar(m, "iron", (u, j, 12), (u, j, 16), .15, .4)
        if outer:
            d = j + side*.37
            for h in (12.09, 15.86):
                theta = np.arange(6) * (-side*np.pi/3)
                rim = [(u+.14*np.cos(t), d-side*.06, h+.14*np.sin(t)) for t in theta]
                m.add("edge", [[p, r, (u, d+side*.16, h)] for p, r in zip(rim, rim[1:]+rim[:1])])
            m.hexa("iron", [(u+w, e, z) for e in (d-.052, d+.052)
                            for w, z in ((-.16, 10.82), (.16, 10.82), (.41, 12.4), (-.41, 12.4))])
            # Three rivet heads on each foot plate, above the projecting crossbeam.
            for dx, z in ((-.18, 11.77), (.18, 11.77), (0, 11.33)):
                face = [(u+dx+du, d+side*.055, z+dz) for du, dz in
                        ((-.05, 0), (0, -.05), (.05, 0), (0, .05))]
                ring = face if side < 0 else face[::-1]
                m.add("edge", [ring[:3], [ring[0], ring[2], ring[3]]])
            if side > 0:
                box(m, "shadow", u-.16, u+.16, -15.94, j+.29, 10.78, 11.37)


def build(m, far):
    # The station throat widens to take the diverging lines over the Embankment.
    stations = (SPANS[0], SPANS[1], SPANS[-1]) if far else SPANS
    if not far:
        tracks(m)
    for a, b in zip(stations, stations[1:]):
        ya, yb = (21.6 if a == -158 else 15.15), 15.15
        m.hexa("ballast", [(x, y, z) for z in (10.78 if far else 11.25, 12.37)
                           for x, y in ((a, -15.88), (b, -15.88), (b, yb-.16), (a, ya-.16))])
        for y0, y1 in ((-15.7, -15.7), (ya-.3, yb-.3), (1.28 if a == -158 else -.5, -.5)):
            girder(m, a, b, y0, y1, far)
    for x in BRICK:
        brunel(m, x, far)
    for x in IRON:
        for y in (-15.35, -2.48, 1.45, 14.57):
            tube(m, "iron", (x, y, -6.5), (x, y, 11.47), 1.76, 7 if far else 16, 1.58)
            if not far:
                for z, radius, h in ((3.42, 1.77, .22), (6.17, 1.74, .15),
                                     (9.67, 1.77, .22), (10.26, 2.03, .49), (10.76, 2.26, .32)):
                    tube(m, "edge", (x, y, z), (x, y, z+h), radius, 12)
        for y in (-15.7, -.5, 14.85):
            box(m, "iron", x-1.15, x+1.15, y-.48, y+.48, 11.4, 16.2)
    box(m, "brick", -161.5, -158, -16, 21.6, 3.5, 11.32)
    box(m, "stone", -161.7, -157.98, -16.1, 21.68, 10.88, 12.38)


save(__file__, COLOURS, build)
