"""Read the shape of a roof from the LiDAR surface, and work out the flat top of a mansard.

A roof is pitched where enough of it is a clean slope. With the other rules here, that finds a third of the gabled roofs
that OSM maps and puts a slope on 5% of the flat ones. A mansard shows only as a steep step behind the front wall, so
only a type that usually has a mansard gets one."""

import numpy as np
import shapely as s
from scipy.ndimage import correlate, uniform_filter

# Share of the roof that has to be a clean slope, and share of the box around an outline that it has to fill.
SLOPED = .2
FILLED = .8
# How steep a roof is where the survey does not show it, in metres of rise for each metre.
SLOPE = .7
# How far the steep side of a mansard leans in for each metre that it rises.
LEAN = .36
# How long a chimney stack is, and the one of a semi-detached pair, and how far apart two of them stand at least, in
# metres.
STACK = 2.0
PAIR = 1.3
APART = 3.0


def facing(polygon, street):
    """The two ends of the wall nearest the street, with the building on the left, or None."""
    ring = s.get_coordinates(s.orient_polygons(polygon).exterior)
    walls = [(a, b) for a, b in zip(ring, ring[1:]) if np.linalg.norm(b - a) >= 4]
    return min(walls, key=lambda wall: street.distance(s.Point((wall[0] + wall[1]) / 2)), default=None)


class Roofs:
    def __init__(self, lidar):
        self.lidar = lidar
        surface = np.nan_to_num(lidar.dsm.astype(float))
        # Fit a plane to every 3 by 3 m. Rows run south, so y is turned round.
        step = np.tile([-1., 0, 1], (3, 1))
        self.east, self.north = correlate(surface, step) / 6, -correlate(surface, step.T) / 6
        grade = np.hypot(self.east, self.north)
        spread = uniform_filter(surface**2, 3) - uniform_filter(surface, 3)**2 - grade**2 * 2 / 3
        clean = spread < .15**2
        self.sloped, self.flat, self.grade = clean & (grade > .3) & (grade < 1.8), clean & (grade < .12), grade

    def cells(self, area):
        """Rows and columns of the survey inside an area."""
        x0, y0, x1, y1 = area.bounds
        xy = np.stack(np.meshgrid(np.arange(np.floor(x0), x1) + .5, np.arange(np.floor(y0), y1) + .5), axis=-1)
        xy = xy.reshape(-1, 2)
        return self.at(xy[s.contains_xy(area, *xy.T)])

    def at(self, xy):
        col, row = ~self.lidar.transform * tuple(xy.T)
        limits = np.array(self.grade.shape) - 1
        return np.clip(row, 0, limits[0]).astype(int), np.clip(col, 0, limits[1]).astype(int)

    def read(self, polygon, height, usual, street, joined):
        """OSM tags for the roof of an outline, or none where the survey does not tell. usual is the shape that its type
        has, street the nearest street, and joined whether it touches another building."""
        box = polygon.oriented_envelope
        inner = polygon.buffer(-1.3)
        if polygon.area < 30 or polygon.interiors or inner.is_empty or polygon.area < FILLED * box.area:
            return {}
        cells = self.cells(inner)
        if len(cells[0]) < 8:
            return {}
        # The survey has to show this building, and not an older one.
        tall = self.lidar.dsm[cells] - self.lidar.dtm[cells]
        if not np.isfinite(tall).any() or abs(np.nanpercentile(tall, 90) - height) > 3:
            return {}
        front = facing(polygon, street)
        if front is None:
            return {}
        sloped = self.sloped[cells]
        if usual == "hipped" and not joined and sloped.mean() > self.flat[cells].mean():
            return self.hipped(polygon, height)
        if sloped.mean() > SLOPED and sloped.mean() > self.flat[cells].mean():
            return self.pitched(cells, sloped, box, height, usual, front if joined else None)
        if usual == "mansard":
            return self.stepped(front, height)
        return {}

    def hipped(self, polygon, height):
        """A roof that slopes to all sides, for a house on its own or a pair."""
        rise = self.rise(polygon, height)
        return {"roof:shape": "hipped", "roof:height": f"{rise:.1f}"} if rise >= .8 else {}

    def rise(self, polygon, height):
        """How high a roof with two or more slopes rises over an outline, from its slope in the survey."""
        span = min(np.linalg.norm(np.diff(s.get_coordinates(polygon.oriented_envelope)[:3], axis=0), axis=1))
        inner = polygon.buffer(-1.3)
        cells = self.cells(polygon if inner.is_empty else inner)
        grade = self.grade[cells][self.sloped[cells]]
        return min((float(np.median(grade)) if len(grade) > 3 else SLOPE) * span / 2, 6, .45 * height)

    def pitched(self, cells, sloped, box, height, usual, front):
        fall = -self.east[cells][sloped], -self.north[cells][sloped]
        bearing = np.arctan2(*fall)
        # Both sides of a gabled roof slope along one line, and a lean-to slopes one way.
        line, way = np.exp(2j * bearing).mean(), np.exp(1j * bearing).mean()
        if abs(line) < .6:
            return {}
        corners = s.get_coordinates(box)
        sides = sorted(np.diff(corners[:3], axis=0), key=np.linalg.norm)
        down = np.array([np.sin(np.angle(line) / 2), np.cos(np.angle(line) / 2)])
        # In a row, a roof that falls towards the houses beside it hides behind a level parapet.
        if front and abs(down @ (front[1] - front[0])) > .7 * np.linalg.norm(front[1] - front[0]):
            return {}
        # The ridge runs along the long side where the roof slopes along the short one.
        across = abs(down @ sides[0]) / np.linalg.norm(sides[0]) < .7
        span = np.linalg.norm(sides[int(across)])
        one = abs(way) > .8
        rise = min(float(np.median(self.grade[cells][sloped])) * span * (1 if one else .5), 6, .45 * height)
        if rise < .8:
            return {}
        tags = {"roof:height": f"{rise:.1f}"}
        if one:
            return tags | {"roof:shape": "skillion", "roof:direction": f"{np.degrees(np.angle(way)) % 360:.0f}"}
        return tags | {"roof:shape": "hipped" if usual == "hipped" else "gabled",
                       "roof:orientation": "across" if across else "along"}

    def stepped(self, front, height):
        """A mansard, where the roof steps up just behind the front wall and is level behind that."""
        a, b = front
        length = np.linalg.norm(b - a)
        along = (b - a) / length
        into = np.array([-along[1], along[0]])
        points = a + np.arange(1, length - .9)[:, None] * along + np.arange(.5, 6.6, .5)[:, None, None] * into
        level = self.lidar.dsm[self.at(points.reshape(-1, 2))].reshape(points.shape[:2])
        level = np.median(level, axis=1)
        roof, back = np.median(level[5:9]), np.median(level[8:])
        step = roof - level[1]
        if not np.isfinite(step) or not 1.3 <= step <= 3.5 or abs(back - roof) > .6 or height < 8:
            return {}
        return {"roof:shape": "mansard", "roof:height": f"{min(max(step, 2), 3.2):.1f}"}


def inset(rings, rise):
    """The rings of the flat top of a mansard, point for point, or None where it would cross itself. rings hold the
    walls of a row. The roof leans in from every open wall and stands straight up from a shared one."""
    result = []
    for ring in rings:
        points = []
        for i, wall in enumerate(ring):
            before = ring[i - 1]
            ours, theirs = (0 if side.kind == "p" else LEAN * rise for side in (wall, before))
            turn = before.along[0] * wall.along[1] - before.along[1] * wall.along[0]
            if abs(turn) < .05:
                points.append(wall.a - wall.out * min(ours, theirs))
                continue
            # Where the two walls meet after each has moved in.
            p, q = before.a - before.out * theirs, wall.a - wall.out * ours
            along = ((q - p)[0] * wall.along[1] - (q - p)[1] * wall.along[0]) / turn
            points.append(p + along * before.along)
        result.append(np.array(points).round(2))
    if any(len(ring) < 3 for ring in result):
        return None
    top = s.Polygon(result[0], result[1:])
    whole = s.Polygon([wall.a for wall in rings[0]], [[wall.a for wall in ring] for ring in rings[1:]])
    if not top.is_valid or top.area < .2 * whole.area or not whole.buffer(.05).covers(top):
        return None
    # A top that turned inside out can still be valid.
    kept = [np.sign(s.Polygon(ring).exterior.is_ccw - .5) == np.sign(
        s.Polygon([wall.a for wall in walls]).exterior.is_ccw - .5) for ring, walls in zip(result, rings)]
    return [ring.ravel().tolist() for ring in result] if all(kept) else None


def place_stacks(blocks, walls, owners, wanted):
    """The chimney stacks of each row, four numbers each: the middle, the direction of the long side and its length.
    wanted holds the width of one house, 0 for a building with a single stack, "middle" where that stands on the ridge,
    and None for one without."""
    tops = {}
    for k in walls:
        if wanted[owners[k]] is not None and (owners[k] not in tops or blocks[k][2] > blocks[tops[owners[k]]][2]):
            tops[owners[k]] = k
    stacks, placed = {}, {}

    def add(k, middle, along, long=STACK):
        cell = tuple((middle // APART).astype(int))
        beside = [placed.get((cell[0] + i, cell[1] + j), ()) for i in (-1, 0, 1) for j in (-1, 0, 1)]
        if any(np.linalg.norm(middle - other) < APART for group in beside for other in group):
            return False
        placed.setdefault(cell, []).append(middle)
        angle = np.arctan2(along[1], along[0]) % np.pi
        stacks.setdefault(str(k), []).extend(np.round([*middle, angle, long], 2).tolist())
        return True

    # A stack on a shared wall belongs to the higher house, so that it does not start in the air.
    for owner, k in sorted(tops.items(), key=lambda item: (-blocks[item[1]][2], item[0])):
        ring, house = walls[k][0], wanted[owner]
        front = max((wall for wall in ring if wall.kind == "f"), key=lambda wall: wall.length, default=None)
        shared = sorted((wall for wall in ring if wall.kind == "p" and wall.length > 3), key=lambda wall: -wall.length)
        area = s.Polygon([wall.a for wall in ring]).area
        if house == "middle":
            box = s.get_coordinates(s.Polygon([wall.a for wall in ring]).oriented_envelope)
            add(k, box[:4].mean(axis=0), min(np.diff(box[:3], axis=0), key=np.linalg.norm), PAIR)
            continue
        if house and front and front.length > 1.6 * house:
            count = int(front.length / house + .5)
            deep = min(5, area / front.length / 2)
            for n in range(1, count):
                add(k, front.a + (front.b - front.a) * n / count - front.out * deep, front.out)
            continue
        if area > 25 and not any(add(k, (wall.a + wall.b) / 2, wall.along) for wall in shared[:2]) and not shared:
            side = max(ring, key=lambda wall: wall.length * (wall.kind == "b"))
            add(k, (side.a + side.b) / 2 - side.out * .5, side.along)
    return stacks
