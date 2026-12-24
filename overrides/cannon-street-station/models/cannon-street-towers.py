"""Cannon Street station, river towers. OSM shaft centres relative to E532557 N180658.
The ledges and arch proportions follow the river views by Thomas Nugent and GrindtXX.
LiDAR returns reach 50.0 and 49.7 m OD at the lanterns, above a 4.81 m station datum.
The thin vanes above them are scaled from the photographs.
"""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

m = Model({"brick": (0xa67c50, 0, .86), "brick:dark": (0x664930, 0, .9),
           "stone": (0x927c60, 0, .85), "stone:light": (0xc3a476, 0, .8),
           "lead": (0x9fa2a7, .22, .54), "iron": (0x403b39, .38, .55),
           "paint": (0xb96761, .15, .64), "glass": (0x49535a, .7, .08)})


def chamber(f, tracks):
    """The arch goes right through the wall. Only the face towards the tracks is closed."""
    if tracks:
        holes = [f.opening(x, .26, 25.9, 31.75, True, 6) for x in (-1.27, 1.27)]
        holes.append(f.opening(0, .36, 22.42, 24.36, True, 6))
    else:
        holes = [f.opening(0, 1.4, 25.79, 32.73, True, 14)]
    face = s.box(-3.1, 22.25, 3.1, 33.91).difference(s.union_all(holes))
    f.relief("brick", face, 2.16, 3.1, "none")
    f.relief("brick:dark", face, 2.16, 3.1, "holes", False)
    # The chamber is visible through the openings, including the backs of the arches.
    back = Front(m, f.a, f.b, f.a + 4 * f.out)
    back.relief("iron", face.intersection(s.box(-2.16, 22.25, 2.16, 33.91)), -2.16, -2.16, "none")
    if tracks:
        for hole in holes:
            f.window(hole, 2.43, 1, 3, .055, .06, wood="iron")
            back.relief("iron", hole, -2.41, -2.41, "none")
        return

    # Two archivolts, small springing stones and a projecting keystone.
    for r, width, depth, name in ((1.4, .22, 3.21, "stone:light"), (1.62, .2, 3.15, "stone")):
        arc = f.opening(0, r + width, 31.23, 31.33 + r + width, True, 14)
        inside = f.opening(0, r, 31.1, 31.33 + r, True, 14)
        f.relief(name, arc.difference(inside), 3.1, depth)
    for x in (-1.59, 1.59):
        f.box("stone", x - .24, x + .24, 31.19, 31.35, 3.1, 3.28, (4,))
    f.relief("stone:light", s.Polygon([(-.17, 32.7), (.17, 32.7), (.32, 33.78), (-.32, 33.78)]), 3.08, 3.33)
    for sign in (-1, 1):
        for x in (.77, 1.2, 1.63):
            f.box("stone", sign * x - .10, sign * x + .10, 33.45, 33.91, 3.1, 3.29, (1, 4))

    # Painted balustrade and the recessed brick panel below it.
    f.balustrade("paint", -1.4, 1.4, 25.79, 27.23, 2.95, pitch=.39, r=.133)
    panel = s.box(-1.49, 23.39, 1.49, 24.48)
    f.relief("stone:light", panel.difference(panel.buffer(-.115, join_style="mitre")), 3.1, 3.21)
    f.relief("brick:dark", panel.buffer(-.115, join_style="mitre"), 3.1, 3.12, "none")
    f.relief("brick", panel.buffer(-.21, join_style="mitre"), 3.12, 3.16)


def tower(e, n, track_side):
    centre = np.array([e, n])
    across = np.array([6.65, -1.74])
    across /= np.linalg.norm(across)
    north = np.array([-across[1], across[0]])
    faces = [Front(m, centre, centre + v, centre - out)
             for v, out in ((across, -north), (north, across), (-across, north), (-north, -across))]
    f = faces[0]

    def square(name, profile):
        """Mitre a continuous moulding around all four corners, from (half width, height)."""
        for wall in faces:
            a, b = (np.array([wall.at(sign * r, h, r) for r, h in profile]) for sign in (-1, 1))
            m.add(name, np.concatenate([np.stack([a[:-1], b[:-1], b[1:]], 1),
                                        np.stack([a[:-1], b[1:], a[1:]], 1)]))

    # The lower arch is blind. Six shadow lines divide the brickwork above it.
    square("stone", [(3.44, -3), (3.44, .86), (3.49, .98), (3.49, 1.23), (3.43, 1.33)])
    niche = f.opening(0, 1.54, 7.1, 12.33, True, 12)
    lower = s.box(-3.43, 1.33, 3.43, 12.82)
    for i, wall in enumerate(faces):
        wall.relief("brick", lower.difference(niche) if i == 0 else lower, 2.71, 3.43, "holes")
    f.relief("brick:dark", niche, 2.71, 2.71, "none")
    for i in range(6):
        h = 12.82 + i * 1.46
        square("brick:dark", [(3.43, h), (3.35, h), (3.35, h + .09), (3.43, h + .13)])
        square("brick", [(3.43, h + .13), (3.43, h + 1.46)])
    square("stone", [(3.43, 21.58), (3.6, 21.66), (3.69, 21.84), (3.69, 22.1), (3.58, 22.25), (3.1, 22.25)])
    f.box("brick:dark", -2.16, 2.16, 25.54, 25.79, -2.16, 2.16, (0, 2, 3, 4, 5))

    for i, wall in enumerate(faces):
        chamber(wall, i == track_side)
        # The four square corner piers project in front of the recessed arch walls.
        for name, a, b, lo, hi in (("stone", 1.81, 3.47, 22.25, 22.91),
                                    ("brick", 1.91, 3.38, 22.91, 25.07),
                                    ("stone", 1.79, 3.52, 25.07, 25.66),
                                    ("brick", 1.91, 3.38, 25.66, 33.57),
                                    ("stone", 1.79, 3.5, 33.57, 33.91)):
            wall.box(name, a, b, lo, hi, a, b)
    square("stone", [(3.1, 25.07), (3.27, 25.22), (3.27, 25.47), (3.1, 25.57)])
    square("stone:light", [(3.1, 33.91), (3.51, 33.91), (3.57, 34.06), (3.57, 34.18), (3.38, 34.23)])
    square("brick", [(3.38, 34.23), (3.38, 35.02)])
    square("brick:dark", [(3.38, 35.02), (3.51, 35.02), (3.51, 35.18), (3.63, 35.31)])
    square("stone", [(3.63, 35.31), (3.63, 35.47), (3.75, 35.53), (3.75, 35.67)])
    square("iron", [(3.75, 35.67), (3.75, 35.79), (3.28, 35.79)])
    square("brick", [(3.28, 35.79), (3.28, 36.91)])
    square("iron", [(3.28, 36.91), (3.46, 36.95), (3.46, 37.08), (3.31, 37.08)])
    f.box("brick:dark", -3.1, 3.1, 33.91, 34.15, -3.1, 3.1, (1, 2, 3, 4, 5))

    # Four curved lead slopes with standing seams converging on a square red lantern.
    dome = [(3.31, 37.08), (3.24, 38.12), (3.02, 39.1), (2.61, 40.03), (1.96, 40.94), (1.06, 41.6)]
    cap = [(1.17, 42.89), (1.27, 42.99), (.74, 44.01), (.4, 44.99), (.19, 46.2), (.12, 46.22)]
    square("lead", dome)
    square("lead", cap)
    for wall in faces:
        for profile, count in ((dome, 6), (cap[1:-1], 4)):
            for t in np.linspace(-1, 1, count + 1)[1:-1]:
                seam = [[wall.at(t * r + x, h, r + d) for x, d in ((-.045, -.01), (0, .068), (.045, -.01))]
                        for r, h in profile]
                m.add("lead", [seam[0][::-1], seam[-1]])
                for (a, b, c), (p, q, v) in zip(seam, seam[1:]):
                    m.add("lead", [[a, b, q], [a, q, p], [b, c, v], [b, v, q]])
        for x in (-.85, 0, .85):
            wall.box("paint", x - .085, x + .085, 41.83, 42.67, .81, .95, (0, 1, 4))
    square("paint", [(1.06, 41.6), (1.12, 41.75), (1.12, 41.88), (.86, 41.88)])
    square("glass", [(.86, 41.88), (.86, 42.64)])
    square("paint", [(.86, 42.64), (1.17, 42.64), (1.17, 42.89)])
    f.lathe("iron", 0, 0, [(.16, 46.17), (.27, 46.36), (.09, 46.57), (.08, 47.65), (.18, 47.8),
                          (.07, 47.96), (.065, 49.21), (.14, 49.31), (.01, 49.5)], 8)
    for wall in faces:
        wall.box("iron", -.035, .035, 47.75, 47.82, .09, .84, (4,))
        wall.box("iron", -.06, .06, 47.68, 47.99, .79, .9)
    f.box("iron", -.99, .99, 48.69, 48.77, -.05, .05)
    f.box("iron", -1.02, -.56, 48.52, 48.93, -.065, .065)
    arrow = s.Polygon([(.81, 48.54), (1.23, 48.73), (.81, 48.92)])
    f.relief("iron", arrow, -.06, .06)
    faces[2].relief("iron", s.affinity.scale(arrow, xfact=-1, origin=(0, 0)), .06, .06, "none")


tower(-26.20, 7.20, 1)
tower(26.41, -6.71, 3)
m.save(Path(__file__).with_suffix(".glb"))
