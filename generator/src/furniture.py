"""Write the lamps, signals, benches and other furniture of the streets in each cell, for the page to draw as models.

It takes the places from an OSM extract and from overrides/, and the heights from the finished tiles, so that it can
add the files to a finished map. Where nobody has mapped the lamps of a street, it estimates them. PIECES.md describes
the files. Give another extract as the first argument, and --all to write the cells of every piece in index.js."""

import argparse
import json
import os
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import shapely as s

from cells import CELL, ORIGIN, OUT, TILE, cell_of, index, listed, load, save
from check import PAINT, ROADS, heights, merge_triangles, read as read_tile
from decks import polygonal
from models import AHEAD, rooms, triangles, ways_down
from names import level, read
from profiles import ROADS as STREETS, way_width

# How far the middle of each kind stays from a road, a wall and water, in metres.
CLEAR = {"lamp": .3, "lamp_old": .3, "lamp_guess": .3, "signal": .3, "beacon": .3, "bus_stop": .3, "bus_shelter": .9,
         "phone": .6, "phone_red": .6, "post_box": .4, "bench": .5, "bollard": .2, "bin": .35, "cycle_stand": .5,
         "tube_entrance": .5}
LAMPS = ("lamp", "lamp_old", "lamp_guess")
# Half the length and half the depth of the long kinds.
SIZE = {"bus_shelter": (2.5, .8), "bench": (.85, .3), "tube_entrance": (1.45, 2.5)}
WET = ("river", "lake", "fountain")
CYCLES = ("cycleway", "paved_cycleway")
WALKS = ("pavement", "asphalt_path", "plaza", "setts", "cobbles")
# The use of each kind of surface. All others are soft ground.
USES = (dict.fromkeys(ROADS + PAINT, "road") | dict.fromkeys(CYCLES, "cycle") | dict.fromkeys(WET, "wet")
        | dict.fromkeys(WALKS, "walk") | {"steps": "steps", "ballast": "track"})
# How far round a thing the tiles count, how far it can move to a free place, and how wide half a road can be.
AROUND, MOVE, REACH = 20, 4, 18
# The tiles are read in blocks of this many metres.
BLOCK = 16
# A thing stands below a deck when it has this much room, in metres.
ROOM = 2.5
# The parapets of a bridge model lie this near to what stands on its deck. It brings its own lamps.
BESIDE = 6
# The size of a trunk, and how far an estimated lamp stays from one where it can.
TRUNK, CROWN = .3, 3.5
# Estimated lamps stand this far apart along a street, on alternate sides, and this far from each other elsewhere.
SPACING, SPREAD = 30, 20
# The distance between the middles of two things in a row.
APART = {"bollard": 1.5, "bench": 1.9, "cycle_stand": 1}
RED = tuple(f"K{number}" for number in range(1, 9))
STANDS = ("stands", "hoop", "post_hoop", "upright_stands")
POINTS = """highway IN ('street_lamp','traffic_signals','crossing','bus_stop') OR barrier = 'bollard'
    OR other_tags LIKE '%"amenity":"telephone"%' OR other_tags LIKE '%"amenity":"post_box"%'
    OR other_tags LIKE '%"amenity":"bench"%' OR other_tags LIKE '%"amenity":"waste_basket"%'
    OR other_tags LIKE '%"amenity":"bicycle_parking"%' OR other_tags LIKE '%"disused:amenity":"telephone"%'
    OR man_made = 'telephone_box' OR other_tags LIKE '%"railway":"subway_entrance"%'"""


def kind_of(tags):
    """The kind of a mapped point, or None for one that is not drawn."""
    if tags.get("indoor") == "yes" or tags.get("level", "0") != "0" or tags.get("location") == "underground":
        return None
    road, amenity = tags.get("highway"), tags.get("amenity")
    if road == "street_lamp":
        kinds = tags.get("lamp_type"), tags.get("light:method")
        hangs = tags.get("lamp_mount") in ("wall", "suspended") or tags.get("support") == "catenary"
        if hangs or "floodlight" in kinds:
            return None
        return "lamp_old" if {"gas", "gaslight"} & set(kinds) or "historic" in tags else "lamp"
    if road == "crossing":
        marks = tags.get("crossing:markings", "").split(";")
        zebra = "zebra" in (tags.get("crossing"), tags.get("crossing_ref"), *marks)
        lights = tags.get("crossing") == "traffic_signals" or tags.get("crossing:signals") == "yes"
        return "beacon" if zebra and not lights else None
    if road in ("traffic_signals", "bus_stop"):
        return {"traffic_signals": "signal"}.get(road, road)
    if tags.get("barrier") == "bollard":
        return "bollard"
    if tags.get("railway") == "subway_entrance":
        return "tube_entrance"
    if amenity == "telephone" or tags.get("disused:amenity") == "telephone" or tags.get("man_made") == "telephone_box":
        booth = tags.get("booth", "")
        if "Link" in booth or "Hub" in booth or tags.get("covered") == "no":
            return None
        return "phone_red" if booth in RED or tags.get("colour") == "red" else "phone"
    if amenity == "post_box":
        return None if tags.get("post_box:type") in ("wall", "lamp", "meter") else amenity
    if amenity == "bicycle_parking":
        return "cycle_stand" if tags.get("bicycle_parking", "stands") in STANDS else None
    return {"bench": "bench", "waste_basket": "bin"}.get(amenity)


def turn_of(way):
    """Degrees clockwise from north, for a direction with x to the east and y to the south."""
    return float(np.degrees(np.arctan2(way[0], -way[1])) % 360)


def way_of(value):
    """The direction that a tag names, such as NW or 315."""
    names = ("N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW")
    value = names.index(value) * 22.5 if value in names else value
    try:
        angle = np.radians(float(value))
    except (TypeError, ValueError):
        return None
    return np.array([np.sin(angle), -np.cos(angle)])


def flat(shape):
    """A shape in metres from the origin of the map, x to the east and y to the south."""
    return s.transform(shape, lambda xy: (xy - ORIGIN) * [1, -1])


def corrected():
    """The reviewed things in overrides/, like those of mapped."""
    for path in sorted(Path("overrides/places").glob("*/furniture.geojson")):
        for entry in json.loads(path.read_text())["features"]:
            if entry["properties"]["reviewed"]:
                point = flat(s.geometry.shape(entry["geometry"]))
                yield entry["properties"]["kind"], s.get_coordinates(point)[0], entry["properties"].get("tags", {})


def estimated(roads, things):
    """Lamps along the streets that have none, as points on the road with the direction of the traffic beside them."""
    lit = s.STRtree(s.points([xy for kind, xy, _ in things if kind in LAMPS] or np.zeros((0, 2))))
    streets = defaultdict(list)
    for line, tags in roads:
        if tags["highway"] not in ("service", "busway"):
            name, one = tags.get("name") or tags.get("ref"), tags.get("oneway") == "yes"
            streets[tags["highway"], name or "", one, level(tags), way_width(tags)].append(line)
    order, taken = list(STREETS), defaultdict(list)
    for key in sorted(streets, key=lambda key: (order.index(key[0].removesuffix("_link")), key)):
        _, _, one, layer, width = key
        for line in s.get_parts(s.line_merge(s.union_all(streets[key]) if not one else s.MultiLineString(streets[key]),
                                             directed=one)):
            count = round(line.length / SPACING)
            at = (np.arange(count) + .5) * line.length / max(count, 1)
            here, ahead = (s.get_coordinates(s.line_interpolate_point(line, at + d)) for d in (0, .5))
            for i, (xy, way) in enumerate(zip(here, ahead - here)):
                way = way / max(np.linalg.norm(way), 1e-9) * (1 if one or i % 2 else -1)
                spot = xy + width / 2 * np.array([way[1], -way[0]])
                col, row = (spot // SPREAD).astype(int).tolist()
                near = [other for j in (-1, 0, 1) for k in (-1, 0, 1) for other in taken.get((col + j, row + k), ())]
                if (not any(np.hypot(*(spot - other)) < SPREAD for other in near)
                        and not len(lit.query(s.Point(xy), predicate="dwithin", distance=SPACING))):
                    taken[col, row].append(spot)
                    yield "lamp_guess", xy, {"way": way, "layer": layer}


def mapped(extract):
    """Every thing as (kind, point, tags), with the lines of the roads and the outlines of the bus shelters."""
    roads = [(flat(line), tags) for tags, line in read(extract, "lines", "highway IS NOT NULL")
             if tags["highway"].removesuffix("_link") in STREETS and level(tags) >= 0]
    things = [(kind, s.get_coordinates(flat(point))[0], tags) for tags, point in read(extract, "points", POINTS)
              if (kind := kind_of(tags))]
    for kind, where in (("bollard", "barrier = 'bollard'"), ("bench", "other_tags LIKE '%\"amenity\":\"bench\"%'")):
        for tags, line in read(extract, "lines", where):
            if kind_of(tags) == kind:
                along = np.arange(APART[kind] / 2, max(line.length, APART[kind]), APART[kind])
                things.extend((kind, xy, tags) for xy in s.get_coordinates(s.line_interpolate_point(flat(line), along)))
    shelters = [flat(area) for _, area in read(extract, "multipolygons", "amenity = 'shelter'")]
    things = [*corrected(), *things]
    return [*things, *estimated(roads, things)], roads, shelters


class Surroundings:
    """What the tiles and the near files show in a cell and close around it."""

    def __init__(self, cell, tiles, folders, kinds, models, downs):
        corner = np.multiply(cell, CELL)
        low, high = corner - AROUND, corner + CELL + AROUND
        # Triangles by level, 0 for the ground and 1 for the decks, and by use.
        parts = defaultdict(list)
        first = np.multiply(cell, 4)
        for col in range(first[0] - 1, first[0] + 5):
            for row in range(first[1] - 1, first[1] + 5):
                if (col, row) not in tiles:
                    continue
                for deck, groups in enumerate(read_tile((folders[col // 4, row // 4], col, row), kinds)):
                    for kind, group in groups.items():
                        if kind in ("kerb", "structure"):
                            continue
                        group = group + [col * TILE, row * TILE, 0]
                        near = ((group[..., :2].max(axis=1) > low) & (group[..., :2].min(axis=1) < high)).all(axis=1)
                        parts[deck, USES.get(kind, "soft")].append(group[near])
        self.parts = {}
        for key, groups in parts.items():
            group = np.concatenate(groups)
            blocks = ((group[:, 0, :2] - low) // BLOCK).astype(int) @ [CELL, 1]
            self.parts[key] = group, s.STRtree(s.polygons(group[..., :2])), blocks
        self.merged = {}
        walls, self.bottoms, trunks = [], [], []
        for other in {(cell[0] + i, cell[1] + j) for i in (-1, 0, 1) for j in (-1, 0, 1)}:
            if other not in folders:
                continue
            _, rows, *_, trees = json.loads(load(folders[other] / f"near_{other[0]}_{other[1]}.js"))
            trunks += [np.multiply(other, CELL) + tree[:2] for tree in trees]
            for rings, bottom, *_ in rows:
                rings = [np.reshape(ring, (-1, 2)) + np.multiply(other, CELL) for ring in rings]
                if (rings[0].max(axis=0) > low).all() and (rings[0].min(axis=0) < high).all():
                    walls.append(s.make_valid(s.Polygon(rings[0], rings[1:])))
                    self.bottoms.append(bottom)
        self.walls, self.trunks = s.STRtree(walls), s.STRtree(s.points(np.reshape(trunks, (-1, 2))))
        solids, self.spans = [np.empty((0, 3, 3))], []
        for _, file, x, y, z, turn, radius, bridge, far, *_ in models:
            if ((np.array([x, z]) + radius < low) | (np.array([x, z]) - radius > high)).any():
                continue
            path = OUT / f"{file}{'_far' * bool(far)}.js"
            solid = triangles(SimpleNamespace(read_bytes=partial(load, path)))[..., [0, 2, 1]].astype(float)
            a = np.radians(turn)
            solid[..., :2] = solid[..., :2] @ [[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]
            solids.append(solid + [x, z, y])
            self.spans += [bool(bridge)] * len(solid)
        self.downs = [area for area in downs if area.intersects(s.box(*low, *high))]
        solids = np.concatenate(solids)
        self.lows, self.highs = solids[..., 2].min(axis=1), solids[..., 2].max(axis=1)
        self.spans = np.array(self.spans, dtype=bool)
        self.solids = s.STRtree(s.convex_hull(s.multipoints(solids[..., :2])))

    def area(self, deck, uses, point, reach):
        """The outline of some surfaces near a point, and a little further. It keeps the outline of each block."""
        found = []
        for use in uses:
            if (deck, use) in self.parts:
                _, tree, blocks = self.parts[deck, use]
                for block in np.unique(blocks[tree.query(point, predicate="dwithin", distance=reach)]).tolist():
                    if (deck, use, block) not in self.merged:
                        whole = merge_triangles(tree.geometries[blocks == block])
                        if not whole.is_valid:
                            whole = s.union_all(tree.geometries[blocks == block], grid_size=.01)
                        self.merged[deck, use, block] = whole
                    found.append(self.merged[deck, use, block])
        return s.union_all(found, grid_size=.01)

    def height(self, deck, uses, xy):
        """The height of some surfaces at a point, or NaN."""
        found = [np.nan]
        for use in uses:
            if (deck, use) in self.parts:
                group, tree, _ = self.parts[deck, use]
                near = tree.query(s.Point(xy), predicate="dwithin", distance=.1)
                if len(near):
                    found.append(np.nanmax([*heights(group[near], np.array([xy])), -np.inf]))
        found = [value for value in found if np.isfinite(value)]
        return max(found, default=np.nan)


DRY = ("walk", "soft")


class Place:
    """The free ground round one thing, on the ground or on a deck."""

    def __init__(self, around, xy, layer):
        """layer is that of the road that a thing belongs to, or None."""
        self.around, point = around, s.Point(xy)
        above, below = (around.height(deck, (*DRY, "road", "cycle"), xy) for deck in (1, 0))
        self.deck = int(np.isfinite(above))
        # Under a flyover a thing stands on the ground, unless it stands on a pavement of the deck.
        if self.deck and above - below > ROOM and (np.isnan(around.height(1, DRY, xy)) if layer is None else layer < 1):
            self.deck = 0
        self.road = around.area(self.deck, ("road",), point, AROUND)
        closed = [self.road, around.area(self.deck, ("wet", "steps", "cycle", "track"), point, AROUND)]
        closed += around.downs
        self.level = above if self.deck else below
        for i in around.walls.query(point, predicate="dwithin", distance=AROUND):
            if np.isnan(self.level) or around.bottoms[i] < self.level + ROOM:
                closed.append(around.walls.geometries[i])
        near = around.solids.query(point, predicate="dwithin", distance=2 * MOVE)
        tall = (around.lows[near] < self.level + ROOM) & (around.highs[near] > self.level + .3)
        closed.extend(around.solids.geometries[near[tall]].tolist())
        near = around.solids.query(point, predicate="dwithin", distance=BESIDE)
        trunks = around.trunks.query(point, predicate="dwithin", distance=AROUND)
        closed.extend(s.buffer(around.trunks.geometries[trunks], TRUNK, quad_segs=2).tolist())
        self.modelled = self.deck and around.spans[near].any()
        self.closed = s.union_all(closed, grid_size=.01)
        self.floor = around.area(self.deck, DRY, point, AROUND)

    def free(self, xy, kind):
        """The nearest point where a thing of this kind can stand, or None."""
        if kind in LAMPS and self.modelled:
            return None
        point = s.Point(xy)
        if self.closed.dwithin(point, CLEAR[kind]) or not self.floor.dwithin(point, .05):
            box = point.buffer(MOVE)
            free = polygonal(s.intersection(self.floor, box, grid_size=.01))
            free = s.difference(free, self.closed.buffer(CLEAR[kind] + .02), grid_size=.01)
            if free.is_empty:
                return None
            point = s.get_point(s.shortest_line(free, point), 0)
        return s.get_coordinates(point)[0]

    def level_ground(self, xy):
        """Whether the ground is level for the length of a stair."""
        steps = [(i * 2.5, j * 2.5) for i in (-1, 0, 1) for j in (-1, 0, 1)]
        found = [self.around.height(self.deck, DRY, xy + step) for step in steps]
        return np.nanmax([*found, -np.inf]) - np.nanmin([*found, np.inf]) < .5

    def front(self, xy, kind):
        """The direction to the road, or for a bench without a road to the path."""
        point = s.Point(xy)
        beside = self.road
        if not beside.dwithin(point, 6 if kind == "bench" else AROUND):
            beside = self.around.area(self.deck, ("walk",), point, AROUND)
            if beside.contains(point):
                beside = beside.boundary
        line = s.get_coordinates(s.shortest_line(point, beside)) if not beside.is_empty else np.zeros((2, 2))
        way = line[1] - line[0]
        length = np.linalg.norm(way)
        return way / length if length > 1e-3 else np.array([0, -1.])

    def fits(self, xy, way, kind):
        """Whether the whole of a long thing stands clear of the road, the walls and the water."""
        if kind not in SIZE:
            return True
        long, deep = SIZE[kind]
        side = np.array([-way[1], way[0]])
        box = s.Polygon([xy + i * long * side + j * deep * way for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        return not self.closed.intersects(box) and self.floor.buffer(.1).contains(box)


def beside_road(place, xy, way):
    """The first point past the edge of the road from a point on it, or None."""
    ray = s.LineString([xy, xy + REACH * way])
    inside = s.get_parts(s.intersection(place.road, ray, grid_size=.001))
    length = sum(part.length for part in inside if part.dwithin(s.Point(xy), .1))
    return xy + (length + .5) * way if 0 < length < REACH - 1 else None


def along_road(xy, roads):
    """The direction of the road through a point as it is drawn, and its tags, or None."""
    tree, tags = roads
    for i in tree.query(s.Point(xy), predicate="dwithin", distance=.1):
        line = tree.geometries[i]
        at = line.project(s.Point(xy))
        ends = s.line_interpolate_point(line, [max(at - 1, 0), min(at + 1, line.length)])
        way = np.subtract(*s.get_coordinates(ends)[::-1])
        if length := np.linalg.norm(way):
            return way / length, tags[i]
    return None


def set_down(around, thing, roads, shelters):
    """Yield the kind, the point, the direction and the height of what one mapped thing becomes."""
    kind, middle, tags = thing
    found = along_road(middle, roads) if kind in ("signal", "beacon") else None
    place = Place(around, middle, level(found[1]) if found else tags["layer"] if kind == "lamp_guess" else None)
    wanted = []
    if kind == "lamp_guess":
        left = np.array([tags["way"][1], -tags["way"][0]])
        spots = [beside_road(place, middle + along * tags["way"], left) for along in (0, 4, -4, 8, -8)]
        spots = [spot for spot in spots if spot is not None]
        # Not in the crown of a tree, where that is possible.
        shaded = [len(around.trunks.query(s.Point(spot), predicate="dwithin", distance=CROWN)) for spot in spots]
        clear = [spot for spot, trees in zip(spots, shaded) if not trees]
        wanted = [(kind, spot, -left) for spot in (clear or spots)[:1]]
    elif kind in ("signal", "beacon"):
        if not found:
            return
        way, street = found
        if kind == "signal" and "backward" in (tags.get("traffic_signals:direction"), tags.get("direction")):
            way = -way
        elif kind == "signal" and street.get("oneway") == "-1":
            way = -way
        # Traffic keeps left. A signal looks back at the traffic, and a beacon stands before each side of the crossing.
        for way in (way,) if kind == "signal" else (way, -way):
            left = np.array([way[1], -way[0]])
            if (spot := beside_road(place, middle, left)) is not None:
                wanted.append((kind, spot - way * (0 if kind == "signal" else 2), -way if kind == "signal" else -left))
    elif kind == "bollard":
        # One in the road closes it to cars, and nothing may stand there.
        wanted = [(kind, middle, None)] if not place.road.dwithin(s.Point(middle), CLEAR[kind]) else []
    elif kind == "cycle_stand":
        count = tags.get("capacity", "")
        count = min(max(1, (int(count) + 1) // 2), 30) if count.isdigit() else 1
        if (xy := place.free(middle, kind)) is not None:
            way = place.front(xy, kind)
            side = np.array([-way[1], way[0]])
            for i in range(count):
                spot = xy + (i - (count - 1) / 2) * APART[kind] * side
                if not place.closed.dwithin(s.Point(spot), CLEAR[kind]):
                    # The hoop lies across its front, and so at a right angle to the kerb.
                    wanted.append((kind, spot, side))
    elif kind == "tube_entrance":
        # OSM does not say how the stair runs, so it runs along the road. One in a building is a door.
        if not place.closed.dwithin(s.Point(middle), .5) and place.level_ground(middle):
            way = place.front(middle, kind)
            wanted = [(kind, middle, np.array([-way[1], way[0]]))]
    else:
        wanted = [(kind, middle, way_of(tags.get("direction")) if kind == "bench" else None)]
    if kind == "bus_stop" and tags.get("shelter") == "yes":
        spot = place.free(middle, kind)
        if spot is not None:
            way = place.front(spot, kind)
            side = np.array([-way[1], way[0]])
            near = shelters.query(s.Point(middle), predicate="dwithin", distance=15)
            tries = [s.get_coordinates(shelters.geometries[i].centroid)[0] for i in near]
            tries += [spot + along * side - back * way for back in (.8, 1.5, 0) for along in (3.5, -3.5, 5.5, -5.5)]
            for xy in tries:
                xy = place.free(xy, "bus_shelter")
                if xy is not None and place.fits(xy, way := place.front(xy, kind), "bus_shelter"):
                    # The shelter has its own pole.
                    wanted = [("bus_shelter", xy, way)]
                    break
    for kind, xy, way in wanted:
        xy = place.free(xy, kind)
        if xy is None:
            continue
        way = place.front(xy, kind) if way is None else way
        # The file has decimetres, and at the edge of a surface they decide the height.
        xy = xy.round(1)
        z = around.height(place.deck, DRY, xy)
        roofs = [around.height(deck, ("road", "cycle"), xy) for deck in (0, 1)]
        if any(-.5 < roof - z < ROOM for roof in roofs) or .3 < around.height(1, DRY, xy) - z < ROOM:
            continue
        # A bench beside a wall that runs at a slant to the road turns along the wall.
        turns = [way @ [[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]] for a in np.radians((0, 30, -30, 60, -60, 90))]
        way = next((way for way in turns if place.fits(xy, way, kind)), None)
        if np.isfinite(z) and way is not None:
            yield kind, xy, way, z


def cell_furniture(job, **finished):
    """Write the file of one cell. Return its size, and how many of each kind it has and lacks."""
    cell, path, things, roads, shelters = job
    around = Surroundings(cell, **finished) if things else None
    roads = s.STRtree([line for line, _ in roads]), [tags for _, tags in roads]
    shelters = s.STRtree(shelters)
    corner, found, lost = np.multiply(cell, CELL), defaultdict(dict), Counter()
    for thing in things:
        rows = list(set_down(around, thing, roads, shelters))
        lost[thing[0]] += not rows
        for kind, xy, way, z in rows:
            x, y = np.rint((xy - corner) * 10).astype(int).tolist()
            # Two of a kind at one spot are one thing that is mapped twice. An estimated lamp keeps away from all.
            near, others = (30, found) if kind == "lamp_guess" else (20 if kind in LAMPS else 4, (kind,))
            if not any(max(abs(x - i), abs(y - j)) <= near for other in others for i, j in found.get(other, ())):
                found[kind][x, y] = [x, y, round(z * 100), round(turn_of(way)) % 360]
    value = {kind: sum((row for _, row in sorted(rows.items())), []) for kind, rows in sorted(found.items())}
    save(path, "street", json.dumps(value, separators=(",", ":")).encode())
    return path.stat().st_size, Counter({kind: len(rows) for kind, rows in found.items()}), lost


def main(extract, every):
    everything = index(True)
    folders = {(col, row): OUT / everything["pieces"][piece] for col, row, piece, *_ in everything["cells"]}
    finished = {"tiles": {(col, row) for _, col, row in listed(everything)}, "folders": folders,
                "kinds": everything["kinds"]}
    text = (OUT / "models.js").read_text()
    finished["models"] = json.loads(text[text.index("(") + 1:text.rindex(")")])
    shown = {row[0] for row in finished["models"]}
    finished["downs"] = [flat(area).buffer(AHEAD) for area, *_ in ways_down(shown) + rooms(shown)]
    things, roads, shelters = mapped(extract)
    lines, areas = s.STRtree([line for line, _ in roads]), s.STRtree(shelters)
    own = defaultdict(list)
    for thing in things:
        own[cell_of(thing[1] * [1, -1] + ORIGIN)].append(thing)
    jobs = []
    for col, row, *_ in index(every)["cells"]:
        box = s.box(*np.multiply((col, row), CELL), *np.multiply((col + 1, row + 1), CELL)).buffer(AROUND)
        jobs.append(((col, row), folders[col, row] / f"street_{col}_{row}.js", own[col, row],
                     [roads[i] for i in lines.query(box)], [shelters[i] for i in areas.query(box)]))
    sizes, total, lost = [], Counter(), Counter()
    with ProcessPoolExecutor(max(1, os.cpu_count() // 2)) as pool:
        for size, count, without in pool.map(partial(cell_furniture, **finished), jobs):
            sizes.append(size)
            total += count
            lost += without
    print(f"{len(sizes)} files with furniture, {sum(sizes) / 1e6:.2f} MB, the largest {max(sizes) / 1e3:.0f} kB")
    print("things:", dict(total.most_common()))
    print("mapped without a free place:", dict(lost.most_common()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extract", nargs="?", default="data/build/centre.osm.pbf")
    parser.add_argument("--all", action="store_true", help="write the cells of every piece")
    options = parser.parse_args()
    main(options.extract, options.all)
