"""Fill local pits in the display terrain using nearby street elevations."""

import json
import sys

import numpy as np
import rasterio
import shapely as s
from rasterio.features import rasterize
from rasterio.windows import from_bounds
from scipy.ndimage import distance_transform_edt, gaussian_filter, grey_closing

from lidar import DSM, GROUND
from levels import level as layer, open_rails
from profiles import ROADS, on_ground, way_width
from scenery import features
from underpasses import ENDS, between, ends_of

# How far a track bed reaches from the middle of its track, in metres.
TRACK = 4
# Two tracks up to twice this far apart, beyond their beds, share one.
BESIDE = 5
# How far a street and its pavement reach from its middle, in metres.
STREET = 12
# A street that dips below a viaduct has the bare survey up to LOW metres from it. The fill comes in up to HIGH metres.
LOW, HIGH = 60, 150
# Before the mouth of a tunnel, which is closed, it comes up again over this many metres, so that cars can go on above.
MOUTH = 60
# Such a street is not steeper than this, unless it is less than PIT metres off. The survey also shows building pits.
STEEP, PIT = .12, 1

with rasterio.open("out/terrain.tif") as src:
    ground = src.read(1)
    valid = ground != src.nodata
    roads = rasterize(
        (f["geometry"] for f in json.load(sys.stdin)["features"]),
        out_shape=ground.shape, transform=src.transform,
    ).astype(bool)

    # On the 1 m grid, cap the fill at the surrounding ground within a block.
    # Broad low areas such as the Thames stay low even beside a high road.
    ceiling = grey_closing(ground, size=91, mode="nearest")
    streets = roads & valid & (ceiling - ground < 2)
    weight = gaussian_filter(streets.astype("float32"), 30)
    total = gaussian_filter(np.where(streets, ground, 0), 30)
    level = np.divide(total, weight, out=ground.copy(), where=weight > 0.0001)

    # Leave a metre of local relief and keep the surveyed road heights.
    # Near a road bridge, the height of the street above must not bury the one below. Fill no higher than the
    # nearest street in view of the first return there, and rise from it by 5% beyond 30 m from the bridge.
    with rasterio.open(DSM) as surface:
        window = from_bounds(*src.bounds, surface.transform)
        first = surface.read(1, window=window, out_shape=ground.shape, boundless=True, fill_value=np.inf)
    seen = roads & valid & (first - ground < 1)
    spans = [geom for tags, geom in features("ways")
             if tags.get("bridge", "no") != "no" and (tags.get("highway") or "").removesuffix("_link") in ROADS]
    floor = np.minimum(level, ceiling) - 1
    if spans and seen.any():
        away = distance_transform_edt(~rasterize(spans, out_shape=ground.shape, transform=src.transform).astype(bool))
        nearest = distance_transform_edt(~seen, return_distances=False, return_indices=True)
        floor = np.minimum(floor, ground[tuple(nearest)] + .05 * np.maximum(away - 30, 0))
    # The fill goes by the bare survey, so the ground that yards.py raised lifts nothing around it.
    with rasterio.open(GROUND) as corrected:
        ground = np.where(valid, corrected.read(1), ground)
    bare = ground.copy()
    # A railway in a cutting is no pit, and neither is the hall of its station. The strip between two tracks, such as a
    # platform, is as low as they are.
    platforms = [*features("platforms"), *features("platform_lines")]
    tracks = [(np.sign(layer(tags)), line.buffer(TRACK)) for tags, line in open_rails(features("rails"), [], platforms)]
    sunk, beds, raised = (s.get_parts(s.union_all([bed for side, bed in tracks if side == level]).buffer(BESIDE)
                                      .buffer(-BESIDE)).tolist() for level in (-1, 0, 1))
    # A street that passes below a railway has a viaduct over it, whatever the tags of the railway say.
    under = [(tags, line, way_width(tags) / 2 + 2) for tags, line in features("ways") if ENDS in tags]
    raised += [line.buffer(edge + 2, cap_style="flat") for _, line, edge in under]
    crossed = s.STRtree([bed for _, bed in tracks])
    halls = [shape.buffer(-TRACK) for tags, shape in features("buildings") if tags.get("building") == "train_station"
             and len(crossed.query(shape, predicate="intersects"))]
    # A street on the ground keeps its edges where a hall or a track goes below it. One that dips below a viaduct
    # stays as low as it is.
    streets = [(line, way_width(tags) / 2 + 1) for tags, line in features("ways") if on_ground(tags)
               and (tags.get("highway") or "").removesuffix("_link") in ROADS]
    lines = s.STRtree([line for line, _ in streets])

    def without(shape, wide):
        """A shape less the streets on the ground, up to a distance from their middle or up to their edge."""
        near = [streets[i] for i in lines.query(shape, predicate="dwithin", distance=STREET)]
        return shape.difference(s.union_all([line.buffer(wide or edge) for line, edge in near]))
    cut = raised + [without(shape, None) for shape in beds] + [without(shape, STREET) for shape in sunk + halls]
    cut = [shape for shape in cut if not shape.is_empty]
    low = rasterize(cut, out_shape=ground.shape, transform=src.transform).astype(bool) if cut else roads
    np.maximum(ground, floor, out=ground, where=valid & ~roads & ~low)

    # A street comes up from below a viaduct over some length, and so do those that join it.
    beds = s.union_all(raised)
    found = set(lines.query(beds, predicate="crosses").tolist()) if raised else set()
    for _ in range(3):
        ends = s.union_all([streets[i][0].boundary for i in found]).buffer(.1)
        found |= {int(i) for i in lines.query(ends, predicate="intersects") if streets[i][0].dwithin(beds, HIGH)}
    if found:
        dip = rasterize([streets[i][0].buffer(streets[i][1] + 3) for i in found], out_shape=ground.shape,
                        transform=src.transform).astype(bool) & valid
        away = distance_transform_edt(~rasterize(raised, out_shape=ground.shape, transform=src.transform).astype(bool))
        # The middle of a street keeps its surveyed height there, as everywhere else. It takes every cell that the line
        # touches, because a thinner line can take other cells in the next piece of the map.
        middle = rasterize([streets[i][0] for i in found], out_shape=ground.shape, transform=src.transform,
                           all_touched=True).astype(bool)
        share = np.where(middle, 0, np.clip((away - LOW) / (HIGH - LOW), 0, 1))
        tunnels = [line for tags, line in features("ways") if tags.get("tunnel") == "yes"
                   and (tags.get("highway") or "").removesuffix("_link") in ROADS]
        mouths = [s.Point(xy) for xy in s.get_coordinates([line.boundary for line in tunnels])]
        if mouths:
            away = distance_transform_edt(~rasterize(mouths, out_shape=ground.shape, transform=src.transform,
                                                     all_touched=True).astype(bool))
            share = np.maximum(share, 1 - away / MOUTH)
        ground[dip] = (bare + share * (np.maximum(bare, floor) - bare))[dip]
        for line in s.get_parts(s.line_merge(s.union_all([streets[i][0] for i in found]))):
            along = np.arange(0, line.length, 2)
            xy = s.get_coordinates(s.line_interpolate_point(line, along))
            cols, rows = (np.floor(v).astype(int) for v in ~src.transform * xy.T)
            inside = (rows >= 0) & (rows < ground.shape[0]) & (cols >= 0) & (cols < ground.shape[1])
            along, xy, rows, cols = along[inside], xy[inside], rows[inside], cols[inside]
            here = ground[rows, cols]
            # A pit has higher ground on both sides. A street that only climbs one way has none.
            rise = here - STEEP * abs(along[:, None] - along)
            filled = np.minimum(*(np.where(side(np.ones_like(rise)), rise, -np.inf).max(axis=1)
                                  for side in (np.tril, np.triu))) if len(along) else here
            for k in np.flatnonzero(filled - here > PIT):
                y, x = (np.arange(max(v - 9, 0), v + 10) for v in (rows[k], cols[k]))
                y, x = y[y < ground.shape[0]], x[x < ground.shape[1]]
                part = np.ix_(y, x)
                near = dip[part] & (np.hypot(*np.meshgrid(x - cols[k], y - rows[k])) < 9)
                ground[part] = np.where(near, np.maximum(ground[part], filled[k]), ground[part])
    # The survey can show the railway there, so the street runs on between its ends.
    for tags, line, edge in under:
        rows, cols = np.nonzero(rasterize([line.buffer(edge)], out_shape=ground.shape, transform=src.transform))
        if len(rows):
            ground[rows, cols] = between(ends_of(tags), np.column_stack(src.transform * (cols + .5, rows + .5)))
    with rasterio.open("data/build/display.tif", "w", **src.profile) as dst:
        dst.write(ground, 1)
