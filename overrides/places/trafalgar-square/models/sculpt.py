"""Shared by the three models of Trafalgar Square: the axes of the square, plain shapes, and statues made from soft
lumps that melt into each other.

All parts are drawn in the axes of the square: u to the east along the foot of the wide steps, h up, v to the north.
u = 0, v = 0 is the middle of the foot of the steps. h = 0 is 9.3 m above sea level, the paving of the square in the
survey. The map draws its paving 0.15 m higher."""

import json
import struct

import numpy as np
import scipy.sparse as sparse
import shapely as s

# The walls, the steps and the column in OSM all turn by this angle.
TURN = np.radians(16.7)
MIDDLE = np.array([530000.06, 180478.2])


def finish(model, point, path, smooth=None):
    """Turn a model from the axes of the square to east, up and south of its point, and write it. smooth has the
    materials that look round, with the angle in degrees at which an edge stays sharp."""
    c, t = np.cos(TURN), np.sin(TURN)
    east, north = MIDDLE - point
    for parts in model.tris.values():
        for k, p in enumerate(parts):
            u, h, v = np.moveaxis(p, -1, 0)
            parts[k] = np.stack([east + u * c - v * t, h, -(north + u * t + v * c)], -1)
    model.save(path)
    if smooth:
        add_normals(path, smooth)


def add_normals(path, creases):
    """Give the parts of a GLB with these materials a normal at each corner: the mean of the faces round it, or that of
    its own face where the mean turns more than the crease of the material away, as on the edge of a box. The kit writes no normals, and without them the map shows every face flat."""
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
        crease = creases.get(doc["materials"][part["material"]]["name"])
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


# Plain shapes. Corners go anticlockwise as seen from outside.
def quads(model, name, a, b, c, d):
    """Four rows of corners, anticlockwise from outside."""
    a, b, c, d = (np.asarray(x, float).reshape(-1, 3) for x in (a, b, c, d))
    model.add(name, np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]))


def loft(model, name, rings, closed=True, low=False, high=False):
    """Join rings of corners, from the bottom up. Each ring goes anticlockwise seen from above."""
    r = np.asarray(rings, float)
    a, b = r[:-1], r[1:]
    if closed:
        quads(model, name, a, np.roll(a, -1, 1), np.roll(b, -1, 1), b)
    else:
        quads(model, name, a[:, :-1], a[:, 1:], b[:, 1:], b[:, :-1])
    for ring, use, turn in ((r[0], low, -1), (r[-1], high, 1)):
        if use:
            model.add(name, [[ring[0], p, q][::turn] for p, q in zip(ring[1:-1], ring[2:])])


def rect(u0, u1, v0, v1, h):
    return [(u0, h, v0), (u1, h, v0), (u1, h, v1), (u0, h, v1)]


def box(model, name, u0, u1, h0, h1, v0, v1, low=False, high=True):
    loft(model, name, [rect(u0, u1, v0, v1, h) for h in (h0, h1)], low=low, high=high)


def stack(model, name, u, v, rows, high=True):
    """Square courses around a middle, as (half width, height) or (half width in u, in v, height), from the bottom."""
    rows = [row if len(row) == 3 else (row[0], row[0], row[1]) for row in rows]
    loft(model, name, [rect(u - a, u + a, v - b, v + b, h) for a, b, h in rows], high=high)


def lathe(model, name, u, v, rows, n=12, start=0, high=True, r=1):
    """Turn (radius, height) about an upright axis. r can be a list of n factors, for flutes."""
    a = start + np.arange(n) * 2 * np.pi / n
    loft(model, name, [np.column_stack([u + q * r * np.cos(a), np.full(n, h), v + q * r * np.sin(a)]) for q, h in rows], high=high)


def cover(model, name, shape, height):
    """A flat top. shape is in u and v, height a number or a function of u and v."""
    at = height if callable(height) else lambda u, v: height
    for t in s.get_parts(s.constrained_delaunay_triangles(shape)):
        c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
        model.add(name, [[(u, at(u, v), v) for u, v in c]])


# Statues. A lump is a function that gives how far points lie outside it, roughly in metres.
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


def block(middle, half, turn=None, soft=.02):
    middle, half = np.asarray(middle, float), np.asarray(half, float) - soft

    def far(p):
        q = p - middle
        q = np.abs(q @ np.asarray(turn, float).T if turn is not None else q) - half
        return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - soft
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


def cut(k, lump, *holes):
    def far(p):
        d = lump(p)
        for hole in holes:
            e = -hole(p)
            t = np.clip(.5 - .5 * (e - d) / k, 0, 1)
            d = e + (d - e) * t + k * t * (1 - t)
        return d
    return far


def person(coat, *more):
    """A standing figure of life size: legs, trunk, neck and head. coat has the lumps that hang from the waist."""
    return melt(.05, limb((.02, .08, .11, .075), (.0, .5, .11, .075), (0, .92, .09, .11)),
                limb((.1, .08, -.12, .075), (.08, .5, -.12, .075), (0, .92, -.09, .11)),
                ball((.1, .05, .13), (.16, .065, .065)), ball((.18, .05, -.14), (.16, .065, .065)),
                ball((0, 1, 0), (.15, .2, .2)), ball((.01, 1.25, 0), (.16, .26, .22)), ball((0, 1.4, 0), (.11, .1, .24)),
                limb((0, 1.4, 0, .1), (.02, 1.5, 0, .07)), ball((.03, 1.6, 0), (.115, .135, .098)), ball((.145, 1.58, 0), (.03, .035, .02)), *coat, *more)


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


def stand(model, name, tris, u, h, v, way, size=1, mirror=False):
    """Put a statue in the square. way is where it faces, in degrees anticlockwise from u."""
    a = np.radians(way)
    x, y, z = np.moveaxis(np.asarray(tris, float) * size, -1, 0)
    z = -z if mirror else z
    p = np.stack([u + x * np.cos(a) + z * np.sin(a), h + y, v + x * np.sin(a) - z * np.cos(a)], -1)
    model.add(name, p[:, ::-1] if mirror else p)
