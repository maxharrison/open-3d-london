"""The South Bank Lion at the end of Westminster Bridge, by William Woodington, 1837: a standing lion of white Coade
stone on a high plinth of granite.

OSM gives the place and the outline of the plinth, the survey the height of its top. The shape of the lion and its height
come from one photo, whose camera was fitted to the corners and the chimneys of County Hall. The survey shows a top of only
14.5 m, but its points are 1 m apart and miss the head."""

import json
import struct
from pathlib import Path

import numpy as np
import scipy.sparse as sparse

from kit import Model

LEVEL = 8.6                                 # y = 0 is the pavement beside the plinth
MATERIALS = {"coade": (0xACA99E, 0, .85), "granite": (0x6D6A66, 0, .9), "dark": (0x4A4A4A, 0, .9)}
POINT = np.array([530601, 179675])
SOUTH = np.array([-.1010, -.9949])          # where the lion looks, along the long sides of the plinth
WEST = np.array([-.9949, .1010])
MIDDLE = np.array([530600.72, 179674.68])
HALF = 2.27, 2.81                           # half the outline in OSM, across and along
TOP = 12.8                                  # the top of the plinth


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


# Statues are made from soft lumps that melt into each other, as in Trafalgar Square. A lump is a function that gives
# how far points lie outside it, roughly in metres.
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


def lion(locks=True):
    """Standing, the left paw a step ahead, the head turned to its left and the tail down to the ground. Without locks the
    mane is smooth, for the simple file."""
    pair = lambda make: [make(1), make(-1)]
    body = melt(.2, ball((-1, 1.45, 0), (.72, .52, .5)), limb((-1, 1.5, 0, .48), (.3, 1.55, 0, .52)), ball((.6, 1.55, 0), (.68, .74, .62)))
    # The right legs stand straight. The left ones are a little ahead.
    legs = []
    for z, step in ((1, 0), (-1, .22)):
        legs += [ball((-1.18 + .5 * step, 1.25, .34 * z), (.42, .6, .26)),
                 limb((-1.2 + .6 * step, .95, .38 * z, .26), (-1.5 + step, .62, .38 * z, .16), (-1.4 + step, .2, .38 * z, .15)),
                 ball((-1.24 + step, .13, .38 * z), (.32, .15, .19)),
                 limb((.72 + .4 * step, 1.25, .38 * z, .36), (.8 + .8 * step, .75, .39 * z, .25), (.82 + step, .22, .39 * z, .18)),
                 ball((.98 + step, .14, .39 * z), (.33, .16, .21)),
                 *(ball((x + step, .1, (.38 + d) * z), (.12, .1, .06)) for x in (-.98, 1.24) for d in (-.12, 0, .12))]
    a = np.radians(42)
    turn = np.array([(np.cos(a), 0, -np.sin(a)), (0, 1, 0), (np.sin(a), 0, np.cos(a))])
    neck = np.array([1.05, 2.72, -.12])
    # The parts of the head count from its middle, x to the front.
    place = lambda lump: lambda p: lump((p - neck) @ turn.T)
    mane = melt(.18, limb((.95, 2.75, -.02, .56), (.72, 2.1, 0, .72), (.75, 1.6, 0, .66)), ball((1.1, 1.75, -.05), (.48, .72, .5)),
                ball((.35, 1.95, 0), (.5, .6, .58)))

    def hair(p):
        x, y, z = np.moveaxis(p, -1, 0)
        a = np.arctan2(z, x - .55)
        # Thick locks with furrows between them, that wind on their way down.
        locks = 1 - 2 * np.exp(-(np.sin(6.5 * a + 1.5 * np.sin(2.6 * y + 2 * a)) / .42) ** 2) - .8 * np.exp(-(np.sin(2.7 * y + 2.4 * np.sin(3.5 * a)) / .4) ** 2)
        return mane(p) - .065 * (locks - .5)
    head = melt(.08, ball((.1, .05, 0), (.44, .44, .37)), limb((.2, .3, 0, .16), (.6, .02, 0, .14)), ball((.5, -.16, 0), (.27, .2, .2)),
                *pair(lambda z: ball((.58, -.2, .1 * z), (.17, .14, .12))), *pair(lambda z: ball((.36, .27, .17 * z), (.16, .07, .12))),
                *pair(lambda z: ball((.2, -.14, .24 * z), (.24, .28, .13))))
    head = cut(.025, head, *pair(lambda z: ball((.5, .15, .2 * z), (.13, .075, .1))))
    face = melt(.012, head, *pair(lambda z: ball((.4, .15, .19 * z), .065)))
    jaw = melt(.1, limb((.1, -.4, 0, .2), (.5, -.44, 0, .13)), ball((.42, -.6, 0), (.12, .2, .13)))
    crest = melt(.06, ball((.02, .52, 0), (.3, .16, .24)), *(ball((x, .62, z), (.11, .13, .09)) for x, z in ((.16, .1), (.1, -.12), (-.08, .08), (-.2, -.06))))
    ears = pair(lambda z: ball((-.08, .36, .4 * z), (.1, .16, .1)))
    skull = cut(.02, melt(.04, face, jaw, ball((.74, -.03, 0), (.07, .07, .1)), crest, *ears), ball((.72, -.31, 0), (.3, .035, .13)))
    tail = limb((-1.6, 1.62, 0, .13), (-1.9, 1.35, .02, .115), (-1.98, .85, .06, .1), (-1.88, .4, .12, .1), (-1.62, .1, .2, .13))
    whole = melt(.06, melt(.1, body, *legs), hair if locks else mane, place(skull), tail)
    return cut(.02, whole, block((0, -.5, 0), (5, .5, 3)))


def rock(m, name, rows, high=True):
    """Courses of the plinth, as (metres in from the outline, z)."""
    across, along = HALF
    rings = [[MIDDLE + WEST * x * (across - d) + SOUTH * y * (along - d) for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for d, _ in rows]
    p = np.array([[(e - POINT[0], z - LEVEL, -(n - POINT[1])) for e, n in ring] for ring, (_, z) in zip(rings, rows)])
    t = []
    for a, b in zip(p, p[1:]):
        for i in range(4):
            j = (i + 1) % 4
            t += [[a[j], a[i], b[i]], [a[j], b[i], b[j]]]
    if high:
        t += [[p[-1][2], p[-1][1], p[-1][0]], [p[-1][3], p[-1][2], p[-1][0]]]
    t = np.array(t)
    # All faces look away from the middle or up.
    n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    middle = np.array([MIDDLE[0] - POINT[0], 0, -(MIDDLE[1] - POINT[1])])
    away = t.mean(1) - middle
    wrong = np.where(np.abs(n[:, 1]) > .9 * np.linalg.norm(n, axis=1), n[:, 1] < 0, n[:, 0] * away[:, 0] + n[:, 2] * away[:, 2] < 0)
    t[wrong] = t[wrong][:, ::-1]
    m.add(name, t)


def stand(m, name, tris):
    """Put the lion on its plinth. It counts x to its front, y up and z to its right."""
    x, y, z = np.moveaxis(np.asarray(tris, float), -1, 0)
    e, n = (MIDDLE[k] - POINT[k] + (x * 1.14 + .08) * SOUTH[k] + z * 1.12 * WEST[k] for k in (0, 1))
    m.add(name, np.stack([e, TOP + .1 - LEVEL + y * 1.05, -n], -1))


def plinth(m, far=False):
    if far:
        rock(m, "granite", [(.18, 2), (.18, 12.1)])
        rock(m, "dark", [(.45, 12.1), (.6, TOP + .1)])
        return
    rock(m, "granite", [(0, 2), (0, 9.1), (.06, 9.3), (.22, 9.55), (.22, 11.55)], False)
    rock(m, "dark", [(.22, 11.55), (.16, 11.6), (.1, 11.75), (-.1, 11.85), (-.1, 11.98), (.3, 12.08), (.42, 12.1), (.42, 12.42), (.62, 12.44), (.62, TOP)])
    # The joints between the courses, and the slab that the lion stands on.
    for z in (10.2, 10.88):
        rock(m, "dark", [(.215, z), (.215, z + .03)], False)
    rock(m, "coade", [(1.35, TOP), (1.35, TOP + .1)])


def care(v):
    """The face counts more than the rest when the shape is simplified."""
    return 1 + 5 * (v[:, 1] > 2.2) * (v[:, 0] > 1)


def full():
    m = Model(MATERIALS)
    plinth(m)
    stand(m, "coade", statue(lion(), (-2.2, -.06, -1), (2.1, 3.6, 1), .036, 4700, care))
    return m


def far():
    m = Model(MATERIALS)
    plinth(m, True)
    stand(m, "coade", statue(lion(False), (-2.2, -.06, -1), (2.1, 3.6, 1), .06, 560))
    return m


here = Path(__file__)
for model, path in ((full(), here.with_suffix(".glb")), (far(), here.with_name(here.stem + "-far.glb"))):
    model.save(path)
    add_normals(path, {"coade": 80})
