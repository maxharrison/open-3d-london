"""Westminster Cathedral, by John Francis Bentley, 1895 to 1910: a Byzantine church of red brick with bands of pale stone,
four shallow domes behind each other and a slender bell tower.

x goes to the right as seen from the piazza, y into the church, z is above sea level, all in metres. OSM gives the outline,
and the survey the roofs, the domes and the turrets. In OSM the domes lie 1.3 m to the right and the two turrets at the
apse 2.4 m to the left of the survey, so the survey decides. The front and the bell tower were measured in two photos,
whose cameras were fitted to the outline and the turrets. They agree to about .5 m. The south side is seen in no photo and
repeats the north side."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

LEVEL = 5.06                                # where the map puts y = 0
DEPTH = 2.5                                 # the foot of all walls. The ground falls to 4.6 m behind the apse
BRICK, STONE, SLATE, LEAD, COPPER, GLASS, DARK, GOLD = "brick", "stone", "slate", "lead", "copper", "glass", "dark", "gold"
MATERIALS = {BRICK: (0x966B57, 0, .9), STONE: (0xACA79C, 0, .85), SLATE: (0x56544F, 0, .9), LEAD: (0x7F878B, 0, .7),
             COPPER: (0x84998B, 0, .8), GLASS: (0x2C343A, .1, .2), DARK: (0x382C26, 0, .9), GOLD: (0x94774A, 0, .7)}

# From far away the bands melt into one colour. The simple file has it in place of gold, and keeps real bands on the tower.
MIX = "mix"
SIMPLE = {k: v for k, v in MATERIALS.items() if k != GOLD} | {MIX: (0x9E8374, 0, .9)}

BEARING = np.radians(146.03)                # the way of y
U, V = np.array([np.sin(BEARING + np.pi / 2), np.cos(BEARING + np.pi / 2)]), np.array([np.sin(BEARING), np.cos(BEARING)])
CORNER = np.array([529224 - 529250, 179116 - 179075])               # x = 0, y = 0, seen from the origin of the entry

AXIS = .9                                   # the middle of the church
FLOOR, PLINTH = 7, 7.75                     # the floor of the porch, and the top of the granite foot of the walls
ROW, WHITE = .93, .34                       # from band to band on the front, and the height of a white band
FIRST = 8.75                                # the top of a white band, from which all others count
NAVE, EAVES = 10.9, 35.2                    # half the width of the nave, and the top of its walls
AISLE = 16.2                                # half the width up to the walls with the half-round windows
LEFT, RIGHT = -24.2, 23.7                   # the outer walls
DOMES = 16, 36.5, 57
TOWER, HALF = (-19.4, 12), 4.85             # the middle of the bell tower and half its width
TIER = 1.36                                 # from band to band on the tower
CROSSING, WIDE = 77.5, 12                   # the middle of the fourth dome and half the width of the choir
APSE, ROUND = 90, 9.5                       # the middle of the apse and its radius


def en(a, b):
    return CORNER + a * U + b * V


def at(a, b, z):
    e, n = en(a, b)
    return np.array([e, z - LEVEL, -n])


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def way(a, b, z=0):
    return at(a, b, z) - at(0, 0, 0)


def flat(m, name, shape, z, up=True):
    """A level face of any outline in x and y."""
    for part in s.get_parts(shape):
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
            m.add(name, [at(*p, z) for p in (c if up else c[::-1])])


def box(m, name, s0, s1, v0, v1, z0, z1, skip=(0,)):
    m.hexa(name, [at(a, b, z) for z in (z0, z1) for a, b in ((s0, v0), (s1, v0), (s1, v1), (s0, v1))], skip)


def offset(line, d, closed=False):
    """The line moved out by d, with mitred corners."""
    p = np.asarray(line, float)
    ahead = np.diff(np.vstack([p, p[:1]]) if closed else p, axis=0)
    ahead /= np.linalg.norm(ahead, axis=1)[:, None]
    n = np.stack([ahead[:, 1], -ahead[:, 0]], 1)
    before = np.vstack([n[-1:] if closed else n[:1], n]) if not closed else np.vstack([n[-1:], n[:-1]])
    after = np.vstack([n, n[-1:]]) if not closed else n
    return p + d * (before + after) / (1 + (before * after).sum(1))[:, None]


def band(m, name, line, profile, closed=False):
    """Run a moulding along a line. profile lists (out, z) from the bottom, and the outside is on the right."""
    rows = []
    for d, z in profile:
        p = offset(line, d, closed)
        rows.append(np.array([at(*q, z) for q in (np.vstack([p, p[:1]]) if closed else p)]))
    for low, high in zip(rows, rows[1:]):
        m.add(name, np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)]))


def turned(m, name, a, b, rings, sides, start=0, flutes=False):
    """Turn a profile of (radius, z) about an upright axis."""
    n = sides * (2 if flutes else 1)
    turn = start + np.arange(n + 1) * 2 * np.pi / n
    deep = np.where(np.arange(n + 1) % 2, .9, 1) if flutes else np.ones(n + 1)
    rows = [np.array([at(a + r * k * np.cos(t), b + r * k * np.sin(t), z) for t, k in zip(turn, deep)]) for r, z in rings]
    for low, high in zip(rows, rows[1:]):
        t = np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)])
        m.add(name, t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6])


class Slant(Front):
    """A wall between two points of a line that has the outside on its right. It counts from the first point."""
    def __init__(self, m, a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        step = (b - a) / np.linalg.norm(b - a)
        super().__init__(m, en(*a), en(*(a + step)), en(*(a + np.array([-step[1], step[0]]))))
        self.size = np.linalg.norm(b - a)

    def at(self, a, h, d):
        return super().at(a, h - LEVEL, d)

    def map(self, sh, d):
        return super().map(np.asarray(sh, float) - [0, LEVEL], d)


# Walls with bands. Brick and stone lie beside each other in one face, so that nothing flickers.
def rows(z0, z1, pitch=ROW, white=WHITE, first=FIRST):
    """The white bands between two heights."""
    k = np.arange(np.floor((z0 - first) / pitch), np.ceil((z1 - first) / pitch) + 1)
    return [(max(z0, t - white), min(z1, t)) for t in first + k * pitch if min(z1, t) - max(z0, t - white) > .05]


def face(f, shape, pitch=ROW, white=WHITE, d=0, first=FIRST, plinth=PLINTH):
    """A wall of any outline. Below the plinth it is granite."""
    if MIX in f.m.tris:
        f.relief(MIX, shape, d, d, "none")
        return
    a, z0, b, z1 = shape.bounds
    bands = [s.box(a, x, b, y) for x, y in rows(max(z0, plinth), z1, pitch, white, first)]
    if z0 < plinth:
        bands.append(s.box(a, z0, b, plinth))
    pale = s.union_all(bands)
    f.relief(STONE, shape.intersection(pale), d, d, "none")
    f.relief(BRICK, shape.difference(pale), d, d, "none")


def pier(f, a, b, z0, z1, pitch=ROW, white=WHITE, d=.3, first=FIRST):
    """A flat pier in front of a wall, with bands on its face and plain sides."""
    face(f, s.box(a, z0, b, z1), pitch, white, d, first, 0)
    for x, look in ((a, -1), (b, 1)):
        quad(f.m, BRICK, f.at(x, z0, 0), f.at(x, z0, d), f.at(x, z1, d), f.at(x, z1, 0), look * (f.at(1, 0, 0) - f.at(0, 0, 0)))
    quad(f.m, STONE, f.at(a, z1, 0), f.at(b, z1, 0), f.at(b, z1, d), f.at(a, z1, d), way(0, 0, 1))


def drum(m, ring, z0, z1, pitch=ROW, white=WHITE, first=FIRST, closed=True, plinth=PLINTH, fine=False):
    """The banded walls round a ring of corners."""
    if MIX in m.tris and not fine:
        band(m, MIX, ring, [(0, z0), (0, z1)], closed)
        return
    cuts = [z0] + ([plinth] if z0 < plinth < z1 else [])
    marks = {}
    for x, y in rows(max(z0, plinth), z1, pitch, white, first):
        marks[round(x, 3)] = 1
        cuts += [x, y]
    cuts = sorted({round(c, 3) for c in (*cuts, z1)})
    for x, y in zip(cuts, cuts[1:]):
        band(m, STONE if y <= plinth + .001 or x in marks else BRICK, ring, [(0, x), (0, y)], closed)


def octagon(x, y, r, turn=np.pi / 8, n=8):
    """The corners of an even ring, going round with the outside on the right. r is up to the middle of a face."""
    r /= np.cos(np.pi / n)
    return [(x + r * np.cos(turn + 2 * np.pi * k / n), y + r * np.sin(turn + 2 * np.pi * k / n)) for k in range(n)]


def sides_of(m, ring):
    return [Slant(m, a, b) for a, b in zip(ring, ring[1:] + ring[:1])]


def arched(a, half, foot, spring, steps=8, rise=None):
    t = np.linspace(0, np.pi, steps + 1)
    return s.Polygon([(a - half, foot), (a + half, foot), *((a + half * np.cos(q), spring + (rise or half) * np.sin(q)) for q in t)])


def window(f, a, half, foot, spring, frame=.16, name=GLASS, steps=6, d=0, flat_=False):
    """A window in a frame of stone that stands a little in front of the wall, so that the wall needs no hole."""
    hole = s.box(a - half, foot, a + half, spring) if flat_ else arched(a, half, foot, spring, steps)
    f.relief(name, hole, d + .03, d + .03, "none")
    if frame:
        ring = hole.buffer(frame, join_style="mitre").difference(hole)
        f.relief(STONE, ring, d, d + (.12 if half > .55 else .06), "all" if half > .55 else "none")
    return hole


def stones(f, a, z, r0, r1, n, d=.05, start=0., stop=np.pi, share=.5, name=STONE):
    """Every second stone of an arch, in white."""
    for k in range(n):
        t0 = start + (stop - start) * (k + .5 - share / 2) / n
        t1 = start + (stop - start) * (k + .5 + share / 2) / n
        f.relief(name, s.Polygon([(a + r * np.cos(t), z + r * np.sin(t)) for r, t in ((r0, t0), (r1, t0), (r1, t1), (r0, t1))]), d, d, "none")


def lattice(f, hole, step, d, width=.09, name=STONE):
    """Slanting bars across a large window."""
    a, z0, b, z1 = hole.bounds
    for k in np.arange(a - (z1 - z0), b + (z1 - z0), step):
        for sign in (1, -1):
            line = s.LineString([(k, z0), (k + sign * (z1 - z0), z1)]).buffer(width / 2, cap_style="flat").intersection(hole)
            f.relief(name, line, d, d, "none")


def dome(m, name, x, y, r, z0, rise, n, steps, start=0.):
    t = np.linspace(0, np.pi / 2, steps + 1)
    turned(m, name, x, y, [(r * np.cos(q), z0 + rise * np.sin(q)) for q in t], n, start)


def shallow(m, name, x, y, r, z0, rise, n, steps):
    """A dome that is a piece of a larger ball."""
    ball = (r * r + rise * rise) / 2 / rise
    turned(m, name, x, y, [(r * (1 - k / steps), z0 + rise - ball + np.sqrt(ball ** 2 - (r * (1 - k / steps)) ** 2)) for k in range(steps + 1)], n)


# The bell tower.
def tower(m, far=False):
    x, y = TOWER
    pitch, white = TIER, .42
    first = 70.05
    ring = [(x - HALF, y - HALF), (x + HALF, y - HALF), (x + HALF, y + HALF), (x - HALF, y + HALF)]
    if far:
        drum(m, ring, DEPTH, 24, plinth=0)
        drum(m, ring, 24, 71.3, pitch, white, first, fine=True)
        for f in sides_of(m, ring):
            f.relief(DARK, s.box(HALF - 1.3, 63, HALF + 1.3, 64.6), .04, .04, "none")
    for f in sides_of(m, ring) if not far else ():
        c = f.size / 2
        # Two broad strips with bands, and a bay between them where the bands stop at the windows.
        slits = [(31.3, 33.2), (40.3, 42.2), (48.6, 50.5), (56.6, 58.5)]
        plain = s.union_all([s.box(c - 1.6, a - 2.1, c + 1.6, b + .9) for a, b in slits] + [s.box(c - 1.6, 64.6, c + 1.6, 68.2)])
        loggia = s.union_all([arched(c + q * .75, .62, 61.9, 64) for q in (-1, 1)])
        whole = s.box(0, DEPTH, f.size, 71.3)
        piers = [sorted((c + q * 1.6, c + q * 2.1)) for q in (-1, 1)]           # flat piers beside the bay
        face(f, whole.difference(s.union_all([plain, loggia, *(s.box(a, 29, b, 69.6) for a, b in piers)])), pitch, white, 0, first)
        f.relief(BRICK, plain, 0, 0, "none")
        for a, b in piers:
            pier(f, a, b, 29, 69.6, pitch, white, .14, first)
        for a, b in slits:
            window(f, c, .32, a, b - .3, .17)
        # The open gallery below the top.
        hollow = loggia.buffer(.01)
        f.relief(BRICK, hollow, -1.3, -1.3, "none")
        f.relief(DARK, loggia.buffer(.3, join_style="mitre").difference(loggia), -1.3, 0, "holes", False)
        f.box(STONE, c - 1.42, c + 1.42, 61.9, 63, -.1, .12)
        f.box(STONE, c - .13, c + .13, 63, 64.4, -.3, .05)
        for q in (-1, 1):
            f.relief(STONE, arched(c + q * .75, .78, 63.9, 64).difference(arched(c + q * .75, .62, 60, 64)), 0, .08, "none")
        stones(f, c, 64.55, 1.3, 1.65, 11, .06)
        for k in range(7):
            f.relief(STONE, s.box(c - 1.3 + k * .43 - .09, 66.35, c - 1.3 + k * .43 + .09, 68.2), .04, .04, "none")
        for q in (-3.2, 0, 3.2):
            f.box(STONE, c + q - .55, c + q + .55, 68.75, 69.6, 0, .1, (4,))
        for k in range(12):
            a = c + (k - 5.5) * .76
            f.relief(DARK, arched(a, .15, 70.12, 70.95, 3), .02, .02, "none")
        # A chequered field above the roofs of the church.
        for i in range(6):
            for j in range(9):
                if (i + j) % 2:
                    f.relief(STONE, s.box(c - 1.5 + i * .5, 24.9 + j * .42, c - 1 + i * .5, 25.32 + j * .42), .02, .02, "none")
    band(m, STONE, ring, [(0, 71.3), (.2, 71.4), (.12, 71.8)], True)
    drum(m, offset(ring, .12, True).tolist(), 71.8, 74, 1.1, .4, 72.6)
    band(m, STONE, ring, [(.12, 74), (-.5, 74.05), (-.5, 73.6)], True)
    flat(m, SLATE, s.Polygon(ring), 73.6)
    for q in (-1, 1):
        for r in (-1, 1):
            a, b = x + q * 4.25, y + r * 4.25
            if not far:                     # a round balcony on two faces of each corner
                for f, c in ((Slant(m, *((ring[0], ring[1]) if r < 0 else (ring[2], ring[3]))), 0), (Slant(m, *((ring[1], ring[2]) if q > 0 else (ring[3], ring[0]))), 1)):
                    at_ = (np.array([a, b]) - plan(f.a)) @ (np.array(plan(f.a + f.along)) - plan(f.a))
                    at_ = np.clip(at_, 1.5, f.size - 1.5)
                    t = np.linspace(0, np.pi, 6)
                    for z0, z1, out, name in ((72.7, 73, .5, STONE), (73, 73.35, .62, BRICK), (73.35, 74.05, .7, STONE)):
                        p = [plan(f.a + f.along * (at_ - 1.1 * np.cos(k)) + f.out * (.1 + out * np.sin(k))) for k in t]
                        band(m, name, p, [(0, z0), (0, z1)])
                        fan = [at(*k, z1) for k in p]
                        for i in range(1, len(fan) - 1):
                            m.add(name, up([fan[0], fan[i], fan[i + 1]]))
            corner = [(a - .6, b - .6), (a + .6, b - .6), (a + .6, b + .6), (a - .6, b + .6)]
            drum(m, corner, 73.6, 76, 1.1, .4, 75.2)
            if far:
                band(m, STONE, corner, [(0, 76), (-.6, 77.6)], True)
            else:
                turned(m, STONE, a, b, [(.72, 76), (.72, 76.35), (.6, 76.9), (.25, 77.4), (0, 77.8)], 8, np.pi / 8)
    # The belvedere: two storeys of arches, a white drum and a cap of lead.
    low, high = (octagon(x, y, 4.2, np.pi / 6, 6), octagon(x, y, 3.3, np.pi / 6, 6)) if far else (octagon(x, y, 3.9), octagon(x, y, 3.2))
    drum(m, low, 73.6, 79, 1.05, .38, 78.95)
    band(m, STONE, low, [(0, 79), (-.9, 79.5)] if far else [(0, 79), (.15, 79.05), (.15, 79.25), (-.75, 79.3)], True)
    drum(m, high, 79.2, 83.3, 1.05, .38, 83.2)
    if not far:
        for f in sides_of(m, low):
            c = f.size / 2
            for q in (-.62, .62):
                f.relief(DARK, arched(c + q, .5, 74.4, 77.6, 6), .03, .03, "none")
            f.box(STONE, c - .11, c + .11, 74.2, 77.6, 0, .2, (0, 4))
            stones(f, c, 77.6, 1.15, 1.35, 2, .04, 1.2, 1.94, .9)
        for f in sides_of(m, high):
            c = f.size / 2
            f.relief(DARK, arched(c, .75, 79.4, 80.6, 6), .03, .03, "none")
            f.relief(STONE, arched(c, .9, 80.5, 80.6, 6).difference(arched(c, .75, 79, 80.6, 6)), 0, .08, "none")
            for k in range(4):
                f.relief(STONE, s.box(c - .84 + k * .5, 81.7, c - .66 + k * .5, 82.7), .03, .03, "none")
    for k, (p, q) in enumerate(octagon(0, 0, 1)):
        # A stepped buttress at each corner.
        o = np.array([p, q]) / np.hypot(p, q)
        w = np.array([-o[1], o[0]]) * .28
        c = np.array([x, y])
        for r0, r1, z0, z1, z2 in () if far else ((3.1, 4.7, 73.8, 79.3, 80.6), (3, 3.9, 80.4, 80.7, 82.6)):
            p0, p1 = c + o * r0, c + o * r1
            corners = [at(*(e + g), z) for z, e, g in ((z0, p0, -w), (z0, p1, -w), (z0, p1, w), (z0, p0, w), (z2, p0, -w), (z1, p1, -w), (z1, p1, w), (z2, p0, w))]
            m.hexa(BRICK, corners, (0,))
            quad(m, STONE, *(v + np.array([0, .04, 0]) for v in corners[4:]), way(0, 0, 1))
            if not far:
                turned(m, STONE, *(p1 - o * .15), [(.24, z1), (.26, z1 + .4), (.12, z1 + .6), (.17, z1 + .85), (0, z1 + 1.05)], 5)
    n = 6 if far else 16
    turned(m, STONE, x, y, [(3.3, 83.2), (3.3, 86.4)] if far else [(3.1, 83.2), (3.1, 86), (3.3, 86.2), (3.3, 86.4)], n, np.pi / n)
    turned(m, SLATE, x, y, [(3.35, 86.4), (2.7, 88.8), (0, 90.35)] if far else [(3.35, 86.4), (3.3, 87.3), (2.9, 88.5), (2.1, 89.5), (1, 90.1), (0, 90.35)], n, np.pi / n)
    if not far:
        for k in range(16):                 # the rail round the foot of the cap
            t = k * np.pi / 8
            o = np.array([np.cos(t), np.sin(t)]) * 3.45
            m.beam(DARK, at(x + o[0], y + o[1], 86.4), at(x + o[0] * .98, y + o[1] * .98, 87.5), .1, .1, way(*o))
        turned(m, DARK, x, y, [(.35, 90.2), (.2, 90.7), (.1, 91), (.08, 92.8)], 5)
        for a, z in ((.55, 92), (.35, 92.5)):
            m.hexa(DARK, [at(x + p, y + q, h) for h in (z, z + .13) for p, q in ((-a, -.06), (a, -.06), (a, .06), (-a, .06))])
    else:
        turned(m, DARK, x, y, [(.25, 90.2), (0, 92.9)], 3)


def up(t):
    t = np.asarray(t, float)
    return t if np.cross(t[1] - t[0], t[2] - t[0])[1] > 0 else t[::-1]


def plan(e):
    e = np.asarray(e, float) - CORNER
    return np.array([e @ U, e @ V])


# The turrets.
def front_turret(m, x, far=False):
    """An octagon beside the porch, with an open gallery and a dome of lead."""
    y, r = -.9, 3.05
    ring = octagon(x, y, r)
    if far:
        drum(m, ring, DEPTH, 25.7)
        band(m, STONE, ring, [(0, 25.7), (-.6, 25.9)], True)
        dome(m, LEAD, x, y, 2.6, 25.8, 2.6, 6, 2, np.pi / 8)
        return
    drum(m, ring, DEPTH, 20.8)
    top = octagon(x, y, r - .25)
    drum(m, top, 20.8, 25.7)
    band(m, STONE, ring, [(0, 12.3), (.16, 12.4), (.16, 12.6), (0, 12.7)], True)
    band(m, STONE, ring, [(0, 20.65), (.16, 20.75), (.16, 20.95), (-.25, 21)], True)
    band(m, STONE, top, [(0, 25.6), (.12, 25.7), (.12, 25.85), (-.6, 25.95)], True)
    for f in sides_of(m, ring):
        c = f.size / 2
        for q in (-.62, .62):
            window(f, c + q, .28, 9.85, 11.5, .12, flat_=True)
            window(f, c + q, .22, 13.4, 14.8, .12, flat_=True)
        for q in (-.55, .55):
            f.relief(STONE, arched(c + q, .36, 16.9, 17.8, 5), .03, .03, "none")
    for f in sides_of(m, top):
        c = f.size / 2
        f.relief(DARK, arched(c, .48, 22, 23, 6), .03, .03, "none")
        stones(f, c, 23, .56, .95, 7, .04)
        f.box(STONE, c - .7, c + .7, 21, 22.05, 0, .14, (0, 4))
        f.relief(DARK, s.box(c - .3, 24.65, c + .3, 25.2), .03, .03, "none")
    dome(m, LEAD, x, y, 2.5, 25.9, 2.55, 16, 6, np.pi / 16)
    for k in range(16):                     # round windows in lead round the foot of the dome
        t = (k + .5) * np.pi / 8
        o = np.array([np.cos(t), np.sin(t)])
        f = Slant(m, np.array([x, y]) + o * 2.5 + np.array([o[1], -o[0]]) * .5, np.array([x, y]) + o * 2.5 + np.array([-o[1], o[0]]) * .5)
        if k % 2:
            f.relief(GLASS, arched(.5, .36, 25.9, 26.3, 5), .03, .03, "none")
            f.relief(LEAD, arched(.5, .5, 25.9, 26.3, 5).difference(arched(.5, .36, 25, 26.3, 5)), -.4, .1)
    turned(m, DARK, x, y, [(.12, 28.3), (.22, 28.7), (.08, 28.9), (0, 29.9)], 5)


def nave_turret(m, x, y, z0, r, top, far=False, band_=1.5, first=33.7, arcades=False):
    """A tall octagon with a small dome, at the corners of the nave and of the choir."""
    ring = octagon(x, y, r, 0, 6) if far else octagon(x, y, r)
    drum(m, ring, z0, top, band_, .45, first)
    if far:
        turned(m, STONE, x, y, [(r / np.cos(np.pi / 6), top), (r, top + 1.7)], 6)
        dome(m, SLATE, x, y, r, top + 1.7, 1.9, 6, 2)
        return
    for f in sides_of(m, ring):
        c = f.size / 2
        f.relief(DARK, s.box(c - .45, top - 1.5, c + .45, top - .7), .03, .03, "none")
        if arcades:                         # two rows of open arches
            f.relief(DARK, arched(c - .35, .28, top - 5.2, top - 3.6, 4), .03, .03, "none")
            f.relief(DARK, arched(c + .35, .28, top - 5.2, top - 3.6, 4), .03, .03, "none")
            stones(f, c, top - 1, .5, .8, 5, .04)
        else:
            f.relief(STONE, s.Polygon([(c - .32, top - 2.5), (c, top - 3), (c + .32, top - 2.5), (c, top - 2)]), .03, .03, "none")
    band(m, STONE, ring, [(0, top), (.24, top + .1), (.24, top + .6), (-.6, top + .65)], True)
    n = 12
    b = r * .78
    turned(m, STONE, x, y, [(b, top + .5), (b, top + .75)], n)
    turned(m, BRICK, x, y, [(b, top + .75), (b, top + 1)], n)
    turned(m, STONE, x, y, [(b, top + 1), (b, top + 1.3)], n)
    turned(m, BRICK, x, y, [(b, top + 1.3), (b, top + 1.5)], n)
    turned(m, STONE, x, y, [(b, top + 1.5), (b + .14, top + 1.65), (b + .14, top + 1.85), (b * .85, top + 1.95)], n)
    dome(m, SLATE, x, y, b * .88, top + 1.9, 1.75, n, 4)
    turned(m, STONE, x, y, [(.14, top + 3.6), (.18, top + 3.9), (0, top + 4.3)], 5)


def buttress_turret(m, x, y, far=False):
    ring = octagon(x, y, 1.15, *((np.pi / 4, 4) if far else ()))
    drum(m, ring, 27, 34.6, 1.3, .4, 34.2)
    dome(m, SLATE, x, y, 1.5 if far else 1, 34.6, 1.3, *((4, 1, np.pi / 4) if far else (8, 3, np.pi / 8)))
    if not far:
        band(m, STONE, ring, [(0, 34.4), (.12, 34.45), (.12, 34.65), (-.3, 34.7)], True)


# The west front.
PORCH = -4.4                                # the plane of the arch
PORCH0, PORCH1 = AXIS - 9.2, AXIS + 9.2


def porch(m, far=False):
    """The great portal: a room behind three doors, the arch with its mosaic, and a balustrade on top."""
    f = Slant(m, (PORCH0, PORCH), (PORCH1, PORCH))
    c = f.size / 2
    doors = [(c, 1.5, 11.7), (c - 3.5, .72, 9.85), (c + 3.5, .72, 9.85)]
    holes = [s.box(a - half, FLOOR, a + half, top) for a, half, top in doors]
    whole = s.box(0, DEPTH, f.size, 20.2)
    # The narthex: people stand here. Its inner doors are closed.
    x0, x1, y1 = AXIS - 5.5, AXIS + 5.5, -.9
    ceiling = 11.9
    quad(m, STONE, at(x0, y1, FLOOR), at(x1, y1, FLOOR), at(x1, y1, ceiling), at(x0, y1, ceiling), way(0, -1))
    for x, look in ((x0, 1), (x1, -1)):
        quad(m, STONE, at(x, PORCH + .6, FLOOR), at(x, y1, FLOOR), at(x, y1, ceiling), at(x, PORCH + .6, ceiling), way(look, 0))
    flat(m, STONE, s.box(x0, PORCH + .6, x1, y1), ceiling, False)
    flat(m, STONE, s.box(x0, PORCH + .6, x1, y1).union(s.box(PORCH0 + .1, PORCH - 1.2, PORCH1 - .1, PORCH + .65)), FLOOR)
    inside = s.box(c - 5.5, FLOOR, c + 5.5, ceiling).difference(s.union_all(holes))
    for t in s.get_parts(s.constrained_delaunay_triangles(inside)):        # the back of the front wall
        v = f.map(np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3], -.6)
        m.add(STONE, v if np.dot(np.cross(v[1] - v[0], v[2] - v[0]), f.normal) < 0 else v[::-1])
    g = Slant(m, (x0, y1), (x1, y1))
    for a, half, top in ((5.5, 1.3, 11), (2, .7, 9.6), (9, .7, 9.6)):
        g.relief(DARK, s.box(a - half, FLOOR, a + half, top), .03, .03, "none")
        if not far:
            g.relief(GOLD, s.box(a - .05, FLOOR, a + .05, top), .05, .05, "none")
    side = [((PORCH1, PORCH), (PORCH1, 1)), ((PORCH0, 1), (PORCH0, PORCH))]
    for a, b in side:
        e = Slant(m, a, b)
        face(e, s.box(0, DEPTH, e.size, 19.3))
        e.relief(STONE, s.box(0, 19.3, e.size, 20.2), 0, 0, "none")
    flat(m, LEAD, s.box(PORCH0, PORCH, PORCH1, 1), 19.4)
    spring = 13.4
    big = arched(c, 6.2, spring, spring, 8 if far else 16, 5.8)
    f.relief(STONE, whole.difference(s.union_all([*holes, big])), -.6, 0, "holes")
    if far:
        f.relief(BRICK, big.difference(arched(c, 3.9, spring, spring, 6, 3.2)), -.1, -.1, "none")
        f.relief(LEAD, arched(c, 3.9, spring, spring, 6, 3.2), -.1, -.1, "none")
        f.box(STONE, c - 9.7, c + 9.7, 12.5, 13.35, 0, .6, (4,))
        return
    # The arch in steps, each with its ring of white stones.
    rings = [(6.2, 5.8), (5.45, 5), (4.7, 4.1), (3.9, 3.2)]
    for k, ((a, h), (b, i)) in enumerate(zip(rings, rings[1:])):
        d = -.3 * (k + 1)
        outer, inner = arched(c, a, spring, spring, 16, h), arched(c, b, spring, spring, 16, i)
        f.relief(BRICK if k < 2 else STONE, outer.difference(inner), d - .3, d, "none")
        for t0, t1 in zip(np.linspace(0, np.pi, 17), np.linspace(0, np.pi, 17)[1:]):           # the inside of each step
            p, q = ((c + b * np.cos(t), spring + i * np.sin(t)) for t in (t0, t1))
            quad(m, STONE, f.at(*p, d), f.at(*q, d), f.at(*q, d - .3), f.at(*p, d - .3), f.at(c, spring, 0) - f.at((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0))
        if k < 2:
            n = 27 - 4 * k
            for j in range(n):
                t0, t1 = np.pi * (j + .25) / n, np.pi * (j + .75) / n
                f.relief(STONE, s.Polygon([(c + r * np.cos(t), spring + u * np.sin(t)) for r, u, t in
                                           ((b, i, t0), (a - .12, h - .12, t0), (a - .12, h - .12, t1), (b, i, t1))]), d + .03, d + .03, "none")
    for t0, t1 in zip(np.linspace(0, np.pi, 17), np.linspace(0, np.pi, 17)[1:]):
        p, q = ((c + 6.2 * np.cos(t), spring + 5.8 * np.sin(t)) for t in (t0, t1))
        quad(m, STONE, f.at(*p, 0), f.at(*q, 0), f.at(*q, -.3), f.at(*p, -.3), f.at(c, spring, 0) - f.at((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0))
    f.relief(STONE, arched(c, 6.65, spring, spring, 16, 6.2).difference(arched(c, 6.2, spring - 1, spring, 16, 5.8)), 0, .3)
    # The mosaic as plain fields of colour.
    field = arched(c, 3.9, spring, spring, 16, 3.2)
    f.relief(LEAD, field, -1.15, -1.15, "none")
    f.relief(COPPER, field.intersection(s.box(c - 4, spring, c + 4, spring + .3)), -1.12, -1.12, "none")
    f.relief(GLASS, s.box(c - .72, spring + .3, c + .72, spring + 2.7), -1.12, -1.12, "none")
    for a, half, top, name in ((0, .5, 2.3, BRICK), (-1.35, .3, 2.2, SLATE), (1.35, .3, 2.2, COPPER), (-2.35, .5, 1.5, BRICK), (2.35, .5, 1.5, SLATE)):
        f.relief(name, s.Polygon([(c + a - half, spring + .3), (c + a + half, spring + .3), (c + a + half * .4, spring + top), (c + a - half * .4, spring + top)]), -1.09, -1.09, "none")
        f.relief(GOLD, s.Point(c + a, spring + top + .1).buffer(.2, quad_segs=2), -1.1, -1.1, "none")
    f.box(STONE, c - 6.2, c + 6.2, spring - .1, spring, -1.2, 0)
    # The cornice over the doors, the round pediment and the frames.
    f.box(STONE, 0, f.size, 12.5, 13, 0, .3, (4,))
    f.box(STONE, -.25, f.size + .25, 13, 13.35, 0, .6)
    f.pediment(STONE, c - 2, c + 2, 12.35, 1.1, 0, .6, arc=True)
    for a, half, top in doors:
        hole = s.box(a - half, FLOOR, a + half, top)
        f.relief(STONE, s.box(a - half - .3, FLOOR, a + half + .3, top + .3).difference(hole), 0, .18)
    for q in (-3.5, 3.5):
        for e in (-.45, .45):
            window(f, c + q + e, .24, 10.7, 11.7, .1, DARK, flat_=True)
    # Five columns on a high foot on either side of the doors, with round shields between them.
    for q in (-1, 1):
        a, b = sorted((c + q * 4.55, c + q * 9.1))
        f.box(STONE, a, b, FLOOR, 8.35, 0, .6, (4,))
        f.box(STONE, a - .08, b + .08, 8.35, 8.6, 0, .72)
        f.relief(BRICK, s.union_all([s.box(a + .1, z, b - .1, z + .1) for z in np.arange(9, 12, .5)]), .02, .02, "none")
        for k in range(5):
            x = c + q * (4.95 + .97 * k)
            f.lathe(STONE, x, .38, [(.24, 8.6), (.24, 8.75), (.17, 8.85), (.15, 11.75), (.26, 12.2)], 7)
            f.box(STONE, x - .24, x + .24, 12.2, 12.5, 0, .64, (4,))
            if k < 4:
                f.relief(STONE, s.Point(x + q * .485, 11.05).buffer(.36, quad_segs=2), .02, .3)
        # Above, a balcony and two open arches on columns.
        a, b = sorted((c + q * 6.35, c + q * 9.2))
        f.box(STONE, a, b, 13.35, 14.6, 0, .35, (4,))
        for k in (7.35, 8.55):
            x = c + q * k
            hole = arched(x, .5, 14.7, 18, 8)
            f.relief(BRICK, hole, .02, .02, "none")
            f.relief(DARK, s.box(x - .28, 14.9, x + .28, 15.9), .04, .04, "none")
            f.relief(STONE, s.union_all([s.box(x - .5, z, x + .5, z + .22) for z in (16.6, 17.4)]), .035, .035, "none")
            f.relief(STONE, arched(x, .72, 18, 18, 8).difference(arched(x, .5, 17, 18, 8)), 0, .3)
        for k in (6.75, 7.95, 9.05):
            f.lathe(STONE, c + q * k, .2, [(.2, 14.6), (.14, 14.8), (.13, 17.5), (.22, 17.9)], 6)
    f.box(STONE, 0, f.size, 19.05, 19.3, 0, .35, (4,))
    f.box(STONE, c - 3.3, c + 3.3, 19.3, 20.75, -.5, .2)
    f.box(STONE, 0, f.size, 20.05, 20.25, -.45, .12)
    for q in (-1, 1):
        for k in (4.6, 6.7, 8.2):
            f.relief(DARK, s.box(c + q * k - .5, 19.45, c + q * k + .5, 19.95), .03, .03, "none")
    quad(m, STONE, *(at(x, PORCH + .45, z) for x, z in ((PORCH0, 19.4), (PORCH1, 19.4), (PORCH1, 20.2), (PORCH0, 20.2))), way(0, 1))
    for x in (PORCH0 + 1.4, PORCH1 - 1.4):  # the two flagpoles
        turned(m, STONE, x, PORCH + .9, [(.1, 19.4), (.07, 31), (0, 31.2)], 5)


STEPS = (-13.2, 15)                         # the ends of the floor in front of the porch


def steps(m, soft=False):
    """The steps on three sides of the floor in front. The ground of the map covers the lowest where it lies higher."""
    count, tread, rise, y0, y1 = 7, .42, .16, PORCH - 1.1, .15
    a, b = STEPS
    ring = lambda d: [(b + d, y1), (b + d, y0 - d), (a - d, y0 - d), (a - d, y1)]
    rows_ = [(0, FLOOR)]
    if soft:
        rows_.append((count * tread, FLOOR - count * rise))
    else:
        for k in range(count):
            rows_ += [(k * tread, FLOOR - (k + 1) * rise), ((k + 1) * tread, FLOOR - (k + 1) * rise)]
    rows_.append((count * tread, DEPTH))
    for (d, z), (e, h) in zip(rows_, rows_[1:]):
        p, q = ring(d), ring(e)
        for i, look in enumerate(((1, 0), (0, -1), (-1, 0))):
            quad(m, STONE, at(*p[i], z), at(*p[i + 1], z), at(*q[i + 1], h), at(*q[i], h), way(*look, 1))
    for x0, x1 in ((a, PORCH0 + .1), (PORCH1 - .1, b)):
        flat(m, STONE, s.box(x0, y0, x1, y1), FLOOR)
    if not soft:
        for x in (AXIS - 2.4, AXIS + 2.4):  # two handrails
            p, q = at(x, y0 + .3, FLOOR + .95), at(x, y0 - 2.4, FLOOR + .1)
            m.beam(DARK, p, q, .07, .07, way(0, 0, 1))
            for e, h in ((p, FLOOR - LEVEL), (q, 0)):
                m.beam(DARK, [e[0], h, e[2]], e, .07, .07, way(1, 0))


def fore(m, far=False):
    """The storey between the porch and the great window."""
    y0, y1, a, b, top = .6, 4.4, AXIS - 7.9, AXIS + 7.6, 27.75
    f = Slant(m, (a, y0), (b, y0))
    c = AXIS - a
    p, w = 1.12, .4
    face(f, s.box(0, 19.4, f.size, top), p, w, 0, 26.6, 0)
    for u, v in (((b, y0), (b, y1)), ((a, y1), (a, y0))):
        e = Slant(m, u, v)
        face(e, s.box(0, 19.4, e.size, top), p, w, 0, 26.6, 0)
    flat(m, LEAD, s.box(a, y0, b, y1), top)
    gable = s.Polygon([(c - 3.7, 27.7), (c + 3.7, 27.7), (c + 3.7, 28.55), (c, 30), (c - 3.7, 28.55)])
    if far:
        for x in (-4.4, 0, 4.4):
            f.relief(GLASS, s.box(c + x - .8, 21.2, c + x + .8, 23.8), .03, .03, "none")
        f.relief(BRICK, gable, 0, 0, "none")
        return
    f.relief(BRICK, gable, -.6, 0)
    for k in range(-5, 6):
        z = 30 - abs(k) * .62 * 1.45 / 3.7 - .25
        f.relief(STONE, s.box(c + k * .62 - .1, 27.75, c + k * .62 + .1, max(28.4, z - .1)), .03, .03, "none")
    f.relief(STONE, s.box(c - .9, 28.3, c + .9, 29.1), .05, .1)
    f.box(STONE, 0, f.size, 27.4, 27.75, -.3, .16)
    for x in (-4.4, 0, 4.4):
        window(f, c + x, .85, 20.4, 23.1, .2, GLASS, 8)
        stones(f, c + x, 23.1, 1.1, 1.95, 11, .05, share=.72)
        for k in range(3):                  # three shells above each window
            f.relief(STONE, arched(c + x - 1.05 + 1.05 * k, .42, 26.75, 26.75, 6), .03, .08)
    for x in (-6.6, -2.2, 2.2, 6.6):
        pier(f, c + x - .5, c + x + .5, 19.4, 26.2, 1.12, .4, .4, 26.6)
        f.gable(STONE, c + x - .55, c + x + .55, 26.2, .55, 0, .45)
        f.box(STONE, c + x - .5, c + x + .5, 26.7, 27.75, 0, .22, (4,))


def nave_front(m, far=False):
    y = 4.3
    a, b = AXIS - NAVE, AXIS + NAVE
    f = Slant(m, (a, y), (b, y))
    c = f.size / 2
    big = arched(c, 5.3, 28.2, 29.6, 6 if far else 16, 3.1)
    if far:
        face(f, s.box(0, 18, f.size, EAVES))
        f.relief(GLASS, big, .03, .03, "none")
        return
    face(f, s.box(0, 18, f.size, 30.5).difference(big), 1.45, .45, 0, 30.7, 0)
    f.relief(BRICK, s.box(0, 30.5, f.size, EAVES).difference(big), 0, 0, "none")
    f.relief(GLASS, big, -.4, -.4, "none")
    lattice(f, big, .95, -.35, .16)
    f.relief(STONE, big.buffer(.12).difference(big), -.4, .06, "holes")
    for j in range(23):                     # the ring of white stones
        t0, t1 = np.pi * (j + .25) / 23, np.pi * (j + .75) / 23
        f.relief(STONE, s.Polygon([(c + r * np.cos(t), 29.6 + u * np.sin(t)) for r, u, t in ((5.45, 3.25, t0), (6.05, 3.85, t0), (6.05, 3.85, t1), (5.45, 3.25, t1))]), .04, .04, "none")
    for q in (-1, 1):
        pier(f, *sorted((c + q * 1.75, c + q * 2.65)), 28, 35.4, 1.1, .42, .5, 34.8)
        x = c + q * 4.4
        f.relief(STONE, s.Polygon([(x - .75, 34.2), (x, 34.9), (x + .75, 34.2), (x + .75, 33.4), (x, 32.7), (x - .75, 33.4)]), 0, .1)
        for k in (3.3, 5.5):
            f.relief(STONE, s.box(c + q * k - .09, 33.2, c + q * k + .09, 34.9), .03, .03, "none")
    for k in range(-2, 3):
        f.relief(STONE, s.box(c + k * .7 - .1, 33.6, c + k * .7 + .1, 34.9), .03, .03, "none")
    f.box(STONE, 0, f.size, 34.95, EAVES, -.4, .12, (4,))


def wings(m, far=False):
    """The two low wings of the front."""
    # The right one, with an open gallery over a half-round window.
    y, top = -1.5, 19.9
    f = Slant(m, (14.5, y), (RIGHT, y))
    c = 6
    gallery = s.union_all([arched(c - 2.05 + 1.37 * k, .56, 15.7, 17.9, 6) for k in range(4)])
    wall = s.box(0, DEPTH, f.size, top)
    if far:
        face(f, wall)
        f.relief(GLASS, arched(c, 2.7, 11.95, 11.95, 8, 2.5), .03, .03, "none")
        f.relief(DARK, gallery.envelope, .03, .03, "none")
    else:
        plain = s.box(c - 3.5, 11.9, c + 3.5, 15.4)
        face(f, wall.difference(s.union_all([gallery, plain])))
        f.relief(BRICK, plain, 0, 0, "none")
        f.relief(BRICK, gallery.buffer(.01), -1.4, -1.4, "none")
        f.relief(STONE, s.union_all([s.box(c - 2.7, z, c + 2.7, z + .3) for z in (16.2, 17.1)]).intersection(gallery), -1.37, -1.37, "none")
        f.relief(BRICK, gallery.buffer(.3, join_style="mitre").difference(gallery), -1.4, 0, "holes", False)
        for k in range(5):
            f.lathe(STONE, c - 2.73 + 1.37 * k, -.1, [(.2, 15.7), (.13, 15.9), (.12, 17.5), (.22, 17.9)], 6)
        for k in range(4):
            x = c - 2.05 + 1.37 * k
            f.relief(STONE, arched(x, .7, 17.9, 17.9, 6).difference(arched(x, .56, 17, 17.9, 6)), 0, .1, "none")
        f.box(STONE, c - 3, c + 3, 15.4, 15.7, -.3, .15)
        for k in range(5):
            x = c - 2.7 + 1.37 * k
            f.relief(STONE, s.Polygon([(x - .3, 19.2), (x, 18.9), (x + .3, 19.2), (x, 19.5)]), .03, .03, "none")
        half = arched(c, 2.7, 11.95, 11.95, 12, 2.5)
        f.relief(GLASS, half, .03, .03, "none")
        lattice(f, half, .8, .05, .1)
        f.relief(STONE, half.buffer(.12).difference(half), 0, .12)
        stones(f, c, 11.95, 2.9, 3.3, 17, .04)
        f.box(STONE, c - 3.4, c + 3.4, 11.7, 11.95, 0, .2)
        for q in (-.62, .62):
            window(f, c + q, .48, 7.85, 9.8, .13)
        stones(f, c, 9.9, 1.35, 1.6, 9, .04)
        for q in (-2.4, 2.4):
            f.relief(STONE, arched(c + q, .5, 9.3, 10.7, 6), .03, .06)
    e = Slant(m, (RIGHT, y), (RIGHT, 8))
    face(e, s.box(0, DEPTH, e.size, top))
    e = Slant(m, (RIGHT, 8), (AXIS + NAVE, 8))
    face(e, s.box(0, 15.5, e.size, top))
    # The left one, below the tower, with pairs of windows.
    f = Slant(m, (LEFT, .1), (-13.5, .1))
    face(f, s.box(0, DEPTH, f.size, 19.3))
    d = Slant(m, (LEFT, 7.5), (LEFT, .1))
    face(d, s.box(0, DEPTH, d.size, 19.3))
    for g, at_ in ((f, (2.9, 6.1)), (d, (3.7,))):
        for c in at_:
            if far:
                g.relief(GLASS, s.box(c - 1.2, 14.4, c + 1.2, 17.2), .03, .03, "none")
                g.relief(GLASS, s.box(c - 1.2, 8, c + 1.2, 11), .03, .03, "none")
                continue
            for q in (-.6, .6):
                window(g, c + q, .46, 14.4, 16.2, .12)
            stones(g, c, 16.6, 1.3, 1.6, 13, .04)
            for q in (-.8, 0, .8):
                window(g, c + q, .32, 8, 9.4, .1)
            half = arched(c, 1.25, 10.1, 10.1, 8, 1.15)
            g.relief(GLASS, half, .03, .03, "none")
            lattice(g, half, .6, .05, .08)
        if not far:
            g.box(STONE, 0, g.size, 12.35, 12.55, 0, .14, (4,))
            c = sum(at_) / len(at_)
            half = arched(c, 1.7, 12.6, 12.6, 8, 1.15)
            g.relief(GLASS, half, .03, .03, "none")
            stones(g, c, 12.2, 2.1, 2.55, 13, .04, .2, np.pi - .2)
            g.box(STONE, 0, g.size, 14.1, 14.3, 0, .1, (4,))
    for ring, z in (([(14.5, y), (RIGHT, y), (RIGHT, 8), (14.5, 8)], top), ([(LEFT, .1), (-13.5, .1), (-13.5, 7.5), (LEFT, 7.5)], 19.3)):
        band(m, STONE, ring, [(0, z), (.12, z + .05), (.12, z + .25), (-.4, z + .28), (-.4, z - 1)] if not far else [(0, z), (0, z + .25), (-.4, z - 1)], True)
        flat(m, SLATE, s.Polygon(offset(ring, -.4, True)), z - 1)
    for a, b in ((-13.6, AXIS - 7.8), (AXIS + 7.5, 14.6)):          # the lead beside the storey over the porch
        flat(m, LEAD, s.box(a, -.2, b, 7.5), 18.6)
    # The wall between the wings, behind the turrets and the storey over the porch.
    for a, b in (((AXIS - NAVE - 3, 4.3), (AXIS - NAVE, 4.3)), ((AXIS + NAVE, 4.3), (AXIS + NAVE + 4, 4.3))):
        g = Slant(m, a, b)
        face(g, s.box(0, 16, g.size, 24), 1.45, .45, 0, 30.7, 0)


# The long sides.
def side(m, sign, far=False):
    """One long side. sign is -1 for the north, where the street runs, and 1 for the south."""
    def wall(x, y0, y1):
        """A wall along y that looks away from the church."""
        return Slant(m, (x, y1), (x, y0)) if sign < 0 else Slant(m, (x, y0), (x, y1))
    spec = 1.15, .4
    outer = LEFT if sign < 0 else RIGHT
    inner = AXIS + sign * AISLE
    # The chapels along the street.
    y0, y1 = (TOWER[1] + HALF, 47) if sign < 0 else (8, 47)
    f = wall(outer, y0, y1)
    face(f, s.box(0, DEPTH, f.size, 16.6), *spec)
    n = round(f.size / 5)
    for k in range(n):
        c = (k + .5) * f.size / n
        if far:
            f.relief(GLASS, s.box(c - 1.1, 8.4, c + 1.1, 12.6), .03, .03, "none")
            continue
        for q in (-.72, .72):
            window(f, c + q, .55, 8.6, 11.3, .14)
        f.relief(GLASS, s.Point(c, 12.6).buffer(.32, quad_segs=2), .03, .03, "none")
        stones(f, c, 11.6, 1.75, 2.05, 15, .04)
        pier(f, max(0, c - f.size / n / 2 - .35), c - f.size / n / 2 + .35, 5, 15.4, 1.15, .4)
        for q in np.arange(-1.9, 2, .76):   # the small arches below the parapet
            f.relief(DARK, arched(c + q, .2, 15.2, 15.6, 3), .02, .02, "none")
    band(m, STONE, [(outer, y1), (outer, y0)] if sign < 0 else [(outer, y0), (outer, y1)], [(0, 16.6), (.15, 16.65), (.15, 16.9), (-.35, 16.95), (-.35, 16)])
    flat(m, SLATE, s.box(min(outer, inner), y0, max(outer, inner), y1), 16)
    # The wall with the half-round windows, and the slope of slate above it.
    a0 = 5 if sign > 0 else 7
    f = wall(inner, a0, 47)
    face(f, s.box(0, 15.5, f.size, 29.2), *spec)
    for y in ((26.5, 42.2) if sign < 0 else (11.5, 26.5, 42.2)):
        c = (47 - y) if sign < 0 else y - a0
        half = arched(c, 3.6, 21.5, 23.5, 5 if far else 12)
        f.relief(GLASS, half, .03, .03, "none")
        if not far:
            f.relief(STONE, half.buffer(.18).difference(half), 0, .14)
            stones(f, c, 23.5, 3.85, 4.5, 21, .04)
            for q in (-1.2, 1.2):
                f.box(BRICK, c + q - .3, c + q + .3, 21.5, 26.6, 0, .25, (0, 4))
            lattice(f, half, 1.1, .05, .1)
            for q in (-1, 1):               # a small half-round dormer in the slates
                turned_half(m, inner - sign * .8, y + q * 3.6, sign)
    buttress_turret(m, AXIS + sign * 15, 36.8, far)
    if sign > 0:
        buttress_turret(m, AXIS + 15, 16.5, far)
    slope = [at(inner, a0, 29.2), at(inner, 69, 29.2), at(AXIS + sign * NAVE, 69, 33.2), at(AXIS + sign * NAVE, a0, 33.2)]
    quad(m, SLATE, *slope, way(sign, 0, 1))
    for y, look in ((a0, -1), (69, 1)):
        quad(m, BRICK, at(inner, y, 16), at(AXIS + sign * NAVE, y, 16), at(AXIS + sign * NAVE, y, 33.2), at(inner, y, 29.2), way(0, look))
    # The top of the nave.
    f = wall(AXIS + sign * NAVE, 4.3, 69)
    face(f, s.box(0, 32.5, f.size, EAVES), 1.3, .5, 0, 34.6, 0)
    if not far:
        for y in np.arange(6.6, 68, 4.9):
            c = f.size - (y - 4.3) if sign < 0 else y - 4.3
            pier(f, c - .45, c + .45, 32.4, 35.4, 1.3, .5, .4, 34.6)
    # The transept: two gables beside each other.
    f = wall(outer, 47, 66.6)
    size = f.size
    shape = s.Polygon([(0, DEPTH), (size, DEPTH), (size, 27.2), (size * .75, 30.6), (size / 2, 27.2), (size / 4, 30.6), (0, 27.2)])
    face(f, shape, *spec)
    for c in (size / 4, size * .75):
        if far:
            f.relief(GLASS, s.box(c - 1.6, 21, c + 1.6, 25.8), .03, .03, "none")
            f.relief(GLASS, s.box(c - 1.6, 8.6, c + 1.6, 13), .03, .03, "none")
            continue
        for q in (-1.15, 0, 1.15):
            window(f, c + q, .45, 21, 24.4 + (.7 if q == 0 else 0), .14)
        stones(f, c, 24.6, 2.1, 2.7, 13, .04)
        for q in (-1, 1):
            window(f, c + q, .6, 9, 11.8, .14)
            window(f, c + q, .4, 15.5, 17.5, .12)
        stones(f, c, 12, 1.95, 2.3, 13, .04)
        for q in (-1, 1):                   # the white edges of the gable
            f.relief(STONE, s.Polygon([(c, 30.6), (c, 30.2), (c + q * size / 4, 26.8), (c + q * size / 4, 27.2)]), 0, .18)
        pier(f, max(0, c - size / 4 - .4), c - size / 4 + .4, 5, 26.4, 1.15, .4, .35)
    ys = [47, 51.9, 56.8, 61.7, 66.6]
    zs = [27.2, 30.6, 27.2, 30.6, 27.2]
    for (p, z), (q, h) in zip(zip(ys, zs), zip(ys[1:], zs[1:])):
        quad(m, SLATE, at(outer, p, z), at(inner - sign * 2, p, z), at(inner - sign * 2, q, h), at(outer, q, h), way(0, 0, 1))
    for y, look in ((47, -1), (66.6, 1)):
        g = Slant(m, *(((min(outer, inner), y), (max(outer, inner), y)) if look < 0 else ((max(outer, inner), y), (min(outer, inner), y))))
        face(g, s.box(0, 15.5 if look < 0 else DEPTH, g.size, 27.2), *spec)
    f = wall(inner, 47, 69)
    f.relief(BRICK, s.box(0, 27, f.size, 29.2), 0, 0, "none")
    f = wall(inner, 66.6, 69)
    f.relief(BRICK, s.box(0, DEPTH, f.size, 27), 0, 0, "none")
    # The square turret with a pyramid of slate.
    x = outer - sign * 1.7
    ring = [(x - 1.7, 66), (x + 1.7, 66), (x + 1.7, 69.4), (x - 1.7, 69.4)]
    drum(m, ring, DEPTH, 31, *spec)
    band(m, STONE, ring, [(0, 31), (.15, 31.05), (.15, 31.3), (0, 31.35)], True)
    band(m, SLATE, ring, [(.05, 31.3), (-1.7, 36)], True)
    if not far:
        for f in sides_of(m, ring):
            for q in (-.6, .6):
                window(f, f.size / 2 + q, .3, 28.4, 29.9, .1, DARK)


def turned_half(m, x, y, sign):
    """A half-round dormer that looks to the side."""
    t = np.linspace(0, np.pi, 6)
    z = 29.35
    front = [at(x + sign * .5, y + .8 * np.cos(q), z + .85 * np.sin(q)) for q in t]
    back = [at(x - sign * 1.7, y + .8 * np.cos(q), z + 1.5 + .05 * np.sin(q)) for q in t]
    for a, b, c, d in zip(front, front[1:], back[1:], back):
        for tri in ([a, b, c], [a, c, d]):
            k = np.cross(tri[1] - tri[0], tri[2] - tri[0])
            if np.linalg.norm(k) > 1e-6:
                m.add(LEAD, up(tri))
    for i in range(1, len(front) - 1):
        tri = [front[0], front[i], front[i + 1]]
        m.add(GLASS, tri if np.dot(np.cross(tri[1] - tri[0], tri[2] - tri[0]), way(sign, 0)) > 0 else tri[::-1])


# The choir and the apse.
def choir(m, far=False):
    spec = 1.4, .45
    a, b = AXIS - WIDE, AXIS + WIDE
    y0, y1, top = 69, 88.5, 32.6
    for sign in (-1, 1):
        x = a if sign < 0 else b
        f = Slant(m, (x, y1), (x, y0)) if sign < 0 else Slant(m, (x, y0), (x, y1))
        c = (y1 - 77.8) if sign < 0 else 77.8 - y0
        gable = s.box(0, DEPTH, f.size, top).union(arched(c, 5.8, top - 1, top - 1, 4 if far else 10, 3.2))
        face(f, gable, *spec)
        half = arched(c, 4.6, 24.5, 28.5, 5 if far else 12, 3.9)
        f.relief(GLASS, half, .03, .03, "none")
        if not far:
            f.relief(STONE, half.buffer(.2).difference(half), 0, .15)
            stones(f, c, 28.4, 4.9, 5.6, 23, .04)
            for q in (-1.6, 1.6):
                pier(f, c + q - .45, c + q + .45, 24.5, 32.4, 1.1, .42, .35)
            lattice(f, half, 1.2, .05, .11)
        t = np.linspace(0, np.pi, 5 if far else 11)       # the lead behind the round top of the wall
        arc_ = [(77.8 + 5.8 * np.cos(q), top - 1 + 3.2 * np.sin(q)) for q in t]
        for (p, z), (q, h) in zip(arc_, arc_[1:]):
            quad(m, LEAD, at(x, p, z), at(x, q, h), at(x - sign * 3.2, q, h), at(x - sign * 3.2, p, z), way(0, 0, 1))
        back = Slant(m, *(((x - sign * 3.2, y0), (x - sign * 3.2, y1)) if sign < 0 else ((x - sign * 3.2, y1), (x - sign * 3.2, y0))))
        k = 77.8 - y0 if sign < 0 else y1 - 77.8
        back.relief(LEAD, arched(k, 5.8, top - .1, top - 1 + .9, 4 if far else 10, 2.3), 0, 0, "none")
        # The chapel beside the choir, with a round end.
        x0, x1 = sorted((x, x + sign * 9.3))
        ring = [(x0, 69), (x1, 69), (x1, 84.5), *[((x0 + x1) / 2 + (x1 - x0) / 2 * np.cos(q), 84.5 + 4.6 * np.sin(q)) for q in np.linspace(0, np.pi, 4 if far else 9)[1:-1]], (x0, 84.5)]
        drum(m, ring, DEPTH, 17.4, 1.6, .45)
        band(m, STONE, ring, [(0, 17.4), (.1, 17.75)] if far else [(0, 17.4), (.15, 17.45), (.15, 17.7), (0, 17.75)], True)
        c_ = ((x0 + x1) / 2, 84.5)
        ridge = [at(c_[0], 69, 19.3), at(*c_, 19.3)]
        pts = [at(*p, 17.7) for p in ring[1:]]
        for p, q in zip(pts, pts[1:]):
            m.add(SLATE, up([p, q, ridge[1]]))
        m.add(SLATE, up([pts[0], ridge[0], ridge[1]]))
        m.add(SLATE, up([pts[-1], at(x0, 69, 17.7), ridge[0]]))
        m.add(SLATE, up([pts[-1], ridge[0], ridge[1]]))
        if not far:
            for f in sides_of(m, ring)[1:]:
                if f.size > 10:
                    for k in range(3):
                        window(f, (k + .5) * f.size / 3, .7, 10.5, 13.5, .18)
                elif f.size > 1.2:
                    window(f, f.size / 2, .45, 12, 14, .14)
    # The low strip along the street.
    ring = [(-23.3, 69.4), (-20.4, 69.4), (-20.4, 82.6), (-23.3, 82.6)]
    drum(m, ring, DEPTH, 12.2, *spec)
    flat(m, SLATE, s.Polygon(ring), 12.2)
    band(m, STONE, ring, [(0, 12.2), (0, 12.45), (-.3, 12.2)], True)
    ring = [(AXIS + WIDE + 9.3, 69.4), (RIGHT, 69.4), (RIGHT, 91), (AXIS + WIDE + 9.3, 91)]
    drum(m, ring, DEPTH, 12.2, *spec)
    flat(m, SLATE, s.Polygon(ring), 12.2)
    flat(m, LEAD, s.box(a, y0, b, y1), top)
    for y, look in ((y0, -1), (y1, 1)):
        f = Slant(m, *(((a, y), (b, y)) if look < 0 else ((b, y), (a, y))))
        face(f, s.box(0, 15 if look < 0 else DEPTH, f.size, top), *spec)
    f = Slant(m, (AXIS + NAVE, 69), (AXIS - NAVE, 69))
    f.relief(BRICK, s.box(0, 32, f.size, EAVES), 0, 0, "none")
    # The fourth dome stands on a ring of copper with sloping buttresses.
    n = 10 if far else 24
    c = AXIS + .2, CROSSING
    turned(m, COPPER, *c, [(9.9, top), (8.4, 36.4), (6.5, 36.9)] if far else [(9.6, top), (8.6, 34.2), (8.2, 36), (8.7, 36.2), (8.7, 36.5), (6.5, 36.9)], n, np.pi / n)
    shallow(m, COPPER, *c, 6.5, 36.8, 2.4, n, 2 if far else 5)
    if not far:
        for k in range(24):
            t = k * np.pi / 12
            o = np.array([np.cos(t), np.sin(t)])
            w = np.array([-o[1], o[0]]) * .22
            p = [np.array(c) + o * r for r in (10.3, 9, 8.9, 8)]
            corners = [at(*(e + g), z) for z, e, g in ((top, p[3], -w), (top, p[0], -w), (top, p[0], w), (top, p[3], w), (36.1, p[3], -w), (36.1, p[2], -w), (36.1, p[2], w), (36.1, p[3], w))]
            m.hexa(COPPER, corners, (0,))
            if k % 2:
                e = np.pi / 24
                o = np.array([np.cos(t + e), np.sin(t + e)])
                mid = np.array(c) + o * 8.55
                g = Slant(m, mid + np.array([o[1], -o[0]]) * .6, mid + np.array([-o[1], o[0]]) * .6)
                g.relief(DARK, arched(.6, .42, 33.6, 35, 5), .1, .1, "none")
        turned(m, COPPER, *c, [(.7, 39.1), (.7, 39.5), (.3, 39.7), (0, 39.8)], 8)
    # The apse with its gallery and a roof like half a cone.
    x, n = 1.1, 5 if far else 14
    arc_ = [(x + ROUND * np.cos(q), APSE + 2 + ROUND * np.sin(q)) for q in np.linspace(0, np.pi, n + 1)]
    ring = [(x + ROUND, y1), *arc_, (x - ROUND, y1)]
    drum(m, ring, DEPTH, 25, 1.7, .5, closed=False)
    band(m, STONE, ring, [(0, 25), (.1, 25.4)] if far else [(0, 25), (.2, 25.05), (.2, 25.35), (0, 25.4)])
    apex = [at(x, y1, 30.4), at(x, APSE + 2, 30.4)]
    pts = [at(*p, 25.35) for p in ring]
    for p, q in zip(pts[1:], pts[2:-1]):
        m.add(SLATE, up([p, q, apex[1]]))
    for p, q in ((pts[0], pts[1]), (pts[-2], pts[-1])):
        quad(m, SLATE, p, q, *(apex[::-1] if p is pts[0] else apex), way(0, 0, 1))
    if not far:
        for i, f in enumerate([Slant(m, p, q) for p, q in zip(ring, ring[1:])][1:-1]):
            c = f.size / 2
            for q in (-.5, .5):
                f.relief(DARK, arched(c + q, .34, 22, 23.6, 4), .03, .03, "none")
            f.box(STONE, 0, f.size, 21.5, 21.8, 0, .15, (4,))
            if i % 3 == 1:
                window(f, c, .5, 17, 19, .16)
    for q in (-10, 10.3):
        nave_turret(m, AXIS + q, 88.7, DEPTH, 2.35, 39, far, 1.4, 33, True)


def sacristy(m, far=False):
    """The low wing behind the choir that leads to the clergy house."""
    spec = 1.4, .45
    ring = [(9.4, 90.8), (23.8, 90.8), (23.8, 94), (9.4, 94)]
    drum(m, ring, DEPTH, 15.5, *spec)
    flat(m, SLATE, s.Polygon(ring), 15.5)
    a, b, y0, y1 = 10.3, 27.4, 93.9, 104.8
    for f in (Slant(m, (a, y0), (b, y0)), Slant(m, (b, y1), (a, y1))):
        face(f, s.box(0, DEPTH, f.size, 15), *spec)
        if not far:
            for k in range(4):
                window(f, (k + .5) * f.size / 4, .6, 10.5, 12.8, .15)
    middle = (y0 + y1) / 2
    for f in (Slant(m, (b, y0), (b, y1)), Slant(m, (a, y1), (a, y0))):
        face(f, s.Polygon([(0, DEPTH), (f.size, DEPTH), (f.size, 15), (f.size / 2, 19.3), (0, 15)]), *spec)
    for y in (y0, y1):
        quad(m, SLATE, at(a, y, 15), at(b, y, 15), at(b, middle, 19.3), at(a, middle, 19.3), way(0, 0, 1))


def domes(m, far=False):
    flat(m, LEAD, s.box(AXIS - NAVE, 4.3, AXIS + NAVE, 69), EAVES)
    n = 10 if far else 32
    for y in DOMES:
        if not far:
            turned(m, COPPER, AXIS + .2, y, [(9.5, EAVES - .2), (9.5, EAVES + .35), (9.3, EAVES + .4)], n)
        shallow(m, COPPER, AXIS + .2, y, 9.6 if far else 9.4, EAVES - .1 if far else EAVES + .35, 5.8 if far else 5.4, n, 3 if far else 6)
        if not far:
            turned(m, COPPER, AXIS + .2, y, [(.85, 40.8), (.85, 41.3), (.4, 41.55), (0, 41.65)], 10)


def model(far=False):
    m = Model(SIMPLE if far else MATERIALS)
    tower(m, far)
    front_turret(m, AXIS - 12.3, far), front_turret(m, AXIS + 12.2, far)
    porch(m, far)
    steps(m, far)
    fore(m, far)
    nave_front(m, far)
    for q in (-8.4, 8.3):
        nave_turret(m, AXIS + q, 4.4, 17, 2.1, 36.6, far)
    wings(m, far)
    for sign in (-1, 1):
        side(m, sign, far)
    choir(m, far)
    sacristy(m, far)
    domes(m, far)
    return m


here = Path(__file__)
model().save(here.with_suffix(".glb"))
model(True).save(here.with_name(here.stem + "-far.glb"))
