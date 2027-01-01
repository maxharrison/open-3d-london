"""Triangulate the terrain and street polygons together, in metres."""

import json
import shutil
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

import numpy as np
import rasterio
import shapely as s
from rasterio.features import rasterize, shapes
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates

from banks import Banks, tread_areas
from cells import CELL, ORIGIN, OUT, TILE, inside, pack_mesh, planes, read_area, save, split
from decks import ABUTMENT, DEPTH, PAVED, dig_streets, lay_out, polygonal, structure
from far import HEIGHTS, write_far
from models import ways_down
from sites import along, dig, moved as from_cell
from spans import join_models
from tracks import lay_beds, platforms
from terraces import climb, find_terraces, guards, sample, side_walls, without_modelled
from objects import write_objects
from scenery import features

# The level of a canal that a piece of the map sees only in part, by a point in it. It comes from the whole canal.
CANALS = {(522866, 182315): 29.41, (533618, 183688): 16.55}
SMOOTHING = 2
# How far a slanted edge can stray from the ground before it gets another point, in metres.
BEND = .05
GUIDE = Path("data/build/street-guide.npy")
MAP = Path("data/build/map.png")
SHORE = Path("data/build/shore.npy")
# How far a walk lies above the road, in metres.
KERB = .14
ROADS = ("road", "paved_road", "sett_road", "bus_lane")
WALKS = ("ground", "pavement", "asphalt_path", "steps", "plaza", "setts", "cobbles")


def triangulate(area, bounds, step, height):
    # Cut into horizontal strips. Insert grid vertices along the shared edges, retaining exact street outlines,
    # including holes and narrow markings. height gives the level at a point.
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
    # A slanted edge that stays in one strip can still run through a bank, so it goes by its longer axis too.
    along = horizontal | ~edge
    spacing = np.where(edge, 1, step)
    start = (np.where(along, a[:, 0], a[:, 1]) - .5) / spacing
    end = (np.where(along, b[:, 0], b[:, 1]) - .5) / spacing
    lo, hi = np.minimum(start, end), np.maximum(start, end)
    count = np.maximum(0, np.ceil(hi) - np.floor(lo) - 1).astype(int)
    count[ids[1:] != ids[:-1]] = 0
    if count.sum():
        i = np.repeat(np.arange(len(count)), count)
        j = np.arange(len(i)) - np.repeat(count.cumsum() - count, count)
        v = np.where(start[i] < end[i], np.floor(start[i]) + j + 1, np.ceil(start[i]) - j - 1)
        extra = a[i].copy()
        extra[np.arange(len(i)), (~along[i]).astype(int)] = v * spacing[i] + .5
        # The surface on the other side runs along the same edge the other way round, and needs the same points.
        slanted = along[i] & ~horizontal[i]
        turn = (a[i, 0] > b[i, 0])[:, None]
        low, high = np.where(turn, b[i], a[i]), np.where(turn, a[i], b[i])
        share = (extra[:, 0] - low[:, 0]) / np.where(slanted, high[:, 0] - low[:, 0], 1)
        extra[slanted, 1] = (low[:, 1] + share * (high[:, 1] - low[:, 1]))[slanted]
        # Where the ground is even, it does not need them.
        straight = height(low) + share * (height(high) - height(low))
        kept = ~slanted | (abs(height(extra) - straight) > BEND)
        i, extra = i[kept], extra[kept]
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
                    xy = triangulate(part, bounds, step, height)
                    flat.append(np.dstack((xy, np.full(xy.shape[:2], level))))
                    area = polygonal(area.difference(tread, grid_size=.01))
            raised.extend(flat)
        walk = kind in WALKS
        if walk and area.intersects(outer):
            ramp = area.intersection(outer, grid_size=.01).buffer(0)
            parts = [area.difference(outer, grid_size=.01), ramp.intersection(drops, grid_size=.01),
                     ramp.difference(drops, grid_size=.01)]
            xy = np.concatenate([triangulate(p.buffer(0), bounds, step, height) for p in parts if p.area])
        else:
            xy = triangulate(area, bounds, step, height)
        xyz = np.dstack((xy, height(xy)))
        if walk:
            rise = np.full(xy.shape[:2], KERB)
            if not drops.is_empty:
                points, ids = np.unique(xy.reshape(-1, 2), axis=0, return_inverse=True)
                samples = s.points(points)
                matches, delta = ramps.query_nearest(samples, max_distance=1.5, return_distance=True, all_matches=False)
                distances = np.full(len(points), 1.5)
                distances[matches[0]] = delta
                rise = KERB * np.clip(distances[ids].reshape(rise.shape) / 1.5, 0, 1)
            xyz[:, :, 2] += rise
            raised.append(xyz)
        groups.append(np.concatenate([*flat, xyz]))
    groups.append(kerb_faces(np.concatenate(raised), bounds, height, treads, rim) if raised else np.empty((0, 3, 3)))
    return groups


def write_tile(path, bounds, groups, walls, soffits, guide=b""):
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
    sizes = [*sizes[:half - 1], 0, sizes[half - 1], *sizes[half:-1], len(built), sizes[-1]]
    save(path, "tile", pack_mesh(sizes, vertices, index) + guide)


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


def build_tile(name, bounds, remaining, nearby, kinds, treads, decks, water, edge, bank, hole):
    """Write both detail levels of one tile. This runs in a worker process.
    water has the river and the docks, each with its kind and level, and then the beaches. edge is the line of their
    walls, and bank has the faces of those. The fine level leaves hole open, where a stair leads down."""
    x, y, right, bottom = bounds
    corner = np.array([x, y])

    # Count from the corner of the tile. The same numbers then give the same tile, whatever piece of the map it is in.
    def moved(shapes):
        return s.transform(shapes, lambda xy: xy - corner)

    def shifted(field):
        return lambda xy: field(xy + corner)
    bounds = 0, 0, right - x, bottom - y
    ground = shifted(partial(sample, np.load(HEIGHTS, mmap_mode="r")))
    bodies, beach = water
    wet = [(kind, moved(body), lambda xy, level=level: np.full(xy.shape[:-1], level))
           for kind, body, level in bodies if body.area]
    if beach.area:
        wet.append(("gravel", moved(beach), shifted(partial(sample, np.load(SHORE, mmap_mode="r")))))

    layers = merged({kind: moved(shapes) for kind, shapes in nearby.items()})
    drops = finish_junctions(layers)
    levels = [(claim(layers, moved(remaining), kinds), ground, drops, [(moved(area), z) for area, z in treads],
               edge and moved(edge))]
    # The faces of the river walls and piers, and their tops.
    walls, soffits = ([part - [x, y, 0]] for part in bank)
    for area, shapes, field, fill, rim, faces, covered in decks:
        area, rim, covered = moved(area), moved(rim), moved(covered)
        field, faces = shifted(field), faces - [x, y, 0]
        layers = merged({kind: moved(group) for kind, group in shapes.items()})
        drops = finish_junctions(layers, "pavement" if fill == "road" else fill)
        areas = claim(layers, area, kinds)
        areas[fill] = areas[fill].union(areas["ground"], grid_size=.01).buffer(0)
        areas["ground"] = s.Polygon()
        levels.append((areas, field, drops, [], rim))
        walls.append(faces)
        if covered.area:
            xy = triangulate(covered, bounds, 8, field)[:, ::-1]
            soffits.append(np.dstack((xy, field(xy) - DEPTH)))
    for step in (8, 1):
        if step == 1 and not hole.is_empty:
            areas, height, drops, flights, rim = levels[0]
            hole = moved(hole)
            areas = {kind: polygonal(area.difference(hole, grid_size=.01)) for kind, area in areas.items()}
            levels[0] = areas, height, drops, flights, s.union_all([hole.boundary, *([rim] if rim else [])])
        ground, *raised = [surface_groups(areas, bounds, height, step, drops, flights, rim)
                           for areas, height, drops, flights, rim in levels]
        for kind, area, height in wet:
            xy = triangulate(area, bounds, step, height)
            place = ["ground", *kinds].index(kind)
            ground[place] = np.concatenate([ground[place], np.dstack((xy, height(xy)))])
        raised = [np.concatenate(group) for group in zip(*raised)] or [np.empty((0, 3, 3))] * len(ground)
        guide = b""
        if step == 1:
            part = np.load(GUIDE, mmap_mode="r")[:, y:bottom, x:right]
            guide = part.tobytes() if part.any() else b""
        write_tile(name.with_name(f"{name.name}_{step}.js"), bounds, [*ground, *raised], np.concatenate(walls),
                   np.concatenate(soffits), guide)


def build_cell(folder, cell, tiles, kinds, corner, near, hidden, frames):
    """Write both files of a cell from its finished tiles, and return its row for index.js without the piece.
    hidden has the numbers of the rows that a model replaces from far away as well."""
    name = f"near_{cell[0]}_{cell[1]}.js"
    save(folder / name, "near", json.dumps(near, separators=(",", ":"), allow_nan=False).encode())
    groups = write_far(folder, cell, tiles, kinds, corner, near, hidden, frames)
    mask = sum(1 << col - 4 * cell[0] + 4 * (row - 4 * cell[1]) for col, row in tiles)
    rows = near[1]
    points = np.concatenate([group.reshape(-1, 3) for soil in groups for group in soil])
    points = [points, *(np.column_stack((np.reshape(row[0][0], (-1, 2)), np.full(len(row[0][0]) // 2, level)))
                        for row in rows for level in row[1:3])]
    low, high = (edge([part.min(axis=0) if edge is np.min else part.max(axis=0) for part in points], axis=0)
                 for edge in (np.min, np.max))
    west, north, bottom = np.floor(np.minimum(low, [0, 0, np.inf])).astype(int).tolist()
    east, south, top = np.ceil(np.maximum(high, [CELL, CELL, -np.inf])).astype(int).tolist()
    return [*cell, mask, west, north, east, south, bottom, top]


def build_tiles(layers, constraints, decks, passages, flights, steps, rails, grades, dips):
    about = read_area()
    folder = OUT / about["piece"]
    # Only pieces of the same map can stay beside this one.
    for other in OUT.glob("*/"):
        if other == folder or other.name not in about["beside"]:
            shutil.rmtree(other)
    folder.mkdir(parents=True)
    shutil.move(MAP, folder / MAP.name)
    with rasterio.open("data/build/display.tif") as src:
        heights = src.read(1)
        valid = heights != src.nodata
        land = s.union_all([s.geometry.shape(g) for g, _ in shapes(valid.astype("uint8"), mask=valid)])
        heights = heights[tuple(distance_transform_edt(~valid, return_distances=False, return_indices=True))]
        origin = [src.bounds.left, src.bounds.top]
    # Filter before tiling so both detail levels agree at every seam.
    smoothed = gaussian_filter(heights, SMOOTHING, mode="nearest")
    flights = without_modelled(flights, steps, layers, origin)
    # A model that people walk down into brings its own stairs.
    opened = ways_down()
    downs = s.union_all([area for area, _ in opened])
    flights = [flight for flight in flights if not flight[0].intersects(downs)]
    layers["steps"][:] = [area for area in layers["steps"] if not area.intersects(downs)]
    # The tide is a single level in this view.
    banks = Banks(layers, flights, origin, heights, valid, land, smoothed)
    # Include the bilinear sampling footprint at the edge of a lake so shared edge vertices stay flat at every LOD.
    # The outline of a canal can take in its banks and bridges, so its level is near the lowest of the ground there.
    for water in banks.lakes + layers["fountain"]:
        if water.is_empty:
            continue
        window = rasterio.features.geometry_window(src, [water], pad_x=2, pad_y=2)
        region = window.toslices()
        transform = src.window_transform(window)
        mask = rasterize([water], out_shape=heights[region].shape, transform=transform, all_touched=True).astype(bool)
        # The survey can leave out all of a lake. Then the nearest ground counts.
        surveyed = mask & valid[region]
        level = np.percentile(heights[region][surveyed if surveyed.any() else mask], 20)
        level = next((known for point, known in CANALS.items() if water.contains(s.Point(point))), level)
        bank = rasterize([water.buffer(1.5)], out_shape=mask.shape, transform=transform).astype(bool)
        smoothed[region][bank] = level
    dig_streets(dips, origin, heights, smoothed)
    # The pavement meets the top step of a stair that leads down into a model, or the floor of its hall. It lies a kerb
    # above these heights, and 1 cm above the model, or the two would flicker where they overlap.
    opened = [(s.transform(area, lambda xy: (xy - origin) * [1, -1]), levels) for area, levels in opened]
    dig([(area, area.buffer(20), along(area, [None if level is None else level + .01 - KERB for level in levels]),
          False) for area, levels in opened],
        [s.transform(p, lambda xy: (xy - origin) * [1, -1]) for kind in ROADS for p in layers[kind]], heights, smoothed)
    lay_out(decks, layers, origin, heights, smoothed)
    roads = [deck for deck in decks if not deck.rail]
    streets = [s.transform(p, lambda xy: (xy - origin) * [1, -1])
               for kind in PAVED for p in layers[kind]]
    lay_beds(grades, [*streets, *(mouth.buffer(2.5) for deck in roads for mouth in deck.mouths)], np.array(origin),
             heights, smoothed)
    terraces = find_terraces(roads, origin, smoothed)
    climbs = climb(flights, steps, [*decks, *terraces], smoothed, origin)
    # They can run on a little to reach the deck.
    layers["steps"].extend(s.transform(line, lambda xy: xy * [1, -1] + origin)
                           .buffer(flights[i][1] / 2, cap_style="flat") for i, (line, *_) in climbs.items())
    join_models(roads, origin)
    street = banks.build(decks, smoothed)
    for terrace in terraces:
        terrace.build(banks.ground if banks.level is not None else partial(sample, smoothed))
        banks.dry = banks.dry.difference(terrace.area)
        banks.faces, banks.tops = (np.concatenate(pair) for pair in
                                   ((banks.faces, terrace.faces), (banks.tops, terrace.tops)))
    ends = {flights[i][0].wkb: (line, flights[i][1], *levels) for i, (line, _, levels) in climbs.items()}
    banks.faces, banks.tops = (np.concatenate(group) for group in
                               zip((banks.faces, banks.tops), guards(roads, ends, origin, street),
                                   side_walls(climbs, flights, [*decks, *terraces], street, origin)))
    slabs = platforms(rails, decks, streets, np.array(origin), partial(sample, street))
    paved = s.STRtree(streets)
    for slab in slabs:
        slab.sink(street, paved)
    corner = np.array(about["corner"])
    objects, homes, trees, models, shared, works = write_objects(folder, origin, smoothed, layers, streets,
                                                                 passages, [*decks, *terraces])
    if street is not smoothed:
        dig(works["plots"], streets, street)
    cells, places = split(objects, homes, trees, corner, about)
    grounds, frames = defaultdict(list), defaultdict(list)
    for middle, site in works["sites"]:
        cell = tuple(((corner + middle) // CELL).astype(int).tolist())
        grounds[cell].append(from_cell(site, corner - np.multiply(cell, CELL)))
    for ring, *heights_of in works["frames"]:
        cell = tuple(((corner + ring.mean(axis=0)) // CELL).astype(int).tolist())
        frames[cell].append(((ring + corner - np.multiply(cell, CELL)).round(2).ravel().tolist(), *heights_of))
    cranes = [[round(x + float(corner[0]), 2), y, round(z + float(corner[1]), 2), *rest]
              for x, y, z, *rest in works["cranes"] if inside(ORIGIN + (corner + [x, z]) * [1, -1], about)]
    # A model can take the place of buildings in the cells of two pieces. With a simple file, it does so from far away.
    gone, hidden = {}, defaultdict(set)
    for model in models:
        gone[model[0]] = used = defaultdict(list)
        for cell, own in (places[number] for number in model[9] if places[number]):
            used["{}_{}".format(*cell)].append(own)
            if model[8]:
                hidden[cell].add(own)

    def index(layers, constraints):
        trees = {}
        for kind, polygons in (layers | constraints).items():
            shapes = s.get_parts(np.array(polygons))
            # Surfaces must be polygons. Constraints include lowered kerb lines.
            if kind in layers:
                shapes = shapes[s.get_type_id(shapes) == 3]
            local = s.transform(s.simplify(shapes, .05), lambda xy: (xy - origin) * [1, -1])
            # A buffered outline can cross itself, and the union for a tile then fails.
            polygons = s.get_type_id(local) == 3
            local[polygons] = s.buffer(local[polygons], 0)
            trees[kind] = s.STRtree(local)
        return trees

    trees = index(layers | {"river": [], "lake": banks.lakes}, constraints)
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
    # A pier has to miss the roads and railways below it, and the ways down into a model.
    rails = [s.transform(line, lambda xy: (xy - origin) * [1, -1]).buffer(2) for tags, line in features("rails")
             if tags.get("tunnel", "no") == "no"]
    roads = [p for kind in ("road", "paved_road", "sett_road", "bus_lane") for p in trees[kind].geometries]
    ways = [s.transform(area, lambda xy: (xy - origin) * [1, -1]) for area, _ in ways_down()]

    ground = partial(sample, smoothed)
    raised = []
    for deck in decks:
        below = s.STRtree(roads + rails + ways + [other.area for other in decks if other.layer < deck.layer])
        faces = structure(deck, decks, ground, below)
        middles = faces[:, [0, 2], :2].mean(axis=1)
        raised.append((deck, index(deck.level.layers, deck.level.constraints), faces, middles))
        for mouth, (*_, other) in zip(deck.mouths, deck.joints):
            if other < 0:
                banks.dry = banks.dry.difference(mouth.buffer(ABUTMENT, cap_style="flat").intersection(deck.area))
    # Worker processes share one copy of the heights through this file.
    if banks.level is not None:
        banks.sink(street)
        np.save(SHORE, banks.shore)
    np.save(HEIGHTS, street)
    empty = {kind: [] for kind in trees}
    stands = [(slab, faces, faces[:, [0, 2], :2].mean(axis=1)) for slab in slabs for faces in [slab.sides()]]
    middles = banks.faces[:, [0, 2], :2].mean(axis=1), banks.tops[..., :2].mean(axis=1)
    names = ["ground", *layers, "structure", "kerb"]
    tiles, jobs = defaultdict(list), []
    with ProcessPoolExecutor() as pool:
        for y in range(0, src.height, TILE):
            for x in range(0, src.width, TILE):
                col, row = ((corner + [x, y]) // TILE).tolist()
                if not inside(ORIGIN + (corner + [x + TILE / 2, y + TILE / 2]) * [1, -1], about):
                    continue
                bounds = (x, y, x + TILE, y + TILE)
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
                for slab, faces, centres in stands:
                    area = polygonal(slab.area.intersection(box))
                    if area.area >= .01:
                        over.append((area, empty, slab.field, "platform", slab.area.boundary, faces[within(centres)],
                                     s.Polygon()))
                water = [("river", banks.water, banks.level), *(("lake", *basin) for basin in banks.basins)]
                water = [(kind, polygonal(body.intersection(box)), level) for kind, body, level in water]
                water = water, polygonal(banks.beach.intersection(box))
                edge = banks.open.boundary.intersection(box.buffer(1))
                bank = [faces[within(at)] for faces, at in zip((banks.faces, banks.tops), middles)]
                hole = s.union_all([area for area, _ in opened if area.intersects(box)])
                jobs.append(pool.submit(build_tile, folder / f"{col}_{row}", bounds, remaining, nearby, list(layers),
                                        steps, over, water, None if edge.is_empty else edge, bank, hole))
                tiles[col // 4, row // 4].append((col, row))
        for job in jobs:
            job.result()
        empty = [], [], {}, [], {}, {}, []
        jobs = [pool.submit(build_cell, folder, cell, own, names, corner, cells.get(cell, empty), hidden[cell],
                            frames[cell])
                for cell, own in sorted(tiles.items())]
        rows = [job.result() for job in jobs]
    for col, row in tiles:
        save(folder / f"sites_{col}_{row}.js", "sites",
             json.dumps(grounds[col, row], separators=(",", ":"), allow_nan=False).encode())
    kept = [model for model in models if inside(ORIGIN + np.array(model[2:5:2]) * [1, -1], about)]
    (folder / "piece.json").write_text(json.dumps({"name": about["name"], "kinds": names, "cells": rows,
                                                   "models": kept, "gone": gone, "shared": shared, "cranes": cranes}))
