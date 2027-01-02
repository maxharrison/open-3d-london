"""Railways: the platforms beside the tracks, and the lines of the tracks in each cell.

decks.py builds the viaducts and greens.py lays the ballast on the ground. The page draws rails and sleepers along the
lines, and trains can run on them. They come straight from an OSM extract and take their heights from the finished
tiles. PIECES.md describes the files. Give another extract as the first argument, and --all to write the cells of every
piece in index.js."""

import argparse
import json
import math
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import partial

import numpy as np
import shapely as s
from scipy.spatial.distance import cdist
from shapely.ops import substring

import check
from cells import CELL, ORIGIN, OUT, TILE, index, listed, load, save
from decks import heights_at, polygonal, quads
from levels import ASIDE, level as floor, open_rails
from models import halls
from names import read
from scenery import features

# Metres from the ballast to the top of a platform, from the middle of a track to its edge, and to its foot.
PLATFORM, EDGE, FOOT = 1.05, 1.5, 1.4
# A gap this wide between a track and the edge of its platform in OSM is not real.
GAP = 1.6
# The ground is level with a track up to BED metres from its middle, and blends into the land up to BANK.
BED, BANK = 3, 5
# A street and a track that differ by more than this do not cross on the level.
LEVEL = .7
# Half the width of a platform that is mapped as a line, and how far one can be from its track.
NARROW, BESIDE = 1.5, 6
KINDS = {"rail": 0, "light_rail": 1, "subway": 2, "narrow_gauge": 3}
SIDINGS = ("siding", "yard", "spur")
# The two tracks of a line lie this far apart, from the middle of one to the middle of the other.
PAIR = 2.8, 5
# The points of a line are at most this far apart, and it strays from them by at most this much.
SPACING, STRAY = 20, .05
# A short run of tracks has at least this many points, so that the banks at its ends are never most of them.
LEAST = 12
# Where a road or path crosses the tracks, and how far from that point its surface can reach.
CROSSINGS = """other_tags LIKE '%"railway":"level_crossing"%' OR other_tags LIKE '%"railway":"crossing"%'"""
ACROSS = 15
# The page draws the top of a rail this far above a line. At a crossing it is level with the road, and the line slopes
# down to it over the last metres.
RAIL, SLOPE = .15, 5
# No track rises by more than this for each metre, with some room for the noise of the survey.
STEEP, STEP = .06, .3
# How many metres of the tracks before and after a track help to find its bed.
AHEAD = 150
# Tracks that meet differ by less than this many metres, and come together over FADE metres.
APART, FADE = 4, 60


class Slab:
    """The top of a platform, which follows the tracks beside it."""
    def __init__(self, area, lines):
        self.area, self.lines = area, lines

    def field(self, xy):
        xy = np.asarray(xy)
        return heights_at(xy.reshape(-1, 2), self.lines).reshape(xy.shape[:-1]) + PLATFORM

    def sink(self, ground, streets):
        """Keep the ground below the platform, but not a street beside or above it. streets is an STRtree."""
        x0, y0, x1, y1 = np.r_[np.floor(self.area.bounds[:2]) - 1, np.ceil(self.area.bounds[2:]) + 1].astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, ground.shape[1]), min(y1, ground.shape[0])
        x, y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        on = s.contains_xy(self.area.buffer(.7), x, y)
        on.flat[streets.query(s.points(x, y).ravel(), predicate="dwithin", distance=1.2)[0]] = False
        if on.any():
            part = ground[y0:y1, x0:x1]
            part[on] = np.minimum(part[on], self.field(np.column_stack((x[on], y[on]))) - PLATFORM)

    def sides(self):
        """The upright faces round it."""
        faces = [np.empty((0, 6, 3))]
        for line in s.get_parts(self.area.boundary):
            xy = s.get_coordinates(s.segmentize(s.force_2d(line), 4))
            if s.is_ccw(s.linearrings(xy)):
                xy = xy[::-1]
            z = self.field(xy)
            faces.append(quads(xy[:-1], xy[1:], (z[:-1] - FOOT, z[1:] - FOOT), (z[:-1], z[1:])))
        return np.concatenate(faces)


def lay_beds(grades, streets, origin, *grids):
    """Bring the ground under the tracks to their solved heights. The bare survey keeps the remains of bridges over
    them, and the street at the end of a bridge can rise right beside them. grades has the points and heights of each
    track. The streets, which are shapes in the coordinates of the tiles, keep their own height unless a track crosses
    them on the level."""
    lines = [((xy - origin) * [1, -1], z) for xy, z in grades if len(xy) > 1]
    if not lines:
        return
    rows, cols = grids[0].shape
    size = 200
    tree = s.STRtree([s.LineString(xy) for xy, _ in lines])
    built = s.transform(s.union_all([area for area, *_ in halls()]), lambda xy: (xy - origin) * [1, -1])
    streets = s.STRtree(streets)
    for y in range(0, rows, size):
        for x in range(0, cols, size):
            near = np.sort(tree.query(s.box(x, y, x + size, y + size), predicate="dwithin", distance=BANK))
            if not len(near):
                continue
            part = np.s_[y:min(y + size, rows), x:min(x + size, cols)]
            points = np.stack(np.meshgrid(np.arange(x, part[1].stop) + .5, np.arange(y, part[0].stop) + .5), axis=-1)
            away = s.distance(s.points(points), s.union_all(tree.geometries[near]))
            on = (away < BANK) & ~s.contains(built, s.points(points))
            level = heights_at(points[on], [lines[i] for i in near])
            share = np.clip((BANK - away[on]) / (BANK - BED), 0, 1)
            street = np.zeros(on.sum(), dtype=bool)
            # The edge of a street takes its height from the points on both sides.
            street[streets.query(s.points(points[on]), predicate="dwithin", distance=1.2)[0]] = True
            for grid in grids:
                step = level - grid[part][on]
                grid[part][on] += np.where(street & (abs(step) > LEVEL), 0, share * step)


def platforms(rails, decks, streets, origin, ground):
    """The platforms in the open, in the coordinates of the tiles, like the shapes of the streets. rails has the tags
    and lines of split."""
    lines = []
    rails = [row for row in rails if "hidden" not in row[0]]
    for tags, line in rails:
        xy = (s.get_coordinates(s.segmentize(line, 4)) - origin) * [1, -1]
        lines.append((xy, decks[tags["deck"]].field(xy) if "deck" in tags else ground(xy)))
    if not lines:
        return []
    shapes = [s.LineString(xy) for xy, _ in lines]
    tree, streets = s.STRtree(shapes), s.STRtree(streets)
    layers = np.array([decks[tags["deck"]].layer if "deck" in tags else layer(tags) for tags, _ in rails])
    found = []
    built = s.union_all([area for area, *_ in halls()])
    for tags, shape in [*features("platforms"), *features("platform_lines")]:
        if tags.get("tunnel", "no") != "no" or tags.get("location") == "underground":
            continue
        width = tags.get("width", "").removesuffix("m").strip()
        half = float(width) / 2 if width.replace(".", "", 1).isdigit() else NARROW
        shape = (shape if shape.area else shape.buffer(half, cap_style="flat")).buffer(0).difference(built)
        shape = polygonal(s.transform(shape, lambda xy: (xy - origin) * [1, -1]).buffer(0))
        near = np.sort(tree.query(shape, predicate="dwithin", distance=BESIDE))
        if not len(near):
            continue
        # A platform with a floor below the ground and no layer is not one of the tracks above it, unless it lies right
        # beside them. Many say one layer more or less than their tracks. Without any, those of the nearest track count.
        below = min(0, int(floor(tags)))
        away = s.distance(np.array(shapes)[near], shape)
        at = layer(tags) if "layer" in tags else below or layers[near[away.argmin()]]
        apart = abs(layers[near] - at)
        if apart.min() > (1 if "layer" in tags or away.min() < EDGE + .5 else 0):
            continue
        near = near[apart == apart.min()]
        # OSM often has the track a little too near to its platform or too far from it. So fill the gap between them, and
        # move the platform back by what the track takes from it, or only a strip would be left.
        aside = EDGE - min(shapes[i].distance(shape) for i in near)
        if aside > 0:
            shape = shape.buffer(aside, join_style="mitre", mitre_limit=2)
        beside = s.union_all([shapes[i].buffer(EDGE + GAP, cap_style="flat") for i in near])
        shape = shape.union(shape.buffer(GAP, join_style="mitre", mitre_limit=2).intersection(beside))
        taken = [shapes[i].buffer(EDGE, cap_style="flat") for i in near]
        if not any("deck" in rails[i][0] for i in near):
            taken += [streets.geometries[k] for k in streets.query(shape, predicate="intersects")]
        shape = polygonal(shape.difference(s.union_all(taken)))
        for part in s.get_parts(shape.buffer(-.4, join_style="mitre").buffer(.4, join_style="mitre", mitre_limit=2)):
            if part.area > 10:
                found.append(Slab(part, [lines[i] for i in near]))
    return found


def layer(tags):
    value = tags.get("layer", "0")
    return int(value) if value.lstrip("-").isdigit() else 0


def sides(line, others, tree):
    """Whether another track runs beside a line on its left and on its right."""
    at = np.arange(.5, max(1, line.length // 25)) / max(1, line.length // 25)
    votes = Counter()
    for t in at:
        here, ahead = (np.array(line.interpolate(d).coords[0]) for d in (t * line.length, t * line.length + .5))
        way = (ahead - here) / max(np.linalg.norm(ahead - here), 1e-9)
        left = np.array([-way[1], way[0]])
        found = set()
        for side in (1, -1):
            probe = s.LineString([here + side * PAIR[0] * left, here + side * PAIR[1] * left])
            found |= {side for i in tree.query(probe, predicate="intersects") if others[i] is not line}
        votes[frozenset(found)] += 1
    return votes.most_common(1)[0][0]


def network(extract, stations):
    """The tracks in the open, cut at every switch, as (line, name, operator, kind, use, direction, level, speed)."""
    ways = []
    platforms = [row for kind, where in (("lines", "railway = 'platform'"), ("multipolygons", "other_tags LIKE '%\"railway\":\"platform\"%'"))
                 for row in read(extract, kind, where)]
    for tags, line in open_rails(read(extract, "lines", f"railway IN {tuple(KINDS)}"), stations, platforms):
        if tags.get("tunnel", "no") == "no":
            way = tags.get("railway:preferred_direction") or ("forward" if tags.get("oneway") == "yes" else "")
            speed = tags.get("maxspeed", "").removesuffix("mph").strip()
            use = 1 if tags.get("service") in SIDINGS else 2 if tags.get("service") == "crossover" else 0
            ways.append((s.LineString(s.get_coordinates(line).round(2)), (
                tags.get("line") or tags.get("name") or "", tags.get("operator") or "", KINDS[tags["railway"]], use,
                {"forward": 1, "backward": -1, "both": 2}.get(way, 0),
                max(layer(tags), int(tags.get("bridge", "no") != "no")), int(speed) if speed.isdigit() else 0)))
    # Three ends, or an end in the middle of another track, are a switch.
    degree = Counter()
    for line, _ in ways:
        for i, point in enumerate(line.coords):
            degree[point] += 1 if i in (0, len(line.coords) - 1) else 2
    alike = defaultdict(list)
    for line, about in ways:
        points = list(line.coords)
        cuts = [0, *(i for i in range(1, len(points) - 1) if degree[points[i]] > 2), len(points) - 1]
        alike[about].extend(s.LineString(points[a:b + 1]) for a, b in zip(cuts, cuts[1:]))
    tracks = []
    for about, lines in sorted(alike.items()):
        for line in s.get_parts(s.line_merge(s.MultiLineString(lines), directed=True)):
            points = list(line.coords)
            cuts = [0, *(i for i in range(1, len(points) - 1) if degree[points[i]] > 2), len(points) - 1]
            tracks.extend((s.LineString(points[a:b + 1]), about) for a, b in zip(cuts, cuts[1:]))
    running = [line for line, about in tracks if about[3] == 0]
    tree = s.STRtree(running)
    for line, (name, operator, kind, use, way, level, speed) in tracks:
        if way == 0 and use == 0:
            # Trains keep left, so the other track of the line is on their right.
            beside = sides(line, running, tree)
            way = 1 if beside == {-1} else -1 if beside == {1} else 0
        yield line, name, operator, kind, use, way if way in (1, -1) else 0, level, speed


def beds(triangles, points):
    """The heights of all beds at each point, as the number of the point and the height."""
    i, k = s.STRtree(s.polygons(triangles[..., :2])).query(s.points(points), predicate="dwithin", distance=.005)
    a, b, c = (triangles[k, n] for n in range(3))
    normal = np.cross(b - a, c - a)
    flat = abs(normal[:, 2]) > 1e-9
    i, a, normal = i[flat], a[flat], normal[flat]
    return i, a[:, 2] - ((points[i] - a[:, :2]) * normal[:, :2]).sum(axis=1) / normal[:, 2]


def steady(at, z):
    """The most points along a track that no slope between them forbids. The others read the street above a covered
    track, or the bank at its end, and there the track runs straight on."""
    if not (abs(np.diff(z)) > STEEP * np.diff(at) + STEP).any():
        return at, z
    count, before = np.ones(len(z), dtype=int), np.full(len(z), -1)
    for i in range(1, len(z)):
        fits = np.flatnonzero(abs(z[:i] - z[i]) <= STEEP * (at[i] - at[:i]) + STEP)
        if len(fits):
            before[i] = fits[count[fits].argmax()]
            count[i] = count[before[i]] + 1
    kept = [int(count.argmax())]
    while before[kept[-1]] >= 0:
        kept.append(before[kept[-1]])
    return at[kept[::-1]], z[kept[::-1]]


class Ground:
    """The finished tiles round one cell, read when they are needed."""
    def __init__(self, folders, tiles, kinds):
        self.folders, self.tiles, self.kinds, self.known = folders, tiles, kinds, {}

    def around(self, xy):
        """The triangles by kind, for the ground and the decks, and the corner of each tile at some points."""
        local = (xy - ORIGIN) * [1, -1]
        for key in {(int(x) + i, int(y) + j) for x, y in local // TILE for i in (0, -1) for j in (0, -1)} & self.tiles:
            if key not in self.known:
                self.known[key] = check.read((self.folders[key[0] // 4, key[1] // 4], *key), self.kinds)
            yield self.known[key], np.multiply(key, TILE)

    def paved(self, point):
        """The surfaces of streets and paths around a crossing."""
        found = []
        for (soil, _), corner in self.around(s.get_coordinates(point.buffer(ACROSS).envelope)):
            for kind, group in soil.items():
                if kind not in ("ballast", "ground", "platform", "structure", "kerb"):
                    found.extend(s.polygons(ORIGIN + (group[..., :2] + corner) * [1, -1]))
        near = [shape for shape in found if shape.distance(point) < ACROSS]
        # The ends of a crossing lie just inside the road, where it has a height.
        return s.union_all(near).buffer(.02).buffer(-.05).intersection(point.buffer(ACROSS))

    def height(self, xy, level, road=False, known=None):
        """The height of the ballast at each point, or that of the road. Viaducts can cross each other, so follow the
        one that runs on evenly. level is one value, or one for each point, and known has the heights that a station model
        gives, or NaN."""
        local, found, level = (xy - ORIGIN) * [1, -1], [{} for _ in xy], np.broadcast_to(level, len(xy))
        for halves, corner in self.around(xy):
            points = local - corner
            # A point on the edge of two tiles lies in both.
            near = np.flatnonzero(((points > -.01) & (points < TILE + .01)).all(axis=1))
            for raised, half in enumerate(halves if len(near) else ()):
                for kind, group in half.items():
                    if kind == "ballast" and not road or not raised and kind not in ("ballast", "kerb"):
                        # Without a bed, any ground will do. A bridge has its bed above the ground. Not every viaduct is
                        # mapped as one.
                        for i, z in zip(*beds(group, points[near])):
                            bridge = level[near[i]] > 0
                            cost = 5 if kind != "ballast" else 0 if raised == bridge else .5 if bridge else .02
                            found[near[i]].setdefault(round(float(z), 2), cost)
        if known is not None:
            found = [heights if np.isnan(z) else {round(float(z), 2): 0} for heights, z in zip(found, known)]
        # What lies over the bed hides it, such as a street over a covered track. There the line runs straight on.
        if any(cost < 5 for heights in found for cost in heights.values()):
            found = [{z: cost for z, cost in heights.items() if cost < 5} for heights in found]
        at = [i for i, heights in enumerate(found) if heights]
        if not at:
            return np.full(len(xy), np.nan)
        along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
        best = {z: (cost, None) for z, cost in found[at[0]].items()}
        steps = [best]
        for last, i in zip(at, at[1:]):
            # A slope that a train can climb costs little.
            free = .75 * STEEP * (along[i] - along[last])
            best = {z: min((total + cost + max(abs(z - before) - free, .05 * abs(z - before)), before)
                           for before, (total, _) in best.items()) for z, cost in found[i].items()}
            steps.append(best)
        z = [min(best, key=lambda height: best[height][0])]
        for step in steps[:0:-1]:
            z.append(step[z[-1]][1])
        at, z = steady(along[at], np.array(z[::-1]))
        return np.interp(along, at, z)


def neighbours(tracks):
    """For each track, the points of those that it runs on to before it and after it, each with their level."""
    ends = defaultdict(list)
    for i, (line, *_) in enumerate(tracks):
        for last in (False, True):
            # The points from this end into the track.
            xy = s.get_coordinates(s.segmentize(line, SPACING))[::-1 if last else 1]
            ends[line.coords[-1 if last else 0]].append((i, last, xy))
    onward, points = {}, {}
    for arms in ends.values():
        for i, last, xy in arms:
            points[i, last] = xy
            way = (xy[1] - xy[0]) / np.linalg.norm(xy[1] - xy[0])
            other = min(((way @ (to[1] - to[0]) / np.linalg.norm(to[1] - to[0]), k, end) for k, end, to in arms if k != i),
                        default=(0, 0, False))
            if other[0] < -.8:
                onward[i, last] = other[1:]
    found = []
    for i in range(len(tracks)):
        rows = []
        for last in (False, True):
            xy, levels, size, at, seen = [], [], 0, (i, last), {i}
            while size < AHEAD and (at := onward.get(at)) and at[0] not in seen:
                to = points[at]
                near = size + np.r_[0, np.cumsum(np.linalg.norm(np.diff(to, axis=0), axis=1))]
                xy.append(to[near <= AHEAD][1:])
                levels += [tracks[at[0]][6]] * len(xy[-1])
                size = near[-1]
                seen.add(at[0])
                at = at[0], not at[1]
            rows.append((np.concatenate(xy) if xy else np.empty((0, 2)), np.array(levels)))
        found.append(rows)
    return found


def through(line, point):
    """A line with one more of its points as a corner."""
    at, along = line.project(point), s.line_locate_point(line, s.points(line.coords))
    if point.distance(line) > .5 or abs(along - at).min() < .05:
        return line
    return s.LineString(np.insert(s.get_coordinates(line), np.searchsorted(along, at), point.coords[0], axis=0))


def between(xy, ends):
    """The height of the tracks of a station at some points, from the ends of its tracks."""
    weight = 1 / (cdist(xy, ends[:, :2])**2 + 1e-6)
    return weight @ ends[:, 2] / weight.sum(axis=1)


def inside(line, stations):
    """The parts of a track that a station model brings, like those of crossed."""
    found = []
    for area, ends, rails in stations:
        if rails and line.intersects(area):
            def height(xy, ends=ends):
                return between(xy, ends)
            for part in s.get_parts(line.intersection(area)):
                if part.length > .1:
                    at = sorted(line.project(s.Point(xy)) for xy in (part.coords[0], part.coords[-1]))
                    # Some tracks end at a wall of the model, and do not meet one inside.
                    away = cdist([line.interpolate(d).coords[0] for d in at], ends[:, :2]).min(axis=1)
                    found.append((*at, height, 0, away < ASIDE))
    return found


def modelled(xy, stations):
    """The heights of the points that lie in a station model with tracks, and NaN for the others."""
    found = np.full(len(xy), np.nan)
    for area, ends, rails in stations:
        here = s.contains_xy(area, *xy.T) if rails else np.zeros(len(xy), dtype=bool)
        if here.any():
            found[here] = between(xy[here], ends)
    return found


def crossed(line, points, ground):
    """The parts of a track that lie in a road, as distances along it, with what gives their height, how the page draws
    them, and whether the track runs on at the same height at both ends."""
    def height(xy):
        return ground.height(xy, 0, True) - RAIL
    found = []
    for point in points:
        middle = line.project(point)
        for part in s.get_parts(line.intersection(ground.paved(point))):
            if part.length > .5 and part.distance(line.interpolate(middle)) < 1:
                ends = sorted(line.project(s.Point(xy)) for xy in (part.coords[0], part.coords[-1]))
                # A path that is mapped with a crossing can run below a viaduct all the same.
                xy = np.array([line.interpolate(at).coords[0] for at in ends])
                level = abs(ground.height(xy, 0) - height(xy) - RAIL).max() < LEVEL
                if level and not any(ends[0] < last and first < ends[1] for first, last, *_ in found):
                    found.append((*ends, height, 2, (True, True)))
    return found


def cell_tracks(job, folders, tiles, kinds, marks, stations):
    """Write the file of one cell. marks has the points where a road crosses a track, and stations those of halls.
    Return the size of the file and the length of its tracks."""
    cell, path, tracks = job
    corner = ORIGIN + np.multiply(cell, CELL) * [1, -1]
    box, ground = s.box(corner[0], corner[1] - CELL, corner[0] + CELL, corner[1]), Ground(folders, tiles, kinds)
    texts, rows, length = {}, [], 0
    for (line, name, operator, kind, use, way, level, speed), (before, after) in tracks:
        points = marks.geometries[marks.query(line, predicate="dwithin", distance=.1)] if level == 0 else ()
        near = [point for point in points if box.distance(point) < 2 * ACROSS]
        others = sorted([*inside(line, stations), *crossed(line, near, ground)], key=lambda row: row[0])
        cuts = [0, *(at for first, last, *_ in others for at in (first, last)), line.length]
        for i, (first, last) in enumerate(zip(cuts, cuts[1:])):
            for part in s.get_parts(s.intersection(substring(line, first, last), box)):
                if part.geom_type != "LineString" or part.length < .02:
                    continue
                part = s.segmentize(s.simplify(part, STRAY), SPACING)
                if i % 2:
                    _, _, height, drawn, _ = others[i // 2]
                    xy = s.get_coordinates(part)
                    z = height(xy)
                else:
                    ends, drawn = [(at, others[k][2](np.array(line.interpolate(at).coords))[0])
                                   for at, k, end in ((first, i // 2 - 1, 1), (last, i // 2, 0))
                                   if 0 <= k < len(others) and others[k][4][end]], 1
                    for at, _ in ends:
                        slope = line.interpolate(at + (SLOPE if at == first else -SLOPE))
                        if first < line.project(slope) < last:
                            part = through(part, slope)
                    xy = s.get_coordinates(part)
                    along = s.line_locate_point(line, s.points(xy))
                    # The parts of the track beyond this one, and then the tracks that it leads to.
                    count = max(math.ceil(line.length / SPACING), LEAST - len(before[0]) - len(after[0]))
                    at = np.unique(np.r_[along, np.linspace(0, line.length, count + 1)])
                    sides = [before[0][::-1], s.get_coordinates(s.line_interpolate_point(line, at)), after[0]]
                    levels = np.concatenate([before[1][::-1], np.full(len(at), level), after[1]])
                    every = np.concatenate(sides)
                    z = ground.height(every, levels, known=modelled(every, stations))[len(sides[0]) + np.searchsorted(at, along)]
                    for at, height in ends:
                        z += np.clip(1 - abs(along - at) / SLOPE, 0, 1) * (height - z)
                if np.isnan(z).any():
                    continue
                points = np.rint(np.column_stack(((xy - corner) * [1, -1], z)) * 100).astype(int)
                names = [texts.setdefault(text, len(texts)) if text else -1 for text in (name, operator)]
                rows.append([*names, kind, use, way, level, speed, drawn,
                             np.diff(points, axis=0, prepend=0).ravel().tolist()])
                length += part.length
    save(path, "tracks", json.dumps([list(texts), rows], separators=(",", ":"), ensure_ascii=False).encode())
    return path.stat().st_size, length


def agree(folders, written):
    """Bring the ends of tracks that meet to one height. Each was read along its own way. The longest one decides, or one in
    a station, on a crossing or in a cell that stays as it was."""
    cells, ends = {}, defaultdict(list)
    for cell, folder in folders.items():
        path = folder / f"tracks_{cell[0]}_{cell[1]}.js"
        if path.exists():
            names, rows = json.loads(load(path))
            cells[cell] = path, names, rows, [np.cumsum(np.reshape(row[8], (-1, 3)), axis=0) for row in rows]
            for i, (row, points) in enumerate(zip(rows, cells[cell][3])):
                size = np.linalg.norm(np.diff(points[:, :2], axis=0), axis=1).sum()
                for end in (0, -1):
                    place = tuple((points[end, :2] + np.multiply(cell, CELL * 100)).tolist())
                    ends[place].append(((row[7] != 1 or cell not in written, size), points[end, 2], cell, i, end))
    shifts = defaultdict(lambda: [0, 0])
    for arms in ends.values():
        level = max(arms)[1]
        for (fixed, _), z, cell, i, end in arms:
            if not fixed and 2 < abs(level - z) < 100 * APART:
                shifts[cell, i][end] = level - z
    for (cell, i), (first, last) in shifts.items():
        points = cells[cell][3][i]
        along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(points[:, :2], axis=0), axis=1))]
        reach = min(along[-1], 100 * FADE)
        points[:, 2] += np.rint(first * np.clip(1 - along / reach, 0, 1) + last * np.clip(1 - (along[-1] - along) / reach, 0, 1)).astype(int)
        cells[cell][2][i][8] = np.diff(points, axis=0, prepend=0).ravel().tolist()
    for cell in {cell for cell, _ in shifts}:
        path, names, rows, _ = cells[cell]
        save(path, "tracks", json.dumps([names, rows], separators=(",", ":"), ensure_ascii=False).encode())
    print(f"{len(shifts)} tracks moved to meet the next one, by up to {max((abs(v) for row in shifts.values() for v in row), default=0) / 100:.1f} m")


def main(extract, every, pieces):
    everything = index(True)
    folders = {(col, row): OUT / everything["pieces"][piece] for col, row, piece, *_ in everything["cells"]}
    text = (OUT / "models.js").read_text()
    stations = halls({row[0] for row in json.loads(text[text.index("(") + 1:text.rindex(")")])})
    tracks = list(network(extract, stations))
    tree, joined = s.STRtree([line for line, *_ in tracks]), neighbours(tracks)
    jobs = []
    for col, row, piece, *_ in everything["cells"] if pieces else index(every)["cells"]:
        if pieces and everything["pieces"][piece] not in pieces:
            continue
        corner = ORIGIN + np.multiply((col, row), CELL) * [1, -1]
        box = s.box(corner[0], corner[1] - CELL, corner[0] + CELL, corner[1])
        jobs.append(((col, row), folders[col, row] / f"tracks_{col}_{row}.js",
                     [(tracks[i], joined[i]) for i in np.sort(tree.query(box, predicate="intersects"))]))
    write = partial(cell_tracks, folders=folders, tiles={(col, row) for _, col, row in listed(everything)},
                    kinds=everything["kinds"], stations=stations,
                    marks=s.STRtree([point for _, point in read(extract, "points", CROSSINGS)]))
    with ProcessPoolExecutor() as pool:
        sizes, lengths = zip(*pool.map(write, jobs))
    agree(folders, {cell for cell, *_ in jobs})
    print(f"{len(sizes)} files with tracks, {sum(lengths) / 1000:.0f} km, {sum(sizes) / 1e6:.2f} MB, "
          f"the largest {max(sizes) / 1e3:.0f} kB")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("extract", nargs="?", default="data/build/centre.osm.pbf")
    parser.add_argument("--all", action="store_true", help="write the cells of every piece")
    parser.add_argument("--pieces", nargs="+", help="write the cells of these pieces")
    options = parser.parse_args()
    main(options.extract, options.all, options.pieces)
