"""Closed bascules and the high-level footbridges. OSM gives their widths.
The LiDAR stripe on either side of the road is at 50.8 m. The lower chord
and the bascule camber follow the upstream elevation in photos 25 and 28."""

import numpy as np
import shapely as s

from bridge import SIDES, edge, finial, flat, front, parapet, save, solid


def walkway(m, x, far):
    f = front(m, x, 0, 0, 1)
    f.box("pale", -36.55, 36.55, 45.76, 47.08, -2.04, 2.04)
    f.box("pale" if far else "glass", -36.49, 36.49, 47.06, 50.56, -1.75, 1.75)
    f.box("white", -36.61, 36.61, 50.34 if far else 50.52, 50.84, -2.05, 2.05)
    for q in SIDES:
        bracket = s.Polygon([(33.84, 45.78), (36.68, 45.78), (36.68, 41.32),
                             (36.03, 41.32), (35.54, 43.51), (33.84, 45.01)])
        side = front(m, x, 0, 0, q)
        solid(side, "stone", bracket, -1.82, 1.82)
        if far:
            continue
        side.box("stone", 33.62, 36.37, 45.07, 45.81, -2, 2)
        for h, k, d in ((45.71, 45.93, 2.17), (46.99, 47.22, 2.13), (50.22, 50.54, 2.1)):
            side.box("pale", -36.4, 36.4, h, k, 1.71, d)
        # Two intersecting Warren lattices, with a solid frieze below.
        for a in np.arange(-36, 36, 2):
            for sign in SIDES:
                side.beam("white", (a-1, 48.72-1.57*sign), (a+2, 48.72+1.57*sign), .23, .17, 1.94+.085*sign)
            side.box("white", a+.09, a+1.91, 46.06, 46.88, 2, 2.08, (4,))
            flat(side, "stone", s.Polygon([(a+.26, 46.21), (a+.5, 46.6), (a+1, 46.77),
                                          (a+1.5, 46.6), (a+1.74, 46.21)]), 2.1)
            side.box("gold", a-.08, a+.08, 45.73, 45.92, 2.15, 2.23, (4,))
        for c, w in ((-18, 1.07), (0, 2.48), (18, 1.07)):
            top = 51.83 if not c else 50.55
            side.box("blue", c-w, c+w, 45.91, top, 1.75, 2.23)
            side.box("white", c-w+.18, c+w-.18, 46.11, top-.13, 2.21, 2.33, (4,))
            shield = s.Polygon([(c-w*.53, 49.86), (c+w*.53, 49.86), (c+w*.43, 48.1),
                                (c, 47.45), (c-w*.43, 48.1)])
            side.relief("gold", shield, 2.32, 2.46)
            flat(side, "stone", shield.buffer(-.14), 2.48)
            if not c:
                side.pediment("white", -w, w, top-.1, 1, 1.8, 2.37)
                for p in (-2.32, 0, 2.32):
                    finial(side, p, 2.05, top-.1 if p else top+.7, .24, 1.17, "gold")
    if not far:
        for a in np.arange(-36, 36, 3):
            for q in SIDES:
                m.beam("white", f.at(a, 45.68, q*1.85), f.at(a+3, 45.68, -q*1.85), .14, .14, (0, 1, 0))


def bascule(m, sign, far):
    # Each leaf runs from the centre joint into the pier. The sides
    # meet the surveyed rim at slightly different distances from the road.
    h = 13.32 if sign > 0 else 13.25
    ends = (-9.46, 9.45) if sign > 0 else (-9.41, 9.08)
    mid = (-9.435, 9.265)
    f = front(m, 0, 0, 0, sign)
    # The stone bearing wall on the river face of each pier carries the
    # trunnions down to the riverbed and closes the underside at the hinge.
    f.box("stone", 30.29, 31.34, -6, 11.96, -9.46, 9.46)
    m.hexa("navy", [f.at(t, k+off, -sign*x) for off in (-.93, -.22)
                    for t, k, x in ((0, 13.59, mid[0]), (31, h-.04, ends[0]),
                                    (31, h-.04, ends[1]), (0, 13.59, mid[1]))])
    for a, b in zip(mid, ends):
        parapet(m, (a, 0, 13.59), (b, sign*28.84, h), far, (21.44,))
        face, length = edge(m, (a, 0), (b, sign*31))

        def curve(t):
            return 11.94 - .059*t - .00285*t*t

        xs = np.linspace(.025, length, 5 if far else 10)
        if far:
            shape = s.Polygon([(.025, 12.89), (length, h-.62), *[(t, curve(t)) for t in xs[::-1]]])
            # The floor beams between the two girders limit boat clearance. From afar the white and
            # blue lattice of the full model reads as pale blue.
            solid(face, "pale", shape, -9.56, .17)
            continue
        for i, (u, v) in enumerate(zip(xs, xs[1:])):
            low, high = curve(u), curve(v)
            top = 12.92 - .012*v
            face.beam("blue", (u, low+.24), (v, high+.24), .51, .83, -.2)
            face.beam("white", (u, low+.06), (v, high+.06), .115, .93, -.2)
            face.beam("white", (u, low+.3), (u, top), .29, .42, -.25)
            face.beam("white", (u, low+.3), (v, top-.04), .37, .32, -.22)
            if i in (0, 2, 7):
                face.box("blue", u-.19, u+.19, low, top+.21, -.7, .29)
            if a < 0:
                m.beam("navy", f.at(u, low+.21, -8.95), f.at(u, low+.21, 8.95), .32, .41, (0, 1, 0))
        face.beam("navy", (0, 12.84), (length, h-.75), .51, .73, -.19)
        face.box("blue", .04, .39, 11.62, 13.26, -.72, .38)
        flat(face, "gold", s.Point(.22, 12.11).buffer(.14, quad_segs=3), .4)


def build(m, far):
    for q in SIDES:
        walkway(m, 7.35*q, far)
        bascule(m, q, far)


save(__file__, build)
