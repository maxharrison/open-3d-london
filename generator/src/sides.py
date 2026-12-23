"""Sort the walls of the buildings into fronts, backs and party walls, and place the doors on the fronts.
overrides/FACADES.md has the rules. Everything here is in the coordinates of the tiles."""

from collections import defaultdict

import numpy as np
import shapely as s

# A wall this near to a neighbour that is as tall is shared, and a front faces a street within this many metres.
PARTY = .5
STREET = 25
# A shorter stretch of wall does not get a kind of its own.
SHORT = 1
# Width and height of a single, a double and an arched door.
SIZES = ((1.0, 2.1), (1.7, 2.3), (1.1, 2.5))
COMPASS = {name: np.radians(45 * i) for i, name in enumerate("N NE E SE S SW W NW".split())}


class Wall:
    """One straight wall of a row, going round the building."""
    def __init__(self, a, b, kind):
        self.a, self.b, self.kind = a, b, kind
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


def split(rings, shared):
    """The walls of each ring, cut where a neighbour starts or ends. shared holds the stretches, by wall."""
    result, index = [], 0
    for ring in rings:
        walls = []
        for a, b in zip(ring, np.roll(ring, -1, axis=0)):
            length = np.linalg.norm(b - a)
            cuts, kinds = [0], []
            for low, high in shared.get(index, ()):
                if low - cuts[-1] > SHORT:
                    cuts.append(low)
                    kinds.append("")
                high = length if length - high < SHORT else high
                cuts.append(high)
                kinds.append("p")
            if cuts[-1] < length:
                cuts.append(length)
                kinds.append("")
            points = [a, *((a + (b - a) * cut / max(length, 1e-9)).round(2) for cut in cuts[1:-1]), b]
            walls += [Wall(p, q, kind) for p, q, kind in zip(points, points[1:], kinds)]
            index += 1
        result.append(walls)
    return result


def sort_walls(blocks, owners, streets, asked):
    """Give each row of blocks its sides, and cut its walls where they change. owners says which building each row
    belongs to, and asked holds the tags of a building that set its sides. Return the walls of each row, by ring."""
    rows = [k for k, row in enumerate(blocks) if row[7] >= 0]
    shapes = np.array([s.Polygon(np.reshape(row[0][0], (-1, 2)), [np.reshape(r, (-1, 2)) for r in row[0][1:]])
                       for row in blocks])
    s.prepare(shapes)
    tree = s.STRtree(shapes)
    tops, bases, owners = np.array([row[2] for row in blocks]), np.array([row[3] for row in blocks]), np.array(owners)

    ends, belongs, number = [], [], []
    for k in rows:
        index = 0
        for ring in blocks[k][0]:
            ring = np.reshape(ring, (-1, 2))
            ends.append(np.stack([ring, np.roll(ring, -1, axis=0)], axis=1))
            belongs += [k] * len(ring)
            number += range(index, index + len(ring))
            index += len(ring)
    edges, belongs = s.linestrings(np.concatenate(ends)), np.array(belongs)
    a, b = tree.query(edges, predicate="dwithin", distance=PARTY)
    # A wall that stands less than a window above its neighbour has no room for one.
    near = (b != belongs[a]) & (tops[b] >= tops[belongs[a]] - 1.5)
    a, b = a[near], b[near]
    # A neighbour that only touches the end of a wall covers half a metre of it.
    around = s.buffer(shapes, PARTY, quad_segs=1)
    covered = s.intersection(edges[a], around[b])
    shared = defaultdict(lambda: defaultdict(list))
    for i, line in zip(a, covered):
        if line.length > SHORT:
            start = s.Point(ends_of(edges[i])[0])
            for part in s.get_parts(line):
                low, high = sorted(start.distance(s.Point(p)) for p in ends_of(part)) if part.length else (0, 0)
                if high - low > SHORT:
                    shared[belongs[i]][number[i]].append((low, high))

    walls = {}
    for k in rows:
        joined = {}
        for index, stretches in shared.get(k, {}).items():
            merged = []
            for low, high in sorted(stretches):
                low = 0 if low < SHORT else low
                if merged and low - merged[-1][1] < SHORT:
                    merged[-1][1] = max(merged[-1][1], high)
                else:
                    merged.append([low, high])
            joined[index] = merged
        walls[k] = split([np.reshape(ring, (-1, 2)) for ring in blocks[k][0]], joined)

    # Look straight out from each open wall for a street, past anything much lower.
    open_walls = [(k, wall) for k in rows for ring in walls[k] for wall in ring if not wall.kind]
    rays, whose = [], []
    for i, (k, wall) in enumerate(open_walls):
        # The rings go round with the building on the same side, whichever way that is.
        out = wall.along[::-1] * [1, -1]
        middle = (wall.a + wall.b) / 2
        if s.contains_xy(shapes[k], *(middle + .05 * out)):
            out = -out
        wall.out = out
        for share in (.2, .5, .8):
            point = wall.a + (wall.b - wall.a) * share + .05 * out
            rays.append((point, point + STREET * out))
            whose.append(i)
    rays, whose = s.linestrings(np.array(rays)), np.array(whose)
    lines = s.STRtree(streets)
    ray, street = lines.query(rays, predicate="intersects")
    reach = np.full(len(rays), np.inf)
    starts = s.points(s.get_coordinates(rays)[::2])
    np.minimum.at(reach, ray, s.distance(starts[ray], s.intersection(rays[ray], lines.geometries[street])))
    seen = np.flatnonzero(np.isfinite(reach))
    views = s.linestrings(np.stack([s.get_coordinates(starts[seen]),
                                    s.get_coordinates(s.line_interpolate_point(rays[seen], reach[seen]))], axis=1))
    row_of = np.array([k for k, _ in open_walls])[whose[seen]]
    v, other = tree.query(views, predicate="intersects")
    same = owners[other] == owners[row_of[v]]
    share = np.where(same, 1, .5)
    blocking = (other != row_of[v]) & (tops[other] - bases[row_of[v]] >= share * (tops[row_of[v]] - bases[row_of[v]]) - .3)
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
                if ring[run[0]].kind == "f" and bays:
                    fronts[owners[k]].append(front)
            first += len(ring)

    doors, taken = defaultdict(list), set()

    def add(front, bay, spec, main=True):
        k, first, ring, run, length, bays = front
        if (k, first + run[0], bay) in taken:
            return False
        at = (bay + .5) * length / bays
        for i in run:
            if at <= ring[i].length or i == run[-1]:
                break
            at -= ring[i].length
        return put(k, first + i, ring[i], at, spec, main) and not taken.add((k, first + run[0], bay))

    def put(k, index, wall, along, spec, main):
        row = blocks[k]
        point = wall.a + along * wall.along + .6 * wall.out
        foot = level(point, row[3]) - row[3]
        kind, steps, porch = (spec["type"], spec["steps"], spec["porch"]) if main else (0, 0, 0)
        width, height = (spec["width"], spec["height"]) if main else SIZES[0]
        # The door has to fit in the ground floor.
        height = min(height, facades[row[7]][1][0][0] * row[9] - foot - .17 * steps - .1)
        if height < 1.8:
            return False
        doors[k].append([index, round(float(along), 2), width, round(height, 2), kind, spec["colour"], steps, porch,
                         round(foot, 2)])
        return True

    mapped = defaultdict(list)
    if edges and entrances:
        points = s.points([point for point, _ in entrances])
        nearest = s.STRtree(edges).query_nearest(points, max_distance=1, all_matches=False)
        for i, edge in zip(*nearest):
            (k, first, ring, run, length, bays), wall = places[edge]
            if bays:
                at = sum(ring[j].length for j in run[:run.index(wall)]) + s.line_locate_point(edges[edge], points[i])
                mapped[owners[k]].append((entrances[i][1] != "main", places[edge][0], min(bays - 1, int(at / length * bays))))
    for owner, spec in enumerate(wanted):
        if not spec:
            continue
        longest = max(fronts[owner], key=lambda front: front[4], default=None)
        # One outline can hold a row of houses, each with its own door. Often only a few of them are mapped.
        row = spec["house"] and longest and longest[4] > 1.6 * spec["house"] and not spec["bay"]
        if mapped[owner] and not (row and len(mapped[owner]) < longest[4] / spec["house"] / 2):
            for n, (_, front, bay) in enumerate(sorted(mapped[owner], key=lambda door: door[0])):
                add(front, bay, spec, main=not n)
            continue
        if not longest:
            continue
        if row:
            for front in fronts[owner]:
                houses = int(front[4] / spec["house"] + .5)
                if front[4] > 1.6 * spec["house"]:
                    for n in range(houses):
                        add(front, int((n + .3) * front[5] / houses), spec)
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
        add(longest, bay, spec)
    return {str(k): doors[k] for k in sorted(doors)}


def ends_of(line):
    coordinates = s.get_coordinates(line)
    return coordinates[0], coordinates[-1]
