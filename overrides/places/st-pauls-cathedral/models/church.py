"""Shared by the two models of St Paul's Cathedral: its axes, the line of its walls, the heights of its storeys, mouldings,
columns and statues.

x runs along the church to the east and y to the north, from the middle of the dome in OSM. z is above sea level. All in
metres. The church is alike on both sides of y = 0, so most parts are drawn for the south side and then mirrored."""

import json
import struct

import numpy as np
import scipy.sparse as sparse
import shapely as s

from kit import Front, Model

LEVEL = 16.92                               # where the map puts y = 0
TURN = np.radians(7.6)                      # the way of x, from the long walls in OSM
DOME = np.array([532054.92, 181142.82])     # the middle of the dome in OSM
DEPTH = 13.                                 # the foot of all walls. The ground falls to 15.2 m in the south-west

# Heights, from two photos of the south front and one of the west front, whose cameras were fitted to OSM and the survey.
FLOOR = 19.85                               # the floor of the porches
PLINTH = 20.45                              # the foot of the lower pilasters
CAP = 30.5                                  # the foot of the lower capitals
LOW, LOW_TOP = 31.85, 34.6                  # the lower entablature
FOOT = 34.75                                # the foot of the upper pilasters
CAP2 = 44.15                                # the foot of the upper capitals
HIGH, TOP = 45.5, 47.75                     # the upper entablature
RAIL = 49.95                                # the top of the balustrade

# The line of the walls on the south side, from the west front to the middle of the apse. The outside is on the right.
APSE, ROUND, OUT = 61.1, 8.8, 9.35          # the middle of the apse, its radius, and that of its pairs of columns


def arc(x, y, r, a, b, n):
    return [(x + r * np.cos(t), y + r * np.sin(t)) for t in np.radians(np.linspace(a, b, n + 1))]


TOWER_LINE = [(-83.9, -17.1), (-83.9, -23.8), (-84.5, -23.8), (-84.5, -27.4), (-81, -27.4), (-81, -26.8), (-74, -26.8), (-74, -27.4),
              (-70.6, -27.4), (-70.6, -26.9), (-57.6, -26.9), (-57.6, -27.4), (-53.7, -27.4), (-53.7, -18.7)]
NAVE_LINE = [(-46.9, -18.7), (-46.9, -19.4), (-43, -19.4), (-43, -18.7), (-36, -18.7), (-36, -19.4), (-32.4, -19.4), (-32.4, -18.7),
             (-25, -18.7)]
HALF_LINE = [(-25, -21.7), (-25.7, -21.7), (-25.7, -25.8), (-21.6, -25.8), (-21.6, -25.2), (-18.8, -25.2), (-18.8, -32.3), (-19.4, -32.3),
             (-19.4, -36.3), (-18.6, -36.3), (-18.6, -37), (-18, -37), (-18, -37.7), (-14.5, -37.7), (-14.5, -37.2), (-9.1, -37.2),
             (-9.1, -37.8)]
CHOIR_LINE = [(25, -18.7), (32.1, -18.7), (32.1, -19.4), (36, -19.4), (36, -18.7), (42.6, -18.7), (42.6, -19.4), (46.2, -19.4),
              (46.2, -18.7), (52.8, -18.7), (52.8, -19.4), (56.5, -19.4), (56.5, -18.9), (59, -18.9), (59, -19.4), (63.1, -19.4),
              (63.1, -18), (63.6, -18), (63.6, -13.7), (63, -13.7), (63, -8.6)]
APSE_LINE = [*arc(APSE, 0, ROUND, -77, -70, 1), *arc(APSE, 0, ROUND, -46, -39, 1), *arc(APSE, 0, OUT, -39, -18, 3), *arc(APSE, 0, ROUND, -18, -12, 1),
             (APSE + ROUND * np.cos(np.radians(12)), 0)]
SIDE = TOWER_LINE + NAVE_LINE + HALF_LINE + [(-x, y) for x, y in HALF_LINE[::-1]] + CHOIR_LINE + APSE_LINE
LOW_LINE = [(-86.3, 0), (-86.3, -17.1)] + SIDE
HIGH_LINE = [(-86, 0), (-86, -10.65), (-84, -10.65), (-84, -13.4), (-84.5, -13.4), (-84.5, -17.1)] + SIDE


# Plain shapes.
def at(x, y, z):
    return np.array([x, z - LEVEL, -y])


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way, in x, y and z."""
    look = np.array([look[0], look[2], -look[1]])
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def flat(m, name, shape, z, up=True):
    """A face of any outline in x and y. z is a number or a function of x and y."""
    high = z if callable(z) else lambda x, y: z
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > 1e-4:
            for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
                m.add(name, [at(*p, high(*p)) for p in (c if up else c[::-1])])


def box(m, name, x0, x1, y0, y1, z0, z1, skip=(0,), top=None):
    """top is the size that the upper face has more on each side."""
    k = top or 0
    m.hexa(name, [at(x, y, z) for z, e in ((z0, 0), (z1, k)) for x, y in ((x0 - e, y0 - e), (x1 + e, y0 - e), (x1 + e, y1 + e), (x0 - e, y1 + e))], skip)


def offset(line, d, closed=False):
    """The line moved out by d, with mitred corners."""
    p = np.asarray(line, float)
    ahead = np.diff(np.vstack([p, p[:1]]) if closed else p, axis=0)
    ahead /= np.linalg.norm(ahead, axis=1)[:, None]
    n = np.stack([ahead[:, 1], -ahead[:, 0]], 1)
    before = np.vstack([n[-1:], n[:-1]]) if closed else np.vstack([n[:1], n])
    after = n if closed else np.vstack([n, n[-1:]])
    return p + d * (before + after) / (1 + (before * after).sum(1))[:, None]


def band(m, name, line, profile, closed=False):
    """Run a moulding along a line. profile lists (out, z) from the bottom, and the outside is on the right."""
    rows = []
    for d, z in profile:
        p = offset(line, d, closed)
        rows.append(np.array([at(*q, z) for q in (np.vstack([p, p[:1]]) if closed else p)]))
    for low, high in zip(rows, rows[1:]):
        t = np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)])
        m.add(name, t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6])


def turned(m, name, x, y, rings, sides, start=0., flutes=0., part=1.):
    """Turn a profile of (radius, z) about an upright axis. part is the share of a full turn."""
    n = sides * (2 if flutes else 1)
    turn = start + np.arange(n + 1) * 2 * np.pi * part / n
    deep = np.where(np.arange(n + 1) % 2, 1 - flutes, 1)
    rows = [np.array([at(x + r * k * np.cos(t), y + r * k * np.sin(t), z) for t, k in zip(turn, deep)]) for r, z in rings]
    for low, high in zip(rows, rows[1:]):
        t = np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)])
        m.add(name, t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-6])


class Face(Front):
    """A wall between two points of a line that has the outside on its right. It counts from the first point."""
    def __init__(self, m, a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        self.start, self.size = a, np.linalg.norm(b - a)
        self.step = (b - a) / self.size
        super().__init__(m, a, a + self.step, a + np.array([-self.step[1], self.step[0]]))

    def at(self, a, h, d):
        return super().at(a, h - LEVEL, d)

    def map(self, sh, d):
        return super().map(np.asarray(sh, float) - [0, LEVEL], d)


def arched(c, half, foot, spring, steps=8, rise=None):
    """An opening with a round head, or a flatter one if rise is set."""
    t = np.linspace(0, np.pi, steps + 1)
    return s.Polygon([(c - half, foot), (c + half, foot), *((c + half * np.cos(q), spring + (rise or half) * np.sin(q)) for q in t)])


def hole(f, wall, shape, deep, back, out=0.):
    """An opening in a wall: its sides, and what closes it at the back. out is how far the frame round it stands out."""
    f.reveal(wall, shape, -deep, out)
    if back:
        f.relief(back, shape, -deep, -deep, "none")


def frame(f, name, shape, wide, out):
    """A raised frame round an opening. The sides of the opening are not part of it."""
    outer = shape.buffer(wide, join_style="mitre")
    f.relief(name, outer.difference(shape), out, out, "none")
    f.relief(name, outer, 0, out, "all", False)


def column(m, x, y, z0, z1, r, head, sides=10, flutes=.07, name="stone", soft="stone:round", way=0.):
    """A Corinthian column. head is the height of its capital."""
    t = np.array([[np.cos(way), np.sin(way)], [-np.sin(way), np.cos(way)]])

    def block(half, a, b, skip):
        c = [np.array([x, y]) + np.array(q) @ t * half for q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        m.hexa(name, [at(*q, z) for z in (a, b) for q in c], skip)
    block(1.4 * r, z0, z0 + .4 * r, (0,))
    turned(m, soft, x, y, [(1.38 * r, z0 + .4 * r), (1.38 * r, z0 + .7 * r), (1.08 * r, z0 + r)], sides)
    neck = z1 - head
    turned(m, soft, x, y, [(r, z0 + r), (.87 * r, neck)], sides, way, flutes)
    k = max(4, sides // 2)
    turned(m, name, x, y, [(.85 * r, neck), (1.3 * r, neck + .4 * head), (.95 * r, neck + .44 * head), (1.62 * r, neck + .84 * head)], k, way, .2)
    block(1.45 * r, neck + .84 * head, z1, ())


def pilaster(f, c, z0, neck, z1, d=.22, w=1.16, base=.75, name="stone"):
    """A flat column with a Corinthian capital in two rows of leaves."""
    h = w / 2
    f.box(name, c - h - .14, c + h + .14, z0, z0 + base, 0, d + .14, (0, 4))
    f.box(name, c - h, c + h, z0 + base, neck, 0, d, (0, 1, 4))
    t = z1 - neck
    for low, high, a, b in ((0, .42, 0, .2), (.4, .84, .02, .32)):
        p, q = neck + low * t, neck + high * t
        f.m.hexa(name, [f.at(c - h - a, p, d + a), f.at(c + h + a, p, d + a), f.at(c + h + a, p, 0), f.at(c - h - a, p, 0),
                        f.at(c - h - b, q, d + b), f.at(c + h + b, q, d + b), f.at(c + h + b, q, 0), f.at(c - h - b, q, 0)], (1, 4))
    f.box(name, c - h - .26, c + h + .26, neck + .84 * t, z1, 0, d + .28, (1, 4))


def lump(f, name, c, z, long, wide, lean, d, out):
    """A long rounded lump of carving, which leans by an angle."""
    a = np.arange(6) * np.pi / 3
    turn = np.array([[np.cos(lean), np.sin(lean)], [-np.sin(lean), np.cos(lean)]])
    low, high = (f.map(np.stack([k * long * np.cos(a), k * wide * np.sin(a)], 1) @ turn + [c, z], d + e) for k, e in ((1, 0), (.55, out)))
    after = np.roll(np.arange(6), -1)
    v = np.concatenate([np.stack([low, low[after], high[after]], 1), np.stack([low, high[after], high], 1), [high[[0, k, k + 1]] for k in range(1, 5)]])
    f.m.add(name, v[:, ::-1] if f.flip else v)


def pediment(f, name, half, apex, lumps, seed, arch=0):
    """The large gable of a front, with its carving."""
    c, out = f.size / 2, .95
    base = TOP - .05
    f.relief(name, s.Polygon([(c - half + .6, base), (c + half - .6, base), (c, apex - .3)]), .1, .1, "none")
    slope = (apex - base) / half
    long = np.hypot(1, slope)
    for q in (-1, 1):
        # A cornice in two steps, and the brackets under it.
        for t0, t1, d in ((0, .42, out + .1), (.42, .8, .45)):
            p = [(c + q * half * e, base + (1 - e) * (apex - base) - t * long) for e, t in ((1, t0), (0, t0), (0, t1), (1, t1))]
            f.m.hexa(name, [f.at(*k, d_) for d_ in (-.9, d) for k in p], ())
        for k in np.arange(1.6, half - .6, 1.05):
            z = base + (half - k) * slope - .42 * long
            f.box(name, c + q * k - .16, c + q * k + .16, z - .35, z, .1, .85, (0, 1, 4)[:1] + (4,))
    rng = np.random.default_rng(seed)
    if arch:                                # wings under a flat arch, with a body between them
        z = base + .1
        frame(f, name, arched(c, arch, z - .1, z + .2, 8), .25, .3)
        for q in (-1, 1):
            for k in range(4):
                a, b = np.radians((8 + 21 * k, 25 + 21 * k))
                f.relief(name, s.Polygon([(c + q * .3, z + .35), (c + q * arch * .92 * np.cos(a), z + arch * .92 * np.sin(a)), (c + q * arch * .92 * np.cos(b), z + arch * .92 * np.sin(b))]), .1, .34 - .04 * k)
        f.bump(name, c, z + 1.2, .75, .1, .6, 7)
        f.bump(name, c, z + 2.1, .36, .1, .6, 6)
    else:                                   # rays from the top, over a crowd of riders
        for k in range(7):
            a = np.radians(-90 + (k - 3) * 17)
            z = apex - 1.3
            f.relief(name, s.Polygon([(c, z)] + [(c + 2.1 * np.cos(a + e), z + 2.1 * np.sin(a + e)) for e in (-.07, .07)]), .1, .24)
    for _ in range(lumps):
        x = rng.normal(0, .5) * (arch or half * .62)
        x = np.clip(x, -half * .72, half * .72)
        room = .5 if arch else (half * .82 - abs(x)) * slope
        z = base + .35 + rng.uniform(0, .85) * max(.2, room - .3)
        lump(f, name, c + x, z, rng.uniform(.35, .95), rng.uniform(.14, .3), rng.uniform(-1.2, 1.2), .1, rng.uniform(.15, .42))


def mirrored(m, half):
    """Add the parts of the south side to a model twice, the second time on the north side."""
    for name, parts in half.tris.items():
        for p in parts:
            m.add(name, p)
            m.add(name, (p * [1, 1, -1])[:, ::-1])


# Statues. These six come from the ones on Trafalgar Square.


def ball(middle, radii, turn=None):
    """An ellipsoid. turn has the directions of its axes as rows."""
    middle, radii = np.asarray(middle, float), np.broadcast_to(np.asarray(radii, float), 3)

    def far(p):
        q = p - middle
        q = q @ np.asarray(turn, float).T if turn is not None else q
        k, g = np.linalg.norm(q / radii, axis=-1), np.linalg.norm(q / radii ** 2, axis=-1)
        return k * (k - 1) / np.maximum(g, 1e-9)
    return far


def limb(*points):
    """A bent bar with round ends. Each point is x, y, z and radius."""
    rows = np.asarray(points, float)

    def far(p):
        best = np.full(p.shape[:-1], 1e9)
        for a, b in zip(rows, rows[1:]):
            along = b[:3] - a[:3]
            t = np.clip((p - a[:3]) @ along / (along @ along), 0, 1)
            best = np.minimum(best, np.linalg.norm(p - a[:3] - t[..., None] * along, axis=-1) - a[3] - t * (b[3] - a[3]))
        return best
    return far


def melt(k, *lumps):
    """The union of lumps, with a fillet of about k metres between them."""
    def far(p):
        d = lumps[0](p)
        for lump in lumps[1:]:
            e = lump(p)
            t = np.clip(.5 + .5 * (e - d) / k, 0, 1)
            d = e + (d - e) * t - k * t * (1 - t)
        return d
    return far


def skin(lump, low, high, step):
    """The surface of a lump as corners and triangles, one corner in each cell that it crosses."""
    low, high = np.asarray(low, float), np.asarray(high, float)
    size = np.ceil((high - low) / step).astype(int) + 1
    # Look at every fourth point first, and then only at the points near the surface.
    wide = [low[k] + 4 * step * np.arange(size[k] // 4 + 2) for k in range(3)]
    rough = lump(np.stack(np.meshgrid(*wide, indexing="ij"), -1).reshape(-1, 3)).reshape([len(x) for x in wide])
    i, j, k = np.meshgrid(*[(np.arange(n) + 2) // 4 for n in size], indexing="ij")
    f = rough[i, j, k]
    close = np.abs(f) < 7 * step
    spots = np.stack(np.nonzero(close), -1)
    f[close] = np.concatenate([lump(low + step * part) for part in np.array_split(spots, max(1, len(spots) // 20000))])
    f = np.pad(f, 1, constant_values=step)
    low = low - step
    near = np.zeros([n - 1 for n in f.shape] + [3])
    count = np.zeros([n - 1 for n in f.shape])
    crossings = []
    for axis in range(3):
        a, b = np.moveaxis(f, axis, 0)[:-1], np.moveaxis(f, axis, 0)[1:]
        hit = (a < 0) != (b < 0)
        t = np.where(hit, a / np.where(hit, a - b, 1), 0)
        hit, t = np.moveaxis(hit, 0, axis), np.moveaxis(t, 0, axis)
        crossings.append((hit, np.moveaxis(a, 0, axis) < 0))
        others = [k for k in range(3) if k != axis]
        for i in (0, 1):
            for j in (0, 1):
                part = [slice(None)] * 3
                part[others[0]] = slice(i, f.shape[others[0]] - 1 + i)
                part[others[1]] = slice(j, f.shape[others[1]] - 1 + j)
                h, q = hit[tuple(part)], t[tuple(part)]
                count += h
                near[..., axis] += q
                near[..., others[0]] += i * h
                near[..., others[1]] += j * h
    used = count > 0
    number = np.cumsum(used).reshape(used.shape) - 1
    cells = np.stack(np.nonzero(used), -1)
    corners = low + step * (cells + near[used] / count[used][:, None])
    tris = []
    for axis, (hit, inside) in enumerate(crossings):
        one, two = (axis + 1) % 3, (axis + 2) % 3
        spots = np.stack(np.nonzero(hit), -1)
        first = inside[tuple(spots.T)]
        ring = []
        for i, j in ((1, 1), (0, 1), (0, 0), (1, 0)):
            spot = spots.copy()
            spot[:, one] -= i
            spot[:, two] -= j
            ring.append(number[tuple(spot.T)])
        q = np.stack(ring, 1)
        q = np.where(first[:, None], q, q[:, ::-1])
        tris += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]
    return corners, np.concatenate(tris)


def simplify(v, t, wanted, care=None):
    """Collapse edges until about the wanted number of triangles is left, first where the surface is flat. care gives
    how much more a place counts."""
    v, t = v.copy(), t.copy()

    def planes(v, t):
        n = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
        size = np.linalg.norm(n, axis=1)
        return n / np.maximum(size, 1e-12)[:, None], size
    n, size = planes(v, t)
    p = np.column_stack([n, -(n * v[t[:, 0]]).sum(1)])
    each = p[:, :, None] * p[:, None] * size[:, None, None]
    q = np.zeros((len(v), 4, 4))
    for k in range(3):
        np.add.at(q, t[:, k], each)
    if care:
        q *= care(v)[:, None, None]
    refused = np.zeros(0, int)
    for _ in range(400):
        if len(t) <= wanted:
            break
        e = np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1), axis=0)
        a, b = e.T
        both, middle = q[a] + q[b], (v[a] + v[b]) / 2
        weight = 1e-3 * np.trace(both[:, :3, :3], axis1=1, axis2=2)[:, None, None] * np.eye(3) + 1e-12 * np.eye(3)
        spot = np.linalg.solve(both[:, :3, :3] + weight, (weight @ middle[..., None])[..., 0][..., None] - both[:, :3, 3:])[..., 0]
        far = np.linalg.norm(spot - middle, axis=1) > np.linalg.norm(v[a] - v[b], axis=1)
        spot[far] = middle[far]
        whole = np.column_stack([spot, np.ones(len(e))])
        cost = np.einsum("ij,ijk,ik->i", whole, both, whole) + 1e-9 * np.linalg.norm(v[a] - v[b], axis=1)
        # An edge has two triangles. More shared neighbours would fold the surface.
        links = sparse.coo_matrix((np.ones(2 * len(e)), (np.r_[a, b], np.r_[b, a])), (len(v), len(v))).tocsr()
        shared = np.asarray(links[a].multiply(links[b]).sum(1)).ravel()
        name = a * len(v) + b
        cost[(shared != 2) | np.isin(name, refused)] = np.inf
        rank = np.empty(len(e), int)
        rank[np.argsort(cost, kind="stable")] = np.arange(len(e))
        # Take an edge when it is the cheapest one around, so that no two of them touch.
        first = np.full(len(v), len(e))
        np.minimum.at(first, a, rank)
        np.minimum.at(first, b, rank)
        around = first.copy()
        np.minimum.at(around, a, first[b])
        np.minimum.at(around, b, first[a])
        at = np.flatnonzero((rank == np.minimum(around[a], around[b])) & (rank < max(.35 * len(e), 40)) & np.isfinite(cost))
        # No triangle may turn over.
        target = np.arange(len(v))
        moved = v.copy()
        owner = np.full(len(v), -1)
        target[b[at]] = a[at]
        moved[a[at]] = moved[b[at]] = spot[at]
        owner[a[at]] = owner[b[at]] = at
        new = target[t]
        left = (new[:, 0] != new[:, 1]) & (new[:, 1] != new[:, 2]) & (new[:, 2] != new[:, 0])
        old, _ = planes(v, t)
        now, big = planes(moved, t)
        bad = left & (((old * now).sum(1) < .3) | (big < 1e-9))
        spoiled = np.setdiff1d(owner[t[bad]], -1)
        refused = np.r_[refused[-4000:], name[spoiled]] if len(at) else refused[:0]
        at = np.setdiff1d(at, spoiled)
        # Stop at the wanted number.
        at = at[np.argsort(rank[at])][:max(1, (len(t) - wanted + 1) // 2)]
        if not len(at):
            continue
        target = np.arange(len(v))
        target[b[at]] = a[at]
        v[a[at]] = spot[at]
        q[a[at]] += q[b[at]]
        t = target[t]
        t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0])]
    return v, t


def statue(lump, low, high, step, wanted, care=None):
    """The triangles of a lump, in its own axes: x forward, y up, z to its right."""
    v, t = skin(lump, low, high, step)
    v, t = simplify(v, t, wanted, care)
    return v[t]


def cloak(*more):
    """A saint in a long robe, 1.75 m high, looking along x. More lumps are the arms and what they hold."""
    return melt(.07, limb((0, .1, 0, .25), (0, .5, 0, .23), (0, .95, 0, .2), (-.02, 1.3, 0, .2)), ball((0, 1.36, 0), (.15, .13, .25)),
                limb((0, 1.4, 0, .08), (.03, 1.5, 0, .07)), ball((.04, 1.62, 0), (.12, .15, .11)), *more)


def saints():
    """Three standing saints and a seated one, as triangles."""
    arm = limb((0, 1.36, .22, .09), (.1, 1.08, .33, .08), (.28, 1.12, .2, .07))
    book = limb((0, 1.36, -.22, .09), (.1, 1.12, -.36, .08), (.26, 1.4, -.36, .07), (.28, 1.62, -.34, .06))
    fold = limb((-.05, 1.35, -.2, .1), (-.12, .8, -.24, .12), (-.1, .15, -.2, .12))
    low, high = (-.5, 0, -.6), (.6, 1.85, .6)
    wide = limb((0, 1.36, .22, .09), (.12, 1.1, .4, .08), (.32, 1.02, .46, .07))
    cross = limb((0, 1.36, -.22, .09), (.16, 1.12, -.25, .08), (.26, 1.1, 0, .07))
    seat = melt(.08, limb((.3, .1, .14, .13), (.34, .5, .15, .14), (0, .6, .12, .17)), limb((.36, .1, -.14, .13), (.38, .52, -.15, .14), (0, .6, -.12, .17)),
                ball((-.05, .3, 0), (.34, .34, .36)), limb((-.05, .6, 0, .2), (-.04, 1, 0, .19)), ball((-.02, 1.06, 0), (.15, .13, .24)),
                ball((.03, 1.33, 0), (.12, .15, .11)), limb((0, 1.05, .22, .09), (.15, .8, .34, .08), (.4, .85, .2, .08)),
                limb((0, 1.05, -.22, .09), (.1, .8, -.4, .08), (.3, .95, -.55, .08)))
    return [statue(cloak(arm, book, fold), low, high, .05, 172), statue(cloak(wide, cross, fold), low, high, .05, 172),
            statue(cloak(arm, cross, fold), low, high, .05, 172), statue(seat, (-.55, 0, -.75), (.75, 1.6, .75), .05, 180)]


def stand(m, name, tris, x, y, z, way, size):
    """Put a statue on a spot. way is where it looks, in degrees anticlockwise from x. Its own axes are forward, up and right."""
    a = np.radians(way)
    f, h, r = np.moveaxis(np.asarray(tris, float) * size, -1, 0)
    m.add(name, np.stack([x + f * np.cos(a) + r * np.sin(a), z - LEVEL + h, -(y + f * np.sin(a) - r * np.cos(a))], -1))


def finish(m, point, path, smooth):
    """Turn a model from the axes of the church to those of the map, and write it. smooth has the materials that look
    round, with the angle in degrees at which an edge stays sharp."""
    east, north = DOME - point
    c, t = np.cos(TURN), np.sin(TURN)
    for parts in m.tris.values():
        for k, p in enumerate(parts):
            x, h, z = np.moveaxis(p, -1, 0)
            parts[k] = np.stack([east + x * c + z * t, h, -(north + x * t - z * c)], -1)
    names = [name for name, parts in m.tris.items() if parts]
    m.save(path)
    add_normals(path, {names.index(name): angle for name, angle in smooth.items() if name in names})


def add_normals(path, creases):
    """Give the parts of a GLB with these numbers a normal at each corner: the mean of the faces round it, or that of its own
    face where the mean turns more than the crease away. Without normals the map shows every face flat."""
    data = path.read_bytes()
    size = struct.unpack("<I", data[12:16])[0]
    doc, old, blob = json.loads(data[20:20 + size]), data[28 + size:], b""

    def read(k, kind, width):
        a = doc["accessors"][k]
        return np.frombuffer(old, kind, a["count"] * width, doc["bufferViews"][a["bufferView"]]["byteOffset"]).reshape(-1, width)
    views, accessors = [], []

    def write(array, target, more):
        nonlocal blob
        raw = array.tobytes()
        views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(raw), "target": target})
        blob += raw + b"\0" * (-len(raw) % 4)
        accessors.append({"bufferView": len(views) - 1, "count": len(array)} | more)
        return len(accessors) - 1
    for part in doc["meshes"][0]["primitives"]:
        k = part["indices"]
        v, t = read(part["attributes"]["POSITION"], "<f4", 3), read(k, "<u2" if doc["accessors"][k]["componentType"] == 5123 else "<u4", 1).reshape(-1, 3).astype(int)
        columns = v
        crease = creases.get(part["material"])
        if crease:
            p = v[t].astype(float)
            face = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
            face /= np.maximum(np.linalg.norm(face, axis=1), 1e-12)[:, None]
            a, b = np.roll(p, -1, 1) - p, np.roll(p, 1, 1) - p
            angle = np.arccos(np.clip((a * b).sum(2) / np.maximum(np.linalg.norm(a, axis=2) * np.linalg.norm(b, axis=2), 1e-12), -1, 1)).ravel()
            normal = np.zeros((len(v), 3))
            np.add.at(normal, t.ravel(), np.repeat(face, 3, 0) * angle[:, None])
            normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-12)[:, None]
            normal, own = normal[t.ravel()], np.repeat(face, 3, 0)
            sharp = (normal * own).sum(1) < np.cos(np.radians(crease))
            normal[sharp] = own[sharp]
            # A normal of a face without a size points up.
            normal[np.linalg.norm(normal, axis=1) < .5] = 0, 1, 0
            columns, t = np.unique(np.column_stack([v[t.ravel()], normal.round(2)]).astype("<f4"), axis=0, return_inverse=True)
        part["attributes"]["POSITION"] = write(columns[:, :3], 34962, {"componentType": 5126, "type": "VEC3", "min": columns[:, :3].min(0).tolist(), "max": columns[:, :3].max(0).tolist()})
        if columns.shape[1] > 3:
            n = columns[:, 3:] / np.linalg.norm(columns[:, 3:], axis=1)[:, None]
            part["attributes"]["NORMAL"] = write(n.astype("<f4"), 34962, {"componentType": 5126, "type": "VEC3"})
        wide = len(columns) >= 65536
        part["indices"] = write(t.reshape(-1).astype("<u4" if wide else "<u2"), 34963, {"componentType": 5125 if wide else 5123, "type": "SCALAR"})
    doc |= {"bufferViews": views, "accessors": accessors, "buffers": [{"byteLength": len(blob)}]}
    text = json.dumps(doc, separators=(",", ":")).encode()
    text += b" " * (-len(text) % 4)
    path.write_bytes(struct.pack("<IIIII", 0x46546C67, 2, 28 + len(text) + len(blob), len(text), 0x4E4F534A) + text + struct.pack("<II", len(blob), 0x004E4942) + blob)
