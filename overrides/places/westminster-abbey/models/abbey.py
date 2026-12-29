"""Shared by the four models of Westminster Abbey: its axes, its heights, its colours, and helpers for walls, windows,
buttresses and pinnacles.

x runs along the church to the east and y to the north, from the middle of the crossing in OSM. z is above sea level.
All in metres."""

import numpy as np
import shapely as s

from kit import Front, Model

LEVEL = 4.9                                 # where the map puts y = 0
TURN = np.radians(-3.84)                    # the way of x, from the long walls in OSM
MIDDLE = np.array([530083.0, 179491.2])     # the middle of the crossing in OSM
DEPTH = 1.6                                 # the foot of all walls. The lowest ground beside them is 3.7 m.

# Heights, from the survey, and from photos of the north, west and south sides whose cameras were fitted to OSM.
SILL, STRING = 9.2, 20.4                    # the mouldings under the windows of the aisles and of the gallery
AISLE, AISLE_TOP = 26.6, 27.9               # the lead roof over the aisles, and the top of its battlements
EAVES, NAVE_TOP, RIDGE = 37.4, 39.5, 47.2   # the cornice, the battlements and the ridge of the nave
NAVE, OUTER = 6.62, 13.05                   # from the axis to the high walls, and to the walls of the aisles

MATERIALS = {
    "stone": (0xA9A294, 0, .9),             # the pale stone of the repairs, and of the west towers
    "stone:honey": (0x93866E, 0, .95),            # the yellow old stone
    "stone:worn": (0x6F6A60, 0, .95),             # dark weathered tops of buttresses and pinnacles
    "lead": (0x777D83, .1, .7),
    "leaded": (0x2F363D, 0, .4),             # old windows. The glass of the map would show rooms behind them.
    "dark": (0x26231F, 0, .9),              # louvres and the shade behind arches
    "wood": (0x40342A, 0, .8),              # doors
}


# Plain shapes.
def at(x, y, z):
    return np.array([x, z - LEVEL, -y])


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way, in x, y and z."""
    look = np.array([look[0], look[2], -look[1]])
    f = np.array([[a, b, c], [a, c, d]])
    f = f[np.linalg.norm(np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0]), axis=1) > 1e-6]
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def flat(m, name, shape, z, up=True):
    """A face of any outline in x and y. z is a number or a function of x and y."""
    high = z if callable(z) else lambda x, y: z
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > 1e-4:
            for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
                m.add(name, [at(*p, high(*p)) for p in (c if up else c[::-1])])


def box(m, name, x0, x1, y0, y1, z0, z1, skip=(0,), top=0):
    """top is the size that the upper face has more on each side."""
    m.hexa(name, [at(x, y, z) for z, e in ((z0, 0), (z1, top)) for x, y in
                  ((x0 - e, y0 - e), (x1 + e, y0 - e), (x1 + e, y1 + e), (x0 - e, y1 + e))], skip)


def block(m, name, spot, way, wide, deep, z0, z1, skip=(0,), top=0):
    """A box that is turned: way looks out from its middle."""
    c, w = np.asarray(spot, float), np.asarray(way, float) / np.linalg.norm(way)
    n = np.array([-w[1], w[0]])
    m.hexa(name, [at(*(c + w * p * (deep / 2 + e) + n * q * (wide / 2 + e)), z) for z, e in ((z0, 0), (z1, top))
                  for p, q in ((-1, 1), (-1, -1), (1, -1), (1, 1))], skip)


def offset(line, d, closed=False):
    """The line moved out by d, with mitred corners."""
    p = np.asarray(line, float)
    ahead = np.diff(np.vstack([p, p[:1]]) if closed else p, axis=0)
    ahead /= np.linalg.norm(ahead, axis=1)[:, None]
    n = np.stack([ahead[:, 1], -ahead[:, 0]], 1)
    before = np.vstack([n[-1:], n[:-1]]) if closed else np.vstack([n[:1], n])
    after = n if closed else np.vstack([n, n[-1:]])
    return p + d * (before + after) / np.maximum(1 + (before * after).sum(1), .3)[:, None]


def band(m, name, line, profile, closed=False, gaps=()):
    """Run a moulding along a line. profile lists (out, z) from the bottom, and the outside is on the right. gaps has the
    numbers of the stretches that stay free."""
    rows = []
    for d, z in profile:
        p = offset(line, d, closed)
        rows.append(np.array([at(*q, z) for q in (np.vstack([p, p[:1]]) if closed else p)]))
    strips(m, name, rows, gaps)


def strips(m, name, rows, gaps=()):
    for low, high in zip(rows, rows[1:]):
        t = np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)])
        if len(gaps):
            t = t[~np.isin(np.arange(len(t)) % (len(low) - 1), gaps)]
        m.add(name, t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6])


def turned(m, name, x, y, rings, sides=8, start=np.pi / 8, part=1.):
    """Turn a profile of (radius, z) about an upright axis. part is the share of a full turn."""
    turn = start + np.arange(sides + 1) * 2 * np.pi * part / sides
    strips(m, name, [np.array([at(x + r * np.cos(t), y + r * np.sin(t), z) for t in turn]) for r, z in rings])


class Face(Front):
    """A wall between two points that has the outside on its right. It counts from the first point, and h is z."""
    def __init__(self, m, a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        self.start, self.size = a, np.linalg.norm(b - a)
        self.step = (b - a) / self.size
        self.way = np.array([self.step[1], -self.step[0]])
        super().__init__(m, a, a + self.step, a + np.array([-self.step[1], self.step[0]]))

    def at(self, a, h, d):
        return super().at(a, h - LEVEL, d)

    def map(self, sh, d):
        return super().map(np.asarray(sh, float) - [0, LEVEL], d)

    def spot(self, a, d):
        return self.start + self.step * a + self.way * d

    def plate(self, name, shape, d=0.):
        """A flat face without sides."""
        self.relief(name, shape, d, d, "none")


# Walls and windows.
def pointed(c, half, foot, spring, rise, steps=3):
    """The outline of an opening with a pointed head."""
    r = (half ** 2 + rise ** 2) / (2 * half)
    if r < half:                            # flatter than a half circle
        t = np.linspace(0, np.pi, 2 * steps + 1)
        return s.Polygon([(c - half, foot), (c + half, foot), *zip(c + half * np.cos(t), spring + rise * np.sin(t))])
    t = np.linspace(0, np.arcsin(min(1, rise / r)), steps + 1)
    right = [(c + half - r + r * np.cos(q), spring + r * np.sin(q)) for q in t]
    left = [(2 * c - x, z) for x, z in right[-2::-1]]
    head = right + left
    return s.Polygon(([(c - half, foot), (c + half, foot)] if spring - foot > .02 else []) + head)


def ring(x, z, r, n=8, turn=0.):
    t = turn + np.arange(n) * 2 * np.pi / n
    return s.Polygon(np.stack([x + r * np.cos(t), z + r * np.sin(t)], 1))


def foils(x, z, r, n=4, turn=0., steps=2):
    """A round opening with n leaves."""
    p = []
    for k in range(n):
        a = turn + k * 2 * np.pi / n
        half = np.pi / n
        p.append((x + .76 * r * np.cos(a - half), z + .76 * r * np.sin(a - half)))
        for q in np.linspace(-.62 * half, .62 * half, steps):
            p.append((x + r * np.cos(a + q), z + r * np.sin(a + q)))
    return s.Polygon(p)


def lights(c, half, foot, spring, count, bar=.16, rise=1.3, steps=2):
    """A row of narrow openings with pointed heads."""
    w = 2 * half / count
    return [pointed(c - half + (k + .5) * w, w / 2 - bar / 2, foot, spring, (w / 2 - bar / 2) * rise, steps) for k in range(count)]


def window(f, wall, shape, holes, deep=.5, back="leaded", bars="stone", hood=None, sides=False):
    """Close an opening with glass and a plate of tracery in front of it. holes are the openings in that plate."""
    f.reveal(wall, shape, -deep)
    f.plate(back, shape, -deep)
    if holes:
        plate = shape.difference(s.union_all(holes))
        f.relief(bars, plate, -deep, -deep + .2, "holes" if sides else "none")
    if hood:                                # a raised moulding round the head
        x0, z0, x1, z1 = shape.bounds
        ring_ = shape.buffer(.22, join_style="mitre", mitre_limit=2).difference(shape)
        ring_ = ring_.intersection(s.box(x0 - 1, hood, x1 + 1, z1 + 2))
        f.plate(bars, ring_, .07)


def two_lights(c, half, foot, spring, rise):
    """The holes of a window with two lights and a rose above them, as in the aisles and high up in the nave."""
    r = .58 * half
    z = spring + .38 * rise
    return [*lights(c, half - .08, foot + .1, spring - .55 * half, 2, .2, 1.35, 2), foils(c, z, r, 4, np.pi / 4)]


def three_roses(c, half, spring, rise):
    """The holes of a gallery window: three round openings under a pointed arch."""
    r = .47 * half
    return [foils(c, spring + .52 * rise, r, 4, np.pi / 4), foils(c - .5 * half, spring + .5 * rise - 1.6 * r, r, 4, np.pi / 4),
            foils(c + .5 * half, spring + .5 * rise - 1.6 * r, r, 4, np.pi / 4)]


def battlements(m, name, a, b, z0, z1, z2, thick=.35, pitch=2.3, share=.55):
    """A parapet from z0 to z1 with teeth up to z2, along a line that has the outside on its right."""
    f = Face(m, a, b)
    n = max(1, round(f.size / pitch))
    w = f.size / n
    f.box(name, 0, f.size, z0, z1, -thick, .06, (0,))
    for k in range(n):
        c = (k + .5) * w
        f.box(name, c - share * w / 2, c + share * w / 2, z1, z2, -thick, .06, (0,))


# Buttresses and pinnacles.
def fin(m, name, spot, way, wide, outline, slope="stone:worn", off=0., under=True, back=False):
    """A slab that stands out from a wall. outline lists (out, z). Its sloping tops have another material. back is
    for one that stands free."""
    p0, w = np.asarray(spot, float), np.asarray(way, float) / np.linalg.norm(way)
    n = np.array([-w[1], w[0]])
    ring_ = s.geometry.polygon.orient(s.Polygon(outline))
    c = np.asarray(ring_.exterior.coords)[:-1]
    put = lambda q, e: at(*(p0 + w * q[0] + n * (off + e * wide / 2)), q[1])
    for t in s.get_parts(s.constrained_delaunay_triangles(ring_)):
        k = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
        m.add(name, [[put(q, -1) for q in k], [put(q, 1) for q in k[::-1]]])
    for a, b in zip(c, np.roll(c, -1, axis=0)):
        d = b - a
        look = np.array([d[1], -d[0]]) / np.linalg.norm(d)
        if a[1] <= DEPTH + .01 and b[1] <= DEPTH + .01 or not back and abs(a[0]) < .01 and abs(b[0]) < .01:
            continue                        # under the ground, or against the wall
        if not under and look[1] < -.3 or not under and look[0] > .9:
            continue
        quad(m, slope if look[1] > .25 else name, put(a, -1), put(b, -1), put(b, 1), put(a, 1), [*(w * look[0]), look[1]])


def steps(*rows):
    """The outline of a buttress. Each row is how far it stands out, and the height where that ends. The next row starts
    a little higher, after a sloping top."""
    p = [(0, DEPTH), (rows[0][0], DEPTH)]
    for (d, z), after in zip(rows, [*rows[1:], None]):
        p.append((d, z))
        if after:
            p.append((after[0], z + 1.7 * (d - after[0])))
    return [*p, (0, rows[-1][1])]


def flier(m, name, spot, way, wide, long, top0, top1, low0, low1, bulge=.22, n=4, start=0., off=0.):
    """A flying buttress. top is the sloping back, low the curved underside, at the wall and at the far end."""
    t = np.linspace(0, 1, n + 1)
    x = start + (long - start) * t
    # The underside is a quarter of a circle that hangs steeper at the far end.
    z = low0 + (low1 - low0) * (1 - np.sqrt(np.maximum(0, 1 - t ** 2))) * (1 - bulge) + (low1 - low0) * t * bulge
    fin(m, name, spot, way, wide, [(start, top0), *zip(x, z), (long, top1)], off=off)


def spire(m, x, y, r, z0, z1, sides=4, start=np.pi / 4, name="stone:worn", finial="stone", eave=.18, knob=True):
    """The pointed top of a pinnacle, with a small flower on it."""
    turned(m, name, x, y, [(r, z0 - .12), (r + eave, z0), (.09, z1 - .5 if knob else z1)], sides, start)
    if knob:
        turned(m, finial, x, y, [(.06, z1 - .55), (.27, z1 - .15), (0, z1 + .2)], 4, start)


def pinnacle(m, x, y, half, z0, z1, z2, way=0., name="stone"):
    """A square shaft with a pointed top. way is its turn."""
    turned(m, name, x, y, [(half * 2 ** .5, z0), (half * 2 ** .5, z1)], 4, np.pi / 4 + way)
    spire(m, x, y, half * 2 ** .5, z1, z2, 4, np.pi / 4 + way)


def gablet(f, name, c, half, z0, rise, d0, d1, top="stone:worn"):
    """A small steep gable that stands out from a wall."""
    a, b, p = (c - half, z0), (c + half, z0), (c, z0 + rise)
    f.plate(name, s.Polygon([a, b, p]), d1)
    for q, look in ((a, -1), (b, 1)):
        out = f.step * look
        quad(f.m, top, f.at(*q, d0), f.at(*q, d1), f.at(*p, d1), f.at(*p, d0), [*out, .5])


def figure(m, x, y, z, high, way, name="stone", sides=4):
    """A standing statue in a long robe."""
    a = np.arctan2(way[1], way[0])
    turned(m, name, x, y, [(r * high, z + h * high) for r, h in
                           ((.17, 0), (.13, .4), (.18, .72), (.06, .83), (.085, .9), (0, 1))], sides, a)


def figure_in_niche(f, c, z, high, d, name="stone", half=.42):
    """A statue on a small bracket under a pointed canopy."""
    f.box(name, c - half * .7, c + half * .7, z - .35, z, d - .1, d + .55, (1,)[:0])
    figure(f.m, *f.spot(c, d + .25), z, high, f.way, name)
    gablet(f, name, c, half, z + high + .1, half * 2.2, d, d + .55, name)


def rib(f, name, c, wide, z0, z1, d0, d1):
    """An upright bar on a wall, without its ends."""
    f.box(name, c - wide / 2, c + wide / 2, z0, z1, d0, d1, (0, 1, 4))


def roof(m, name, a, b, half, eave, ridge, ends=(None, None)):
    """A steep roof along the line from a to b, with its eaves at a distance of half. ends have the material of a gable."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    w = (b - a) / np.linalg.norm(b - a)
    n = np.array([-w[1], w[0]])
    for q in (-1, 1):
        quad(m, name, at(*(a + q * n * half), eave), at(*(b + q * n * half), eave), at(*b, ridge), at(*a, ridge), [*(q * n), 1])
    for p, look, mat in ((a, -w, ends[0]), (b, w, ends[1])):
        if mat:
            t = np.array([at(*(p - n * half), eave), at(*(p + n * half), eave), at(*p, ridge)])
            k = np.cross(t[1] - t[0], t[2] - t[0])
            m.add(mat, t if k @ [look[0], 0, -look[1]] > 0 else t[::-1])


def rolls(m, name, a, b, half, eave, ridge, pitch, high=.09, sides=(-1, 1)):
    """The upright seams of a lead roof."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    long = np.linalg.norm(b - a)
    w = (b - a) / long
    n = np.array([-w[1], w[0]])
    count = int(long / pitch)
    slope = np.array([ridge - eave, half]) / np.hypot(half, ridge - eave)
    for q in sides:
        for k in range(count):
            c = a + w * (k + .5) * long / count
            low, top = at(*(c + q * n * half), eave), at(*c, ridge)
            up = at(*(q * n * slope[0]), slope[1] + LEVEL) * high
            side = at(*(w * .07), LEVEL)
            for e in (-1, 1):
                quad(m, name, low + e * side, low + up, top + up, top + e * side, [*(e * w), .2])


def path(shape):
    """The corners of the outside of a shape, anticlockwise, so that the outside is on the right."""
    return np.asarray(s.geometry.polygon.orient(shape).exterior.coords)[:-1]


def finish(m, point, file, level=LEVEL):
    """Turn a model from the axes of the church to those of the map, and write it. level is where the map puts y = 0."""
    east, north = MIDDLE - point
    c, t = np.cos(TURN), np.sin(TURN)
    for parts in m.tris.values():
        for k, p in enumerate(parts):
            x, h, z = np.moveaxis(p, -1, 0)
            parts[k] = np.stack([east + x * c + z * t, h + LEVEL - level, -(north + x * t - z * c)], -1)
    m.save(file)
