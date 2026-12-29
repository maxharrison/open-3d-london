"""The south front of the British Museum by Robert Smirke, 1823 to 1846, with its portico, its two wings and the range behind.

The plan and the places of the columns come from OSM. The heights come from photos with fitted cameras, because the survey was
flown while temporary roofs stood over the portico and the east wing, up to 2.5 m above the real ones. The flat roofs and their
lights come from the survey."""

from pathlib import Path

import numpy as np
import shapely as s

from museum import FOOT, GLASS, GREEN, IRON, LOOKS, ROOF, SASH, SHADE, STONE, WALL, Place, column, light, pitch, window

POINT = 530100, 181665
FLOOR, SOFFIT, CEILING, CORNICE, PARAPET, APEX = 28.25, 41.8, 42.95, 45.3, 46.75, 50     # heights that the photos give
DECK = 45.9                                 # the flat roofs
WEST, EAST = [-55.74, -50.93, -46.14, -41.35, -36.55, -31.74], [31.16, 36.06, 41.02, 45.94, 50.86, 55.78]
PORTICO, SECOND, INNER = [-16.92, -12.04, -7.17, -2.33, 2.53, 7.37, 12.24, 17.05], 24.32, [4.95, 9.78, 14.62, 19.45]
RECESS = [-26.88, -21.96, 21.71, 26.37]
BACK = 29.3                                 # the wall behind the portico
COLUMNS = ([(u, .08, "vu" if u in (WEST[0], WEST[-1], EAST[0], EAST[-1]) else "v") for u in WEST + EAST]
           + [(-55.74, 4.34, "u"), (55.73, 3.98, "u")] + [(u, v, "u") for u in (-31.81, 31.12) for v in INNER]
           + [(u, 19.53, "vu" if abs(u) > 16 else "v") for u in PORTICO] + [(u, SECOND, "vu") for u in (-31.86, 31.06)]
           + [(u, SECOND, "v") for u in RECESS + PORTICO])
PIERS = [(-55.74, 8.49), (55.72, 7.92)]     # the square end of the row on the outer side of each wing
# The line of the entablature, from the west end to the east end.
LINE = [(-51.3, 9.15), (-56.35, 9.15), (-56.35, -.52), (-31.2, -.52), (-31.2, 23.7), (-17.53, 23.7), (-17.53, 18.92), (17.66, 18.92),
        (17.66, 23.7), (30.5, 23.7), (30.5, -.52), (56.37, -.52), (56.37, 8.6), (50.3, 8.6)]
# The walls behind the columns. Each wing has a block in front of a wall that stands 1 m further back.
CORE = s.Polygon([(-51.3, 4.7), (-35.9, 4.7), (-35.9, 15.8), (-36.9, 15.8), (-36.9, BACK), (36.7, BACK), (36.7, 16.4), (35.6, 16.4), (35.6, 5),
                  (50.3, 5), (50.3, 8.9), (51.5, 8.9), (51.5, 16.4), (50.3, 16.4), (50.3, 30.4), (56.5, 30.4), (56.5, 50.9), (36.8, 50.1), (-36.8, 49.9), (-51.3, 50.3)])
STEPS, STAIR = 12, (-15.5, 15.6, 14.6, 18.58)        # the number comes from OSM
FLOORS = s.union_all([s.box(-56.95, -.95, -30.6, 9.4), s.box(-51.3, 0, -30.6, 30), s.box(-37, 23.2, 37, 30), s.box(-18.2, 18.58, 18.3, 30),
                      s.box(29.95, 0, 50.3, 30), s.box(29.95, -.95, 56.9, 8.95)])
CHEEKS = [s.box(-18.2, 14.6, -15.5, 18.58), s.box(15.6, 14.6, 18.3, 18.58)]
MOULDING = [(0, SOFFIT), (0, 42.18), (.06, 42.18), (.06, 42.56), (.12, 42.56), (.12, 42.9), (.24, 43.02), (.24, 43.1), (.03, 43.14), (.03, 44.2),
            (.2, 44.3), (.2, 44.68), (.95, 44.74), (.95, 45), (1.16, 45.2), (1.16, CORNICE)]
WINDOWS = [-29.4, -24.42, -19.45, -14.5, -9.6, -4.77, 4.95, 9.8, 14.65, 19.4, 24.05, 28.7]
# Roof lights: west, south, east, north, and the heights of the curb and the ridge.
LIGHTS = [(-25, 41.2, -12, 47.3, 46.7, 47.7), (-6, 41, 5.2, 47.6, 47, 48.6), (12.8, 40.8, 16.8, 48, 47.2, 48.2), (18.6, 41, 22.2, 48, 47.2, 48.2),
          (24.2, 41, 27.6, 48, 47.2, 48.2), (32.2, 41, 36.2, 48, 47.2, 48.4), (39.3, 40.8, 48.2, 48, 47.6, 49), (50.4, 41, 55, 48, 47.2, 48.4),
          (-34.6, 32.6, -28.6, 36, 46.9, 47.6), (-24.6, 32.4, -17.6, 36, 46.9, 47.6), (18, 32.4, 30, 36, 46.9, 47.6), (40, 34, 48, 38, 47.2, 48.6),
          (41.6, 25.4, 46.8, 29.4, 46.9, 47.9), (41.6, 19.6, 46.8, 23.6, 46.9, 47.9), (-44.6, 6.8, -39.4, 13, 46.8, 48), (-40.6, 17.6, -37.8, 26.2, 46.6, 47.2),
          (-47.4, 17.6, -42.8, 26.2, 46.6, 47.4)]


def entablature(m, near=True):
    """The architrave, the plain frieze and the cornice all round, and the parapet everywhere but on the portico."""
    if near:
        m.sweep(STONE, LINE, [(-1.2, CEILING), (-1.2, SOFFIT)] + MOULDING)
        m.sweep(ROOF, LINE, [(1.16, CORNICE), (0, CORNICE + .14)])
    else:
        m.sweep(STONE, LINE, [(-1.2, SOFFIT), (0, SOFFIT), (0, 44.4), (1.1, 44.75), (1.1, CORNICE), (0, CORNICE)])
    for path in (LINE[:6], LINE[8:]):
        path = [*path[:-1], (-17.6, 23.7)] if path[-1][0] < 0 else [(17.73, 23.7), *path[1:]]
        if near:
            m.sweep(STONE, path, [(0, CORNICE), (0, 46.35), (.1, 46.42), (.1, 46.55), (-.6, 46.55), (-.6, DECK)])
        else:
            m.sweep(STONE, path, [(0, CORNICE), (0, PARAPET), (-.6, PARAPET), (-.6, DECK)])
    if not near:
        return
    for (a, b), (c, d) in zip(LINE, LINE[1:]):
        size = np.hypot(c - a, d - b)
        along = np.array([c - a, d - b]) / size
        right = np.array([along[1], -along[0]])
        def slab(name, s0, s1, d0, d1, z0, z1, skip):
            p = [np.array([a, b]) + along * q + right * e for q, e in ((s0, d1), (s1, d1), (s1, d0), (s0, d0))]
            m.hexa(name, [(x, z, -y) for z in (z0, z1) for x, y in p], skip)
        count = max(1, round((size + .3) / .45))
        for k in range(count):                              # the dentils
            q = (k + .5) * size / count
            slab(STONE, q - .13, q + .13, .2, .42, 44.36, 44.7, (1, 4))
        if b == d == 18.92 or min(b, d) == 18.92:
            continue
        count = round(size / 4.95)
        for k in range(count):                              # the parapet is higher above the columns
            q = (k + .5) * size / count
            slab(STONE, max(q - 1.5, .1), min(q + 1.5, size - .1), -.62, .14, 46.55, PARAPET, (0,))


def pediment(m, near=True):
    """The pediment, its roof and its figures. Richard Westmacott carved the figures in 1852."""
    w = m.front((-18.75, 18.92), (18.88, 18.92), (0, 25))
    middle, wide = w.length / 2, w.length
    outer = s.Polygon([(0, CORNICE), (wide, CORNICE), (middle, APEX)])
    ledge = s.box(0, CORNICE, wide, CORNICE + .02)
    if near:
        for low, high, out in ((0, .3, 1.16), (.3, .62, .92), (.62, .85, .3)):
            band = outer.buffer(-low, join_style="mitre").difference(outer.buffer(-high, join_style="mitre")).difference(ledge)
            flat = s.box(0, CORNICE, wide, CORNICE + high)
            inner = outer.buffer(-high, join_style="mitre").bounds
            band = band.difference(s.box(inner[0], CORNICE, inner[2], CORNICE + high)) if inner else band
            w.relief(STONE, band.difference(flat.intersection(s.box(inner[0], 0, inner[2], 99))), 0, out)
        w.relief(SHADE, outer.buffer(-.8, join_style="mitre").union(s.box(3.6, CORNICE, wide - 3.6, CORNICE + .85)).intersection(outer), .02, .02, "none")
        figures(m, w, middle)
    else:
        inner = outer.buffer(-.8, join_style="mitre")
        w.relief(STONE, outer.difference(inner), 0, 1.1)
        w.relief(WALL, inner, .4, .4, "none")
    for q in (-1, 1):                                       # the gabled roof behind it
        edge = 18.88 if q > 0 else -18.75
        p = [(edge, 18.95, CORNICE + .02), (0, 18.95, APEX), (0, BACK, APEX), (edge, BACK, CORNICE + .02)]
        m.face(GREEN, p, (q * .3, 0, 1))
    m.face(WALL, [(-18.75, BACK, CORNICE), (18.88, BACK, CORNICE), (0, BACK, APEX)], (0, 1, 0))
    m.flat(STONE, s.box(-18.75, 23.7, -17.5, BACK).union(s.box(17.6, 23.7, 18.88, BACK)), CORNICE, False)


def body(m, w, c, h, high, wide, kind):
    """One figure on the ledge of the pediment. kind says whether it stands, holds a staff, sits, lies or is an animal."""
    d, up = .62, lambda q: h + q * high
    def limb(a, b, size, depth=None):
        m.beam(STONE, w.at(c + a[0] * wide, up(a[1]), d + a[2]), w.at(c + b[0] * wide, up(b[1]), d + b[2]), size, depth or size, w.normal)
    def head(z, tall, out=0):
        w.lathe(STONE, c, d + out, [(.3 * tall, up(z)), (.33 * tall, up(z) + .3 * tall), (.46 * tall, up(z) + .5 * tall), (.36 * tall, up(z) + .88 * tall), (0, up(z) + tall)], 6)
    if kind in ("stand", "staff"):
        w.lathe(STONE, c, d, [(wide * r, up(z)) for r, z in ((.44, 0), (.36, .25), (.33, .46), (.27, .58), (.36, .72), (.33, .79), (.1, .83))], 8)
        head(.82, .18 * high)
        limb((.3, .78, .1), (-.22, .5, .34), .24)               # the cloak across the chest
        limb((-.36, .76, 0), (-.46, .5, .16), .2)
        limb((-.46, .5, .16), (-.2, .44, .38), .17)
        limb((.36, .76, 0), (.5, .56, .2) if kind == "staff" else (.46, .44, .1), .2)
        if kind == "staff":
            limb((.55, 0, .2), (.55, 1, .2), .1)
    elif kind == "sit":
        w.lathe(STONE, c, d - .15, [(wide * r, up(z)) for r, z in ((.34, .36), (.26, .52), (.33, .68), (.28, .76), (.09, .8))], 8)
        head(.79, .21 * high, -.12)
        w.box(STONE, c - .4 * wide, c + .4 * wide, h, up(.36), .05, d + .26)
        for q in (-.2, .2):                                     # the legs below the cloth
            limb((q, .4, -.1), (q * 1.1, .42, .42), .27 * wide)
            limb((q * 1.1, .44, .38), (q * 1.3, 0, .48), .23 * wide)
        limb((-.33, .73, -.15), (-.44, .48, .12), .18)
        limb((-.44, .48, .12), (-.2, .45, .4), .16)
        limb((.33, .73, -.15), (.48, .5, .25), .18)
    elif kind in ("left", "right"):                             # it lies, with its head towards the middle of the pediment
        q = 1 if kind == "right" else -1
        line = [(-.5, .12, .14), (-.24, .3, .22), (.02, .26, .32), (.26, .52, .34), (.34, .7, .2)]
        for (e, z, r), (f, y, g) in zip(line, line[1:]):
            limb((q * e, z, 0), (q * f, y, 0), .7 * high * (r + g), .5)
        limb((q * .3, .6, .1), (q * .48, .05, .2), .16)
        w.bump(STONE, c + q * .4 * wide, up(.86), .17 * high, d - .1, .3, 6)
    else:                                                       # an animal
        limb((-.4, .55, 0), (.3, .62, 0), .45 * high, .45)
        limb((.25, .6, 0), (.5, .95, 0), .26 * high, .3)
        for q in (-.33, .22):
            w.box(STONE, c + (q - .07) * wide, c + (q + .07) * wide, h, up(.5), d - .18, d + .18, (1, 4))


def figures(m, w, middle):
    """The places, heights and widths come from a photo taken straight on. u is counted from the middle."""
    for u, high, wide, kind in ((-13.1, .75, 1.7, "right"), (-11, 1.15, 2, "right"), (-8.7, 1.6, 1.2, "sit"), (-7.5, 2.2, .9, "stand"), (-6.7, 1.3, .8, "sit"),
                                (-5.75, 2.2, .95, "stand"), (-4.4, 2.1, 1.3, "sit"), (-2.95, 2.6, 1.3, "sit"), (-1.7, 3.1, 1, "staff"), (-.2, 3.55, 1.15, "stand"),
                                (1.75, 3, 1.5, "sit"), (3.35, 2.75, 1, "staff"), (4.7, 2.15, 1.3, "sit"), (6.1, 2.1, 1.3, "sit"), (7.55, 1.6, 1.5, "left"),
                                (9.1, 1.1, 1.7, "left"), (10.9, 1, 1.4, "beast"), (12.3, .75, 1.3, "beast"), (13.7, .5, 1.1, "beast")):
        body(m, w, middle + u, CORNICE + .12, high * .98, wide, kind)


def walls(m, near=True):
    """The plain walls behind the columns, with their windows, flat piers and the door."""
    ring = np.asarray(s.geometry.polygon.orient(CORE).exterior.coords)[:-1]
    for a, b in zip(ring, np.roll(ring, -1, axis=0)):
        length = np.linalg.norm(b - a)
        mid, across = (a + b) / 2, abs(a[1] - b[1]) < .1
        seen = near and mid[1] < 30 and length > 2 and abs(mid[0]) < 51
        w = m.front(a, b, mid + np.array([-(b - a)[1], (b - a)[0]]))
        if not seen or abs(mid[0]) > 49:
            m.sweep(WALL, [a, b], [(0, FOOT), (0, DECK)])
            if near and abs(mid[0]) > 49 and mid[1] < 20 and length > 5:
                window(w, length / 2 + (3.2 if mid[0] < 0 else 0), .8, 37.4, 41.6, .02, frame=False, hood=False)
            continue
        flip = (lambda u: u - a[0]) if across else (lambda v: abs(v - a[1]))
        if mid[1] > 20 and across:
            spots, piers = WINDOWS, [(-7.3, .7), (7.35, .7), (-17, .7), (17, .7)]
        elif across:
            spots = [-48.55, -43.7, -38.9] if mid[0] < 0 else [38.5, 43.45, 48.35]
            piers = [(a[0] + 1.1, 1.1), (b[0] - 1.1, 1.1)]
        elif mid[1] < 14:
            spots, piers = [10.1], [(5.75, 1.05), (14.75, 1.05)]
        else:
            spots, piers = [18, 22.3, 26.6], []
        spots, piers = [flip(q) for q in spots], [(flip(q), r) for q, r in piers]
        holes = [s.box(q - .8, 32.1, q + .8, 36.1) for q in spots]
        door = flip(.1) if mid[1] > 20 and across else None
        if door:
            holes.append(s.box(door - 1.45, FLOOR, door + 1.45, 34.1))
        m.sweep(WALL, [a, b], [(0, FOOT), (0, FLOOR)])
        w.relief(WALL, s.box(0, FLOOR, length, CEILING).difference(s.union_all(holes)), 0, 0, "none")
        for q in spots:
            window(w, q, .8, 32.1, 36.1, name=WALL)
        edges = sorted([(q - r, q + r) for q, r in piers] + ([(door - 2, door + 2)] if door else []))
        gaps = zip([0, *(e[1] for e in edges)], [*(e[0] for e in edges), length])
        for x, y in gaps:
            if y - x > .1:
                w.box(WALL, x, y, 31.6, 31.9, 0, .1, (4,))
                w.box(WALL, x, y, FLOOR, 28.95, 0, .12, (0, 4))
                w.box(WALL, x, y, 41.9, CEILING, 0, .22, (1, 4))
        for q, r in piers:
            w.box(WALL, q - r, q + r, FLOOR, CEILING, 0, .2, (0, 1, 4))
            for z0, z1, e in ((FLOOR, 28.8, .16), (40.75, 41, .08), (41.4, 41.62, .14), (41.62, 41.85, .26)):
                w.box(WALL, q - r - e, q + r + e, z0, z1, 0, .2 + e, (4,))
        if door:
            hole = holes[-1]
            w.reveal(STONE, hole, -.5)
            w.relief(IRON, hole, -.5, -.5, "none")
            for x in (-1.08, -.36, .36, 1.08):              # the panels of the closed doors
                for z0, z1 in ((28.55, 30.1), (30.35, 31.6), (31.85, 33.75)):
                    w.relief(GLASS if z0 > 31.7 else IRON, s.box(door + x - .27, z0, door + x + .27, z1), -.5, -.44)
            ring_ = s.box(door - 2, FLOOR, door + 2, 34.75).difference(s.box(door - 1.45, 0, door + 1.45, 34.1))
            w.relief(STONE, ring_, 0, .16)
            w.box(WALL, door - 1.9, door + 1.9, 34.75, 35.6, 0, .1, (4,))
            w.box(STONE, door - 2.5, door + 2.5, 35.6, 35.95, 0, .5, (4,))
            for q in (-1, 1):
                w.box(STONE, door + q * 2.2 - .14, door + q * 2.2 + .14, 34.7, 35.6, 0, .34, (4,))


def ground(m, near=True):
    """The floor behind the columns, the steps and the blocks at their ends."""
    m.sides(STONE, FLOORS, FOOT, FLOOR)
    m.flat(WALL, FLOORS.difference(CORE), FLOOR)
    for cheek in CHEEKS:
        m.block(STONE, cheek, FOOT, FLOOR)
    u0, u1, v0, v1 = STAIR
    if near:
        for k in range(STEPS):
            v, z, rise = v0 + (v1 - v0) * k / STEPS, FLOOR - (STEPS - 1 - k) * .169, .169
            m.face(STONE, [(u0, v, z - rise if k else FOOT), (u1, v, z - rise if k else FOOT), (u1, v, z), (u0, v, z)], (0, -1, 0))
            m.face(WALL, [(u0, v, z), (u1, v, z), (u1, v + (v1 - v0) / STEPS, z), (u0, v + (v1 - v0) / STEPS, z)], (0, 0, 1))
        for u in (-9.6, -.05, 9.5):                         # the handrails
            top = (u, v1 + .15, FLOOR + .92)
            m.bar(IRON, (u, v0 + .1, 27.25), top, .07)
            for v, z in ((v0 + .3, 26.2), (16.6, 27.2), (v1 + .15, FLOOR)):
                m.bar(IRON, (u, v, z), (u, v, z + 1.02 - (.1 if v > 18 else 0)), .07)
    else:
        m.face(WALL, [(u0, v0, 26.3), (u1, v0, 26.3), (u1, v1, FLOOR), (u0, v1, FLOOR)], (0, -1, 1))
        m.face(STONE, [(u0, v0, FOOT), (u1, v0, FOOT), (u1, v0, 26.3), (u0, v0, 26.3)], (0, -1, 0))


def rails(m, near=True):
    """The black railing between the columns, everywhere but over the steps."""
    west = [(-55.9, 7.7), (-55.9, .08), *[(u, -.2) for u in WEST[1:5]], (-31.6, -.05), *[(-31.55, v) for v in INNER], (-31.6, SECOND - .3),
            (-26.88, SECOND - .3), (-21.96, SECOND - .3), (-17.2, SECOND - .1), (-17.2, 19.5)]
    west.insert(1, (-55.9, 4.34))
    east = [(-u if u > -50 else 55.9, v) for u, v in west]
    for path in (west, east):
        for (a, b), (c, d) in zip(path, path[1:]):
            p, q = np.array([a, b]), np.array([c, d])
            way = (q - p) / np.linalg.norm(q - p)
            p, q = p + way * .72, q - way * .72
            if near:
                for z in (.45, 1.05):
                    m.bar(IRON, (*p, FLOOR + z), (*q, FLOOR + z), .08)
                for e in (p + way * .15, q - way * .15):
                    m.bar(IRON, (*e, FLOOR), (*e, FLOOR + 1.15), .1)
            else:                                           # one plain slab that stops people
                side = np.array([way[1], -way[0]]) * .05
                m.sweep(STONE, [p + side, q + side], [(0, FLOOR), (0, FLOOR + 1)])
                m.sweep(STONE, [q - side, p - side], [(0, FLOOR), (0, FLOOR + 1)])


def ceilings(m, near=True):
    """The ceiling behind the entablature, with a beam from each column to the wall."""
    line = s.Polygon([*LINE, (50.3, 30), (-51.3, 30)]).buffer(-1.15, join_style="mitre").union(s.box(-36.9, 24.9, 36.7, BACK))
    room = line.difference(CORE)
    if near:
        m.flat(SHADE, room, CEILING, False)
    else:
        m.flat(SHADE, room, SOFFIT, False)
        return
    def beam(u0, v0, u1, v1):
        m.box(WALL, u0, v0, u1, v1, 42.1, CEILING, (1,))
    for u in PORTICO:
        beam(u - .4, 20.1, u + .4, SECOND - .5)
        beam(u - .4, SECOND + .5, u + .4, BACK)
    m.box(WALL, -17.5, SECOND - .5, 17.6, SECOND + .5, SOFFIT, CEILING, (1,))
    for u in RECESS:
        beam(u - .4, SECOND + .5, u + .4, BACK)
    for u in WEST[1:5]:
        beam(u - .4, .7, u + .4, 4.7)
    for u in EAST[1:5]:
        beam(u - .4, .7, u + .4, 5)
    for v in INNER:
        west, east = (-35.9, 35.6) if v < 16 else (-36.9, 36.7)
        beam(west, v - .4, -32.4, v + .4)
        beam(31.7, v - .4, east, v + .4)


def roofs(m, near=True):
    """The flat roofs behind the parapets, the lights in them and the long glass roof over the west gallery."""
    inner = s.Polygon([*LINE, (50.3, 30), (-51.3, 30)]).buffer(-.6, join_style="mitre").union(CORE).difference(s.box(-18.75, 18, 18.88, BACK))
    m.flat(ROOF, inner, DECK)
    for q in (-1, 1):                                       # copper beside the portico
        m.flat(GREEN, s.box(min(q * 19, q * 30), 25, max(q * 19, q * 30), 31.6), DECK + .06)
    for u0, v0, u1, v1, curb, ridge in LIGHTS if near else LIGHTS[:2] + LIGHTS[5:8]:
        if near:
            light(m, u0, v0, u1, v1, DECK, curb, ridge, glass=SASH if 12 < u0 < 36 or u0 in (-34.6, -24.6) else GLASS)
        else:
            m.block(SASH, s.box(u0, v0, u1, v1), DECK, (curb + ridge) / 2)
    m.sides(WALL, s.box(-49.4, 27.4, -37.8, 49.8), DECK, 46.6)
    pitch(m, ROOF, -49.4, 27.4, -37.8, 49.8, 46.6, 48.8, True)
    if near:
        for k in range(17):                                 # the ribs of that roof
            v = 33.6 + k * .66
            for u in (-49.4, -37.8):
                m.bar(SASH, (u, v, 46.63), (-43.6, v, 48.83), .1)
    m.sides(GREEN, s.box(32.2, 1.2, 55, 15), DECK, 46.5)
    pitch(m, GREEN, 32.2, 1.2, 55, 15, 46.5, 47.6, True)


def build(near):
    m = Place(LOOKS)
    ground(m, near)
    walls(m, near)
    for u, v, look in COLUMNS:
        if near:
            column(m, u, v, look, FLOOR, SOFFIT, .66, not (v == SECOND and abs(u) < 18))
        else:
            m.lathe(STONE, u, v, [(.75, FLOOR), (.58, SOFFIT)], 6, start=np.pi / 6)
    for u, v in PIERS:
        for r, z0, z1 in ((.62, FLOOR, SOFFIT), (.8, FLOOR, 28.8), (.8, 41.45, SOFFIT)) if near else ((.62, FLOOR, SOFFIT),):
            m.box(STONE, u - r, v - r, u + r, v + r, z0, z1)
    ceilings(m, near)
    entablature(m, near)
    pediment(m, near)
    roofs(m, near)
    rails(m, near)
    if near:
        m.lathe(SASH, 0, 21, [(.16, 49.5), (.13, 56), (.07, 62.4), (0, 62.5)], 6)        # the flagpole
    return m


here = Path(__file__).with_suffix("")
build(True).finish(f"{here}.glb", POINT)
build(False).finish(f"{here}-far.glb", POINT)
