"""Open the ways through a finished model that the map has through its house. build.py runs it for each model.

It cuts all that stands in the way, up to the ceiling, and adds a ceiling, and a plain wall on each of its four edges where the house
stands behind it. So a passage gets its sides, and the space below an overhang its back. The wall stands a little behind the edge, so that
a model can have a flat shop front before it."""

import json
import sys
from pathlib import Path

import numpy as np
import shapely as s

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compare import parts
from kit import Model

OUT, FOOT = 1.2, -2.6                                   # how far the cut goes on where no house stands, and how deep the walls go
BEHIND = .04                                            # from the edge of a way to its wall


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
        flat = lambda v: np.array([v[0], 0, -v[1]])
        high, middle, edges, planes = ceiling - level, box.mean(0), [], [(np.array([0, 1., 0]), ceiling - level, 0)]
        for p, q in zip(box, np.roll(box, -1, 0)):
            way = (q - p) / np.linalg.norm(q - p)
            away = np.array([way[1], -way[0]]) * (1 if np.array([way[1], -way[0]]) @ (p - middle) > 0 else -1)
            strip = s.LineString([p + origin, q + origin]).buffer(.3, cap_style="flat")
            closed = strip.intersection(house).area > .25 * strip.area
            edges += [(p, q, away)] if closed else []
            planes.append((flat(away), p @ away + (0 if closed else OUT), BEHIND + .004 if closed else 0))
        for key, old in triangles.items():
            new = []
            for corners in old:
                rest, outside = corners, []
                across = np.cross(corners[1] - corners[0], corners[2] - corners[0])
                across = across / max(np.linalg.norm(across), 1e-9)
                for normal, limit, behind in planes:    # what is outside one plane stays, and the others get the rest
                    # The inner walls end at the new wall, and do not stand out of it.
                    limit += behind * (abs(across @ normal) < .5)
                    if len(rest) < 3:
                        break
                    piece, rest = half(rest, normal, limit), half(rest, -normal, -limit)
                    outside += [piece[[0, k, k + 1]] for k in range(1, len(piece) - 1)]
                new += outside if len(rest) >= 3 else [corners]
            triangles[key] = [t for t in new if np.linalg.norm(np.cross(t[1] - t[0], t[2] - t[0])) > 1e-5]
        at = lambda place, y: flat(place) + [0, y, 0]
        for p, q, away in edges:
            past = BEHIND * (q - p) / np.linalg.norm(q - p)  # so that no gap is left at the corners of the house
            p, q = p + away * BEHIND - past, q + away * BEHIND + past
            quad = [at(p, FOOT), at(q, FOOT), at(q, high), at(p, high)]
            # The wall looks into the way.
            turn = 1 if np.cross(quad[1] - quad[0], quad[2] - quad[0]) @ flat(away) < 0 else -1
            triangles[wall] += [np.array([quad[0], quad[k], quad[k + 1]][::turn]) for k in (1, 2)]
        quad = [at(corner, high) for corner in np.array(s.Polygon(box).buffer(BEHIND, join_style="mitre").exterior.coords)[:4]]
        up = np.cross(quad[1] - quad[0], quad[2] - quad[0])[1]
        triangles[wall] += [np.array([quad[0], quad[k], quad[k + 1]][::-1 if up > 0 else 1]) for k in (1, 2)]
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
