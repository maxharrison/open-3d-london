"""Hand-made 3D models. overrides/MODELS.md describes the format and the limits checked here."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import shapely as s

from cells import ORIGIN, cell_of, inside, read_area, save

ENTRIES = Path("data/build/models.json")
# Most triangles and bytes for an add-on, a full model and a landmark.
LIMITS = {"on": (5000, 100_000), "replaces": (15000, 300_000), "landmark": (40000, 800_000),
          "bridge": (40000, 800_000), "far": (2000, 100_000)}
# The piers of a bridge reach at least this far down, in metres above sea level.
RIVERBED = -6
# A strip where a bridge model stands on the deck is at most this wide.
STRIP = 3


def require(ok, message):
    if not ok:
        raise ValueError(message)


def triangles(path):
    """Check a GLB against the format and return its triangles as corners in metres."""
    raw = path.read_bytes()
    size = int.from_bytes(raw[12:16], "little")
    require(raw[:8] == b"glTF\2\0\0\0" and raw[24 + size:28 + size] == b"BIN\0", "must be a glTF 2.0 binary")
    gltf, data = json.loads(raw[20:20 + size]), raw[28 + size:]
    allowed = {"asset", "scene", "scenes", "nodes", "meshes", "materials", "accessors", "bufferViews", "buffers"}
    require(set(gltf) <= allowed, f"cannot contain {', '.join(sorted(set(gltf) - allowed))}")
    require(not any({"translation", "rotation", "scale", "matrix"} & set(node) for node in gltf["nodes"]),
            "nodes cannot have a position, rotation or scale")
    materials = gltf.get("materials", [])
    for material in materials:
        surface = material.get("pbrMetallicRoughness", {})
        require(set(material) <= {"name", "pbrMetallicRoughness", "doubleSided"} and not material.get("doubleSided")
                and set(surface) <= {"baseColorFactor", "metallicFactor", "roughnessFactor"},
                "materials can set only a name, base colour, metalness and roughness")
    parts = [part for mesh in gltf["meshes"] for part in mesh["primitives"]]
    require(len(materials) <= 8 and sorted(part.get("material", -1) for part in parts) == list(range(len(materials))),
            "needs one mesh part for each of up to 8 materials")

    def read(index, kinds, width):
        accessor = gltf["accessors"][index]
        view = gltf["bufferViews"][accessor["bufferView"]]
        require(accessor["componentType"] in kinds and view.get("byteStride", 0) in (0, 4 * width),
                "has an unsupported vertex layout")
        start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        return np.frombuffer(data, kinds[accessor["componentType"]], accessor["count"] * width, start)

    corners = []
    for part in parts:
        require(part.get("mode", 4) == 4 and "indices" in part, "needs indexed triangles")
        points = read(part["attributes"]["POSITION"], {5126: "<f4"}, 3).reshape(-1, 3)
        corners.append(points[read(part["indices"], {5123: "<u2", 5125: "<u4"}, 1)].reshape(-1, 3, 3))
    return np.concatenate(corners)


def known(ids, current):
    for key, version in ids.items():
        require(key in current, f"{key} is missing from the London OSM extract")
        require(version == current[key], f"check {key}, current version is {current[key]}")


def credited(props):
    require(all(isinstance(photo.get(k), str) and photo[k] for photo in props.get("photos", [])
                for k in ("page", "author", "date", "licence")), "each photo needs a page, author, date and licence")


def checked(path, sha256, limit):
    require(path.is_file(), f"{path} is missing")
    require(hashlib.sha256(path.read_bytes()).hexdigest() == sha256, f"{path} does not match its hash")
    count, size = len(triangles(path)), path.stat().st_size
    require(count <= limit[0] and size <= limit[1],
            f"{path} has {count} triangles and {size} bytes, over the limit of {limit}")
    return path


def check_bridge(patch, folder, current):
    """Check the entry of a bridge. spans.py checks its shape against the road deck."""
    props = patch["properties"]
    require(not {"on", "ground", "landmark", "barriers"} & set(props),
            "a bridge takes no on, ground, landmark or barriers")
    require(props["bridge"], "bridge needs an outline")
    known(props["bridge"] | props.get("replaces", {}), current)
    credited(props)
    paths = [checked(folder / props[file], props[sha], LIMITS[limit]) for file, sha, limit in
             (("file", "sha256", "bridge"), ("far", "far_sha256", "far"))]
    for path in paths:
        lowest = triangles(path)[..., 1].min()
        require(lowest <= RIVERBED, f"{path} stops at {lowest:.1f} m, and has to reach {RIVERBED} m")
    strips = props.get("on_deck", [])
    require(all(len(strip["line"]) > 1 and 0 < strip["width"] <= STRIP for strip in strips),
            f"on_deck needs lines with a width of up to {STRIP} m")
    return {"id": patch["id"], "file": str(paths[0]), "far": str(paths[1]), "point": patch["geometry"]["coordinates"],
            "role": "bridge", "bridge": list(props["bridge"]), "buildings": list(props.get("replaces", {})),
            "on_deck": strips}


def replaced():
    """The buildings that a shown bridge model takes the place of. They are not drawn at all."""
    return {key for entry in json.loads(ENTRIES.read_text()) if entry["role"] == "bridge" and entry["shown"]
            for key in entry["buildings"]}


def check(patch, folder, crs_ok, current):
    """Check one entry of models.geojson as far as the OSM extract allows, and return what write_models needs."""
    props, geometry = patch["properties"], patch["geometry"]
    require(patch["id"].startswith("local:model-") and props["action"] == "add",
            "needs a local:model- ID and an add action")
    require(crs_ok and geometry and geometry["type"] == "Point", "needs a point in British National Grid")
    if "bridge" in props:
        return check_bridge(patch, folder, current)
    require(("replaces" in props) != ("on" in props), "needs either replaces or on")
    role = "replaces" if "replaces" in props else "on"
    require("landmark" not in props or props["landmark"] is True and role == "replaces",
            "landmark can only be true, and only with replaces")
    known(props[role], current)
    require(props[role] and props.get("ground", next(iter(props[role]))) in props[role], f"ground must be in {role}")
    credited(props)
    for barrier in props.get("barriers", []):
        require(len(barrier["line"]) >= 2 and barrier["height"] > barrier.get("base", 0),
                "a barrier needs a line, and a height above its base")
    path = checked(folder / props["file"], props["sha256"], LIMITS["landmark" if "landmark" in props else role])
    return {"id": patch["id"], "file": str(path), "point": geometry["coordinates"], "role": role,
            "buildings": list(props[role]), "ground": props.get("ground"), "barriers": props.get("barriers", [])}


def write_models(out, buildings, parts):
    """Finish the checks against the generated buildings, write each shown model and return the rows of models.js.
    buildings maps an OSM ID to its (polygon, ground level, lowest ground, rows in buildings.js, whether it is a
    monument), and parts maps an outline to the IDs of the parts inside it."""
    shown, taken = [], {}
    for entry in json.loads(ENTRIES.read_text()):
        if entry["role"] == "bridge":
            if entry["shown"]:
                shown.append(write_bridge(out, entry))
            continue
        try:
            for key in entry["buildings"]:
                # Parts can cover their outline completely.
                require(any(piece[3] for k in (key, *parts.get(key, ())) for piece in buildings.get(k, ())),
                        f"{key} is not drawn")
            solid = triangles(Path(entry["file"]))
            pieces = [piece for key in entry["buildings"] for piece in buildings[key]]
            level = max(buildings[entry["ground"]] if entry["ground"] else pieces, key=lambda piece: piece[0].area)[1]
            depth = level - min(piece[2] for piece in pieces) + 1
            print(f"{entry['id']}: walls must reach {depth:.2f} m below ground", file=sys.stderr)
            require(solid[..., 1].min() <= -depth, f"walls stop {-solid[..., 1].min():.2f} m below ground")
            if entry["role"] == "replaces":
                left = {part for key in entry["buildings"] for part in parts.get(key, ())} - set(entry["buildings"])
                require(not left, f"replaces leaves out {', '.join(sorted(left))}")
                for key in entry["buildings"]:
                    require(taken.setdefault(key, entry["id"]) == entry["id"], f"{taken[key]} also replaces {key}")
                def above(height):
                    kept = solid[solid[..., 1].min(axis=1) > height][..., [0, 2]] * [1, -1] + entry["point"]
                    return s.union_all(s.buffer(s.polygons(kept), 0), grid_size=.001)

                # Leave out front walls and steps.
                model, outline = above(3), s.union_all([piece[0] for piece in pieces])
                overlap = model.intersection(outline).area / model.union(outline).area
                if all(piece[4] for piece in pieces):
                    # A monument gets narrower as it rises from its steps. The steps have to cover the outline, and
                    # what rises above them has to stay inside it.
                    overlap = min(above(.3).intersection(outline).area / outline.area,
                                  model.intersection(outline).area / model.area)
                print(f"{entry['id']}: overlap {overlap:.3f}", file=sys.stderr)
                require(overlap >= .9, f"overlaps its buildings by {overlap:.2f}, and needs 0.90")
        except ValueError as error:
            raise ValueError(f"{entry['id']}: {error}") from error
        if not entry["shown"]:
            continue
        name = entry["id"].removeprefix("local:model-")
        x, z = placed(entry["point"])
        rows = sorted({row for piece in pieces for row in piece[3]}) if entry["role"] == "replaces" else []
        barriers = [[*a, *b, level + barrier.get("base", 0), level + barrier["height"]]
                    for barrier in entry["barriers"]
                    for line in [placed(barrier["line"])] for a, b in zip(line, line[1:])]
        shown.append([name, f"{out.name}/model_{name}", x, round(level, 2), z, 0,
                      round(float(np.linalg.norm(solid, axis=2).max()), 2), 0, 0, rows,
                      [[round(v, 2) for v in barrier] for barrier in barriers]])
        write_file(out, name, entry)
    return shown


def placed(xy):
    """Points in metres to the east and to the south of the origin of the map."""
    return ((np.array(xy, dtype=float) - ORIGIN) * [1, -1]).round(2).tolist()


def write_file(out, name, entry, version="file"):
    """Write a model, if the point where it stands is in a cell of this build."""
    if inside(cell_of(entry["point"]), read_area()):
        save(out / f"model_{name}.js", "model", Path(entry[version]).read_bytes())


def write_bridge(out, entry):
    """Write both files of a bridge and return its row of models.js. Its heights are above sea level."""
    name = entry["id"].removeprefix("local:model-")
    write_file(out, name, entry)
    write_file(out, f"{name}_far", entry, "far")
    x, z = placed(entry["point"])
    radius = np.linalg.norm(triangles(Path(entry["file"])), axis=2).max()
    return [name, f"{out.name}/model_{name}", x, 0, z, 0, round(float(radius), 2), 1, 1, [], []]
