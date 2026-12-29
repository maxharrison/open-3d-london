"""Write the tracks of the trains below ground to lines.js, for the page to run trains and to build the tunnels.

A station that people can walk into brings its own tracks, in models/tracks.json beside its models. Between two stations
a track follows OSM as smoothly as a train needs. OSM draws many tunnels too close to each other and gives no heights,
so tracks beside each other are pushed apart, and where two cross, one goes below the other."""

import argparse
import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import shapely as s
from scipy.sparse import csr_matrix, diags
from scipy.sparse.csgraph import dijkstra
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree

from cells import ORIGIN, OUT
from models import entries, triangles
from names import level, read

# Metres between two points of a track, how far it goes on beyond its last station, and how far from a station it is
# free to leave OSM.
STEP, BEYOND, FREE = 2, 170, 260
# Metres that a track runs straight on from the mouths of a station. The last one bends a little already.
STRAIGHT = 4
# How stiff a track is, in plan and in height.
STIFF, LEVEL = 8e7, 1e10
# The least way between the middles of two tunnels side by side and above each other, and how far a crossing reaches. A
# tunnel is 4.3 m wide. One that passes a station keeps WIDE away from the track there, because of the platform.
APART, ABOVE, CROSSING, WIDE = 6.2, 4.35, 80, 9
# How far the outside of a tunnel reaches below and above the rails and to the side, and how near to a mouth it belongs
# to the station.
DOWN, UP, SIDE, MOUTH = .7, 3.6, 2.2, 12
# A tunnel gives way to a model by this many metres at most. What is further in the way has to move itself.
GIVE = 1
# Two stations with a longer way between them have others in the middle that have no model yet.
NEXT = 4000
# A corner of the track lies at most this far from the smooth course, in metres.
CLOSE = .03
# Lines with other trains and other tunnels than the deep Tube, which the page does not have yet.
OTHER = {"DLR", "District", "Circle", "Hammersmith & City", "Metropolitan", "Elizabeth", "Thameslink", "Great Northern"}
DOORS = {"right": 1, "left": -1, "both": 0}


def stations(names):
    """The tracks of all stations on the map, by line."""
    found = defaultdict(list)
    for path in sorted({props["folder"] / "models/tracks.json" for props in entries(names)}):
        for track in json.loads(path.read_text()) if path.exists() else ():
            if track["line"] not in OTHER:
                found[track["line"]].append(track | {"points": np.array(track["points"], dtype=float)})
    return found


def lengths(points):
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(points, axis=0), axis=1))]


def dense(points, step=STEP):
    """Points at even steps along a line."""
    along = lengths(points)
    at = np.linspace(0, along[-1], max(1, round(along[-1] / step)) + 1)
    return np.stack([np.interp(at, along, axis) for axis in np.asarray(points, dtype=float).T], axis=1)


def straight(points):
    """The track of a station, a little longer at both ends."""
    first, last = points[0] - points[1], points[-1] - points[-2]
    return np.concatenate(([points[0] + first * STRAIGHT / np.linalg.norm(first)], points,
                           [points[-1] + last * STRAIGHT / np.linalg.norm(last)]))


def place(line, point):
    """The metres along a line to the place nearest to a point."""
    return float(s.line_locate_point(s.linestrings(line[:, :2]), s.points(point[:2])))


class Network:
    """The tracks of a line in OSM, in the direction of travel."""

    def __init__(self, extract, line):
        ends, layers, self.branches, turned = [], [], [], []
        for tags, way in read(extract, "lines", "railway = 'subway'"):
            # Some short pieces do not say which line they are on.
            lines = tags.get("line") or tags.get("name") or ""
            if tags.get("service") or not (line in lines or not tags.get("line") and "Line" not in lines):
                continue
            points = s.get_coordinates(way).round(2)
            pairs = np.stack([points[:-1], points[1:]], axis=1)
            ends.append(pairs if tags.get("oneway") == "yes" else np.concatenate([pairs, pairs[:, ::-1]]))
            layers += [level(tags)] * len(ends[-1])
            self.branches += [tags.get("branch")] * len(ends[-1])
            # A way without a direction usually runs like the trains all the same.
            turned.append(np.arange(len(ends[-1])) >= len(pairs))
        ends, self.layers, self.turned = np.concatenate(ends), np.array(layers), np.concatenate(turned)
        self.points, numbers = np.unique(ends.reshape(-1, 2), axis=0, return_inverse=True)
        self.edges = numbers.reshape(-1, 2)
        self.lines, way = s.STRtree(s.linestrings(ends)), ends[:, 1] - ends[:, 0]
        size = np.linalg.norm(way, axis=1)
        self.ways = way / size[:, None]
        self.graph = csr_matrix((size * (1 + 2 * self.turned), self.edges.T), shape=(len(self.points),) * 2)

    def edge(self, track, end):
        """The piece of track in OSM at the start or the end of a station track. A parallel one can lie nearer, so the
        branch and the direction count too."""
        point, way, branch = s.points(track["points"][end][:2]), direction(track, end), track.get("branch")
        near = self.lines.query(point, predicate="dwithin", distance=40)
        near = near[self.ways[near] @ way > .7]
        if not len(near):
            sys.exit(f"{track['station']}, platform {track['platform']}: no track of OSM runs on from E{point.x:.0f} "
                     f"N{point.y:.0f} within 40 m")
        other = np.array([bool(branch and self.branches[i] and branch != self.branches[i]) for i in near])
        away = s.distance(self.lines.geometries[near], point) + 20 * self.turned[near] + 20 * other
        return self.edges[near[away.argmin()]]

    def layer(self, points):
        """The usual layer of the ways through some points."""
        return float(np.median(self.layers[self.lines.query_nearest(s.points(points), all_matches=False)[1]]))

    def route(self, start, ends):
        """The points of the ways from the end of one station track to the start of others, or None."""
        first = self.edge(start, -1)[1]
        away, before = dijkstra(self.graph, indices=first, limit=NEXT, return_predecessors=True)
        for end in ends:
            last = self.edge(end, 0)[0]
            path = [last]
            while path[-1] != first and before[path[-1]] >= 0:
                path.append(before[path[-1]])
            yield self.points[path[::-1]] if path[-1] == first else None

    def on(self, track, forward):
        """The points of the way beyond a station, straight on at a junction."""
        end = -1 if forward else 0
        here, way = self.edge(track, end)[int(forward)], direction(track, end)
        found, total = [], 0
        while total < BEYOND + FREE:
            ahead = self.edges[self.edges[:, int(not forward)] == here][:, int(forward)]
            found.append(self.points[here])
            if not len(ahead):
                break
            ways = (self.points[ahead] - self.points[here]) * (1 if forward else -1)
            size = np.linalg.norm(ways, axis=1)
            best = (ways @ way / size).argmax()
            if ways[best] @ way <= 0:
                break
            here, way, total = ahead[best], ways[best] / size[best], total + size[best]
        return np.array(found if forward else found[::-1])


def direction(track, end):
    """The direction of travel at the start or the end of a station track."""
    a, b = track["points"][[0, 1] if end == 0 else [-2, -1], :2]
    return (b - a) / np.linalg.norm(b - a)


def chains(network, tracks):
    """The station tracks that follow each other, with the way between them. Every track has one before it and one after
    it at most. At a junction the loop of a branch comes first, and then the shortest way."""
    pairs = []
    for i, one in enumerate(tracks):
        others = [j for j in range(len(tracks)) if j != i and tracks[j]["station"] != one["station"]
                  or j != i and one.get("loop") == f"to platform {tracks[j]['platform']}"]
        for j, way in zip(others, network.route(one, [tracks[j] for j in others])):
            if way is not None:
                pairs.append((tracks[j]["station"] != one["station"], lengths(way)[-1], i, j, way))
    after, before = {}, {}
    for _, _, i, j, way in sorted(pairs, key=lambda pair: pair[:4]):
        if i not in after and j not in before:
            after[i], before[j] = (j, way), i
    for i in range(len(tracks)):
        if i not in before:
            chain, ways = [i], []
            while chain[-1] in after:
                j, way = after[chain[-1]]
                chain.append(j)
                ways.append(way)
            yield [tracks[k] for k in chain], ways


class Track:
    """One track through its stations. guide has the points that it follows, and pull how much each one counts."""

    def __init__(self, network, line, order, ways):
        self.line, self.order = line, order
        paths = [straight(track["points"]) for track in order]
        ways = [network.on(order[0], False), *ways, network.on(order[-1], True)]
        self.layer = network.layer(np.concatenate(ways))
        guide, pull, self.height, self.fixed = [], [], [], []
        for number, way in enumerate(ways):
            way = dense(way) if len(way) > 1 else np.empty((0, 2))
            ends = [paths[number - 1][-1]] if number else []
            ends += [paths[number][0]] if number < len(order) else []
            if len(way) or len(ends) == 2:  # A track ends at the station if it ends there in OSM.
                free = min(FREE, len(way) * STEP / 2.2) if len(ends) == 2 else FREE
                along = np.arange(len(way)) * STEP
                kept = np.ones(len(way), dtype=bool)
                if number:
                    kept &= along > free
                if number < len(order):
                    kept &= along < along[-1] - free if len(way) else False
                course = [end[None, :2] for end in ends]
                course.insert(1 if number else 0, way[kept])
                whole = dense(np.concatenate(course))
                near = cKDTree(way[kept]).query(whole)[0] < STEP if kept.any() else np.zeros(len(whole), dtype=bool)
                cut = slice(1 if number else 0, -1 if number < len(order) else None)
                guide.append(whole[cut])
                pull.append(near[cut].astype(float))
                low, high = (end[2] for end in (ends * 2)[:2])
                share = np.linspace(0, 1, len(whole))[cut]
                self.height.append(low + (high - low) * share ** 2 * (3 - 2 * share))
                self.fixed.append(np.zeros(len(guide[-1]), dtype=bool))
            if number < len(order):
                points = dense(paths[number], 1)
                guide.append(points[:, :2])
                pull.append(np.full(len(points), 1e7))
                self.height.append(points[:, 2])
                self.fixed.append(np.ones(len(points), dtype=bool))
        self.guide, self.pull, self.height, self.fixed = map(np.concatenate, (guide, pull, self.height, self.fixed))
        # Only what is drawn has to keep clear of others.
        inside = np.flatnonzero(self.fixed)
        at = np.arange(len(self.fixed))
        self.drawn = (at > inside[0] - BEYOND / STEP) & (at < inside[-1] + BEYOND / STEP)
        self.passing = abs(at[:, None] - inside).min(axis=1) > 20
        self.wanted, self.hold = self.height.copy(), np.where(self.fixed, 1e9, 1e-1)
        self.solve()

    def solve(self):
        self.plan = smooth(self.guide, self.pull, STIFF)
        self.height = smooth(self.wanted[:, None], self.hold, LEVEL)[:, 0]

    def row(self):
        """The row in lines.js."""
        points = np.column_stack((self.plan, self.height))
        along = lengths(points)
        spans = [[float(np.interp(place(points, point), lengths(points[:, :2]), along))
                  for point in (track["points"][0], np.array(track["stop"]), track["points"][-1])]
                 for track in self.order]
        kept = (along >= spans[0][0] - BEYOND) & (along <= spans[-1][2] + BEYOND)
        flat = (points[kept, :2] - ORIGIN) * [1, -1]
        shape, along, start = np.column_stack((flat[:, 0], points[kept, 2], flat[:, 1])), along[kept], along[kept][0]
        spans = [[at - start for at in span] for span in spans]
        along = along - start
        used = corners(shape, along, {int(abs(along - span[i]).argmin()) for span in spans for i in (0, 2)})
        # The page measures along the corners, which is a little shorter.
        spans = [[round(float(np.interp(at, along[used], lengths(shape[used]))), 2) for at in span] for span in spans]
        return [self.line, self.order[0]["direction"], shape[used].round(2).ravel().tolist(),
                [[span[0], span[2]] for span in spans],
                [[track["station"], span[1], DOORS[track["doors"]]] for track, span in zip(self.order, spans)]]


def smooth(points, weights, stiff):
    """The curve near some points whose bend changes as little as possible."""
    n = len(points)
    bend = diags([-1, 3, -3, 1], [0, 1, 2, 3], shape=(n - 3, n), dtype=float)
    weights = weights + 1e-6
    return spsolve((stiff * bend.T @ bend + diags(weights)).tocsc(), weights[:, None] * points).reshape(n, -1)


def corners(points, along, fixed):
    """The numbers of the points that a track needs, so that it stays CLOSE to all of them."""
    kept = sorted({0, len(points) - 1, *fixed})
    waiting, kept = list(zip(kept, kept[1:])), set(kept)
    while waiting:
        i, j = waiting.pop()
        if j - i < 2:
            continue
        share = (along[i:j + 1] - along[i]) / (along[j] - along[i])
        away = np.linalg.norm(points[i:j + 1] - points[i] - share[:, None] * (points[j] - points[i]), axis=1)
        if away.max() > CLOSE:
            k = i + int(away.argmax())
            kept.add(k)
            waiting += [(i, k), (k, j)]
    return sorted(kept)


def part(tracks):
    """Push tracks apart that lie too close beside each other, and let the lower one of two that cross go below the
    other. Return whether all of them are free."""
    clear = True
    for i, one in enumerate(tracks):
        for two in tracks[i + 1:]:
            away, k = cKDTree(two.plan).query(one.plan, distance_upper_bound=WIDE)
            near = np.flatnonzero(np.isfinite(away))
            near = near[one.drawn[near] & two.drawn[k[near]] & ~(one.fixed[near] & two.fixed[k[near]])]
            k, away = k[near], away[near]
            drop = one.height[near] - two.height[k]
            station = one.fixed[near] & two.passing[k] | two.fixed[k] & one.passing[near]
            apart = np.where(station, WIDE, APART)
            close = np.hypot(away / apart, drop / ABOVE) < 1
            if not close.any():
                continue
            clear = False
            meet = s.intersection(s.linestrings(one.plan[one.drawn]), s.linestrings(two.plan[two.drawn]))
            cross = s.dwithin(s.points(one.plan[near]), meet, CROSSING) & (away < APART)
            beside = close & ~cross
            for a, b, gap, least in zip(near[beside], k[beside], away[beside], apart[beside]):
                push = (one.plan[a] - two.plan[b]) / max(gap, .1) * (least * 1.05 - gap) / 2
                for track, at, way in ((one, a, push), (two, b, -push)):
                    if not track.fixed[at]:
                        track.guide[at] = track.plan[at] + way * (2 if one.fixed[a] or two.fixed[b] else 1)
                        track.pull[at] = max(track.pull[at], 30)
            if (cross & close).any():
                # The lower one goes below, or the one on the lower layer where the heights say nothing. Both give way.
                places = s.get_coordinates(meet)
                which = cKDTree(places).query(one.plan[near])[1]
                usual = (np.bincount(which[cross], drop[cross], len(places))
                         / np.maximum(np.bincount(which[cross], minlength=len(places)), 1))
                order = one.layer - two.layer
                first = np.where((abs(usual) < ABOVE / 2) & (order != 0), order, usual) > 0
                first = np.where(first[which], 1, -1)
                gap = 1.01 * ABOVE * np.sqrt(1 - (away / APART) ** 2, where=cross, out=np.zeros(len(away)))
                lack = np.maximum(gap - first * drop, 0) / 2
                for track, at, way in ((one, near, first), (two, k, -first)):
                    here = cross & ~track.fixed[at] & (lack > 0)
                    track.wanted[at[here]] += (way * lack)[here]
                    track.hold[at[here]] = 1000
    return clear


def solids(names):
    """The triangles of the models below ground, in British National Grid, as an STRtree of their plan and their lowest
    and highest points."""
    found = [np.empty((0, 3, 3))]
    for props in entries(names):
        if type(props.get("level")) in (int, float) and "far" in props:
            shape = triangles(props["folder"] / props["far"]).astype(float)
            found += [np.stack([shape[..., 0] + east, north - shape[..., 2], shape[..., 1] + props["level"]], axis=-1)
                      for east, north in [props["point"]]]
    found = np.concatenate(found)
    return s.STRtree(s.polygons(found[..., :2])), found[..., 2].min(axis=1), found[..., 2].max(axis=1)


def avoid(track, solid):
    """Lead a tunnel over or below the models that it touches, whichever is nearer. Return whether it is as clear as it
    can be. track.cuts keeps the places where a model stands in the way."""
    tree, low, high = solid
    at = np.arange(len(track.plan))
    inside = np.flatnonzero(track.fixed)
    away = abs(at[:, None] - inside[[0, *(np.flatnonzero(np.diff(inside) > 1) + 1)]]).min(axis=1)
    away = np.minimum(away, abs(at[:, None] - inside[[*np.flatnonzero(np.diff(inside) > 1), -1]]).min(axis=1))
    free = np.flatnonzero(track.drawn & ~track.fixed & (away * STEP > MOUTH))
    i, k = tree.query(s.points(track.plan[free]), predicate="dwithin", distance=SIDE)
    i = free[i]
    hit = (low[k] < track.height[i] + UP) & (high[k] > track.height[i] - DOWN)
    track.cuts, moved = [], False
    for n in np.unique(i[hit]):
        own = k[hit & (i == n)]
        up, down = high[own].max() + DOWN - track.height[n], track.height[n] + UP - low[own].min()
        if min(up, down) > GIVE:
            track.cuts.append(n)
            continue
        track.wanted[n] += up if up < down else -down
        track.hold[n] = 1000
        moved = True
    return not moved


def tracks_of(extract, names):
    solid = solids(names)
    found = []
    for line, own in sorted(stations(names).items()):
        network = Network(extract, line)
        found += [Track(network, line, order, ways) for order, ways in chains(network, own)]
    for _ in range(200):
        clear = part(found)
        # Every track gets its turn, so no all() that stops at the first.
        if all([avoid(track, solid) for track in found]) and clear:
            break
        for track in found:
            track.solve()
    return found


def main(extract):
    text = (OUT / "models.js").read_text()
    found = tracks_of(extract, {row[0] for row in json.loads(text[text.index("(") + 1:text.rindex(")")])})
    path = OUT / "index.js"
    text = path.read_text()
    index = json.loads(text[text.index("(") + 1:text.rindex(")")])
    index.pop("lines", None)
    if found:
        # The page asks for the tracks only where index.js says that there are any.
        index["lines"] = True
        rows = json.dumps([track.row() for track in found], separators=(",", ":"))
        (OUT / "lines.js").write_text(f"document.currentScript.lines({rows})\n")
    path.write_text(f"showMap({json.dumps(index, separators=(',', ':'))})\n")
    for track in found:
        for run in np.split(track.cuts, np.flatnonzero(np.diff(track.cuts) > 5) + 1) if track.cuts else ():
            x, y = track.plan[run[len(run) // 2]]
            print(f"{track.line} {track.order[0]['direction']}: a model stands in the tunnel at E{x:.0f} N{y:.0f}")
    print(f"{len(found)} tracks below ground, {sum(len(track.order) for track in found)} stops")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extract", nargs="?", default="data/build/centre.osm.pbf")
    main(Path(parser.parse_args().extract))
