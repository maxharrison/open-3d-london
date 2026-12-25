"""Trim the OSM layers to an area that is not a rectangle. GDAL loses outlines that cross themselves when it does this,
so scripts/build.sh lets it cut only to the rectangle around the area."""

import json
import subprocess
from pathlib import Path

import shapely as s

BUILD = Path("data/build")
# Lines and polygons that touch the area in a point, or along a line, are not in it.
LEAST = {"Point": 0, "MultiPoint": 0, "LineString": 1, "MultiLineString": 1, "Polygon": 2, "MultiPolygon": 2}


def trimmed(geom, area):
    """The part of a shape inside the area, or None."""
    least = LEAST.get(geom.geom_type, 2)
    parts = s.get_parts(s.get_parts(s.make_valid(geom).intersection(area)))
    parts = parts[s.get_dimensions(parts) == least]
    if not len(parts):
        return None
    if least == 2:
        return s.multipolygons(parts)
    return parts[0] if len(parts) == 1 else s.multilinestrings(parts)


def main():
    text = subprocess.check_output(["ogr2ogr", "-f", "GeoJSON", "/vsistdout/", BUILD / "city.gpkg"])
    area = s.geometry.shape(json.loads(text)["features"][0]["geometry"])
    if area.equals(s.box(*area.bounds)):
        return
    s.prepare(area)
    for path in [*BUILD.glob("osm/*.geojson"), *BUILD.glob("*.geojson")]:
        layer = json.loads(path.read_text())
        if path.stem == "area" or not layer["features"]:
            continue
        kept = []
        for feature in layer["features"]:
            geom = s.geometry.shape(feature["geometry"])
            if not area.contains_properly(geom):
                geom = trimmed(geom, area)
                feature["geometry"] = geom and s.geometry.mapping(geom)
            if geom:
                kept.append(feature)
        path.write_text(json.dumps(layer | {"features": kept}))


if __name__ == "__main__":
    main()
