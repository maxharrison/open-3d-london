"""Open the ways through a finished model that the map has through its house. build.py runs it for each model.

It cuts all that stands in the way, up to the ceiling, and adds plain walls and a ceiling."""

import json
import sys
from pathlib import Path

import numpy as np
import shapely as s

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compare import parts
from kit import Model

OUT, FOOT = 1.2, -2.6                                   # how far the cut goes on before and behind the house, and how deep the walls go


def half(corners, normal, level):
    """What of a polygon lies where points @ normal is at least level."""
    away, kept = corners @ normal - level, []
    for k in range(len(corners)):
        p, q, a, b = corners[k], corners[(k + 1) % len(corners)], away[k], away[(k + 1) % len(corners)]
        if a >= 0:
            kept.append(p)
        if a * b < 0:
            kept.append(p + (q - p) * a / (a - b))
    return np.array(kept)


def cut(path, plan, origin, level, ways):
    """ways has (outline in British National Grid, height of the ceiling above the sea)."""
    materials, triangles = {}, {}
    for number, (name, colour, corners) in enumerate(parts(path)):
        key = f"{name}:{number}"
        raw = [round(c ** (1 / 2.2) * 255) for c in colour]
        materials[key], triangles[key] = (raw[0] << 16 | raw[1] << 8 | raw[2], *surface(path, number)), list(corners.astype(float))
    wall = max((key for key in materials if key.split(":")[0] in ("brick", "stone", "stucco")), key=lambda key: len(triangles[key]), default=next(iter(materials)))
    for outline, ceiling in ways:
        house = plan.difference(outline.buffer(.05))
        box = np.array(outline.minimum_rotated_rectangle.exterior.coords)[:4] - origin
        sides = np.roll(box, -1, 0) - box
        # Which way it runs: between the two edges that the house does not wall in.
        edge = lambda k: s.LineString([box[k] + origin, box[(k + 1) % 4] + origin])
        closed = [edge(k).interpolate(.5, normalized=True).buffer(.3).intersection(house).area for k in (0, 1)]
        along = sides[0] if closed[0] > closed[1] else sides[1]
        along = along / np.linalg.norm(along)
        across, high = np.array([along[1], -along[0]]), ceiling - level
        low, top = (box @ across).min(), (box @ across).max()
        near, far = (box @ along).min() - OUT, (box @ along).max() + OUT
        flat = lambda v: np.array([v[0], 0, -v[1]])
        planes = [(flat(-across), -low), (flat(across), top), (np.array([0, 1., 0]), high), (flat(-along), -near), (flat(along), far)]
        for key, old in triangles.items():
            new = []
            for corners in old:
                rest, outside = corners, []
                for normal, limit in planes:            # what is outside one plane stays, and the others get the rest
                    if len(rest) < 3:
                        break
                    piece, rest = half(rest, normal, limit), half(rest, -normal, -limit)
                    outside += [piece[[0, k, k + 1]] for k in range(1, len(piece) - 1)]
                new += outside if len(rest) >= 3 else [corners]
            triangles[key] = [t for t in new if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-5]
        at = lambda a, c, y: flat(along * a + across * c) + [0, y, 0]
        near, far = near + OUT, far - OUT
        for c, turn in ((low, 1), (top, -1)):
            quad = [at(near, c, FOOT), at(far, c, FOOT), at(far, c, high), at(near, c, high)][::turn]
            triangles[wall] += [np.array([quad[0], quad[k], quad[k + 1]]) for k in (1, 2)]
        quad = [at(near, low, high), at(far, low, high), at(far, top, high), at(near, top, high)]
        up = np.cross(quad[1] - quad[0], quad[2] - quad[0])[1]
        triangles[wall] += [np.array([quad[0], quad[k], quad[k + 1]][::-1 if up > 0 else 1]) for k in (1, 2)]
        # The walls have to look at each other.
        middle = flat(across * (low + top) / 2 + along * (near + far) / 2)
        for t in triangles[wall][-6:-2]:
            if np.cross(t[1] - t[0], t[2] - t[0]) @ (middle - t[0]) < 0:
                t[:] = t[::-1].copy()
    model = Model({key: materials[key] for key in materials})
    for key, found in triangles.items():
        if found:
            model.add(key, found)
    model.save(path)


def surface(path, number):
    """The metalness and the roughness of a part of a GLB."""
    raw = Path(path).read_bytes()
    gltf = json.loads(raw[20:20 + int.from_bytes(raw[12:16], "little")])
    look = gltf["materials"][gltf["meshes"][0]["primitives"][number]["material"]]["pbrMetallicRoughness"]
    return look["metallicFactor"], look["roughnessFactor"]
