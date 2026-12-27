"""Wembley Stadium: the bowl with its red stands, the two halves of the roof, the pitch and the arch.

Points are metres east and north of the entry, heights are above sea level. The plan comes from OSM, the heights from
the survey. The sliding parts of the roof are open, as OSM and the photos from the air show them."""

from pathlib import Path

import numpy as np

from kit import Model

LEVEL = 40          # the level of the entry
PITCH, DECK, TERRACE, BASE = 46, 52.5, 79, 36
CONCRETE, ROOF, WHITE, SEAT, AISLE = "stone", "metal", "white", "seat", "stone:dark"
GRASS, CREAM, GLASS = "grass", "cream", "glass"
MATERIALS = {CONCRETE: (0xB3B0A9, 0, .9), ROOF: (0xA9AEB0, .2, .6), WHITE: (0xEDEEEC, 0, .5), SEAT: (0xB3202A, 0, .8),
             AISLE: (0x50565A, 0, .9), GRASS: (0x496B32, 0, 1), CREAM: (0xD8CB98, 0, .8), GLASS: (0x6F8F9C, .1, .2)}

# The outer wall, and the ring that carries the edge of the roof, every 10 degrees from east to north.
WALL = [146, 146.5, 147.6, 147.7, 146.6, 145.8, 145.3, 145.1, 144.8, 145, 144.7, 144.6, 143.7, 143.9, 144.2, 145.7, 146.5, 146.4,
        147.5, 148.2, 149.4, 151, 150.9, 149.2, 147.5, 143.6, 140.6, 139.6, 140.4, 143, 146, 147.4, 148.1, 148.9, 147, 145.9]
RING = [141, 141, 140.7, 140.7, 140, 137.5, 133.6, 129.6, 126.6, 125.8, 126.4, 129, 133.6, 138.4, 139.6, 139.5, 138.5, 138,
        138, 139, 140.5, 143, 144.6, 143.9, 142, 138, 135, 134, 134.8, 137, 140.6, 143, 143, 142.5, 141.5, 141]
# The two edges of the roof beside the opening, from west to east.
NORTH = [(-133, 22), (-99.6, 34.5), (-69.3, 42.3), (-37.9, 48.1), (-5.5, 51.4), (41.9, 50.2), (72.7, 46.2), (101.6, 40.4), (134, 29)]
SOUTH = [(-133, -25.6), (-98.6, -42.3), (-63.8, -56.1), (-36.3, -62.3), (-17.4, -64.8), (4, -65.2), (24.3, -62.8), (71.6, -51.9),
         (102.7, -37.2), (135, -19)]


def table(values, t):
    return np.interp(np.degrees(t) % 360, np.arange(37) * 10, [*values, values[0]])


def at(e, n, z):
    return np.array([e, z - LEVEL, -n])


def polar(t, r, z):
    return at(r * np.cos(t), r * np.sin(t), z)


def roof(e, n):
    return 103.5 - 13 * (min(abs(e), 135) / 130) ** 1.5 - 3.5 * (max(abs(n) - 50, 0) / 70) ** 1.5


def opening(t):
    """How far the opening in the roof reaches in one direction."""
    reach = np.linspace(20, 131, 1500)
    e, n = reach * np.cos(t), reach * np.sin(t)
    free = (n < np.interp(e, *zip(*NORTH))) & (n > np.interp(e, *zip(*SOUTH)))
    return reach[free].max()


def bar(m, name, a, b, thick, sides=4):
    """A bar without ends."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    side = np.cross(along, [0, 1, 0] if abs(along[1]) < .9 else [1, 0, 0])
    side /= np.linalg.norm(side)
    up = np.cross(side, along)
    turn = (np.arange(sides) + .5) * 2 * np.pi / sides
    ring = thick / 2 / np.cos(np.pi / sides) * (np.cos(turn)[:, None] * side + np.sin(turn)[:, None] * up)
    n = np.roll(ring, -1, axis=0)
    m.add(name, np.concatenate([np.stack([a + n, a + ring, b + ring], 1), np.stack([a + n, b + ring, b + n], 1)]))


def quad(m, name, a, b, c, d, way):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    normal = np.cross(c - a, d - b)
    m.add(name, f if np.dot(normal, way) > 0 else f[:, ::-1])


UP, DOWN = np.array([0, 1, 0]), np.array([0, -1, 0])


def band(m, name, turns, low, high, way):
    """A strip round the bowl between two rows of (radius, height). way is out, in, up or down."""
    for k, (s, t) in enumerate(zip(turns, turns[1:])):
        i = k + 1
        middle = np.array([np.cos((s + t) / 2), 0, -np.sin((s + t) / 2)])
        quad(m, name, polar(s, *low[k]), polar(t, *low[i]), polar(t, *high[i]), polar(s, *high[k]),
             {"out": middle, "in": -middle, "up": UP, "down": DOWN}[way])


def rows(turns, radius, height):
    r = [radius(t) if callable(radius) else radius for t in turns]
    return [(a, height(a * np.cos(t), a * np.sin(t)) if callable(height) else height) for a, t in zip(r, turns)]


def wall(t): return float(table(WALL, t))
def ring(t): return float(table(RING, t))


def pitch_edge(t):
    """Where the stands begin: a rounded rectangle round the grass."""
    return ((abs(np.cos(t)) / 65) ** 5 + (abs(np.sin(t)) / 46) ** 5) ** -.2


def stand(t, q):
    """A share of the way from the front of the stands to their back."""
    return pitch_edge(t) + q * (ring(t) - 9 - pitch_edge(t))


# The tiers: start and end as a share of the depth, height at both, and the number of steps.
TIERS = [(0, .40, 47.5, 58, 9), (.36, .52, 62, 66, 4), (.47, 1, 70, 88.5, 12)]


def bowl(m, turns, detail):
    get = lambda q, z: rows(turns, lambda t: stand(t, q), z)
    band(m, AISLE, turns, rows(turns, 8, PITCH - .1), rows(turns, pitch_edge, PITCH - .1), "up")
    band(m, CONCRETE, turns, get(0, PITCH - .1), get(0, TIERS[0][2]), "in")
    for number, (q0, q1, z0, z1, steps) in enumerate(TIERS):
        n = steps if detail else 1
        for j in range(n):
            a, b = q0 + (q1 - q0) * j / n, q0 + (q1 - q0) * (j + 1) / n
            low, high = z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
            if detail:
                # Each step is a tread of seats and a dark riser, so that the rows show.
                band(m, SEAT, turns, get(a, low + .35 * (high - low)), get(b, high - .25 * (high - low)), "up")
                band(m, AISLE, turns, get(b, high - .25 * (high - low)), get(b, high + .35 * (z1 - z0) / n), "in")
            else:
                band(m, SEAT, turns, get(a, low), get(b, high), "up")
        if number:
            # The front of an upper tier, with the dark gap below it.
            back = TIERS[number - 1]
            band(m, CONCRETE, turns, get(q0, z0 - 1.6), get(q0, z0 + .5), "in")
            if detail:
                band(m, CONCRETE, turns, get(q0, z0 - 1.6), get(back[1], z0 - 1.6), "down")
            band(m, AISLE, turns, get(back[1], back[3]), get(back[1], z0 - (1.6 if detail else 0)), "in")
    if detail:
        # The stairs between the blocks of seats.
        for q0, q1, z0, z1, _ in TIERS:
            for t in np.linspace(0, 2 * np.pi, 48, endpoint=False) + .03:
                a, b = polar(t, stand(t, q0), z0 + .7), polar(t, stand(t, q1), z1 + .7)
                across = np.array([-np.sin(t), 0, -np.cos(t)]) * .7
                quad(m, CONCRETE, a - across, a + across, b + across, b - across, UP)


def grass(m, detail):
    flat = lambda name, e0, n0, e1, n1, z: quad(m, name, at(e0, n0, z), at(e1, n0, z), at(e1, n1, z), at(e0, n1, z), UP)
    flat(GRASS, -59, -39.5, 59, 39.5, PITCH + .05)
    if not detail:
        return
    z, w = PITCH + .12, .16
    lines = [(-52.5, -34, 52.5, -34), (-52.5, 34, 52.5, 34), (-52.5, -34, -52.5, 34), (52.5, -34, 52.5, 34), (0, -34, 0, 34)]
    for side in (-1, 1):
        for deep, half in ((16.5, 20.15), (5.5, 9.15)):
            x = side * (52.5 - deep)
            lines += [(x, -half, x, half), (x, -half, side * 52.5, -half), (x, half, side * 52.5, half)]
    t = np.linspace(0, 2 * np.pi, 33)
    lines += [(9.15 * np.cos(a), 9.15 * np.sin(a), 9.15 * np.cos(b), 9.15 * np.sin(b)) for a, b in zip(t, t[1:])]
    for e0, n0, e1, n1 in lines:
        a, b = np.array([e0, n0]), np.array([e1, n1])
        s = np.array([a[1] - b[1], b[0] - a[0]]) / np.linalg.norm(b - a) * w
        quad(m, WHITE, *(at(*p, z) for p in (a - s, b - s, b + s, a + s)), UP)
    for side in (-1, 1):
        for n in (-3.66, 3.66):
            bar(m, WHITE, at(side * 52.5, n, PITCH), at(side * 52.5, n, PITCH + 2.44), .15)
        bar(m, WHITE, at(side * 52.5, -3.66, PITCH + 2.44), at(side * 52.5, 3.66, PITCH + 2.44), .15)


def shell(m, turns, detail):
    """The outer walls, the terrace on top of them and the wall behind it."""
    out = lambda d, z: rows(turns, lambda t: wall(t) + d, z)
    if not detail:
        band(m, CONCRETE, turns, out(0, BASE), out(0, 56), "out")
        band(m, GLASS, turns, out(0, 56), out(0, TERRACE), "out")
        band(m, CONCRETE, turns, rows(turns, lambda t: ring(t) - 9, TERRACE), out(0, TERRACE), "up")
        return
    # The real deck round the stadium is not in the map. Its wall shows instead, with the openings to the car park below it.
    band(m, CONCRETE, turns, out(0, BASE), out(0, 42), "out")
    band(m, AISLE, turns, out(-1.2, 42), out(-1.2, 46), "out")
    band(m, CONCRETE, turns, out(-1.2, 42), out(0, 42), "up")
    band(m, CONCRETE, turns, out(-1.2, 46), out(0, 46), "down")
    band(m, CONCRETE, turns, out(0, 46), out(0, DECK), "out")
    band(m, CONCRETE, turns, out(-2.5, DECK), out(0, DECK), "up")
    band(m, GLASS, turns, out(-2.5, DECK), out(-2.5, 57), "out")
    band(m, CONCRETE, turns, out(-2.5, 57), out(.2, 57), "down")
    n = len(turns) - 1
    for k, (s, t) in enumerate(zip(turns, turns[1:])):
        # Panels of pale metal stand between the long glass fronts.
        turn = np.degrees((s + t) / 2) % 360
        plain = any(a <= turn < b for a, b in ((62, 70), (110, 118), (150, 166), (200, 215), (245, 262), (290, 305), (330, 345), (14, 30)))
        pair = np.array([s, t])
        band(m, ROOF if plain else GLASS, pair, rows(pair, lambda t: wall(t) + .2, 57), rows(pair, lambda t: wall(t) + .2, TERRACE), "out")
        a, b = (lambda z, t=t: polar(t, wall(t) + .3, z) for t in pair)
        for z in (57.2, 64.4, 71.6, 78.9) if plain else (57.2, 60.8, 64.4, 68, 71.6, 75.2, 78.9):
            bar(m, ROOF if plain or 58 < z < 78 else WHITE, a(z), b(z), .9 if z in (57.2, 78.9) else .22)
        bar(m, ROOF, a(57), a(TERRACE), .3)
        middle = (s + t) / 2
        if not plain:
            bar(m, ROOF, polar(middle, wall(middle) + .2, 57), polar(middle, wall(middle) + .2, TERRACE), .2)
        if k % 2 == 0:
            bar(m, CONCRETE, polar(s, wall(s) - .6, 41.5), polar(s, wall(s) - .6, 46.5), 1)
            bar(m, CONCRETE, polar(s, wall(s) - .6, DECK), polar(s, wall(s) - .6, 57), .8)
    # The dark window over the north entrance, which stands out from the wall.
    spots = np.radians(np.linspace(81, 99, 7))
    for s, t in zip(spots, spots[1:]):
        pair = np.array([s, t])
        front = lambda d, z: rows(pair, lambda t: wall(t) + d, z)
        band(m, AISLE, pair, front(2.4, 62), front(3, 66), "out")
        band(m, GLASS, pair, front(3, 66), front(3, 72), "out")
        band(m, WHITE, pair, front(3, 72), front(3, 73), "out")
        band(m, ROOF, pair, front(0, 73), front(3, 73), "up")
        band(m, AISLE, pair, front(0, 62), front(2.4, 62), "down")
    for t, way in ((spots[0], 1), (spots[-1], -1)):
        r = wall(t)
        quad(m, ROOF, polar(t, r, 62), polar(t, r + 3, 62), polar(t, r + 3, 73), polar(t, r, 73),
             way * np.array([np.sin(t), 0, np.cos(t)]))
    # The terrace, and the shaded wall between it and the roof.
    back = lambda t: ring(t) - 9
    band(m, CONCRETE, turns, rows(turns, back, TERRACE), out(.2, TERRACE), "up")
    band(m, AISLE, turns, rows(turns, back, TERRACE), rows(turns, back, 88.5), "out")


def cover(m, turns, detail):
    """The fixed roof, its edges and its underside."""
    inner = [min(opening(t), ring(t) - 9) for t in turns]
    outer = [ring(t) - (5 if detail else 0) for t in turns]
    deep = 1.6
    shares = [0, .28, .52, .76, 1] if detail else [0, 1]
    lines = [[(a + (b - a) * q) for a, b in zip(inner, outer)] for q in shares]
    high = lambda line, d=0: [(r, roof(r * np.cos(t), r * np.sin(t)) - d) for r, t in zip(line, turns)]
    for number, (low, up) in enumerate(zip(lines, lines[1:])):
        for k in range(len(turns) - 1):
            pair, cut = turns[k:k + 2], slice(k, k + 2)
            north = 12 < np.degrees(pair.mean()) % 360 < 168
            # The inner strip of the north roof lets light through to the grass.
            name = CREAM if north and number == 0 and detail else ROOF
            band(m, name, pair, high(low)[cut], high(up)[cut], "up")
            band(m, name if detail else AISLE, pair, high(low, deep)[cut], high(up, deep)[cut], "down")
    if detail:
        # The seams between the roof panels.
        for k in range(1, len(turns) - 1, 3):
            t = turns[k]
            r = [line[k] for line in lines]
            p = [polar(t, x, roof(x * np.cos(t), x * np.sin(t)) + .1) for x in (r[1], r[2], r[4])]
            bar(m, ROOF, p[0], p[1], .5, 3)
            bar(m, ROOF, p[1], p[2], .5, 3)
    band(m, WHITE, turns, high(lines[0], deep), high(lines[0]), "in")
    band(m, WHITE, turns, high(lines[-1], deep), high(lines[-1]), "out")


def slab(m, points, detail):
    """A sliding part of the roof, parked on the fixed part."""
    top = lambda e, n: roof(e, n) + 3.6
    ring_ = [np.array(p, float) for p in points]
    c = sum(ring_) / len(ring_)
    for p, q in zip(ring_, [*ring_[1:], ring_[0]]):
        out = np.array([q[1] - p[1], 0, q[0] - p[0]])
        out = out if np.dot(out, [*(p - c)[:1], 0, -(p - c)[1]]) > 0 else -out
        quad(m, AISLE, at(*p, roof(*p) - .5), at(*q, roof(*q) - .5), at(*q, top(*q)), at(*p, top(*p)), out)
        face = np.array([at(*c, top(*c)), at(*p, top(*p)), at(*q, top(*q))])
        m.add(ROOF, [face if np.cross(face[1] - face[0], face[2] - face[0])[1] > 0 else face[::-1]])


SLABS = [[(-128, -33), (-99, -47), (-66, -59), (-62, -92), (-92, -91), (-116, -66)],
         [(129, -27), (103, -42), (73, -56), (66, -92), (96, -89), (119, -62)]]


def ring_truss(m, count, thick):
    """The white truss that leans out round the edge of the roof."""
    t = np.arange(count + 1) * 2 * np.pi / count
    high = lambda a: polar(a, ring(a), roof(ring(a) * np.cos(a), ring(a) * np.sin(a)) - 1.2)
    low = lambda a: polar(a, ring(a) - 8, TERRACE + 1.2)
    edge = lambda a: polar(a, ring(a) - 5.2, roof((ring(a) - 5) * np.cos(a), (ring(a) - 5) * np.sin(a)) - .6)
    for a, b in zip(t, t[1:]):
        middle = (a + b) / 2
        bar(m, WHITE, high(a), high(b), thick)
        bar(m, WHITE, low(a), low(b), thick * .7)
        bar(m, WHITE, low(middle), high(a), thick * .7)
        bar(m, WHITE, low(middle), high(b), thick * .7)
        bar(m, WHITE, high(a), edge(a), thick * .5)


def roof_trusses(m):
    """The white trusses that cross the opening at both ends."""
    for e in (-104, -80, 82, 106):
        south, north = np.interp(e, *zip(*SOUTH)) - 3, np.interp(e, *zip(*NORTH)) + 3
        n = max(6, round((north - south) / 7))
        p = [south + (north - south) * k / n for k in range(n + 1)]
        z = roof(e, 0) + 1
        for k, (a, b) in enumerate(zip(p, p[1:])):
            for side in (-1.8, 1.8):
                bar(m, WHITE, at(e + side, a, z), at(e + side, b, z), .4)
                bar(m, WHITE, at(e + side, a, z), at(e, (a + b) / 2, z - 4), .25)
                bar(m, WHITE, at(e, (a + b) / 2, z - 4), at(e + side, b, z), .25)
            if k < n - 1:
                bar(m, WHITE, at(e, (a + b) / 2, z - 4), at(e, (b + p[k + 2]) / 2, z - 4), .5)
            bar(m, WHITE, at(e - 1.8, a, z), at(e + 1.8, a, z), .2)


def arch(e):
    """The middle line of the arch. It leans away from the pitch, over the north roof."""
    z = 181 - .003718 * e ** 2 - 5.82e-8 * e ** 4
    return at(e, 43 + (z - 50) * 51 / 131, z)


def stations(count):
    """Points along the arch at even distances."""
    e = np.linspace(-159, 159, 2001)
    p = np.array([arch(x) for x in e])
    way = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    return np.interp(np.linspace(0, way[-1], count + 1), way, e)


def tube(m, count, sides, chord, brace, rings, bars=4):
    """The arch: straight chords from ring to ring, crossed by braces."""
    e = stations(count)
    plane = np.cross(arch(100) - arch(-100), arch(0) - arch(100))
    plane /= np.linalg.norm(plane)
    hoops = []
    for k, x in enumerate(e):
        along = arch(x + .5) - arch(x - .5)
        up = np.cross(plane, along); up /= np.linalg.norm(up)
        # The tube is 7.4 m wide and narrows to a point at both feet.
        r = 3.5 * min(1, .2 + .8 * min(k, count - k) / (count * .12))
        t = np.arange(sides) * 2 * np.pi / sides + np.pi / sides
        hoops.append(arch(x) + r * (np.cos(t)[:, None] * up + np.sin(t)[:, None] * plane))
    for k, (a, b) in enumerate(zip(hoops, hoops[1:])):
        for i in range(sides):
            j = (i + 1) % sides
            bar(m, WHITE, a[i], b[i], chord, bars)
            bar(m, WHITE, a[i], b[j], brace, bars)
            if rings:
                bar(m, WHITE, a[j], b[i], brace, bars)
                bar(m, WHITE, b[i], b[j], brace, bars)
    for end in (hoops[0], hoops[-1]):
        c = end.mean(axis=0)
        w = 1.9
        ground = c + (c - arch(0)) * [.02, 0, 0]
        m.hexa(CONCRETE, [[ground[0] + x, y, ground[2] + z] for y in (BASE - LEVEL, c[1] + .8) for x, z in ((-w, -w), (-w, w), (w, w), (w, -w))])


def cables(m, thick, few=False):
    """Cables from the arch to the edge of the north roof."""
    for e, feet in ((24, (4, 22, 44)), (66, (46, 62, 84)), (101, (86, 100)), (128, (108, 122))):
        for side in (-1, 1):
            top = arch(side * e) + [0, -3.4, 0]
            for foot in feet[1:2] if few else feet:
                x = side * foot
                n = np.interp(x, *zip(*NORTH)) + 2
                bar(m, WHITE, top, at(x, n, roof(x, n) + 2.5), thick, 3)
    if not few:
        for x in (4, 22, 44, 62, 84, 100, 122):
            for side in (-1, 1):
                n = np.interp(side * x, *zip(*NORTH)) + 2
                head = at(side * x, n, roof(side * x, n) + 2.6)
                for d in (-2, 2):
                    bar(m, WHITE, at(side * x + d, n + 2, roof(side * x, n) - .3), head, .35)


def full():
    m = Model(MATERIALS)
    turns = np.linspace(0, 2 * np.pi, 121)
    bowl(m, np.linspace(0, 2 * np.pi, 65), True)
    grass(m, True)
    shell(m, turns, True)
    cover(m, turns, True)
    for points in SLABS:
        slab(m, points, True)
    ring_truss(m, 72, .9)
    roof_trusses(m)
    tube(m, 44, 6, .46, .28, True)
    cables(m, .16)
    return m


def simple():
    """The same shapes for afar, with an arch of a few thick bars."""
    m = Model(MATERIALS)
    turns = np.linspace(0, 2 * np.pi, 37)
    bowl(m, np.linspace(0, 2 * np.pi, 19), False)
    grass(m, False)
    shell(m, np.linspace(0, 2 * np.pi, 73), False)      # people walk along this wall, so it follows the curve closely
    # Walls along the two roads that run in below the stands. The page starts people and cars on roads, and would shut them in
    # the closed base. The walls stand closer than a car is wide, so nothing fits there.
    for a, b in (((91, -1.5), (130, .5)), ((130, .5), (143.5, -.9)), ((-146.5, -4.2), (-139, -4.2))):
        for d in (-1.4, 0, 1.4):
            quad(m, CONCRETE, at(a[0], a[1] + d, BASE), at(b[0], b[1] + d, BASE), at(b[0], b[1] + d, 44), at(a[0], a[1] + d, 44), at(0, -1, LEVEL))
    cover(m, turns, False)
    for points in SLABS:
        slab(m, points, False)
    tube(m, 22, 3, 1.9, 1.1, False, 3)
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
simple().save(here.with_name(here.stem + "-far.glb"))
