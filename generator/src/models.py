"""Hand-made 3D models. overrides/docs/MODELS.md describes the format and the limits checked here."""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import shapely as s

from cells import ORIGIN, inside, read_area, save

ENTRIES = Path("data/build/models.json")
# Most triangles and bytes for an add-on, a full model and a landmark.
LIMITS = {"on": (5000, 100_000), "replaces": (15000, 300_000), "landmark": (40000, 800_000),
          "bridge": (40000, 800_000), "far": (2000, 100_000), "alone": (40000, 800_000), "places": (15000, 300_000)}
# The piers of a bridge reach at least this far down, in metres above sea level.
RIVERBED = -6
# This many metres round a way down into a model stay free of trees and street furniture.
AHEAD = 3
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
    require(len(materials) <= 12 and sorted(part.get("material", -1) for part in parts) == list(range(len(materials))),
            "needs one mesh part for each of up to 12 materials")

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


class Stale(ValueError):
    """OSM has changed since somebody made a correction or a model."""


def known(ids, current):
    for key, version in ids.items():
        if key not in current:
            raise Stale(f"{key} is missing from the London OSM extract")
        if version != current[key]:
            raise Stale(f"check {key}, current version is {current[key]}")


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
    files = read_files(props, folder, "bridge")
    require("far" in files, "a bridge needs a far file")
    deep(files)
    strips = props.get("on_deck", [])
    require(all(len(strip["line"]) > 1 and 0 < strip["width"] <= STRIP for strip in strips),
            f"on_deck needs lines with a width of up to {STRIP} m")
    return files | {"id": patch["id"], "point": patch["geometry"]["coordinates"], "role": "bridge",
                    "bridge": list(props["bridge"]), "buildings": list(props.get("replaces", {})), "on_deck": strips}


def check_alone(patch, folder, current):
    """Check the entry of a model that stands on its own, at one place or at many."""
    props = patch["properties"]
    require(props["alone"] is True and not {"on", "bridge", "ground", "landmark"} & set(props),
            "alone can only be true, and takes no on, bridge, ground or landmark")
    known(props.get("replaces", {}), current)
    credited(props)
    level = props.get("level", "ground")
    require(level in ("ground", "sea") or type(level) in (int, float), "level must be ground, sea or a height")
    places = props.get("places", [[*patch["geometry"]["coordinates"], 0]])
    require(places and all(len(place) == 3 for place in places), "each place needs an easting, a northing and a turn")
    # Every place has its own name, also in a build that leaves out some of them.
    names = [f"-{number}" if len(places) > 1 else "" for number in range(1, len(places) + 1)]
    files = read_files(props, folder, "places" if "places" in props else "alone")
    require("far" in files or "replaces" not in props, "a model that replaces something needs a far file")
    require("far" not in files or "barriers" not in props, "a model with a far file takes no barriers")
    if level == "sea":
        deep(files)
    opens = props.get("opens", [])
    require(not opens or type(level) in (int, float), "a model that opens the ground needs a height as its level")
    require(all(s.Polygon([corner[:2] for corner in ring]).is_valid for ring in opens),
            "each ring in opens has to be a valid outline")
    rooms = props.get("rooms", [])
    require(not rooms or type(level) in (int, float), "a model with rooms needs a height as its level")
    require(all(s.Polygon(room["area"]).is_valid and room["height"] >= 2 for room in rooms),
            "each of the rooms needs a valid outline and a height of 2 m or more")
    return files | {"id": patch["id"], "point": places[0][:2], "role": "alone", "level": level,
                    "places": [[*place, name] for place, name in zip(places, names)],
                    "buildings": list(props.get("replaces", {})), "barriers": fences(props)}


def read_files(props, folder, limit):
    """The checked paths of a model, and of its simple file where it has one."""
    return {file: str(checked(folder / props[file], props[sha], LIMITS[kind])) for file, sha, kind in
            (("file", "sha256", limit), ("far", "far_sha256", "far")) if file in props}


def deep(files):
    """Check that a model whose heights are above sea level reaches down into the ground and the water."""
    for path in files.values():
        lowest = triangles(Path(path))[..., 1].min()
        require(lowest <= RIVERBED, f"{path} stops at {lowest:.1f} m, and has to reach {RIVERBED} m")


def fences(props):
    for barrier in props.get("barriers", []):
        require(len(barrier["line"]) >= 2 and barrier["height"] > barrier.get("base", 0),
                "a barrier needs a line, and a height above its base")
    return props.get("barriers", [])


def replaced(roles=("bridge", "alone")):
    """What a shown model takes the place of. For a bridge or one that stands on its own, it is not drawn at all."""
    return {key for entry in json.loads(ENTRIES.read_text()) if entry["role"] in roles and entry["shown"]
            for key in entry["buildings"]}


def entries(names):
    """What the entries of the shown models say. names has the models on the map, or None for those of this build."""
    if names is None:
        names = {entry["id"].removeprefix("local:model-") for entry in json.loads(ENTRIES.read_text())
                 if entry["shown"]}
    return [patch["properties"] | {"folder": path.parent, "point": patch["geometry"]["coordinates"]}
            for path in sorted(Path("overrides/places").glob("*/models.geojson"))
            for patch in json.loads(path.read_text())["features"]
            if patch["id"].removeprefix("local:model-") in names]


def ways_down(names=None):
    """Where people walk from the street down into a model, as (area, height of the street at each corner). The height
    is None where the ground stays as it is, such as where tracks come in."""
    return [(s.Polygon([corner[:2] for corner in ring]), [(*corner, props["level"])[2] for corner in ring])
            for props in entries(names) for ring in props.get("opens", ())]


def rooms(names=None):
    """The free space of models inside ordinary buildings, as (area, height of the floor, height of the ceiling), the
    highest first."""
    return sorted(((s.Polygon(room["area"]), props["level"], props["level"] + room["height"])
                   for props in entries(names) for room in props.get("rooms", ())), key=lambda room: -room[2])


def halls(names=None):
    """The stations whose models bring their own platforms and tracks, as (area, middle of each track at the open edge
    with its height, whether the tracks are in the model)."""
    found = []
    for props in entries(names):
        if tracks := props.get("tracks"):
            # Without the slits of an outline.
            area = s.union_all([s.Polygon(ring).buffer(0) for ring in tracks["area"]])
            area = area.buffer(1, join_style="mitre").buffer(-1, join_style="mitre")
            found.append((area, np.reshape(tracks["ends"], (-1, 3)), tracks["rails"]))
    return found


def check(patch, folder, crs_ok, current):
    """Check one entry of models.geojson as far as the OSM extract allows, and return what write_models needs."""
    props, geometry = patch["properties"], patch["geometry"]
    require(patch["id"].startswith("local:model-") and props["action"] == "add",
            "needs a local:model- ID and an add action")
    require(crs_ok and geometry and geometry["type"] == "Point", "needs a point in British National Grid")
    if "bridge" in props:
        return check_bridge(patch, folder, current)
    if "alone" in props:
        return check_alone(patch, folder, current)
    require(not {"level", "places"} & set(props), "only a model with alone takes level or places")
    require(("replaces" in props) != ("on" in props), "needs either replaces or on")
    role = "replaces" if "replaces" in props else "on"
    require("landmark" not in props or props["landmark"] is True and role == "replaces",
            "landmark can only be true, and only with replaces")
    known(props[role], current)
    require(props[role] and props.get("ground", next(iter(props[role]))) in props[role], f"ground must be in {role}")
    credited(props)
    return read_files(props, folder, "landmark" if "landmark" in props else role) | {
        "id": patch["id"], "point": geometry["coordinates"], "role": role, "buildings": list(props[role]),
        "ground": props.get("ground"), "barriers": fences(props)}


def write_models(out, buildings, parts, ground):
    """Finish the checks against the generated buildings, write each shown model and return the rows of models.js.
    buildings maps an OSM ID to its (polygon, ground level, lowest ground, rows in buildings.js, whether it is a
    monument), and parts maps an outline to the IDs of the parts inside it. ground gives the level at a point."""
    shown, taken = [], {}
    for entry in json.loads(ENTRIES.read_text()):
        if entry["role"] in ("bridge", "alone"):
            if entry["shown"]:
                shown += [write_bridge(out, entry)] if entry["role"] == "bridge" else write_alone(out, entry, ground)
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
        rows = sorted({row for piece in pieces for row in piece[3]}) if entry["role"] == "replaces" else []
        shown.append(listed(out, name, entry, [*entry["point"], 0], level, 0, rows))
        write_files(out, name, entry, [entry["point"]])
    return shown


def listed(out, name, entry, place, level, kind, rows=()):
    """The row of a model in models.js."""
    x, z = placed(place[:2])
    # The simple file of a model is solid too, so that needs no other barriers.
    barriers = [] if "far" in entry else [
        [*a, *b, level + barrier.get("base", 0), level + barrier["height"]] for barrier in entry["barriers"]
        for line in [placed(barrier["line"])] for a, b in zip(line, line[1:])]
    radius = np.linalg.norm(triangles(Path(entry["file"])), axis=2).max()
    return [name, f"{out.name}/model_{name}", x, round(float(level), 2), z, place[2], round(float(radius), 2), kind,
            int("far" in entry) + sunken(entry), list(rows), [[round(v, 2) for v in barrier] for barrier in barriers]]


def sunken(entry):
    """Whether a model goes below ground, as its simple file says. The page loads those only near by."""
    if "far" not in entry:
        return False
    raw = Path(entry["far"]).read_bytes()
    gltf = json.loads(raw[20:20 + int.from_bytes(raw[12:16], "little")])
    return bool(gltf["asset"].get("extras", {}).get("underground"))


def placed(xy):
    """Points in metres to the east and to the south of the origin of the map."""
    return ((np.array(xy, dtype=float) - ORIGIN) * [1, -1]).round(2).tolist()


def write_files(out, name, entry, points):
    """Write a model, if one of the points where it stands is in a cell of this build."""
    if any(inside(point, read_area()) for point in points):
        for file, end in (("file", ""), ("far", "_far")):
            if file in entry:
                save(out / f"model_{name}{end}.js", "model", Path(entry[file]).read_bytes())


def write_bridge(out, entry):
    """Write both files of a bridge and return its row of models.js. Its heights are above sea level."""
    name = entry["id"].removeprefix("local:model-")
    write_files(out, name, entry, [entry["point"]])
    return listed(out, name, entry, [*entry["point"], 0], 0, 1)


def write_alone(out, entry, ground):
    """Write a model that stands on its own and return its rows of models.js, one for each place."""
    name = entry["id"].removeprefix("local:model-")
    write_files(out, name, entry, [place[:2] for place in entry["places"]])
    lowest = max(triangles(Path(entry[file]))[..., 1].min() for file in ("file", "far") if file in entry)
    rows = []
    for place in entry["places"]:
        here = ground(place[:2])
        level = {"ground": here, "sea": 0}.get(entry["level"], entry["level"])
        # The street is open above one that goes below ground.
        require(sunken(entry) or level + lowest <= here - 1, f"{entry['id']}: stops {here - level - lowest:.2f} m below the ground at "
                                            f"{place[:2]}, and has to reach 1 m")
        row = listed(out, name, entry, place, level, 2)
        rows.append([name + place[3], *row[1:]])
    return rows
