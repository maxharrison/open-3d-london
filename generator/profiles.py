"""Sample connected OSM ways as one road, retaining each way's direction and tags."""

from collections import Counter, defaultdict

import numpy as np
import shapely as s
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree


def road_profiles(roads, kerbs, junctions):
    ends = defaultdict(list)
    degree = Counter()
    for i, (line, tags, width) in enumerate(roads):
        coords = list(line.coords)
        for a, b in zip(coords, coords[1:]):
            degree.update((a, b))
        group = (tags.get("name") or tags["highway"], tags.get("layer", "0"), tags.get("bridge"))
        for side in (0, -1):
            ends[group, coords[side]].append((i, side))

    # Only pair unambiguous continuations. A branch starts a fresh profile.
    links = {}
    for pair in ends.values():
        if len(pair) == 2:
            a, b = pair
            links[a], links[b] = b, a

    # A street can change name across a junction. Continue only when there is
    # one straight exit on the same level, in both directions.
    free = defaultdict(dict)
    for ((_, layer, bridge), node), arms in ends.items():
        for i, side in arms:
            if (i, side) in links:
                continue
            line = roads[i][0]
            p = line.interpolate(-5 if side else 5)
            direction = np.array(p.coords[0]) - node
            free[node, layer, bridge][i, side] = direction / max(np.linalg.norm(direction), 1e-9)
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
            line, tags, width = roads[i]
            if side:
                line = s.reverse(line)
            chain.append((line, tags, width, side))
            other = (i, -1 - side)
            if other not in links:
                break
            i, side = links[other]
        yield from sample_chain(chain, degree, kerbs, junctions)


def sample_chain(chain, degree, kerbs, joins):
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
    left, right = half, half
    if not chain[0][1].get("bridge") and chain[0][1].get("layer", "0") == "0":
        left = fit_edge(smooth, normal, half, kerbs, mode)
        right = fit_edge(smooth, -normal, half, kerbs, mode)
    for j in {0, len(points) - 1, *junctions}:
        node = tuple(xy[j])
        if degree[node] > 2:
            clear &= abs(distance - distance[j]) >= max(3, half[j])
        if degree[node] >= 2 and not chain[0][1].get("bridge"):
            joins[node, degree[node]].extend([smooth[j] + normal[j] * left[j], smooth[j] - normal[j] * right[j]])
    for (line, tags, width, reverse), a, b in zip(chain, breaks, breaks[1:]):
        idx = np.arange(a, b + 1)
        if reverse:
            idx = idx[::-1]
        l, r = (right, left) if reverse else (left, right)
        ends = [k for k in (0, -1) if degree[tuple(xy[idx[k]])] == 1]
        yield (s.reverse(line) if reverse else line, tags, smooth[idx], normal[idx] * (-1 if reverse else 1),
               l[idx], r[idx], distance[idx], clear[idx], ends)


def kerb_samples(lines):
    # Index short segments by midpoint so long straight kerbs still constrain every metre.
    points, ids = s.get_coordinates(s.segmentize(s.get_parts(lines), .5), return_index=True)
    segments = np.stack([points[:-1], points[1:]], axis=1)[ids[1:] == ids[:-1]]
    delta = segments[:, 1] - segments[:, 0]
    return cKDTree(segments.mean(axis=1)), delta / np.maximum(np.linalg.norm(delta, axis=1, keepdims=True), 1e-9)


def fit_edge(xy, normal, half, kerbs, mode):
    tree, direction = kerbs
    if not tree.n:
        return half
    distance, i = tree.query(xy + normal * half[:, None])
    offset = ((tree.data[i] - xy) * normal).sum(axis=1)
    # Reject perpendicular returns, islands near the centre and unrelated parallel streets.
    match = (distance < 1.8) & (offset > 1.5) & (abs((direction[i] * normal).sum(axis=1)) < .45)
    return half + gaussian_filter1d(np.where(match, offset - half, 0), 2, mode=mode)
