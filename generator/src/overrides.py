"""Validate local corrections against fresh GDAL extracts before generating any surfaces."""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from shapely.geometry import Point, box, shape

import models
from building_styles import BASES, BRICK, MATERIALS, PATTERNS, PRESETS, TOPS, colour
from building_types import DOORS, DORMERS, NAMES, PORCHES, SURROUNDS, read_floors, read_ledges
from cells import edges, read_area
from objects import structure
from sides import COMPASS

BUILD = Path("data/build")
LAYERS = {
    "roads": ("ways", "LineString", "highway"),
    "kerbs": ("kerbs", "LineString", "barrier"),
    "trees": ("trees", "Point", "natural"),
    "buildings": ("buildings", "Polygon", "building"),
    "areas": ("areas", "Polygon", None),
    "river": ("river", "Polygon", "water"),
}
CRS = "urn:ogc:def:crs:EPSG::27700"
# What furniture.geojson can place.
KINDS = ("lamp", "lamp_old", "phone", "phone_red", "post_box", "bench", "bollard", "bin", "cycle_stand", "bus_stop")
# The styles of tall buildings, in the order of their numbers in the map.
TOWERS = ("bands", "stacks", "frame", "panels", "fins", "sheet")
CHOICES = {"map:building:class": dict.fromkeys((*NAMES, *PRESETS)), "map:brick:type": BRICK,
           "map:window:pattern": PATTERNS,
           "map:base:type": BASES, "map:top:type": TOPS, "map:sides": ("auto", "all"),
           "map:back:material": MATERIALS, "map:door": ("no", *DOORS), "map:door:porch": PORCHES,
           "map:base:material": MATERIALS, "map:base:opening": ("square", "arch"),
           "map:top:brackets": ("yes", "no"), "map:window:surround": SURROUNDS, "map:dormer": DORMERS,
           "map:chimneys": ("yes", "no"), "map:tower": TOWERS}
RANGES = {"map:bay:width": (.5, 20), "map:storey:height": (1, 20), "map:window:ratio": (0, 1),
          "map:base:height": (0, 20), "map:top:height": (0, 20), "map:window:lit_fraction": (0, 1),
          "map:back:window:ratio": (0, 1), "map:door:bay": (1, 200), "map:door:steps": (0, 6),
          "map:door:width": (.7, 5), "map:door:height": (1.8, 6), "map:shop:stall": (0, 1.2),
          "map:top:depth": (0, 1.5), "map:dormer:every": (1, 6),
          "map:tower:every": (0, 12), "map:tower:share": (0, 1)}
WHOLE = ("map:door:bay", "map:door:steps", "map:dormer:every", "map:tower:every")
COLOURS = ("map:back:colour", "map:door:colour", "map:base:colour", "map:shop:sign:colour", "map:shop:frame:colour",
           "map:shop:awning", "map:window:surround:colour", "map:tower:colour")
# Keys with a list, and what reads it.
LISTS = {"map:floors": read_floors, "map:ledges": read_ledges,
         "map:front": lambda text: [COMPASS[point] for point in text.split(";")],
         "map:window:surround:floors": lambda text: [int(floor) for floor in text.split(";")]}


def check_style(tags):
    for key, value in tags.items():
        if not key.startswith("map:"):
            continue
        if not any(key in known for known in (CHOICES, RANGES, COLOURS, LISTS)):
            raise ValueError(f"unknown building style key {key}")
        if value is None:
            continue
        if key in COLOURS:
            if colour(value) is None and (key, value) != ("map:shop:awning", "no"):
                raise ValueError(f"{key} must be a colour, such as #aab0b3")
        elif key in LISTS:
            try:
                LISTS[key](value)
            except (KeyError, ValueError) as error:
                raise ValueError(f"{key} cannot be read: {error}") from None
        elif key in CHOICES:
            if value not in CHOICES[key]:
                raise ValueError(f"{key} must be one of {', '.join(CHOICES[key])}")
        else:
            low, high = RANGES[key]
            if (not re.fullmatch(r"\d+" if key in WHOLE else r"(?:\d+\.)?\d+|\.\d+", value)
                    or not low <= float(value) <= high):
                raise ValueError(f"{key} must be between {low} and {high} without units")


def element(props, kind):
    if props.get("osm_way_id"):
        return "way/" + props["osm_way_id"]
    prefix = {"Point": "node", "LineString": "way", "Polygon": "relation"}[kind]
    return prefix + "/" + props["osm_id"]


def versions(ids):
    # Batch the lookup. GDAL drops element versions when it creates GeoJSON.
    keys = {key[0] + key.split("/")[1]: key for key in ids}
    if not keys:
        return {}
    data = subprocess.run(["osmium", "getid", "-i", "-", str(BUILD.parent / "raw/london.osm.pbf"), "-f", "opl"],
                          input="\n".join(keys) + "\n", capture_output=True, text=True)
    # getid exits with 1 and returns the remaining objects if an ID disappeared.
    if data.returncode and (data.returncode != 1 or data.stderr):
        raise ValueError(data.stderr.strip() or "could not read the London OSM extract")
    return {keys[row[0]]: int(row[1][1:]) for row in map(str.split, data.stdout.splitlines())}


def apply(feature, patch, kind, required, crs, boundary):
    props = patch["properties"]
    action = props["action"]
    geometry = patch["geometry"]
    tags = props.get("tags", {})
    if action not in ("update", "remove", "add"):
        raise ValueError("action must be update, remove or add")
    if not isinstance(tags, dict) or not all(k and (v is None or isinstance(v, str)) for k, v in tags.items()):
        raise ValueError("tags must contain strings or null")
    if set(tags) & {"osm_id", "osm_way_id", "other_tags", "z_order"}:
        raise ValueError("cannot change internal fields")
    if action == "add":
        if not re.fullmatch(r"local:[a-z0-9-]+", patch["id"]) or geometry is None:
            raise ValueError("add requires a local: ID and geometry")
        feature = {"type": "Feature", "properties": {"osm_id": patch["id"]}}
    elif feature is None:
        raise ValueError("target missing from this layer")
    current = feature["properties"]
    values = current.get("other_tags", {}) | current
    if not isinstance(props.get("expect", {}), dict):
        raise ValueError("expect must be a tag dictionary")
    for key, expected in props.get("expect", {}).items():
        if values.get(key) != expected:
            raise ValueError(f"expected {key}={expected!r}, found {values.get(key)!r}")
    if action == "remove":
        if tags or geometry is not None:
            raise ValueError("remove takes no tags or geometry")
        return None
    if action == "add" and not tags:
        raise ValueError("add requires tags")
    if not tags and geometry is None:
        raise ValueError("empty update")
    result = values | tags
    if required == "building":
        check_style(tags)
        listed = len((result.get("map:floors") or "").split(";"))
        if listed > float(result.get("building:levels") or listed):
            raise ValueError("map:floors lists more floors than building:levels")
        if any(key.startswith("map:shop:") for key in tags) and result.get("map:base:type", "shopfront") != "shopfront":
            raise ValueError("the map:shop: keys need map:base:type=shopfront")
        result = structure(result)
    if required and not result.get(required) and not (required == "building" and result.get("building:part")):
        raise ValueError(f"missing {required} tag")
    if kind == "Point" and result["natural"] != "tree":
        raise ValueError("trees require natural=tree")
    if required == "barrier" and result["barrier"] != "kerb":
        raise ValueError("kerbs require barrier=kerb")
    if required == "water" and result["water"] != "river":
        raise ValueError("river requires water=river")
    for key in ("width", "height", "building:levels"):
        if tags.get(key) is not None and (not re.fullmatch(r"\d+(?:\.\d+)?", tags[key]) or float(tags[key]) <= 0):
            raise ValueError(f"{key} must be a positive number without units")
    # Keep GDAL's promoted fields visible to the roads.gpkg export.
    other = current.get("other_tags", {}).copy()
    fields = {k: v for k, v in current.items() if k != "other_tags"}
    for key, value in tags.items():
        other.pop(key, None)
        if value is None:
            fields.pop(key, None)
        elif key in fields or key in ("name", required):
            fields[key] = value
        else:
            other[key] = value
    if geometry is not None:
        if crs != CRS:
            raise ValueError(f"geometry requires collection CRS {CRS}")
        geom = shape(geometry)
        if geom.geom_type not in (kind, "Multi" + kind) or (kind == "Point" and geom.geom_type != kind):
            raise ValueError(f"expected {kind} geometry")
        if geom.is_empty or not geom.is_valid or geom.has_z or not boundary.covers(geom):
            raise ValueError("expected valid 2D geometry inside the boundary")
    return {"type": "Feature", "properties": fields | {"other_tags": other},
            "geometry": geometry if geometry is not None else feature["geometry"]}


def give_name_field(path):
    """The export to roads.gpkg asks for the name, and a tiny area can have no street with one."""
    data = json.loads(path.read_text())
    if data["features"] and not any("name" in row["properties"] for row in data["features"]):
        data["features"][0]["properties"]["name"] = None
        path.write_text(json.dumps(data))


def main(root, check):
    """Apply the corrections. One for an older version of its OSM element is left out with a warning, because everybody
    downloads the newest extract. STRICT=1 and --check stop there instead."""
    strict = check or os.environ.get("STRICT") == "1"
    changes = {}
    for path in sorted(root.rglob("*.geojson")):
        if path.stem not in LAYERS and path.stem not in ("models", "districts", "furniture"):
            raise ValueError(f"{path}: unknown layer")
        collection = json.loads(path.read_text())
        if collection.get("type") != "FeatureCollection" or not isinstance(collection.get("features"), list):
            raise ValueError(f"{path}: expected FeatureCollection")
        crs = collection.get("crs", {}).get("properties", {}).get("name")
        for patch in collection["features"]:
            key = patch.get("id")
            if patch.get("type") != "Feature" or not isinstance(key, str):
                raise ValueError(f"{path}: expected Feature with string id")
            if key in changes:
                raise ValueError(f"{path}: duplicate {key} in {changes[key][0]}")
            props = patch.get("properties")
            if not isinstance(props, dict) or "geometry" not in patch or "action" not in props:
                raise ValueError(f"{path}: {key} requires geometry and properties.action")
            if not all(isinstance(props.get(k), str) and props[k].strip() for k in ("source", "reason")):
                raise ValueError(f"{path}: {key} requires source and reason")
            # A model needs no review.
            if path.stem != "models" and type(props.get("reviewed")) is not bool:
                raise ValueError(f"{path}: {key} requires reviewed")
            if props.get("action") != "add" and not re.fullmatch(r"(node|way|relation)/[1-9]\d*", key):
                raise ValueError(f"{path}: expected typed OSM id, got {key}")
            changes[key] = path, patch, crs

    named = {key for _, patch, _ in changes.values() for role in ("replaces", "on", "bridge")
             for key in patch["properties"].get(role, {})}
    current = versions({k for k in changes if not k.startswith("local:")} | named)
    boundary = None
    if any(p["geometry"] is not None for _, p, _ in changes.values()):
        geojson = subprocess.check_output(["ogr2ogr", "-f", "GeoJSON", "/vsistdout/", str(BUILD / "city.gpkg")])
        boundary = shape(json.loads(geojson)["features"][0]["geometry"]).buffer(.01)
    # A small test area leaves out most overrides. The full areas hold them all, so there a missing target is an error.
    partial = os.environ.get("AREA", "city") not in ("city", "central")
    outside = 0
    problems, stale = [], []
    about = read_area()

    def leave(path, key, geometry):
        """Leave out a change that does not fit in the area. In a piece of the big map, it has to be in the margin."""
        nonlocal outside
        outside += 1
        if about["beside"] and geometry and shape(geometry).intersects(box(*edges(about["first"], about["last"]))):
            problems.append(f"{path}: {key}: reaches beyond the margin of this piece")
    outputs = {}
    approved = 0
    preview = os.environ.get("MAP_PREVIEW")
    previewed = 0
    entries = []
    buildings = {}
    outlines = {element(f["properties"], "Polygon"): shape(f["geometry"])
                for f in json.loads((BUILD / "bridges.geojson").read_text())["features"]}
    if named:
        rows = json.loads((BUILD / "osm/buildings.geojson").read_text())["features"]
        buildings = {element(f["properties"], "Polygon"): shape(f["geometry"]) for f in rows}
        rows = json.loads((BUILD / "piers.geojson").read_text())["features"]
        sites = buildings | {element(f["properties"], "Polygon"): shape(f["geometry"]) for f in rows}
    for key, (path, patch, crs) in changes.items():
        if path.stem != "models":
            continue
        try:
            entry = models.check(patch, path.parent, crs == CRS, current)
        except models.Stale as error:
            stale.append(f"{path}: {key}: {error}")
            continue
        except (ValueError, KeyError, TypeError) as error:
            problems.append(f"{path}: {key}: {error}")
            continue
        if entry["role"] == "alone":
            entry["places"] = [place for place in entry["places"] if boundary.covers(Point(place[:2]))]
            if not entry["places"] or any(k in sites and not boundary.buffer(-.1).covers(sites[k])
                                          for k in entry["buildings"]):
                leave(path, key, patch["geometry"])
                continue
        # The clip cuts a building at the edge of a test area, so its outline no longer fits the model.
        elif not boundary.covers(shape(patch["geometry"])) or partial and not all(
                k in buildings and boundary.buffer(-.1).covers(buildings[k]) for k in entry["buildings"]) or not all(
                k in outlines and boundary.buffer(-.1).covers(outlines[k]) for k in entry.get("bridge", ())):
            leave(path, key, patch["geometry"])
            continue
        entries.append(entry | {"shown": True})
        approved += 1
    # furniture.py reads these itself, also for a finished map.
    for key, (path, patch, crs) in changes.items():
        if path.stem == "furniture":
            props, geometry = patch["properties"], patch["geometry"] or {}
            if (not key.startswith("local:") or props["action"] != "add" or props.get("kind") not in KINDS
                    or not props.get("licence") or type(props.get("osm")) is not bool or crs != CRS
                    or geometry.get("type") != "Point"):
                problems.append(f"{path}: {key}: needs a local: ID, a point in {CRS}, a licence, a kind out of "
                                f"{', '.join(KINDS)}, and osm=true or false for whether the source may go into OpenStreetMap")
    districts = []
    for key, (path, patch, crs) in changes.items():
        if path.stem != "districts":
            continue
        props = patch["properties"]
        area = shape(patch["geometry"]) if patch["geometry"] else None
        if (not key.startswith("local:") or props["action"] != "add" or props.get("tags") != {"map:wall": "stucco"}
                or crs != CRS or area is None or not area.area or not area.is_valid):
            problems.append(f"{path}: {key}: a district needs a local: ID, map:wall=stucco and a valid area in {CRS}")
            continue
        testing = preview and path.parent == root / preview and not props["reviewed"]
        approved += int(props["reviewed"])
        previewed += int(bool(testing))
        if props["reviewed"] or testing:
            districts.append({"type": "Feature", "properties": {}, "geometry": patch["geometry"]})
    here = {element(f["properties"], kind) for name, kind, _ in LAYERS.values()
            for f in json.loads((BUILD / "osm" / f"{name}.geojson").read_text())["features"]}
    for layer, (name, kind, required) in LAYERS.items():
        src = BUILD / "osm" / f"{name}.geojson"
        selected = [(k, *v) for k, v in changes.items() if v[0].stem == layer]
        if not selected:
            outputs[src] = None
            continue
        data = json.loads(src.read_text())
        rows = {element(f["properties"], kind): f for f in data["features"]}
        if len(rows) != len(data["features"]):
            raise ValueError(f"{src}: ambiguous source IDs")
        changed = False
        for key, path, patch, crs in selected:
            props = patch["properties"]
            if partial and (key not in rows if patch["geometry"] is None
                            else not boundary.covers(shape(patch["geometry"]))):
                leave(path, key, patch["geometry"])
                continue
            try:
                if props["action"] != "add":
                    if key not in current:
                        raise models.Stale("missing from the London OSM extract")
                    if type(props.get("version")) is not int:
                        raise ValueError(f"version is missing, current version is {current[key]}")
                    if props["version"] != current[key]:
                        raise models.Stale(f"check source version, current version is {current[key]}")
                    # An edit in the wrong layer still has to stop the build.
                    if key not in here:
                        outside += 1
                        continue
                updated = apply(rows.get(key), patch, kind, required, crs, boundary)
            except models.Stale as error:
                stale.append(f"{path}: {key}: {error}")
                continue
            except (ValueError, KeyError, TypeError) as error:
                problems.append(f"{path}: {key}: {error}")
                continue
            testing = preview and path.parent == root / preview and not props["reviewed"]
            if props["reviewed"] or testing:
                rows[key] = updated
                approved += int(props["reviewed"])
                previewed += int(not props["reviewed"])
                changed = True
        data["features"] = [f for f in rows.values() if f is not None]
        outputs[src] = data if changed else None

    if strict:
        problems += stale
    elif stale:
        print(f"WARNING: {len(stale)} overrides are left out, because OSM has changed since they were made\n"
              + "\n".join(stale), file=sys.stderr)
    if problems:
        raise ValueError(f"{len(problems)} overrides need attention\n" + "\n".join(problems))
    if preview and not previewed:
        raise ValueError(f"No pending overrides to preview in {preview}")
    if not check:
        for src, data in outputs.items():
            dst = BUILD / src.name
            if data is None:
                shutil.copyfile(src, dst)
            else:
                dst.write_text(json.dumps(data, separators=(",", ":"), allow_nan=False))
        give_name_field(BUILD / "ways.geojson")
        models.ENTRIES.write_text(json.dumps(entries))
        (BUILD / "districts.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": districts}))
    print(f"Overrides: {approved} approved, {len(changes) - approved - outside - len(stale)} pending"
          + (f", {outside} outside the area" if outside else ""))
    if previewed:
        print(f"Preview: {previewed} pending changes from {preview}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="validate without writing build files")
    main(Path("overrides"), parser.parse_args().check)
