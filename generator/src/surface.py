"""Write the course of the trains in the open to surface.js, for the page to run them by the clock alone.

overrides/rules/trains.json says which routes of OSM run, with which train and how often. Out and back make a round trip:
at its end a train goes back from the platform where it came in, over the switches that OSM has there. Each stretch of
track is in the file once. The times are chosen so that no two trains meet on one track. PIECES.md describes the file.
Run it after tracks.py and lines.py. --all also measures the file for every route in OSM, without writing it."""

import argparse
import gzip
import heapq
import json
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import shapely as s
from scipy.sparse import csr_matrix, identity
from scipy.sparse.linalg import spsolve

from cells import CELL, ORIGIN, OUT, index
from lines import DOORS, corners, direction, lengths, place, smooth
from levels import level
from models import entries
from names import read
from services import drawn, routes, survey

RULES = Path("overrides/rules/trains.json")
# The top of the rails above the points of a track, metres between two points of the course, and how far from it the rails
# can lie.
RAIL, STEP, NEAR = .15, 2, .6
# Seconds with open doors, where a train comes in at the end of its line, and that it waits there at least. The page lets
# the doors slide for SLIDE after that.
STAND, END, TURN, SLIDE, PUSH = 22, 20, 60, 1.2, 1
# Two trains keep this many seconds and metres between them. Switches need room to both sides.
LATER, ROOM, BLOCK = 8, 12, 20
# A train can go on over a switch that turns by less than this cosine, and looks this far for the way to turn round.
BEND, SEARCH = .85, 900
# A train that leaves the map runs on until its end is so far beyond the edge.
BEYOND = 60
# A long tunnel has COVER metres of ground above its rails, a short one LOW, and below water it is WATER more. No track is steeper than GRADE.
COVER, LOW, WATER, GRADE = 7, 4.6, 11, .055
# A tunnel shorter than this is a box below a road, and runs evenly. An open gap shorter than GAP is a part of the tunnel.
# Two tracks nearer than BESIDE lie in one tunnel, and its walls are WIDE from the track.
BOX, GAP, BESIDE, WIDE = 300, 90, 4.6, 2.3


class Rails:
    """The tracks in OSM: the points that follow each other, and the pieces between them that lie in a tunnel. deep has those
    of a long tunnel, once close() has seen them."""

    def __init__(self, extract):
        self.ways, self.after, self.hidden, self.deep, self.layers = {}, defaultdict(set), set(), set(), {}
        for tags, line in read(extract, "lines", "railway IN ('rail', 'light_rail', 'subway')"):
            points = [tuple(point) for point in s.get_coordinates(line).round(2).tolist()]
            self.ways[tags["osm_id"]] = points
            for a, b in zip(points, points[1:]):
                self.after[a].add(b)
                self.after[b].add(a)
                self.layers[a, b] = self.layers[b, a] = level(tags)
                if tags.get("tunnel", "no") not in ("no", "building_passage"):
                    self.hidden |= {(a, b), (b, a)}

    def path(self, ways):
        """The points of a route, or None where two of its ways do not meet."""
        ways, found = [self.ways[way] for way in ways if way in self.ways], []
        for k, way in enumerate(ways):
            if not found:
                after = ways[k + 1] if k + 1 < len(ways) else way
                found = list(way if way[-1] in (after[0], after[-1]) else way[::-1])
            elif found[-1] in (way[0], way[-1]):
                found += (way if way[0] == found[-1] else way[::-1])[1:]
            else:
                return None
        return found or None

    def search(self, start, goal):
        """The shortest way for a train from a piece of track to one of others, each as two points."""
        waiting, before = [(0, start, None)], {}
        while waiting:
            total, (a, b), last = heapq.heappop(waiting)
            if (a, b) in before:
                continue
            before[a, b] = last
            if (a, b) in goal:
                found = [b]
                piece = (a, b)
                while piece:
                    found.append(piece[0])
                    piece = before[piece]
                return total, found[::-1]
            if total < SEARCH:
                for c in self.after[b]:
                    u, v = np.subtract(b, a), np.subtract(c, b)
                    if c != a and u @ v > BEND * np.linalg.norm(u) * np.linalg.norm(v):
                        heapq.heappush(waiting, (total + math.dist(b, c), (b, c), (a, b)))
        return None

    def extend(self, path, size):
        """A way with so many more metres of track before and behind it, where there are any. A route in OSM can end in
        the middle of a platform."""
        for _ in range(2):
            path, total = path[::-1], 0
            while total < size:
                here, way = path[-1], np.subtract(path[-1], path[-2])
                ahead = [(np.subtract(c, here) @ way / math.dist(c, here) / np.linalg.norm(way), c)
                         for c in self.after[here] if c != path[-2]]
                if not ahead or max(ahead)[0] < BEND:
                    break
                path.append(max(ahead)[1])
                total += math.dist(here, path[-1])
        return path

    def turn(self, arriving, leaving, long):
        """How a train gets from the end of one route to the other way: the points that it goes on before it turns, where
        it turns, and its new way from there."""
        goal = set(zip(leaving, leaving[1:]))
        direct = self.search((arriving[-1], arriving[-2]), goal)
        if direct:
            return [], direct[1]
        # Go on into a siding, far enough to clear the switches, and come back.
        options, waiting, seen = [], [(0, [*arriving[-2:]])], set()
        while waiting:
            total, way = heapq.heappop(waiting)
            if way[-1] in seen or total > SEARCH:
                continue
            seen.add(way[-1])
            back = self.search((way[-1], way[-2]), goal)
            if back and total > long + 10:
                options.append((total + back[0], way[1:], back[1]))
            for c in self.after[way[-1]]:
                u, v = np.subtract(way[-1], way[-2]), np.subtract(c, way[-1])
                if c != way[-2] and u @ v > BEND * np.linalg.norm(u) * np.linalg.norm(v):
                    heapq.heappush(waiting, (total + math.dist(way[-1], c), [*way, c]))
        return min(options)[1:] if options else None


    def close(self, path):
        """Count short gaps between the tunnels along a way as covered. Return the long tunnels, as shapes."""
        pieces = list(zip(path, path[1:]))
        for _ in range(2):
            dark = np.array([piece in self.hidden for piece in pieces])
            runs = np.split(np.arange(len(pieces)), np.flatnonzero(np.diff(dark)) + 1)
            sizes = [sum(math.dist(*pieces[k]) for k in run) for run in runs]
            for run, size in list(zip(runs, sizes))[1:-1]:
                if size < GAP and not dark[run[0]]:
                    self.hidden |= {way for k in run for way in (pieces[k], pieces[k][::-1])}
        runs = [run for run, size in zip(runs, sizes) if dark[run[0]] and size > BOX]
        self.deep |= {way for run in runs for k in run for way in (pieces[k], pieces[k][::-1])}
        return [s.LineString([pieces[run[0]][0], *(pieces[k][1] for k in run)]) for run in runs]


class Leg:
    """One way of a round trip: the points that it runs on, and its stops as [name, metres, doors, seconds]. begin and
    finish say where the middle of the train starts and ends."""

    def __init__(self, line, name, path, stops):
        self.line, self.to, self.path, self.stops = line, name, path, stops


def joined(first, second):
    """Two lists of points that share a point, as one. The second one counts from there."""
    at = next(k for k, point in enumerate(first) if point == second[0])
    return first[:at] + second


def reach(area, path, long):
    """A way with only as much beyond the map as hides a train, and whether it leaves the map at its start and its end."""
    inside = np.flatnonzero(s.contains_xy(area, *np.transpose(path)))
    edges = [bool(inside[0] > 0), bool(inside[-1] < len(path) - 1)]
    first, last = inside[[0, -1]]
    for way in (-1, 1):
        k, total = first if way < 0 else last, 0
        while 0 <= k + way < len(path) and total < long + BEYOND:
            total += s.LineString([path[k], path[k + way]]).difference(area).length
            k += way
        first, last = (k, last) if way < 0 else (first, k)
    return path[first:last + 1], edges


def legs_of(rails, service, known, points, platforms, tracks, stock, area):
    """The two legs of a service, or why there are none. Where a service leaves the map, its train goes out of sight and
    comes back later, on any track."""
    ways, long, rides = [], stock["long"], stock.get("ride", False)
    for name in service["routes"]:
        found = [(rails.path(own), [(re.sub(r" \(?Platforms? .*", "", points[i][0]), points[i][1]) for i in stops if i in points])
                 for _, other, stops, own in known if other == name]
        if not found or not found[0][0] or not found[0][1]:
            return f"{name}: " + ("its ways do not meet" if found else "not in OSM")
        ways.append((rails.extend(found[0][0], long), found[0][1]))
    if "between" in service:
        # Only a part of the routes, between two of their stops.
        for k, (path, stops) in enumerate(ways):
            line = s.LineString(path)
            at = sorted((line.project(point), i) for i, (name, point) in enumerate(stops) if name in service["between"])
            nodes = s.line_locate_point(line, s.points(path))
            kept = (nodes > at[0][0] - long / 2 - 5) & (nodes < at[1][0] + long / 2 + 5)
            first, last = np.flatnonzero(kept)[[0, -1]]
            ways[k] = path[max(first - 1, 0):last + 2], stops[at[0][1]:at[1][1] + 1]
    if "swap" in service:
        # Here the train comes in over the switches, to the platform where the other way begins.
        k = [stops[-1][0] for _, stops in ways].index(service["swap"])
        (path, stops), (other, after) = ways[k], ways[1 - k]
        over = rails.turn(other[::-1], path[::-1], long)
        ways[k] = joined_end(over[1], path[::-1])[::-1], [*stops[:-1], after[0]]
    ends = [stops[-1][0] if "between" in service else name.split(" → ")[-1] for name, (_, stops) in zip(service["routes"], ways)]
    ways, edges = zip(*(((path, stops), own) for (path, own), stops in
                        ((reach(area, path, long), [stop for stop in stops if area.contains(stop[1])]) for path, stops in ways)))
    (out, _), (back, _) = ways
    turns = [None if edges[k][0] or edges[1 - k][1] else rails.turn(ways[1 - k][0], ways[k][0], long) or False for k in (0, 1)]
    for k, turn in enumerate(turns):
        # Nobody sees a train without people change to the other track deep in a tunnel.
        if turn is False and not rides and {tuple(ways[1 - k][0][-2:]), tuple(ways[k][0][:2])} <= rails.hidden:
            turns[k] = None
    if False in turns:
        return f"{service['routes'][turns.index(False)]}: no way to turn round"
    legs = []
    for k, (path, stops) in enumerate(ways):
        here, there = turns[k], turns[1 - k]
        # The way begins at the platform of the last train, and goes on into the siding at the other end.
        begun = joined_end(here[1], path) if here else path
        whole = begun + there[0][1:] if there and there[0] else begun
        leg = Leg(service["line"], ends[k], whole, [])
        line = s.LineString(whole)
        size = line.length
        bare = line.difference(s.union_all(rails.close(whole) or [s.Point()]).buffer(.1))
        for i, (name, point) in enumerate(stops):
            own = next((track for track in tracks if math.dist(track["stop"][:2], point.coords[0]) < 120
                        and direction(track, 0) @ along_way(line, track["stop"]) > .7), None)
            if own:
                at, doors = line.project(s.Point(own["stop"][:2])), DOORS[own["doors"]]
            elif rides and point.distance(bare) > long / 2:
                # Nobody has built this station yet, so a train with people in it passes it.
                continue
            else:
                at, doors = platform(line, point, platforms, long)
            # The train starts where the last one came in, which can be the other platform.
            leg.stops.append([name, min(max(at, long / 2 + 2), size - long / 2 - 2), doors, stock.get("stand", STAND)])
        leg.stops = [stop for stop, after in zip(leg.stops, [*leg.stops[1:], [0, math.inf]]) if stop[1] < after[1] - 50]
        first, last = (line.project(stops[i][1]) for i in (0, -1))
        edge = [min(max(at, long / 2 + 2), size - long / 2 - 2) for at in (first, last)]
        # At a station without a model the train turns in the dark.
        leg.edges = [here is None, there is None]
        leg.begin = long / 2 + 2 if not here or here[0] else leg.stops[0][1] if leg.stops[0][0] == stops[0][0] else edge[0]
        leg.finish = size - long / 2 - 2 if not there or there[0] else leg.stops[-1][1] if leg.stops[-1][0] == stops[-1][0] else edge[1]
        leg.line_of = line
        legs.append(leg)
    for k, leg in enumerate(legs):
        after = legs[1 - k]
        if turns[1 - k] and not turns[1 - k][0]:
            # The train goes back from where it stands, and its doors are on its other side then.
            here = after.line_of.project(leg.line_of.interpolate(leg.finish))
            if after.stops[0][1] == after.begin and leg.stops[-1][1] == leg.finish:
                after.stops[0][1:3] = here, -leg.stops[-1][2]
            after.begin = here
    return legs


def joined_end(start, path):
    """A way to a route, followed by the rest of that route."""
    at = {piece: k for k, piece in enumerate(zip(path, path[1:]))}[start[-2], start[-1]]
    return start + path[at + 2:]


def along_way(line, point):
    """The direction of a line beside a point."""
    at = line.project(s.Point(point[:2]))
    a, b = (np.array(line.interpolate(d).coords[0]) for d in (max(at - 2, 0), at + 2))
    return (b - a) / max(np.linalg.norm(b - a), 1e-9)


def platform(line, point, platforms, long):
    """Where the middle of a train stands at a stop, and on which side its doors open. The point of OSM can lie at any place
    of the platform, and now and then beside it."""
    at, beside = line.project(point), {}
    near = [platforms.geometries[k] for k in platforms.query(point, predicate="dwithin", distance=long)]
    for place_at in np.arange(at - .8 * long, at + .8 * long, 3):
        if near and 2 < place_at < line.length - 2:
            here = np.array(line.interpolate(place_at).coords[0])
            way = along_way(line, here)
            left = np.array([-way[1], way[0]])
            for side in (1, -1):
                probe = s.LineString([here + side * .5 * left, here + side * 3.1 * left])
                if any(shape.intersects(probe) for shape in near):
                    beside.setdefault(side, []).append(place_at)
    # The part of each side without a gap that lies nearest to the point, if a few doors fit there.
    parts = {}
    for side, places in beside.items():
        runs = np.split(np.array(places), np.flatnonzero(np.diff(places) > 7) + 1)
        run = min(runs, key=lambda run: max(run[0] - at, at - run[-1], 0) - len(run) / 100)
        if run[-1] - run[0] > .3 * long:
            parts[side] = run
    if not parts:
        return at, 0
    most = max(len(run) for run in parts.values())
    parts = {side: run for side, run in parts.items() if len(run) > .7 * most}
    run = max(parts.values(), key=len)
    return (run[0] + run[-1]) / 2, 0 if len(parts) == 2 else -next(iter(parts))


def cut(legs):
    """Cut the ways of all legs into stretches that each leg runs along from end to end. Return them, and for each leg its
    stretches, where -1 is the first one the other way round."""
    beside, ends = defaultdict(set), set()
    for leg in legs:
        ends |= {leg.path[0], leg.path[-1]}
        for a, b in zip(leg.path, leg.path[1:]):
            beside[a].add(b)
            beside[b].add(a)
    ends |= {point for point, others in beside.items() if len(others) != 2}
    stretches, number, found = [], {}, []
    for leg in legs:
        own, start = [], 0
        for k in range(1, len(leg.path)):
            if leg.path[k] in ends:
                points = tuple(leg.path[start:k + 1])
                if points[::-1] in number:
                    own.append(-number[points[::-1]])
                else:
                    if points not in number:
                        stretches.append(points)
                        number[points] = len(stretches)
                    own.append(number[points])
                start = k
        found.append(own)
    return stretches, found


def heights(stretches, rails, tracks, ground, water, lay=True):
    """The points of each stretch every STEP metres, with the height of the rails. In the open that is in the tiles. A
    tunnel runs from one end to the other, below the ground and the water, and through the stations with a model."""
    shapes, hidden, far, layers = [], [], [], []
    for points in stretches:
        line = s.LineString(points)
        steps = max(2, round(line.length / STEP)) + 1
        at = np.linspace(0, line.length, steps)
        shapes.append(s.get_coordinates(s.line_interpolate_point(line, at)))
        ends = lengths(np.array(points))
        here = np.clip(np.searchsorted(ends, at, side="right") - 1, 0, len(points) - 2)
        for found, known in ((hidden, rails.hidden), (far, rails.deep)):
            found.append(np.array([piece in known for piece in zip(points, points[1:])])[here])
        layers.append(np.array([rails.layers[piece] for piece in zip(points, points[1:])])[here])
    flat, dark, deep, layers = (np.concatenate(parts) for parts in (shapes, hidden, far, layers))
    height, built = np.full(len(flat), np.nan), np.zeros(len(flat), dtype=bool)
    first = np.r_[0, np.cumsum([len(shape) for shape in shapes])]
    if lay:
        pieces = s.STRtree(s.linestrings([pair for track in drawn() for pair in np.stack((track[:-1], track[1:]), axis=1)]))
        which, near = pieces.query(s.points(flat), predicate="dwithin", distance=NEAR)
        ends = s.get_coordinates(pieces.geometries, include_z=True).reshape(-1, 2, 3)
        near, which = near[~dark[which]], which[~dark[which]]
        share = s.line_locate_point(pieces.geometries[near], s.points(flat[which])) / np.maximum(s.length(pieces.geometries[near]), .01)
        level = ends[near, 0, 2] + share * (ends[near, 1, 2] - ends[near, 0, 2])
        options = defaultdict(list)
        for k, z in zip(which.tolist(), level.tolist()):
            options[k].append(z)
        for a, b in zip(first, first[1:]):
            # Where tracks cross on two levels, keep to the one that runs on.
            last = None
            for k in range(a, b):
                if options.get(k):
                    last = height[k] = min(options[k], key=lambda z: abs(z - last) if last is not None else 0)
        height += RAIL
    # A model brings its own track, which can lie a little beside that of OSM.
    for track in tracks:
        own = s.LineString(track["points"][:, :2])
        for a, b in zip(first, first[1:]):
            line = s.LineString(flat[a:b])
            if line.distance(s.Point(track["stop"][:2])) > 12 or abs(along_way(line, track["stop"]) @ direction(track, 0)) < .7:
                continue
            at = s.line_locate_point(own, s.points(flat[a:b]))
            inside = (at > 0) & (at < own.length)
            there = s.get_coordinates(s.line_interpolate_point(own, at))
            shift = (there - flat[a:b])
            away = s.distance(s.points(flat[a:b]), own)
            edges = np.flatnonzero(inside)[[0, -1]]
            for k in range(b - a):
                if not inside[k]:
                    edge = edges[abs(edges - k).argmin()]
                    shift[k] = shift[edge] * max(0, 1 - abs(edge - k) * STEP / 100)
            flat[a:b] += shift
            height[a:b][inside] = np.interp(at[inside], lengths(track["points"][:, :2]), track["points"][:, 2])
            built[a:b] |= inside
    # The points of all stretches as one network, in which those at a shared end are one.
    number, ids = {}, np.empty(len(flat), dtype=int)
    for k, points in enumerate(stretches):
        for i in range(first[k], first[k + 1]):
            end = points[0] if i == first[k] else points[-1] if i == first[k + 1] - 1 else i
            ids[i] = number.setdefault(end, len(number))
    links = defaultdict(list)
    for a, b in zip(first, first[1:]):
        for i in range(a, b - 1):
            size = float(np.linalg.norm(flat[i + 1] - flat[i]))
            links[ids[i]].append((ids[i + 1], size))
            links[ids[i + 1]].append((ids[i], size))
    known = {}
    for i in np.flatnonzero(~np.isnan(height)):
        known[ids[i]] = min(known.get(ids[i], np.inf), height[i])

    def spread(start, grade):
        """The least value at each point, from some that grow by grade for each metre."""
        best, waiting = dict(start), [(z, k) for k, z in start.items()]
        heapq.heapify(waiting)
        while waiting:
            z, k = heapq.heappop(waiting)
            if z > best[k]:
                continue
            for other, size in links[k]:
                if z + grade * size < best.get(other, np.inf):
                    best[other] = z + grade * size
                    heapq.heappush(waiting, (best[other], other))
        return best
    free = [k for k in links if k not in known]
    if free and known:
        # An even slope between what is known, as far as the ground above it allows.
        value = dict(known)
        at = {k: i for i, k in enumerate(free)}
        rows, cols, data, right = [], [], [], np.zeros(len(free))
        for k in free:
            total = sum(1 / size for _, size in links[k])
            for other, size in links[k]:
                if other in at:
                    rows.append(at[k])
                    cols.append(at[other])
                    data.append(-1 / size / total)
                else:
                    right[at[k]] += known[other] / size / total
        even = spsolve((csr_matrix((data, (rows, cols)), shape=(len(free),) * 2) + identity(len(free)) * (1 + 1e-9)).tocsc(), right)
        place_of = {ids[i]: i for i in range(len(flat))}
        where = flat[[place_of[k] for k in free]]
        land = survey(ground, where)
        if lay:
            # A long tunnel goes below the tracks that it crosses, which can lie in a cutting.
            i, over = pieces.query(s.points(where), predicate="dwithin", distance=BESIDE)
            np.fmin.at(land, i, ends[over, :, 2].min(axis=1))
        wet = s.intersects(water, s.points(where)) if water is not None else np.zeros(len(free), dtype=bool)
        roof = np.where(np.isnan(land), np.inf, np.where(wet, np.minimum(land, 1) - WATER, land) - COVER)
        # A box needs only as much as lets a train pass below the street. Where its ground is no higher than the track, it
        # is a station or a cutting below a building, and the track stays there.
        far = {ids[i] for i in np.flatnonzero(deep)}
        box = np.array([k not in far for k in free])
        roof = np.where(box, np.where(land > even + 2, roof + COVER - LOW, np.inf), roof)
        dark_at = {ids[i] for i in np.flatnonzero(dark)}
        low = spread({k: -z for k, z in known.items()}, GRADE)
        # Where two tunnels cross, the one on the lower layer goes below the other, once that has its height.
        under = s.STRtree(s.points(where)).query(s.points(where), predicate="dwithin", distance=3 * BESIDE)
        layer = np.array([layers[place_of[k]] for k in free])
        lower, upper = under[:, layer[under[0]] < layer[under[1]]]
        for _ in range(3):
            cap = spread({k: z for k, z in zip(free, roof) if k in dark_at and np.isfinite(z)}, GRADE)
            for k, z in zip(free, even):
                value[k] = max(min(z, cap.get(k, np.inf)), -low.get(k, np.inf))
            np.fmin.at(roof, lower, np.array([value[k] for k in free])[upper] - COVER)
        for i in np.flatnonzero(np.isnan(height)):
            height[i] = value[ids[i]]
    found = []
    for a, b in zip(first, first[1:]):
        level = height[a:b].copy()
        loose = dark[a:b] & ~built[a:b]
        if b - a > 8 and loose.any():
            # Round the corners of the slopes in a tunnel.
            hold = np.where(loose, .02, 1e6)
            hold[[0, -1]] = 1e6
            level = np.where(loose, smooth(level[:, None], hold, 1e4)[:, 0], level)
        found.append((np.column_stack((flat[a:b], level)), dark[a:b] & ~built[a:b], deep[a:b], dark[a:b]))
    return found


def tunnels(shapes):
    """The walls of the tunnels as [stretch, from, to, left, right], in metres along the stretch. left and right say how far
    from the track the wall is, or 0 where another track lies there. Then 1 for a short tunnel, which is a box, and 1 at
    each end where the track comes into the open."""
    points = np.concatenate([xyz[dark] if dark.any() else np.empty((0, 3)) for xyz, dark, *_ in shapes])
    owner = np.concatenate([np.full(dark.sum(), k) for k, (_, dark, *_) in enumerate(shapes)])
    tree = s.STRtree(s.points(points[:, :2])) if len(points) else None
    found = []
    for k, (xyz, dark, deep, hidden) in enumerate(shapes):
        along = lengths(xyz)
        for run in np.split(np.arange(len(dark)), np.flatnonzero(np.diff(dark)) + 1):
            if not dark[run[0]] or len(run) < 2:
                continue
            way = np.gradient(xyz[run, :2], axis=0)
            left = np.column_stack((-way[:, 1], way[:, 0])) / np.maximum(np.linalg.norm(way, axis=1), 1e-9)[:, None]
            walls = np.full((len(run), 2), WIDE)
            i, near = tree.query(s.points(xyz[run, :2]), predicate="dwithin", distance=2 * WIDE + 2)
            for n, other in zip(i, near):
                aside = (points[other, :2] - xyz[run[n], :2]) @ left[n]
                if owner[other] != k and abs(points[other, 2] - xyz[run[n], 2]) < 3 and abs(aside) > .3:
                    walls[n, int(aside < 0)] = 0 if abs(aside) < BESIDE else min(walls[n, int(aside < 0)], abs(aside) / 2 - .05)
            # One row for each part with the same walls.
            state = (walls > 0) @ [1, 2]
            for part in np.split(np.arange(len(run)), np.flatnonzero(np.diff(state)) + 1):
                a, b = run[part[0]], min(run[part[-1]] + 1, len(dark) - 1)
                found.append([k, round(along[a], 2), round(along[b], 2), *walls[part].min(axis=0).round(2).tolist(), int(not deep[run].any()),
                              int(a == run[0] and a > 0 and not hidden[a - 1]), int(b == run[-1] + 1 and not hidden[b])])
    return found


def course(leg, fast):
    """When the middle of a train is where, as the corners of speed, like courseOf in timetable.js. Return the seconds and
    the metres, and the seconds of the whole leg."""
    t, at, times, places = 0, leg.begin, [0], [leg.begin]

    def run(size):
        """Go on by so many metres, from rest to rest."""
        nonlocal t, at
        if size <= 0:
            return
        top = min(fast, math.sqrt(PUSH * size))
        up = top * top / 2 / PUSH
        for k in np.linspace(0, 1, 9)[1:]:
            times.append(t + k * top / PUSH)
            places.append(at + k * k * up)
        flat = (size - 2 * up) / top
        times.append(t + top / PUSH + flat)
        places.append(at + size - up)
        for k in np.linspace(1, 0, 9)[1:]:
            times.append(t + 2 * top / PUSH + flat - k * top / PUSH)
            places.append(at + size - k * k * up)
        t += 2 * top / PUSH + flat
        at += size

    def stand(seconds):
        nonlocal t
        t += seconds
        times.append(t)
        places.append(at)
    for k, (_, stop, _, seconds) in enumerate(leg.stops):
        run(stop - at)
        last = k == len(leg.stops) - 1 and leg.finish == stop
        stand(seconds + (0 if last else SLIDE))
    run(leg.finish - at)
    return np.array(times), np.array(places), t


def blocks(leg, number, sizes, counts):
    """The places that a leg runs over, as the stretch and a part of it, with the metres from the start of the leg."""
    found, start = [], 0
    for ref in number:
        size, count = sizes[abs(ref) - 1], counts[abs(ref) - 1]
        for k in range(count):
            own = k if ref > 0 else count - 1 - k
            found.append(((abs(ref), own), start + size * k / count, start + size * (k + 1) / count))
        start += size
    return found


def timetable(services, stretches, sizes, stocks, area):
    """Choose when the trains of each service leave, so that no two are on one block of track at a time. Each leg gets its
    offset, and the time that the train waits before it. Return the services without a free time."""
    runs, counts = [], [max(1, round(size / BLOCK)) for size in sizes]
    # Nobody sees what happens beyond the edge of the map.
    seen = {(i + 1, k) for i, (points, count) in enumerate(zip(stretches, counts))
            for k in np.flatnonzero(s.contains_properly(area.buffer(BLOCK), s.line_interpolate_point(
                s.LineString(points), (np.arange(count) + .5) / count, normalized=True))).tolist()}
    for service, legs, numbers in services:
        stock, spans, totals = stocks[service["stock"]], [], []
        for leg, number in zip(legs, numbers):
            times, places, total = course(leg, stock["fast"])
            half, rows = stock["long"] / 2 + ROOM, []
            order = np.maximum.accumulate(places + np.arange(len(places)) * 1e-9)
            for key, low, high in blocks(leg, number, sizes, counts):
                if key not in seen or high < leg.begin - half or low > leg.finish + half:
                    continue
                enter = 0 if low - half <= leg.begin else np.interp(low - half, order, times)
                leave = total if high + half >= leg.finish else np.interp(high + half, order, times)
                rows.append((key, float(enter), float(leave) + LATER))
            spans.append(rows)
            totals.append(total)
        # Out of sight, a train can wait as long as it likes.
        free = any(legs[0].edges) or any(legs[1].edges)
        runs.append([service["every"], spans, totals, free])
    # A train rather waits where no other service comes.
    used = [{key for rows in spans for key, *_ in rows} for _, spans, *_ in runs]
    for k, run in enumerate(runs):
        others = set().union(*used[:k], *used[k + 1:])
        run.append([any(key in others for key, enter, _ in rows if enter == 0) for rows in run[1]])
    # Those that run most often come first. Where one finds no time, try other orders.
    order, best = sorted(range(len(runs)), key=lambda k: runs[k][0]), None
    chance = random.Random(1)
    for _ in range(100):
        taken, found, lost = defaultdict(list), {}, []
        for k in order:
            plan = fit(*runs[k], taken, chance if best else None)
            if not plan:
                lost.append(k)
                continue
            found[k] = plan
            for key, enter, leave in plan[-1]:
                taken[key].append((enter + plan[1], leave + plan[1], runs[k][0]))
        if best is None or len(found) > len(best[0]):
            best = found, lost
        if not lost:
            break
        chance.shuffle(order)
    found, lost = best
    for k, (room, offset, starts, waits, own) in found.items():
        service, legs, _ = services[k]
        every, _, totals, *_ = runs[k]
        for leg, start, wait, total in zip(legs, starts, waits[::-1], totals):
            leg.offset, leg.wait, leg.total = round((offset + start - wait) % every, 1), round(wait, 1), total
        print(f"{service['routes'][0]}: {sum(totals) / 60:.0f} minutes on the way, waits {waits[1]:.0f} and {waits[0]:.0f} s, "
              f"{round((sum(totals) + sum(waits)) / every)} trains, {room:.0f} s to the next one at the nearest")
    return lost


def fit(every, spans, totals, free, busy, taken, chance):
    """The best time for one service between those that have theirs: the seconds to the nearest train, the offset, the start
    of both legs, the waits, and when its first train is on which block. With chance it can also be another good one."""
    best, offsets = None, np.arange(0, every, 5)
    least = TURN - END
    # Most blocks see one leg pass once, and then only the time of that leg counts. At the ends of the line the waits count too.
    count = Counter(key for rows in spans for key, *_ in rows)
    held = {key for rows in spans for key, enter, _ in rows if count[key] > 1 or enter == 0}
    alone = [nearest([row for row in rows if row[0] not in held], every, taken) for rows in spans]
    if any(room.max() < 0 for room in alone):
        return None
    trips = math.ceil((sum(totals) + 2 * least) / every)
    for trips in (trips, trips + 1):
        spare = trips * every - sum(totals) - 2 * least
        for share in np.linspace(0, 1, max(31, math.ceil(spare / 10)) if free else 31):
            # The first wait is at the end of the first leg.
            waits = [least + spare * share, least + spare * (1 - share)]
            starts = [0, totals[0] + waits[0]]
            room = np.minimum(alone[0][offsets], alone[1][np.floor(offsets + starts[1]).astype(int) % every])
            if room.max() < 0:
                continue
            own = together([(key, starts[k] + enter - (waits[k - 1] if enter == 0 else 0), starts[k] + leave)
                            for k in (0, 1) for key, enter, leave in spans[k] if key in held], trips * every)
            if itself(own, every):
                continue
            room = np.minimum(room, nearest(own, every, taken)[offsets])
            good = np.flatnonzero(room >= (5 if chance else room.max()))
            if not len(good):
                continue
            k = int(chance.choice(good.tolist()) if chance else good[0])
            score = min(room[k], 60) - sum(wait for wait, shared in zip(waits, busy[::-1]) if shared) / 5
            score += chance.random() * 60 if chance else 0
            if room[k] >= 0 and (best is None or score > best[0]):
                best = score, (float(room[k]), int(offsets[k]), starts, waits)
        if best:
            room, offset, starts, waits = best[1]
            own = together([(key, starts[k] + enter - (waits[k - 1] if enter == 0 else 0), starts[k] + leave)
                            for k in (0, 1) for key, enter, leave in spans[k]], trips * every)
            return room, offset, starts, waits, own
    return None


def nearest(rows, every, taken):
    """The seconds to the nearest other train on some blocks, for each second that a train can leave at, or -1 where two meet.
    It can be up to a second less than in truth."""
    room, pairs = np.full(every, float(every)), set()
    if any(leave - enter > every for _, enter, leave in rows):
        return room - 2 * every
    for key, enter, leave in rows:
        for a, b, other in taken.get(key, ()):
            common = math.gcd(every, other)
            pairs.add((common, math.floor(enter - b) % common, math.ceil(leave - enter + b - a)))
    for common, after, long in pairs:
        gap = (after + np.arange(every)) % common
        # Both gaps and both trains fill the time exactly, or they overlap.
        left = np.minimum(gap, common - long - gap - 1)
        room = np.where(left < 0, -1, np.minimum(room, left))
    return room


def together(own, trip):
    """The times of one train on each block. Where it comes in, waits and goes out again, that is one time. trip is how long
    the whole round takes."""
    by, found = defaultdict(list), []
    for key, enter, leave in own:
        by[key].append([enter, leave])
    for key, rows in by.items():
        rows.sort()
        kept = [rows[0]]
        for enter, leave in rows[1:]:
            if enter <= kept[-1][1] + 1:
                kept[-1][1] = max(kept[-1][1], leave)
            else:
                kept.append([enter, leave])
        # The end of the round runs on into its beginning.
        if len(kept) > 1 and kept[0][0] + trip <= kept[-1][1] + 1:
            kept[-1][1] = max(kept[-1][1], kept[0][1] + trip)
            kept.pop(0)
        found += [(key, *row) for row in kept]
    return found


def itself(own, every):
    """Whether two trains of one service meet."""
    by = defaultdict(list)
    for key, enter, leave in own:
        by[key].append((enter, leave))
    return any(b - a > every or any((c - a) % every < b - a or (a - c) % every < d - c for c, d in rows[i + 1:])
               for rows in by.values() for i, (a, b) in enumerate(rows))


def pack(services, stretches, shapes, walls, stocks):
    """The value of surface.js. PIECES.md describes it."""
    names, text = [], {}

    def name(value):
        if value not in text:
            text[value] = len(names)
            names.append(value)
        return text[value]
    found, sizes, used_of = [], [], []
    for xyz, *_ in shapes:
        flat = (xyz[:, :2] - ORIGIN) * [1, -1]
        shape = np.column_stack((flat[:, 0], xyz[:, 2], flat[:, 1]))
        along = lengths(shape)
        used = corners(shape, along, set())
        points = np.rint(shape[used] * 100).astype(int)
        found.append(np.diff(points, axis=0, prepend=0).ravel().tolist())
        sizes.append(lengths(points / 100)[-1])
        used_of.append(lengths(xyz[:, :2])[-1])
    rows = []
    for service, legs, numbers in services:
        kind = list(stocks).index(service["stock"])
        own = []
        for k, (leg, number) in enumerate(zip(legs, numbers)):
            # From metres on the plan to metres along the file.
            plan = np.r_[0, np.cumsum([used_of[abs(ref) - 1] for ref in number])]
            real = np.r_[0, np.cumsum([sizes[abs(ref) - 1] for ref in number])]
            at = lambda place: round(float(np.interp(place, plan, real)), 1)
            stops = [value for stop in leg.stops for value in (name(stop[0]), at(stop[1]), stop[2], round(stop[3], 1))]
            own.append([name(leg.to), leg.offset, at(leg.begin), at(leg.finish), leg.wait, number, stops])
        rows.append([name(service["line"]), kind, service["every"], own])
    return [[[key, value["long"], value["fast"]] for key, value in stocks.items()], names, found,
            [[row[0], *row[1:]] for row in walls], rows]


def main(extract, ground, every_route):
    rules, known, rails = json.loads(RULES.read_text()), list(routes(extract)), Rails(extract)
    points = {tags["osm_id"]: (tags["name"], point) for tags, point in read(extract, "points", "name IS NOT NULL")}
    platforms = s.STRtree([shape.buffer(1.5 if kind == "lines" else 0) for kind in ("lines", "multipolygons")
                           for tags, shape in read(extract, kind, "other_tags LIKE '%platform%'")
                           if tags.get("railway") == "platform"])
    water = [shape.buffer(0) for _, shape in read(extract, "multipolygons", "natural = 'water'") if shape.area > 2e4]
    water = s.union_all(water)
    s.prepare(water)
    text = (OUT / "models.js").read_text()
    shown = {row[0] for row in json.loads(text[text.index("(") + 1:text.rindex(")")])}
    lines = {service["line"] for service in rules["services"]}
    tracks = [track | {"points": np.array(track["points"], dtype=float)}
              for folder in sorted({props["folder"] for props in entries(shown)}) if (folder / "models/tracks.json").exists()
              for track in json.loads((folder / "models/tracks.json").read_text()) if track["line"] in lines]
    stocks, services = rules["stocks"], []
    if every_route:
        return measure(rails, known, points, ground, water, stocks)
    area = region()
    for service in rules["services"]:
        calls = [points[i][1] for _, name, own, _ in known if name in service["routes"] for i in own if i in points]
        if not s.contains(area, calls).any():
            continue
        legs = legs_of(rails, service, known, points, platforms, tracks, stocks[service["stock"]], area)
        if isinstance(legs, str):
            print("left out,", legs)
        else:
            services.append([service, legs])
    about = index(True)
    about.pop("surface", None)
    if not services:
        (OUT / "index.js").write_text(f"showMap({json.dumps(about, separators=(',', ':'))})\n")
        return print("no trains in the open")
    stretches, numbers = cut([leg for _, legs in services for leg in legs])
    services = [[*row, numbers[2 * k:2 * k + 2]] for k, row in enumerate(services)]
    laid = heights(stretches, rails, tracks, ground, water)
    sizes = [s.LineString(points).length for points in stretches]
    tight = timetable(services, stretches, sizes, stocks, area)
    for k in tight:
        print("left out, no free time:", services[k][0]["routes"][0])
    services = [row for k, row in enumerate(services) if k not in tight]
    value = pack(services, stretches, laid, tunnels(laid), stocks)
    raw = json.dumps(value, separators=(",", ":"), ensure_ascii=False)
    (OUT / "surface.js").write_text(f"document.currentScript.surface({raw})\n")
    about["surface"] = True
    (OUT / "index.js").write_text(f"showMap({json.dumps(about, separators=(',', ':'))})\n")
    print(f"{len(services)} services on {len(stretches)} stretches of {sum(sizes) / 1000:.1f} km, {len(raw) / 1000:.0f} kB, "
          f"{len(gzip.compress(raw.encode())) / 1000:.0f} kB packed")


def region():
    """The area of the map."""
    return s.union_all([s.box(x, y - CELL, x + CELL, y) for x, y in
                        (ORIGIN + np.multiply(cell[:2], CELL) * [1, -1] for cell in index(True)["cells"])])


def measure(rails, known, points, ground, water, stocks):
    """Print how large the file is with every route in OSM, each one way and with the same train."""
    legs, lost = [], 0
    area = region()
    for service, name, stops, own in known:
        path = rails.path(own)
        if path:
            # The longest part on the map, with one point beyond each end.
            inside = s.contains_xy(area, *np.transpose(path))
            runs = [run for run in np.split(np.arange(len(path)), np.flatnonzero(np.diff(inside)) + 1) if inside[run[0]]]
            if not runs:
                continue
            run = max(runs, key=len)
            path = path[max(run[0] - 1, 0):run[-1] + 2]
        if not service or not path:
            lost += 1
            continue
        rails.close(path)
        leg, line = Leg(service, name, path, []), s.LineString(path)
        leg.stops = [[points[i][0], line.project(points[i][1]), 0, STAND] for i in stops if i in points]
        leg.begin, leg.finish, leg.offset, leg.wait = 0, line.length, 0, 0
        legs.append(leg)
    stretches, numbers = cut(legs)
    laid = heights(stretches, rails, [], ground, water)
    services = [[{"line": leg.line, "stock": next(iter(stocks)), "every": 1800}, [leg], [number]] for leg, number in zip(legs, numbers)]
    raw = json.dumps(pack(services, stretches, laid, tunnels(laid), stocks), separators=(",", ":"), ensure_ascii=False)
    print(f"{len(legs)} routes, and {lost} with gaps, on {len(stretches)} stretches of "
          f"{sum(s.LineString(points).length for points in stretches) / 1000:.0f} km: {len(raw) / 1000:.0f} kB, "
          f"{len(gzip.compress(raw.encode())) / 1000:.0f} kB packed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extract", nargs="?", default="data/raw/london.osm.pbf")
    parser.add_argument("--ground", nargs="+", type=Path, default=sorted(Path("data/raw/lidar-tiles").glob("dtm_*.tif")))
    parser.add_argument("--all", action="store_true", help="measure the file for every route in OSM")
    options = parser.parse_args()
    main(options.extract, options.ground, options.all)
