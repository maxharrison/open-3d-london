"""Measure building heights from LiDAR, as evidence for height overrides."""

import argparse
import csv
import os
import re

import shapely as s

from building_styles import number
from lidar import DSM, Lidar
from objects import element, estimator, footprints, only_floors
from scenery import cover, features


def entry(row, outline, part, fallback=None):
    polygon, tags, _, height, _ = row
    if tags.get("height", "").startswith("-"):
        height, how = 0, None  # Below-ground parts cover the outline but are not drawn.
    elif height:
        how = "OSM tags"
    else:
        height, how = fallback
    return {"id": element(tags), "tags": tags, "geom": polygon, "part": part,
            "height": height, "how": how, "parts": [], "outline": outline}


def correct(b, surveyed, row, *around):
    """Take over what the survey knows better than OSM."""
    found = surveyed(row, *around)
    if found is not row:
        b["height"], b["how"] = found[3], "LiDAR p90, because OSM has no height or too few floors"
    return found


def load():
    """Footprints the generator draws, with the height it uses for each. A
    multipolygon gives one entry per polygon, as the generator draws them."""
    outlines, children, detached = footprints(features("buildings"))
    areas = [(cover(tags), g) for tags, g in features("areas")]
    lidar = Lidar() if os.path.exists(DSM) else None
    missing, counted, surveyed = estimator(outlines, [g for kind, g in areas if kind == "garden"],
                                 [g for kind, g in areas if kind == "construction"], lidar)
    buildings = []
    for row, rows in zip(outlines, children):
        if only_floors(row[1]) and not rows:
            height, how = counted(row[0], row[2] + number(row[1].get("roof:levels")))
            b = entry((*row[:3], 0, row[4]), row[0], False, (height, how))
        else:
            b = entry(row, row[0], False, row[3] or missing(row[0], parts=rows))
        whole = correct(b, surveyed, (*row[:3], b["height"], row[4]), rows)
        b["parts"] = [entry(part, row[0], True, (whole[3], "height of the outline below")) for part in rows]
        for child, part in zip(b["parts"], rows):
            correct(child, surveyed, part, rows, whole)
        buildings += [b, *b["parts"]]
    for row in detached:
        b = entry(row, row[0], True, row[3] or missing(row[0], outline=False))
        correct(b, surveyed, (*row[:3], b["height"], row[4]))
        buildings.append(b)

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


if __name__ == "__main__":
    main()
