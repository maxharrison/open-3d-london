"""Compact 3D viewer layers, loaded separately from the ground tiles."""

import functools
import json
import os
import subprocess
import sys
import zlib
from collections import defaultdict

import numpy as np
import shapely as s
from scipy.ndimage import map_coordinates
from scipy.spatial import cKDTree

from building_styles import building_class, material, number, resolve, roof_finish, year
from building_types import SMALL, Look, dress, grand, load, looks_at, pick_types, rises, storeys
from cells import cell_of, edges, inside as writes, read_area
from decks import DEPTH
from lidar import DSM, Lidar
from models import AHEAD, replaced, rooms, ways_down, write_models
from planting import grow
from profiles import ROADS
from roofs import Roofs, inset, place_stacks
from scenery import features
from sites import invent
from sides import fit_windows, place_bays, place_doors, place_walls, sort_walls
from towers import KEYS, put_on, read

# The viewer draws these roof shapes. Rarer shapes use the closest one.
SHAPES = {"dome": "dome", "onion": "dome", "pyramidal": "pyramidal", "cone": "pyramidal",
          "hipped": "hipped", "half-hipped": "hipped", "mansard": "mansard", "quadruple_saltbox": "hipped",
          "gabled": "gabled", "side_half-hipped": "gabled", "gambrel": "gabled", "saltbox": "gabled",
          "double_saltbox": "gabled", "round": "round", "skillion": "skillion"}
COMPASS = {d: i * 22.5 for i, d in enumerate("N NNE NE ENE E ESE SE SSE S SSW SW WSW W WNW NW NNW".split())}
# Storey height in metres for converting mapped levels into a height or clearance.
FLOOR = 3.4
# How high the eaves of a semi-detached house are in the survey, in metres.
EAVES = 5.4
# A building that touches a taller one shows it in the survey for this many metres. Below TOWER, the ridge of a roof at
# the wall to the next house looks the same, and the rule would do harm.
OVERHANG, TOWER = 3, 20
# The survey is worth more than a floor count when half of a roof is higher than STRETCH for each floor, or ABOVE all of
# them. Differences up to NEAR say nothing, nor do footprints under SPOT square metres or narrower than 4 m, where the
# survey reads the neighbour. No tree is as tall as TREE. A court of COURT square metres that is open in the survey stays.
STRETCH, ABOVE, NEAR, SPOT, TREE, COURT = 6, 10, 3, 30, 30, 40
# From this height on, a tower that stands alone steps back towards its top.
ALONE = 60
# How far a track bed reaches from the middle of its track, in metres.
TRACK = 4
# Columns, monuments and towers that OSM maps as areas without building=*.
STRUCTURES = {"man_made": ("tower", "chimney", "obelisk", "column"), "historic": ("monument", "memorial")}


@functools.cache
def extract_date():
    """End dates are compared with the extract date, so a rebuild of the same download gives the same map."""
    return subprocess.run(["osmium", "fileinfo", "-g", "header.option.timestamp", "data/raw/london.osm.pbf"],
                          capture_output=True, text=True, check=True).stdout.strip()


def element(tags):
    return f"way/{tags['osm_way_id']}" if tags.get("osm_way_id") else f"relation/{tags['osm_id']}"


def layer(tags):
    value = tags.get("layer", "0")
    return int(value) if value.lstrip("-").isdigit() else 0


def demolished(tags):
    """Buildings tagged demolished, or whose end date precedes the extract, such as
    1 Undershaft (end_date=2025). Compare only as precisely as the date is mapped."""
    ended = tags.get("end_date") or tags.get("demolished:date") or ""
    return "demolished" in (tags.get("building"), tags.get("building:part")) or (
        ended[:1].isdigit() and ended < extract_date()[:len(ended)])


def structure(tags):
    """Draw a mapped structure like a building. scripts/build.sh keeps only those with a height."""
    if tags.get("building") or tags.get("building:part") or not any(
            tags.get(key) in values for key, values in STRUCTURES.items()):
        return tags
    return tags | {"building": "yes", "building:material": tags.get("building:material") or tags.get("material")}


def surface(polygon, sites, lidar):
    """Height of a footprint in the LiDAR surface, and that of half of it, or 0 if there is none to trust. The 2017 to
    2020 survey can predate the building on a construction site. The 90th percentile matches tagged heights."""
    if not lidar or sites.query(polygon.representative_point(), predicate="within").size:
        return 0, 0
    measured = lidar.measure(polygon)
    return (measured["p90"], measured["median"]) if measured else (0, 0)


def only_floors(tags):
    """Whether the height in footprints comes from the floor count alone."""
    return not number(tags.get("height")) and number(tags.get("building:levels")) > 0


def footprints(buildings):
    """Sort mapped buildings and parts as the generator draws them. Return the
    outlines, the parts inside each outline and the parts outside any outline.
    Each row is (polygon, tags, floors, height, clearance). A height of 0 means
    none is mapped: outlines are estimated and parts take their outline's height."""
    outlines, parts = [], []
    for tags, geom in buildings:
        tags = structure(tags)
        is_part = tags.get("building:part") not in (None, "no")
        kind = tags.get("building:part") if is_part else tags.get("building")
        if kind in (None, "no") or tags.get("location") == "underground" or demolished(tags):
            continue
        # Rooms and lift shafts inside a building.
        if is_part and tags.get("indoor") not in (None, "no"):
            continue
        # decks.py draws the bridges.
        if kind == "bridge" or kind == "roof" and not is_part:
            continue
        floors = number(tags.get("building:levels"))
        height = number(tags.get("height"))
        if floors and not height:
            # Roof levels sit above building:levels. Height already includes them.
            height = (floors + number(tags.get("roof:levels"))) * FLOOR
        clearance = number(tags.get("min_height")) or number(tags.get("building:min_level")) * FLOOR
        # Draw construction sites only once they describe the building.
        if kind == "construction" and not (height or tags.get("construction")):
            continue
        # Parts without a height take one from their building below.
        if height and height <= clearance:
            is_part = False
        if not is_part and not tags.get("building"):
            continue
        target = parts if is_part else outlines
        for polygon in s.get_parts(geom.buffer(0)):
            # Spires, columns and the bars of a weather vane can be much smaller than a standalone building. The edge of
            # the map can leave even less.
            if polygon.area >= (.0003 if is_part else 2):
                target.append((polygon, tags, floors, height, clearance))

    # A site outline without a height can repeat the measured buildings inside it.
    # Estimating it as one block would bury them, so skip it.
    measured = s.STRtree([row[0] for row in outlines if row[3]])

    def repeated(polygon):
        inside = measured.geometries[measured.query(polygon, predicate="covers")]
        return len(inside) and s.union_all(inside).area >= .99 * polygon.area

    outlines = [row for row in outlines if row[3] or not repeated(row[0])]

    # Match before simplifying so shared OSM edges coincide.
    index = s.STRtree([row[0] for row in outlines])
    children = [[] for _ in outlines]
    detached = []
    for row in parts:
        polygon = row[0]
        overlap = [(polygon.intersection(index.geometries[i]).area, i) for i in index.query(polygon)]
        area, parent = max(overlap, default=(0, None))
        if area >= .9 * polygon.area:
            children[parent].append(row)
        else:
            detached.append(row)
    return outlines, children, detached


def estimator(outlines, gardens, sites, lidar):
    """Return functions for the heights that OSM does not give. The first two give the height of a footprint, and how it
    was found. missing is for one without a floor count either. Small outlines are sheds. Others use LiDAR or the
    7 nearest outlines with heights, counting each tower once however many parts
    it has. Construction outlines count as sites. counted takes the number of floors. surveyed is for all rows, once
    their outline has a height."""
    heights = np.array([row[3] for row in outlines])
    known = heights > 0
    nearby = cKDTree(s.get_coordinates(s.centroid([row[0] for row in outlines]))[known])
    parks = s.STRtree(gardens)
    sites = s.STRtree(sites + [row[0] for row in outlines if row[1].get("building") == "construction"])

    everyone = s.STRtree([row[0] for row in outlines])
    bridges = s.STRtree([area for _, area in features("bridges")] + [
        line.buffer(5) for kind in ("ways", "rails") for tags, line in features(kind)
        if tags.get("bridge", "no") != "no"])

    def alone(polygon, height, low, parts):
        """The height without the walls and overhangs of a taller building that touches it, which the survey shows
        over the edge of a low one. Half of the footprint stays below low."""
        beside = everyone.query(polygon, predicate="dwithin", distance=.5)
        tall = [part[0] for part in parts if part[3] > .95 * height]
        for i in beside:
            other = heights[i] or surface(everyone.geometries[i], sites, lidar)[1]
            if other > .95 * height:
                tall.append(everyone.geometries[i])
        if not tall:
            return height
        rest = polygon.difference(s.union_all(tall).buffer(OVERHANG))
        if rest.area >= 20:
            return min(height, max(FLOOR, lidar.measure(rest, outline=polygon)["p90"]))
        return max(FLOOR, low)

    def missing(polygon, outline=True, parts=()):
        if outline and (polygon.area < 40 or (
                polygon.area < 200 and parks.query(polygon.centroid, predicate="within").size)):
            return 3.5, "default for a small building"
        # A tower mapped as a part has its own height. Measure the rest of the building without it.
        taller = [part[0] for part in parts if part[3]]
        rest = polygon.difference(s.union_all(taller)) if taller else polygon
        rest = rest if rest.area > 20 else polygon
        height, low = surface(rest, sites, lidar)
        if height > max(TOWER, 2 * low):
            height = alone(rest, height, low, parts)
        # Lower values are cleared sites.
        if height < 3:
            # A small area can have fewer outlines with a height, or none.
            count = min(7, nearby.n)
            near = count and nearby.query(s.get_coordinates(polygon.centroid)[0], k=count)[1]
            height = float(np.median(heights[known][near])) if count else 2 * FLOOR
        return height, "LiDAR p90, or the median of the 7 nearest outlines with heights"

    def counted(polygon, floors):
        # Outside this range the survey shows another building, a cleared site or a taller one overhead.
        height = surface(polygon, sites, lidar)[0]
        if 2 <= height / floors <= 8:
            return height, "LiDAR p90, which fits the floor count"
        return floors * FLOOR, f"{FLOOR} m for each floor"

    def beside(polygon, rows, building):
        """The height of the tallest building or part that touches a footprint."""
        near = everyone.query(polygon, predicate="dwithin", distance=.5)
        return max([*heights[near], *((part[3] or building[3]) for part in rows if building and part[0] is not polygon
                                      and part[0].dwithin(polygon, .5))], default=0)

    def surveyed(row, rows=(), building=None):
        """The row with the height of the survey over its own ground, or the same row where that says nothing better.
        A part without a height would else be as tall as its building, and a ground floor shop mapped as a part would
        leave a hole in it. rows are the parts of the building, and building is the outline around a part."""
        polygon, tags, floors, height, clearance = row
        site = sites.query(polygon.representative_point(), predicate="within").size
        if not lidar or number(tags.get("height")) or tags.get("height", "").startswith("-") or not (
                floors or building or site):
            return row
        usual = height or building[3]
        over = [part[0] for part in rows if not building or (part[3] or building[3]) > usual + 1]
        # Other buildings can stand on a podium. One that covers all of this one is a podium itself.
        over += [other for other in everyone.geometries[everyone.query(polygon, predicate="intersects")]
                 if 1 < other.intersection(polygon).area < .9 * polygon.area]
        free = polygon.difference(s.union_all(over)) if over else polygon
        inner = free.buffer(-2)
        # The walls of taller neighbours reach over the edge.
        found = lidar.measure(free, 2 if inner.area > 12 else 1) if free.area >= SPOT and not inner.is_empty else None
        if not found:
            return row
        low, top = found["median"], found["p90"]
        # What stands far above most of a roof is a plant room or a neighbour, except on a tower without any beside it.
        if top - low > NEAR and (low < ALONE or beside(polygon, rows, building) > low / 2):
            top = low
        if floors:
            # On a building site OSM is newer than the survey, which can show what stood there before.
            better = (not site and low > min(STRETCH / FLOOR * usual, usual + ABOVE)
                      and (tags.get("building:part") if building else tags.get("building")) not in SMALL)
        elif not building:
            better = top > usual
        else:
            # A building newer than the survey is far taller than all that the survey shows there.
            better = low >= 3 and (top > usual or lidar.measure(building[0])["p98"] > .8 * usual)
        if not better or abs(top - usual) <= NEAR or top <= clearance or low < TREE and lidar.rough(free) > .3:
            return row
        # A court under a building of TREE metres is closed already.
        if usual < min(top, TREE):
            # The street can reach into an outline that lies some metres off.
            within = free.intersection((building[0] if building else polygon).buffer(-5))
            if not within.is_empty and lidar.court(within, NEAR) >= COURT:
                return row
            # The survey can show the slot between two tall blocks beside the low part that is mapped for it.
            blocks = [part[0] for part in rows if building and (part[3] or building[3]) > 2 * usual]
            blocks += [everyone.geometries[i] for i in everyone.query(polygon, predicate="dwithin", distance=.5)
                       if heights[i] > 2 * usual]
            slot = s.union_all([polygon, *blocks]).buffer(-5).intersection(polygon.buffer(20)).difference(polygon)
            if blocks and not slot.is_empty and lidar.court(slot, usual + NEAR) >= .5 * free.area:
                return row
        # The survey shows the tracks or the road above the arches of a bridge.
        above = bridges.geometries[bridges.query(free, predicate="intersects")]
        if len(above) and free.intersection(s.union_all(above)).area > .2 * free.area:
            return row
        # Where a tower stands in a wide part, both would now have a wall in one plane, up to the top of the lower one.
        pieces = [piece for piece in s.get_parts(free) if piece.area > 1]
        if building and len(pieces) == 1 and pieces[0].geom_type == "Polygon":
            polygon = pieces[0]
        return polygon, tags, 0, float(top), clearance
    return missing, counted, surveyed


def roof(tags, rings):
    """Return the shape, height and axis angle of a pitched roof, in viewer coordinates."""
    shape = SHAPES.get(tags.get("roof:shape"))
    if not shape or (len(rings) > 1 and shape in ("dome", "pyramidal", "hipped")):
        return None
    outline = rings[0]
    # Ridges run along the longer side unless tagged across. Skillion roofs
    # slope down towards roof:direction, or across the shorter side.
    with np.errstate(divide="ignore", invalid="ignore"):  # GEOS warns on axis-aligned edges.
        box = np.asarray(s.oriented_envelope(s.Polygon(outline)).exterior.coords)
    sides = sorted(np.diff(box[:3], axis=0), key=np.linalg.norm)
    axis = sides[tags.get("roof:orientation") != "across"]
    direction = (tags.get("roof:direction") or "").upper()
    bearing = COMPASS.get(direction, number(direction) if direction else None)
    if shape == "skillion":
        axis = sides[0] if bearing is None else np.array([np.sin(np.radians(bearing)), -np.cos(np.radians(bearing))])
    across = outline @ (axis if shape == "skillion" else [-axis[1], axis[0]]) / np.linalg.norm(axis)
    span = np.ptp(across) / (1 if shape == "skillion" else 2)
    rise = (number(tags.get("roof:height")) or number(tags.get("roof:levels")) * FLOOR
            or np.tan(np.radians(number(tags.get("roof:angle")))) * span)
    return shape, float(rise), float(np.arctan2(axis[1], axis[0]))


def rooftop_plant(polygon, top, seed, lidar):
    """Prefer raised DSM samples on a seeded grid, clear of edges and courtyards."""
    # The largest enclosure has a 4 m half diagonal. Leave another 1.5 m for access.
    inner = polygon.buffer(-5.6)
    if inner.is_empty:
        return []
    rng = np.random.default_rng(seed)
    x, y, right, north = inner.bounds
    step = 6
    xs, ys = np.meshgrid(np.arange(x + rng.uniform(0, step), right, step),
                         np.arange(y + rng.uniform(0, step), north, step))
    centres = np.column_stack((xs.ravel(), ys.ravel()))
    centres = centres[s.contains_xy(inner, *centres.T)]
    if not len(centres):
        return []
    score = rng.random(len(centres))
    if lidar:
        col, row = ~lidar.transform * tuple(centres.T)
        heights = map_coordinates(lidar.dsm, (row - .5, col - .5), order=1, cval=np.nan)
        score += 2 * ((heights > top + .8) & (heights < top + 4))
    # Group smaller condensers near the main enclosure.
    distance = np.linalg.norm(centres - centres[score.argmax()], axis=1)
    score += np.exp(-distance / 12)
    count = min(4, 1 + int(polygon.area / 800))
    return centres[np.argsort(-score)[:count]]


def sided(kind, tags, stately):
    """The tags of a building, with the sides on which it has a front."""
    if "map:sides" in tags or not stately:
        return tags
    return tags | {"map:sides": "all" if kind == "church" else "clear"}


def body(polygon, height, parts):
    """The height that half of a building's ground area stays below, going by its parts and what they leave free."""
    rows, free = [], polygon
    for part in sorted(parts, key=lambda row: -(row[3] or height)):
        if part[1].get("height", "").startswith("-"):
            continue
        rows.append((part[3] or height, free.intersection(part[0]).area))
        free = free.difference(part[0])
    rows.append((height, free.area))
    # A low deck or yard between the blocks says nothing about them.
    rows = [row for row in rows if row[0] >= 4 and row[1]] or [(height, 1)]
    heights, areas = map(np.array, zip(*sorted(rows)))
    return float(heights[np.searchsorted(areas.cumsum(), areas.sum() / 2)])


def couples(outlines, children, kinds, rowed):
    """The semi-detached houses that share a roof, as the first one, the others and the outline of them all."""
    groups = defaultdict(list)
    for i, (row, parts) in enumerate(zip(outlines, children)):
        if kinds[i] == "semi" and not parts:
            groups[rowed[i]].append(i)
    for members in groups.values():
        heights = [outlines[i][3] for i in members]
        whole = s.union_all([outlines[i][0] for i in members]).buffer(.3, join_style="mitre")
        whole = whole.buffer(-.3, join_style="mitre")
        # Halves of very different heights keep their own roofs.
        if len(members) > 1 and max(heights) - min(heights) < 3 and whole.geom_type == "Polygon":
            first, *others = sorted(members, key=lambda i: element(outlines[i][1]))
            yield first, others, s.Polygon(whole.exterior)


def write_objects(out, origin, terrain, layers, streets, passages, decks):
    """Work out the buildings, models and trees. The streets are shapes in the coordinates of the tiles.
    Return what cells.py shares out: the values of all buildings, the cell of each row and the trees. The rows of the
    models come last."""
    def local(xy):
        return (xy - origin) * [1, -1]

    def sample(xy):
        return map_coordinates(terrain, (xy[:, 1] - .5, xy[:, 0] - .5), order=1, mode="nearest")

    # Stacked parts share the outline's ground datum, even on sloping streets.
    gone, modelled = replaced(), replaced(["replaces"])
    # sites.py draws the buildings under construction.
    rising = [geom for tags, geom in features("buildings") if tags.get("building") == "construction"]
    outlines, children, detached = footprints([(tags, geom) for tags, geom in features("buildings")
                                               if element(tags) not in gone and (tags.get("building") != "construction"
                                                                                 or element(tags) in modelled)])
    index = s.STRtree([row[0] for row in outlines])
    lidar = Lidar() if os.path.exists(DSM) else None
    missing, counted, surveyed = estimator(outlines, layers["garden"], layers["construction"] + rising, lidar)
    tunnels = s.STRtree([line for line, *_ in passages])
    tracks = s.STRtree([line.buffer(TRACK) for tags, line in features("rails") if tags.get("tunnel", "no") == "no"])
    blocks = []
    plant = {}
    styles = {}
    facades = {}
    looks = load()

    def wear(kind, likely, stately, tags, members, storey=0, low=0):
        """The look of each member of a building, which are rows with whether they carry the mapped roof. The first
        tags are those of the outline, and low is the height of most of the building."""
        key = element(tags)
        # The old class still decides the roof, the plant and every wall without floors of windows.
        shown = tags | {"map:building:class": kind} if kind in ("church", "glass", "station", "warehouse") and (
            "map:building:class" not in tags and building_class(tags, {}, None) != "monument") else tags
        whole = resolve(shown)
        ours = looks | {kind: looks_at(kind, looks, members[-1][0][0])}
        look = None if kind == "glass" else Look(kind, ours, key, tags, likely)
        result, fronts = [], []
        for (polygon, own, floors, height, _), shaped in members:
            part = own is not tags
            plain = resolve(own, tags, whole[0]) if part else whole
            mapped = part and kind == "glass" and material(own, "building")
            use = Look("office", looks, key, own, None) if mapped and mapped != "glass" else look
            tower = rises(kind, tags, own, height, low) if part and low else None
            if tower == "glass":
                plain, use = resolve(own | {"map:building:class": "glass"}, tags), None
            elif tower:
                use = Look(tower, looks, key, own, None)
            style = use and dress(use, plain, own, tags if part else None)
            if not style:
                result.append([*plain, None, None])
                continue
            pitched = shaped and roof(own, flat_rings(polygon))
            wall = height - (min(pitched[1], height) if pitched else 0)
            tall = wall - (min(style[12], .3 * wall) if style[11] else 0)
            result.append([plain[0], plain[1], style, (use.look["roof"]["finish"], use.tiles()), None])
            # Floors inside a roof that is drawn flat are part of the wall.
            floors += 0 if pitched or not floors else number(own.get("roof:levels"))
            values = tags | own
            steep = pitched[1] if pitched and pitched[0] == "mansard" else 0
            count = storeys(kind, tall, floors, storey, values)
            fronts.append((max(tall, 1), len(result) - 1, use, count, values, steep))
        # The floors of all parts line up, but a church tower does not stretch the floors of the nave.
        for tall, i, use, count, values, steep in fronts:
            if kind != "church":
                tall, _, _, count, *_ = max((front for front in fronts if front[2].kind == use.kind),
                                           key=lambda front: front[0])
            tall = round(tall, 2)
            facade = use.facade(values, result[i][2], count, tall, steep)
            facade[0] = styles.setdefault((*use.back(values, result[i][2], stately), 0, -1), len(styles))
            result[i][4] = facade, tall, use.paint(values, result[i][2])
        return (result, zlib.crc32(key.encode()) % 256, look and look.door(tags), look and look.stack(tags),
                look and look.bays())

    def flat_rings(polygon):
        return [local(np.asarray(r.coords)[:-1]).round(2) for r in s.get_rings(polygon)]

    def ground_at(polygon):
        return sample(local(np.asarray(polygon.exterior.coords)[:-1]))

    def footing(polygon, height, key):
        """The height of the ground that a building stands on. Over or beside a railway that can be the street above the
        tracks or the ground beside them, and the one that brings the roof nearest to the survey counts. A building
        with a model keeps its level, because the model stands on it."""
        base = float(np.median(ground_at(polygon)))
        beside = key not in modelled and len(tracks.query(polygon, predicate="intersects"))
        measured = lidar and beside and lidar.measure(polygon)
        if measured:
            around = sample(local(s.get_coordinates(s.segmentize(polygon.buffer(6).exterior, 3))))
            base = float(np.clip(measured["ground"] + measured["p90"] - height, min(base, measured["ground"]),
                                 max(base, around.max())))
        return base

    def openings(polygon, raised, bottom, top):
        """The passages through a block, as (area, ceiling). The areas run on past its walls."""
        def crosses(line, _, __, ___, deck):
            """Whether a way runs through the block, and does not just end at its wall. A deck clears its whole
            width, because no wall stands on it."""
            if deck is not None:
                return s.area(s.intersection(polygon, line.buffer(1.2, cap_style="flat"))) > .3
            return (s.length(s.intersection(polygon, line)) > .5
                    or line.crosses(polygon) and s.distance(line.boundary, polygon) > .05)

        through = [i for i in tunnels.query(polygon, predicate="dwithin", distance=1.2)
                   if (raised or passages[i][3]) and crosses(*passages[i])]
        # Square caps reach past a wall that the way only touches. Ways side by side share one opening.
        cut = s.union_all([passages[i][0].buffer(passages[i][1] / 2 + .3, cap_style="square") for i in through])
        for area in s.get_parts(cut):
            ceilings = []
            for i in through:
                deck = passages[i][4]
                line = s.intersection(polygon if deck is None else polygon.buffer(1.2), passages[i][0])
                if area.intersects(line):
                    way = local(s.get_coordinates(s.segmentize(line, 2)))
                    level = float((sample(way) if deck is None else decks[deck].field(way)).max())
                    if bottom < level + 1 and top > level:
                        ceilings.append(level + passages[i][2])
            if ceilings:
                yield area, max(ceilings)
        for i, (area, level, ceiling) in enumerate(free):
            if bottom < level + 1 and top > level and s.area(s.intersection(polygon, area)) > .5:
                cleared.add(i)
                # A door runs on into its hall. They overlap by 1 cm, or a wall as thin as a line would stay between.
                yield area.difference(s.union_all([room[0] for room in free[:i]]).buffer(-.01)), ceiling

    downs, free, cleared = s.union_all([area for area, _ in ways_down()]), rooms(), set()
    spans = [s.transform(deck.area, lambda xy: xy * [1, -1] + origin) for deck in decks]
    covered = s.union_all(spans)

    def block(row, base, look, seed, fallback=0, shaped=True, parent=None, siblings=(), storey=0):
        polygon, tags, floors, height, clearance = row
        # Below-ground parts still cover the outline. Never extrude them to its height.
        if tags.get("height", "").startswith("-"):
            return
        height = height or fallback
        rings = flat_rings(polygon)
        # A wall in the ground would show below the ceiling of a station under it.
        hall = not clearance and polygon.intersection(downs).area > 1
        bottom = base + clearance if clearance else float(ground_at(polygon).min()) - (not hall)
        top = base + height
        # A thin raised part inside a bridge is its deck.
        if top <= bottom or clearance and top - bottom < 3 and polygon.intersection(covered).area > .7 * polygon.area:
            return
        # A building that only just shows above a road deck stands under it. Keep that part below the deck.
        for deck, span in zip(decks, spans):
            over = polygon.intersection(span)
            if over.area < 1:
                continue
            level = deck.field(local(s.get_coordinates(over)))
            limit = float(level.min()) - DEPTH - .1
            if bottom < limit < top < level.max() + 3:
                for part, tall in ((polygon.difference(span), height), (over, limit - base)):
                    for piece in s.get_parts(part):
                        if piece.area > .5:
                            block((piece, tags, floors, tall, clearance), base, look, seed, shaped=False,
                                  parent=parent, siblings=siblings, storey=storey)
                return
        name, pitch, style, usual, front = look
        pitched = shaped and roof(tags, rings)
        rise = min(pitched[1], top - bottom) if pitched else 0
        parent = parent or {}
        mat, style = roof_finish(tags, parent, name, style, rise > .1, seed, *(usual or ()))
        # A glass roof on a curtain wall that spans several storeys is part of the facade.
        glazed = mat == "glass" and style[-2] and rise >= 3 * pitch
        wall = height if glazed else height - rise
        # A part without levels follows the storeys of its outline, within office floor heights.
        if storey and not floors and "map:storey:height" not in parent | tags:
            pitch = min(max(storey, 3), 5)
        skipped = number(tags.get("building:min_level"))
        # Negative counts keep raised walls aligned to the shared datum when
        # the number of skipped floors is unknown.
        count = max(1, int(floors - skipped) if floors > skipped else round((wall - clearance) / pitch))
        if name == "church" or (name == "station" and not floors and "map:storey:height" not in tags):
            count = 1
        elif clearance and not (skipped and floors > skipped):
            count = -max(1, int(floors) or round(wall / pitch))

        def add(rings, bottom, top, count):
            facade, tall, paint = front or (None, 0, 0)
            blocks.append([[r.ravel().tolist() for r in rings], round(bottom, 2), round(top, 2),
                           round(base, 2), count, styles.setdefault((*style, -1), len(styles)), seed,
                           facades.setdefault(json.dumps(facade), len(facades)) if facade else -1, "", tall,
                           paint if bottom <= base else 0])

        for part in s.get_parts(polygon.difference(s.union_all([downs, *(room[0] for room in free)]))) if hall else ():
            if part.area > 1:
                add(flat_rings(part), bottom - 1, bottom, -1)
        # Cut passages out of the lowest storeys. The storeys above keep the whole footprint, so the roof stays
        # in one piece.
        holes = list(openings(polygon, layer(parent) > 0 or layer(tags) > 0, bottom, top))
        if holes:
            # A roof that starts near the ground, such as a tall dome, would close the passage.
            rise = min(rise, max(0, height - 2.8))
            wall = height if glazed else height - rise
            # The viewer spaces floors by the facade, or evenly up to the band at the top of the wall.
            total = abs(count)
            band = min(style[12], .3 * wall) if style[11] else 0
            if front:
                levels = np.cumsum([row[0] for row in front[0][1]]) * front[1]
            else:
                levels = np.arange(1, total + 1) * (wall - band) / total
            lowest = 1 + int(np.searchsorted(levels[:-1], max(ceiling for _, ceiling in holes) - base - .06))
            floor = min(base + levels[lowest - 1] - .02, top - rise - (0 if rise > .1 else .3))
            solid = polygon.difference(s.union_all([area for area, _ in holes]))
            for part in s.get_parts(solid):
                if part.area >= 2:
                    add(flat_rings(part), bottom, floor, min(lowest, total))
            for area, ceiling in holes:
                ceiling = min(ceiling, floor - .1)
                for part in s.get_parts(polygon.intersection(area)):
                    if part.area < .5:
                        continue
                    # The viewer draws no underside, so a thin slab makes the ceiling.
                    add(flat_rings(part), ceiling, ceiling + .1, -lowest)
                    if floor - ceiling > .15:
                        add(flat_rings(part), ceiling + .1, floor, -lowest)
            bottom, count = floor, -total
        add(rings, bottom, top, count)
        if rise > .1:
            blocks[-1] += [pitched[0], round(rise, 2), round(pitched[2], 3)] + [1] * glazed
        elif (height >= 13 and polygon.area >= 350 and mat in ("gravel", "bitumen", "concrete")
              and name not in ("church", "monument", "terrace") and not pitched and not usual):
            context = parent | tags
            built = year(context)
            if (any(context.get(key) for key in ("historic", "heritage", "listed_status"))
                    or (built and built < 1945) or tags.get("building:part") == "roof"):
                return
            higher = [part[0] for part in siblings if (part[3] or fallback) > height]
            exposed = polygon.difference(s.union_all(higher)) if higher else polygon
            if exposed.area < 350:
                return
            units = rooftop_plant(exposed, top, seed, lidar)
            if len(units):
                plant[len(blocks) - 1] = local(units).round(1).ravel().tolist()

    # Which building each row belongs to, and the tags of each building.
    owners, owned, wanted, smoking, bayed, homes_in = [], [], [], [], [], []
    # The tags of the part that a row shows.
    parted = {}
    # What each OSM building became, for the models that stand in for it.
    drawn = defaultdict(list)
    inside = defaultdict(set)

    def record(tags, polygon, base, first):
        drawn[element(tags)].append((polygon, base, float(ground_at(polygon).min()), list(range(first, len(blocks))),
                                     building_class(tags, {}, None) == "monument"))

    mapped_heights = [row[3] for row in outlines]
    for i, (row, rows) in enumerate(zip(outlines, children)):
        polygon, tags, floors, height, clearance = row
        # A small plinth can be mapped separately around a taller monument.
        if tags.get("building") == "yes" and not floors and polygon.area < 50 and any(
                outlines[i][1].get("historic") == "monument" and outlines[i][3] > height
                for i in index.query(polygon, predicate="contains")):
            tags = tags | {"historic": "monument"}
        # So can a gate pier or the base of a statue. A tiny outline that says no more and touches no house is not one.
        if tags.get("building") == "yes" and polygon.area < 12 and not rows and not any(
                key in ("shop", "amenity", "name", "office") or key.startswith("addr:") for key, value in tags.items()
                if value) and all(outlines[i][0].area < 30 for i in
                                  index.query(polygon, predicate="dwithin", distance=.4)):
            tags = tags | {"historic": "monument"}
        if not height:
            height = missing(polygon, parts=rows)[0]
        elif only_floors(tags) and not rows:
            height = counted(polygon, floors + number(tags.get("roof:levels")))[0]
        outlines[i] = whole = surveyed((polygon, tags, floors, height, clearance), rows)
        children[i] = [surveyed(part, rows, whole) for part in rows]
    detached = [surveyed((*row[:3], row[3] or missing(row[0], outline=False)[0], row[4])) for row in detached]
    # The walls of a building that is going up are those of a finished one.
    works = invent(outlines, gone | modelled, streets, np.array(origin), terrain, sample)
    outlines += works["walls"]
    children += [[] for _ in works["walls"]]
    mapped_heights += [row[3] for row in works["walls"]]
    modelled |= {element(row[1]) for row in works["walls"]}
    names = [(tags["name"], line) for tags, line in features("ways")
             if tags.get("name") and (tags["highway"] in ROADS or tags["highway"] in ("pedestrian", "footway"))]
    bodies = [body(row[0], row[3], rows) if rows else row[3] for row, rows in zip(outlines, children)]
    kinds, stucco, rowed = pick_types(
        outlines + detached, bodies + [row[3] for row in detached],
        [*features("use_points"), *features("use_areas")], names, [area for _, area in features("districts")])

    # A pair of houses has one roof and one face, so draw it as one building.
    spare, homed = set(), {}
    for first, others, whole in couples(outlines, children, kinds, rowed):
        members = [outlines[i] for i in (first, *others)]
        bodies[first] = float(np.mean([row[3] for row in members]))
        # The ridge runs along the whole pair.
        tags = {key: value for key, value in members[0][1].items() if key != "roof:orientation"}
        outlines[first] = whole, tags, max(row[2] for row in members), bodies[first], members[0][4]
        spare |= set(others)
        homed[element(tags)] = 1 + len(others)
    # A home whose neighbour is of another type is an older house, and not half of a pair.
    kinds = ["victorian" if kind == "semi" and (i >= len(outlines) or element(outlines[i][1]) not in homed) else kind
             for i, kind in enumerate(kinds)]
    left = [i for i in range(len(kinds)) if i not in spare]
    kinds, stucco = ([values[i] for i in left] for values in (kinds, stucco))
    left = [i for i in left if i < len(outlines)]
    outlines, children, bodies, mapped_heights = ([rows[i] for i in left]
                                                  for rows in (outlines, children, bodies, mapped_heights))
    index = s.STRtree([row[0] for row in outlines])

    # A building belongs to the cell of a fixed point inside its outline.
    points = [s.get_coordinates(row[0].representative_point())[0] for row in outlines + detached]
    homes = [cell_of(point) for point in points]
    # The piece of the map on the other side has to agree about those that cross its edge.
    about = read_area()
    edge = s.box(*edges(about["first"], about["last"])).boundary
    shared = defaultdict(list)
    for row, home in zip(outlines + detached, homes):
        if row[0].intersects(edge):
            shared[element(row[1])].append(home)
    homes = [home if writes(point, about) else None for home, point in zip(homes, points)]

    # An outline without a mapped roof or parts takes what the survey shows.
    if lidar:
        roofs, near = Roofs(lidar), s.STRtree([line for _, line in names])
        for i, (row, rows, kind) in enumerate(zip(outlines, children, kinds)):
            if not rows and "roof:shape" not in row[1] and kind != "glass" and names:
                usual = looks_at(kind, looks, row[0])[0]["roof"]["shape"]
                street = near.geometries[near.nearest(row[0])]
                joined = len(index.query(row[0], predicate="dwithin", distance=.4)) > 1
                seen = roofs.read(row[0], row[3], usual, street, joined)
                if kind == "semi" and "roof:shape" not in seen and (seen := roofs.hipped(row[0], row[3])):
                    seen["roof:shape"] = usual
                outlines[i] = row[0], row[1] | seen, *row[2:]
            elif SHAPES.get(row[1].get("roof:shape")) in ("gabled", "hipped", "pyramidal") and not any(
                    number(row[1].get(f"roof:{size}")) for size in ("height", "levels", "angle")):
                rise = roofs.rise(row[0], row[3])
                outlines[i] = row[0], row[1] | {"roof:height": f"{rise:.1f}"}, *row[2:]
            if kind == "semi" and "roof:height" in outlines[i][1]:
                # Two floors fit below the eaves.
                rise = max(1.5, min(number(outlines[i][1]["roof:height"]), row[3] - EAVES))
                outlines[i] = row[0], outlines[i][1] | {"roof:height": f"{rise:.1f}"}, *row[2:]

    minsters = s.STRtree([row[0] for row, kind in zip(outlines, kinds) if kind == "church" and row[0].area > 2000])

    def standing(kind, polygon, tags, plastered):
        """What the walls are probably made of where OSM does not say, and whether the building is a grand one."""
        precinct = kind in ("period", "office", "school") and len(
            minsters.query(polygon, predicate="dwithin", distance=.4)) > 0
        listed = kind == "church" and (tags.get("heritage") or tags.get("listed_status"))
        return "stucco" if plastered else "stone" if precinct or listed else None, grand(
            kind, tags, polygon.area, precinct)

    for (polygon, tags, floors, height, clearance), rows, mapped, low, kind, plastered in zip(
            outlines, children, mapped_heights, bodies, kinds, stucco):
        base = footing(polygon, height, element(tags))
        storey = mapped / (floors + number(tags.get("roof:levels"))) if floors else 0
        whole = polygon, tags, floors, height, clearance
        likely, stately = standing(kind, polygon, tags, plastered)
        members = [((*row[:3], row[3] or height, row[4]), True) for row in rows] + [(whole, not rows)]
        worn, seed, door, stack, bay = wear(kind, likely, stately, tags, members, storey, low)
        for row, look in zip(rows, worn):
            first = len(blocks)
            block(row, base, look, seed, height, parent=tags, siblings=rows, storey=storey)
            record(row[1], row[0], base, first)
            parted |= dict.fromkeys(range(first, len(blocks)), row[1])
            inside[element(tags)].add(element(row[1]))
        outline, first = polygon, len(blocks)
        if rows:
            # Outlines that nearly meet leave slivers between the parts.
            polygon = polygon.difference(s.union_all([row[0] for row in rows]))
            polygon = polygon.intersection(polygon.buffer(-.25).buffer(.3, join_style="mitre"))
        else:
            polygon = polygon.simplify(.15)
        for remainder in s.get_parts(polygon):
            # What the parts of a building leave over can be a sliver as tall as the whole.
            if remainder.area >= 2 and (not rows or height < 15 * remainder.area ** .5):
                block((remainder, tags, floors, height, clearance), base, worn[-1], seed, shaped=not rows)
        record(tags, outline, base, first)
        owners += [len(owned)] * (len(blocks) - len(owners))
        owned.append(sided(kind, tags, stately))
        wanted.append(door)
        smoking.append(stack)
        bayed.append(bay)
        homes_in.append(homed.get(element(tags), 0) if kind == "semi" else 0)
    # The outline of a building under construction is not drawn, but its finished parts are.
    towering = [(geom, {key: tags[key] for key in KEYS if tags.get(key)}) for tags, geom in features("buildings")
                if tags.get("building") == "construction" and tags.get("map:tower")]
    for row, kind, plastered in zip(detached, kinds[len(outlines):], stucco[len(outlines):]):
        base, first = float(np.median(ground_at(row[0]))), len(blocks)
        likely, stately = standing(kind, row[0], row[1], plastered)
        worn, seed, door, stack, bay = wear(kind, likely, stately, row[1], [(row, True)])
        block(row, base, worn[0], seed)
        record(row[1], row[0], base, first)
        owners += [len(owned)] * (len(blocks) - len(owners))
        middle = row[0].representative_point()
        styled = next((tags for geom, tags in towering if geom.contains(middle)), {})
        owned.append(sided(kind, row[1], stately) | styled)
        wanted.append(door)
        smoking.append(stack)
        bayed.append(bay)
        homes_in.append(0)
    walks = [geom for tags, geom in [*features("ways"), *features("areas")]
             if (tags.get("area:highway") or tags.get("highway")) in ("pedestrian", "footway", "path", "steps")
             and tags.get("tunnel", "no") == "no" and tags.get("indoor", "no") == "no" and layer(tags) >= 0
             and tags.get("access") not in ("private", "no")]
    # Big buildings turn a front to the water and to a park.
    spaces = [geom for _, geom in features("river")] + [
        geom for tags, geom in features("areas") if geom.area > 5000 and tags.get("access") not in ("private", "no")
        and (tags.get("leisure") in ("park", "garden") or tags.get("landuse") == "recreation_ground"
             or tags.get("natural") == "water" and tags.get("water") not in ("canal", "lock"))]
    walls = sort_walls(blocks, owners, *([s.transform(geom, local) for geom in group]
                                         for group in ([line for _, line in names], walks, spaces)), owned)
    for k, row in enumerate(blocks):
        if "mansard" in row:
            top = inset(walls[k], row[12]) if k in walls else None
            if top:
                row[11:] = ["mansard", row[12], 0, 0, top]
            else:
                # It is too narrow for a flat top.
                row[11] = "gabled" if len(row[0]) > 1 else "hipped"
    styles, facades = list(styles), [json.loads(facade) for facade in facades]
    entrances = [(local(s.get_coordinates(point)[0]), tags["entrance"]) for tags, point in features("entrances")
                 if tags.get("entrance", "no") not in ("no", "garage")]
    raised = s.STRtree([deck.area for deck in decks])

    def pavement(point, base):
        """The level at a door, on the terrain or on a deck. A flyover passes far above the ground of a building."""
        found = raised.query(s.Point(point), predicate="within")
        return min([float(sample(point[None])[0]), *(float(decks[i].field(point[None])[0]) for i in found)],
                   key=lambda level: abs(level - base))

    fit_windows(blocks, walls, owners, homes_in, styles, facades)
    wanted = [door and door | {"homes": homes} for door, homes in zip(wanted, homes_in)]
    doors = place_doors(blocks, walls, owners, styles, facades, wanted, entrances, pavement)
    stacks = place_stacks(blocks, walls, owners, smoking)
    carriageways = s.STRtree([s.transform(shape, local) for kind in ("road", "paved_road", "sett_road")
                              for shape in layers[kind]])
    place_bays(blocks, walls, owners, homes_in, bayed, styles, facades, carriageways)
    lawns = s.STRtree([s.transform(shape, local) for shape in layers["grass"]])
    place_walls(blocks, walls, owners, homes_in, styles, facades, carriageways, lawns, sample)
    for k, (row, owner) in enumerate(zip(blocks, owners)):
        tower = read(owned[owner], parted.get(k))
        if tower:
            put_on(row, tower, styles, facades)
    models = write_models(out, drawn, inside, lambda point: float(sample(local(np.array([point], dtype=float)))[0]))

    # The survey shows the roof of a building that a model stands in for, so no tree grows there either.
    stands = [geom for tags, geom in features("buildings") if element(tags) in gone]
    # No tree stands in the way down into a model.
    solid = s.STRtree([p for p, *_ in outlines + detached] + stands + layers["river"] + layers["lake"] + [covered]
                      + [area.buffer(AHEAD) for area, *_ in ways_down() + free]
                      + works["outlines"])
    roads = s.STRtree(layers["road"] + layers["paved_road"] + layers["sett_road"])
    paths = s.STRtree(layers["asphalt_path"] + layers["cycleway"] + layers["paved_cycleway"] + layers["steps"])
    trees = []
    for tags, point in features("trees"):
        if tags.get("natural") != "tree":
            continue
        # Mapped trees and road edges are both a little out. Move a tree that is just inside the road to its edge.
        spot = point
        if roads.query(point, predicate="within").size:
            road = s.union_all(roads.geometries[roads.query(point.buffer(3), predicate="intersects")])
            edge = s.get_coordinates(s.shortest_line(point, road.boundary))
            depth = max(np.linalg.norm(edge[1] - edge[0]), .01)
            spot = s.Point(edge[1] + (edge[1] - edge[0]) / depth * .5)
            if depth > 1.5 or road.contains(spot):
                continue
        if solid.query(spot, predicate="within").size:
            continue
        xy = local(s.get_coordinates(spot))
        key = tags["osm_id"]
        seed = zlib.crc32(key.encode()) if key.startswith("local:") else int(key)
        row = [*xy[0].round(2).tolist(), seed, round(float(sample(xy)[0]), 2)]
        size = lidar and lidar.tree(point)
        trees.append(row + [round(v, 1) for v in size] if size else row)
    if lidar:
        trees = grow(trees, lidar, np.array(origin), solid, roads, paths, sample)
    for i in set(range(len(free))) - cleared:
        x, y = s.get_coordinates(free[i][0].centroid)[0]
        print(f"No building stands over the room at E{x:.0f} N{y:.0f}", file=sys.stderr)
    print(f"{len(blocks)} buildings, {len(models)} models, {len(trees)} trees", file=sys.stderr)
    return ([styles, blocks, plant, facades, doors, stacks], [homes[owner] for owner in owners], trees, models, shared,
            works)
