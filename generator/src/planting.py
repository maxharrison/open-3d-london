"""Trees that the survey shows in parks and woods and that nobody mapped, and the crowns of all trees."""

import numpy as np
import shapely as s
from rasterio.features import rasterize
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.spatial import cKDTree

from cells import CELL
from scenery import features

# Where trees grow. What stands higher in other places can be a lamp, a bus or a crane.
WOODED = {"leisure": ("park", "garden", "common", "golf_course", "nature_reserve", "dog_park"),
          "landuse": ("grass", "recreation_ground", "cemetery", "village_green", "meadow", "forest", "orchard"),
          "natural": ("wood", "scrub", "grassland", "heath"), "amenity": ("grave_yard",)}
LOWEST, HIGHEST = 3, 36
# Metres from a trunk to the edge of the widest crown, and what a new tree keeps from a mapped one.
WIDEST, APART = 12, 3.5
# Metres between the trees of a mapped row, and around each square of the map that count for the trees in it.
ROW, AROUND = 8, 30


def grow(trees, lidar, corner, solid, roads, ground):
    """Add the missing trees to the rows of objects.py and measure the crowns of all of them. solid is what no tree
    grows in, and roads what it keeps 4 m from, as STRtrees in British National Grid. ground gives the level of the
    terrain at points in the coordinates of the tiles, which start at corner."""
    def local(xy):
        return (np.asarray(xy) - corner) * [1, -1]
    green = s.STRtree([geom for tags, geom in features("areas")
                       if any(tags.get(key) in values for key, values in WOODED.items())])
    mapped = np.array([tree[:2] for tree in trees]).reshape(-1, 2)
    rows = [local(s.get_coordinates(line.interpolate(np.arange(ROW / 2, line.length, ROW))))
            for _, line in features("tree_rows")]
    lined = np.concatenate([np.empty((0, 2)), *rows])
    height, width = lidar.dsm.shape
    result = []
    for top in range(0, height, CELL):
        for left in range(0, width, CELL):
            y0, x0 = max(top - AROUND, 0), max(left - AROUND, 0)
            y1, x1 = min(top + CELL + AROUND, height), min(left + CELL + AROUND, width)
            box = s.box(corner[0] + x0, corner[1] - y1, corner[0] + x1, corner[1] - y0)
            above = np.nan_to_num(lidar.dsm[y0:y1, x0:x1] - lidar.dtm[y0:y1, x0:x1])

            def cover(tree, margin=0):
                near = tree.geometries[tree.query(box)]
                shapes = [shape for shape in s.transform(s.buffer(near, margin), lambda xy: local(xy) - [x0, y0])
                          if not shape.is_empty]
                return rasterize(shapes, above.shape).astype(bool) if shapes else np.zeros(above.shape, dtype=bool)
            crown = ~cover(solid, 1.5) & (above > LOWEST) & (above < HIGHEST)
            smooth = gaussian_filter(np.where(crown, above, 0), 1.5)
            peak = crown & (smooth == maximum_filter(smooth, size=9)) & (smooth > APART)
            peak &= cover(green) & ~cover(roads, 4)

            def here(points):
                return points[((points >= [x0, y0]) & (points < [x1, y1])).all(axis=1)] - [x0, y0]
            found = np.argwhere(peak)[:, ::-1] + .5
            old, wild = here(mapped), here(lined)
            if len(old) and len(wild):
                wild = wild[cKDTree(old).query(wild)[0] > ROW / 2]
            fixed = np.concatenate([old, wild])
            if len(fixed) and len(found):
                tall = smooth[peak]
                found = found[cKDTree(fixed).query(found)[0] > np.maximum(APART, .25 * tall)]
            stems = np.concatenate([fixed, found])
            if not len(stems):
                continue
            # Each bit of canopy belongs to the nearest trunk.
            at = np.argwhere(crown)
            away, nearest = cKDTree(stems).query(at[:, ::-1] + .5)
            reached = away < WIDEST + 1
            at, nearest = at[reached], nearest[reached]
            area = np.bincount(nearest, minlength=len(stems))
            order = np.argsort(nearest, kind="stable")
            heights = np.split(above[tuple(at[order].T)], np.cumsum(area)[:-1])
            numbers = np.flatnonzero(((mapped >= [x0, y0]) & (mapped < [x1, y1])).all(axis=1))
            for i, stem in enumerate(stems):
                x, y = stem + [x0, y0]
                if not (left <= x < left + CELL and top <= y < top + CELL):
                    continue
                size = []
                if area[i] >= 6:
                    size = [round(float(np.clip(np.percentile(heights[i], 95), LOWEST, 35)), 1),
                            round(min(WIDEST, float(np.sqrt(area[i] / np.pi)) * 1.08), 1)]
                if i < len(old):
                    result.append(trees[numbers[i]][:4] + (size or trees[numbers[i]][4:]))
                elif area[i] >= 8:
                    east, north = corner + np.array([x, y]) * [1, -1]
                    seed = (int(east * 7919) + int(north * 104729)) % 10**8
                    result.append([round(float(x), 2), round(float(y), 2), seed,
                                   round(float(ground(np.array([[x, y]]))[0]), 2), *size])
    return result
