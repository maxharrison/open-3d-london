"""Marble Arch, by John Nash, 1827: three arches in white marble with columns on both fronts, and gates of bronze.

x runs along the arch to the east, y through it to the north and z up from the ground, from the middle of the outline in
OSM, all in metres. OSM gives the plan with the feet of the eight columns, and the survey the height. The other heights
come from a photo that looks straight at the north front. The gates hang near the north front. The photos show the
middle ones open. The side gates are locked in OSM, but they stand open here, so that people can walk through."""

import json
import struct
from pathlib import Path

import numpy as np
import scipy.sparse as sparse
import shapely as s

from kit import Front, Model

STONE, COLUMN, SHADE, BRONZE, DARK, LEAD = "stone", "stone:column", "stone:shade", "bronze", "dark", "lead"
MATERIALS = {STONE: (0xBDBBB5, 0, .75), COLUMN: (0xBDBBB5, 0, .75), SHADE: (0x9B9993, 0, .85), BRONZE: (0x2B2D2B, .2, .5), DARK: (0x2E2E2D, 0, .9), LEAD: (0x808283, 0, .8)}

POINT = np.array([527852, 180968])          # the point of the entry
MIDDLE = np.array([527852.3, 180968.4])     # the middle of the outline
TURN = np.radians(13.32)
DEPTH = -2.                                 # the foot of the walls
HALF, DEEP = 8.45, 2.95                     # half the width and half the depth of the walls
ROW = 3.72                                  # how far the middle of a column is from the middle of the arch
COLUMNS = -7.62, -3.15, 3.15, 7.62
FOOT, NECK, CAPS, EAVES, ATTIC = 2.4, 9.2, 10.05, 11.7, 12.95
GREAT, SMALL = (0, 2.35, 6.4), (5.38, 1.43, 4)               # the middle, half the width and the springing of the arches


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


def arched(c, half, foot, spring, steps=8, rise=None):
    """An opening with a round head, or a flatter one if rise is set."""
    t = np.linspace(0, np.pi, steps + 1)
    return s.Polygon([(c - half, foot), (c + half, foot), *((c + half * np.cos(q), spring + (rise or half) * np.sin(q)) for q in t)])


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


def openings(steps=12):
    x, w, z = GREAT
    out = [arched(x, w, DEPTH, z, steps)]
    x, w, z = SMALL
    return out + [arched(q * x, w, DEPTH, z, max(4, steps - 4)) for q in (-1, 1)]


def line(out=0., reach=ROW + .42):
    """The walls with a step round each column, seen from above. The outside is on the right."""
    w = .52
    south = [(-HALF, -DEEP)]
    for x in COLUMNS:
        south += [(x - w, -DEEP), (x - w, -reach), (x + w, -reach), (x + w, -DEEP)]
    south.append((HALF, -DEEP))
    return south + [(-x, -y) for x, y in south]


def victory(f, c, z, r, side, name):
    """A winged figure in the corner over an arch, as a few long lumps."""
    p = lambda a, k: (c + side * k * r * np.cos(a), z + k * r * np.sin(a))
    for a, k, long, wide, lean, out in ((.5, 1.33, .3, .11, 1.25, .2), (.72, 1.36, .3, .15, .95, .3), (.93, 1.4, .13, .11, .6, .34), (.68, 1.6, .36, .13, 1.15, .18), (.8, 1.66, .3, .09, .75, .14), (1.1, 1.33, .26, .06, .3, .2)):
        x, h = p(a, k)
        lump(f, name, x, h, long * r, wide * r, side * lean * -1 + (np.pi if side < 0 else 0), .02, out * min(1, r / 1.6))


def front(m, sign, figure):
    """One of the two fronts. sign is 1 for the north."""
    f = Face(m, (sign * HALF, sign * DEEP), (-sign * HALF, sign * DEEP))
    c = HALF
    holes = [s.affinity.translate(h, c, 0) for h in openings()]
    panels = [s.box(c + q * SMALL[0] - 1, 7.1, c + q * SMALL[0] + 1, 9.35) for q in (-1, 1)]
    f.relief(STONE, s.box(0, DEPTH, 2 * c, CAPS).difference(s.union_all(holes + panels)), 0, 0, "none")
    for x, w, z in (GREAT, SMALL, (-SMALL[0], *SMALL[1:])):
        head = arched(c + x, w, z, z + .01, 12 if w > 2 else 8)
        ring = head.buffer(.2 * w, join_style="mitre").difference(head).intersection(s.box(0, z, 2 * c, 20))
        f.relief(STONE, ring, 0, .12)
        k = w / 2.35
        lump(f, STONE, c + x, z + w * 1.13, .42 * k, .36 * k, np.pi / 2, .1, .42 * k)            # the head on the keystone
        for q in (-1, 1):
            a, b = c + x + q * w, c + x + q * (w + .36)
            f.box(STONE, min(a, b), max(a, b), z - .22, z, 0, .14, (4,))
            victory(f, c + x, z, w, q, STONE)
    for q, panel in zip((-1, 1), panels):
        x = c + q * SMALL[0]
        f.reveal(STONE, panel, -.22, .06)
        f.relief(STONE, panel, -.22, -.22, "none")
        frame(f, STONE, panel, .16, .06)
        for k in (-1, 0, 1):                # three standing figures
            p = f.at(x + k * .56, 7.12, -.12)
            stand(m, STONE, figure, p[0], -p[2], 7.12, 90 * sign + k * 25, 1.12)
        a, b = sorted((x - 1.68, x + 1.68))
        f.box(STONE, a, b, 6.25, 6.55, 0, .14, (4,))
    # Flat columns on the wall, behind the round ones.
    for x in COLUMNS:
        f.box(STONE, c + x - .42, c + x + .42, FOOT, CAPS, 0, .14, (0, 1, 4))


def feet(m, reach=ROW + .76):
    for x in COLUMNS:
        for q in (-1, 1):
            a, b = sorted((q * (DEEP - .1), q * reach))
            box(m, STONE, x - .56, x + .56, a, b, DEPTH, 2.2, (0, 1))
            box(m, STONE, x - .64, x + .64, a, b + .06 if q > 0 else b, 2.2, FOOT, ())
            box(m, STONE, x - .62, x + .62, a, b + .04 if q > 0 else b, DEPTH, .35, (0,))


def leaf(m, x, y0, y1, z0, z1, discs):
    """A leaf of a gate, which stands open along the wall of a passage: a frame, upright bars and rings."""
    wide = abs(y1 - y0)
    for look in (-1, 1):
        a, b = (y0, y1) if look > 0 else (y1, y0)
        f = Face(m, (x + look * .04, a), (x + look * .04, b))
        parts = [s.box(0, z0, wide, z1).difference(s.box(.12, z0 + .12, wide - .12, z1 - .12))]
        if discs:
            size = (z1 - z0) / discs
            for k in range(discs):
                p = s.Point(wide / 2, z0 + (k + .5) * size)
                r = min(wide, size) / 2 - .06
                parts += [p.buffer(r, quad_segs=3).difference(p.buffer(r - .13, quad_segs=3)), p.buffer(r * .55, quad_segs=2), s.box(0, z0 + k * size - .06, wide, z0 + k * size + .06)]
        else:
            n = round(wide / .32)
            parts += [s.box(wide * k / n - .05, z0, wide * k / n + .05, z1 + .25) for k in range(1, n)] + [s.box(0, z0 + 1.2, wide, z0 + 1.32)]
        f.relief(BRONZE, s.union_all(parts), -.08, 0)


def gates(m):
    x, w, z = GREAT
    for q in (-1, 1):
        leaf(m, q * (w - .1), .1, 2.3, .12, 6.1, 3)
        box(m, BRONZE, *sorted((q * (w - .06), q * (w - .18))), 2.3, 2.45, 0, 6.2, ())
        for k in (-1, 1):
            leaf(m, q * SMALL[0] + k * (SMALL[1] - .1), 1, 2.35, .12, 3.7, 0)
    box(m, BRONZE, -w, w, 2.3, 2.42, 6.12, 6.24, ())
    box(m, BRONZE, -w, w, 2.3, 2.42, 6.5, 6.62, ())
    for k in range(9):
        box(m, BRONZE, -2.1 + k * .525 - .06, -2.1 + k * .525 + .06, 2.32, 2.4, 6.24, 6.5, (0, 1))


def full():
    m = Model(MATERIALS)
    figure = statue(melt(.07, limb((0, .1, 0, .25), (0, .5, 0, .22), (0, .95, 0, .19), (-.02, 1.3, 0, .2)), ball((0, 1.36, 0), (.15, .13, .25)), ball((.04, 1.65, 0), (.12, .16, .12)),
                          limb((0, 1.36, .22, .09), (.1, 1.08, .33, .08), (.26, 1.15, .1, .07)), limb((0, 1.36, -.22, .09), (.08, 1, -.32, .08), (.2, .8, -.36, .07))), (-.5, 0, -.6), (.6, 1.9, .6), .05, 90)
    front(m, 1, figure), front(m, -1, figure), feet(m), gates(m)
    f = Face(m, (HALF, DEEP), (-HALF, DEEP))
    for hole in openings():
        f.reveal(STONE, s.affinity.translate(hole, HALF, 0), -2 * DEEP)
    for q in (-1, 1):
        # The plain ends, with three round openings in wreaths.
        f = Face(m, (q * HALF, -q * DEEP), (q * HALF, q * DEEP))
        f.relief(STONE, s.box(0, DEPTH, f.size, CAPS), 0, 0, "none")
        f.box(STONE, 0, f.size, DEPTH, FOOT, 0, .14, (0, 4))
        for y in (-1.5, 0, 1.5):
            disc = lambda r: s.Point(DEEP + y, 9.15).buffer(r, quad_segs=4)
            f.relief(STONE, disc(.46).difference(disc(.3)), 0, .14)
            f.relief(DARK, disc(.3), .03, .03, "none")
        for x in COLUMNS:
            column(m, x, q * ROW, FOOT, CAPS, .43, .85, 12, 0, STONE, COLUMN)
    ring = line()
    band(m, STONE, ring, [(0, CAPS), (.03, 10.4), (.1, 10.62), (.01, 10.66), (.01, 11.15), (.12, 11.22), (.12, 11.36), (.25, 11.42), (.29, EAVES), (-.04, 11.76)], True)
    flat(m, STONE, s.Polygon(ring).difference(s.box(-HALF, -DEEP, HALF, DEEP)), CAPS, False)
    flat(m, STONE, s.Polygon(offset(ring, -.04, True)), 11.76)
    for a, b in zip(ring, ring[1:] + ring[:1]):               # small blocks under the cornice
        size = np.hypot(b[0] - a[0], b[1] - a[1])
        f, n = Face(m, a, b), max(2, round(size / .5))
        for k in range(n):
            f.box(STONE, (k + .5) * size / n - .1, (k + .5) * size / n + .1, 11.24, 11.42, .1, .23, (1, 4))
    # The attic, with a scrolled block over each column.
    wall = [(-HALF, -DEEP), (HALF, -DEEP), (HALF, DEEP), (-HALF, DEEP)]
    band(m, STONE, wall, [(-.12, 11.7), (-.12, 12.6), (.04, 12.68), (.04, 12.88), (-.05, ATTIC)], True)
    flat(m, LEAD, s.box(-HALF, -DEEP, HALF, DEEP).buffer(-.05, join_style="mitre"), ATTIC)
    for x in COLUMNS:
        for q in (-1, 1):
            a, b = sorted((q * 2.6, q * 3.75))
            box(m, STONE, x - .42, x + .42, a, b, 11.7, 12.72, (0,))
            a, b = sorted((q * 2.5, q * 3.85))
            box(m, STONE, x - .5, x + .5, a, b, 12.72, 13.1, ())
            f = Face(m, (x + q * .42, q * 3.75), (x - q * .42, q * 3.75))
            lump(f, STONE, .42, 12.4, .34, .2, 0, 0, .2)
            lump(f, STONE, .42, 11.98, .34, .14, 0, 0, .14)
    return m


def simple():
    m = Model(MATERIALS)
    for q in (-1, 1):
        f = Face(m, (q * HALF, q * DEEP), (-q * HALF, q * DEEP))
        f.relief(STONE, s.box(0, DEPTH, 2 * HALF, CAPS).difference(s.union_all([s.affinity.translate(h, HALF, 0) for h in openings(6)])), 0, 0, "none")
        band(m, STONE, [(q * HALF, -q * DEEP), (q * HALF, q * DEEP)], [(.14, DEPTH), (.14, FOOT), (0, FOOT + .05), (0, CAPS)])
        for x in COLUMNS:
            a, b = sorted((q * (DEEP - .1), q * (ROW + .76)))
            box(m, STONE, x - .6, x + .6, a, b, DEPTH, FOOT)
            box(m, COLUMN, x - .4, x + .4, q * ROW - .4, q * ROW + .4, FOOT, CAPS, (0, 1))
            box(m, STONE, x - .46, x + .46, *sorted((q * 2.6, q * 3.8)), 11.7, 13.1, (0,))
        for k in (-1, 1):
            x = HALF + k * SMALL[0]
            f.relief(SHADE, s.box(x - .8, 7.3, x + .8, 9.2), .04, .04, "none")
    f = Face(m, (HALF, DEEP), (-HALF, DEEP))
    for hole in openings(6):
        f.reveal(STONE, s.affinity.translate(hole, HALF, 0), -2 * DEEP)
    ring = line()
    band(m, STONE, ring, [(0, CAPS), (.05, 11.2), (.28, 11.42), (.28, EAVES), (-.04, 11.76)], True)
    flat(m, STONE, s.Polygon(ring).difference(s.box(-HALF, -DEEP, HALF, DEEP)), CAPS, False)
    flat(m, STONE, s.Polygon(offset(ring, -.04, True)), 11.76)
    box(m, STONE, -HALF, HALF, -DEEP, DEEP, 11.7, ATTIC, (0,))
    return m


here = Path(__file__).resolve()
finish(full(), here.with_suffix(".glb"), {COLUMN: 50})
finish(simple(), here.with_name("marble-arch-far.glb"), {})
