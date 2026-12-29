"""The parts of Waterloo station that stand in front of it in Waterloo Road: the silver tube of the footbridge to the next
station, and the glass roof on steel columns between the front and the road.

It uses the frame, the levels and the plan of waterloo.py. The 1 m survey gives the heights and OSM the outlines. The
footbridge ends with a closed door over the pavement, because the next station has no model."""

from pathlib import Path

import numpy as np
import shapely as s
import shapely.ops

import waterloo
from kit import Model
from waterloo import BED, BRIDGE, CANOPIES, DOWN, FLOOR, LEVEL, LIP, PLATFORMS, SOUTH, UP, at, bar, cover, h, lane, post, quad, ribbon, wall

SILVER, STEEL, GLASS, CLEAR, DARK, STONE, BRICK, RED = "silver", "steel", "glass", "clear", "dark", "stone", "brick", "red"
MATERIALS = {SILVER: (0xA7ADB1, .5, .4), STEEL: (0x6B7174, .2, .6), GLASS: (0x8FA3AB, .1, .12), CLEAR: (0xDDE8E8, 0, .1), DARK: (0x2C2E31, .1, .7),
             STONE: (0xD5D1C8, 0, .8), BRICK: (0x74503F, 0, .9), RED: (0x8E4550, 0, .8)}
FAR = {name: look for name, look in MATERIALS.items() if name != CLEAR}
DEPTH = -.8
TOP = 17.4                                  # the floor of the bridge, level with the balcony inside

# The glass roof: u runs along Waterloo Road to the south, v from the road to the front.
CORNER, ALONG, IN = np.array([137.3, 122.66]), np.array([.615, -.788]), np.array([-.788, -.615])
START, PITCH, BAYS = 1.75, 9.1, 9
EAVE, CROWN, WALL_TOP = 17.6, 19.7, 10.9    # the survey, and the brick wall below the glass
FRONT = [(109.87, 113.88), (121.83, 103.75), (122.89, 104.88), (127.4, 99.9), (125.56, 97.48), (130.61, 90.96), (151.17, 66.96), (158.47, 56.54),
         (168.49, 44.13), (172.33, 41.18), (174.48, 37.44)]
OPEN = (1, 2, 5)                            # the arches that lead to the Underground and to the moving stairs
ROAD_END = 65.5                             # where the bridge ends, in metres from the hall
# The entrance of the Underground lies below the roof: 20 m wide, 16 m deep and 5.1 m high from e 131, n 111. Keep it free.
SECTION = [(-2.9, 17.5), (-2.9, 19.1), (-2.2, 19.95), (2.2, 19.95), (2.9, 19.1), (2.9, 17.5), (2.2, 16.6), (-2.2, 16.6)]


def place(u, v, z):
    return at(*(CORNER + ALONG * u + IN * v), z)


def reach(u):
    """How far the front stands from the road at u."""
    a = CORNER + ALONG * u
    line = s.LineString([a, a + IN * 40]).intersection(s.LineString(FRONT))
    return min(s.Point(a).distance(p) for p in s.get_parts(line))


def roof(m, detail):
    """Nine glass ridges across the side road."""
    edges = [START + PITCH * k for k in range(BAYS + 1)]
    deep = [reach(min(u, 80)) - .1 for u in edges]
    for k in range(BAYS):
        a, b, c = edges[k], edges[k + 1], (edges[k] + edges[k + 1]) / 2
        d = min(deep[k], deep[k + 1])
        low = [place(a, -.3, EAVE), place(b, -.3, EAVE), place(b, deep[k + 1], EAVE), place(a, deep[k], EAVE)]
        top = [place(c, 3.6, CROWN), place(c, d - 3.6, CROWN)]
        slopes = [(low[0], low[1], top[0], top[0]), (low[1], low[2], top[1], top[0]), (low[2], low[3], top[1], top[1]), (low[3], low[0], top[0], top[1])]
        for p, q, r, o in slopes:
            for x, y, name in ((0, .35, STEEL), (.35, .92, CLEAR), (.92, 1, STEEL)) if detail else ((0, 1, GLASS),):
                f = [p + (o - p) * x, q + (r - q) * x, q + (r - q) * y, p + (o - p) * y]
                for look, lift in ((UP, 0), (DOWN, -.08)):
                    if np.linalg.norm(f[2] - f[3]) < .02:
                        m.add(name, [[f[0], f[1], f[2]] if np.dot(np.cross(f[1] - f[0], f[2] - f[0]), look) > 0 else [f[0], f[2], f[1]]])
                    else:
                        quad(m, name, *(w + lift * UP for w in f), look)
            if detail:
                n = max(2, round(np.linalg.norm(q - p) / 1.5))
                for i in range(1, n):
                    u, w = p + (q - p) * i / n, o + (r - o) * i / n
                    ribbon(m, STEEL, u + .06 * UP, w + .06 * UP, .1, UP)
        if detail:
            bar(m, STEEL, top[0], top[1], .25, 4)
    for u, d in zip(edges, deep):
        # A girder below each valley, on a column at the road
        if detail:
            for z in (EAVE - .2, EAVE - 1.5):
                bar(m, STEEL, place(u, -.2, z), place(u, d, z), .22, 4)
            for i in range(8):
                x, y = d * i / 8, d * (i + 1) / 8
                bar(m, STEEL, place(u, x, EAVE - (.2 if i % 2 else 1.5)), place(u, y, EAVE - (1.5 if i % 2 else .2)), .13)
        e, n = CORNER + ALONG * u
        post(m, STEEL, e, n, WALL_TOP, EAVE, .22, 6 if detail else 3)


def street_wall(m, detail):
    """The brick wall along the road, with three open arches, and the glass above it."""
    first, last = START, START + PITCH * BAYS
    for look, v in ((-IN, -.3), (IN, .3)):
        for k in range(BAYS):
            a, b, c = first + PITCH * k, first + PITCH * (k + 1), first + PITCH * (k + .5)
            way = at(*look, LEVEL)
            t = np.linspace(np.pi, 0, 11 if detail else 3)
            half, rise = 2.9, 8.3
            arch = [(c - half, DEPTH), *((c + half * np.cos(x), rise - half + half * np.sin(x)) for x in t), (c + half, DEPTH)]
            if not detail:
                arch = [(c - half, DEPTH), (c - half, 7.2), (c + half, 7.2), (c + half, DEPTH)]
            shape = s.box(a, DEPTH, b, WALL_TOP)
            hole = s.Polygon(arch)
            opened = k in OPEN
            for part in s.get_parts(s.constrained_delaunay_triangles(shape.difference(hole) if opened or detail else shape)):
                c3 = [place(x, v, z) for x, z in list(part.exterior.coords)[:3]]
                m.add(BRICK, [c3 if np.dot(np.cross(c3[1] - c3[0], c3[2] - c3[0]), way) > 0 else c3[::-1]])
            if opened:
                if v < 0:
                    middle = np.mean([place(x, 0, z) for x, z in arch], axis=0)
                    for (x0, z0), (x1, z1) in zip(arch, arch[1:]):
                        p = place(x0, 0, z0)
                        quad(m, STONE, place(x0, -.3, z0), place(x1, -.3, z1), place(x1, .3, z1), place(x0, .3, z0), middle - (p + place(x1, 0, z1)) / 2)
            elif detail:
                # Dark louvres fill the others.
                for part in s.get_parts(s.constrained_delaunay_triangles(hole)):
                    c3 = [place(x, v * .3, z) for x, z in list(part.exterior.coords)[:3]]
                    m.add(DARK, [c3 if np.dot(np.cross(c3[1] - c3[0], c3[2] - c3[0]), way) > 0 else c3[::-1]])
                for z in np.arange(3.8, 7.4, .5) if v < 0 else ():
                    ribbon(m, STEEL, place(c - half + .1, v * .5, z), place(c + half - .1, v * .5, z), .1, way, False)
            if detail:
                for x0, x1 in zip(arch[1:-1], arch[2:-1]):
                    p, q = place(x0[0], v * 1.1, x0[1]), place(x1[0], v * 1.1, x1[1])
                    ribbon(m, STONE, p, q, .45, way, False)
                quad(m, STONE, place(a, v * 1.12, WALL_TOP - .5), place(b, v * 1.12, WALL_TOP - .5), place(b, v * 1.12, WALL_TOP), place(a, v * 1.12, WALL_TOP), way)
        quad(m, GLASS, place(first, v * .2, WALL_TOP), place(last, v * .2, WALL_TOP), place(last, v * .2, EAVE), place(first, v * .2, EAVE), at(*look, LEVEL))
        if detail:
            for u in np.arange(first, last + .1, PITCH / 6):
                ribbon(m, STEEL, place(u, v * .4, WALL_TOP), place(u, v * .4, EAVE), .12, at(*look, LEVEL), False)
            for z in (12.6, 14.3, 16):
                ribbon(m, STEEL, place(first, v * .42, z), place(last, v * .42, z), .12, at(*look, LEVEL), False)
            for k in range(BAYS):
                c = first + PITCH * (k + .5)
                p = [place(c + 4.3 * np.cos(x), v * .6, WALL_TOP + .2 + 5.6 * np.sin(x)) for x in np.linspace(np.pi, 0, 9)]
                for a, b in zip(p, p[1:]):
                    ribbon(m, STEEL, a, b, .3, at(*look, LEVEL), False)
    quad(m, STONE, place(first, -.36, WALL_TOP), place(last, -.36, WALL_TOP), place(last, .36, WALL_TOP), place(first, .36, WALL_TOP), UP)
    for u, way in ((first, -ALONG), (last, ALONG)):
        quad(m, BRICK, place(u, -.3, DEPTH), place(u, .3, DEPTH), place(u, .3, WALL_TOP), place(u, -.3, WALL_TOP), at(*way, LEVEL))


def bridge(m, detail):
    """The silver tube over the road, and the old red girder beside it."""
    p, q = np.array(BRIDGE[0]), np.array(BRIDGE[1])
    d = (q - p) / np.hypot(*(q - p))
    r = np.array([d[1], -d[0]])
    spot = lambda x, y, z: at(*(p + d * x + r * y), z)
    start = np.hypot(*(q - p)) - .7          # behind the front, which it meets at an angle
    rings = np.arange(start, ROAD_END + .1, (ROAD_END - start) / (16 if detail else 1))
    ring = SECTION + SECTION[:1]
    for (y0, z0), (y1, z1) in zip(ring, ring[1:]):
        look = at(*(r * (y0 + y1)), LEVEL + 3 * (z0 + z1 - 36.5))
        quad(m, SILVER, spot(start, y0, z0), spot(start, y1, z1), spot(ROAD_END, y1, z1), spot(ROAD_END, y0, z0), look)
        if detail:
            for x in rings:
                k = 1.02
                f = [spot(x + w, y * k, 18.2 + (z - 18.2) * k) for w, y, z in ((-.08, y0, z0), (-.08, y1, z1), (.08, y1, z1), (.08, y0, z0))]
                quad(m, STEEL, *f, look)
    # Inside
    for z, look, name in ((TOP, UP, STONE), (19.85, DOWN, STONE)):
        quad(m, name, spot(start, -2.2, z), spot(start, 2.2, z), spot(ROAD_END, 2.2, z), spot(ROAD_END, -2.2, z), look)
    for y, hand in ((-2.18, 1), (2.18, -1)):
        quad(m, STONE, spot(start, y, TOP), spot(ROAD_END, y, TOP), spot(ROAD_END, y, 19.85), spot(start, y, 19.85), at(*(r * hand), LEVEL))
        if detail:
            for z in (18.3, 18.42):
                bar(m, STEEL, spot(start, y + hand * .1, z), spot(ROAD_END, y + hand * .1, z), .07)
            for x in np.arange(start + 2, ROAD_END - 2, 3.2):
                quad(m, GLASS, *(spot(x + w, y + hand * .03, z) for w, z in ((0, 18.55), (2.4, 18.55), (2.4, 19.4), (0, 19.4))), at(*(r * hand), LEVEL))
    end = [spot(ROAD_END, y, z) for y, z in SECTION]
    for a, b in zip(end[1:], end[2:]):
        for name, way, back in ((SILVER, d, 0), (DARK, -d, .06)):
            t = [end[0], a, b]
            look = at(*way, LEVEL)
            t = t if np.dot(np.cross(t[1] - t[0], t[2] - t[0]), look) > 0 else t[::-1]
            m.add(name, [[w - at(*d, LEVEL) * back for w in t]])
    # Two steel legs beside the road
    for x in (44, ROAD_END - 1.5):
        for y in (-1.9, 1.9):
            e, n = p + d * x + r * y
            post(m, STEEL, e, n, DEPTH, 16.7, .38, 8 if detail else 4)
    # The girder of a line that is no longer used, on brick piers
    a, b = 44, 64
    m.prism(RED, lane(p + d * a - r * 6.2, p + d * b - r * 6.2, 2), h(8.3), h(11.2), STEEL)
    quad(m, DARK, *(spot(x, y, 8.3) for x, y in ((a, -8.2), (a, -4.2), (b, -4.2), (b, -8.2))), DOWN)
    for x in (a, b - 1.6):
        m.prism(BRICK, lane(p + d * x - r * 6.2, p + d * (x + 1.6) - r * 6.2, 2.1), h(DEPTH), h(8.3))
    if detail:
        for x in np.arange(a + .5, b, 1.5):
            for y, hand in ((-4.2, 1), (-8.2, -1)):
                quad(m, STEEL, *(spot(x + w, y + hand * .06, z) for w, z in ((-.06, 8.3), (.06, 8.3), (.06, 11.2), (-.06, 11.2))), at(*(r * hand), LEVEL))


def annex(m, detail):
    """The flat roof north of the bridge."""
    ring = [(112.6, 112.1), (111.6, 116), (131, 130.8), (133.6, 127.6)]
    m.prism(STEEL, ring, h(17.5), h(18))
    cover(m, STONE, s.Polygon(ring), 17.5, False)
    for e, n in ((130.6, 130.1), (112.4, 115.8)):
        post(m, STEEL, e, n, DEPTH, 17.5, .25, 8 if detail else 3)


def base(m):
    """Closes the simple file of the station itself, which has no room for it: walls from the tracks up to the floors beside
    them, and floors just below the tracks and round the platforms outside, so that nobody gets below the station."""
    t = np.concatenate([np.concatenate(parts) for parts in waterloo.build(False).tris.values() if parts])
    up = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 1] > 0
    def level(z):
        found = t[up & (abs(t[..., 1] + LEVEL - z) < .05).all(axis=1)][..., [0, 2]] * [1, -1]
        return s.union_all([p for p in s.polygons(found) if p.area > 1e-4]).buffer(.02, join_style="mitre").buffer(-.02, join_style="mitre")
    floors, beds = level(FLOOR), level(BED)
    edges = floors.boundary.intersection(beds.buffer(.4))
    for line in s.get_parts(s.line_merge(edges) if edges.geom_type != "LineString" else edges):
        if line.length > .2:
            wall(m, STONE, list(line.simplify(.06).coords), BED - .05, FLOOR + LIP)
    south = s.LineString(SOUTH)             # the tracks of the map begin there
    for a, b in PLATFORMS:
        wall(m, STONE, list(s.ops.substring(south, a, b).coords), BED - .3, FLOOR + LIP)
    cover(m, STEEL, beds.buffer(.6, join_style="mitre").simplify(.12), BED - .04)
    # The tracks of the map do not meet the edge everywhere, and two pieces of the floor leave a hairline.
    cover(m, STEEL, south.buffer(2.5, cap_style="flat", join_style="mitre"), BED - .06)
    cover(m, STEEL, s.LineString([(-34, 40), (-26, 59)]).buffer(.4, cap_style="flat"), FLOOR - .04)
    for ring in CANOPIES:
        cover(m, STEEL, s.Polygon(ring).buffer(.7, join_style="mitre").simplify(.2), BED - .2)


def build(detail):
    m = Model(MATERIALS if detail else FAR)
    roof(m, detail)
    street_wall(m, detail)
    bridge(m, detail)
    annex(m, detail)
    if not detail:
        base(m)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    build(True).save(here.with_suffix(".glb"))
    build(False).save(here.with_name(here.stem + "-far.glb"))
