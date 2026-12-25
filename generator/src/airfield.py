"""Runways, taxiways and aprons of an airport, with their paint. A plane rolls from one to the next without a kerb."""

import numpy as np
import shapely as s
from shapely.ops import substring

from profiles import metres
from scenery import features

RUNWAY, TAXIWAY = 45, 18
# Metres beside a centreline in which bare ground of the airport is asphalt too, such as in the corners of a taxiway.
SHOULDER = 40
# Each figure of a runway number as strokes in a box that is 3 m wide and 9 m high, seen by a landing pilot.
STROKES = {
    "0": [[(0, 0), (3, 0), (3, 9), (0, 9), (0, 0)]], "1": [[(1.5, 0), (1.5, 9)]],
    "2": [[(0, 9), (3, 9), (3, 5), (0, 4), (0, 0), (3, 0)]],
    "3": [[(0, 9), (3, 9), (3, 0), (0, 0)], [(0, 4.5), (3, 4.5)]],
    "4": [[(2.4, 0), (2.4, 9), (0, 3), (3, 3)]], "5": [[(3, 9), (0, 9), (0, 5), (3, 5), (3, 0), (0, 0)]],
    "6": [[(3, 9), (0, 9), (0, 0), (3, 0), (3, 5), (0, 5)]], "7": [[(0, 9), (3, 9), (1, 0)]],
    "8": [[(0, 0), (3, 0), (3, 9), (0, 9), (0, 0)], [(0, 4.5), (3, 4.5)]],
    "9": [[(0, 0), (3, 0), (3, 9), (0, 9), (0, 4), (3, 4)]]}


def shapes(source):
    return [(tags, part) for tags, geom in features(source) for part in s.get_parts(geom)]


def draw(net):
    """Add the airports to the street layers of the ground."""
    lines = [(tags, line) for tags, line in shapes("airfield_lines") if line.length > 1]
    ways = [(tags, line) for tags, line in lines if tags["aeroway"] in ("runway", "stopway", "taxiway")]
    areas = shapes("airfield_areas")
    if not ways:
        return
    strips = [line.buffer(width(tags) / 2, cap_style="round" if tags["aeroway"] == "taxiway" else "flat")
              for tags, line in ways]
    grounds = s.union_all([area for tags, area in areas if tags["aeroway"] == "aerodrome"])
    green = [area for kind in ("grass", "garden", "scrub", "lake", "river") for area in net.layers[kind]]
    built = [area for tags, area in features("buildings") if tags.get("building", "no") != "no"]
    aprons = s.union_all([area for tags, area in areas if tags["aeroway"] == "apron"])
    beside = s.union_all([line for _, line in ways]).buffer(SHOULDER).intersection(grounds)
    beside = beside.difference(s.union_all([*green, *built, aprons], grid_size=.01), grid_size=.01)
    net.layers["road"].extend(s.get_parts(s.union_all([*strips, beside], grid_size=.01)))
    net.layers["paved_road"].extend(s.get_parts(aprons))
    runways = s.line_merge(s.union_all([line for tags, line in ways if tags["aeroway"] == "runway"]))
    points = shapes("airfield_points")
    thresholds = [(tags.get("ref", ""), point) for tags, point in points if tags["aeroway"] == "threshold"]
    wide = max((width(tags) for tags, _ in ways if tags["aeroway"] == "runway"), default=0)
    for line in s.get_parts(runways):
        net.layers["marking"].extend(runway_paint(line, wide, thresholds))
    strip = runways.buffer(wide / 2)
    yellow = [line.difference(strip).buffer(.15, cap_style="flat") for tags, line in lines
              if tags["aeroway"] in ("taxiway", "parking_position")]
    routes = [line for tags, line in ways if tags["aeroway"] == "taxiway"]
    for tags, point in points:
        if tags["aeroway"] == "holding_position" and tags.get("holding_position:type") == "runway":
            yellow.extend(holding(point, routes, runways))
    net.layers["yellow_marking"].extend(part for paint in yellow for part in s.get_parts(paint) if part.area)


def width(tags):
    return metres(tags.get("width"), TAXIWAY if tags["aeroway"] == "taxiway" else RUNWAY)


def runway_paint(line, wide, thresholds):
    """White paint of one runway, with a threshold and its number at each end where one is mapped."""
    start, end = 0, line.length
    for name, point in thresholds:
        if point.distance(line) > 10:
            continue
        at = line.project(point)
        ahead = 1 if at < line.length / 2 else -1
        start, end = (at, end) if ahead == 1 else (start, at)

        def placed(shape):
            """A shape drawn from the threshold on, with x to the right and y ahead of a landing pilot."""
            origin, further = (s.get_coordinates(line.interpolate(at + d * ahead))[0] for d in (0, 50))
            y = (further - origin) / np.linalg.norm(further - origin)
            return s.transform(shape, lambda xy: origin + xy @ np.array([[y[1], -y[0]], y]))
        yield placed(s.box(-wide / 2, -1.8, wide / 2, 0))
        # 8 stripes on a runway of 30 m, and 12 on one of 45 m.
        for k in range(round(wide * 4 / 15) // 2):
            for side in (-1, 1):
                x = side * (1.8 + 3.6 * k + .9)
                yield placed(s.box(x - .9, 6, x + .9, 36))
        # The places where a plane touches down.
        for side in (-1, 1):
            yield placed(s.box(side * wide / 5, 250, side * wide / 3, 280))
        for k, digit in enumerate(name):
            left = 5 * k - 2.5 * len(name) + 1
            for stroke in STROKES.get(digit, []):
                figure = s.LineString(np.array(stroke) + [left, 48])
                yield placed(figure.buffer(.4, cap_style="square", join_style="mitre"))
    for at in np.arange(start + 70, end - 100, 50):
        yield substring(line, at, at + 30).buffer(.225, cap_style="flat")
    for side in (-1, 1):
        yield substring(line, start, end).offset_curve(side * (wide / 2 - .5)).buffer(.225, cap_style="flat")


def holding(point, routes, runways):
    """The four yellow lines where a plane waits for the runway. The two on the side of the runway are dashed."""
    route = min(routes, key=point.distance)
    at = route.project(point)
    a, b = (s.get_coordinates(route.interpolate(np.clip(at + d, 0, route.length)))[0] for d in (-1, 1))
    ahead = (b - a) / max(np.linalg.norm(b - a), .01)
    middle = s.get_coordinates(point)[0]
    if s.Point(middle + 5 * ahead).distance(runways) > point.distance(runways):
        ahead = -ahead
    across = np.array([-ahead[1], ahead[0]]) * TAXIWAY / 2
    for k in range(4):
        line = s.LineString([middle + .6 * k * ahead - across, middle + .6 * k * ahead + across])
        parts = [line] if k < 2 else [substring(line, d, d + .9) for d in np.arange(0, line.length, 1.8)]
        yield from (part.buffer(.15, cap_style="flat") for part in parts)
