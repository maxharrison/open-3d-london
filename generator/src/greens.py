"""Open ground that nobody mapped: the beds of railways, lawns and gardens far enough from the streets, and paving
everywhere else."""

import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import shapely as s
from scipy.sparse import coo_array
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from cells import CELL, ORIGIN, read_area
from decks import polygonal
from models import halls
from scenery import features

# Land that is paved where nothing says otherwise.
HARD = {"landuse": ("retail", "commercial", "industrial", "railway", "construction", "brownfield", "garages", "port",
                    "depot", "military", "quarry", "landfill", "education", "governmental"),
        "amenity": ("parking", "marketplace", "bus_station", "fuel", "school", "college", "university", "hospital",
                    "prison", "police", "fire_station", "events_venue", "conference_centre", "kindergarten"),
        "leisure": ("marina", "stadium", "sports_centre", "water_park", "track", "outdoor_seating", "pitch",
                    "playground"),
        "natural": ("water", "wetland", "mud", "beach", "shingle", "sand", "bare_rock"),
        "aeroway": ("aerodrome", "apron"), "tourism": ("zoo", "attraction", "museum", "theme_park"),
        "man_made": ("wastewater_plant", "water_works", "works", "pier", "bridge")}
STREETS = ("road", "paved_road", "sett_road", "bus_lane")
# Metres that a lawn keeps from the edge of a road, a path and a building.
ROAD, PATH, WALL = 6, 1, 1.5
# Half the least width of a lawn in a housing area and elsewhere, and its least area in square metres.
HOUSING, ELSEWHERE = 3, 8
SMALLEST = 80
# The width of a suburban pavement. Behind it, gardens run up to the walls, and are cut only by the way to each door or
# by a drive. A garden is at least this many square metres.
PAVEMENT, WAY, DRIVE, PLOT = 2, 1.1, 2.7, 6
# The share of homes with a drive, and how far their doors are from the middle, in metres.
DRIVES, ASIDE = .4, 1.7
# A home in a suburb stands alone, in a pair or in a short row, and has this many square metres. A garden belongs to it
# up to this far away. Streets with no building this near are taken for a suburb that nobody has mapped yet.
SHORT, HOME, AROUND = 4, (35, 200), 25
# Half the width of the bed of a track, and half the gap between two beds that is part of them. Platforms stand on it.
BED, BETWEEN = 3, 6
# An island up to so many square metres between the tracks is ballast too.
ISLAND = 1000
# Every place decides by what lies this near.
REACH = ROAD + 2 * ELSEWHERE


def lawns(box, roads, others, buildings, housing, hard, homes, doors, drives):
    """The lawns in one square of the map, and the front gardens. homes are the buildings of the suburbs."""
    area = box.buffer(REACH, join_style="mitre")
    # Snapping to the grid can leave lines beside the shapes.
    zone = polygonal(s.union_all(housing, grid_size=.01))
    streets = polygonal(s.union_all(roads, grid_size=.01))
    shut = polygonal(s.union_all([*s.buffer(others, PATH), *s.buffer(buildings, WALL), *hard], grid_size=.01))
    ways = [] if streets.is_empty else [
        way.buffer(wide / 2, cap_style="flat") for points, wide in ((doors, WAY), (drives, DRIVE))
        for way in s.shortest_line(points, streets) if way.length < 2 * AROUND]
    kept = polygonal(s.union_all([shut, streets.buffer(ROAD), *ways], grid_size=.01))
    free = polygonal(area.difference(kept, grid_size=.01))
    gardens = polygonal(free.intersection(zone, grid_size=.01))
    found = [gardens.buffer(-HOUSING).buffer(HOUSING), free.buffer(-ELSEWHERE).buffer(ELSEWHERE)]
    # In a suburb the gardens begin right behind the pavement.
    open_ground = area.difference(s.union_all(s.buffer(buildings, AROUND)))
    suburb = polygonal(s.union_all([*s.buffer(homes, AROUND), open_ground]).intersection(zone))
    closed = [*others, *buildings, *hard, streets.buffer(PAVEMENT), *ways]
    fronts = polygonal(suburb.difference(polygonal(s.union_all(closed, grid_size=.01)), grid_size=.01))
    # Slivers beside a wall or a path are paving.
    fronts = fronts.buffer(-.4, join_style="mitre").buffer(.4, join_style="mitre", mitre_limit=2)
    return [simpler(shape, box) for shape in (s.union_all(found, grid_size=.01), fronts)]


def simpler(shape, box):
    """The part of a shape in a square, with fewer corners. Its corners on the edge of the square stay, because the
    next square goes on from there, and can lie in another piece of the map."""
    shape = polygonal(shape.intersection(box, grid_size=.01))
    if shape.is_empty:
        return shape
    lines = s.simplify(s.get_parts(s.line_merge(shape.boundary.difference(box.boundary))), .1)
    faces = s.get_parts(s.polygonize(s.get_parts(s.union_all([*lines, box.boundary]))))
    return s.union_all(faces[s.contains(shape, s.point_on_surface(faces))])


def suburban(shapes):
    """The homes that stand alone, in pairs or in short rows, the points where their doors are, and those of their
    drives. The door of an end house is on its outer side."""
    tree, area = s.STRtree(shapes), s.area(shapes)
    a, b = tree.query(shapes, predicate="dwithin", distance=.4)
    row = connected_components(coo_array((np.ones(len(a)), (a, b)), shape=(len(shapes),) * 2))[1]
    homes = (np.bincount(row)[row] <= SHORT) & (area > HOME[0]) & (area < HOME[1])
    if not homes.any():
        return [], [], []
    large = area > HOME[0]
    middle = s.get_coordinates(s.centroid(shapes))
    near = cKDTree(middle[large]).query(middle[homes], k=min(20, large.sum()))[1].reshape(homes.sum(), -1)
    homes = np.flatnonzero(homes)[homes[large][near].mean(axis=1) > .5]
    group = np.stack([np.bincount(row, middle[:, i]) for i in (0, 1)], axis=1) / np.bincount(row)[:, None]
    out = middle[homes] - group[row[homes]]
    far = np.linalg.norm(out, axis=1, keepdims=True)
    door = middle[homes] + ASIDE * np.where(far > 2, out / np.maximum(far, 1e-9), 0)
    # The same home has a drive in every build.
    drive = np.array([zlib.crc32(np.round(point, 1).tobytes()) % 100 < 100 * DRIVES for point in door], dtype=bool)
    return shapes[homes], s.points(door[~drive]), s.points(door[drive])


def track_beds(rails):
    """The beds of the railways on the ground, and the ground below the others, which is no lawn."""
    beds, below, built = [], [], s.union_all([area for area, _, rails in halls() if rails])
    for tags, line in rails:
        if "hidden" in tags:
            continue
        # A track can meet the floor of a station at an angle, so let its bed run on before the cut.
        cap = "square" if line.boundary.dwithin(built, .1) else "flat"
        (below if "deck" in tags else beds).append(line.buffer(BED, cap_style=cap))
    found = []
    for shapes in (beds, below):
        area = polygonal(s.union_all(shapes, grid_size=.01).buffer(BETWEEN).buffer(-BETWEEN))
        holes = [s.Polygon(ring) for part in s.get_parts(area) for ring in part.interiors]
        area = s.union_all([area, *(hole for hole in holes if hole.area < ISLAND)], grid_size=.01)
        found.append(s.get_parts(polygonal(area.difference(built))).tolist())
    return found


def draw(net, rails):
    """Add the beds of the railways and the lawns to the street layers of the ground. rails has the tags and lines."""
    paint = ("marking", "yellow_marking", "crossing")
    trees = {"roads": [p for kind in STREETS for p in net.layers[kind]],
             "others": [p for kind, layer in net.layers.items() if kind not in STREETS + paint for p in layer],
             "buildings": [geom.buffer(0) for tags, geom in features("buildings") if tags.get("building", "no") != "no"
                           and tags.get("location") != "underground"],
             "housing": [], "hard": []}
    trees["homes"], trees["doors"], trees["drives"] = suburban(np.array(trees["buildings"], dtype=object))
    for tags, geom in features("zones"):
        if any(tags.get(key) in values for key, values in HARD.items()):
            trees["hard"].append(geom.buffer(0))
        elif tags.get("landuse") == "residential":
            trees["housing"].append(geom.buffer(0))
    beds, below = track_beds(rails)
    trees["hard"] += beds + below
    net.layers["ballast"] += beds
    trees = {name: s.STRtree(shapes) for name, shapes in trees.items()}
    if len(trees["roads"].geometries):
        west, south, east, north = s.total_bounds(trees["roads"].geometries)
        first, last = (np.floor((np.array(corner) - ORIGIN) * [1, -1] / CELL).astype(int)
                       for corner in ((west, north), (east, south)))
    else:
        first, last = (read_area()[key] for key in ("first", "last"))
    with ProcessPoolExecutor() as pool:
        jobs = []
        for col in range(first[0], last[0] + 1):
            for row in range(first[1], last[1] + 1):
                x, y = ORIGIN + np.array([col, row]) * CELL * [1, -1]
                box = s.box(x, y - CELL, x + CELL, y)
                around = box.buffer(REACH + 2 * AROUND)
                near = {name: tree.geometries[np.sort(tree.query(around))] for name, tree in trees.items()}
                jobs.append(pool.submit(lawns, box, **near))
        for shapes, least in zip(zip(*(job.result() for job in jobs)), (SMALLEST, PLOT)):
            net.layers["grass"].extend(part for part in s.get_parts(s.union_all(shapes, grid_size=.01))
                                       if part.geom_type == "Polygon" and part.area > least)
