"""Write the tracks of the trains below ground to lines.js, for the page to run trains and to build the tunnels.

A station that people can walk into brings its own tracks, in models/tracks.json beside its models. OSM has the course
between two stations, but its two tracks lie too close to each other. So one course in the middle of both follows OSM
and the stations as smoothly as a train needs, and the tracks lie beside it, as far apart as in the stations."""

import argparse
import json
from collections import defaultdict
from pathlib import Path

import numpy as np
import shapely as s
from scipy.sparse import diags
from scipy.sparse.linalg import spsolve

from cells import ORIGIN, OUT
from models import entries
from names import read

# Metres between two points of the course, how far a track goes on beyond the last station, how far from a station the
# course is free to leave OSM, and how stiff it is. With these, no curve is tighter than a train can take.
STEP, BEYOND, FREE, STIFF = 2, 170, 260, 3e7
# A corner of the track lies at most this far from the smooth course, in metres.
CLOSE = .03
DOORS = {"right": 1, "left": -1, "both": 0}


def stations(names):
    """The two tracks of each station on the map, by line and by direction."""
    found = defaultdict(list)
    folders = {props["folder"] for props in entries(names)}
    for path in sorted(folder / "models/tracks.json" for folder in folders):
        if path.exists():
            tracks = json.loads(path.read_text())
            for line in {track["line"] for track in tracks}:
                found[line].append({track["direction"]: track for track in tracks if track["line"] == line})
    return found


def dense(points, step=STEP):
    """Points at even steps along a line."""
    points = np.asarray(points, dtype=float)
    along = lengths(points)
    at = np.linspace(0, along[-1], round(along[-1] / step) + 1)
    return np.stack([np.interp(at, along, axis) for axis in points.T], axis=1)


def lengths(points):
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]


def place(line, point):
    """The number of the corner of a line before the place nearest to a point, with the share of the way to the next, and
    the distance."""
    a, b = line[:-1, :2], line[1:, :2]
    share = (((point[:2] - a) * (b - a)).sum(axis=1) / ((b - a) ** 2).sum(axis=1)).clip(0, 1)
    away = np.linalg.norm(a + share[:, None] * (b - a) - point[:2], axis=1)
    i = away.argmin()
    return i + share[i], away[i]


def mapped(extract, line, track):
    """The track in OSM that runs through a station in the direction of travel."""
    ways = [way for tags, way in read(extract, "lines", "railway = 'subway'")
            if line in (tags.get("line") or tags.get("name") or "")]
    ends = np.array(track["points"])[[0, -1], :2]
    found = []
    for way in s.get_parts(s.line_merge(s.multilinestrings([s.multilinestrings(ways)])[0], directed=True)):
        points = s.get_coordinates(way)
        (start, first), (end, last) = (place(points, point) for point in ends)
        if start < end:
            found.append((first + last, len(found), points))
    return min(found)[2]


def middle(course, pairs):
    """One smooth course between both tracks, through all stations. pairs has the middle of the tracks in each."""
    course = dense(course)
    points, weights, last, free = [], [], 0, round(FREE / STEP)

    def add(part, weight):
        points.append(part)
        weights.append(np.full(len(part), float(weight)))
    for pair in pairs:
        first, end = (round(float(place(course, pair[i])[0])) for i in (0, -1))
        add(course[last:max(last, first - free)], 1)
        before = next(part for part in reversed(points) if len(part))[-1]
        add(dense([before, pair[0]])[1:-1], 0)
        add(dense(pair, 1), 1e6)
        last = end + free
        add(dense([pair[-1], course[last]])[1:-1], 0)
    add(course[last:], 1)
    points, weights = np.concatenate(points), np.concatenate(weights)
    # The rest of the line does not matter.
    low, high = place(points, pairs[0][0])[0] - 400 / STEP, place(points, pairs[-1][-1])[0] + 400 / STEP
    points, weights = (part[max(0, int(low)):int(high)] for part in (points, weights))
    # A curve whose bend changes as little as possible.
    n = len(points)
    bend = diags([-1, 3, -3, 1], [0, 1, 2, 3], shape=(n - 3, n), dtype=float)
    return dense(spsolve((STIFF * bend.T @ bend + diags(weights)).tocsc(), weights[:, None] * points), 1)


def corners(points, along, fixed):
    """The numbers of the points that a track needs, so that it stays CLOSE to all of them."""
    kept = {0, len(points) - 1, *fixed}
    open_ = list(zip(sorted(kept), sorted(kept)[1:]))
    while open_:
        i, j = open_.pop()
        if j - i < 2:
            continue
        share = (along[i:j + 1] - along[i]) / (along[j] - along[i])
        away = np.linalg.norm(points[i:j + 1] - points[i] - share[:, None] * (points[j] - points[i]), axis=1)
        if away.max() > CLOSE:
            k = i + int(away.argmax())
            kept.add(k)
            open_ += [(i, k), (k, j)]
    return sorted(kept)


def rows(extract, line, own):
    """The rows of one line in lines.js, one for each direction."""
    there, back = sorted({direction for station in own for direction in station})
    ways = {direction: mapped(extract, line, own[0][direction]) for direction in (there, back)}
    ends = [np.array(station[there]["points"])[[0, -1], :2] for station in own]
    near = s.union_all(s.points(np.concatenate(ends))).buffer(1000)
    course = dense(ways[there])
    course = course[s.contains_xy(near.convex_hull, course)]
    other = s.linestrings(ways[back])
    beside = s.line_interpolate_point(other, s.line_locate_point(other, s.points(course)))
    course = (course + s.get_coordinates(beside)) / 2
    own = sorted(own, key=lambda station: place(course, np.array(station[there]["stop"]))[0])
    tracks = [[np.array(station[direction]["points"])[::way, :2] for direction, way in ((there, 1), (back, -1))]
              for station in own]
    course = middle(course, [(one + two) / 2 for one, two in tracks])
    along = np.gradient(course, axis=0)
    along /= np.linalg.norm(along, axis=1)[:, None]
    # Half the way between the tracks, to the left of the course or to the right.
    left = np.stack([-along[:, 1], along[:, 0]], axis=1)
    at, side = [], []
    for one, two in tracks:
        for i in (0, -1):
            at.append(place(course, (one + two)[i] / 2)[0])
            side.append((one - two)[i] / 2 @ left[round(at[-1])])
    offset = np.interp(np.arange(len(course)), at, side)[:, None] * left
    for direction, points, order in ((there, course + offset, own), (back, (course - offset)[::-1], own[::-1])):
        yield track_row(line, direction, points, [station[direction] for station in order])


def track_row(line, direction, points, order):
    """The row of one track. order has the stations as a train comes to them."""
    along = lengths(points)

    def metres(point):
        return float(np.interp(place(points, np.array(point))[0], np.arange(len(points)), along))
    spans = [[metres(track["points"][0]), metres(track["stop"]), metres(track["points"][-1])] for track in order]
    # Flat in the stations, and smoothly from one to the next.
    levels = [track["points"][i][2] for track in order for i in (0, -1)]
    height = np.interp(along, [span[i] for span in spans for i in (0, 2)], levels)
    for before, after, low, high in zip(spans, spans[1:], levels[1::2], levels[2::2]):
        between = (along > before[2]) & (along < after[0])
        share = (along[between] - before[2]) / (after[0] - before[2])
        height[between] = low + (high - low) * share ** 2 * (3 - 2 * share)
    kept = (along >= spans[0][0] - BEYOND) & (along <= spans[-1][2] + BEYOND)
    flat = (points[kept] - ORIGIN) * [1, -1]
    shape = np.stack([flat[:, 0], height[kept], flat[:, 1]], axis=1)
    along, start = along[kept] - along[kept][0], along[kept][0]
    spans = [[at - start for at in span] for span in spans]
    used = corners(shape, along, {int(abs(along - span[i]).argmin()) for span in spans for i in (0, 2)})
    shape = shape[used]
    # The page measures along the corners, which is a little shorter.
    spans = [[round(float(np.interp(at, along[used], lengths(shape))), 2) for at in span] for span in spans]
    return [line, direction, shape.round(2).ravel().tolist(), [[span[0], span[2]] for span in spans],
            [[track["station"], span[1], DOORS[track["doors"]]] for track, span in zip(order, spans)]]


def main(extract):
    text = (OUT / "models.js").read_text()
    names = {row[0] for row in json.loads(text[text.index("(") + 1:text.rindex(")")])}
    found = [row for line, own in sorted(stations(names).items()) for row in rows(extract, line, own)]
    path = OUT / "index.js"
    text = path.read_text()
    index = json.loads(text[text.index("(") + 1:text.rindex(")")])
    index.pop("lines", None)
    if found:
        # The page asks for the tracks only where index.js says that there are any.
        index["lines"] = True
        (OUT / "lines.js").write_text(f"document.currentScript.lines({json.dumps(found, separators=(',', ':'))})\n")
    path.write_text(f"showMap({json.dumps(index, separators=(',', ':'))})\n")
    print(f"{len(found)} tracks below ground, {sum(len(row[3]) for row in found)} stops")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extract", nargs="?", default="data/build/centre.osm.pbf")
    main(Path(parser.parse_args().extract))
