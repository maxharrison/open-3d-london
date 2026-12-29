"""The inside of Waterloo station: the ticket gates and the boards above them, the balcony with its moving stairs, the
shops, the clock, the hall below the glass roof and the ways down to the Underground.

It uses the frame, the levels and the plan of waterloo.py: e and n are metres east and north of the origin, z is the
height above the sea. OSM gives the gates, the balcony, the stairs, the shops and the kiosks. The photos give the rest."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model
from waterloo import (BRIDGE, CROSSING, DOOR, DOWN, DOWN_STAIRS, FLOOR, HALL, HALL_POSTS, INNER, LEVEL, STAIRS, STREET_DOOR, SUBWAY,
                      TUBE_END, TUBE_GATES, UP, VOID, WAYS, WELL, at, bar, cover, h, lane, post, quad, resample, ribbon, side, strip, tube, wall, zbox)

WHITE, TILE, GLASS, DARK, STEEL, BLUE, AMBER, RED = "white", "tile", "clear", "dark", "steel", "blue", "amber", "red"
MATERIALS = {WHITE: (0xD9D7D0, 0, .5), TILE: (0xB9AE9E, 0, .7), GLASS: (0xC4D6D2, 0, .1), DARK: (0x232427, .1, .6), STEEL: (0x93989A, .4, .45),
             BLUE: (0x26336B, 0, .6), AMBER: (0xE3A33A, 0, .7), RED: (0xA83A30, 0, .6)}

TOP = 17.4                                  # the balcony
LOW = 6.                                    # the lower hall, just above the highest ground there
SOFFIT = 11.1                               # the ceiling of the lower hall
# The gates of the Underground stand at 4 m. The map's ground beside them is 3.1 to 4.7 m high.
TUBE_FLOOR = 4.
# Each has its middle and the way in.
TUBE_DOORS = {"main": ((-9.2, 86.07), (-.452, .892)), "east": ((-37.72, 53.78), (-.452, .892)), "west": ((-43.97, 50.63), (-.452, .892)),
              "south": ((-18.27, 72), (.854, -.52))}

# The line of the ticket gates
GATES = [(10.4, 99.3), (20.5, 94.7), (34.2, 83.5), (47.6, 72.6), (62.8, 59.9), (79.4, 46.6), (93.9, 34.3), (106.5, 24.3), (121.2, 12), (133.8, 1.5),
         (138.6, -3.6)]
# The balcony, with the two decks over the shops in the middle of the hall
BALCONY = 6.3
DECKS = [[(94, 84), (92, 87), (97, 98), (108, 93), (118, 82), (116, 80), (115, 74), (114, 72), (109, 71), (101, 80)],
         [(82, 92), (92, 85), (99, 93), (99, 101), (90, 104), (86, 98)],
         [(149.2, 18), (151.5, 20.6), (151.8, 26), (155.2, 31.2), (162.9, 25.9), (161.2, 21.3), (154.2, 13.4)],     # its end in the south
         [(115.7, 67.8), (118.1, 69.8), (119.5, 73), (121, 76), (117, 79), (113.8, 72.4)]]                # a landing
ISLAND = [(94.6, 84.2), (101.3, 80.4), (109.1, 71.8), (113.6, 72.6), (114.5, 74.2), (115.4, 79.7), (103, 89.6), (96, 90.6), (92.8, 87)]
CLOCK = 84.6, 86.6, 20.4
# The moving stairs to the balcony: where they leave the floor, and where they arrive
MOVING = [((140.9, 28.1), (150.4, 19.3)), ((64.9, 107.2), (75.4, 103.3)), ((124.2, 59.9), (116.9, 68.8))]
KIOSKS = [([(73, 59), (75.5, 62), (82, 57.3), (79.7, 54.3)], RED), ([(87.8, 48.1), (93.8, 43.6), (97.3, 48.6), (92.9, 54)], BLUE),
          ([(100.6, 62.4), (96.4, 57.8), (93.6, 60.4), (97.8, 65)], RED), ([(103.3, 35.5), (105.7, 37.7), (110, 33.2), (107.6, 30.8)], RED)]
MACHINES = [((58, 95), (66.5, 88.7)), ((120.5, 34), (127, 28.2))]
BOOTS = [(43.73, 43.85), (51.84, 37.57), (67.13, 57.24), (59.02, 63.5)]


def frame(p, q):
    """A straight way from p to q: its start, its direction, its right hand and its length."""
    p, q = np.array(p, float), np.array(q, float)
    long = np.hypot(*(q - p))
    d = (q - p) / long
    return p, d, np.array([d[1], -d[0]]), long


def panel(m, name, a, b, z0, z1, right=True, off=0, both=False):
    """An upright sheet from a to b that looks to the right, moved forward by off."""
    look = side(a, b, right)
    a, b = (np.add(p, look[[0, 2]] * [off, -off]) for p in (a, b))
    wall(m, name, [a, b], z0, z1, right, both)


def rail(m, points, z, detail, high=1.15, glass=GLASS):
    """A glass rail with a steel bar on top. It stops people from both sides."""
    points = [p for k, p in enumerate(points) if k == 0 or np.hypot(*np.subtract(p, points[k - 1])) > .05]
    if len(points) < 2:
        return
    wall(m, glass, points, z, z + high, True, True)
    if not detail:
        return
    for a, b in zip(points, points[1:]):
        bar(m, STEEL, at(*a, z + high), at(*b, z + high), .09, 4)
        for x in np.arange(0, 1, 1 / max(1, round(np.hypot(*np.subtract(b, a)) / 2.4))):
            p = np.array(a) + np.subtract(b, a) * x
            bar(m, STEEL, at(*p, z), at(*p, z + high), .06, 4)


def deck(m, shape, top, thick, detail, name=WHITE, under=WHITE):
    """An upper floor with a pale edge."""
    cover(m, name, shape, top)
    cover(m, under, shape, top - thick, False)
    for part in s.get_parts(shape):
        ring = list(s.geometry.polygon.orient(part).exterior.coords)
        wall(m, WHITE, ring, top - thick, top)
        if detail:
            wall(m, STEEL, [tuple(p) for p in ring], top - .12, top - .02)


def flight(m, foot, head, half, z0, z1, detail, moving=True, lanes=2, rails=True):
    """Stairs from the foot to the head. A smooth ramp stands for them in the simple file."""
    p, d, r, long = frame(foot, head)
    spot = lambda x, y, z: at(*(p + d * x + r * y), z)
    if not detail:
        quad(m, DARK if moving else TILE, spot(0, -half, z0), spot(0, half, z0), spot(long, half, z1), spot(long, -half, z1), UP)
    else:
        count = max(2, round((z1 - z0) / .19))
        rise, tread = (z1 - z0) / count, long / count
        width = 2 * half / lanes
        for lane_ in range(lanes) if moving else (0,):
            a, b = (-half + width * lane_ + .22, -half + width * (lane_ + 1) - .22) if moving else (-half, half)
            for k in range(count):
                x, z = k * tread, z0 + k * rise
                quad(m, DARK if moving else TILE, spot(x, a, z + rise), spot(x, b, z + rise), spot(x + tread, b, z + rise), spot(x + tread, a, z + rise), UP)
                quad(m, STEEL if moving else WHITE, spot(x, a, z), spot(x, b, z), spot(x, b, z + rise), spot(x, a, z + rise), at(*-d, LEVEL))
        # The steel sides with glass above them and a black handrail. They run on level at both ends.
        line = [(-.9, z0), (0, z0), (long, z1), (long + .9, z1)]
        for lane_ in range(lanes + 1) if moving else ():
            y = -half + width * lane_
            for (x0, w0), (x1, w1) in zip(line, line[1:]):
                for hand in (-1, 1):
                    w = at(*(r * hand), LEVEL)
                    o = .2 * hand
                    quad(m, STEEL, spot(x0, y + o, w0), spot(x1, y + o, w1), spot(x1, y + o, w1 + .35), spot(x0, y + o, w0 + .35), w)
                    if hand > 0:
                        for look in (w, -w):
                            quad(m, GLASS, spot(x0, y, w0 + .35), spot(x1, y, w1 + .35), spot(x1, y, w1 + 1), spot(x0, y, w0 + 1), look)
                quad(m, STEEL, spot(x0, y - .2, w0 + .35), spot(x0, y + .2, w0 + .35), spot(x1, y + .2, w1 + .35), spot(x1, y - .2, w1 + .35), UP)
                bar(m, DARK, spot(x0, y, w0 + 1.02), spot(x1, y, w1 + 1.02), .13, 4)
            for x, z, way in ((-.9, z0, -d), (long + .9, z1, d)):
                quad(m, STEEL, spot(x, y - .2, z), spot(x, y + .2, z), spot(x, y + .2, z + .35), spot(x, y - .2, z + .35), at(*way, LEVEL))
                bar(m, DARK, spot(x, y, z + .3), spot(x, y, z + 1.05), .13, 4)
    # Below and beside it
    if rails:
        for y, hand in ((-half, -1), (half, 1)):
            w = at(*(r * hand), LEVEL)
            for look in (w, -w) if not detail else (w,):
                quad(m, STEEL if moving else WHITE, spot(0, y, z0 - .05), spot(long, y, z1 - .7), spot(long, y, z1 + (0 if detail else 1)), spot(0, y, z0 + (.3 if detail else 1)), look)
            if detail and not moving:
                for look in (w, -w):
                    quad(m, GLASS, spot(0, y, z0), spot(long, y, z1), spot(long, y, z1 + 1.05), spot(0, y, z0 + 1.05), look)
                bar(m, STEEL, spot(0, y, z0 + 1.05), spot(long, y, z1 + 1.05), .09, 4)
        quad(m, WHITE, spot(0, -half, z0 - .05), spot(0, half, z0 - .05), spot(long, half, z1 - .7), spot(long, -half, z1 - .7), DOWN)


def shops(m, line, z0, z1, sign, detail, right=True, unit=6.4, deep=1.7, colours=(DARK, BLUE, DARK, RED, STEEL), start=0):
    """Shop fronts along a line: a band without a name above glass, and shelves behind it. z1 is the ceiling."""
    line = s.LineString(line)
    ring = list(line.coords)
    if not detail:
        wall(m, DARK, ring, z0, z1, right)
        return
    number = start
    for a, b in zip(ring, ring[1:]):
        look = side(a, b, right)
        f = Front(m, a, b, np.subtract(a, look[[0, 2]] * [9, -9]))
        long = f.length
        if long < 1.2:
            wall(m, WHITE, [a, b], z0, z1, right)
            continue
        count = max(1, round(long / unit))
        w = long / count
        for k in range(count):
            x0, x1 = k * w, (k + 1) * w
            colour = colours[number % len(colours)]
            number += 1
            f.box(WHITE, x0, x0 + .35, h(z0), h(z1), -.15, .12, (0, 1, 4))
            f.box(WHITE, x1 - .15, x1, h(z0), h(z1), -.15, .12, (0, 1, 4))
            f.box(colour, x0 + .35, x1 - .15, h(z0 + sign), h(z0 + sign + .75), -.3, .2)
            f.box(AMBER, x0 + .5, x1 - .3, h(z0 + sign - .12), h(z0 + sign - .02), -.25, 0)
            if z1 > z0 + sign + .8:
                f.relief(WHITE, s.box(x0 + .35, h(z0 + sign + .75), x1 - .15, h(z1)), 0, 0, "none")
            # Glass with an open looking door in the middle of every second one.
            f.relief(GLASS, s.box(x0 + .35, h(z0), x1 - .15, h(z0 + sign)), 0, 0, "none")
            for q in np.linspace(x0 + .35, x1 - .15, 5)[1:-1]:
                f.box(STEEL, q - .04, q + .04, h(z0), h(z0 + sign), 0, .06, (0, 1, 4))
            f.box(STEEL, x0 + .35, x1 - .15, h(z0), h(z0 + .22), 0, .05, (0, 4))
            # Inside: a warm wall, shelves and a counter.
            f.relief(AMBER if number % 3 else WHITE, s.box(x0, h(z0), x1, h(z0 + sign)), -deep, -deep, "none")
            f.relief(TILE, s.box(x0, h(z0), x1, h(z0 + .9)), -deep + .5, -deep + .5, "none")
            for z in (1.3, 1.9, 2.5):
                f.box((TILE, RED, BLUE, WHITE)[(number + int(z)) % 4], x0 + .5, x1 - .4, h(z0 + z), h(z0 + z + .3), -deep, -deep + .4, (0, 4))
            f.box(DARK, x0 + w * .3, x0 + w * .7, h(z0), h(z0 + 1.05), -deep + .7, -.45, (0,))


def kiosk(m, ring, colour, detail, high=3.4, z=FLOOR):
    """A small shop that stands free: a counter, glass and a coloured band below a flat roof."""
    ring = list(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)
    shape = s.Polygon(ring)
    if not detail:
        m.prism(DARK, ring[:-1], h(z - .1), h(z + high))
        return
    m.prism(colour, list(shape.buffer(.25, join_style="mitre").exterior.coords)[:-1], h(z + high - .75), h(z + high), WHITE)
    cover(m, WHITE, shape.buffer(.25, join_style="mitre"), z + high - .75, False)
    core = shape.buffer(-1.1, join_style="mitre")
    if not core.is_empty and core.geom_type == "Polygon":
        m.prism(TILE, list(core.exterior.coords)[:-1], h(z), h(z + high - .75))
    for a, b in zip(ring, ring[1:]):
        f = Front(m, a, b, shape.centroid.coords[0])
        long = f.length
        f.box(STEEL, 0, long, h(z), h(z + 1.05), -.3, 0, (4,))
        f.box(WHITE, -.05, long + .05, h(z + 1.05), h(z + 1.12), -.35, .1)
        f.relief(GLASS, s.box(0, h(z + 1.12), long, h(z + high - .75)), -.05, -.05, "none")
        for q in np.linspace(0, long, max(2, round(long / 1.6)) + 1):
            f.box(DARK, max(0, q - .04), min(long, q + .04), h(z + 1.1), h(z + high - .75), -.08, 0, (0, 1, 4))
        for q in np.arange(.8, long - .7, 1.5):
            f.box((RED, AMBER, WHITE)[int(q * 2) % 3], q - .4, q + .4, h(z + 1.12), h(z + 1.5), -.6, -.2, (0,))
        f.box(AMBER, .1, long - .1, h(z + high - .95), h(z + high - .8), -.3, -.12, (0, 4))


def rows(f, s0, s1, z0, z1, d, lines=9):
    """Faint amber lines on a dark board. They only look like text."""
    draw = np.random.default_rng(int(s0 * 7 + z0))
    step = (z1 - z0) / (lines + 1)
    for k in range(lines):
        z = z1 - step * (k + 1)
        long = (s1 - s0) * draw.uniform(.45, .85)
        f.relief(AMBER, s.box(s0 + .12, h(z), s0 + .12 + long, h(z + step * .34)), d, d, "none")
        f.relief(AMBER, s.box(s1 - .12 - (s1 - s0) * .12, h(z), s1 - .12, h(z + step * .34)), d, d, "none")


def part_long(ends):
    return max(ends) - min(ends)


def gate_line(m, a, b, behind, detail, posts=False):
    """Ticket gates from a to b. The narrow ones are shut, and some wide ones stand open."""
    p, d, _, long = frame(a, b)
    f = Front(m, a, b, behind)
    # Each bank: narrow gates, one wide gate that is open, narrow gates.
    count = max(1, round(long / 9.5))
    bank = long / count
    for k in range(count):
        x0 = k * bank
        middle = x0 + bank / 2
        sides = (x0, middle - .75), (middle + .75, x0 + bank)
        # The large shop stands in the line. There are only narrow gates beside it.
        line = s.LineString([p + d * x0, p + d * (x0 + bank)])
        beside = line.difference(s.Polygon(BOOTS).buffer(.3))
        shut = beside.length < bank - .1
        if shut:
            ends = [[s.Point(p).distance(s.Point(c)) for c in part.coords] for part in s.get_parts(beside)]
            sides = tuple((min(c), max(c)) for c in ends if part_long(c) > .8)
        if posts and detail and not s.Polygon(BOOTS).buffer(1.5).contains(s.Point(f.at(x0, 0, -1.6)[[0, 2]] * [1, -1])):
            e, _, n = f.at(x0, 0, -1.6)
            post(m, WHITE, e, -n, FLOOR, FLOOR + 3.35, .3, 8)
        if not detail:
            for u, v in sides:
                f.box(STEEL, u, v, h(FLOOR - .05), h(FLOOR + 1.05), -1.1, .4, (0,))
            continue
        for number, (u, v) in enumerate(sides):
            n = max(1, round((v - u) / .92))
            w = (v - u) / n
            for i in range(n + 1):
                x = u + i * w
                q0, q1 = (x, x + .28) if i == 0 else (x - .28, x) if i == n else (x - .14, x + .14)
                f.box(STEEL, q0, q1, h(FLOOR), h(FLOOR + 1.02), -1.1, .4, (0, 1))
                f.box(DARK, q0 - .01, q1 + .01, h(FLOOR + 1.02), h(FLOOR + 1.08), -1.12, .42, (0, 4))
                f.box(AMBER if (i + k) % 3 else RED, q0 + .06, q1 - .06, h(FLOOR + .74), h(FLOOR + .88), .4, .43, (0, 1, 4))
                if i < n:
                    y0, y1 = q1, x + w - (.28 if i + 1 == n else .14)
                    c = (y0 + y1) / 2
                    for g0, g1 in ((y0, c - .02), (c + .02, y1)):
                        f.box(GLASS, g0, g1, h(FLOOR + .2), h(FLOOR + 1.25), -.4, -.36, (0, 1, 3, 5))
        # The open paddles of the wide gate.
        for x in (middle - .75, middle + .75) if not shut else ():
            f.box(GLASS, x - .03, x + .03, h(FLOOR + .2), h(FLOOR + 1.3), -1.1, -.4)


def gates(m, detail):
    """The gates of the old station, and the black band over them."""
    line = s.LineString(GATES)
    for a, b in zip(GATES, GATES[1:]):
        gate_line(m, a, b, np.subtract(a, [30, 38]), detail, True)
    # Its height and its depth
    low, high = FLOOR + 3.35, FLOOR + 7.6
    front, back = line.offset_curve(1.3), line.offset_curve(-1.1)
    front, back = (list(x.coords) for x in (front, back))
    wall(m, DARK, front, low, high, False)
    wall(m, DARK, back, low, high, True)
    ring = s.Polygon([*front, *back[::-1]])
    if detail:
        # White sheets close the wall up to the roof.
        for a, b in zip(GATES, GATES[1:]):
            wall(m, WHITE, [a, b], high, 22.5, True, True)
            for x in np.arange(0, 1, 2.4 / np.hypot(*np.subtract(b, a))):
                p = np.add(a, np.subtract(b, a) * x)
                bar(m, STEEL, at(*p, high), at(*p, 22.5), .14, 4)
            bar(m, STEEL, at(*a, 22.5), at(*b, 22.5), .2, 4)
    cover(m, STEEL, ring, high)
    cover(m, WHITE, ring, low, False)
    for i in (0, -1):
        wall(m, DARK, [front[i], back[i]], low, high, i == 0)
    # The way beside the moving stairs down is closed by a screen, and a few gates stand in it.
    q = lane(*WELL, 2.7)
    corner = HALL[3]
    west = np.array(q[3]) if np.array(q[3])[0] < np.array(q[0])[0] else np.array(q[0])
    p, d, _, long = frame(corner, west)
    a, b = p + d * (long / 2 - 3), p + d * (long / 2 + 3)
    gate_line(m, a, b, (0, 80), detail)
    for u, v in ((p, a), (b, west)):
        rail(m, [tuple(u), tuple(v)], FLOOR, detail, 2.2)
    if not detail:
        return
    number = 0
    for a, b in zip(front, front[1:]):
        look = side(a, b, False)
        f = Front(m, a, b, np.subtract(a, look[[0, 2]] * [9, -9]))
        long = f.length
        if long < 3:
            continue
        # A white strip with blue signs, then the boards: departures in amber, and pictures of light.
        f.relief(WHITE, s.box(0, h(low), long, h(low + .75)), .03, .03, "none")
        for x in np.arange(2, long - 1.5, 4.6):
            f.box(BLUE, x - .75, x + .75, h(low - .35), h(low + .6), .05, .2)
            f.relief(WHITE, s.box(x - .25, h(low - .2), x + .25, h(low + .42)), .21, .21, "none")
        count = max(1, round(long / 8.5))
        for k in range(count):
            x0, x1 = long * k / count + .4, long * (k + 1) / count - .4
            number += 1
            if number % 3:
                n = max(2, round((x1 - x0) / 1.5))
                for i in range(n):
                    u, v = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
                    f.box(DARK, u + .04, v - .04, h(low + 1.1), h(high - .35), 0, .1, (4,))
                    rows(f, u + .06, v - .06, low + 1.2, high - .45, .12, 9)
            else:
                f.box(STEEL, x0 + .8, x1 - .8, h(low + 1.15), h(high - .4), 0, .15, (4,))
                f.relief(BLUE if number % 2 else RED, s.box(x0 + 1, h(low + 1.3), x1 - 1, h(high - .55)), .17, .17, "none")
                f.relief(WHITE, s.box(x0 + 1.6, h(low + 1.9), (x0 + x1) / 2, h(high - 1.4)), .18, .18, "none")
    # Yellow lines on the floor in front of the gates
    for a, b in zip(GATES, GATES[1:]):
        look = side(a, b, False)[[0, 2]] * [1, -1]
        a, b = np.array(a), np.array(b)
        d = (b - a) / np.hypot(*(b - a))
        for near, wide in ((.75, .1), (2.3, .1)):
            quad(m, AMBER, *(at(*x, FLOOR + .02) for x in (a + look * near, b + look * near, b + look * (near + wide), a + look * (near + wide))), UP)
        for x in np.arange(0, np.hypot(*(b - a)) - 1.4, .62):
            p = a + d * x
            quad(m, AMBER, *(at(*q, FLOOR + .02) for q in (p + look * .85, p + d * .16 + look * .85, p + d * 1.4 + look * 2.3, p + d * 1.24 + look * 2.3)), UP)


def balcony_plan():
    """The outline of the balcony. It follows the front of the hall."""
    inner = [p for p in resample(INNER, np.linspace(0, 1, 90)) if p[0] > 5]
    line = s.LineString([*inner, INNER[-1]])
    band = line.buffer(BALCONY, single_sided=True, cap_style="flat")
    other = line.buffer(-BALCONY, single_sided=True, cap_style="flat")
    band = band if band.contains(s.Point(60, 118)) or band.distance(s.Point(60, 117)) < .5 else other
    decks = [s.Polygon(ring) for ring in DECKS]
    return line, s.union_all([band, *decks]).simplify(.12)


def balcony(m, detail):
    line, plan = balcony_plan()
    heads = []
    for foot, head in MOVING:
        # A landing joins the head of the stairs to the balcony.
        p, d, r, _ = frame(foot, head)
        near = np.array(line.interpolate(line.project(s.Point(head))).coords[0])
        out = (near - head) / np.hypot(*(near - head))
        q = np.array(head)
        heads.append(s.Polygon([q - r * 1.55, q + r * 1.55, q + r * 1.55 + d * 3, q + d * 3 + out * 7, q + out * 7, q - r * 1.55 + (out * 3 if np.dot(out, -r) > 0 else 0)]).convex_hull)
    stair = [(26.8, 118.8), (16.6, 121.95)]
    p, d, r, _ = frame(*stair)
    top_ = np.array(stair[1])
    heads.append(s.Polygon([top_ - r * 1.5, top_ + r * 1.5, top_ + r * 1.5 + d * 3, top_ - r * 1.5 + d * 3, top_ + d * 3 + [2, 6], top_ + [2, 6]]).convex_hull)
    plan = s.union_all([plan, *heads]).buffer(.05).buffer(-.05).simplify(.12)
    keep_out = s.union_all([s.Polygon(lane(foot, head, 1.6, 0, -.05)) for foot, head in [*MOVING]] + [s.Polygon(lane(*stair, 1.55, 0, -.05))])
    plan = plan.difference(keep_out)
    plan = max(s.get_parts(plan), key=lambda x: x.area)
    if not detail:
        plan = plan.simplify(.35)
    deck(m, plan, TOP, .75, detail)
    # The rail runs along the edge, but not along the wall and not where the stairs arrive.
    edge = s.LineString(plan.exterior.coords)
    arrive = s.union_all([s.Point(head).buffer(1.5) for _, head in MOVING] + [s.Point(stair[1]).buffer(1.5)])
    open_ = edge.difference(line.buffer(.4)).difference(arrive)
    for part in s.get_parts(s.line_merge(open_)):
        if part.length > .3:
            rail(m, list(part.simplify(.05).coords), TOP, detail)
    for foot, head in MOVING:
        flight(m, foot, head, 1.5, FLOOR, TOP, detail)
    flight(m, *stair, 1.5, FLOOR, TOP, detail, False)
    # The shops below, with gaps where the ways to the street begin, and those above.
    ground = line.offset_curve(-2.4) if line.offset_curve(-2.4).distance(s.Point(60, 110)) < line.offset_curve(2.4).distance(s.Point(60, 110)) else line.offset_curve(2.4)
    lanes = [s.Polygon(strip_) for strip_, *_ in WAYS]
    ground = ground.simplify(.15).difference(s.union_all([lanes[0].buffer(.3), lanes[2].buffer(.3)]))
    for number, part in enumerate(s.get_parts(ground)):
        points = list(part.simplify(.6 if not detail else .15).coords)
        points = points if points[0][0] < points[-1][0] else points[::-1]
        shops(m, points, FLOOR, TOP - .75, 3, detail, True, start=number * 2)
        for p in (points[0], points[-1]):
            q = line.interpolate(line.project(s.Point(p))).coords[0]
            wall(m, WHITE, [p, q], FLOOR, TOP - .75, True, True)
    if detail:
        above = line.simplify(.15).difference(lanes[1].buffer(.3))
        for number, part in enumerate(s.get_parts(above)):
            points = list(part.coords)
            for a, b in zip(points, points[1:]):
                f = Front(m, a, b, np.add(a, side(a, b, False)[[0, 2]] * [9, -9]))
                count = max(1, round(f.length / 5.4))
                for k in range(count):
                    x0, x1 = f.length * k / count + .5, f.length * (k + 1) / count - .5
                    if x1 - x0 < 1:
                        continue
                    f.relief(DARK, s.box(x0 - .12, h(TOP), x1 + .12, h(TOP + 2.45)), .05, .05, "none")
                    f.relief(GLASS, s.box(x0, h(TOP + .1), x1, h(TOP + 1.95)), .09, .09, "none")
                    f.box((BLUE, DARK, RED, STEEL)[(k + number) % 4], x0, x1, h(TOP + 1.95), h(TOP + 2.4), .05, .2, (4,))
                    f.box(DARK, (x0 + x1) / 2 - .05, (x0 + x1) / 2 + .05, h(TOP), h(TOP + 1.95), .09, .14, (0, 1, 4))
    # The shops in the middle, below the two decks
    ring = list(s.geometry.polygon.orient(s.Polygon(ISLAND)).exterior.coords)
    shops(m, ring, FLOOR, TOP - .75, 3, detail, True, deep=1.2, unit=5.2, start=1)
    if not detail:
        return
    # Slim columns under the edge, plain banners on every second one, tables on the decks.
    outer = edge.difference(line.buffer(BALCONY - 1.5))
    number = 0
    for part in s.get_parts(s.line_merge(outer)):
        inside = part.parallel_offset(.7, "left") if part.length > 3 else None
        for x in np.arange(3, part.length - 2, 8.2) if inside is not None else ():
            p = part.interpolate(x)
            q = plan.buffer(-.8).exterior.interpolate(plan.buffer(-.8).exterior.project(p))
            if keep_out.buffer(1).union(s.Polygon(lane(*STAIRS, 5.9, 2, 0))).contains(q):
                continue
            post(m, WHITE, q.x, q.y, FLOOR, TOP - .7, .17, 8)
            number += 1
            if number % 3 == 0:
                for name, z0, z1 in (((AMBER, RED)[number % 2], 1.4, 2), (DARK, 2, 4.8)):
                    m.prism(name, lane((p.x - .35, p.y - .35), (p.x + .35, p.y + .35), .06), h(TOP + z0), h(TOP + z1))
                post(m, STEEL, p.x, p.y, TOP, TOP + 4.9, .05, 4)
    for e, n in ((88, 91.5), (91, 89), (90, 96), (94, 95), (105, 80), (109, 76), (111, 79), (106, 85), (101, 85)):
        post(m, STEEL, e, n, TOP, TOP + .75, .06, 4)
        m.prism(TILE, [(e - .45, n - .45), (e + .45, n - .45), (e + .45, n + .45), (e - .45, n + .45)], h(TOP + .75), h(TOP + .8))
        for dx, dy in ((.8, 0), (-.8, 0)):
            m.prism(DARK, [(e + dx - .2, n + dy - .2), (e + dx + .2, n + dy - .2), (e + dx + .2, n + dy + .2), (e + dx - .2, n + dy + .2)], h(TOP), h(TOP + .47))


def clock(m):
    """The clock with four faces in the middle of the hall. It shows ten past ten."""
    e, n, z = CLOCK
    bar(m, DARK, at(e, n, z + 1.1), at(e, n, 25.2), .14, 6)
    for k in range(4):
        d = np.array([np.cos(k * np.pi / 2 + .87), np.sin(k * np.pi / 2 + .87)])
        r = np.array([-d[1], d[0]])
        p = np.array([e, n]) + d * 1.04
        f = Front(m, p - r, p + r, (e, n))
        f.relief(DARK, s.Point(1, h(z)).buffer(1.02, 6), -.3, 0)
        f.relief(WHITE, s.Point(1, h(z)).buffer(.86, 6), .02, .02, "none")
        for i in range(12):
            a = i * np.pi / 6
            c = [(1 + q * np.cos(a), h(z) + q * np.sin(a)) for q in (.66, .8)]
            f.relief(DARK, s.LineString(c).buffer(.03, cap_style="flat"), .04, .04, "none")
        hand = f.flip                       # the face runs the other way when s grows to the left
        for angle, long in ((np.radians(90 - 305), .46), (np.radians(90 - 60), .68)):
            tip = (1 + (-1 if hand else 1) * long * np.cos(angle), h(z) + long * np.sin(angle))
            f.relief(DARK, s.LineString([(1, h(z)), tip]).buffer(.045, cap_style="flat"), .05, .05, "none")
    c, w = np.array([np.cos(.87), np.sin(.87)]) * .72, np.array([e, n])
    m.prism(DARK, lane(w - c, w + c, .72), h(z - .8), h(z + 1.15))


def middle(m, detail):
    """Kiosks, ticket machines and benches on the floor of the old hall."""
    for ring, colour in KIOSKS:
        kiosk(m, ring, colour, detail)
    for a, b in MACHINES:
        # An island of ticket machines under a flat roof.
        ring = lane(a, b, 1.05)
        if not detail:
            m.prism(DARK, ring, h(FLOOR - .1), h(FLOOR + 2.6))
            continue
        m.prism(WHITE, lane(a, b, .75, -.3, -.3), h(FLOOR), h(FLOOR + 2.6))
        m.prism(STEEL, lane(a, b, 1.35, .2, .2), h(FLOOR + 2.6), h(FLOOR + 2.95))
        cover(m, WHITE, s.Polygon(lane(a, b, 1.35, .2, .2)), FLOOR + 2.6, False)
        for hand in (True, False):
            p, q = np.array(a), np.array(b)
            look = side(a, b, hand)[[0, 2]] * [1, -1]
            f = Front(m, p + look * .75, q + look * .75, (p + q) / 2)
            for x in np.arange(.9, f.length - .7, 1.15):
                f.box(BLUE, x - .42, x + .42, h(FLOOR), h(FLOOR + 1.95), 0, .3, (0, 4))
                f.relief(GLASS, s.box(x - .3, h(FLOOR + 1.1), x + .3, h(FLOOR + 1.6)), .31, .31, "none")
                f.relief(AMBER, s.box(x - .25, h(FLOOR + .75), x + .25, h(FLOOR + .9)), .31, .31, "none")
    if not detail:
        m.prism(WHITE, BOOTS, h(FLOOR - .1), h(18.8), STEEL)
        return
    # The large shop behind the gates
    ring = list(s.geometry.polygon.orient(s.Polygon(BOOTS)).exterior.coords)
    m.prism(WHITE, BOOTS, h(FLOOR + 3.9), h(18.8), STEEL)
    shops(m, ring, FLOOR, FLOOR + 3.9, 3, True, True, colours=(BLUE,), deep=1.5)
    cover(m, WHITE, s.Polygon(BOOTS), FLOOR + 3.9, False)
    a, b = BOOTS[2], BOOTS[3]
    f = Front(m, a, b, BOOTS[0])
    f.relief(BLUE, s.box(.8, h(FLOOR + 4.4), f.length - .8, h(18.4)), .05, .05, "none")
    # Benches with their backs to each other, and dark plates in the white floor
    for (e, n), turn in (((54, 84), 40), ((70, 74), 40), ((83, 66), 40), ((99, 50), 40), ((112, 44), 40), ((40, 108), 15), ((-4, 125), 5), ((-22, 131), 0),
                         ((133, 45), 55), ((46, 99), 30)):
        d = np.array([np.cos(np.radians(-turn)), np.sin(np.radians(-turn))])
        p = np.array([e, n], float)
        for off in (-.32, .32):
            r = np.array([d[1], -d[0]]) * off
            m.prism(STEEL, lane(p + r - d * 1.7, p + r + d * 1.7, .24), h(FLOOR + .4), h(FLOOR + .47))
        m.prism(STEEL, lane(p - d * 1.7, p + d * 1.7, .05), h(FLOOR + .1), h(FLOOR + .9))
        for x in (-1.4, 1.4):
            m.prism(DARK, lane(p + d * (x - .05), p + d * (x + .05), .5), h(FLOOR), h(FLOOR + .4))
    hall_ = s.Polygon([*INNER[1:], *GATES[::-1], (-5, 104)]).buffer(-3.4)
    taken = s.union_all([s.Polygon(ISLAND), s.Polygon(lane(*SUBWAY, 2.2)), s.Polygon(lane(*WELL, 2.8)), s.Polygon(lane(*DOWN_STAIRS, 2.3)), *(s.Polygon(ring) for ring, _ in KIOSKS)])
    for turn in (41, 131):
        d = np.array([np.cos(np.radians(-turn)), np.sin(np.radians(-turn))])
        for off in np.arange(-150, 150, 6.5):
            c = np.array([70, 75]) + np.array([d[1], -d[0]]) * off
            for q in s.get_parts(s.LineString([c - d * 150, c + d * 150]).intersection(hall_).difference(taken)):
                if q.length > 3:
                    ribbon(m, STEEL, at(*q.coords[0], FLOOR + .012), at(*q.coords[-1], FLOOR + .012), .035, UP, False)
    draw = np.random.default_rng(3)
    for x in np.linspace(.03, .97, 26):
        p = s.LineString(GATES).offset_curve(9).interpolate(x, normalized=True)
        e, n = p.x + draw.uniform(-3, 3), p.y + draw.uniform(-3, 3)
        w = draw.choice([.5, .8, 1.1])
        cover(m, STEEL if draw.random() < .6 else DARK, s.affinity.rotate(s.box(e - w, n - .5, e + w, n + .5), 41), FLOOR + .015)
    # Lamps on long white rods, and hanging blue signs with their plain white marks.
    lamps = s.LineString([(-20, 130), (30, 112), (62, 92), (95, 64), (122, 38), (150, 12)])
    for off in (-7, 6):
        path = lamps.offset_curve(off)
        for x in np.arange(5, path.length - 3, 11.5):
            p = path.interpolate(x)
            bar(m, WHITE, at(p.x, p.y, 20.6), at(p.x, p.y, 25), .06, 3)
            f = Front(m, (p.x - 1, p.y), (p.x + 1, p.y), (p.x, p.y + 1))
            f.lathe(WHITE, 1, 0, [(.24, h(20.1)), (.22, h(20.35)), (.08, h(20.65))], 8)
            f.lathe(AMBER, 1, 0, [(.01, h(20.02)), (.21, h(20.12))], 8)
    for e, n, turn in ((-6, 121, -20), (34, 109, -25), (60, 88, -40), (104, 58, -45), (128, 40, -50), (-28, 126, -40)):
        d = np.array([np.sin(np.radians(-turn)), np.cos(np.radians(-turn))])
        a, b = np.array([e, n]) - d * 1.8, np.array([e, n]) + d * 1.8
        m.prism(BLUE, lane(a, b, .1), h(FLOOR + 4.3), h(FLOOR + 5.1))
        for hand in (True, False):
            for u, v in ((.12, .3), (.36, .62), (.68, .9)):
                panel(m, WHITE, a + (b - a) * u, a + (b - a) * v, FLOOR + 4.6, FLOOR + 4.8, hand, .12)
        for p in (a, b):
            bar(m, STEEL, at(*p, FLOOR + 5.1), at(*p, 25), .05, 3)


def subway(m, detail):
    """The steel box over the stairs to the passage below the hall. A closed gate stands at their foot."""
    p, d, r, long = frame(*SUBWAY)
    spot_ = lambda x, y, z: at(*(p + d * x + r * y), z)
    low = FLOOR - 3.6
    flight(m, p + d * long, p, 1.8, low, FLOOR, detail, False, rails=False)
    for y, hand in ((-1.8, 1), (1.8, -1)):
        quad(m, WHITE, spot_(0, y, low - .2), spot_(long, y, low - .2), spot_(long, y, FLOOR + 2.7), spot_(0, y, FLOOR + 2.7), at(*(r * hand), LEVEL))
        quad(m, STEEL, spot_(-.4, y - .35 * hand, FLOOR - .05), spot_(long + .3, y - .35 * hand, FLOOR - .05), spot_(long + .3, y - .35 * hand, FLOOR + 3.4),
             spot_(-.4, y - .35 * hand, FLOOR + 3.4), at(*(-r * hand), LEVEL))
        quad(m, STEEL, spot_(-.4, y, FLOOR - .05), spot_(-.4, y - .35 * hand, FLOOR - .05), spot_(-.4, y - .35 * hand, FLOOR + 2.7), spot_(-.4, y, FLOOR + 2.7), at(*-d, LEVEL))
        quad(m, STEEL, spot_(-.4, y, FLOOR - .05), spot_(0, y, FLOOR - .05), spot_(0, y, FLOOR + 2.7), spot_(-.4, y, FLOOR + 2.7), at(*(r * hand), LEVEL))
    quad(m, DARK, spot_(long - .05, -1.8, low - .2), spot_(long - .05, 1.8, low - .2), spot_(long - .05, 1.8, FLOOR + 2.7), spot_(long - .05, -1.8, FLOOR + 2.7), at(*-d, LEVEL))
    quad(m, WHITE, spot_(-.4, -1.8, FLOOR + 2.7), spot_(-.4, 1.8, FLOOR + 2.7), spot_(long, 1.8, FLOOR + 2.7), spot_(long, -1.8, FLOOR + 2.7), DOWN)
    quad(m, STEEL, spot_(-.4, -2.15, FLOOR + 3.4), spot_(-.4, 2.15, FLOOR + 3.4), spot_(long + .3, 2.15, FLOOR + 3.4), spot_(long + .3, -2.15, FLOOR + 3.4), UP)
    quad(m, BLUE, spot_(-.4, -2.15, FLOOR + 2.7), spot_(-.4, 2.15, FLOOR + 2.7), spot_(-.4, 2.15, FLOOR + 3.4), spot_(-.4, -2.15, FLOOR + 3.4), at(*-d, LEVEL))
    if detail:
        for u, v in ((-1.7, -1.5), (-1.3, -.1), (.2, 1.5)):
            quad(m, WHITE, spot_(-.42, u, FLOOR + 2.96), spot_(-.42, v, FLOOR + 2.96), spot_(-.42, v, FLOOR + 3.14), spot_(-.42, u, FLOOR + 3.14), at(*-d, LEVEL))
        for y in np.arange(-1.6, 1.7, .55):
            bar(m, STEEL, spot_(long - .15, y, low), spot_(long - .15, y, low + 2.6), .1, 4)
        for z in (.2, 1.3, 2.5):
            ribbon(m, STEEL, spot_(long - .22, -1.8, low + z), spot_(long - .22, 1.8, low + z), .1, at(*-d, LEVEL), False)
        for x in (1.5, 3.5, 5.5):
            quad(m, AMBER, *(spot_(x + u, v, FLOOR + 2.68) for u, v in ((0, -.3), (0, .3), (.9, .3), (.9, -.3))), DOWN)


def lamp(m, e, n, z):
    """A round lamp in a ceiling."""
    cover(m, DARK, s.Point(e, n).buffer(.42, 2), z - .02, False)
    cover(m, WHITE, s.Point(e, n).buffer(.33, 2), z - .03, False)


def new_hall(m, detail):
    """The upper floor of the former international station with its gates, and the bridge to it."""
    pt = lambda t, c: tube(t, c)[[0, 2]] * [1, -1]
    a, b = pt(TUBE_GATES + 3, 4.5), pt(TUBE_GATES + 3, 49.9)
    behind = pt(TUBE_GATES - 9, 25)
    gate_line(m, a, b, behind, detail)
    rail(m, [tuple(pt(TUBE_GATES + 3, .45)), tuple(a)], FLOOR, detail, 2)
    # The black beam over the gates
    f = Front(m, a, b, behind)
    long = f.length
    f.box(DARK, 0, long, h(FLOOR + 3), h(FLOOR + 3.7), -1.2, .5)
    # The floor ends in front of the hall below. A bridge leads over it.
    hall_ = s.Polygon(VOID)
    band = s.Polygon(lane(*CROSSING, 5, 9, 9))
    crossing = band.intersection(hall_)
    cover(m, WHITE, crossing, SOFFIT - .1, False)
    for part in s.get_parts(hall_.difference(band)):
        ring = list(s.geometry.polygon.orient(part).exterior.coords)
        for p, q in zip(ring, ring[1:]):
            middle_ = s.LineString([p, q]).interpolate(.5, normalized=True)
            if s.LineString(HALL[:3]).distance(middle_) < .3:
                continue                    # the glass wall in the west
            wall(m, WHITE, [p, q], SOFFIT - .1, FLOOR, False)
            rail(m, [p, q], FLOOR, detail, 2.2 if s.LineString(VOID[3:]).distance(middle_) < .3 else 1.15)
            if detail:
                wall(m, STEEL, [np.add(p, 0), np.add(q, 0)], FLOOR - .15, FLOOR - .03, False)
    # The lift between the three floors stands beside the glass wall.
    lift = lane((-47.2, 121.8), (-44.6, 125.2), 1.6)
    m.prism(WHITE, lift, h(LOW - .1), h(FLOOR + 3.4), STEEL)
    if not detail:
        return
    for a_, b_ in zip([*lift, lift[0]], [*lift[1:], lift[0]]):
        f2 = Front(m, a_, b_, s.Polygon(lift).centroid.coords[0])
        for z in (LOW, FLOOR):
            f2.box(STEEL, f2.length / 2 - .75, f2.length / 2 + .75, h(z), h(z + 2.2), -.05, .06, (0, 4))
            f2.box(BLUE, f2.length / 2 - 1, f2.length / 2 + 1, h(z + 2.45), h(z + 3.1), -.05, .1, (4,))
    f.box(STEEL, 0, long, h(FLOOR + 2.94), h(FLOOR + 3), -1.2, .5)
    for x in np.arange(1.4, long, 1.35):
        f.relief(AMBER if int(x) % 4 else RED, s.box(x - .12, h(FLOOR + 3.22), x + .12, h(FLOOR + 3.46)), .52, .52, "none")
    for x in np.linspace(.4, long - .4, 7):
        f.box(DARK, x - .22, x + .22, h(FLOOR), h(FLOOR + 3), -.9, -.45, (0, 1))
    # The large board on two posts, and a blue sign on the floor
    g = Front(m, pt(TUBE_GATES + 9, 18), pt(TUBE_GATES + 9, 31), behind)
    g.box(DARK, 0, g.length, h(FLOOR + 3.9), h(FLOOR + 8), -.5, 0)
    n = 9
    for k in range(n):
        u, v = .25 + (g.length - .5) * k / n, .25 + (g.length - .5) * (k + 1) / n
        rows(g, u, v, FLOOR + 4.3, FLOOR + 7.7, .03, 13)
    for x in (.12, g.length - .12):
        g.box(STEEL, x - .12, x + .12, h(FLOOR + 3.7), h(FLOOR + 8.2), -.55, .05)
    for x in (3.4, g.length - 2.6):
        e, _, n_ = g.at(x, 0, -.25)
        post(m, STEEL, e, -n_, FLOOR, FLOOR + 4, .22, 8)
    e, n_ = pt(TUBE_GATES + 20, 10)
    way = pt(TUBE_GATES + 20, 11) - pt(TUBE_GATES + 20, 10)
    m.prism(STEEL, lane((e, n_), np.array([e, n_]) + way * 2, .3), h(FLOOR), h(FLOOR + 1.1))
    m.prism(BLUE, lane((e, n_), np.array([e, n_]) + way * 2, .3), h(FLOOR + 1.1), h(FLOOR + 4.6))
    panel(m, WHITE, np.array([e, n_]) + way * .3, np.array([e, n_]) + way * 1.7, FLOOR + 2, FLOOR + 3, False, .33)
    panel(m, WHITE, np.array([e, n_]) + way * .3, np.array([e, n_]) + way * 1.7, FLOOR + 2, FLOOR + 3, True, .33)
    # Large tiles
    hall_floor = s.Polygon([pt(TUBE_GATES + .1, .5), *(pt(t, .5) for t in (360, 375, 388)), HALL[0], HALL[-1], pt(385, 50), pt(TUBE_GATES + .1, 50)]).buffer(0)
    cover(m, TILE, s.union_all([hall_floor, crossing]).simplify(.05), FLOOR + .01)
    for c in np.arange(4, 50, 3):
        p, q = pt(TUBE_GATES + 5, c), pt(TUBE_END - .3, c)
        ribbon(m, STEEL, at(*p, FLOOR + .012), at(*q, FLOOR + .012), .05, UP, False)
    for t in np.arange(TUBE_GATES + 8, TUBE_END, 6):
        ribbon(m, STEEL, at(*pt(t, 3), FLOOR + .012), at(*pt(t, 49), FLOOR + .012), .05, UP, False)
    for t in (TUBE_GATES + 26, TUBE_GATES + 40):
        for c in (16, 38):
            m.prism(TILE, lane(pt(t, c - 2), pt(t, c + 2), .3), h(FLOOR + .1), h(FLOOR + .46))


def spot(door, u, v):
    """A place near a gate of the Underground: u goes in through it, v to the right."""
    middle_, way = map(np.array, TUBE_DOORS[door])
    return tuple(middle_ + way * u + np.array([way[1], -way[0]]) * v)


# The upper edges of the steps from the lower hall down to these gates
NORTH_STEPS = spot("main", 7.6, 3.4), spot("main", 7.6, 7.4)
SOUTH_STEPS = (-24.8, 84.4), (-21, 87.7)


def room(m, name, corners, heights, top, open_=(), look=WHITE, ceiling=WHITE):
    """A closed room: a floor that may slope, a ceiling, and walls that look in. open_ lists the sides without a wall."""
    ring = [np.array(p, float) for p in corners]
    shape = s.Polygon(ring)
    level = {tuple(np.round(p, 3)): z for p, z in zip(ring, heights)}
    for q in s.get_parts(s.constrained_delaunay_triangles(shape)):
        c = np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3]
        t = [at(*p, level[tuple(np.round(p, 3))]) for p in c]
        m.add(name, [t])
        m.add(ceiling, [[at(*p, top) for p in c[::-1]]])
    turn = s.LinearRing(ring).is_ccw
    for k in range(len(ring)):
        a, b = ring[k], ring[(k + 1) % len(ring)]
        if k in open_:
            continue
        inward = side(a, b, not turn)
        quad(m, look, at(*a, heights[k] - .3), at(*b, heights[(k + 1) % len(ring)] - .3), at(*b, top), at(*a, top), inward)


def lower_hall(m, detail):
    """The hall below the glass roof, one storey down. Its shops stand below the upper floor."""
    pt = lambda t, c: tuple(tube(t, c)[[0, 2]] * [1, -1])
    door0, door1 = pt(STREET_DOOR[0], 3.3), pt(STREET_DOOR[1], 3.3)
    p, d, r, long = frame(*DOWN_STAIRS)
    foot0, foot1 = tuple(p + d * long + r * 2.2), tuple(p + d * long - r * 2.2)
    # The hall goes round the first moving stairs of the Underground, which start 2 m lower.
    ring = [door1, door0, pt(STREET_DOOR[0], 42), *SOUTH_STEPS, spot("main", 10, -3.6), spot("main", 10, 3.4), *NORTH_STEPS, (-5.6, 103)]
    feet = sorted((foot0, foot1), key=lambda q: q[1])
    ring += [*feet, (-13, 119.5), (-24, 121.6), (-33, 119.5), (-45.75, 128.2), (-52.4, 119.1), (-57.4, 113.9)]
    shape = s.Polygon(ring)
    assert shape.is_valid
    cover(m, TILE, shape, LOW)
    # The ceiling, but not below the glass roof
    cover(m, WHITE, shape.difference(s.Polygon(VOID)), SOFFIT, False)
    n = len(ring)
    turn = s.LinearRing(ring).is_ccw
    for k in range(n):
        a, b = ring[k], ring[(k + 1) % n]
        if k in (0, 3, 7, 10):              # the street, two ways down and the stairs
            continue
        if k in (1, 11, 12, 13):
            continue                        # the shops
        wall(m, WHITE, [a, b], LOW - .2, SOFFIT if k not in (14, 15, 16) else FLOOR, not turn)
    shops(m, [ring[1], ring[2]], LOW, SOFFIT, 2.8, detail, not turn, 6, 1.6, (DARK, BLUE, RED, STEEL))
    shops(m, ring[11:15], LOW, SOFFIT, 2.8, detail, not turn, 6, 1, (BLUE, DARK, STEEL, RED), 2)
    # Up to the street: the floor lies .9 m above it.
    out0, out1 = pt(STREET_DOOR[0], .6), pt(STREET_DOOR[1], .6)
    m0, m1 = np.array(door0), np.array(door1)
    quad(m, TILE, at(*out0, 5.08), at(*out1, 5.08), at(*m1, LOW), at(*m0, LOW), UP)
    way = np.array(out0) - door0
    quad(m, TILE, at(*out0, 5.08), at(*out1, 5.08), at(*out1, -.8), at(*out0, -.8), at(*way, LEVEL))
    for a, b, hand in ((out0, door0, 1), (out1, door1, -1)):
        for look in (True, False):
            wall(m, WHITE, [a, b], 4, 8.15, look)
    # The stairs up to the old hall, in a shaft with a rail round it
    flight(m, p + d * long, p, 2.2, LOW, FLOOR, detail, False)
    corner = lane(*DOWN_STAIRS, 2.2)
    for k in (0, 2):
        wall(m, WHITE, [corner[k], corner[k + 1]], LOW - .2, FLOOR, True, True)
    rail(m, corner, FLOOR, detail)
    if detail:
        for e, n_ in HALL_POSTS:
            post(m, STEEL, e, n_, LOW, FLOOR, .42, 10)
        for t, c in ((393, 14), (393, 26), (393, 38)):
            post(m, WHITE, *pt(t, c), LOW, SOFFIT, .55, 10)
            post(m, TILE, *pt(t, c), LOW, LOW + .46, 1.25, 10)
            cover(m, TILE, s.Point(pt(t, c)).buffer(1.25, 3), LOW + .46)
        # Seats round the columns, a blue sign over the shops, lamps in the ceiling
        for e, n_ in ((-46, 116.5), (-22, 104), (-29, 95.5)):
            m.prism(TILE, lane((e - 1.6, n_ + 1.2), (e + 1.6, n_ - 1.2), .35), h(LOW + .1), h(LOW + .46))
            m.prism(DARK, lane((e - 1.3, n_ + 1), (e + 1.3, n_ - 1), .2), h(LOW), h(LOW + .1))
        for t in (389, 396):
            for c in np.arange(7, 42, 4):
                lamp(m, *pt(t, c), SOFFIT)
        kiosk(m, lane((-17.5, 111.5), (-12.5, 107.5), 1.4), BLUE, True, 3.2, LOW)
        # Joints of the floor
        for x in np.arange(0, 60, 3):
            a = np.array([-57.5, 114]) + np.array([.81, -.586]) * x
            line = s.LineString([a - np.array([.586, .81]) * 14, a + np.array([.586, .81]) * 22]).intersection(shape.buffer(-.1))
            for q in s.get_parts(line):
                if q.length > 1:
                    ribbon(m, STEEL, at(*q.coords[0], LOW + .012), at(*q.coords[-1], LOW + .012), .05, UP, False)
    else:
        m.prism(DARK, lane((-17.5, 111.5), (-12.5, 107.5), 1.4), h(LOW - .1), h(LOW + 3.2))


def steps(m, top, long, low, ceiling, detail):
    """A few steps down from the lower hall, between two walls. top holds the ends of the upper edge, and the way down lies to
    the right of the line between them. It returns the ends of the lower edge."""
    a, b = map(np.array, top)
    out = side(a, b)[[0, 2]] * [1, -1] * long
    flight(m, (a + b) / 2 + out, (a + b) / 2, np.hypot(*(b - a)) / 2, low, LOW, detail, False, rails=False)
    for p, right in ((a, False), (b, True)):
        wall(m, WHITE, [tuple(p), tuple(p + out)], low - .3, SOFFIT, right)
    cover(m, WHITE, s.Polygon([a, b, b + out, a + out]), ceiling, False)
    wall(m, WHITE, [tuple(a), tuple(b)], ceiling, SOFFIT, False)
    if detail:
        # A blue sign over the steps
        panel(m, BLUE, a, b, ceiling + .3, ceiling + 1.1, False, .05)
        for u, v in ((.1, .16), (.2, .55), (.62, .9)):
            panel(m, WHITE, a + (b - a) * u, a + (b - a) * v, ceiling + .6, ceiling + .8, False, .08)
    return tuple(a + out), tuple(b + out)


def underground(m, detail):
    """The ways down to the closed gates of the Underground."""
    high = 8.6
    # The first gate, reached by moving stairs from the gates of the old station and by steps from the lower hall
    p, d, r, long = frame(*WELL)
    f0, f1 = sorted((tuple(p + d * long - r * 2.7), tuple(p + d * long + r * 2.7)), key=lambda q: -q[1])
    end0, end1 = steps(m, NORTH_STEPS, 2.6, 4.75, high, detail)
    room(m, TILE, [f0, f1, (-6.4, 79.7), (-11.9, 82.75), spot("main", -.15, -3), spot("main", -.15, 3.4), end0, end1],
         [4.75, 4.75, 4.2, 4.2, 4.2, 4.38, 4.75, 4.75], high, (0, 4, 6))
    flight(m, p + d * long, p, 2.7, 4.75, FLOOR, detail, True, 3, False)
    corner = lane(*WELL, 2.7)
    for k in (0, 2):
        wall(m, WHITE, [corner[k], corner[k + 1]], 4.4, FLOOR, True, True)
    wall(m, WHITE, corner[1:3], high, FLOOR, True, True)
    rail(m, corner, FLOOR, detail, 2.2)
    if detail:
        # A frame with a blue panel over the head of the moving stairs
        q0, q1 = np.array(corner[0]), np.array(corner[3])
        for q in (q0, q1):
            post(m, STEEL, *q, FLOOR, FLOOR + 3.3, .12, 4)
        m.prism(BLUE, lane(q0, q1, .15), h(FLOOR + 2.6), h(FLOOR + 3.3))
        for hand in (True, False):
            panel(m, WHITE, q0 + (q1 - q0) * .3, q0 + (q1 - q0) * .7, FLOOR + 2.85, FLOOR + 3.05, hand, .17)
    # The passage from the lower hall to the other three
    end0, end1 = steps(m, SOUTH_STEPS, 3.6, 4.2, high, detail)
    corner0, corner1 = spot("south", -.15, 12), spot("south", -.15, -7.2)
    c0, c1 = (-30, 50.1), (-34, 53)
    room(m, TILE, [end0, end1, corner1, corner0, c0, c1, (-28.5, 64.5)], [4.2, 4.2, 4.2, 4.2, 4.1, 4.1, 4.2], high, (0, 2, 4))
    room(m, TILE, [c1, c0, spot("east", -7, -10.2), spot("east", -.15, -10.2), spot("east", -.15, 2.7)], [4.1] * 5, high, (0, 3))
    # The walls with the gates. A closed grille stands in each. Leave it out when the Underground behind it can be walked.
    for name, spans in (("main", [(-3, -2.3), (2.3, 3.4)]), ("east", [(-10.2, -9.3), (-4.7, -2.3), (2.3, 2.7)]), ("south", [(-7.2, -2.3), (2.3, 12)])):
        out = at(*-np.array(TUBE_DOORS[name][1]), LEVEL)
        sheet = lambda look, v0, v1, z0, z1, off=-.15: quad(m, look, *(at(*spot(name, off, v), z) for v, z in ((v0, z0), (v1, z0), (v1, z1), (v0, z1))), out)
        for v0, v1 in spans:
            sheet(WHITE, v0, v1, 3.8, high)
        for (_, v0), (v1, _) in zip(spans, spans[1:]):
            sheet(BLUE, v0, v1, 6.53, 7.2)
            sheet(WHITE, v0, v1, 7.2, high)
            sheet(DARK, v0, v1, 4, 6.53, -.12)
            for v in np.arange(v0 + .1, v1, .55) if detail else ():
                bar(m, STEEL, at(*spot(name, -.2, v), 4.1), at(*spot(name, -.2, v), 6.5), .1, 4)
            for z in (4.3, 5.3, 6.4) if detail else ():
                ribbon(m, STEEL, at(*spot(name, -.26, v0), z), at(*spot(name, -.26, v1), z), .1, out, False)
        if detail and name == "south":
            for v in (-5.8, -3.8, 4.5, 7, 9.5):
                for look, w, z0, z1, off in ((DARK, .75, 5, 6.7, -.17), ((BLUE, TILE, STEEL)[int(v * 2) % 3], .66, 5.1, 6.6, -.19), (WHITE, .4, 5.9, 6.4, -.21)):
                    sheet(look, v - w, v + w, z0, z1, off)
    if detail:
        for a, b, n in (((-1.6, 90.4), (-8, 82.5), 4), ((-20.5, 81), (-26.5, 64), 6), ((-28, 60), (-33, 50.5), 4), ((-36, 48.5), (-43, 46), 3)):
            for x in np.linspace(0, 1, n):
                lamp(m, *(np.array(a) + np.subtract(b, a) * x), high)


def ways(m, detail):
    """The ways from the hall to the street."""
    # The door on the side road, which lies 1.2 m lower. The map ends the road with a low wall just inside the front, so the
    # floor passes over it, and the steps stand outside.
    p, d, r, long = frame(*DOOR)
    spot_ = lambda x, y, z: at(*(p + d * x + r * y), z)
    ends = {}
    front = s.LineString([(76.0, 131.9), (82.95, 129.78), (83.78, 131.33), (91.54, 128.59), (98.08, 124.32), (101.5, 122.1), (104.94, 119.84)])
    line = s.LineString(INNER)
    for y in (-1, 1):
        way = s.LineString([p + r * y - d * 5, p + r * y + d * 25])
        ends[y] = [way.project(way.intersection(x)) - 5 for x in (line, front)]
    (a0, a1), (b0, b1) = ends[-1], ends[1]
    a0, b0 = a0 - 2.6, b0 - 2.6             # as far as the shop fronts
    step = 16.2
    quad(m, WHITE, spot_(a0, -1, FLOOR), spot_(b0, 1, FLOOR), spot_(3, 1, FLOOR), spot_(3, -1, FLOOR), UP)
    quad(m, TILE, spot_(3, -1, FLOOR), spot_(3, 1, FLOOR), spot_(step, 1, 11.45), spot_(step, -1, 11.45), UP)
    flight(m, p + d * 19.1, p + d * step, .95, 10.5, 11.45, detail, False, rails=False)
    quad(m, WHITE, spot_(a0, -1, 14.4), spot_(b0, 1, 14.4), spot_(b1, 1, 14.4), spot_(a1, -1, 14.4), DOWN)
    for y, x0, x1, hand in ((-1, a0, a1, 1), (1, b0, b1, -1)):
        quad(m, WHITE, spot_(x0, y, 9.5), spot_(x1 + .15, y, 9.5), spot_(x1 + .15, y, 14.4), spot_(x0, y, 14.4), at(*(r * hand), LEVEL))
        if detail:
            for x in np.arange(x0 + 3, x1 - 3.5, 4):
                for q0, q1, z, name, o in ((0, 3.2, (11.9, 13.9), DARK, .04), (.15, 3.05, (12.05, 13.75), (BLUE, TILE, STEEL)[int(x) % 3], .06), (.5, 1.7, (12.8, 13.5), WHITE, .08)):
                    quad(m, name, *(spot_(u, y + hand * o, w) for u, w in ((x + q0, z[0]), (x + q1, z[0]), (x + q1, z[1]), (x + q0, z[1]))), at(*(r * hand), LEVEL))
    # Above it, in the hall
    quad(m, BLUE, spot_(a0, -1.4, 14.4), spot_(b0, 1.4, 14.4), spot_(b0, 1.4, 16.65), spot_(a0, -1.4, 16.65), at(*-d, LEVEL))
    if detail:
        for x in np.arange(2, 15, 2.6):
            lamp(m, *(p + d * x), 14.4)
    # The footbridge to the next station, through the front at the level of the balcony
    p, d, r, long = frame(*BRIDGE)
    ends = {}
    front = s.LineString([(101.5, 122.1), (104.94, 119.84), (109.87, 113.88), (121.83, 103.75), (122.89, 104.88)])
    for y in (-2.2, 2.2):
        way = s.LineString([p + r * y - d * 5, p + r * y + d * 25])
        ends[y] = [way.project(way.intersection(x)) - 5 for x in (line, front)]
    (a0, a1), (b0, b1) = ends[-2.2], ends[2.2]
    for z, look, name in ((TOP, UP, TILE), (19.85, DOWN, WHITE)):
        quad(m, name, spot_(a0 - .8, -2.2, z - .01), spot_(b0 - .8, 2.2, z - .01), spot_(b1 + .2, 2.2, z - .01), spot_(a1 + .2, -2.2, z - .01), look)
    for y, x0, x1, hand in ((-2.2, a0, a1, 1), (2.2, b0, b1, -1)):
        quad(m, WHITE, spot_(x0, y, TOP - .1), spot_(x1 + .2, y, TOP - .1), spot_(x1 + .2, y, 19.85), spot_(x0, y, 19.85), at(*(r * hand), LEVEL))
    if detail:
        m.prism(BLUE, lane(p - d * .25 - r * 2.2, p - d * .25 + r * 2.2, .1), h(19.9), h(20.7))
    # The moving stairs to Waterloo Road, with stairs between them. The deck of the side road lies 9.3 m high over their foot
    # and reaches 9 m into the front, so they begin in the hall. A pier of the deck stands between them at the bottom.
    p, d, r, long = frame(*STAIRS)
    spot_ = lambda x, y, z: at(*(p + d * x + r * y), z)
    ends = {}
    front = s.LineString([(130.61, 90.96), (151.17, 66.96), (158.47, 56.54), (168.49, 44.13)])
    for y in (-5.4, 5.4):
        way = s.LineString([p + r * y - d * 9, p + r * y + d * 25])
        ends[y] = [way.project(way.intersection(x)) - 9 for x in (line, front)]
    (a0, a1), (b0, b1) = ends[-5.4], ends[5.4]
    a0, b0 = a0 - 2.6, b0 - 2.6
    head, low, deck_ = -1, 3.55, 6.9
    foot = head + (FLOOR - low) / .577
    start, stop = p + d * foot, p + d * head
    if detail:
        for y in (-3.8, 3.8):
            flight(m, start + r * y, stop + r * y, 1.55, low, FLOOR, True, True, 2, False)
        flight(m, start, stop, 2.2, low, FLOOR, True, False, rails=False)
    else:
        flight(m, start, stop, 5.4, low, FLOOR, False, False, rails=False)
    quad(m, TILE, spot_(foot, -5.4, low), spot_(foot, 5.4, low), spot_(b1 + .3, 5.4, low), spot_(a1 + .3, -5.4, low), UP)
    quad(m, WHITE, spot_(a1 + .3, -5.4, 2), spot_(b1 + .3, 5.4, 2), spot_(b1 + .3, 5.4, low), spot_(a1 + .3, -5.4, low), at(*d, LEVEL))
    quad(m, WHITE, spot_(a0, -5.4, 15), spot_(b0, 5.4, 15), spot_(deck_, 5.4, 15), spot_(deck_, -5.4, 15), DOWN)
    quad(m, WHITE, spot_(deck_, -5.4, 9.2), spot_(deck_, 5.4, 9.2), spot_(b1, 5.4, 9.2), spot_(a1, -5.4, 9.2), DOWN)
    quad(m, WHITE, spot_(deck_, -5.4, 9.2), spot_(deck_, 5.4, 9.2), spot_(deck_, 5.4, 15), spot_(deck_, -5.4, 15), at(*-d, LEVEL))
    quad(m, BLUE, spot_(a0, -5.4, 15), spot_(b0, 5.4, 15), spot_(b0, 5.4, 16.65), spot_(a0, -5.4, 16.65), at(*-d, LEVEL))
    if detail:
        for u0, u1, z0, z1, name, o in ((-4.6, 4.6, 10, 14.5, DARK, .04), (-4.4, 0, 10.2, 14.3, BLUE, .07), (.1, 4.4, 10.2, 14.3, STEEL, .07), (-3.8, -1.6, 12, 13.7, WHITE, .1), (.8, 3.6, 10.8, 11.6, WHITE, .1)):
            quad(m, name, spot_(deck_ - o, u0, z0), spot_(deck_ - o, u1, z0), spot_(deck_ - o, u1, z1), spot_(deck_ - o, u0, z1), at(*-d, LEVEL))
        for y in (-3.8, 3.8):
            for x in (8.5, 11, 13.5):
                lamp(m, *(p + d * x + r * y), 9.2)
    for y, x0, x1, hand in ((-5.4, a0, a1, 1), (5.4, b0, b1, -1)):
        quad(m, WHITE, spot_(x0, y, 2.6), spot_(x1 + .15, y, 2.6), spot_(x1 + .15, y, 15), spot_(x0, y, 15), at(*(r * hand), LEVEL))
        quad(m, WHITE, spot_(head, y, 2.6), spot_(x0, y, 2.6), spot_(x0, y, FLOOR), spot_(head, y, FLOOR), at(*(r * hand), LEVEL))
        rail(m, [tuple(p + d * head + r * y), tuple(p + d * x0 + r * y)], FLOOR, detail)


def platforms(m):
    """Signs, benches and buffer lamps on the platforms."""
    from waterloo import PLATFORMS, SOUTH, length, lines
    south, north = SOUTH, lines(12)[14]
    long = length(SOUTH)
    for x0, x1 in PLATFORMS:
        # The yellow line that people stand behind
        for y in ([] if x0 == 0 else [x0 + 1]) + ([] if x1 > 133 else [x1 - 1]):
            (a, b), (c, e) = ((resample(south, w / long), resample(north, w / long)) for w in (y - .14, y + .14))
            quad(m, AMBER, *(at(*q, FLOOR + .02) for q in (a, c, e, b)), UP)
        x = (x0 + x1) / 2 / long
        a, b = resample(south, x), resample(north, x)
        d = (b - a) / np.hypot(*(b - a))
        far = np.hypot(*(b - a))
        for k, q in enumerate(np.arange(8, far - 4, 13)):
            p = a + d * q
            if k % 2:
                m.prism(STEEL, lane(p - d * 1.5, p + d * 1.5, .28), h(FLOOR + .38), h(FLOOR + .46))
                m.prism(STEEL, lane(p - d * 1.5, p + d * 1.5, .04), h(FLOOR + .1), h(FLOOR + .92))
            else:
                r = np.array([d[1], -d[0]])
                for w in (-1, 1):
                    post(m, STEEL, *(p + d * w), FLOOR, FLOOR + 2.7, .05, 4)
                m.prism(BLUE, lane(p - d, p + d, .06), h(FLOOR + 1.9), h(FLOOR + 2.6))
                for hand in (True, False):
                    panel(m, WHITE, p - d * .7, p + d * .7, FLOOR + 2.15, FLOOR + 2.35, hand, .08)
    pt = lambda t, c: tube(t, c)[[0, 2]] * [1, -1]
    for t in np.arange(20, 340, 32):
        for c in (12, 28):
            m.prism(STEEL, lane(pt(t, c), pt(t + 3, c), .3), h(FLOOR + .1), h(FLOOR + .46))
            m.prism(BLUE, lane(pt(t + 9, c), pt(t + 11.4, c), .1), h(FLOOR + 1.3), h(FLOOR + 2.4))
            for x in (9.1, 11.3):
                post(m, STEEL, *pt(t + x, c), FLOOR, FLOOR + 1.3, .06, 4)


def build(detail):
    m = Model(MATERIALS)
    gates(m, detail)
    balcony(m, detail)
    middle(m, detail)
    subway(m, detail)
    new_hall(m, detail)
    lower_hall(m, detail)
    underground(m, detail)
    ways(m, detail)
    if detail:
        clock(m)
        platforms(m)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    build(True).save(here.with_suffix(".glb"))
    build(False).save(here.with_name(here.stem + "-far.glb"))
