"""Lloyd's of London: a glass block in steps round an atrium with a barrel roof, and six service towers outside its walls.

u runs along the front in Leadenhall Street to the east, v to the north, in metres. The point 0, 0 is the middle of the
north end of the atrium. OSM way/23988892 and its parts give the plan. The 1 m survey gives the roofs at 67, 53.5 and 40 m,
the plant rooms at 87 and 73 m, the barrel at 78 m and the place of every tower. OSM draws the towers smaller than the survey shows their plant rooms, so the model reaches
over the outline there. A storey is 4.5 m: three of them fit
between two roofs, and the drums of the stairs in photo 08 have the same step. Photos 00, 01, 03, 07 and 08 were measured
against the survey for the ducts, the cranes, the drums and the shafts."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

MATERIALS = {"glass": (0x5C6E74, 0, .1), "steel": (0xB6BCC1, .5, .32), "panel": (0x9C9C98, .1, .55),
             "concrete": (0x7A7974, 0, .8), "dark": (0x434548, .1, .6), "white": (0xDADDDC, 0, .5),
             "blue": (0x1F78C8, 0, .5), "pale": (0x87969C, .1, .35)}
ORIGIN = np.array([4.5, 17.84])             # The point 0, 0 of the plan, from the origin of the model
EAST = np.array([.93284, -.36028])
NORTH = np.array([.36028, .93284])
BASE, FLOOR, STOREY = -3.5, 4, 4.5
HIGH, MIDDLE, LOW = 67, 53.5, 40            # The three roofs
W, E, N, S = -23.8, 23.4, 16.6, -52.6       # The glass. The round columns stand outside it.
AXIS, SPRING, BARREL = -35.2, 70.8, 6.9     # The south end, the foot and the radius of the glass barrel


def at(u, v):
    return ORIGIN + EAST * u + NORTH * v


def P(u, v, z):
    e = at(u, v)
    return np.array([e[0], z, -e[1]])


def ring(u0, v0, u1, v1):
    return [at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)]


def wall(m, a, b, inside):
    return Front(m, at(*a), at(*b), at(*inside))


def flat(f, name, a, b, lo, hi, d):
    f.relief(name, s.box(a, lo, b, hi), d, d, "none")


def slab(m, name, plan, z0, z1, under=None, top=None):
    """A block whose underside shows."""
    m.prism(name, plan, z0, z1, top)
    edge = np.asarray(s.geometry.polygon.orient(s.Polygon(plan)).exterior.coords)[:-1]
    c = [np.array([p[0], z0, -p[1]]) for p in edge]
    m.add(under or name, [[c[0], c[k + 1], c[k]] for k in range(1, len(c) - 1)])


def disc(u, v, r, n, turn=0):
    t = turn + np.arange(n) * 2 * np.pi / n
    return [at(u + r * np.cos(a), v + r * np.sin(a)) for a in t]


def ribbon(a, b):
    """The faces between two lines with the same number of points."""
    a, b = np.asarray(a), np.asarray(b)
    return np.concatenate([np.stack([a[:-1], b[1:], b[:-1]], 1), np.stack([a[:-1], a[1:], b[1:]], 1)])[:, ::-1]


def tube(m, name, points, r, sides=8, bands=0):
    """A round pipe along a line. bands is the distance between its raised joints."""
    p = np.asarray(points, float)
    way = np.diff(p, axis=0)
    way /= np.linalg.norm(way, axis=1)[:, None]
    mean = np.vstack([way[:1], way[:-1] + way[1:], way[-1:]])
    mean /= np.linalg.norm(mean, axis=1)[:, None]
    side = np.cross(way[0], [0, 1, 0] if abs(way[0][1]) < .9 else [1, 0, 0])
    t = np.arange(sides + 1) * 2 * np.pi / sides
    def circle(c, along, side, r):
        x = side - along * (side @ along)
        x /= np.linalg.norm(x)
        return c + r * (np.cos(t)[:, None] * x + np.sin(t)[:, None] * np.cross(along, x)), x
    def skin(a, b):
        m.add(name, ribbon(a, b) if flip else ribbon(a, b)[:, ::-1])
    first, x = circle(p[0], mean[0], side, r)
    second, _ = circle(p[0] + mean[0], mean[0], side, r)
    flip = np.dot(np.cross(second[1] - first[0], second[0] - first[0]), first[0] - p[0]) < 0
    rows = []
    for c, along in zip(p, mean):
        one, side = circle(c, along, side, r)
        rows.append((one, side))
    for (a, x), (b, _), c, q, along in zip(rows, rows[1:], p, p[1:], way):
        skin(a, b)
        far = np.linalg.norm(q - c)
        for k in np.arange(bands, far - .5, bands) if bands else ():
            skin(circle(c + along * (k - .13), along, x, r * 1.07)[0], circle(c + along * (k + .13), along, x, r * 1.07)[0])


def bend(points, r=1.2, steps=3):
    """Round the corners of a line."""
    p = [np.asarray(q, float) for q in points]
    line = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]):
        x, y = b + (a - b) / np.linalg.norm(a - b) * r, b + (c - b) / np.linalg.norm(c - b) * r
        for k in np.linspace(0, 1, steps + 1):
            line.append((1 - k) ** 2 * x + 2 * k * (1 - k) * b + k ** 2 * y)
    return line + [p[-1]]


def bar(m, name, p, q, wide):
    """A thin bar with three sides."""
    tube(m, name, [p, q], wide * .58, 3)


def box(m, name, c, along, a, b, wide, z0, z1, rise=0, skip=()):
    """A block in the plan: from a to b along a direction from c, and wide to each side. rise lifts its far end."""
    c, along = np.asarray(c, float), np.asarray(along, float)
    side = np.array([-along[1], along[0]])
    foot = [(a, -wide, 0), (b, -wide, rise), (b, wide, rise), (a, wide, 0)]
    corners = [P(*(c + along * x + side * y), z + up) for z in (z0, z1) for x, y, up in foot]
    m.hexa(name, corners, skip)


# The main block

def facade(m, a, b, inside, z0, z1, far, tubes=(), step=1.8):
    """Glass in three rows on every storey, a grey floor band, and long tubes in front of it."""
    f = wall(m, a, b, inside)
    w = f.length
    flat(f, "glass", 0, w, z0, z1, 0)
    levels = np.arange(z1, z0 + .1, -STOREY)
    for z in levels:
        if far:
            if z0 == FLOOR or a[0] == W:
                flat(f, "concrete", 0, w, z - 1.5, z, .3)
            continue
        f.box("concrete", 0, w, z - 1.1, z, 0, .4)
        flat(f, "pale", 0, w, z - 2.0, z - 1.1, .05), flat(f, "pale", 0, w, z - STOREY, z - 3.5, .05)
        for x in np.arange(step, w - .5, 3 * step):
            # The lamps in the ends of the floor beams.
            flat(f, "dark", x - .22, x + .22, z - .85, z - .3, .42)
        for d, h in tubes:
            tube(m, "concrete", [f.at(.2, z - h, d), f.at(w - .2, z - h, d)], .19, 4)
    if not far:
        for x in np.arange(step, w - .3, step):
            flat(f, "dark", x - .07, x + .07, z0, z1, .12)
    return f


def column(m, u, v, top, r=.55, low=BASE, joints=True):
    """A round concrete column with a thicker piece at every third floor."""
    m.prism("concrete", disc(u, v, r, 8), low, top)
    for z in np.arange(FLOOR, top - 1, 3 * STOREY) if joints else ():
        tube(m, "concrete", [P(u, v, z - .9), P(u, v, z)], r * 1.28, 8)


def rail(m, points, z):
    """A railing round a roof."""
    for a, b in zip(points, points[1:]):
        for h in (.55, 1.1):
            bar(m, "steel", P(*a, z + h), P(*b, z + h), .1)
        n = max(1, round(np.hypot(b[0] - a[0], b[1] - a[1]) / 5.4))
        for k in range(n):
            q = np.asarray(a, float) + (np.asarray(b, float) - a) * k / n
            bar(m, "steel", P(*q, z), P(*q, z + 1.1), .1)


def block(m, far):
    """The glass block with its roofs in steps."""
    mid = (0, -15)
    pipes = ((1.0, .35), (1.35, .85))
    facade(m, (W, N), (E, N), mid, FLOOR, HIGH, far, pipes)
    facade(m, (W, -17), (W, N), mid, FLOOR, HIGH, far, pipes[:1])
    facade(m, (W, -26.6), (W, -17), mid, FLOOR, MIDDLE, far, pipes[:1])
    facade(m, (W, S), (W, -26.6), mid, FLOOR, LOW, far, pipes[:1])
    facade(m, (E, -26.4), (E, N), mid, FLOOR, HIGH, far, pipes[:1])
    facade(m, (E, S), (E, -26.4), mid, FLOOR, MIDDLE, far, pipes[:1])
    facade(m, (W, S), (-4.9, S), mid, FLOOR, LOW, far, pipes[:1])
    if not far:
        facade(m, (18, S), (E, S), mid, FLOOR, LOW, far)
    facade(m, (5, S), (E, S), mid, FLOOR if far else LOW, MIDDLE, far)
    # The walls between the steps.
    facade(m, (W, -17), (-7.5, -17), (0, 0), MIDDLE, HIGH, far)
    facade(m, (W, -26.6), (-7.5, -26.6), (0, 0), LOW, MIDDLE, far)
    facade(m, (7.5, -26.4), (E, -26.4), (9, 0), MIDDLE, HIGH, far)
    facade(m, (5, S), (5, AXIS), (15, -40), LOW, MIDDLE, far)
    o = .4
    roofs = (([(W - o, -17), (E + o, -17), (E + o, N + o), (W - o, N + o)], HIGH, "dark"),
             ([(7.5, -26.4 - o), (E + o, -26.4 - o), (E + o, -17), (7.5, -17)], HIGH, "dark"),
             ([(W - o, -26.6 - o), (-6, -26.6 - o), (-6, -17), (W - o, -17)], MIDDLE, "concrete"),
             ([(5, S - o), (E + o, S - o), (E + o, -26.4), (5, -26.4)], MIDDLE, "concrete"),
             ([(W - o, S - o), (5, S - o), (5, -26.6), (W - o, -26.6)], LOW, "concrete"))
    for plan, z, top in roofs:
        plan = [at(*p) for p in plan]
        m.prism("concrete", plan, z - .1, z + .25, top)
    # The ground floor stands back behind the columns.
    m.prism("glass", ring(W + 2, S + 2, E - 2, N - 2), BASE, FLOOR)
    c = [P(*p, FLOOR) for p in ((W, S), (E, S), (E, N), (W, N))]
    m.add("concrete", [[c[2], c[1], c[0]], [c[3], c[2], c[0]]])
    if far:
        return
    for v in np.arange(11.2, S, -10.8):
        for u in (W - .75, E + .75):
            top = HIGH if v > (-17 if u < 0 else -26) else MIDDLE if u > 0 or v > -26.6 else LOW
            if u > 0 and -16.4 < v < 3:
                top = HIGH - .5
            column(m, u, v, top)
    for u in (-22, -5.4, 5.4, 16.2):
        column(m, u, N + .75, HIGH)
    for u in (-22, -11.5):
        column(m, u, S - .75, LOW)
    for a, b, inside in (((W + 2, N - 2), (E - 2, N - 2), (0, 0)), ((E - 2, S + 2), (E - 2, N - 2), (0, 0)), ((W + 2, S + 2), (W + 2, N - 2), (0, 0))):
        f = wall(m, a, b, inside)
        flat(f, "dark", 0, f.length, 2.9, FLOOR, .06)
        for x in np.arange(.2, f.length, 2.7):
            flat(f, "dark", x, x + .16, BASE, 2.9, .06)


def machines(m, far):
    """What stands on the main roof: the two thick ducts beside the barrel, cooling towers, boxes and pipes. Photo 00."""
    n, z = 5 if far else 10, 73.4
    for q, start in ((-1, 6.4), (1, 3)):
        u = q * 10.2
        line = bend([P(u, start, HIGH + 1), P(u, start, z), P(u, -30.5, z), P(q * 7.6, -32, z)], 1.6, 1 if far else 3)
        tube(m, "steel", line, 1.05, n, 0 if far else 3.2)
        if not far:
            for v in np.arange(-26, 1, 5.2):
                tube(m, "steel", [P(u, v, z), P(q * 7, v, z + .3)], .55, 8)
                m.prism("dark", ring(u - .3, v - 2.8, u + .3, v - 2.4), HIGH, z - .9)
    if far:
        m.prism("steel", ring(-7, 2.2, 7, 6.2), HIGH, 74.2, "dark")
    for u in (-5, 0, 5) if not far else ():
        m.prism("steel", disc(u, 4.2, 2.1, 14), HIGH, 74.2, "dark")
        if not far:
            for t in np.arange(4) * np.pi / 4:
                a = np.array([np.cos(t), np.sin(t)]) * 2.1
                bar(m, "steel", P(u - a[0], 4.2 - a[1], 74.4), P(u + a[0], 4.2 + a[1], 74.4), .14)
    m.prism("panel", ring(-14.6, 3.6, -11.6, 7.2), HIGH, 71.4)
    if far:
        return
    m.prism("panel", ring(-15.4, -3.5, -11.8, 1.4), HIGH, 71)
    m.prism("panel", ring(13, 7.8, 18, 9.8), HIGH, 69)
    for u in np.arange(-6.6, 7, 2.2):
        tube(m, "steel", [P(u, 8.2, 68.4), P(u + 1.7, 8.2, 68.4)], .8, 8)
    for k in range(3):
        d = 1.1 * k
        line = [P(-19 + d, -10, 67.9), P(-19 + d, 12.6 - d, 67.9), P(16 - d, 12.6 - d, 67.9), P(16 - d, -20, 67.9)]
        tube(m, "steel", bend(line, 1, 2), .24, 6)
    for u in (12.5, 14, 15.5):
        tube(m, "steel", bend([P(21, -8 + u / 4, 72.5), P(u + 3, -8 + u / 4, 72.5), P(u + 3, -8 + u / 4, HIGH)], .8, 2), .36, 6)
    rail(m, [(W, -17), (W, N), (E, N), (E, -26.4), (8, -26.4)], HIGH + .2)
    rail(m, [(W, -26.6), (W, -17)], MIDDLE + .2), rail(m, [(E, -26.4), (E, S), (5, S), (5, AXIS - 1)], MIDDLE + .2)
    rail(m, [(-5, S), (W, S), (W, -26.6)], LOW + .2)
    m.prism("panel", ring(-20, -43, -16.5, -39), LOW, LOW + 1.4), m.prism("panel", ring(14, -44, 18, -39), MIDDLE, MIDDLE + 1.6)


def atrium(m, far):
    """The barrel of glass with its white lattice, and the tall glass wall to the south. Photos 00, 01 and 07."""
    r, v1 = BARREL, 1.4
    n = 6 if far else 12
    t = np.linspace(0, np.pi, n + 1)
    arc = lambda q, v: [P(q * np.cos(a), v, SPRING + q * np.sin(a)) for a in t]
    a, b = np.array(arc(r, AXIS)), np.array(arc(r, v1))
    m.add("glass", ribbon(a, b))
    for points, q in ((a, 1), (b, -1)):
        middle = P(0, AXIS if q > 0 else v1, SPRING)
        m.add("glass", [[middle, x, y][::q] for x, y in zip(points[:-1], points[1:])])
    m.prism("glass", ring(-r, AXIS, r, -26), LOW - 1, SPRING), m.prism("glass", ring(-r, -26, r, v1), MIDDLE - 1, SPRING)
    south = wall(m, (-r, AXIS), (r, AXIS), (0, 0))
    top = r + 1.0
    if far:
        for v in np.linspace(AXIS + .3, v1 - .3, 7):
            m.add("white", ribbon(arc(r + .5, v - .35), arc(r + .5, v + .35)))
            for u in (-1, 1):
                low = HIGH if v > (-17 if u < 0 else -26) else MIDDLE if u > 0 or v > -26.6 else LOW
                if low == HIGH:
                    continue
                f = wall(m, (u * r, AXIS), (u * r, v1), (0, 0))
                flat(f, "white", v - AXIS - .25, v - AXIS + .25, low, SPRING, .3)
        for x in (0, 3.4, 5.9, 7.9, 10.4, 2 * r):
            flat(south, "white", max(0, x - .18), min(2 * r, x + .18), LOW, SPRING, .3)
        for z in (44.5, 49, 53.5, 57, 61.5, 66, 70.2):
            flat(south, "white", 0, 2 * r, z - .2, z + .2 + .4 * (z in (57, 70.2)), .32)
        for k in np.linspace(0, np.pi, 7)[1:-1]:
            shape = s.LineString([(r, SPRING), (r + r * np.cos(k), SPRING + r * np.sin(k))]).buffer(.16, cap_style="flat")
            south.relief("white", shape, .3, .3, "none")
        rim = s.Polygon([(r + top * np.cos(k), SPRING + top * np.sin(k)) for k in t] + [(r + r * .97 * np.cos(k), SPRING + r * .97 * np.sin(k)) for k in t[::-1]])
        south.relief("white", rim, .3, .3, "none")
        return
    # Ribs: an outer arch, an inner one on the glass and a zigzag between them.
    ribs = np.linspace(AXIS, v1, 17)
    for number, v in enumerate(ribs):
        outer, inner = arc(top, v), arc(r + .06, v)
        tube(m, "white", outer, .09, 4)
        for k in range(n) if number % 2 == 0 else ():
            x, y = (outer[k], inner[k + 1]) if k % 2 else (inner[k], outer[k + 1])
            bar(m, "white", x, y, .1)
        m.add("white", ribbon(arc(r + .04, v - .08), arc(r + .04, v + .08)))
        for q in (-1, 1):
            low = HIGH if v > (-17 if q < 0 else -26) else MIDDLE if q > 0 or v > -26.6 else LOW
            bar(m, "white", P(q * top, v, low), P(q * top, v, SPRING), .16)
            steps = np.arange(SPRING, low - .1, -(SPRING - low) / max(1, round((SPRING - low) / 2.25)))
            for k, (z, y) in enumerate(zip(steps, steps[1:])) if number % 2 == 0 else ():
                x0, x1 = (top, r) if k % 2 else (r, top)
                bar(m, "white", P(q * x0, v, z), P(q * x1, v, y), .1)
    for a_ in np.linspace(0, np.pi, 11):
        bar(m, "white", P(top * np.cos(a_), AXIS, SPRING + top * np.sin(a_)), P(top * np.cos(a_), v1, SPRING + top * np.sin(a_)), .13)
    for q in (-1, 1):
        for z in np.arange(SPRING - 2.25, LOW + 1, -2.25):
            start = v1 if z > HIGH else (-17 if q < 0 else -26.4) if z > MIDDLE else -26.6
            if z < MIDDLE and q > 0:
                continue
            bar(m, "white", P(q * top, start, z), P(q * top, AXIS, z), .12)
    # The south wall: posts, bars, a mast in the middle, two trusses and a fan in the arch.
    d = .9
    for x in (0, 1.7, 3.7, 5.8, 8, 10.1, 12.1, 2 * r):
        south.box("white", x - .09, x + .09, LOW, SPRING, d - .1, d + .1, (0, 1))
        flat(south, "white", max(0, x - .06), min(2 * r, x + .06), LOW, SPRING, .04)
    for z in np.arange(LOW + 1.5, SPRING - 1, 2.25):
        south.box("white", 0, 2 * r, z - .07, z + .07, d - .08, d + .08, (3, 5))
        bar(m, "white", south.at(5.8, z, d), south.at(8, z + 2.25, d), .12), bar(m, "white", south.at(8, z, d), south.at(5.8, z + 2.25, d), .12)
    for z in (55.6, SPRING - 1.9):
        for h in (0, 1.9):
            south.box("white", -.9, 2 * r + .9, z + h - .13, z + h + .13, d - .13, d + .3, (3, 5))
        for k in range(14):
            x = 2 * r * k / 14
            bar(m, "white", south.at(x, z + 1.9 * (k % 2), d + .1), south.at(x + 2 * r / 14, z + 1.9 * (1 - k % 2), d + .1), .14)
    for v, f in ((AXIS, south), (v1, wall(m, (-r, v1), (r, v1), (0, 0)))):
        spot = lambda q, a_: f.at(r + q * np.cos(a_), SPRING + q * np.sin(a_), d)
        for k in np.linspace(0, np.pi, 11)[1:-1]:
            bar(m, "white", spot(.6, k), spot(top, k), .2)
        for q in (top, r - .3, 4.2):
            tube(m, "white", [spot(q, a_) for a_ in t], .1 if q < top else .13, 4)
        for k in range(20):
            x, y = np.pi * k / 20, np.pi * (k + 1) / 20
            bar(m, "white", spot(top if k % 2 else r - .3, x), spot(r - .3 if k % 2 else top, y), .1)


# The service towers

def stair(m, c, back, top, count, far, length=9, hidden=-1):
    """A stack of steel drums, one for each landing, with a sloping box for the flight behind it. Photos 03, 08 and 11.
    hidden is the side that faces its tower, on the left (1) or right (-1) of back. The far file has no gaps there."""
    r, high = 2.35, 3.15
    back = np.asarray(back, float)
    side = np.array([-back[1], back[0]])
    low = top - STOREY * (count - 1) - high
    if far:
        turn = np.linspace(np.pi / 2, 3 * np.pi / 2, 4)
        plan = lambda q: [at(*(np.asarray(c) + back * x + side * y)) for x, y in
                          [(length, -q), (length, q)] + [(q * np.cos(k), q * np.sin(k)) for k in turn]]
        slab(m, "steel", plan(r), low, top)
        round_ = plan(r + .05)
        for k in range(1, count):
            z = top - STOREY * k
            if z < 15:
                break               # Nobody sees the lowest gaps from afar.
            for i, (a, b) in enumerate(zip(round_[1:], round_[2:] + round_[:1])):
                if i == (0 if hidden > 0 else 4):
                    continue
                a, b = [np.array([p[0], 0, -p[1]]) for p in (a, b)]
                quad = [a + [0, z, 0], b + [0, z, 0], b + [0, z + 1.35, 0], a + [0, z + 1.35, 0]]
                m.add("dark", [[quad[0], quad[1], quad[2]], [quad[0], quad[2], quad[3]]])
    else:
        turn = np.linspace(np.pi / 2, 3 * np.pi / 2, 11)
        drum = [at(*(np.asarray(c) + back * x + side * y)) for x, y in [(1.7, -r), (1.7, r)] + [(r * np.cos(a), r * np.sin(a)) for a in turn]]
        for k in range(count):
            z = top - STOREY * k
            slab(m, "steel", drum, z - high, z, "dark")
            if k:
                box(m, "steel", c, back, 1.5, 6, r - .12, z - high, z, STOREY / 2, (3, 5))
                if length > 6.5:
                    box(m, "steel", c, back, 6, length, r - .12, z - high + STOREY / 2, z + STOREY / 2, 0, (5,))
            # The concrete arm under each landing.
            box(m, "concrete", c, back, -1.7, 1.6, .3, z - high - .45, z - high, 0, (1,))
        core = [at(*(np.asarray(c) + back * x + side * y)) for x, y in ((-.5, -1.35), (length - .4, -1.35), (length - .4, 1.35), (-.5, 1.35))]
        m.prism("dark", core, low, top - .3, "steel")
        tube(m, "concrete", [P(*c, low - 3), P(*c, top)], .5, 6)
    m.prism("concrete", disc(*c, .55, 4 if far else 10), BASE, low)


def spiral(m, u, v, z0, z1, far):
    """The open spiral stair up to a roof."""
    if far:
        return
    tube(m, "dark", [P(u, v, z0), P(u, v, z1 + 1.6)], .13, 5)
    steps = int((z1 - z0) / 3 * 8)
    t = np.arange(steps + 1) * 2 * np.pi / 8
    z = np.linspace(z0, z1, steps + 1)
    for k in range(steps):
        a, b = [P(u + 1.05 * np.cos(x), v + 1.05 * np.sin(x), 0) for x in t[k:k + 2]]
        o, y0, y1 = P(u, v, 0), np.array([0, z[k], 0]), np.array([0, z[k + 1], 0])
        up = np.array([0, .3, 0])
        m.add("dark", [[a + y0 + up, b + y1 + up, o + y0 + up], [o + y0, b + y1, a + y0],
                        [a + y0, b + y1, b + y1 + up], [a + y0, b + y1 + up, a + y0 + up]])


def capsules(m, u0, v0, u1, v1, top, count, looks, far):
    """A stack of pale steel boxes with round windows: the toilets. looks lists the ways that the windows face."""
    high = 3.2
    low = top - STOREY * (count - 1) - high
    c = ((u0 + u1) / 2, (v0 + v1) / 2)
    faces = {"n": ((u0, v1), (u1, v1)), "s": ((u0, v0), (u1, v0)), "e": ((u1, v0), (u1, v1)), "w": ((u0, v0), (u0, v1))}
    if far:
        slab(m, "steel", ring(u0, v0, u1, v1), low, top, "dark")
        f = wall(m, *faces[looks[0]], c)
        for k in range(1, count):
            flat(f, "dark", 0, f.length, top - STOREY * k, top - STOREY * k + 1.3, .05)
        return
    m.prism("dark", ring(u0 + .5, v0 + .5, u1 - .5, v1 - .5), low, top)
    for k in range(count):
        z = top - STOREY * k
        slab(m, "steel", ring(u0, v0, u1, v1), z - high, z, "dark")
        for look in looks:
            f = wall(m, *faces[look], c)
            for q, name, d in ((.62, "dark", .03), (.5, "glass", .05)):
                f.relief(name, s.Point(f.length / 2, z - 1.45).buffer(q, quad_segs=2), d, d, "none")
            for x in (f.length * .25, f.length * .75):
                flat(f, "dark", x - .05, x + .05, z - high, z, .02)


def corrugated(m, f, z0, z1, pitch=1, deep=.16):
    """A wall of folded steel."""
    n = 2 * max(1, round(f.length / pitch))
    x = np.linspace(0, f.length, n + 1)
    d = np.where(np.arange(n + 1) % 2, deep, 0)
    low, high = (np.array([f.at(a, z, b) for a, b in zip(x, d)]) for z in (z0, z1))
    t = np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)])
    m.add("panel", t[:, ::-1] if f.flip else t)


def plant(m, u0, v0, u1, v1, z0, z1, far, shaft, open_=""):
    """The plant room on top of a tower: three storeys of folded steel over a deep concrete frame. shaft is the plan of
    the tower under it, and open_ lists the sides with platforms in front."""
    slab(m, "panel", ring(u0, v0, u1, v1), z0 + 1.2, z1, "dark", "pale")
    slab(m, "concrete", ring(u0 + .1, v0 + .1, u1 - .1, v1 - .1), z0, z0 + 1.2, "dark")
    c = ((u0 + u1) / 2, (v0 + v1) / 2)
    storey = (z1 - z0 - 1.2) / 3
    for look, a, b in (("s", (u0, v0), (u1, v0)), ("n", (u0, v1), (u1, v1)), ("w", (u0, v0), (u0, v1)), ("e", (u1, v0), (u1, v1))):
        f = wall(m, a, b, c)
        for k in range(3):
            z = z0 + 1.2 + storey * k
            if far:
                if k:
                    flat(f, "dark", 0, f.length, z - .25, z + .25, .05)
                continue
            corrugated(m, f, z + .3, z + storey - .3)
            f.box("panel", -.15, f.length + .15, z - .05, z + .32, 0, .24)
            flat(f, "dark", 0, f.length, z + storey - .3, z + storey - .1, .03)
            if look in open_:
                # A platform with a rail on every storey.
                f.box("dark", .3, f.length - .3, z - .2, z, .1, 1.5)
                for h in (.6, 1.1):
                    bar(m, "steel", f.at(.3, z + h, 1.45), f.at(f.length - .3, z + h, 1.45), .1)
                for x in np.arange(.4, f.length, 3.6):
                    bar(m, "steel", f.at(x, z, 1.45), f.at(x, z + 1.1, 1.45), .1)
        if not far:
            f.box("panel", -.15, f.length + .15, z1 - .3, z1 + .12, -.1, .24)
    if far:
        return
    # Struts from the tower to the edges of the plant room.
    a0, b0, a1, b1 = shaft
    for q, edge, foot in ((-1, u0, a0), (1, u1, a1)):
        if abs(edge - foot) > 1.2:
            for v in (max(v0, b0) + .5, min(v1, b1) - .5):
                m.beam("concrete", P(edge, v, z0 + .1), P(foot, v, z0 - abs(edge - foot) - 1.2), .5, .5, P(0, 1, 0) - P(0, 0, 0))
    for q, edge, foot in ((-1, v0, b0), (1, v1, b1)):
        if abs(edge - foot) > 1.2:
            for u in (max(u0, a0) + .5, min(u1, a1) - .5):
                m.beam("concrete", P(u, edge, z0 + .1), P(u, foot, z0 - abs(edge - foot) - 1.2), .5, .5, P(1, 0, 0) - P(0, 0, 0))


def shaft(m, u0, v0, u1, v1, top, lifts, braces, hidden, far):
    """The body of a tower: dark, with concrete columns at the corners. lifts lists sides with the rails of glass lifts, and
    braces the sides with a frame of diagonals. The hidden side faces the glass block."""
    m.prism("dark", ring(u0, v0, u1, v1), BASE, top)
    c = ((u0 + u1) / 2, (v0 + v1) / 2)
    if far:
        a, b = {"s": ((u0, v0), (u1, v0)), "e": ((u1, v0), (u1, v1)), "w": ((u0, v0), (u0, v1))}[lifts]
        f = wall(m, a, b, c)
        flat(f, "glass", 0, f.length, 0, top, .05)
        for x in (.5, f.length / 2, f.length - .5):
            flat(f, "concrete", x - .5, x + .5, 0, top, .1)
        return
    for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1)):
        column(m, u, v, top, .48, BASE, False)
    faces = {"n": ((u0, v1), (u1, v1)), "s": ((u0, v0), (u1, v0)), "e": ((u1, v0), (u1, v1)), "w": ((u0, v0), (u0, v1))}
    for look, (a, b) in faces.items():
        if look == hidden:
            continue
        f = wall(m, a, b, c)
        w = f.length
        if look in lifts:
            flat(f, "glass", .5, w - .5, .3, top - 1, .05)
            n = max(2, round(w / 2.6))
            for k in range(n + 1):
                x = .6 + (w - 1.2) * k / n
                for e in (-.2, .2):
                    f.box("steel", x + e - .07, x + e + .07, .3, top, .05, .5, (0, 1, 4))
            for z in np.arange(FLOOR, top - 1, STOREY):
                f.box("concrete", .4, w - .4, z - .35, z, .05, .35, (3, 5, 4))
                for k in range(n):
                    a_, b_ = (.6 + (w - 1.2) * (k + q) / n for q in (.18, .82))
                    flat(f, "pale", a_, b_, z + .2, z + 1.5, .08)
            # One car stands in each second shaft.
            for k in range(0, n, 2):
                a_, b_ = (.6 + (w - 1.2) * (k + q) / n for q in (.17, .83))
                f.box("steel", a_, b_, 17 + 11 * k, 20 + 11 * k, 0, .95)
        elif look in braces:
            for z in np.arange(FLOOR, top - 1, STOREY):
                f.box("concrete", .3, w - .3, z - .6, z, 0, .35, (3, 5, 4))
            for k, z in enumerate(np.arange(FLOOR - STOREY, top - 5, STOREY)):
                x0, x1 = (.4, w - .4) if k % 2 else (w - .4, .4)
                m.beam("concrete", f.at(x0, z + .1, .15), f.at(x1, z + STOREY - .5, .15), .42, .3, f.normal)
        else:
            for z in np.arange(FLOOR, top - 1, STOREY):
                f.box("concrete", .3, w - .3, z - .35, z, 0, .25, (3, 5, 4))


def duct(m, points, r, far, round_=1.3):
    """A thick round duct with joints. It runs up a tower and turns into the plant room."""
    if far:
        # Only the thick ones, without the elbow at their foot.
        if r > .6:
            tube(m, "steel", points[1:], r, 4)
    else:
        small = r < .5
        tube(m, "steel", bend(points, round_, 2 if small else 3), r, 6 if small else 8, 0 if small else 5.6)


def crane(m, u, v, z, turn, far, length=12, high=5):
    """A bright blue crane for the window cleaners. turn is the way of its arm in degrees from u to v."""
    along = np.array([np.cos(np.radians(turn)), np.sin(np.radians(turn))])
    side = np.array([-along[1], along[0]])
    c = np.array([u, v], float)
    spot = lambda x, y, h: P(*(c + along * x + side * y), z + h)
    if far:
        box(m, "blue", c, along, -.6, .6, .6, z, z + high - .4, 0, (0, 1))
        box(m, "blue", c, along, -4, length, .45, z + high - .4, z + high + .6)
        return
    m.prism("steel", disc(u, v, .95, 8), z, z + 1.1)
    m.prism("blue", disc(u, v, .6, 8), z + 1.1, z + high - 1.8)
    box(m, "blue", c, along, -.85, .85, .75, z + high - 2, z + high - .3)
    box(m, "blue", c, along, -4.6, -3.2, .7, z + high - .9, z + high + .5)
    # The arm is a truss with three chords.
    a, b, w, h = -3.4, length, .6, 1.15
    chords = [lambda x: spot(x, -w, high), lambda x: spot(x, w, high), lambda x: spot(x, 0, high + h * (1 if x < length - 2 else .45))]
    for k, f in enumerate(chords):
        tube(m, "blue", [f(a), f(b - 2.01), f(b)], .12, 4)
    x = np.linspace(a, b, round((b - a) / 2) + 1)
    for k, (p, q) in enumerate(zip(x, x[1:])):
        for i, j in ((0, 1), (1, 2), (2, 0)):
            bar(m, "blue", chords[i if k % 2 else j](p), chords[j if k % 2 else i](q), .13)
    box(m, "blue", c, along, length - .5, length + .5, .75, z + high - .7, z + high + .1)


def head(m, u0, v0, u1, v1, top, far):
    """A plain concrete shaft with a round platform for a crane on its top."""
    m.prism("concrete", ring(u0, v0, u1, v1), BASE, top)
    c = ((u0 + u1) / 2, (v0 + v1) / 2)
    if not far:
        slab(m, "concrete", disc(*c, 2.6, 14), top, top + .35)
        r = [(c[0] + 2.5 * np.cos(a), c[1] + 2.5 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 13)]
        for a, b in zip(r, r[1:]):
            bar(m, "steel", P(*a, top + 1.4), P(*b, top + 1.4), .1)
            bar(m, "steel", P(*a, top + .3), P(*a, top + 1.4), .1)
        f = wall(m, (u0, v1), (u1, v1), c) if v0 > 0 else wall(m, (u0, v0), (u1, v0), c)
        for z in np.arange(FLOOR, top, STOREY):
            flat(f, "dark", 0, f.length, z - .06, z + .06, .02)


def north_east(m, far):
    """The highest tower, at the corner of Leadenhall Street and Lime Street. Photos 03, 08 and 11."""
    body = (10.2, 18, 19, 33.4)
    shaft(m, *body, 70.6, "w", "n", "s", far)
    plant(m, 8.7, 23.2, 20.3, 34.8, 70.5, 87, far, body, "n")
    stair(m, (22.4, 35.4), (0, -1), 65.6, 13, far, 11)
    spiral(m, 21.4, 34.6, 65.4, 88, far)
    if not far:
        # The mast of steel beside the ducts, a round landing under the drums and its stairs.
        for u in (11.4, 12.6):
            for v in (34.2, 35.2):
                bar(m, "steel", P(u, v, 0), P(u, v, 70), .2)
        for k, z in enumerate(np.arange(0, 69, 3)):
            for v in (34.2, 35.2):
                bar(m, "steel", P(11.4 if k % 2 else 12.6, v, z), P(12.6 if k % 2 else 11.4, v, z + 3), .12)
        slab(m, "concrete", disc(22.4, 35.4, 2.5, 14), 4.6, 5)
        for h in (5.5, 6, 6.4):
            tube(m, "steel", [P(22.4 + 2.5 * np.cos(a), 35.4 + 2.5 * np.sin(a), h) for a in np.linspace(-.6, np.pi + .6, 11)], .05, 4)
        box(m, "steel", (22.4, 27), (0, 1), 0, 6.4, 1, -.6, -.1, 5)
        for q in (-1, 1):
            bar(m, "steel", P(22.4 + q, 27, 1), P(22.4 + q, 33.4, 6), .1)
        for k in range(6):
            tube(m, "dark", [P(25.2, 21.2 + k * .62, BASE), P(25.2, 21.2 + k * .62, 60)], .2, 6)
    duct(m, [P(18.2, 32, 9.6), P(15.4, 36.3, 9.6), P(15.4, 36.3, 84.8), P(17.4, 34.5, 84.8)], .85, far)
    duct(m, [P(13.7, 33, 11), P(13.7, 36.1, 11), P(13.7, 36.1, 80.4), P(13.7, 34.5, 80.4)], .65, far)
    duct(m, [P(17.2, 33, 27), P(17.2, 36.1, 27), P(17.2, 36.1, 75.2), P(19.4, 35.6, 77), P(19.4, 34.5, 77)], .55, far)
    for k, (u, v) in enumerate(((5.5, 22.1), (6.7, 22.1), (5.5, 23.3), (6.7, 23.3))):
        if far and k:
            continue
        tube(m, "steel", [P(u, v, BASE), P(u, v, 88.6)], .9 if far else .45, 4 if far else 8, 0 if far else 4.5)
        m.add("dark", [[P(u + .4, v - .3, 88.6), P(u, v + .5, 88.6), P(u - .4, v - .3, 88.6)]])
    if not far:
        tube(m, "dark", [P(6.1 + 1.7 * np.cos(a), 22.7 + 1.7 * np.sin(a), 66) for a in np.linspace(0, 2 * np.pi, 13)], .14, 5)
        bar(m, "dark", P(6.1, 21, 66), P(6.1, N, 66), .3), bar(m, "dark", P(7.8, 22.7, 66), P(10.2, 22.7, 66), .3)
    crane(m, 14.2, 28.6, 87, -75, far)


def east(m, far):
    """The tower in the middle of Lime Street. Photos 00, 03 and 07."""
    body = (24.6, -15.2, 33.2, -3.4)
    shaft(m, *body, 70.6, "e", "s", "w", far)
    plant(m, 21, -16.2, 34.8, -3.2, 70.5, 87, far, body, "n")
    stair(m, (28.9, 6.2), (0, -1), 65.6, 14, far, 8.6)
    m.prism("concrete", ring(30.4, -3, 32.2, .8), BASE, 88.4)
    spiral(m, 28.6, .9, 65.4, 88, far)
    for u, r, z, to in ((26.2, .6, 84, 23.4), (28, .85, 82, 32.4), (30, .65, 78.6, 33)):
        duct(m, [P(u, -15, 10), P(u, -17.3, 10), P(u, -17.3, z - 1.6), P(to, -17.2, z), P(to, -16, z)], r, far)
    duct(m, [P(33, -8, 9), P(35.9, -8, 9), P(35.9, -8, 84), P(34.4, -8, 84)], .7, far)
    capsules(m, 23.4, 9.2, 27.2, 14, 63.2, 12, "ne", far)
    if not far:
        for u in (25.4, 26.6):
            duct(m, [P(u - 2, 15, 9), P(u, 15, 9), P(u, 15, 63.6), P(u, 14, 63.6)], .34, False, .7)
    crane(m, 28.4, -8, 87, -40, far)


def west(m, far):
    """The tower behind the old front. Photos 00, 01 and 08."""
    body = (-35.4, -9.6, -26, 2.2)
    shaft(m, *body, 70.6, "s", "w", "e", far)
    plant(m, -37.4, -10.8, -24.8, 3.2, 70.5, 87, far, body, "w")
    stair(m, (-36.2, 6.2), (1, 0), 64.6, 13, far, 6.4)
    capsules(m, -29.4, 4, -25.6, 8, 64, 13, "n", far)
    spiral(m, -38.6, 3.6, 64.4, 88, far)
    duct(m, [P(-36, -1.4, 34), P(-39.6, -1.4, 34), P(-39.6, -1.4, 84.6), P(-37.2, -1.4, 84.6)], .85, far)
    duct(m, [P(-36, -6.4, 34), P(-39.2, -6.4, 34), P(-39.2, -6.4, 78), P(-37.2, -6.4, 78)], .7, far)
    if not far:
        for k in range(8):
            tube(m, "steel", bend([P(-38.8, -8.8, 36.5 + STOREY * k), P(-38.8, -2.6, 36.5 + STOREY * k), P(-36, -2.6, 36.5 + STOREY * k)], .7, 2), .22, 5)
        duct(m, [P(-29.9, 3, 9), P(-29.9, 8.4, 9), P(-29.9, 8.4, 63), P(-29.9, 6, 63)], .3, False, .7)
    crane(m, -32, -3, 87, 160, far)


def south_east(m, far):
    """The lower tower in the south of Lime Street. Photos 01, 04, 05, 07 and 09."""
    body = (9.2, -63, 18, -53)
    shaft(m, *body, 57.4, "s", "e", "n", far)
    plant(m, 7.8, -64.6, 20.2, -53.2, 57.2, 73.3, far, body, "s")
    stair(m, (21.3, -63.5), (0, 1), 52.2, 11, far, 6.2, 1)
    capsules(m, 21.4, -57, 25.4, -53.4, 52, 11, "e", far)
    spiral(m, 21, -63.4, 52.2, 74.4, far)
    duct(m, [P(14.9, -62, 10), P(14.9, -65.6, 10), P(14.9, -65.6, 70.4), P(17, -65.4, 71.8), P(17, -64.4, 71.8)], .8, far)
    duct(m, [P(13.2, -62, 11), P(13.2, -65.4, 11), P(13.2, -65.4, 67), P(13.2, -64.2, 67)], .6, far)
    duct(m, [P(16.5, -62, 12), P(16.5, -65.4, 12), P(16.5, -65.4, 61), P(19.6, -65.3, 63.4), P(19.6, -64.3, 63.4)], .5, far)
    crane(m, 15.6, -59, 73.3, 12, far)


def stairs(m, far):
    """The two towers with stairs only: in the north-west and the south-west, each with a plain shaft for a goods lift."""
    stair(m, (-11.2, 24.5), (0, -1), 65.8, 14, far, 7.2)
    head(m, -19.2, 17.4, -15.8, 21.2, 75.4, far)
    crane(m, -17.5, 19.3, 75.7, 165, far, 11, 4)
    stair(m, (-19.2, -60.4), (0, 1), 40, 8, far, 7)
    head(m, -16.4, -57, -13, -53.4, 46, far)
    crane(m, -14.7, -55.2, 46.3, 140, far, 9, 4)
    if far:
        return
    slab(m, "concrete", ring(-16, 17, -9, 21.8), 65.4, 65.8)
    rail(m, [(-9, 17), (-9, 21.8), (-15.6, 21.8)], 65.8)
    spiral(m, -13.6, 20.4, 65.8, 75.4, False)
    slab(m, "dark", ring(-16.6, 19.6, -13, 20.6), 75.1, 75.4)
    slab(m, "concrete", ring(-21.4, -57, -13, -53), 39.8, 40.2)
    spiral(m, -17.6, -56.6, 40.2, 46, False)


def capsule_block(m, far):
    """The rooms with pairs of round windows over an open braced frame, in Leadenhall Place. Photos 05 and 09."""
    u0, u1, v0, low = -4.9, 7.6, -62.2, 8.5
    c = (1, -57)
    slab(m, "panel", ring(u0, v0, u1, S), low, LOW, "dark")
    m.prism("concrete", ring(u0 - .1, v0 - .1, u1 + .1, S), LOW, LOW + .3)
    for a, b, windows in (((u0, v0), (u1, v0), (2.4, 5)), ((u0, v0), (u0, S), (4.4, 7))):
        f = wall(m, a, b, c)
        for z in np.arange(low, LOW + 1, STOREY):
            if far:
                flat(f, "dark", 0, f.length, z - .35, z + .35, .05)
                continue
            f.box("concrete", -.1, f.length + .1, z - .45, z, 0, .2)
            flat(f, "dark", 0, f.length, z, z + .25, .06)
            if z > LOW - 1:
                continue
            for x in windows:
                shape = lambda q: s.affinity.scale(s.Point(x, z + 2.4).buffer(q, quad_segs=2), 1.15, 1)
                f.relief("dark", shape(.78), .03, .03, "none"), f.relief("glass", shape(.66), .05, .05, "none")
        if not far:
            for x in np.arange(1.35, f.length, 1.25):
                flat(f, "dark", x - .05, x + .05, low, LOW, .02)
            # The frame at the foot.
            f.box("concrete", 0, f.length, 3.6, 4.4, -.4, .1)
            half = f.length / 2
            for x0, x1 in ((.2, half), (f.length - .2, half)):
                m.beam("concrete", f.at(x0, 3.8, -.15), f.at(x1, .2, -.15), .5, .5, f.normal)
    for u, v in ((u0, v0), (u1, v0), (u0, S - .4)):
        if not far:
            column(m, u, v, LOW, .6)
    m.prism("dark", ring(u0 + 2.5, v0 + 2.5, u1 - .5, S), BASE, low)


def canopy(m, far):
    """The glass barrel over the entrance in Lime Street, hung from white trusses. Photo 03."""
    u0, u1, v, r = 22.5, 32, 11.4, 2.3
    t = np.linspace(0, np.pi, 4 if far else 8)
    line = lambda u, q=r: [P(u, v + q * np.cos(a), 5 + 1.35 * q * np.sin(a)) for a in t]
    a, b = np.array(line(u0)), np.array(line(u1))
    skin = ribbon(a, b)[:, ::-1]
    m.add("glass", skin), m.add("glass", skin[:, ::-1] - [0, .05, 0])
    for u in (26.4, 31.4) if not far else ():
        for q in (-1, 1):
            m.prism("concrete", disc(u, v + q * r, .25, 8), BASE, 5)
    if far:
        return
    for u in np.linspace(u0, u1, 6):
        tube(m, "white", line(u, r + .06), .07, 4)
    for q in (-1, 1):
        for h in (8.6, 9.5):
            tube(m, "white", [P(u0, v + q, h), P(u1 + .4, v + q, h)], .08, 4)
        for k in range(8):
            u = u0 + (u1 - u0) * k / 8
            bar(m, "white", P(u, v + q, 8.6 + .9 * (k % 2)), P(u + (u1 - u0) / 8, v + q, 8.6 + .9 * (1 - k % 2)), .1)
        for u in (24.4, 28.2, 32):
            bar(m, "white", P(u, v + q, 7.4), P(u, v + q, 8.6), .12)
        bar(m, "white", P(u0, v + q * r, 5), P(u1, v + q * r, 5), .2)


def build(far):
    m = Model(MATERIALS)
    for part in (block, machines, atrium, north_east, east, west, south_east, stairs, capsule_block, canopy):
        part(m, far)
    # The crane on the south end of the barrel and the low one on the south terrace.
    crane(m, 0, -31.5, 78.6, -8, far, 11, 3.4)
    if not far:
        crane(m, -10, -44, LOW + .2, 150, far, 6, 4)
    return m


here = Path(__file__)
build(False).save(here.with_suffix(".glb"))
build(True).save(here.with_name(here.stem + "-far.glb"))
