"""99 City Road: a block of dark glass under a blue glass box that is three panes high. The box runs over a recessed
entrance and wraps round a white tower. On Old Street the blue glass steps down over a wall that falls back under it.

The outline is from OSM way/33303930, which follows the edge of the upper floors. Three photos, solved together against
OSM, give the heights to about a metre, the place of the tower and the recess. The LiDAR confirms the
heights within about 2 m and gives the low part in the east. The sides to the south and east, the far end of the steps on
Old Street and the plant on the roof are guesses."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

ORIGIN = np.array([50, 82])         # with E532800 N182400
FOOT, BOX, TOP, FLOOR = -4, 31.3, 37.5, 3.48
BLUE, DEEP, WHITE, LINE, PALE, DARK, ROOF, SOFFIT = "glass", "glass:deep", "white", "line", "pale", "dark", "roof", "soffit"
MATERIALS = {BLUE: (0x4C7CA6, .5, .08), DEEP: (0x1C242B, .5, .1), WHITE: (0xE4E4E0, .1, .5), LINE: (0x2A3440, .2, .5),
             PALE: (0xA5AAAB, .3, .5), DARK: (0x23272A, .1, .6), ROOF: (0x77797A, 0, .9), SOFFIT: (0x55585A, 0, .8)}
# Anticlockwise, from the corner of City Road and Old Street down the front to Cowper Street and round the back.
D, C, B, A, Q, R = (28.4, 93.1), (21.4, 83.2), (21.9, 78.5), (19.8, 75), (10.9, 61.1), (11.1, 56.4)
BACK = [(67.4, 60.7), (66, 80.2), (64.8, 87.4), (86.2, 96.7), (82.7, 104.4), (80.7, 109)]
# The part behind it that is only four floors high
LOW, LOW_TOP = [(66, 80.2), (88.8, 90.9), (86.2, 96.7), (64.8, 87.4)], 14
NE = (79.9, 115.2)
OUTLINE = [D, C, B, A, Q, R, *BACK, NE]
# The floors below the box: the recess behind B, the bay beside it and the gap before the tower.
FAR_END = (80.45, 112.2)
RECESS = [(29.5, 76), (25.3, 71)]
BAY = [(17.1, 69.9), (15.5, 67.3), (15.3, 64.6), (19, 63.4), (19, 57)]
LOWER = [D, C, B, *RECESS, *BAY, *BACK, FAR_END]
TOWER, RADIUS, CROWN = (14.9, 60.2), 3.35, 43
# How far the blue glass comes down along Old Street, from D to NE.
STEPS = [(0, BOX), (.115, 23.4), (.365, 16.4), (.6, 9.5), (.8, 5)]
UP, DOWN = np.array([0, 1., 0]), np.array([0, -1., 0])


def point(p, z):
    return np.array([p[0] - ORIGIN[0], z, ORIGIN[1] - p[1]])


def quad(m, name, a, b, c, d, look):
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def face(m, name, a, b, low, high, look, out=0):
    shift = look * out
    quad(m, name, point(a, low) + shift, point(b, low) + shift, point(b, high) + shift, point(a, high) + shift, look)


def flat(m, name, shape, z, look):
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon" or part.area < .05:
            continue
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            a, b, c = (point(p, z) for p in list(t.exterior.coords)[:3])
            m.add(name, np.array([[a, b, c] if np.cross(b - a, c - a) @ look > 0 else [a, c, b]]))


def outward(a, b):
    along = (np.array(b) - a) / np.linalg.norm(np.array(b) - a)
    return along, np.array([along[1], 0, along[0]])


def grid(m, a, b, low, high, fine):
    """Blue glass with thin dark lines between its panes."""
    along, look = outward(a, b)
    face(m, BLUE, a, b, low, high, look)
    if not fine:
        return
    size = np.linalg.norm(np.array(b) - a)
    count = max(1, round(size / 1.52))
    for k in range(count + 1):
        p = np.array(a) + along * np.clip(size * k / count, .05, size - .05)
        face(m, LINE, p - along * .07, p + along * .07, low, high, look, .05)
    rows = max(1, round((high - low) / 2.07))
    for k in range(rows + 1):
        z = np.clip(low + (high - low) * k / rows, low + .05, high - .05)
        face(m, LINE, a, b, z - .07, z + .07, look, .04)


def dark(m, a, b, high, fine):
    """Dark glass with pale upright bars that stand proud of it."""
    along, look = outward(a, b)
    face(m, DEEP, a, b, FOOT, high, look)
    size = np.linalg.norm(np.array(b) - a)
    if not fine or size < 1:
        return
    count = max(1, round(size / 1.55))
    for k in range(count + 1):
        p = np.array(a) + along * np.clip(size * k / count, .06, size - .06)
        out, half = look * .14, along * .04
        face(m, PALE, p - half, p + half, FOOT, high, look, .14)
        for sign in (-1, 1):
            q = p + sign * half
            side = sign * np.array([along[0], 0, -along[1]])
            quad(m, PALE, point(q, FOOT), point(q, FOOT) + out, point(q, high) + out, point(q, high), side)
    for z in np.arange(FLOOR, high - 1, FLOOR):
        face(m, DARK, a, b, z - .3, z + .3, look, .02)


def old_street(m, fine):
    """The steps in the blue glass, with the soffit under each one and the wall between two of them."""
    at = lambda t, p, q: np.array(p) + t * (np.array(q) - p)
    inner = outward(FAR_END, D)[1]
    d, far = (np.array(p) - np.array([inner[0], -inner[2]]) * .1 for p in (D, FAR_END))      # just behind the lower wall
    steps = STEPS + [(1, None)]
    for (t, z), (u, _) in zip(steps, steps[1:]):
        a, b = at(t, D, NE), at(u, D, NE)
        if z < BOX:
            grid(m, b, a, z, BOX, fine)
        flat(m, SOFFIT, s.Polygon([a, b, at(u, d, far), at(t, d, far)]).buffer(0), z, DOWN)
    for (_, high), (t, low) in zip(STEPS, STEPS[1:]):
        a, b = at(t, D, NE), at(t, d, far)
        along = (np.array(NE) - D) / np.linalg.norm(np.array(NE) - D)
        face(m, SOFFIT, a, b, low, high, np.array([-along[0], 0, along[1]]))
    grid(m, FAR_END, NE, STEPS[-1][1], BOX, fine)


def entrance(m):
    """A slope of glass in the recess, over the doors."""
    back, front = [(29.5, 76), (25.3, 71)], [(22.6, 77.4), (18.4, 70.7)]
    low, high = [point(p, 5) for p in front], [point(p, 15) for p in back]
    out = np.array([-.8, 1, -.5])
    quad(m, BLUE, low[0], low[1], high[1], high[0], out)
    n = np.cross(low[1] - low[0], high[0] - low[0])
    n = n / np.linalg.norm(n) * np.sign(n @ out)
    for k in range(7):
        a, b = (q[0] + (q[1] - q[0]) * k / 6 for q in (low, high))
        m.beam(PALE, a + n * .06, b + n * .06, .08, .1, n)
    for k in range(5):
        a, b = (q + (p - q) * k / 4 for q, p in zip(low, high))
        m.beam(PALE, a + n * .06, b + n * .06, .08, .1, n)
    along, look = outward(*front)
    face(m, DEEP, *front, FOOT, 5, look)
    face(m, WHITE, *front, 4.4, 5, look, .05)
    # The two sides under the slope.
    for a, b, c, d in ((low[0], high[0], back[0], front[0]), (low[1], high[1], back[1], front[1])):
        for tri in ([a, b, point(c, 5)], [point(d, FOOT), a, point(c, 5)], [point(d, FOOT), point(c, 5), point(c, FOOT)]):
            tri = np.array(tri)
            m.add(DEEP, np.array([tri, tri[::-1]]))


def tower(m, sides):
    turn = np.arange(sides) * 2 * np.pi / sides
    ring = [(TOWER[0] + RADIUS * np.cos(a) - ORIGIN[0], TOWER[1] + RADIUS * np.sin(a) - ORIGIN[1]) for a in turn]
    m.prism(WHITE, ring, FOOT, BOX + .1)
    m.prism(WHITE, ring, TOP - .1, CROWN, ROOF)
    if sides < 20:
        return
    # The joints between the panels.
    wide = [(TOWER[0] + (RADIUS + .015) * np.cos(a), TOWER[1] + (RADIUS + .015) * np.sin(a)) for a in turn]
    for a, b in zip(wide, wide[1:] + wide[:1]):
        look = outward(a, b)[1]
        for z in np.arange(3.6, BOX - 1, 3.95):
            face(m, PALE, a, b, z - .035, z + .035, look)
    for e, n in ((-1.2, .6), (1.6, 1.4)):
        p = (TOWER[0] + e, TOWER[1] + n)
        m.beam(WHITE, point(p, CROWN), point((p[0] - .25, p[1]), CROWN + 5), .16, .16, (0, 0, 1))


def plant(m, fine):
    """The plant on the roof: plain boxes, with an open white frame round them."""
    a, b = np.array([34.5, 81.]), np.array([24.5, 65.])
    along = (b - a) / np.linalg.norm(b - a)
    deep = np.array([-along[1], along[0]])
    corner = lambda u, v: a + along * u + deep * v
    size = np.linalg.norm(b - a)
    box = lambda u, v, high, name: m.prism(name, [corner(*p) - ORIGIN for p in ((u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1]))],
                                           TOP - .1, high, ROOF)
    box((1.5, size - 1.5), (1.5, 11), TOP + 4.6, PALE)
    m.prism(PALE, np.array([(44, 90), (70, 101), (72.5, 95.5), (46.5, 84.5)]) - ORIGIN, TOP - .1, TOP + 2.8, ROOF)
    if not fine:
        return
    high = TOP + 8.4
    stops = np.linspace(0, size, 7)
    for v in (0, 12.5):
        for u in stops:
            m.beam(WHITE, point(corner(u, v), TOP), point(corner(u, v), high), .22, .22, (0, 0, 1))
        for z in (TOP + 5.4, high):
            m.beam(WHITE, point(corner(0, v), z), point(corner(size, v), z), .25, .25, UP)
        for k, (p, q) in enumerate(zip(stops, stops[1:])):
            zs = (TOP + 5.4, high) if k % 2 else (high, TOP + 5.4)
            m.beam(WHITE, point(corner(p, v), zs[0]), point(corner(q, v), zs[1]), .14, .14, (0, 0, 1))
    for u in stops:
        m.beam(WHITE, point(corner(u, 0), high), point(corner(u, 12.5), high), .22, .22, UP)


def model(fine):
    m = Model(MATERIALS)
    ring = OUTLINE + OUTLINE[:1]
    for a, b in zip(ring, ring[1:]):
        if a == BACK[-1]:
            # The end on Old Street: the whole height to the lower wall, and the steps beyond it.
            grid(m, a, NE, BOX - .05, TOP, fine)
            continue
        grid(m, a, b, BOX - .05, TOP, fine)
    # The lower walls stand a little inside and end behind the box, so that no light shows between the two.
    below = s.geometry.polygon.orient(s.Polygon(LOWER).buffer(-.04, join_style="mitre"))
    low = list(below.exterior.coords)
    for a, b in zip(low, low[1:]):
        dark(m, a, b, BOX + .4, fine)
    old_street(m, fine)
    whole = s.Polygon(OUTLINE)
    street = s.Polygon([D, FAR_END, NE])
    flat(m, SOFFIT, whole - below.buffer(-.05) - street.buffer(.02), BOX, DOWN)
    flat(m, ROOF, whole, TOP - .02, UP)
    # A low white rail stands round the roof.
    if fine:
        inner = list(whole.buffer(-.5, join_style="mitre").exterior.coords)
        for z in (TOP + .55, TOP + 1.1):
            for a, b in zip(inner, inner[1:]):
                m.beam(WHITE, point(a, z), point(b, z), .06, .06, UP)
        entrance(m)
    m.prism(DEEP, np.array(LOW) - ORIGIN, FOOT, LOW_TOP, ROOF)
    tower(m, 24 if fine else 10)
    plant(m, fine)
    return m


here = Path(__file__)
model(True).save(here.with_suffix(".glb"))
model(False).save(here.with_name(here.stem + "-far.glb"))
