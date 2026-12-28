"""Canada House, on the west side of Trafalgar Square. OSM draws two houses as one building, and so does this model: the
Greek house of golden stone on the square, with a portico to the south and one to the north, and behind it the taller
house of pale stone on Cockspur Street, which steps back as it rises.

The plan is that of OSM, the roofs those of the survey. The photos give the heights of the columns and the windows,
measured against the width of the south front and of the middle block on the square."""

import sys
from pathlib import Path

import numpy as np
import shapely as s

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "admiralty-arch/models"))
from fronts import Straight, balusters, cover, face, finish, frame, moulding, window
from kit import Model

HERE = Path(__file__).parent
POINT = np.array([529912, 180440])
# x to the east, y to the north along the front to the square, h above 10 m. LEVEL is where the build puts y = 0.
ORIGIN, TURN = np.array([529940., 180430]), 16.7
LEVEL = 10.08
DEEP = -3
COLOURS = {"stone": (0x978d77, 0, .85), "trim": (0x9c927c, 0, .85), "stone:pale": (0xa39f94, 0, .85), "trim:pale": (0xa8a499, 0, .85),
           "glass": (0x56646a, 0, .1), "sash": (0xb4b5ae, 0, .6), "roof": (0x6f7375, .1, .7), "dark": (0x26282a, .1, .6)}
# Feet and tops of the great columns, the main cornice, and the parapets.
FOOT, HEAD, CORNICE = 1.6, 12.3, 14.9
# The front to the square from the south: ends, how far it stands out, the parapet, windows across, windows in a group.
SECTIONS = [(-18, -13.4, 0, 19.3, 1), (-13.4, -8.2, .9, 19.3, 1), (-8.2, -2.9, 0, 19.3, 3), (-2.9, 1.6, .9, 19.3, 1), (1.6, 16.8, 1.3, 23.8, 0),
            (16.8, 21.4, .9, 18.9, 1), (21.4, 27.5, 0, 18.9, 3), (27.5, 32.5, .9, 17.4, 1), (32.5, 37.4, 0, 17.4, 1)]
FRONT = -.6
# The porticos: ends along x, the wall behind, the front of the columns, and the number of columns.
SOUTH, NORTH = (-16.7, -4.2, -16.7, -19.2, 4), (-22.8, -2.7, 37.4, 41.7, 6)
ENTABLATURE = [(0, HEAD), (.06, HEAD), (.06, 12.85), (.12, 12.9), (.12, 13), (.02, 13.05), (.02, 13.9), (.14, 14), (.18, 14.2), (.42, 14.3), (.42, 14.6), (.5, CORNICE), (0, CORNICE + .04)]
LEDGE = [(0, HEAD), (0, 13.9), (.4, 14.4), (.4, CORNICE), (0, CORNICE + .04)]
COURT = [(-27.1, 17.7), (-22.9, 15.7), (-22.3, 9.4), (-19.8, 8.1), (-19.7, 12.7), (-12.3, 12.6), (-12.3, 16.8), (-17.7, 16.8), (-17.5, 30.1), (-25, 30.1), (-24.3, 26.4), (-28.6, 25.2)]


def tall(x, width=1.25):
    """The two great windows of a bay."""
    return [s.box(x - width / 2, 1.9, x + width / 2, 5), s.box(x - width / 2, 8.2, x + width / 2, 11.2)]


def bay(w, xs, detail, d=0, width=1.25, name="trim"):
    """Windows in a wall that stands d in front of its line."""
    out = []
    for x in xs:
        for k, hole in enumerate(tall(x, width)):
            out.append(hole)
            if not detail:
                w.relief("glass", hole, d, d + .12, "none")
                continue
            local = Straight(w.m, w.a + w.out * d, w.b + w.out * d)
            window(local, hole, .25, 2, 4)
            frame(local, name, hole, .2, .08)
            if k == 0:
                x0, _, x1, y1 = hole.bounds
                local.box(name, x0 - .35, x1 + .35, y1 + .35, y1 + .55, 0, .3, (4,))
    return out


def attic(w, s0, s1, top, xs, detail, d=0, pale=False):
    """The storey above the main cornice, with its balustrade."""
    stone, trim = ("stone:pale", "trim:pale") if pale else ("stone", "trim")
    local = Straight(w.m, w.a + w.out * d, w.b + w.out * d)
    holes = [s.box(x - .55, 15.7, x + .55, 17.6) for x in xs] if top > 18 else []
    face(local, stone, s0, s1, CORNICE, top - 1.05, holes if detail else [])
    for hole in holes:
        if detail:
            window(local, hole, .2, 2, 3, wall=stone)
        else:
            local.relief("glass", hole, 0, .12, "none")
    if detail:
        local.sweep(trim, [(0, top - 1.35), (.22, top - 1.25), (.26, top - 1.05), (0, top - 1.03)], s0, s1)
        balusters(local, trim, s0, s1, top - 1.05, top, -.15, .45, 1, 3.2)
    else:
        local.sweep(stone, [(0, top - 1.05), (0, top), (-.3, top)], s0, s1)


def great_column(m, w, x, d, detail, name="trim:pale", foot=FOOT, head=HEAD, r=.6):
    if detail:
        w.column(name, x, foot, head, r, d, "ionic", flutes=True, sides=12)
    else:
        w.lathe(name, x, d, [(r, foot), (r * .9, head)], 6)


def square_front(m, detail):
    """The long front to the square. s = 0 is its south end."""
    w = Straight(m, (FRONT, -18), (FRONT, 37.4))
    for a, b, d, top, many in SECTIONS:
        s0, s1 = a + 18, b + 18
        c = (s0 + s1) / 2
        if many:
            xs = [c + (k - (many - 1) / 2) * 1.65 for k in range(many)]
            holes = bay(w, xs, detail, d, 1.25 if many == 1 else 1.15)
            attic(w, s0, s1, top, xs[:1] if many == 1 else xs[1:2], detail, d - .1)
        else:
            # The middle block: three bays between two half columns and two pilasters.
            xs = [c - 4.1, c, c + 4.1]
            holes = bay(w, xs, detail, d, 1.4)
            for x in (c - 2.05, c + 2.05):
                great_column(m, w, x, d + .1, detail, "trim", 1.3, HEAD, .55)
            for x in (c - 6.3, c + 6.3):
                if detail:
                    w.box("trim", x - .6, x + .6, 1.3, HEAD - .7, d, d + .16, (4,))
                    w.box("trim", x - .7, x + .7, HEAD - .7, HEAD, d, d + .26, (4,))
            local = Straight(m, w.a + w.out * (d - .3), w.b + w.out * (d - .3))
            upper = [s.box(x - .7, 15.8, x + .7, 18.4) for x in xs]
            face(local, "stone", s0, s1, CORNICE, top - 1.05, upper if detail else [])
            for hole in upper:
                if detail:
                    window(local, hole, .2, 2, 4)
                    frame(local, "trim", hole, .18, .07)
                else:
                    local.relief("glass", hole, 0, .12, "none")
            if detail:
                for x in (s0 + 1.5, s1 - 1.5):
                    local.box("trim", x - 1.4, x + 1.4, CORNICE, 19.2, 0, .18, (4,))
                local.sweep("trim", [(0, 19.2), (.3, 19.35), (.36, 19.6), (0, 19.62)], s0, s1)
                local.sweep("trim", [(0, 22.3), (.25, 22.4), (.3, 22.7), (0, 22.72)], s0, s1)
                balusters(local, "trim", s0, s1, top - 1.05, top, -.15, .45, 1.2, 3)
            else:
                local.sweep("stone", [(0, top - 1.05), (0, top), (-.3, top)], s0, s1)
        face(w, "stone", s0, s1, DEEP, HEAD, holes if detail else [], d)
        # The returns of the pieces that stand out.
        if d:
            for y, way in ((a, 1), (b, -1)):
                p, q = (FRONT, y), (FRONT + d, y)
                face(Straight(m, *((p, q) if way > 0 else (q, p))), "stone", 0, d, DEEP, top)
        if detail:
            w.sweep("trim", [(d, 1.1), (d + .1, 1.15), (d + .1, 1.4), (d, 1.45)], s0, s1, False)
    return w


def portico(m, ends, detail, south):
    """Great Ionic columns under a pediment, and the wall behind them."""
    x0, x1, back, front, count = ends
    a, b = ((x0, front), (x1, front)) if south else ((x1, front), (x0, front))
    w = Straight(m, a, b)
    deep = abs(front - back)
    floor = FOOT if south else 1.35
    wall = Straight(m, w.a - w.out * deep, w.b - w.out * deep)
    pitch = (w.length - 1.5) / (count - 1)
    xs = [.75 + pitch * k for k in range(count)]
    middles = [(p + q) / 2 for p, q in zip(xs, xs[1:])]
    centre = w.length / 2
    windows = [x for x in middles if abs(x - centre) > 1]
    holes = bay(wall, windows, detail)
    door = s.box(centre - .95, floor, centre + .95, floor + 4.4)
    over = s.box(centre - .65, 8.2, centre + .65, 11.2)
    face(wall, "stone", 0, w.length, floor, HEAD, [*holes, door, over] if detail else [])
    if detail:
        window(wall, door, .3, 2, 4, sash=None, glass="dark")
        frame(wall, "trim", door, .3, .12)
        wall.box("trim", centre - 1.6, centre + 1.6, floor + 5, floor + 5.35, 0, .6)
        window(wall, over, .25, 2, 4)
        for x in windows:
            # A rail of iron before each upper window.
            wall.box("dark", x - .8, x + .8, 9, 9.12, .25, .35)
            wall.box("dark", x - .8, x + .8, 8.1, 8.22, .25, .35)
    else:
        wall.relief("dark", door, 0, .12, "none")
        wall.relief("glass", over, 0, .12, "none")
    for x in xs:
        great_column(m, w, x, -.75, detail, foot=floor, head=HEAD)
    slab = s.box(x0, min(front, back), x1, max(front, back))
    cover(m, "trim:pale", slab, floor)
    cover(m, "trim", slab, HEAD, down=True)
    corners = [w.a - w.out * deep, w.a, w.b, w.b - w.out * deep]
    moulding(m, "trim:pale", corners, [(.12, DEEP), (.12, floor - .3), (.2, floor - .28), (.2, floor), (0, floor)] if south else [(.05, DEEP), (.05, floor - .02)])
    if not south:
        pavement(m)
    if south:
        # The recess behind the columns has a side wall at each end.
        for x, way in ((x0, 1), (x1, -1)):
            p, q = (x, back), (x, -18)
            face(Straight(m, *((q, p) if way > 0 else (p, q))), "stone", 0, abs(back + 18), floor, HEAD)
        steps(m, w, centre, floor, detail)
        if detail:
            for x in (xs[0] + 1.7, xs[-1] - 1.7):
                # Lamps on low blocks beside the steps.
                w.box("trim:pale", x - .75, x + .75, DEEP, 1.3, 0, 1)
                w.lathe("dark", x, .5, [(.3, 1.3), (.3, 1.5), (.13, 1.7), (.2, 1.9), (.1, 2.2), (.1, 3), (.2, 3.15), (.08, 3.25)], 8)
                w.lathe("sash", x, .5, [(.08, 3.25), (.3, 3.4), (.36, 3.65), (.28, 3.9), (.05, 4.05)], 8)
                w.lathe("dark", x, .5, [(.14, 4), (.05, 4.2), (.02, 4.35)], 6)
        else:
            for x in (xs[0] + 1.7, xs[-1] - 1.7):
                w.box("trim:pale", x - .75, x + .75, DEEP, 1.3, 0, 1)
    # The pediment, with a lead roof that runs back to the wall.
    rise = w.length * (.17 if south else .15)
    if detail:
        w.pediment("trim", -.4, w.length + .4, CORNICE + .1, rise, -.6, .45, inner="stone")
    top = CORNICE + rise + .05
    for p, q, h0, h1 in ((-.4, centre, CORNICE, top), (centre, w.length + .4, top, CORNICE)):
        e = -deep - (1.6 if south else .1)
        ring = [w.at(p, h0, .3), w.at(q, h1, .3), w.at(q, h1, e), w.at(p, h0, e)]
        m.add("roof", [[ring[0], ring[1], ring[2]], [ring[0], ring[2], ring[3]]])
    if not detail:
        m.add("stone", [[w.at(-.4, CORNICE, .3), w.at(w.length + .4, CORNICE, .3), w.at(centre, top, .3)]])


def pavement(m):
    """Paving round the north portico. The ground of the map sinks by up to 1 m towards the house here, and the street
    does not. The heights follow that ground where the paving ends."""
    n, h = NORTH[3], 1.33
    pieces = [[(-22.8, 37.4, h), (-22.8, n + 1.4, h), (-2.7, n + 1.4, h), (-2.7, 37.4, h)], [(-2.7, 37.4, h), (-2.7, n + 1.4, h), (2, n + 1.4, 1.5), (2, 37.4, .7)],
              [(-.6, 37.4, 1.05), (2, 37.4, .7), (2, 34, .7), (-.6, 34, .35)], [(-28.5, 37.1, .95), (-28.5, n + 1.4, 1.4), (-22.8, n + 1.4, h), (-22.8, 37.4, h)]]
    for ring in pieces:
        p = [(x, z, -y) for x, y, z in ring][::-1]
        m.add("trim:pale", [[p[0], p[1], p[2]], [p[0], p[2], p[3]]])


def steps(m, w, c, floor, detail):
    """Steps up between the two columns in the middle. In the simple file they are a slope."""
    count, tread = 9, .34
    if detail:
        for k in range(count):
            h = floor * (k + 1) / count
            w.box("trim:pale", c - 1.8 - .09 * (count - k), c + 1.8 + .09 * (count - k), DEEP, h, 0, (count - k) * tread, (0, 4))
        return
    e = count * tread
    p = [w.at(c - 2.3, -.05, e), w.at(c + 2.3, -.05, e), w.at(c + 2.3, floor, 0), w.at(c - 2.3, floor, 0)]
    m.add("trim:pale", [[p[0], p[1], p[2]], [p[0], p[2], p[3]]])
    low = [w.at(c - 2.3, DEEP, e), w.at(c + 2.3, DEEP, e), w.at(c + 2.3, DEEP, 0), w.at(c - 2.3, DEEP, 0)]
    m.add("trim:pale", [[low[0], low[1], p[1]], [low[0], p[1], p[0]], [low[1], low[2], p[2]], [low[1], p[2], p[1]], [low[3], low[0], p[0]], [low[3], p[0], p[3]]])


def greek_house(m, detail):
    square_front(m, detail)
    portico(m, SOUTH, detail, True)
    portico(m, NORTH, detail, False)
    # The walls beside the porticos.
    for a, b, xs in (((-20.9, -18), (SOUTH[0], -18), [2.1]), ((SOUTH[1], -18), (FRONT, -18), [1.8]), ((FRONT, 37.4), (NORTH[1], 37.4), []), ((NORTH[0], 37.4), (-26.2, 37.4), [1.7])):
        w = Straight(m, a, b)
        holes = bay(w, xs, detail)
        face(w, "stone", 0, w.length, DEEP, HEAD, holes if detail else [])
        if detail and xs:
            w.box("trim", 0, .7, 1.4, HEAD, 0, .1, (4,))
    # The entablature goes round everything, the porticos too.
    line = [(-20.9, -18), (SOUTH[0], -18), (SOUTH[0], SOUTH[3]), (SOUTH[1], SOUTH[3]), (SOUTH[1], -18), (FRONT, -18)]
    for a, b, d, _, _ in SECTIONS:
        line += [(FRONT + d, a), (FRONT + d, b)]
    line += [(FRONT, 37.4), (NORTH[1], 37.4), (NORTH[1], NORTH[3]), (NORTH[0], NORTH[3]), (NORTH[0], 37.4), (-26.2, 37.4)]
    line = [p for k, p in enumerate(line) if k == 0 or np.hypot(*np.subtract(p, line[k - 1])) > .01]
    moulding(m, "trim", line, ENTABLATURE if detail else LEDGE)
    w = Straight(m, (-20.9, -17.7), (FRONT, -17.7))
    attic(w, 0, w.length, 19.3, [2.1, w.length - 1.8], detail)
    w = Straight(m, (FRONT, 37.1), (-26.2, 37.1))
    attic(w, 0, w.length, 17.4, [], detail)
    # Roofs behind the parapets, with the steps between them.
    court = s.Polygon(COURT)
    whole = s.Polygon([(-20.2, -17.8), (FRONT, -17.8), (FRONT, 37.2), (-26.2, 37.2), (-25, 30.1), (-24.3, 26.4), (-28.6, 25.2), (-27.1, 17.7), (-22.9, 15.7), (-22.3, 9.4), (-19.8, 8.1)])
    # A slab at the main cornice closes the edge where the storey above stands back a little.
    cover(m, "roof", s.box(-19.9, -17.95, FRONT + .8, 7), CORNICE + .03)
    cover(m, "roof", s.box(-12.2, 7, FRONT + .8, 37.3), CORNICE + .03)
    for y0, y1, h in ((-18, 1.6, 18.6), (16.8, 27.5, 18), (27.5, 38, 16.9)):
        cover(m, "roof", whole.intersection(s.box(-30, y0, 5, y1)).difference(court), h)
    middle = s.box(-19.9, 1.6, FRONT + 1, 16.8).difference(court)
    cover(m, "roof", middle, 23.2)
    for y, a, b, h in ((1.6, -19.9, FRONT + 1, 18.6), (16.8, FRONT + 1, -12.3, 18)):
        w = Straight(m, (a, y), (b, y))
        face(w, "stone", 0, w.length, h, 23.2)
    face(Straight(m, (FRONT, 27.5), (-17.6, 27.5)), "stone", 0, 17, 16.9, 18)
    # The courtyard has a low roof, at about half the height in the survey. The walls on its west side belong to the pale
    # house.
    cover(m, "roof", court, 9.8)
    ring = list(s.geometry.polygon.orient(court, -1).exterior.coords)
    for a, b in zip(ring, ring[1:]):
        w = Straight(m, a, b)
        x, y = (np.add(a, b)) / 2
        h = 23.2 if x > -19.75 and y < 17 else 18
        if x > -19.75 or y > 30:
            face(w, "stone", 0, w.length, DEEP, h)


def south_line(x, t):
    """The front of the pale house to Cockspur Street, t behind its line."""
    return x, -17.8 + (-21 - x) * .4647 + 1.1025 * t


def north_line(x, t):
    return x, 37.7 + (x + 26.2) * .2475 - 1.03 * t


def tier(t, north, west, east):
    """The plan of the pale house at a height: how far it stands back on each side. Anticlockwise from the south-west."""
    inner = (-31.9, -33.4) if east > .8 else (-27.1 - east, -28.6 - east)
    corner = north_line(-56.4 + west, north)
    y = min(24.9, corner[1] - 1)
    return [south_line(-50.6 + west, t), south_line(-20.1 - east, t), (-20 - east, 8.2), (-22.6 - east, 9.6), (-23.1 - east, 15.6), (inner[0], 17.9), (inner[1], 25.4),
            (-24.6 - east, 26.6), north_line(-26.2 - east, north), corner, (-50.9 + west - .197 * (y - 2), y), (-50.9 + west, 2)]


def pale_house(m, detail):
    base = tier(0, 0, 0, 0)
    a, b = np.array(base[0]), np.array(base[1])
    w = Straight(m, a, b)
    long = w.length
    left, right = 5.1, long - 5.8
    pitch = (right - left) / 5
    # Two pieces with double windows, and between them four columns before a wall that stands back.
    big = lambda x, half: [s.box(x - half, .7, x + half, 4.2), s.box(x - half, 5.5, x + half, 8.9), s.box(x - half, 9.6, x + half, 11.7)]

    def windows(v, xs, half, d, group=2):
        holes = [hole for x in xs for hole in big(x, half)]
        for hole in holes:
            if not detail:
                v.relief("glass", hole, d, d + .12, "none")
                continue
            local = Straight(m, v.a + v.out * d, v.b + v.out * d)
            window(local, hole, .3, group, 1, .16, sash="stone:pale", wall="stone:pale")
            if hole.bounds[1] > 5 and hole.bounds[1] < 6:
                local.box("trim:pale", hole.bounds[0] - .2, hole.bounds[2] + .2, 4.75, 5, 0, .16, (4,))
        return holes if detail else []
    for x0, x1 in ((0, left), (right, long)):
        face(w, "stone:pale", x0, x1, DEEP, HEAD, windows(w, [(x0 + x1) / 2], 1.15, 0))
        if detail:
            for x in (x0 + .05, x1 - .95):
                w.box("trim:pale", x, x + .9, .4, HEAD - .7, 0, .14, (4,))
                w.box("trim:pale", x - .05, x + .95, HEAD - .7, HEAD, 0, .24, (4,))
    deep = 1.7
    middles = [left + pitch * (k + .5) for k in range(5)]
    face(w, "stone:pale", left, right, DEEP, HEAD, windows(w, middles, 1, -deep), -deep)
    for x, way in ((left, 1), (right, -1)):
        p, q = w.a + w.along * x, w.a + w.along * x - w.out * deep
        face(Straight(m, *((p, q) if way > 0 else (q, p))), "stone:pale", 0, deep, DEEP, HEAD)
    for k in range(1, 5):
        great_column(m, w, left + pitch * k, -.7, detail, foot=.9, r=.62)
        w.box("trim:pale", left + pitch * k - .85, left + pitch * k + .85, DEEP, .9, -1.55, .15)
    strip = s.Polygon([w.a + w.along * left, w.a + w.along * right, w.a + w.along * right - w.out * deep, w.a + w.along * left - w.out * deep])
    cover(m, "stone:pale", strip, .25)
    cover(m, "trim:pale", strip, HEAD, down=True)
    face(w, "stone:pale", left, right, DEEP, .25)
    # The front to Pall Mall East, with flat columns.
    n = Straight(m, base[8], base[9])
    bays = 7
    step = n.length / bays
    face(n, "stone:pale", 0, n.length, DEEP, HEAD, windows(n, [(k + .5) * step for k in range(bays)], 1.45, 0, 3))
    if detail:
        for k in range(bays + 1):
            x = min(max(k * step, .5), n.length - .5)
            n.box("trim:pale", x - .5, x + .5, .4, HEAD - .7, 0, .16, (4,))
            n.box("trim:pale", x - .62, x + .62, HEAD - .7, HEAD, 0, .3, (4,))
    for v in (w, n):
        v.sweep("trim:pale", ENTABLATURE if detail else LEDGE, 0, v.length, False)
    cover(m, "roof", s.Polygon(base), CORNICE + .02)
    face(Straight(m, base[9], base[10]), "stone:pale", 0, np.hypot(*np.subtract(base[10], base[9])), DEEP, 31)
    face(Straight(m, base[10], base[11]), "stone:pale", 0, np.hypot(*np.subtract(base[11], base[10])), DEEP, 31)
    face(Straight(m, base[11], base[0]), "stone:pale", 0, np.hypot(*np.subtract(base[0], base[11])), DEEP, 25)
    # Against the courtyard.
    for p, q in zip(base[2:8], base[3:9]):
        v = Straight(m, p, q)
        face(v, "stone:pale", 0, v.length, DEEP, CORNICE)
    # The storeys above the cornice, each further back.
    tiers = [(tier(.8, .3, .1, 0), CORNICE, 19.2, "arch"), (tier(2.6, 1.3, .1, .4), 19.2, 25.1, "triple"), (tier(4.6, 2.8, .1, 1), 25.1, 29.2, "round"), (tier(6.4, 4.2, 1, 2.6), 29.2, 32.7, "roof"), (tier(11, 8.6, 5, 4), 32.7, 35.5, "roof")]
    for ring, h0, h1, kind in tiers:
        lead = kind == "roof"
        name = "roof" if lead else "stone:pale"
        for k, (p, q) in enumerate(zip(ring, ring[1:] + ring[:1])):
            v = Straight(m, p, q)
            holes = []
            if k in (0, 1, 8) and not (k == 1 and h0 < 19):
                count = max(1, round(v.length / 4.4))
                for j in range(count):
                    x = (j + .5) * v.length / count
                    if kind == "arch":
                        t = np.linspace(0, np.pi, 7)
                        holes.append(s.Polygon([(x - 1.25, h0 + .75), (x + 1.25, h0 + .75), *zip(x + 1.25 * np.cos(t), h0 + 1.5 + .8 * np.sin(t))]))
                    elif kind == "triple":
                        holes.append(s.box(x - 1.3, h0 + 1.4, x + 1.3, h0 + 3.9))
                    elif kind == "round" and k != 1 or kind == "round" and j == count // 2:
                        holes.append(s.Point(x, h0 + 1.9).buffer(.95, quad_segs=3))
                    elif lead and h0 < 32 and j % 2 == 0:
                        holes.append(s.box(x - 1.2, h0 + .9, x + 1.2, h0 + 2.2))
            face(v, name, 0, v.length, h0, h1, holes if detail else [])
            for hole in holes:
                if detail:
                    window(v, hole, .22, 3 if kind != "round" else 2, 1 if kind != "round" else 2, .14, sash=name if kind in ("arch", "triple") else "dark", wall=name)
                else:
                    v.relief("glass", hole, 0, .12, "none")
            if detail and k in (0, 1, 8) and not lead:
                v.sweep("trim:pale", [(0, h1 - 1.3), (.25, h1 - 1.2), (.3, h1 - 1), (0, h1 - .98)], 0, v.length)
        cover(m, "roof", s.Polygon(ring), h1)
        if detail and kind in ("arch", "triple"):
            for k in (0, 8):
                v = Straight(m, ring[k], ring[k + 1])
                balusters(v, "trim:pale", 0, v.length, h1, h1 + .95, -.25, .5, 1.2, 4.4)
    if detail:
        # The two end pieces of the south front go up one storey more.
        for x0, x1 in ((0, left), (right, long)):
            attic(w, x0, x1, 19.6, [(x0 + x1) / 2], True, -.1, True)
    else:
        for x0, x1 in ((0, left), (right, long)):
            attic(w, x0, x1, 19.6, [(x0 + x1) / 2], False, -.1, True)


def build(detail):
    m = Model(COLOURS)
    greek_house(m, detail)
    pale_house(m, detail)
    return m


if __name__ == "__main__":
    finish(build(True), ORIGIN, TURN, POINT, 10 - LEVEL, HERE / "canada-house.glb")
    finish(build(False), ORIGIN, TURN, POINT, 10 - LEVEL, HERE / "canada-house-far.glb")
