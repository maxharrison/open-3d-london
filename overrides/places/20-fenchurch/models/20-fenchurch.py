"""20 Fenchurch Street, the "Walkie Talkie": a tower that gets wider towards the top, with white fins that run up the
long sides and over the roof, and the sky garden behind a large opening at both ends.

u goes across the tower, v along it from the south front to the north front, z up from the ground, all in metres. The
plan of each floor comes from the OSM parts. The survey gives the height of the roof, the photos everything else."""

from pathlib import Path

import numpy as np

from kit import Model

WHITE, DARK, GREY, TAUPE, PLANTS = "white", "dark", "grey", "taupe", "plants"
SCREENS = "dark:screen"             # the blades of the south front and the gaps between them, from afar
GLASS, DEEP, GREEN = "glass", "glass:deep", "glass:green"
MATERIALS = {WHITE: (0xE6E8E7, .1, .45), GLASS: (0x86A9BD, .5, .1), DEEP: (0x31475A, .5, .1), GREEN: (0x5F8E8A, .4, .12),
             DARK: (0x3A3C3D, .2, .6), GREY: (0x63686B, .2, .6), TAUPE: (0x857B76, .1, .7), PLANTS: (0x3E4A36, 0, 1)}

TURN = np.radians(8.2)      # the tower stands this much clockwise from north
FOOT = -4.5
BAYS = 33                   # between the corners of a long side, counted in photos 03 and 04
# Height, then u of the corners, v of the south corners, u in the middle of the long sides and v of the north corners.
PLAN = np.array([
    (0, 20.1, -22.35, 22.65, 22.3), (13.5, 20.77, -22.62, 23.33, 22.74), (30.8, 21.96, -23.15, 24.57, 23.67),
    (46.2, 23.15, -23.88, 25.83, 24.65), (61.6, 24.34, -24.97, 27.08, 25.66), (77, 25.41, -26.47, 28.2, 26.62),
    (92.4, 26.18, -28.43, 29.02, 27.51), (107.8, 26.43, -30.85, 29.34, 28.36), (123.2, 25.95, -33.69, 28.92, 29.28),
    (130.9, 25.37, -35.25, 28.36, 29.78), (138.6, 24.6, -36.4, 27.5, 30.4), (144.4, 23.8, -36.8, 26.7, 30.9),
    (152, 22.3, -37, 25.3, 31.6), (156.4, 21.3, -37, 24.2, 32.1)])
# Heights along the tower: of the edge between the long sides and the roof, and of the middle of the roof.
EDGE = [(-37, 143.6), (-27, 145.9), (-17, 148.9), (-9, 151), (-2, 152.6), (6, 154), (15, 155.2), (24, 155.9), (32.1, 156.4)]
RIDGE = [(-35, 148.2), (-29, 149.4), (-23, 151.5), (-17, 153.6), (-11, 155.2), (-5, 156.5), (0, 157.5), (6, 158.6), (14, 159.5),
         (22, 159.9), (30.5, 160)]
LOBBY, FLOORS, OFFICES = 7.7, 3.89, 140     # the top of the ground floor, the height of a floor, the last floor line
SCREEN = 134.6                              # the top of the south front
NORTH = 141, 146.7                          # the dark band above the glass of the north front
SOUTH_BAYS, NORTH_BAYS = 3, 31              # the bays between these are closed. The others stand open to the sky.


def at(u, v, z):
    u, v = u - .11, v + 2
    return np.array([u * np.cos(TURN) + v * np.sin(TURN), z, u * np.sin(TURN) - v * np.cos(TURN)])


def plan(z):
    return [np.interp(z, PLAN[:, 0], PLAN[:, k]) for k in range(1, 5)]


def side(t, z, deep=0, hand=1):
    """A point on a long side, t of the way from the south to the north corner. deep is how far it lies inside."""
    corner, south, middle, north = plan(z)
    v = south + t * (north - south)
    end = south if v < 0 else north
    u = middle - (middle - corner) * (v / end) ** 2
    slope = -2 * (middle - corner) * v / end ** 2
    n = np.hypot(1, slope)
    return at(hand * (u - deep / n), v + deep * slope / n, z)


def edge(t):
    """The height of the edge of the roof."""
    z = 150
    for _ in range(6):
        _, south, _, north = plan(z)
        z = np.interp(south + t * (north - south), *zip(*EDGE))
    return z


def roof(t, w, up=0):
    """A point on the roof. w goes from -1 at the west edge to 1 at the east edge."""
    z = edge(t)
    corner, south, middle, north = plan(z)
    v = south + t * (north - south)
    end = south if v < 0 else north
    u = middle - (middle - corner) * (v / end) ** 2
    v += (1 - w * w) * (1.8 * (1 - t) - 2 * t)
    top = np.interp(v, *zip(*RIDGE))
    return at(u * w, v, top - (top - z) * w * w + up)


def front(w, z, south=True, deep=0):
    """A point on one of the hollow fronts, between the two corner frames."""
    corner, low, _, high = plan(z)
    sag = (1 - w * w) * np.interp(z, [0, 130, 150], [1, 1.45, 1.8])
    return at(w * corner, low + sag + deep if south else high - sag - deep, z)


def way(u, v, z=0):
    return at(u, v, z) - at(0, 0, 0)


UP, DOWN, SOUTH, NORTHWARD = way(0, 0, 1), way(0, 0, -1), way(0, -1), way(0, 1)


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def strip(m, name, left, right, look):
    """A ribbon between two rows of points."""
    for a, b, c, d in zip(left, right, right[1:], left[1:]):
        quad(m, name, a, b, c, d, look)


def prism(m, name, rows, inside=None, closed=True):
    """A bar through rows of corners. Its faces look away from its middle line."""
    rows = [np.asarray(r) for r in rows]
    n = len(rows[0])
    for p, q in zip(rows, rows[1:]):
        middle = (p.mean(0) + q.mean(0)) / 2 if inside is None else inside
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            quad(m, name, p[i], p[j], q[j], q[i], (p[i] + p[j] + q[j] + q[i]) / 4 - middle)


def box(m, name, u, v, z):
    rows = [[at(u[i], v[j], h) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))] for h in z]
    prism(m, name, rows)
    for row, look in zip(rows, (DOWN, UP)):
        quad(m, name, *row, look)


def wave(t):
    """The top of the band of pale panels round the machine floors. Read from photos 03 and 04."""
    return OFFICES + np.interp(t, [0, .15, .28, .4, .52, .68, .85, 1], [1.2, 1.5, 2.8, 5, 7.2, 8.4, 8.4, 8.2])


def frame(m, end, stations, arch):
    """The white frame round a front: up one corner, over the arch and down the other corner."""
    s = 1 if end == 0 else -1
    z = np.linspace(FOOT, edge(end), stations + 1)
    w = np.linspace(-1, 1, arch + 1)
    near = [side(end, h, 0, -1) for h in z[:-1]] + [roof(end, x) for x in w] + [side(end, h) for h in z[-2::-1]]
    far = [side(end + s * .02, h, 0, -1) for h in z[:-1]] + [roof(end + s * .02, x) for x in w] + [side(end + s * .02, h) for h in z[-2::-1]]
    near = np.array(near)
    rows = []
    for k, p in enumerate(near):
        a, b = p - near[max(k - 1, 0)], near[min(k + 1, len(near) - 1)] - p
        a, b = (x / max(np.linalg.norm(x), 1e-9) for x in (a, b))
        a, b = (a if a.any() else b), (b if b.any() else a)
        along = (a + b) / np.linalg.norm(a + b)
        back = far[k] - p
        back -= along * np.dot(back, along)
        back /= np.linalg.norm(back)
        inner = np.cross(along, back) * s
        inner /= np.dot(np.cross(b, back), inner / np.linalg.norm(inner)) * s
        if np.dot(inner, at(0, 0, 80) - p) < 0:
            inner = -inner
        rows.append([p, p + 1.45 * back, p + 1.45 * back + 1.05 * inner, p + 1.05 * inner])
    prism(m, WHITE, rows)


def fins(m, steps):
    """The white fins of the long sides. Above the offices they get deeper, because the glass falls back."""
    for hand in (-1, 1):
        for i in range(1, BAYS):
            t, top = i / BAYS, edge(i / BAYS)
            z = np.concatenate([np.linspace(4.4, OFFICES, steps + 1), np.linspace(OFFICES, top, 4)[1:]])
            half = [.24 / (n - s) for _, s, _, n in map(plan, z)]
            left = [side(t - h, y, 0, hand) for h, y in zip(half, z)]
            right = [side(t + h, y, 0, hand) for h, y in zip(half, z)]
            out = way(hand, 0)
            strip(m, WHITE, left, right, out)
            deep = [glass_depth(y, top) - (.12 if y < OFFICES + 1 else 0) for y in z]
            inner = [[side(t + q * h, y, d, hand) for h, y, d in zip(half, z, deep)] for q in (-1, 1)]
            strip(m, WHITE, left, inner[0], SOUTH)
            strip(m, WHITE, right, inner[1], NORTHWARD)
            if i <= SOUTH_BAYS or i >= NORTH_BAYS:
                strip(m, WHITE, inner[0], inner[1], -out)


def glass_depth(z, top):
    """How far the glass lies behind the front of the fins."""
    return .5 if z <= OFFICES else .5 + .7 * (z - OFFICES) / (top - OFFICES)


def long_sides(m):
    levels = np.linspace(LOBBY, OFFICES, 18)
    floors = np.linspace(LOBBY, OFFICES, 35)
    for hand in (-1, 1):
        out = way(hand, 0)
        for i in range(BAYS):
            s, t = i / BAYS, (i + 1) / BAYS
            for low, high in zip(levels, levels[1:]):
                quad(m, GLASS, side(s, low, .5, hand), side(t, low, .5, hand), side(t, high, .5, hand), side(s, high, .5, hand), out)
            # A thin bar halves each bay.
            half, line = .06 / 55, (s + t) / 2
            strip(m, GREY, [side(line - half, z, .42, hand) for z in levels[::2]] + [side(line - half, OFFICES, .42, hand)],
                  [side(line + half, z, .42, hand) for z in levels[::2]] + [side(line + half, OFFICES, .42, hand)], out)
            tops = [edge(x) for x in (s, t)]
            points = lambda z, d=None: [side(x, y, glass_depth(y, top) if d is None else d, hand) for x, y, top in zip((s, t), z, tops)]
            sill, crown = [wave(s), wave(t)], [top - 1.3 for top in tops]
            open_end = i < SOUTH_BAYS or i >= NORTH_BAYS
            if i >= SOUTH_BAYS:
                a, b = points((OFFICES, OFFICES)), points(sill)
                quad(m, TAUPE, *a, *b[::-1], out)
                if open_end:
                    quad(m, TAUPE, *a, *b[::-1], -out)
            if not open_end:
                quad(m, DEEP, *points(sill), *points(crown)[::-1], out)
                for share in (.5,):
                    line = [a + share * (b - a) for a, b in zip(sill, crown)]
                    quad(m, GREY, *points(line, .95), *points([z + .15 for z in line], .95)[::-1], out)
            # The white edge of the roof behind the tops of the fins.
            a, b = points(crown, .55), points(tops, .1)
            quad(m, WHITE, *a, *b[::-1], out)
            if open_end:
                quad(m, WHITE, *a, *b[::-1], -out)
        steps = np.linspace(0, 1, 18)
        for z in floors:
            if z > LOBBY and z < OFFICES - 1:
                strip(m, GREY, [side(t, z - .3, .4, hand) for t in steps], [side(t, z + .2, .4, hand) for t in steps], out)
        # The band above the ground floor, and the ground floor behind its columns.
        strip(m, GREY, [side(t, 6.9, .4, hand) for t in steps], [side(t, LOBBY + .2, .4, hand) for t in steps], out)
        strip(m, DARK, [side(t, 6.9, .4, hand) for t in steps], [side(t, 6.9, 1.6, hand) for t in steps], DOWN)
        strip(m, DEEP, [side(t, .5, 1.5, hand) for t in steps], [side(t, 6.9, 1.5, hand) for t in steps], out)
        strip(m, DARK, [side(t, FOOT, 1.3, hand) for t in steps], [side(t, .5, 1.3, hand) for t in steps], out)
        strip(m, DARK, [side(t, .5, 1.3, hand) for t in steps], [side(t, .5, 1.6, hand) for t in steps], UP)
        for i in range(3, BAYS, 3):
            post(m, WHITE, i / BAYS, hand)


def post(m, name, t, hand):
    rows = [[side(t + a / 45, z, d, hand) for a, d in ((-.35, .5), (.35, .5), (.35, 1.4), (-.35, 1.4))] for z in (FOOT, 6.95)]
    prism(m, name, rows)


def south_front(m):
    """Dark blades in front of the glass, a blank band and the ground floor below them, and the terrace on top."""
    wide = np.linspace(-.955, .955, 10)
    line = lambda z, d: [front(w, z, True, d) for w in wide]
    levels = np.linspace(11.6, SCREEN, 17)
    for low, high in zip(levels, levels[1:]):
        strip(m, DARK, line(low, .75), line(high, .75), SOUTH)
    count = 95                      # three blades to a floor. The real ones are finer and would flicker
    pitch = (SCREEN - 11.6) / count
    for k in range(count):
        z = 11.6 + k * pitch
        strip(m, GREY, line(z + .1, .3), line(z + .1 + .56 * pitch, .3), SOUTH)
        strip(m, DARK, line(z + .1, .3), line(z + .1, .75), DOWN)
        strip(m, GREY, line(z + .1 + .56 * pitch, .3), line(z + .1 + .56 * pitch, .75), UP)
    for w in np.linspace(-.955, .955, 31)[1:-1]:
        strip(m, DARK, *([front(w + q, z, True, .2) for z in np.linspace(11.6, SCREEN, 33)] for q in (-.0022, .0022)), SOUTH)
    strip(m, TAUPE, line(LOBBY - .2, .25), line(11.65, .25), SOUTH)
    strip(m, TAUPE, line(11.65, .25), line(11.65, .75), UP)
    ground_floor(m, True, LOBBY - .2, .25)
    # The pale ledge, the glass rail of the terrace and its floor.
    strip(m, WHITE, line(SCREEN, .15), line(SCREEN + .7, .15), SOUTH)
    strip(m, WHITE, line(SCREEN, .15), line(SCREEN, .8), DOWN)
    for look in (SOUTH, NORTHWARD):
        strip(m, GREEN, line(SCREEN + .7, .3), line(SCREEN + 2.1, .3), look)
    wall = lambda z, d=0: [garden(w, z, True, d) for w in wide]
    strip(m, GREY, line(SCREEN + .7, .15), wall(SCREEN + .7), UP)
    # The wall of the sky garden, with the beam of its floor and plants behind the rail.
    strip(m, DEEP, wall(SCREEN + .7), wall(139), SOUTH)
    strip(m, TAUPE, wall(138.6, -1.8), wall(140.2, -1.8), SOUTH)
    strip(m, TAUPE, wall(138.6, -1.8), wall(138.6), DOWN)
    strip(m, GREY, wall(140.2, -1.8), wall(140.2), UP)
    strip(m, GREEN, wall(140.2, -1.7), wall(141.3, -1.7), SOUTH)
    for k, w in enumerate(np.linspace(-.9, .9, 15)):
        h = 141.6 + .9 * ((k * 7) % 5) / 4
        strip(m, PLANTS, [garden(w - .055, 140.2, True, -.9), garden(w - .05, h, True, -.6)],
              [garden(w + .055, 140.2, True, -.9), garden(w + .05, h, True, -.6)], SOUTH)
    glass_wall(m, True, 140.2)


def garden(w, z, south, deep=0):
    """A point on the glass wall between the sky garden and an open end."""
    t = SOUTH_BAYS / BAYS if south else NORTH_BAYS / BAYS
    a, b = side(t, z, 1, -1), side(t, z, 1, 1)
    sag = (1 - w * w) * (1.6 if south else -1.6) + (deep if south else -deep)
    return a + (b - a) * (w + 1) / 2 + way(0, sag)


def glass_wall(m, south, low, name=GREEN):
    t = (SOUTH_BAYS if south else NORTH_BAYS) / BAYS
    look = SOUTH if south else NORTHWARD
    wide = np.linspace(-.97, .97, 23)
    crown = [roof(t, w, -.45) for w in wide]
    foot = [garden(w, low, south) for w in wide]
    strip(m, name, foot, crown, look)
    for p, q in list(zip(foot, crown))[1:-1]:
        across, out = way(.09, 0), .3 * look
        quad(m, WHITE, p - across + out, p + across + out, q + across + out, q - across + out, look)
    for share in (.33, .66):
        row = [p + (q - p) * share + .2 * look for p, q in zip(foot, crown)]
        strip(m, GREY, row, [p + .14 * UP for p in row], look)


def north_front(m):
    """Plain glass with thin dark lines, a dark band above it and the open end of the roof."""
    wide = np.linspace(-.955, .955, 31)
    few = wide[::3]
    line = lambda z, d, w=few: [front(x, z, False, d) for x in w]
    floors = np.linspace(LOBBY + 1.2, NORTH[0], 35)
    levels = floors[::2]
    for low, high in zip(levels, levels[1:]):
        strip(m, GLASS, line(low, .35, wide[::2]), line(high, .35, wide[::2]), NORTHWARD)
    for z in floors:
        strip(m, DARK, line(z - .14, .25), line(z + .14, .25), NORTHWARD)
        if z < NORTH[0] - 1:
            strip(m, GREY, line(z + .85, .27), line(z + .95, .27), NORTHWARD)
    for w in wide[1:-1]:
        strip(m, DARK, [front(w - .0024, z, False, .2) for z in levels[::2]] + [front(w - .0024, NORTH[0], False, .2)],
              [front(w + .0024, z, False, .2) for z in levels[::2]] + [front(w + .0024, NORTH[0], False, .2)], NORTHWARD)
    strip(m, DARK, line(LOBBY, .15), line(LOBBY + 1.25, .15), NORTHWARD)
    strip(m, DARK, line(NORTH[0], .15), line(NORTH[1], .15), NORTHWARD)
    strip(m, WHITE, line(NORTH[1] - .15, .1), line(NORTH[1] + .2, .1), NORTHWARD)
    strip(m, GREY, line(NORTH[1] + .2, .1), [garden(w, NORTH[1] + .2, False) for w in few], UP)
    ground_floor(m, False, LOBBY, .15)
    glass_wall(m, False, NORTH[1] + .2)
    # The canopy over the entrance, from OSM.
    e, n = zip((-9.9, 26.9), (16.8, 23.3))
    ends = [np.array([x, 0, -y]) for x, y in zip(e, n)]
    out = np.array([.133, 0, -.991]) * 2.2
    prism(m, WHITE, [[p - out + UP * 6, p + out + UP * 6, p + out + UP * 6.4, p - out + UP * 6.4] for p in ends])


def ground_floor(m, south, top, deep):
    """Glass behind round columns, under a dark ceiling."""
    wide = np.linspace(-.96, .96, 8)
    look = SOUTH if south else NORTHWARD
    line = lambda z, d: [front(w, z, south, d) for w in wide]
    strip(m, DARK, line(top, deep), line(top, 3), DOWN)
    strip(m, DEEP, line(.4, 2.8), line(top, 2.8), look)
    strip(m, DARK, line(FOOT, 2.6), line(.4, 2.6), look)
    strip(m, DARK, line(.4, 2.6), line(.4, 2.9), UP)
    for w in np.linspace(-.96, .96, 22)[1:-1]:
        p, q = front(w, .4, south, 2.7), front(w, top, south, 2.7)
        across = way(.06, 0)
        quad(m, GREY, p - across, p + across, q + across, q - across, look)
    turn = np.arange(8) * np.pi / 4
    for w in (-.66, -.33, 0, .33, .66):
        rows = [[front(w, z, south, 1.2) + way(.45 * np.cos(a), .45 * np.sin(a)) for a in turn] for z in (FOOT, top)]
        prism(m, WHITE, rows)


def top(m):
    """The roof: one white blade in each bay, solar panels on some of them, and dark gaps between them."""
    reach = np.linspace(-.93, .93, 13)
    for i in range(BAYS):
        s, t = (i + .02) / BAYS, (i + .8) / BAYS
        track = i in (4, 18, 29)            # the rails of the window cleaning cranes
        if track:
            t = (i + .5) / BAYS
        if i == 0 or i == BAYS - 1:
            s, t = (.021, t) if i == 0 else (s, .979)
        low, high = [roof(s, w, -.3) for w in reach], [roof(t, w, -.1 if track else .1) for w in reach]
        strip(m, GREY if track else WHITE, low, high, UP)
        back = [p - [0, .5, 0] for p in high]
        strip(m, WHITE, high, back, NORTHWARD)
        open_end = i < SOUTH_BAYS or i >= NORTH_BAYS
        if open_end:
            strip(m, WHITE, [p - [0, .12, 0] for p in low], [p - [0, .12, 0] for p in high], DOWN)
        else:
            strip(m, DARK, [roof(i / BAYS, w, -.62) for w in reach], [roof((i + 1) / BAYS, w, -.62) for w in reach], UP)
        if 5 <= i <= 17:
            for hand in (-1, 1):
                w = hand * np.linspace(.36 if i > 15 else .2, .84, 5)
                a, b = s + .08 / BAYS, t - .06 / BAYS
                strip(m, DARK, [roof(a, x, -.18) for x in w], [roof(b, x, .16) for x in w], UP)
        # The flat white strip along both edges.
        for hand in (-1, 1):
            a, b = [[roof(q, hand * .93, .02), roof(q, hand, 0)] for q in (max(i / BAYS, .02), min((i + 1) / BAYS, .98))]
            quad(m, WHITE, *a, *b[::-1], UP)
            inner = [p - [0, .7, 0] for p in (a[0], b[0])]
            quad(m, WHITE, a[0], b[0], *inner[::-1], way(-hand, 0))
            if open_end:
                quad(m, WHITE, *a, *b[::-1], DOWN)
    # Thin bars under the open ends carry their glass.
    for ends in ((.02, SOUTH_BAYS / BAYS), (NORTH_BAYS / BAYS, .98)):
        for w in np.linspace(-.8, .8, 13):
            rows = [[roof(t, w + x, y) for x, y in ((-.004, -.7), (.004, -.7), (.004, -.5), (-.004, -.5))] for t in np.linspace(*ends, 3)]
            prism(m, WHITE, rows)
    # The parked cranes, as plain boxes.
    for i, u in ((4, 8), (18, 7), (29, -3)):
        p = roof((i + .4) / BAYS, u / 25)
        c = np.linalg.solve(np.array([way(1, 0)[[0, 2]], way(0, 1)[[0, 2]]]).T, (p - at(0, 0, 0))[[0, 2]])
        box(m, WHITE, (c[0] - 1.8, c[0] + 1.8), (c[1] - .8, c[1] + .8), (p[1] - .6, p[1] + 1))


def full():
    m = Model(MATERIALS)
    long_sides(m)
    fins(m, 9)
    south_front(m)
    north_front(m)
    top(m)
    for end in (0, 1):
        frame(m, end, 16, 16)
    return m


def simple():
    """The same shape for afar and for cars and people: flat bands of colour, and the fins as white ridges."""
    m = Model({**MATERIALS, SCREENS: (0x474B4D, .2, .6)})
    levels = [LOBBY, 60, 100, 122, OFFICES]
    steps = np.linspace(0, 1, 9)
    for hand in (-1, 1):
        out = way(hand, 0)
        for low, high in zip([FOOT, *levels], levels):
            strip(m, DEEP if low == FOOT else GLASS, [side(t, low, .5, hand) for t in steps], [side(t, high, .5, hand) for t in steps], out)
        closed = np.linspace(SOUTH_BAYS / BAYS, 1, 8)
        strip(m, TAUPE, [side(t, OFFICES, .5, hand) for t in closed], [side(t, wave(t), .6, hand) for t in closed], out)
        strip(m, DEEP, [side(t, wave(t), .6, hand) for t in closed], [side(t, edge(t), 1, hand) for t in closed], out)
        for i in range(1, BAYS):
            t = i / BAYS
            row = lambda q, deep: [side(t + q / 52, z, deep, hand) for z in levels]
            strip(m, WHITE, row(-.28, .45), row(0, 0), out - NORTHWARD)
            strip(m, WHITE, row(0, 0), row(.28, .45), out + NORTHWARD)
            strip(m, WHITE, *([side(t + q / 60, z, 0, hand) for z in (OFFICES, edge(t))] for q in (-.35, .35)), out)
    wide = np.linspace(-.96, .96, 6)
    for south, look, bands in ((True, SOUTH, ((FOOT, LOBBY, DEEP), (LOBBY, 11.6, TAUPE), (11.6, 60, SCREENS), (60, 100, SCREENS), (100, SCREEN, SCREENS))),
                               (False, NORTHWARD, ((FOOT, LOBBY, DEEP), (LOBBY, 60, GLASS), (60, 100, GLASS), (100, NORTH[0], GLASS), (NORTH[0], NORTH[1], DARK)))):
        for low, high, name in bands:
            strip(m, name, [front(w, low, south, .8) for w in wide], [front(w, high, south, .8) for w in wide], look)
        z = SCREEN if south else NORTH[1]
        t = (SOUTH_BAYS if south else NORTH_BAYS) / BAYS
        foot = [garden(w, z, south) for w in wide]
        strip(m, GREY, [front(w, z, south, .8) for w in wide], foot, UP)
        if south:
            rise = [garden(w, 140.2, south) for w in wide]
            strip(m, GREY, foot, rise, look)
            foot = rise
        strip(m, GREEN, foot, [roof(t, w, -.3) for w in wide], look)
        strip(m, WHITE, *([roof(q, w, -.3) for w in wide] for q in ((0, t) if south else (t, 1))), DOWN)
    reach = np.linspace(-1, 1, 9)
    bays = [0, 5, 12, 19, BAYS]
    for a, b in zip(bays, bays[1:]):
        strip(m, WHITE, [roof(a / BAYS, w) for w in reach], [roof(b / BAYS, w) for w in reach], UP)
    for i in range(5, 18, 2):
        for hand in (-1, 1):
            w = hand * np.linspace(.2, .84, 3)
            strip(m, DARK, [roof((i + .1) / BAYS, x, .25) for x in w], [roof((i + 1.5) / BAYS, x, .25) for x in w], UP)
    for end in (0, 1):
        frame(m, end, 6, 6)
    return m


here = Path(__file__)
full().save(here.with_suffix(".glb"))
simple().save(here.with_name(here.stem + "-far.glb"))
