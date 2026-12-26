"""Sample connected OSM ways as one road, retaining each way's direction and tags."""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import shapely as s
from scipy.ndimage import distance_transform_edt, gaussian_filter1d
from scipy.spatial import cKDTree

# Default widths in metres.
ROADS = {"motorway": 12, "trunk": 12, "primary": 11, "secondary": 10, "tertiary": 8.5,
         "unclassified": 7, "residential": 7, "living_street": 6, "service": 4.5, "busway": 7}
# Which ways are turned round, by their OSM ID, where every street of London is read as a whole.
TURNED = Path("data/raw/turned.json")
CENTRE = 524978, 176964, 534257, 183509
# A measured width has no say further along the street than this many metres.
FAR = 768
PATHS = {"pedestrian": 6, "footway": 2.2, "path": 2, "steps": 2.5, "cycleway": 2}


def metres(value, default):
    value = (value or "").removesuffix("m").strip()
    return float(value) if value.replace(".", "", 1).isdigit() and float(value) > 0 else default


def way_width(tags):
    """Mapped or default width of a road or path in metres, or 0 for anything else."""
    road = tags["highway"].removesuffix("_link")
    if road in ROADS:
        lanes = metres(tags.get("lanes"), 0)
        fallback = min(ROADS[road], 4.5) if tags.get("oneway") in ("yes", "-1") else ROADS[road]
        return metres(tags.get("width"), max(4, lanes * 3.3) if lanes else fallback)
    return metres(tags.get("width"), PATHS.get(road, 0))


def on_ground(tags):
    """Whether a way lies on the ground, and not on a bridge or another layer. decks.py sets deck."""
    return "deck" not in tags and not tags.get("bridge") and tags.get("layer", "0") == "0"


def road_profiles(roads, kerbs, points, tracks, survey, junctions, constraints):
    """points are mapped kerb points, mostly where a crossing meets the edge of the road.
    tracks are the separately mapped cycle tracks. survey finds kerbs in the LiDAR."""
    ground = [line for line, tags, _ in roads if on_ground(tags)]
    corridors = s.buffer(constraints["crossings"] + constraints["islands"], 1.5)
    points = cKDTree(np.reshape(s.get_coordinates(points), (-1, 2)))
    evidence = points, s.STRtree(corridors), s.STRtree(ground + tracks), survey
    obstacles = s.STRtree(constraints["islands"] + constraints["crossings"] + constraints["lowered"] + ground)
    degree = Counter()
    for line, *_ in roads:
        coords = list(line.coords)
        for a, b in zip(coords, coords[1:]):
            degree.update((a, b))
    turned = json.loads(TURNED.read_text())
    for chain in chains(roads):
        # Small differences in the guess can move a kerb by metres. So a street always runs the same way, however much
        # of it is in the map.
        if sum(turned.get(roads[i][1]["osm_id"], side) != side for i, side in chain) > len(chain) / 2:
            chain = [(i, -1 - side) for i, side in reversed(chain)]
        rows = [(s.reverse(roads[i][0]) if side else roads[i][0], *roads[i][1:], side) for i, side in chain]
        yield from sample_chain(rows, degree, kerbs, evidence, junctions, obstacles)


def chains(roads):
    """Ways that continue each other as one street, as lists of their numbers with -1 for a way that is turned."""
    ends = defaultdict(list)
    for i, (line, tags, _) in enumerate(roads):
        coords = line.coords
        group = tags.get("name") or tags["highway"]
        for side in (0, -1):
            ends[group, coords[side]].append((i, side))

    # Only pair unambiguous continuations. A branch starts a fresh profile.
    links = {}
    for pair in ends.values():
        if len(pair) == 2:
            a, b = pair
            links[a], links[b] = b, a

    # A street can change name across a junction. Continue only when there is
    # one straight exit in both directions.
    free = defaultdict(dict)
    for (_, node), arms in ends.items():
        for i, side in arms:
            if (i, side) in links:
                continue
            line = roads[i][0]
            p = line.interpolate(-5 if side else 5)
            direction = np.array(p.coords[0]) - node
            free[node][i, side] = direction / max(np.linalg.norm(direction), 1e-9)
    for arms in free.values():
        straight = {}
        for arm, direction in arms.items():
            choices = [other for other, v in arms.items() if v @ direction < -.94]
            if len(choices) == 1:
                straight[arm] = choices[0]
        for arm, other in straight.items():
            if straight.get(other) == arm:
                links[arm] = other

    seen = set()
    starts = [(i, side) for i in range(len(roads)) for side in (0, -1)]
    for i, side in sorted(starts, key=links.__contains__):
        if i in seen:
            continue
        chain = []
        while i not in seen:
            seen.add(i)
            chain.append((i, side))
            other = (i, -1 - side)
            if other not in links:
                break
            i, side = links[other]
        yield chain


def sample_chain(chain, degree, kerbs, evidence, joins, obstacles):
    points, widths, junctions = [], [], []
    breaks = [0]
    for line, tags, width, side in chain:
        coords = np.asarray(line.coords)
        distance = np.r_[0, np.cumsum(np.linalg.norm(np.diff(coords, axis=0), axis=1))]
        steps = max(1, round(line.length))
        nodes = [d for d, p in zip(distance, line.coords) if degree[p] > 2]
        samples = np.union1d(np.linspace(0, line.length, steps + 1), nodes)
        points.extend(np.column_stack([np.interp(samples[:-1], distance, col) for col in coords.T]))
        junctions.extend(breaks[-1] + np.searchsorted(samples, nodes))
        widths.extend([width] * (len(samples) - 1))
        breaks.append(len(points))
    points.append(chain[-1][0].coords[-1])
    closed = np.array_equal(points[0], points[-1])
    mode = "wrap" if closed else "nearest"
    half = gaussian_filter1d(np.array(widths, dtype=float), 7, mode=mode) / 2
    half = np.r_[half, half[0] if closed else half[-1]]
    # Round small kinks, keeping the exact junction and approach positions.
    xy = np.array(points)
    smooth = gaussian_filter1d(xy, 1.5, axis=0, mode=mode)
    smooth[[0, -1, *junctions]] = xy[[0, -1, *junctions]]
    tangent = np.gradient(smooth, axis=0)
    if closed:
        tangent[0] = tangent[-1] = smooth[1] - smooth[-2]
    normal = tangent[:, ::-1] * [-1, 1] / np.maximum(np.linalg.norm(tangent, axis=1, keepdims=True), 1e-9)
    distance = np.r_[0, np.cumsum(np.linalg.norm(np.diff(smooth, axis=0), axis=1))]
    clear = np.ones(len(points), dtype=bool)
    for j in junctions:
        clear &= abs(distance - distance[j]) >= max(3, half[j])
    left, right = half, half
    ground = np.ones(len(points), dtype=bool)
    for (_, tags, _, _), a, b in zip(chain, breaks, breaks[1:]):
        if not on_ground(tags):
            ground[a:b + 1] = False
    if ground.any():
        eligible = clear & ground
        # One-way and lane-count widths are minimums, so their kerbs can lie further out.
        loose = np.zeros(len(points), dtype=bool)
        for (_, tags, _, _), a, b in zip(chain, breaks, breaks[1:]):
            if tags.get("width"):
                eligible[a:b + 1] = False
            elif tags.get("oneway") in ("yes", "-1") or tags.get("lanes"):
                loose[a:b + 1] = True
        pair = paired_edges(smooth, normal, half, kerbs, eligible, obstacles, loose)
        guess = [measured(smooth, side, half, distance, evidence, ground) for side in (normal, -normal)]
        left = fit_edge(smooth, normal, half, guess[0], kerbs, mode, pair[0], loose, ground)
        right = fit_edge(smooth, -normal, half, guess[1], kerbs, mode, pair[1], loose, ground)
    for j in {0, len(points) - 1, *junctions}:
        node = tuple(xy[j])
        if degree[node] >= 2:
            joins[node, degree[node]].extend([smooth[j] + normal[j] * left[j], smooth[j] - normal[j] * right[j]])
    for (line, tags, width, reverse), a, b in zip(chain, breaks, breaks[1:]):
        idx = np.arange(a, b + 1)
        if reverse:
            idx = idx[::-1]
        l, r = (right, left) if reverse else (left, right)
        yield (s.reverse(line) if reverse else line, tags, smooth[idx], normal[idx] * (-1 if reverse else 1),
               l[idx], r[idx], distance[idx], clear[idx])


def kerb_samples(lines):
    # Index short segments by midpoint so long straight kerbs still constrain every metre.
    points, ids = s.get_coordinates(s.segmentize(s.get_parts(lines), .5), return_index=True)
    segments = np.stack([points[:-1], points[1:]], axis=1)[ids[1:] == ids[:-1]]
    delta = segments[:, 1] - segments[:, 0]
    return cKDTree(segments.mean(axis=1)), delta / np.maximum(np.linalg.norm(delta, axis=1, keepdims=True), 1e-9)


def paired_edges(xy, normal, half, kerbs, eligible, obstacles, loose):
    # Look across the street from the centreline, independent of the guessed edges.
    tree, direction = kerbs
    offsets = np.full((2, len(xy)), np.inf)
    nearby = tree.query_ball_point(xy, 9)
    i = np.repeat(np.arange(len(xy)), [len(row) for row in nearby])
    if not i.size:
        return offsets
    k = np.concatenate(nearby).astype(int)
    delta = tree.data[k] - xy[i]
    across = (delta * normal[i]).sum(axis=1)
    along = (delta * normal[i, ::-1] * [-1, 1]).sum(axis=1)
    valid = (abs(along) < .3) & (abs((direction[k] * normal[i]).sum(axis=1)) < .3)
    np.minimum.at(offsets, ((across[valid] < 0).astype(int), i[valid]), abs(across[valid]))
    left, right = offsets
    width = left + right
    ok = eligible & (np.minimum(left, right) > 1) & (width >= 3) & (width <= 2 * half + np.where(loose, 9, 5))
    # Don't measure across another carriageway, a refuge or a crossing.
    idx = np.flatnonzero(ok)
    for sign, edge in ((1, left), (-1, right)):
        n = sign * normal[idx]
        rays = s.linestrings(np.stack([xy[idx] + .5 * n, xy[idx] + edge[idx, None] * n], axis=1))
        ok[idx[obstacles.query(rays, predicate="intersects")[0]]] = False
    offsets[:, ~ok] = np.inf
    for a, b in np.flatnonzero(np.diff(np.r_[False, ok, False])).reshape(-1, 2):
        if b - a < 12 or width[a:b].std() > .4:
            offsets[:, a:b] = np.inf
    return offsets


def measured(xy, normal, half, along, evidence, ground):
    """Correct a guessed edge from the kerb points and LiDAR kerbs on that side. The correction runs straight
    between them, and fades away beyond. Neither is there for a deck, but it keeps the width of the road it joins."""
    points, corridors, centrelines, survey = evidence
    edges = crossing_edges(xy, normal, half, points, corridors, centrelines)
    edges = {i: edge for i, edge in edges.items() if ground[i]}

    def corrected(edges):
        if not edges:
            return half
        at = np.array(sorted(edges))
        error = np.array([edges[i] for i in at]) - half[at]
        # On central London's crossings, a fade of 100 m best predicts one crossing from the next.
        k = np.searchsorted(along[at], along)
        near = np.stack([np.maximum(k - 1, 0), np.minimum(k, len(at) - 1)])
        away = abs(along[at][near] - along)
        # A place far along the street loses its say, so that a street does not depend on where the map ends.
        weight = (away[::-1] + 1e-9) * np.clip((FAR - away) / 100, 0, 1)
        share = weight / np.maximum(weight.sum(axis=0), 1e-12)
        return half + (share * error[near]).sum(axis=0) * np.exp(-away.min(axis=0) / 100)

    guess = corrected(edges)
    found = survey.edge(xy, normal, guess, centrelines)
    # The survey ended in 2020, so the newer points win around a crossing. Ignoring the survey as far as the next
    # crossing where the two disagree made the edges worse.
    for i in edges:
        found[max(0, i - 10):i + 11] = np.nan
    found[~ground] = np.nan
    return corrected(edges | {i: found[i] for i in np.flatnonzero(np.isfinite(found))})


def crossing_edges(xy, normal, half, points, corridors, centrelines):
    """Offsets of the kerb points on one side, by sample."""
    best = {}
    for i, row in enumerate(points.query_ball_point(xy, 14)):
        for k in row:
            delta = points.data[k] - xy[i]
            off = abs(delta @ (normal[i, ::-1] * [-1, 1]))
            if delta @ normal[i] > 1.5 and off < min(.75, best.get(k, (0, .75))[1]):
                best[k] = i, off, delta @ normal[i]
    edges = {}
    for i, _, offset in best.values():
        # The point must lie across a crossing from this centreline, with no other road or cycle track between.
        ray = s.linestrings([xy[i] + .5 * normal[i], xy[i] + (offset - .3) * normal[i]])
        beside = corridors.geometries[corridors.query(ray, predicate="intersects")]
        if (centrelines.query(ray, predicate="intersects").size
                or s.length(s.intersection(ray, s.union_all(beside))) < .85 * s.length(ray)):
            continue
        # A crossing can have a second point on the far side of a median.
        if abs(offset - half[i]) < 4:
            edges[i] = min(offset, edges.get(i, np.inf))
    return edges


def fit_edge(xy, normal, half, guess, kerbs, mode, paired, loose, ground):
    tree, direction = kerbs
    edge = np.full(len(xy), np.nan)
    if tree.n:
        distance, i = tree.query(xy + normal * half[:, None])
        offset = ((tree.data[i] - xy) * normal).sum(axis=1)
        # Reject perpendicular returns, islands near the centre and unrelated parallel streets.
        reach = np.where(loose & (offset > half), 4, 1.8)
        match = ground & (distance < reach) & (offset > 1.5) & (abs((direction[i] * normal).sum(axis=1)) < .45)
        edge = np.where(np.isfinite(paired), paired, np.where(match, offset, np.nan))
    known = np.flatnonzero(np.isfinite(edge))
    # The survey moves an edge in steps of 25 cm, and parked cars and drives bend it. Away from mapped kerbs only the
    # long run of it counts. The bridge models stand on the edges as they are, so nothing changes near a bridge.
    fixed = np.isfinite(edge) | ~ground
    away = distance_transform_edt(~fixed) if fixed.any() else np.inf
    even = half + gaussian_filter1d(guess - half, 10, mode=mode)
    guess = guess + (even - guess) * np.clip((away - 100) / 50, 0, 1)
    if not known.size:
        return guess
    # Bridge short gaps between fitted kerbs instead of dropping back to the guess.
    near = distance_transform_edt(np.isnan(edge)) <= 4
    edge = np.where(near, np.interp(np.arange(len(edge)), known, edge[known]), guess)
    return half + gaussian_filter1d(edge - half, 3, mode=mode)


def main():
    """Work out the direction of every street in the OSM extract, from its roads as GeoJSON."""
    roads = []
    for feature in json.load(sys.stdin)["features"]:
        tags = feature["properties"].pop("other_tags", {}) | feature["properties"]
        if (tags["highway"].removesuffix("_link") in ROADS and tags.get("indoor") != "yes"
                and tags.get("tunnel") in (None, "no", "building_passage")):
            roads.append((s.geometry.shape(feature["geometry"]), tags, 0))
    # The bridge models stand on decks that were built from the streets of central London alone. Keep their direction.
    centre = [(part, tags, 0) for line, tags, _ in roads for part in s.get_parts(s.clip_by_rect(line, *CENTRE))
              if part.length]
    first = {centre[i][1]["osm_id"]: side for chain in chains(centre) for i, side in chain}
    turned = {}
    for chain in chains(roads):
        ways = [(roads[i][1]["osm_id"], side) for i, side in chain]
        known = [k for k, (way, _) in enumerate(ways) if way in first] or [0]
        for k, (way, side) in enumerate(ways):
            near, its = ways[min(known, key=lambda other: abs(other - k))]
            turned[way] = side if first.get(near, its) == its else -1 - side
    TURNED.write_text(json.dumps(turned))


if __name__ == "__main__":
    main()
