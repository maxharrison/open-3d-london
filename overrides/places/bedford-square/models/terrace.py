"""One house of Bedford Square with parameters, and the terrace that repeats it. The four scripts beside this file say which
houses stand where. Thomas Leverton and others built the square from 1775 to 1783.

u goes along the front from left to right, seen from the square. v goes into the house from the front. z is above sea level.
All are in metres. OSM gives the plan of every house, its front area and the side of its door. The survey gives the roof, the
chimneys and the parts at the back. The photos give the front."""

from copy import copy
from dataclasses import dataclass
from itertools import groupby

import numpy as np
import shapely as s
import shapely.ops

from kit import Front, Model

BRICK, DARK, WHITE, STONE, GLASS, IRON, SLATE, RED = "brick", "brick:dark", "white", "stone", "glass", "iron", "slate", "red"
MATERIALS = {BRICK: (0x74654F, 0, .9), DARK: (0x57514A, 0, .9), WHITE: (0xE3E0D6, 0, .75), STONE: (0xB9B2A3, 0, .85), GLASS: (0x3A4146, .1, .25),
             IRON: (0x222327, .1, .6), SLATE: (0x55585E, 0, .7), RED: (0x9A4A38, 0, .85)}
FOOT = 22.2                                 # the foot of all walls


@dataclass(frozen=True)
class Size:
    """The heights of a house. The windows have a bottom and a top, and the roof is a line of (v, z). The windows, the band and the
    front come from photos taken straight on, the roof and the chimneys from the survey."""
    band: float = 32.1                      # the middle of the band over the ground floor
    low: tuple = (28.75, 31.35)
    first: tuple = (32.4, 35.75)
    second: tuple = (37.5, 39.45)
    parapet: float = 40.9
    roof: tuple = ((.35, 40.9), (.35, 40.45), (.75, 40.45), (1.35, 42.2), (4.4, 44.1), (7.3, 42.95), (10.8, 44.35), (14.2, 43))
    chimney: float = 45.8
    stacks: tuple = (3.9, 10.7)             # the middle of the two chimneys on a party wall
    door: tuple = (.98, 30.35)              # half the width of a round-headed door, and where its arch starts


TALL = Size()


def head(c, half, z0, spring, rise=None, steps=8):
    """The outline of an opening with a round or a flatter head."""
    rise = half if rise is None else rise
    t = np.linspace(0, np.pi, steps + 1)
    return s.Polygon([(c - half, z0), (c + half, z0), *((c + half * np.cos(a), spring + rise * np.sin(a)) for a in t)])


class Face(Front):
    """A wall between two places. It counts from the first, in u along the front, and the heights are above sea level."""
    def __init__(self, t, a, b, inside):
        a, b = np.asarray(a, float), np.asarray(b, float)
        step = (b - a) / np.linalg.norm(b - a)
        super().__init__(t.m, *(t.plan(q) for q in (a, a + step, inside)))
        self.level, self.size = t.level, np.linalg.norm(b - a)

    def at(self, a, h, d):
        return super().at(a, h - self.level, d)

    def map(self, sh, d):
        return super().map(np.asarray(sh, float) - [0, self.level], d)

    def back(self, d):
        """The same face, moved into the house."""
        f = copy(self)
        f.a = self.a - self.out * d
        return f


class Terrace:
    def __init__(self, corner, along, level, simple=False):
        """corner is the place of u = 0, v = 0, seen from the origin of the entry. along is the direction of u."""
        self.m, self.level, self.simple = Model(MATERIALS), level, simple
        self.corner, self.u = np.asarray(corner, float), np.asarray(along, float) / np.linalg.norm(along)
        self.v = np.array([-self.u[1], self.u[0]])
        self.blocks = []                        # the parts with windows at the back, as (ring, top)

    def plan(self, q):
        return self.corner + q[0] * self.u + q[1] * self.v

    def at(self, u, v, z):
        e, n = self.plan((u, v))
        return np.array([e, z - self.level, -n])

    def way(self, u, v, z=0):
        return self.at(u, v, z) - self.at(0, 0, 0)

    def face(self, *a):
        return Face(self, *a)

    def quad(self, name, a, b, c, d, look):
        """A face with four corners that looks the given way."""
        f = np.array([[a, b, c], [a, c, d]])
        self.m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])

    def box(self, name, u0, u1, v0, v1, z0, z1, skip=(0,)):
        self.m.hexa(name, [self.at(a, b, z) for z in (z0, z1) for a, b in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))], skip)

    def flat(self, name, shape, z):
        """A face that looks up. z is a height, or a height for each place."""
        for part in s.get_parts(shape):
            if part.geom_type == "Polygon" and part.area > .01:
                for q in s.get_parts(s.constrained_delaunay_triangles(part)):
                    c = np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3]
                    self.m.add(name, [self.at(*p, z(p) if callable(z) else z) for p in c])

    def sweep(self, name, u0, u1, line):
        """A roof that keeps its (v, z) section from u0 to u1. It looks up, or to the back where it is upright."""
        for (v0, z0), (v1, z1) in zip(line, line[1:]):
            self.quad(name, self.at(u0, v0, z0), self.at(u1, v0, z0), self.at(u1, v1, z1), self.at(u0, v1, z1), self.way(0, z0 - z1, v1 - v0 + 1e-6 * (v1 == v0)))

    def section(self, name, u, line, look):
        """The end of a house, below a (v, z) section."""
        f = s.Polygon([(line[0][0], FOOT), *line, (line[-1][0], FOOT)])
        for q in s.get_parts(s.constrained_delaunay_triangles(f)):
            c = [self.at(u, *p) for p in list(q.exterior.coords)[:3]]
            self.m.add(name, c if np.dot(np.cross(c[1] - c[0], c[2] - c[0]), self.way(look, 0)) > 0 else c[::-1])

    def block(self, name, ring, z, top=SLATE, foot=FOOT, ridge=None):
        """A part at the back with a flat roof, or with a ridge along u at that height."""
        self.blocks.append((ring, z))
        shape = s.geometry.polygon.orient(s.remove_repeated_points(s.Polygon(ring)))
        c = np.asarray(shape.exterior.coords)
        v0, v1 = c[:, 1].min(), c[:, 1].max()
        rise = lambda q: z if ridge is None else z + (ridge - z) * (1 - abs(2 * (q[1] - v0) / (v1 - v0) - 1))
        if ridge is not None:
            middle = s.LineString([(c[:, 0].min() - 1, (v0 + v1) / 2), (c[:, 0].max() + 1, (v0 + v1) / 2)])
            halves = s.get_parts(s.ops.split(shape, middle))
        else:
            halves = [shape]
        for half in halves:
            self.flat(top, half, rise)
            h = np.asarray(s.geometry.polygon.orient(half).exterior.coords)
            for a, b in zip(h, h[1:]):
                if ridge is not None and abs(a[1] - (v0 + v1) / 2) < 1e-6 and abs(b[1] - (v0 + v1) / 2) < 1e-6:
                    continue
                self.quad(name, self.at(*a, foot), self.at(*b, foot), self.at(*b, rise(b)), self.at(*a, rise(a)), self.way(b[1] - a[1], a[0] - b[0]))

    # The front.
    def window(self, f, c, half, z0, z1, rows, arch=None, d=-.1):
        """A sash window. Its white box lies almost level with the wall. arch is the material of the brick over it."""
        hole, pane = s.box(c - half, z0, c + half, z1), s.box(c - half + .1, z0 + .08, c + half - .1, z1 - .1)
        f.relief(WHITE, hole.difference(pane), d, -.02, "holes")
        f.relief(GLASS, pane, d, d, "none")
        for k in (-1, 1):
            f.relief(WHITE, s.box(c + k * (half - .1) / 3 - .018, z0 + .08, c + k * (half - .1) / 3 + .018, z1 - .1), d + .03, d + .03, "none")
        for k in range(1, rows):
            z, w = z0 + (z1 - z0) * k / rows, .035 if 2 * k == rows else .018
            f.relief(WHITE, s.box(c - half + .1, z - w, c + half - .1, z + w), d + .035, d + .035, "none")
        f.box(WHITE, c - half - .07, c + half + .07, z0 - .13, z0, -.05, .08, (4,))
        if arch:
            f.relief(arch, s.Polygon([(c - half, z1), (c + half, z1), (c + half + .16, z1 + .32), (c - half - .16, z1 + .32)]), .012, .012, "none")
        return hole

    def leaf(self, f, c, floor, half, top, colour, d=-.22):
        """A door with six panels, white posts and a narrow light on each side, all below one beam."""
        side = min(.52, half - .1)
        f.relief(colour, s.box(c - side, floor, c + side, top), d, d, "none")
        for k in (-1, 1):
            for z0, z1 in ((.2, .75), (.95, 1.6), (1.75, 2.2)):
                f.relief(colour, s.box(c + k * side / 2 - .16, floor + z0, c + k * side / 2 + .16, floor + z1), d + .04, d + .04, "none")
            a, b = sorted((c + k * side, c + k * (side + .12)))
            f.box(WHITE, a, b, floor, top, d, d + .1, (0, 1, 4))
            a, b = sorted((c + k * (side + .12), c + k * half))
            if half < .8:
                f.relief(WHITE, s.box(a, floor, b, top), d + .02, d + .02, "none")
            else:
                f.relief(WHITE, s.box(a, floor, b, floor + .75), d + .02, d + .02, "none")
                f.relief(GLASS, s.box(a, floor + .75, b, top), d, d, "none")
        f.box(WHITE, c - half, c + half, top, top + .24, d - .05, d + .16, (4,))

    def fan(self, f, c, half, spring, d=-.2):
        """The half round light over a door, with bars like a fan."""
        fan, middle = head(c, half, spring, spring), s.Point(c, spring)
        f.relief(GLASS, fan, d, d, "none")
        for r in (.3 * half, .72 * half):
            f.relief(WHITE, fan.intersection(middle.buffer(r + .02, quad_segs=3).difference(middle.buffer(r - .02, quad_segs=3))), d + .03, d + .03, "none")
        for a in np.radians(np.linspace(0, 180, 8)[1:-1]):
            f.relief(WHITE, s.LineString([(c + r * np.cos(a), spring + r * np.sin(a)) for r in (.3 * half, half)]).buffer(.016, cap_style="flat"), d + .035, d + .035, "none")

    def door(self, f, c, floor, colour, half, spring):
        """A round-headed door. White blocks of rough Coade stone alternate with brick round it, and a head looks down from the top."""
        hole = head(c, half, floor, spring)
        self.leaf(f, c, floor, half, spring - .24, colour)
        self.fan(f, c, half, spring)
        f.relief(WHITE, head(c, half + .13, floor, spring).difference(hole), -.25, .05)
        for k in (-1, 1):
            for j in range(4):
                z = floor + .02 + j * (spring - floor) / 4
                a, b = sorted((c + k * (half + .05), c + k * (half + .46)))
                f.box(WHITE, a, b, z, z + .33, 0, .12, (4,))
        for a in np.radians((14, 41, 67, 113, 139, 166)):
            r = np.array([(half + .05, -.12), (half + .5, -.115), (half + .5, .115), (half + .05, .12)])
            f.relief(WHITE, s.Polygon([(c + p * np.cos(a + q), spring + p * np.sin(a + q)) for p, q in r]), 0, .12)
        f.relief(WHITE, s.Polygon([(c - .14, spring + half), (c + .14, spring + half), (c + .23, spring + half + .58), (c - .23, spring + half + .58)]), 0, .2)
        f.bump(WHITE, c, spring + half + .32, .17, .2, .12, 6)
        return hole

    def portal(self, f, c, floor, colour=IRON):
        """The wide white doorcase of no 1, with two niches, two roses and a cornice."""
        hole = head(c, .74, floor, 30.45)
        self.leaf(f, c, floor, .74, 30.2, colour, -.3)
        self.fan(f, c, .74, 30.45, -.28)
        niches = [head(c + k * 1.2, .24, 28.95, 30.05, steps=6) for k in (-1, 1)]
        f.relief(WHITE, s.box(c - 1.62, FOOT, c + 1.62, 31.9).difference(s.union_all([hole, *niches])), -.3, .22)
        for n in niches:
            f.relief(STONE, n, -.02, -.02, "none")
        for k in (-1, 1):
            f.relief(WHITE, s.Point(c + k * 1.2, 31.1).buffer(.24, quad_segs=3), .22, .27)
            a, b = sorted((c + k * .76, c + k * 1.68))
            f.box(WHITE, a, b, 30.4, 30.55, .2, .3, (4,))
        f.box(WHITE, c - 1.68, c + 1.68, 31.55, 31.65, .2, .28, (4,))
        f.cornice(WHITE, c - 1.8, c + 1.8, 31.85, 32.3, .4, .1)
        return s.box(c - 1.62, FOOT, c + 1.62, 31.9)

    def doorcase(self, f, c, floor, colour=IRON, top=30.2):
        """A square door between two white pilasters with a cornice, as in Bayley Street."""
        self.leaf(f, c, floor, .62, 29.75, colour)
        f.relief(GLASS, s.box(c - .62, 29.99, c + .62, top), -.2, -.2, "none")
        for k in (-1, 1):
            a, b = sorted((c + k * .62, c + k * .95))
            f.box(WHITE, a, b, floor, top, 0, .16, (4,))
        f.box(WHITE, c - 1, c + 1, top, top + .55, 0, .2, (4,))
        f.reveal(WHITE, s.box(c - .62, floor, c + .62, top), -.25)
        f.cornice(WHITE, c - 1.12, c + 1.12, top + .55, top + .95, .35, .05)
        return s.box(c - .62, floor, c + .62, top)

    def balcony(self, f, a, b, z, out=.4, tall=.8, floor=None):
        """An iron balcony. floor is the material of a slab on brackets below it."""
        if floor:
            f.box(floor, a, b, z - .13, z, 0, out + .06)
            for c in np.linspace(a + .3, b - .3, 2 if b - a < 2 else 4):
                f.box(floor, c - .07, c + .07, z - .4, z - .13, 0, out - .1, (1, 4))
        else:
            f.box(IRON, a, b, z, z + .05, 0, out, (4,))
        f.box(IRON, a, b, z + tall - .04, z + tall, out - .04, out, (0, 3, 4, 5))
        for x in (a, b - .04):
            f.box(IRON, x, x + .04, z + tall - .04, z + tall, 0, out, (0, 2, 4))
        n = max(2, round((b - a) / .22))
        for k in range(n + 1):
            x = a + .02 + k * (b - a - .04) / n
            f.box(IRON, x - .015, x + .015, z, z + tall, out - .035, out - .005, (0, 1, 4) if k in (0, n) else (0, 1, 3, 4, 5))

    def balustrade(self, f, u0, u1, z0, z1):
        """A white balustrade with a post at both ends and two between."""
        f.box(WHITE, u0, u1, z0, z0 + .2, -.3, .06, (0,))
        f.box(WHITE, u0, u1, z1 - .16, z1, -.3, .08)
        posts = np.linspace(u0 + .35, u1 - .35, 4)
        for k, c in enumerate(posts):
            w = .35 if k in (0, 3) else .28
            f.box(WHITE, c - w, c + w, z0 + .2, z1 - .16, -.26, .07, (0, 1))
        for a, b in zip(posts, posts[1:]):
            n = round((b - a - .7) / .27)
            for k in range(n):
                x = a + .35 + (k + .5) * (b - a - .7) / n
                f.box(WHITE, x - .07, x + .07, z0 + .2, z1 - .16, -.18, -.04, (0, 1))

    def pipe(self, f, u, z1, z0=28):
        """A black downpipe with its hopper."""
        f.box(IRON, u - .055, u + .055, z0, z1, .03, .14, (0, 1, 4))
        f.box(IRON, u - .16, u + .16, z1 - .1, z1 + .2, .02, .24, (4,))

    def area(self, u0, u1, v0, v1, ground, sides):
        """The sunk area beside a house. The map cannot be cut, so a dark floor behind the railing stands for it. sides says which
        sides have a railing: left, right, front or back."""
        z = ground + .12
        if self.simple:
            self.box(IRON, u0, u1, v0, v1, FOOT, z + 1, (0,) if v1 else (0, 4))
            return
        self.quad(IRON, *(self.at(a, b, z - .02) for a, b in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))), self.way(0, 0, 1))
        for side, a, b in (("left", (u0, v1), (u0, v0)), ("front", (u0, v0), (u1, v0)), ("right", (u1, v0), (u1, v1)), ("back", (u1, v1), (u0, v1))):
            if side not in sides:
                continue
            f = Face(self, a, b, ((u0 + u1) / 2, (v0 + v1) / 2))
            f.box(WHITE, 0, f.size, FOOT, z, -.2, .03, (0,))
            f.box(IRON, 0, f.size, z + .9, z + .95, -.1, -.05, (0, 3, 5))
            n = max(2, round(f.size / .25))
            for k in range(n):
                x = (k + .5) * f.size / n
                f.box(IRON, x - .015, x + .015, z, z + 1.08, -.09, -.06, (0, 1, 4))

    def path(self, u0, u1, deep, ground, floor):
        """The stone path to a door between two areas, with steps at the street."""
        n = max(1, round((floor - ground) / .16))
        if self.simple:                         # a slope that people can walk up
            run = max(.45, (floor - ground) * 1.4) - deep
            self.quad(STONE, *(self.at(a, b, floor) for a, b in ((u0, run), (u1, run), (u1, 0), (u0, 0))), self.way(0, 0, 1))
            self.quad(STONE, *(self.at(a, b, z) for a, b, z in ((u0, -deep - .1, ground), (u1, -deep - .1, ground), (u1, run, floor), (u0, run, floor))), self.way(0, 0, 1))
            return                              # the areas hide its sides
        for k in range(n):
            low, high = (ground + (floor - ground) * j / n for j in (k, k + 1))
            self.box(STONE, u0, u1, -deep - .1 + k * .27, .02, low if k else FOOT, high, (0, 4))

    # The roof.
    def dormer(self, c, z0, z1, half=.62):
        """A window in the steep front of the roof, below a flat top of lead."""
        f = Face(self, (0, .7), (1, .7), (0, 2))
        if self.simple:
            f.relief(GLASS, s.box(c - half, z0, c + half, z1), .01, .01, "none")
            return
        self.box(SLATE, c - half - .1, c + half + .1, .72, 2.4, z0 - .2, z1 + .1, (0, 1, 2, 4))
        self.box(SLATE, c - half - .17, c + half + .17, .6, 2.4, z1 + .1, z1 + .18, (0, 4))
        f.relief(WHITE, s.box(c - half - .1, z0 - .2, c + half + .1, z1 + .1), 0, 0, "none")
        for k in range(3):
            f.relief(GLASS, s.box(c - half + (2 * k / 3) * half + .04, z0 + .06, c - half + (2 * k / 3 + 2 / 3) * half - .04, z1), .02, .02, "none")
        f.relief(WHITE, s.box(c - half, (z0 + z1) / 2 - .02, c + half, (z0 + z1) / 2 + .02), .035, .035, "none")

    def stack(self, u, v, top, long=2.3, wide=.75, pots=6, name=BRICK):
        self.box(name, u - wide / 2, u + wide / 2, v - long / 2, v + long / 2, top - 5, top - .2)
        if self.simple:
            return
        self.box(DARK, u - wide / 2 - .06, u + wide / 2 + .06, v - long / 2 - .06, v + long / 2 + .06, top - .25, top, ())
        for k in range(pots):
            q = v - long / 2 + (k + .5) * long / pots
            self.box(RED, u - .12, u + .12, q - .12, q + .12, top, top + .5)

    def party(self, u, size, last, name, high=.3):
        """The wall between two houses, which stands above both roofs, and its two chimneys."""
        if not self.simple:
            a, b = u - .2, u + .2
            up = [(v, z + high) for v, z in size.roof[2:] if v < last]
            for (v0, z0), (v1, z1) in zip(up, up[1:]):
                self.quad(STONE, self.at(a, v0, z0), self.at(b, v0, z0), self.at(b, v1, z1), self.at(a, v1, z1), self.way(0, 0, 1))
                for x, k in ((a, -1), (b, 1)):
                    self.quad(STONE, self.at(x, v0, z0 - high - .05), self.at(x, v1, z1 - high - .05), self.at(x, v1, z1), self.at(x, v0, z0), self.way(k, 0))
            self.quad(STONE, self.at(a, up[0][0], up[0][1] - high - .05), self.at(b, up[0][0], up[0][1] - high - .05), self.at(b, *up[0]), self.at(a, *up[0]), self.way(0, -1))
        for v in size.stacks[:1] if self.simple and size.band < 32 else size.stacks:      # few people see the low ones at the back
            self.stack(u, v, size.chimney, name=name)

    def top(self, u0, u1, back, size, dormers, ends, wide, deep):
        """The roof with its two ridges, the ends, and the part of the house behind the roof."""
        last = min(size.roof[-1][0], *(v for _, v in back))
        end = (last, float(np.interp(last, *zip(*size.roof[3:]))))
        line = [*((v, z) for v, z in size.roof if v < last - .3), end]
        self.sweep(SLATE, u0, u1, [q for q in line if q[0] >= size.roof[-2][0]] if self.simple else line)
        for free, u, look in zip(ends, (u0, u1), (-1, 1)):
            if free:
                self.section(BRICK, u, [(0, size.parapet), *line], look)
        if deep or max(v for _, v in back) > min(v for _, v in back) + .3:
            self.block(BRICK, [(u0, last - .3), (u1, last - .3), *back], end[1])
        else:
            far = back[0][1]
            self.sweep(SLATE, u0, u1, [end, (far, end[1])])
            self.quad(BRICK, self.at(u0, far, FOOT), self.at(u1, far, FOOT), self.at(u1, far, end[1]), self.at(u0, far, end[1]), self.way(0, 1))
            self.blocks.append(([(u0, last - 1), (u1, last - 1), (u1, far), (u0, far)], end[1]))
        for k in range(0 if self.simple and size.parapet < 40 else dormers):
            self.dormer(u0 + (k + .5) * (u1 - u0) / dormers, size.parapet - .05, size.parapet + .95, wide)

    # The back and the ends.
    def plain(self, f, x, z0, z1, half=.52):
        """A sash window on the face of a wall, for the sides that few people see."""
        f.relief(GLASS, s.box(x - half, z0, x + half, z1), .035, .035, "none")
        if not self.simple:
            f.relief(WHITE, s.box(x - half - .08, z0 - .1, x + half + .08, z1 + .06), .02, .02, "none")
            f.relief(WHITE, s.box(x - half, (z0 + z1) / 2 - .03, x + half, (z0 + z1) / 2 + .03), .05, .05, "none")
            f.relief(WHITE, s.box(x - .02, z0, x + .02, z1), .05, .05, "none")

    def rear(self):
        """Windows in all walls at the back that are free."""
        parts = [(s.Polygon(ring), z) for ring, z in self.blocks]
        for (_, top), (shape, _) in zip(self.blocks, parts):
            c = np.asarray(s.geometry.polygon.orient(shape).exterior.coords)
            for a, b in zip(c, c[1:]):
                size, look = np.linalg.norm(b - a), np.array([b[1] - a[1], a[0] - b[0]])
                if size < 1.5 or look[1] < .6 * size or top < 33:
                    continue
                f, n = Face(self, a, b, a - look), max(1, round(size / 2.9))
                for k in range(n):
                    x = (k + .5) * size / n
                    spot = s.Point(a + (b - a) * x / size + look / size * .4)
                    for z0, z1 in ((28.7, 30.9), (32.6, 35.2), (37.2, 39), (40.4, 41.7))[self.simple:4 - self.simple]:
                        if z1 + .4 < top and not any(q.contains(spot) and z > z0 for q, z in parts):
                            self.plain(f, x, z0, z1)

    def side(self, u, look, size, places=(7.3,)):
        """The windows and the band of a wall at the end of a row."""
        f = Face(self, (u, 0), (u, 1), (u - look, 0))
        f.relief(DARK, s.box(0, FOOT, 14, size.band), .015, .015, "none")
        for v in places:
            for z0, z1 in (size.low, size.first, size.second, (40.8, 42)):
                self.plain(f, v, z0, z1)
        if not self.simple:
            f.box(WHITE, 0, 14, size.band - .16, size.band + .16, 0, .06, (4,))

    def house(self, h, deep, wrap, ends, deeper):
        """One house with its front, its roof and its area. wrap says how far the area goes round an end, as (left, right).
        deeper says that it reaches further back than a neighbour, so that its sides show."""
        f, size, width = Face(self, (0, 0), (1, 0), (0, 1)), h.size, (h.end - h.start) / h.bays
        places = [h.start + (k + .5) * width for k in range(h.bays)]
        half = {"arch": 1.4, "portal": 1.62, "case": 1.12}[h.door]
        doors = [places[k] for k in h.doors]
        if self.simple:                         # build() draws the wall
            for k, c in enumerate(places):
                for z0, z1 in (size.low, size.first, size.second):
                    if k not in h.doors or z0 > size.band:
                        f.relief(GLASS, s.box(c - .52, z0, c + .52, z1), .04, .04, "none")
            for c in doors:
                f.relief(WHITE, s.box(c - 1, h.floor, c + 1, 31.3) if h.door == "case" else head(c, half - .3, h.floor, 30.35, steps=3), .03, .03, "none")
                f.relief(h.colour, s.box(c - .52, h.floor, c + .52, 30.1), .05, .05, "none")
        elif h.columns:
            self.palace(f, h, places)
        else:
            draw = {"arch": self.door, "portal": self.portal, "case": self.doorcase}[h.door]
            holes = [draw(f, c, h.floor, h.colour, *(size.door if h.door == "arch" else ())) for c in doors]
            for k, c in enumerate(places):
                rows = [(size.first, 6), (size.second, 4)] + ([] if k in h.doors else [(size.low, 4)])
                holes += [self.window(f, c, .62 if size == TALL else .54, *z, n, h.arch) for z, n in rows]
            wall = s.box(h.start, FOOT, h.end, size.parapet).difference(s.union_all(holes))
            f.relief(h.base, wall.intersection(s.box(0, FOOT, 999, size.band)), -.1, 0, "holes")
            f.relief(h.front, wall.intersection(s.box(0, size.band, 999, 99)), -.1, 0, "holes")
            if size.band > 32:
                f.box(WHITE, h.start, h.end, size.band - .16, size.band + .16, 0, .06, (4,))
            if h.balcony == "whole":
                self.balcony(f, h.start + .05, h.end - .05, size.band + .1, .75, .95, STONE)
            for c in places:
                if h.balcony == "each":
                    self.balcony(f, c - .84, c + .84, size.first[0] - .05)
                elif h.balcony == "shelf":      # the wide sills of Bayley Street
                    for z in (size.first[0], size.second[0]):
                        self.balcony(f, c - .75, c + .75, z, .3, .22, WHITE)
        if not self.simple and not h.columns:
            z = size.parapet
            if h.crown == "balustrade":
                f.cornice(WHITE, h.start, h.end, 40.05, 40.5, .4)
                self.balustrade(f, h.start, h.end, 40.5, 41.45)
            else:
                if h.crown == "panel":          # no 1 has a white cornice and a panel of scrolls
                    c = (h.start + h.end) / 2
                    f.cornice(WHITE, h.start, h.end, 39.75, 40.3, .4)
                    f.box(WHITE, c - 1.5, c + 1.5, 40.3, z, 0, .08, (4,))
                elif size == TALL:
                    f.cornice(STONE, h.start, h.end, 40, 40.35, .28)
                f.box(STONE, h.start, h.end, z - .02, z + .08, -.36, .04, (0, 2, 4))
        elif self.simple and h.crown == "balustrade":
            f.box(WHITE, h.start, h.end, 40.05, 41.4, -.3, .1, (0, 4))
        self.top(h.start, h.end, h.back, size, h.dormers, ends, h.wide, deeper)
        # The areas lie between the paths to the doors.
        edges = [h.start - wrap[0], doors[0] - half, doors[-1] + half, h.end + wrap[1]]      # two doors share one path
        for k, (a, b) in enumerate(zip(edges[::2], edges[1::2])):
            if b - a > .6:
                self.area(a, b, -deep, 0, h.ground[1], ("left", "front", "right"))
                if not self.simple:
                    f.relief(WHITE, s.box(max(a, h.start), FOOT, min(b, h.end), h.floor + .35), .015, .015, "none")
        for a, b in zip(edges[1::2], edges[2::2]):
            left, right = (h.start - wrap[0] if a - h.start < .6 else a), (h.end + wrap[1] if h.end - b < .6 else b)
            self.path(left, right, deep, h.ground[0], h.floor)

    def palace(self, f, h, places):
        """The stuccoed house in the middle of a side: a ground floor with joints like stone, Ionic pilasters and a pediment."""
        a, b, z = h.start, h.end, h.size
        holes = []
        for k, c in enumerate(places):
            if k in h.doors:
                holes.append(head(c, 1, h.floor, 30.35))
                self.leaf(f, c, h.floor, 1, 30.1, h.colour)
                self.fan(f, c, 1, 30.35)
            else:
                holes.append(self.window(f, c, .6, *z.low, 4))
            holes += [self.window(f, c, .6, *z.first, 6), self.window(f, c, .6, *z.second, 4)]
            self.balcony(f, c - .84, c + .84, z.first[0], .35)
        openings = s.union_all(holes)
        f.relief(WHITE, s.box(a, FOOT, b, z.parapet).difference(openings), -.22, 0, "holes")
        joints = s.union_all([s.box(a, q - .02, b, q + .02) for q in np.arange(28.3, 31.8, .42)])
        f.relief(STONE, joints.difference(openings.buffer(.05, join_style="mitre")), .008, .008, "none")
        f.box(WHITE, a, b, 31.9, 32.3, 0, .1, (4,))
        half, sunk = .4, h.columns
        for c in sunk:
            f.box(WHITE, c - half - .08, c + half + .08, 32.3, 33.2, 0, .16, (0, 4))
            f.box(WHITE, c - half - .05, c + half + .05, 33.2, 33.42, 0, .2, (0, 4))
            f.box(WHITE, c - half, c + half, 33.42, 39.2, 0, .13, (0, 1, 4))
            f.box(WHITE, c - half - .03, c + half + .03, 39.2, 39.35, 0, .17, (4,))
            f.box(WHITE, c - half - .14, c + half + .14, 39.68, 39.86, 0, .24, (4,))
            for k in (-1, 1):
                f.relief(WHITE, s.Point(c + k * half, 39.55).buffer(.21, quad_segs=2), 0, .26)
        for x0, x1 in zip([a, *(c + half for c in sunk)], [*(c - half for c in sunk), b]):    # the ornament between the floors
            if x1 - x0 > .5:
                f.relief(STONE, s.box(x0 + .05, 36.6, x1 - .05, 36.85), .03, .03, "none")
        f.box(WHITE, a, b, 40, 40.08, 0, .1, (4,))
        f.cornice(WHITE, a, b, 40.2, 40.48, .36)
        f.box(WHITE, a, b, z.parapet - .1, z.parapet, -.36, .06, (0, 4))
        self.gable(f, sunk[0] - .75, sunk[-1] + .75, h.rise)

    def gable(self, f, a, b, rise, z=40.42):
        """The pediment with a wreath and two garlands."""
        c, deep, out = (a + b) / 2, -1.5, .4
        shape = s.Polygon([(a, z), (b, z), (c, z + rise)])
        if self.simple:
            f.relief(WHITE, shape, deep, .3)
            return
        core = shape.buffer(-.24, join_style="mitre")
        f.relief(WHITE, core, .05, .05, "none")
        f.relief(WHITE, shape.difference(core), deep, out)
        f.relief(STONE, s.Point(c, z + rise * .42).buffer(.42, quad_segs=4).difference(s.Point(c, z + rise * .42).buffer(.3, quad_segs=4)), .05, .12)
        for k in (-1, 1):
            f.garland(STONE, c + k * .6, c + k * 1.9, z + rise * .42, .3, .05, .09, 6)


@dataclass(frozen=True)
class House:
    """What makes a house differ from the others. The heights are in its size."""
    start: float
    end: float
    doors: tuple                            # the bays with a door, counted from the left
    ground: tuple                           # the height of the pavement at the door, and the highest inside the sunk area
    back: tuple                             # the back wall as (u, v), from right to left
    size: Size = TALL
    front: str = DARK                       # the brick of the upper floors and of the ground floor
    base: str = DARK
    arch: str = BRICK                       # the brick over the windows
    bays: int = 3
    door: str = "arch"                      # arch, portal or case
    colour: str = IRON
    crown: str = "plain"                    # plain, balustrade or panel
    balcony: str = ""                       # each, whole, shelf or nothing
    dormers: int = 2
    wide: float = .62                       # half the width of a dormer
    floor: float = 27.85
    columns: tuple = ()                     # the pilasters of a stuccoed house
    rise: float = 2.2                       # the height of its pediment


def build(script, corner, along, level, houses, parts, deep, wrap=(0, 0), areas=(), extra=None):
    """Write both files of a terrace. parts are the low buildings behind it, as (from, to, front, back, height, height of the ridge).
    deep is how far the areas reach into the street, and wrap how far they go round both ends. areas has more of them, and extra
    draws what only this side has."""
    for simple in (False, True):
        t = Terrace(corner, along, level, simple)
        f = Face(t, (0, 0), (1, 0), (0, 1))
        if simple:                              # houses that are alike share the wall and the roof
            for size, run in groupby(houses, key=lambda h: h.size):
                run = list(run)
                t.sweep(SLATE, run[0].start, run[-1].end, [(0, size.parapet), *size.roof[3:-1]])
                if size.band > 32:
                    f.relief(WHITE, s.box(run[0].start, size.band - .2, run[-1].end, size.band + .2), .03, .03, "none")
            for (white, *look), run in groupby(houses, key=lambda h: (bool(h.columns), h.front, h.base, h.size)):
                run = list(run)
                a, b, (front, base, size) = run[0].start, run[-1].end, look
                for name, z0, z1 in ((WHITE, FOOT, size.parapet),) if white else ((front, FOOT, size.parapet),) if front == base else ((front, size.band, size.parapet), (base, FOOT, size.band)):
                    f.relief(name, s.box(a, z0, b, z1), 0, 0, "none")
                if white:
                    t.gable(f, run[0].columns[0] - .75, run[0].columns[-1] + .75, run[0].rise)
        for k, h in enumerate(houses):
            before, after = houses[k - 1].size if k else None, houses[k + 1].size if k + 1 < len(houses) else None
            ends = tuple(not q or q.parapet < h.size.parapet - .5 for q in (before, after))
            near = [q.back[i][1] for q, i in ((houses[k - 1] if k else None, 0), (houses[k + 1] if after else None, -1)) if q]
            t.house(h, deep, (wrap[0] if not before else 0, wrap[1] if not after else 0), ends, h.back[0][1] > min(near) + (.3 if simple else .02))
            size = max([q for q in (before, h.size) if q], key=lambda q: q.parapet)
            t.party(h.start + (0 if before else .4), size, 14, h.front)
            if before and not simple and not h.columns and not houses[k - 1].columns:
                t.pipe(f, h.start, min(before.parapet, h.size.parapet) - .75)
        t.party(houses[-1].end - .4, houses[-1].size, 14, houses[-1].front)
        for a, b, v0, v1, z, *ridge in parts:
            t.block(BRICK, [(a, v0), (b, v0), (b, v1), (a, v1)], z, ridge=ridge[0] if ridge else None)
        for a in areas:
            t.area(*a)
        if extra:
            extra(t)
        t.rear()
        t.m.save(script.with_name(script.stem + ("-far.glb" if simple else ".glb")))
