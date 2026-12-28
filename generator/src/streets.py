"""Build street surfaces in British National Grid metres and paint the static map."""

import json
import re
import sys
from collections import Counter, defaultdict

import numpy as np
import rasterio
import shapely
from rasterio.enums import Resampling
from rasterio.features import rasterize
from rasterio.windows import from_bounds
from scipy.ndimage import distance_transform_edt, gaussian_filter1d, median_filter
from shapely import (STRtree, area, contains_xy, convex_hull, distance, get_parts, get_rings, intersection,
                     line_merge, linestrings, multipoints, points, prepare, segmentize, to_geojson)
from shapely import transform as shapely_transform
from shapely.geometry import LineString, MultiPoint, Point, Polygon, shape
from shapely.ops import substring

import airfield
import greens
from cells import edges, read_area
from kerbs import Kerbs
from decks import split
from tiles import GUIDE, MAP, build_tiles
from profiles import PATHS, ROADS, kerb_samples, metres, on_ground, road_profiles, way_width
from scenery import cover, features

# A longer driveway, in metres, is a street.
DRIVE = 40
# Clear height in metres of a passage through a building. Other roads get 4.5.
HEADROOM = {"service": 3.2, "residential": 4, "unclassified": 4, "living_street": 4} | dict.fromkeys(PATHS, 2.6)
# Paint order keeps pavements under intersections and crossings over the road.
COLOURS = {"river": (74, 109, 115),
           "garden": (108, 130, 73), "construction": (165, 135, 99), "plaza": (185, 174, 156),
           "grass": (105, 136, 66), "scrub": (67, 94, 47), "flowerbed": (122, 93, 56),
           "sand": (193, 172, 130), "gravel": (159, 147, 127), "ballast": (121, 113, 104), "lake": (63, 102, 105),
           "pavement": (173, 166, 151), "asphalt_path": (113, 108, 100), "steps": (149, 142, 130),
           "setts": (144, 138, 126), "cobbles": (128, 122, 111), "fountain": (90, 143, 148),
           "road": (74, 73, 72), "paved_road": (153, 144, 133), "sett_road": (130, 123, 113), "bus_lane": (139, 64, 56),
           "cycleway": (90, 89, 85), "paved_cycleway": (157, 150, 138), "marking": (221, 218, 204),
           "yellow_marking": (214, 178, 64), "crossing": (230, 228, 213), "platform": (173, 166, 151)}
# Lane arrow heads, in degrees to the left of the direction of travel.
TURNS = {"through": 0, "slight_left": 30, "left": 70, "sharp_left": 110,
         "slight_right": -30, "right": -70, "sharp_right": -110}


class Level:
    """The surfaces and constraints of the ground, or of one deck above it."""

    def __init__(self):
        self.layers = {kind: [] for kind in COLOURS}
        self.constraints = {"islands": [], "crossings": [], "surfaced": [], "lowered": [], "raised": [],
                            "junctions": [], "painted": []}
        # Signal-controlled crossings as (centreline, width), for stop lines.
        self.signals = []


class Network:
    """What the street build collects from the OSM layers for painting and tiling."""

    def __init__(self, vertices, scraps, replacement=None):
        # Widths of the ways through each vertex, to find dead ends.
        self.vertices = vertices
        # STRtree of the connected runs of asphalt footway under 50 m long.
        self.scraps = scraps
        # Explicit local surfaces that replace the inferred layout within their footprint.
        self.replacement = replacement
        self.ground = Level()
        self.layers, self.constraints = self.ground.layers, self.ground.constraints
        # A Level for each deck, by its number.
        self.decks = defaultdict(Level)
        # Road centrelines as (line, number of lanes, deck or None).
        self.carriageways = []
        self.roads = []
        # Paths that wait for the rest of the layout, as (line, tags, width, kind, polygon).
        self.tracks = []
        self.fronted = []
        self.sidewalks = []
        self.borders = []
        # Ways that open the buildings they run through, as (centreline, width, clear height, whether it opens
        # every building or only those on a higher layer, deck or None).
        self.passages = []
        # Ground-level steps as (centreline, width, number of treads).
        self.flights = []

    def level(self, tags):
        return self.decks[tags["deck"]] if "deck" in tags else self.ground


def headroom(tags):
    """Mapped or default clear height of a passage through a building in metres."""
    feet = re.fullmatch(r"""(\d+)'(?:(\d+)")?""", tags.get("maxheight", "").replace(" ", ""))
    if feet:
        return int(feet[1]) * .3048 + int(feet[2] or 0) * .0254
    return metres(tags.get("maxheight"), HEADROOM.get(tags["highway"], 4.5))


def side_tag(tags, key, side, default=None):
    return tags.get(f"{key}:{side}", tags.get(f"{key}:both", tags.get(key, default)))


def material(kind, tags):
    surface = tags.get("surface")
    if surface in ("sett", "cobblestone", "unhewn_cobblestone"):
        if kind == "road":
            return "sett_road"
        if kind == "pavement":
            return "setts" if surface == "sett" else "cobbles"
    if kind == "pavement" and surface in ("gravel", "fine_gravel", "compacted", "dirt", "earth", "ground", "unpaved"):
        return "gravel"
    if kind == "pavement" and surface == "grass":
        return "grass"
    if kind == "pavement" and surface == "asphalt":
        return "asphalt_path"
    if kind in ("cycleway", "road") and surface in ("paving_stones", "sett", "tiles", "concrete:plates"):
        return "paved_" + kind
    return kind


def union_all(shapes, grid_size=None):
    """The union of some shapes. Edges that nearly meet can break it, unless it works on a grid."""
    try:
        return shapely.union_all(shapes, grid_size=grid_size)
    except shapely.errors.GEOSException:
        return shapely.union_all(shapely.buffer(shapes, 0), grid_size=.01)


def strip(xy, normal, a, b, part=slice(None)):
    """Polygon between two offsets from the left of a sampled centreline."""
    first = (xy + normal * a[:, None])[part]
    last = (xy + normal * b[:, None])[part]
    # Simplifying can make the outline cross itself.
    return Polygon(np.vstack((first, last[::-1]))).buffer(0).simplify(.025).buffer(0)


def paint(xy, normal, offset, clear, zone, width, mark=0, period=0):
    """A solid or dashed line at an offset from the centreline, along each paintable stretch.
    Dashes are spaced to fit the stretch, so none is cut short."""
    line = xy + normal * offset[:, None]
    for a, b in stretches(line, clear, zone):
        run = LineString(line[a:b])
        if not mark:
            yield run.buffer(width / 2, cap_style="flat")
            continue
        count = round(run.length / period)
        for middle in (np.arange(count) + .5) * run.length / max(count, 1):
            yield substring(run, middle - mark / 2, middle + mark / 2).buffer(width / 2, cap_style="flat")


def stretches(line, clear, zone):
    """Runs of samples where paint can go: clear of zone, which covers junctions, crossings, stop lines and
    islands. A short run between two of those is part of one junction, so it gets no paint."""
    free = clear & ~contains_xy(zone, line)
    for a, b in runs(free):
        if a == 0 or b == len(line) or np.linalg.norm(line[b - 1] - line[a]) > 15:
            yield a, b


def arrow(turns, lane):
    """Lane arrow in metres, centred in the lane, with u along the direction of travel and v to the left.
    A through head ends at u = 0."""
    parts = [LineString([(-5.7, 0), (-2.7, 0)]).buffer(.08, cap_style="flat")]
    for turn in turns:
        angle = np.radians(TURNS[turn])
        heading = np.array([np.cos(angle), np.sin(angle)])
        # Curve from the shaft to the base of the head, leaving along the heading.
        base = np.array([-1.2, 0]) if turn == "through" else np.array([-1.4, .5 * np.sign(angle)])
        bend = base if turn == "through" else np.array([base[0] - .5 / np.tan(abs(angle)), 0])
        u = np.linspace(0, 1, 9)[:, None]
        curve = (1 - u)**2 * [-2.7, 0] + 2 * u * (1 - u) * bend + u**2 * base
        parts.append(LineString(curve).buffer(.08, cap_style="flat"))
        side = .4 * heading[::-1] * [-1, 1]
        parts.append(Polygon([base + side, base + (1.2 if turn == "through" else .9) * heading, base - side]))
    shape = union_all(parts)
    middle = (shape.bounds[1] + shape.bounds[3]) / 2
    return shapely_transform(shape, lambda p: (p - [0, middle]) * [1, min(1, lane / 3.3)])


def lanes_and_signals(tags, xy, normal, left, right, along, clear, zone, junctions, signals, stops):
    """Yield bus lanes, lane lines, stop lines and turn arrows between the carriageway edges.
    left and right are the edges inside any cycle lanes. signals is (STRtree, widths) of signal crossings.
    stops is (STRtree, kinds, headings) of the mapped lines where traffic waits."""
    lanes = int(metres(tags.get("lanes"), 0))
    reverse = tags.get("oneway") == "-1"
    one_way = reverse or tags.get("oneway") == "yes"
    # Forward traffic keeps to the left of the way in Britain, so it takes the left lanes.
    if one_way:
        forward, backward = (0, lanes) if reverse else (lanes, 0)
    else:
        backward = (int(metres(tags.get("lanes:backward"), 0))
                    or lanes - int(metres(tags.get("lanes:forward"), 0)) or lanes // 2)
        forward = lanes - backward
    size = (left + right) / max(lanes, 1)
    centre = -right + size * backward if lanes and forward and backward else (left - right) / 2

    def directed(key, direction):
        """A tag for one direction of travel, or the plain tag on a one-way street travelling that way."""
        value = tags.get(f"{key}:{direction}") or tags.get(f"{key}:{direction}:conditional", "").split("@")[0]
        if not value and one_way and (direction == "backward") == reverse:
            value = tags.get(key) or tags.get(f"{key}:conditional", "").split("@")[0]
        return value.strip()

    # Bus lanes take the outer lanes, or 3 m where the lane count is unknown.
    bus = {}
    for side, sign, edge, direction in (("left", 1, left, "forward"), ("right", -1, right, "backward")):
        value = tags.get(f"busway:{side}") or tags.get("busway:both")
        if not value and (not one_way or (side == "right") == reverse):
            value = tags.get("busway")
        bus[side] = max(int(metres(directed("lanes:bus", direction), 0)), int((value or "").endswith("lane")))
        if bus[side]:
            inner = edge - (size * bus[side] if lanes else 3.0)
            for a, b in stretches(xy, clear, zone):
                yield "bus_lane", strip(xy, normal, sign * inner, sign * edge, slice(a, b))
            yield from (("marking", g) for g in paint(xy, normal, sign * inner, clear, zone, .25))
    if lanes >= 2 and tags.get("lane_markings") != "no":
        solid = {bus["right"], lanes - bus["left"]}
        for k in range(1, lanes):
            if k not in solid:
                yield from (("marking", g) for g in paint(xy, normal, -right + size * k, clear, zone, .15, 2, 8))

    # Stop lines across the approaching lanes, parallel to a signal crossing and 1.7 m before it.
    tree, widths = signals
    centreline = LineString(xy)
    spans = {"forward": (centre, left), "backward": (-right, centre)}
    if one_way:
        spans = {"backward" if reverse else "forward": (-right, left)}
    stop_tree, kinds, headings = stops
    waits = stop_tree.query(centreline, predicate="dwithin", distance=.5)
    for direction, (a, b) in spans.items():
        back = -1 if direction == "forward" else 1

        def across(at):
            """A line over the approaching lanes. The road runs on straight past the end of the way."""
            s = np.clip(at, 0, along[-1])
            n = np.array([np.interp(s, along, v) for v in normal.T])
            n /= np.linalg.norm(n)
            c = np.array([np.interp(s, along, v) for v in xy.T]) + (at - s) * np.array([n[1], -n[0]])
            return LineString([c + n * np.interp(s, along, a), c + n * np.interp(s, along, b)])

        def travel(s):
            n = np.array([np.interp(s, along, v) for v in normal.T])
            return -back * np.array([n[1], -n[0]]) / np.linalg.norm(n)

        for i in waits:
            s, kind = centreline.project(stop_tree.geometries[i]), kinds[i]
            # At the joint of two ways, only the one the traffic arrives on draws the line.
            if headings[i] @ travel(s) < .7 or (s if back < 0 else along[-1] - s) <= 0:
                continue
            if kind == "give_way":
                for row in (across(s), across(s + .5 * back)):
                    count = max(1, round(row.length / .9))
                    for middle in (np.arange(count) + .5) * row.length / count:
                        yield "marking", substring(row, middle - .3, middle + .3).buffer(.1, cap_style="flat")
            else:
                yield "marking", across(s).buffer(.2 if kind == "stop" else .15, cap_style="flat")
            if kind == "asl":
                # The point is on the line for cyclists. Other traffic waits 5 m behind.
                yield "marking", across(s + 5 * back).buffer(.15, cap_style="flat")
    for i in tree.query(centreline, predicate="intersects"):
        crossing = tree.geometries[i]
        for point in get_parts(centreline.intersection(crossing)):
            if point.geom_type != "Point":
                continue
            s, t = centreline.project(point), crossing.project(point)
            n = np.array([np.interp(s, along, v) for v in normal.T])
            n /= np.linalg.norm(n)
            d = np.subtract(crossing.interpolate(t + 1).coords[0], crossing.interpolate(max(0, t - 1)).coords[0])
            d /= np.linalg.norm(d)
            if abs(d @ n) < .7:
                continue
            gap = (widths[i] / 2 + 1.7) / abs(d @ n)
            for direction, (a, b) in spans.items():
                at = s - gap if direction == "forward" else s + gap
                c = np.array([np.interp(at, along, v) for v in xy.T])
                # Traffic leaving the junction has already stopped. A mapped line replaces the estimate.
                ahead = np.array([n[1], -n[0]]) * (1 if direction == "forward" else -1)
                mapped = stop_tree.query(Point(c), predicate="dwithin", distance=10)
                if (not 0 < at < along[-1] or contains_xy(junctions, *c)
                        or any(headings[i] @ ahead > .7 for i in mapped)):
                    continue
                lo, hi = np.interp(at, along, a), np.interp(at, along, b)
                yield "marking", LineString([c + d * lo / (d @ n), c + d * hi / (d @ n)]).buffer(.15, cap_style="flat")

    # Turn arrows in each lane, 2 m before the end of the last paintable stretch.
    open_runs = list(stretches(xy, clear, zone))
    for direction, edge, total in (("forward", left, forward), ("backward", right, backward)):
        value = directed("turn:lanes", direction)
        if not value or len(value.split("|")) != total or not open_runs:
            continue
        first, last = along[open_runs[0][0]], along[open_runs[-1][1] - 1]
        if direction == "forward":
            first, tip = along[open_runs[-1][0]], last - 2
        else:
            last, tip = along[open_runs[0][1] - 1], first + 2
        if last - first < 12:
            continue
        k = int(np.clip(np.searchsorted(along, tip), 1, len(xy) - 1))
        c = np.array([np.interp(tip, along, v) for v in xy.T])
        ahead = (xy[k] - xy[k - 1]) / np.linalg.norm(xy[k] - xy[k - 1])
        if direction == "backward":
            ahead = -ahead
        port = ahead[::-1] * [-1, 1]
        for i, turns in enumerate(value.split("|")):
            turns = [turn for turn in turns.split(";") if turn in TURNS]
            if turns:
                # Lanes count from the left of the direction of travel.
                offset = edge[k] - (i + .5) * size[k]
                yield "marking", shapely_transform(arrow(turns, size[k]), lambda p: c + np.outer(p[:, 0], ahead)
                                                   + np.outer(p[:, 1] + offset, port))


def waiting_lines(stop_points, roads):
    """The mapped give-way, stop and advanced stop lines, as (STRtree, kinds, headings of the traffic)."""
    found, kinds, headings = [], [], []
    ways = STRtree([line for line, *_ in roads])
    for tags, point in stop_points:
        for i in ways.query(point, predicate="dwithin", distance=.05):
            line, way, _ = roads[i]
            direction = tags.get("direction")
            if direction not in ("forward", "backward"):
                direction = "backward" if way.get("oneway") == "-1" else "forward"
            s = line.project(point)
            ahead = np.subtract(line.interpolate(s + 1).coords[0], line.interpolate(max(0, s - 1)).coords[0])
            found.append(point)
            kinds.append("asl" if tags.get("cycleway") == "asl" else tags["highway"])
            headings.append(ahead / np.linalg.norm(ahead) * (-1 if direction == "backward" else 1))
            break
    return STRtree(found), kinds, headings


def street(tags, xy, normal, left, right, distance, clear, neighbours, zone, junctions, signals, stops):
    """Yield (kind, polygon) surfaces on and beside the carriageway of one road profile from
    profiles.road_profiles. neighbours are kerb_samples of lines a pavement can extend to."""
    road = tags["highway"].removesuffix("_link")
    # Distance from the start of the way. Reversed profiles count down.
    along = np.abs(distance - distance[0])

    def ribbon(a, b, part=slice(None)):
        return strip(xy, normal, a, b, part)

    inner = {}
    for side, sign in (("left", 1), ("right", -1)):
        # Positive offsets follow the left side of the directed OSM way.
        edge = left if sign == 1 else right
        inner[side] = edge
        # Double yellow lines along the kerb where waiting is banned. Trunk roads are red routes instead.
        parking = tags.get(f"parking:{side}", tags.get("parking:both"))
        restriction = tags.get(f"parking:{side}:restriction", tags.get("parking:both:restriction"))
        if road != "trunk" and (parking == "no" or restriction in ("no_parking", "no_stopping")):
            for offset in (.3, .55):
                yield from (("yellow_marking", g) for g in paint(xy, normal, sign * (edge - offset), clear, zone, .1))
        # Parallel bays marked on the carriageway get a dashed outline 2 m from the kerb.
        orientation = tags.get(f"parking:{side}:orientation", tags.get("parking:both:orientation", "parallel"))
        if parking == "lane" and orientation == "parallel":
            yield from (("marking", g) for g in paint(xy, normal, sign * (edge - 2), clear, zone, .1, 1, 2))
        cycle = side_tag(tags, "cycleway", side)
        if cycle in ("lane", "track", "opposite_lane", "opposite_track"):
            bike = metres(tags.get(f"cycleway:{side}:width"), 1.8)
            if cycle.endswith("track"):
                edge = edge + bike
            else:
                inner[side] = edge - bike
                yield from (("marking", g) for g in paint(xy, normal, sign * (edge - bike), clear, zone, .14))
            # A lane stops with its divider at a junction. A track carries on.
            for a, b in [(0, len(xy))] if cycle.endswith("track") else stretches(xy, clear, zone):
                yield "cycleway", ribbon(sign * (edge - bike), sign * edge, slice(a, b))
        walk = side_tag(tags, "sidewalk", side)
        if walk in ("yes", "both", side):
            sw = metres(tags.get(f"sidewalk:{side}:width"), 3 if road in ("primary", "secondary", "trunk") else 2.2)
            yield "pavement", ribbon(sign * edge, sign * (edge + sw))
        elif on_ground(tags):
            # Pave out to a separate sidewalk, a park or other cover edge, or across a median to the next carriageway.
            beyond = nearest_line(xy, sign * normal, edge, neighbours, 6)
            for a, b in runs(np.isfinite(beyond)):
                yield "pavement", ribbon(sign * edge, sign * beyond, slice(a, b))

    yield from lanes_and_signals(tags, xy, normal, inner["left"], inner["right"], along, clear, zone, junctions, signals,
                                 stops)


def nearest_line(xy, normal, edge, lines, reach):
    """Offset of the nearest parallel line within reach beyond each edge sample, or NaN."""
    tree, direction = lines
    found = np.full(len(xy), np.inf)
    nearby = tree.query_ball_point(xy + normal * edge[:, None], reach)
    i = np.repeat(np.arange(len(xy)), [len(row) for row in nearby])
    if i.size:
        k = np.concatenate(nearby).astype(int)
        delta = tree.data[k] - xy[i]
        across = (delta * normal[i]).sum(axis=1)
        along = (delta * normal[i, ::-1] * [-1, 1]).sum(axis=1)
        valid = (abs(along) < .3) & (abs((direction[k] * normal[i]).sum(axis=1)) < .3) & (across > edge[i] + .5)
        np.minimum.at(found, i[valid], across[valid])
    return np.where(np.isfinite(found), found, np.nan)


def runs(mask):
    for a, b in np.flatnonzero(np.diff(np.r_[False, mask, False])).reshape(-1, 2):
        if b - a >= 2:
            yield a, b


def surfaces(net, geom, tags):
    """Yield (kind, polygon) surfaces for one mapped way or area. Roads are queued
    in net.roads for profiling, and constraints are recorded in net."""
    hw = tags.get("area:highway", tags.get("highway"))
    level = net.level(tags)
    constraints = level.constraints
    if tags.get("indoor") == "yes" or tags.get("tunnel") not in (None, "no", "building_passage"):
        return
    # decks.py has settled which roads are raised. Never flatten upper floors or highwalks onto the terrain.
    if (hw or "").removesuffix("_link") not in ROADS:
        if tags.get("level", "0") not in ("0", "0.0"):
            return
        if tags.get("bridge") == "yes" or tags.get("layer", "0") != "0":
            return
    if geom.area:
        if hw == "traffic_island" or tags.get("footway") == "traffic_island":
            constraints["islands"].append(geom)
            yield "pavement", geom
            return
        if hw in ROADS:
            yield material("road", tags), geom
            return
        if hw == "cycleway":
            yield material("cycleway", tags), geom
            return
        kind = cover(tags)
        if kind:
            net.borders.append(geom.boundary)
            yield kind, geom
            return
        if hw in ("pedestrian", "footway", "sidewalk", "path") or tags.get("place") == "square":
            yield material("pavement", tags), geom
        return
    for line in get_parts(geom):
        road = hw.removesuffix("_link")
        if (road in ROADS or hw in PATHS) and tags.get("bridge", "no") == "no":
            # A road has to get through any building. A path without a tag for it only passes under a raised one.
            anywhere = (road in ROADS or tags.get("tunnel") == "building_passage"
                        or tags.get("covered", "no") != "no")
            net.passages.append((line, way_width(tags), headroom(tags), anywhere, tags.get("deck")))
        if road in ROADS:
            width = way_width(tags)
            net.carriageways.append((line, int(metres(tags.get("lanes"), 0)) or max(1, round(width / 3.3)),
                                     tags.get("deck")))
            net.roads.append((line, tags, width))
        elif hw in PATHS:
            width = way_width(tags)
            if tags.get("footway") == "traffic_island":
                refuge = line.buffer(width / 2, cap_style="flat")
                constraints["islands"].append(refuge)
                yield "pavement", refuge
            elif tags.get("footway") == "crossing":
                constraints["crossings"].append(line.buffer(width / 2))
                signals = tags.get("crossing") == "traffic_signals" or tags.get("crossing:signals") == "yes"
                if signals:
                    level.signals.append((line, width))
                # Join each end to the kerb even where the crossing has no paint.
                yield "pavement", line.buffer(width / 2)
                markings = tags.get("crossing:markings", "")
                if tags.get("crossing") in ("unmarked", "informal") or markings == "no":
                    continue
                constraints["painted"].append(line.buffer(width / 2))
                # Several markings can share a crossing. Draw a variant such as ladder:paired as its plain form.
                styles = {style.split(":")[0].strip() for style in markings.split(";") if style}
                if tags.get("crossing") == "zebra":
                    styles.add("zebra")
                # Nearly every signal-controlled crossing with mapped markings has studs.
                if signals and not styles:
                    styles.add("dots")
                if "surface" in styles:
                    constraints["surfaced"].append(line.buffer(width / 2, cap_style="flat"))
                if styles & {"zebra", "ladder"}:
                    for start in np.arange(0, line.length, 1.2):
                        yield "crossing", substring(line, start, start + .6).buffer(width / 2, cap_style="flat")
                # Studs sit just outside zebra stripes. A crossing that doubles back can offset into several pieces.
                edges = get_parts([line.offset_curve(side * width / 2) for side in (-1, 1)])
                if "dashes" in styles:
                    for edge in edges:
                        for d in np.arange(0, edge.length, 1.2):
                            yield "crossing", substring(edge, d, d + .6).buffer(.075, cap_style="flat")
                if "dots" in styles:
                    if "zebra" in styles:
                        edges = get_parts([line.offset_curve(side * (width / 2 + .2)) for side in (-1, 1)])
                    studs = [edge.interpolate(d).buffer(.105, cap_style="square")
                             for edge in edges for d in np.arange(.4, edge.length, .8)]
                    yield "crossing", union_all(studs)
                # Outline a ladder, and a crossing whose markings are mapped as yes or something rarer.
                if styles - {"zebra", "dashes", "dots", "surface", "pictograms"}:
                    for edge in edges:
                        yield "crossing", edge.buffer(.075)
            else:
                if tags.get("footway") == "sidewalk":
                    net.sidewalks.append(line)
                # Round only the ends that join another way, up to its width, so dead ends stay square.
                joints = []
                for p in line.boundary.geoms:
                    others = sorted(net.vertices[p.coords[0]])[:-1]
                    if others:
                        joints.append(Point(p).buffer(min(width, others[-1]) / 2))
                kind = material(hw if hw in ("cycleway", "steps") else "pavement", tags)
                # A short run of asphalt would float in the paving around it.
                if kind == "asphalt_path" and hw != "pedestrian" and net.scraps.query(line, predicate="intersects").size:
                    kind = "pavement"
                polygon = union_all([line.buffer(width / 2, cap_style="flat"), *joints])
                if hw == "steps":
                    # Mapped flights have about 2.7 treads per metre.
                    count = min(metres(tags.get("step_count"), line.length * 2.7), line.length / .22)
                    net.flights.append((line, width, max(1, round(count))))
                if "deck" in tags:
                    yield kind, polygon
                elif hw == "cycleway":
                    net.tracks.append((line, tags, width, kind, polygon))
                elif (hw == "pedestrian" or tags.get("footway") == "sidewalk") and not tags.get("width"):
                    net.fronted.append((line, tags, width, kind, polygon))
                else:
                    yield kind, polygon


def fronted_surfaces(net, walls):
    """Yield (geometry, tags, surfaces) for sidewalks and pedestrian streets without a mapped width. They reach
    out to the buildings beside them. A sidewalk also reaches its road, and a pedestrian street its sidewalks and
    any parallel way along the same street."""
    ground = [line for line, tags, _ in net.roads if on_ground(tags)]
    # Nothing extends past the edge of a park or other mapped cover.
    pedestrian = [line for line, tags, *_ in net.fronted if tags["highway"] == "pedestrian"]
    sources = {True: (walls + ground, net.borders),
               False: (walls + pedestrian + net.sidewalks, net.borders + ground)}
    trees = {key: STRtree(reached + limits) for key, (reached, limits) in sources.items()}
    # Work along whole streets, so their edges stay continuous where one way ends and the next begins.
    streets, corners = defaultdict(list), defaultdict(list)
    for row in net.fronted:
        streets[row[1]["highway"], row[1].get("footway"), row[2], row[3]].append(row)
    for (_, footway, width, kind), rows in streets.items():
        sidewalk = footway == "sidewalk"
        tree, reached = trees[sidewalk], len(sources[sidewalk][0])
        ways = STRtree([line for line, *_ in rows])
        pieces = defaultdict(list)
        merged = get_parts(line_merge(union_all(ways.geometries)))
        ends = Counter(p for street in merged for p in (street.coords[0], street.coords[-1]))
        for street in merged:
            # A short stub would come out wider than it is long.
            if not sidewalk and street.length < 12 and min(ends[street.coords[0]], ends[street.coords[-1]]) == 1:
                continue
            xy = np.asarray(segmentize(street, 2).coords)
            tangent = np.gradient(xy, axis=0)
            normal = tangent[:, ::-1] * [-1, 1] / np.maximum(np.linalg.norm(tangent, axis=1, keepdims=True), 1e-9)
            edges = []
            for side in (1, -1):
                # Start clear of the line itself, which can touch the ways it joins.
                start = xy + side * .3 * normal
                rays = linestrings(np.stack([start, xy + side * (8 if sidewalk else 12) * normal], axis=1))
                i, k = tree.query(rays, predicate="intersects")
                hit = distance(points(start[i]), intersection(rays[i], tree.geometries[k])) + .3
                # A wall and the edge of a park can be equally far. The tree finds them in any order.
                order = np.lexsort((k, hit, i))
                first, at = np.unique(i[order], return_index=True)
                nearest, limit = hit[order][at], k[order][at] >= reached
                if not sidewalk:
                    # Stop at the edge of a sidewalk, not its centreline.
                    nearest -= np.where(k[order][at] >= len(walls) + len(pedestrian), PATHS["footway"] / 2, 0)
                edge = np.full(len(xy), width / 2)
                edge[first[~limit]] = np.maximum(nearest[~limit], width / 2)
                if not sidewalk:
                    # Side streets and corners change the distance for a few metres. Keep near the usual width.
                    usual = median_filter(edge, 25, mode="nearest")
                    held = np.ones(len(xy), dtype=bool)
                    held[first[limit]] = False
                    edge = np.minimum(np.where(held, np.maximum(edge, usual - 1), edge), usual + 1)
                # A doorway or alley should not notch the edge.
                edges.append(gaussian_filter1d(median_filter(edge, 5, mode="nearest"), 1, mode="nearest"))
            left, right = xy + normal * edges[0][:, None], xy - normal * edges[1][:, None]
            # One convex piece per step cannot fold over itself on a sharp corner.
            steps = convex_hull(multipoints(np.stack([left[:-1], left[1:], right[1:], right[:-1]], axis=1)))
            for way, step in zip(ways.nearest(points((xy[:-1] + xy[1:]) / 2)), steps):
                if step.area:
                    pieces[way].append(step)
            if not sidewalk:
                for end in (0, -1):
                    corners[tuple(xy[end])].extend([left[end], right[end]])
        for i, (line, tags, _, _, polygon) in enumerate(rows):
            # Fill the wedges where pedestrian streets meet at an angle.
            joins = [MultiPoint(corners.pop(p)).convex_hull for p in (line.coords[0], line.coords[-1])
                     if len(corners.get(p, ())) > 2]
            yield line, tags, [(kind, union_all([polygon, *pieces[i], *joins]))]


def track_surfaces(net, roads):
    """Yield (geometry, tags, surfaces) for each mapped cycle track. A track that hugs the edge of a road keeps
    its surface. One that crosses gets paint on the road, and one that joins stops at the road edge."""
    for line, tags, width, kind, polygon in net.tracks:
        near = roads.geometries[roads.query(polygon, predicate="intersects")]
        if not len(near):
            yield line, tags, [(kind, polygon)]
            continue
        carriageway = union_all(roads.geometries[roads.query(line.buffer(10))])
        track, paint = [polygon.difference(carriageway)], []
        for part in get_parts(line.intersection(carriageway)):
            if part.length < 1:
                continue
            xy = segmentize(part, 1).coords
            depth = distance(carriageway.boundary, points(xy))
            crossing = tags.get("cycleway") == "crossing"
            # A track can hug the edge for part of its length before it joins the road.
            beside = [(0, len(xy))] if crossing else runs(depth < width + 1)
            hugging = [LineString(xy[a:b]) for a, b in beside
                       if depth[a:b].max() < min(width + 1, LineString(xy[a:b]).length / 4)]
            if hugging:
                track.extend(run.buffer(width / 2, cap_style="flat") for run in hugging)
            elif crossing or max(depth[0], depth[-1]) < .1:
                net.constraints["crossings"].append(part.buffer(width / 2))
                net.constraints["painted"].append(part.buffer(width / 2))
                for edge in get_parts([part.offset_curve(side * width / 2) for side in (-1, 1)]):
                    paint.extend(("crossing", substring(edge, d, d + .4).buffer(.2, cap_style="flat"))
                                 for d in np.arange(.2, edge.length - .4, .8))
        yield line, tags, [(kind, union_all(track)), *paint]


def clean_medians(roads, crossings):
    """Tidy the gaps between carriageways, where inferred road edges and mapped islands rarely line up.
    Return the slivers to turn into road and the medians to pave."""
    slivers, medians = [], []
    if roads.is_empty:
        return slivers, medians
    rings = [np.asarray(ring.coords) for ring in get_rings(get_parts(roads))]
    edges = STRtree(linestrings(np.concatenate([np.stack([ring[:-1], ring[1:]], axis=1) for ring in rings])))
    crossings = STRtree(crossings)
    for gap in get_parts(roads.buffer(6).buffer(-6).difference(roads)):
        # Most of a median's outline is road. The corner of a junction has pavement behind it.
        edge = union_all(edges.geometries[edges.query(gap)]).buffer(.05)
        if gap.boundary.intersection(edge).length < .8 * gap.length:
            continue
        clean = gap.buffer(2).buffer(-2.5).buffer(.5)
        slivers.extend(get_parts(gap.difference(clean)))
        # Keep the cut through a refuge open.
        cuts = union_all(crossings.geometries[crossings.query(clean)])
        medians.extend(get_parts(clean.difference(cuts.difference(gap))))
    return ([g for g in pieces if g.area > .05] for pieces in (slivers, medians))


def street_guide(grid, carriageways, decks):
    """Encode the nearest road's direction, signed offset and lane count for the shader. The top deck wins."""
    nearest = np.full(grid.shape, 12.0)
    top = np.zeros(grid.shape, dtype="uint8")
    carriageways = sorted(((line, lanes, 0 if deck is None else decks[deck].layer)
                           for line, lanes, deck in carriageways), key=lambda row: row[2])
    guide = np.zeros((3, *grid.shape), dtype="uint8")
    degree = {}
    for line, lanes, layer in carriageways:
        points = np.asarray(line.coords)
        for i, point in enumerate(line.coords):
            degree[point] = degree.get(point, 0) + (1 if i in (0, len(points) - 1) else 2)
        for (x, y), (dx, dy) in zip(points, np.diff(points, axis=0)):
            length = np.hypot(dx, dy)
            if length == 0:
                continue
            x, y = x - grid.bounds.left, grid.bounds.top - y
            dy = -dy
            # Limit each segment's work to the road and nearby pavements.
            x0, x1 = max(0, int(min(x, x + dx)) - 12), min(grid.width, int(max(x, x + dx)) + 13)
            y0, y1 = max(0, int(min(y, y + dy)) - 12), min(grid.height, int(max(y, y + dy)) + 13)
            rows, cols = np.ogrid[y0:y1, x0:x1]
            u, v = cols + .5 - x, rows + .5 - y
            t = np.clip((u * dx + v * dy) / length**2, 0, 1)
            distance = np.hypot(u - t * dx, v - t * dy)
            best, level = nearest[y0:y1, x0:x1], top[y0:y1, x0:x1]
            closer = distance < np.where(level < layer, lanes * 1.65 + 2, best)
            best[closer], level[closer] = distance[closer], layer
            angle = np.arctan2(dy, dx) % np.pi
            offset = v * np.cos(angle) - u * np.sin(angle)
            pixels = guide[:, y0:y1, x0:x1]
            pixels[0, closer] = round(angle * 255 / np.pi)
            pixels[1, closer] = np.rint(128 + offset[closer] * 10)
            pixels[2, closer] = min(7, lanes)

    # Low three bits store the lane count. Fade wheel wear through junctions.
    junctions = np.zeros(grid.shape, dtype=bool)
    for point, count in degree.items():
        if count > 2:
            junctions[grid.index(*point)] = True
    fade = np.clip((distance_transform_edt(~junctions) - 5) / 8, 0, 1)
    guide[2] += (np.rint(fade * 31).astype("uint8") << 3)
    np.save(GUIDE, guide)


def add_surfaces(net, geom, props, polygons, out=sys.stdout):
    """Add surfaces to their level, cut around net.replacement, and write street features to out."""
    replacement = net.replacement
    for kind, polygon in polygons:
        # Keep mapped paint. It is clipped to the final carriageway later.
        if replacement is not None and kind not in ("crossing", "marking", "yellow_marking") and polygon.intersects(replacement):
            polygon = polygon.difference(replacement).buffer(0)
        if polygon.is_empty:
            continue
        net.level(props).layers[kind].append(polygon)
        if kind not in ("marking", "yellow_marking") and (props.get("highway") or props.get("area:highway") or props.get("place") == "square"):
            attrs = {"osm_id": props.get("osm_way_id") or props["osm_id"],
                     "name": props.get("name"), "kind": kind}
            print('{"type":"Feature","properties":' + json.dumps(attrs) +
                  ',"geometry":' + to_geojson(polygon) + '}', file=out)


def build_network(ways, areas, kerbs, kerb_points, stop_points, buildings, out=sys.stdout):
    """Build street surfaces from (tags, geometry) pairs of each OSM layer."""
    ways = list(ways)
    vertices = defaultdict(list)
    for tags, geom in ways:
        for line in get_parts(geom):
            for p in line.coords:
                vertices[p].append(way_width(tags))
    asphalt = [geom.buffer(.1, cap_style="flat") for tags, geom in ways if tags["highway"] in ("footway", "path")
               and tags.get("surface") == "asphalt" and tags.get("footway") != "crossing"]
    net = Network(vertices, STRtree([run for run in get_parts(union_all(asphalt)) if run.area < 50 * .2]))

    areas_kept, patches = [], []
    for tags, geom in areas:
        replace = tags.get("osm_id", "").startswith("local:") and tags.get("map:replace") == "yes"
        (patches if replace else areas_kept).append((tags, geom))
    net.replacement = union_all([g for _, g in patches]) if patches else None
    for source in (areas_kept, ways):
        for tags, geom in source:
            add_surfaces(net, geom, tags, list(surfaces(net, geom, tags)), out)
    walls = [geom for tags, geom in buildings if tags.get("building") not in (None, "no", "roof")
             and tags.get("location") != "underground" and not tags.get("layer", "0").startswith("-")]
    for line, tags, polygons in fronted_surfaces(net, walls):
        add_surfaces(net, line, tags, polygons, out)

    kerb_lines = []
    for tags, geom in kerbs:
        if (tags.get("layer", "0") != "0" or tags.get("bridge") == "yes"
                or tags.get("area:highway") == "traffic_island"):
            continue
        if tags.get("kerb") in ("flush", "lowered"):
            net.constraints["lowered"].append(geom)
        else:
            kerb_lines.extend(get_parts(geom))

    kerb_points = [(tags.get("kerb"), geom) for tags, geom in kerb_points]
    net.constraints["lowered"].extend(p for kerb, p in kerb_points if kerb in ("flush", "lowered"))
    net.constraints["raised"].extend(p for kerb, p in kerb_points if kerb == "raised")

    ground = [line for line, tags, _ in net.roads if on_ground(tags)]
    neighbours = kerb_samples(net.sidewalks + net.borders + ground)
    joins = defaultdict(list)
    # Settle the carriageway first. Tracks, medians and paint then fit to it.
    profiles = []
    tracks = [line for line, *_ in net.tracks]
    survey = Kerbs(ground, walls) if ground else None
    for line, tags, xy, normal, left, right, *rest in road_profiles(
            net.roads, kerb_samples(kerb_lines), [p for _, p in kerb_points], tracks, survey, joins,
            net.constraints):
        profiles.append((line, tags, strip(xy, normal, -right, left), (xy, normal, left, right, *rest)))
    ribbons = [ribbon for _, tags, ribbon, _ in profiles if on_ground(tags)]

    arms, homes = defaultdict(Counter), defaultdict(set)
    for line, tags, _ in net.roads:
        for i, p in enumerate(line.coords):
            arms[p][material("road", tags)] += 1 if i in (0, len(line.coords) - 1) else 2
            homes[p].add(tags.get("deck"))
    # Join the actual arm edges, without a round end cap on every approach.
    for (node, degree), edges in joins.items():
        patch = MultiPoint(edges).convex_hull
        # A junction where any arm is on the ground lies on the ground.
        home = homes[tuple(node)]
        level = net.decks[home.pop()] if len(home) == 1 and None not in home else net.ground
        if level is net.ground:
            ribbons.append(patch)
        if net.replacement is not None and patch.intersects(net.replacement):
            patch = patch.difference(net.replacement)
        if patch.area:
            # Take the surface that most arms have.
            level.layers[max(("road", "paved_road", "sett_road"), key=lambda kind: arms[tuple(node)][kind])].append(patch)
        if degree > 2:
            radius = max(np.linalg.norm(edge - node) for edge in edges)
            level.constraints["junctions"].append(Point(node).buffer(radius + 1))

    ribbons = [ribbon for ribbon in ribbons if ribbon.area]
    for line, tags, polygons in track_surfaces(net, STRtree(ribbons)):
        add_surfaces(net, line, tags, polygons, out)
    islands = union_all(net.constraints["islands"], grid_size=.01)
    slivers, medians = clean_medians(union_all(ribbons, grid_size=.01).difference(islands),
                                     net.constraints["crossings"])
    surfaced = [(ribbon, material("road", tags)) for _, tags, ribbon, _ in profiles if on_ground(tags)]
    nearest = STRtree([ribbon for ribbon, _ in surfaced])
    for sliver in slivers:
        beside = nearest.query(sliver, predicate="dwithin", distance=.05)
        shared = {i: surfaced[i][0].intersection(sliver.buffer(.05)).area for i in beside}
        kind = surfaced[max(shared, key=shared.get)][1] if shared else "road"
        net.layers[kind].append(sliver if net.replacement is None else sliver.difference(net.replacement))
    # A track can run along or across a median. Drop what it leaves under half a metre wide.
    tracks = STRtree(net.layers["cycleway"] + net.layers["paved_cycleway"])
    net.constraints["islands"].extend(
        median.difference(union_all(tracks.geometries[tracks.query(median)])).buffer(-.25).buffer(.25)
        for median in medians)

    stops = waiting_lines(stop_points, net.roads)
    # Lane lines end where traffic waits, behind the box for cyclists.
    boxes = [LineString([point.coords[0], point.coords[0] - heading * (5 if kind == "asl" else 1)])
             .buffer(6, cap_style="flat") for point, kind, heading in zip(stops[0].geometries, *stops[1:])]
    limits = {}
    for key, level in [(None, net.ground), *net.decks.items()]:
        junctions = union_all(level.constraints["junctions"])
        zone = union_all([junctions, *boxes, *(g.buffer(1) for g in level.constraints["crossings"]),
                          *(g.buffer(.3) for g in level.constraints["islands"]),
                          *(line.buffer(width / 2 + 2) for line, width in level.signals)])
        if net.replacement is not None:
            zone = zone.difference(net.replacement)
        prepare([junctions, zone])
        limits[key] = zone, junctions, (STRtree([line for line, _ in level.signals]), [w for _, w in level.signals])
    for line, tags, ribbon, profile in profiles:
        zone, junctions, signals = limits[tags.get("deck")]
        marks = street(tags, *profile, neighbours, zone, junctions, signals, stops)
        add_surfaces(net, line, tags, [(material("road", tags), ribbon), *marks], out)

    if net.replacement is not None:
        replacement = net.replacement
        for key, shapes in net.constraints.items():
            if key in ("crossings", "painted"):
                continue
            net.constraints[key] = [g.difference(replacement) for g in shapes if not replacement.covers(g)]
        net.replacement = None
        for tags, geom in patches:
            add_surfaces(net, geom, tags, list(surfaces(net, geom, tags)), out)

    # Pave small pockets that streets enclose, such as gore areas and slivers between strips.
    surface = union_all([p for kind, layer in net.layers.items() if kind != "river" for p in layer])
    pockets = [Polygon(ring) for p in get_parts(surface) for ring in p.interiors]
    # Skip hairline gaps. Simplifying a long one for the tiles can turn it into a patch.
    net.layers["pavement"].extend(p for p in pockets if p.area < 100 and not p.buffer(-.02).is_empty)
    return net


def paint_map(net, decks, shade):
    """Write map.png at half-metre pixels over the cells that this build writes, and the street guide."""
    street_guide(shade, net.carriageways, decks)
    about = read_area()
    window = from_bounds(*edges(about["first"], about["last"]), shade.transform)
    size = (int(window.height) * 2, int(window.width) * 2)
    transform = shade.window_transform(window) * shade.transform.scale(.5)
    paint = []
    for level in [net.ground, *(net.decks[i] for i, _ in sorted(enumerate(decks), key=lambda row: row[1].layer))]:
        rows = [(poly, i) for i, layer in enumerate(level.layers.values(), 1) for poly in layer]
        rows.extend((p, list(COLOURS).index("paved_road") + 1) for p in level.constraints["surfaced"])
        paint.extend(sorted(rows, key=lambda row: row[1]))
        paint.extend((p, list(COLOURS).index("pavement") + 1) for p in level.constraints["islands"])
    classes = rasterize(paint,
                        out_shape=size, transform=transform, dtype="uint8")
    light = shade.read(1, window=window, out_shape=size, resampling=Resampling.bilinear)
    palette = np.array([COLOURS["plaza"], *COLOURS.values()], dtype="float32")
    with rasterio.open(MAP, "w", driver="PNG", count=3, width=size[1], height=size[0],
                       dtype="uint8", transform=transform, crs=shade.crs) as dst:
        for band in range(3):
            values = palette[classes, band] * (.55 + light / 400)
            values[classes == 1] = COLOURS["river"][band]
            values[light == 0] = 0
            dst.write(values.clip(0, 255).astype("uint8"), band + 1)


def simple(ways):
    """Short driveways are strips of paving and not streets, so they have no kerb. Tracks and bridleways are paths, and
    of earth where OSM names no surface. A covered way is like a passage through a building, and up to three steps on a
    long line are a path."""
    for tags, geom in ways:
        if tags.get("tunnel") in ("covered", "passage"):
            tags = tags | {"tunnel": "building_passage"}
        if tags.get("highway") in ("track", "bridleway"):
            tags = {"surface": "dirt", "width": "3"} | tags | {"highway": "path"}
        # OSM does not say where on a long line the few steps are.
        if tags.get("highway") == "steps" and tags.get("step_count") in ("1", "2", "3"):
            if geom.length > 3 * int(tags["step_count"]):
                tags = tags | {"highway": "footway"}
        if tags.get("service") == "driveway" and geom.length < DRIVE:
            tags = tags | {"highway": "footway", "width": tags.get("width") or "3"}
        yield tags, geom


def car_parks(areas):
    """Leave the beds and lawns inside a car park free of asphalt."""
    beds = [geom.buffer(0) for tags, geom in areas if cover(tags) in ("grass", "scrub", "flowerbed")]
    tree = STRtree(beds)
    for tags, geom in areas:
        if cover(tags) == "asphalt_path":
            geom = geom.buffer(0)
            inside = [beds[i] for i in tree.query(geom, predicate="intersects") if beds[i].area < geom.area / 2]
            geom = geom.difference(union_all(inside))
        yield tags, geom


def main():
    with open("data/build/river.geojson") as file:
        river = [p for row in json.load(file)["features"] for p in get_parts(shape(row["geometry"])) if p.area > 0]
    ways, areas, decks, steps, rails, grades, dips = split(
        list(simple(features("ways"))), list(car_parks(list(features("areas")))), list(features("bridges")),
        union_all(river))
    net = build_network(ways, areas, features("kerbs"), features("kerb_points"),
                        features("stop_points"), features("buildings"))
    net.layers["river"].extend(river)
    airfield.draw(net)
    greens.draw(net, rails)
    for i, deck in enumerate(decks):
        if deck.rail:
            net.decks[i].layers["ballast"].append(deck.reach)
    # Half-metre pixels keep narrow lanes legible without changing the terrain grid.
    with rasterio.open("data/build/shade.tif") as shade:
        paint_map(net, decks, shade)
    for i, deck in enumerate(decks):
        deck.level = net.decks[i]
    build_tiles(net.layers, net.constraints, decks, net.passages, net.flights, steps, rails, grades, dips)


if __name__ == "__main__":
    main()
