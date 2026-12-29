"""Helpers that build a GLB from boxes, prisms and beams. Coordinates are in metres:
x east, y up, z south, from the model origin. See MODELS.md for the format."""

import hashlib
import json
import struct

import numpy as np
import shapely as s


class Model:
    """materials maps a name to (colour, metalness, roughness). "stone:dark" is a second material called stone."""
    def __init__(self, materials):
        self.materials, self.tris = materials, {name: [] for name in materials}

    def add(self, name, tris):
        self.tris[name].append(np.asarray(tris, float).reshape(-1, 3, 3))

    def hexa(self, name, corners, skip=()):
        """corners: 4 bottom then 4 top, anticlockwise from outside above. Faces: bottom, top, 4 sides."""
        c = np.asarray(corners, float)
        faces = [(3, 2, 1, 0), (4, 5, 6, 7)] + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)]
        t = [[c[f[i]] for i in tri] for k, f in enumerate(faces) if k not in skip for tri in ((0, 1, 2), (0, 2, 3))]
        t = np.array(t)
        # Flip everything if the corner order was clockwise.
        centre, volume = c.mean(0), 0
        for a, b, d in t:
            volume += np.dot(a - centre, np.cross(b - centre, d - centre))
        self.add(name, t if volume > 0 else t[:, ::-1])

    def prism(self, name, xy, y0, y1, top=None):
        """Extrude an (east, north) ring. The roof can use another material."""
        ring = np.asarray(s.geometry.polygon.orient(s.Polygon(xy)).exterior.coords)[:-1]
        p = lambda q, y: (q[0], y, -q[1])
        walls = []
        for a, b in zip(ring, np.roll(ring, -1, axis=0)):
            walls += [[p(a, y0), p(b, y0), p(b, y1)], [p(a, y0), p(b, y1), p(a, y1)]]
        self.add(name, walls)
        flat = s.get_parts(s.constrained_delaunay_triangles(s.Polygon(ring)))
        roof = []
        for t in flat:
            c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
            roof.append([p(q, y1) for q in c])
        self.add(top or name, roof)

    def beam(self, name, a, b, width, depth, out):
        """A bar from a to b, width across the face and depth along out."""
        a, b, out = (np.asarray(v, float) for v in (a, b, out))
        side = np.cross(b - a, out); side *= width / 2 / np.linalg.norm(side)
        d = out * depth / 2
        self.hexa(name, [a - side - d, a + side - d, a + side + d, a - side + d,
                         b - side - d, b + side - d, b + side + d, b - side + d])

    def save(self, path, *, asset_extras=None):
        blob, views, accessors, prims, mats = b"", [], [], [], []
        def view(data, target):
            nonlocal blob
            views.append({"buffer": 0, "byteOffset": len(blob), "byteLength": len(data), "target": target})
            blob += data + b"\0" * (-len(data) % 4)
            return len(views) - 1
        count = 0
        for name, parts in self.tris.items():
            if not parts:
                continue
            v = np.concatenate(parts).reshape(-1, 3).astype("<f4").round(3)
            count += len(v) // 3
            unique, index = np.unique(v, axis=0, return_inverse=True)
            index = index.reshape(-1).astype("<u2" if len(unique) < 65536 else "<u4")
            accessors.append({"bufferView": view(unique.tobytes(), 34962), "componentType": 5126, "count": len(unique),
                              "type": "VEC3", "min": unique.min(0).tolist(), "max": unique.max(0).tolist()})
            accessors.append({"bufferView": view(index.tobytes(), 34963),
                              "componentType": 5123 if index.itemsize == 2 else 5125, "count": len(index), "type": "SCALAR"})
            colour, metal, rough = self.materials[name]
            rgb = [((colour >> n & 255) / 255) ** 2.2 for n in (16, 8, 0)]
            mats.append({"name": name.split(":")[0], "pbrMetallicRoughness": {"baseColorFactor": [*rgb, 1], "metallicFactor": metal, "roughnessFactor": rough}})
            prims.append({"attributes": {"POSITION": len(accessors) - 2}, "indices": len(accessors) - 1, "material": len(mats) - 1})
        doc = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
               "meshes": [{"primitives": prims}], "materials": mats, "accessors": accessors, "bufferViews": views,
               "buffers": [{"byteLength": len(blob)}]}
        if asset_extras is not None:
            doc["asset"]["extras"] = asset_extras
        text = json.dumps(doc, separators=(",", ":")).encode(); text += b" " * (-len(text) % 4)
        data = struct.pack("<III", 0x46546C67, 2, 28 + len(text) + len(blob)) + struct.pack("<II", len(text), 0x4E4F534A) + text + struct.pack("<II", len(blob), 0x004E4942) + blob
        open(path, "wb").write(data)
        print(f"{path}: {count} triangles, {len(data) / 1024:.0f} KB, sha256 {hashlib.sha256(data).hexdigest()}")


class Wall:
    """A facade frame from a to b (east, north), outside on the left or right: s along, h up, d out."""
    def __init__(self, model, a, b, inside):
        self.m, self.a, self.b = model, np.asarray(a, float), np.asarray(b, float)
        self.length = np.linalg.norm(self.b - self.a)
        self.along = (self.b - self.a) / self.length
        self.out = np.array([-self.along[1], self.along[0]])
        if np.dot(np.asarray(inside) - self.a, self.out) > 0:
            self.out = -self.out
        self.normal = np.array([self.out[0], 0, -self.out[1]])

    def at(self, s_, h, d):
        e = self.a + self.along * s_ + self.out * d
        return np.array([e[0], h, -e[1]])

    def box(self, name, s0, s1, h0, h1, d0, d1, skip=()):
        self.m.hexa(name, [self.at(s0, h0, d1), self.at(s1, h0, d1), self.at(s1, h0, d0), self.at(s0, h0, d0),
                           self.at(s0, h1, d1), self.at(s1, h1, d1), self.at(s1, h1, d0), self.at(s0, h1, d0)], skip)

    def beam(self, name, p, q, width, depth, d):
        self.m.beam(name, self.at(*p, d), self.at(*q, d), width, depth, self.normal)

    def gable(self, name, s0, s1, h0, rise, d0, d1, arc=False):
        """A triangular or segmental pediment: a front face and its sloping top."""
        n = 8 if arc else 2
        f = np.linspace(0, 1, n + 1)
        ys = h0 + rise * ((1 - (2 * f - 1) ** 2) if arc else 1 - abs(2 * f - 1))
        t = []
        for i in range(n):
            a, b = s0 + (s1 - s0) * f[i], s0 + (s1 - s0) * f[i + 1]
            A, B, C, D = self.at(a, h0, d1), self.at(b, h0, d1), self.at(b, ys[i + 1], d1), self.at(a, ys[i], d1)
            E, F = self.at(b, ys[i + 1], d0), self.at(a, ys[i], d0)
            t += [[A, B, C], [A, C, D], [D, C, E], [D, E, F]]
        want = self.normal + [0, 1, 0]          # faces point out or up
        self.m.add(name, [f if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), want) >= 0 else f[::-1] for f in t])


def inset(a, b, inside, depth):
    """Move a wall line in from the outline, so that raised parts end near it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = np.array([a[1] - b[1], b[0] - a[0]]) / np.linalg.norm(b - a)
    n = n if np.dot(np.asarray(inside) - a, n) > 0 else -n
    return a + n * depth, b + n * depth


class Front(Wall):
    """A facade drawn from a straightened photo. s and h are in photo units, and unit turns them into metres.
    d is always in metres, out from the wall."""
    def __init__(self, model, a, b, inside, unit=1):
        super().__init__(model, a, b, inside)
        self.unit = unit
        self.width = self.length / unit
        across = super().at(1, 0, 0) - super().at(0, 0, 0)
        self.flip = np.dot(np.cross(across, [0, 1, 0]), self.normal) < 0

    def at(self, s_, h, d):
        return super().at(s_ * self.unit, h * self.unit, d)

    def map(self, sh, d):
        """Many (s, h) points at one depth, as an array of positions."""
        sh = np.asarray(sh, float) * self.unit
        e = self.a + sh[..., :1] * self.along + self.out * d
        return np.stack([e[..., 0], sh[..., 1], -e[..., 1]], axis=-1)

    def relief(self, name, shape, d0, d1, sides="all", face=True):
        """Push a flat shape out from d0 to d1. sides picks which edges get a depth: all, holes or none."""
        for p in s.get_parts(shape):
            if p.geom_type != "Polygon" or p.area < 1e-5:
                continue
            p = s.geometry.polygon.orient(p)
            if face:
                t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3]
                     for q in s.get_parts(s.constrained_delaunay_triangles(p))]
                v = self.map(np.array(t), d1)
                self.m.add(name, v[:, ::-1] if self.flip else v)
            rings = {"all": [p.exterior, *p.interiors], "holes": p.interiors, "none": []}[sides]
            for ring in rings:
                c = np.asarray(ring.coords)
                a, b, e, f = self.map(c[:-1], d0), self.map(c[1:], d0), self.map(c[1:], d1), self.map(c[:-1], d1)
                v = np.concatenate([np.stack([a, b, e], 1), np.stack([a, e, f], 1)])
                self.m.add(name, v[:, ::-1] if self.flip else v)

    def sweep(self, name, profile, s0, s1, ends=True):
        """Run a moulding along the wall. profile lists (d, h) from the bottom, going out and up."""
        p = np.asarray(profile, float)
        left, right = (np.array([self.at(q, h, d) for d, h in p]) for q in (s0, s1))
        a, b, c, e = left[:-1], right[:-1], right[1:], left[1:]
        v = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, e], 1)])
        self.m.add(name, v[:, ::-1] if self.flip else v)
        if ends:
            flat = s.Polygon([*p, (p[:, 0].min(), p[-1, 1]), (p[:, 0].min(), p[0, 1])]).buffer(0)
            for q, turn in ((s0, True), (s1, False)):
                t = [[self.at(q, h, d) for d, h in list(s.geometry.polygon.orient(x).exterior.coords)[:3]]
                     for x in s.get_parts(s.constrained_delaunay_triangles(flat))]
                if t:
                    v = np.array(t)
                    self.m.add(name, v if turn == self.flip else v[:, ::-1])

    def lathe(self, name, s_, d, rings, sides=10, flutes=False, half=False):
        """Turn a profile of (radius, h) about an upright axis. Radii are in metres."""
        n = sides * (2 if flutes else 1)
        turn = np.linspace(0, np.pi, n + 1) if half else np.arange(n + 1) * 2 * np.pi / n
        rows = []
        for r, h in rings:
            k = np.where(np.arange(n + 1) % 2, .9, 1) if flutes else 1
            c = self.at(s_, h, d)
            along = np.array([self.along[0], 0, -self.along[1]])
            rows.append(c + (r * k * np.cos(turn))[:, None] * along + (r * k * np.sin(turn))[:, None] * self.normal)
        for low, high in zip(rows, rows[1:]):
            v = np.concatenate([np.stack([low[1:], low[:-1], high[:-1]], 1), np.stack([low[1:], high[:-1], high[1:]], 1)])
            self.m.add(name, v[:, ::-1] if self.flip else v)

    # Parts made from the three above. Sizes across and up are in photo units.
    def opening(self, c, half, h0, h1, arch=False, steps=10):
        """The outline of a window or door, with a round head if arch is set. h1 is the top."""
        if not arch:
            return s.box(c - half, h0, c + half, h1)
        t = np.linspace(0, np.pi, steps + 1)
        rise = min(half, h1 - h0)
        return s.Polygon([(c - half, h0), (c + half, h0), *zip(c + half * np.cos(t), h1 - rise + rise * np.sin(t))])

    def reveal(self, name, shape, d0, d1=0):
        """The sides of an opening, facing into it."""
        frame = shape.buffer(1, join_style="mitre").difference(shape)
        self.relief(name, frame, d0, d1, "holes", False)

    def window(self, shape, d, cols=2, rows=4, bar=.03, frame=.07, glass="glass", wood="sash", split=None):
        """Glass with a frame and glazing bars, at depth d. split is the height of a thicker meeting rail."""
        x0, y0, x1, y1 = shape.bounds
        u = self.unit
        self.relief(glass, shape, d, d, "none")
        self.relief(wood, shape.difference(shape.buffer(-frame / u, join_style="mitre")), d, d + .05, "holes")
        bars = [s.box(x0 + (x1 - x0) * k / cols - bar / 2 / u, y0, x0 + (x1 - x0) * k / cols + bar / 2 / u, y1) for k in range(1, cols)]
        bars += [s.box(x0, y0 + (y1 - y0) * k / rows - bar / 2 / u, x1, y0 + (y1 - y0) * k / rows + bar / 2 / u) for k in range(1, rows)]
        if split:
            bars.append(s.box(x0, split - .04 / u, x1, split + .04 / u))
        for b in bars:  # Bars may cross, because they share one colour.
            self.relief(wood, b.intersection(shape), d, d + .03, "none")

    def surround(self, name, shape, width, d0, d1, sill=True):
        """A raised frame round an opening."""
        ring = shape.buffer(width, join_style="mitre").difference(shape)
        x0, y0, x1, _ = shape.bounds
        ring = ring.intersection(s.box(x0 - 9, y0, x1 + 9, 999))
        self.relief(name, ring, d0, d1)
        if sill:
            self.box(name, x0 - width * 1.2, x1 + width * 1.2, y0 - .12 / self.unit, y0, d0, d1 + .08)

    def pediment(self, name, s0, s1, h, rise, d0, d1, arc=False, inner=None):
        """A moulded triangular or curved pediment on a small cornice. inner is the material of the panel."""
        n = 10 if arc else 2
        f = np.linspace(0, 1, n + 1)
        top = [(s0 + (s1 - s0) * q, h + rise * ((1 - (2 * q - 1) ** 2) if arc else 1 - abs(2 * q - 1))) for q in f]
        shape = s.Polygon([(s0, h), *top[1:-1], (s1, h)] if rise else [])
        band = rise * .28
        core = shape.buffer(-band, join_style="mitre")
        self.relief(name, shape.difference(core), d0, d1)
        if inner:
            self.relief(inner, core, d0, d0 + (d1 - d0) * .3, "none")
        else:
            self.relief(name, core, d0, d0 + (d1 - d0) * .4, "none")
        self.box(name, s0, s1, h - .1 / self.unit, h, d0, d1 + .04)

    def cornice(self, name, s0, s1, h0, h1, depth, d0=0, ends=True):
        """A cornice that steps out as it rises."""
        t = h1 - h0
        steps = [(0, 0), (.16, 0), (.16, .22), (.36, .4), (.36, .5), (.86, .62), (.86, .8), (1, .88), (1, 1), (0, 1)]
        self.sweep(name, [(d0 + a * depth, h0 + b * t) for a, b in steps], s0, s1, ends)

    def row(self, name, s0, s1, pitch, width, h0, h1, d0, d1):
        """Evenly spaced blocks: dentils, brackets or modillions."""
        n = max(1, round((s1 - s0) / pitch))
        for k in range(n):
            c = s0 + (k + .5) * (s1 - s0) / n
            self.box(name, c - width / 2, c + width / 2, h0, h1, d0, d1, (4,))

    def balustrade(self, name, s0, s1, h0, h1, d, pitch=.26, r=.085):
        """Turned balusters between two rails. pitch is in metres."""
        t = h1 - h0
        self.box(name, s0, s1, h0, h0 + .14 * t, d - .13, d + .13)
        self.box(name, s0, s1, h1 - .16 * t, h1, d - .15, d + .15)
        n = max(1, round((s1 - s0) * self.unit / pitch))
        for k in range(n):
            q = s0 + (k + .5) * (s1 - s0) / n
            self.lathe(name, q, d, [(r * .8, h0 + .14 * t), (r, h0 + .32 * t), (r * .45, h0 + .62 * t), (r * .75, h1 - .16 * t)], 5)

    def column(self, name, s_, h0, h1, r, d, order="tuscan", flutes=False, sides=12, cap=None):
        """A column with a base and a capital. r is in metres. order is tuscan, ionic or corinthian."""
        u, cap = self.unit, cap or name
        base, head = .45 * r * 2 / u, {"tuscan": .5, "ionic": .55, "corinthian": 1.15}[order] * r * 2 / u
        self.box(name, s_ - 1.35 * r / u, s_ + 1.35 * r / u, h0, h0 + .3 * base, d - 1.35 * r, d + 1.35 * r)
        self.lathe(name, s_, d, [(1.3 * r, h0 + .3 * base), (1.3 * r, h0 + .6 * base), (1.1 * r, h0 + .75 * base), (1.05 * r, h0 + base)], sides)
        neck = h1 - head
        self.lathe(name, s_, d, [(r, h0 + base), (r * .98, h0 + (neck - h0) * .4), (r * .85, neck)], sides, flutes)
        if order == "corinthian":
            self.lathe(cap, s_, d, [(.85 * r, neck), (1.05 * r, neck + .12 * head), (.9 * r, neck + .3 * head), (1.25 * r, neck + .42 * head),
                                    (.95 * r, neck + .55 * head), (1.45 * r, neck + .84 * head)], 6, True)
        else:
            self.lathe(cap, s_, d, [(.85 * r, neck), (.95 * r, neck + .3 * head), (1.2 * r, neck + .7 * head)], sides)
            if order == "ionic":
                for q in (-1, 1):
                    t = np.linspace(0, 2 * np.pi, 9)[:-1]
                    curl = s.Polygon([(s_ + (q * 1.1 + .42 * np.cos(a)) * r / u, neck + .45 * head + .42 * r / u * np.sin(a)) for a in t])
                    self.relief(cap, curl, d - r, d + 1.12 * r)
        self.box(cap, s_ - 1.4 * r / u, s_ + 1.4 * r / u, neck + .84 * head, h1, d - 1.4 * r, d + 1.4 * r)

    def pilaster(self, name, s0, s1, h0, h1, d, cap=None, order="tuscan", head=None):
        """A flat column. cap is the material of its base and capital."""
        cap, w = cap or name, s1 - s0
        head = head or (w * 1.1 if order == "corinthian" else w * .45)
        self.box(cap, s0 - .08 * w, s1 + .08 * w, h0, h0 + .3 * w, 0, d + .05)
        self.box(name, s0, s1, h0 + .3 * w, h1 - head, 0, d)
        if order == "corinthian":
            c, half = (s0 + s1) / 2, w / 2
            leaf = lambda a, b, x, y: s.Polygon([(c - a * half, x), (c + a * half, x), (c + b * half, y), (c - b * half, y)])
            for a, b, x, y, z in ((.95, 1.1, 0, .32, .07), (.9, 1.12, .3, .62, .1), (.85, 1.2, .6, .86, .13)):
                self.relief(cap, leaf(a, b, h1 - head + x * head, h1 - head + y * head), 0, d + z)
            for k in (-.66, 0, .66):
                self.box(cap, c + (k - .13) * half, c + (k + .13) * half, h1 - head * .95, h1 - head * .3, d, d + .16, (4,))
        else:
            self.box(cap, s0 - .06 * w, s1 + .06 * w, h1 - head, h1 - .45 * head, 0, d + .05)
        self.box(cap, s0 - .14 * w, s1 + .14 * w, h1 - .16 * head if order == "corinthian" else h1 - .45 * head, h1, 0, d + .13)

    def bump(self, name, s_, h, r, d, out=None, sides=5):
        """A small rounded lump, for carving. r is in metres."""
        t = np.arange(sides) * 2 * np.pi / sides
        out = r * .7 if out is None else out
        ring = lambda q: [(s_ + q * r / self.unit * np.cos(a), h + q * r / self.unit * np.sin(a)) for a in t]
        low, high, top = self.map(ring(1), d), self.map(ring(.62), d + out * .75), self.at(s_, h, d + out)
        v = []
        for k in range(sides):
            j = (k + 1) % sides
            v += [[low[k], low[j], high[j]], [low[k], high[j], high[k]], [high[k], high[j], top]]
        v = np.array(v)
        self.m.add(name, v[:, ::-1] if self.flip else v)

    def garland(self, name, s0, s1, h, sag, d, r=.09, n=7):
        """A hanging swag of fruit and leaves."""
        for k in range(n):
            q = k / (n - 1)
            self.bump(name, s0 + (s1 - s0) * q, h - sag * (1 - (2 * q - 1) ** 2), r * (.75 + .5 * (1 - abs(2 * q - 1))) * (1.1 if k % 2 else .9), d)

    def medallion(self, name, s_, h, r, d, out=.1):
        """A round portrait panel in a raised ring. r is in photo units."""
        disc = s.Point(s_, h).buffer(r, quad_segs=3)
        self.relief(name, disc.difference(disc.buffer(-.2 * r)), d, d + out)
        self.bump(name, s_, h + .12 * r, .42 * r * self.unit, d, out * .9, 6)
        self.bump(name, s_, h - .42 * r, .5 * r * self.unit, d, out * .6, 6)

    def railing(self, name, s0, s1, h0, h1, d, pitch=.14):
        """Iron bars between two rails. pitch is in metres."""
        for h in (h0 + .08 / self.unit, h1 - .1 / self.unit):
            self.box(name, s0, s1, h, h + .05 / self.unit, d - .02, d + .02, (4,))
        n = max(2, round((s1 - s0) * self.unit / pitch))
        t = .012 / self.unit
        for k in range(n):
            c = s0 + (k + .5) * (s1 - s0) / n
            self.box(name, c - t, c + t, h0, h1, d - .012, d + .012, (0, 1, 4))

    def dormer(self, name, c, half, h0, h1, d0, d1, roof, head="gable", rise=.5, cols=2, rows=3):
        """A window that stands up from the roof, from depth d0 at the back to d1 at the front."""
        self.box(name, c - half * 1.4, c + half * 1.4, h0, h1, d0, d1 - .08)
        w = self.opening(c, half, h0 + .1 * (h1 - h0), h1 - .06 * (h1 - h0))
        self.relief(name, s.box(c - half * 1.4, h0, c + half * 1.4, h1).difference(w), d1 - .08, d1 + .04)
        self.window(w, d1 - .07, cols, rows)
        if head == "flat":
            self.box(roof, c - half * 1.6, c + half * 1.6, h1, h1 + .15 / self.unit, d0, d1 + .15)
        else:
            self.pediment(name, c - half * 1.65, c + half * 1.65, h1 + .1 / self.unit, rise, d0, d1 + .14, arc=head == "arc")

    def shopfront(self, c, half, h0, h1, d, frame, glass="glass", stall=.6, sign=.6, lights=3, sign_name=None):
        """Shop windows with a stall below and a blank sign above."""
        u = self.unit
        self.box(frame, c - half, c + half, h0, h0 + stall / u, d - .1, d + .06)
        self.box(sign_name or frame, c - half, c + half, h1 - sign / u, h1, d - .1, d + .12)
        self.window(s.box(c - half, h0 + stall / u, c + half, h1 - sign / u), d, lights, 1, .07, .09, glass, frame)
