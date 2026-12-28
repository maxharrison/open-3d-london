"""Ground beside buildings. The bare survey guesses the ground under a building, and the guess spills into the yard,
terrace or quay beside it. The first return shows the real height there."""

import numpy as np
import rasterio
import shapely as s
from rasterio.features import rasterize
from scipy.ndimage import distance_transform_edt, label
from scipy.sparse import coo_array
from scipy.sparse.csgraph import connected_components

from levels import level
from lidar import DSM, DTM, GROUND
from profiles import ROADS, on_ground, way_width
from scenery import cover, features

# The two surveys agree within this many metres on open ground.
AGREE = .1
# Paving rises by less than this from one metre to the next.
STEP = .12
# Square metres on which both surveys agree that a level stretch needs, and the least area to raise.
ANCHOR, LEAST = 30, 6
# How far the bare survey can be below the ground, in metres. In a street it can be any depth, where the survey took the
# street over a covered railway for a bridge.
LOW, DEEP = .3, 4
# Metres beside a street that are level with it, and around the place where another one passes below it.
PAVEMENT, CROSSING = 4, 20
# Metres that raised ground runs on under a building, so that smoothing does not pull it down at the wall.
UNDER = 6


def mask(shapes, src):
    """The cells that some shapes touch."""
    shapes = [shape for shape in shapes if not shape.is_empty]
    if not shapes:
        return np.zeros(src.shape, dtype=bool)
    return rasterize(shapes, src.shape, transform=src.transform, all_touched=True).astype(bool)


def yards(bare, first, house, above, street):
    """The bare survey, with the ground beside buildings at the height of the first return. house has the cells of
    buildings, above those of water and of what lies over the ground, and street those of the streets on the ground."""
    free = ~house & ~above & (abs(bare) < 1000) & (abs(first) < 1000)
    # Walk from cell to cell where the first return runs on level.
    cells = np.arange(bare.size).reshape(bare.shape)
    links = []
    for a, b in ((np.s_[:-1], np.s_[1:]), (np.s_[:, :-1], np.s_[:, 1:])):
        level_here = (abs(first[a] - first[b]) < STEP) & free[a] & free[b]
        links.append((cells[a][level_here], cells[b][level_here]))
    a, b = (np.concatenate(side) for side in zip(*links))
    _, stretch = connected_components(coo_array((np.ones(len(a), dtype=bool), (a, b)), shape=(bare.size,) * 2),
                                      directed=False)
    agreed = np.bincount(stretch, (free & (abs(first - bare) < AGREE)).ravel())
    ground = free & (agreed[stretch] >= ANCHOR).reshape(bare.shape)
    raised = ground & (first - bare > LOW) & ((first - bare < DEEP) | street)
    patches, _ = label(raised)
    raised &= np.bincount(patches.ravel())[patches] >= LEAST
    result = np.where(raised, first, bare)
    if raised.any():
        away, nearest = distance_transform_edt(~raised, return_indices=True)
        # The cells along a wall show the wall, and count as a part of the building.
        edge = ~ground & ~above & (away <= np.where(house, UNDER, 1.5)) & (abs(bare) < 1000)
        result[edge] = np.maximum(bare, first[tuple(nearest)])[edge]
    return result


def streets():
    """The streets on the ground, but not where one passes below another one that has no bridge tag."""
    rows = [(line, way_width(tags) / 2 + PAVEMENT) for tags, line in features("ways") if on_ground(tags)
            and (tags.get("highway") or "").removesuffix("_link") in ROADS
            and tags.get("tunnel", "no") == "no" and tags.get("covered", "no") == "no"]
    lines = np.array([line for line, _ in rows])
    a, b = s.STRtree(lines).query(lines, predicate="crosses")
    # Two streets that meet share a point of the map.
    met = s.intersection(s.extract_unique_points(lines[a]), s.extract_unique_points(lines[b]))
    apart = s.difference(s.intersection(lines[a], lines[b]), s.buffer(met, .1))
    return [line.buffer(wide) for line, wide in rows], [place.buffer(CROSSING) for place in apart if not place.is_empty]


def main():
    house = [shape for tags, shape in features("buildings") if tags.get("location") != "underground"]
    above, below = [], []
    for tags, shape in features("ways"):
        if level(tags) > 0 or tags.get("covered", "no") != "no" or tags.get("tunnel", "no") != "no":
            (below if tags.get("tunnel") == "yes" else above).append(shape.buffer(6))
    # The first return cannot tell a railway viaduct from an embankment.
    above += [shape.buffer(8) for tags, shape in features("rails") if level(tags) >= 0]
    above += [shape.buffer(3) for _, shape in features("bridges")] + [shape for _, shape in features("river")]
    above += [shape for tags, shape in features("areas") if cover(tags) == "lake" or level(tags) > 0]
    with rasterio.open(DTM) as src, rasterio.open(DSM) as surface:
        bare, first = src.read(1), surface.read(1)
        street, crossed = (mask(shapes, src) for shapes in streets())
        street &= ~crossed
        # A street can lie over a tunnel.
        above = mask(above, src) | mask(below, src) & ~street
        with rasterio.open(GROUND, "w", **src.profile) as dst:
            dst.write(yards(bare, first, mask(house, src), above, street), 1)


if __name__ == "__main__":
    main()
