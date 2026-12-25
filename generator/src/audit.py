"""List each OSM feature type as drawn, partly drawn or missing, with counts. Run it after scripts/build.sh."""

import json
import subprocess
from collections import Counter, defaultdict
from itertools import chain

import numpy as np
import shapely as s

import grid  # Sets up the conversion.
from cells import CELL, ORIGIN, OUT, TILE, edges, index, listed, load, read_area
from check import read
from objects import demolished, footprints
from scenery import features
from streets import Network, ROADS, surfaces

# Keys for things you can see, most telling first. A list limits a key that mostly names businesses or uses of land.
SEEN = {
    "building": None, "building:part": None, "area:highway": None, "highway": None, "railway": None, "natural": None,
    "landuse": ("allotments", "basin", "brownfield", "cemetery", "construction", "farmland", "flowerbed", "forest",
                "grass", "greenfield", "greenhouse_horticulture", "meadow", "orchard", "plant_nursery",
                "recreation_ground", "village_green"),
    "leisure": ("bandstand", "bleachers", "dog_park", "firepit", "fitness_station", "garden", "marina",
                "nature_reserve", "outdoor_seating", "park", "picnic_table", "pitch", "playground", "slipway",
                "swimming_pool", "track"),
    "amenity": ("atm", "bbq", "bench", "bicycle_parking", "bicycle_rental", "bicycle_repair_station",
                "charging_station", "clock", "courtyard", "drinking_water", "fountain", "grave_yard", "grit_bin",
                "motorcycle_parking", "parcel_locker", "parking", "parking_space", "post_box", "recycling", "shelter",
                "table", "taxi", "telephone", "toilets", "vending_machine", "waste_basket", "waste_disposal",
                "water_point", "watering_place"),
    "man_made": None, "barrier": None, "historic": None, "tourism": ("artwork", "information", "viewpoint"),
    "waterway": None, "power": None, "traffic_calming": None, "public_transport": ("platform", "shelter"),
    "emergency": ("fire_hydrant", "life_ring", "phone"), "entrance": None, "advertising": None, "playground": None,
    "place": ("square", "island", "islet"),
}
# Values of the open keys that are planned, gone, below ground, or only a line or label for something mapped elsewhere.
UNSEEN = {
    "building": ("no",), "building:part": ("no",), "entrance": ("no",), "barrier": ("no", "entrance"),
    "highway": ("corridor", "proposed", "construction", "no", "motorway_junction", "milestone"),
    "railway": ("abandoned", "construction", "disused", "facility", "halt", "junction", "miniature", "milestone",
                "platform_edge", "proposed", "railway_crossing", "razed", "station", "stop", "subway", "tram_stop",
                "ventilation_shaft"),
    "waterway": ("canal", "fuel", "river", "tunnel"), "power": ("cable",), "traffic_calming": ("no",),
    "man_made": ("bridge", "manhole", "pipeline"),
}
SHAPE = {"Point": "point", "LineString": "line", "MultiLineString": "line"}
STATES = ("drawn", "partly drawn", "missing")


def osm_id(tags, geom):
    """Relations and closed ways share a layer, so GDAL gives closed ways their own ID field."""
    if geom.geom_type == "Point":
        return "node/" + tags["osm_id"]
    if tags.get("osm_way_id"):
        return "way/" + tags["osm_way_id"]
    return ("way/" if "LineString" in geom.geom_type else "relation/") + tags["osm_id"]


def mapped():
    """Yield (tags, geometry) of everything OSM maps in the area, before scripts/build.sh selects or clips it."""
    def read(*args):
        data = subprocess.run(["ogr2ogr", "-f", "GeoJSON", "-t_srs", "EPSG:27700", "/vsistdout/", *args],
                              capture_output=True, check=True).stdout
        return json.loads(data)["features"]

    about = read_area()
    area = s.geometry.shape(read("data/build/city.gpkg")[0]["geometry"])
    area = area.intersection(s.box(*edges(about["first"], about["last"])))
    s.prepare(area)
    for layer in ("points", "lines", "multipolygons"):
        for feature in read("-oo", "CONFIG_FILE=data/build/osmconf.ini", "-oo", "TAGS_FORMAT=JSON",
                            "data/build/centre.osm.pbf", layer):
            geom = s.make_valid(s.geometry.shape(feature["geometry"]))
            if area.intersects(geom):
                props = feature["properties"]
                yield props.pop("other_tags", {}) | {k: v for k, v in props.items() if v}, geom
    # The Thames extends beyond this extract, so scripts/build.sh reads it separately.
    yield from features("river")


def feature_type(tags, geom):
    """The most telling tag and the shape it is mapped as, or None for something you cannot see."""
    if (tags.get("indoor", "no") != "no" or tags.get("tunnel") not in (None, "no", "building_passage")
            or tags.get("location") == "underground" or tags.get("level", "").startswith("-") or demolished(tags)):
        return None
    for key, values in SEEN.items():
        value = tags.get(key)
        if not value or value in UNSEEN.get(key, ()) or (values and value not in values):
            continue
        if key == "highway" and tags.get("footway") in ("crossing", "sidewalk", "traffic_island"):
            key, value = "footway", tags["footway"]
        return f"{key}={value} {SHAPE.get(geom.geom_type, 'area')}"


def cells():
    """Yield the corner of each cell from the origin of the map, and what its near file holds."""
    pages = index()
    for col, row, piece, *_ in pages["cells"]:
        yield np.multiply((col, row), CELL), json.loads(load(OUT / pages["pieces"][piece] / f"near_{col}_{row}.js"))


def street_states():
    """Yield (ID, state, reason) for the ways and areas that the street build reads."""
    pages = index()
    decks = [group[..., :2] + np.multiply(tile[1:], TILE) for tile in listed(pages)
             for kind, group in read(tile, pages["kinds"])[1].items() if kind not in ("structure", "kerb")]
    decks = s.STRtree(s.polygons(np.concatenate(decks or [np.empty((0, 3, 2))]) * [1, -1] + ORIGIN))
    blocks = [(corner, block) for corner, near in cells() for block in near[1]]
    rings = [[np.reshape(ring, (-1, 2)) + corner for ring in block[0]] for corner, block in blocks]
    buildings = s.STRtree([s.Polygon(shell, holes) for shell, *holes in rings])
    ground = np.load("data/build/smoothed.npy", mmap_mode="r")
    start = read_area()["corner"]

    def blocked(point):
        """Whether a wall or a low ceiling fills the space above a point on a street."""
        x, y = (s.get_coordinates(point)[0] - ORIGIN) * [1, -1]
        level = ground[int(y - start[1]), int(x - start[0])]
        above = buildings.query(s.Point(x, y), predicate="within")
        return any(blocks[i][1][1] < level + 1.5 < blocks[i][1][2] for i in above)

    net = Network(defaultdict(list), s.STRtree([]))
    for tags, geom in chain(features("areas"), features("ways")):
        kinds = {kind for kind, _ in surfaces(net, geom, tags)}
        # Roads, cycle tracks, sidewalks and paved crossings wait here for the rest of the layout.
        waiting = [net.roads, net.tracks, net.fronted, net.constraints["surfaced"]]
        drawn = kinds or any(waiting)
        painted = "crossing" in kinds or bool(net.constraints["surfaced"])
        for queue in waiting:
            queue.clear()
        middle = geom.representative_point() if geom.area else geom.interpolate(.5, normalized=True)
        if tags.get("bridge", "no") != "no":
            state, reason = "partly drawn" if drawn else "missing", "bridge without a raised deck"
            if decks.query(middle, predicate="intersects").size:
                state, reason = "drawn", ""
        elif not drawn:
            level = tags.get("level", "0") not in ("0", "0.0") or tags.get("layer", "0") != "0"
            state, reason = "missing", "on another level" if level else ""
        elif geom.length and not geom.area and blocked(middle):
            state, reason = "partly drawn", "blocked by a building"
        elif (tags.get("footway") == "crossing" and not painted
              and tags.get("crossing") not in ("unmarked", "informal") and tags.get("crossing:markings", "no") != "no"):
            state, reason = "partly drawn", "markings not painted"
        else:
            state, reason = "drawn", ""
        yield osm_id(tags, geom), state, reason


def object_states():
    """Yield (ID, state, reason) for buildings, trees, kerbs and the river."""
    outlines, children, detached = footprints(features("buildings"))
    rows = chain(outlines, detached, *children)
    drawn = {osm_id(tags, polygon) for polygon, tags, *_ in rows}
    for tags, geom in features("buildings"):
        key = osm_id(tags, geom)
        reason = "" if key in drawn else (
            "standalone roof" if tags.get("building") == "roof" else
            "construction site without a height" if tags.get("building") == "construction" else
            "tiny, or repeats the buildings inside it")
        yield key, "drawn" if key in drawn else "missing", reason
    trees = {str(row[2]) for row in [tree for _, near in cells() for tree in near[6]]}
    for tags, geom in features("trees"):
        if tags.get("natural") == "tree":
            drawn = tags["osm_id"] in trees
            state, reason = ("drawn", "") if drawn else ("missing", "inside a building, road or water")
            yield osm_id(tags, geom), state, reason
    for tags, geom in chain(features("kerbs"), features("kerb_points"), features("stop_points"),
                            features("river")):
        yield osm_id(tags, geom), "drawn", ""


def main():
    states = {}
    for key, state, reason in chain(street_states(), object_states()):
        if key not in states or STATES.index(state) < STATES.index(states[key][0]):
            states[key] = state, reason
    types, reasons, unseen = defaultdict(Counter), defaultdict(Counter), 0
    crossings, nodes = [], []
    for tags, geom in mapped():
        kind = feature_type(tags, geom)
        # The build selects every building area, so one it never read failed to clip.
        lost = kind and kind.startswith("building") and kind.endswith("area")
        state, reason = states.get(osm_id(tags, geom), ("missing", "dropped by the clip" if lost else ""))
        if kind == "footway=crossing line" and state != "missing":
            crossings.append(geom)
        if kind == "highway=crossing point":
            nodes.append(geom)
        elif kind:
            types[kind][state] += 1
            reasons[kind][reason] += 1
        else:
            unseen += 1
    # A crossing is mapped both as a way and as the node where it meets the road.
    met = set(s.STRtree(crossings).query(nodes, predicate="dwithin", distance=.1)[0])
    for i in range(len(nodes)):
        types["highway=crossing point"]["drawn" if i in met else "missing"] += 1
        reasons["highway=crossing point"]["" if i in met else "no crossing way"] += 1

    groups = {state: [] for state in STATES}
    for kind, counts in types.items():
        groups[next((state for state in STATES if counts[state] == counts.total()), "partly drawn")].append(kind)
    for state, kinds in groups.items():
        print(f"\n{state.capitalize()}: {len(kinds)} types, {sum(types[kind].total() for kind in kinds)} features")
        kinds.sort(key=lambda kind: (-types[kind].total(), kind))
        rare = [kind for kind in kinds if types[kind].total() < 10]
        for kind in kinds[:len(kinds) - len(rare)]:
            counts = types[kind]
            line = f"{counts.total():7} {kind}"
            if state == "partly drawn":
                line += ": " + ", ".join(f"{counts[name]} {name}" for name in STATES if counts[name])
            why = [f"{count} {reason}" for reason, count in reasons[kind].most_common() if reason and count]
            print(line + (f" ({', '.join(why)})" if why else ""))
        if rare:
            print(f"{sum(types[kind].total() for kind in rare):7} in {len(rare)} types with fewer than 10 each")
    total = sum((counts for counts in types.values()), Counter())
    print("\nFeatures: " + ", ".join(f"{total[state]} {state}" for state in STATES)
          + f". {unseen} more are hidden, planned, gone or not physical.")


if __name__ == "__main__":
    main()
