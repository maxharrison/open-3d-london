"""The London Eye: the wheel with its 32 capsules, the legs, the cables to Jubilee Gardens and the boarding platform.

Places in this script are (u, v, y) in metres: u runs along the wheel to the north, v across it to the land, y up from
the riverside walk. The wheel is made so that it can turn later:
- turn-... is what turns with the rim.
- ride-... is the capsules. The 32 follow each other, all with the same triangles and vertices, only moved.
- All other materials stand still."""

import hashlib
import json
import struct
from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

HERE = Path(__file__).parent
# The line of the wheel in the survey is 6.0 degrees clockwise from north. OSM has 5.85.
TURN = np.radians(6)
U, V = np.array([np.sin(TURN), 0, -np.cos(TURN)]), np.array([np.cos(TURN), 0, np.sin(TURN)])
# The axis, 74.1 m above sea level. The walk is 5.1 m above it. Survey and OSM agree within 0.3 m.
HUB = 69.0
# Middle of the capsules. The survey gives 64.8, OSM 65.5.
RIDE = 65.0
CAPSULES = 32
# Which way the wheel turns: 1 when its top goes to the north, -1 to the south. It turns clockwise, seen from the river.
WAY = -1
# The rim: one tube inside and two outside with the rails for the tyres. The survey has the rails 61.3 m from the axis.
INNER, OUTER, HALF = 55.0, 60.85, 3.9
STEP = 2 * np.pi / 64
# The real cables are about 7 cm thick. At 0.10 they break up into dots at 300 m, and at 0.17 they look heavy from below.
CABLE = .13
BED = -11.4

MATERIALS = {
    "turn-white": (0xc9cccc, .1, .5),
    "turn-cable": (0x6c7174, .3, .5),
    "ride-white": (0xa4a9ac, .1, .45),
    "ride-glass": (0x42555d, .1, .12),
    "white": (0xc9cccc, .1, .5),
    "orange": (0xa04a20, .1, .55),
    "grey": (0x85878a, .1, .7),
    "clear": (0x9fb8b4, 0, .1),
}
# From afar a capsule is a few dots, where the white frame and the glass run together.
FAR = MATERIALS | {"ride-glass": (0x5a6b72, .1, .4)}


def P(u, v, y):
    return u * U + v * V + np.array([0, y, 0])


def W(turn, r, v):
    """A point of the wheel: its angle from the top towards the north, its distance from the axis, and v."""
    return P(r * np.sin(turn), v, HUB + r * np.cos(turn))


class Eye(Model):
    def __init__(self, materials=MATERIALS):
        super().__init__(materials)
        self.ride = {}

    def tube(self, name, a, b, r, sides=6, r1=None, caps=False):
        """A round bar from a to b, which can get thinner."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        way = (b - a) / np.linalg.norm(b - a)
        x = np.cross(way, [0, 1, 0] if abs(way[1]) < .9 else U)
        x /= np.linalg.norm(x)
        z = np.cross(way, x)
        t = (np.arange(sides + 1) + .5) * 2 * np.pi / sides
        ring = np.cos(t)[:, None] * x + np.sin(t)[:, None] * z
        low, high = a + r * ring, b + (r if r1 is None else r1) * ring
        self.add(name, np.concatenate([np.stack([low[:-1], low[1:], high[1:]], 1), np.stack([low[:-1], high[1:], high[:-1]], 1)]))
        if caps:
            for c, end, flip in ((a, low, True), (b, high, False)):
                fan = np.stack([np.broadcast_to(c, (sides, 3)), end[:-1], end[1:]], 1)
                self.add(name, fan[:, ::-1] if flip else fan)

    def path(self, name, points, r, sides=4):
        for a, b in zip(points, points[1:]):
            self.tube(name, a, b, r, sides)

    def box(self, name, u0, u1, v0, v1, y0, y1, skip=()):
        """An upright box. The sides are v0, u1, v1 and u0, as 2 to 5 in skip. 0 is the bottom and 1 the top."""
        ring = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        self.hexa(name, [P(u, v, y0) for u, v in ring] + [P(u, v, y1) for u, v in ring], skip)

    def slope(self, name, u0, u1, v0, v1, y0, y1, thick=.25, skip=()):
        """A slab whose top runs from y0 at u0 to y1 at u1."""
        ring = [(u0, v0, y0), (u1, v0, y1), (u1, v1, y1), (u0, v1, y0)]
        self.hexa(name, [P(u, v, y - thick) for u, v, y in ring] + [P(*q) for q in ring], skip)

    def plate(self, name, shape, v0, v1):
        """Push a shape in (u, y) from v0 to v1."""
        v0, v1 = min(v0, v1), max(v0, v1)
        shape = s.geometry.polygon.orient(s.Polygon(shape))
        ring = np.asarray(shape.exterior.coords)
        t = []
        for (a, b), (c, d) in zip(ring, ring[1:]):
            t += [[P(a, v1, b), P(c, v1, d), P(c, v0, d)], [P(a, v1, b), P(c, v0, d), P(a, v0, b)]]
        for flat in s.get_parts(s.constrained_delaunay_triangles(shape)):
            q = np.asarray(s.geometry.polygon.orient(flat).exterior.coords)[:3]
            t += [[P(a, v1, b) for a, b in q], [P(a, v0, b) for a, b in q[::-1]]]
        t = np.array(t)
        # Turn all of it round if it faces inwards.
        inside = np.einsum("ij,ij->i", t[:, 0], np.cross(t[:, 1], t[:, 2])).sum() < 0
        self.add(name, t[:, ::-1] if inside else t)

    def pane(self, name, *corners):
        """A flat sheet with four corners that shows on both sides."""
        a, b, c, d = corners
        self.add(name, [[a, b, c], [a, c, d], [a, c, b], [a, d, c]])

    def rail(self, points, high=1.1, gap=1.8, rails=(1, .55), name="white"):
        """Posts and rails on a line."""
        up = np.array([0, high, 0])
        for a, b in zip(points, points[1:]):
            for k in rails:
                self.tube(name, a + up * k, b + up * k, .05, 4)
            n = max(1, round(np.linalg.norm(b - a) / gap))
            for k in range(n + 1):
                q = a + (b - a) * k / n
                self.tube(name, q, q + up, .05, 3)

    def put_ride(self, name, tris):
        """Part of the capsule on top of the wheel, from (along the wheel, across it, up)."""
        q = np.asarray(tris, float).reshape(-1, 3, 3)
        self.ride.setdefault(name, []).append(q[..., :1] * U + q[..., 1:2] * V + q[..., 2:] * np.array([0, 1, 0]))

    def save(self, path):
        """As in the kit, but the kit sorts and joins the vertices of a whole part. Here each capsule keeps its own
        vertices, and the capsules stay in their order."""
        blob, views, accessors, prims, mats, count = b"", [], [], [], [], 0

        def view(data, target):
            nonlocal blob
            views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data), "target": target})
            blob += data + b"\0" * (-len(data) % 4)
            return len(views) - 1
        for name, (colour, metal, rough) in self.materials.items():
            parts = self.ride[name] if name.startswith("ride-") else self.tris[name]
            points = np.concatenate(parts).reshape(-1, 3).round(3)
            # Leave out triangles without an area.
            t = points.reshape(-1, 3, 3)
            points = t[np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) > 1e-7].reshape(-1, 3)
            unique, index = np.unique(points, axis=0, return_inverse=True)
            index = index.reshape(-1)
            if name.startswith("ride-"):
                index = np.concatenate([index + n * len(unique) for n in range(CAPSULES)])
                unique = np.concatenate([unique + spot for spot in spots()])
            unique, index = unique.astype("<f4"), index.astype("<u2" if len(unique) < 65536 else "<u4")
            count += len(index) // 3
            accessors.append({"bufferView": view(unique.tobytes(), 34962), "componentType": 5126, "count": len(unique),
                              "type": "VEC3", "min": unique.min(0).tolist(), "max": unique.max(0).tolist()})
            accessors.append({"bufferView": view(index.tobytes(), 34963),
                              "componentType": 5123 if index.itemsize == 2 else 5125, "count": len(index), "type": "SCALAR"})
            rgb = [((colour >> n & 255) / 255) ** 2.2 for n in (16, 8, 0)]
            prims.append({"attributes": {"POSITION": len(accessors) - 2}, "indices": len(accessors) - 1, "material": len(mats)})
            mats.append({"name": name, "pbrMetallicRoughness": {"baseColorFactor": [*rgb, 1], "metallicFactor": metal,
                                                                "roughnessFactor": rough}})
        doc = {"asset": {"version": "2.0", "extras": {"turn": turning()}}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
               "meshes": [{"primitives": prims}], "materials": mats, "accessors": accessors, "bufferViews": views,
               "buffers": [{"byteLength": len(blob)}]}
        text = json.dumps(doc, separators=(",", ":")).encode()
        text += b" " * (-len(text) % 4)
        data = (struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)) + struct.pack("<II", len(text), 0x4E4F534A)
                + text + struct.pack("<II", len(blob), 0x004E4942) + blob)
        path.write_bytes(data)
        print(f"{path.name}: {count} triangles, {len(data) / 1024:.0f} KB, sha256 {hashlib.sha256(data).hexdigest()}")
        check(path)


def spots():
    """The middle of each capsule. Capsule 0 is on top, and the next ones follow the way that the wheel turns."""
    return [W(WAY * 2 * np.pi * n / CAPSULES, RIDE, 0).round(3) for n in range(CAPSULES)]


def turning():
    """What the viewer needs to turn the wheel. With the right thumb along the axis, the fingers show the way."""
    return {"point": P(0, 0, HUB).round(4).tolist(), "axis": (-WAY * V).round(6).tolist(), "seconds": 1800,
            "riders": CAPSULES}


def check(path):
    """Read a file again and prove that its capsules are equal, in order and not joined to each other."""
    raw = path.read_bytes()
    size = int.from_bytes(raw[12:16], "little")
    doc, blob = json.loads(raw[20:20 + size]), raw[28 + size:]
    names = [material["name"] for material in doc["materials"]]
    point, axis = (np.array(doc["asset"]["extras"]["turn"][key]) for key in ("point", "axis"))
    assert names == list(MATERIALS) and len(names) <= 8, names
    for part in doc["meshes"][0]["primitives"]:
        name = names[part["material"]]
        if not name.startswith("ride-"):
            continue

        def read(accessor, kind):
            a = doc["accessors"][accessor]
            return np.frombuffer(blob, kind, a["count"] * (3 if a["type"] == "VEC3" else 1),
                                 doc["bufferViews"][a["bufferView"]]["byteOffset"])
        at = read(part["attributes"]["POSITION"], "<f4").reshape(-1, 3)
        index = read(part["indices"], "<u2" if doc["accessors"][part["indices"]]["componentType"] == 5123 else "<u4")
        # The angle of each capsule round the axis, from capsule 0.
        for n, spot in enumerate(spots()):
            a, b, turn = spots()[0] - point, spot - point, 2 * np.pi * n / CAPSULES
            assert abs(a * np.cos(turn) + np.cross(axis, a) * np.sin(turn) - b).max() < 2e-3, f"capsule {n} is out of place"
        assert len(at) % CAPSULES == 0 and len(index) % (3 * CAPSULES) == 0, name
        each, corners = len(at) // CAPSULES, len(index) // CAPSULES
        for n, spot in enumerate(spots()):
            # All triangles of capsule n lie together, and in the same order as those of capsule 0.
            mine = index[n * corners:(n + 1) * corners]
            assert (mine // each == n).all(), f"{name}: capsule {n} uses vertices of another"
            assert (mine - n * each == index[:corners]).all(), f"{name}: capsule {n} has other triangles"
            assert abs(at[n * each:(n + 1) * each] - spot - (at[:each] - spots()[0])).max() < 1e-3, f"{name}: capsule {n}"
        print(f"  {name}: {CAPSULES} equal capsules in order, {each} vertices and {corners // 3} triangles in each")


# The wheel

def rim(m):
    for k in range(64):
        a, b, half = k * STEP, (k + 1) * STEP, (k + .5) * STEP
        m.tube("turn-white", W(a, INNER, 0), W(b, INNER, 0), .29, 6)
        # The shoe that holds a cable.
        m.hexa("turn-white", [W(a + x / INNER, INNER + r, v) for r, x0 in ((-1, .2), (.35, .32))
                              for x, v in ((-x0, -.24), (x0, -.24), (x0, .24), (-x0, .24))])
        for side in (-1, 1):
            v = side * HALF
            m.tube("turn-white", W(half - STEP, OUTER, v), W(half, OUTER, v), .22, 5)
            # The rail for the tyres, on the outside of the tube.
            ends = [W(t, r, side * q) for t in (half - STEP, half) for r, q in
                    ((OUTER - .22, 4.0), (OUTER + .45, 4.0), (OUTER + .45, 4.35), (OUTER - .22, 4.35))]
            m.hexa("turn-cable", ends, (0, 1))
            for t in (half, half - STEP):
                m.tube("turn-white", W(a, INNER + .2, side * .1), W(t, OUTER - .1, v), .14, 5)
        m.tube("turn-white", W(half, OUTER - .3, -HALF - .3), W(half, OUTER - .3, HALF + .3), .14, 5)
    for n in range(CAPSULES):
        a = 2 * np.pi * n / CAPSULES
        for side in (-1, 1):
            foot = W(a, RIDE - 2.0, side * 1.45)
            for t in (a - STEP / 2, a + STEP / 2):
                m.tube("turn-white", foot, W(t, OUTER - .3, side * 1.45), .1, 4)
                m.tube("turn-white", foot, W(t, OUTER - .1, side * HALF), .1, 4)
        m.tube("turn-white", W(a, RIDE - 2.1, -1.5), W(a, RIDE - 2.1, 1.5), .1, 4)


def spokes(m):
    """64 cables from the shoes to the two ends of the drum in turn, and 16 that pull the wheel round."""
    for k in range(64):
        m.tube("turn-cable", W(k * STEP, INNER - .9, 0), W(k * STEP, 2.1, -4.4 if k % 2 else 5.0), CABLE / 2 * 1.2, 4)
    for k in range(16):
        side, way, a = 1 if k // 2 % 2 else -1, 1 if k % 2 else -1, (4 * k + 2.5) * STEP
        m.tube("turn-cable", W(a, OUTER - .3, side * HALF), W(a + way * np.radians(88), 2.0, 4.9 if side > 0 else -4.3), CABLE / 2 * 1.2, 4)


def hub(m):
    m.tube("turn-white", P(0, -4.2, HUB), P(0, 4.8, HUB), 1.75, 20)
    for v in (-4.6, 4.8):
        m.tube("turn-cable", P(0, v, HUB), P(0, v + .4, HUB), 2.3, 24, caps=True)
    # The spindle inside stands still. It shows at both ends.
    m.tube("white", P(0, -5.4, HUB), P(0, -4.6, HUB), .95, 12, caps=True)
    m.rail([P(1, -4.8, HUB + .8), P(1, -5.9, HUB + .8), P(-1, -5.9, HUB + .8), P(-1, -4.8, HUB + .8)], gap=1.2)
    m.box("grey", -1, 1, -5.9, -4.8, HUB + .7, HUB + .8)
    m.tube("white", P(0, 5.2, HUB), P(0, 9, HUB), 1.2, 16)
    m.tube("white", P(0, 9, HUB), P(0, 19.2, HUB + .1), 1.2, 16, .8, caps=True)
    # The dark steel collar that sits on the legs, and the walkway below the spindle.
    m.plate("grey", [(-2.1, HUB - 1.2), (-1.6, HUB - 2.9), (1.6, HUB - 2.9), (2.1, HUB - 1.2), (1.5, HUB + .9), (-1.5, HUB + .9)], 5.6, 7.4)
    m.tube("grey", P(0, 5.25, HUB), P(0, 5.6, HUB), 2.45, 16, caps=True)
    m.box("grey", -.7, .7, 7.4, 19, HUB - 2.3, HUB - 2.15)
    for u in (-.7, .7):
        m.rail([P(u, 7.4, HUB - 2.15), P(u, 19, HUB - 2.15)], gap=1.45, name="grey")
        for v in (10.5, 14.5, 18.5):
            m.tube("grey", P(u, v, HUB - 1.1), P(u, v, HUB - .3), .08, 4)
    m.box("grey", -.95, .95, 18.1, 18.8, HUB - .5, HUB + .5)


def capsule(m):
    """8 m long and 4 m thick: a grey belly, glass above it, two mounting rings and a step for the door."""
    turns = np.radians([-14, 2, 22, 45, 68, 90, 112, 135, 158, 178, 194, 215, 242, 270, 298, 325, 346])
    runs = np.array([-4, -3.8, -3.3, -2.6, -1.45, 1.45, 2.6, 3.3, 3.8, 4])

    def skin(v, turn, more=0):
        r = 1.93 * max(0, 1 - abs(v / 4) ** 2.5) ** .4 + more
        return [r * np.cos(turn), v, r * np.sin(turn)]
    for i, (a, b) in enumerate(zip(turns, turns[1:])):
        for c, d in zip(runs, runs[1:]):
            q = [skin(c, a), skin(d, a), skin(d, b), skin(c, b)]
            m.put_ride("ride-glass" if i < 10 else "ride-white", [[q[0], q[2], q[1]], [q[0], q[3], q[2]]])
    around = np.linspace(0, 2 * np.pi, 19)
    for v in (-1.45, 1.45):
        # A ring: its outside and its two flanks.
        for a, b in zip(around, around[1:]):
            at = lambda t, r, w: [r * np.cos(t), v + w, r * np.sin(t)]
            for (r, w), (r1, w1) in (((1.9, -.17), (2.07, -.17)), ((2.07, -.17), (2.07, .17)), ((2.07, .17), (1.9, .17))):
                q = [at(a, r, w), at(a, r1, w1), at(b, r1, w1), at(b, r, w)]
                m.put_ride("ride-white", [[q[0], q[2], q[1]], [q[0], q[3], q[2]]])
    # The frame of the glass: a hoop towards each end and a bar along each side.
    for v in (-3.3, 3.3):
        w = .06 * np.sign(v)
        for a, b in zip(turns[:11], turns[1:11]):
            q = [skin(v - w, a, .05), skin(v + w, a, .05), skin(v + w, b, .05), skin(v - w, b, .05)]
            q = q if v > 0 else [q[1], q[0], q[3], q[2]]
            m.put_ride("ride-white", [[q[0], q[2], q[1]], [q[0], q[3], q[2]]])
    for turn in (22, 158):
        a, b = np.radians([turn - 1.7, turn + 1.7])
        for c, d in ((-3.3, -2.6), (-2.6, -1.45), (-1.45, 1.45), (1.45, 2.6), (2.6, 3.3)):
            q = [skin(c, a, .04), skin(d, a, .04), skin(d, b, .04), skin(c, b, .04)]
            m.put_ride("ride-white", [[q[0], q[2], q[1]], [q[0], q[3], q[2]]])
    # The floor, for the day when the glass is clear, and the step outside the door on the side of the land.
    r = [(np.cos(t) * 1.55, np.sin(t) * 3.3) for t in np.arange(8) * np.pi / 4]
    m.put_ride("ride-white", [[[*r[0], -.85], [*r[k], -.85], [*r[k + 1], -.85]] for k in range(1, 7)])
    e = Model({"x": 0})
    e.hexa("x", [[u, v, y] for y in (-.75, -.6) for u, v in ((-1.1, 3.3), (1.1, 3.3), (1.0, 4.45), (-1.0, 4.45))])
    m.put_ride("ride-white", e.tris["x"][0])


# What stands still

# Middle line of a leg, on the north side. The survey and the photo from Westminster Bridge agree on it within 1 m.
LEG = np.array([[1.25, 6.0, HUB - 3.2], [12.5, 37.4, .6]])


def leg_at(y, side):
    t = (LEG[0, 2] - y) / (LEG[0, 2] - LEG[1, 2])
    u, v, _ = LEG[0] + t * (LEG[1] - LEG[0])
    return P(side * u, v, y)


def boot(m, side, lower=-2):
    """The flat white casing round the foot of a leg."""
    way = np.array([side * (LEG[1, 0] - LEG[0, 0]), LEG[1, 1] - LEG[0, 1]])
    way /= np.linalg.norm(way)
    along, across = way[0] * U + way[1] * V, -way[1] * U + way[0] * V

    def ring(y, a, b):
        return [leg_at(y, side) + p * a * along + q * b * across for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    top, foot = ring(10, 1.05, 1.0), ring(.3, 1.9, .9)
    m.hexa("white", foot + top, (0, 1))
    m.hexa("white", [q - [0, .3 - lower, 0] for q in foot] + foot, (0, 1))


def legs(m):
    for side in (-1, 1):
        shape = [(HUB - 2.2, .9), (HUB - 9, 1.1), (HUB - 20, 1.4), (HUB - 32, 1.6), (HUB - 42, 1.55), (HUB - 52, 1.25), (9.8, 1.05)]
        for (y0, r0), (y1, r1) in zip(shape, shape[1:]):
            m.tube("white", leg_at(y0, side), leg_at(y1, side), r0, 16, r1)
        boot(m, side)
        # The cage that people work from, and the fins for the cables to the end of the spindle.
        c = leg_at(15.3, side)
        ring = [c + 1.9 * (np.cos(t) * U + np.sin(t) * V) for t in np.arange(9) * np.pi / 4]
        for a, b in zip(ring, ring[1:]):
            m.add("grey", [[a, c, b], [a - [0, .15, 0], b - [0, .15, 0], c - [0, .15, 0]]])
            m.pane("grey", a - [0, .15, 0], b - [0, .15, 0], b + [0, .5, 0], a + [0, .5, 0])
            m.tube("grey", a + [0, 1.1, 0], b + [0, 1.1, 0], .06, 4)
        for y, pull in ((22, .25), (19, -.25)):
            fin = leg_at(y, side) + 1.6 * V
            m.tube("white", leg_at(y - 1, side) + .7 * V, fin + [0, .4, 0], .35, 4, .2, caps=True)
            m.tube("grey", fin + [0, .3, 0], P(side * .6 + pull * .5, 18.4, HUB - .3), CABLE / 2, 4)


# The glass case over the anchor in Jubilee Gardens, from OSM way/335716202.
CASE = (-1.8, 2.4, 73.6, 78.5, .4, 2.75)


def stays():
    """The six stays from the anchor. The two outer ones go to the end of the spindle, the others to the collar."""
    for u, high in ((-1.5, P(-.7, 18.5, HUB + .2)), (1.5, P(.7, 18.5, HUB + .2)), (-.95, P(-1.3, 7.4, HUB - .8)),
                    (.95, P(1.3, 7.4, HUB - .8)), (-.38, P(-.5, 7.4, HUB - .8)), (.38, P(.5, 7.4, HUB - .8))):
        yield P(.3 + u, 76.9, .8), high


def anchor(m):
    for low, high in stays():
        way = high - low
        end = low + way * 7.5 / way[1]
        m.tube("white", low, end, .25, 10, caps=True)
        # Each stay is a pair of cables.
        for d in (-.16, .16):
            m.tube("grey", end + d * U, high + d * U, CABLE / 2, 4)
    u0, u1, v0, v1, y0, y1 = CASE
    m.box("grey", u0, u1, v0, v1, -2, .75)
    m.box("clear", u0, u1, v0, v1, .75, y1, (0,))
    corners = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for (a, b), (c, d) in zip(corners, corners[1:] + corners[:1]):
        m.tube("grey", P(a, b, .75), P(a, b, y1), .06, 4)
        m.tube("grey", P(a, b, y1), P(c, d, y1), .07, 4)
    m.box("grey", -.2, .8, 77.5, 78, .75, 1.5)


# The stations north and south of the lowest point hold the rim between tyres. Heights of the deck are from the survey.
DECK = [(16.5, 7.0), (20.5, 8.5), (24.5, 10.4), (28.5, 12.2), (32.3, 13.4)]
BELLY = [(32.3, 12.9), (28.5, 10.5), (23.5, 7.7), (20, 6.2), (17.2, 6.5)]
COLUMNS = (21.7, 28.0)
RIVER, LAND = -1, 1


def rail_at(u):
    """How high the underside of the rail is at u."""
    return HUB - np.sqrt((OUTER + .45) ** 2 - u ** 2)


def station(m, end, side):
    """One of the four platforms with a drive. end is 1 for the north."""
    at = lambda u, v, y: P(end * u, side * v, y)
    m.plate("white", [(end * u, y - .05) for u, y in DECK] + [(end * u, y) for u, y in BELLY], side * 5.2, side * 7.6)
    m.plate("white", [(end * u, y) for u, y in DECK] + [(end * u, y - .3) for u, y in DECK[::-1]], side * 4.9, side * 9.4)
    # Ribs that carry the walkway outside.
    for u in (19, 23, 27, 31):
        y = np.interp(u, *zip(*DECK)) - .3
        m.tube("white", at(u, 7.5, y - .8), at(u, 9.2, y), .1, 4)
    edge = [at(u, 9.35, y) for u, y in DECK]
    m.rail([at(16.5, 5, DECK[0][1]), *edge, at(32.3, 5, DECK[-1][1])], gap=1.35, rails=(1, .15))
    # The drive: a beam on two legs with three round lids, and a truck at each end that grips the rail between tyres.
    along = lambda u, v, drop: at(u, v, rail_at(u) - drop)
    m.beam("orange", along(21.8, 6.2, 1), along(27.4, 6.2, 1), 1.1, .9, V)
    for u in (23.3, 24.7, 26.1):
        m.tube("orange", along(u, 6.6, 1.05), along(u, 6.75, 1.05), .4, 8, caps=True)
    for u in (22.6, 26.6):
        low = np.interp(u, *zip(*DECK))
        m.beam("orange", at(u - .3, 6.2, low), along(u, 6.2, 1.3), .9, .8, V)
    # The cabinet with the switches.
    m.beam("orange", at(28.9, 8, 13.0), at(30.5, 8, 13.6), 1.5, .7, V)
    for u in (20, 29.4):
        m.beam("orange", along(u - 1.1, 5.7, .75), along(u + 1.1, 5.7, .75), .8, 1.1, V)
        # The arm from the beam to the truck.
        m.beam("orange", along(u, 6.0, .9), along(21.8 if u < 24 else 27.4, 6.2, 1), .5, .5, V)
        for d in (-1.8, 1.8):
            a = np.arcsin(u / OUTER) + d / OUTER
            for r in (OUTER + .45 + .47, OUTER - .3 - .47):
                c = lambda q: P(end * r * np.sin(a), side * q, HUB - r * np.cos(a))
                m.tube("grey", c(4.4), c(4.85), .47, 8, caps=True)
                m.tube("orange", c(4.85), c(5.5), .2, 5)
            # The fork that holds both tyres.
            e, f = (P(end * r * np.sin(a), side * 5.4, HUB - r * np.cos(a)) for r in (OUTER - .77, OUTER + .92))
            m.beam("orange", e, f, .3, .25, V)
            m.beam("orange", (e + f) / 2, along(u, 5.6, .75), .35, .3, V)
    if side == RIVER:
        # The small crane for repairs.
        p = [at(31.4, 7.4, 12.9), at(31.4, 7.4, 16), at(29.4, 7.2, 17.8), at(26.4, 7, 14.9)]
        for a, b, w in zip(p, p[1:], (.4, .32, .25)):
            m.beam("white", a, b, w, w, V)
    # The spiral stairs at the high end.
    u, v, low, high = 33.6, 7.6, 8.5, DECK[-1][1]
    m.tube("white", at(u, v, low - .8), at(u, v, high + 1.2), .17, 6, caps=True)
    n = 18
    step = lambda k: at(u + 1.15 * np.cos(np.pi + k * .7), v + 1.15 * np.sin(np.pi + k * .7), low + (high - low) * k / n)
    for k in range(n):
        a, b, c = step(k), step(k + 1), at(u, v, low + (high - low) * (k + 1) / n)
        a = np.array([a[0], b[1], a[2]])
        m.add("grey", [[a, b, c], [a, c, b]])
        m.tube("white", step(k) + [0, 1, 0], step(k + 1) + [0, 1, 0], .05, 3)
        m.pane("white", step(k) - [0, .2, 0], step(k + 1) - [0, .2, 0], step(k + 1), step(k))
        if k % 3 == 0:
            m.tube("white", step(k), step(k) + [0, 1, 0], .05, 3)
    m.slope("grey", end * 27.5, end * 33.0, side * 6.9, side * 8.3, low + .1, low + .1, .15)
    m.rail([at(28.5, 8.25, low), at(33, 8.25, low)], gap=1.5)


def columns(m):
    for end in (-1, 1):
        for side in (-1, 1):
            for u, top in zip(COLUMNS, (7.5, 10.7)):
                ring = lambda a, b: [(end * u + p * a, side * 5.6 + q * b) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                m.hexa("white", [P(*q, -3) for q in ring(.5, .55)] + [P(*q, top) for q in ring(.62, .72)], (0, 1))
                # Its concrete foot in the river.
                m.box("grey", end * u - 1.1, end * u + 1.1, side * 5.6 - 1.1, side * 5.6 + 1.1, BED, -1.4)


def below(m):
    """The frames and rooms between the columns, under the capsules."""
    for end in (-1, 1):
        a, b = sorted((end * 20.4, end * 29.0))
        m.box("grey", a, b, -6.8, 6.8, .5, .85)
        m.box("grey", a + 1, b - 1, -4.2, 4.2, .85, 3.9, (0, 1))
        # The block of concrete on slanting piles below them.
        m.box("grey", a + 1.5, b - 1.5, -3, 3, -2.3, .5)
        for u in (a + 2.5, b - 2.5):
            for side in (-1, 1):
                m.tube("grey", P(u, side * 2, -2), P(u, side * 5, BED), .4, 6)
        m.box("grey", a, b, -6.4, 6.4, 3.9, 4.1)
        for side in (-1, 1):
            m.rail([P(a, side * 6.3, 4.1), P(b, side * 6.3, 4.1)], 1.0, 1.7)
            m.rail([P(a, side * 6.7, .85), P(b, side * 6.7, .85)], 1.0, 1.7)
        # The big tube across, with its two braces.
        u = end * COLUMNS[1]
        m.tube("white", P(u, -5.4, 6.2), P(u, 5.4, 6.2), .33, 10)
        for side in (-1, 1):
            m.tube("white", P(u + end * .5, side * .4, 6.1), P(u + end * .5, side * 4.9, .9), .22, 8)


# The way to the capsules. From the walk through the glass house, up to the deck where people wait, back on a ramp to
# the capsules, and down again. The places are from OSM way/153273222 and its parts. The edge of the walk is at v = 14.
# OSM has the edge at the capsules at 4.2, but the step of a capsule reaches to 4.45.
# Each part: u0, u1, v0, v1, height at u0, height at u1.
FLOORS = [
    (-25.1, -20.6, 13.2, 15.1, .34, .34), (-31.3, -20.6, 7.1, 13.3, .34, .34), (-20.6, -10, 10.1, 14, .34, 1.0),
    (-10, 20.6, 10.1, 14, 1.0, 1.0), (20.6, 24.8, 7, 14, 1.0, 1.0), (5.5, 20.6, 7, 9.9, 3.0, 1.0),
    (-5.5, 5.5, 4.9, 9.9, 3.0, 3.0), (-20.6, -5.5, 7, 9.9, .34, 3.0),
    (5.5, 14.5, 4.9, 6.9, 3.0, 4.3), (-14.5, -5.5, 4.9, 6.9, 4.3, 3.0)]
# Glass roofs on white beams: u0, u1, v0, v1, height. The survey has 5.2 m above the walk. The middle is higher here, or
# people would hit their heads at the top of the ramps.
ROOFS = [(-20.2, -12, 7, 13.3, 5.15), (12, 29.4, 7, 13.3, 5.15), (-12, 12, 7, 13.3, 5.9), (-6.5, 6.5, 5.1, 7, 5.9)]
# Edges with a railing: u0, v0, y0, u1, v1, y1.
EDGES = [(-20.6, 10, .3, -5.5, 10, 3.0), (-5.5, 10, 3.0, 5.5, 10, 3.0), (5.5, 10, 3.0, 20.6, 10, 1.0),
         (24.7, 7.1, 1, 24.7, 13.9, 1), (20.6, 7, 1, 24.7, 7.1, 1), (14.5, 6.95, 1.8, 20.6, 6.95, 1),
         (-20.6, 6.95, .3, -14.5, 6.95, 1.4), (14.4, 5, 4.3, 14.4, 6.9, 4.3), (-14.4, 5, 4.3, -14.4, 6.9, 4.3),
         (5.5, 6.95, 3.0, 14.4, 6.95, 4.3), (-5.5, 6.95, 3.0, -14.4, 6.95, 4.3), (-20.6, 13.95, .3, -10, 13.95, 1),
         (-10, 13.95, 1, 24.7, 13.95, 1), (6, 4.95, 3.07, 14.4, 4.95, 4.3), (-6, 4.95, 3.07, -14.4, 4.95, 4.3)]
# The glass house at the entrance, open to the walk and to the ramps: its walls and its roof.
HOUSE = (((-31.3, 7.1), (-20.6, 7.1)), ((-31.3, 13.3), (-31.3, 7.1)), ((-25.1, 13.3), (-31.3, 13.3)))
HOUSE_ROOF = -31.5, -20.4, 6.9, 13.5, 4.7, 5
# The house of wood at the north end.
HUT = 25, 29, 7.2, 13


def platform(m):
    for u0, u1, v0, v1, y0, y1 in FLOORS:
        m.slope("grey", u0, u1, v0, v1, y0, y1, .2)
        # White beams along both sides.
        for v in (v0 + .08, v1 - .08):
            m.slope("white", u0, u1, v - .1, v + .1, y0 - .06, y1 - .06, .6, (0, 1))
    for a, b, c, d, e, f in EDGES:
        m.rail([P(a, b, c), P(d, e, f)], gap=2)
    for u in range(-28, 26, 6):
        for v in (7.7, 12.6):
            m.tube("white", P(u, v, BED), P(u, v, .1), .3, 6)
        m.tube("grey", P(u, 7.7, -4), P(u + 3, 12.6, .1), .15, 4)
    for u in (-12, -4, 4, 12):
        m.tube("white", P(u, 5.6, BED), P(u, 5.6, 2.9), .35, 6)
        m.tube("grey", P(u, 5.6, -3), P(u, 7.7, .4), .18, 4)
    for u0, u1, v0, v1, y in ROOFS:
        m.pane("clear", P(u0, v0, y), P(u1, v0, y), P(u1, v1, y), P(u0, v1, y))
        for u in np.arange(u0, u1 + .1, (u1 - u0) / round((u1 - u0) / 3.2)):
            m.beam("white", P(u, v0, y - .16), P(u, v1, y - .16), .12, .24, [0, 1, 0])
        for v in (v0 + .1, v1 - .1):
            m.beam("white", P(u0, v, y - .3), P(u1, v, y - .3), .16, .3, [0, 1, 0])
    for u in (-19, -11, -3, 5, 13, 21, 24.6):
        floor, top = np.interp(u, [-20.6, -10], [.3, 1]), 5.6 if abs(u) < 12 else 4.9
        m.tube("white", P(u, 13.2, floor), P(u, 13.2, top), .11, 6)
        m.tube("white", P(u, 10, floor), P(u, 10, top), .11, 6)
    for u in (-6.2, 0, 6.2):
        m.tube("white", P(u, 6.95, 3), P(u, 6.95, 5.6), .11, 6)
    for a, b in HOUSE:
        m.pane("clear", P(*a, .2), P(*b, .2), P(*b, 4.7), P(*a, 4.7))
        n = round(np.hypot(b[0] - a[0], b[1] - a[1]) / 1.6)
        for k in range(n + 1):
            u, v = np.array(a) + (np.array(b) - a) * k / n
            m.tube("white", P(u, v, .2), P(u, v, 4.7), .07, 4)
    m.box("white", *HOUSE_ROOF)
    m.box("white", *HUT, 0, 4.1)
    m.box("grey", 24.8, 29.4, 7, 13.9, -.3, 0)


# The two bridges to the pier, OSM way/204068877. The map draws their decks and railings, and this adds the white frames
# beside them. Each: u of both frames at the walk and at the pier, and how the deck of the map falls from its height at
# the walk to -0.85, between two places in v.
BRIDGES = (((-35.65, -35.35), (-31.7, -31.1), .3, (13, 4)), ((31.85, 31.85), (35.85, 36.25), .12, (13.9, 5.6)))


def bridge(v, u, land, fall):
    """A point of the deck beside a frame."""
    return P(np.interp(v, [-46, 14], u[::-1]), v, np.interp(v, fall[::-1], [-.85, land]) - .05)


def bridges(m):
    up = np.array([0, 2.9, 0])
    for left, right, land, fall in BRIDGES:
        vs = np.linspace(11, -45, 15)
        for u in (left, right):
            at = lambda v: bridge(v, u, land, fall)
            for a, b in zip(vs, vs[1:]):
                c = (a + b) / 2
                m.tube("white", at(a), at(c) + up, .09, 4)
                m.tube("white", at(c) + up, at(b), .09, 4)
            for h, inside in ((0 * up, 0), (up, 1.6)):
                m.path("white", [at(v) + h for v in (vs[0] - inside, fall[1], vs[-1] + inside)], .13, 5)
        for a, b in zip(vs, vs[1:]):
            m.tube("white", *(bridge((a + b) / 2, u, land, fall) + up for u in (left, right)), .09, 4)


def full():
    m = Eye()
    rim(m), spokes(m), hub(m), capsule(m)
    legs(m), anchor(m), columns(m), below(m)
    for end in (-1, 1):
        for side in (-1, 1):
            station(m, end, side)
    platform(m), bridges(m)
    return m


# The simple file. It shows from more than about 1 km, and it is what people and planes bump into.

def simple():
    m = Eye(FAR)
    t = 2 * np.pi / 32
    for k in range(32):
        a, half = k * t, (k + .5) * t
        m.tube("turn-white", W(half - t, INNER, 0), W(half, INNER, 0), .36, 3)
        for side in (-1, 1):
            # An outer tube has the colour of the rail on its outside.
            ends = [[W(q, r, side * v) for r, v in ((OUTER - .3, 4.3), (OUTER + .5, 4.3), (OUTER, 3.6))] for q in (half - t, half)]
            for i, name in enumerate(("turn-cable", "turn-white", "turn-white")):
                e, f, g, h = ends[0][i], ends[0][(i + 1) % 3], ends[1][(i + 1) % 3], ends[1][i]
                m.add(name, [[e, g, f], [e, h, g]] if side > 0 else [[e, f, g], [e, g, h]])
            low, high, w = W(half - (t if k % 2 else 0), INNER, 0), W(half - (0 if k % 2 else t), OUTER, side * HALF), .42 / INNER
            low1, high1 = W(half - (t if k % 2 else 0) + w, INNER, 0), W(half - (0 if k % 2 else t) + w, OUTER, side * HALF)
            m.pane("turn-white", low, low1, high1, high)
        # A hint of the cables: one sheet for two of them, thinner towards the hub.
        w, v = .2 / INNER, -4.4 if k % 2 else 5.0
        a, b, c = W(a - w, INNER, 0), W(a + w, INNER, 0), W(a, 1.5, v)
        m.add("turn-cable", [[a, b, c], [a, c, b]])
    m.tube("turn-white", P(0, -4.6, HUB), P(0, 5.2, HUB), 1.95, 8)
    m.tube("turn-white", P(0, -4.7, HUB), P(0, -4.6, HUB), 0, 8, 1.95)
    m.tube("white", P(0, 5.2, HUB), P(0, 19.2, HUB), 1.15, 6, .85)
    m.box("grey", -.8, .8, 5.3, 19, HUB - 2.4, HUB - 1.6, (0, 3, 5))
    # A capsule: glass over a belly.
    long = 2.7
    for name, ring in (("ride-glass", [(2.05, -.4), (1.2, 1.85), (-1.2, 1.85), (-2.05, -.4)]), ("ride-white", [(-2.05, -.4), (0, -2.2), (2.05, -.4)])):
        for (a, b), (c, d) in zip(ring, ring[1:]):
            m.put_ride(name, [[[a, -long, b], [c, long, d], [a, long, b]], [[a, -long, b], [c, -long, d], [c, long, d]],
                              [[a, long, b], [c, long, d], [0, 4.1, -.2]], [[c, -long, d], [a, -long, b], [0, -4.1, -.2]]])
    for side in (-1, 1):
        m.tube("white", leg_at(HUB - 2.2, side), leg_at(37, side), .95, 6, 1.65)
        m.tube("white", leg_at(37, side), leg_at(9.8, side), 1.65, 6, 1.1)
        boot(m, side)
        low, high = leg_at(20, side) + 1.6 * V, P(side * .6, 18.4, HUB - .3)
        m.pane("grey", low - .1 * U, low + .1 * U, high + .1 * U, high - .1 * U)
    for low, high in stays():
        w = .13 * U
        m.pane("grey", low - w, low + w, high + w, high - w)
    u0, u1, v0, v1, y0, y1 = CASE
    m.box("clear", u0, u1, v0, v1, -2, y1, (0,))
    for end in (-1, 1):
        for side in (-1, 1):
            at = lambda u, v, y: P(end * u, side * v, y)
            m.hexa("white", [at(17, 5, 6.3), at(32.3, 5, 12.3), at(32.3, 9.4, 12.3), at(17, 9.4, 6.3),
                             at(17, 5, 7.2), at(32.3, 5, 13.5), at(32.3, 9.4, 13.5), at(17, 9.4, 7.2)])
            m.hexa("orange", [at(18.2, 5, 8), at(31, 5, 13), at(31, 6.9, 13), at(18.2, 6.9, 8),
                              at(18.2, 5, 9.6), at(31, 5, 15), at(31, 6.9, 15), at(18.2, 6.9, 9.6)], (0,))
            for u, top in zip(COLUMNS, (7.5, 10.7)):
                m.box("white", end * u - .6, end * u + .6, side * 5.6 - .7, side * 5.6 + .7, BED, top, (0, 1))
        a, b = sorted((end * 20.4, end * 29.0))
        m.box("grey", a, b, -6.6, 6.6, .5, 4.1, (0,))
    for u0, u1, v0, v1, y0, y1 in FLOORS:
        m.slope("grey", u0, u1, v0, v1, y0, y1, .4, (0, 3, 5))
    for a, b, c, d, e, f in EDGES:
        q = P(a, b, c), P(d, e, f), P(d, e, f + 1.1), P(a, b, c + 1.1)
        m.add("white", [q[:3], [q[0], q[2], q[3]]])
    for u0, u1, v0, v1, y in ROOFS[:3]:
        m.add("clear", [[P(u0, v0, y), P(u0, v1, y), P(u1, v0, y)], [P(u1, v0, y), P(u0, v1, y), P(u1, v1, y)]])
    for a, b in HOUSE:
        q = P(*a, .2), P(*b, .2), P(*b, 4.7), P(*a, 4.7)
        m.add("clear", [q[:3], [q[0], q[2], q[3]]])
    m.box("white", *HOUSE_ROOF, (0, 3))
    m.box("white", *HUT, -.3, 4.1, (0,))
    for left, right, land, fall in BRIDGES:
        u = right if left[0] < 0 else left
        q = [bridge(v, u, land, (13, 4)) + [0, h, 0] for v, h in ((11, 2.2), (-45, 2.2), (-45, 2.9), (11, 2.9))]
        m.pane("white", *q)
    return m


full().save(HERE / "london-eye.glb")
simple().save(HERE / "london-eye-far.glb")
