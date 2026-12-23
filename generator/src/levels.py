"""Work out the height of every bridge, viaduct and raised path. LEVELS.md describes the plan.

Run it after scripts/build.sh for a report. Nothing uses the heights yet."""

import json
import sys
from collections import Counter, defaultdict

import numpy as np
import rasterio
import shapely as s
from rasterio.windows import from_bounds
from scipy.ndimage import map_coordinates
from scipy.sparse import coo_matrix, csr_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree

from lidar import DSM, DTM
from scenery import features
from streets import PATHS, ROADS, way_width

# Metres between samples along a way, and how far along the ground a bridge can lift its approach.
STEP = 2
APPROACH = 30
# How strongly heights resist bending. Tested by hiding parts of the survey.
STIFFNESS = 30
RAIL_WIDTH = 3.4


class Surface:
    """A LiDAR grid over the ways, sampled between its cells."""
    def __init__(self, path, bounds):
        with rasterio.open(path) as src:
            window = from_bounds(*bounds, src.transform).round_offsets().round_lengths()
            grid = src.read(1, window=window, boundless=True, fill_value=np.nan)
            self.inverse = ~src.window_transform(window)
        self.grid = np.where(abs(grid) < 1000, grid, np.nan)

    def __call__(self, xy):
        col, row = self.inverse * tuple(np.moveaxis(xy, -1, 0))
        return map_coordinates(self.grid, (row - .5, col - .5), order=1, mode="nearest")


def level(tags):
    """The layer a way is mapped on, or its floor where that is all there is."""
    for key in ("layer", "level"):
        value = tags.get(key, "").split(";")[0]
        if value.lstrip("-").replace(".", "", 1).isdigit():
            return float(value)
    return 1.0 if tags.get("bridge", "no") != "no" else 0.0


def ways():
    """Yield (line, class, width, layer, raised, tags) for everything above or on the ground."""
    for source in ("ways", "rails"):
        for tags, geom in features(source):
            if tags.get("tunnel") not in (None, "no", "building_passage") or tags.get("indoor", "no") != "no":
                continue
            road = (tags.get("highway") or "").removesuffix("_link")
            if source == "rails":
                kind, width = "rail", RAIL_WIDTH
            elif road in ROADS or road in PATHS:
                kind, width = "road" if road in ROADS else "path", way_width(tags)
            else:
                continue
            raised = tags.get("bridge", "no") != "no" or level(tags) > 0
            for line in s.get_parts(geom):
                if line.length > .1:
                    yield line, kind, width, level(tags), raised, tags


class Network:
    """Samples along the ways, joined where the ways share a point."""
    def __init__(self, rows):
        self.rows = rows
        lines = s.segmentize([row[0] for row in rows], STEP)
        xy, way = s.get_coordinates(lines, return_index=True)
        # Two layers convert to grid coordinates separately, so shared points can differ in the last digits.
        pairs = cKDTree(xy).query_pairs(.01, output_type="ndarray")
        shape = (len(xy), len(xy))
        _, self.node = connected_components(csr_matrix((np.ones(len(pairs)), pairs.T), shape=shape), directed=False)
        self.xy, self.way = xy, way
        self.raised = np.array([row[4] for row in rows])[way]
        self.layer = np.array([row[3] for row in rows])[way]
        tangent = np.zeros_like(xy)
        for i in np.flatnonzero(np.r_[True, np.diff(way) > 0]):
            j = np.searchsorted(way, way[i], side="right")
            tangent[i:j] = np.gradient(xy[i:j], axis=0)
        self.normal = tangent[:, ::-1] * [-1, 1] / np.maximum(np.linalg.norm(tangent, axis=1, keepdims=True), 1e-9)
        self.half = np.array([row[2] for row in rows])[way] / 2


def observe(net, dsm, dtm, buildings):
    """The survey height for each sample, and how far to trust it."""
    # Traffic and trees stand above a deck, so take the lower side of its cross-section.
    across = np.linspace(-.7, .7, 5)[:, None, None] * (net.half[:, None] * net.normal)[None]
    deck = np.nanpercentile(dsm(net.xy + across), 30, axis=0)
    ground = dtm(net.xy)
    points = s.points(net.xy)
    hidden = np.zeros(len(points), dtype=bool)
    hidden[s.STRtree(buildings).query(points, predicate="within")[0]] = True
    rows = [i for i, row in enumerate(net.rows) if row[4]]
    decks = s.STRtree([net.rows[i][0].buffer(net.rows[i][2] / 2 + 1, cap_style="flat") for i in rows])
    layers = np.array([net.rows[i][3] for i in rows])
    i, k = decks.query(points, predicate="within")
    hidden[i[layers[k] > net.layer[i]]] = True
    height = np.where(net.raised, deck, ground)
    trust = np.where(net.raised, ~hidden, True).astype(float)
    # Far above its layer, the survey shows a building beside the deck.
    trust[net.raised & (deck - ground > 8 * np.maximum(net.layer, 1) + 6)] = 0
    trust[~np.isfinite(height)] = 0
    # The bare ground survey often cuts away the abutment, so trust the ground less near a bridge.
    joints = np.intersect1d(net.node[net.raised], net.node[~net.raised])
    at = net.xy[np.isin(net.node, joints)]
    if len(at):
        near = cKDTree(at).query(net.xy)[0]
        trust = np.where(net.raised, trust, trust * np.clip(near / APPROACH, .05, 1)**2)
    return np.nan_to_num(height), trust, ground, hidden


def solve(net, height, trust, ground, rounds=20):
    """Heights for the nodes that follow the survey where it can be trusted and bend as little as possible."""
    count = net.node.max() + 1
    same = np.diff(net.way) == 0
    a = np.flatnonzero(same[:-1] & same[1:])
    first, middle, last = net.node[a], net.node[a + 1], net.node[a + 2]
    before = np.maximum(np.linalg.norm(net.xy[a + 1] - net.xy[a], axis=1), .2)
    after = np.maximum(np.linalg.norm(net.xy[a + 2] - net.xy[a + 1], axis=1), .2)
    rows = [(first, middle, last, before, after)]
    rows += continuations(net)
    first, middle, last, before, after = (np.concatenate(part) for part in zip(*rows))
    # Bending is the change of slope at the middle point.
    index = np.arange(len(first))
    values = np.concatenate([1 / before, -1 / before - 1 / after, 1 / after])
    bending = coo_matrix((values, (np.tile(index, 3), np.concatenate([first, middle, last]))),
                         shape=(len(index), count)).tocsr()
    smooth = STIFFNESS * (bending.T @ bending)
    # A weak pull to the neighbours keeps a way with nothing to go on level with its ends.
    i = np.flatnonzero(same)
    link = coo_matrix((np.r_[np.ones(len(i)), -np.ones(len(i))], (np.tile(np.arange(len(i)), 2),
                       np.r_[net.node[i], net.node[i + 1]])), shape=(len(i), count)).tocsr()
    smooth = smooth + 1e-4 * (link.T @ link) + 1e-9 * diags(np.ones(count))
    weight, target = trust.copy(), height
    ground = np.nan_to_num(ground, nan=-100)
    for _ in range(rounds):
        data = np.bincount(net.node, weight, count)
        z = spsolve((smooth + diags(data)).tocsc(), np.bincount(net.node, weight * target, count))
        # Short bumps such as buses and bridge towers lose their weight. Bumps up count for less than dips.
        miss = height - z[net.node]
        weight = trust / np.maximum(1, np.where(miss > 0, 2, 1) * abs(miss) / .15)
        # A deck cannot sink into the ground, whatever the survey says.
        sunk = net.raised & (z[net.node] < ground)
        weight[sunk] = 1
        target = np.where(sunk, ground, height)
    return z


def continuations(net):
    """Bending across the joint of two ways that carry straight on."""
    ends = defaultdict(list)
    starts = np.flatnonzero(np.r_[True, np.diff(net.way) > 0])
    stops = np.r_[starts[1:], len(net.way)] - 1
    for a, b in zip(starts, stops):
        if b > a:
            ends[net.node[a]].append((a, a + 1))
            ends[net.node[b]].append((b, b - 1))
    found = []
    for node, arms in ends.items():
        for i, (end, inner) in enumerate(arms):
            for other, beyond in arms[i + 1:]:
                u, v = net.xy[inner] - net.xy[end], net.xy[beyond] - net.xy[other]
                a, b = np.linalg.norm(u), np.linalg.norm(v)
                if min(a, b) > .1 and u @ v < -.9 * a * b:
                    found.append((net.node[inner], node, net.node[beyond], a, b))
    return [tuple(np.array(part) for part in zip(*found))] if found else []


def build():
    rows = list(ways())
    decks = s.STRtree([row[0] for row in rows if row[4]])
    # Only the ground near a bridge can change.
    rows = [row for row in rows if row[4] or decks.query(row[0], predicate="dwithin", distance=1).size]
    return Network(rows)


def survey(net):
    bounds = np.r_[net.xy.min(axis=0), net.xy.max(axis=0)] + [-20, -20, 20, 20]
    buildings = [geom for tags, geom in features("buildings") if tags.get("building") not in (None, "no")
                 and tags.get("location") != "underground"]
    return observe(net, Surface(DSM, bounds), Surface(DTM, bounds), buildings)


def hide(net, trust, length, share, seed):
    """Hide stretches of the survey along the decks, to see how well the solver fills them."""
    rng = np.random.default_rng(seed)
    hidden = np.zeros(len(trust), dtype=bool)
    starts = np.flatnonzero(net.raised & (trust > 0))
    for i in rng.choice(starts, int(len(starts) * share * STEP / length), replace=False):
        near = np.linalg.norm(net.xy - net.xy[i], axis=1) < length / 2
        hidden |= near & net.raised
    return hidden


def main():
    net = build()
    height, trust, ground, covered = survey(net)
    kinds = np.array([row[1] for row in net.rows])[net.way]
    z = solve(net, height, trust, ground)[net.node]
    print(f"{sum(row[4] for row in net.rows)} raised ways and {len(net.xy)} samples")
    if "--test" in sys.argv:
        for length in (20, 60):
            hidden = hide(net, trust, length, .15, 1)
            guess = solve(net, height, np.where(hidden, 0, trust), ground)[net.node]
            for kind in ("road", "path", "rail"):
                m = hidden & (trust > 0) & (kinds == kind)
                miss = abs(guess[m] - z[m])
                print(f"  {length} m hidden, {kind}: {m.sum()} samples, median miss {np.median(miss):.2f} m, "
                      f"90% within {np.percentile(miss, 90):.2f} m, over 1 m {np.mean(miss > 1):.0%}")
    return net, z, height, trust, ground, covered, kinds


if __name__ == "__main__":
    main()
