"""Wellington Arch, by Decimus Burton, 1828: one tall opening between Corinthian columns, and on top the bronze chariot
with four horses and the angel of peace, by Adrian Jones, 1912.

x runs along the arch to the north, y through it to the west and z up from the ground, from the middle of the outline in
OSM, all in metres. OSM draws the edge of the cornice. The survey gives the heights up to the foot of the chariot. The
heights of the columns and the opening come from a photo that looks straight at the west front, at the scale of the
survey. The chariot was estimated from two photos: the wreath is about 7.4 m above its foot. The horses look west."""

import json
import struct
from pathlib import Path

import numpy as np
import scipy.sparse as sparse
import shapely as s

from kit import Front, Model

STONE, FLUTE, SHADE, BRONZE, GATE, GLASS, DARK, LEAD = "stone", "stone:flute", "stone:shade", "bronze", "gate", "glass", "dark", "lead"
MATERIALS = {STONE: (0xAEA899, 0, .85), FLUTE: (0xAEA899, 0, .85), SHADE: (0x7D786D, 0, .9), BRONZE: (0x33383A, .15, .55), GATE: (0x4C6F61, .05, .7),
             GLASS: (0x39434B, .1, .2), DARK: (0x2B2A28, 0, .9), LEAD: (0x7E8081, 0, .8)}

POINT = np.array([528443, 179798])          # the point of the entry
MIDDLE = np.array([528443.3, 179798.4])     # the middle of the outline
TURN = np.radians(89.82)
DEPTH = -2.                                 # the foot of the walls
HALF, DEEP = 10.05, 5.3                     # half the width and half the depth of the walls
WIDE, OUT = 7.15, 7.6                       # the same for the porches
COLUMNS = -6.55, -3.72, 3.72, 6.55
ROW = 7.03                                  # how far the middle of a column is from the middle of the arch
FOOT, NECK, CAPS, EAVES, STEP, ATTIC, BASE = 2., 10.7, 11.75, 14.1, 14.95, 18.3, 19.75
GAP, SPRING = 2.6, 7.5                      # half the width of the opening, and where its round head starts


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


def opening(steps=14):
    return arched(0, GAP, DEPTH, SPRING, steps)


def line():
    """The walls over the columns, seen from above. The outside is on the right."""
    half = [(-HALF, -DEEP), (-WIDE, -DEEP), (-WIDE, -OUT), (WIDE, -OUT), (WIDE, -DEEP), (HALF, -DEEP)]
    return half + [(-x, -y) for x, y in half]


def wreath(f, x, z, r=.42):
    """A round badge."""
    disc = lambda k: s.Point(x, z).buffer(r * k, quad_segs=3)
    f.relief(SHADE, disc(1).difference(disc(.68)), 0, .1)
    f.relief(STONE, disc(.5), 0, .08)


def front(m, sign):
    """One of the two fronts. sign is 1 for the west."""
    f = Face(m, (sign * HALF, sign * DEEP), (-sign * HALF, sign * DEEP))
    c = HALF
    f.relief(STONE, s.box(0, DEPTH, 2 * c, CAPS).difference(s.affinity.translate(opening(), c, 0)), 0, 0, "none")
    head = arched(c, GAP, FOOT, SPRING, 14)
    ring = head.buffer(.62, join_style="mitre").difference(head).intersection(s.box(0, FOOT, 2 * c, 20))
    f.relief(STONE, ring, 0, .12)
    ring = head.buffer(.62, join_style="mitre").difference(head.buffer(.42, join_style="mitre")).intersection(s.box(0, FOOT, 2 * c, 20))
    f.relief(STONE, ring, .12, .2)
    for q in (-1, 1):                       # the foot of the wall beside the opening
        a, b = sorted((c + q * (GAP + .02), c + q * HALF))
        f.box(STONE, a, b, DEPTH, 1.82, 0, .3, (0, 4))
        f.box(STONE, a, b, 1.82, FOOT, 0, .4, (4,))
        a, b = sorted((c + q * 4.45, c + q * 5.85))
        f.box(DARK if q * sign > 0 else STONE, a, b, 2.5, 3.3, 0, .08, (4,))
    for x in COLUMNS:
        pilaster(f, c + x, FOOT, NECK, CAPS, .18, .95, .55)
    for x in (-9.42, 9.42):
        fluted(f, c + x)
    for x in (-5.13, -2.2, 0, 2.2, 5.13):
        wreath(f, c + x, 11.05)


def fluted(f, x):
    """A flat column at a corner, with grooves."""
    pilaster(f, x, FOOT, NECK, CAPS, .3, 1.12, .55)
    for k in range(4):
        f.relief(SHADE, s.box(x - .42 + k * .28 - .05, 2.8, x - .42 + k * .28 + .05, 10.45), .31, .31, "none")


def side(m, q):
    """A narrow side, with a door and a window."""
    f = Face(m, (q * HALF, -q * DEEP), (q * HALF, q * DEEP))
    c = DEEP
    door, light = s.box(c - .48, DEPTH, c + .48, 1.75), s.box(c - .45, 2.35, c + .45, 4.95)
    f.relief(STONE, s.box(0, DEPTH, f.size, CAPS).difference(light), 0, 0, "none")
    f.reveal(STONE, light, -.35)
    f.relief(GLASS, light, -.35, -.35, "none")
    for k in (3, 3.65, 4.3):
        f.relief(STONE, s.box(c - .45, k - .05, c + .45, k + .05), -.32, -.32, "none")
    f.box(STONE, c - .75, c + .75, 5, 5.22, 0, .2, (4,))
    for a, b in ((0, c - .6), (c + .6, f.size)):
        f.box(STONE, a, b, DEPTH, 1.82, 0, .3, (0, 4))
        f.box(STONE, a, b, 1.82, FOOT, 0, .4, (4,))
    f.relief(DARK, door, .03, .03, "none")
    for x in (.66, f.size - .66):
        fluted(f, x)
    f.box(SHADE, c - 1.65, c + 1.65, 8.35, 9.15, 0, .08, (4,))
    for k in range(6):                      # leaves that curl along the panel
        wreath(f, c - 1.37 + k * .55, 8.75, .25)
    for y in (-1.6, 0, 1.6):
        wreath(f, c + y, 11.05)


def porches(m, simple=False):
    """The four blocks that carry the columns."""
    for x in (-1, 1):
        for y in (-1, 1):
            a, b = sorted((x * 2.95, x * 7.45))
            low, high = sorted((y * (DEEP - .1), y * 7.95))
            box(m, STONE, a, b, low, high, DEPTH, FOOT)
            if not simple:
                box(m, STONE, a - .07, b + .07, *sorted((y * (DEEP - .1), y * 8.02)), 1.82, FOOT + .01, ())


def cornice(m, simple=False):
    ring = line()
    rows = [(0, CAPS), (.05, 13.2), (.92, 13.7), (.98, EAVES), (-.3, 14.2)]
    if not simple:
        rows = [(0, CAPS), (.03, 12.15), (.08, 12.18), (.18, 12.5), (.02, 12.55), (.02, 13.2), (.3, 13.3), (.3, 13.55), (.88, 13.72), (.98, EAVES), (-.3, 14.2)]
        for a, b in zip(ring, ring[1:] + ring[:1]):
            f = Face(m, a, b)
            n = max(2, round(f.size / .75))
            for k in range(n):              # brackets under the cornice
                x = (k + .5) * f.size / n
                f.box(STONE, x - .14, x + .14, 13.5, 13.72, .28, .8, (1, 4))
    band(m, STONE, ring, rows, True)
    flat(m, STONE, s.Polygon(ring).difference(s.box(-HALF, -DEEP, HALF, DEEP)), CAPS, False)
    flat(m, STONE, s.Polygon(offset(ring, -.3, True)), 14.2)
    band(m, STONE, offset(ring, -.35, True), [(0, 14.15), (0, STEP)], True)
    flat(m, LEAD, s.Polygon(offset(ring, -.35, True)), STEP)
    box(m, STONE, -7.1, 7.1, -4.25, 4.25, STEP - .05, 17.75, (0, 1))
    box(m, STONE, -7.35, 7.35, -4.5, 4.5, 17.75, 17.98, ())
    box(m, STONE, -7.15, 7.15, -4.3, 4.3, 17.9, ATTIC)
    box(m, STONE, -3.5, 3.5, -4.2, 4.15, ATTIC - .05, BASE)


def passage(m):
    """The walls and the coffered ceiling of the opening, with the gates, which stand open."""
    f = Face(m, (HALF, DEEP), (-HALF, DEEP))
    f.reveal(STONE, s.affinity.translate(opening(), HALF, 0), -2 * DEEP)
    for i in range(9):
        t = np.radians(12 + 156 * np.array([i + .16, i + .84]) / 9)
        for j in range(6):
            y = -4.5 + 9 * np.array([j + .16, j + .84]) / 6
            c = [at(2.55 * np.cos(a), k, SPRING + 2.55 * np.sin(a)) for a, k in ((t[0], y[0]), (t[1], y[0]), (t[1], y[1]), (t[0], y[1]))]
            v = np.array([[c[0], c[1], c[2]], [c[0], c[2], c[3]]])
            inward = np.array([0, SPRING, 0]) - c[0]
            m.add(SHADE, v if np.dot(np.cross(c[1] - c[0], c[2] - c[0]), inward * [1, 1, 0]) > 0 else v[:, ::-1])
    for q in (-1, 1):
        f = Face(m, (q * GAP, q * DEEP), (q * GAP, -q * DEEP))
        f.box(STONE, 0, f.size, SPRING - .25, SPRING, 0, .1, (4,))
        side_ = lambda y: DEEP - q * y      # from the axis of the arch to the length along this wall
        for name, a, b, z0, z1 in ((GLASS, -1.3, -.2, 2.7, 5.2), (DARK, -1.3, -.2, 0, 2.1)):
            x0, x1 = sorted((side_(a), side_(b)))
            f.relief(name, s.box(x0, z0, x1, z1), .03, .03, "none")
        leaf(m, q * (GAP - .12), 2.2, 4.75)


def leaf(m, x, y0, y1):
    """One of the two iron gates: a frame, a sun wheel in the middle and scrolls round it."""
    wide = y1 - y0
    top = 5.6
    p = s.Point(wide / 2, 2.7)
    ring = lambda q, r, w: q.buffer(r, quad_segs=3).difference(q.buffer(r - w, quad_segs=3))
    parts = [s.box(0, .15, wide, top).difference(s.box(.14, .29, wide - .14, top - .14)), ring(p, 1.15, .13), p.buffer(.55, quad_segs=3), s.box(0, 4.75, wide, 4.88), s.box(0, .75, wide, .87)]
    parts += [s.LineString([(wide / 2 + r * np.cos(a), 2.7 + r * np.sin(a)) for r in (.5, 1.1)]).buffer(.07) for a in np.arange(8) * np.pi / 4]
    parts += [ring(s.Point(wide * k, z), .33, .11) for k in (.25, .75) for z in (1.22, 4.33)] + [ring(s.Point(wide * k, 5.17), .24, .1) for k in (.18, .5, .82)]
    parts += [s.Polygon([(.1, top), (wide - .1, top), (wide * .85, top + .35), (wide * .5, top + .5), (wide * .1, top + 1)])]
    shape = s.union_all(parts).simplify(.02)
    for look in (-1, 1):
        a, b = (y0, y1) if look > 0 else (y1, y0)
        f = Face(m, (x + look * .05, a), (x + look * .05, b))
        f.relief(GATE, shape if look > 0 else s.affinity.scale(shape, -1, 1, origin=(wide / 2, 0)), -.1, 0, "all" if look > 0 else "none")


def horse(far, near):
    """A rearing horse, 3.7 m high, looking along x. far and near say how its front legs reach out."""
    def leg(z, k):
        return limb((1.05, 2.05, z, .26), (1.7 + .25 * k, 2.05 + .3 * k, z, .15), (1.75 + .75 * k, 1.4 + .75 * k, z, .1), (1.85 + .8 * k, 1.28 + .8 * k, z, .13))
    hind = lambda z: limb((-.55, 1.35, z, .36), (-.2, .95, z, .22), (-.75, .55, z, .14), (-.6, .12, z, .12), (-.45, .06, z, .13))
    return melt(.1, limb((-.5, 1.4, 0, .5), (.2, 1.75, 0, .5), (.9, 2.25, 0, .47)), hind(.28), hind(-.28), leg(.27, far), leg(-.27, near),
                limb((.95, 2.4, 0, .4), (1.3, 2.95, 0, .27), (1.45, 3.35, 0, .2)), limb((1.45, 3.4, 0, .2), (1.75, 3.15, 0, .17), (2.0, 2.85, 0, .11)),
                limb((1.38, 3.5, .1, .07), (1.36, 3.7, .12, .04)), limb((1.38, 3.5, -.1, .07), (1.36, 3.7, -.12, .04)), limb((1.2, 3.45, 0, .1), (.95, 2.95, 0, .12), (.65, 2.6, 0, .08)),
                limb((-.9, 1.6, 0, .12), (-1.3, 1.35, 0, .16), (-1.45, .7, 0, .1)))


def quadriga(m):
    """The chariot, the four horses and the angel."""
    size = (-1.7, 0, -.8), (2.9, 3.9, .8), .1, 520
    one, two = statue(horse(.7, 0), *size), statue(horse(0, .15), *size)
    for x, y, way, body, flip in ((-.86, 1.9, 93, two, False), (.86, 1.9, 87, two, True), (-2.45, 1.55, 110, one, True), (2.45, 1.55, 70, one, False)):
        stand(m, BRONZE, (body * [1, 1, -1])[:, ::-1] if flip else body, x, y, BASE - .02, way, 1.13)
    # The chariot, on two wheels, and the pole between the horses.
    box(m, BRONZE, -1, 1, -2.5, -.7, BASE + .75, BASE + 1.75)
    box(m, BRONZE, -1.15, 1.15, -.9, -.55, BASE + .7, BASE + 2.35, ())
    for q in (-1, 1):
        box(m, BRONZE, *sorted((q * .95, q * 1.12)), -2.5, -.7, BASE + 1.6, BASE + 2.05, ())
        for look in (-1, 1):
            x = q * 1.3 + look * .08
            f = Face(m, (x, -look * 3), (x, look * 3))
            p = s.Point(3 - look * 1.6, BASE + .85)
            wheel = [p.buffer(.85, quad_segs=4).difference(p.buffer(.66, quad_segs=4)), p.buffer(.2, quad_segs=2)]
            wheel += [s.LineString([(p.x + .75 * np.cos(a), p.y + .75 * np.sin(a)), (p.x - .75 * np.cos(a), p.y - .75 * np.sin(a))]).buffer(.06) for a in np.arange(3) * np.pi / 3]
            f.relief(BRONZE, s.union_all(wheel), -.16, 0, "all" if look > 0 else "none")
    m.beam(BRONZE, at(0, -.6, BASE + 1), at(0, 3.6, BASE + 1.7), .16, .16, (0, 1, 0))
    for x in (-1.6, 1.6):
        m.beam(BRONZE, at(x * .3, -.6, BASE + 1.9), at(x * 1.2, 1.6, BASE + 2.5), .1, .1, (0, 1, 0))
    m.beam(BRONZE, at(-1.9, 2.4, BASE + 2.5), at(1.9, 2.4, BASE + 2.5), .14, .14, (0, 1, 0))
    # The angel, with a wreath in the right hand and a branch in the left.
    robe = melt(.12, limb((-.25, .1, 0, .5), (-.05, .9, 0, .4), (.05, 1.7, 0, .3), (.05, 2.35, 0, .3)), ball((.08, 2.5, 0), (.22, .25, .4)), limb((.08, 2.6, 0, .13), (.12, 2.85, 0, .12)), ball((.16, 3.05, 0), (.2, .25, .19)),
                limb((.05, 2.55, .36, .14), (.12, 3.2, .62, .11), (.2, 3.95, .72, .08)), limb((.05, 2.5, -.36, .14), (.15, 2.05, -.75, .11), (.45, 1.95, -1.1, .07)),
                limb((-.2, 2, .2, .2), (-.6, 1.1, .35, .22), (-.75, .4, .3, .15)), limb((-.2, 2, -.2, .2), (-.6, 1.1, -.35, .22), (-.75, .4, -.3, .15)))
    foot = BASE + 1.72
    stand(m, BRONZE, statue(robe, (-1.2, 0, -1.4), (.9, 4.2, 1), .1, 620), 0, -1.7, foot, 90, 1.13)
    boy = melt(.08, limb((0, .1, 0, .28), (0, .8, 0, .22)), ball((.05, 1.15, 0), (.17, .2, .16)), limb((0, .75, .2, .1), (.5, .7, .3, .08)), limb((0, .75, -.2, .1), (.5, .7, -.3, .08)))
    stand(m, BRONZE, statue(boy, (-.4, -.2, -.5), (.7, 1.5, .5), .08, 110), 0, -.75, BASE + 2, 90, 1)
    middle = np.array([.81, -1.47, foot + 5])              # the wreath
    for k in range(8):
        a, b = k * np.pi / 4, (k + 1) * np.pi / 4
        p = [middle + .4 * np.array([np.cos(t), 0, np.sin(t)]) for t in (a, b)]
        m.beam(BRONZE, at(*p[0]), at(*p[1]), .16, .16, (0, 0, 1))
    m.beam(BRONZE, at(-1.24, -1.19, foot + 2.1), at(-1.5, -1.05, foot + 3.1), .16, .16, (0, 0, 1))
    # Each wing is a flat blade with the tips of the long feathers on its back edge.
    tips = [(.75, 3.3), (1.2, 3.1), (1.6, 2.75), (1.9, 2.3), (2.05, 1.8), (2., 1.3), (1.8, .85), (1.45, .4)]
    edge = [(-.1, -.3), (-.05, .5), (.05, 1.5), (.3, 2.5), tips[0]]
    for a, b in zip(tips, tips[1:]):
        edge += [((a[0] + b[0]) * .43, (a[1] + b[1]) * .455), b]
    for q in (-1, 1):
        put = lambda p, d: at(*(np.array([q * .2, -1.98, foot + 2.55]) + p[0] * np.array([q * .72, -.69, 0]) + p[1] * np.array([q * .12, -.2, .97]) + d * np.array([q * .69, .72, 0])))
        for tri in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(edge))):
            c = np.asarray(tri.exterior.coords)[:3]
            for d in (-.06, .06):
                v = np.array([put(p, d) for p in c])
                look = put((0, 0), 1) - put((0, 0), 0)
                m.add(BRONZE, [v if np.dot(np.cross(v[1] - v[0], v[2] - v[0]), look) * d > 0 else v[::-1]])
        ring = np.array(s.geometry.polygon.orient(s.Polygon(edge), q).exterior.coords)
        for a, b in zip(ring, ring[1:]):
            m.add(BRONZE, [[put(a, .06), put(b, -.06), put(b, .06)], [put(a, .06), put(a, -.06), put(b, -.06)]])


def full():
    m = Model(MATERIALS)
    for q in (-1, 1):
        front(m, q), side(m, q)
        for x in COLUMNS:
            column(m, x, q * ROW, FOOT, CAPS, .5, 1.05, 12, 0, STONE, FLUTE)
    porches(m), cornice(m), passage(m), quadriga(m)
    return m


def simple():
    m = Model(MATERIALS)
    for q in (-1, 1):
        f = Face(m, (q * HALF, q * DEEP), (-q * HALF, q * DEEP))
        f.relief(STONE, s.box(0, DEPTH, 2 * HALF, CAPS).difference(s.affinity.translate(opening(6), HALF, 0)), 0, 0, "none")
        band(m, STONE, [(q * HALF, -q * DEEP), (q * HALF, q * DEEP)], [(.35, DEPTH), (.35, FOOT), (0, FOOT + .05), (0, CAPS)])
        for x in COLUMNS:
            box(m, FLUTE, x - .47, x + .47, q * ROW - .47, q * ROW + .47, FOOT, CAPS, (0, 1))
    f = Face(m, (HALF, DEEP), (-HALF, DEEP))
    f.reveal(STONE, s.affinity.translate(opening(6), HALF, 0), -2 * DEEP)
    porches(m, True), cornice(m, True)
    # The chariot, from a few blocks.
    def block(x, y, z, half, wide, high, top=0., name=BRONZE):
        box(m, name, x - half, x + half, y - wide, y + wide, BASE + z, BASE + z + high, (0,), top)
    for x, y in ((-2.5, 2), (-.86, 2.4), (.86, 2.4), (2.5, 2)):
        a, b = [at(x, y - 1.2, BASE), at(x, y + .9, BASE + 2.6)]
        m.beam(BRONZE, a, b, .95, 1.1, (0, 1, 0))
        m.beam(BRONZE, at(x, y + .7, BASE + 2.1), at(x, y + 1.5, BASE + 4), .55, .75, (0, 0, 1))
        m.beam(BRONZE, at(x, y + .6, BASE + 2.2), at(x * 1.15, y + 2.2, BASE + 2), .5, .3, (0, 1, 0))
    block(0, -1.6, 0, 1.3, 1, 2)
    block(0, -1.7, 1.8, .5, .5, 3.6, -.15)
    m.beam(BRONZE, at(.35, -1.6, BASE + 4.6), at(.8, -1.5, BASE + 7.1), .3, .3, (0, 0, 1))
    for q in (-1, 1):
        root, tip = np.array([q * .6, -2.2, BASE + 4]), np.array([q * 1.4, -3.1, BASE + 7.2])
        m.beam(BRONZE, at(*root), at(*tip), 1.4, .15, (0, 0, 1))
    return m


here = Path(__file__).resolve()
finish(full(), here.with_suffix(".glb"), {BRONZE: 55, FLUTE: 50})
finish(simple(), here.with_name("wellington-arch-far.glb"), {})
