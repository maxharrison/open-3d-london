"""Write search.js, with the names of the streets and places of the whole map, for the search of the page.

The names come from an OSM extract, like those of names.py. PIECES.md describes the file. Give another extract as the
first argument, and --all to write the names in every piece in index.js."""

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import shapely as s
from scipy.sparse import coo_array
from scipy.sparse.csgraph import connected_components
from scipy.spatial.distance import cdist

from cells import CELL, ORIGIN, OUT, index, save
from models import entries
from names import PARK, ROAD, SQUARE, WALK, named, read

STATION, SIGHT, PUB, AREA = range(4, 8)
# How far away the page looks at what has no size of its own.
SIZES = {STATION: 300, SIGHT: 150, PUB: 15}
PLACES = {"town": 3000, "suburb": 3000, "village": 3000, "quarter": 2000, "neighbourhood": 1000}
# Housing estates, which come after the streets that people mean.
ESTATE = 200
# A small district counts only where it is this much nearer than a large one.
SMALL = 1.5
# Pieces of a street this near to each other are one street, and two things of one name are the same thing.
TOGETHER, SAME = 250, 400
# A piece shorter than SHORT is only a leftover where the same name has one longer than LONG within AROUND.
SHORT, LONG, AROUND = 50, 200, 1000
# A long street belongs to the district of most of its points, which lie this far apart.
STRIDE = 25
SIGHTS = {"building", "tourism", "amenity", "leisure", "historic", "man_made", "natural", "waterway", "landuse", "shop"}
# A shop counts with a wikidata tag of its own, such as Harrods, but not with that of its brand.
NO_SIGHTS = {"highway", "boundary", "place", "route", "office", "public_transport", "network"}
# Names that people use and OSM does not have, by hand, as {"way/123": ["Heal's"]}.
NAMES = Path("overrides/rules/names.json")


def groups(shapes, reach):
    """The numbers of the shapes that hang together, when a gap of less than reach does not count."""
    pairs = s.STRtree(shapes).query(shapes, predicate="dwithin", distance=reach)
    size, label = connected_components(coo_array((np.ones(len(pairs[0])), pairs), shape=(len(shapes),) * 2))
    return [np.flatnonzero(label == k) for k in range(size)]


def streets(extract, land):
    """The streets, squares and parks, as (name, kind, point, size, direction, on a deck, the points that say where it
    is)."""
    found = defaultdict(list)
    for (name, kind, _, level), shape in named(extract):
        shape = shape.intersection(land)
        if not shape.is_empty:
            found[name, ROAD if kind == WALK else kind].append((shape, kind, level))
    for (name, kind), pieces in found.items():
        for group in groups([shape for shape, *_ in pieces], TOGETHER):
            shapes, kinds, levels = zip(*(pieces[i] for i in group))
            if kind != ROAD:
                whole = s.union_all(shapes)
                point = max(s.get_parts(whole), key=s.area).representative_point()
                yield name, kind, point, whole.length / 2, 0, 0, [point]
                continue
            ground = [shape for shape, level in zip(shapes, levels) if level == 0]
            lines = s.get_parts(s.line_merge(s.union_all(ground or shapes)))
            lines = lines[s.get_type_id(lines) == 1]
            if not len(lines):
                continue
            middle = s.union_all(lines).centroid
            line = lines[s.distance(lines, middle).argmin()]
            at = s.line_locate_point(line, middle)
            a, b = (line.interpolate(min(max(at + way, 0), line.length)) for way in (-1, 1))
            turn = round(np.degrees(np.arctan2(b.x - a.x, b.y - a.y))) % 180
            points = [line.interpolate(d) for line in lines for d in np.arange(0, line.length, STRIDE)]
            yield (name, min(kinds), line.interpolate(at), sum(shape.length for shape in shapes), turn,
                   int(min(levels) > 0), points)


def things(extract, land, modelled):
    """The stations, pubs, sights and areas, like streets, and the districts as (name, point, size)."""
    found, districts = [], []
    called = json.loads(NAMES.read_text()) if NAMES.exists() else {}
    over = s.STRtree([line for tags, line in read(extract, "lines", "highway IS NOT NULL")
                      if tags.get("bridge", "no") != "no"])
    asked = " OR ".join(f"other_tags LIKE '%\"{key}\"%'" for key in ("railway", "wikidata"))
    for layer, where in (("points", f"place IS NOT NULL OR other_tags LIKE '%\"pub\"%' OR {asked}"),
                         ("lines", "other_tags LIKE '%\"wikidata\"%'"),
                         # GDAL leaves out a building that is the edge of a site with a name, if it is asked for both.
                         ("multipolygons", "building IS NOT NULL"), ("multipolygons", "building IS NULL")):
        for tags, shape in read(extract, layer, f"name IS NOT NULL AND ({where})"):
            place = tags.get("place")
            # Nobody says of a street that it is in an estate beside it.
            if place in PLACES and layer == "points" and not tags["name"].endswith("Estate"):
                districts.append((tags["name"], shape, PLACES[place]))
            shape = shape.buffer(0) if layer == "multipolygons" else shape
            shape = shape.intersection(land)
            if shape.is_empty:
                continue
            keys = {f"way/{tags.get('osm_way_id')}", f"relation/{tags.get('osm_id')}"} if (
                layer == "multipolygons") else set()
            model = keys & modelled and tags.get("building") and "indoor" not in tags
            if place in PLACES:
                kind = AREA
            elif tags.get("railway") == "station":
                kind = STATION
            elif tags.get("amenity") == "pub":
                kind = PUB
            elif model or (
                    "wikidata" in tags and tags.keys() & SIGHTS and not {
                        key for key in tags.keys() & NO_SIGHTS if tags[key]}):
                kind = SIGHT
            else:
                continue
            # Only trains use some bridges.
            if kind == SIGHT and tags.get("man_made") == "bridge" and not len(over.query(shape, "intersects")):
                continue
            estate = place == "neighbourhood" and (layer == "multipolygons" or tags["name"].endswith("Estate"))
            point = shape.representative_point()
            others = tags.get("alt_name", "").split(";") if kind in (STATION, SIGHT) else []
            others += [name for key in keys for name in called.get(key, ())]
            for name in {tags["name"], *(other.strip() for other in others)} - {""}:
                found.append((name, kind, point, SIZES.get(kind) or (ESTATE if estate else PLACES[place]), 0, 0,
                              [point]))
    return found, districts


def tidy(rows):
    """Leave out what is in the list twice, and the leftovers of streets."""
    byname = defaultdict(list)
    for row in rows:
        byname[row[0]].append(row)
    rank = {STATION: 0, PARK: 1, SQUARE: 1, SIGHT: 2}
    for own in byname.values():
        ways = [row for row in own if row[1] in (ROAD, WALK)]
        kept = [row for row in ways if row[3] >= SHORT or not any(
            other[3] > LONG and s.distance(other[6], row[2]).min() < AROUND for other in ways)]
        kept += [row for row in own if row[1] in (PUB, AREA)]
        single = []
        for row in sorted((row for row in own if row[1] in rank), key=lambda row: (rank[row[1]], -row[3])):
            if all(other[2].distance(row[2]) >= SAME or {other[1], row[1]} == {PARK, SQUARE} for other in single):
                single.append(row)
        yield from kept + single


def main(extract, every):
    cells = index(every)["cells"]
    corners = ORIGIN + np.array([cell[:2] for cell in cells]) * CELL * [1, -1]
    land = s.union_all(s.box(corners[:, 0], corners[:, 1] - CELL, corners[:, 0] + CELL, corners[:, 1]))
    s.prepare(land)
    text = (OUT / "models.js").read_text()
    shown = {row[0] for row in json.loads(text[text.index("(") + 1:text.rindex(")")])}
    modelled = {key for props in entries(shown) for key in props.get("replaces", ())}
    found, districts = things(extract, land, modelled)
    rows = list(tidy([*streets(extract, land), *found]))

    labels = np.array([name for name, *_ in districts])
    places = s.get_coordinates([point for _, point, _ in districts])
    weights = np.array([1 if size > PLACES["neighbourhood"] else SMALL for *_, size in districts])

    def district(name, points):
        """The name of the district that is nearest to most points of a thing. None lies in itself."""
        others = labels != name
        if not others.any():
            return ""
        nearest = (cdist(s.get_coordinates(points), places[others]) * weights[others]).argmin(axis=1)
        return Counter(labels[others][nearest].tolist()).most_common(1)[0][0]

    single = {}
    for name, kind, point, size, turn, deck, points in rows:
        inside = "" if kind == AREA else district(name, points)
        x, z = np.rint((s.get_coordinates(point)[0] - ORIGIN) * [1, -1]).astype(int).tolist()
        key = (name, "way" if kind in (ROAD, WALK) else kind, inside)
        if key not in single or size > single[key][5]:
            single[key] = name, kind, inside, x, z, max(round(size), 1), turn, deck
    rows = sorted(single.values())
    names = ["", *sorted({row[2] for row in rows} - {""})]
    number = {name: i for i, name in enumerate(names)}
    columns = [list(column) for column in zip(*rows)]
    columns[2] = [number[name] for name in columns[2]]
    path = OUT / "search.js"
    save(path, "search", json.dumps([names, *columns], separators=(",", ":"), ensure_ascii=False).encode())
    path, value = OUT / "index.js", index(True) | {"search": True}
    path.write_text(f"showMap({json.dumps(value, separators=(',', ':'))})\n")
    print(f"{len(rows)} names to search for, {(OUT / 'search.js').stat().st_size / 1e3:.0f} kB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extract", nargs="?", default="data/build/centre.osm.pbf")
    parser.add_argument("--all", action="store_true", help="write the names in every piece")
    options = parser.parse_args()
    main(options.extract, options.all)
