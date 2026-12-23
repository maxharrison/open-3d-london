"""Compare the TfL Cycling Infrastructure Database (CID) with the OSM street extract.

CID was surveyed in 2017 to 2019. Schemes built since then, such as Bank and the
St Paul's gyratory, differ from it. Use the output as evidence to check, not as truth.
Powered by TfL Open Data. Contains OS data © Crown copyright and database rights 2016
and Geomni UK Map data © and database rights [2019]. See overrides/README.md.
"""

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

from shapely import STRtree
from shapely.geometry import Point, shape
from shapely.ops import unary_union

import grid  # Sets up the conversion.

RAW = Path("data/raw/tfl-cid")
BUILD = Path("data/build")
URL = "https://cycling.data.tfl.gov.uk/CyclingInfrastructure/data/"
CID = ["lines/cycle_lane_track", "lines/crossing", "lines/advanced_stop_line", "lines/restricted_route",
       "points/signal", "points/traffic_calming", "points/restricted_point"]
FLAGS = {
    "CLT_CARR": "on carriageway", "CLT_SEGREG": "segregated", "CLT_STEPP": "stepped",
    "CLT_PARSEG": "part segregated", "CLT_SHARED": "shared", "CLT_MANDAT": "mandatory",
    "CLT_ADVIS": "advisory", "CLT_PRIORI": "priority", "CLT_CONTRA": "contraflow",
    "CLT_BIDIRE": "two-way", "CLT_CBYPAS": "cycle bypass", "CLT_BBYPAS": "bus stop bypass",
    "CLT_PARKR": "park route", "CLT_WATERR": "waterside", "CLT_PTIME": "part time",
    "CRS_SIGNAL": "signalled", "CRS_SEGREG": "segregated", "CRS_CYGAP": "cycle gap",
    "CRS_PEDEST": "pedestrian only", "CRS_LEVEL": "level crossing",
    "ASL_FDR": "feeder", "ASL_FDRLFT": "feeder left", "ASL_FDCENT": "feeder centre",
    "ASL_FDRIGH": "feeder right", "ASL_SHARED": "shared",
    "RES_PEDEST": "no cycling", "RES_BRIDGE": "bridge", "RES_TUNNEL": "tunnel", "RES_STEPS": "steps",
    "RES_LIFT": "lift",
    "SIG_HEAD": "cycle signal", "SIG_SEPARA": "separate stage", "SIG_EARLY": "early release",
    "SIG_TWOSTG": "two-stage turn", "SIG_GATE": "gate",
    "TRF_RAISED": "raised table", "TRF_ENTRY": "side road entry", "TRF_CUSHI": "cushion",
    "TRF_HUMP": "hump", "TRF_SINUSO": "sinusoidal hump", "TRF_BARIER": "barrier",
    "TRF_NAROW": "narrowing", "TRF_CALM": "other calming",
}
VALUES = {"CLT_ACCESS": "hours", "CLT_COLOUR": "colour", "ASL_COLOUR": "colour", "RES_CLOSED": "closed"}
LANE = {"lane", "track", "opposite_lane", "opposite_track", "share_busway", "separate"}
TRACK = {"track", "opposite_track", "separate"}
MARKED = ("CLT_SEGREG", "CLT_STEPP", "CLT_PARSEG", "CLT_MANDAT", "CLT_ADVIS")
OPPOSITE = {"opposite", "opposite_lane", "opposite_track"}
ROADS = {"trunk", "trunk_link", "primary", "primary_link", "secondary", "secondary_link", "tertiary",
         "tertiary_link", "residential", "unclassified", "living_street", "service", "pedestrian"}
NEAR = 10


def fetch():
    """Download CID once and clip it to the City in British National Grid."""
    (RAW / "clipped").mkdir(parents=True, exist_ok=True)
    for name in CID:
        raw = RAW / (Path(name).name + ".json")
        city = RAW / "clipped" / (Path(name).name + ".geojson")
        if not raw.exists():
            subprocess.run(["curl", "-fsSL", "--remove-on-error", "-o", raw, URL + name + ".json"], check=True)
        if not city.exists():
            subprocess.run(["ogr2ogr", "-f", "GeoJSON", "-t_srs", "EPSG:27700", "-clipdst", BUILD / "city.gpkg",
                            city, raw], check=True)


def load_cid():
    rows = []
    for name in CID:
        layer = Path(name).name
        for f in json.loads((RAW / "clipped" / (layer + ".geojson")).read_text())["features"]:
            rows.append({"layer": layer, "props": f["properties"], "geom": shape(f["geometry"])})
    return rows


def tags(props):
    return {k: v for k, v in (props.get("other_tags") or {}).items()} | {
        k: v for k, v in props.items() if k not in ("other_tags", "z_order") and v is not None}


def load_ways():
    return [{"id": "way/" + f["properties"]["osm_id"], "tags": tags(f["properties"]), "geom": shape(f["geometry"])}
            for f in json.loads((BUILD / "osm/ways.geojson").read_text())["features"]]


def load_nodes():
    # The street layers keep only ways, so read crossing, signal, calming and barrier nodes here.
    where = ("highway IN ('crossing','traffic_signals') OR barrier IS NOT NULL "
             "OR other_tags LIKE '%traffic_calming%' OR other_tags LIKE '%crossing%'")
    geojson = subprocess.check_output(["ogr2ogr", "-f", "GeoJSON", "-oo", "TAGS_FORMAT=JSON", "-t_srs", "EPSG:27700",
                                       "-clipdst", BUILD / "city.gpkg", "/vsistdout/", BUILD / "centre.osm.pbf",
                                       "points", "-where", where])
    return [{"id": "node/" + f["properties"]["osm_id"], "tags": tags(f["properties"]), "geom": shape(f["geometry"])}
            for f in json.loads(geojson)["features"]]


def describe(row):
    p = row["props"]
    words = [label for key, label in FLAGS.items() if p.get(key) == "TRUE"]
    words += [f"{label} {p[key].strip()}" for key, label in VALUES.items() if p.get(key) and p[key] != "NONE"]
    return ", ".join(words) or "-"


def cycle(t, values):
    return any(v in values for k, v in t.items() if k == "cycleway" or (k.startswith("cycleway:") and k.count(":") == 1))


def osm_summary(t):
    keep = ("highway", "name", "oneway", "oneway:bicycle", "bicycle", "crossing", "traffic_calming", "barrier")
    return " ".join(f"{k}={v}" for k, v in t.items() if k in keep or (k.startswith("cycleway") and k.count(":") <= 1))


def near(tree, items, geom, distance, test=lambda t: True):
    return [items[i] for i in tree.query(geom, "dwithin", distance) if test(items[i]["tags"])]


def mismatches(cid, ways, nodes):
    """Return rows where CID and OSM disagree. Each row names the nearest OSM element to check."""
    way_tree = STRtree([w["geom"] for w in ways])
    node_tree = STRtree([n["geom"] for n in nodes])
    is_road = lambda t: t.get("highway") in ROADS
    is_track = lambda t: (t.get("highway") == "cycleway" or cycle(t, TRACK)
                          or (t.get("highway") in ("footway", "path", "pedestrian")
                              and t.get("bicycle") in ("designated", "yes")))
    is_lane = lambda t: is_track(t) or cycle(t, LANE) or t.get("highway") == "busway"

    def coverage(geom, test):
        found = near(way_tree, ways, geom, NEAR, test)
        if not found:
            return 0, None
        cover = geom.intersection(unary_union([w["geom"] for w in found]).buffer(NEAR)).length / max(geom.length, 1)
        return cover, max(found, key=lambda w: w["geom"].buffer(NEAR).intersection(geom).length)

    def nearest(geom, test=lambda t: True, items=ways, tree=way_tree):
        found = near(tree, items, geom, 30, test)
        return min(found, key=lambda o: o["geom"].distance(geom)) if found else None

    out = []

    def add(check, row, osm, detail):
        p = row["props"]
        c = row["geom"].representative_point() if row["geom"].geom_type != "Point" else row["geom"]
        out.append({"check": check, "cid_layer": row["layer"], "cid_id": p["FEATURE_ID"], "survey_date": p["SVDATE"],
                    "easting": round(c.x), "northing": round(c.y), "osm": osm["id"] if osm else "",
                    "osm_tags": osm_summary(osm["tags"]) if osm else "", "cid": describe(row), "detail": detail,
                    "geom": row["geom"]})

    for row in cid:
        p, geom = row["props"], row["geom"]
        if row["layer"] == "cycle_lane_track" and geom.length >= 10:
            lane, osm = coverage(geom, is_lane)
            if p["CLT_SHARED"] == "TRUE" and p["CLT_SEGREG"] != "TRUE":
                continue  # Shared bus lanes and footways have no reliable OSM equivalent.
            if p["CLT_CONTRA"] == "TRUE" and "TRUE" not in (p[k] for k in MARKED):
                # An unmarked contraflow is a cycling exemption, not a lane.
                road = coverage(geom, is_road)[1]
                t = road["tags"] if road else {}
                if t.get("oneway") in ("yes", "-1") and t.get("oneway:bicycle") != "no" and not cycle(t, OPPOSITE):
                    add("cid_contraflow_osm_oneway", row, road, "CID records two-way cycling, OSM a one-way street")
                continue
            if lane < .5:
                road = nearest(geom, is_road) if p["CLT_CARR"] == "TRUE" else nearest(geom)
                add("cid_lane_missing_in_osm", row, road,
                    f"{lane:.0%} of {geom.length:.0f} m has an OSM cycleway within {NEAR} m")
            elif p["CLT_SEGREG"] == "TRUE" and coverage(geom, is_track)[0] < .5:
                add("cid_track_osm_lane", row, osm, "CID records a segregated track, OSM only a lane")
        elif row["layer"] == "crossing":
            found = near(node_tree, nodes, geom, 15, lambda t: t.get("highway") in ("crossing", "traffic_signals")
                         or "crossing" in t)
            signals = [n for n in found if n["tags"].get("highway") == "traffic_signals"
                       or n["tags"].get("crossing") == "traffic_signals" or n["tags"].get("crossing:signals") == "yes"]
            if not found:
                add("cid_crossing_missing_in_osm", row, nearest(geom, is_road), "no OSM crossing node within 15 m")
            elif p["CRS_SIGNAL"] == "TRUE" and not signals:
                add("cid_signal_crossing_osm_unsignalled", row, min(found, key=lambda n: n["geom"].distance(geom)),
                    "CID crossing is signalled, OSM crossing nodes within 15 m are not")
        elif row["layer"] == "signal":
            if not near(node_tree, nodes, geom, 20, lambda t: t.get("highway") == "traffic_signals"
                        or t.get("crossing") == "traffic_signals"):
                add("cid_signal_missing_in_osm", row, nearest(geom, is_road), "no OSM traffic signals within 20 m")
        elif row["layer"] == "traffic_calming":
            if any(p.get(k) == "TRUE" for k in ("TRF_RAISED", "TRF_HUMP", "TRF_SINUSO", "TRF_CUSHI")):
                calming = lambda t: "traffic_calming" in t
                if not near(node_tree, nodes, geom, NEAR, calming) and not near(way_tree, ways, geom, NEAR, calming):
                    add("cid_calming_missing_in_osm", row, nearest(geom, is_road),
                        f"no OSM traffic_calming within {NEAR} m")
            if p.get("TRF_BARIER") == "TRUE" and not near(node_tree, nodes, geom, NEAR, lambda t: "barrier" in t):
                add("cid_barrier_missing_in_osm", row, nearest(geom, is_road), f"no OSM barrier within {NEAR} m")
        elif row["layer"] == "restricted_route" and p["RES_PEDEST"] == "TRUE":
            for way in near(way_tree, ways, geom, 3, lambda t: t.get("bicycle") in ("yes", "designated", "permissive")):
                if geom.intersection(way["geom"].buffer(3)).length > 10:
                    add("cid_no_cycling_osm_allows", row, way, f"OSM bicycle={way['tags']['bicycle']}")

    # Report OSM cycle lanes on roads where CID has nothing, since these can be newer schemes or tag errors.
    lanes = unary_union([r["geom"] for r in cid if r["layer"] == "cycle_lane_track"]).buffer(NEAR)
    for way in ways:
        t = way["tags"]
        if is_road(t) and cycle(t, LANE - {"separate"}) and way["geom"].length >= 20:
            cover = way["geom"].intersection(lanes).length / way["geom"].length
            if cover < .3:
                c = way["geom"].interpolate(.5, normalized=True)
                out.append({"check": "osm_lane_missing_in_cid", "cid_layer": "", "cid_id": "", "survey_date": "",
                            "easting": round(c.x), "northing": round(c.y), "osm": way["id"],
                            "osm_tags": osm_summary(t), "cid": "",
                            "detail": f"{cover:.0%} of {way['geom'].length:.0f} m has a CID lane within {NEAR} m",
                            "geom": way["geom"]})
    return out


def show(rows, origin, ways):
    named = [w for w in ways if w["tags"].get("name") and w["tags"].get("highway") in ROADS]
    tree = STRtree([w["geom"] for w in named])
    for d, row in sorted(((row["geom"].distance(origin), row) for row in rows), key=lambda x: x[0]):
        p = row["props"]
        street = named[tree.nearest(row["geom"])]["tags"]["name"]
        print(f"{d:6.1f} m  {row['layer']:<18} {p['FEATURE_ID']:<10} {p['SVDATE']}  {street:<22} {describe(row)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("point", nargs="*", type=float, metavar="E N [radius]",
                        help="easting, northing and radius in metres (default 50); only the radius with --way")
    parser.add_argument("--way", help="OSM way ID; list CID features along it and flag mismatches")
    parser.add_argument("--report", nargs="?", const=RAW / "mismatches.csv", type=Path,
                        help="write City-wide mismatches to a CSV (default %(const)s)")
    args = parser.parse_args()
    if len(args.point) not in ((0, 1) if args.way or args.report else (2, 3)):
        parser.error("give E N [radius], --way ID [radius] or --report")
    radius = args.point[-1] if len(args.point) in (1, 3) else 50
    fetch()
    cid = load_cid()
    print("CID surveyed 2017 to 2019. Powered by TfL Open Data.", file=sys.stderr)

    ways = load_ways()
    if not args.way and not args.report:
        origin = Point(args.point[0], args.point[1])
        show([r for r in cid if r["geom"].distance(origin) <= radius], origin, ways)
        return
    found = mismatches(cid, ways, load_nodes())
    if args.way:
        way = next((w for w in ways if w["id"] == "way/" + args.way.removeprefix("way/")), None)
        if way is None:
            sys.exit(f"way {args.way} is not in {BUILD / 'osm/ways.geojson'}")
        print(f"{way['id']}  {osm_summary(way['tags'])}")
        print(f"\nCID within {radius:g} m of the way:")
        show([r for r in cid if r["geom"].distance(way["geom"]) <= radius], way["geom"], ways)
        print("\nLikely mismatches:")
        for m in found:
            if m["osm"] == way["id"] or m["geom"].distance(way["geom"]) <= NEAR:
                cid_text = f"CID {m['cid_id']} {m['survey_date']} ({m['cid']}); " if m["cid_id"] else ""
                print(f"  {m['check']}: {cid_text}{m['osm'] or '-'}; {m['detail']}")
        return
    with args.report.open("w", newline="") as f:
        writer = csv.DictWriter(f, [k for k in found[0] if k != "geom"] if found else ["check"], extrasaction="ignore")
        writer.writeheader()
        writer.writerows(sorted(found, key=lambda m: (m["check"], m["easting"], m["northing"])))
    counts = {}
    for m in found:
        counts[m["check"]] = counts.get(m["check"], 0) + 1
    for check, n in sorted(counts.items()):
        print(f"{n:4} {check}")
    print(f"Wrote {len(found)} rows to {args.report}")


if __name__ == "__main__":
    main()
