"""The other ranges of the British Museum: the west, east and north ranges round the Great Court, the King Edward VII Galleries of
1914 on Montague Place, the Parthenon galleries, the conservation centre of 2014 and the two houses beside the forecourt.

OSM gives the plans and the survey the heights of the roofs. The photos give the front on Montague Place and the houses. The walls that
only the air shows are plainer, and those on the inner yards are guesses."""

from pathlib import Path

import numpy as np
import shapely as s

from museum import FOOT, GLASS, IRON, ROOF, SASH, SHADE, STONE, Place, column, pitch

POINT = 530051, 181722
BRICK, ZINC = "brick", "zinc"
LOOKS = {STONE: (0xCFC7B7, 0, .85), BRICK: (0x7F6E5C, 0, .9), SHADE: (0x3B4146, .1, .5), ROOF: (0x747A7D, 0, .75), GLASS: (0x3E484E, .1, .2), SASH: (0xC4C1B8, 0, .7),
         IRON: (0x2E2D2B, .1, .6), ZINC: (0xB7BAB8, 0, .7)}
box = s.box

WEST = [(-51.1, 50.3), (-36.8, 49.9), (-37.4, 147.2), (-50.9, 147.2)]
EAST = [(36.8, 50.2), (51.3, 51), (51.4, 90), (53.4, 90), (53.5, 113.4), (51.3, 113.5), (51.2, 146.6), (54.8, 146.6), (54.8, 147.4), (36.1, 147.5)]
NORTH = [(-37.4, 147.2), (54.8, 147.4), (54.8, 157), (52.7, 157), (52.6, 168.1), (13.2, 168.1), (13.1, 182.5), (-14.8, 182.5), (-14.8, 170), (-80.8, 169.8),
         (-80.7, 154.2), (-69.7, 154.1), (-69.8, 149.9), (-64.9, 149.9), (-65, 154.1), (-57, 154.1), (-57, 146.9), (-50.9, 147.2)]
TURRETS = [(56.6, 191.8, 2.7), (-58.6, 190.9, 2.6)]     # the round stairs at the back of the galleries on Montague Place
CENTRE = [(-95, 169.1), (-95, 187.8), (-86, 187.8), (-86.3, 211.8), (-62.2, 211.6), (-61.9, 193.5), (-73.2, 193.6), (-73, 187.7), (-17, 187.9), (-17, 174.7),
          (-21.6, 174.7), (-21.7, 169.8), (-83.7, 169.8)]
SHED = [(-69.8, 51.5), (-51.1, 50.3), (-50.9, 147), (-57, 147), (-57, 154.1), (-69.8, 154.1)]
HOUSE = [(72.8, -25.5), (88.2, -25.4), (88.3, -17.5), (89.8, -17.5), (89.6, 2.1), (88.6, 2.1), (88.2, 10.1), (85.1, 10.3), (85.1, 14.5), (83.9, 14.5), (82.3, 15.8),
         (78.5, 15.8), (77.1, 14.6), (72.7, 14)]


def shell(m, wall, shape, top, roof=ROOF, edge=.5, near=True):
    """The walls of a block with a flat roof. A parapet of the given height stands round it."""
    shape = s.Polygon(shape) if isinstance(shape, list) else shape
    m.sides(wall, shape, FOOT, top + edge)
    if edge and near:
        inner = shape.buffer(-.45, join_style="mitre")
        m.flat(STONE if wall in (STONE, BRICK) else wall, shape.difference(inner), top + edge)
        for ring in [q for p in s.get_parts(inner) for q in (s.geometry.polygon.orient(p).exterior, *s.geometry.polygon.orient(p).interiors)]:
            m.sweep(wall, np.asarray(ring.coords)[-1:0:-1], [(0, top), (0, top + edge)], True)
        m.flat(roof, inner, top)
    else:
        m.flat(roof, shape, top + edge)


def panes(m, a, b, spots, half, z0, z1, trim=STONE, rows=0):
    """Plain windows on a wall from a to b, in a raised frame. The outside is on the right of the line."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    w = m.front(a, b, (a + b) / 2 + np.array([-(b - a)[1], (b - a)[0]]))
    for c in spots:
        hole = box(c - half, z0, c + half, z1)
        w.relief(GLASS, hole, .03, .03, "none")
        if trim:
            w.relief(trim, hole.buffer(.28, join_style="mitre").difference(hole), 0, .1)
        w.relief(SASH, box(c - .04, z0, c + .04, z1), .05, .05, "none")
        for k in range(1, rows):
            z = z0 + (z1 - z0) * k / rows
            w.relief(SASH, box(c - half, z - .03, c + half, z + .03), .05, .05, "none")
    return w


def row(x, y, n):
    return list(np.linspace(x, y, n))


def lids(m, spots, z, curb, ridge, name, near=True):
    """Roof lights in a row, as (west, south, east, north)."""
    for u0, v0, u1, v1 in spots:
        m.sides(SASH, box(u0, v0, u1, v1), z, curb)
        pitch(m, name, u0, v0, u1, v1, curb, ridge)


def around(m, near):
    """The ranges round the Great Court. Their outer walls are of brick, with windows in stone frames."""
    shell(m, BRICK, WEST, 45.9, near=near)
    shell(m, BRICK, EAST, 45.9, near=near)
    shell(m, BRICK, NORTH, 45.6, near=near)
    if not near:
        m.block(ZINC, box(-48.6, 57, -39.4, 143), 45.9, 47.2)
        m.block(ZINC, box(39.6, 56, 48.4, 143), 45.9, 47.2)
        m.block(ZINC, box(-74, 158, 51, 163.4), 45.6, 47.5)
        return
    lids(m, [(-48.6, 57.4 + 5.45 * k, -39.4, 61.2 + 5.45 * k) for k in range(15)], 45.9, 46.5, 47.9, GLASS)
    lids(m, [(39.8, 56 + 11.1 * k, 48.2, 63.4 + 11.1 * k) for k in range(8)], 45.9, 47, 47.8, ZINC)
    lids(m, [(-74, 158, -54, 163.4), (-50.5, 158, -36.5, 163.4), (-31.5, 158, -14, 163.4), (-11, 158, 11.5, 163.4), (14, 158, 31, 163.4), (36.5, 158, 51, 163.4)],
         45.6, 47.2, 47.9, ZINC)
    for u0, u1 in ((-54, -38.5), (-36, 0), (2, 37), (39, 51.5)):
        lids(m, [(u0, 149.4, u1, 153.6)], 45.6, 46.2, 47.8, GLASS)
    lids(m, [(-12.6, 170, 11, 173.4), (-12.6, 176.6, 11, 180)], 45.6, 46, 47.2, GLASS)
    # The west wall above the lower galleries, with tall windows and a long stone panel above them.
    w = panes(m, (-51, 147), (-51.1, 50.4), row(9, 34, 5) + row(62, 90, 6), .8, 37.2, 41.6, SASH, 4)
    for x, y in ((7, 36), (60, 92)):
        w.relief(STONE, box(x, 42.6, y, 44.3), 0, .08)
    panes(m, (51.4, 51.2), (51.4, 90), row(4, 35, 7), .8, 36.5, 40.5, STONE, 4)
    panes(m, (51.3, 113.5), (51.2, 146.6), row(4, 29, 6), .8, 36.5, 40.5, STONE, 4)
    panes(m, (53.4, 90), (53.5, 113.4), row(4, 19.4, 4), .8, 36.5, 40.5, STONE, 4)
    panes(m, (52.6, 168.1), (13.2, 168.1), row(4, 35.4, 7), .8, 36, 40.5, STONE, 4)
    panes(m, (-80.8, 169.8), (-80.7, 154.2), [5, 7.8, 10.6], .5, 36, 38.4, STONE)
    panes(m, (-57, 154.1), (-57, 146.9), [2.2, 3.6, 5], .5, 40, 43, STONE)


def montague(m, near):
    """The front of the King Edward VII Galleries by John James Burnet, with twenty columns between two blind blocks. The heights
    come from a photo with a fitted camera, stretched so that the top meets the survey."""
    front, wall = 209.9, 208.9
    body = s.Polygon([(-59.6, 192), (-48.8, 191.4), (-14.8, 191.7), (-14.8, 192.8), (13, 192.9), (13, 191.5), (55, 190), (57.7, 193), (57.7, 208.2), (-59.6, 208.2)])
    shell(m, BRICK, body, 48.9, near=near)
    m.sides(STONE, box(-50.3, 208, 48.3, front), FOOT, 29.6)                       # the plain ground floor
    m.flat(STONE, box(-50.3, 208, 48.3, front), 29.6)
    pitch(m, ZINC, -44, 196.6, -1, 206, 49.6, 52.2, False, STONE)
    pitch(m, GLASS, -1, 196.6, 42, 206, 49.6, 52.2, False, STONE)
    for k in range(13 if near else 0):                      # the ribs of the glass half
        u = 1.4 + k * 3.3
        for v in (196.6, 206):
            m.bar(SASH, (u, v, 49.65), (u, 201.3, 52.25), .12)
    for u0, u1, v in ((-59.75, -50.2, 210.2), (48.2, 57.75, 210.8)):                # the two end blocks
        tower = box(u0, 200, u1, v)
        m.sides(STONE, tower, FOOT, 51)
        m.flat(ROOF, tower, 51)
        ring = np.asarray(s.geometry.polygon.orient(tower).exterior.coords)[:-1]
        if near:
            m.sweep(STONE, ring, [(0, 49.9), (.3, 50.2), (.45, 50.2), (.45, 50.8), (0, 51)], True)
            m.sweep(STONE, ring, [(-.35, 51), (-.35, 51.6), (-.8, 51.6), (-.8, 51)], True)
            for z0, z1, q in ((29.4, 29.9, .2), (FOOT, 27, .15)):
                m.sweep(STONE, ring, [(q, z0), (q, z1), (0, z1 + .15)], True)
            w = panes(m, (u1, v), (u0, v), [4.8], 1, 30.5, 35.6, None, 6)
            panes(m, (u1, v), (u0, v), [4.8], .8, 37.2, 39.5, None, 3)
            w.box(STONE, 3.4, 6.2, 36.7, 36.95, 0, .3, (4,))
            w.relief(STONE, box(1.4, 45.2, 8.2, 48.6).difference(box(1.7, 45.5, 7.9, 48.3)), 0, .1)
        else:
            m.sides(STONE, tower.buffer(-.35, join_style="mitre"), 51, 51.6)
            m.flat(ROOF, tower.buffer(-.35, join_style="mitre"), 51.6)
    line = [(48.2, front), (-50.2, front)]
    if near:
        m.sweep(STONE, line, [(-1, 41.4), (-.12, 41.4), (-.12, 41.85), (-.06, 41.85), (-.06, 42.3), (0, 42.35), (0, 42.75), (.12, 42.85), (-.1, 42.9), (-.1, 43.7), (.25, 43.85),
                              (.25, 44.05), (.95, 44.2), (.95, 44.5), (1.1, 44.75), (-1, 45), (-1, 45.5)])
    else:
        m.sweep(STONE, line, [(-1, 41.4), (0, 41.4), (0, 43.7), (1, 44.1), (1, 44.7), (-1, 45), (-1, 45.5)])
    m.sweep(STONE, [(48.2, 208.4), (-50.2, 208.4)], [(0, 45), (0, 48.8), (.12, 48.9), (.12, 49.1), (-.3, 49.1)])
    m.sweep(IRON, [(48.2, 208.3), (-50.2, 208.3)], [(0, 49.1), (0, 49.85), (-.25, 49.85), (-.25, 49.1)])
    w = m.front((-50.2, wall), (48.2, wall), (0, 200))
    at = lambda u: u + 50.2
    middle, step, size = -1.1, 4.98, w.length
    bays = [middle + step * k for k in range(-9, 10)]
    ends = [middle - 9.72 * step, middle + 9.72 * step]
    if not near:
        w.relief(STONE, box(0, 29.6, size, 41.4), 0, 0, "none")
    for k in range(20):
        u = middle + (k - 9.5) * step
        if near:
            column(m, u, 209.2, "v", 29.6, 41.4, .6, False)
        else:
            m.lathe(STONE, u, 209.2, [(.62, 29.6), (.5, 41.4)], 6, start=np.pi / 6)
    if near:
        big = [box(at(u) - 1.12, 30.4, at(u) + 1.12, 35.6) for u in bays]
        small = [box(at(u) - .82, 37.25, at(u) + .82, 39.5) for u in bays]
        w.relief(STONE, box(0, 29.6, size, 41.4).difference(s.union_all(big + small)), 0, 0, "none")
        for shape, cols, rows in [(q, 5, 7) for q in big] + [(q, 4, 3) for q in small]:
            u0, z0, u1, z1 = shape.bounds
            w.reveal(STONE, shape, -.35)
            w.relief(GLASS, shape, -.35, -.35, "none")
            for k in range(cols + 1):
                x = u0 + (u1 - u0) * k / cols
                w.relief(SASH, box(max(u0, x - .04), z0, min(u1, x + .04), z1), -.35, -.31, "none")
            for k in range(rows + 1):
                z = z0 + (z1 - z0) * k / rows
                w.relief(SASH, box(u0, max(z0, z - .04), u1, min(z1, z + .04)), -.35, -.31, "none")
        for u in bays:
            w.box(STONE, at(u) - 1.35, at(u) + 1.35, 36.75, 37, 0, .4, (4,))
        w.sweep(STONE, [(1, 29.1), (1.25, 29.2), (1.25, 29.55), (.9, 29.62)], 0, size, False)
        w.sweep(STONE, [(1.2, FOOT), (1.2, 26.6), (1, 26.75)], 0, size, False)
        for u in bays:
            if abs(u - middle) > 1 and abs(u - middle) > step * 1.5:                # the low windows
                w.relief(GLASS, box(at(u) - .8, 27.1, at(u) + .8, 28.2), 1.02, 1.02, "none")
                w.relief(SASH, box(at(u) - .04, 27.1, at(u) + .04, 28.2), 1.04, 1.04, "none")
            elif abs(u - middle) > 1:                                               # two side doors
                w.relief(IRON, box(at(u) - .9, 26.3, at(u) + .9, 28.3), 1.22, 1.22, "none")
        for u in ends:
            w.box(STONE, at(u) - .55, at(u) + .55, 29.6, 41.4, 0, .75, (0, 1, 4))
            w.box(STONE, at(u) - .65, at(u) + .65, 40.7, 41.4, 0, .85, (4,))
    # The porch with its closed door, and the ground in front of it.
    u0, u1 = middle - 2.8, middle + 2.8
    m.block(STONE, box(u0, 209, u1, 211), FOOT, 31)
    if near:
        m.box(STONE, u0 - .2, 209, u1 + .2, 211.2, 31, 31.35)
        porch = m.front((u1, 211), (u0, 211), (middle, 200))
        c = porch.length / 2
        porch.relief(ROOF, box(c - 1.95, 26, c + 1.95, 29.6).difference(box(c - 1.2, 26, c + 1.2, 28.8)), 0, .14)
        porch.relief(IRON, box(c - 1.2, 26, c + 1.2, 28.8), .02, .02, "none")
        for x in (-.58, .58):
            porch.relief(IRON, box(c + x - .42, 26.6, c + x + .42, 28.4), .02, .07)
        for q in (-1, 1):
            lion(m, middle + q * 7, 213, -q)
    else:
        for q in (-1, 1):
            m.block(STONE, box(middle + q * 7 - 2, 212.2, middle + q * 7 + 2, 213.8), FOOT, 26.9)
            m.box(IRON, middle + q * 7 - 1.7, 212.4, middle + q * 7 + 1.7, 213.6, 26.9, 28)


def lion(m, u, v, way):
    """A stone lion that lies on a block with its head towards the door. way is the side of the head. Only a simple shape."""
    m.block(STONE, box(u - 2, v - .85, u + 2, v + .85), FOOT, 26.9)
    at = lambda a, b, z: (u + way * a, v + b, 26.9 + z)
    def lump(points, name=SHADE):
        for (a, b, z, r, h), (c, d, y, _, _) in zip(points, points[1:]):
            m.bar(name, at(a, b, z), at(c, d, y), r * 2, h)
    lump([(-1.55, 0, .45, .42, .8), (-.6, 0, .55, .45, .95), (.5, 0, .68, .45, 0)])     # the body
    lump([(.35, 0, .55, .5, 1.05), (.95, 0, 1, 0, 0)])                                   # the chest
    m.lathe(SHADE, u + way * .85, v, [(.42, 27.6), (.58, 27.9), (.6, 28.25), (.4, 28.6), (0, 28.7)], 8)
    lump([(1, 0, 1.25, .22, .4), (1.55, 0, 1.17, 0, 0)])                                 # the muzzle
    for b in (-.36, .36):
        lump([(.6, b, .16, .14, .3), (1.8, b, .14, 0, 0)])                               # the paws
        lump([(-1.4, b, .3, .17, .58), (-.5, b, .2, 0, 0)])


def back(m, near):
    """The rear of the galleries on Montague Place, the block over the north stairs, the conservation centre and the low yards."""
    for u, v, r in TURRETS:
        m.lathe(BRICK, u, v, [(r, FOOT), (r, 50.4)], 14 if near else 8)
        if near:
            m.lathe(STONE, u, v, [(r, 48.2), (r + .12, 48.25), (r + .12, 48.6), (r, 48.65)], 14)
        m.lathe(ROOF, u, v, [(r, 50.4), (0, 50.5)], 14 if near else 8)
    m.block(BRICK, s.Polygon([(-14.8, 182.5), (13.1, 182.5), (13, 193), (-14.8, 193)]), FOOT, 53, ZINC)
    m.block(BRICK, box(1.6, 184.6, 8, 193.6), 53, 56.4, ROOF)
    shell(m, SHADE, CENTRE, 47.4, near=near)
    m.block(STONE, box(-68.8, 211.6, -64.2, 216.8), FOOT, 49, ROOF)
    m.block(SHADE, box(-95.8, 164.6, -83.8, 170), FOOT, 48, ROOF)
    m.block(BRICK, box(52.4, 168.1, 56.3, 190), FOOT, 32.6, ROOF)                   # low links on the east side
    m.block(BRICK, box(51.3, 51.1, 56.5, 168.1), FOOT, 32.4, ROOF)
    m.block(STONE, box(16.6, 176.2, 49, 189.9), FOOT, 29.4, ROOF)
    pitch(m, GLASS, 18.6, 178, 46, 188, 29.4, 32, True)
    # Walls that close the narrow yards, so that nobody gets lost behind the museum.
    m.block(BRICK, box(-62.4, 209, -59.4, 209.5), FOOT, 30)
    m.block(BRICK, box(-98.2, 50.8, -97.7, 54.9), FOOT, 28.5)
    m.block(BRICK, box(84.4, 14.3, 84.9, 18.4), FOOT, 29)
    if not near:
        return
    panes(m, (13, 191.5), (55, 190), row(5, 38, 7), .75, 39.4, 41.8, STONE, 3)
    panes(m, (13, 191.5), (55, 190), row(5, 38, 7), .75, 35.6, 38, STONE, 3)
    panes(m, (57.7, 193.2), (57.7, 200), [2, 4.4], .7, 33, 37, STONE, 3)
    panes(m, (57.7, 193.2), (57.7, 200), [2, 4.4], .7, 40, 44, STONE, 3)
    panes(m, (-14.8, 182.5), (13.1, 182.5), [3, 9, 14, 19], .5, 49, 50.6, STONE)
    # The conservation centre: panels of dark glass between slabs of stone, with zinc and roof lights on top.
    ring = np.asarray(s.geometry.polygon.orient(s.Polygon(CENTRE)).exterior.coords)[:-1]
    for a, b in zip(ring, np.roll(ring, -1, axis=0)):
        size = np.linalg.norm(b - a)
        if size < 5 or b[1] < 172 and a[1] < 172:
            continue
        w = m.front(a, b, (a + b) / 2 + np.array([-(b - a)[1], (b - a)[0]]))
        for z in (27.6, 31.6, 35.6, 39.6, 43.6):
            w.relief(GLASS, box(.4, z, size - .4, z + 3.5), .03, .03, "none")
        for k in range(int(size // 3) + 1):
            x = (size - 3 * (size // 3)) / 2 + 3 * k
            w.box(SHADE, max(.1, x - .1), min(size - .1, x + .1), FOOT, 47.6, 0, .3, (4,))
    for u, v in ((-94.4, 164.4), (-88.2, 164.4), (-66.2, 211.8), (-22.6, 187.9), (-18.2, 187.9), (-17, 176.4)):
        m.box(STONE, u - .9, v - .5, u + .9, v + .7, FOOT, 49.4)
    for u0, v0, u1, v1 in ((-89, 173, -76, 185), (-64, 173, -51, 185), (-42, 173, -27, 185), (-83, 197, -68, 208)):
        m.block(ZINC, box(u0, v0, u1, v1), 47.4, 47.9)
    for u, v in ((-71.5, 179), (-46.5, 179), (-76.5, 191)):
        m.block(SASH, box(u - 1, v - 4, u + 1, v + 4), 47.4, 49.6, IRON)


def galleries(m, near):
    """The Parthenon galleries of 1938 and the older rooms between them and the west range."""
    for v0, v1 in ((125, 140.2), (61.4, 77)):
        end = box(-107, v0, -82, v1)
        m.sides(BRICK, end, FOOT, 39.8)
        pitch(m, ROOF, -107, v0, -82, v1, 39.8, 45, True)
    m.sides(BRICK, box(-102.2, 76.9, -86.9, 125.1), FOOT, 38.7)
    pitch(m, GLASS, -102.2, 70, -86.9, 132, 38.7, 43.6, False, ROOF)
    shell(m, BRICK, [(-86.9, 77), (-81, 77), (-81, 54), (-69.8, 54), (-69.8, 154.2), (-80.7, 154.2), (-80.7, 125.1), (-86.9, 125.1)], 37.6, edge=.4, near=near)
    shell(m, BRICK, SHED, 33.9, edge=.4, near=near)
    m.block(BRICK, box(-70.1, 82, -57.4, 94.8), FOOT, 45.2, ROOF)
    m.block(BRICK, box(-101.2, 54.6, -82.7, 61.4), FOOT, 34.8, ROOF)
    m.block(BRICK, box(-98.1, 37, -84.3, 51), FOOT, 34.2, ZINC)
    m.block(BRICK, box(-82.8, 51.4, -81, 61.4), FOOT, 34.8, ROOF)
    m.block(BRICK, box(-57.6, 106, -51, 113.5), FOOT, 44, ROOF)
    m.block(BRICK, box(-57.6, 90, -51, 106.1), FOOT, 40.4, ROOF)
    m.block(BRICK, box(-70, 95, -57.4, 112), FOOT, 39.2, ROOF)
    m.block(SHADE, box(-84, 95.4, -58, 96.6), 38, 42.6)                             # ducts on the roof
    m.block(SHADE, box(-81.6, 80, -80.2, 109), 38, 42.4)
    m.block(SHADE, box(-81.6, 107.6, -70, 108.8), 38, 42.2)
    lights = [(-79.5, 57 + 9.4 * k, -72, 63.4 + 9.4 * k) for k in range(5)] + [(-79.5, 112, -72, 121), (-79.5, 127, -72, 137), (-79.5, 141, -72, 151)]
    lids(m, lights if near else [], 37.6, 38, 40, GLASS)
    lids(m, [(-66, 54 + 9.4 * k, -55, 61 + 9.4 * k) for k in range(3)] + [(-66, 117, -55, 130), (-66, 133, -59, 146)] if near else [], 33.9, 34.4, 36, GLASS)
    if near:
        for k in range(14):                                 # the ribs of the long glass roof
            v = 79 + k * 3.4
            for u in (-102.2, -86.9):
                m.bar(SASH, (u, v, 38.75), (-94.55, v, 43.65), .12)
        for v0, v1 in ((125, 140.2), (61.4, 77)):
            m.sweep(STONE, [(-107, v0), (-82, v0), (-82, v1), (-107, v1)], [(0, 39.3), (.15, 39.4), (.15, 39.8), (0, 39.85)], True)
            panes(m, (-107, v1), (-107, v0), [4.5, 7.7, 10.9], .7, 30, 33, STONE)


def south_west(m, near):
    """The range south of the Parthenon galleries and the dark block of 1980 behind the west house."""
    high = [(-81.1, 36.2), (-54.9, 36.3), (-51.2, 37.3), (-51.1, 50.3), (-55.7, 51.5), (-81.1, 51.5)]
    shell(m, STONE, high, 45.4, near=near)
    m.block(ZINC, box(-75.4, 38.2, -68, 50), 45.4, 48.3)
    low = s.Polygon([(-98.2, 12.2), (-86.6, 12), (-86.6, 9.3), (-57, 8.9), (-51.2, 9.2), (-51.3, 36.6), (-98.2, 37.1)])
    m.sides(STONE, low, FOOT, 34)
    m.flat(ROOF, low, 34)
    m.block(SHADE, box(-98, 30, -81.4, 37), 34, 38, ROOF)
    m.block(SHADE, box(-93.8, 16.4, -51.3, 30.1), 34, 44.8, ZINC)
    m.face(GLASS, [(-86, 11, 34.02), (-57.5, 11, 34.02), (-57.5, 16.4, 37), (-86, 16.4, 37)], (0, -1, 1))       # the glass at its foot
    for u in (-86, -57.5):
        m.face(SHADE, [(u, 11, 34.02), (u, 16.4, 34.02), (u, 16.4, 37)], (-1 if u < -60 else 1, 0, 0))
    if not near:
        return
    for a, b in (((-93.8, 16.4), (-51.3, 16.4)), ((-93.8, 30.1), (-93.8, 16.4)), ((-51.4, 30.1), (-93.8, 30.1))):
        a, b = np.array(a), np.array(b)
        w, size = m.front(a, b, (-72, 23)), np.linalg.norm(b - a)
        count = round(size / 1.55)
        for z0, z1 in ((38, 40.8), (41.1, 43.9)):
            for k in range(count):
                x = (k + .5) * size / count
                w.relief(GLASS, box(x - .68, z0, x + .68, z1), .03, .03, "none")
        w.box(ZINC, 0, size, 44.5, 44.85, 0, .12, (4,))
    m.sweep(STONE, [(-73, 9.1), (-57, 8.9)], [(0, 32.8), (.35, 33), (.35, 33.4), (0, 33.5)])
    panes(m, (-73, 9.1), (-57, 8.9), [3.4, 8, 12.6], .6, 28.6, 30.9, STONE, 4)
    w = panes(m, (-81.1, 36.2), (-54.9, 36.3), [x + q for x in (4.4, 13.1, 21.8) for q in (-1.9, 0, 1.9)], .62, 40.4, 42.6, STONE, 3)
    for line in ([(-81.1, 51.5), (-81.1, 36.2), (-54.9, 36.3)],):
        m.sweep(STONE, line, [(0, 43.4), (.7, 43.8), (.7, 44.3), (0, 44.6)])
    panes(m, (-81.1, 51.5), (-81.1, 36.2), [4, 7.6, 11.2], .6, 40.4, 42.6, STONE, 3)


def east(m, near):
    """The north east block towards Montague Street, faced with stone, round a small yard."""
    yard = box(56.6, 30.5, 81.2, 38.1)
    plan = s.Polygon([(50.4, 18.8), (54.9, 18.7), (54.9, 17.3), (89.3, 17.3), (89.4, 18.2), (95.2, 18.2), (95.8, 24.3), (95.5, 50.9), (94.8, 56.5), (72.6, 56.6),
                      (72.6, 51.1), (56.5, 51.1), (56.5, 30.4), (50.4, 30.4)]).difference(box(56.4, 30.5, 81.2, 38.1))
    shell(m, STONE, plan, 45.4, near=near)
    m.flat(ROOF, yard, 31.2)
    m.block(STONE, box(51.5, 8.9, 73.6, 16), FOOT, 30.6, ROOF)                      # the link to the east house
    rows = [(58, 40.6, 80, 47.6), (54, 21.4, 81, 27.6), (84.4, 22, 91.6, 53)]
    if not near:
        for spot in rows:
            m.block(ZINC, box(*spot), 45.4, 46.8)
        return
    lids(m, [(58 + 3.7 * k, 41, 61.4 + 3.7 * k, 47.4) for k in range(6)], 45.4, 46.2, 47.8, GLASS)
    lids(m, [(54 + 3.9 * k, 21.4, 57.6 + 3.9 * k, 27.4) for k in range(7)], 45.4, 46.2, 47.8, GLASS)
    lids(m, [(84.4, 22 + 4.5 * k, 91.6, 26.2 + 4.5 * k) for k in range(7)], 45.4, 46.6, 47.3, ZINC)
    outer = [(54.9, 17.3), (89.3, 17.3), (89.4, 18.2), (95.2, 18.2), (95.8, 24.3), (95.5, 50.9), (94.8, 56.5), (72.6, 56.6)]
    m.sweep(STONE, outer, [(0, 41.6), (.1, 41.7), (.1, 42.2), (0, 42.3), (0, 43.2), (.25, 43.4), (.9, 43.7), (.9, 44.1), (0, 44.5)])
    for a, b, spots in (((54.9, 17.3), (89.3, 17.3), row(3, 31.4, 7)), ((95.8, 24.3), (95.5, 50.9), row(3.4, 23.2, 5)), ((94.8, 56.5), (72.6, 56.6), row(3.4, 18.8, 4))):
        w = panes(m, a, b, spots, .85, 32.4, 36.2, STONE, 5)
        panes(m, a, b, spots, .75, 38.4, 40.4, STONE, 3)
        gap = spots[1] - spots[0]
        for x in [spots[0] - gap / 2 + gap * k for k in range(len(spots) + 1)]:     # flat piers between the windows
            if .5 < x < w.length - .5:
                w.box(STONE, x - .55, x + .55, 31, 41.6, 0, .22, (0, 1, 4))
        w.box(STONE, 0, w.length, 30.6, 31, 0, .3, (4,))
    panes(m, (51.5, 8.9), (72.7, 8.9), row(3, 18, 5), .6, 27.4, 29.4, STONE, 3)


def house(m, plan, side, near, gable=-25.5):
    """One of the two houses beside the forecourt. side is where the forecourt lies, 1 for east and -1 for west."""
    plan = s.Polygon(plan)
    u0, v0, u1, v1 = plan.bounds
    m.sides(STONE, plan, FOOT, 41.4)
    m.flat(ROOF, plan, 41.4)
    front, rear = (u1, u0) if side > 0 else (u0, u1)
    west, far = min(front, rear) + .5, max(front, rear) - (.5 if side > 0 else 1.9)
    pitch(m, ROOF, west, v0, far, v1 - (.6 if side > 0 else 6), 41.4, 43.1, False, STONE)
    stacks = [(west + 4, 4.4), (west + 4, -7), (west + 4, -18), (far - 4, 5.4), (far - 4, -6.6), (far - 4, -16.6)]
    for u, v in stacks:
        m.box(STONE, u - .55, v - 1.2, u + .55, v + 1.2, 41, 44.4)
        if near:
            m.box(STONE, u - .7, v - 1.35, u + .7, v + 1.35, 43.7, 43.95)
            for q in (-.8, 0, .8):
                m.lathe(BRICK, u, v + q, [(.2, 44.4), (.15, 44.95), (0, 44.95)], 5)
    if not near:
        return
    line = [(front, v0), (front, 9.2)] if side > 0 else [(front, 9.4), (front, v0)]
    around_ = [(rear, v0), *line] if side > 0 else [*line, (88.2, v0)]
    m.sweep(STONE, around_, [(0, 39.1), (.08, 39.15), (.08, 39.75), (.18, 39.85), (.05, 39.9), (.05, 40.65), (.25, 40.75), (.75, 40.95), (.75, 41.25), (.85, 41.4), (0, 41.5)])
    m.sweep(STONE, line, [(0, 41.4), (0, 42), (-.35, 42), (-.35, 41.4)])
    w = m.front(line[0], line[1], ((u0 + u1) / 2, -8))
    size, step = w.length, 3.57
    piers = [size / 2 + step * (k - 4.5) for k in range(10)]
    for x in piers:
        w.box(STONE, x - .5, x + .5, 27.2, 39.1, 0, .16, (0, 1, 4))
        w.box(STONE, x - .6, x + .6, 27.2, 27.9, 0, .28, (4,))
        w.box(STONE, x - .58, x + .58, 38.75, 39.1, 0, .26, (4,))
    w.box(STONE, 0, size, 26, 27.2, 0, .2, (4,))
    for k in range(9):
        c = size / 2 + step * (k - 4)
        rows = [(28.35, 31.05, .56, 6), (32.75, 35.4, .56, 6), (37.05, 38.5, .5, 3)]
        for z0, z1, half, count in rows:
            hole = box(c - half, z0, c + half, z1)
            if k == 4 and z0 < 30:
                w.relief(IRON, box(c - .6, 27.3, c + .6, 30.6), .03, .03, "none")
                w.relief(STONE, box(c - .85, 27.3, c + .85, 30.9).difference(box(c - .6, 27, c + .6, 30.6)), 0, .12)
                continue
            w.relief(GLASS, hole, .02, .02, "none")
            w.relief(SASH, hole.difference(hole.buffer(-.07, join_style="mitre")), .02, .05, "none")
            for q in (-1 / 6, 1 / 6):
                w.relief(SASH, box(c + q * 2 * half - .02, z0, c + q * 2 * half + .02, z1), .04, .04, "none")
            for i in range(1, count):
                z = z0 + (z1 - z0) * i / count
                w.relief(SASH, box(c - half, z - .02, c + half, z + .02), .04, .04, "none")
            w.relief(STONE, hole.buffer(.24, join_style="mitre").difference(hole), 0, .1)
        w.box(STONE, c - 1.15, c + 1.15, 31.75, 31.95, 0, .22, (4,))
        w.box(STONE, c - .95, c + .95, 35.8, 35.98, 0, .22, (4,))
        w.box(STONE, c - .85, c + .85, 36.65, 36.82, 0, .16, (4,))
    # The end towards Great Russell Street, with four flat piers below a pediment.
    a, b = ((u0, v0), (u1, v0))
    w = m.front(a, b, ((u0 + u1) / 2, 0))
    size = min(w.length, 15.6)
    peak = s.Polygon([(-.4, 41.4), (size + .4, 41.4), (size / 2, 43.5)])
    w.relief(STONE, peak.difference(peak.buffer(-.4, join_style="mitre")), 0, .75)
    w.relief(STONE, peak, .1, .1, "none")
    for k in range(4):
        x = .8 + (size - 1.6) * k / 3
        w.box(STONE, x - .5, x + .5, 27.2, 39.1, 0, .16, (0, 1, 4))
        w.box(STONE, x - .58, x + .58, 38.75, 39.1, 0, .26, (4,))
    for z0, z1, count in ((28.35, 31.05, 6), (32.75, 35.4, 6), (37.05, 38.5, 3)):
        panes(m, a, b, [.8 + (size - 1.6) * q / 6 for q in (1, 3, 5)], .56, z0, z1, STONE, count)


def rear(m):
    """Plain windows on the sides of the two houses that look away from the forecourt."""
    for a, b in (((-88.4, 9.6), (-88.3, -25.8)), ((88.2, -25.4), (88.3, -17.5)), ((89.8, -17.5), (89.6, 2.1))):
        size = np.hypot(b[0] - a[0], b[1] - a[1])
        count = round(size / 3.7)
        spots = [(k + .5) * size / count for k in range(count)]
        for z0, z1 in ((28.35, 31.05), (32.75, 35.4), (37.05, 38.5)):
            panes(m, a, b, spots, .56, z0, z1, STONE)


def build(near):
    m = Place(LOOKS)
    around(m, near)
    montague(m, near)
    back(m, near)
    galleries(m, near)
    south_west(m, near)
    east(m, near)
    house(m, [(-88.3, -25.8), (-72.7, -25.8), (-72.6, 9.4), (-88.4, 9.6)], 1, near)
    house(m, HOUSE, -1, near)
    if near:
        rear(m)
    return m


here = Path(__file__).with_suffix("")
build(True).finish(f"{here}.glb", POINT)
build(False).finish(f"{here}-far.glb", POINT)
