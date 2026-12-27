"""Banks of rivers and docks: walls with a parapet or a railing, beaches at their feet, stairs down to the water,
slipways and piers.

The survey cannot tell a wall from a natural bank, so every bank of a river is a wall along its mapped outline.
README.md has the measurements. Everything here is in the coordinates of the tiles unless it says otherwise."""

import re

import numpy as np
import rasterio
import shapely as s
from rasterio.features import geometry_window, rasterize
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from shapely.ops import substring

from decks import DEPTH, polygonal, quads
from lidar import DTM
from models import replaced
from objects import element
from profiles import PATHS, metres, way_width
from scenery import cover, features, tidal
from spans import feet, standing

# The level of the Thames everywhere. It is the median of the survey in central London.
TIDE = np.float32(3.11)
# Metres from the paving behind to the top of a wall, its thickness, and how far it goes on below the water.
PARAPET = 1.1
THICK = .5
SUNK = 1
# How far in front of a deck the wall can cross the street.
DOOR = 2
# The survey blurs the edge of a wall by this many metres, and OSM can be out by a little more.
BLUR = 1.5
EDGE = 5
# Smaller islands are the feet of bridges. They keep their shape where no bridge model stands on them.
ISLAND = 1500
# In a dock, only islands this small are posts. The others are quays.
POST = 25
# Height of a beach above the water where it meets the wall.
BEACH = .7
# Height of a floating pier above the water, and the slope of the way down to it.
FLOAT = 1
GANGWAY = 1 / 8
# Water that has natural banks, unless its name says otherwise.
NATURAL = ("canal", "pond", "lake", "wastewater", "reservoir", "stream", "moat", "fish_pass")
# The ground right behind the edge of a dock is at least this much higher than the water. Without a telling name, it
# has to be higher still, and about level from there on.
QUAY = .5
UNNAMED = .8
LEVEL = .6
# Surfaces that carry people or cars, so they never lie on open water.
FIRM = ("pavement", "asphalt_path", "setts", "cobbles", "road", "paved_road", "sett_road", "cycleway", "paved_cycleway")


class Grid:
    """Heights on part of the 1 m grid. Its corner is in the coordinates of the tiles."""
    def __init__(self, corner, grid):
        self.corner, self.grid = np.array(corner), grid

    def __call__(self, xy):
        x, y = np.moveaxis(np.asarray(xy) - self.corner, -1, 0)
        return map_coordinates(self.grid, (y - .5, x - .5), order=1, mode="nearest")


def polygons(geometry, least=0):
    """The polygons over a least area. Snapping to a centimetre keeps their outlines from crossing themselves, and
    needles about as thin as that are left out."""
    # A buffer of -1 cm can lose a good shape with four corners, so go by the mean width.
    return [p for p in s.get_parts(s.set_precision(geometry, .01))
            if p.geom_type == "Polygon" and p.area > least and 2 * p.area > .015 * p.length]


def box_faces(shape, low, high):
    """Upright faces round a polygon and its flat top. low and high give the heights at a point."""
    shape = s.normalize(s.segmentize(shape, 2))
    walls = []
    for ring in s.get_rings(shape):
        xy = s.get_coordinates(ring)
        foot, top = low(xy), high(xy)
        walls.append(quads(xy[:-1], xy[1:], (foot[:-1], foot[1:]), (top[:-1], top[1:])))
    xy = s.get_coordinates(s.get_parts(s.constrained_delaunay_triangles(shape))).reshape(-1, 4, 2)[:, :3]
    return np.concatenate(walls), np.dstack((xy, high(xy)))


def tread_areas(line, width, count):
    """The treads of a flight, from its first point to its last."""
    return [substring(line, line.length * i / count, line.length * (i + 1) / count).buffer(width / 2, cap_style="flat")
            for i in range(count)]


def railing(lines, field):
    """Two rails and their posts along some lines, as (shape, lowest, highest). field has the ground below them."""
    for line in s.get_parts(s.line_merge(lines) if lines.geom_type == "MultiLineString" else lines):
        if line.geom_type not in ("LineString", "LinearRing") or line.length < 1:
            continue
        for p in polygons(line.buffer(.04, cap_style="flat", join_style="mitre"), .001):
            for height in (.6, 1.1):
                yield p, lambda xy, h=height: field(xy) + h, lambda xy, h=height: field(xy) + h + .08
        for d in np.linspace(.1, line.length - .1, max(2, round(line.length / 2))):
            yield s.Point(line.interpolate(d)).buffer(.05, cap_style="square"), field, lambda xy: field(xy) + 1.1


class Banks:
    def __init__(self, layers, flights, origin, heights, valid, land, smoothed):
        """Find the edge of the river and raise the land behind it to the level of the street. land is the area of
        the map. layers and flights are in British National Grid. Slipways are added to both."""
        self.origin, self.shape, self.map = np.array(origin), heights.shape, land
        self.level, self.piers, self.ends, self.basins = None, [], {}, []
        self.faces, self.tops = np.empty((0, 6, 3)), np.empty((0, 3, 3))
        self.dry = land
        self.water = self.beach = self.open = self.stairs = s.Polygon()
        river = s.transform(s.union_all(layers["river"]), self.local)
        self.docks = self.find_docks(river)
        basins = s.union_all([dock for dock, _ in self.docks], grid_size=.01)
        self.lakes = [lake for lake in layers["lake"]
                      if s.transform(lake, self.local).intersection(basins).area < .5 * lake.area]
        if river.is_empty and basins.is_empty:
            return
        self.level = TIDE
        # The edge of the map can cut across the river, and has no wall. It goes by whole cells, and the river does not.
        self.rim = land.boundary.buffer(1).union(s.box(*land.buffer(9).bounds).difference(land))
        river = river.union(river.buffer(1.5).intersection(self.rim)).buffer(0)
        def islands(water, largest):
            holes = [s.Polygon(ring) for p in polygons(water) for ring in p.interiors]
            return [hole for hole in holes if hole.area < largest]
        holes = islands(river, ISLAND) + [hole for dock, _ in self.docks for hole in islands(dock, POST)]
        self.thames = river.union(s.union_all(islands(river, ISLAND))).buffer(0)
        # The river and the docks are one body of water from here on, and tide has the level of the nearest part.
        self.river = s.union_all([river, basins, *holes], grid_size=.01).buffer(0) if self.docks else self.thames
        self.tide = np.full(self.shape, TIDE, dtype="float32")
        if self.docks:
            for dock, level in self.docks:
                self.tide[self.cells(dock)] = level
            self.tide = self.tide[tuple(distance_transform_edt(~self.cells(self.river), return_distances=False,
                                                              return_indices=True))]
        wet = self.cells(self.river.buffer(BLUR))
        smoothed[wet] = self.tide[wet]
        models = feet(self.origin, float(self.tide.max()))
        self.islets = s.union_all([hole for hole in holes if not models.query(hole, predicate="intersects").size])
        self.bank = self.river.boundary.difference(self.rim)
        self.valid = valid

        slipways = len(flights)
        for tags, line in features("pier_lines"):
            if "slipway" in (tags.get("leisure"), tags.get("waterway")) and line.length > 2:
                width = metres(tags.get("width"), 4)
                # Low treads pass for a ramp, and a car can drive over them.
                flights.append((line, width, round(line.length / .25)))
                layers["steps"].append(line.buffer(width / 2, cap_style="flat"))
        # The static map shows the beaches as gravel. Here they lie below the street.
        flats = s.union_all([shape.buffer(0) for tags, shape in features("areas") if tidal(tags)])
        layers["gravel"][:] = [p for p in layers["gravel"] if not flats.covers(p)]
        self.tidal = s.transform(flats, self.local)
        self.find_stairs(flights, slipways)
        self.jetties = self.find_piers()
        self.open = self.river.difference(self.find_quays(layers, self.jetties)).buffer(0)
        self.raise_land(heights, valid, smoothed)
        # The ends of road decks can stand in a dock. Until the ground there fits them, it is as high as the quay.
        basins = s.union_all([dock for dock, _ in self.docks]).difference(self.islets.buffer(2.5))
        self.wet_docks = self.cells(basins)
        if self.docks:
            dry = valid & ~self.cells(self.river)
            nearest = distance_transform_edt(~dry, return_distances=False, return_indices=True)
            smoothed[self.wet_docks] = smoothed[tuple(nearest)][self.wet_docks]

    def local(self, xy):
        return (np.asarray(xy) - self.origin) * [1, -1]

    def surface(self, xy):
        """The level of the nearest water."""
        col, row = np.moveaxis(np.asarray(xy).astype(int), -1, 0)
        return self.tide[row.clip(0, self.shape[0] - 1), col.clip(0, self.shape[1] - 1)]

    def find_docks(self, river):
        """The mapped waters that have upright walls, as (outline, level). The survey shows the walls."""
        found, unsure = [], []
        with rasterio.open(DTM) as src:
            for tags, shape in features("areas"):
                named = (tags.get("water") == "lock" or tags.get("waterway") == "dock"
                         or re.search(r"\b(Dock|Basin|Marina|Lock)\b", tags.get("name") or ""))
                if cover(tags) != "lake" or tags.get("water") in NATURAL and not named or shape.area < 500:
                    continue
                window = geometry_window(src, [shape], pad_x=12, pad_y=12)
                ground, transform = src.read(1, window=window), src.window_transform(window)

                def median(area):
                    values = ground[rasterize([area], ground.shape, transform=transform).astype(bool)]
                    values = values[abs(values) < 1000]
                    return np.median(values) if len(values) else np.nan
                level = median(shape.buffer(-3) if shape.buffer(-3).area > 50 else shape)
                near, behind = (median(shape.buffer(b).difference(shape.buffer(a))) for a, b in ((1, 2.5), (6, 10)))
                sure = named or near - level >= UNNAMED and behind - near < LEVEL
                if near - level >= QUAY:
                    water = s.transform(shape.buffer(0), self.local)
                    # The survey saw another tide in an inlet of the river.
                    tidal = tags.get("tidal") == "yes" or level < TIDE + QUAY and water.dwithin(river, .5)
                    (found if sure else unsure).append((water, TIDE if tidal else round(float(level), 2)))
        # What opens into a dock is part of it.
        docks = s.union_all([dock for dock, _ in found])
        return found + [(water, level) for water, level in unsure if water.dwithin(docks, .5)]

    def cells(self, shape, all_touched=False):
        """Which cells of the grid lie in a shape."""
        if shape.is_empty:
            return np.zeros(self.shape, dtype=bool)
        return rasterize([shape], out_shape=self.shape, all_touched=all_touched).astype(bool)

    def find_stairs(self, flights, slipways):
        """Pick out the flights that go down into the river, and which end of each is the foot. slipways is the number
        of the first slipway among them."""
        def depth(point):
            """Metres out from the bank, below zero on land."""
            point = s.Point(point)
            return point.distance(self.bank) * (1 if self.river.contains(point) else -1)

        self.flights, self.heads, landings = {}, [], []
        lines = [s.transform(line, self.local) for line, *_ in flights]
        for i, line in enumerate(lines):
            if line.geom_type != "LineString" or not line.dwithin(self.river, .1):
                continue
            ends = s.get_coordinates(line)[[0, -1]]
            depths = [depth(p) for p in ends]
            foot = int(np.argmax(depths))
            if depths[foot] < .3:
                continue
            width = flights[i][1]
            self.flights[i] = line, foot
            # The way on from the top goes over the wall, so there is no parapet.
            if depths[1 - foot] <= 0:
                xy = s.get_coordinates(line)[::1 if foot else -1][:2]
                down = (xy[1] - xy[0]) / np.linalg.norm(xy[1] - xy[0]) * 2 * THICK
                self.heads.append(s.LineString([xy[0] + .3 * down, xy[0] - down])
                                  .buffer(width / 2 + .4, cap_style="flat"))
                if i >= slipways:
                    # The bank can run at a slant there. Solid ground closes the wedge of water behind the top.
                    back = down / (2 * THICK) * width / 2
                    landings.append(s.LineString([xy[0], xy[0] - back]).buffer(width / 2, cap_style="flat"))
            # Stairs along the outside of the wall start from a landing.
            else:
                top = s.Point(ends[1 - foot])
                reach = s.get_coordinates(s.shortest_line(top, self.bank))
                on = reach[1] + (reach[1] - reach[0]) / max(np.linalg.norm(reach[1] - reach[0]), .01) * THICK * 1.1
                landings.append(s.LineString([reach[0], on]).buffer(width / 2 + .1, cap_style="square"))
        self.landings = s.union_all(landings)
        self.stairs = s.union_all([area for i, (line, _) in self.flights.items()
                                   for area in tread_areas(line, *flights[i][1:])], grid_size=.01)
        # A flight can be mapped in two parts, one above the other.
        self.upper, self.above = {}, []
        for i, (line, foot) in self.flights.items():
            top = s.get_coordinates(line)[-1 if foot == 0 else 0]
            for j, other in enumerate(lines):
                if j not in self.flights and other.geom_type == "LineString":
                    ends = s.get_coordinates(other)[[0, -1]]
                    joined = np.hypot(*(ends - top).T) < .05
                    if joined.any():
                        self.upper[i] = j, other, int(np.argmax(joined))
                        self.above.append(other.buffer(flights[j][1] / 2, cap_style="flat"))
                        break

    def find_piers(self):
        """Outlines of the piers over the water, as (area, whether it floats)."""
        gone = replaced()
        parts = [(tags, s.transform(p, self.local)) for tags, shape in features("piers")
                 if element(tags) not in gone for p in s.get_parts(shape)]
        ways = [(tags, line) for tags, line in features("pier_lines")
                if tags.get("man_made") == "pier" and f"way/{tags['osm_id']}" not in gone]
        parts += [(tags, s.transform(line, self.local).buffer(metres(tags.get("width"), 2.5) / 2, cap_style="flat"))
                  for tags, line in ways]
        parts = [(tags, shape) for tags, shape in parts if shape.intersects(self.river) and shape.area]
        # The way from the bank to a pier is often mapped as a footbridge.
        outlines = s.STRtree([shape for _, shape in parts])
        self.modelled = standing(self.origin).buffer(.3)
        for tags, line in features("ways"):
            if tags["highway"] in PATHS and tags["highway"] != "steps" and tags.get("bridge", "no") != "no":
                line = s.transform(line, self.local)
                if (line.length < 100 and line.intersection(self.river).length > .6 * line.length
                        and outlines.query(line, predicate="dwithin", distance=1).size
                        and line.intersection(self.modelled).length < .5 * line.length):
                    parts.append((tags, line.buffer(max(way_width(tags), 2) / 2, cap_style="flat")))
        floats = s.STRtree([shape for tags, shape in parts if tags.get("floating") == "yes"
                            or tags.get("public_transport") == "platform"])
        areas = s.union_all([shape for _, shape in parts], grid_size=.01).buffer(.3, join_style="mitre")
        areas = areas.buffer(-.3, join_style="mitre")
        return [(area, bool(floats.query(area, predicate="intersects").size)) for area in polygons(areas, 15)]

    def find_quays(self, layers, docks):
        """Paths and roads that reach out over the outline of the river stand on solid ground."""
        nearby = s.transform(self.river, lambda xy: xy * [1, -1] + self.origin)
        firm = s.STRtree([p for kind in FIRM for p in layers[kind]])
        firm = s.union_all(firm.geometries[firm.query(nearby, predicate="intersects")])
        firm = s.transform(firm, self.local).intersection(self.river)
        firm = firm.difference(s.union_all([self.stairs.buffer(.3), self.islets.buffer(2),
                                            *(area.buffer(1) for area, _ in docks)]))
        firm = firm.buffer(-.5, join_style="mitre").buffer(.5, join_style="mitre")
        return s.union_all([*(p for p in polygons(firm, 2) if p.dwithin(self.bank, .1)), self.landings], grid_size=.01)

    def raise_land(self, heights, valid, smoothed):
        """The survey blurs the wall into a slope. Carry the level behind it to the edge of the river instead."""
        wet = self.cells(self.river)
        away = distance_transform_edt(~wet)
        band = valid & (away > EDGE) & (away <= 2 * EDGE)

        def spread(mask, sigma):
            weight = gaussian_filter(mask.astype("float32"), sigma)
            total = gaussian_filter(np.where(mask, heights, 0).astype("float32"), sigma)
            return weight, np.divide(total, weight, out=np.zeros_like(total), where=weight > .001)

        weight, behind = spread(band, 4)
        nearest = distance_transform_edt(weight <= .001, return_distances=False, return_indices=True)
        behind = behind[tuple(nearest)]
        # Some of the slope can lie behind the outline.
        slope = (away <= EDGE) & (heights < self.tide + .6 * (behind - self.tide))
        seen = valid & (away > BLUR) & ~slope
        # A wall has a more even top than the ground, so smooth more towards the edge.
        (fine, level), (broad, even) = spread(seen, 2), spread(seen, 5)
        even = np.where(broad > .05, even, behind)
        share = np.clip((away - 4) / 5, 0, 1)
        level = np.where(fine > .05, share * level + (1 - share) * even, even)
        edge = ~wet & (away <= 2 * EDGE)
        smoothed[edge] = level[edge]
        # Land by the river is never under water.
        edge &= away <= 3
        smoothed[edge] = np.maximum(smoothed[edge], self.tide[edge] + .3)

    def ground(self, xy):
        return map_coordinates(self.land, (xy[..., 1] - .5, xy[..., 0] - .5), order=1, mode="nearest")

    def build(self, decks, smoothed):
        """Draw the banks, once the ground fits the road decks. Return the ground without its drop to the river."""
        if self.level is None:
            return smoothed
        self.land = smoothed.copy()
        # The feet of bridges keep the level of the water.
        out = self.cells(self.river) & ~self.cells(self.islets.buffer(2.5))
        away, nearest = distance_transform_edt(out | ~self.valid, return_indices=True)
        self.land[out & ~self.wet_docks] = smoothed[tuple(nearest)][out & ~self.wet_docks]
        smoothed[self.wet_docks] = self.tide[self.wet_docks]
        self.lay_beach(out, away)
        self.climb()
        self.build_piers(away)
        self.build_walls(decks)
        free = self.open.difference(self.islets)
        bodies = [(self.thames, TIDE), *self.docks]
        # OSM can map a marina inside a dock. The first one has what both cover.
        own = []
        for body, _ in bodies:
            covering = [other for other in own if other.intersection(body).area > 1]
            own.append(body.difference(s.union_all(covering)) if covering else body)
        # Each runs on under its banks, but not over another one.
        waters = []
        for body in own:
            taken = s.union_all([*waters, *(other for other in own if other is not body)])
            waters.append(free.intersection(body).buffer(BLUR).difference(taken))
        self.water = waters[0]
        self.basins = [(water, level) for water, (_, level) in zip(waters[1:], self.docks)]
        self.build_gates([(body, level) for body, (_, level) in zip(own, bodies)])
        land, stairs = self.map.difference(self.open.difference(self.islets)), self.stairs.intersection(self.open)
        # A sliver beside a tread would stand at the level of the street, but the top reaches the quay.
        inner = stairs.buffer(-.03)
        top = inner.buffer(.04, cap_style="flat", join_style="mitre").intersection(stairs).intersection(land.buffer(.04))
        self.dry = polygonal_union(land, inner, top)
        # A building that stands in the water reaches down to it.
        edge = self.cells(self.open.buffer(BLUR)) & self.cells(s.union_all(self.wet_buildings).buffer(1))
        smoothed[edge] = self.tide[edge]
        return self.land

    def sink(self, street):
        """Lower the ground in the docks to the water, for the far view."""
        if self.docks:
            under = self.cells(s.union_all([dock for dock, _ in self.docks]).intersection(self.open).buffer(-2))
            street[under] = self.tide[under]

    def build_gates(self, bodies):
        """Where two waters with different levels meet, a gate parts them."""
        for i, (body, level) in enumerate(bodies):
            for other, beside in bodies[i + 1:]:
                if abs(level - beside) < .02 or not body.dwithin(other, .3):
                    continue
                line = body.boundary.intersection(other.buffer(.3)).intersection(self.open.buffer(.3))
                high = max(level, beside) + (.5 if abs(level - beside) > QUAY else .02)
                for shape in polygons(line.buffer(.15, cap_style="flat"), .05):
                    faces, tops = box_faces(shape, lambda xy: np.full(xy.shape[:-1], min(level, beside) - SUNK),
                                            lambda xy: np.full(xy.shape[:-1], high))
                    self.faces, self.tops = np.concatenate([self.faces, faces]), np.concatenate([self.tops, tops])

    def lay_beach(self, out, away):
        """Beaches slope from the foot of the wall to below the water. The survey saw only high tide, so the height
        is a guess."""
        self.beach = self.tidal.intersection(self.open)
        self.shore = self.tide - np.float32(.5)
        if self.beach.is_empty:
            return
        # It runs on under the stairs that lead to it, up to the walls beside them.
        beside = [part.buffer(3) for part in s.get_parts(self.stairs) if part.dwithin(self.beach, 3)]
        self.beach = self.beach.union(s.union_all(beside).intersection(self.open), grid_size=.01)
        beyond = distance_transform_edt(self.cells(self.beach.buffer(1)) | ~out)
        near = self.cells(self.beach.buffer(3))
        rows, cols = np.nonzero(near)
        east, north = cols + self.origin[0], self.origin[1] - rows
        # Bend the edge of the water a little.
        ripple = .07 * np.sin(east / 7.3 + 2 * np.sin(north / 11)) + .05 * np.sin(north / 5.1 + 2 * np.sin(east / 9))
        share = away[near] / np.maximum(away[near] + beyond[near], 1)
        # It starts below the street, which can be low.
        top = gaussian_filter(np.clip(self.land - self.tide - .3, .25, BEACH), 3)[near]
        level = self.tide[near] + top + ripple - np.maximum(.07 * away[near], 2 * top * share)
        # Where it runs on under the land, it stays below it.
        level = np.where(out[near], level, np.minimum(level, self.land[near] - .2))
        self.shore[near] = np.maximum(level, self.tide[near] - .5)
        self.beach = self.beach.union(self.beach.buffer(BLUR).difference(self.open))

    def climb(self):
        """Heights at the first and last point of each flight that reaches the river."""
        shore = Grid((0, 0), self.shore)
        for i, (line, foot) in self.flights.items():
            ends = s.get_coordinates(line)[[0, -1]]
            # The treads stand a kerb's height above their level.
            low, high = shore(ends)[foot] - .1, self.ground(ends)[1 - foot]
            if i in self.upper:
                j, other, joint = self.upper[i]
                start = self.ground(s.get_coordinates(other))[0 if joint else -1]
                high = low + (start - low) * line.length / (line.length + other.length)
                self.ends[j] = (start, high) if joint else (high, start)
            self.ends[i] = (low, high) if foot == 0 else (high, low)

    def build_piers(self, away):
        """Piers meet the bank at its own level. A floating one slopes down to a pontoon, and others stand on posts."""
        shore = self.map.difference(self.open)
        walls, tops = [], []
        for area, floats in self.jetties:
            # People walk from one pier onto the next.
            others = s.union_all([other for other, _ in self.jetties if other is not area]).buffer(1)
            # Close the gap that is often left between a pier and the bank.
            joint = area.union(polygonal(shore.intersection(area.buffer(4), grid_size=.01)), grid_size=.01)
            joint = joint.buffer(.7, join_style="mitre").buffer(-.7, join_style="mitre")
            # A sliver at the joint can collapse to a line.
            area = polygonal(area.union(polygonal(joint.intersection(area.buffer(1.5), grid_size=.01)), grid_size=.01))
            area = polygonal(area.intersection(self.open.difference(self.islets), grid_size=.01))
            joined = area.intersects(self.stairs)
            area = area.intersection(self.map).difference(self.stairs.buffer(.02))
            if joined:
                # A strip left beside the stairs is too narrow for a railing.
                area = area.buffer(-.1, join_style="mitre").buffer(.1, join_style="mitre")
            for part in polygons(area, 15):
                x0, y0, x1, y1 = np.r_[np.floor(part.bounds[:2]) - 2, np.ceil(part.bounds[2:]) + 2].astype(int)
                x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, self.shape[1]), min(y1, self.shape[0])
                window = np.s_[y0:y1, x0:x1]
                land, far = self.land[window], away[window]
                cols, rows = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
                on = s.contains_xy(part, cols, rows)
                landed = part.dwithin(shore, .05)
                tide = float(self.surface(s.get_coordinates(part.representative_point())[0]))
                rest = tide + FLOAT
                if landed and not floats:
                    rest = max(rest, float(np.median(land[on & (far <= far[on].min() + 3)])))
                drop = land - rest
                fall = np.maximum(far - 1, 0) * GANGWAY / np.maximum(abs(drop), GANGWAY * 3)
                slope = np.maximum(0, 1 - fall) if landed else 0
                field = Grid((x0, y0), rest + drop * slope)
                # Stairs can go down to a pier and not into the water.
                for i, (line, foot) in self.flights.items():
                    end = s.get_coordinates(line)[-foot]
                    if part.dwithin(s.Point(end), .5):
                        heights = list(self.ends[i])
                        heights[foot] = float(field(end[None])[0])
                        self.ends[i] = tuple(heights)
                for shape, low, high in self.pier_parts(part, field, floats, shore, tide, others):
                    sides, top = box_faces(shape, low, high)
                    walls.append(sides)
                    tops.append(top)
                self.piers.append((part, field))
        self.faces, self.tops = np.concatenate([self.faces, *walls]), np.concatenate([self.tops, *tops])

    def pier_parts(self, part, field, floats, shore, tide, others):
        """Yield the edge, the hull or posts, and the railing of a pier as (shape, lowest, highest)."""
        def sunk(xy):
            return np.full(xy.shape[:-1], tide - SUNK)

        def under(xy):
            return field(xy) - DEPTH

        def over(xy):
            return field(xy) + .05
        # Its deck covers the top of the edge, which is a little lower.
        edge = part.difference(part.buffer(-.15, join_style="mitre"))
        far = s.distance(s.points(s.get_coordinates(part)), shore).max()
        reach = max(0, (float(np.max(field.grid)) - tide - FLOAT) / GANGWAY) + 1
        hull = part.difference(shore.buffer(reach)) if floats and far > reach else s.Polygon()
        for p in polygons(edge.difference(hull), .01):
            yield p, under, over
        for p in polygons(edge.intersection(hull), .01):
            yield p, sunk, over
        # A shape that keeps its grid can vanish when it is shrunk.
        rim = s.set_precision(part, 0).buffer(-.1, join_style="mitre").boundary
        rim = rim.difference(s.union_all([shore.buffer(.15), self.stairs.buffer(.15), others]))
        yield from railing(rim, field)
        if not floats:
            inner = part.buffer(-.8, join_style="mitre").boundary.difference(shore.buffer(2))
            for line in s.get_parts(inner):
                for d in np.arange(.5, line.length, 6):
                    yield line.interpolate(d).buffer(.2, cap_style="square"), sunk, under

    def level_with(self, field, lines):
        """The parts of some lines where the ground is less than a metre above a pier. People walk across there."""
        parts = s.get_parts(s.segmentize(lines, 1))
        steps = [np.stack([xy[:-1], xy[1:]], axis=1) for xy in map(s.get_coordinates, parts) if len(xy) > 1]
        if not steps:
            return s.LineString()
        steps = np.concatenate(steps)
        close = (self.ground(steps) - field(steps) < 1).all(axis=1)
        return s.union_all(s.linestrings(steps[close]))

    def build_walls(self, decks):
        """A wall stands along the bank, from below the water to a parapet above the street. It stops at stairs. It
        has no parapet at a pier, at a building on the edge or under a road deck. A dock has a railing instead, with
        openings for the ways that lead over the edge."""
        ring = self.open.simplify(.05).buffer(THICK, join_style="mitre", mitre_limit=2)
        ring = ring.difference(self.open).difference(self.islets.buffer(1)).difference(self.rim)
        # It runs in under the edge of the treads, or there is a gap to see through.
        ring = ring.difference(s.union_all([self.stairs, *self.above]).buffer(-.1, join_style="mitre"))
        edge = self.open.boundary
        flush = [line.buffer(THICK + .1, cap_style="flat") for area, field in self.piers
                 for line in s.get_parts(s.line_merge(self.level_with(field, edge.intersection(area.buffer(.3)))))
                 if line.length > .5]
        flush += self.heads
        self.wet_buildings = []
        for tags, shape in features("buildings"):
            if (tags.get("building") in (None, "no", "roof") or tags.get("location") == "underground"
                    or tags.get("min_height") or tags.get("building:min_level")):
                continue
            shape = s.transform(shape, self.local)
            if not shape.dwithin(edge, .8):
                continue
            self.wet_buildings.append(shape)
            for line in s.get_parts(s.line_merge(edge.intersection(shape.buffer(.8)))):
                if line.geom_type == "LineString" and line.length > 2:
                    flush.append(substring(line, .7, line.length - .7).buffer(THICK + .1, cap_style="flat"))
        spans = [(deck.area.buffer(.35), deck) for deck in decks if deck.area.dwithin(edge, 1)]

        def sunk(xy):
            return self.surface(xy) - SUNK

        parts = []
        for area, deck in spans:
            # The ground is lower under a deck.
            def under(xy, deck=deck):
                return np.maximum(deck.field(xy) - DEPTH - .03, self.surface(xy))

            def beside(xy, under=under, rim=area.buffer(2).boundary):
                near = s.get_coordinates(s.shortest_line(s.points(xy), rim)).reshape(*xy.shape[:-1], 2, 2)[..., 1, :]
                return np.minimum(self.ground(near) + PARAPET, under(xy))
            # A bridge model is open below, so the wall goes on at the height that it has beside the bridge.
            open_below = deck.bare.buffer(.5)
            parts.append((ring.intersection(area).difference(open_below), under))
            parts.append((ring.intersection(area).intersection(open_below), beside))
            ring = ring.difference(area)
        # The mapped bank can cross the street in front of a deck. The wall stays just below the street there.
        doors = s.union_all([mouth.buffer(DOOR, cap_style="flat") for deck in decks
                             for mouth, (*_, other) in zip(deck.mouths, deck.joints) if other < 0])
        parts.append((ring.intersection(doors), lambda xy: self.ground(xy) - .05))
        ring = ring.difference(doors)
        low = s.union_all(flush)
        # Keep it just behind the wall of a building.
        parts.append((ring.intersection(low).difference(self.open.buffer(.04)), lambda xy: self.ground(xy) + .1))
        ring = ring.difference(low)
        docks = s.union_all([dock for dock, _ in self.docks]).buffer(1).difference(self.thames.buffer(1))
        parts.append((ring.difference(docks), lambda xy: self.ground(xy) + PARAPET))
        quays, over = ring.intersection(docks), s.Polygon()
        if self.docks:
            line = self.open.simplify(.05).buffer(THICK / 2, join_style="mitre", mitre_limit=2).boundary
            line = line.intersection(quays.buffer(.05))
            # Only a way that leads over the edge opens it, and not one along the quay.
            ways = [(s.transform(way, self.local), way_width(tags) / 2 + .3) for tags, way in features("ways")]
            crossing = s.STRtree([way for way, _ in ways]).query(line, predicate="intersects")
            over = s.union_all([ways[i][0].buffer(ways[i][1]) for i in crossing])
        parts.append((quays.difference(over), lambda xy: self.ground(xy) + .1))
        parts.append((quays.intersection(over), lambda xy: self.ground(xy) - .05))
        built = [box_faces(p, sunk, high) for shape, high in parts for p in polygons(shape, .01)]
        if self.docks:
            # A foot bridge with a model can be wider than its way.
            line = line.difference(over).difference(self.modelled)
            built += [box_faces(*part) for part in railing(line, self.ground)]
        self.faces = np.concatenate([self.faces, *(faces for faces, _ in built)])
        self.tops = np.concatenate([self.tops, *(tops for _, tops in built)])


def polygonal_union(*shapes):
    return s.union_all([p for shape in shapes for p in polygons(shape)], grid_size=.01).buffer(0)
