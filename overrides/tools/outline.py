"""Print what a model of a building starts from: its origin, its outline and the IDs for "replaces". Run it after a build.

uv run --locked overrides/tools/outline.py way/143407596"""

import json
import subprocess
import sys

import shapely as s


def main(wanted):
    shapes = {}
    for feature in json.load(open("data/build/osm/buildings.geojson"))["features"]:
        tags = feature["properties"]
        name = f"way/{tags['osm_way_id']}" if tags.get("osm_way_id") else f"relation/{tags['osm_id']}"
        shapes[name] = s.geometry.shape(feature["geometry"])
    if wanted not in shapes:
        sys.exit(f"{wanted} is no building in this build. Check the ID and the area.")
    outline = shapes[wanted]
    # The parts of a building lie inside its outline, and a model replaces them too.
    ids = [wanted] + [name for name, shape in shapes.items()
                      if name != wanted and outline.buffer(.3).contains(shape)]
    found = subprocess.run(["osmium", "getid", "data/raw/london.osm.pbf", *(name[0] + name.split("/")[1] for name in ids),
                            "-f", "opl"], stdout=subprocess.PIPE, text=True, check=True).stdout
    versions = {line.split()[0]: int(line.split()[1][1:]) for line in found.splitlines()}
    east, north = (round(value) for value in outline.centroid.coords[0])
    print('"coordinates":', [east, north])
    print('"replaces":', json.dumps({name: versions[name[0] + name.split("/")[1]] for name in ids}))
    for polygon in s.get_parts(outline):
        print("outline = ", [(round(x - east, 2), round(y - north, 2)) for x, y in polygon.exterior.coords[:-1]])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
