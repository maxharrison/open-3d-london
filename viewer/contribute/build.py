"""Build the data of the contribution map from an existing set of tiles and its OSM extract."""

import argparse
import base64
import gzip
import hashlib
import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import shapely
from shapely.geometry import shape

OUT = Path("out")
CELL = 768


def read_call(path):
    return json.loads(path.read_text().split("(", 1)[1].rsplit(")", 1)[0])


def write_call(path, value):
    path.write_text(f"document.currentScript.catalog({json.dumps(value, separators=(',', ':'))})\n")


def model_entries():
    entries = {}
    for path in sorted(Path("overrides/places").glob("*/models.geojson")):
        for feature in json.loads(path.read_text())["features"]:
            props = feature["properties"]
            if "file" not in props:
                continue
            name = feature["id"].removeprefix("local:model-")
            copies = len(props.get("places", []))
            for key in [f"{name}-{i + 1}" for i in range(copies)] if copies > 1 else [name]:
                entries[key] = path, props
    return entries


def authors():
    history = subprocess.check_output(
        ["git", "log", "--reverse", "--diff-filter=A", "--format=@%an%x09%ae", "--name-only", "--",
         "overrides/places"], text=True
    )
    found = {}
    for line in history.splitlines():
        if line.startswith("@"):
            name, email = line[1:].split("\t")
            login = re.fullmatch(r"(?:\d+\+)?([\w-]+)@users\.noreply\.github\.com", email)
        elif line:
            found.setdefault(Path(line), [name, login[1] if login else None])
    return found


def models(origin):
    entries = model_entries()
    credited = authors()
    catalog, replacements = {}, defaultdict(list)
    for name, file, x, height, z, *_ in read_call(OUT / "tiles/models.js"):
        label = name.replace("-", " ").capitalize()
        item = {"name": label, "point": [origin[0] + x, origin[1] - z], "height": height, "ids": []}
        replaced = []
        if name in entries:
            path, props = entries[name]
            packed = read_call(OUT / "tiles" / f"{file}.js")
            digest = hashlib.sha256(gzip.decompress(base64.b64decode(packed))).hexdigest()
            if digest == props["sha256"]:
                asset = path.parent / props["file"]
                replaced = list(props.get("replaces", {}) | props.get("bridge", {}))
                item.update(ids=replaced or list(props.get("on", {})),
                            credit=credited.get(asset.with_suffix(".py")) or credited.get(asset),
                            source=path.as_posix(), reference=props.get("source"), photos=props.get("photos", []))
        catalog[name] = item
        for key in replaced:
            replacements[key].append(name)
    return catalog, replacements


def packed(index):
    """The houses in packs, and those that are only rows of the tiles, as far as the map has them."""
    cells, credited, found = {(x, y) for x, y, *_ in index["cells"]}, authors(), {}
    for path in sorted(Path("overrides/places").glob("*/houses.json")) if "packs" in index else ():
        for house in json.loads(path.read_text())["houses"]:
            x, y = house["origin"]
            if ((x - index["origin"][0]) // CELL, (index["origin"][1] - y) // CELL) in cells:
                asset = path.parent / (house["model"] or "models/fronts.json")
                found[house["key"]] = {"name": house["name"] or house["key"], "point": [x, y], "height": house["base"], "ids": [house["id"]],
                                       "credit": credited.get(asset.with_suffix(".py")) or credited.get(asset), "source": path.as_posix(),
                                       "reference": "Read from the listed photos", "photos": house["photos"]}
    return found


def issue_states(path):
    states = {}
    if path is None:
        return states
    for issue in json.loads(path.read_text()):
        fields = dict(re.findall(r"^### ([^\n]+)\n+([^\n]+)", issue["body"], re.M))
        key = fields.get("OpenStreetMap ID", "").strip()
        match = re.fullmatch(r"(?:https://(?:www\.)?openstreetmap\.org/)?((?:way|relation)/\d+)/?", key)
        who = fields.get("Who will model it?", "").strip()
        assigned = bool(issue.get("assignees"))
        if not match or (not assigned and who not in {"I will", "I only suggest it"}):
            continue
        state = "in-progress" if assigned or who == "I will" else "requested"
        key = match[1]
        if key not in states or state == "in-progress":
            states[key] = [state, issue["url"]]
    return states


def footprints(osm, config):
    command = ["ogr2ogr", "-f", "GeoJSON", "-oo", f"CONFIG_FILE={config}", "-oo", "TAGS_FORMAT=JSON",
               "-t_srs", "EPSG:27700", "-lco", "COORDINATE_PRECISION=2", "-select",
               "osm_id,osm_way_id,name,building,other_tags", "-where",
               """building IS NOT NULL OR other_tags LIKE '%"building:part"%'""",
               "/vsistdout/", str(osm), "multipolygons"]
    with subprocess.Popen(command, stdout=subprocess.PIPE, text=True) as process:
        for line in process.stdout:
            if line.startswith(('{ "type": "Feature"', '{"type":"Feature"')):
                yield json.loads(line.rstrip().removesuffix(","))
        if process.wait():
            raise subprocess.CalledProcessError(process.returncode, command)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--issues", type=Path, help="An open-issue snapshot from gh issue list")
    parser.add_argument("--osm", type=Path, default=Path("data/raw/london.osm.pbf"),
                        help="The OSM extract used to build the tiles")
    args = parser.parse_args()
    with TemporaryDirectory(dir=OUT, prefix=".contribute-") as staging:
        build(args, Path(staging))


def build(args, destination):
    index = read_call(OUT / "tiles/index.js")
    origin = index["origin"]
    cells = {(x, y): [] for x, y, *_ in index["cells"]}
    catalog, replacements = models(origin)
    for name, item in packed(index).items():
        catalog[name] = item
        replacements[item["ids"][0]].append(name)
    states = issue_states(args.issues)
    labels = {}
    config = destination / "osmconf.ini"
    gdal = Path(subprocess.check_output(["gdal-config", "--datadir"], text=True).strip())
    config.write_text(re.sub(r"^(closed_ways_are_polygons=.*)$", r"\1,building:part",
                             (gdal / "osmconf.ini").read_text(), flags=re.M))
    count = 0
    for feature in footprints(args.osm, config):
        props = feature["properties"]
        key = f"way/{props['osm_way_id']}" if props.get("osm_way_id") else f"relation/{props['osm_id']}"
        named = replacements.get(key, [])
        if not props.get("building") and not named and key not in states:
            continue
        polygons = shape(feature["geometry"])
        if polygons.is_empty:
            continue
        point = polygons.representative_point()
        x, y = round(point.x, 1), round(point.y, 1)
        if ((x - origin[0]) // CELL, (origin[1] - y) // CELL) not in cells:
            continue
        west, south, east, north = polygons.bounds
        coords = shapely.get_parts(polygons.simplify(.15))
        rings = [[[round(v, 2) for xy in ring.coords for v in xy] for ring in (p.exterior, *p.interiors)] for p in coords]
        tags = props.get("other_tags") or {}
        address = " ".join(filter(None, (tags.get("addr:housenumber"), tags.get("addr:street"))))
        label = props.get("name") or address
        if props.get("name"):
            for name in named:
                labels.setdefault(name, props["name"])
        row = [key, label, x, y, rings, named]
        count += 1
        for col in range(int((west - origin[0]) // CELL), int((east - origin[0]) // CELL) + 1):
            for line in range(int((origin[1] - north) // CELL), int((origin[1] - south) // CELL) + 1):
                if (col, line) in cells:
                    cells[col, line].append(row)

    at_place = defaultdict(list)
    for key, item in catalog.items():
        item["name"] = labels.get(key, item["name"])
        if item["ids"]:
            at_place[item["source"], *item["point"]].append(key)
    for item in catalog.values():
        if item["ids"] or "source" not in item:
            continue
        # A model file can supply just a dome or roof at the same anchor as the building it belongs to.
        parents = at_place.get((item["source"], *item["point"]), [])
        if len(parents) == 1:
            item["parent"] = parents[0]
            item["name"] = catalog[parents[0]]["name"]
    for (x, y), rows in cells.items():
        write_call(destination / f"{x}_{y}.js", rows)
    cell_names = {f"{x}_{y}" for x, y in cells}
    write_call(destination / "index.js", {"origin": origin, "size": index["size"],
                                         "footprints": count, "cells": sorted(cell_names), "models": catalog,
                                         "issues": states, "issueSnapshot": args.issues is not None})
    config.unlink()
    # Replace files so that a packaged site keeps its existing hard links.
    published = OUT / "contribute"
    published.mkdir(exist_ok=True)
    for path in sorted(destination.iterdir(), key=lambda path: path.name == "index.js"):
        path.replace(published / path.name)
    for path in published.glob("[0-9]*_[0-9]*.js"):
        if path.stem not in cell_names:
            path.unlink()
    print(f"Contribution map: {count:,} OSM footprints and {len(catalog):,} model entries.")


if __name__ == "__main__":
    main()
