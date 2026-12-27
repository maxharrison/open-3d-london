"""The entrance hall of Blackfriars station on the north bank: a curved front of glass behind steel blades, a glass canopy
with a blue edge, a wall of pale stone at the north end, and the low roofs that lead to the station on the bridge.

x is east and y is north of the origin, z is the height above sea level, all in metres. OSM gives the plan, the survey the
roofs, photo 05 the front from across the junction and photo 04 the canopy and the blades. The model blackfriars-railway
has the station on the bridge. The low roofs end where its walls begin."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

LEVEL = 6.88                                # the level of the entry
CLEAR, GLASS, STEEL, STONE, BLUE, PALE, DARK, ROOF, FAR = "clear", "glass", "steel", "stone", "blue", "pale", "dark", "roof", "front"
MATERIALS = {CLEAR: (0xC3D2D4, 0, .1), GLASS: (0x6F7F86, .1, .15), STEEL: (0xAEB4B6, .3, .45), STONE: (0xD6D0C2, 0, .85),
             BLUE: (0x252F78, 0, .5), PALE: (0xDDDDD8, 0, .7), DARK: (0x34393D, .1, .7), ROOF: (0x807C75, 0, .85)}

# From afar the glass, the blades and the hall behind them melt into one grey. It takes the place of the clear glass there.
FAR_GREY = (0x8C9294, .1, .5)

DEPTH = 0
TOP, FLAT, CEILING = 24.6, 23.45, 22.8      # the edge of the roof, the roof behind it and the ceiling
BLADES = 13.1                               # the blades begin above the canopy
# The front in OSM, from the tip in the north to the corner in the south.
ARC = np.array([(-5.62, 26.39), (-7.33, 25.24), (-9.69, 23.36), (-12.84, 19.86), (-14.51, 17.82), (-16.27, 14.93), (-18.13, 11.66),
                (-19.99, 7.48), (-20.9, 4.67), (-21.53, 2.31), (-22.13, -1.61), (-22.5, -5.37), (-22.56, -20.1)])
STONE_END = 9.4                             # the stone reaches this far along the front, then the glass begins
EAST, SOUTH = -2.73, -20.12
BACK, ROOM = -5, -13.5                      # the back wall of the hall, and the wall to the rooms in the south
CANOPY = (8.0, -5.3)                        # from north to south, as y
DOOR = (3.2, -2.6)
# The floor lies just above the map's ground, which rises to the south.
FLOOR = [(-21, 8.72), (-14, 8.52), (-8, 8.32), (0, 8.16), (8, 8.08), (22, 8.0)]
# The two low roofs, and the wall between them.
LOW_WEST = [(EAST, -15.08), (10.9, -15.08), (10.9, -16.08), (14.95, -16.08), (9.58, 16.8), (EAST, 16.74)]
LOW_EAST = [(14.95, -16.08), (24.98, -16.08), (23.3, 6.8), (23.01, 6.88), (21.27, 15.38), (20.88, 16.94), (9.58, 16.8)]


def curve():
    """The front as a smooth line, with the length along it. The last piece is straight."""
    p = ARC[:-1]
    ends = np.vstack([2 * p[0] - p[1], p, p[-1] + [-.02, -3]])
    points = []
    for a, b, c, d in zip(ends, ends[1:], ends[2:], ends[3:]):
        for t in np.linspace(0, 1, 12, endpoint=False):
            points.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t**2 + (3 * b - a - 3 * c + d) * t**3))
    points = np.array([*points, p[-1], ARC[-1]])
    return points, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))])


LINE, RUN = curve()
WHOLE = RUN[-1]
PANELS = np.linspace(STONE_END, WHOLE, 23)


def on(q, d=0):
    """A point q metres along the front and d metres out of it."""
    p = np.array([np.interp(q, RUN, LINE[:, k]) for k in (0, 1)])
    a, b = (np.array([np.interp(np.clip(q + e, 0, WHOLE), RUN, LINE[:, k]) for k in (0, 1)]) for e in (-.4, .4))
    along = (b - a) / np.linalg.norm(b - a)
    return p + d * np.array([along[1], -along[0]])


def at_y(y):
    """How far along the front a y is."""
    return np.interp(-y, -LINE[:, 1], RUN)


def P(p, z):
    return np.array([p[0], z - LEVEL, -p[1]])


UP, DOWN, NORTH, SOUTHWARD, EASTWARD, WEST = (np.array(v, float) for v in ((0, 1, 0), (0, -1, 0), (0, 0, -1), (0, 0, 1), (1, 0, 0), (-1, 0, 0)))


def out(q):
    a, b = on(q), on(q, 1)
    return np.array([b[0] - a[0], 0, a[1] - b[1]])


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def plate(m, name, shape, z, look=UP):
    """A flat face of any shape."""
    for part in s.get_parts(shape):
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            f = np.array([P(p, z) for p in list(t.exterior.coords)[:3]])
            m.add(name, [f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), look) > 0 else f[::-1]])


def wall(m, name, a, b, z0, z1, look):
    quad(m, name, P(a, z0), P(b, z0), P(b, z1), P(a, z1), look)


def ribbon(m, name, qs, d, z0, z1, inside=False):
    """An upright strip that follows the front."""
    for a, b in zip(qs, qs[1:]):
        wall(m, name, on(a, d), on(b, d), z0, z1, out((a + b) / 2) * (-1 if inside else 1))


def shelf(m, name, qs, d0, d1, z, look=UP):
    """A level strip that follows the front."""
    for a, b in zip(qs, qs[1:]):
        quad(m, name, P(on(a, d0), z), P(on(b, d0), z), P(on(b, d1), z), P(on(a, d1), z), look)


def box(m, name, x0, x1, y0, y1, z0, z1, skip=(0,)):
    """Faces: 0 below, 1 above, then south, east, north and west."""
    m.hexa(name, [P(p, z) for z in (z0, z1) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], skip)


def bar(m, name, a, b, thick, sides=4):
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    side = np.cross(along, [0, 1, 0] if abs(along[1]) < .9 else [1, 0, 0])
    side /= np.linalg.norm(side)
    up = np.cross(side, along)
    turn = (np.arange(sides) + .5) * 2 * np.pi / sides
    ring = thick / 2 / np.cos(np.pi / sides) * (np.cos(turn)[:, None] * side + np.sin(turn)[:, None] * up)
    n = np.roll(ring, -1, axis=0)
    m.add(name, np.concatenate([np.stack([a + n, a + ring, b + ring], 1), np.stack([a + n, b + ring, b + n], 1)]))


def drum(m, name, x, y, r, z0, z1, sides=14, inward=False):
    turn = np.arange(sides + 1) * 2 * np.pi / sides
    for a, b in zip(turn, turn[1:]):
        t = (a + b) / 2
        look = np.array([np.cos(t), 0, -np.sin(t)])
        wall(m, name, (x + r * np.cos(a), y + r * np.sin(a)), (x + r * np.cos(b), y + r * np.sin(b)), z0, z1, -look if inward else look)


def floor(y):
    return np.interp(y, *zip(*FLOOR))


def front_line(detail):
    """Where the front has its corners: one for each panel, or fewer from afar."""
    return PANELS if detail else PANELS[[0, 3, 6, 9, 12, 15, 22]]


def stone(m, detail):
    """The stone wall in the north, and the plain walls to the south and to the east."""
    qs = np.linspace(0, STONE_END, 9 if detail else 4)
    ribbon(m, STONE, qs, 0, DEPTH, TOP)
    ribbon(m, DARK, qs, .06, DEPTH, 8.05)
    end = on(STONE_END)
    inner = on(STONE_END, -.8)
    wall(m, STONE, end, inner, 8, TOP, SOUTHWARD)
    wall(m, STONE, (-22.56, SOUTH), (EAST, SOUTH), DEPTH, TOP, SOUTHWARD)
    # Above the low roofs the hall has high windows. Photo 04 shows the sky through them.
    wall(m, STONE, (EAST, SOUTH), (EAST, 16.74), DEPTH, 13.4, EASTWARD)
    wall(m, GLASS, (EAST, SOUTH), (EAST, 16.74), 13.4, 16.6, EASTWARD)
    wall(m, STONE, (EAST, SOUTH), (EAST, 16.74), 16.6, TOP, EASTWARD)
    wall(m, STONE, (-5.31, 16.79), (-5.62, 26.39), DEPTH, TOP, EASTWARD)
    wall(m, STONE, (EAST, 16.74), (-5.31, 16.79), DEPTH, TOP, NORTH)
    if not detail:
        return
    # The joints between the courses, 2 m apart in photo 05.
    for z in np.arange(10.4, 24, 2.05):
        ribbon(m, ROOF, qs, .02, z, z + .05)
        wall(m, ROOF, (-22.56, SOUTH - .02), (EAST, SOUTH - .02), z, z + .05, SOUTHWARD)
    # A door and a recess at the foot.
    for a, b, z in ((1.0, 2.1, 10.2), (2.6, 3.9, 10.2)):
        ribbon(m, STEEL if a < 2 else DARK, [a, b], .09, 7.4, z)
    for y in np.arange(-18, 16.5, 2.4):
        box(m, STEEL, EAST, EAST + .15, y - .07, y + .07, 13.4, 16.6, (0, 1, 5))
    box(m, STEEL, EAST, EAST + .12, SOUTH, 16.74, 14.95, 15.05, (2, 4, 5))


def glass(m, detail):
    """The curved front: panes, blades that get closer to the south, and the frame that holds them."""
    qs = front_line(detail)
    a, b = at_y(DOOR[0]), at_y(DOOR[1])
    doors = [k for k in range(len(PANELS) - 1) if a - 1 < PANELS[k] and PANELS[k + 1] < b + 1]
    a, b = PANELS[doors[0]], PANELS[doors[-1] + 1]
    lower = sorted({*[q for q in qs if not a < q < b], a, b})
    pane = CLEAR if detail else FAR
    for q0, q1 in zip(lower, lower[1:]):
        base = min(floor(on(q)[1]) for q in (q0, q1))
        if (q0, q1) == (a, b):
            continue
        for inside in (False, True):
            ribbon(m, pane, [q0, q1], 0, 7.4, 11.3, inside)
        ribbon(m, DARK, [q0, q1], .05, DEPTH, base + .12)
        if detail:
            # A blue stripe at the height of the eyes.
            (a0, z0), (a1, z1) = ((on(q, .06), floor(on(q)[1])) for q in (q0, q1))
            quad(m, BLUE, P(a0, z0 + 1.35), P(a1, z1 + 1.35), P(a1, z1 + 1.55), P(a0, z0 + 1.55), out((q0 + q1) / 2))
    # The way in stands open.
    ribbon(m, DARK, [q for q in PANELS if a <= q <= b], 0, DEPTH, 8.05)
    for inside in (False, True):
        ribbon(m, pane, qs, 0, 11.3, TOP - .35, inside)
    ribbon(m, STEEL, qs, .3, TOP - .35, TOP)
    shelf(m, STEEL, qs, -.35, .3, TOP - .35, DOWN)
    if not detail:
        for z in np.arange(BLADES, 24, 1.5):
            ribbon(m, STEEL, qs[1:], .3, z, z + .55)
        return
    for q in (a, b):
        p, r = on(q, -.15), on(q, .1)
        bar(m, STEEL, P((p + r) / 2, 7.5), P((p + r) / 2, 11.4), .25)
    ribbon(m, STEEL, [q for q in PANELS if a <= q <= b], .06, 11.15, 11.45)
    # Upright rods, and the arms from them to the glass.
    for k, q in enumerate(PANELS):
        foot = 7.9 if k < 9 else BLADES - .4
        p, look = on(q, .42), out(q)
        side = np.cross(look, UP) * .05
        for face, w in ((look, side), (side / .05, look * .1), (-side / .05, look * .1)):
            shift = 0 if face is look else face * .05
            quad(m, STEEL, P(p, foot) - w + shift, P(p, foot) + w + shift, P(p, TOP) + w + shift, P(p, TOP) - w + shift, face)
        for z in np.arange(9.4, TOP - 1, 2.6):
            if z > foot:
                bar(m, STEEL, P(on(q, 0), z), P(on(q, .42), z), .1)
    # The blades. Each lies flat, 0.28 m deep.
    for k, (q0, q1) in enumerate(zip(PANELS, PANELS[1:])):
        pitch = 2.05 if k < 3 else 1.1 if k < 6 else .55
        for z in np.arange(BLADES if k > 8 else 8.9, TOP - .3, pitch):
            corners = [P(on(q, d), z + h) for h in (0, .1) for q, d in ((q0, .32), (q1, .32), (q1, .6), (q0, .6))]
            m.hexa(STEEL, corners, (3, 5))


def canopy(m, detail):
    """The glass roof over the doors, with its blue edge."""
    a, b = at_y(CANOPY[0]), at_y(CANOPY[1])
    qs = np.linspace(a, b, 8 if detail else 4)
    low, high, wide = 12.45, 13.05, 2.25
    ribbon(m, BLUE, qs, wide, low, high)
    ribbon(m, BLUE, qs, wide - .12, low, high, True)
    shelf(m, BLUE, qs, wide - .12, wide, high)
    shelf(m, BLUE, qs, wide - .12, wide, low, DOWN)
    for q, sign in ((a, 1), (b, -1)):
        along = np.cross(out(q), UP) * sign
        for off, look in ((0, along), (.12, -along)):
            p, r = P(on(q, 0), 0) - along * off, P(on(q, wide), 0) - along * off
            quad(m, BLUE, p + low * UP, r + low * UP, r + high * UP, p + high * UP, look)
    shelf(m, GLASS, qs, 0, wide - .1, high - .12)
    shelf(m, PALE, qs, 0, wide - .1, high - .2, DOWN)
    if detail:
        for q in np.linspace(a + 1.6, b - 1.6, 5):
            # Tapering arms carry it.
            look = np.cross(out(q), UP)
            p0, p1, r0, r1 = P(on(q, .05), low - .55), P(on(q, .05), high - .2), P(on(q, wide - .2), low + .1), P(on(q, wide - .2), high - .2)
            for sign in (-1, 1):
                w = look * .09 * sign
                quad(m, STEEL, p0 + w, r0 + w, r1 + w, p1 + w, look * sign)
            w = look * .09
            quad(m, STEEL, p0 - w, p0 + w, r0 + w, r0 - w, DOWN)
        for d in (.75, 1.5):
            for q0, q1 in zip(qs, qs[1:]):
                bar(m, STEEL, P(on(q0, d), high - .28), P(on(q1, d), high - .28), .12)


def roofs(m, detail):
    """The flat roof with the plant on it, the shaft, and the two low roofs."""
    edge = [on(q) for q in (*np.linspace(0, STONE_END, 5)[:-1], *front_line(detail))]
    ring = s.Polygon([*edge, (EAST, SOUTH), (EAST, 16.74), (-5.31, 16.79)])
    inner = ring.buffer(-.4, join_style="mitre")
    plate(m, ROOF, inner, FLAT)
    plate(m, PALE, ring.difference(inner), TOP)
    points = list(s.geometry.polygon.orient(inner).exterior.coords)
    for a, b in zip(points, points[1:]):
        wall(m, STONE, a, b, FLAT, TOP, np.array([a[1] - b[1], 0, a[0] - b[0]]))
    # The plant stands in a long row behind a screen.
    box(m, STEEL, -7.1, -4.9, -19.2, 21.5, FLAT, 26.45)
    box(m, ROOF, -12.4, -7.1, -19.2, 20.5, FLAT, 24.2)
    # The shaft of the old railway tunnel is open at the top.
    x, y, r = -15.7, -11.2, 3.15
    sides = 18 if detail else 8
    drum(m, STONE, x, y, r, FLAT, 25.2, sides)
    drum(m, DARK, x, y, r - .4, FLAT + .1, 25.2, sides, True)
    turn = np.arange(sides) * 2 * np.pi / sides
    outer, hole = (s.Polygon(np.stack([x + k * np.cos(turn), y + k * np.sin(turn)], 1)) for k in (r, r - .4))
    plate(m, STONE, outer.difference(hole), 25.2)
    plate(m, DARK, hole, FLAT + .1)
    if detail:
        for y0, y1, z in ((-17, -13.5, 26.2), (-10.8, -8.8, 26), (-3, 3.4, 26.1), (5, 11, 26.2), (13, 15.4, 25.4), (16.5, 19.5, 26.3)):
            box(m, STEEL, -9.6, -7.3, y0, y1, 24.2, z)
        for y0 in np.arange(-18.8, 21, 2):
            box(m, DARK, -4.95, -4.88, y0, y0 + 1.6, 24.7, 26.2, (0, 1, 2, 4, 5))
        box(m, ROOF, -7.3, -4.7, -19.4, 21.7, 26.45, 26.55, ())
    for points, z in ((LOW_WEST, 12.6), (LOW_EAST, 13.6)):
        shape = s.geometry.polygon.orient(s.Polygon(points))
        plate(m, ROOF, shape, z)
        points = list(shape.exterior.coords)
        for a, b in zip(points, points[1:]):
            wall(m, STONE, a, b, DEPTH, z, np.array([b[1] - a[1], 0, b[0] - a[0]]))
    # The wall between them, and the low walls at the edges, as the survey shows them.
    m.hexa(STONE, [P(p, z) for z in (12.5, 15.6) for p in ((14.4, -16.08), (15.4, -16.08), (10.05, 16.8), (9.05, 16.8))], (0,))
    m.hexa(STONE, [P(p, z) for z in (13.5, 14.4) for p in ((22.45, 6.8), (22.95, 6.8), (21.2, 15.3), (20.7, 15.3))], (0,))
    if detail:
        for x0, y0, x1, y1, z in ((.4, 4, 3.6, 7, 13.7), (3.4, -3.5, 6, 1.6, 13.8), (0, 8.6, 1.2, 10.6, 13.6)):
            box(m, STEEL, x0, x1, y0, y1, 12.6, z)


def hall(m, detail):
    """Inside: the floor, the white back wall with the way to the trains, a gallery, columns and slender steel masts."""
    qs = [q for q in front_line(detail) if on(q)[1] > ROOM] + [at_y(ROOM)]
    ys = [on(q)[1] for q in qs]
    for (q0, y0), (q1, y1) in zip(zip(qs, ys), zip(qs[1:], ys[1:])):
        a, b = on(q0), on(q1)
        for z0, z1, look, name in ((floor(y0), floor(y1), UP, ROOF), (CEILING, CEILING, DOWN, ROOF)):
            quad(m, name, P(a, z0), P(b, z1), P((BACK, y1), z1), P((BACK, y0), z0), look)
    top = ys[0]
    wall(m, STONE, on(STONE_END), (BACK, top), 7.5, CEILING, SOUTHWARD)
    wall(m, STONE, on(at_y(ROOM)), (BACK, ROOM), 7.5, CEILING, NORTH)
    wall(m, PALE, (BACK, ROOM), (BACK, top), 7.5, 13.4, WEST)
    wall(m, GLASS, (BACK, ROOM), (BACK, top), 13.4, 16.6, WEST)
    wall(m, ROOF, (BACK, ROOM), (BACK, top), 16.6, CEILING, WEST)
    # A grey wall stands behind the glass of the rooms in the south.
    wall(m, DARK, (-21.4, SOUTH), (-21.4, ROOM), 7.5, CEILING, WEST)
    # The gallery.
    box(m, PALE, -9.4, BACK, ROOM, top, 12.5, 13, (2, 3, 4))
    if not detail:
        return
    for look in (WEST, EASTWARD):
        wall(m, CLEAR, (-9.35, ROOM), (-9.35, top), 13, 14.1, look)
    box(m, STEEL, -9.4, -9.3, ROOM, top, 14.05, 14.15, (2, 4))
    wall(m, BLUE, (BACK - .03, ROOM), (BACK - .03, top), 11.1, 11.6, WEST)
    for y0, y1 in ((-10.5, -6), (-3.5, 4.5), (8, 13)):
        wall(m, DARK, (BACK - .06, y0), (BACK - .06, y1), 7.9, 10.9, WEST)
    for y in np.arange(-3.2, 4.6, 1.1):
        box(m, STEEL, -7.4, -5.6, y - .12, y + .12, 7.9, 9.2)
    for x, y in ((-11, -9), (-11, -1), (-10.6, 7), (-9.8, 15)):
        drum(m, STONE, x, y, .6, 7.9, CEILING, 12)
        drum(m, PALE, x, y, .64, 7.9, 10.6, 12)
    # The masts behind the glass: three tubes each, wide in the middle.
    for q in PANELS[[1, 4, 7, 10, 13, 16]]:
        d, look = on(q, -2.1), out(q)
        side = np.cross(look, UP)
        z0, z1 = floor(d[1]), CEILING
        zs = np.linspace(z0, z1, 6)
        lines = []
        for push in (side, -side, -look):
            lines.append([P(d, z) + push * .62 * np.sin(np.pi * np.clip((z - z0) / (z1 - z0) * .94 + .05, 0, 1)) for z in zs])
        for line in lines:
            for a, b in zip(line, line[1:]):
                bar(m, PALE, a, b, .16, 4)
        for k in range(1, 5):
            for a, b in ((0, 1), (1, 2), (2, 0)):
                bar(m, PALE, lines[a][k], lines[b][k], .1, 3)
        for z in (12.6, 17.8, 22):
            bar(m, STEEL, P(on(q, -1.7), z), P(on(q, -.05), z), .1, 3)
    # Bracing under the edge of the roof.
    for k, (q0, q1) in enumerate(zip(PANELS, PANELS[1:])):
        if on(q1)[1] > ROOM:
            za, zb = (CEILING - 1.5, CEILING) if k % 2 else (CEILING, CEILING - 1.5)
            bar(m, PALE, P(on(q0, -.6), za), P(on(q1, -.6), zb), .12, 3)
            bar(m, PALE, P(on(q0, -.6), CEILING - 1.5), P(on(q1, -.6), CEILING - 1.5), .12, 3)
    for y in np.arange(-10, 18, 4):
        for x in (-16.5, -13):
            if x > on(at_y(y))[0] + 1.5:
                box(m, PALE, x - .4, x + .4, y - .4, y + .4, CEILING - .08, CEILING, (1,))


def build(detail):
    m = Model(MATERIALS if detail else {FAR: FAR_GREY} | {k: v for k, v in MATERIALS.items() if k != CLEAR})
    for part in (stone, glass, canopy, roofs, hall):
        part(m, detail)
        print(part.__name__, sum(len(t) for parts in m.tris.values() for t in parts))
    return m


here = Path(__file__)
build(True).save(here.with_suffix(".glb"))
build(False).save(here.with_name(here.stem + "-far.glb"))
