"""Helpers that build a GLB from boxes, prisms and beams. Coordinates are in metres:
x east, y up, z south, from the model origin. See MODELS.md for the format."""

import hashlib
import json
import struct

import numpy as np
import shapely as s


class Model:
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

    def save(self, path):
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
            mats.append({"name": name, "pbrMetallicRoughness": {"baseColorFactor": [*rgb, 1], "metallicFactor": metal, "roughnessFactor": rough}})
            prims.append({"attributes": {"POSITION": len(accessors) - 2}, "indices": len(accessors) - 1, "material": len(mats) - 1})
        doc = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
               "meshes": [{"primitives": prims}], "materials": mats, "accessors": accessors, "bufferViews": views,
               "buffers": [{"byteLength": len(blob)}]}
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
