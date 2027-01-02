"""Work out the height of every bridge, viaduct and raised path. LEVELS.md describes the plan.

Run it after scripts/build.sh for a report. With --test it hides parts of the survey and measures how
well the rest predicts them. Nothing uses the heights yet."""

import heapq
import sys
from collections import defaultdict

import numpy as np
import rasterio
import shapely as s
from rasterio.windows import from_bounds
from scipy.ndimage import map_coordinates
from scipy.optimize import linear_sum_assignment
from scipy.sparse import coo_matrix, csr_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from scipy.spatial import cKDTree
from scipy.spatial.distance import cdist

from lidar import DSM, DTM
from models import halls
from profiles import PATHS, ROADS, way_width
from scenery import features

# Metres between samples along a way, and how far along the ground a bridge can lift its approach.
STEP = 2
APPROACH = 30
# The same under a flyover, where a long ramp stays out of view.
COVERED = 100
# How far from a bridge a street can still stand above the bare ground, on arches or a ramp.
RAMP = 150
# How strongly heights resist bending and sloping, and are pulled to the usual height of their layer.
# Tested by hiding parts of the survey.
STIFFNESS = 1000
TENSION = .3
# Change of slope between two samples that counts as a sharp bend.
BEND = .003
USUAL = 1e-5
# Usual height in metres of one layer above the ground.
STOREY = 6
RAIL_WIDTH = 3.4
# No railway climbs more than this for each metre. The samples within this many metres have to agree on that.
CLIMB, NEAR = .06, 50
# Open ground counts from this many samples to both sides.
OPEN = 8
# The roof of a train is at most this far above its track.
TALL = 5
# The bed of a track does not rise or fall by more than this over 24 m.
RAGGED = 2.5
# The tracks of a station model decide the height of those that meet them within this many metres. One end lies at most
# ASIDE metres from the track in OSM.
LEAD, ASIDE, FIXED = 30, 5, 100
# A track without an end takes the height of one up to LOOSE metres away, where it is less than STAIR metres off.
LOOSE, STAIR = 12, 2
# A track further than this from an end keeps its own line.
BENT = 3
# A railway that comes into the open for less than this many metres counts as covered.
GAP = 60
# A platform this near to a track belongs to it.
BESIDE = 2.5
# The report lists decks steeper than this, or with less room in metres above a road or railway.
STEEPEST = {"road": .1, "path": .12, "rail": .035}
HEADROOM = 4.5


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


def open_rails(rails, stations, platforms=()):
    """The tags and lines of the railways in the open. Those mapped as a tunnel under the roof of a station model
    count as open too, and all lead to the tracks of the model. A short gap between two tunnels is left out, unless it
    has a platform. platforms has the tags and shapes of those."""
    built = s.union_all([area for area, _, own in stations if own])
    found = []
    for tags, geom in rails:
        # A deep line below the station is still a tunnel.
        if (tags.get("tunnel", "no") != "no" and tags.get("railway") == "rail" and level(tags) >= -1
                and geom.intersection(built).length > .5 * geom.length):
            tags = {key: value for key, value in tags.items() if key not in ("tunnel", "layer", "level")}
        if tags.get("tunnel", "no") in ("no", "building_passage"):
            found += [(tags, line) for line in s.get_parts(geom)]
    if not found:
        return []
    ends = np.array([s.get_coordinates(line)[[0, -1]] for _, line in found]).reshape(-1, 2)
    _, node = np.unique(ends.round(1), axis=0, return_inverse=True)
    a, b = node.reshape(-1, 2).T
    size = node.max() + 1
    run = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(size, size)), directed=False)[1][a]
    long = np.bincount(run, [line.length for _, line in found])[run] > GAP
    bare = [shape for tags, shape in platforms
            if tags.get("tunnel", "no") == "no" and tags.get("location") != "underground"]
    beside = np.isin(run, run[np.unique(s.STRtree([line for _, line in found]).query(
        bare, predicate="dwithin", distance=BESIDE)[1])]) if bare else np.zeros(len(run), dtype=bool)
    found = [row for row, kept in zip(found, long | beside) if kept]
    return zip([tags for tags, _ in found], bend([line for _, line in found], stations))


def bend(lines, stations):
    """Lead the tracks to those of the station models, which can lie a little beside them."""
    for area, ends, rails in stations:
        tree = s.STRtree(lines)
        crossing = s.get_coordinates([part for i in tree.query(area.boundary, predicate="intersects")
                                      for part in s.get_parts(lines[i].intersection(area.boundary))])
        if not rails or not len(crossing):
            continue
        i, k = linear_sum_assignment(np.minimum(cdist(crossing, ends[:, :2]), 2 * BENT))
        aside = ends[k, :2] - crossing[i]
        close = np.linalg.norm(aside, axis=1) < BENT
        crossing, aside = crossing[i][close], aside[close]
        # Only to the side, because an end can lie a little further along its track.
        for n, point in enumerate(s.points(crossing)):
            line = lines[tree.nearest(point)]
            before, after = (np.array(line.interpolate(line.project(point) + d).coords[0]) for d in (-1, 1))
            way = (after - before) / np.linalg.norm(after - before)
            aside[n] -= (aside[n] @ way) * way
        for n in tree.query(s.multipoints(crossing), predicate="dwithin", distance=LEAD):
            xy = s.get_coordinates(s.segmentize(lines[n], 2))
            away = cdist(xy, crossing)
            weight = 1 / (away**2 + 1e-6)
            shift = weight @ aside / weight.sum(axis=1, keepdims=True)
            lines[n] = s.LineString(xy + shift * np.clip(1 - away.min(axis=1, keepdims=True) / LEAD, 0, 1))
    return lines


def ways(streets):
    """Yield (line, class, width, layer, raised, tags) for everything above or on the ground."""
    stations = halls()
    built = s.union_all([area for area, _, own in stations if own])
    for source, rows in (("ways", streets), ("rails", open_rails(features("rails"), stations, [*features("platforms"), *features("platform_lines")]))):
        for tags, geom in rows:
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
            for line in s.get_parts(geom.difference(built) if kind == "rail" and geom.intersects(built) else geom):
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
        self.rail = np.array([row[1] == "rail" for row in rows])[way]
        # Some railways share a point with the street they cross.
        pairs = pairs[self.rail[pairs[:, 0]] == self.rail[pairs[:, 1]]]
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
    hidden = np.array([row[5].get("covered", "no") != "no" for row in net.rows])[net.way]
    # A sample at the foot of a wall reads part of the roof.
    hidden[s.STRtree(buildings).query(points, predicate="dwithin", distance=1)[0]] = True
    rows = [i for i, row in enumerate(net.rows) if row[4]]
    # A deck reaches well past the lanes, with its shoulders and pavements.
    decks = s.STRtree([net.rows[i][0].buffer(net.rows[i][2] / 2 + 2, cap_style="flat") for i in rows])
    layers = np.array([net.rows[i][3] for i in rows])
    i, k = decks.query(points, predicate="within")
    under = np.zeros(len(points), dtype=bool)
    under[i[layers[k] > net.layer[i]]] = True
    hidden |= under
    height = np.where(net.raised, deck, ground)
    trust = np.where(net.raised, ~hidden, True).astype(float)
    # Far above its layer, the survey shows a building beside the deck.
    trust[net.raised & (deck - ground > 8 * np.maximum(net.layer, 1) + 6)] = 0
    trust[~np.isfinite(height)] = 0
    # Many viaducts have no bridge tag, so take every railway from the first return where it is in view.
    track = net.rail & ~net.raised
    # Trains stand in a yard, and the bare ground shows its tracks.
    yard = np.array([row[5].get("service") in ("yard", "siding") for row in net.rows])[net.way]
    height = np.where(track & ~hidden & ~yard, deck, height)
    trust[track & hidden & ~yard] = .01
    edge, top = ragged(net, height)
    trust[edge] = 0
    trust[trains(net, height, trust)] = 0
    trust[fallen(net, height, deck, ground, hidden)] = 0
    trust[strays(net, height, trust, ground)] = 0
    share(net, height, trust, edge, top)
    meet(net, height, trust, ground)
    # The bare ground survey often cuts away the abutment, so trust the ground less near a bridge.
    joints = np.intersect1d(net.node[net.raised], net.node[~net.raised])
    at = net.xy[np.isin(net.node, joints)]
    if len(at):
        near = cKDTree(at).query(net.xy)[0]
        # Far above the street, the first return is a flyover or a building, unless the bridge is as high.
        far = ~net.raised & ~net.rail & (deck - ground > 9)
        ends = np.flatnonzero(net.raised & (trust > 0) & np.isin(net.node, joints))
        if len(ends):
            far &= abs(deck - deck[ends[cKDTree(net.xy[ends]).query(net.xy)[1]]]) > 3
        hidden |= far
        # There the first return is the better guide to the road, since it still shows the ramp.
        ramp = ~net.raised & ~net.rail & (near < RAMP) & ~hidden & np.isfinite(deck)
        height = np.where(ramp, deck, height)
        trust = np.where(ramp, .3, trust)
        # Under a flyover or a building nothing shows the ramp, so the bridge decides until it is well away.
        blind = np.flatnonzero(~net.raised & ~net.rail & (near < RAMP) & hidden)
        # Beneath a flyover the survey can show the ground below a long ramp instead of the ramp.
        street = ~net.raised & ~net.rail & hidden
        trust = np.where(street & (near < APPROACH), .05 + .95 * (near / APPROACH)**2, trust)
        trust = np.where(street & under & (near < COVERED), .002 + (near / COVERED)**6, trust)
        # Nor does the bare ground, where the streets beside it stand well above it.
        if ramp.any() and len(blind):
            away, k = cKDTree(net.xy[ramp]).query(net.xy[blind])
            beside = blind[(away < 20) & ((deck - ground)[ramp][k] > 1.5)]
            trust[beside] = np.minimum(trust[beside], .02)
    return np.nan_to_num(height), trust, ground


def ragged(net, height):
    """Samples of railways on a viaduct where the survey jumps up and down within a few metres. OSM can have a track beside
    the edge of its deck, and then the survey shows now the deck and now the ground. Also return the highest there."""
    rail = np.flatnonzero(net.rail & net.raised & np.isfinite(height))
    if not len(rail):
        return rail, height[rail]
    places = np.column_stack((net.xy, net.way * 1000))[rail]
    near = cKDTree(places).query_ball_point(places, 12)
    jumps = np.array([np.ptp(height[rail[j]]) > RAGGED for j in near])
    return rail[jumps], np.array([height[rail[j]].max() for j in near])[jumps]


def share(net, height, trust, edge, top):
    """Give a track at the edge of its viaduct the height of the track beside it, because they share one bed.
    top has the highest that the survey shows within a few metres, which is the deck. A lower track beside it is another."""
    rail = net.rail & net.raised
    known, lost = np.flatnonzero(rail & (trust > .5)), edge[trust[edge] == 0]
    top = top[trust[edge] == 0]
    if not len(known) or not len(lost):
        return
    places = np.column_stack((net.xy, net.layer * 1000))
    away, k = cKDTree(places[known]).query(places[lost])
    near = (away < 5) & (net.way[known[k]] != net.way[lost]) & (height[known[k]] > top - 1.5)
    height[lost[near]], trust[lost[near]] = height[known[k[near]]], .3


def trains(net, height, trust):
    """Samples that read the roof of a train, because the tracks beside them are lower. What is higher than a train is the
    deck itself, and the others look past its edge."""
    rail = np.flatnonzero(net.rail & (trust > 0))
    beside = cKDTree(np.column_stack((net.xy, net.layer * 100))[rail])
    near = beside.query_ball_point(beside.data, 20)
    over = height[rail] - [np.percentile(height[rail[j]], 20) for j in near]
    return rail[(over > 2.5) & ~(net.raised[rail] & (over > TALL))]


def strays(net, height, trust, ground):
    """Samples of railways that no line could climb to from those near them. They read a train, a building, or the
    ground beside or below a viaduct."""
    rail = np.flatnonzero(net.rail & (trust > .5))
    if not len(rail):
        return rail
    places = np.column_stack((net.xy, net.layer * 1000))
    # A sample every few metres is enough to compare with. Count along each way, so that the choice is the same in every
    # piece of the map.
    some = rail[(rail - np.searchsorted(net.way, net.way[rail])) % 4 == 0]
    near = cKDTree(places[rail]).sparse_distance_matrix(cKDTree(places[some]), NEAR, output_type="coo_matrix")
    i, k = rail[near.row], some[near.col]
    apart = abs(height[i] - height[k]) > CLIMB * near.data + .5
    # A mapped viaduct stands above the ground, unless the bare survey kept it.
    sunk = net.raised & (height - ground < 1)
    lost = np.zeros(len(height), dtype=bool)
    lost[i[apart & sunk[i] & net.raised[k] & ~sunk[k]]] = True
    for _ in range(3):
        kept = ~lost[i] & ~lost[k]
        every, wrong = (np.bincount(i[kept & part], minlength=len(height)) for part in (True, apart))
        lost |= wrong > .5 * every
    return np.flatnonzero(lost)


def fallen(net, height, deck, ground, hidden):
    """Samples of railways that lie deeper than a train could get from the open ground near them. Many viaducts have no bridge
    tag, and where OSM has a track beside the edge of one, the survey shows the ground below for a long way."""
    sure = net.rail & ~hidden & (abs(deck - ground) < 1)
    # A short rise, such as a street on a dam across the line, proves nothing.
    low = np.full(len(height), np.inf)
    for i in range(-OPEN, OPEN + 1):
        other = np.clip(np.arange(len(height)) + i, 0, len(height) - 1)
        low = np.minimum(low, np.where(net.way[other] == net.way, np.where(sure[other], ground[other], -np.inf), np.inf))
    links = defaultdict(list)
    steep = np.array([STEEPEST["rail"] if row[5].get("railway") == "rail" else CLIMB for row in net.rows])[net.way]
    for i in np.flatnonzero((np.diff(net.way) == 0) & net.rail[1:]):
        fall = steep[i] * np.linalg.norm(net.xy[i + 1] - net.xy[i])
        links[net.node[i]].append((net.node[i + 1], fall))
        links[net.node[i + 1]].append((net.node[i], fall))
    least, waiting = {}, [(-low[i], net.node[i]) for i in np.flatnonzero(sure & np.isfinite(low))]
    heapq.heapify(waiting)
    while waiting:
        z, node = heapq.heappop(waiting)
        if node not in least:
            least[node] = -z
            for other, fall in links[node]:
                if other not in least:
                    heapq.heappush(waiting, (z + fall, other))
    floor = np.array([least.get(node, -np.inf) for node in net.node])
    lost = np.flatnonzero(net.rail & (height < floor - 1))
    if len(lost):
        # Beside them the survey mixes the deck and the ground.
        mixed = cKDTree(net.xy[lost]).query(net.xy)[0] < 10
        lost = np.union1d(lost, np.flatnonzero(mixed & net.rail & ~sure))
    return lost


def meet(net, height, trust, ground):
    """Lead the tracks to the height of those in a station model. The survey beside it shows the roof."""
    rail = np.flatnonzero(net.rail)
    for area, ends, rails in halls():
        near = rail[s.dwithin(s.points(net.xy[rail]), area, LEAD)]
        if not rails or not len(near):
            continue
        away, k = cKDTree(ends[:, :2]).query(net.xy[near])
        step = np.fmin(abs(height[near] - ends[k, 2]), abs(ground[near] - ends[k, 2]))
        close = (away < ASIDE) | (away < LOOSE) & (step < STAIR)
        edge = close & s.dwithin(s.points(net.xy[near]), area, .3)
        if edge.any():
            places = np.column_stack((net.xy, net.layer * 1000))
            trust[near[cKDTree(places[near[edge]]).query(places[near])[0] < LEAD]] = 0
            height[near[edge]], trust[near[edge]] = ends[k[edge], 2], FIXED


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
    # Where nothing else decides, a deck runs straight between the heights at its ends.
    i = np.flatnonzero(same)
    link = coo_matrix((np.r_[np.ones(len(i)), -np.ones(len(i))], (np.tile(np.arange(len(i)), 2),
                       np.r_[net.node[i], net.node[i + 1]])), shape=(len(i), count)).tocsr()
    straight = TENSION * (link.T @ link) + 1e-9 * diags(np.ones(count))
    stiff = np.full(len(index), float(STIFFNESS))
    weight, target = trust.copy(), height
    ground = np.nan_to_num(ground, nan=-100)
    for _ in range(rounds):
        data = np.bincount(net.node, weight, count)
        smooth = straight + bending.T @ diags(stiff) @ bending
        z = spsolve((smooth + diags(data)).tocsc(), np.bincount(net.node, weight * target, count))
        # A sharp bend, such as the top of some steps, stays sharp.
        stiff = STIFFNESS / np.maximum(1, abs(bending @ z) / BEND)
        # Short bumps such as buses and bridge towers lose their weight. Bumps up count for less than dips.
        miss = height - z[net.node]
        weight = trust / np.maximum(1, np.where(miss > 0, 2, 1) * abs(miss) / .15)
        # A deck cannot sink into the ground, whatever the survey says.
        sunk = net.raised & (z[net.node] < ground)
        weight[sunk] = 1
        target = np.where(sunk, ground, height)
        # With no survey at all, fall back to the usual height.
        blind = net.raised & (trust == 0) & ~sunk
        weight[blind] = USUAL
        target[blind] = (ground + STOREY * np.maximum(net.layer, 1))[blind]
        # A track in the open between two tunnels can have no other hold at all. Then it lies on the bare ground.
        bare = ~net.raised & (trust == 0) & (ground > -50)
        weight[bare] = 1e-6
        target = np.where(bare, ground, target)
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


def build(streets):
    rows = list(ways(streets))
    decks = s.STRtree([row[0] for row in rows if row[4]])
    # Any railway can be on a viaduct. Other ground can change only where it leads to a bridge.
    kept = {i for i, row in enumerate(rows)
            if row[4] or row[1] == "rail" or decks.query(row[0], predicate="dwithin", distance=1).size}
    near = [i for i, row in enumerate(rows)
            if i not in kept and decks.query(row[0], predicate="dwithin", distance=RAMP).size]
    joined = defaultdict(list)
    for i in near:
        for point in rows[i][0].coords:
            joined[point].append(i)
    edge = kept
    while edge:
        edge = {k for i in edge if rows[i][1] != "rail" for point in rows[i][0].coords for k in joined[point]} - kept
        kept |= edge
    return Network([rows[i] for i in sorted(kept)])


def surveys(net):
    """The two LiDAR surfaces around the network, and the buildings that hide a deck from them."""
    bounds = np.r_[net.xy.min(axis=0), net.xy.max(axis=0)] + [-20, -20, 20, 20]
    buildings = [geom for tags, geom in features("buildings") if tags.get("building") not in (None, "no")
                 and tags.get("location") != "underground"]
    return Surface(DSM, bounds), Surface(DTM, bounds), buildings


def hide(net, trust, length, share, seed):
    """Hide stretches of the survey along the decks, to see how well the solver fills them."""
    rng = np.random.default_rng(seed)
    hidden = np.zeros(len(trust), dtype=bool)
    starts = np.flatnonzero(net.raised & (trust > 0))
    for i in rng.choice(starts, int(len(starts) * share * STEP / length), replace=False):
        near = np.linalg.norm(net.xy - net.xy[i], axis=1) < length / 2
        hidden |= near & net.raised
    return hidden


def steep(net, z):
    """Metres of each deck that slope more than its kind allows. Steps and lifts can be any slope."""
    along = np.linalg.norm(np.diff(net.xy, axis=0), axis=1)
    limit = np.array([np.inf if row[5].get("highway") in ("steps", "elevator") else STEEPEST[row[1]]
                      for row in net.rows])[net.way[:-1]]
    bad = (np.diff(net.way) == 0) & net.raised[:-1] & (along > .3) & (abs(np.diff(z)) / np.maximum(along, .3) > limit)
    return np.bincount(net.way[:-1][bad], along[bad], len(net.rows))


def headroom(net, z):
    """The lowest clearance of each deck where it crosses a road or railway on a lower layer."""
    room = np.full(len(net.rows), np.inf)
    lines = np.array([row[0] for row in net.rows])
    vehicles = np.flatnonzero([row[1] != "path" for row in net.rows])
    first = np.searchsorted(net.way, np.arange(len(lines) + 1))
    over, under = s.STRtree(lines[vehicles]).query(lines, predicate="crosses")

    def nearest(way, at):
        return first[way] + np.argmin(np.linalg.norm(net.xy[first[way]:first[way + 1]] - at, axis=1))

    for i, j in zip(over, vehicles[under]):
        if net.rows[i][4] and net.rows[i][3] > net.rows[j][3]:
            at = s.get_coordinates(s.intersection(lines[i], lines[j]))[0]
            above, below = nearest(i, at), nearest(j, at)
            # Ways that share a point meet there instead of crossing.
            if net.node[above] != net.node[below]:
                room[i] = min(room[i], z[above] - z[below])
    return room


def test(net, height, trust, ground, kinds):
    for length in (20, 60, 200):
        hidden = hide(net, trust, length, .15, 2)
        guess = solve(net, height, np.where(hidden, 0, trust), ground)[net.node]
        for kind in STEEPEST:
            m = hidden & (trust > 0) & (kinds == kind)
            miss = abs(guess[m] - height[m])
            print(f"  {length} m hidden, {kind}: {m.sum()} samples, median miss {np.median(miss):.2f} m, "
                  f"90% within {np.percentile(miss, 90):.2f} m, over 1 m {np.mean(miss > 1):.0%}")


def main():
    net = build(features("ways"))
    height, trust, ground = observe(net, *surveys(net))
    kinds = np.array([row[1] for row in net.rows])[net.way]
    z = solve(net, height, trust, ground)[net.node]
    if "--test" in sys.argv:
        return test(net, height, trust, ground, kinds)
    slopes, room = steep(net, z), headroom(net, z)
    seen = np.bincount(net.way, trust > 0, len(net.rows))
    for kind in STEEPEST:
        rows = [i for i, row in enumerate(net.rows) if row[4] and row[1] == kind]
        m = net.raised & (kinds == kind)
        miss = abs(z - height)[m & (trust > 0)]
        low = [i for i in rows if room[i] < HEADROOM]
        print(f"{kind}: {len(rows)} raised ways, {sum(net.rows[i][0].length for i in rows) / 1000:.1f} km")
        print(f"  {np.mean(trust[m] > 0):.0%} in view of the survey, median miss there {np.median(miss):.2f} m, "
              f"over 1 m {np.mean(miss > 1):.0%}")
        print(f"  {sum(seen[i] == 0 for i in rows)} ways out of view from end to end")
        for name, found, value in (("too steep for more than 6 m", [i for i in rows if slopes[i] > 6], slopes),
                                   (f"less than {HEADROOM} m above a road or railway", low, room)):
            print(f"  {len(found)} {name}")
            order = sorted(found, key=lambda i: value[i], reverse=value is slopes)
            for i in order[:5]:
                x, y = net.rows[i][0].centroid.coords[0]
                tags = net.rows[i][5]
                print(f"    way {tags['osm_id']} {tags.get('name') or ''} E{x:.0f} N{y:.0f}, {value[i]:.1f} m")
    lifted = net.rail & ~net.raised & (z - ground > 2)
    print(f"{lifted.sum() * STEP / 1000:.0f} km of railway stands over 2 m above the ground without a bridge tag")


if __name__ == "__main__":
    main()
