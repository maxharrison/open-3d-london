"""Shared by the models of Paddington: the axes of the station, plain shapes, signs, shops and statues.

c goes across the station from the wall beside Eastbourne Terrace, l along it from the hotel to the open end, and z is up
from 24.23 m above sea level, all in metres. paddington.py explains them. The map puts all of it .19 m lower, because the
level of the first model comes from the ground there. The other models have that level in their entries."""

import numpy as np
import scipy.sparse as sparse
import shapely as s

LEVEL = 24.33
CORNER = np.array([526563 + 54.19, 181378 - 149.93])        # c = 0, l = 0, the corner beside the hotel
ORIGIN = np.array([526563, 181378])
ALONG = np.array([-166.99, 178.23]) / np.hypot(166.99, 178.23)
ACROSS = np.array([ALONG[1], -ALONG[0]])
DEPTH = -4.5
FLOOR = 1.22                                # the floor of the shed. The Lawn slopes down to .78 at the hotel
# The height of the raised floor beside the taxi road at each l.
STREET = [(28, 4.65), (55, 4.7), (73, 5.1), (91, 5.45), (102, 5.83), (132, 5.83), (136, 5.52), (154, 5.27), (181, 5.02), (208, 4.79),
          (226, 4.76), (235, 4.9), (242, 4.85), (253, 4.86), (262, 5.46), (268, 6.07), (271, 6.3), (276, 6.75)]
# The doors in the wall beside Eastbourne Terrace: the middle, the width and the top.
DOORS = [(7, 3, 3.9), *((85.4 + 2.6 * k, 1.6, 4.5) for k in range(5)), (128.5, 2.8, 4.4), (133.2, 2.8, 4.4), (161, 2.6, 3.9)]


def at(c, l, z):
    e, n = CORNER - ORIGIN + c * ACROSS + l * ALONG
    return np.array([e, z + 24.23 - LEVEL, -n])


def way(c, l=0, z=0):
    return at(c, l, z) - at(0, 0, 0)


UP, DOWN, RIGHT, LEFT, IN, OUT = way(0, 0, 1), way(0, 0, -1), way(1, 0), way(-1, 0), way(0, 1), way(0, -1)


def street(l):
    return np.interp(l, *zip(*STREET))


def quad(m, name, a, b, c, d, look):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def strip(m, name, left, right, look):
    """A ribbon between two rows of points."""
    for a, b, c, d in zip(left, right, right[1:], left[1:]):
        quad(m, name, a, b, c, d, look)


def both(m, name, left, right, look):
    strip(m, name, left, right, look)
    strip(m, name, left, right, -look)


def flat(m, name, c0, c1, l0, l1, z, look=UP):
    quad(m, name, at(c0, l0, z), at(c1, l0, z), at(c1, l1, z), at(c0, l1, z), look)


def box(m, name, c0, c1, l0, l1, z0, z1, skip=()):
    m.hexa(name, [at(c, l, z) for z in (z0, z1) for c, l in ((c0, l0), (c1, l0), (c1, l1), (c0, l1))], skip)


def bar(m, name, a, b, thick, sides=4):
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    side = np.cross(along, [0, 1, 0] if abs(along[1]) < .9 else RIGHT)
    side /= np.linalg.norm(side)
    up = np.cross(side, along)
    turn = (np.arange(sides) + .5) * 2 * np.pi / sides
    ring = thick / 2 / np.cos(np.pi / sides) * (np.cos(turn)[:, None] * side + np.sin(turn)[:, None] * up)
    n = np.roll(ring, -1, axis=0)
    m.add(name, np.concatenate([np.stack([a + n, a + ring, b + ring], 1), np.stack([a + n, b + ring, b + n], 1)]))


# What the station is furnished with.
def lawn(l):
    """The floor of the Lawn and the shed at l."""
    return float(np.interp(l, [0, 28.9], [.78, FLOOR]))


def panel(m, name, p, q, z0, z1, look=None):
    """An upright sheet between two points of the plan. Without look it shows on both sides."""
    a, b = np.array(p, float), np.array(q, float)
    low = z0 if hasattr(z0, "__len__") else (z0, z0)
    high = z1 if hasattr(z1, "__len__") else (z1, z1)
    corners = at(*a, low[0]), at(*b, low[1]), at(*b, high[1]), at(*a, high[0])
    side = way(a[1] - b[1], b[0] - a[0]) if look is None else look
    quad(m, name, *corners, side)
    if look is None:
        quad(m, name, *corners, -side)


def slab(m, name, p, q, thick, z0, z1, skip=()):
    """A box along a line of the plan."""
    a, b = np.array(p, float), np.array(q, float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0]]) * thick / 2
    m.hexa(name, [at(*x, z) for z in (z0, z1) for x in (a - n, b - n, b + n, a + n)], skip)


def post(m, name, c, l, rings, sides=6, start=0.):
    """Turn a profile of (radius, z) about an upright axis."""
    t = start + np.arange(sides + 1) * 2 * np.pi / sides
    rows = [np.array([at(c + r * np.cos(a), l + r * np.sin(a), z) for a in t]) for r, z in rings]
    out = np.array([way(np.cos(a), np.sin(a)) for a in (t[:-1] + t[1:]) / 2])
    for low, high, (r0, z0), (r1, z1) in zip(rows, rows[1:], rings, rings[1:]):
        f = np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)])
        n = np.cross(f[:, 1] - f[:, 0], f[:, 2] - f[:, 0])
        look = np.tile(out * (z1 - z0) + UP * (r0 - r1), (2, 1))
        turn = (n * look).sum(1) < 0
        f[turn] = f[turn][:, ::-1]
        m.add(name, f[np.linalg.norm(n, axis=1) > 1e-7])


def decal(m, name, shape, spot, right, look):
    """A flat shape on an upright face. spot is its middle in c, l and z, right is the way of its x in the plan."""
    o = at(*spot)
    r = way(*right)
    for part in s.get_parts(shape):
        for tri in s.get_parts(s.constrained_delaunay_triangles(part)):
            v = np.array([o + x * r + y * UP for x, y in np.asarray(tri.exterior.coords)[:3]])
            m.add(name, [v if np.dot(np.cross(v[1] - v[0], v[2] - v[0]), look) > 0 else v[::-1]])


# The lines of the digits, in a field .6 wide and 1 high.
DIGITS = {"0": [[(.3, 0), (.08, .2), (.08, .8), (.3, 1), (.52, .8), (.52, .2), (.3, 0)]], "1": [[(.12, .78), (.34, 1), (.34, 0)]],
          "2": [[(.06, .78), (.2, 1), (.42, 1), (.54, .8), (.5, .58), (.06, 0), (.56, 0)]],
          "3": [[(.06, .9), (.25, 1), (.5, .92), (.5, .62), (.26, .53), (.54, .4), (.52, .1), (.28, 0), (.04, .1)]],
          "4": [[(.44, 0), (.44, 1), (.04, .3), (.58, .3)]], "5": [[(.52, 1), (.12, 1), (.09, .55), (.36, .62), (.54, .42), (.5, .12), (.28, 0), (.05, .08)]],
          "6": [[(.46, .98), (.2, .8), (.07, .45), (.1, .12), (.3, 0), (.52, .14), (.52, .42), (.32, .55), (.1, .4)]], "7": [[(.05, 1), (.55, 1), (.22, 0)]],
          "8": [[(.3, .54), (.1, .7), (.14, .94), (.3, 1), (.46, .94), (.5, .7), (.3, .54), (.06, .34), (.1, .08), (.3, 0), (.5, .08), (.54, .34), (.3, .54)]],
          "9": [[(.14, .02), (.4, .2), (.53, .55), (.5, .88), (.3, 1), (.08, .86), (.08, .58), (.28, .45), (.5, .6)]]}


def number(text, high):
    """The outline of a number, with its middle at 0, 0."""
    lines = [s.LineString([(x + .72 * k, y) for x, y in line]) for k, char in enumerate(text) for line in DIGITS[char]]
    shape = s.union_all([line.buffer(.075, cap_style="flat", join_style="mitre") for line in lines]).simplify(.01)
    return s.affinity.scale(s.affinity.translate(shape, -(.6 + .72 * (len(text) - 1)) / 2, -.5), high, high, origin=(0, 0))


def sides(p, q):
    """The way along a line of the plan, and the way out of its right side."""
    d = (np.array(q, float) - p) / np.linalg.norm(np.array(q, float) - p)
    return d, way(d[1], -d[0])


def board(m, p, q, z0, z1, seed=0, both_sides=True, thick=.18, rows=None):
    """A dark board with rows of amber light, too short and too plain to read."""
    slab(m, "dark", p, q, thick, z0, z1)
    rng = np.random.default_rng(seed)
    d, look = sides(p, q)
    long = np.linalg.norm(np.array(q, float) - p)
    n = rows or max(3, int((z1 - z0) / .2))
    for hand in (1, -1) if both_sides else (1,):
        for k in range(n):
            z = z1 - (k + .75) * (z1 - z0) / (n + .5)
            a = .08 * long
            wide = long * rng.uniform(.35, .84)
            u, v = (np.array(p, float) + d * x for x in (a, a + wide))
            off = (thick / 2 + .015) * hand * look
            quad(m, "amber", *(at(*w, h) + off for w, h in ((u, z), (v, z), (v, z + .07), (u, z + .07))), hand * look)


def sign(m, p, q, z0, z1, text="", both_sides=True, name="blue"):
    """A plain sign, with a number at most."""
    slab(m, name, p, q, .1, z0, z1)
    if not text:
        return
    d, look = sides(p, q)
    middle = (np.array(p, float) + q) / 2
    for hand in (1, -1) if both_sides else (1,):
        o = middle + np.array([d[1], -d[0]]) * hand * .066
        decal(m, "white", number(text, (z1 - z0) * .55), (*o, (z0 + z1) / 2), d * hand, hand * look)


def shop(m, p, q, floor, top, seed, colour="dark", deep=.7, bay=2.6, door=None, glass=0.):
    """The front of a shop: lit shelves behind slim posts, and a plain band above. The street is on the right of p to q. glass is the
    height of a second row of windows above."""
    rng = np.random.default_rng(seed)
    p, q = np.array(p, float), np.array(q, float)
    d, look = sides(p, q)
    long = np.linalg.norm(q - p)
    out = np.array([d[1], -d[0]])
    n = max(1, round(long / bay))
    band = top - .65
    back = [x - out * deep for x in (p, q)]
    panel(m, "white", *back, floor, band, look)
    slab(m, colour, p, q, .16, band, top, ())
    if glass:
        panel(m, "clear", p, q, top, glass, look)
        panel(m, "dark", *back, top, glass, look)
    for k in range(n + 1):
        x = p + d * long * k / n
        slab(m, "dark", x - d * .06, x + d * .06, .14, floor, glass or band, (0, 1))
    for k in range(n):
        a, b = p + d * (long * k / n + .15), p + d * (long * (k + 1) / n - .15)
        if door is not None and k % door == door // 2:
            panel(m, "clear", a - out * .1, b - out * .1, floor, band, look)
            continue
        slab(m, ("dark", "wood", "white")[rng.integers(3)], a - out * .25, b - out * .25, .45, floor, floor + .85, (0,))
        for z in (1.3, 1.85, 2.4):
            if floor + z + .1 > band:
                continue
            slab(m, "wood", a - out * (deep - .2), b - out * (deep - .2), .3, floor + z, floor + z + .05, (0, 4))
            x = 0.
            while x < 1 - .22:
                w = rng.uniform(.12, .3)
                u, v = a + (b - a) * x - out * (deep - .22), a + (b - a) * min(1, x + w) - out * (deep - .22)
                panel(m, ("amber", "red", "blue", "white", "steel", "wood")[rng.integers(6)], u, v, floor + z + .05, floor + z + rng.uniform(.25, .42), look)
                x += w + rng.uniform(.03, .12)


def rail(m, line, floor, high=1.1, name="clear", posts=1.6):
    """A glass balustrade with steel posts and a handrail. floor is a number or a function of c and l."""
    z = floor if callable(floor) else lambda c, l: floor
    for p, q in zip(line, line[1:]):
        a, b = z(*p), z(*q)
        panel(m, name, p, q, (a + .1, b + .1), (a + high - .05, b + high - .05))
        bar(m, "steel", at(*p, a + high), at(*q, b + high), .07)
        n = max(1, round(np.hypot(q[0] - p[0], q[1] - p[1]) / posts))
        for k in range(n + 1):
            t = k / n
            c, l = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
            slab(m, "steel", (c - .03, l), (c + .03, l), .06, a + (b - a) * t, a + (b - a) * t + high, (0, 1))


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


def stand(m, name, tris, c, l, z, face, size=1.):
    """Put a statue on a spot. face is the way it looks in the plan. Its own axes are forward, up and right."""
    f = way(*(np.array(face, float) / np.linalg.norm(face)))
    r = np.cross(f, UP)
    x, y, w = np.moveaxis(np.asarray(tris, float) * size, -1, 0)
    m.add(name, at(c, l, z) + x[..., None] * f + y[..., None] * UP + w[..., None] * r)
