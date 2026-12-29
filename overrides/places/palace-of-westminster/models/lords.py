"""The southern half of the Palace of Westminster without its towers and its river side: the west front on Old Palace
Yard, the south front on Black Rod's Garden, and the roofs over the House of Lords and the Royal Gallery between them.

Plan from OSM. The survey gives the heights of the roofs, except on the west front. That was under a scaffold with a
roof of its own when it was flown, 5 m too high, so it takes the heights of the river front, which OSM has too."""

import numpy as np
import shapely as s
from palace import Flat, blocks, buttress, front, low_roof, octagon, palette, pinnacle, plain_front, plain_turret, pointed, turret
from river import BANDS, COURSES, STOREYS

WEST, SOUTH = -38.5, -132.35
# Buttresses of the west front, north and south of the tall block over the Peers' Entrance.
NORTH_PART = [-10.6, -15.7, -20.8, -26.0, -30.9, -35.8, -40.7, -45.5, -50.2]
SOUTH_PART = [-67.1, -72.1, -77.1, -82.2, -86.8, -91.5, -96.9, -101.8, -106.5]
GARDEN = [-11.9, -6.2, -.5, 5.4, 11.5, 17.3, 23.5, 29.1, 35.3, 41.0]
FLOORS = [((0,), 2.3, 9.75, 12.6, 4, 2), ((0,), 2.3, 14.2, 17.1, 4, 2), ((0,), 2.3, 18.7, 21.9, 4, 2)]
FLOOR_BANDS = [(12.95, 13.85, 4), (17.45, 18.35, 4)]
FLOOR_COURSES = [9.2, 12.85, 13.95, 17.35, 18.45]
DOORS = [(-28.4, 1.35), (-79.6, 1.35), (-99.3, 1.35)]
PLAIN = [((-17.0 - 2.3, 4.4, -128.3, -117.1), 27.6), ((-19.3, -7.7, -117.1, -105.3), 17.9), ((-29.4, -18.8, -112.4, -105.3), 24.0),
         ((-29.4, -22.7, -105.3, -87.3), 18.0), ((-29.5, -22.7, -87.3, -43.9), 27.9), ((-22.7, -10.9, -87.3, -79.0), 28.0),
         ((-22.7, -10.9, -79.0, -70.4), 18.8), ((-11.4, -7.7, -87.2, -43.9), 16.2), ((-29.5, -11.3, -38.3, -28.0), 19.4),
         ((-29.6, -9.7, -28.0, -19.0), 27.6), ((-29.6, -24.8, -19.0, -10.2), 28.2), ((8.0, 14.1, -87.6, -76.9), 16.2),
         ((8.0, 11.5, -76.9, -41.2), 16.2), ((14.1, 23.0, -88.9, -81.8), 29.8), ((23.0, 32.3, -88.0, -81.8), 28.4),
         ((14.1, 24.5, -81.8, -76.9), 16.0), ((24.5, 32.4, -81.8, -37.2), 24.7), ((11.4, 24.5, -43.0, -37.2), 14.9),
         ((11.2, 32.7, -33.5, -28.0), 24.5), ((21.8, 32.7, -28.0, -11.2), 17.6), ((32.7, 37.3, -33.5, -11.4), 25.8),
         ((-7.6, 8.1, -41.2, -29.3), 28.4), ((11.2, 24.2, -11.0, -6.0), 20.4), ((32.35, 46.6, -124.4, -113.0), 20.0),
         ([(-14.0, -11.0), (-10.8, -11.0), (-4.5, -10.9), (-2.4, -10.9), (-2.4, -29.4), (-9.7, -29.4), (-9.7, -24.3), (-11.0, -24.3), (-11.0, -19.0), (-14.0, -19.0)], 14.4),
         ([(2.5, -28.0), (11.2, -28.0), (11.2, -4.9), (4.5, -10.9), (2.5, -10.9)], 14.2)]
NARROW = [((0, -41.2), (0, -8.2), 2.4, 30.0, 31.7), ((-4.6, -35.35), (37.0, -35.35), 1.85, 29.4, 31.2), ((-34.0, -41.15), (-11.4, -41.15), 2.8, 25.2, 28.2)]


def west_roof(m, a, b, far=False):
    """The iron roof of the west front, steep to the street and to the court."""
    m.pitched("roof", (-34.0, a), (-34.0, b), 4.2, 24.0, 28.3, .5)
    m.band("stone", [(-29.5, min(a, b)), (-29.5, max(a, b))], [(0, 0), (0, 24.0)])
    if not far:
        m.crest("iron", (-34.4, a), (-34.4, b), 28.3)
        for y in np.arange(min(a, b) + 2.5, max(a, b) - 1, 2.55):
            m.spike("iron", -37.0, y, 25.4, .2, .9)


def entrance_block(m):
    """The tall gabled block over the Peers' Entrance, with a clock, and the porch where cars stop."""
    y0, y1 = -62.6, -55.3
    faces = [((WEST, y1), (WEST, y0), 0), ((WEST, y0), (-29.5, y0), 24), ((-29.5, y0), (-29.5, y1), 24), ((-29.5, y1), (WEST, y1), 24)]
    for i, (a, b, low) in enumerate(faces):
        f = Flat(m, a, b, low, 29.4)
        c = f.length / 2
        if i == 0:
            for _, _, h0, h1, _, tiers in FLOORS:
                f.window(c, 2.5, h0, h1, 4, tiers, .4)
                for q in (-2.2, 2.2):
                    f.window(c + q, .95, h0, h1, 2, tiers)
            for h0, h1, n in FLOOR_BANDS:
                f.carved(c - 2.7, c + 2.7, h0, h1, 7)
            for h in (*FLOOR_COURSES, 22.7, 24.0):
                m.course("ashlar", [a, b], h)
            f.window(c, 1.9, 4.3, 7.6, 1, 1, .5, glass="door", head=.9)
            for q in (-1, 1):
                f.window(c + q * 1.75, 1.2, 25.0, 28.2, 2, 2)
            f.relief("ashlar", s.Point(c, 26.8).buffer(.98, 4), 0, .14)
            f.relief("recess", s.Point(c, 26.8).buffer(.8, 4), .14, .16)
            f.relief("ashlar", s.Point(c, 26.8).buffer(.52, 4), .16, .18)
            f.beam("iron", (c, 26.8), (c - .3, 27.2), .09, .06, .22)
            f.beam("iron", (c, 26.8), (c + .5, 27.05), .08, .06, .24)
            f.carved(c - 2.8, c + 2.8, 23.0, 23.9, 7)
        else:
            f.window(c, 1.6, 25.0, 28.2, 2, 2)
        f.close()
        m.course("ashlar", [a, b], 29.5, .3, .6)
    # Gables to the street and to the court, over a roof that runs between them.
    m.pitched("roof", (WEST + .4, -58.95), (-29.9, -58.95), 3.65, 29.5, 34.3)
    for x, way in ((WEST, -1), (-29.5, 1)):
        a, b = ((x, y1), (x, y0)) if way < 0 else ((x, y0), (x, y1))
        f = Flat(m, a, b, 29.5, 30)
        c = f.length / 2
        shape = s.Polygon([(.3, 29.5), (f.length - .3, 29.5), (c + .35, 35.6), (c + .35, 36.2), (c - .35, 36.2), (c - .35, 35.6)])
        f.relief("stone", shape, -.45, 0)
        t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(shape))]
        v = f.map(np.array(t), -.45)
        m.add("stone", v if f.flip else v[:, ::-1])
        for q in (-1.9, -.95, 0, .95, 1.9):
            f.panel(c + q, .55, 30.1, 34.4 - abs(q) * 1.55)
        pinnacle(m, *(f.a + f.along * c - f.out * .2), 36.0, 38.4, .22, 4)
    for x, y in ((WEST - .1, y1), (WEST - .1, y0), (-29.6, y1), (-29.6, y0)):
        front_ = x < -35
        turret(m, x, y, .85, 0 if front_ else 22, 30.4, 38.4, ((.36, 1.), (.6, .8)), courses=[h for h in (9.2, 13.4, 17.9, 22.7, 24, 29.5) if front_ or h > 22], bars=.26)
    # The porch: four piers and a thick flat roof with battlements, high enough to walk and drive under.
    for y in (-63.4, -60.7, -57.2, -54.5):
        m.block("stone", (-43.6, -42.6, y - .5, y + .5), 2.5, 8.5)
        pinnacle(m, -43.1, y, 9.6, 12.4, .3, 4, False)
    for y in (-63.4, -54.5):
        m.block("stone", (-39.3, WEST, y - .5, y + .5), 2.5, 8.5)
    m.block("ashlar", (-43.6, WEST, -63.9, -54.0), 8.4, 9.5, "roof")
    m.prism("stone", [(-43.6, -63.9), (-38.5, -63.9), (-38.5, -54.0), (-43.6, -54.0)], 8.39, 8.4)
    m.add("stone", [[[-43.6, 8.4, 63.9], [-38.5, 8.4, 54.0], [-38.5, 8.4, 63.9]], [[-43.6, 8.4, 63.9], [-43.6, 8.4, 54.0], [-38.5, 8.4, 54.0]]])
    f = Flat(m, (-43.6, -54.0), (-43.6, -63.9), 9.5, 10.4)
    f.parapet(9.5, 10.3, 7, .3, .3)
    for x0, x1 in ((1.0, 2.7), (3.7, 6.2), (7.2, 8.9)):
        c, r = (x0 + x1) / 2, (x1 - x0) / 2
        g = s.box(x0, 6.4, x1, 8.4).difference(pointed(c, r, 4, 8.2, .8))
        f.relief("stone", g, -.5, 0, "all")


def vent_tower(m, far=False):
    """The tall ventilator beside the Peers' Lobby: a stone foot, an open iron box round its louvres, and a spirelet."""
    x, y = -7.95, -35.25
    m.block("stone", (x - 3.3, x + 3.3, y - 3.05, y + 3.05), 0, 37.6)
    if far:
        m.frustum("roof", (x - 2.9, x + 2.9, y - 2.8, y + 2.8), (x - 2.4, x + 2.4, y - 2.4, y + 2.4), 37.6, 46.4)
        m.frustum("roof", (x - 2.4, x + 2.4, y - 2.4, y + 2.4), (x - .8, x + .8, y - .8, y + .8), 46.4, 49.0)
        m.turned("roof", x, y, [(1.0, 49), (.9, 51.6), (0, 55.4)], 4)
        return
    c = [(x - 3.3, y - 3.05), (x + 3.3, y - 3.05), (x + 3.3, y + 3.05), (x - 3.3, y + 3.05)]
    m.course("ashlar", c, 34.0, closed=True)
    m.course("ashlar", c, 37.6, .35, .6, True)
    m.block("roof", (x - 2.9, x + 2.9, y - 2.7, y + 2.7), 37.6, 39.0)
    m.post("recess", x, y, 39.0, 46.0, 3.0)
    for i in range(4):
        a, b = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)][i]), np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)][(i + 1) % 4])
        f = Flat(m, c[i], c[(i + 1) % 4], 30, 31)
        for k in range(5):
            f.panel(f.length / 2 + (k - 2) * 1.15, .8, 34.5, 37.0)
        p = np.array([x, y]) + a * 2.65
        m.post("roof", *p, 37.6, 47.2, .5, tip=2.6)
        m.course("roof", [np.array([x, y]) + a * 2.6, np.array([x, y]) + b * 2.6], 46.3, .3, 1.0)
        m.band("roof", [np.array([x, y]) + b * 2.35, np.array([x, y]) + a * 2.35], [(0, 45.7), (0, 46.6)])
        for t in (.33, .67):
            q = np.array([x, y]) + (a + (b - a) * t) * 2.6
            m.post("roof", *q, 39.0, 46.2, .26)
        m.beam("roof", [p[0], 42.8, -p[1]], [x + b[0] * 2.65, 42.8, -(y + b[1] * 2.65)], .28, .2, [(a + b)[0] / 2, 0, -(a + b)[1] / 2])
        g = Flat(m, np.array([x, y]) + a * 1.51, np.array([x, y]) + b * 1.51, 39, 46)
        for h in np.arange(39.6, 45.6, .8):
            g.flat("roof", s.box(.2, h, 2.8, h + .4), .03)
        m.post("roof", x + a[0] * .72, y + a[1] * .72, 48.6, 51.8, .3, tip=1.5)
    m.frustum("roof", (x - 2.6, x + 2.6, y - 2.6, y + 2.6), (x - .8, x + .8, y - .8, y + .8), 46.5, 48.9)
    m.post("recess", x, y, 48.8, 51.8, .8)
    m.turned("roof", x, y, [(1.25, 51.6), (.85, 52.0), (.3, 53.6), (.4, 53.8), (0, 55.4)], 4)


def full():
    m = palette("stone", "ashlar", "recess", "glass", "roof", "iron", "gold", "door")
    ground = [((0,), 1.25, 5.8, 8.0, 2, 1)]
    for a, b, at, odd in ((-7.4, -55.1, NORTH_PART, 1), (-62.8, -110.6, SOUTH_PART, 0)):
        front(m, (WEST, a), (WEST, b), [a - u for u in at], 0, 22.7, 24.2, 28.9, FLOORS, FLOOR_BANDS, FLOOR_COURSES, ground, half=.6, out=.6,
              pier=.36, oriels=range(odd, 10, 2), oriel=(9.3, 22.7), ribs=(-1.75, -1.4, 1.4, 1.75))
        edges = [a, *at, b]
        for k, (p, q) in enumerate(zip(edges, edges[1:])):
            if k % 2 != odd and abs(p - q) > 4:
                # A balcony on brackets in the bays without a bay window.
                f = Flat(m, (WEST, (p + q) / 2 + 1.6), (WEST, (p + q) / 2 - 1.6), 8, 9)
                f.box("ashlar", 0, 3.2, 8.75, 9.1, 0, .75, (4,))
                f.box("ashlar", 0, 3.2, 9.1, 9.75, .6, .75)
                f.carved(.2, 3.0, 9.2, 9.65, 6)
                f.box("stone", .3, 2.9, 8.35, 8.75, 0, .45, (1, 4))
        west_roof(m, a, b)
    for u, r in DOORS:
        f = Flat(m, (WEST, u + 2), (WEST, u - 2), 4, 9)
        f.relief("ashlar", pointed(2, r + .4, 2, 8.2, .9).difference(pointed(2, r, 1, 7.8, .9)), 0, .22)
        f.flat("door", pointed(2, r, 2, 7.8, .9), .06)
    entrance_block(m)

    # The south front. Every bay has two windows on each floor, with a statue between them.
    pairs = [((-1.28, 1.28), 1.3, h0, h1, 2, tiers) for _, _, h0, h1, _, tiers in STOREYS]
    a = -17.6
    front(m, (a, SOUTH), (46.2, SOUTH), [v - a for v in GARDEN], 0, 22.6, 24.2, 29.85, pairs, [(15.05, 16.45, 4)], COURSES,
          [((-1.2, 1.2), .7, 6.0, 7.8, 1, 1)], half=.62, out=.78, pier=.42, ribs=(-.42, .42))
    for p, q in zip([*GARDEN[:-1]], GARDEN[1:]):
        f = Flat(m, ((p + q) / 2 - 1, SOUTH), ((p + q) / 2 + 1, SOUTH), 0, 1)
        for h in (11.0, 18.0):
            f.box("ashlar", .78, 1.22, h, h + 1.9, 0, .32, (4,))
            f.box("ashlar", .66, 1.34, h + 2.3, h + 2.9, 0, .36, (4,))
            f.box("ashlar", .7, 1.3, h - .35, h, 0, .34, (4,))
    m.pitched("roof", (4.4, -128.4), (46.6, -128.4), 3.85, 24.0, 27.8)
    m.crest("iron", (-19, -128.4), (46.4, -128.4), 27.8)
    m.add("roof", [[[-19.3, 24.0, 132.25], [4.4, 24.0, 132.25], [4.4, 27.8, 128.3]], [[-19.3, 24.0, 132.25], [4.4, 27.8, 128.3], [-19.3, 27.8, 128.3]]])
    blocks(m, [((4.4, 46.3, -128.4, -124.5), 24.0)])
    for v in np.arange(-15.5, 45, 1.95):
        m.spike("iron", v, -131.1, 25.0, .2, .9)

    blocks(m, PLAIN)
    for a, b, half, eave, ridge in NARROW:
        low_roof(m, a, b, half, eave, ridge)
    # The Royal Gallery, the Prince's Chamber and the House of Lords under one long roof.
    m.pitched("roof", (0, -117.1), (0, -41.2), 7.85, 24.4, 29.8, 2.4, "stone", "stone", 0)
    for q in (-1, 1):
        a, b = ((7.85, -117), (7.85, -41.4)) if q > 0 else ((-7.85, -41.4), (-7.85, -117))
        f = Flat(m, a, b, 0, 1)
        for x in np.arange(3, f.length - 2, 5.0):
            f.flat("glass", pointed(x, 1.25, 17.6, 23.2), .05)
            f.rib("stone", x + 2.5, .6, 0, 24.2, .5)
        for u in np.arange(-113, -44, 5.0):
            m.spike("iron", q * 5.4, u, 26.8, .3, 1.1, 4)
        m.crest("iron", (q * 2.4, -117), (q * 2.4, -41.3), 29.8, .5, 2.4)
    # The round stair by the Royal Court, with its battlements.
    x, y = 7.5, -118.4
    m.turned("stone", x, y, [(2.75, 0), (2.75, 28.4), (3.0, 28.7), (3.0, 29.0), (2.4, 29.3), (2.3, 32.0), (2.6, 32.3), (2.6, 32.7), (0, 32.8)])
    ring = octagon(x, y, 2.4)
    for k in range(8):
        f = Flat(m, ring[k], ring[(k + 1) % 8], 29, 32)
        f.panel(f.length / 2, .9, 29.7, 31.7, "glass")
        m.post("stone", *octagon(x, y, 2.45)[k], 32.6, 33.6, .8, .35, (k + .5) * np.pi / 4 + np.pi / 2)
    vent_tower(m)
    return m


def far():
    m = palette("stone", "glass", "roof", "iron")
    for a, b, at in ((-7.4, -55.1, NORTH_PART), (-62.8, -110.6, SOUTH_PART)):
        edges = [a, *at, b]
        bays = [a - (p + q) / 2 for p, q in zip(edges, edges[1:]) if abs(p - q) > 3.4]
        plain_front(m, (WEST - .3, a), (WEST - .3, b), 22.7, 24.2, 0, [(bays, 2.2, h0, h1) for _, _, h0, h1, _, _ in FLOORS], [a - u for u in at], 28.9)
        west_roof(m, a, b, True)
    y0, y1 = -62.6, -55.3
    m.block("stone", (WEST - .3, -29.5, y0, y1), 0, 29.8, "roof")
    m.pitched("roof", (WEST - .2, -58.95), (-29.5, -58.95), 3.65, 29.8, 35.4, ends="stone")
    for x, y in ((WEST - .1, y1), (WEST - .1, y0), (-29.6, y1), (-29.6, y0)):
        plain_turret(m, x, y, .85, 0, 30.4, 38.6)
    f = Flat(m, (WEST - .3, y1), (WEST - .3, y0), 0, 1)
    for _, _, h0, h1, _, _ in FLOORS:
        f.flat("glass", s.box(1.2, h0, f.length - 1.2, h1), .06)
    for q in (-1.75, 1.75):
        f.flat("glass", s.box(f.length / 2 + q - .6, 25, f.length / 2 + q + .6, 28.2), .06)
    for y in (-63.4, -60.7, -57.2, -54.5):
        m.block("stone", (-43.6, -42.6, y - .5, y + .5), 2.5, 8.4)
    m.hexa("stone", [(-43.6, 8.4, 63.9), (WEST, 8.4, 63.9), (WEST, 8.4, 54.0), (-43.6, 8.4, 54.0), (-43.6, 10.2, 63.9), (WEST, 10.2, 63.9), (WEST, 10.2, 54.0), (-43.6, 10.2, 54.0)])
    edges = [-17.6, *GARDEN, 46.2]
    bays = [(p + q) / 2 + 17.6 for p, q in zip(edges, edges[1:])]
    plain_front(m, (-17.6, SOUTH - .3), (46.2, SOUTH - .3), 22.6, 24.2, 0, [([b + q * 1.28 for b in bays for q in (-1, 1)], 1.2, h0, h1) for _, _, h0, h1, _, _ in STOREYS],
                [v + 17.6 for v in GARDEN], 29.9)
    m.pitched("roof", (-19.3, -128.4), (46.6, -128.4), 4.0, 24.1, 27.8, wall="stone", foot=0)
    blocks(m, PLAIN, True)
    for a, b, half, eave, ridge in NARROW:
        low_roof(m, a, b, half, eave, ridge, far=True)
    m.pitched("roof", (0, -117.1), (0, -41.2), 7.85, 24.4, 29.8, 2.4, "stone", "stone", 0)
    m.turned("stone", 7.5, -118.4, [(2.7, 0), (2.6, 33), (0, 33.1)], 8)
    vent_tower(m, True)
    return m
