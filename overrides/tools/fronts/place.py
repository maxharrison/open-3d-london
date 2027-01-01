"""Put the 360 degree photos of a street in their true place, without a look by eye.

Mapillary can be 27 m off, and a house is about as wide as its neighbour, so a single photo cannot be placed for sure. But photos that
Mapillary aligned together (merge_cc) keep their places to each other. Such a group moves and turns as one piece:

1. The skyline that the height survey predicts has to fit the edge of the sky in the photos. This gives the place within 1 to 2 m.
2. The fronts give the rest. Between two party walls of OSM, each level band of a front has one usual colour.

Then each front gets its best photo, and reasons for doubt. In two streets the fronts without a doubt were 0.25 m off on average and 1.2 m
at most, and the doubtful ones up to 4 m."""

import json
import time

import numpy as np
import rasterio
import shapely as s
from mapillary import ROOT, north, picture, turn
from rasterio.features import rasterize
from rasterio.transform import Affine
from scipy.ndimage import map_coordinates, median_filter

BANDS = (.3, 1), (2.6, 3.1), (3.1, 3.6), (3.6, 4.1), (4.1, 4.6), (5, 7), (7, 9), (9, 11)   # metres above the pavement
WEIGHT = np.array([1.] * len(BANDS) + [.3])             # of the colours in each band, and of the line of the roofs
MOVE = np.arange(-7, 7.01, .1)                          # moves along the street that the fronts choose from
DRIFT = np.arange(-.06, .061, .01)                      # a group can be a little too long or too short
SHARP, JITTER = 3., .35                                 # how much a better fit counts, and how far one photo leaves its group
EYE = 2.2                                               # height of the camera above the pavement


def unit(vector):
    return np.asarray(vector, float) / np.hypot(*vector)


def turned(place, middle, degrees):
    """A place turned clockwise round the middle of its group."""
    c, t = np.cos(np.radians(degrees)), np.sin(np.radians(degrees))
    east, up = np.subtract(place, middle)
    return middle + np.array([c * east + t * up, c * up - t * east])


def is_sky(r, g, b, dark=330):
    return (b > 105) & (b >= r - 6) & (b >= g - 12) & (r + g + b > dark)


def is_leaf(r, g, b):
    return (g > r + 4) & (g >= b + 6) | (r + g + b < 60)


class Street:
    """A street with its houses from OSM, the survey round it, and the photos."""
    def __init__(self, name, photos, build=ROOT / "data/build", raw=ROOT / "data/raw", inside=None):
        ways = json.loads((build / "osm/ways.geojson").read_text())["features"]
        ways = [s.geometry.shape(way["geometry"]) for way in ways if way["properties"].get("name") == name and way["properties"].get("highway")]
        if not ways:
            raise SystemExit(f"{name} is not in {build}")
        self.name, self.axis = name, s.line_merge(s.union_all(ways))
        if inside is not None:
            self.axis = self.axis.intersection(inside.buffer(60))
        self.line = max(s.get_parts(self.axis), key=lambda part: part.length)
        west, south, east, top = self.axis.bounds
        self.box = int(west) - 150, int(south) - 150, int(east) + 150, int(top) + 150
        self.dtm, self.dsm = (self.read(raw / path) for path in ("dtm.tif", "lidar-dsm/dsm.tif"))
        self.dsm = np.where(self.dsm < -50, self.dtm, self.dsm)
        self.houses = []
        for feature in json.loads((build / "buildings.geojson").read_text())["features"]:
            shape = s.geometry.shape(feature["geometry"]).buffer(0)
            if not feature["properties"].get("building:part") and shape.intersects(s.box(*self.box)):
                self.houses.append((feature["properties"], shape))
        self.photos = [photo | {"p": np.array(photo["p"]), "turn": turn(photo)} for photo in photos if s.distance(self.axis, s.Point(photo["p"])) < 45]
        self.north = north(self.line.interpolate(.5, normalized=True).coords[0])
        self.off = self.offset()
        self.fronts = self.find_fronts()
        self.kept = {}

    def read(self, path):
        with rasterio.open(path) as grid:
            return grid.read(1, window=rasterio.windows.from_bounds(*self.box, grid.transform))

    def at(self, heights, east, up):
        return map_coordinates(heights, [self.box[3] - np.asarray(up) - .5, np.asarray(east) - self.box[0] - .5], order=0, mode="nearest")

    def offset(self):
        """How far the survey lies from the outlines of OSM near this street. It can be 2 m, in another direction in each street."""
        west, south, east, top = (int(v) for v in self.axis.buffer(40).bounds)
        high = np.kron(self.dsm - self.dtm > 3.5, np.ones((4, 4), bool))
        window = slice((self.box[3] - top) * 4, (self.box[3] - south) * 4), slice((west - self.box[0]) * 4, (east - self.box[0]) * 4)
        drawn = rasterize([(shape, 1) for _, shape in self.houses], out_shape=high.shape, transform=Affine(.25, 0, self.box[0], 0, -.25, self.box[3])).astype(bool)
        best = max(((np.roll(drawn, (-j, i), (0, 1))[window] == high[window]).mean(), i / 4, j / 4) for i in range(-12, 13) for j in range(-12, 13))
        return np.array(best[1:])

    def along(self, place):
        """The direction of the street at a place, to the north."""
        at = self.line.project(s.Point(place))
        way = unit(np.subtract(self.line.interpolate(min(self.line.length, at + 3)).coords[0], self.line.interpolate(max(0, at - 3)).coords[0]))
        return way if way[1] > 0 else -way

    def find_fronts(self):
        """The wall of each house that faces the street, as seen from there: its left end a and its right end b on the plan of OSM."""
        fronts = []
        for about, shape in self.houses:
            if shape.distance(self.axis) > 14 or shape.area < 20:
                continue
            ring = list(s.geometry.polygon.orient(max(s.get_parts(shape), key=lambda part: part.area)).exterior.coords)[:-1]
            best = None
            for a, b in zip(ring, ring[1:] + ring[:1]):
                wall = s.LineString([a, b])
                middle = wall.interpolate(.5, normalized=True)
                at = self.line.project(middle)
                if wall.length < 2.5 or middle.distance(self.line) > 16 or not 1 < at < self.line.length - 1:
                    continue
                way, to = unit(np.subtract(b, a)), np.subtract(self.line.interpolate(at).coords[0], middle.coords[0])
                if abs(way @ self.along(middle.coords[0])) > .85 and way[1] * to[0] - way[0] * to[1] > 0:
                    best = min(filter(None, (best, (middle.distance(self.line), a, b))), key=lambda found: found[0])
            if not best:
                continue
            # Go on over the next walls that run on in nearly the same direction.
            i, j, way = ring.index(best[1]), ring.index(best[2]), unit(np.subtract(best[2], best[1]))
            while unit(np.subtract(ring[i], ring[i - 1])) @ way > .97:
                i = (i - 1) % len(ring)
            while unit(np.subtract(ring[(j + 1) % len(ring)], ring[j])) @ way > .97:
                j = (j + 1) % len(ring)
            a, b = np.array(ring[i]), np.array(ring[j])
            key = f"way/{about['osm_way_id']}" if about.get("osm_way_id") else f"relation/{about['osm_id']}"
            # A house behind another one has no front on this street.
            middle, way = (a + b) / 2, unit(b - a)
            at = self.line.project(s.Point(middle))
            view = s.LineString([middle + np.array([way[1], -way[0]]) * .5, self.line.interpolate(at)])
            behind = any(other is not shape and other.intersection(view).length > 1 for _, other in self.houses)
            fronts.append({"house": key, "a": a, "b": b, "width": float(np.hypot(*(b - a))), "at": at, "behind": behind})
        return sorted(fronts, key=lambda front: front["at"])

    def groups(self):
        """Runs of photos that were aligned together and follow the street."""
        sets = {}
        for photo in self.photos:
            sets.setdefault((photo.get("merge_cc"), photo["sequence"]), []).append(photo)
        runs = []
        for photos in sets.values():
            photos.sort(key=lambda photo: photo["captured_at"])
            places, run = np.array([photo["p"] for photo in photos]), []
            for k, photo in enumerate([*photos, None]):
                follows = False
                if photo:
                    step = places[min(len(photos) - 1, k + 3)] - places[max(0, k - 3)]
                    follows = np.hypot(*step) > 2 and abs(unit(step) @ self.along(places[k])) > .93
                if follows and (not run or photo["captured_at"] - run[-1]["captured_at"] < 20000):
                    run.append(photo)
                    continue
                if len(run) >= 5 and np.hypot(*(run[-1]["p"] - run[0]["p"])) > 12:
                    runs.append(run)
                run = [photo] if follows else []
        return runs

    # The photos
    def small(self, photo):
        """A photo at half its size. The last few stay in memory."""
        if photo["id"] not in self.kept:
            if len(self.kept) > 3:
                self.kept.pop(next(iter(self.kept)))
            self.kept[photo["id"]] = picture(photo["id"])[:, ::2, ::2]
        return self.kept[photo["id"]]

    def look(self, image, photo, rays):
        """The colours of a photo along rays to the east, the north and up."""
        x, y, z = np.moveaxis(rays @ self.north @ photo["turn"].T, -1, 0)
        high, wide = image.shape[1:]
        spot = [(.5 + np.arctan2(y, np.hypot(x, z)) / np.pi) * high - .5, (np.arctan2(x, z) / 2 / np.pi + .5) * wide - .5]
        return np.stack([map_coordinates(band, spot, order=1, mode="grid-wrap") for band in image]).astype(float)

    def flat(self, photo, place, yaw, front, x0, x1, z0, z1, scale=10, full=False):
        """The wall of a front laid flat, from x0 to x1 along it and z0 to z1 above the pavement, with scale pixels for a metre."""
        a, b = front["a"] + self.off, front["b"] + self.off
        way = unit(b - a)
        x, z = np.meshgrid(np.arange(x0, x1, 1 / scale) + .5 / scale, np.arange(z1, z0, -1 / scale) - .5 / scale)
        east, up = a[0] + x * way[0] - place[0], a[1] + x * way[1] - place[1]
        c, t = np.cos(np.radians(yaw)), np.sin(np.radians(yaw))
        return self.look(picture(photo["id"]) if full else self.small(photo), photo, np.stack([c * east - t * up, t * east + c * up, z - EYE], -1))

    def seen(self, photo):
        """How high the edge of the sky stands, in degrees, for each degree clockwise from north."""
        path = ROOT / f"data/fronts/sky/{photo['id']}.npy"
        if path.exists():
            return np.load(path)
        angle, high = np.meshgrid(np.radians(np.arange(360.)), np.radians(np.arange(85, 0, -.5)))
        image = np.stack([median_filter(band, 3) for band in self.small(photo)])
        sky = is_sky(*self.look(image, photo, np.stack([np.sin(angle) * np.cos(high), np.cos(angle) * np.cos(high), np.sin(high)], -1)), 360)
        edge = np.zeros(360)
        for k in range(360):
            solid = 0
            for j in range(len(sky)):
                solid = 0 if sky[j, k] else solid + 1
                if solid >= 5:
                    edge[k] = 85 - .5 * (j - 4)
                    break
        edge = median_filter(edge, 5, mode="wrap")
        path.parent.mkdir(parents=True, exist_ok=True)
        np.save(path, edge)
        return edge

    def skyline(self, places, step):
        """The same edge as the survey has it, seen from each place."""
        angle = np.radians(np.arange(0, 360, step))
        far = np.concatenate([np.arange(2, 40, 1.), np.arange(40, 120, 2.)])
        east = places[:, 0, None, None] + far * np.sin(angle)[:, None]
        up = places[:, 1, None, None] + far * np.cos(angle)[:, None]
        eye = self.at(self.dtm, *places.T) + EYE
        return np.degrees(np.arctan2(self.at(self.dsm, east, up) - eye[:, None, None], far)).max(2).clip(0)

    # Step 1
    def fit_sky(self, run):
        """Move and turn a whole group until the skylines fit."""
        middle = np.mean([photo["p"] for photo in run], 0)
        way = self.along(middle)
        side = np.array([way[1], -way[0]])
        some = run[::max(1, len(run) // 12)]

        def scan(alongs, sides, yaws, step):
            error = np.zeros((len(yaws), len(alongs), len(sides)))
            moves = (np.array(alongs)[:, None, None] * way + np.array(sides)[None, :, None] * side).reshape(-1, 2)
            for photo in some:
                edge = self.seen(photo)[::step]
                for j, yaw in enumerate(yaws):
                    places = turned(photo["p"], middle, yaw) + moves
                    blocked = (self.at(self.dsm, *places.T) - self.at(self.dtm, *places.T) > 3) | (s.distance(self.axis, s.points(places)) > 11)
                    off = np.abs(np.roll(edge, round(yaw / step)) - self.skyline(places, step)).clip(0, 12).mean(1)
                    error[j] += np.where(blocked, 11, off).reshape(len(alongs), len(sides))
            return error / len(some)

        alongs, sides, yaws = np.arange(-36, 36.1, 1.5), np.arange(-9, 9.1, 1.5), (-3, 0, 3, 6)
        rough = scan(alongs, sides, yaws, 3)
        j, a, c = np.unravel_index(rough.argmin(), rough.shape)
        alongs, sides, yaws = alongs[a] + np.arange(-3, 3.1, .5), sides[c] + np.arange(-2, 2.1, .5), [yaws[j] + d for d in range(-3, 4)]
        fine = scan(alongs, sides, yaws, 1)
        j, a, c = np.unravel_index(fine.argmin(), fine.shape)
        return {"middle": middle, "way": way, "side": side, "along": float(alongs[a]), "aside": float(sides[c]), "yaw": float(yaws[j]),
                "error": float(fine.min()), "curve": (alongs, fine[j, :, c])}

    # Step 2
    def signs(self, run, fit):
        """For each photo and each front near it: the usual colour of each column in some bands, and how high the roofs look."""
        found = []
        for photo in run:
            place = turned(photo["p"], fit["middle"], fit["yaw"]) + fit["along"] * fit["way"] + fit["aside"] * fit["side"]
            for number, front in enumerate(self.fronts):
                a = front["a"] + self.off
                way = unit(front["b"] - front["a"])
                out = np.array([way[1], -way[0]])
                x, away = (place - a) @ way, (place - a) @ out
                if not (2 < away < 16 and -3 < x < front["width"] + 3):
                    continue
                image = self.flat(photo, place, fit["yaw"], front, x - 10, x + 10, -1, 20)
                r, g, b = image
                xs, zs = np.arange(x - 10, x + 10, .1)[:image.shape[2]] + .05, np.arange(20, -1, -.1)[:image.shape[1]] - .05
                leaf, sky = is_leaf(r, g, b), is_sky(r, g, b)
                colour = np.stack([np.log(r + 20) - np.log(g + 20), np.log(b + 20) - np.log(g + 20), np.log(image.sum(0) + 30) * .4])
                bands = []
                for low, high in BANDS:
                    rows = (zs > low) & (zs < high)
                    clear = ~(leaf | sky)[rows]
                    usual = np.nanmedian(np.where(clear, colour[:, rows], np.nan), 1)
                    bands.append(np.where(clear.mean(0) > .4, usual, np.nan))
                solid = ~sky
                stands = solid[:-2] & solid[1:-1] & solid[2:]
                first = np.where(stands.any(0), stands.argmax(0), 0)
                free = np.array([stands[:, k].any() and row > 2 and not leaf[row:row + 6, k].any() for k, row in enumerate(first)])
                behind = a + xs[:, None] * way - out * 1.5
                pavement = self.pavement(front)
                roofs = np.maximum(self.at(self.dsm, *behind.T), self.at(self.dsm, *(behind - out).T)) - pavement
                wall = (zs > 1) & (zs < 11)
                found.append({"photo": photo["id"], "front": number, "x": float(x), "away": float(away), "sense": float(np.sign(way @ fit["way"])), "xs": xs,
                              "bands": np.array(bands), "top": zs[first], "free": free, "roofs": roofs,
                              "leaf": float(leaf[wall][:, (xs > 0) & (xs < front["width"])].mean())})
        return found

    def pavement(self, front):
        """The ground in front of a house, above the sea."""
        a, b = front["a"] + self.off, front["b"] + self.off
        way = unit(b - a)
        return float(np.median(self.at(self.dtm, *(a + np.outer([.2, .5, .8], b - a) + np.array([way[1], -way[0]]) * 1.5).T)))

    def party_walls(self, front):
        """Where all houses on this side of the street begin and end, in metres along the front."""
        way = unit(front["b"] - front["a"])
        out, ends = np.array([way[1], -way[0]]), []
        for other in self.fronts:
            p, q = other["a"] - front["a"], other["b"] - front["a"]
            if (other["b"] - other["a"]) @ way > .8 * other["width"] and abs(p @ out) < 5 and -25 < p @ way < front["width"] + 25:
                ends += [p @ way, q @ way]
        walls = []
        for end in sorted(ends):
            if walls and end - walls[-1] < .6:
                walls[-1] = (walls[-1] + end) / 2
            else:
                walls.append(float(end))
        return np.array(walls)

    def fits(self, sign, walls):
        """How well one front fits for each move of its photo along the street: a line for each band, and one for the roofs."""
        xs, moves = sign["xs"], MOVE * sign["sense"]
        near, lines = np.abs(xs - sign["x"]) < 8.5, np.zeros((len(BANDS) + 1, len(MOVE)))
        for k, band in enumerate(sign["bands"]):
            here = near & np.isfinite(band[0])
            if here.sum() < 70:
                continue
            colours, places = band[:, here], xs[here]
            spread = lambda part: np.abs(part - np.median(part, 1)[:, None]).sum(0).clip(0, .8).sum()
            whole = max(spread(colours), 1e-6)
            for m, move in enumerate(moves):
                house = np.searchsorted(walls, places + move)
                lines[k, m] = (1 - sum(spread(colours[:, house == h]) for h in np.unique(house)) / whole) * here.sum() / 170
        free = sign["free"] & near
        if free.sum() > 60:
            lines[-1] = [-np.minimum(np.abs(sign["top"] - np.interp(xs + move, xs, sign["roofs"]))[free], 3).mean() for move in moves]
        return lines - lines.mean(1)[:, None]

    def solve(self, run, fit, signs):
        """One move and one slow drift for the group, and then a small move for each photo."""
        at = np.array([photo["p"] @ fit["way"] for photo in run])
        at -= at.mean()
        number, each = {photo["id"]: k for k, photo in enumerate(run)}, np.zeros((len(run), len(MOVE)))
        for sign in signs:
            each[number[sign["photo"]]] += WEIGHT @ self.fits(sign, self.party_walls(self.fronts[sign["front"]])) / (1 + sign["away"] / 12)
        sky = np.interp(fit["along"] + MOVE, *fit["curve"])
        prior = -2 * (sky - sky.min()) - np.maximum(0, np.abs(MOVE) - 3) * .5
        total = np.array([[sum(np.interp(move + drift * place, MOVE, line, left=line[0] - 1, right=line[-1] - 1) for place, line in zip(at, each))
                           for move in MOVE] for drift in DRIFT]) + prior - np.abs(DRIFT)[:, None] * 10
        chance = np.exp(SHARP * (total - total.max()))
        j, k = np.unravel_index(total.argmax(), total.shape)
        near = np.abs(MOVE - MOVE[k])
        places = {}
        for photo, place, line in zip(run, at, each):
            centre = MOVE[k] + DRIFT[j] * place
            own = line * SHARP - ((MOVE - centre) / JITTER) ** 2 / 2
            own = np.exp(own - own.max())
            move = float(own @ MOVE / own.sum())
            places[photo["id"]] = turned(photo["p"], fit["middle"], fit["yaw"]) + (fit["along"] + move) * fit["way"] + fit["aside"] * fit["side"]
        return {"sure": float(chance.sum(0)[near < .75].sum() / chance.sum()), "margin": float(total.max() - total[:, near > 2].max()),
                "size": len(run), "yaw": fit["yaw"], "places": places}

    def place(self, wanted=None, say=print):
        """Place all groups. wanted picks the photos of a run that matter."""
        self.solved = []
        for run in self.groups():
            run = [photo for photo in run if wanted(photo)] if wanted else run
            if len(run) < 5:
                continue
            fit = self.fit_sky(run)
            signs = self.signs(run, fit)
            answer = self.solve(run, fit, signs)
            self.solved.append((run, signs, answer))
            day = time.strftime("%Y-%m-%d", time.gmtime(run[0]["captured_at"] / 1000))
            say(f"  {day}, {len(run)} photos, moved {fit['along']:.0f} m along and {fit['aside']:.0f} m aside, turned {fit['yaw']:.0f} degrees, {answer['sure']:.2f} sure")

    def keep(self, path):
        """Write the places down, so that the next run does not have to find them again."""
        path.write_text(json.dumps([{
            "photos": [photo["id"] for photo in run], "signs": [{key: sign[key] for key in ("photo", "front", "x", "away", "leaf")} for sign in signs],
            "answer": answer | {"places": {key: place.tolist() for key, place in answer["places"].items()}}} for run, signs, answer in self.solved]))

    def recall(self, path):
        photos = {photo["id"]: photo for photo in self.photos}
        self.solved = [([photos[key] for key in entry["photos"]], entry["signs"],
                        entry["answer"] | {"places": {key: np.array(place) for key, place in entry["answer"]["places"].items()}}) for entry in json.loads(path.read_text())]

    # The fronts
    def strip(self, photo, place, yaw, front):
        """The colours of a front in cells of 0.1 by 0.5 m, to compare two photos."""
        image = self.flat(photo, place, yaw, front, -3, front["width"] + 3, 0, 11)
        r, g, b = image
        colour = np.stack([np.log(r + 20) - np.log(g + 20), np.log(b + 20) - np.log(g + 20), np.log(image.sum(0) + 30) * .4])
        colour[2] -= np.median(colour[2])
        clear = ~is_leaf(r, g, b)
        cells = []
        for row in range(0, 105, 5):
            part = clear[row:row + 5]
            cells.append(np.where(part.mean(0) > .5, np.nanmean(np.where(part, colour[:, row:row + 5], np.nan), 1), np.nan))
        return np.array(cells)

    def choose(self, only=None):
        """The best photo of each front, its place, and what makes it doubtful."""
        chosen = []
        for number, front in enumerate(self.fronts):
            if only and not only(front):
                continue
            able = []
            for run, signs, answer in self.solved:
                for sign in signs:
                    aside = abs(sign["x"] - front["width"] / 2)
                    if sign["front"] == number and aside < max(4.5, front["width"] / 2):
                        cost = sign["leaf"] + .04 * aside + .3 * (1 - answer["sure"]) + .25 * max(0, 6 - sign["away"])   # from close by, a small error is a large one
                        able.append((cost, sign, answer, next(photo for photo in run if photo["id"] == sign["photo"])))
            able.sort(key=lambda entry: entry[0])
            result = {"number": number, "house": front["house"], "front": front, "photos": [], "doubts": []}
            chosen.append(result)
            if not able:
                result["doubts"].append("no photo")
                continue
            _, sign, answer, photo = able[0]
            others = [entry for entry in able[1:] if entry[2] is not answer][:2] + [entry for entry in able[1:] if entry[2] is answer][:2]
            first, gaps = self.strip(photo, answer["places"][photo["id"]], answer["yaw"], front), []
            for _, _, its, other in others:
                gap = apart(first, self.strip(other, its["places"][other["id"]], its["yaw"], front))
                gaps += [] if gap is None else [gap]
            if answer["size"] < 10 and answer["margin"] < 2:
                result["doubts"].append(f"only {answer['size']} photos hold together")
            if answer["sure"] < .9:
                result["doubts"].append(f"the group is {answer['sure']:.2f} sure")
            if sign["leaf"] > .5:
                result["doubts"].append(f"leaves hide {sign['leaf']:.0%}")
            far = [gap for gap in gaps if abs(gap) > 1]
            if far and 2 * len(far) >= len(gaps):
                result["doubts"].append(f"another photo shows the front {abs(far[0]):.1f} m further {'right' if far[0] > 0 else 'left'}")
            if not gaps:
                result["doubts"].append("no second photo confirms it")
            result["photos"] = [(other, its["places"][other["id"]], its["yaw"]) for _, _, its, other in [able[0], *others[:1]]]
        return chosen


def apart(one, two):
    """How far two strips of one front are apart, in metres, or None when they cannot tell."""
    cost = []
    for k in range(-25, 26):
        wide = one.shape[-1]
        off = np.abs(one[..., max(0, k):wide + min(0, k)] - two[..., max(0, -k):wide + min(0, -k)]).sum(1)
        cost.append(np.nanmean(np.minimum(off, .8)) if np.isfinite(off).mean() > .25 else np.nan)
    cost = np.array(cost)
    if not np.isfinite(cost).any():
        return None
    best = int(np.nanargmin(cost))
    rest = cost[np.abs(np.arange(51) - best) > 6]
    return None if best in (0, 50) or np.nanmin(rest) - cost[best] < .012 else (best - 25) / 10
