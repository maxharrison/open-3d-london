"""Environment Agency LiDAR surface heights above the ground."""

import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.windows import from_bounds

DSM = "data/raw/lidar-dsm/dsm.tif"
DTM = "data/raw/dtm.tif"


class Lidar:
    def __init__(self):
        with rasterio.open(DSM) as dsm, rasterio.open(DTM) as dtm:
            self.transform = dsm.transform
            self.dsm = np.where(dsm.read(1) > -1000, dsm.read(1), np.nan)
            window = from_bounds(*dsm.bounds, dtm.transform)
            ground = dtm.read(1, window=window, boundless=True, fill_value=np.nan)
            self.dtm = np.where(ground > -1000, ground, np.nan)

    def pixels(self, raster, geom):
        x0, y0, x1, y1 = geom.bounds
        c0, r0 = ~self.transform * (x0, y1)
        c0, r0 = max(int(c0), 0), max(int(r0), 0)
        c1, r1 = ~self.transform * (x1, y0)
        c1, r1 = min(int(c1) + 1, raster.shape[1]), min(int(r1) + 1, raster.shape[0])
        if c1 <= c0 or r1 <= r0:
            return np.empty(0)
        mask = rasterize([geom], out_shape=(r1 - r0, c1 - c0),
                         transform=self.transform * self.transform.translation(c0, r0)).astype(bool)
        values = raster[r0:r1, c0:c1][mask]
        return values[~np.isnan(values)]

    def measure(self, geom, shrink=1, outline=None):
        """Surface heights above the ground around the outline, away from the footprint edges."""
        if geom.area < 1:
            return None
        outline = outline or geom
        ground = self.pixels(self.dtm, outline.buffer(3).difference(outline))
        if not ground.size:
            ground = self.pixels(self.dtm, outline.buffer(3))
        inner = geom.buffer(-shrink) if shrink else geom
        values = self.pixels(self.dsm, inner) if not inner.is_empty else np.empty(0)
        if values.size < 4:
            inner, values = geom, self.pixels(self.dsm, geom)
        if not ground.size or not values.size:
            return None
        base = float(np.median(ground))
        p50, p90, p98 = np.percentile(values - base, [50, 90, 98])
        return {"ground": base, "pixels": int(values.size), "shrunk": inner is not geom,
                "median": p50, "p90": p90, "p98": p98, "max": float(values.max() - base)}
