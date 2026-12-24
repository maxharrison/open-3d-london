"""The two shore spans. Stations run from the bascule joint towards each bank.
Edge points are from the generator's way/378541210 survey, in the bridge axes."""

import numpy as np
import shapely as s

from bridge import SIDES, arch, front, hip, solid, wall


def girder(m, material, sections):
    """Sweep a closed rectangular section through (left, right, station, bottom, top)."""
    rows = [[(a, lo, -y), (b, lo, -y), (b, hi, -y), (a, hi, -y)] for a, b, y, lo, hi in sections]
    for i, (u, v) in enumerate(zip(rows, rows[1:])):
        skip = ([0] if i else []) + ([1] if i < len(rows)-2 else [])
        m.hexa(material, u+v, skip)


def chain(m, sign, start, end, pin):
    # LiDAR gives 46 m at the tower, 15 m at the pin and 25 m at the gate.
    for chord in SIDES:
        sections = []
        for a, high, samples in ((47, 46.25, np.linspace(0, 1, 6)), (134.9, 24.8, (2/3, 1/3, 0))):
            for t in samples:
                b = 105.5
                y = a + t*(b-a)
                x = start + (end-start)*(y-47)/87.9
                centre = pin + (high-pin)*(1-t)**2
                depth = .38 + (6.8 if a == 47 else 3.9)*t*(1-t)
                h = centre + chord*depth
                sections.append((x-.33, x+.33, sign*y, h-.33, h+.33))
        girder(m, "blue", sections)


def gate(m, sign, centre, y, half, level):
    f = front(m, centre, sign*y, 1, 0)
    opening = arch(half, level+4.45, 4.82, 6)
    body = s.box(-half-2.55, level-1, half+2.55, level+13.65).difference(opening)
    solid(f, "stone:granite", body, -4.25, 4.25)
    hip(m, centre, sign*y, [(9.88, 3.67, level+13.55), (7.62, .33, level+20.71)])
    for q in SIDES:
        x = q*(half+1.29)
        f.box("stone", x-1.27, x+1.27, level+13.53, level+15.38, -4.32, 4.32)
    # The river wall carries the gate and the bearings of the side span.
    f.box("stone:granite", -half-2.58, half+2.58, -6, level-.45, -4.34, 4.34)


def span(m, sign, sections, pin, approach):
    girder(m, "navy", [(a, b, sign*y, h-1.52, h-.27) for a, b, y, h in sections])
    for k, q in enumerate(SIDES):
        rails = []
        for section in sections[1:-1 if sign > 0 else -2]:
            x, y, h = section[k], *section[2:]
            rails.append((min(x, x+q*.53), max(x, x+q*.53), sign*y, h-1.55, h+1.42))
        girder(m, "navy", rails)
        chain(m, sign, q*9.72, sections[2][k]+q*.34, pin)
        # Short stone returns where the pavement narrows to meet the bank.
        path = s.LineString([(x, sign*y) for x, y in approach[k]])
        outer = path.offset_curve(-q*sign*.29, join_style="mitre")
        h = sections[-1][3]
        wall(m, "stone:granite", list(outer.coords), .55, h-1.56, h+1.44)
