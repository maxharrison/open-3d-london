"""Construction sites: which kind each one is, and what stands on it. overrides/docs/SITES.md has the design."""

import re
import subprocess
import zlib
from datetime import date

import numpy as np
import shapely as s

from building_styles import number
from decks import polygonal
from levels import level
from profiles import ROADS, way_width
from scenery import cover, features

# Metres that stay clear beside a building and beside the edge of a street or path.
WALL, KERB = 3, 1.5
# The least free area that can be built on, the most of an infill, and the share of a site that is still open.
LEAST, INFILL, OPEN = 60, 900, .35
WORKS = re.compile(r"\bHS2\b|high speed|tideway|crossrail|network rail|transport for london|\btfl\b|underground|"
                   r"thames water|sewer|substation|station (site|box|works|upgrade)|old oak common", re.I)
TRACKS = re.compile(r"widening|road|rail|railway|HS2.*", re.I)


def free_area(site, buildings, streets):
    """What is left of a site beside its buildings and streets, both as trees of shapes that already have their
    margins. Small scraps are left out."""
    taken = [tree.geometries[i] for tree in (buildings, streets) for i in tree.query(site, predicate="intersects")]
    parts = s.get_parts(polygonal(site.difference(s.union_all(taken))))
    return parts[s.area(parts) >= LEAST]


def sort(tags, site, parts):
    """The kind of a site: works, built, small, infill or open, for one or several buildings."""
    words = " ".join(tags.get(key, "") for key in ("name", "operator", "description", "website"))
    if WORKS.search(words) or TRACKS.fullmatch(tags.get("construction", "")):
        return "works"
    if s.area(parts).sum() < OPEN * site.area:
        return "built"
    if not len(parts) or max(parts, key=s.area).buffer(-3).is_empty:
        return "small"
    return "infill" if s.area(parts).max() < INFILL else "open"


def margins(buildings, ways):
    """The trees for free_area, from the tags and shapes of the buildings and the ways."""
    walls = [shape.buffer(WALL) for tags, shape in buildings
             if tags.get("building") not in (None, "no", "construction") and tags.get("location") != "underground"]
    streets = [line.buffer((way_width(tags) or 2) / 2 + KERB, cap_style="flat") for tags, line in ways
               if tags.get("tunnel", "no") == "no" and tags.get("bridge", "no") == "no" and level(tags) == 0
               and tags.get("indoor", "no") == "no"]
    return s.STRtree(walls), s.STRtree(streets)


def ashore(shape, waters):
    """The part of a site that is not on water."""
    wet = waters.geometries[waters.query(shape, predicate="intersects")]
    return polygonal(shape.difference(s.union_all(s.buffer(wet, 0))) if len(wet) else shape)


def sites(areas, buildings, ways, waters):
    """Yield the tags, outline, kind and free parts of each site. The part of a site on water is left out."""
    trees = margins(buildings, ways)
    waters = s.STRtree(waters)
    found = [(tags, site) for tags, shape in areas if tags.get("landuse") == "construction"
             for site in s.get_parts(ashore(shape.buffer(0), waters)) if site.area >= 1]
    # Some sites are mapped twice, as a whole and in parts. The largest outline counts.
    found.sort(key=lambda row: (-round(row[1].area, 1), element(row[0])))
    tree = s.STRtree([site for _, site in found])
    for i, (tags, site) in enumerate(found):
        larger = tree.query(site, predicate="intersects")
        if not any(k < i and found[k][1].intersection(site).area > .5 * site.area for k in larger):
            parts = free_area(site, *trees)
            yield tags, site, sort(tags, site, parts), parts


FLOOR = 3.5
# The edge of a site and of a plot that stays clear, the way between two plots, and the largest and least plot.
MARGIN, SIDE, GAP, PLOT, SQUARE, SMALL = 4, 2, 8, 2600, 50, 150
# A building is at least twice this wide, and has no corner thinner than twice the second.
SLIM, POINTED = 4, 2.5
# How much of its plot a building takes where no plot is left for the yard.
SHARE = .64
STAGES = 1, 2, 3, 4, 5
WEIGHTS = .2, .15, .25, .25, .15
PIT, INSIDE = 4, 3
# The ground is level up to LEVEL metres from a building, and blends into the land up to AROUND. It does so over EASE
# metres from the edge of the site.
LEVEL, AROUND, EASE = 2, 6, 2
GATE, REACH = 8, 15
CABINS, DIGGER, LORRY, MATERIALS, HEAP = range(5)
CRANES, SPREAD, ABOVE = 4, 38, 10
# A crane has sections: the lowest part and the length of each more, for its mast and for its jib.
MAST, JIB = (3.5, 3), (2.6, 4)
LOOKS = {"flats": {"building": "apartments", "building:levels": "8"}, "office": {"building": "office"},
         "glass": {"building": "office", "building:material": "glass"}}


class Seed:
    """Numbers from the ID of a site, the same in every build."""
    def __init__(self, key):
        self.key = key

    def __call__(self, what):
        return zlib.crc32(f"{self.key} {what}".encode()) / 2**32

    def between(self, what, low, high):
        return low + (high - low) * self(what)


def boxed(shape):
    """The corner, the two directions and the two lengths of the box round a shape, the longer one first."""
    corners = s.get_coordinates(s.oriented_envelope(shape))[:4]
    a, b = corners[1] - corners[0], corners[3] - corners[0]
    sizes = np.linalg.norm(a), np.linalg.norm(b)
    if sizes[0] < sizes[1]:
        a, b, sizes = b, a, sizes[::-1]
    return corners[0], a / sizes[0], b / sizes[1], *sizes


def largest(shape):
    return max(s.get_parts(polygonal(shape)), key=s.area, default=s.Polygon())


def sturdy(shape):
    """The part of a plot that a building can fill, without thin tails. It is empty where the plot is too narrow."""
    body = largest(shape.buffer(-POINTED, join_style="mitre").buffer(POINTED, join_style="mitre").intersection(shape))
    return s.Polygon() if body.buffer(-SLIM).is_empty else body


def cut(shape, start, end):
    """The part of a shape between two shares of its longer side."""
    corner, along, across, long, short = boxed(shape)
    at = [corner + along * long * share for share in (start, end)]
    return polygonal(shape.intersection(s.Polygon([at[0] - across, at[1] - across, at[1] + across * (short + 1),
                                                   at[0] + across * (short + 1)])))


def plots(shape, seed, name="plot"):
    """Split the space of a site across its longer side until every plot is small enough."""
    shape = largest(shape)
    if shape.area < SMALL:
        return []
    *_, long, short = boxed(shape)
    if shape.area < PLOT or long < SQUARE:
        return [shape]
    middle, half = seed.between(name, .44, .56), GAP / 2 / long
    return [plot for i, part in enumerate((cut(shape, 0, middle - half), cut(shape, middle + half, 1)))
            for plot in plots(part, seed, f"{name}{i}")]


def find_gate(site, roads, walls):
    """The middle of the gate and the direction along it, on the longest side that faces a road."""
    ring = s.get_coordinates(site.simplify(1).exterior)
    best = None
    for a, b in zip(ring, ring[1:]):
        middle, length = (a + b) / 2, np.linalg.norm(b - a)
        if length < GATE + 1 or walls.query(s.Point(middle), predicate="dwithin", distance=1).size:
            continue
        if roads.query(s.Point(middle), predicate="dwithin", distance=REACH).size and (not best or length > best[0]):
            best = length, middle, (b - a) / length
    return best and best[1:]


def first_stage(tags, seed):
    """The stage of a site by its mapped opening date, or None."""
    opening = re.match(r"(\d{4})(?:-(\d\d))?", tags.get("opening_date", ""))
    if not opening:
        return None
    then = date(int(opening[1]), int(opening[2] or 7), 1)
    text = subprocess.run(["osmium", "fileinfo", "-g", "header.option.timestamp", "data/raw/london.osm.pbf"],
                          capture_output=True, text=True, check=True).stdout
    years = (then - date.fromisoformat(text[:10])).days / 365
    return 1 if years > 3 else 2 if years > 2 else 3 if years > 1 else 4 if years > 0 else 5


def mapped_floors(tags):
    return number(tags.get("building:levels")) or number(tags.get("construction:levels")) or (
        number(tags.get("height")) / FLOOR)


def choose_floors(tags, footprint, site, around, seed, name):
    """How many floors a building gets. around has the outlines and heights of the finished buildings near it."""
    if mapped := mapped_floors(tags):
        return max(1, round(mapped))
    shapes, heights = around
    near = [heights[i] for i in shapes.query(footprint, predicate="dwithin", distance=100)]
    if site.area >= 2000 and any(heights[i] >= 60 for i in shapes.query(site, predicate="dwithin", distance=150)):
        if seed(f"{name} tower") < 1 / 3:
            return round(seed.between(f"{name} floors", 18, 35))
    usual = float(np.median(near)) if near else 4 * FLOOR
    least = 3 if usual <= 3 * FLOOR else 4
    return int(np.clip(round(usual * seed.between(f"{name} floors", .9, 1.3) / FLOOR), least, 14))


def core_of(footprint, seed, name):
    """The outline of the concrete core, in the middle of a building."""
    corner, along, across, long, short = boxed(footprint)
    middle = s.get_coordinates(footprint.centroid if footprint.contains(footprint.centroid)
                               else footprint.representative_point())[0]
    a, b = along * np.clip(.32 * long, 5, 10) / 2, across * np.clip(.26 * short, 5, 10) / 2
    core = s.Polygon([middle - a - b, middle + a - b, middle + a + b, middle - a + b])
    return core if footprint.contains(core) else largest(core.intersection(footprint.buffer(-.5)))


def spread(area, count, apart, seed, name, taken):
    """Points in an area that keep apart from each other and from those already taken."""
    found = []
    if area.is_empty:
        return found
    x0, y0, x1, y1 = area.bounds
    for k in range(count * 12):
        if len(found) == count:
            break
        xy = np.array([seed.between(f"{name} x{k}", x0, x1), seed.between(f"{name} y{k}", y0, y1)])
        if s.contains_xy(area, *xy) and all(np.hypot(*(xy - other)) > apart for other in taken):
            found.append(xy)
            taken.append(xy)
    return found


def closed(line, houses):
    """A hoarding that runs up to the walls beside its ends, so that nobody can walk past it."""
    def wall(end):
        gap = s.shortest_line(s.Point(end), houses)
        return s.get_coordinates(gap)[1:] if gap and gap.length < 1.5 else np.empty((0, 2))
    xy = s.get_coordinates(line)
    return line if line.is_closed else s.LineString(np.concatenate([wall(xy[0]), xy, wall(xy[-1])]))


def plan(tags, site, kind, parts, key, around, walls, roads, mapped):
    """What stands on one site, in British National Grid: hoardings, gate, buildings, cranes and props. Heights are
    added later. mapped has the outlines and tags of the buildings that OSM marks as under construction there."""
    seed = Seed(key)
    gate = find_gate(site, roads, walls)
    outline = s.union_all(parts).buffer(.01) if kind == "built" else site
    houses = s.union_all(walls.geometries[walls.query(outline, predicate="dwithin", distance=1)])
    fence = outline.buffer(-.4).boundary.difference(houses.buffer(1))
    if gate:
        fence = fence.difference(s.Point(gate[0]).buffer(GATE / 2 + .5))
    lines = [closed(line, houses) for line in s.get_parts(s.line_merge(fence)) if line.length > 2]
    result = {"fence": lines, "gate": gate,
              "buildings": [], "cranes": [], "props": []}
    if kind == "built" or not len(parts):
        return result
    parts = sorted(parts, key=s.area, reverse=True)
    free = parts[0]
    _, along, *_ = boxed(free)
    taken, yard, spots = [], s.Polygon(), []
    if kind == "infill":
        beside = walls.geometries[walls.query(free, predicate="dwithin", distance=WALL + .5)]
        open_edge = free.boundary.difference(s.union_all(beside).buffer(WALL + .5))
        spots = [sturdy(free.difference(open_edge.buffer(1)))]
    elif kind == "open":
        spots = [plot for i, part in enumerate(parts) for plot in plots(part.buffer(-MARGIN), seed, f"plot{i or ''}")]
        door = s.Point(gate[0]) if gate else free.representative_point()
        if len(spots) >= 3:
            yard = min(spots, key=door.distance)
            spots = [plot for plot in spots if plot is not yard]
        else:
            built = []
            for plot in spots:
                ends = cut(plot, 0, SHARE), cut(plot, 1 - SHARE, 1)
                far = max(range(2), key=lambda i: ends[i].centroid.distance(door))
                built.append(largest(ends[far]))
                yard = yard.union(plot.difference(ends[far].buffer(2)))
            spots = built
        spots = [sturdy(plot.buffer(-SIDE).simplify(1)) for plot in spots]
    if kind in ("infill", "open") and mapped:
        # A mapped outline stands in place of the invented ones that it touches.
        shapes = [shape for shape, _ in mapped]
        spots = [plot for plot in spots if not any(plot.intersects(shape) for shape in shapes)] + shapes
    own = {shape.wkb: values for shape, values in mapped}
    spots = [spot for spot in spots if spot.area > LEAST / 2]
    # Phases run from one end of a site to the other.
    spots.sort(key=lambda spot: float(s.get_coordinates(spot.centroid)[0] @ along))
    if seed("turn") < .5:
        spots.reverse()
    wanted = [int(value) for value in tags.get("map:site:stage", "").split(";") if value.strip() in "12345" and value]
    storeys = [int(value) for value in tags.get("map:site:floors", "").split(";") if value.strip().isdigit()]
    # All stages show on the largest sites too.
    start, step = first_stage(tags, seed), max(1 + (seed("phase") < .5), -(-len(spots) // len(STAGES)))
    if start is None:
        start = STAGES[int(np.searchsorted(np.cumsum(WEIGHTS), seed("stage")).clip(0, 4))]
        if len(spots) > 2:
            start = max(start, 3 + (seed("late") < .6) + (len(spots) > 6))
    for n, footprint in enumerate(spots):
        name, values = f"building {n}", tags | own.get(footprint.wkb, {})
        stage = wanted[min(n, len(wanted) - 1)] if wanted else max(1, min(start, 5) - n // step)
        known = values if footprint.wkb in own or len(spots) == 1 else {}
        floors = storeys[min(n, len(storeys) - 1)] if storeys else choose_floors(
            known, footprint, site, around, seed, name)
        if kind == "infill" and not storeys and footprint.wkb not in own and not mapped_floors(known):
            shapes, heights = around
            beside = shapes.query(footprint, predicate="dwithin", distance=WALL + 1)
            tallest = max((heights[i] for i in beside), default=0)
            floors = min(floors, int(tallest / FLOOR) + 1) if tallest else floors
        built, clad = {3: (max(1, round(seed.between(f"{name} built", .35, .85) * floors)), 0),
                       4: (floors, max(1, round(seed.between(f"{name} clad", .35, .75) * floors))),
                       5: (floors, floors)}.get(stage, (0, 0))
        if stage == 1:
            # A road can run through a mapped building.
            through = roads.geometries[roads.query(footprint, predicate="intersects")]
            pit = largest(footprint.buffer(-INSIDE).difference(s.union_all(s.buffer(through, INSIDE + 2))))
            close = kind == "infill" and walls.query(footprint, predicate="dwithin", distance=2).size
            if pit.area < LEAST or close:
                yard = yard.union(footprint)
                continue
            footprint, core = pit, s.Polygon()
            for i, xy in enumerate(spread(pit.buffer(-4), 1 + (pit.area > 600), 8, seed, f"{name} digger", taken)):
                result["props"].append((DIGGER, xy, seed(f"{name} turn {i}") * 2 * np.pi))
            for xy in spread(pit.buffer(-4.5), 1, 7, seed, f"{name} heap", taken):
                result["props"].append((HEAP, xy, 0))
        else:
            core = core_of(footprint, seed, name)
        look = "glass" if floors >= 18 else "office" if seed(f"{name} use") < .4 else "flats"
        result["buildings"].append((footprint, core, stage, floors, built, clad, look,
                                    zlib.crc32(f"{key} {n}".encode())))
    # The tallest buildings get the cranes, clear of all others.
    outlines = [row[0] for row in result["buildings"]]
    for footprint, _, stage, floors, *_, own_seed in sorted(result["buildings"], key=lambda row: -row[3]):
        if not 2 <= stage <= 4 or len(result["cranes"]) == CRANES:
            continue
        name, ring = f"crane {own_seed}", footprint.buffer(3.5).exterior
        places = [np.array(ring.interpolate((seed(name) + t / 16) % 1, normalized=True).coords[0]) for t in range(16)]
        xy = next((xy for xy in places if s.contains_xy(site.buffer(-1), *xy)
                   and s.distance(outlines, s.Point(xy)).min() > 2.5
                   and all(np.hypot(*(xy - crane[0])) >= SPREAD for crane in result["cranes"])), None)
        if xy is None:
            continue
        shapes, heights = around
        least = floors * FLOOR + ABOVE + 4 * len(result["cranes"])
        height = MAST[0] + MAST[1] * int(np.ceil((least - MAST[0]) / MAST[1]))
        jib = JIB[0] + JIB[1] * int(seed.between(f"{name} jib", 7, 12))
        blocked = [shapes.geometries[i].centroid for i in shapes.query(
            s.Point(xy), predicate="dwithin", distance=jib) if heights[i] > height - 2]
        angle = seed(f"{name} angle") * 2 * np.pi
        if blocked:
            way = xy - np.mean([s.get_coordinates(point)[0] for point in blocked], axis=0)
            # Angles count towards the south, as in the tiles.
            angle, jib = float(np.arctan2(-way[1], way[0]) % (2 * np.pi)), JIB[0] + JIB[1] * 6
        result["cranes"].append((xy, height, jib, angle, int(seed(f"{name} colour") * 4)))
        taken.append(xy)
    if kind in ("works", "small"):
        yard = s.union_all(parts).buffer(-3)
    yard = polygonal(yard.difference(s.union_all([row[0].buffer(2) for row in result["buildings"]])))
    turn = float(np.arctan2(-along[1], along[0]))
    room = max(1, min(40, int(yard.area / 400)))
    counts = [(LORRY, 1 + (seed("lorries") < .5)), (CABINS, 1 + (yard.area > 900)),
              (MATERIALS, 14 if site.area > 10000 else 5)]
    if kind == "works":
        counts = [(DIGGER, 1 + int(seed("diggers") * 3)), (CABINS, 1 + room // 10), (LORRY, 1 + room // 8),
                  (MATERIALS, room)]
    elif kind == "small":
        counts = [(MATERIALS, 3)]
    for what, count in counts:
        inner = yard.buffer(-4 if what in (CABINS, LORRY) else -2)
        for i, xy in enumerate(spread(inner, min(count, room * 2), 9 if what in (CABINS, LORRY) else 5, seed,
                                      f"prop {what}", taken)):
            angle = turn + (seed(f"side {what} {i}") < .5) * np.pi
            if what != CABINS:
                angle += (seed(f"turn {what} {i}") - .5) * .5
            result["props"].append((what, xy, angle % (2 * np.pi)))
    return result


def element(tags):
    return f"way/{tags['osm_way_id']}" if tags.get("osm_way_id") else f"relation/{tags['osm_id']}"


def invent(outlines, modelled, paved, origin, terrain, ground):
    """What stands on the construction sites. outlines are the rows of the finished buildings, and modelled has the IDs
    of those with a model. paved has the shapes of the streets, which keep their height. terrain is the grid of the
    ground, which this levels round the new buildings, and ground samples it. Return a dict in the coordinates of the
    tiles: the sites as (middle, value of the file), the walls that are up as rows like those of the outlines, the bare
    frames as (outline, ground, lowest, highest), the cranes, the plots for another call of dig, and the outlines of the
    sites on the grid."""
    def local(xy):
        return (np.asarray(xy) - origin) * [1, -1]

    def flat(xy):
        xy = np.reshape(xy, (-1, 2))
        return np.column_stack((xy, ground(xy)))[:, [0, 2, 1]].round(2).ravel().tolist()

    buildings, ways = list(features("buildings")), list(features("ways"))
    walls, streets = margins(buildings, ways)
    solid = s.STRtree([shape for tags, shape in buildings if tags.get("building") not in (None, "no", "construction")
                       and tags.get("location") != "underground"])
    roads = s.STRtree([line for tags, line in ways if (tags.get("highway") or "").removesuffix("_link") in ROADS
                       and level(tags) == 0 and tags.get("tunnel", "no") == "no"])
    models = s.STRtree([shape for tags, shape in buildings if element(tags) in modelled])
    around = s.STRtree([row[0] for row in outlines]), [row[3] for row in outlines]
    rising = [(tags, part) for tags, shape in buildings
              if tags.get("building") == "construction" and element(tags) not in modelled
              for part in s.get_parts(polygonal(shape.buffer(0))) if part.area > LEAST / 2]
    found, used = [], set()
    areas = list(features("areas"))
    waters = [shape for _, shape in features("river")] + [shape for tags, shape in areas if cover(tags) == "lake"]
    for tags, site, kind, parts in sites(areas, buildings, ways, waters):
        if tags.get("map:site") == "none" or len(models.query(site, predicate="intersects")):
            continue
        mapped = []
        for i, (values, shape) in enumerate(rising):
            if shape.intersection(site).area > .5 * shape.area:
                mapped.append((shape, values))
                used.add(i)
        kind = "works" if tags.get("map:site") == "works" else kind
        key = f"{element(tags)} {round(site.area)}"
        found.append((site, plan(tags, site, kind, parts, key, around, solid, roads, mapped)))
    for i, (tags, shape) in enumerate(rising):
        if i not in used:
            # One outside any site stands alone, with hoardings where there is room.
            near = [tree.geometries[k] for tree in (solid, streets) for k in tree.query(shape.buffer(2))]
            site = largest(shape.buffer(2).difference(s.union_all(near)).union(shape))
            key = f"{element(tags)} {round(shape.area)}"
            found.append((site, plan(tags, site, "infill", [shape], key, around, solid, roads, [(shape, tags)])))
    result = {"sites": [], "walls": [], "frames": [], "cranes": [], "plots": [],
              "outlines": [site for site, _ in found]}
    for site, planned in found:
        for footprint, _, stage, *_ in planned["buildings"]:
            ring = local(s.get_coordinates(footprint.exterior)[:-1])
            result["plots"].append((s.Polygon(ring), s.transform(site, local), float(np.median(ground(ring))),
                                    stage == 1))
    dig(result["plots"], paved, terrain)
    plots = iter(result["plots"])
    for site, planned in found:
        frames, props = [], []
        for footprint, core, stage, floors, built, clad, look, seed in planned["buildings"]:
            ring, base = local(s.get_coordinates(footprint.exterior)[:-1]), next(plots)[2]
            middle = [] if core.is_empty else local(s.get_coordinates(core.exterior)[:-1]).round(2).ravel().tolist()
            frames.append([ring.round(2).ravel().tolist(), middle, round(base, 2), stage, clad, built, seed])
            if clad:
                tags = LOOKS[look] | {"osm_way_id": f"site-{seed}", "building:levels": str(clad), "roof:shape": "flat",
                                      "height": f"{clad * FLOOR}"}
                result["walls"].append((s.Polygon(footprint.exterior), tags, clad, clad * FLOOR, 0))
            if built > clad:
                result["frames"].append((ring, base, base + clad * FLOOR, base + built * FLOOR))
        for what, xy, angle in planned["props"]:
            x, y, z = flat(local(xy))
            props.append([what, x, y, z, round(float(angle), 2), zlib.crc32(f"{x} {z}".encode())])
        gate = planned["gate"]
        result["cranes"] += [[*flat(local(xy)), round(height, 1), round(jib, 1), round(angle, 2), colour]
                             for xy, height, jib, angle, colour in planned["cranes"]]
        result["sites"].append((local(s.get_coordinates(site.centroid))[0], [
            [flat(local(s.get_coordinates(s.segmentize(line, 6)))) for line in planned["fence"]],
            [*flat(local(gate[0])), round(float(np.arctan2(-gate[1][1], gate[1][0])), 2)] if gate else 0,
            frames, props]))
    return result


def along(area, levels):
    """The height of the ground beside an outline for dig, from the height at each corner. An edge with only one has it
    at both ends, and an edge without any leaves the ground alone. Buildings can stand over the outline, on the height
    of the nearest edge that has one. That begins 2 m inside, because the surface outside takes in the ground there."""
    if len(set(levels)) == 1 and levels[0] is not None:
        return levels[0]
    corners = s.get_coordinates(area.exterior)[:len(levels)]
    edges = [(a, b, p if p is not None else q, q if q is not None else p)
             for a, b, p, q in zip(corners, np.roll(corners, -1, 0), levels, levels[1:] + levels[:1])
             if (a != b).any()]
    # At a corner the edge with a height counts.
    edges.sort(key=lambda edge: edge[2] is None)
    lines = s.linestrings([edge[:2] for edge in edges])
    low, high = np.array([edge[2:] for edge in edges], dtype=float).T

    def base(points):
        away = s.distance(points[..., None], lines).round(6)
        away[s.contains(area, points)[..., None] & np.isnan(low) & (away > 2)] = np.inf
        nearest = away.argmin(axis=-1)
        share = s.line_locate_point(lines[nearest], points, normalized=True)
        return low[nearest] + share * (high - low)[nearest]
    return base


def dig(plots, streets, *grids):
    """Level the ground round each building but not in the streets, and lower it in the pits. plots has the outline of
    each building and of its site, the height of the ground, and whether it is a pit. The height can also be a function
    of the place, which gives nan where the ground stays as it is."""
    streets = s.STRtree(streets)
    for plot, site, base, pit in plots:
        x0, y0, x1, y1 = np.r_[np.floor(plot.bounds[:2]) - AROUND, np.ceil(plot.bounds[2:]) + AROUND].astype(int)
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, grids[0].shape[1]), min(y1, grids[0].shape[0])
        if x0 >= x1 or y0 >= y1:
            continue
        points = s.points(*np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5))
        away, inner = s.distance(points, plot), s.distance(points, site.boundary)
        share = np.minimum((AROUND - away) / (AROUND - LEVEL), inner / EASE).clip(0, 1) * s.contains(site, points)
        if callable(base):
            base = base(points)
            share[np.isnan(base)] = 0
            base = np.nan_to_num(base)
        kept = np.zeros(points.shape, dtype=bool)
        kept.flat[streets.query(points.ravel(), predicate="dwithin", distance=1.2)[0]] = True
        share[kept] = 0
        for grid in grids:
            part = grid[y0:y1, x0:x1]
            part += (share * (base - part)).astype(part.dtype)
            if pit:
                part[(away == 0) & ~kept] = base - PIT


def moved(site, shift):
    """A site with its places counted from the corner of its cell. shift goes on to x and z."""
    def along(values, step, x=0, z=1):
        values = np.reshape(values, (-1, step)).astype(float)
        values[:, [x, z]] += shift
        return values.round(2).ravel().tolist()
    fences, gate, frames, props = site
    return [[along(line, 3, 0, 2) for line in fences], gate and along(gate, 4, 0, 2),
            [[along(row[0], 2), along(row[1], 2) if row[1] else [], *row[2:]] for row in frames],
            [[row[0], *along(row[1:4], 3, 0, 2), *row[4:]] for row in props]]
