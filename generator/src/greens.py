"""Open ground that nobody mapped: lawns and gardens far enough from the streets, and paving everywhere else."""

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import shapely as s

from cells import CELL, ORIGIN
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
# Every place decides by what lies this near.
REACH = ROAD + 2 * ELSEWHERE


def lawns(box, roads, others, buildings, housing, hard):
    """The lawns in one square of the map."""
    area = box.buffer(REACH, join_style="mitre")
    taken = [*s.buffer(roads, ROAD), *s.buffer(others, PATH), *s.buffer(buildings, WALL), *hard]
    taken = s.union_all(taken, grid_size=.01)
    free = area.difference(taken, grid_size=.01)
    homes = free.intersection(s.union_all(housing, grid_size=.01), grid_size=.01)
    found = [homes.buffer(-HOUSING).buffer(HOUSING), free.buffer(-ELSEWHERE).buffer(ELSEWHERE)]
    # Simplify each square on its own, so that two pieces of the map get the same lawns on both sides of their line.
    return s.union_all(found, grid_size=.01).simplify(.1).intersection(box, grid_size=.01)


def draw(net):
    """Add the lawns to the street layers of the ground."""
    paint = ("marking", "yellow_marking", "crossing")
    trees = {"roads": [p for kind in STREETS for p in net.layers[kind]],
             "others": [p for kind, layer in net.layers.items() if kind not in STREETS + paint for p in layer],
             "buildings": [geom.buffer(0) for tags, geom in features("buildings") if tags.get("building", "no") != "no"
                           and tags.get("location") != "underground"],
             "housing": [], "hard": []}
    for tags, geom in features("zones"):
        if any(tags.get(key) in values for key, values in HARD.items()):
            trees["hard"].append(geom.buffer(0))
        elif tags.get("landuse") == "residential":
            trees["housing"].append(geom.buffer(0))
    trees = {name: s.STRtree(shapes) for name, shapes in trees.items()}
    west, south, east, north = s.total_bounds(trees["roads"].geometries)
    first, last = (np.floor((np.array(corner) - ORIGIN) * [1, -1] / CELL).astype(int)
                   for corner in ((west, north), (east, south)))
    with ProcessPoolExecutor() as pool:
        jobs = []
        for col in range(first[0], last[0] + 1):
            for row in range(first[1], last[1] + 1):
                x, y = ORIGIN + np.array([col, row]) * CELL * [1, -1]
                box = s.box(x, y - CELL, x + CELL, y)
                around = box.buffer(REACH + ROAD)
                near = {name: tree.geometries[np.sort(tree.query(around))] for name, tree in trees.items()}
                jobs.append(pool.submit(lawns, box, **near))
        found = s.union_all([job.result() for job in jobs], grid_size=.01)
    net.layers["grass"].extend(part for part in s.get_parts(found)
                               if part.geom_type == "Polygon" and part.area > SMALLEST)
