"""The flats of Rathbone Square, on the north side and the west side of the garden, with the two arched passages from the streets.

OSM gives the plan and the passages, and the survey the lines of the walls and the heights. A photo from the garden, measured with the
survey, gives the stepped front in the west with its passage to Newman Street, and other photos give the passage to Rathbone Place. The
fronts on both streets and the back are guessed. square.py tells how u, v and z lie."""

from pathlib import Path

import numpy as np
import shapely as s

from square import BRICK, BRONZE, DARK, FOOT, GLASS, GREEN, METAL, ROOF, STREET, Square

FLOORS = [31.0, 34.1, 37.2, 40.2, 43.3, 46.4]
EAST = (26.0, 93.7), (24.6, 67.9), 2.35, 29.4         # the passage from Rathbone Place: its mouths, half its width, and where its arch starts
WESTERN = (23.2, -1.3), (23.2, 18.7), 1.55, 30.6      # the narrow one from Newman Street
WALL = 21.4                                           # the wall with the balconies


def flats(m, w, centres, floors, half=1.2, high=2.05, frame=True):
    for c in centres:
        for z in floors:
            m.group(w, c - half, c + half, ((z, z + high),), frame)


def spread(length, pitch, edge=.8):
    n = max(1, round((length - 2 * edge) / pitch))
    return [edge + (k + .5) * (length - 2 * edge) / n for k in range(n)]


def loggia(m, w, s0, s1, floors):
    """An open balcony within the wall."""
    for z in floors:
        w.relief(DARK, s.box(s0, z - .05, s1, z + 2.1), .03, .03, "none")
        w.box(METAL, s0 - .1, s1 + .1, z - .85, z, 0, .3, (4,)) if m.near else None
        if m.near:
            w.relief(GLASS, s.box(s0 + .5, z + .1, (s0 + s1) / 2 - .1, z + 1.95), .05, .05, "none")
            w.relief(GLASS, s.box((s0 + s1) / 2 + .1, z + .1, s1 - .5, z + 1.95), .05, .05, "none")


def west(m):
    """The houses between Newman Street and the garden. They step down to the south."""
    p = WESTERN
    m.mass(BRICK, (0, -1.0, 11.5, 5.2), FOOT, 45.5)
    m.mass(BRICK, (0, 5.2, 11.5, 18.8), FOOT, 56.0)
    m.mass(BRICK, (11.5, -1.2, 21.5, 2.2), FOOT, 50.3)
    m.mass(BRICK, (11.5, 2.2, 21.5, 18.8), FOOT, 56.0)
    m.mass(BRONZE, (3.0, 7.0, 21.4, 18.6), 55.9, 58.8)
    # The brown part over the passage.
    hole = s.box(p[0][0] - p[2], -9, p[0][0] + p[2], 99)
    c = p[0][0] - 21.5
    for a, b, flip in (((21.5, -1.2), (25.2, -1.2), 1), ((25.2, 18.8), (21.5, 18.8), 0)):
        w = m.front(a, b, (23, 9))
        x = c if flip else w.length - c
        top = 50.3 if flip else 58.9
        w.relief(BRONZE, s.box(0, FOOT, w.length, top).difference(m.arch(x, p[2], p[3], 12 if m.near else 4)), 0, 0, "none")
        m.tiles(w, 0, w.length, 34.0, top - .5, 11 + flip)
        m.mouth(w, x, p[2], p[3])
        for z in (*FLOORS[1:], *(() if flip else (49.4, 53.0))):
            m.group(w, x - 1.2 if flip else x - .85, x - .3 if flip else x + .1, ((z, z + 2.2),), False)
    m.flat(ROOF, s.box(21.5, -1.2, 25.2, 5.5), 50.3)
    m.mass(BRONZE, (21.5, 5.5, 25.2, 18.79), 50.2, 58.9)
    m.tunnel(*p)
    if m.near:                               # the lower brown ceiling half way through
        m.box(BRONZE, p[0][0] - p[2], 7.0, p[0][0] + p[2], 11.5, 29.6, 30.7, ())
    # The tall brick house with its brown top.
    m.mass(BRICK, (25.2, -1.2, 37.0, 2.2), FOOT, 50.3)
    m.mass(BRICK, (25.2, 2.2, 37.0, 18.8), FOOT, 50.4)
    m.mass(BRONZE, (25.2, 3.0, 34.6, 16.9), 50.3, 56.8)
    m.mass(BRONZE, (34.6, 3.0, 36.4, 16.9), 50.3, 53.3)
    if m.near:
        for box in ((26.5, 16.2, 32.4, 16.9), (31.9, 6.0, 32.4, 16.9)):
            m.box(BRONZE, *box, 58.2, 58.6, ())
        m.box(BRONZE, 31.9, 16.4, 32.4, 16.9, 56.7, 58.2)
    w = m.front((37.0, 18.8), (25.2, 18.8), (30, 9))
    flats(m, w, (1.95, 5.5), FLOORS, 1.15)
    loggia(m, w, 7.6, 11.4, FLOORS)
    m.group(w, 7.6, 11.4, ((STREET + .1, 30.0),), False)
    if m.near:
        w.box(DARK, 0, w.length, 43.05, 43.25, 0, .12, (4,))
    w = m.front((34.6, 16.9), (25.2, 16.9), (30, 9))
    flats(m, w, (3.1, 6.7), (53.0, 50.45), 1.15, 2.3, False)
    m.group(w, 8.4, 9.2, ((50.45, 51.3), (53.0, 55.3)), False)
    m.tiles(w, 0, w.length, 50.6, 56.5, 5)
    m.mass(BRICK, (37.0, -1.5, 45.9, 9.7), FOOT, 50.2)
    m.mass(BRICK, (37.0, 9.7, 46.8, 15.8), FOOT, 43.4)
    m.mass(BRICK, (37.0, 15.8, 46.9, 18.6), FOOT, 37.2)
    m.mass(BRICK, (45.9, -1.7, 57.4, 10.6), FOOT, 43.6)
    w = m.front((46.8, 15.8), (37.0, 15.8), (44, 9))
    flats(m, w, (3.2, 7.9), (37.25, 40.3))
    w = m.front((46.9, 18.6), (37.0, 18.6), (44, 9))
    flats(m, w, (2.6,), FLOORS[:2], 1.3)
    loggia(m, w, 5.6, 9.2, FLOORS[:2])
    for a, b in ((1.1, 4.1), (5.6, 9.2)):
        m.group(w, a, b, ((STREET + .1, 30.0),), False)
    w = m.front((57.4, 10.6), (46.9, 10.6), (52, 5))
    flats(m, w, (3.2, 7.6), FLOORS[:4])
    w = m.front((57.4, -1.7), (57.4, 10.6), (52, 5))
    flats(m, w, spread(12.3, 4), FLOORS[:4])
    if m.near:                               # railings of the terraces
        for a, b, z in (((37.0, 18.5), (46.8, 18.5), 37.2), ((37.0, 15.7), (46.7, 15.7), 43.4)):
            for h in (.5, 1.0):
                m.beam(DARK, (a[0], z + h, -a[1]), (b[0], z + h, -b[1]), .1, .1, (0, 1, 0))
            for x in np.linspace(a[0] + .05, b[0] - .05, 7):
                m.box(DARK, x - .05, a[1] - .05, x + .05, a[1] + .05, z, z + 1.0)
    # The front on Newman Street.
    for a, b, v, floors in ((0, 11.5, -1.0, FLOORS[:4]), (11.5, 21.5, -1.2, FLOORS), (25.2, 37.0, -1.2, FLOORS), (37.0, 45.9, -1.5, FLOORS), (45.9, 57.4, -1.7, FLOORS[:4])):
        w = m.front((a, v), (b, v), (a + 3, 9))
        flats(m, w, spread(b - a, 3.7), floors)
        for c in spread(b - a, 5):
            m.group(w, c - 2.0, c + 2.0, ((STREET + .1, 30.0),), False)


def slab(m):
    """The long house on the north side, with balconies that point left and right in turn."""
    street = lambda u: 91.6 + (u - WALL) * .075
    m.mass(BRICK, [(.6, 18.7), (WALL, 18.7), (WALL, street(WALL)), (-.4, street(-.4)), (.6, 77.0)], FOOT, 56.0)
    m.mass(BRONZE, (3.6, 21.5, 19.4, 43.5), 55.9, 58.7)
    m.mass(BRICK, [(-13.1, 88.4), (-11.6, 76.3), (.6, 77.0), (-.4, street(-.4))], FOOT, 50.4)
    m.mass(BRICK, (-3.8, 23.0, .6, 69.9), FOOT, 31.2)
    m.mass(BRICK, (-12.2, 41.2, -3.8, 69.0), FOOT, 29.9)
    w = m.front((WALL, 18.8), (WALL, 67.9), (9, 40))
    centres = spread(w.length, 5.2, .6)
    pitch = centres[1] - centres[0]
    floors = [*FLOORS, 49.6, 52.8]
    for k, c in enumerate(centres):
        for j, z in enumerate(floors):
            m.group(w, c - 1.7, c + 1.7, ((z - .1, z + 2.2),), False)
            x0, x1, turn = c - pitch * .42, c + pitch * .42, (k + j) % 2
            if m.near:
                plan = [(x0, 0), (x0, 1.45 if turn else .5), (x1, .5 if turn else 1.45), (x1, 0)]
                m.prism(w, METAL, plan, z - .4, z + .75)
            else:
                w.box(METAL, c - pitch / 2, c + pitch / 2, z - .4, z + .75, 0, 1.2, (0, 4))
    if m.near:                               # the dark shop fronts under a long canopy
        for c in centres:
            m.group(w, c - 2.1, c + 2.1, ((STREET + .1, 30.0),), False)
        w.box(DARK, 6, w.length - 1, 30.2, 30.5, 0, 1.5, (4,))
    w = m.front((WALL, street(WALL)), (-13.1, 88.4), (5, 60))
    flats(m, w, spread(w.length, 3.8), FLOORS)
    for c in spread(w.length, 5.4):
        m.group(w, c - 2.1, c + 2.1, ((STREET + .1, 30.2),), False)
    w = m.front((WALL, street(WALL)), (-.4, street(-.4)), (5, 60))
    flats(m, w, spread(w.length, 3.8), (49.6, 52.8))
    w = m.front((.6, 77.0), (.6, 18.8), (9, 40))
    flats(m, w, spread(w.length, 4.4), FLOORS)


def east(m):
    """The brown house over the passage to Rathbone Place, and the pale one beside it."""
    a, b, half, spring = EAST
    m.mass(BRICK, [(27.4, 67.0), (31.6, 67.0), (31.3, 94.05), (28.9, 93.95), (28.9, 93.0), (27.4, 93.0)], 33.0, 46.6)
    m.mass(BRONZE, [(27.4, 67.0), (31.6, 67.0), (31.35, 90.7), (27.4, 90.4)], 46.5, 55.3)
    m.sides(BRICK, s.Polygon([(28.6, 67.0), (31.6, 67.0), (31.3, 94.05), (28.9, 93.95)]), FOOT, 33.0)
    m.face(BRICK, [(27.4, 67.0, FOOT), (28.6, 67.0, FOOT), (28.6, 67.0, 33.0), (27.4, 67.0, 33.0)], (0, -1, 0))
    m.face(BRICK, [(27.4, 67.0, FOOT), (27.4, 68.0, FOOT), (27.4, 68.0, 33.0), (27.4, 67.0, 33.0)], (-1, 0, 0))
    m.mass(BRONZE, (WALL, 67.9, 27.4, 90.4), 33.0, 56.0)
    m.mass(BRONZE, (WALL, 90.4, 28.9, 93.7), 33.0, 50.0)
    for p, q, mid, look in (((28.9, 93.7), (WALL, 93.7), a[0], 1), ((WALL, 67.9), (27.4, 67.9), b[0], 0)):
        w = m.front(p, q, (24, 80))
        x = p[0] - mid if look else mid - p[0]
        w.relief(BRONZE, s.box(0, FOOT, w.length, 33.05).difference(m.arch(x, half, spring, 12 if m.near else 4)), 0, 0, "none")
        m.mouth(w, x, half, spring)
        m.tiles(w, 0, w.length, 32.6, 49.8 if look else 55.8, 21 + look)
        if look:
            for z in FLOORS[1:]:
                m.group(w, 1.0, 2.3, ((z, z + 2.2),), False)
                m.group(w, 4.6, 6.6, ((z, z + 2.2),), False)
        else:
            for z in (*FLOORS[1:], 49.6, 52.8):
                m.group(w, .5, 2.9, ((z - .1, z + 2.1),), False)
                w.relief(DARK, s.box(3.3, z - .2, 5.4, z + 2.1), .03, .03, "none")
                if m.near:
                    w.relief(METAL, s.box(3.3, z + .8, 5.4, z + .9), .05, .05, "none")
    m.tunnel(a, b, half, spring)
    w = m.front((WALL, 67.0), (31.6, 67.0), (28, 80))
    m.group(w, 7.4, 8.8, ((47.6, 49.6), (51.2, 53.2)), False)
    if m.near:                               # the open gates, folded back against both walls
        for q in (-1, 1):
            u = a[0] + q * (half - .22) - .05
            m.box(BRONZE, u - .06, 91.2, u + .06, 93.4, STREET + .05, STREET + .2, ())
            m.box(BRONZE, u - .06, 91.2, u + .06, 93.4, STREET + 2.35, STREET + 2.5, ())
            for k in range(6):
                v = 91.26 + k * .416
                m.box(BRONZE, u - .06, v - .06, u + .06, v + .06, STREET + .2, STREET + 2.35, (0, 1))


HERE, POINT = Path(__file__).parent, (529535, 181455)
for near, end in ((True, ""), (False, "-far")):
    m = Square(near, 26.66)
    west(m)
    slab(m)
    east(m)
    m.finish(HERE / f"rathbone-square-apartments{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
