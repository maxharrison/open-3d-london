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
from profiles import ROADS, on_ground
from scenery import features

# How far a track bed reaches from the middle of its track, in metres.
TRACK = 4
# Two tracks up to twice this far apart, beyond their beds, share one.
BESIDE = 5
# How far a street and its pavement reach from its middle, in metres.
STREET = 12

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
    # A railway in a cutting is no pit, and neither is the hall of its station.
    tracks = [line.buffer(TRACK) for tags, line in features("rails") if tags.get("tunnel", "no") == "no"]
    crossed = s.STRtree(tracks)
    # The strip between two tracks, such as a platform, is as low as they are.
    beds = s.get_parts(s.union_all(tracks).buffer(BESIDE).buffer(-BESIDE)).tolist()
    halls = [shape.buffer(-TRACK) for tags, shape in features("buildings") if tags.get("building") == "train_station"
             and len(crossed.query(shape, predicate="intersects"))]
    # A street on the ground keeps its edges, also where a track goes below it.
    streets = [line.buffer(STREET) for tags, line in features("ways") if on_ground(tags)
               and (tags.get("highway") or "").removesuffix("_link") in ROADS]
    cut = [shape.difference(s.union_all(near.geometries[near.query(shape)])) for near in [s.STRtree(streets)]
           for shape in beds + halls]
    cut = [shape for shape in cut if not shape.is_empty]
    low = rasterize(cut, out_shape=ground.shape, transform=src.transform).astype(bool) if cut else roads
    np.maximum(ground, floor, out=ground, where=valid & ~roads & ~low)
    with rasterio.open("data/build/display.tif", "w", **src.profile) as dst:
        dst.write(ground, 1)
