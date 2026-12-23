"""Build elevated road meshes from mapped bridge spans and land approaches."""

import sys
from collections import defaultdict

import numpy as np
import shapely as s
from scipy.ndimage import gaussian_filter1d, map_coordinates


def spans(ways):
    # A continuous bridge can change street name at the river bank.
    groups = []
    for (name, layer), parts in ways.items():
        endpoints = {(layer, line.coords[i]) for line, surfaces in parts for i in (0, -1)
                     if any(k in ("road", "paved_road") for k, _ in surfaces)}
        if not endpoints:
            continue
        for group in groups.copy():
            other, nodes, segments = group
            if endpoints & nodes:
                name += " / " + other
                endpoints |= nodes
                parts = parts + segments
                groups.remove(group)
        groups.append((name, endpoints, parts))
    return groups


def deck_surfaces(areas, start, end, approaches, divided):
    # Sample the full carriageway across all way splits, including divided roads.
    x = np.linspace(start, end, int(np.ceil(end - start)) + 1)
    low, high = s.total_bounds(list(areas.values()))[[1, 3]]
    cuts = s.linestrings(np.stack([np.column_stack((x, np.full_like(x, y)))
                                  for y in (low - 1, high + 1)], axis=1))

    def edges(area):
        # A cut can miss a gap between mapped pieces. Interpolate across it from the neighbouring cuts.
        limits = s.bounds(s.intersection(cuts, area))[:, [1, 3]].T
        found = ~np.isnan(limits[0])
        return np.array([np.interp(x, x[found], row[found]) for row in limits])

    def strip(low, high):
        return s.Polygon(np.vstack((np.column_stack((x, low)), np.column_stack((x, high))[::-1])))

    road = s.union_all([areas[k] for k in ("road", "paved_road") if k in areas])
    # Parallel carriageways can start a few metres apart. Use their shared
    # width right up to the joint instead of tapering to a single lane.
    limits = edges(road)
    if divided:
        limits[:, :4] = limits[:, 4:5]
        limits[:, -4:] = limits[:, -5:-4]
    left, right = gaussian_filter1d(limits, 7, axis=1)
    # Match the streets touching each end, easing into the deck over 18 m.
    for i in (0, -1):
        join = cuts[i].intersection(approaches)
        if not join.is_empty and (not divided or join.bounds[3] - join.bounds[1] > .65 * (right[i] - left[i])):
            weight = np.clip(1 - abs(x - x[i]) / 18, 0, 1)
            weight = weight**2 * (3 - 2 * weight)
            left += (join.bounds[1] - left[i]) * weight
            right += (join.bounds[3] - right[i]) * weight
    # Smoothing can cut across a bend or taper a skewed approach to a point.
    # Keep the original road on the deck once it leaves the terrain layer.
    carriageway = strip(left, right).union(road)
    areas["road"] = carriageway.difference(areas["paved_road"]) if "paved_road" in areas else carriageway
    # Span the mapped paths alongside the carriageway, without adding a default pavement.
    mapped = s.union_all([carriageway, *(areas[k] for k in ("pavement", "cycleway", "paved_cycleway")
                                        if k in areas)])
    outer = edges(mapped)
    return strip(np.minimum(left, outer[0]), np.maximum(right, outer[1])).union(mapped)


def solid(emit, kind, area, top, bottom=None):
    if area.is_empty:
        return
    tris = s.get_coordinates(s.constrained_delaunay_triangles(area)).reshape(-1, 4, 2)[:, :3]
    emit(kind, tris.reshape(-1, 2), top)
    if bottom is None:
        return
    emit("structure", tris[:, ::-1].reshape(-1, 2), bottom)
    for ring in s.get_rings(s.get_parts(area)):
        p = np.asarray(ring.coords)
        wall = np.stack((p[:-1], p[1:], p[1:], p[:-1], p[1:], p[:-1]), axis=1)
        emit("structure", wall.reshape(-1, 2), np.tile([top, top, bottom, top, bottom, bottom], len(p)-1))


def build_bridges(ways, islands, layers, heights, smoothed, origin, valid):
    meshes = defaultdict(list)
    for name, nodes, parts in spans(ways):
        roads = [line for line, surfaces in parts if any(k in ("road", "paved_road") for k, _ in surfaces)]
        divided = s.union_all(s.buffer(roads, .1)).geom_type != "Polygon"
        if divided and s.union_all(s.buffer(roads, 10)).geom_type != "Polygon":
            continue
        # Fit a longitudinal axis through the connected carriageways.
        points = (s.get_coordinates(roads) - origin) * [1, -1]
        centre = points.mean(axis=0)
        axis = np.linalg.eigh(np.cov(points.T))[1][:, -1]
        basis = np.array([axis, [-axis[1], axis[0]]])
        along, across = ((points - centre) @ basis.T).T
        start, end = along.min(), along.max()
        if end - start < 20 or (divided and np.ptp(across) > 25):
            continue

        def world(xy):
            return (xy @ basis + centre).round(8)

        def sample(xy):
            return map_coordinates(heights, (xy[:, 1] - .5, xy[:, 0] - .5), order=1, mode="constant", cval=np.nan)

        # Look beyond the abutments, where bare-earth LiDAR often drops early.
        anchors = points[[along.argmin(), along.argmax()]]
        directions = [-axis, axis]
        merged = s.line_merge(s.MultiLineString(roads))
        if merged.geom_type == "LineString":
            path = (s.get_coordinates(merged) - origin) * [1, -1]
            if (path[-1] - path[0]) @ axis < 0:
                path = path[::-1]
            directions = path[[0, -1]] - path[[1, -2]]
            directions /= np.linalg.norm(directions, axis=1, keepdims=True)
        levels, clipped = [], []
        for point, direction in zip(anchors, directions):
            probes = point + np.arange(8, 19)[:, None] * direction
            land = map_coordinates(valid, (probes[:, 1] - .5, probes[:, 0] - .5), order=0)
            clipped.append(not land.any())
            levels.append(np.median(sample(probes[land])) if land.any() else np.nan)
        if all(clipped):
            continue
        levels = np.array(levels)
        if any(clipped):
            levels[clipped] = levels[~np.array(clipped)]
        if not np.isfinite(levels).all() or abs(np.diff(levels)[0]) > .08 * (end - start):
            continue

        def grade(x):
            return np.interp(x, [start, end], levels)

        span = np.arange(start, end)
        # Follow the mapped bend when measuring clearance on a curved ramp.
        order = np.argsort(along)
        centreline = np.interp(span, along[order], across[order])
        if np.max(grade(span) - sample(world(np.column_stack((span, centreline))))) < 3.5:
            continue

        def local_coords(p):
            return (((p - origin) * [1, -1] - centre) @ basis.T).round(6)

        local = defaultdict(list)
        for line, surfaces in parts:
            for kind, polygon in surfaces:
                local[kind].append(s.transform(polygon, local_coords))
        elevated = {id(p) for _, surfaces in parts for _, p in surfaces}
        for kind in local:
            layers[kind] = [p for p in layers[kind] if id(p) not in elevated]
        areas = {k: s.union_all(v, grid_size=.01) for k, v in local.items()}
        ends = s.multipoints(s.get_coordinates(roads)[(along < start + 2) | (along > end - 2)])
        approaches = [p for k in ("road", "paved_road") for p in layers[k] if p.intersects(ends)]
        deck = deck_surfaces(areas, start, end, s.transform(s.union_all(approaches), local_coords), divided)
        print(f"{name} {round(end-start)} m, approaches {levels.round(2)} m", file=sys.stderr)

        # Blend the approach into the deck and keep ground below its underside.
        x0, y0, x1, y1 = s.bounds(s.transform(deck, world).buffer(12)).astype(int)
        y0, x0 = max(0, y0), max(0, x0)
        y1, x1 = min(heights.shape[0], y1), min(heights.shape[1], x1)
        rows, cols = np.mgrid[y0:y1, x0:x1]
        x, y = ((np.stack((cols, rows), axis=-1) + .5 - centre) @ basis.T).transpose(2, 0, 1)
        edge = np.minimum(x - start if not clipped[0] else np.inf, end - x if not clipped[1] else np.inf)
        inside = s.contains_xy(deck.buffer(1), x, y)
        # Pin the join after filtering so smoothing cannot pull it below the deck.
        _, low, _, high = deck.bounds
        ends = deck.intersection(s.box(start, low, start + 1, high).union(s.box(end - 1, low, end, high)))
        distance = s.distance(s.points(x, y), ends)
        blend = np.clip((11 - distance) / 7, 0, 1) * np.clip((5 - edge) / 4, 0, 1)
        level = grade(x) - np.clip(edge - .8, 0, 1)
        for grid in (heights, smoothed):
            ground = grid[y0:y1, x0:x1]
            ground[inside] = np.minimum(ground[inside], level[inside])
            ground += blend * (level - ground)

        def emit(kind, xy, rise):
            p = world(xy)
            vertices = np.column_stack((p[:, 0], grade(xy[:, 0]) + rise, p[:, 1]))
            meshes[kind].extend(vertices.round(3).ravel().tolist())

        solid(emit, "structure", deck, -.03, -.9)
        # An unnamed refuge can share a deck without sharing its street name.
        layer, _ = next(iter(nodes))
        refuges = s.union_all([s.transform(p, local_coords) for p in islands.get(layer, ())])
        remaining = deck.difference(refuges)
        solid(emit, "pavement", deck.intersection(refuges).buffer(0), .14, -.03)
        for kind in ("marking", "yellow_marking", "bus_lane", "cycleway", "paved_cycleway", "road", "paved_road"):
            if kind in areas:
                solid(emit, kind, remaining.intersection(areas[kind]), 0)
                remaining = remaining.difference(areas[kind])
        solid(emit, "pavement", remaining, .14, -.03)

    return meshes
