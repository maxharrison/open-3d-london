"""Fill local pits in the display terrain using nearby street elevations."""

import json
import sys

import numpy as np
import rasterio
from rasterio.features import rasterize
from scipy.ndimage import distance_transform_edt, gaussian_filter, grey_closing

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
    # A street under a viaduct must not be buried by the height of the one above, so never fill past the nearest.
    nearest = distance_transform_edt(~(roads & valid), return_distances=False, return_indices=True)
    floor = np.minimum(np.minimum(level, ceiling) - 1, ground[tuple(nearest)])
    np.maximum(ground, floor, out=ground, where=valid & ~roads)
    with rasterio.open("data/build/display.tif", "w", **src.profile) as dst:
        dst.write(ground, 1)
