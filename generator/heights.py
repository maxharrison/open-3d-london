"""Measure building heights from LiDAR, as evidence for height overrides."""

import argparse
import csv
import re

import os

import numpy as np
import shapely as s
from scipy.spatial import cKDTree

from lidar import DSM, Lidar
from objects import demolished, estimate, number, structure
from scenery import cover, features

FLOOR = 3.4


def element(tags):
    return f"way/{tags['osm_way_id']}" if tags.get("osm_way_id") else f"relation/{tags['osm_id']}"


def load():
    """Footprints the generator draws, with the height it uses for each."""
    buildings = []
    for tags, geom in features("buildings"):
        tags = structure(tags)
        is_part = tags.get("building:part") not in (None, "no")
        kind = tags.get("building:part") if is_part else tags.get("building")
        if kind in (None, "no", "construction") or tags.get("location") == "underground" or demolished(tags):
            continue
        if kind == "roof" and not is_part:
            continue
        height = number(tags.get("height")) or number(tags.get("building:levels")) * FLOOR
        clearance = number(tags.get("min_height")) or number(tags.get("building:min_level")) * FLOOR
        if height <= clearance:
            is_part = False
        if not is_part and not tags.get("building"):
            continue
        buildings.append({"id": element(tags), "tags": tags, "geom": geom.buffer(0), "part": is_part,
                          "height": height, "how": "OSM tags" if height else None, "parts": [],
                          "outline": geom.buffer(0)})

    # Match objects.py: parts inside an outline, and outline estimates from LiDAR or the 7 nearest known outlines.
    outlines = [b for b in buildings if not b["part"]]
    index = s.STRtree([b["geom"] for b in outlines])
    for b in buildings:
        if b["part"]:
            overlap = [(b["geom"].intersection(outlines[i]["geom"]).area, i) for i in index.query(b["geom"])]
            area, parent = max(overlap, default=(0, None))
            if area >= .9 * b["geom"].area:
                outlines[parent]["parts"].append(b)
                b["outline"] = outlines[parent]["geom"]
    known = [b for b in outlines if b["height"]]
    nearby = cKDTree(s.get_coordinates(s.centroid([b["geom"] for b in known])))
    heights = np.array([b["height"] for b in known])
    areas = [(cover(tags), g) for tags, g in features("areas")]
    gardens = s.STRtree([g for kind, g in areas if kind == "garden"])
    sites = s.STRtree([g for kind, g in areas if kind == "construction"])
    lidar = Lidar() if os.path.exists(DSM) else None
    for b in outlines:
        if not b["height"]:
            area = b["geom"].area
            if area < 40 or (area < 200 and gardens.query(b["geom"].centroid, predicate="within").size):
                b["height"], b["how"] = 3.5, "default for a small building"
            else:
                b["height"] = estimate(b["geom"], nearby, heights, sites, lidar)
                b["how"] = "LiDAR p90, or the median of the 7 nearest outlines with heights"

    # LiDAR sees only the top surface, so measure each height where nothing taller is drawn above it.
    for b in buildings:
        b["drawn"] = b["geom"].difference(s.union_all([p["geom"] for p in b["parts"]])) if b["parts"] else b["geom"]
    drawn = [b for b in buildings if b["height"]]
    index = s.STRtree([b["drawn"] for b in drawn])
    for b in buildings:
        taller = [drawn[i]["drawn"] for i in index.query(b["drawn"]) if drawn[i]["height"] > b["height"] + 1]
        b["visible"] = b["drawn"].difference(s.union_all(taller)) if taller else b["drawn"]
    return buildings


def suggest(m):
    if m["pixels"] < 20:
        return m["max"], "small footprint, so the highest return is the likely top"
    if m["max"] - m["p98"] > 10 and m["p98"] - m["median"] < 5:
        return m["p98"], "98th percentile of the roof; the maximum is a thin spire, mast or crane"
    if m["p98"] - m["median"] > 10:
        return m["p98"], "98th percentile, but the roof varies a lot; consider building:part polygons"
    return m["p98"], "98th percentile of the roof, which ignores isolated returns"


def show(b, lidar):
    tags = b["tags"]
    print(f"{b['id']}  {tags.get('name') or '(no name)'}  {'building:part' if b['part'] else 'building'}="
          f"{tags.get('building:part') if b['part'] else tags.get('building')}")
    for key in ("height", "min_height", "building:levels", "roof:levels", "roof:shape"):
        print(f"  {key}: {tags.get(key, '-')}")
    print(f"  generator height: {b['height']:.1f} m ({b['how']})" if b["height"] else
          "  generator height: none, so the part is not drawn")
    if b["visible"].symmetric_difference(b["geom"]).area > 1:
        report(lidar.measure(b["geom"], outline=b["outline"]), "whole footprint", advise=False)
        if b["parts"]:
            print(f"  {len(b['parts'])} mapped parts; the generator uses the outline height only outside them")
        m = lidar.measure(b["visible"], outline=b["outline"])
        report(m, "where this height is drawn and nothing taller covers it") if m else print(
            "  nothing is left to measure: mapped parts or taller parts cover the footprint")
    else:
        report(lidar.measure(b["geom"], outline=b["outline"]), "footprint")
    measured = [(lidar.measure(p["visible"], outline=b["geom"]), p) for p in b["parts"]]
    measured = sorted(((m, p) for m, p in measured if m), key=lambda mp: -mp[0]["max"])
    if measured:
        print("  tallest visible parts by LiDAR maximum (height used, then LiDAR p98 and max):")
    for m, p in measured[:10]:
        print(f"    {p['id']:<18} {p['height']:6.1f} {m['p98']:6.1f} {m['max']:6.1f}  {p['tags'].get('name') or ''}")
    if len(measured) > 10:
        print(f"    {len(measured) - 10} more; query a part by ID or point for details")


def report(m, label, advise=True):
    if m is None:
        print(f"  LiDAR ({label}): no data")
        return
    edge = "1 m inside the edges" if m["shrunk"] else "whole area, too small to shrink"
    print(f"  LiDAR ({label}, {edge}): median {m['median']:.1f}, p90 {m['p90']:.1f}, p98 {m['p98']:.1f}, "
          f"max {m['max']:.1f} m above ground {m['ground']:.1f} m ODN, {m['pixels']} pixels")
    if advise:
        height, reason = suggest(m)
        print(f"  suggested height: {height:.1f} ({reason})")


def target(text, buildings):
    text = " ".join(text).split()
    match = re.fullmatch(r"(way|relation|w|r)/?(\d+)", text[0]) if len(text) == 1 else None
    if match:
        key = {"w": "way", "r": "relation"}.get(match[1], match[1]) + "/" + match[2]
        found = [b for b in buildings if b["id"] == key]
        if not found:
            raise SystemExit(f"{key} is not a drawn building or part in data/build/buildings.geojson")
        return None, found
    point = s.Point(map(float, text))
    return point, sorted((b for b in buildings if b["geom"].contains(point)), key=lambda b: b["geom"].area)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="*", help="way/<id>, relation/<id>, or easting northing")
    parser.add_argument("--all", metavar="CSV", help="write every building and part to this CSV")
    parser.add_argument("--bbox", nargs=4, type=float, metavar=("W", "S", "E", "N"), help="limit --all to a box")
    args = parser.parse_args()
    if bool(args.target) == bool(args.all):
        parser.error("give a target or --all")
    buildings, lidar = load(), Lidar()

    if args.target:
        point, found = target(args.target, buildings)
        if point:
            print(f"point {point.x:.0f} {point.y:.0f}, inside {len(found)} drawn buildings or parts")
            report(lidar.measure(point.buffer(2), shrink=0), "2 m radius")
        for b in found:
            show(b, lidar)
        return

    area = s.box(*args.bbox) if args.bbox else None
    rows = []
    for b in buildings:
        if not b["height"] or (area and not area.intersects(b["geom"])):
            continue
        m = lidar.measure(b["visible"], outline=b["outline"])
        if m is None:
            continue
        rows.append([b["id"], b["tags"].get("name") or "", b["tags"].get("height") or "", round(b["height"], 1),
                     round(m["p90"], 1), round(m["p98"], 1), round(m["max"], 1),
                     round(m["p98"] - b["height"], 1), m["pixels"]])
    rows.sort(key=lambda row: -abs(row[7]))
    with open(args.all, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["id", "name", "osm_height", "used_height", "lidar_p90", "lidar_p98", "lidar_max",
                         "difference", "pixels"])
        writer.writerows(rows)
    print(f"{len(rows)} buildings and parts written to {args.all}")


main()
