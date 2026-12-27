"""The clock tower beside Clapham Common station, a gift to Clapham of 1905 or 1906. It stands in the middle of OSM
way/226662398 and is turned like it. The sizes come from the 2016 photo by David Smith. The Tube station behind the
tower, whose height is in the LiDAR survey, gave the scale, so they can be wrong by about 5 to 10%.
The photo shows the north-east side and a little of the south-east side. The other two are guessed to be the same."""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

m = Model({"stone": (0xb8ad9c, 0, .9), "stone:dark": (0x8b857b, 0, .9), "granite": (0x5c5b59, 0, .8),
           "dial": (0xe6e4dc, 0, .5), "black": (0x1d1d1e, 0, .5), "gold": (0xa98a45, .5, .45)})
MIDDLE = np.array([.09, .5])
# Unit vectors, east and north, to the north-east and the south-east side.
NE = np.array([.8712, .4909])
SE = np.array([.4909, -.8712])


def spot(a, b):
    return MIDDLE + a * NE + b * SE


def block(name, y0, y1, half0, half1=None):
    """A square block round the middle. half0 and half1 are half its width at the bottom and at the top."""
    ring = lambda half, y: [(e, y, -n) for e, n in (spot(a * half, b * half) for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1)))]
    m.hexa(name, ring(half0, y0) + ring(half1 or half0, y1))


def side(k, half):
    """One of the four sides, as a wall at half a width from the middle. s runs across it from 0 to 2 * half."""
    a, b = ((1, 0), (0, 1), (-1, 0), (0, -1))[k]
    c, d = spot(a * half - b * half, b * half + a * half), spot(a * half + b * half, b * half - a * half)
    return Front(m, c, d, MIDDLE)


# The foot: a dark plinth and a pedestal that widens at the bottom and slopes in at the top.
block("granite", -1.5, .23, .68)
block("stone:dark", .23, .38, .62, .58)
block("stone:dark", .38, .98, .575)
block("stone:dark", .98, 1.05, .575, .595)
block("stone:dark", 1.05, 1.23, .595, .53)

# The shaft: 16 courses. The corner stones stand out and have a joint at each course, the middle at every second one.
COURSE, FOOT, HEAD = 3.36 / 16, 1.23, 4.59
block("stone:dark", FOOT, HEAD, .465)
for k in range(4):
    for n in range(8):
        side(k, .465).box("stone", .245, .685, FOOT + 2 * n * COURSE + .015, FOOT + (2 * n + 2) * COURSE, 0, .02)
for k in range(16):
    y0, y1 = FOOT + k * COURSE + .035, FOOT + (k + 1) * COURSE
    for a in (-1, 1):
        for b in (-1, 1):
            ring = [spot(a * p, b * q) for p, q in ((.51, .51), (.51, .22), (.22, .22), (.22, .51))]
            m.hexa("stone", [(e, y, -n) for y in (y0, y1) for e, n in ring])

# The small band, the neck and the cornice under the clocks.
block("stone:dark", 4.59, 4.64, .53, .57)
block("stone:dark", 4.64, 4.69, .6)
block("stone:dark", 4.69, 4.75, .6, .5)
block("stone", 4.75, 4.97, .49)
block("stone:dark", 4.97, 5.09, .5, .64)
block("stone:dark", 5.09, 5.14, .67)
block("stone:dark", 5.14, 5.2, .67, .51)

# The clock stage and its cornice.
block("stone:dark", 5.2, 6.17, .49)
block("stone:dark", 6.17, 6.26, .5, .62)
block("stone:dark", 6.26, 6.31, .65)

MID, DIAL = .49, 5.68


def bar(angle, r0, r1, width):
    """A bar on a dial, from r0 to r1. angle is in degrees clockwise from twelve."""
    t = np.radians(angle)
    return s.LineString([(MID + r * np.sin(t), DIAL + r * np.cos(t)) for r in (r0, r1)]).buffer(width / 2, cap_style="flat")


for k in range(4):
    f = side(k, .49)
    disc = lambda r: s.Point(MID, DIAL).buffer(r, quad_segs=8)
    f.relief("black", disc(.385).difference(disc(.365)), 0, .05)
    f.relief("gold", disc(.365).difference(disc(.335)), 0, .035)
    f.relief("dial", disc(.335), .02, .02, "none")
    for hour in range(12):
        f.relief("black", bar(30 * hour, .225, .31, .045 if hour % 3 else .06), .02, .026, "none")
    # On a wall seen from outside, s runs to the left or to the right. The hands have to follow it.
    turn = -1 if f.flip else 1
    f.relief("black", bar(turn * 77, -.05, .2, .035), .02, .036)
    f.relief("black", bar(turn * 210, -.06, .3, .025), .02, .042)

# The top: two steps, four scrolls on the diagonals, and a small post with a cap and a ball.
block("stone:dark", 6.31, 6.46, .49)
block("stone:dark", 6.46, 6.52, .52)
block("stone:dark", 6.52, 6.68, .42)
for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1)):
    out = (a * NE + b * SE) / 2 ** .5
    scroll = s.union_all([s.Point(.33, 6.91).buffer(.18, quad_segs=4),
                          s.Polygon([(.05, 6.66), (.47, 6.66), (.36, 7.08), (.05, 7.05)])])
    for inside in ([out[1], -out[0]], [-out[1], out[0]]):
        Front(m, MIDDLE, MIDDLE + out, MIDDLE + inside).relief("stone:dark", scroll, 0, .13)
block("stone:dark", 6.68, 7.24, .13)
block("stone:dark", 7.24, 7.3, .13, .17)
block("stone:dark", 7.3, 7.5, .17, .06)
Front(m, MIDDLE - NE, MIDDLE + NE, MIDDLE + SE).lathe("stone:dark", 1, 0, [(.04, 7.48), (.04, 7.56), (.075, 7.59), (.09, 7.65), (.075, 7.71), (.001, 7.74)], 12)
m.save(Path(__file__).with_suffix(".glb"))
