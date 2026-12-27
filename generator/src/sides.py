"""Sort the walls of the buildings into fronts, backs and party walls, and place the doors on the fronts.
overrides/docs/FACADES.md has the rules. Everything here is in the coordinates of the tiles."""

import json
import zlib
from collections import defaultdict

import numpy as np
import shapely as s

from building_styles import TOPS
from greens import PAVEMENT

# A wall this near to a neighbour that is as tall is shared.
PARTY = .5
# How far a front can stand from the named street that it faces, from a path or square where people walk, and from
# a river, lake or park.
STREET = 25
WALK = 12
OPEN = 40
# A shorter stretch along a neighbour does not count, nor a shorter gap. A short wall beside a front is part of it.
SHORT = 1
SLIVER = .3
RETURN = 2.5
# Width and height of a single, a double and an arched door, and of a garage door.
SIZES = ((1.0, 2.1), (1.7, 2.3), (1.1, 2.5), (2.3, 2.1))
GARAGE = 3
# A bay window: its width at the wall and in front, its depth, its sides, and what it keeps from a road. One house of a
# pair is HOUSE wide where one outline holds both, and has a window for each SPACE. In a narrow house the bay is
# smaller, down to a share of its size, and the widest window is a share of the space that it has.
BAY = 2.84, 1.54, .75
LEAST, WIDEST = .7, .68
BAYED = "pfffpp"
NEAR = 3.5
HOUSE = 6.8
SPACE = 3.4
# The low wall in front of a garden: the share of homes with one, its thickness and height, its colour on top, how far
# from the house it can be, and its least length. The sides mark its row.
FENCED, THICK, LOW, COPING, YARD, STRETCH = .5, .22, .7, 0xa39c90, 15, 1.5
WALLED = "pppp"
COMPASS = {name: np.radians(45 * i) for i, name in enumerate("N NE E SE S SW W NW".split())}


class Wall:
    """One straight wall of a row, going round the building."""
    def __init__(self, a, b, out, kind):
        self.a, self.b, self.out, self.kind = a, b, out, kind
        self.length = float(np.linalg.norm(b - a))
        self.along = (b - a) / max(self.length, 1e-9)


def bearing(outward):
    """Compass bearing in radians of a direction in the tiles, where y runs south."""
    return np.arctan2(outward[0], -outward[1])


def runs(walls):
    """The walls between two corners, as lists of indices. The viewer fits whole bays to each. This follows wallRuns()
    in viewer/src/layers.js, and has to change with it."""
    def corner(i):
        return walls[i].along @ walls[i - 1].along < .97 or walls[i].kind != walls[i - 1].kind

    count = len(walls)
    start = next((i for i in range(count) if corner(i)), 0)
    found = []
    for j in range(count):
        i = (start + j) % count
        if not j or corner(i):
            found.append([])
        found[-1].append(i)
    return found


def split(rings, outward, shared):
    """The walls of each ring, cut where a neighbour starts or ends. outward holds the direction that each wall faces,
    and shared the stretches with a neighbour."""
    result, index = [], 0
    for ring in rings:
        walls = []
        for a, b in zip(ring, np.roll(ring, -1, axis=0)):
            length = np.linalg.norm(b - a)
            cuts, kinds = [0], []
            for low, high in shared.get(index, ()):
                if low > cuts[-1]:
                    cuts.append(low)
                    kinds.append("")
                high = length if length - high < SLIVER else high
                cuts.append(high)
                kinds.append("p")
            if cuts[-1] < length:
                cuts.append(length)
                kinds.append("")
            points = [a, *((a + (b - a) * cut / max(length, 1e-9)).round(2) for cut in cuts[1:-1]), b]
            walls += [Wall(p, q, outward[index], kind) for p, q, kind in zip(points, points[1:], kinds)]
            index += 1
        result.append(walls)
    return result


def outlines(blocks):
    """The outline of each row."""
    shapes = np.array([s.Polygon(np.reshape(row[0][0], (-1, 2)), [np.reshape(r, (-1, 2)) for r in row[0][1:]])
                       for row in blocks])
    # Rounding can make an outline touch itself.
    return np.where(s.is_valid(shapes), shapes, s.buffer(shapes, 0))


def sort_walls(blocks, owners, streets, walks, spaces, asked):
    """Give each row of blocks its sides, and cut its walls where they change. owners says which building each row
    belongs to, and asked holds the tags of a building that set its sides. There map:sides can also be clear, for a
    front on every side with nothing near it. Return the walls of each row, by ring."""
    rows = [k for k, row in enumerate(blocks) if row[7] >= 0]
    shapes = outlines(blocks)
    tree = s.STRtree(shapes)
    tops, bases, owners = np.array([row[2] for row in blocks]), np.array([row[3] for row in blocks]), np.array(owners)

    bottoms = np.array([row[1] for row in blocks])
    ends, outward, belongs, number = [], [], [], []
    for k in rows:
        index = 0
        for hole, ring in enumerate(blocks[k][0]):
            ring = np.reshape(ring, (-1, 2))
            ends.append(np.stack([ring, np.roll(ring, -1, axis=0)], axis=1))
            step = ends[-1][:, 1] - ends[-1][:, 0]
            # The building is on one side of the outer ring, and on the other side of its courtyards.
            turn = np.sign(np.sum(ring[:, 0] * step[:, 1] - ring[:, 1] * step[:, 0])) * (-1 if hole else 1)
            outward.append(turn * step[:, ::-1] * [1, -1] / np.maximum(
                np.linalg.norm(step, axis=1, keepdims=True), 1e-9))
            belongs += [k] * len(ring)
            number += range(index, index + len(ring))
            index += len(ring)
    if not ends:
        return {}
    ends, outward, belongs = np.concatenate(ends), np.concatenate(outward), np.array(belongs)
    edges = s.linestrings(ends)
    a, b = tree.query(edges, predicate="dwithin", distance=PARTY)
    # A wall that stands less than a window above its neighbour has no room for one.
    # An upper part that juts out over a wall does not cover it.
    near = (b != belongs[a]) & (tops[b] >= tops[belongs[a]] - 1.5) & (bottoms[b] < tops[belongs[a]] - 1)
    a, b = a[near], b[near]
    shared = defaultdict(lambda: defaultdict(list))
    # Neighbours can leave a gap. Look only outside the wall, because an outline can be in the data twice.
    for away in (.05, .2, PARTY - .05):
        lines = s.linestrings(ends[a] + away * outward[a][:, None])
        covered = s.intersection(lines, shapes[b])
        for n in np.flatnonzero(s.length(covered) > SHORT):
            i, start = a[n], s.Point(ends[a[n], 0] + away * outward[a[n]])
            for part in s.get_parts(covered[n]):
                if part.length:
                    shared[belongs[i]][number[i]].append(sorted(start.distance(s.Point(p)) for p in ends_of(part)))

    walls, first = {}, dict(zip(*np.unique(belongs, return_index=True)))
    for k in rows:
        joined = {}
        for index, stretches in shared.get(k, {}).items():
            merged = []
            for low, high in sorted(stretches):
                if merged and low - merged[-1][1] < SLIVER:
                    merged[-1][1] = max(merged[-1][1], high)
                else:
                    merged.append([0 if low < SLIVER else low, high])
            joined[index] = [stretch for stretch in merged if stretch[1] - stretch[0] > SHORT]
        walls[k] = split([np.reshape(ring, (-1, 2)) for ring in blocks[k][0]], outward[first[k]:], joined)

    # Look straight out from each open wall for a street, past anything much lower.
    open_walls = [(k, wall) for k in rows for ring in walls[k] for wall in ring if not wall.kind]
    rays, whose = [], []
    for i, (k, wall) in enumerate(open_walls):
        out = wall.out
        for share in (.2, .5, .8):
            point = wall.a + (wall.b - wall.a) * share + .05 * out
            rays.append((point, point + OPEN * out))
            whose.append(i)
    rays, whose = s.linestrings(np.array(rays)), np.array(whose)
    places = s.STRtree([*streets, *walks, *spaces])
    limits = np.repeat([STREET, WALK, OPEN], [len(streets), len(walks), len(spaces)])
    ray, place = places.query(rays, predicate="intersects")
    reach = np.full(len(rays), np.inf)
    starts = s.points(s.get_coordinates(rays)[::2])
    away = s.distance(starts[ray], s.intersection(rays[ray], places.geometries[place]))
    near = away < limits[place]
    np.minimum.at(reach, ray[near], away[near])
    # A palace also has a front on its forecourt, and on any other side with a clear view.
    stately = np.array([asked[owners[k]].get("map:sides") == "clear" for k, _ in open_walls])[whose]
    reach[stately & np.isinf(reach)] = OPEN
    seen = np.flatnonzero(np.isfinite(reach))
    views = s.linestrings(np.stack([s.get_coordinates(starts[seen]),
                                    s.get_coordinates(s.line_interpolate_point(rays[seen], reach[seen]))], axis=1))
    row_of = np.array([k for k, _ in open_walls])[whose[seen]]
    v, other = tree.query(views, predicate="intersects")
    same = owners[other] == owners[row_of[v]]
    share = np.where(same, 1, .5)
    wall_base, wall_top = bases[row_of[v]], tops[row_of[v]]
    blocking = (other != row_of[v]) & (tops[other] - wall_base >= share * (wall_top - wall_base) - .3)
    clear = np.ones(len(seen), dtype=bool)
    clear[v[blocking]] = False
    faces = np.bincount(whose[seen][clear], minlength=len(open_walls)) >= 2
    for (k, wall), front in zip(open_walls, faces):
        tags = asked[owners[k]]
        if tags.get("map:sides") == "all":
            front = True
        elif tags.get("map:front"):
            turns = [bearing(wall.out) - COMPASS[point] for point in tags["map:front"].split(";")]
            front = any(np.cos(turn) > .7 for turn in turns)
        wall.kind = "f" if front else "b"

    # Walls in a curve get the kind that most of its length has.
    for k in rows:
        for ring in walls[k]:
            count = len(ring)
            bends = [i for i in range(count) if ring[i].kind == "p" or ring[i - 1].kind == "p"
                     or ring[i].along @ ring[i - 1].along < .9]
            for i, start in enumerate(bends or [0]):
                stop = bends[(i + 1) % len(bends)] if bends else 0
                curve = [ring[(start + j) % count] for j in range((stop - start - 1) % count + 1)]
                if curve[0].kind != "p":
                    front = sum(wall.length if wall.kind == "f" else -wall.length for wall in curve) > 0
                    for wall in curve:
                        wall.kind = "f" if front else "b"
            # The return of a front that stands forward of its neighbour belongs to the front.
            kinds = [wall.kind for wall in ring]
            for i in range(count):
                if kinds[i] == "b" and ring[i].length < RETURN and "f" in (kinds[i - 1], kinds[(i + 1) % count]):
                    ring[i].kind = "f"
    # A building without any front gets one on every open wall.
    fronted = {owners[k] for k in rows for ring in walls[k] for wall in ring if wall.kind == "f"}
    for k in rows:
        kinds = [wall for ring in walls[k] for wall in ring]
        for wall in kinds:
            if wall.kind == "b" and owners[k] not in fronted:
                wall.kind = "f"
        blocks[k][0] = [np.concatenate([wall.a for wall in ring]).round(2).tolist() for ring in walls[k]]
        sides = "".join(wall.kind for wall in kinds)
        blocks[k][8] = "" if set(sides) == {"f"} else sides
    return walls


def place_doors(blocks, walls, owners, styles, facades, wanted, entrances, level):
    """The doors of each row, as in FACADES.md. wanted holds what door each building gets, or None. entrances are the
    mapped ones, as points with their kind, and level gives the height of the pavement
    at a point beside a building with its ground at the second value."""
    tree = s.STRtree(outlines(blocks))
    fronts, edges, places = defaultdict(list), [], []
    for k, rings in walls.items():
        row = blocks[k]
        # Doors belong to the pieces of a building that stand on the ground.
        if row[1] > row[3] or not wanted[owners[k]]:
            continue
        first = 0
        for ring in rings:
            for run in runs(ring):
                if ring[run[0]].kind == "p":
                    continue
                length = sum(ring[i].length for i in run)
                bays = int(length / styles[row[5]][2] + .5)
                front = k, first, ring, run, length, bays
                for i in run:
                    edges.append(s.linestrings([ring[i].a, ring[i].b]))
                    places.append((front, i))
                if bays:
                    fronts[owners[k]].append(front)
            first += len(ring)

    doors, taken = defaultdict(list), set()

    def add(front, bay, spec, main=True, garage=False):
        k, first, ring, run, length, bays = front
        if (k, first + run[0], bay) in taken:
            return False
        at = (bay + .5) * length / bays
        for i in run:
            if at <= ring[i].length or i == run[-1]:
                break
            at -= ring[i].length
        if garage:
            spec = spec | {"type": GARAGE, "steps": 0, "porch": 0, "height": SIZES[GARAGE][1],
                           "width": round(min(SIZES[GARAGE][0], .9 * length / bays), 2)}
        # A bay can run on round a shallow bend, but a door stands on one wall.
        half = (spec["width"] if main else SIZES[0][0]) / 2
        if ring[i].length < 2 * half:
            return False
        at = min(max(at, half), ring[i].length - half)
        return put(k, first + i, ring[i], at, spec, main) and not taken.add((k, first + run[0], bay))

    def put(k, index, wall, along, spec, main):
        row = blocks[k]
        point = wall.a + along * wall.along + .6 * wall.out
        foot = level(point, row[3]) - row[3]
        kind, steps, porch = (spec["type"], spec["steps"], spec["porch"]) if main else (0, 0, 0)
        width, height = (spec["width"], spec["height"]) if main else SIZES[0]
        # The door has to fit in the ground floor.
        height = min(height, facades[row[7]][1][0][0] * row[9] - foot - .17 * steps - .1)
        if height < 1.8 or hidden(k, wall, along, width, row[3] + foot):
            return False
        doors[k].append([index, round(float(along), 2), width, round(height, 2), kind, spec["colour"], steps, porch,
                         round(foot, 2)])
        return True

    def hidden(k, wall, along, width, foot):
        """Whether another building or part stands in front of a door."""
        low, high = (wall.a + (along + side * width / 2) * wall.along for side in (-.9, .9))
        space = s.Polygon([low + .1 * wall.out, high + .1 * wall.out, high + .9 * wall.out, low + .9 * wall.out])
        return any(blocks[j][1] < foot + 1.8 and blocks[j][2] > foot + .5
                   and tree.geometries[j].intersection(space).area > .15 * space.area
                   for j in tree.query(space, predicate="intersects") if j != k)

    mapped = defaultdict(list)
    if edges and entrances:
        points = s.points([point for point, _ in entrances])
        nearest = s.STRtree(edges).query_nearest(points, max_distance=1, all_matches=False)
        for i, edge in zip(*nearest):
            (k, first, ring, run, length, bays), wall = places[edge]
            if bays:
                at = sum(ring[j].length for j in run[:run.index(wall)]) + s.line_locate_point(edges[edge], points[i])
                bay = min(bays - 1, int(at / length * bays))
                mapped[owners[k]].append((entrances[i][1] != "main", places[edge][0], bay))
    for owner, spec in enumerate(wanted):
        if not spec:
            continue
        # The longest front comes first, and the backs last.
        fronts[owner].sort(key=lambda front: (front[2][front[3][0]].kind != "f", -front[4]))
        longest = fronts[owner][0] if fronts[owner] else None
        if spec["homes"] and longest:
            # One door for each home of a semi-detached building.
            k, ring = longest[0], walls[longest[0]][0]
            front, room = Front(ring, spec["homes"]), spec["width"] / 2
            for home, part, _ in front.parts():
                places = (front.at(home, place, room) for place in (part, .5, 1 - part))
                any(put(k, i, wall, along, spec, True) for i, wall, along in filter(None, places))
            continue
        # One outline can hold a row of houses, each with its own door. Often only a few of them are mapped.
        row = spec["house"] and longest and longest[4] > 1.6 * spec["house"] and not spec["bay"]
        if mapped[owner] and not (row and len(mapped[owner]) < longest[4] / spec["house"] / 2):
            placed = 0
            for _, front, bay in sorted(mapped[owner], key=lambda door: door[0]):
                placed += add(front, bay, spec, main=not placed)
            if placed:
                continue
        if not longest:
            continue
        if row:
            placed = 0
            for front in fronts[owner]:
                houses = int(front[4] / spec["house"] + .5)
                if front[4] > 1.6 * spec["house"] and front[2][front[3][0]].kind == "f":
                    for n in range(houses):
                        placed += add(front, int((n + .3) * front[5] / houses), spec)
            if placed:
                continue
        if spec["garages"]:
            if any([add(longest, bay, spec, garage=True) for bay in range(longest[5])]):
                continue
        k, first, ring, run, _, bays = longest
        if spec["corner"] and not spec["bay"]:
            count = len(ring)
            corner = next((i for i in range(count) if ring[i].kind == ring[i - 1].kind == "f"
                           and min(ring[i].length, ring[i - 1].length) > 2 and ring[i].along @ ring[i - 1].along < .8
                           and ring[i].along @ ring[i - 1].out < 0), None)
            if corner is not None and put(k, first + corner, ring[corner], 0, spec, True):
                continue
        bay = bays // 2
        if spec["bay"]:
            bay = min(spec["bay"], bays) - 1
            wall = ring[run[0]]
            # Count from the left as seen from the street.
            if wall.along @ (wall.out[::-1] * [1, -1]) < 0:
                bay = bays - 1 - bay
        # Where the door does not fit or would not show, take the nearest bay where it does, or else the next wall.
        any(add(longest, i, spec) for i in sorted(range(bays), key=lambda i: abs(i - bay))) or any(
            add(front, i, spec) for front in fronts[owner][1:]
            for i in sorted(range(front[5]), key=lambda i: abs(i - front[5] // 2)))
        if spec["garage"]:
            any(add(longest, i, spec, garage=True) for i in sorted(range(bays), key=lambda i: abs(i - bay)))
    return {str(k): doors[k] for k in sorted(doors)}


def numbered(values):
    """A function that gives a value its number in a list, and adds it where it is new."""
    known = {json.dumps(value): i for i, value in enumerate(values)}

    def number(value):
        key = json.dumps(value)
        if key not in known:
            known[key] = len(values)
            values.append(value)
        return known[key]
    return number


class Front:
    """The front of a semi-detached house or a short row, along the direction of its longest front wall. OSM can map
    bays and steps, so it can have several walls."""
    def __init__(self, ring, homes):
        longest = max((wall for wall in ring if wall.kind == "f"), key=lambda wall: wall.length)
        self.along, self.out = longest.along, longest.out
        self.walls = [(i, wall, *sorted((wall.a @ self.along, wall.b @ self.along))) for i, wall in enumerate(ring)
                      if wall.kind == "f" and wall.along @ self.along > .97]
        self.low, high = (edge(wall.a @ self.along for wall in ring) for edge in (min, max))
        # A single outline can hold both homes.
        self.homes = homes if homes > 1 else max(1, int((high - self.low) / HOUSE + .5))
        self.wide = (high - self.low) / self.homes
        # Each home has a door, a bay window and, where it is wide, windows between them.
        self.spaces = max(2, int(self.wide / SPACE + .5))
        self.space = self.wide / self.spaces

    def at(self, home, part, room):
        """The wall in front of a place in a home, as its index, itself and the distance along it, or None where it has
        no room of this many metres on both sides."""
        place = self.low + (home + part) * self.wide
        fit = [(abs(np.clip(place, low + room, high - room) - place), i, wall, low, high)
               for i, wall, low, high in self.walls if high - low >= 2 * room]
        off, i, wall, low, high = min(fit, key=lambda found: found[0], default=(np.inf,) * 5)
        return None if off > .15 * self.wide else (i, wall, np.clip(place, low + room, high - room) - low)

    def parts(self):
        """Each home with the places of its door and its bay window. They mirror each other two by two, with the doors
        on the outer side."""
        first, last = .5 / self.spaces, 1 - .5 / self.spaces
        return [(n, *((first, last) if n % 2 == 0 else (last, first))) for n in range(self.homes)]


def fit_windows(blocks, walls, owners, homes, styles, facades):
    """Fit the windows on the front of each semi-detached house to its door and its bay window. homes has the number of
    homes in a semi-detached building, and 0 for others."""
    style_number, facade_number = numbered(styles), numbered(facades)
    for k, rings in walls.items():
        row = blocks[k]
        if not homes[owners[k]] or row[7] < 0 or not any(wall.kind == "f" for wall in rings[0]):
            continue
        space = round(min(Front(rings[0], homes[owners[k]]).space, 7.9), 2)
        style, (back, floors, *rest) = styles[row[5]], facades[row[7]]
        row[5] = style_number((*style[:2], space, *style[3:]))
        floors = [[share, round(min(width, WIDEST * space), 2), *window] for share, width, *window in floors]
        row[7] = facade_number([back, floors, *rest])


def place_bays(blocks, walls, owners, homes, wanted, styles, facades, roads):
    """Add the bay windows of semi-detached houses, as rows of their own at the end. overrides/docs/FACADES.md has
    their measures. homes is as in fit_windows, wanted says which buildings have bays, and roads are the
    carriageways."""
    style_number, facade_number = numbered(styles), numbered(facades)
    for k in range(len(blocks)):
        row, ring = blocks[k], walls[k][0] if k in walls else ()
        if not wanted[owners[k]] or row[1] > row[3] or row[7] < 0 or not any(wall.kind == "f" for wall in ring):
            continue
        front = Front(ring, homes[owners[k]])
        size = min(1, .82 * front.space / BAY[0])
        # OSM can have the bays in the outline: short walls that stand forward of the front.
        longest = max((wall for _, wall, *_ in front.walls), key=lambda wall: wall.length)
        if size < LEAST or any(1.5 <= wall.length <= 4 and (wall.a - longest.a) @ front.out >= .4
                               for _, wall, *_ in front.walls):
            continue
        rise = row[12] if len(row) > 12 else 0
        style = list(styles[row[5]])
        style[2], style[7:9], style[11:13] = 1.25, (2, 2), (TOPS.index("cap"), .12)
        back, floors, ground, *_ = facades[row[7]]
        tall = [.56, *[.52] * (len(floors) - 1)]
        floors = [[share, 99, high, round((1 - high) / 2, 3), 0] for (share, *_), high in zip(floors, tall)]
        wide, narrow, deep = (size * length for length in BAY)
        points = [(-wide / 2, -.3), (-wide / 2, -.06), (-narrow / 2, deep), (narrow / 2, deep), (wide / 2, -.06),
                  (wide / 2, -.3)]
        for home, _, part in front.parts():
            found = front.at(home, part, wide / 2)
            if not found:
                continue
            middle = found[1].a + found[2] * front.along
            if len(roads.query(s.Point(middle + deep * front.out), predicate="dwithin", distance=NEAR)):
                continue
            outline = np.array([middle + x * front.along + y * front.out for x, y in points])
            if s.Polygon(outline).exterior.is_ccw != s.Polygon([wall.a for wall in ring]).exterior.is_ccw:
                outline = outline[::-1]
            blocks.append([[outline.round(2).ravel().tolist()], row[1], round(row[2] - rise - .12, 2), row[3], row[4],
                           style_number(tuple(style)), row[6], facade_number([back, floors, ground, [], [], 0, 0, []]),
                           BAYED, round(row[9] - .12, 2), 0])
            owners.append(owners[k])


def place_walls(blocks, walls, owners, homes, styles, facades, roads, lawns, ground):
    """Add low walls between the pavement and the front gardens of some semi-detached houses, as rows of their own at
    the end. roads are the carriageways, lawns is an STRtree of the grass, and ground gives the level at points."""
    style_number, count = numbered(styles), len(blocks)
    for k in range(count):
        row, ring = blocks[k], walls[k][0] if k in walls else ()
        if not homes[owners[k]] or row[7] < 0 or row[8] == BAYED or not any(wall.kind == "f" for wall in ring):
            continue
        front = Front(ring, homes[owners[k]])
        face = max((wall for _, wall, *_ in front.walls), key=lambda wall: wall.length).a @ front.out
        # It is made like the foot of the house.
        back, _, foot, *_ = facades[row[7]]
        style = list(styles[back])
        style[1], style[3:5] = COPING, (0, 0)
        if foot and foot[1] >= 0:
            style[0], style[19] = foot[1:3]
        for home in range(front.homes):
            low = front.low + home * front.wide
            plot = np.array([x * front.along + y * front.out for x, y in (
                (low, face), (low + front.wide, face), (low + front.wide, face + YARD), (low, face + YARD))])
            # The same home has a wall in every build.
            if zlib.crc32(bytes([row[6], home])) % 100 >= 100 * FENCED:
                continue
            plot = s.Polygon(plot)
            near = s.union_all(roads.geometries[roads.query(plot, predicate="dwithin", distance=PAVEMENT + 1)])
            green = lawns.geometries[lawns.query(plot, predicate="intersects")]
            behind = near.buffer(PAVEMENT + .2).difference(near.buffer(PAVEMENT - .2))
            edge = s.union_all(s.boundary(green)).intersection(behind.intersection(plot))
            for line in s.get_parts(s.line_merge(edge)):
                if line.geom_type != "LineString" or line.length < STRETCH:
                    continue
                outline = s.get_coordinates(line.buffer(THICK / 2, cap_style="flat", join_style="mitre").exterior)[:-1]
                if s.Polygon(outline).exterior.is_ccw != s.Polygon([wall.a for wall in ring]).exterior.is_ccw:
                    outline = outline[::-1]
                level = ground(s.get_coordinates(line))
                base = float(level.max())
                blocks.append([[outline.round(2).ravel().tolist()],
                               round(float(level.min()) - .5, 2), round(base + LOW, 2), round(base, 2), 1,
                               style_number(tuple(style)), row[6], -1, WALLED, 0, 0])
                owners.append(owners[k])


def ends_of(line):
    coordinates = s.get_coordinates(line)
    return coordinates[0], coordinates[-1]
