"""The Resurrection Gate of St Giles-in-the-Fields: a small stone gateway on Flitcroft Street, opposite the west door.

p goes east towards the church, q to the north from the middle of the gate, z is above sea level, all in metres. OSM has
the gate in the fence there. Two photos from the north show its side, its columns and its height, both small and from far.
The survey does not show it. The arch and the side towards the churchyard are guesses."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

LEVEL = 24.7                                # where the map puts y = 0
DEPTH = 22.5                                # the foot of all walls
STONE, WORN = "stone", "worn"
MATERIALS = {STONE: (0xB3A793, 0, .85), WORN: (0x80776A, 0, .9)}

TURN = np.radians(6.9)
U, V = np.array([np.cos(TURN), np.sin(TURN)]), np.array([-np.sin(TURN), np.cos(TURN)])
CORNER = np.array([529938.0 - 529938, 181256.5 - 181256])    # p = 0, q = 0, seen from the origin of the entry

HALF, SIDE = 1.25, 2.8                      # the opening and the outer sides, from the middle
FRONT, BACK = -.65, .65
SPRING, BEAM, TOP = 27.35, 28.95, 29.95


def at(a, b, z):
    e, n = CORNER + a * U + b * V
    return np.array([e, z - LEVEL, -n])


def flat(m, name, shape, z, up=True):
    """A level face of any outline. z can be a function of the place, for a sloping face."""
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon" or part.area < 1e-4:
            continue
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
            m.add(name, [at(*p, z(*p) if callable(z) else z) for p in (c if up else c[::-1])])


def box(m, name, s0, s1, v0, v1, z0, z1, skip=(0,)):
    m.hexa(name, [at(a, b, z) for z in (z0, z1) for a, b in ((s0, v0), (s1, v0), (s1, v1), (s0, v1))], skip)


def offset(line, d, closed=False):
    """The line moved out by d, with mitred corners."""
    p = np.asarray(line, float)
    ahead = np.diff(np.vstack([p, p[:1]]) if closed else p, axis=0)
    ahead /= np.linalg.norm(ahead, axis=1)[:, None]
    n = np.stack([ahead[:, 1], -ahead[:, 0]], 1)
    before = np.vstack([n[-1:], n[:-1]]) if closed else np.vstack([n[:1], n])
    after = n if closed else np.vstack([n, n[-1:]])
    return p + d * (before + after) / (1 + (before * after).sum(1))[:, None]


def band(m, name, line, profile, closed=False):
    """Run a moulding along a line. profile lists (out, z) from the bottom, and the outside is on the right."""
    rows = []
    for d, z in profile:
        p = offset(line, d, closed)
        rows.append(np.array([at(*q, z) for q in (np.vstack([p, p[:1]]) if closed else p)]))
    for low, high in zip(rows, rows[1:]):
        t = np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)])
        m.add(name, t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6])


def along(line, pitch, trim=0):
    """Places at even steps along each piece of a line, as (point, direction)."""
    for a, b in zip(np.asarray(line, float), np.asarray(line, float)[1:]):
        size = np.linalg.norm(b - a) - 2 * trim
        if size < pitch * .6:
            continue
        step, n = (b - a) / np.linalg.norm(b - a), max(1, round(size / pitch))
        for k in range(n):
            yield a + step * (trim + (k + .5) * size / n), step


class Face(Front):
    """A wall. South and north walls count in p, east and west walls in q, and the heights are above sea level."""
    def __init__(self, m, look, place):
        a, b, inside = {"south": ((0, place), (1, place), (0, place + 1)), "north": ((0, place), (1, place), (0, place - 1)),
                        "east": ((place, 0), (place, 1), (place - 1, 0)), "west": ((place, 0), (place, 1), (place + 1, 0))}[look]
        super().__init__(m, *(CORNER + p * U + q * V for p, q in (a, b, inside)))

    def at(self, a, h, d):
        return super().at(a, h - LEVEL, d)

    def map(self, sh, d):
        return super().map(np.asarray(sh, float) - [0, LEVEL], d)


def turned(m, name, a, b, rings, sides, start=0):
    """Turn a profile of (radius, z) about an upright axis."""
    turn = start + np.arange(sides + 1) * 2 * np.pi / sides
    rows = [np.array([at(a + r * np.cos(t), b + r * np.sin(t), z) for t in turn]) for r, z in rings]
    for low, high in zip(rows, rows[1:]):
        t = np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)])
        m.add(name, t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6])


def head(c, half, z0, spring, rise=None, steps=10):
    """The outline of an opening with a round or a flatter head."""
    rise = half if rise is None else rise
    t = np.linspace(0, np.pi, steps + 1)
    return s.Polygon([(c - half, z0), (c + half, z0), *((c + half * np.cos(a), spring + rise * np.sin(a)) for a in t)])


def beam(m, far=False):
    """The entablature with its cornice and the low block on it."""
    ring = [(FRONT - .45, -SIDE - .05), (BACK + .1, -SIDE - .05), (BACK + .1, SIDE + .05), (FRONT - .45, SIDE + .05)]
    if far:
        band(m, STONE, ring, [(0, BEAM), (.05, 29.5), (.4, 29.75), (.4, TOP)], True)
        flat(m, WORN, s.Polygon(offset(ring, .4, True)), TOP)
    else:
        band(m, STONE, ring, [(0, BEAM), (0, 29.12), (.04, 29.13), (.04, 29.2), (0, 29.21), (0, 29.5)], True)
        band(m, WORN, ring, [(0, 29.5), (.12, 29.58), (.12, 29.64), (.34, 29.72), (.34, 29.84), (.42, 29.92), (.42, TOP), (-.3, TOP + .06)], True)
        flat(m, WORN, s.Polygon(offset(ring, -.3, True)), TOP + .06)
    flat(m, STONE, s.Polygon(ring).difference(s.box(FRONT, -HALF, BACK, HALF)), BEAM, False)
    box(m, WORN, FRONT - .1, BACK - .1, -1.5, 1.5, TOP, TOP + .4)


def full():
    m = Model(MATERIALS)
    opening = head(0, HALF, DEPTH, SPRING, steps=14)
    for look, place in (("west", FRONT), ("east", BACK)):
        f = Face(m, look, place)
        f.relief(STONE, s.box(-SIDE, DEPTH, SIDE, BEAM).difference(opening), 0, 0, "none")
        f.relief(STONE, head(0, HALF + .2, SPRING, SPRING, steps=14).difference(opening), 0, .07)
        f.relief(STONE, s.Polygon([(-.13, 28.55), (.13, 28.55), (.2, BEAM), (-.2, BEAM)]), 0, .16)
        for k in (-1, 1):
            a, b = sorted((k * HALF, k * 1.5))
            f.box(STONE, a, b, SPRING - .12, SPRING + .05, 0, .12)
    west_ = Face(m, "west", FRONT)
    west_.reveal(STONE, opening, FRONT - BACK, 0)
    for k, look in ((1, "north"), (-1, "south")):       # the outer sides, with joints between their large stones
        f = Face(m, look, k * SIDE)
        f.relief(WORN, s.box(FRONT, DEPTH, BACK, BEAM), 0, 0, "none")
        for j in range(8):
            f.box(STONE, FRONT, BACK, 24.95 + j * .5, 25.41 + j * .5, 0, .05, (4,))
        for q in (k * 1.62, k * 2.42):                  # two columns on a common base
            turned(m, STONE, FRONT - .12, q, [(.38, 25.1), (.38, 25.22), (.31, 25.32), (.29, 25.4), (.29, 26.6), (.25, 28.55), (.29, 28.58), (.25, 28.62), (.25, 28.7), (.36, 28.82), (.36, BEAM)], 14)
        box(m, STONE, FRONT - .58, FRONT, *sorted((k * 1.27, k * 2.78)), DEPTH, 25.1)
    beam(m)
    return m


def far():
    """The simple file. People walk through between the two piers."""
    m = Model(MATERIALS)
    for k in (-1, 1):
        a, b = sorted((k * HALF, k * SIDE))
        box(m, STONE, FRONT - .4, BACK, a, b, DEPTH, BEAM)
        box(m, STONE, FRONT, BACK, *sorted((k * HALF, k * .75)), 28.1, BEAM)
    beam(m, True)
    flat(m, STONE, s.box(FRONT, -HALF, BACK, HALF), 28.55, False)
    for look, place in (("west", FRONT), ("east", BACK)):
        Face(m, look, place).relief(STONE, s.box(-HALF, 28.55, HALF, BEAM), 0, 0, "none")
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
far().save(here.with_name(here.stem + "-far.glb"))
