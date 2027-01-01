"""Prepare the real fronts of a block: fetch the photos, place them, lay each front flat, and write down what the map knows.

uv run --locked overrides/tools/fronts/prepare.py soho-frith --streets "Frith Street" "Bateman Street" --block block.json

It needs a finished build of the area, the raw data and a Mapillary token (see mapillary.py). Everything goes to data/fronts/<name>/, which
Git ignores. No agent is needed. FRONTS.md says what comes next."""

import argparse
import json
import re
import subprocess

from pathlib import Path

import mapillary
import numpy as np
import rasterio
import shapely as s
from ground import height
from mapillary import ROOT
from place import Street, unit
from rasterio.features import rasterize

from cells import CELL, ORIGIN, load
from letters import text

MARGIN = 2                                              # metres of the neighbours on each side of a picture
KINDS = "shop|amenity|office|craft|healthcare|tourism|leisure"


def tag(feature, key):
    tags = feature["properties"].get("other_tags") or {}
    return tags.get(key) if isinstance(tags, dict) else (re.search(f'"{key}"=>"([^"]*)"', tags) or [None, None])[1]


def use(about):
    """What OSM says a building itself is, such as amenity=pub."""
    return next((f"{kind}={value}" for kind in KINDS.split("|") if (value := about.get(kind) or tag({"properties": about}, kind))), None)


def find_names(bounds):
    """Shops, pubs and the like from OSM, as points with a name."""
    west, south, east, north = bounds
    lon, lat = mapillary.convert([(west, south), (east, north)], back=True).T
    points = subprocess.run(["ogr2ogr", "-f", "GeoJSON", "/vsistdout/", "-t_srs", "EPSG:27700", "-spat", *map(str, (lon[0], lat[0], lon[1], lat[1])),
                             "-sql", "SELECT osm_id, name, other_tags FROM points WHERE name IS NOT NULL", str(ROOT / "data/raw/london.osm.pbf")],
                            capture_output=True, text=True, check=True).stdout
    return [feature for feature in json.loads(points)["features"] if re.search(f'"({KINDS})"=>', feature["properties"].get("other_tags") or "")]


def bases(houses):
    """The level that the map gives each house: y = 0 of a model that replaces it."""
    found = {}
    for path in (ROOT / "out/tiles").glob("*/near_*.js"):
        col, row = map(int, path.stem.split("_")[1:])
        corner = ORIGIN + np.multiply((col, row), CELL) * [1, -1]
        for entry in json.loads(load(path))[1]:
            ring = np.reshape(entry[0][0], (-1, 2)) * [1, -1] + corner
            if len(ring) > 2:
                drawn = s.Polygon(ring).buffer(0)
                for key, shape in houses.items():
                    if drawn.intersects(shape) and drawn.intersection(shape).area > .6 * shape.area:
                        found[key] = entry[3]
    return found


def modelled(name):
    """The houses that are done already, by a model or in another block."""
    files = (ROOT / "overrides/places").glob("*/models.geojson")
    return {key for file in files for entry in json.loads(file.read_text())["features"] for key in entry["properties"].get("replaces", {})} | {
        house["id"] for file in (ROOT / "overrides/places").glob("*/houses.json") if file.parent.name != name for house in json.loads(file.read_text())["houses"]}


def versions(keys):
    wanted = {key[0] + key.split("/")[1]: key for key in keys}
    lines = subprocess.run(["osmium", "getid", "-i", "-", str(ROOT / "data/raw/london.osm.pbf"), "-f", "opl"], input="\n".join(wanted) + "\n",
                           capture_output=True, text=True).stdout.splitlines()
    return {wanted[line.split()[0]]: int(line.split()[1][1:]) for line in lines}


def roofs(street, front, shape):
    """The height of the house over the pavement, in strips one behind the other, and its chimneys, as the survey has them."""
    a, way = front["a"], unit(front["b"] - front["a"])
    back = np.array([-way[1], way[0]])
    pavement = street.pavement(front)
    height = lambda points: street.at(street.dsm, *(points + street.off).T) - pavement
    deep = max((np.array(point) - a) @ back for point in shape.exterior.coords)
    rows = []
    for depth in np.arange(.5, deep, 1):
        line = s.LineString([a + back * depth - way * 30, a + back * depth + way * 60]).intersection(shape)
        if line.is_empty:
            rows.append(0.)
            continue
        line = max(s.get_parts(line), key=lambda part: part.length)
        rows.append(float(np.median(height(np.array([line.interpolate(t, normalized=True).coords[0] for t in np.linspace(.12, .88, 7)])))))
    strips = []
    for k, high in enumerate(rows):
        if strips and abs(high - np.median(strips[-1][2])) < 1.6:
            strips[-1][1] = k + 1
            strips[-1][2].append(high)
        else:
            strips.append([k, k + 1, [high]])
    while len(strips) > 1 and min(strip[1] - strip[0] for strip in strips) < 2:     # a strip of 1 m is the edge of a wall
        i = min(range(len(strips)), key=lambda i: strips[i][1] - strips[i][0])
        j = min((j for j in (i - 1, i + 1) if 0 <= j < len(strips)), key=lambda j: abs(np.median(strips[j][2]) - np.median(strips[i][2])))
        first, last = sorted((i, j))
        longer = max(strips[i][2], strips[j][2], key=len)
        strips[first:last + 1] = [[strips[first][0], strips[last][1], longer]]
    strips = [[float(near), float(far), round(float(np.median(high)), 1)] for near, far, high in strips]
    strips[-1][1] = round(float(deep), 1)
    # The plan of OSM can begin in front of the real wall. Then the first strip is pavement.
    while len(strips) > 1 and strips[0][2] < 5 and strips[0][1] <= 4 and strips[1][2] > 5:
        strips[:2] = [[0., strips[1][1], strips[1][2]]]
    stacks, main = [], strips[0]
    for x in (0, front["width"]):
        for depth in np.arange(1.5, main[1] - .5, 1):
            high = float(height(np.array([a + way * (x + d) + back * depth for d in (-.5, 0, .5)])).max())
            if high < main[2] + 1.1:
                continue
            if stacks and stacks[-1][0] == x and depth - stacks[-1][2] < 1.1:
                stacks[-1][2:] = [depth, max(stacks[-1][3], high)]
            else:
                stacks.append([x, depth, depth, high])
    stacks = [[round(float(v), 1) for v in stack] for stack in stacks if stack[2] - stack[1] < 4 and stack[3] < main[2] + 4]
    return round(pavement, 2), strips, stacks


def open_walls(shape, fronts, others):
    """The walls that are no front and touch no neighbour. They get plain windows."""
    ring = list(s.geometry.polygon.orient(shape).exterior.coords)
    near = s.union_all([other for other in others if other.intersects(shape.buffer(3)) and other.intersection(shape).area < .3 * shape.area])
    found = []
    for p, q in zip(ring, ring[1:]):
        wall = s.LineString([p, q])
        if wall.length < 2.5 or any(wall.interpolate(.5, normalized=True).distance(s.LineString([front["a"], front["b"]])) < .5 for front in fronts):
            continue
        way, middle = unit(np.subtract(q, p)), wall.interpolate(.5, normalized=True)
        if not near.contains(s.Point(middle.x + way[1] * .8, middle.y - way[0] * .8)):
            found.append([[round(v, 2) for v in p], [round(v, 2) for v in q]])
    return found


def likely_floors(high):
    """Floors above the ground floor. A ground floor is about 3.8 m high, each other floor 3.05 m, and a parapet 0.6 m."""
    return max(0, round((high - 4.4) / 3.05))


def lighten(image):
    grey = image.mean(0)
    low, high = np.percentile(grey, (2, 97))
    image = ((image - low) / (max(high, 120) - low)).clip(0, 1)
    middle = max(float(np.median(image.mean(0))), .02)
    return image ** float(np.clip(np.log(.42) / np.log(middle), .35, 1)) * 255


def ruled(image, high, scale):
    """A picture with a ruler: metres above the pavement at the left and metres to the right below."""
    left, below = 34, 24
    _, rows, cols = image.shape
    sheet = np.full((3, rows + below, cols + left), 255, "uint8")
    sheet[:, :rows, left:] = image

    def write(word, x, y):
        shape = s.transform(text(word, x, x + 7 * len(word) + 2, 0, 11), lambda points: np.c_[points[:, 0], y + 11 - points[:, 1]])
        sheet[:, rasterize([(shape, 1)], out_shape=sheet.shape[1:]) > 0] = 0
    for metre in range(int(high) + 1):
        y = int((high - metre) * scale)
        sheet[:, max(0, y - 1):y + 1, left - (12 if metre % 5 else 20):left] = 0
        write(str(metre), 0, min(rows, max(0, y - 6)))
    for metre in range(int(cols / scale) + 1):
        x = left + int(metre * scale)
        sheet[:, rows:rows + (6 if metre % 5 else 10), x:x + 2] = 0
        write(str(metre), min(x - 3, sheet.shape[2] - 18), rows + 11)
    return sheet


def save(path, image):
    with rasterio.open(path, "w", driver="JPEG", width=image.shape[2], height=image.shape[1], count=3, dtype="uint8", quality=86) as file:
        file.write(image.astype("uint8"))


def facts(houses):
    """What an agent should know about each front, in words."""
    called = lambda house: f"number {house['number'] or 'unknown'}, " + (", ".join(name["name"] for name in house["names"]) or "no name")
    lines = ["# What the map knows\n", "The names are from OpenStreetMap. About one in five can be out of date. Floors count above the ground floor.\n"]
    for house in houses:
        lines += [f"## {house['key']}: {called(house)}\n"]
        for front in house["fronts"]:
            lines.append(f"- {front['key']}, on {front['street']}: {front['width']} m wide, {front['height']} m high, likely {front['floors']} floors."
                         + (f" Pictures: {', '.join(front['pictures'])}, upper edge at {front['top']} m." if front["pictures"] else " No picture."))
            ends = {"left": front["left"], "right": front["right"]}
            for side, end in ends.items():              # the neighbour whose front touches this end
                for other in houses:
                    if other is not house and any(other_front["street"] == front["street"] and min(np.hypot(*np.subtract(end, other_front[key])) for key in ends) < .6 for other_front in other["fronts"]):
                        lines.append(f"  - To the {side}: {called(other)}.")
                        break
            if front["doubts"] and front["pictures"]:
                lines.append(f"  - The program doubts the place of the picture: {'; '.join(front['doubts'])}.")
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("name", help="a short name for the block")
    parser.add_argument("--streets", nargs="+", required=True, help="the streets round and through it, as OSM writes them")
    parser.add_argument("--block", type=Path, help="a GeoJSON polygon in British National Grid. Without it, all houses of the streets count")
    parser.add_argument("--list", action="store_true", help="stop after the list of houses, before any photo is fetched")
    options = parser.parse_args()
    out = ROOT / "data/fronts" / options.name
    (out / "pictures").mkdir(parents=True, exist_ok=True)
    block = s.geometry.shape(json.loads(options.block.read_text())) if options.block else None
    inside = lambda shape: block is None or shape.representative_point().within(block)

    houses, scale, done = {}, 50, modelled(options.name)
    for name in options.streets:
        cache = out / f"photos-{name.replace(' ', '-')}.json"
        if not cache.exists():
            ways = json.loads((ROOT / "data/build/osm/ways.geojson").read_text())["features"]
            axis = s.union_all([s.geometry.shape(way["geometry"]) for way in ways if way["properties"].get("name") == name])
            axis = axis.intersection(block.buffer(60)) if block else axis
            cache.write_text(json.dumps([] if options.list else mapillary.panoramas(axis.buffer(45).bounds)))
        street = Street(name, json.loads(cache.read_text()), inside=block)
        shapes = {f"way/{about['osm_way_id']}" if about.get("osm_way_id") else f"relation/{about['osm_id']}": (about, shape) for about, shape in street.houses}
        mine = lambda front: not front["behind"] and front["house"] not in done and inside(shapes[front["house"]][1])
        fronts = [front for front in street.fronts if mine(front)]
        print(f"{name}: {len(fronts)} fronts, {len(street.photos)} photos, the survey lies {street.off[0]:+.2f} m east and {street.off[1]:+.2f} m north of OSM", flush=True)
        if options.list:
            cache.unlink()
            street.solved = []
        elif (placed := out / f"placed-{name.replace(' ', '-')}.json").exists():
            street.recall(placed)
        elif fronts:
            middles = np.array([(front["a"] + front["b"]) / 2 for front in fronts])
            street.place(lambda photo: np.hypot(*(middles - photo["p"]).T).min() < 32, lambda line: print(line, flush=True))
            street.keep(placed)
        else:
            street.solved = []
        for choice in street.choose(mine):
            front = choice["front"]
            about, shape = shapes[front["house"]]
            shape = max(s.get_parts(shape), key=lambda part: part.area)
            pavement, strips, stacks = roofs(street, front, shape)
            # Where the survey has a pit between the houses, take the ground of the map.
            way = unit(front["b"] - front["a"])
            ground = height((front["a"] + front["b"]) / 2 + np.array([way[1], -way[0]]) * .8, pavement)
            if ground is not None and abs(off := ground - pavement) > .4:
                pavement, strips, stacks = round(ground, 2), [[*strip[:2], round(strip[2] - off, 1)] for strip in strips], [[*stack[:3], round(stack[3] - off, 1)] for stack in stacks]
            house = houses.setdefault(front["house"], {
                "id": front["house"], "name": about.get("name"), "kind": use(about), "number": tag({"properties": about}, "addr:housenumber"), "plan": np.round(shape.exterior.coords, 2).tolist(), "fronts": [],
                "others": [other for _, other in street.houses]})
            house["fronts"].append({
                "street": name, "left": front["a"].round(2).tolist(), "right": front["b"].round(2).tolist(), "width": round(front["width"], 2), "pavement": pavement,
                "height": round(strips[0][2] - .2, 1), "floors": likely_floors(strips[0][2] - .2), "roofs": strips, "chimneys": stacks, "doubts": choice["doubts"],
                "credits": [mapillary.credit(photo) for photo, _, _ in choice["photos"]], "choice": (street, choice)})

    # The longest front with a photo is the first one of its house.
    order = sorted(houses.values(), key=lambda house: (house["fronts"][0]["street"], house["fronts"][0]["left"]))
    level, number, names = bases({house["id"]: s.Polygon(house["plan"]) for house in order}), versions(houses), find_names(s.union_all([s.Polygon(house["plan"]) for house in order]).buffer(20).bounds)
    solid = [s.Polygon(house["plan"]) for house in order]
    for house in order:
        house["fronts"].sort(key=lambda front: (not front["credits"], -front["width"]))
        house["open"] = open_walls(s.Polygon(house["plan"]), [front["choice"][1]["front"] for front in house["fronts"]], house.pop("others"))
        house |= {"base": level.get(house["id"]), "version": number.get(house["id"])}
        house["names"] = [{"name": house["name"], "kind": house["kind"], "number": house["number"], "level": None}] if house["name"] and house["kind"] else []
    for feature in names:
        point = s.geometry.shape(feature["geometry"])
        k = min(range(len(solid)), key=lambda k: solid[k].distance(point))
        floor = tag(feature, "level")
        if solid[k].distance(point) < 4 and floor in (None, "0", "1"):
            order[k]["names"].append({"name": feature["properties"]["name"], "kind": re.search(f'"({KINDS})"=>"([^"]*)"', feature["properties"]["other_tags"])[0].replace('"', ""),
                                      "number": tag(feature, "addr:housenumber"), "level": floor})
    for k, house in enumerate(order, 1):
        house["key"] = f"{k:02d}"
        house["way"] = "by hand" if house["names"] or len([front for front in house["fronts"] if front["width"] > 4]) > 1 else "by program"
        for letter, front in zip("abcd", house["fronts"]):
            front["key"] = house["key"] + letter
            street, choice = front.pop("choice")
            high = int(max(front["height"] + 3, 12))
            front["pictures"] = []
            for suffix, (photo, place, yaw) in zip(("", "-2"), choice["photos"]):
                image = lighten(street.flat(photo, place, yaw, choice["front"], -MARGIN, front["width"] + MARGIN, -.6, high, scale, True))
                front["pictures"].append(f"{front['key']}{suffix}.jpg")
                save(out / "pictures" / front["pictures"][-1], ruled(image, high, scale))
            front["top"] = high                         # the height of the upper edge of its pictures
    (out / "houses.json").write_text(json.dumps(order, indent=1, ensure_ascii=False))

    (out / "facts.md").write_text(facts(order))

    sure = lambda front: front["credits"] and not front["doubts"]
    table = [("sure", lambda house: sure(house["fronts"][0])), ("doubtful, look at the picture", lambda house: house["fronts"][0]["credits"] and not sure(house["fronts"][0])),
             ("no photo", lambda house: not house["fronts"][0]["credits"])]
    for house in order:
        print(house["key"], house["number"] or "-", house["name"] or "", ", ".join(name["name"] for name in house["names"]), f"[{house['way']}]",
              "; ".join(f"{front['key']} {front['street']} {front['width']} m wide, {front['height']} m high, {front['floors']} floors{': ' + ', '.join(front['doubts']) if front['doubts'] else ''}" for front in house["fronts"]))
    print(f"{len(order)} houses, {sum(house['way'] == 'by hand' for house in order)} with a sign or on a corner; the main front is " + ", ".join(f"{label}: {sum(bool(test(house)) for house in order)}" for label, test in table))


if __name__ == "__main__":
    main()
