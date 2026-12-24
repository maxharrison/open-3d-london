"""Terraces where a foot bridge ends above the street, and the stairs that climb to a terrace or a road deck.

The bare ground of the survey leaves a terrace out where there are rooms or a road below it. The first return shows it
as a level surface. Everything here is in the coordinates of the tiles unless it says otherwise."""

import json
from collections import defaultdict

import numpy as np
import rasterio
import shapely as s
from rasterio.features import rasterize, shapes
from rasterio.windows import from_bounds
from scipy.ndimage import distance_transform_edt, gaussian_filter, label, map_coordinates

import levels
from banks import Grid, box_faces, polygons
from decks import PARAPET, THICK, polygonal
from lidar import DSM, DTM
from models import ENTRIES
from profiles import ROADS, on_ground, way_width
from scenery import features
from spans import Span, outlines, placed

# How far round the end of a bridge to look for its terrace, in metres.
AROUND = 150
# A terrace covers at least this many square metres.
LEAST = 60
# Metres that a level surface can rise or fall from the floor of the bridge.
LEVEL = .6


def floors(entry, origin):
    """The level faces of a bridge model, with the height of each."""
    solid = placed(entry, "file", origin)
    solid = solid[np.ptp(solid[..., 2], axis=1) < .3]
    shapes = s.convex_hull(s.multipoints(solid[..., :2]))
    big = s.area(shapes) > .01
    return shapes[big], solid[big][..., 2].mean(axis=1)


def without_modelled(flights, heights, layers, origin):
    """Leave out the stairs that a shown bridge model brings, which has treads along them at the same height."""
    parts = [floors(entry, origin) for entry in json.loads(ENTRIES.read_text())
             if entry["role"] == "bridge" and entry["shown"]]
    if not parts:
        return flights
    level, at = np.concatenate([p for p, _ in parts]), np.concatenate([z for _, z in parts])
    tree, kept = s.STRtree(level), []
    for line, width, count in flights:
        area = line.buffer(width / 2, cap_style="flat")
        here = s.transform(area, lambda xy: (xy - origin) * [1, -1])
        near = tree.query(here, predicate="intersects")
        low, high = sorted(heights.get(line.wkb, (0, 0)))
        near = near[(at[near] > low - 1) & (at[near] < high + 1)]
        if s.union_all(level[near]).intersection(here).area < .5 * here.area:
            kept.append((line, width, count))
        else:
            layers["steps"][:] = [p for p in layers["steps"] if not area.buffer(.1).covers(p)]
    return kept


def joined(shapes):
    return s.union_all(shapes, grid_size=.01).buffer(.2, join_style="mitre").buffer(-.2, join_style="mitre")


class Terrace:
    """A solid platform with its own height. It has no parapet where a bridge or stairs join it."""
    def __init__(self, area, field, joints):
        self.area, self.field, self.joints = area, field, joints
        self.openings = []
        self.faces, self.tops = np.empty((0, 6, 3)), np.empty((0, 3, 3))

    def build(self, ground):
        """Draw the walls, once the ground beside them is settled. ground samples it."""
        edge = self.area.boundary
        flush = s.union_all([self.joints, *self.openings])
        ring = self.area.buffer(THICK, join_style="mitre", mitre_limit=2).difference(self.area)
        xy = s.get_coordinates(s.segmentize(edge, .5))
        # The ground just outside. Below the terrace itself it can be low.
        turn = np.linspace(0, 2 * np.pi, 8, endpoint=False)
        beside = xy[:, None] + np.stack([np.cos(turn), np.sin(turn)], axis=1)
        inside = s.contains_xy(self.area, *np.moveaxis(beside, -1, 0))
        away = np.nanmedian(np.where(inside, np.nan, ground(beside)), axis=1)
        same = s.multipoints(xy[self.field(xy) - away < .5]).buffer(.6)

        def low(xy):
            return np.minimum(ground(xy), self.field(xy)) - .5
        for shape, high in ((ring.difference(flush).difference(same), PARAPET),
                            (ring.intersection(flush).difference(same), -.02)):
            for part in polygons(shape, .01):
                faces, tops = box_faces(part, low, lambda xy, high=high: self.field(xy) + high)
                self.faces, self.tops = np.concatenate([self.faces, faces]), np.concatenate([self.tops, tops])


def find_terraces(decks, origin, smoothed):
    """The terraces that the foot bridges with a shown model lead to. Level ground beside them is raised to meet
    them in smoothed."""
    origin = np.array(origin)
    mapped = outlines(origin)
    entries = [entry for entry in json.loads(ENTRIES.read_text()) if entry["role"] == "bridge" and entry["shown"]
               and not any(key in mapped and Span(decks, mapped[key]).decks for key in entry["bridge"])]
    if not entries:
        return []
    buildings = [s.transform(shape, lambda xy: (xy - origin) * [1, -1]) for tags, shape in features("buildings")
                 if tags.get("building") not in (None, "no") and tags.get("location") != "underground"]
    lifted = [s.transform(shape.buffer(0), lambda xy: (xy - origin) * [1, -1]) for tags, shape in features("areas")
              if shape.area and tags.get("highway") and levels.level(tags) > 0]
    parts = [floors(entry, origin) for entry in entries]
    level, at = np.concatenate([p for p, _ in parts]), np.concatenate([z for _, z in parts])
    whole = joined(level)
    tree, houses, found = s.STRtree(level), s.STRtree(buildings), []
    paths = s.STRtree([s.transform(line, lambda xy: (xy - origin) * [1, -1]) for tags, line in features("ways")
                       if tags["highway"] != "steps"])
    # The survey shows bridges as level too, and a street that runs below something is not under a solid terrace.
    streets = [s.transform(line, lambda xy: (xy - origin) * [1, -1]).buffer(way_width(tags) / 2 + 1)
               for tags, line in features("ways") if tags["highway"] in ROADS and on_ground(tags)]
    spans = s.STRtree([*mapped.values(), *streets])
    # A bridge ends where a path goes on from its floor.
    ends = [s.Point(p) for i in np.unique(paths.query(whole, predicate="intersects"))
            for p in s.get_coordinates(paths.geometries[i].intersection(whole.boundary))]
    for end in ends:
        if any(terrace.area.dwithin(end, 3) for terrace in found):
            continue
        x, y = np.floor([end.x, end.y])
        box = x - AROUND, y - AROUND, x + AROUND, y + AROUND
        bounds = origin[0] + box[0], origin[1] - box[3], origin[0] + box[2], origin[1] - box[1]
        surface, bare = (read(path, bounds) for path in (DSM, DTM))
        cols, rows = np.meshgrid(np.arange(box[0], box[2]) + .5, np.arange(box[1], box[3]) + .5)
        xy = np.stack((cols, rows), axis=-1)
        near = np.hypot(*(xy - [end.x, end.y]).T).T
        beside = tree.query(end, predicate="dwithin", distance=1)
        if not len(beside):
            continue
        height = at[beside].max()
        # The bridge can have other floors above and below this one.
        floor = joined(level[abs(at - height) < 1])

        def cells(shape):
            local = s.transform(shape, lambda p: p - box[:2])
            return rasterize([local], surface.shape).astype(bool) if not local.is_empty else np.zeros_like(near, bool)
        inside = s.box(*box)
        house = cells(s.union_all(houses.geometries[houses.query(inside)]))
        other = cells(s.union_all(spans.geometries[spans.query(inside)]))
        slope = np.hypot(*np.gradient(surface))
        level_here = abs(surface - height) < LEVEL
        open_here = level_here & (slope < .25) & (surface - bare > .3) & ~house & ~cells(floor.buffer(.5)) & ~other
        lab, _ = label(open_here)
        seeds = np.unique(lab[(near < 4) & open_here])
        area = outline(np.isin(lab, seeds) & open_here, box)
        # OSM can map the whole terrace, also where a roof hides it.
        for shape in lifted:
            if shape.intersection(area).area > 20:
                on = cells(shape) & ~house & ~other
                if on.any() and (level_here & on).sum() > .5 * on.sum():
                    area = area.union(shape.intersection(inside).difference(s.union_all(spans.geometries[
                        spans.query(shape, predicate="intersects")])))
        # Trees, benches and the shadow of a wall leave gaps, also up to the buildings and the level ground beside it.
        walls = s.union_all(houses.geometries[houses.query(area, predicate="dwithin", distance=4)])
        ground = outline((bare > height - .4) & (bare < height + 1.5) & cells(area.buffer(12)), box)
        firm = s.union_all([area, walls, ground])
        closed = cells(firm.buffer(3).buffer(-3).intersection(area.buffer(6)))
        area = area.union(outline(closed & (surface > height - LEVEL) & ~house & ~other & ~cells(ground), box))
        area = area.buffer(-.7, join_style="mitre").buffer(.7, join_style="mitre").simplify(.75).buffer(0)
        # It runs on a little way into the buildings beside it, and up to the bridge.
        area = area.union(area.buffer(2).intersection(walls))
        gap = area.union(floor.intersection(area.buffer(5))).buffer(1.5, join_style="mitre")
        gap = gap.buffer(-1.5, join_style="mitre").intersection(floor.buffer(3))
        area = polygonal(area.union(gap).difference(floor)).simplify(.1).buffer(0)
        area = s.union_all([s.Polygon(part.exterior, [ring for ring in part.interiors if s.Polygon(ring).area > 20])
                            for part in s.get_parts(area) if part.area > LEAST and part.dwithin(end, 3)])
        if area.is_empty:
            continue
        good = cells(area) & level_here
        weight = gaussian_filter(good.astype(float), 1.5)
        grid = np.divide(gaussian_filter(np.where(good, surface, 0), 1.5), weight, where=weight > .05,
                         out=np.zeros_like(weight))
        nearest = distance_transform_edt(weight <= .05, return_distances=False, return_indices=True)
        field = Grid(box[:2], grid[tuple(nearest)])
        meet(smoothed, field, area, bare, box)
        found.append(Terrace(area, field, floor.buffer(.5)))
    return found


def read(path, bounds):
    """Part of a survey, by its bounds in British National Grid."""
    with rasterio.open(path) as src:
        grid = src.read(1, window=from_bounds(*bounds, src.transform), boundless=True, fill_value=-9999).astype(float)
    return np.where(abs(grid) < 1000, grid, 1000)


def outline(mask, box):
    return s.union_all([s.transform(s.geometry.shape(shape), lambda xy: xy + box[:2])
                        for shape, _ in shapes(mask.astype("uint8"), mask=mask)])


def meet(smoothed, field, area, bare, box):
    """The terrain is smoothed across the edge of a terrace. Take the survey again where the ground is level with it."""
    rows, cols = (max(int(box[1]), 0), min(int(box[3]), smoothed.shape[0])), (max(int(box[0]), 0),
                                                                             min(int(box[2]), smoothed.shape[1]))
    window = np.s_[rows[0]:rows[1], cols[0]:cols[1]]
    here = np.s_[rows[0] - int(box[1]):rows[1] - int(box[1]), cols[0] - int(box[0]):cols[1] - int(box[0])]
    bare, level = bare[here], field.grid[here]
    on = rasterize([s.transform(area, lambda p: p - box[:2])], field.grid.shape).astype(bool)[here]
    ring = distance_transform_edt(~on) < 8
    same = ring & ~on & (bare > level - .4) & (bare < level + 1.5)
    # The edge runs between cells, so the last ones on both sides have to be level too.
    between = ~same & (distance_transform_edt(~on) < 2) & (distance_transform_edt(~same) < 2)
    weight = gaussian_filter((same | on).astype(float), 1)
    filled = gaussian_filter(np.where(on, level, np.where(same, bare, 0)), 1) / np.maximum(weight, 1e-6)
    smoothed[window] = np.where(same | between, filled, smoothed[window])


def climb(flights, heights, raised, smoothed, origin):
    """Let the stairs that end on a deck or a terrace climb to it. heights has the levels of both ends of each flight
    from levels.py, by its line. Return the line, the number of treads and the heights of each such flight, and cut
    an opening in the edge of what it joins."""
    def ground(point):
        return float(map_coordinates(smoothed, ([point[1] - .5], [point[0] - .5]), order=1, mode="nearest")[0])

    tree = s.STRtree([other.area for other in raised])
    lines, on, joined = {}, {}, defaultdict(set)
    for i, (line, *_) in enumerate(flights):
        if line.geom_type != "LineString" or line.wkb not in heights:
            continue
        lines[i] = s.transform(line, lambda xy: (xy - origin) * [1, -1])
        for end, point in enumerate(s.get_coordinates(lines[i])[[0, -1]]):
            joined[tuple(point.round(1))].add(i)
            z = heights[line.wkb][end]
            best = min(((abs(float(raised[k].field(point[None])[0]) - z), k)
                        for k in tree.query(s.Point(point), predicate="dwithin", distance=1.5)), default=(9, None))
            if best[0] < min(1.5, abs(ground(point) - z)):
                on[i, end] = best[1]
    # Flights that follow each other climb together.
    chains, seen = [], set()
    for i in lines:
        chain, todo = set(), [i]
        while todo:
            j = todo.pop()
            if j not in seen:
                seen.add(j)
                chain.add(j)
                todo.extend(k for point in s.get_coordinates(lines[j])[[0, -1]] for k in joined[tuple(point.round(1))])
        if any((j, end) in on for j in chain for end in (0, 1)):
            chains.append(chain)
    result, cuts, open_ends = {}, defaultdict(list), {}
    for i in [i for chain in chains for i in chain]:
        line, (_, width, count) = lines[i], flights[i]
        tops, open_ends[i] = {}, []
        for end in (0, 1):
            if (i, end) in on:
                deck = raised[on[i, end]]
                # The last tread reaches in under the edge. OSM can end the stairs a little before it.
                inner = deck.area.buffer(-.3)
                xy = s.get_coordinates(line)
                near = s.get_coordinates(s.shortest_line(s.Point(xy[-end]), inner))[1:]
                line = s.LineString(np.concatenate([near, xy] if end == 0 else [xy, near]))
                outside = line.difference(inner)
                if outside.is_empty:
                    break
                far = s.Point(s.get_coordinates(line)[end - 1])
                line = min(s.get_parts(outside), key=lambda part: part.distance(far))
                tops[end] = float(deck.field(s.get_coordinates(line)[[-end]])[0])
            else:
                point = s.get_coordinates(line)[-end]
                others = joined[tuple(point.round(1))] - {i}
                tops[end] = heights[flights[i][0].wkb][end] if others else ground(point)
                if others:
                    open_ends[i].append(others)
        # Stairs that run on below the deck, or too steeply, stay as they are.
        rise = abs(tops[1] - tops[0]) if len(tops) == 2 else 0
        if line.length < 1 or not .5 < rise < 1.2 * line.length:
            continue
        treads = max(round(count * line.length / lines[i].length), int(np.ceil(rise / .2)))
        result[i] = line, treads, (tops[0], tops[1])
        for end in (0, 1):
            if (i, end) in on:
                part = s.line_interpolate_point(line, [0, .8] if end == 0 else [-.8, line.length])
                cuts[i].append((on[i, end], s.LineString(part).buffer(width / 2, cap_style="flat")))
    # A flight that leads on to another one needs it to climb too.
    while lost := [i for i in result if any(not others & set(result) for others in open_ends[i])]:
        for i in lost:
            del result[i]
    for i in result:
        for k, cut in cuts[i]:
            raised[k].openings.append(cut)
    return result
