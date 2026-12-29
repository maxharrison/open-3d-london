"""Environment Agency LiDAR surface heights above the ground."""

import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.windows import from_bounds
from scipy.ndimage import binary_opening, label

DSM = "data/build/dsm.tif"
DTM = "data/build/dtm.tif"
# The bare survey, corrected beside buildings by yards.py.
GROUND = "data/build/ground.tif"


class Lidar:
    def __init__(self):
        with rasterio.open(DSM) as dsm, rasterio.open(GROUND) as dtm:
            self.transform = dsm.transform
            self.dsm = np.where(dsm.read(1) > -1000, dsm.read(1), np.nan)
            window = from_bounds(*dsm.bounds, dtm.transform)
            ground = dtm.read(1, window=window, boundless=True, fill_value=np.nan)
            self.dtm = np.where(ground > -1000, ground, np.nan)

    def rough(self, geom, step=1):
        """The share of a footprint where the surface jumps by more than step metres to the next pixel. A roof is mostly
        even, and a tree is not."""
        x0, y0, x1, y1 = geom.bounds
        c0, r0 = (max(int(v), 0) for v in ~self.transform * (x0, y1))
        c1, r1 = (int(v) + 1 for v in ~self.transform * (x1, y0))
        surface = self.dsm[r0:r1, c0:c1]
        inner = geom.buffer(-1)
        mask = rasterize([geom if inner.is_empty else inner], out_shape=surface.shape,
                         transform=self.transform * self.transform.translation(c0, r0)).astype(bool)
        jumps = np.concatenate([np.abs(surface[1:] - surface[:-1])[mask[1:] & mask[:-1]],
                                np.abs(surface[:, 1:] - surface[:, :-1])[mask[:, 1:] & mask[:, :-1]]])
        jumps = jumps[~np.isnan(jumps)]
        return float((jumps > step).mean()) if len(jumps) else 1

    def court(self, geom, level=3):
        """The area of the largest place in a footprint where the survey shows open ground, less than level metres high.
        A strip of two metres at the edge does not count."""
        ground = self.pixels(self.dtm, geom.buffer(3))
        x0, y0, x1, y1 = geom.bounds
        c0, r0 = (max(int(v), 0) for v in ~self.transform * (x0, y1))
        c1, r1 = (int(v) + 1 for v in ~self.transform * (x1, y0))
        surface = self.dsm[r0:r1, c0:c1]
        mask = rasterize([geom], out_shape=surface.shape,
                         transform=self.transform * self.transform.translation(c0, r0)).astype(bool)
        places, count = label(binary_opening(mask & (surface < np.median(ground) + level), np.ones((3, 3))))
        return int(np.bincount(places.ravel())[1:].max()) if count else 0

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

    def tree(self, point):
        """Height and crown radius of a tree from the surface around its mapped point, or None."""
        col, row = (int(v) for v in ~self.transform * (point.x, point.y))
        if not (7 <= row < self.dsm.shape[0] - 7 and 7 <= col < self.dsm.shape[1] - 7):
            return None
        window = np.s_[row - 7:row + 8, col - 7:col + 8]
        ground = self.dtm[window]
        if np.isnan(ground).all():
            return None
        above = self.dsm[window] - np.nanmedian(ground)
        dy, dx = np.mgrid[-7:8, -7:8]
        distance = np.hypot(dx, dy)
        trunk = above[(distance <= 2) & ~np.isnan(above)]
        if not trunk.size:
            return None
        height = float(np.percentile(trunk, 95))
        # Shorter returns are shrubs or a felled tree. Taller ones are a building beside it.
        if not 3 <= height <= 35:
            return None
        crown = (distance <= 7) & (above >= height * .5) & (above <= height * 1.2)
        return height, max(1.5, float(np.sqrt(crown.sum() / np.pi)))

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
