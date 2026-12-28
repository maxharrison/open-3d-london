"""Decks of roads and railways above the ground: where each one starts and ends, how high and wide it is, and what
holds it up.
LEVELS.md describes the plan. levels.py works out the heights."""

from collections import defaultdict
from itertools import combinations

import numpy as np
import shapely as s
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates, median_filter
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
from shapely.ops import substring

import levels
from lidar import DSM, DTM
from models import halls
from profiles import ROADS, way_width
from scenery import features

# A road stands on a deck where it is this many metres above the bare ground.
RISE = 1
# Metres from the road surface to the underside, and the size of the walls along the edges.
DEPTH = .9
PARAPET = 1.0
# The wall of a railway viaduct, above the ballast.
LOW = .5
# The way beside the track on a railway viaduct.
WALKWAY = 1.2
THICK = .3
# The survey can widen a deck by this many metres beyond the carriageway on each side.
VERGE = 8
# A mapped outline can be this much wider still.
SPARE = 4
# A street passes under a deck when it lies this many metres below it.
ROOM = 3
# Two decks that differ by less than this meet at one height, and blend over so many metres.
MEET, BLEND = .4, 4
# The first metres of a deck are solid, and the ground stops under them.
ABUTMENT = 2.3
# The ground beside the street at the end of a deck comes down over this many metres.
AWAY = 6
# How far along the ground a deck decides the height of the road that meets it.
REACH = 40
# A road and a railway that cross with this much between them are no level crossing. A bridge over a track reaches this
# far from its middle, and one over a street this far beyond its carriageway.
UNDER, BESIDE, SIDEWALK = 2.5, 6, 2


# The surfaces that people walk and drive on.
PAVED = ("road", "paved_road", "sett_road", "pavement", "asphalt_path", "cycleway", "paved_cycleway", "steps", "setts",
         "cobbles", "plaza")


class Deck:
    """One connected stretch of raised road or railway on one layer."""
    def __init__(self, layer, rail=False):
        self.layer, self.rail = layer, rail
        # Road pieces as (samples, heights, half width, survey edges on the left and right).
        self.roads = []
        # Heights of what joins it, as (samples, heights), so both sides of a joint agree.
        self.beside = []
        # Ends that meet the ground or another deck, as (point, direction out of the deck, half width, deck or None).
        self.joints = []
        # Where a model brings the underside and the piers, and the lines along which it brings the walls.
        self.bare, self.walled = s.Polygon(), s.Polygon()
        # Where stairs join it, and where its end steps from one road to the next.
        self.openings, self.steps = [], []


def polygonal(geometry):
    """Drop the lines and points that clipping or grid snapping can leave beside polygons."""
    parts = s.get_parts(geometry)
    return s.union_all(parts[s.get_type_id(parts) == 3])


def joined(a, b):
    """Two shapes as one, on a grid of a centimetre."""
    try:
        return polygonal(a.union(b, grid_size=.01))
    except s.errors.GEOSException:
        # Edges that nearly meet can break the union, unless both are on the grid before.
        return polygonal(s.set_precision(a, .01).union(s.set_precision(b, .01), grid_size=.01))


def without_hairlines(area):
    """Taking one shape from another can leave hairlines and small holes, which would pass for the edge of a deck."""
    holes = [s.Polygon(ring) for part in s.get_parts(area) for ring in part.interiors]
    area = area.union(s.union_all([hole for hole in holes if hole.area < 10]), grid_size=.01)
    return polygonal(area.intersection(area.buffer(-.1).buffer(.15, join_style="mitre")))


def groups(net, mask):
    """Label the nodes that connect along ways through samples in the mask."""
    i = np.flatnonzero((np.diff(net.way) == 0) & mask[:-1] & mask[1:])
    count = net.node.max() + 1
    graph = csr_matrix((np.ones(len(i)), (net.node[i], net.node[i + 1])), shape=(count, count))
    label = connected_components(graph, directed=False)[1]
    length = np.bincount(label[net.node[i]], np.linalg.norm(net.xy[i + 1] - net.xy[i], axis=1), label.max() + 1)
    return label[net.node], length


def raised(net, z, ground, kind):
    """Which samples of the roads or of the railways stand on a deck."""
    road = np.array([row[1] == kind for row in net.rows])[net.way]
    up = road & (net.layer >= 0) & (z - ground > RISE)
    # Close short gaps, such as a mound of ground kept in the survey.
    gap = road & net.raised & ~up
    label, length = groups(net, gap)
    i = np.flatnonzero((np.diff(net.way) == 0) & road[:-1])
    sides = np.concatenate([label[i][gap[i] & up[i + 1]], label[i + 1][gap[i + 1] & up[i]]])
    closed = np.flatnonzero((np.bincount(sides, minlength=len(length)) > 1) & (length < 10))
    up |= gap & np.isin(label, closed)
    # A deck has to include a mapped bridge, or a tree beside the road could make one.
    def bridges(up):
        label, length = groups(net, up)
        high = np.unique(label[up & (z - ground > 2 * RISE)])
        return up & np.isin(label, np.unique(label[up & net.raised])) & np.isin(label, high) & (length[label] > 6)

    up = bridges(up)
    # A low ramp that runs into a street on the ground is a bank of earth, or its walls would cut off the street.
    low, street = np.flatnonzero(up & (z - ground < 2 * RISE)), np.flatnonzero(road & ~up & (net.layer >= 0))
    if len(low) and len(street):
        for i, near in zip(low, cKDTree(net.xy[street]).query_ball_point(net.xy[low], net.half[low] + 9)):
            k = street[near]
            k = k[(net.way[k] != net.way[i]) & (abs(z[k] - z[i]) < 1.5)
                  & (abs(net.normal[k] @ net.normal[i]) < .8)]
            up[i] &= not (np.linalg.norm(net.xy[k] - net.xy[i], axis=1) < net.half[k] + net.half[i] + 2).any()
    # Where a bridge forks just before the ground, it ends at the fork, so that no wall stands between the streets. Two
    # short pieces alone are a small bridge, which has to stay.
    forks = defaultdict(list)
    starts = np.flatnonzero(np.r_[True, np.diff(net.way) > 0, True])
    for a, b in zip(starts, starts[1:]):
        for run in (np.arange(a, b), np.arange(b - 1, a - 1, -1)):
            if up[run[0]] and not up[run].all():
                arm = run[:up[run].argmin()]
                if len(arm) * levels.STEP < 15:
                    forks[net.node[arm[0]]].append(arm)
    joined = np.bincount(net.node[up], minlength=net.node.max() + 1)
    for node, arms in forks.items():
        if 1 < len(arms) < joined[node]:
            up[np.concatenate(arms)] = False
            up[net.node == node] = False
    return bridges(up)


def number(net, z, up, layer, outlines):
    """Number the decks. Each sample gets the number of its deck, or -1 on the ground."""
    label = np.full(len(up), -1)
    size = net.node.max() + 1
    i = np.flatnonzero(up)
    near = cKDTree(net.xy[i]).query_pairs(2 * net.half[i].max() + 2 * VERGE, output_type="ndarray")
    a, b = i[near[:, 0]], i[near[:, 1]]
    away, drop = np.linalg.norm(net.xy[a] - net.xy[b], axis=1), abs(z[a] - z[b])
    level = layer[a] == layer[b]
    whole = np.full(len(up), -1)
    for value in np.unique(layer[up]):
        on = up & (layer == value)
        whole[on] = groups(net, on)[0][on]
    # A slip road that climbs or falls beside its main road leaves the shared deck. So does a street that ends up
    # well below the one beside it.
    link = np.array([row[5].get("highway", "").endswith("_link") for row in net.rows])[net.way]
    across = abs(((net.xy[a] - net.xy[b]) * net.normal[a, ::-1] * [-1, 1]).sum(axis=1)) < 1.5
    apart = level & across & (away < net.half[a] + net.half[b] + 2 * VERGE) & (net.way[a] != net.way[b])
    apart &= drop > np.where(link[a] | link[b], .15, .8)
    # Two carriageways side by side at one height share a deck, and so do all of them on one mapped bridge. They need not
    # connect, and can part further along.
    bridge = np.full(len(up), -1)
    k, on = s.STRtree([geom for _, geom in outlines]).query(s.points(net.xy[i]), predicate="within")
    bridge[i[k]] = on
    beside = level & (drop < .4)
    beside &= (away < net.half[a] + net.half[b] + 1.5) | (bridge[a] == bridge[b]) & (bridge[a] >= 0)
    shared = connected_components(csr_matrix((np.ones(beside.sum()), (whole[a[beside]], whole[b[beside]])),
                                             shape=(size, size)), directed=False)[1]
    apart &= shared[whole[a]] == shared[whole[b]]
    lower = np.where((link[a] > link[b]) | (link[a] == link[b]) & (z[a] < z[b]), a, b)
    # Those that leave can lie beside each other at different heights too.
    rank = np.zeros(len(up), dtype=int)
    for turn in range(3):
        on, slip = up & (rank == turn), np.zeros(len(up), dtype=bool)
        slip[lower[apart & on[a] & on[b]]] = True
        # Leave out runs of a few metres.
        for part in (on & ~slip, on & slip):
            run, length = groups(net, part)
            slip[part & (length[run] < 12)] ^= True
        rank[on & slip] += 1
    for value in np.unique(layer[up]):
        for turn in range(4):
            on = up & (rank == turn) & (layer == value)
            label[on] = groups(net, on)[0][on] + size * (4 * int(value) + turn)
    found, label[up] = np.unique(label[up], return_inverse=True)
    beside &= (label[a] != label[b]) & (rank[a] == rank[b])
    pairs, count = np.unique(np.column_stack((label[a], label[b]))[beside], axis=0, return_counts=True)
    # A few metres of their own belong to the longest deck that they join, and never link two others.
    length = np.bincount(label[i]) * levels.STEP
    order = i[np.argsort(net.node[i])]
    along = i[:-1][(np.diff(i) == 1) & (net.way[i[:-1]] == net.way[i[1:]])]
    a, b = np.r_[order[:-1], along], np.r_[order[1:], along + 1]
    met = (net.node[a] == net.node[b]) | (net.way[a] == net.way[b]) & (b - a == 1)
    met = np.column_stack((label[a], label[b]))[met & (label[a] != label[b])]
    longest = {}
    for stub, other in np.concatenate([met, met[:, ::-1]]).tolist():
        if length[stub] < 12:
            longest[stub] = max(longest.get(stub, other), other, key=lambda deck: (length[deck], deck))
    pairs = pairs[(count > 5) & ~np.isin(pairs, list(longest)).any(axis=1)]
    joined = [pairs, np.array(list(longest.items()), dtype=int).reshape(-1, 2)]
    joined = np.concatenate(joined)
    graph = csr_matrix((np.ones(len(joined)), joined.T), shape=(len(found),) * 2)
    label[up] = connected_components(graph, directed=False)[1][label[up]]
    return label


def split(ways, areas, outlines, water):
    """Cut the roads and railways where they leave the ground. Return the ways and areas, with each raised one tagged
    with its deck, the decks, those of the railways last, the heights at both ends of each flight of steps, by its
    line, the railways in the open like the ways, the points and heights of those on the ground, and the streets of
    buried."""
    rails = [(row[5], row[0]) for row in levels.ways([])]
    if not any(row[4] for row in levels.ways(ways)):
        return ways, areas, [], {}, rails, [], []
    net = levels.build(ways)
    dsm, dtm, buildings = levels.surveys(net)
    height, trust, ground = levels.observe(net, dsm, dtm, buildings)
    z = levels.solve(net, height, trust, ground)[net.node]
    ground, dips = buried(net, z, beneath(net, z, ground, ways))
    first = np.searchsorted(net.way, np.arange(len(net.rows) + 1))
    steps = {row[0].wkb: (z[a], z[b - 1]) for row, a, b in zip(net.rows, first, first[1:])
             if row[5].get("highway") == "steps"}
    survey = z, ground, dsm, trust, s.STRtree(buildings)
    decks, pieces, up, label, _ = cut(net, "road", survey, outlines)
    join_squares(decks, areas, dsm, buildings)
    if decks:
        attach(net, z, up, label, decks, pieces)
        land(net, steps, decks, pieces)
    result = []
    for tags, geom in ways:
        for line in s.get_parts(geom):
            result.extend(pieces.get(line.wkb, [(tags, line)]))
    areas = [row for tags, geom in areas for row in on_deck(tags, geom, decks, water)]
    viaducts, pieces, *_, grades = cut(net, "rail", survey, outlines)
    rails = [(tags | {"deck": tags["deck"] + len(decks)} if "deck" in tags else tags, part)
             for row in rails for tags, part in pieces.get(row[1].wkb, [row])]
    return result, areas, decks + viaducts, steps, rails, grades, dips


def beneath(net, z, ground, ways):
    """The ground below each sample, where a railway and a street cross at two heights. There the bare survey can show
    the upper one, and no deck would stand over the lower one."""
    ground, points = ground.copy(), s.points(net.xy)
    # Below a railway lies the street, as the display terrain has it.
    streets = [line.buffer(way_width(tags) / 2 + SIDEWALK) for tags, line in ways
               if (tags.get("highway") or "").removesuffix("_link") in ROADS and levels.level(tags) <= 0
               and tags.get("tunnel", "no") == "no"]
    rail = np.flatnonzero(net.rail & (net.layer >= 0))
    over = rail[np.unique(s.STRtree(streets).query(points[rail], predicate="within")[0])]
    if len(over):
        bounds = np.r_[net.xy[over].min(axis=0), net.xy[over].max(axis=0)] + [-5, -5, 5, 5]
        street = levels.Surface("data/build/display.tif", bounds)(net.xy[over])
        clear = z[over] - street > UNDER
        ground[over[clear]] = np.minimum(ground[over], street)[clear]
        # That is a bridge, also without a tag.
        net.raised[over[clear]] = True
    # Below a road lies the track, with its bed and the bank beside it.
    low, road = np.flatnonzero(net.rail & ~net.raised), np.flatnonzero(~net.rail & (net.layer >= 0))
    if len(low) and len(road):
        away, k = cKDTree(net.xy[low]).query(net.xy[road])
        clear = (away < BESIDE) & (z[road] - z[low[k]] > UNDER)
        ground[road[clear]] = np.minimum(ground[road], z[low[k]])[clear]
    return ground


def buried(net, z, ground):
    """The ground below each sample, where a railway or a street on a bridge crosses another street. There the bare
    survey can show the upper one, or a bank between two bridges. Also return the stretches of the lower streets that lie
    in that ground, as (points, heights, half width)."""
    ground, bare = ground.copy(), ground
    road = np.array([row[1] == "road" for row in net.rows])[net.way]
    low, over = np.flatnonzero(road & ~net.raised), np.flatnonzero(road & net.raised | net.rail & (net.layer >= 0))
    if not len(low) or not len(over):
        return ground, []
    reach, sunk = net.half[low] + SIDEWALK, np.zeros(len(z), dtype=bool)
    near = cKDTree(net.xy[low]).query_ball_point(net.xy[over], reach.max())
    for i, k in zip(over, near):
        k = low[[j for j in k if np.linalg.norm(net.xy[low[j]] - net.xy[i]) < reach[j]]]
        k = k[z[i] - z[k] > UNDER]
        if len(k):
            ground[i] = min(ground[i], z[k].min())
            # A viaduct is a bridge there, also without a tag.
            net.raised[i] = True
            sunk[k] = True
    sunk &= bare - z > RISE
    dips = []
    for way in np.unique(net.way[sunk]):
        i = np.flatnonzero(net.way == way)
        at = np.flatnonzero(sunk[i])
        # The survey blurs the edge of the bridge, so go on to where the street lies on its ground.
        first, last = at[0], at[-1]
        while first > 0 and bare[i[first]] - z[i[first]] > .1:
            first -= 1
        while last < len(i) - 1 and bare[i[last]] - z[i[last]] > .1:
            last += 1
        if last > first:
            i = i[first:last + 1]
            dips.append((net.xy[i], z[i], net.half[i[0]]))
    return ground, dips


def dig_streets(dips, origin, *grids):
    """Lower the ground under the streets of buried to their heights. The banks beside them rise over two metres."""
    for xy, z, half in dips:
        xy, wide = (xy - origin) * [1, -1], half + SIDEWALK
        x0, y0 = np.floor(xy.min(axis=0) - wide - 2).astype(int).clip(0)
        x1, y1 = np.minimum(np.ceil(xy.max(axis=0) + wide + 2).astype(int), grids[0].shape[::-1])
        if x1 <= x0 or y1 <= y0:
            continue
        points = np.stack(np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5), axis=-1)
        # The ends stay flat, so that they do not cut into the street that runs on.
        lane = s.LineString(xy)
        away = s.distance(s.points(points), lane.buffer(wide, cap_style="flat"))
        share = np.clip(1 - away / 2, 0, 1)
        level = heights_at(points.reshape(-1, 2), [(xy, z)]).reshape(share.shape)
        for grid in grids:
            part = grid[y0:y1, x0:x1]
            part += (share * np.minimum(level - part, 0)).astype(part.dtype)


def cut(net, wanted, survey, outlines):
    """The decks of the roads or of the railways. Return them with the pieces of each line by its line, whether each
    sample is on a deck, and the number of its deck."""
    z, ground, dsm, trust, tree = survey
    first = np.searchsorted(net.way, np.arange(len(net.rows) + 1))
    up = raised(net, z, ground, wanted)

    if wanted == "road" and not up.any():
        return [], {}, up, np.full(len(up), -1), []

    # A railway on a lower layer can lie in an open cutting, or below the ground or a building all the same.
    hidden = net.rail & (net.layer < 0)
    if wanted == "rail" and hidden.any():
        below = np.flatnonzero(hidden)
        roofed = np.isin(np.arange(len(below)), tree.query(s.points(net.xy[below]), predicate="within")[0])
        hidden[below] = roofed | (z[below] < ground[below] - UNDER)

    # An approach without a layer takes the one of the nearest bridge that it leads to.
    layer = np.maximum(net.layer, 1)
    whole = groups(net, up)[0]
    for i in np.unique(whole[up]):
        on = up & (whole == i)
        mapped, loose = np.flatnonzero(on & net.raised), np.flatnonzero(on & ~net.raised)
        layer[loose] = layer[mapped][cKDTree(net.xy[mapped]).query(net.xy[loose])[1]]
    label = number(net, z, up, layer, outlines) if up.any() else np.full(len(up), -1)
    decks = [Deck(int(np.bincount(layer[label == i].astype(int)).argmax()), wanted == "rail")
             for i in range(label.max() + 1)]

    pieces, joins, streets = {}, defaultdict(list), []
    for way, (line, kind, width, _, _, tags) in enumerate(net.rows):
        if kind != wanted:
            continue
        a, b = first[way], first[way + 1] - 1
        ids = label[a:b + 1]
        along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(net.xy[a:b + 1], axis=0), axis=1))]
        # Cut at the last sample on the ground, where the road and the ground still meet.
        cuts = sorted({0, b - a} | {k if ids[k] < 0 else k + 1 for k in np.flatnonzero(np.diff(ids))})
        plain = {k: v for k, v in tags.items() if k not in ("bridge", "layer")}
        parts = []
        for c, d in zip(cuts, cuts[1:]):
            found = ids[c:d + 1][ids[c:d + 1] >= 0]
            deck = int(np.bincount(found).argmax()) if len(found) else -1
            i = np.arange(a + c, a + d + 1)
            if deck < 0 and wanted == "rail" and net.layer[a] < 0:
                turns = [0, *(np.flatnonzero(np.diff(hidden[i])) + 1), d - c]
                for e, f in zip(turns, turns[1:]):
                    if f > e:
                        part = substring(line, along[c + e], along[c + f])
                        parts.append((tags | {"hidden": "yes"} if hidden[i[e]] else tags, part))
                        if not hidden[i[e]]:
                            streets.append((net.xy[i[e:f + 1]], z[i[e:f + 1]], width / 2, part))
            else:
                part = line if (c, d) == (0, b - a) else substring(line, along[c], along[d])
                on_ground = plain if (ids >= 0).any() or net.raised[a] else tags
                parts.append((plain | {"deck": deck} if deck >= 0 else on_ground, part))
                if deck >= 0:
                    decks[deck].roads.append((net.xy[i], z[i], width / 2, i))
                elif len(i) > 1 and net.layer[a] >= 0:
                    streets.append((net.xy[i], z[i], width / 2, part))
            for end, inner in ((i[0], i[1:]), (i[-1], i[-2::-1])):
                joins[net.node[end]].append((deck, end, inner, width / 2, net.xy[i], z[i]))
        pieces[line.wkb] = parts

    for ends in joins.values():
        ids = {deck for deck, *_ in ends}
        if len(ids) < 2:
            continue
        for deck, end, inner, half, xy, heights in ends:
            for other in ids - {deck}:
                if other >= 0:
                    near = np.linalg.norm(xy - net.xy[end], axis=1) < 6
                    decks[other].beside.append((xy[near], heights[near]))
            if deck >= 0:
                k = inner[np.linalg.norm(net.xy[inner] - net.xy[end], axis=1).searchsorted(2).clip(0, len(inner) - 1)]
                out = net.xy[end] - net.xy[k]
                for other in ids - {deck}:
                    decks[deck].joints.append((net.xy[end], out / np.linalg.norm(out), half, other))

    for deck in decks:
        if deck.rail:
            deck.roads = [(xy, heights, half, np.full((2, len(xy)), half + WALKWAY)) for xy, heights, half, _ in deck.roads]
        else:
            deck.roads = [(xy, heights, half, sides) for (xy, heights, half, _), sides in
                          zip(deck.roads, edges(net, [row[3] for row in deck.roads], z, dsm, trust, tree))]
        deck.reach, deck.run = reach(deck, outlines)
        if deck.rail:
            # The platforms of a station on a viaduct stand on it too.
            beside = [shape.buffer(.5) for tags, shape in features("platforms") if levels.level(tags) == deck.layer
                      and shape.dwithin(deck.run, 2)]
            deck.reach = polygonal(s.union_all([deck.reach, *beside], grid_size=.01).buffer(1.5).buffer(-1.5))
    # The streets that a deck can raise, each with the nearest end of the deck.
    near = s.STRtree([part for *_, part in streets])
    for deck in decks:
        ends = [s.Point(point) for point, _, _, other in deck.joints if other < 0]
        beside = {int(k): end for end in ends for k in near.query(end, predicate="dwithin", distance=REACH)}
        deck.ramps = [(*streets[k][:3], np.array(min(ends, key=streets[k][3].distance).coords[0])) for k in beside]
    return decks, pieces, up, label, [(xy, z) for xy, z, *_ in streets]


def on_deck(tags, geom, decks, water):
    """Cut a paved area where it leaves a deck. Without a layer, only an area over water is taken for one on a deck."""
    lifted = levels.level(tags) > 0
    if not (geom.area and (tags.get("highway") or tags.get("area:highway"))
            and (lifted or geom.intersection(water).area > .3 * geom.area)):
        return [(tags, geom)]
    plain = {key: value for key, value in tags.items() if key not in ("bridge", "layer", "level")}
    for i, deck in enumerate(decks):
        on = geom.intersection(deck.reach.buffer(2))
        if on.area > .3 * geom.area and (not lifted or levels.level(tags) == deck.layer):
            rest = geom.difference(deck.reach.buffer(2)).difference(water)
            return [(plain | {"deck": i}, on), *((plain, part) for part in s.get_parts(rest) if part.area > 1)]
    return [(tags, geom)]


def join_squares(decks, areas, dsm, buildings):
    """Widen each deck by the squares beside it and the ground between its roads, where the survey shows that
    nothing there lies below the deck."""
    tree = s.STRtree(buildings)
    taken = s.union_all([deck.reach for deck in decks], grid_size=.01)
    for deck in decks:
        closed = deck.reach.buffer(3).buffer(-3)
        shapes = [s.Polygon(ring) for part in s.get_parts(closed) for ring in part.interiors]
        shapes += [geom.buffer(0) for tags, geom in areas if geom.area and levels.level(tags) == deck.layer
                   and (tags.get("highway") or tags.get("area:highway")) and geom.dwithin(deck.reach, 2)]
        for shape in shapes:
            shape = polygonal(shape.difference(taken))
            if shape.area < 20:
                continue
            x0, y0, x1, y1 = shape.bounds
            xy = np.stack(np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5), axis=-1).reshape(-1, 2)
            xy = xy[s.contains_xy(shape, *xy.T)]
            xy = np.delete(xy, tree.query(s.points(xy), predicate="dwithin", distance=1)[0], axis=0)
            # Shelters, trees and people stand on it, so the lower part of the survey shows the surface.
            if len(xy) > 15:
                off = dsm(xy) - heights_at(xy, [(row[0], row[1]) for row in deck.roads])
                if abs(np.percentile(off, [10, 30])).max() < 1:
                    # It runs on a little way into the buildings that rise from its edge, which hide its walls there.
                    # The order counts, because the shape grows.
                    for i in np.sort(tree.query(shape, predicate="dwithin", distance=1.5)):
                        edge = s.get_coordinates(s.segmentize(buildings[i].buffer(-1).boundary, 2))
                        edge = edge[s.dwithin(shape, s.points(edge), 5)]
                        if len(edge) and np.median(dsm(edge)) > np.median(dsm(xy)) + 2:
                            shape = shape.union(shape.buffer(3).intersection(buildings[i].buffer(1.5)))
                    shape = polygonal(shape.difference(taken))
                    deck.reach = s.union_all([deck.reach, shape], grid_size=.01)
                    taken = taken.union(shape, grid_size=.01)


def reach(deck, outlines):
    """The ground that a deck covers, going by the mapped outlines of bridges, or else by the edges that the
    survey shows. The second value is the part beside its own roads."""
    shapes = []
    for xy, _, _, sides in deck.roads:
        tangent = np.gradient(xy, axis=0)
        normal = tangent[:, ::-1] * [-1, 1] / np.maximum(np.linalg.norm(tangent, axis=1, keepdims=True), 1e-9)
        left, right = xy + normal * sides[0][:, None], xy - normal * sides[1][:, None]
        shapes.append(s.convex_hull(s.multipoints(np.stack([left[:-1], left[1:], right[1:], right[:-1]], axis=1))))
    surveyed = s.union_all(np.concatenate(shapes), grid_size=.01)
    lines = s.MultiLineString([xy for xy, *_ in deck.roads])
    mapped = [geom.buffer(0) for tags, geom in outlines if levels.level(tags) in (0, deck.layer)
              and geom.intersection(surveyed).area > .5 * geom.area and geom.intersects(lines)]
    if not mapped:
        return surveyed, surveyed
    mapped = s.union_all(mapped, grid_size=.01)
    if deck.rail:
        # Many tracks side by side need more room than the outline of one bridge.
        return surveyed.union(mapped, grid_size=.01), surveyed
    # The survey still decides beyond the ends of the outline, where the deck runs on to meet the ground.
    along = lines.intersection(mapped).buffer(VERGE + 20, cap_style="flat")
    return surveyed.difference(along).union(mapped, grid_size=.01).buffer(0), surveyed


def attach(net, z, up, label, decks, pieces):
    """Give the paths that run along a road deck to that deck. Others wait for a later stage of the plan."""
    road = np.array([row[1] == "road" for row in net.rows])[net.way]
    roads = np.flatnonzero(road)
    tree = cKDTree(net.xy[roads])
    first = np.searchsorted(net.way, np.arange(len(net.rows) + 1))
    for way, (line, kind, width, _, lifted, tags) in enumerate(net.rows):
        if kind != "path" or not lifted or tags["highway"] in ("steps", "elevator"):
            continue
        i = np.arange(first[way], first[way + 1])
        away, k = tree.query(net.xy[i])
        k = roads[k]
        layers = {decks[deck].layer for deck in label[k][up[k]]}
        if (away < net.half[k] + VERGE).mean() < .9 or net.layer[i[0]] not in layers:
            continue
        plain = {key: value for key, value in tags.items() if key not in ("bridge", "layer", "level")}
        along = np.r_[0, np.cumsum(np.linalg.norm(np.diff(net.xy[i], axis=0), axis=1))]
        ids = np.where(up[k], label[k], -1)
        cuts = [0, *(np.flatnonzero(np.diff(ids)) + 1), len(i) - 1]
        pieces[line.wkb] = [
            (plain | {"deck": int(ids[c])} if ids[c] >= 0 else plain,
             line if d - c == len(i) - 1 else substring(line, along[c], along[d]))
            for c, d in zip(cuts, cuts[1:]) if d > c]


def land(net, steps, decks, pieces):
    """Draw the stairs that are mapped as a bridge and lead from the ground to a deck."""
    for line, _, _, _, lifted, tags in net.rows:
        if lifted and line.wkb in steps:
            low, high = sorted(steps[line.wkb])
            top = s.Point(s.get_coordinates(line)[-1 if steps[line.wkb][1] == high else 0])
            if high > low + 1 and any(deck.reach.dwithin(top, 1.5) for deck in decks):
                plain = {key: value for key, value in tags.items() if key not in ("bridge", "layer", "level")}
                pieces[line.wkb] = [(plain, line)]


def edges(net, pieces, z, dsm, trust, buildings):
    """How far a deck reaches on the left and right of each sample of its roads, from the survey. buildings is an
    STRtree of them."""
    i = np.concatenate(pieces)
    half = net.half[i]
    offsets = np.arange(0, half.max() + VERGE + SPARE + .1, .5)
    found = np.full((2, len(i)), np.nan)
    ahead = net.normal[i] * [[[1]], [[-1]]]
    for side in (0, 1):
        points = net.xy[i, None] + offsets[:, None] * ahead[side][:, None]
        rise = dsm(points) - z[i, None]
        gone = (rise < -1) & (offsets >= np.minimum(half, 2)[:, None])
        at = gone.argmax(axis=1)
        # Something over the deck, such as a tower or a tree, hides its edge.
        before = np.arange(len(offsets)) < at[:, None]
        clear = gone.any(axis=1) & (trust[i] > 0) & ~(before & (rise > 3)).any(axis=1)
        clear &= offsets[at] < half + VERGE
        found[side, clear] = offsets[at[clear]] - .5 - THICK
        # A deck that is level up to a taller building ends in its wall. A tree or a stairwell can stand between.
        inside = np.zeros(rise.size, dtype=bool)
        inside[buildings.query(s.points(points.reshape(-1, 2)), predicate="within")[0]] = True
        inside = inside.reshape(rise.shape)
        wall = inside.argmax(axis=1)
        between = (np.arange(len(offsets)) < wall[:, None]) & (offsets >= half[:, None])
        level = (between & (abs(rise) < 1)).sum(axis=1) >= .75 * between.sum(axis=1)
        tall = rise[np.arange(len(i)), np.minimum(wall + 2, len(offsets) - 1)] > 2
        reached = inside.any(axis=1) & level & tall & (trust[i] > 0)
        reached &= (offsets[wall] >= half) & (offsets[wall] < half + VERGE + SPARE)
        found[side, reached] = offsets[wall[reached]] + .5
    # Where the survey shows no edge, use the nearest one that it shows on the same side of the same deck.
    points, facing = np.tile(net.xy[i], (2, 1)), np.concatenate(ahead)
    known, values = np.isfinite(found.ravel()), found.ravel()
    if known.any():
        near = cKDTree(points[known]).query_ball_point(points[~known], 60, return_sorted=True)
        for k, row in zip(np.flatnonzero(~known), near):
            row = np.flatnonzero(known)[row]
            row = row[facing[row] @ facing[k] > .8]
            if len(row):
                away = np.linalg.norm(points[row] - points[k], axis=1)
                values[k] = values[row[away.argmin()]]
    found = np.where(np.isfinite(values), values, np.tile(half, 2)).reshape(2, -1)
    ends = np.cumsum([len(piece) for piece in pieces])[:-1]
    return [[np.maximum(net.half[piece], median_filter(row, 15, mode="nearest")) for row in rows]
            for piece, rows in zip(pieces, np.split(found, ends, axis=1))]


def heights_at(points, lines):
    """Height at each point from the road centrelines near it, given as (samples, heights) pairs."""
    a = np.concatenate([xy[:-1] for xy, _ in lines])
    b = np.concatenate([xy[1:] for xy, _ in lines])
    za = np.concatenate([z[:-1] for _, z in lines])
    zb = np.concatenate([z[1:] for _, z in lines])
    away, k = cKDTree((a + b) / 2).query(points, k=min(16, len(a)))
    if k.ndim == 1:
        k = k[:, None]
    delta = b[k] - a[k]
    t = ((points[:, None] - a[k]) * delta).sum(axis=2) / np.maximum((delta**2).sum(axis=2), 1e-9)
    inside = np.clip(t, 0, 1)
    distance = ((a[k] + inside[..., None] * delta - points[:, None])**2).sum(axis=2)
    # Beyond its end, a line counts only where there is nothing else.
    weight = np.where(abs(t - inside) > 1e-6, 1e-3, 1) / (distance + .1)
    return (weight * (za[k] + inside * (zb[k] - za[k]))).sum(axis=1) / weight.sum(axis=1)


class Field:
    """Heights on the 1 m grid around an area, in the coordinates of the tiles."""
    def __init__(self, area, lines):
        x0, y0, x1, y1 = np.r_[np.floor(area.bounds[:2]) - 6, np.ceil(area.bounds[2:]) + 6].astype(int)
        self.corner = np.array([x0, y0])
        cols, rows = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        self.x, self.y = cols, rows
        near = s.contains_xy(area.buffer(5), cols, rows)
        grid = np.zeros(cols.shape)
        grid[near] = heights_at(np.column_stack((cols[near], rows[near])), lines)
        # Smooth without drawing in the empty cells outside.
        weight = gaussian_filter(near.astype(float), 1.5)
        smooth = gaussian_filter(grid, 1.5) / np.maximum(weight, 1e-9)
        nearest = distance_transform_edt(~near, return_distances=False, return_indices=True)
        self.grid = smooth[tuple(nearest)]

    def __call__(self, xy):
        x, y = np.moveaxis(np.asarray(xy) - self.corner, -1, 0)
        return map_coordinates(self.grid, (y - .5, x - .5), order=1, mode="nearest")


def share(joints, joint, reach):
    """How far the end of a deck runs to the left and right of a joint. Roads that end side by side share the end."""
    point, out, _, other = joint
    ends = np.array([-reach, reach])
    for near, way, _, to in joints:
        along, across = (near - point) @ out, (near - point) @ (out[::-1] * [-1, 1])
        if (to < 0) == (other < 0) and way @ out > .8 and abs(along) < 8 and abs(across) > 1:
            side = int(across > 0)
            ends[side] = min(ends[side], across / 2, key=abs)
    return ends


def lay_out(decks, layers, origin, heights, smoothed):
    """Settle the outline and heights of each deck in the coordinates of the tiles, and fit the ground to them."""
    def local(xy):
        return (np.asarray(xy) - origin) * [1, -1]

    for deck in decks:
        shapes = [p for kind, layer in deck.level.layers.items() for p in layer
                  if kind not in ("marking", "yellow_marking", "crossing")]
        area = s.union_all([deck.reach, *(p for p in shapes if p.area)], grid_size=.01)
        # Close gaps such as the one between a road and its pavement, and round off the steps in a survey edge.
        # Mitred corners can cut wedges out of a shape with many small bends.
        area = area.buffer(2.5, quad_segs=4).buffer(-2.5, quad_segs=4)
        ends = s.buffer([s.Point(point) for point, *_ in deck.joints], 14)
        area = area.buffer(-1, quad_segs=4).buffer(1, quad_segs=4).union(area.intersection(s.union_all(ends)))
        deck.area = s.transform(area, local).simplify(.05).buffer(0)
        deck.joints = [(local(point), out * [1, -1], half, other) for point, out, half, other in deck.joints]
        deck.lines = [(local(xy), z) for xy, z, *_ in deck.roads]
        # Only its own roads run on beyond a joint.
        own = s.transform(deck.run, local).buffer(.01)
        # Where a road beside it runs on a little further, that road keeps its side.
        last = []
        for joint in deck.joints:
            point, out, half, _ = joint
            left, right = share(deck.joints, joint, half + VERGE + SPARE)[:, None] * out[::-1] * [-1, 1]
            last.append(s.Polygon([point + left, point + right, point + right - out * 8, point + left - out * 8]))
        for i, (point, out, half, _) in enumerate(deck.joints):
            side = out[::-1] * [-1, 1] * max(half + VERGE + SPARE, 12)
            beyond = s.Polygon([point + side, point - side, point - side + out * 12, point + side + out * 12])
            spared = [last[j] for j, (near, way, *_) in enumerate(deck.joints)
                      if way @ out > .8 and 0 < (near - point) @ out < 8
                      and abs((near - point) @ side) > np.linalg.norm(side)]
            deck.area = polygonal(deck.area.difference(beyond.difference(s.union_all([own, *spared]))))
        # A mapped outline can run on along the ramp.
        roads = s.MultiLineString([xy for xy, _ in deck.lines]).buffer(.1)
        deck.area = s.union_all([part for part in s.get_parts(deck.area) if part.intersects(roads)])
        deck.field = Field(deck.area, deck.lines + [(local(xy), z) for xy, z in deck.beside if len(xy) > 1])
        # Space beside the road has the surface of the footways, or is a hard shoulder where hardly anyone walks.
        walks = {kind: s.area(deck.level.layers[kind]).sum()
                 for kind in ("pavement", "asphalt_path", "setts", "cobbles")}
        deck.fill = max(walks, key=walks.get) if sum(walks.values()) > .05 * deck.area.area else "road"
        if deck.rail:
            deck.fill = "ballast"

        # A street that turns off at the end of the deck keeps its own ground.
        lanes = [s.LineString(xy).buffer(half, cap_style="flat") for (xy, _), (_, _, half, _) in
                 zip(deck.lines, deck.roads)]
        streets = []
        for xy, z, half, _ in deck.ramps:
            xy = local(xy)
            on = s.contains_xy(deck.area, *xy.T)
            if on.any() and np.median(abs(deck.field(xy[on]) - z[on])) < 1.5:
                streets.append(s.LineString(xy).buffer(half, cap_style="flat"))
        deck.area = polygonal(deck.area.difference(s.union_all(streets).difference(s.union_all(lanes))))

    for i, deck in enumerate(decks):
        deck.mouths = []
        for joint in deck.joints:
            point, out, half, _ = joint
            across, wide = out[::-1] * [-1, 1], half + VERGE
            line = s.LineString(point + share(deck.joints, joint, wide + SPARE)[:, None] * across)
            parts = [part for part in s.get_parts(line.intersection(deck.area.buffer(.5))) if not part.is_empty]
            line = min(parts, key=lambda part: part.distance(s.Point(point)), default=line)
            # The whole deck opens, unless it runs on far to one side.
            ends = (s.get_coordinates(line)[[0, -1]] - point) @ across
            ends = np.where(abs(ends) < wide + SPARE - .1, ends, np.sign(ends) * wide)
            deck.mouths.append(s.LineString(point + ends[:, None] * across))
        # Two roads that share the end can stop some metres apart. The mouth follows the step between them.
        for (k, a), (m, b) in combinations(enumerate(deck.joints), 2):
            mine, other = (s.get_coordinates(deck.mouths[n]) for n in (k, m))
            away = np.linalg.norm(mine[[0, -1], None] - other[None, [0, -1]], axis=2)
            end, near = np.unravel_index(away.argmin(), away.shape)
            step = other[-near] - mine[-end]
            if ((a[3] < 0) == (b[3] < 0) and a[1] @ b[1] > .8 and .1 < away.min() < 8
                    and abs(step @ a[1]) > .8 * away.min()):
                deck.mouths[k] = s.LineString([other[-near], *mine] if end == 0 else [*mine, other[-near]])
                # The edge of the deck can lie a little beside it.
                deck.steps.append(s.LineString([mine[-end], other[-near]]).buffer(.7))
        for (point, _, _, other) in deck.joints:
            if 0 <= other < i:
                deck.area = deck.area.difference(decks[other].area.intersection(s.Point(point).buffer(20)))
        # Decks side by side keep to their own roads.
        for other in decks:
            if other is not deck and other.layer == deck.layer and other.area.intersects(deck.area):
                roads = [s.LineString(xy).buffer(half + THICK, cap_style="flat")
                         for (xy, _), (_, _, half, _) in zip(other.lines, other.roads)]
                mine = [s.LineString(xy).buffer(half, cap_style="flat")
                        for (xy, _), (_, _, half, _) in zip(deck.lines, deck.roads)]
                # The first deck takes the ground that both reach.
                taken = s.union_all(roads if decks.index(other) > i else [*roads, other.area])
                deck.area = deck.area.difference(taken.difference(s.union_all(mine)))
        deck.area = without_hairlines(deck.area)
    # Close the slits between decks at the same height.
    for i, deck in enumerate(decks):
        for other in decks[i + 1:]:
            if other.area.dwithin(deck.area, .8):
                both = deck.area.union(other.area)
                for slit in s.get_parts(polygonal(both.buffer(.4, quad_segs=2).buffer(-.4, quad_segs=2).difference(both))):
                    xy = s.get_coordinates(slit)
                    if not slit.buffer(-.01).is_empty and slit.intersects(deck.area.buffer(.05)) and abs(deck.field(xy) - other.field(xy)).max() < .3:
                        deck.area = joined(deck.area, slit.buffer(.01))
    # Pave the wedge where a slip road leaves its main road.
    for i, deck in enumerate(decks):
        for (point, _, _, other) in deck.joints:
            if other > i:
                both = deck.area.union(decks[other].area)
                wedge = both.buffer(2.5, quad_segs=4).buffer(-2.5, quad_segs=4).difference(both)
                wedge = polygonal(wedge.intersection(s.Point(point).buffer(20)))
                deck.area = joined(deck.area, wedge)
        deck.area = without_hairlines(deck.area)
    # A station model brings its own floor, and our viaduct has no wall where it meets that.
    built = s.transform(s.union_all([area for area, *_ in halls()]), local)
    for deck in decks:
        if deck.rail and deck.area.intersects(built):
            # A track can meet the floor at an angle, so let its bed run on into the station before the cut.
            lanes = [s.LineString(xy).buffer(half + WALKWAY, cap_style="square") for (xy, _), (_, _, half, _) in
                     zip(deck.lines, deck.roads) if built.dwithin(s.multipoints(xy[[0, -1]]), .1)]
            whole = joined(deck.area, s.union_all(lanes)).buffer(2.5, quad_segs=4).buffer(-2.5, quad_segs=4)
            deck.area = without_hairlines(whole.difference(built))
            deck.openings.append(built.buffer(.5))
    settle(decks)
    for deck in decks:
        deck.lanes = [(local(xy), half) for xy, _, half, _ in deck.ramps if len(xy) > 1]
        # tracks.py lays the beds of the railways, and leaves the streets beside them alone.
        if not deck.rail:
            raise_streets(deck, local, heights, smoothed)
    # The end of a viaduct leaves the streets beside it alone.
    streets = s.STRtree([s.transform(p, local) for kind in PAVED for p in layers[kind]])
    for deck in decks:
        fit_ground(deck, heights, smoothed, streets if deck.rail else None)
        # Run the surfaces of the deck a little way onto the ground, or a hairline of soil can show at the joint.
        for mouth, (*_, other) in zip(deck.mouths, deck.joints):
            if other < 0:
                zone = s.transform(mouth.buffer(.3, cap_style="flat"), lambda xy: xy * [1, -1] + origin)
                for kind in ("road", "paved_road", "sett_road", "cycleway", "pavement", "asphalt_path"):
                    layers[kind].extend(p.intersection(zone) for p in deck.level.layers[kind] if p.intersects(zone))


def settle(decks):
    """Let two decks meet at one height where only a few centimetres part them, such as at the end of a slip road."""
    shifts = [np.zeros(deck.field.grid.shape) for deck in decks]
    for (i, deck), (j, other) in combinations(enumerate(decks), 2):
        if deck.layer != other.layer or not deck.area.dwithin(other.area, .5):
            continue
        for k, mine, beside in ((i, deck, other), (j, other, deck)):
            field = mine.field
            near = s.contains_xy(beside.area.buffer(BLEND), field.x, field.y)
            xy = np.column_stack((field.x[near], field.y[near]))
            # The height of the other deck counts at its nearest point, and less with every metre from it.
            away = s.distance(s.points(xy), beside.area)
            step = beside.field(xy) - field.grid[near]
            shifts[k][near] += step / 2 * (1 - away / BLEND) * np.clip((MEET - abs(step)) / MEET * 2, 0, 1)
    for deck, shift in zip(decks, shifts):
        deck.field.grid = deck.field.grid + shift


def fit_ground(deck, heights, smoothed, streets=None):
    """Bring the ground up to the deck where they meet, and keep it below the deck everywhere else. streets is an
    STRtree of what does not come up."""
    field = deck.field
    rows, cols = (field.corner[1], field.corner[1] + field.grid.shape[0]), (field.corner[0], field.corner[0] + field.grid.shape[1])
    ends = s.union_all([mouth for mouth, (*_, other) in zip(deck.mouths, deck.joints) if other < 0])
    points = s.points(field.x, field.y)
    front = s.contains_xy(ends.buffer(2.5, cap_style="flat"), field.x, field.y)
    away = s.distance(points, ends) if not ends.is_empty else np.full(points.shape, np.inf)
    lanes = s.union_all([s.LineString(xy).buffer(half + .5) for xy, half in deck.lanes])
    ahead = s.contains_xy(ends.buffer(AWAY, cap_style="flat"), field.x, field.y) & ~s.contains_xy(lanes, field.x, field.y)
    # Nothing beside the deck stands above it either, but leave the street at its end alone.
    under = s.contains_xy(deck.area, field.x, field.y)
    if streets is not None:
        paved = streets.query(points.ravel(), predicate="dwithin", distance=1.2)[0]
        front.flat[paved] = ahead.flat[paved] = False
    beside = s.contains_xy(deck.area.buffer(1), field.x, field.y) & ~under & (away > 3.5)
    limit = field.grid - np.where(beside, 0, np.clip(away - .8, 0, 1))
    under |= beside
    grids = []
    for grid in (heights, smoothed):
        y, x = np.clip(rows, 0, grid.shape[0]), np.clip(cols, 0, grid.shape[1])
        inner = (slice(y[0] - rows[0], y[1] - rows[0]), slice(x[0] - cols[0], x[1] - cols[0]))
        grids.append((grid[y[0]:y[1], x[0]:x[1]], inner))
    for ground, inner in grids:
        low = under[inner] & (away[inner] > .8)
        ground[low] = np.minimum(ground[low], limit[inner][low])
    for ground, inner in grids:
        # Meet the deck exactly at the joint, but only in front of it.
        meet = front[inner] & (~under[inner] | (away[inner] <= .8))
        ground[meet] = field.grid[inner][meet]
        # Beside the street at its end, the ground falls away from the deck over a few metres and not in one step.
        fade = np.clip((AWAY - away[inner]) / (AWAY - 2.5), 0, 1) * (ahead[inner] & ~under[inner] & ~meet)
        ground += fade * np.clip(field.grid[inner] - ground, 0, 1)


def raise_streets(deck, local, heights, smoothed):
    """Bring the ground under the streets at the ends of a deck to their solved heights, fading out along them and
    to their sides."""
    if not deck.ramps:
        return
    lines = [(local(xy), z) for xy, z, *_ in deck.ramps]
    ends = [local(end) for *_, end in deck.ramps]
    reach = s.union_all([s.LineString(xy).buffer(half + 7).intersection(s.Point(end).buffer(REACH))
                         for (xy, _), (_, _, half, _), end in zip(lines, deck.ramps, ends)])
    x0, y0, x1, y1 = np.r_[np.floor(reach.bounds)].astype(int)
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1 + 1, heights.shape[1]), min(y1 + 1, heights.shape[0])
    if x1 <= x0 or y1 <= y0:
        return
    cols, rows = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
    points, weight = s.points(cols, rows), np.zeros(cols.shape)
    for (xy, _), (_, _, half, _), end in zip(lines, deck.ramps, ends):
        side = np.clip((half + 7 - s.distance(points, s.LineString(xy))) / 5, 0, 1)
        along = np.clip((REACH - np.hypot(cols - end[0], rows - end[1])) / 15, 0, 1)
        weight = np.maximum(weight, side * along)
    on = weight > 0
    level = heights_at(np.column_stack((cols[on], rows[on])), lines)
    # The deck decides the ground below itself, but not that of a street which passes well under it.
    own = s.contains_xy(deck.area, cols[on], rows[on])
    weight[on] *= ~own | (level < deck.field(np.column_stack((cols[on], rows[on]))) - ROOM)
    for grid in (heights, smoothed):
        ground = grid[y0:y1, x0:x1]
        ground[on] += weight[on] * (level - ground[on])


def quads(a, b, low, high):
    """Upright faces from a to b, in the corner order that the viewer reads as a wall."""
    def corner(xy, z):
        return np.column_stack((xy, z))
    p, q, r, t = corner(a, low[0]), corner(b, low[1]), corner(b, high[1]), corner(a, high[0])
    return np.stack([p, q, r, p, r, t], axis=1)


def structure(deck, decks, ground, below):
    """Faces of the walls, their tops and the piers of one deck, as two triangles of three corners each.
    ground samples the terrain, and below is an STRtree of what a pier has to miss."""
    field, faces = deck.field, []
    # A viaduct can lie wholly in a station model.
    if deck.area.is_empty:
        return np.empty((0, 6, 3))
    openings = [mouth.buffer(.05, cap_style="flat") for mouth, (*_, other) in zip(deck.mouths, deck.joints) if other < 0]
    abutments = s.union_all([mouth.buffer(ABUTMENT, cap_style="flat") for mouth, (*_, other) in
                             zip(deck.mouths, deck.joints) if other < 0])
    for (point, out, _, other), mouth in zip(deck.joints, deck.mouths):
        if other < 0:
            back = s.transform(mouth, lambda xy: xy - out * ABUTMENT).intersection(deck.area)
            for line in s.get_parts(back.difference(deck.bare)):
                if line.geom_type == "LineString":
                    xy = s.get_coordinates(s.segmentize(line, 2))
                    low, high = np.minimum(ground(xy) - .5, field(xy) - DEPTH), field(xy) - DEPTH
                    faces.append(quads(xy[:-1], xy[1:], (low[:-1], low[1:]), (high[:-1], high[1:])))
    openings = s.union_all([*openings, *deck.openings, *deck.steps, deck.walled])
    rim = s.line_merge(deck.area.boundary.difference(openings))
    for line in s.get_parts(rim):
        if line.geom_type != "LineString" or line.length < .2:
            continue
        inner = s.get_coordinates(s.segmentize(line, 1))
        closed = np.array_equal(inner[0], inner[-1])
        # Go round with the deck on one side, so that every face points away from the wall.
        beside = np.diff(inner, axis=0)[:, ::-1] * [1, -1]
        beside *= .05 / np.linalg.norm(beside, axis=1, keepdims=True)
        if s.contains_xy(deck.area, *((inner[:-1] + inner[1:]) / 2 + beside).T).mean() > .5:
            inner = inner[::-1]
        step = np.diff(inner, axis=0)
        side = step[:, ::-1] * [1, -1] / np.linalg.norm(step, axis=1, keepdims=True)
        before, after = (side[-1:] if closed else side[:1]), (side[:1] if closed else side[-1:])
        corner = np.concatenate([before, side]) + np.concatenate([side, after])
        corner /= np.maximum((corner**2).sum(axis=1, keepdims=True) / 2, .5)
        outer = inner + THICK * corner
        z = field(inner)
        # No wall stands between two decks at the same height.
        apart = np.ones(len(inner) - 1, dtype=bool)
        middle = (inner[:-1] + inner[1:]) / 2 + .1 * side
        for other in decks:
            if other is not deck:
                on = s.dwithin(s.points(middle), other.area, .15)
                apart[on] &= abs(other.field(middle[on]) - field(middle[on])) > .2
            # Nor does one stand on a road, where a road runs on from deck to deck.
            on = np.zeros(len(middle), dtype=bool)
            for (xy, _), (_, _, half, _) in zip(other.lines, other.roads):
                on |= s.dwithin(s.points(middle), s.LineString(xy), half - .5)
            apart[on] &= abs(other.field(middle[on]) - field(middle[on])) > 1
        # Where the ground beside it is at the level of the road, a deck has an edge but no wall.
        away = (outer - inner) / np.linalg.norm(outer - inner, axis=1, keepdims=True)
        beyond = inner + 2 * away
        drop = z - np.minimum(ground(beyond), ground(inner + 1.2 * away))
        street = np.zeros(len(inner), dtype=bool)
        street[below.query(s.points(beyond), predicate="within")[0]] = True
        rail = np.where(drop > np.where(street, 1, .4), LOW if deck.rail else PARAPET, 0)
        # At its ends a deck stands on solid sides.
        solid = (z - ground(outer) < 1.5) | s.dwithin(s.points(outer), abutments, 1)
        foot = np.where(solid, np.minimum(ground(outer) - .5, z - DEPTH), z - DEPTH)
        spans = [(row[:-1], row[1:]) for row in (z, z + rail, foot)]
        faces.append(quads(inner[:-1], inner[1:], spans[0], spans[1])[apart & (rail[:-1] + rail[1:] > 0)])
        faces.append(quads(outer[1:], outer[:-1], spans[2][::-1], spans[1][::-1])[apart])
        for high, (a, b) in ((True, (inner, outer)), (False, (outer, inner))):
            level = z + rail if high else z - DEPTH
            p, q = np.column_stack((a, level)), np.column_stack((b, level))
            faces.append(np.stack([p[:-1], p[1:], q[1:], p[:-1], q[1:], q[:-1]], axis=1)[apart])
        # Close the ends of each stretch of wall.
        ends = np.flatnonzero(np.diff(np.r_[closed and apart[-1], apart, closed and apart[0]].astype(int)))
        faces.append(quads(inner[ends], outer[ends], (foot[ends],) * 2, (z[ends] + rail[ends],) * 2))
    faces.extend(piers(deck, ground, below))
    return np.concatenate(faces) if faces else np.empty((0, 6, 3))


def piers(deck, ground, below):
    """Plain walls across the deck every 25 m, moved or left out where a road, a railway or a building is below."""
    placed = []
    for xy, z, half, _ in sorted(((s.LineString(xy), z, half, _) for (xy, z), (*_, half, _) in
                                  zip(deck.lines, deck.roads)), key=lambda row: -row[0].length):
        for middle in np.arange(12.5, xy.length, 25):
            for shift in (0, 3, -3, 6, -6, 9, -9):
                at = middle + shift
                if not 3 < at < xy.length - 3:
                    continue
                p, q = (np.array(xy.interpolate(at + d).coords[0]) for d in (-.5, .5))
                out = (q - p)[::-1] * [-1, 1]
                centre = (p + q) / 2
                across = s.LineString([centre - out * 30, centre + out * 30]).intersection(deck.area)
                across = min(s.get_parts(across), key=lambda part: part.distance(s.Point(centre)), default=None)
                if across is None or across.length < 3:
                    continue
                post = across.interpolate(across.length / 2).coords[0]
                width = min(across.length - 1.5, .7 * across.length)
                wall = s.LineString([post - out * width / 2, post + out * width / 2]).buffer(.5, cap_style="flat")
                corners = s.get_coordinates(s.normalize(wall).exterior)
                top, foot = deck.field(corners) - DEPTH, ground(corners) - 1
                if (top - foot).min() < 3 or below.query(wall, predicate="dwithin", distance=1).size:
                    continue
                if any(wall.distance(other) < 12 for other in placed):
                    break
                placed.append(wall)
                if not wall.intersects(deck.bare):
                    yield quads(corners[:-1], corners[1:], (foot[:-1], foot[1:]), (top[:-1], top[1:]))
                break
