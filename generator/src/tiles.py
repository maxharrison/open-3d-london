"""Triangulate the terrain and street polygons together, in metres."""

import base64
import gzip
import json
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

import numpy as np
import rasterio
import shapely as s
from rasterio.features import rasterize, shapes
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates

from banks import Banks, tread_areas
from decks import ABUTMENT, DEPTH, lay_out, polygonal, structure
from spans import join_models
from terraces import climb, find_terraces, guards, sample, side_walls, without_modelled
from objects import write_objects
from scenery import features

SIZE = 192
SMOOTHING = 2
OUT = Path("out/tiles")
HEIGHTS = Path("data/build/smoothed.npy")
SHORE = Path("data/build/shore.npy")
WALKS = ("ground", "pavement", "asphalt_path", "steps", "plaza", "setts", "cobbles")


def triangulate(area, bounds, step):
    # Cut into horizontal strips. Insert grid vertices along the shared edges,
    # retaining exact street outlines, including holes and narrow markings.
    x, y, right, bottom = bounds
    rows = np.r_[y, np.arange(y + .5, bottom, step), bottom]
    strips = s.box(x, rows[:-1], right, rows[1:])
    parts = s.get_parts(s.get_parts(s.intersection(strips, area, grid_size=.01)))
    parts = parts[s.get_type_id(parts) == 3]
    parts = parts[~s.is_empty(parts)]
    rings, polygons = s.get_rings(parts, return_index=True)
    xy, ids = s.get_coordinates(rings, return_index=True)
    a, b = xy[:-1], xy[1:]
    horizontal = a[:, 1] == b[:, 1]
    # Both LODs use metre spacing on tile boundaries.
    edge = ((a[:, 0] == b[:, 0]) & np.isin(a[:, 0], [x, right])) | (horizontal & np.isin(a[:, 1], [y, bottom]))
    spacing = np.where(edge, 1, step)
    start = (np.where(horizontal, a[:, 0], a[:, 1]) - .5) / spacing
    end = (np.where(horizontal, b[:, 0], b[:, 1]) - .5) / spacing
    lo, hi = np.minimum(start, end), np.maximum(start, end)
    count = np.maximum(0, np.ceil(hi) - np.floor(lo) - 1).astype(int)
    count[(ids[1:] != ids[:-1]) | ~(horizontal | edge)] = 0
    if count.sum():
        i = np.repeat(np.arange(len(count)), count)
        j = np.arange(len(i)) - np.repeat(count.cumsum() - count, count)
        v = np.where(start[i] < end[i], np.floor(start[i]) + j + 1, np.ceil(start[i]) - j - 1)
        extra = a[i].copy()
        extra[np.arange(len(i)), (~horizontal[i]).astype(int)] = v * spacing[i] + .5
        rings = s.linearrings(np.insert(xy, i + 1, extra, axis=0), indices=np.insert(ids, i + 1, ids[i]))
        parts = s.polygons(rings, indices=polygons)
    # GEOS can set the floating-point invalid flag on collinear ring vertices.
    # Check the resulting coverage directly, including narrow paint strips.
    with np.errstate(invalid="ignore"):
        tris = s.get_parts(s.constrained_delaunay_triangles(parts))
    if not np.isclose(s.area(tris).sum(), s.area(parts).sum(), atol=.0001):
        raise ValueError(f"Incomplete triangulation in {bounds}")
    return s.get_coordinates(tris).reshape(-1, 4, 2)[:, :3]


def kerb_faces(xyz, bounds, height, treads, rim):
    # Only exposed edges need vertical faces. Skip artificial tile cuts.
    edges = np.concatenate([xyz[:, [i, (i + 1) % 3]] for i in range(3)])
    keys = np.round(edges[:, :, :2] * 1000).astype(np.int64)
    keys = np.sort(keys[:, :, 0] * 10000000 + keys[:, :, 1], axis=1)
    order = np.lexsort(keys.T)
    _, idx, n = np.unique(keys[order], axis=0, return_index=True, return_counts=True)
    # Two steps meet at different heights along one edge. Join them with a riser.
    low, high = edges[order[idx[n == 2]]], edges[order[idx[n == 2] + 1]]
    turned = (abs(low[:, 0, :2] - high[:, 0, :2]) > .0005).any(axis=1)
    high[turned] = high[turned, ::-1]
    apart = abs(low[..., 2] - high[..., 2]).max(axis=1) > .005
    low, high = low[apart], high[apart]
    risers = np.stack([low[:, 0], low[:, 1], high[:, 1], low[:, 0], high[:, 1], high[:, 0]], axis=1)
    edges = edges[order[idx[n == 1]]]
    for axis in (0, 1):
        a, b = edges[:, 0, axis], edges[:, 1, axis]
        edges = edges[~((a == b) & np.isin(a, bounds[axis::2]))]
    if rim is not None:
        # The walls of a deck cover its outer edge.
        edges = edges[~s.dwithin(s.points(edges[..., :2].mean(axis=1)), rim, .05)]
    walls = edges[:, [0, 1, 0, 0, 1, 1]].copy()
    walls[:, [2, 3, 5], 2] = height(walls[:, [2, 3, 5], :2])
    # Steps can stand above or below the ground beside them. Carry those faces down far enough to meet it.
    beside = s.dwithin(s.points(edges[..., :2].mean(axis=1)), s.union_all([area for area, _ in treads]), .05)
    walls[np.ix_(beside, [2, 3, 5], [2])] -= 3
    return np.concatenate([walls, risers]).reshape(-1, 3, 3)


def surface_groups(areas, bounds, height, step, drops, treads, rim=None):
    """Triangles of each kind of surface on one level, and then its kerbs. height gives the level at a point."""
    # Split at both ends of each ramp so coarse tiles retain the same dropped kerbs.
    outer = drops.buffer(1.5, quad_segs=3)
    ramps = s.STRtree(s.get_parts(drops))
    groups = []
    raised = []
    for kind, area in areas.items():
        if area.area == 0:
            groups.append(np.empty((0, 3, 3)))
            continue
        flat = []
        if kind == "steps":
            for tread, level in treads:
                part = polygonal(area.intersection(tread, grid_size=.01))
                if part.area:
                    xy = triangulate(part, bounds, step)
                    flat.append(np.dstack((xy, np.full(xy.shape[:2], level))))
                    area = polygonal(area.difference(tread, grid_size=.01))
            raised.extend(flat)
        walk = kind in WALKS
        if walk and area.intersects(outer):
            ramp = area.intersection(outer, grid_size=.01).buffer(0)
            parts = [area.difference(outer, grid_size=.01), ramp.intersection(drops, grid_size=.01),
                     ramp.difference(drops, grid_size=.01)]
            xy = np.concatenate([triangulate(p.buffer(0), bounds, step) for p in parts if p.area])
        else:
            xy = triangulate(area, bounds, step)
        xyz = np.dstack((xy, height(xy)))
        if walk:
            rise = np.full(xy.shape[:2], .14)
            if not drops.is_empty:
                points, ids = np.unique(xy.reshape(-1, 2), axis=0, return_inverse=True)
                samples = s.points(points)
                matches, delta = ramps.query_nearest(samples, max_distance=1.5, return_distance=True, all_matches=False)
                distances = np.full(len(points), 1.5)
                distances[matches[0]] = delta
                rise = .14 * np.clip(distances[ids].reshape(rise.shape) / 1.5, 0, 1)
            xyz[:, :, 2] += rise
            raised.append(xyz)
        groups.append(np.concatenate([*flat, xyz]))
    groups.append(kerb_faces(np.concatenate(raised), bounds, height, treads, rim) if raised else np.empty((0, 3, 3)))
    return groups


def write_tile(name, bounds, groups, walls, soffits):
    """Write the ground's groups and then the decks' groups. walls and soffits are the decks' structure, in faces
    of four and three corners. Their corners stay separate, so that each face can be shaded flat."""
    # Local centimetres fit in signed 16-bit coordinates. Index shared vertices.
    def centimetres(corners):
        return np.rint((corners.reshape(-1, 3) - [*bounds[:2], 0]) * 100).astype("<i2")

    vertices, index = np.unique(centimetres(np.concatenate(groups)), axis=0, return_inverse=True)
    sizes = [len(group) * 3 for group in groups]
    fours = np.arange(len(walls) * 4).reshape(-1, 4) + len(vertices)
    threes = np.arange(len(soffits) * 3) + len(vertices) + len(walls) * 4
    built = np.concatenate([fours[:, [0, 1, 2, 0, 2, 3]].ravel(), threes])
    vertices = np.concatenate([vertices, centimetres(walls[:, [0, 1, 2, 5]]), centimetres(soffits)])
    # Structure goes just before the kerbs of the decks, and the ground has none.
    split, half = len(index) - sizes[-1], len(groups) // 2
    index = np.concatenate([index[:split], built, index[split:]])
    counts = np.array([len(vertices), *sizes[:half - 1], 0, sizes[half - 1], *sizes[half:-1], len(built), sizes[-1]],
                      dtype="<u4")
    raw = counts.tobytes() + vertices.tobytes() + index.astype("<u2" if len(vertices) < 65536 else "<u4").tobytes()
    encoded = base64.b64encode(gzip.compress(raw, compresslevel=1, mtime=0)).decode()
    (OUT / f"{name}.js").write_text(f'document.currentScript.tile("{encoded}")\n')


def widen(layers, pieces):
    """Add small pieces to the road, in the surface each one touches most."""
    kinds = ("road", "paved_road", "sett_road")
    added = {kind: [] for kind in kinds}
    for piece in s.get_parts(pieces):
        beside = piece.buffer(.05)
        added[max(kinds, key=lambda kind: layers[kind].intersection(beside).area)].append(piece)
    for kind in kinds:
        if added[kind]:
            layers[kind] = s.union_all([layers[kind], *added[kind]], grid_size=.01).buffer(0)


def finish_junctions(layers, paving="pavement"):
    """Tidy the surfaces where streets meet. paving is what closes narrow gaps between footways."""
    # Round only junction mouths. Keep narrow medians along divided roads intact.
    junctions = layers["junctions"]
    islands = layers["islands"]
    roads = s.union_all([layers[k] for k in ("road", "paved_road", "sett_road")], grid_size=.01)
    if not junctions.is_empty:
        rounded = roads.buffer(3.5, quad_segs=8).buffer(-3.5, quad_segs=8)
        # Work on the 1 cm grid of the other operands, or the union can fail on near-coincident edges.
        corners = polygonal(rounded.difference(roads, grid_size=.01))
        corners = polygonal(corners.intersection(junctions.buffer(5), grid_size=.01))
        widen(layers, corners)
        roads = roads.union(corners, grid_size=.01).buffer(0)
    # A buffered stair landing can overlap the end of a refuge.
    for kind in ("road", "paved_road", "sett_road", "bus_lane", "cycleway", "paved_cycleway", "steps"):
        layers[kind] = layers[kind].difference(islands, grid_size=.01).buffer(0)
    roads = roads.difference(islands, grid_size=.01).buffer(0)
    driven = polygonal(s.union_all([roads, layers["cycleway"], layers["paved_cycleway"]], grid_size=.01))
    # Close slits in the road that are under half a metre wide and are not mapped islands.
    closed = driven.buffer(.25, join_style="mitre").buffer(-.25, join_style="mitre").buffer(0)
    slits = polygonal(closed.difference(polygonal(driven.union(islands, grid_size=.01)), grid_size=.01))
    widen(layers, slits)
    roads = roads.union(slits, grid_size=.01).buffer(0)
    # A scrap of road that an island cuts off from the rest is pavement.
    parts = s.get_parts(polygonal(driven.union(slits, grid_size=.01)))
    scraps = s.union_all(parts[s.area(parts) < 5])
    for kind in ("road", "paved_road", "sett_road", "bus_lane", "cycleway", "paved_cycleway"):
        layers[kind] = layers[kind].difference(scraps, grid_size=.01).buffer(0)
    roads = roads.difference(scraps, grid_size=.01).buffer(0)

    # Close narrow gaps only where a mapped pavement actually approaches a road.
    walk = s.union(layers["pavement"], layers["asphalt_path"], grid_size=.01)
    closed = walk.union(roads).buffer(.65, quad_segs=4).buffer(-.65, quad_segs=4)
    gaps = closed.difference(roads).intersection(walk.buffer(1.3)).buffer(0)
    layers[paving] = layers[paving].union(gaps, grid_size=.01).buffer(0)
    walk = s.union_all([layers["pavement"], islands, scraps], grid_size=.01)
    # Simplifying can leave one piece inside another, and the next cut then fails. The buffer merges them.
    layers["pavement"] = walk.simplify(.03).buffer(0)
    layers["paved_road"] = layers["paved_road"].difference(layers["road"])
    # Pave the crossings that are marked by a change of surface.
    surfaced = polygonal(roads.intersection(layers["surfaced"], grid_size=.01))
    if not surfaced.is_empty:
        for kind in ("road", "sett_road", "bus_lane"):
            layers[kind] = layers[kind].difference(surfaced, grid_size=.01).buffer(0)
        layers["paved_road"] = layers["paved_road"].union(surfaced, grid_size=.01).buffer(0)

    # Keep paint on the road and off the painted crossings.
    crossing = layers["crossing"].intersection(roads).buffer(0)
    layers["crossing"] = crossing
    crossings = layers["crossings"]
    above = layers["painted"].union(crossing)
    for kind in ("yellow_marking", "marking"):
        paint = s.get_parts(layers[kind].intersection(roads).difference(above).buffer(0))
        # A line trimmed by the kerb or by the paint above it can leave specks behind.
        layers[kind] = s.multipolygons(paint[s.area(paint) >= .08])
        above = above.union(layers[kind])
    # Use the final road edge, including refuge edges, for both marked and unmarked crossings.
    targets = crossings.union(layers["lowered"].buffer(.85)).difference(layers["raised"].buffer(1.5))
    return roads.boundary.intersection(targets).buffer(.25, quad_segs=3)


def claim(layers, remaining, kinds):
    """Share out an area between the kinds of surface. Return the area of each, with what is left as ground."""
    # Keep the same paint order as the static map. Higher layers claim
    # their triangles first, then the remaining area becomes bare soil.
    areas = dict.fromkeys(["ground", *kinds])
    for kind in reversed(kinds):
        layer = layers[kind]
        if layer.is_empty:
            areas[kind] = layer
            continue
        areas[kind] = s.buffer(s.intersection(remaining, layer, grid_size=.01), 0)
        remaining = s.buffer(s.difference(remaining, layer, grid_size=.01), 0)
    areas["ground"] = remaining
    return areas


def merged(nearby):
    return {kind: s.union_all(polygons, grid_size=.01) for kind, polygons in nearby.items()}


def build_tile(bounds, remaining, nearby, kinds, treads, decks, water, edge, bank):
    """Write both detail levels of one tile. This runs in a worker process.
    water is the river, its beaches and its level. edge is the line of the river walls, and bank has their faces."""
    heights = np.load(HEIGHTS, mmap_mode="r")

    ground = partial(sample, heights)
    river, beach, level = water
    wet = [("river", river, lambda xy: np.full(xy.shape[:-1], level))] if river.area else []
    if beach.area:
        wet.append(("gravel", beach, partial(sample, np.load(SHORE, mmap_mode="r"))))

    layers = merged(nearby)
    drops = finish_junctions(layers)
    levels = [(claim(layers, remaining, kinds), ground, drops, treads, edge)]
    # The faces of the river walls and piers, and their tops.
    walls, soffits = [bank[0]], [bank[1]]
    for area, shapes, field, fill, rim, faces, covered in decks:
        layers = merged(shapes)
        drops = finish_junctions(layers, "pavement" if fill == "road" else fill)
        areas = claim(layers, area, kinds)
        areas[fill] = areas[fill].union(areas["ground"], grid_size=.01).buffer(0)
        areas["ground"] = s.Polygon()
        levels.append((areas, field, drops, [], rim))
        walls.append(faces)
        if covered.area:
            xy = triangulate(covered, bounds, 8)[:, ::-1]
            soffits.append(np.dstack((xy, field(xy) - DEPTH)))
    for step in (8, 1):
        ground, *raised = [surface_groups(areas, bounds, height, step, drops, flights, rim)
                           for areas, height, drops, flights, rim in levels]
        for kind, area, height in wet:
            xy = triangulate(area, bounds, step)
            place = ["ground", *kinds].index(kind)
            ground[place] = np.concatenate([ground[place], np.dstack((xy, height(xy)))])
        raised = [np.concatenate(group) for group in zip(*raised)] or [np.empty((0, 3, 3))] * len(ground)
        write_tile(f"{bounds[0]}_{bounds[1]}_{step}", bounds, [*ground, *raised], np.concatenate(walls),
                   np.concatenate(soffits))


def build_tiles(layers, constraints, decks, passages, flights, steps):
    OUT.mkdir(exist_ok=True)
    # Another area can have left tiles that this one does not overwrite.
    for old in OUT.glob("*.js"):
        old.unlink()
    with rasterio.open("data/build/display.tif") as src:
        heights = src.read(1)
        valid = heights != src.nodata
        land = s.union_all([s.geometry.shape(g) for g, _ in shapes(valid.astype("uint8"), mask=valid)])
        heights = heights[tuple(distance_transform_edt(~valid, return_distances=False, return_indices=True))]
        origin = [src.bounds.left, src.bounds.top]
    # Filter before tiling so both detail levels agree at every seam.
    smoothed = gaussian_filter(heights, SMOOTHING, mode="nearest")
    flights = without_modelled(flights, steps, layers, origin)
    # The tide is a single level in this view.
    banks = Banks(layers, flights, origin, heights, valid, land, smoothed)
    # Include the bilinear sampling footprint at the edge of a lake so shared edge vertices stay flat at every LOD.
    # The outline of a canal can take in its banks and bridges, so its level is near the lowest of the ground there.
    for water in layers["lake"] + layers["fountain"]:
        if water.is_empty:
            continue
        window = rasterio.features.geometry_window(src, [water], pad_x=2, pad_y=2)
        region = window.toslices()
        transform = src.window_transform(window)
        mask = rasterize([water], out_shape=heights[region].shape, transform=transform, all_touched=True).astype(bool)
        level = np.percentile(heights[region][mask & valid[region]], 20)
        bank = rasterize([water.buffer(1.5)], out_shape=mask.shape, transform=transform).astype(bool)
        smoothed[region][bank] = level
    lay_out(decks, layers, origin, heights, smoothed)
    terraces = find_terraces(decks, origin, smoothed)
    climbs = climb(flights, steps, [*decks, *terraces], smoothed, origin)
    # They can run on a little to reach the deck.
    layers["steps"].extend(s.transform(line, lambda xy: xy * [1, -1] + origin)
                           .buffer(flights[i][1] / 2, cap_style="flat") for i, (line, *_) in climbs.items())
    join_models(decks, origin)
    street = banks.build(decks, smoothed)
    for terrace in terraces:
        terrace.build(banks.ground if banks.level is not None else partial(sample, smoothed))
        banks.dry = banks.dry.difference(terrace.area)
        banks.faces, banks.tops = (np.concatenate(pair) for pair in
                                   ((banks.faces, terrace.faces), (banks.tops, terrace.tops)))
    ends = {flights[i][0].wkb: (line, flights[i][1], *levels) for i, (line, _, levels) in climbs.items()}
    banks.faces, banks.tops = (np.concatenate(group) for group in
                               zip((banks.faces, banks.tops), guards(decks, ends, origin, street),
                                   side_walls(climbs, flights, [*decks, *terraces], street, origin)))
    write_objects(OUT, origin, smoothed, layers, passages, [*decks, *terraces])

    def index(layers, constraints):
        trees = {}
        for kind, polygons in (layers | constraints).items():
            local = s.get_parts(s.transform(np.array(polygons), lambda xy: (xy - origin) * [1, -1]))
            # Surfaces must be polygons. Constraints include lowered kerb lines.
            if kind in layers:
                local = local[s.get_type_id(local) == 3]
            local = s.simplify(local, .05)
            # A buffered outline can cross itself, and the union for a tile then fails.
            polygons = s.get_type_id(local) == 3
            local[polygons] = s.buffer(local[polygons], 0)
            trees[kind] = s.STRtree(local)
        return trees

    trees = index(layers | {"river": []}, constraints)
    # Climb evenly between the ground at each end of a flight. Each tread is level.
    treads, levels = [], []
    for i, (line, width, count) in enumerate(flights):
        line = s.transform(line, lambda xy: (xy - origin) * [1, -1])
        foot, top = banks.ends.get(i, sample(street, s.get_coordinates(line)[[0, -1]]))
        if i in climbs:
            line, count, (foot, top) = climbs[i]
        treads.extend(tread_areas(line, width, count))
        levels.extend(foot + (top - foot) * (np.arange(count) + .5) / count + .14)
    flat = s.STRtree(treads)
    # A pier has to miss the roads and railways below it.
    rails = [s.transform(line, lambda xy: (xy - origin) * [1, -1]).buffer(2) for tags, line in features("rails")
             if tags.get("tunnel", "no") == "no"]
    roads = [p for kind in ("road", "paved_road", "sett_road", "bus_lane") for p in trees[kind].geometries]

    ground = partial(sample, smoothed)
    raised = []
    for deck in decks:
        below = s.STRtree(roads + rails + [other.area for other in decks if other.layer < deck.layer])
        faces = structure(deck, decks, ground, below)
        middles = faces[:, [0, 2], :2].mean(axis=1)
        raised.append((deck, index(deck.level.layers, deck.level.constraints), faces, middles))
        for mouth, (*_, other) in zip(deck.mouths, deck.joints):
            if other < 0:
                banks.dry = banks.dry.difference(mouth.buffer(ABUTMENT, cap_style="flat").intersection(deck.area))
    # Worker processes share one copy of the heights through this file.
    np.save(HEIGHTS, street)
    if banks.level is not None:
        np.save(SHORE, banks.shore)
    empty = {kind: [] for kind in trees}
    middles = banks.faces[:, [0, 2], :2].mean(axis=1), banks.tops[..., :2].mean(axis=1)
    tiles, jobs = [], []
    with ProcessPoolExecutor() as pool:
        for y in range(0, src.height, SIZE):
            for x in range(0, src.width, SIZE):
                bounds = (x, y, min(x + SIZE, src.width), min(y + SIZE, src.height))
                box = s.box(*bounds)
                if s.intersection(land, box).area == 0:
                    continue
                remaining = s.buffer(s.intersection(banks.dry, box), 0)

                def within(points):
                    return (points >= bounds[:2]).all(axis=1) & (points < bounds[2:]).all(axis=1)
                nearby = {kind: tree.geometries[tree.query(box.buffer(14))] for kind, tree in trees.items()}
                steps = [(treads[i], levels[i]) for i in np.sort(flat.query(box))]
                over = []
                for deck, surfaces, faces, centres in raised:
                    area = polygonal(deck.area.intersection(box))
                    if area.area < .01:
                        continue
                    shown = {kind: tree.geometries[tree.query(box.buffer(14))] for kind, tree in surfaces.items()}
                    # The kerbs stop at the wall along the edge, and there is none at a step.
                    rim = deck.area.boundary.difference(s.union_all(deck.steps))
                    over.append((area, shown, deck.field, deck.fill, rim, faces[within(centres)],
                                 polygonal(area.difference(deck.bare))))
                for pier, field in [*banks.piers, *((terrace.area, terrace.field) for terrace in terraces)]:
                    area = polygonal(pier.intersection(box))
                    if area.area >= .01:
                        over.append((area, empty, field, "pavement", pier.boundary, np.empty((0, 6, 3)), area))
                water = polygonal(banks.water.intersection(box)), polygonal(banks.beach.intersection(box)), banks.level
                edge = banks.open.boundary.intersection(box.buffer(1))
                bank = [faces[within(at)] for faces, at in zip((banks.faces, banks.tops), middles)]
                jobs.append(pool.submit(build_tile, bounds, remaining, nearby, list(layers), steps, over, water,
                                        None if edge.is_empty else edge, bank))
                tiles.append(bounds)
        for job in jobs:
            job.result()
    (OUT / "index.js").write_text(
        f"showMap({src.width},{src.height},{json.dumps(tiles)},{json.dumps(['ground', *layers, 'structure', 'kerb'])},"
        f"{json.dumps(origin)},{Path('data/build/area.json').read_text()})\n")
