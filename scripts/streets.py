"""Build street surfaces in British National Grid metres and paint the terrain texture."""

import json

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.features import rasterize
from shapely import get_parts, to_geojson
from shapely.geometry import shape
from shapely.ops import substring

ROADS = {"trunk": 12, "primary": 11, "secondary": 10, "tertiary": 8.5,
         "unclassified": 7, "residential": 7, "living_street": 6, "service": 4.5, "busway": 7}
PATHS = {"pedestrian": 6, "footway": 2.2, "path": 2, "steps": 2.5, "cycleway": 2}
# Paint order keeps pavements under intersections and crossings over the road.
COLOURS = {"pavement": (239, 211, 164), "steps": (192, 159, 122),
           "road": (53, 63, 74), "marking": (232, 230, 211),
           "cycleway": (13, 148, 136), "crossing": (252, 248, 226)}
layers = {kind: [] for kind in COLOURS}


def metres(value, default):
    value = (value or "").removesuffix("m").strip()
    return float(value) if value.replace(".", "", 1).isdigit() and float(value) > 0 else default


def side_tag(tags, key, side, default=None):
    return tags.get(f"{key}:{side}", tags.get(f"{key}:both", tags.get(key, default)))


def street(line, tags, road):
    lanes = metres(tags.get("lanes"), 0)
    width = metres(tags.get("width"), max(4, lanes * 3.3) if lanes else ROADS[road])
    half = width / 2
    yield "road", line.buffer(half)
    for side, sign in (("left", 1), ("right", -1)):
        # Positive offsets follow the left side of the directed OSM way.
        edge = half
        cycle = side_tag(tags, "cycleway", side)
        if cycle in ("lane", "track", "opposite_lane", "opposite_track"):
            bike = metres(tags.get(f"cycleway:{side}:width"), 1.8)
            if cycle.endswith("track"):
                edge += bike
            yield "cycleway", line.offset_curve(sign * (edge - bike / 2)).buffer(bike / 2, cap_style="flat")
        walk = side_tag(tags, "sidewalk", side, "no" if road == "service" else "both")
        if walk in ("yes", "both", side):
            sw = metres(tags.get(f"sidewalk:{side}:width"), 3 if road in ("primary", "secondary", "trunk") else 2.2)
            yield "pavement", line.offset_curve(sign * (edge + sw / 2)).buffer(sw / 2)

    if lanes >= 2 and tags.get("oneway") not in ("yes", "-1"):
        for start in range(3, int(line.length) - 3, 6):
            yield "marking", substring(line, start, start + 3).buffer(.18, cap_style="flat")


def surfaces(geom, tags):
    hw = tags.get("area:highway", tags.get("highway"))
    if tags.get("indoor") == "yes" or tags.get("tunnel") not in (None, "no") or tags.get("layer", "").startswith("-"):
        return
    if geom.geom_type in ("Polygon", "MultiPolygon"):
        if hw in ("pedestrian", "footway", "traffic_island") or tags.get("place") == "square":
            yield "pavement", geom
        return
    for line in get_parts(geom):
        road = hw.removesuffix("_link")
        if road in ROADS:
            yield from street(line, tags, road)
        elif hw in PATHS:
            width = metres(tags.get("width"), PATHS[hw])
            if tags.get("footway") == "crossing":
                if tags.get("crossing") in ("unmarked", "informal") or tags.get("crossing:markings") == "no":
                    continue
                if "zebra" in tags.get("crossing:markings", "") or tags.get("crossing") == "zebra":
                    for start in np.arange(0, line.length, 1.2):
                        yield "crossing", substring(line, start, start + .6).buffer(width / 2, cap_style="flat")
                else:
                    for side in (-1, 1):
                        yield "crossing", line.offset_curve(side * width / 2).buffer(.25)
            else:
                kind = hw if hw in ("cycleway", "steps") else "pavement"
                yield kind, line.buffer(width / 2)


for source in ("data/ways.geojson", "data/areas.geojson"):
    with open(source) as file:
        for feature in json.load(file)["features"]:
            props = feature["properties"]
            tags = props.get("other_tags", {}) | props
            for kind, polygon in surfaces(shape(feature["geometry"]), tags):
                if polygon.is_empty:
                    continue
                layers[kind].append(polygon)
                if kind != "marking":
                    attrs = {"osm_id": props.get("osm_way_id") or props["osm_id"],
                             "name": props.get("name"), "kind": kind}
                    print('{"type":"Feature","properties":' + json.dumps(attrs) +
                          ',"geometry":' + to_geojson(polygon) + '}')

# Half-metre pixels keep narrow lanes legible without changing the terrain grid.
with rasterio.open("data/shade.tif") as shade:
    size = (shade.height * 2, shade.width * 2)
    transform = shade.transform * shade.transform.scale(.5)
    classes = rasterize(((poly, i) for i, layer in enumerate(layers.values(), 1) for poly in layer),
                        out_shape=size, transform=transform, dtype="uint8")
    light = shade.read(1, out_shape=size, resampling=Resampling.bilinear)
    palette = np.array([(181, 194, 184), *COLOURS.values()], dtype="float32")
    with rasterio.open("out/map.png", "w", driver="PNG", count=3, width=size[1], height=size[0],
                       dtype="uint8", transform=transform, crs=shade.crs) as dst:
        for band in range(3):
            values = palette[classes, band] * (.55 + light / 400)
            values[light == 0] = 0
            dst.write(values.clip(0, 255).astype("uint8"), band + 1)
