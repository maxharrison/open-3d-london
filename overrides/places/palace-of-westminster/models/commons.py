"""The northern half of the Palace of Westminster without its river side: the front on New Palace Yard with its low
arcade, the front towards Westminster Bridge, the roofs over the House of Commons, and the ventilators.

Plan from OSM, heights of the roofs from the survey, windows and courses from the photos of May 2026. The link in the
north ends at the wall of the clock tower, at the heights that elizabeth-tower.glb has there."""

import numpy as np
import shapely as s
from palace import Flat, blocks, front, low_roof, octagon, palette, pinnacle, plain_front, pointed, turret, wall_windows
from river import BANDS, COURSES, STOREYS

YARD = -12.4
CLOCK = 139.36                      # the wall of the clock tower
BRIDGE = 132.95                     # the front towards the bridge
PIERS = [135.7, 131.2, 126.3, 121.6, 116.8, 112.1, 107.2, 102.7, 98.0, 93.3]
TURRETS = [40.3, 34.4, 29.0, 23.6, 17.9, 12.2, 6.6, 1.1]
FLOORS = [((0,), 1.95, 9.9, 12.8, 3, 2), ((0,), 1.95, 14.85, 17.75, 3, 2), ((0,), 1.95, 19.2, 21.9, 3, 1)]
FLOOR_BANDS = [(13.3, 14.4, 3), (18.1, 18.85, 3)]
FLOOR_COURSES = [9.35, 13.1, 14.6, 17.95, 18.95]
PLAIN = [((21.3, 32.4, 43.1, 79.7), 29.3), ((24.5, 32.4, 43.1, 51.5), 31.9), ((-12.45, -8.0, 46.7, 87.5), 17.4), ((8.8, 13.0, 40.0, 79.7), 17.4),
         ((7.5, 13.0, 40.0, 46.3), 31.6), ((-7.3, 7.7, 27.5, 42.3), 29.2), ((-15.8, -10.0, 27.8, 37.7), 28.4), ((-18.8, -8.0, 38.0, 46.7), 25.3),
         ((21.9, 32.7, 5.4, 33.4), 14.4), ((30.5, 37.3, 19.8, 25.2), 31.1), ((32.6, 37.4, 25.2, 33.5), 25.8), ((32.7, 37.3, 9.4, 19.8), 25.8),
         ((11.1, 22.0, 27.9, 33.4), 14.6), ((13.0, 21.4, 37.3, 43.1), 15.2), ((21.4, 37.4, 37.3, 43.1), 28.2), ((10.9, 22.0, 2.1, 10.7), 14.2),
         ((-12.4, -8.0, 82.9, 89.5), 28.2),
         ([(2.6, 10.8), (4.6, 10.8), (11.0, 4.4), (11.1, 33.3), (7.6, 33.3), (7.6, 27.5), (2.6, 27.5)], 13.4),
         ([(-2.5, 10.8), (-2.5, 27.5), (-7.3, 27.5), (-10.7, 27.8), (-10.7, 10.8), (-9.0, 6.2), (-4.4, 10.8)], 13.3)]
NARROW = [((.05, 8.2), (.05, 27.6), 2.55, 29.8, 31.6), ((8.6, -.25), (22.0, -.25), 2.35, 29.7, 31.6), ((7.6, 35.4), (36.8, 35.4), 1.95, 29.3, 31.1)]


def commons_roofs(m, far=False):
    """The House of Commons and its lobbies, the wing across the courts, and the link to the clock tower."""
    m.block("stone", (-8.1, 8.8, 42.3, 89.6), 0, 29.2, "roof")
    m.block("stone", (-3.0, 3.7, 42.3, 83.0), 29.0, 31.0, "roof")
    m.block("stone", (-7.5, 8.4, 80.5, 88.5), 29.0, 32.0, "roof")
    m.pitched("roof", (2.3, 85.0), (32.4, 85.0), 5.3, 27.4, 29.4, 2.0, "stone", "stone", 0)
    # The lobbies on the river side of the Central Tower, with the largest ventilator.
    m.pitched("roof", (21.9, -.25), (37.4, -.25), 5.75, 29.6, 32.7, 2.6, "stone", "stone", 0)
    m.block("stone", (32.6, 37.35, -11.4, 9.5), 0, 30.3, "roof")
    # The long wing on the yard. Its roof is steep on both sides and flat on top.
    a, b, c = 88.0, 128.3, CLOCK + 1
    for p, q, section in ((a, b, [(2.25, 24.0), (-3.9, 28.3), (-7.2, 28.3), (YARD, 24.1)]), (b, c, [(-2.15, 24.2), (-7.25, 28.3), (YARD, 24.1)])):
        for (x, h), (z, k) in zip(section, section[1:]):
            m.add("roof", [[[x, h, -p], [x, h, -q], [z, k, -q]], [[x, h, -p], [z, k, -q], [z, k, -p]]])
        end = [[x, h, -q] for x, h in section]
        m.add("roof", [[end[k + 1], end[0], end[k]][::-1] for k in range(1, len(end) - 1)])
    m.band("stone", [(2.25, a), (2.25, 124.1)], [(0, 0), (0, 24.0)])
    m.pitched("roof", (-4.2, 128.45), (46.6, 128.45), 4.3, 24.0, 27.6)
    m.band("stone", [(2.25, 124.15), (46.6, 124.15)], [(0, 0), (0, 24.0)])
    if not far:
        wall_windows(m, (2.25, a), (2.25, 124.1), 24.0)
        wall_windows(m, (2.25, 124.15), (32.3, 124.15), 24.0)
        for x in (-7.2, -3.9):
            m.crest("iron", (x, 90), (x, 128), 28.3)
        m.crest("iron", (-3, 128.45), (46.4, 128.45), 27.6)
        for u in np.arange(91, 138, 2.4):
            m.spike("iron", YARD + 1.4, u, 25.2, .2, .9)
        for v in np.arange(3, 46, 2.85):
            m.spike("iron", v, BRIDGE - 1.4, 24.9, .2, .9)
        for y in np.arange(47, 79, 4.0):
            m.block("glass", (-1.0, 1.7, y, y + 2.2), 30.9, 31.6, "roof")


def north_vent(m, far=False):
    """The ventilator over the House of Commons: a square stone tower with a slim iron top."""
    x, y = .55, 85.3
    m.block("stone", (x - 2.3, x + 2.3, y - 2.3, y + 2.3), 28, 41.0)
    if far:
        m.turned("roof", x, y, [(2.3, 41), (2.1, 46.6), (1.2, 48.4), (.9, 50.4), (0, 53.4)], 4)
    else:
        c = [(x - 2.3, y - 2.3), (x + 2.3, y - 2.3), (x + 2.3, y + 2.3), (x - 2.3, y + 2.3)]
        for h, out in ((34.0, .16), (39.7, .22)):
            m.course("ashlar", c, h, out, closed=True)
        for i in range(4):
            f = Flat(m, c[i], c[(i + 1) % 4], 30, 41)
            for q in (-.8, .8):
                f.panel(f.length / 2 + q, .8, 34.7, 39.0, "glass")
                f.rib("ashlar", f.length / 2 + q * 2.1, .16, 32.4, 40.6, .12)
            f.rib("ashlar", f.length / 2, .16, 34.4, 39.4, .12)
            f.parapet(41.0, 41.9, 2, .3, .25)
            pinnacle(m, *c[i], 38.5, 44.0, .42, 6)
            g = Flat(m, (x + (c[i][0] - x) * .7, y + (c[i][1] - y) * .7), (x + (c[(i + 1) % 4][0] - x) * .7, y + (c[(i + 1) % 4][1] - y) * .7), 41, 46.4, "roof")
            for q in (-.75, .75):
                g.panel(g.length / 2 + q, 1.1, 42.0, 45.8, "recess")
            g.close()
            h = Flat(m, (x + (c[i][0] - x) * .42, y + (c[i][1] - y) * .42), (x + (c[(i + 1) % 4][0] - x) * .42, y + (c[(i + 1) % 4][1] - y) * .42), 47, 50.2, "roof")
            h.panel(h.length / 2, 1.0, 47.6, 49.8, "glass")
            h.close()
            m.post("roof", x + (c[i][0] - x) * .72, y + (c[i][1] - y) * .72, 41, 46.6, .3, tip=1.5)
        m.frustum("roof", (x - 1.7, x + 1.7, y - 1.7, y + 1.7), (x - .95, x + .95, y - .95, y + .95), 46.3, 47.7)
        m.turned("roof", x, y, [(1.6, 50.1), (1.0, 50.6), (.3, 52.0), (.4, 52.1), (0, 53.4)], 4)


def river_vent(m, far=False):
    """The grey iron ventilator in front of the Central Tower, in two louvred boxes with a pointed cap."""
    x, y = 35.0, -.1
    m.block("stone", (x - 2.4, x + 2.4, y - 2.5, y + 2.5), 28, 33.0)
    box = lambda r: (x - r, x + r, y - r, y + r)
    m.block("roof", box(2.35), 33, 40.8)
    m.frustum("roof", box(2.5), box(1.7), 40.8, 42.0)
    m.block("roof", box(1.6), 42.0, 46.2)
    m.frustum("roof", box(1.8), box(.1), 46.2, 51.4)
    for r, h0, h1 in ((2.35, 35.6, 40.0), (1.6, 42.5, 45.7)):
        c = [(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)]
        for i in range(4):
            f = Flat(m, c[i], c[(i + 1) % 4], 30, 31)
            for q in (-.47, .47):
                f.flat("recess" if not far else "iron", s.box(r + (q - .36) * r, h0, r + (q + .36) * r, h1), .05)
            if not far:
                for h in np.arange(h0 + .5, h1, .9):
                    f.box("roof", .1 * r, 1.9 * r, h, h + .3, 0, .12, (3, 4, 5))
                f.rib("roof", r, .25, h0 - .6, h1 + .4, .2)
                m.post("roof", *c[i], h0 - 2, h1 + .9, .36, tip=1.1)
    m.turned("gold" if not far else "roof", x, y, [(.2, 51.2), (0, 52.2)], 4)


def lobby_tower(m, far=False):
    """The small square stone tower over the Members' Lobby."""
    x, y = -8.6, 35.6
    m.block("stone", (x - 2.0, x + 2.0, y - 2.45, y + 2.45), 25, 38.9, "roof")
    c = [(x - 2.0, y - 2.45), (x + 2.0, y - 2.45), (x + 2.0, y + 2.45), (x - 2.0, y + 2.45)]
    for i in range(4):
        f = Flat(m, c[i], c[(i + 1) % 4], 30, 31)
        for q in (-.85, .85):
            f.panel(f.length / 2 + q, .95, 33.0, 37.0, "glass")
        if far:
            m.turned("stone", *c[i], [(.4, 37), (.35, 39.6), (0, 41.6)], 4)
        else:
            pinnacle(m, *c[i], 36.6, 41.2, .36, 5, False)
    if not far:
        m.course("ashlar", c, 32.6, closed=True)
        m.course("ashlar", c, 38.2, .25, .5, True)


def arcade(m, far=False):
    """The low arcade along the yard, open between its piers."""
    edges = [140.8, *PIERS, 88.0]
    m.block("ashlar", (-19.35, YARD, 88.0, 139.3), 8.0, 9.05, "roof")
    m.add("stone", [[[-19.35, 8, -88.0], [YARD, 8, -139.3], [YARD, 8, -88.0]], [[-19.35, 8, -88.0], [-19.35, 8, -139.3], [YARD, 8, -139.3]]])
    for k, u in enumerate(edges[1:]):
        m.block("stone", (-19.95, -18.4, u - .72, u + .72), 1.5, 9.0)
        m.block("stone", (-13.2, YARD, u - .5, u + .5), 1.5, 8.0)
        if far:
            continue
        m.course("ashlar", [(-19.95, u + .72), (-19.95, u - .72)], 5.2)
        pinnacle(m, -19.4, u, 9.0, 11.9, .4, 4, False)
        w = edges[k] - u
        if w > 3:
            f = Flat(m, (-19.3, edges[k] - .72), (-19.3, u + .72), 8, 9)
            r = f.length / 2
            f.relief("stone", s.box(0, 5.2, f.length, 8.05).difference(pointed(r, r - .12, 2, 7.8, .85)), -.5, 0, "all")
            f.parapet(9.05, 10.1, 4, .45, .3)
    # It runs on beside the clock tower, whose own plinth closes the back.
    m.block("ashlar", (-20.2, -13.5, 139.3, 148.5), 8.0, 9.05, "roof")
    m.add("stone", [[[-20.2, 8, -139.3], [-13.5, 8, -148.5], [-13.5, 8, -139.3]], [[-20.2, 8, -139.3], [-20.2, 8, -148.5], [-13.5, 8, -148.5]]])
    for u in (140.8, 144.6, 148.0):
        m.block("stone", (-20.6, -19.2, u - .72, u + .72), 1.5, 9.0)
        if not far:
            pinnacle(m, -20.0, u, 9.0, 11.9, .4, 4, False)
    if not far:
        for p, q in ((144.6, 140.8), (148.0, 144.6)):
            f = Flat(m, (-20.1, p - .72), (-20.1, q + .72), 8, 9)
            r = f.length / 2
            f.relief("stone", s.box(0, 5.2, f.length, 8.05).difference(pointed(r, r - .1, 2, 7.8, .85)), -.5, 0, "all")
            f.parapet(9.05, 10.1, 3, .45, .3)
    m.band("ashlar", [(-19.4, 139.9), (-19.4, 88.0)], [(.0, 8.7), (.3, 8.9), (.3, 9.05), (-.05, 9.15)])


def full():
    m = palette("stone", "ashlar", "recess", "glass", "roof", "iron", "gold")
    front(m, (YARD, CLOCK), (YARD, 89.2), [CLOCK - u for u in PIERS], 0, 22.7, 24.3, 29.9, FLOORS, FLOOR_BANDS, FLOOR_COURSES, half=.55, out=.62, pier=.42,
          ribs=(-1.6, -1.2, 1.2, 1.6))
    for u in PIERS:
        # Statues under canopies on the buttresses.
        for h in (10.2, 15.0, 19.4):
            m.block("ashlar", (YARD - .95, YARD - .55, u - .2, u + .2), h, h + 1.6)
            m.block("ashlar", (YARD - 1.0, YARD - .55, u - .32, u + .32), h + 1.9, h + 2.4)
    pairs = [((-1.28, 1.28), 1.3, h0, h1, 2, tiers) for _, _, h0, h1, _, tiers in STOREYS]
    front(m, (46.4, BRIDGE), (-2.15, BRIDGE - .25), [46.4 - v for v in TURRETS], 0, 22.6, 24.2, 29.85, pairs, [(15.05, 16.45, 4)], COURSES,
          [((-1.2, 1.2), .7, 6.0, 7.8, 1, 1)], half=.6, out=.75, pier=.42, ribs=(-.42, .42))
    front(m, (-2.17, BRIDGE - .2), (-2.17, CLOCK + .2), [3.0], 0, 22.6, 24.2, 29.85, [((0,), 1.3, h0, h1, 2, t) for _, _, h0, h1, _, t in STOREYS], [(15.05, 16.45, 2)], COURSES,
          half=.5, out=.55, n=2)
    turret(m, -2.1, 132.5, 1.05, 0, 27.0, 35.4, courses=(9.0, 14.95, 16.55, 22.6, 24.3))
    # The turret in the corner of the yard, with a dome of stone.
    turret(m, -12.6, 86.4, 2.35, 0, 28.9, 37.4, ((.4, 1.),), courses=(9.35, 13.1, 14.6, 17.95, 18.95, 22.7, 24.3, 27.6), bars=.62)
    for p, q in octagon(-12.6, 86.4, 2.5):
        m.post("stone", p, q, 26.5, 32.6, .34, turn=np.arctan2(q - 86.4, p + 12.6), tip=1.6)
    arcade(m)
    commons_roofs(m)
    blocks(m, PLAIN)
    for a, b, half, eave, ridge in NARROW:
        low_roof(m, a, b, half, eave, ridge)
    # The bays of the division lobbies in both courts.
    for x, y, q in ((-13.6, 61.6, 1), (13.6, 61.5, -1)):
        m.turned("stone", x + q * .6, y, [(2.75, 0), (2.75, 17.6), (0, 18.2)])
    north_vent(m)
    river_vent(m)
    lobby_tower(m)
    return m


def far():
    m = palette("stone", "ashlar", "glass", "roof", "iron")
    edges = [CLOCK, *PIERS, 89.2]
    bays = [CLOCK - (p + q) / 2 for p, q in zip(edges, edges[1:])]
    plain_front(m, (YARD - .25, CLOCK), (YARD - .25, 89.2), 22.7, 24.3, 0, [(bays, 1.9, h0, h1) for _, _, h0, h1, _, _ in FLOORS], [CLOCK - u for u in PIERS], 29.9)
    edges = [46.4, *TURRETS, -2.15]
    bays = [46.4 - (p + q) / 2 for p, q in zip(edges, edges[1:])]
    plain_front(m, (46.4, BRIDGE + .25), (-2.4, BRIDGE), 22.6, 24.2, 0, [([b + q * 1.28 for b in bays for q in (-1, 1)], 1.2, h0, h1) for _, _, h0, h1, _, _ in STOREYS],
                [46.4 - v for v in TURRETS], 29.9)
    m.band("stone", [(-2.0, BRIDGE), (-2.0, CLOCK + .2)], [(0, 0), (0, 24.2)])
    m.turned("stone", -2.1, 132.5, [(1.1, 0), (1.05, 31), (.7, 32.4), (0, 36.0)], 5)
    m.turned("stone", -12.6, 86.4, [(2.5, 0), (2.45, 32.6), (1.6, 34.0), (.5, 35.6), (0, 38)], 8)
    arcade(m, True)
    commons_roofs(m, True)
    blocks(m, PLAIN, True)
    for a, b, half, eave, ridge in NARROW:
        low_roof(m, a, b, half, eave, ridge, far=True)
    north_vent(m, True)
    river_vent(m, True)
    lobby_tower(m, True)
    return m
