"""The railing of the British Museum on Great Russell Street by Sydney Smirke, 1852, with its open gates and granite lodges, and the low
walls round the two lawns of the forecourt.

OSM gives the lines of the railing and of the walls. A photo with a fitted camera gives the gates, the lodge beside them and all
heights. An aerial photo shows the lodge further west. The one further east stands under trees, so its place is a mirror image."""

from pathlib import Path

import numpy as np
import shapely as s

from museum import FOOT, Place

POINT = 530130, 181610
GRANITE, IRON, GOLD, STONE, HAZE = "granite", "iron", "gold", "stone", "haze"
LOOKS = {GRANITE: (0x8A857A, 0, .9), IRON: (0x232427, .1, .6), GOLD: (0xB58E35, .5, .45), STONE: (0xA39C8B, 0, .9), HAZE: (0x55565A, 0, .8)}
GROUND = 25.8                               # the pavement, which is level within 0.2 m along the whole front
DADO, RAIL, TOP, SPIKE = 26.9, 28.15, 29.7, 30.45       # the pierced base, the middle rail, and the band on top from TOP to SPIKE
MIDDLE = -1.78                              # the middle of the gates
STREET = -34.9
# The gates, counted from the middle: a closed panel, a carriage gate on each side of it and a small gate beside each lodge.
PANEL, CARRIAGE, SMALL, LODGE = 1.27, 6.43, 8.63, 9.23
# The railing on both sides of the lodges, from OSM.
WEST = [(-94.1, -28.3), (-93.8, -29.8), (-92.8, -30.4), (-87.5, -31.4), (-79.2, -33), (-72.9, -34.4), (-67.3, -34.6)]
WEST_MIDDLE, EAST_MIDDLE = [(-63.1, -34.7), (-15.2, -35)], [(11.7, -34.7), (59.6, -34.95)]
EAST = [(63.8, -35), (95.5, -35.2), (99.2, -34), (100.9, -31.2), (102.3, -26.8), (102.6, 14.3)]
YARD = [(-97.7, -27.4), (-94.1, -28.3)]     # the gate to the yard of the west house, which is shut
LAWNS = [[(56.5, -21), (56.5, -5.8), (9.1, -5.8), (9.1, -21.5)], [(-8.4, -21.8), (-8.4, -6.3), (-56.6, -6.5), (-56.5, -21.8)]]
BENCHES = [[(52.9, -21.4), (12.3, -21.3)], [(-12.2, -21.7), (-52.7, -21.9)]]


def post(m, u, v, near=True, tall=True):
    """A post of the railing. The tall ones carry an urn."""
    if not near:
        return
    m.lathe(IRON, u, v, [(.4, FOOT), (.4, GROUND + .25), (.33, GROUND + .3), (.33, DADO), (.27, DADO + .1), (.24, TOP - .15), (.34, TOP), (.3, SPIKE), (.38, SPIKE + .05), (.14, SPIKE + .3)], 8)
    if tall:
        m.lathe(IRON, u, v, [(.14, SPIKE + .3), (.24, SPIKE + .5), (.2, SPIKE + .72), (.08, SPIKE + .8), (.16, SPIKE + .95), (0, SPIKE + 1.05)], 6)


def panel(m, a, b, pitch, near=True, low=FOOT):
    """A length of the railing from a to b. low is the height of its lower edge, which is over the head in a small gate."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    size = np.linalg.norm(b - a)
    way = (b - a) / size
    side = np.array([way[1], -way[0]])
    def slab(name, half, z0, z1, x0=0, x1=size, skip=(0,)):
        p = [a + way * x + side * q for x, q in ((x0, half), (x1, half), (x1, -half), (x0, -half))]
        m.hexa(name, [(u, z, -v) for z in (z0, z1) for u, v in p], skip)
    if not near:
        if low < GROUND:                                    # one low slab stops people, and does not look like a wall from afar
            slab(HAZE, .08, FOOT, GROUND + 1.4)
        return
    if low < GROUND:
        slab(IRON, .16, FOOT, GROUND + .22)
        slab(IRON, .12, DADO - .14, DADO)
        count = max(1, round(size / .9))
        for k in range(count):                              # the pierced base, as a row of crosses
            x0, x1 = size * k / count, size * (k + 1) / count
            for z0, z1 in ((GROUND + .22, DADO - .14), (DADO - .14, GROUND + .22)):
                p, q = a + way * x0, a + way * x1
                m.bar(IRON, (*p, z0), (*q, z1), .1)
    else:
        slab(IRON, .1, low - .12, low, skip=())
    if low < RAIL:
        slab(IRON, .06, RAIL - .05, RAIL + .05, skip=())
    slab(IRON, .1, TOP, SPIKE, skip=())
    count = max(2, round(size / pitch))
    for k in range(count):
        c = size * (k + .5) / count
        slab(IRON, .05, max(low, DADO), TOP, c - .05, c + .05, (0, 1))
        if low < RAIL:
            slab(GOLD, .05, RAIL + .05, RAIL + .25, c - .055, c + .055, (0,))
        p = a + way * c
        m.lathe(GOLD, *p, [(.1, SPIKE), (0, SPIKE + .38)], 4)


def fence(m, line, near):
    """The railing along a line, with a post every 5 m."""
    for a, b in zip(line, line[1:]):
        a, b = np.asarray(a, float), np.asarray(b, float)
        size = np.linalg.norm(b - a)
        count = max(1, round(size / 5)) if near else 1
        spots = [a + (b - a) * k / count for k in range(count + 1)]
        for p, q in zip(spots, spots[1:]):
            panel(m, p, q, .5, near)
            post(m, *p, near, False)
    post(m, *line[-1], near, False)


def lodge(m, u, near):
    """A granite lodge on a plinth, with a heavy cornice and a low block on top. Its door towards the museum is shut."""
    west, east, south, north = u - 2.1, u + 2.1, -36.1, -32.4
    at = lambda q: s.box(west - q, south - q, east + q, north + q)
    if near:
        m.sides(GRANITE, at(.22), FOOT, 26.75)
        ring = [(west, south), (east, south), (east, north), (west, north)]
        m.sweep(GRANITE, ring, [(.22, 26.75), (.3, 26.85), (.3, 27.05), (0, 27.3), (0, 30.75), (.12, 30.85), (.12, 31), (.5, 31.25), (.5, 31.5), (0, 31.62), (0, 32.25)], True)
        m.box(IRON, u - .55, north, u + .55, north + .32, 26, 28.4, (0, 2))
        m.box(GRANITE, u - .8, north, u + .8, north + .42, 28.4, 28.75)
    else:
        m.sides(GRANITE, at(.1), FOOT, 31)
        m.block(GRANITE, at(.45), 31, 31.5)
        m.flat(GRANITE, at(.45), 31, False)
        m.sides(GRANITE, at(0), 31.5, 32.25)
    m.flat(GRANITE, at(0), 32.25)


def gates(m, near):
    """The gates between the two lodges. All stand open, with their leaves turned into the forecourt."""
    at = lambda x: MIDDLE + x
    panel(m, (at(-PANEL), STREET), (at(PANEL), STREET), .32, near)
    for q in (-1, 1):
        for x in (PANEL, CARRIAGE, SMALL):
            post(m, at(q * x), STREET, near)
            if not near:
                m.block(HAZE, s.box(at(q * x) - .3, STREET - .3, at(q * x) + .3, STREET + .3), FOOT, SPIKE)
        for x in (PANEL + .1, CARRIAGE - .1):               # the two leaves of a carriage gate
            panel(m, (at(q * x), STREET + .4), (at(q * x), STREET + 2.9), .32, near)
        if near:
            panel(m, (at(q * CARRIAGE), STREET), (at(q * SMALL), STREET), .32, near, 28.45)
            panel(m, (at(q * SMALL), STREET), (at(q * LODGE), STREET), .3, near)
        else:
            u0, u1 = sorted((at(q * SMALL), at(q * LODGE)))
            m.block(HAZE, s.box(u0, STREET - .1, u1, STREET + .1), FOOT, SPIKE)
        lodge(m, at(q * (LODGE + 2.1)), near)


def lawns(m, near):
    """The walls round the lawns. People sit on their lower step. A block at each corner carries a lamp of the map."""
    for line in LAWNS:
        m.sweep(STONE, line, [(.3, FOOT), (.3, 27.02), (.38, 27.06), (.38, 27.18), (-.3, 27.18), (-.3, 26.4), (-.95, 26.4), (-.95, FOOT)] if near else
                [(.34, FOOT), (.34, 27.18), (-.3, 27.18), (-.3, 26.4), (-.95, 26.4), (-.95, FOOT)], ends=True)
        for u, v in line[1:3]:
            m.block(STONE, s.box(u - .62, v - .62, u + .62, v + .62), FOOT, 27.35)
    for line in BENCHES:
        m.sweep(STONE, line, [(.35, FOOT), (.35, 26.36), (-.35, 26.36), (-.35, FOOT)], ends=True)


def build(near):
    m = Place(LOOKS)
    gates(m, near)
    fence(m, WEST, near)
    fence(m, WEST_MIDDLE, near)
    fence(m, EAST_MIDDLE, near)
    fence(m, EAST, near)
    fence(m, YARD, near)
    for u in (-65.2, 61.7):
        lodge(m, u, near)
    lawns(m, near)
    return m


here = Path(__file__).with_suffix("")
build(True).finish(f"{here}.glb", POINT)
build(False).finish(f"{here}-far.glb", POINT)
