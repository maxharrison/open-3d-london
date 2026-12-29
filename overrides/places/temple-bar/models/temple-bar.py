"""Temple Bar, by Christopher Wren, 1672: the stone gate that stood in Fleet Street, and since 2004 leads from St Paul's
to Paternoster Square.

x runs along the gate to the east, y through it to the north and z up from the ground, from the middle of the outline in
OSM, all in metres. OSM gives the plan. The heights come from a photo of the north front, at the scale of the outline.
They agree with the 19 feet of the middle arch and the 44 feet of the whole that Parliament was told in 1984. In the
survey the top is about half a metre higher, but there the roof lies 3 m too far west, so it does not decide. Both fronts are alike, except for their statues."""

import json
import struct
from pathlib import Path

import numpy as np
import scipy.sparse as sparse
import shapely as s

from kit import Front, Model

STONE, ROUND, LEAD, GLASS, WOOD = "stone", "stone:round", "lead", "glass", "wood"
MATERIALS = {STONE: (0xB3AEA3, 0, .9), ROUND: (0xA9A498, 0, .9), LEAD: (0x74797C, 0, .8), GLASS: (0x39434B, .1, .2), WOOD: (0x2F2925, 0, .85)}

POINT = np.array([531970, 181193])          # the point of the entry
MIDDLE = np.array([531970.3, 181193])       # the middle of the outline
TURN = np.radians(7.08)
DEPTH = -2.3                                # the foot of the walls
HALF, DEEP, CORE = 6.8, 2.8, 3.9            # half the width, half the depth, and half the width of the upper storey
SHELF = 6.7                                 # the top of the lower storey
NECK, CAPS, EAVES, TOP = 9.95, 10.4, 11.55, 13.4         # the upper order, and the top of the round pediment
WIDE = CORE + .42                           # half the width of the pediment

MAIN = s.Polygon([(-3.05, DEPTH), (3.05, DEPTH), *((3.05 * np.cos(t), 3.9 + 1.95 * np.sin(t)) for t in np.linspace(0, np.pi, 13))])
SIDES = [(-4.8, .72), (4.8, .72)]           # the middle and half the width of the two arches for people on foot


# Helpers, most of them from the model of St Paul's Cathedral. x, y and z are the axes given above.
def at(x, y, z):
    return np.array([x, z, -y])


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


class Face(Front):
    """A wall between two points of a line that has the outside on its right. It counts from the first point."""
    def __init__(self, m, a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        self.start, self.size = a, np.linalg.norm(b - a)
        self.step = (b - a) / self.size
        super().__init__(m, a, a + self.step, a + np.array([-self.step[1], self.step[0]]))


def arched(c, half, foot, spring, steps=8, rise=None):
    """An opening with a round head, or a flatter one if rise is set."""
    t = np.linspace(0, np.pi, steps + 1)
    return s.Polygon([(c - half, foot), (c + half, foot), *((c + half * np.cos(q), spring + (rise or half) * np.sin(q)) for q in t)])


def frame(f, name, shape, wide, out):
    """A raised frame round an opening. The sides of the opening are not part of it."""
    outer = shape.buffer(wide, join_style="mitre")
    f.relief(name, outer.difference(shape), out, out, "none")
    f.relief(name, outer, 0, out, "all", False)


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


def stand(m, name, tris, x, y, z, way, size):
    """Put a statue on a spot. way is where it looks, in degrees anticlockwise from x. Its own axes are forward, up and right."""
    a = np.radians(way)
    f, h, r = np.moveaxis(np.asarray(tris, float) * size, -1, 0)
    m.add(name, np.stack([x + f * np.cos(a) + r * np.sin(a), z + h, -(y + f * np.sin(a) - r * np.cos(a))], -1))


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


def finish(m, path, smooth):
    """Turn a model from its own axes to those of the map, and write it. smooth has the materials that look round, with
    the angle in degrees at which an edge stays sharp."""
    east, north = MIDDLE - POINT
    c, t = np.cos(TURN), np.sin(TURN)
    for parts in m.tris.values():
        for k, p in enumerate(parts):
            x, h, z = np.moveaxis(p, -1, 0)
            level = np.ptp(h, axis=1) < .01
            keep = ~(level & (h[:, 0] < DEPTH + .01))          # nothing lies flat under the ground
            x, h, z = x[keep], h[keep], z[keep]
            parts[k] = np.stack([east + x * c + z * t, h, -(north + x * t - z * c)], -1)
    names = [name for name, parts in m.tris.items() if parts]
    m.save(path)
    if smooth:
        add_normals(path, {names.index(name): angle for name, angle in smooth.items() if name in names})


def openings(steps=8):
    return [MAIN if steps > 4 else MAIN.simplify(.12), *(arched(x, w, DEPTH, 4, steps) for x, w in SIDES)]


def niche(f, c, half, foot, spring, n=6):
    """A round recess with a round head, for a statue."""
    t = np.linspace(0, np.pi, n + 1)
    x, y = half * np.cos(t), -half * np.sin(t) * .8
    rows = [[(c + a, foot, b) for a, b in zip(x, y)], [(c + a, spring, b) for a, b in zip(x, y)]]
    rows += [[(c + a * np.cos(q), spring + half * np.sin(q), b * np.cos(q)) for a, b in zip(x, y)] for q in np.radians((45, 88))]
    rows = [np.array([f.at(*p) for p in row]) for row in rows]
    v = [t for low, high in zip(rows, rows[1:]) for i in range(n) for t in ((low[i], low[i + 1], high[i + 1]), (low[i], high[i + 1], high[i]))]
    v += [(rows[0][0], rows[0][i + 1], rows[0][i]) for i in range(1, n)]
    v = np.array(v)
    f.m.add(STONE, v if f.flip else v[:, ::-1])


def front(m, sign, figures):
    """One of the two fronts. sign is 1 for the north."""
    f = Face(m, (sign * HALF, sign * DEEP), (-sign * HALF, sign * DEEP))
    c = HALF
    holes = [s.affinity.translate(h, c, 0) for h in openings()]
    f.relief(STONE, s.box(0, DEPTH, 2 * c, SHELF).difference(s.union_all(holes)), 0, 0, "none")
    # Courses of blocks on the piers, and the stones of the great arch.
    for a, b in ((-HALF, -5.55), (-4.05, -3.1), (3.1, 4.05), (5.55, HALF)):
        f.box(STONE, c + a - (.05 if a == -HALF else 0), c + b + (.05 if b == HALF else 0), DEPTH, .45, 0, .16, (0, 4))
        for k in range(9):
            f.box(STONE, c + a, c + b, .55 + k * .54, 1.02 + k * .54, 0, .07, (4,))
    t = np.linspace(0, np.pi, 14)
    ring = lambda q, r: (c + 3.05 * r * np.cos(q), 3.9 + (1.95 * r) * np.sin(q))
    for k in range(13):
        a, b = t[k] + .02, t[k + 1] - .02
        stone = s.Polygon([ring(a, 1), ring((a + b) / 2, 1), ring(b, 1), ring(b, 2.4), ring(a, 2.4)]).intersection(s.box(c - 4.05, 3.9, c + 4.05, 6.42))
        f.relief(STONE, stone, 0, .07 if k != 6 else .2)
    for x, w in SIDES:
        frame(f, STONE, arched(c + x, w, 4, 4.01, 8), .22, .09)
        f.box(STONE, c + x - .14, c + x + .14, 4.75, 5.4, 0, .22, (4,))
        for q in (-1, 1):                   # the stones that carry the arch
            f.box(STONE, c + x + q * w - (.3 if q < 0 else 0), c + x + q * w + (.3 if q > 0 else 0), 3.8, 4, 0, .14, (4,))
    for x0, x1 in ((0, c - CORE), (c + CORE, 2 * c)):
        f.box(STONE, x0 - (.05 if x0 == 0 else 0), x1 + (.05 if x1 > 9 else 0), 5.42, 5.66, 0, .22, (4,))
        f.box(STONE, x0 - (.05 if x0 == 0 else 0), x1 + (.05 if x1 > 9 else 0), SHELF - .05, SHELF + .16, -.5, .2, ())
    f.box(STONE, c - CORE - .1, c + CORE + .1, SHELF - .12, SHELF + .14, 0, .16, (4,))
    # The room over the arch: a window between two niches with statues.
    window = arched(c, .62, 7.65, 9.45, 8)
    niches = [arched(c + x, .6, 7.85, 9.5, 6) for x in (-2.3, 2.3)]
    f.relief(STONE, s.box(c - CORE, SHELF, c + CORE, CAPS).difference(s.union_all([window, *niches])), 0, 0, "none")
    f.reveal(STONE, window, -.3, .1)
    f.relief(GLASS, window, -.3, -.3, "none")
    frame(f, STONE, window, .24, .1)
    f.box(STONE, c - 1, c + 1, 7.45, 7.65, 0, .3, (4,))
    f.box(STONE, c - .9, c + .9, 10.12, 10.34, 0, .26, (4,))
    for x, figure in zip((-2.3, 2.3), figures):
        niche(f, c + x, .6, 7.85, 9.5)
        f.box(STONE, c + x - .72, c + x + .72, 7.68, 7.85, 0, .36, (4,))
        f.box(STONE, c + x - .62, c + x + .62, 6.95, 7.68, 0, .24, (4,))
        p = f.at(c + x, 7.85, .02)
        stand(m, ROUND, figure, p[0], -p[2], 7.85, 90 * sign, 1.13)
    for x in (-3.58, -1.24, 1.24, 3.58):
        pilaster(f, c + x, SHELF + .14, NECK, CAPS, .13, .46, .35)
    # The shield over the keystone.
    lump(f, STONE, c, 7.05, .62, .44, np.pi / 2, .1, .32)
    lump(f, STONE, c, 7.72, .2, .26, 0, .1, .3)
    # The round pediment.
    curve = pediment_curve(0)
    f.relief(STONE, s.Polygon([(c + x, z) for x, z in curve]), .02, .02, "none")
    low = pediment_curve(-.34)
    rows = [np.array([f.at(c + x, max(z, EAVES), d) for x, z in line]) for line, d in ((low, .02), (low, .4), (curve, .44))]
    for a, b in zip(rows, rows[1:]):
        v = np.concatenate([np.stack([a[:-1], a[1:], b[1:]], 1), np.stack([a[:-1], b[1:], b[:-1]], 1)])
        out = np.cross(v[:, 1] - v[:, 0], v[:, 2] - v[:, 0]) @ (f.normal + [0, -.3, 0])
        m.add(STONE, np.where(out[:, None, None] > 0, v, v[:, ::-1]))
    f.box(STONE, c - 1.7, c + 1.7, 11.62, 12.55, 0, .14, (4,))
    f.box(STONE, c - 1.85, c + 1.85, 12.5, 12.66, 0, .22, (4,))
    for q in (-1, 1):                       # horns of plenty
        lump(f, STONE, c + q * 1.98, 12.1, .5, .16, np.pi / 2, .02, .24)
        lump(f, STONE, c + q * 2.5, 11.78, .5, .16, 0, .02, .26)


def pediment_curve(out, n=14):
    """The round top of the front, as x and z. out moves it."""
    r = (WIDE ** 2 + (TOP - EAVES) ** 2) / 2 / (TOP - EAVES)
    a = np.arcsin(WIDE / r)
    t = np.linspace(-a, a, n + 1)
    return [((r + out) * np.sin(q), TOP - r + (r + out) * np.cos(q)) for q in t]


def vault(m, n=14):
    """The lead roof, from front to front."""
    p = pediment_curve(.02, n)
    y = DEEP + .44
    for (a, z), (b, w) in zip(p, p[1:]):
        m.add(LEAD, [[at(a, -y, z), at(b, -y, w), at(b, y, w)], [at(a, -y, z), at(b, y, w), at(a, y, z)]])


SCROLL = [(CORE, 9.9), (4.15, 9.85), (4.2, 9.3), (4.45, 8.6), (4.95, 8.15), (5.45, 7.95), (5.65, 7.5), (5.5, 7.05), (5.2, 6.85), (CORE, 6.85)]


def upright(m, shape, q, y, look):
    """A flat shape in x and z, on the side q of the gate, that faces north or south."""
    for tri in s.get_parts(s.constrained_delaunay_triangles(shape)):
        v = np.array([at(q * x, y, z) for x, z in np.asarray(tri.exterior.coords)[:3]])
        m.add(STONE, [v if np.cross(v[1] - v[0], v[2] - v[0])[2] * -look > 0 else v[::-1]])


def shoulders(m):
    """What stands on the low parts: a long scroll that leans on the upper storey, and a beast at each corner."""
    beast = statue(melt(.08, ball((0, .45, 0), (.38, .42, .26)), limb((.25, .6, 0, .2), (.42, 1, 0, .16), (.62, 1.08, 0, .1)), limb((.3, .5, .15, .1), (.42, .05, .15, .09)),
                        limb((.3, .5, -.15, .1), (.42, .05, -.15, .09)), limb((.05, .75, .26, .1), (-.4, 1.05, .34, .17), (-.62, .8, .34, .08)), limb((.05, .75, -.26, .1), (-.4, 1.05, -.34, .17), (-.62, .8, -.34, .08))),
                   (-.85, 0, -.6), (.9, 1.5, .6), .05, 120)
    for q in (-1, 1):
        for y0, y1 in ((-2.65, -2.05), (2.05, 2.65)):
            curl = s.Point(4.95, 7.4)
            for y, look in ((y0, -1), (y1, 1)):
                upright(m, s.Polygon(SCROLL), q, y, look)
                ring = curl.buffer(.42, quad_segs=2).difference(curl.buffer(.2, quad_segs=2))
                upright(m, ring, q, y + look * .1, look)
            for (a, z), (b, w) in zip(SCROLL, SCROLL[1:-1]):
                v = np.array([[at(q * a, y0, z), at(q * b, y0, w), at(q * b, y1, w)], [at(q * a, y0, z), at(q * b, y1, w), at(q * a, y1, z)]])
                m.add(STONE, v[:, ::-1] if q < 0 else v)
            box(m, STONE, *sorted((q * 5.75, q * 6.7)), y0 - .05, y1 + .05, SHELF, 7.05)
            stand(m, ROUND, beast, q * 6.2, (y0 + y1) / 2, 7.05, 0 if q > 0 else 180, 1.05)


def gates(m):
    """The old gates of wood. They stand open against the walls of the passages."""
    for q in (-1, 1):
        box(m, WOOD, *sorted((q * 2.98, q * 2.86)), -2.3, .5, .12, 2.9, ())
        for z in (.7, 1.5, 2.3):
            box(m, WOOD, *sorted((q * 2.86, q * 2.8)), -2.25, .45, z - .08, z + .08, ())
        box(m, WOOD, *sorted((q * 5.48, q * 5.38)), -1.9, -.6, .12, 2.9, ())


def full():
    m = Model(MATERIALS)
    robe = [limb((0, .1, 0, .24), (0, .5, 0, .22), (0, .95, 0, .19), (-.02, 1.3, 0, .2)), ball((0, 1.36, 0), (.15, .13, .24)), limb((0, 1.4, 0, .08), (.03, 1.5, 0, .07)), ball((.04, 1.62, 0), (.12, .15, .11))]
    size = (-.5, 0, -.6), (.6, 1.85, .6), .05, 200
    king = statue(melt(.06, limb((.08, .08, .12, .08), (.05, .5, .12, .09), (0, .85, .08, .15)), limb((-.04, .08, -.12, .08), (0, .5, -.12, .09), (0, .85, -.08, .15)), limb((0, .8, 0, .2), (0, 1.3, 0, .2)),
                       *robe[1:], limb((-.15, 1.3, 0, .16), (-.2, .6, .05, .16), (-.18, .15, .05, .12)), limb((0, 1.36, .22, .09), (.05, 1.05, .36, .08), (.25, 1, .3, .07)),
                       limb((0, 1.36, -.22, .09), (.1, 1.1, -.36, .08), (.3, 1.15, -.2, .07))), *size)
    queen = statue(melt(.07, *robe, limb((0, 1.36, .22, .09), (.1, 1.08, .33, .08), (.26, 1.15, .1, .07)), limb((0, 1.36, -.22, .09), (.08, 1, -.3, .08), (.22, .8, -.25, .07))), *size)
    front(m, -1, (king, king))
    front(m, 1, (queen, queen))
    # The passages, the ends and the shelf over the low parts.
    f = Face(m, (HALF, DEEP), (-HALF, DEEP))
    for hole in openings():
        f.reveal(STONE, s.affinity.translate(hole, HALF, 0), -2 * DEEP)
    for q in (-1, 1):
        for x, z0, z1 in ((HALF, DEPTH, SHELF), (CORE, SHELF, CAPS)):
            band(m, STONE, [(q * x, -q * DEEP), (q * x, q * DEEP)], [(0, z0), (0, z1)])
        a, b = sorted((q * CORE, q * HALF))
        flat(m, STONE, s.box(a, -DEEP, b, DEEP), SHELF + .1)
    ring = [(CORE, -DEEP), (CORE, DEEP), (-CORE, DEEP), (-CORE, -DEEP)]
    band(m, STONE, ring, [(0, CAPS), (.05, 10.62), (.1, 10.7), (.01, 10.74), (.01, 11.1), (.14, 11.18), (.36, 11.3), (.42, EAVES), (0, EAVES + .01)], True)
    vault(m)
    shoulders(m)
    gates(m)
    return m


def simple():
    m = Model(MATERIALS)
    for sign in (-1, 1):
        f = Face(m, (sign * HALF, sign * DEEP), (-sign * HALF, sign * DEEP))
        c = HALF
        f.relief(STONE, s.box(0, DEPTH, 2 * c, SHELF + .1).difference(s.union_all([s.affinity.translate(h, c, 0) for h in openings(4)])), 0, 0, "none")
        f.relief(STONE, s.box(c - CORE, SHELF, c + CORE, CAPS), 0, 0, "none")
        f.relief(GLASS, arched(c, .62, 7.65, 9.45, 4), .05, .05, "none")
        curve = [(c + x, z) for x, z in pediment_curve(0, 6)]
        f.relief(STONE, s.Polygon(curve), .4, .4, "none")
        for q in (-1, 1):
            f.relief(STONE, s.Polygon([(c + q * x, z) for x, z in SCROLL[::3]] + [(c + q * CORE, 6.85)]).buffer(0), -.7, -.1)
    f = Face(m, (HALF, DEEP), (-HALF, DEEP))
    for hole in openings(4):
        f.reveal(STONE, s.affinity.translate(hole, HALF, 0), -2 * DEEP)
    for q in (-1, 1):
        for x, z0, z1 in ((HALF, DEPTH, SHELF + .1), (CORE, SHELF, CAPS)):
            band(m, STONE, [(q * x, -q * DEEP), (q * x, q * DEEP)], [(0, z0), (0, z1)])
        a, b = sorted((q * CORE, q * HALF))
        flat(m, STONE, s.box(a, -DEEP, b, DEEP), SHELF + .1)
        for y in (-2.35, 2.35):
            box(m, ROUND, q * 6.2 - .4, q * 6.2 + .4, y - .3, y + .3, SHELF, 8.2, (0,), -.15)
    band(m, STONE, [(CORE, -DEEP), (CORE, DEEP), (-CORE, DEEP), (-CORE, -DEEP)], [(0, CAPS), (.42, 11.3), (.42, EAVES)], True)
    vault(m, 6)
    return m


here = Path(__file__).resolve()
finish(full(), here.with_suffix(".glb"), {ROUND: 60})
finish(simple(), here.with_name("temple-bar-far.glb"), {})
