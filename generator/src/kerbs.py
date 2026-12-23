"""Find kerbs in the LiDAR ground, for road sides without a mapped kerb line."""

import numpy as np
import rasterio
import shapely as s
from rasterio.windows import from_bounds
from scipy.ndimage import map_coordinates, median_filter, uniform_filter1d

from lidar import DTM

# Offsets from the centreline to try, in metres, and how many of them a kerb can move by per metre of road.
OFFSETS = np.arange(1, 13.01, .25)
DRIFT = 2
# The rise shows this far behind the kerbs mapped in west London. generator/PROGRESS.md describes the test.
BEHIND = .32


class Kerbs:
    def __init__(self, lines, walls):
        """lines are the road centrelines. A kerb cannot lie beyond one of the walls."""
        west, south, east, north = s.total_bounds(lines) + [-20, -20, 20, 20]
        with rasterio.open(DTM) as src:
            window = from_bounds(west, south, east, north, src.transform).round_offsets().round_lengths()
            ground = src.read(1, window=window, boundless=True, fill_value=np.nan)
            self.inverse = ~src.window_transform(window)
        self.ground = np.where(abs(ground) < 1000, ground, np.nan)
        self.walls = s.STRtree(s.boundary(walls))

    def edge(self, xy, normal, guess, lines):
        """Offset of the kerb from each centreline sample, along the normal, or NaN where none is clear.
        lines is an STRtree of other centrelines, which a kerb cannot lie beyond."""
        missing = np.full(len(xy), np.nan)
        if len(xy) < 20:
            return missing
        limit = np.minimum(self.reach(xy, normal, self.walls) - .75, self.reach(xy, normal, lines) - 1)
        col, row = self.inverse * tuple(np.moveaxis(xy[:, None] + OFFSETS[None, :, None] * normal[:, None], 2, 0))
        height = map_coordinates(self.ground, (row - .5, col - .5), order=1, mode="nearest")
        # A kerb is the clearest rise over 1.5 m, near the guessed edge.
        rise = np.full(height.shape, -.1)
        rise[:, 3:-3] = np.nan_to_num(height[:, 6:] - height[:, :-6], nan=-.1)
        score = np.clip(rise, -.1, .12) - .01 * (OFFSETS - guess[:, None])**2
        score[(abs(OFFSETS - guess[:, None]) > 4) | (OFFSETS < 1.5) | (OFFSETS > limit[:, None])] = -5
        path = best_path(score)
        samples = np.arange(len(xy))
        offset, found = OFFSETS[path], score[samples, path] > -1
        # Trust only a steady line: a typical rise of 4 cm and little sideways movement over 15 m.
        mean = uniform_filter1d(offset, 15, mode="nearest")
        spread = np.sqrt(np.maximum(0, uniform_filter1d(offset**2, 15, mode="nearest") - mean**2))
        found &= (median_filter(rise[samples, path], 15, mode="nearest") > .04) & (spread < .5)
        for a, b in np.flatnonzero(np.diff(np.r_[False, found, False])).reshape(-1, 2):
            if b - a < 10:
                found[a:b] = False
        return np.where(found, offset - BEHIND, missing)

    def reach(self, xy, normal, tree):
        """Distance along each normal to the first line in the tree."""
        rays = s.linestrings(np.stack([xy + .5 * normal, xy + 13 * normal], axis=1))
        i, k = tree.query(rays, predicate="intersects")
        distance = s.distance(s.points(xy[i]), s.intersection(rays[i], tree.geometries[k]))
        # Smoothing can move a sample across its own centreline.
        i, distance = i[distance > 1], distance[distance > 1]
        nearest = np.full(len(xy), np.inf)
        np.minimum.at(nearest, i, distance)
        return nearest


def best_path(score):
    """Column to follow down the rows for the highest total score, with a small cost for moving sideways."""
    rows, columns = score.shape
    moves = np.arange(-DRIFT, DRIFT + 1)
    cost = .015 * abs(moves)[:, None]
    source = np.arange(columns) + moves[:, None]
    outside = (source < 0) | (source >= columns)
    source = source.clip(0, columns - 1)
    total, came = score[0], np.zeros((rows, columns), dtype=int)
    for i in range(1, rows):
        options = total[source] - cost
        options[outside] = -np.inf
        pick = options.argmax(axis=0)
        came[i] = source[pick, np.arange(columns)]
        total = options[pick, np.arange(columns)] + score[i]
    path = np.empty(rows, dtype=int)
    path[-1] = total.argmax()
    for i in range(rows - 1, 0, -1):
        path[i - 1] = came[i][path[i]]
    return path
