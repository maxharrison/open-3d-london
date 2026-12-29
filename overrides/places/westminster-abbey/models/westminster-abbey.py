"""Westminster Abbey without its two ends: the nave, the choir with its ring of chapels, both transepts, the crossing tower
and the low sacristy on the north side. The west towers and the Lady Chapel have their own files."""

from pathlib import Path

import numpy as np
import shapely as s

from abbey import *
from abbey import DEPTH, Model

HERE = Path(__file__).resolve().parent
POINT = np.array([530083, 179491])
WEST = -69.8                                # where the towers begin
TOPS = (31.0, 41.0)                         # the shafts and the tips of the pinnacles over the aisles

# The middles of the buttresses, from OSM.
NORTH = [-65.2, -59.3, -53.65, -47.45, -41.75, -36.0, -30.2, -24.5, -18.75]
SOUTH = [-65.1, -59.25, -53.65, -47.75, -41.85, -36.0, -30.3, -24.4, -18.65]
CROSS = [18.1, 24.0, 31.1]                  # those of the transepts, north. South they stand at the same places less 0.3.
# The walls of the chapels round the choir, from the transept to the Lady Chapel. South of the axis they are alike.
RING = [(14.0, 18.75), (20.5, 18.35), (21.4, 19.2), (25.4, 20.7), (29.5, 18.95), (31.5, 15.4), (35.5, 16.2), (39.7, 14.7), (41.5, 11.1)]
SPURS = [(20.9, 19.0), (25.4, 20.85), (29.95, 19.3), (32.1, 15.95), (35.5, 16.55), (39.95, 14.95)]
APSE = [(18.6, 6.45), (23.5, 6.6), (28.35, 6.0), (31.8, 2.6), (31.8, -2.6), (28.35, -6.0), (23.5, -6.6), (18.6, -6.45)]
# The pinnacles round the apse, and where their flying buttresses reach its wall.
FAN = [((18.1, 12.1), (18.1, 6.5)), ((21.0, 11.9), (23.4, 6.6)), ((30.1, 11.0), (28.3, 6.0)), ((36.75, 4.55), (31.8, 2.6))]


def aisle_wall(m, a, b, windows, foot=9.6, half=1.45, gallery=True, plinth=True, top=True):
    """A stretch of the outer wall between two buttresses, with a tall window and a gallery window for each entry."""
    f = Face(m, a, b)
    low, high = [], []
    for c in windows:
        p = pointed(c, half, foot, 15.4, 3.4)
        low.append(p)
        window(f, "stone:honey", p, two_lights(c, half, foot, 15.4, 3.4), bars="stone:honey", hood=15.4)
        if gallery:
            p = pointed(c, half, 21.2, 22.0, 3.0)
            high.append(p)
            window(f, "stone:honey", p, three_roses(c, half, 22.0, 3.0), .45, bars="stone:honey", hood=22.)
    f.plate("stone:honey", s.box(0, DEPTH, f.size, AISLE).difference(s.union_all(low + high)))
    if plinth:
        f.sweep("stone", [(.4, DEPTH), (.4, 6.2), (.15, 6.8), (.15, 7.6), (0, 7.9)], 0, f.size, False)
        f.sweep("stone", [(0, SILL - .2), (.16, SILL), (0, SILL + .3)], 0, f.size, False)
    f.sweep("stone", [(0, STRING - .15), (.16, STRING), (0, STRING + .3)], 0, f.size, False)
    if top:
        f.sweep("stone", [(0, AISLE - .5), (.2, AISLE - .15), (.06, AISLE)], 0, f.size, False)
        battlements(m, "stone", a, b, AISLE, AISLE + .7, AISLE_TOP)


def high_wall(m, a, b, windows, half=1.4, ends=True):
    """The wall above the aisles, with a window for each entry."""
    f = Face(m, a, b)
    holes = []
    for c in windows:
        p = pointed(c, half, 28.2, 32.3, 3.4)
        holes.append(p)
        window(f, "stone", p, two_lights(c, half, 28.2, 32.3, 3.4), .45, hood=32.3)
    f.plate("stone:honey", s.box(0, AISLE, f.size, 34.2).difference(s.union_all(holes)) if holes else s.box(0, AISLE, f.size, 34.2))
    f.plate("stone", s.box(0, 34.2, f.size, EAVES).difference(s.union_all(holes)) if holes else s.box(0, 34.2, f.size, EAVES))
    f.sweep("stone", [(0, EAVES - .4), (.22, EAVES - .1), (.06, EAVES)], 0, f.size, False)
    battlements(m, "stone", a, b, EAVES, EAVES + 1.1, NAVE_TOP)


def pier(m, x, y, way, w=1.45, foot=None):
    """A buttress of an aisle that ends in a niche with a statue, seen from the wall at x and y."""
    fin(m, "stone:honey", (x, y), way, w, steps((3.3, 14.0), (2.85, 19.0)))
    fin(m, "stone", (x, y), way, w, [(0, 18.5), (2.45, 18.5), (2.45, 23.0), (1.95, 24.0), (1.95, 29.0), (.5, 31.2), (0, 31.2)])
    way = np.asarray(way, float)
    side = np.array([way[1], -way[0]])
    f = Face(m, np.array([x, y]) + way * 1.95 - side * w / 2, np.array([x, y]) + way * 1.95 + side * w / 2)
    if np.dot(f.way, way) < 0:
        f = Face(m, np.array([x, y]) + way * 1.95 + side * w / 2, np.array([x, y]) + way * 1.95 - side * w / 2)
    f.plate("stone:worn", s.box(w / 2 - .45, 25.6, w / 2 + .45, 28), .02)
    figure_in_niche(f, w / 2, 25.6, 2.1, 0, half=.72)


def across(m, wall, way, far, w=1.2):
    """The two flying buttresses over an aisle, from the high wall to a pinnacle, and that pinnacle."""
    wall, way = np.asarray(wall, float), np.asarray(way, float) / np.linalg.norm(way)
    flier(m, "stone", wall, way, w * .62, far, 36.3, 33.2, 34.9, 30.2)
    flier(m, "stone", wall, way, w * .62, far, 30.7, 27.9, 29.4, AISLE)
    x, y = wall + way * (far + .65)
    pinnacle(m, x, y, .68, AISLE, 34.8, TOPS[1], np.arctan2(way[1], way[0]))
    block(m, "stone:worn", (x, y), way, 1.55, 1.55, TOPS[0], TOPS[0] + .25, ())
    # The head of a gargoyle or shaft where the buttress meets the wall.
    fin(m, "stone", wall, way, w * .8, [(0, AISLE), (.45, AISLE), (.45, 36.4), (0, 37.2)])


def nave(m):
    for q, spots in ((1, NORTH), (-1, SOUTH)):
        edges = [WEST, *spots, -13.75]
        way = (0, q)
        for k, (x0, x1) in enumerate(zip(edges, edges[1:])):
            a = x0 + (.72 if k else 0)
            b = x1 - (.72 if k < len(spots) else 0)
            line = ((b, OUTER), (a, OUTER)) if q > 0 else ((a, -OUTER), (b, -OUTER))
            south = q < 0 and k > 2
            if b - a > 3.4:
                aisle_wall(m, *line, [(b - a) / 2], 13.4 if q < 0 else 9.6, plinth=q > 0)
            else:
                aisle_wall(m, *line, [], plinth=q > 0)
            if south:
                walk(m, a, b)
        for k, x in enumerate(spots):
            across(m, (x, q * NAVE), way, 5.5)
            if q > 0 or k < 2:
                pier(m, x, q * OUTER, way)
            else:                           # beside the cloister the buttresses stand beyond its walk
                outer(m, x)
        # The high wall. Its windows stand over those of the aisle.
        line = [WEST - 9.5, *spots, -6.65]
        c = [(p + r) / 2 for p, r in zip(line[1:-1], line[2:-1])] + [-12.7, WEST + 2.2]
        if q > 0:
            high_wall(m, (-6.65, NAVE), (WEST - 9.5, NAVE), [-6.65 - x for x in c])
        else:
            high_wall(m, (WEST - 9.5, -NAVE), (-6.65, -NAVE), [x - WEST + 9.5 for x in c])


def outer(m, x):
    """A tall buttress south of the cloister walk, with two flying buttresses to the wall of the aisle."""
    fin(m, "stone", (x, -17.3), (0, -1), 1.42, [(0, DEPTH), (4.35, DEPTH), (4.35, 9.5), (4.0, 10.3), (4.0, 14.5), (3.6, 15.3), (3.6, 19.5),
                                               (3.2, 20.6), (3.2, 23.4), (2.75, 24.6), (.9, 24.6), (.9, 23), (0, 21.5)])
    pinnacle(m, x, -19.25, .66, 24.3, 28.6, 34.6)
    for a in ((26.4, 22.8, 25.0, 18.9), (20.0, 16.6, 18.6, 13.0)):
        flier(m, "stone", (x, -OUTER), (0, -1), .85, 5.2, *a)


def walk(m, a, b):
    """The north walk of the cloister, under the buttresses."""
    f = Face(m, (a, -17.28), (b, -17.28))
    c, h = f.size / 2, min(1.95, f.size / 2 - .15)
    if f.size > 3:
        p = pointed(c, h, 5.4, 7.4, 3.2)
        window(f, "stone:honey", p, [*lights(c, h - .05, 5.4, 7.0, 4, .16, 1.2), foils(c - .85, 8.6, .62, 4), foils(c + .85, 8.6, .62, 4), foils(c, 9.75, .5, 4)],
               .55, "dark", "stone:honey", 7.4)
        f.plate("stone:honey", s.box(0, DEPTH, f.size, 11.7).difference(p))
    else:
        f.plate("stone:honey", s.box(0, DEPTH, f.size, 11.7))
    f.box("stone", 0, f.size, 11.7, 12.5, -.35, .12)


def transept_sides(m):
    for q in (1, -1):                       # north and south
        spots = [q * v - (0 if q > 0 else -.25) for v in CROSS]
        for e, wall in ((1, 13.98), (-1, 13.75)):
            edges = [q * OUTER, *spots]
            for k, (y0, y1) in enumerate(zip(edges, edges[1:])):
                a, b = y0 + q * (.7 if k else 0), y1 - q * .7
                if e > 0 and k == 0:
                    continue                # the first chapel of the choir stands here
                line = ((e * wall, a), (e * wall, b))
                if q * e < 0:
                    line = line[::-1]
                hidden = q < 0
                aisle_wall(m, *line, [abs(b - a) / 2], 13.4 if hidden else 9.6, plinth=not hidden)
            for y in spots[:2]:
                across(m, (e * NAVE, y), (e, 0), 5.75)
                if q > 0 or e < 0 or y < -20:
                    pier(m, e * wall, y, (e, 0), 1.35)
            across(m, (e * NAVE, q * 12.7), (e, 0), 5.6)
            c = [q * 9.9, (q * 12.7 + spots[0]) / 2, (spots[0] + spots[1]) / 2, (spots[1] + q * 30.4) / 2]
            a, b = q * 6.65, q * 30.4
            line = ((e * NAVE, a), (e * NAVE, b))
            if q * e < 0:
                high_wall(m, *line[::-1], [abs(b - y) for y in c])
            else:
                high_wall(m, *line, [abs(y - a) for y in c])


def choir(m):
    for q in (1, -1):
        turn = lambda p: (p[0], q * p[1])
        line = [turn(p) for p in RING]
        for k, (a, b) in enumerate(zip(line, line[1:])):
            long = np.hypot(*np.subtract(b, a))
            if q > 0:
                a, b = b, a
            if long > 3.5:
                aisle_wall(m, a, b, [long / 2], half=min(1.35, long / 2 - .75))
            else:
                aisle_wall(m, a, b, [])
        for k, p in enumerate(SPURS):
            x, y = turn(p)
            a, b = np.array(line[k + 1]), np.array(line[min(k + 2, len(line) - 1)])
            way = np.array([.12, q]) if k < 2 else np.array([1, .95 * q]) if k in (2, 5) else np.array([.35, q]) if k == 3 else np.array([.05, q])
            way = way / np.linalg.norm(way)
            fin(m, "stone:honey", np.array([x, y]) - way * .75, way, 1.15, steps((1.45, 9.5), (1.25, 15.0), (1.1, 20.0), (.95, 25.6)), off=0)
            pinnacle(m, *(np.array([x, y]) - way * .35), .5, 25.0, 28.6, 33.4, np.arctan2(way[1], way[0]))
        for far, near in FAN:
            far, near = np.array(turn(far)), np.array(turn(near))
            d = far - near
            across(m, near, d, np.hypot(*d) - .65)
        across(m, (13.2, q * NAVE), (0, q), 5.0)
        # The straight part of the high wall.
        a, b = (6.65, q * NAVE), (18.6, q * 6.45)
        high_wall(m, *((b, a) if q > 0 else (a, b)), [2.6, 8.1] if q > 0 else [3.85, 9.35])
    for a, b in zip(APSE, APSE[1:]):
        long = np.hypot(*np.subtract(b, a))
        high_wall(m, b, a, [long / 2])
    top = np.array([25.6, 0.])
    roof(m, "lead", (6.65, 0), top, 6.2, 38.3, RIDGE)
    rolls(m, "lead", (6.65, 0), top, 6.2, 38.3, RIDGE, 1.5)
    end = [(25.6, 6.2), (28.1, 5.65), (31.45, 2.45), (31.45, -2.45), (28.1, -5.65), (25.6, -6.2)]
    for a, b in zip(end, end[1:]):
        m.add("lead", [at(*b, 38.3), at(*a, 38.3), at(*top, RIDGE)])


def transept_end(m, q):
    """The front of a transept, with its rose. q is 1 for the north and -1 for the south."""
    n = q > 0
    y = 30.45 if n else -32.15
    f = Face(m, (6.6, y), (-6.6, y)) if n else Face(m, (-6.6, y), (6.6, y))
    c, z, r = 6.6, 30.5, 4.85
    # The rose: a small one in the middle, sixteen petals, and sixteen round openings at the edge.
    disc = ring(c, z, r, 32)
    holes = [ring(c, z, .62, 8)]
    for k in range(6):
        a = np.radians(60 * k + 30)
        holes.append(ring(c + 1.17 * np.cos(a), z + 1.17 * np.sin(a), .4, 6, a))
    for k in range(16):
        a = np.radians(22.5 * k)
        e, g = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        put = lambda d, o: tuple(np.array([c, z]) + e * d + g * o)
        holes.append(s.Polygon([put(1.92, -.24), put(3.2, -.5), put(3.55, -.3), put(3.66, 0), put(3.55, .3), put(3.2, .5), put(1.92, .24)]))
        a += np.radians(11.25)
        holes.append(ring(c + 4.12 * np.cos(a), z + 4.12 * np.sin(a), .56, 6, a))
    f.reveal("stone:honey", disc, -.6)
    f.plate("leaded", disc, -.6)
    f.relief("stone:honey", disc.difference(s.union_all(holes)), -.6, -.3, "holes" if n else "none")
    f.relief("stone:honey", ring(c, z, r + .3, 32).difference(disc), 0, .2)
    low = 24.4 if n else 12.
    f.plate("stone:honey", s.box(1.7, low, 11.5, 36.0).difference(disc))
    f.plate("stone", s.box(1.7, 36.0, 11.5, 38.3))
    for a in (-1, 1):                       # round panels in the corners of the rose
        for b in (-1, 1):
            f.relief("stone:honey", ring(c + a * 4.15, z + b * 4.15, .8, 8, .39).difference(foils(c + a * 4.15, z + b * 4.15, .62, 4)), 0, .12)
    f.sweep("stone:honey", [(0, 24.6), (.3, 24.9), (.3, 25.1), (0, 25.3)], 1.7, 11.5, False)
    f.cornice("stone", 1.7, 11.5, 36.1, 37.1, .5, 0, False)
    f.sweep("stone:worn", [(0, 38.2), (.35, 38.35), (.35, 38.5), (0, 38.6)], 1.7, 11.5, False)
    # The gable with its blind tracery.
    gable = s.Polygon([(c - 4.95, 38.4), (c + 4.95, 38.4), (c, 47.6)])
    cut = [foils(c, 43.7, .98, 4, np.pi / 4), foils(c - 1.25, 41.4, .98, 4, np.pi / 4), foils(c + 1.25, 41.4, .98, 4, np.pi / 4)]
    cut += [foils(c + x, h, .36, 4, np.pi / 4) for x, h in ((-2.7, 39.6), (0, 39.75), (2.7, 39.6), (-3.1, 38.95), (-2.3, 38.95), (-.4, 39.05), (.4, 39.05), (2.3, 38.95), (3.1, 38.95))]
    f.relief("stone", gable.difference(s.union_all(cut)), -.2, 0, "holes")
    for p in cut[:3]:
        o = p.centroid
        f.plate("stone:worn", ring(o.x, o.y, 1.2, 12).difference(ring(o.x, o.y, 1.08, 12)), .03)
    f.plate("stone:honey", gable, -.2)
    for e in (-1, 1):                       # the coping
        a, b = (c + e * 5.1, 38.3), (c, 47.9)
        f.m.hexa("stone:worn", [f.at(a[0], a[1], d) for d in (.2, -.6)][::1] + [f.at(a[0] - e * .45, a[1], d) for d in (-.6, .2)] +
                 [f.at(b[0], b[1], d) for d in (.2, -.6)] + [f.at(b[0], b[1] - .75, d) for d in (-.6, .2)])
    x, y_ = f.spot(c, -.2)
    turned(m, "stone", x, y_, [(.14, 47.6), (.12, 48.2), (.5, 48.5), (.5, 48.9), (0, 49.3)], 6)
    if n:
        inner, outer_ = (5.95, 31.2, 1.05), (13.25, 31.85, 1.6)
    else:
        inner, outer_ = (6.4, -30.8, 1.45), (14.4, -31.25, 1.6)
    for e in (-1, 1):
        x, y0, r = inner
        x = e * x
        turned(m, "stone", x, y0, [(r, 24.4 if n else 12), (r, 40.4), (r + .1, 40.5), (r + .1, 40.7), (r, 40.8), (r, 44.6)])
        if n:
            for k in range(8):              # little gables round the foot of the spire
                a = np.radians(45 * k)
                g = np.array([np.cos(a), np.sin(a)])
                t = np.array([-g[1], g[0]])
                p = np.array([x, y0])
                w = r * np.cos(np.pi / 8)
                h = r * np.sin(np.pi / 8)
                m.add("stone", [at(*(p + g * (w + .12) - t * h), 43.6), at(*(p + g * (w + .12) + t * h), 43.6), at(*(p + g * (w + .12)), 45.3)])
                m.add("stone:worn", [[at(*(p + g * (w + .12) + t * h), 43.6), at(*(p + g * (w - .3)), 45.3), at(*(p + g * (w + .12)), 45.3)],
                               [at(*(p + g * (w - .3)), 45.3), at(*(p + g * (w + .12) - t * h), 43.6), at(*(p + g * (w + .12)), 45.3)]])
        turned(m, "stone:worn", x, y0, [(r, 44.5), (r * .98, 44.6), (.1, 51.8), (.16, 51.9), (0, 52.2)])
        x, y0, r = outer_
        x = e * x
        turned(m, "stone", x, y0, [(r, DEPTH), (r, 37.2), (r + .18, 37.45)])
        turned(m, "stone:worn", x, y0, [(r + .18, 37.45), (r + .14, 37.6), (.1, 45.4), (.2, 45.5), (0, 45.9)])


def north_front(m):
    """All that stands in front of the rose of the north transept: porches, windows, gallery and buttresses."""
    # The middle stage: deep arches with windows behind them, and a gallery above. a counts from the east end.
    f = Face(m, (12.6, 32.45), (-12.4, 32.45))
    e = lambda x: 12.6 - x
    bays = [(9.55, 2.35), (2.55, 2.35), (-2.45, 2.35), (-9.45, 2.35)]
    arches = [pointed(e(x), h, 11.2, 17.9, 2.6, 5) for x, h in bays]
    f.plate("stone:honey", s.box(0, 11.2, f.size, 20.9).difference(s.union_all(arches)))
    for (x, h), p in zip(bays, arches):
        f.reveal("stone:honey", p, -1.45)
        f.relief("stone:honey", p.buffer(.28, join_style="mitre", mitre_limit=2).difference(p).intersection(s.box(-9, 17.5, 99, 99)), 0, .16)
        two = abs(x) < 5
        w = [pointed(e(x) + d, .52, 14.3, 17.2, .95, 3) for d in ((-.8, .8) if two else (0,))]
        blind = [] if two else [pointed(e(x) + d, .5, 14.3, 16.5, .8, 3) for d in (-1.35, 1.35)]
        for q in w:
            window(f, "stone:honey", q, [], 1.75, "leaded")
        f.plate("stone:honey", p.difference(s.union_all(w)), -1.45)
        for q in w + blind:
            f.relief("stone", q.buffer(.16, join_style="mitre", mitre_limit=2).difference(q).intersection(s.box(-9, 14, 99, 99)), -1.45, -1.28)
        for q in blind:
            figure(m, *f.spot(q.centroid.x, -1.2), 14.3, 1.8, f.way, "stone")
    f.sweep("stone:honey", [(0, 20.7), (.2, 20.85), (.2, 21.05), (0, 21.2)], 0, f.size, False)
    gallery = s.box(0, 21.0, f.size, 24.4)
    holes, w = [], 1.72
    for mid, n in ((e(9.55), 3), (e(.05), 5), (e(-9.45), 3)):
        for k in range(n):
            holes.append(pointed(mid + (k - (n - 1) / 2) * w, w / 2 - .15, 21.3, 22.7, 1.0, 3))
    f.plate("stone:honey", gallery.difference(s.union_all(holes)))
    for p in holes:
        f.reveal("stone:honey", p, -.55)
        f.plate("dark", p, -.55)
        u = p.centroid.x
        f.relief("stone", p.difference(s.union_all([*lights(u, .7, 21.3, 22.2, 2, .14, 1.2, 2), ring(u, 23.05, .22, 6)])), -.3, -.15, "none")
    f.sweep("stone", [(0, 24.1), (.3, 24.3), (.3, 24.6), (0, 24.65)], 0, f.size, False)
    flat(m, "lead", s.box(-12.4, 30.4, 12.6, 32.45), 24.62)
    # The ends of the aisles above it.
    for a, b in ((12.6, 6.6), (-6.6, -12.4)):
        g = Face(m, (a, 30.6), (b, 30.6))
        g.plate("stone:honey", s.box(0, 24.5, g.size, 27.3))
        g.box("stone", 0, g.size, 27.3, 27.6, -.4, .1)

    # Four great buttresses. The inner ones carry the turrets.
    for x, top, tip in ((13.2, 33.4, 36.2), (6.05, 38.2, 41.0), (-6.0, 38.2, 41.0), (-13.0, 33.4, 36.2)):
        w = 1.75
        inner = abs(x) < 10
        low = [(0, DEPTH), (3.75, DEPTH), (3.75, 23.4 if inner else 23.4), (3.75, 24.0), (3.3, 24.9), (0, 24.9)]
        fin(m, "stone:honey", (x, 30.45), (0, 1), w, low)
        fin(m, "stone", (x, 30.45), (0, 1), w * .96, [(0, 24.3), (3.25, 24.3), (3.25, top - 5.0), (3.05, top - 4.6), (3.05, top), (1.6, top + 1.6), (0, top + 1.6)])
        g = Face(m, (x + w / 2, 34.2), (x - w / 2, 34.2))
        c = w / 2
        # Pairs of statues under steep gables.
        for z, d, high in ((17.0, 0, 2.2), (top - 9.6, -.5, 2.2), (top - 4.4, -.7, 2.2)) if inner else ((17.0, 0, 2.2), (top - 4.7, -.7, 2.2)):
            g.relief("stone:honey", s.box(c - .72, z, c + .72, z + high + .3), d, d + .02, "none")
            for k in (-.36, .36):
                figure(m, *g.spot(c + k, d + .22), z + .1, high, g.way)
            g.box("stone", c - .8, c + .8, z - .3, z + .05, d, d + .45)
            for k in (-.8, .8):
                g.box("stone", c + k - .08, c + k + .08, z, z + high + .5, d, d + .42, (0, 1, 4))
            gablet(g, "stone", c, .9, z + high + .4, 1.2 if z == top - 9.6 else 4.0, d - .2, d + .45)
    for q in (1, -1):                       # flying buttresses between the turrets, in the plane of the front
        x = q * 7.0
        fin(m, "stone", (x, 31.2), (q, 0), .8, [(0, 38.0), (0, 33.6), (1.0, 33.5), (2.2, 32.8), (3.3, 31.7), (4.0, 30.4), (4.9, 30.4), (4.9, 34.9)])
        flier(m, "stone", (x, 31.2), (q, 0), .8, 4.6, 30.2, 26.6, 28.9, 25.0)
        for k in range(5):
            t = .75 + .85 * k
            for d in (-.42, .42):
                block(m, "stone:honey", (x + q * t, 31.2 + d), (0, 1), .4, .05, 34.6 - .55 * t, 37.0 - .62 * t, ())
    porches(m)


def porches(m, far=False):
    """The three porches of the north front. People can walk into them up to the doors."""
    y0, top = 35.22, 10.9
    f = Face(m, (14.0, y0), (-13.72, y0))
    e = lambda x: 14.0 - x
    # Middle, half width and crown of each opening at the front, then of the door wall.
    bays = [(9.55, 2.05, 8.6, 3.2, 1.35), (.2, 4.1, 8.8, 5.6, 2.75), (-9.45, 2.05, 8.6, 3.2, 1.35)]
    back = 3.95                             # how deep they are
    mouths = []
    for x, half, spring, rise, door in bays:
        n = 2 if far else 5
        arch = lambda t: pointed(e(x), half + (door - half) * t, 4.6, spring, rise * (half + (door - half) * t) / half, 1 if far else 5)
        mouth = arch(0)
        mouths.append(mouth)
        shapes = [arch(t) for t in np.linspace(0, 1, n)]
        depth = np.linspace(0, back, n + 1)
        for k, p in enumerate(shapes):
            f.reveal("stone:honey" if k % 2 or far else "stone", p, -depth[k + 1], -depth[k])
            if k + 1 < n:
                f.plate("stone:honey", p.difference(shapes[k + 1]), -depth[k + 1])
        last = shapes[-1]
        if x < 5:
            wide = door - .15
            leaf = s.box(e(x) - wide, 4.6, e(x) + wide, spring - .6)
            f.plate("stone:honey", last.difference(leaf), -back)
            f.plate("wood", leaf, -back)
            if not far:
                for k in range(5):          # the boards of the doors
                    rib(f, "wood", e(x) - wide + (k + .5) * wide / 2.5, .1, 5, spring - .6, -back, -back + .06)
        else:
            f.plate("stone:honey", last, -back)
        if far:
            continue
        for k, p in enumerate(shapes[1:], 1):  # slim shafts beside the door
            for q in (-1, 1):
                w = (p.bounds[2] - p.bounds[0]) / 2
                turned(m, "stone", *f.spot(e(x) + q * (w + .16), -depth[k] + .12), [(.11, 5), (.11, spring)], 5)
        if x == .2:                         # rows of small figures over the doors, and the post between them
            f.relief("stone:worn", s.box(e(x) - .22, 2.5, e(x) + .22, spring + .1), -back, -back + .35)
            figure(m, *f.spot(e(x), -back + .5), 7.0, 1.6, f.way, "stone")
            f.box("stone:honey", e(x) - 2.6, e(x) + 2.6, spring - .6, spring - .35, -back, -back + .25)
            for z, n_, h in ((spring - .3, 12, .95), (spring + .85, 10, .85)):
                w = 2.35 if z < spring else 2.15
                for k in range(n_):
                    u = e(x) - w + 2 * w * (k + .5) / n_
                    f.box("stone", u - .13, u + .13, z, z + .68 * h, -back, -back + .2, (0, 4))
                    f.box("stone", u - .07, u + .07, z + .7 * h, z + .92 * h, -back, -back + .16, (0, 4))
                f.box("stone:honey", e(x) - w, e(x) + w, z + h, z + h + .14, -back, -back + .22, (4,))
            f.medallion("stone", e(x), spring + 2.35, .62, -back, .2)
        elif x > 5:
            for q in (-.62, .62):
                p = pointed(e(x) + q, .5, 6.4, 8.0, .6, 2)
                f.relief("stone", p.buffer(.12, join_style="mitre", mitre_limit=2).difference(p), -back, -back + .15)
        else:
            f.relief("stone:honey", s.box(e(x) - 1.3, spring - .6, e(x) + 1.3, spring - .4), -back, -back + .2)
        if x != .2:
            for a, b in ((-.7, .3), (.0, .3), (.7, .3), (-.35, 1.0), (.35, 1.0), (0, 1.7)):
                f.relief("stone", ring(e(x) + a, spring + b + .1, .3, 8).difference(foils(e(x) + a, spring + b + .1, .2, 4)), -back, -back + .06, "none")
    # The floors lie .06 m above the ground of the map, which rises towards the doors.
    for (x, half, _, _, door), z0, z1 in zip(bays, (4.97, 4.97, 4.88), (5.14, 5.06, 4.87)):
        d = door + .3
        quad(m, "stone", at(x + half + .03, y0 + .1, z0), at(x + d, y0 - back, z1), at(x - d, y0 - back, z1), at(x - half - .03, y0 + .1, z0), (0, 0, 1))
    wall = s.box(0, DEPTH, f.size, top)
    gables = [(9.55, 2.75, 11.0, 13.9), (.2, 5.0, 11.0, 19.2), (-9.45, 2.75, 11.0, 13.9)]
    for x, half, z, apex in gables:
        wall = wall.union(s.Polygon([(e(x) - half, z - .2), (e(x) + half, z - .2), (e(x), apex)]))
    f.plate("stone:honey", wall.difference(s.union_all(mouths)))
    for a, b in (((14.0, 30.45), (14.0, y0)), ((-13.72, y0), (-13.72, 30.45))):
        Face(m, a, b).plate("stone:honey", s.box(0, DEPTH, 4.77, top))
    # The lead roofs behind the gables.
    for a, b in ((-13.72, -12.1), (-6.8, -4.7), (5.1, 6.9), (12.2, 14.0)):
        flat(m, "lead", s.box(a, 32.4, b, y0), lambda x, y: top + .25 * (35.22 - y))
    for x, half, z, apex in gables:
        r, long = apex - z, 2.8
        for q in (-1, 1):
            quad(m, "lead", at(x + q * half, y0 - .3, z), at(x + q * half, y0 - long, z), at(x, y0 - long, apex - .3), at(x, y0 - .3, apex - .3), (q * r, 0, half))
            c = [(e(x) + q * (half + .1), z - .1), (e(x), apex + .25), (e(x), apex - .45), (e(x) + q * (half - .25), z - .1)]
            if far:
                f.plate("stone:worn", s.Polygon(c), .1)
            else:
                f.relief("stone:worn", s.Polygon(c), -.35, .2)
                n = 7 if half > 3 else 4
                for k in range(n):          # crockets
                    t = (k + .6) / n
                    f.bump("stone:worn", e(x) + q * half * (1 - t) + q * .15, z + t * r + .22, .17, -.1, .3, 4)
    if far:
        return
    for a, b in ((14.0, 12.2), (6.9, 5.1), (-4.7, -6.8), (-12.1, -13.72)):
        f.sweep("stone", [(0, 10.6), (.2, 10.75), (.2, 10.9), (-.2, 11.0)], e(a), e(b))
    f.sweep("stone", [(.25, DEPTH), (.25, 5.75), (.0, 6.1)], 0, e(9.55 + 2.1), False)
    for a, b in ((e(7.45), e(4.35)), (e(-3.95), e(-7.35)), (e(-11.55), f.size)):
        f.sweep("stone", [(.25, DEPTH), (.25, 5.75), (.0, 6.1)], a, b, True)
    for x, half in ((9.55, 2.05), (.2, 4.1), (-9.45, 2.05)):
        p = pointed(e(x), half, 6.1, 8.6 if half < 3 else 8.8, 3.2 if half < 3 else 5.6, 5)
        f.relief("stone", p.buffer(.3, join_style="mitre", mitre_limit=2).difference(p).intersection(s.box(-9, 8.5, 99, 99)), 0, .15)
    for x in (12.85, 6.75, 5.2, -4.95, -6.55, -12.65):   # blind niches between the porches
        p = pointed(e(x), .5, 6.2, 8.5, .9, 3)
        f.relief("stone", p.buffer(.17, join_style="mitre", mitre_limit=2).difference(p), 0, .14)
        f.plate("stone:worn", pointed(e(x), .5, 8.3, 8.5, .9, 3), .02)
        gablet(f, "stone", e(x), .72, 9.0, 1.5, 0, .22)
    for x, z, h in ((.2, 19.3, 1.6), (9.55, 13.95, 1.1), (-9.45, 13.95, 1.1)):
        turned(m, "stone", *f.spot(e(x), -.1), [(.1, z), (.08, z + .4 * h), (.3, z + .6 * h), (.28, z + .85 * h), (0, z + h)], 5)
    f.relief("stone", foils(e(.2), 17.0, .75, 4, np.pi / 4), 0, .12)


def south_front(m):
    """What stands beside the rose of the south transept, above the roofs of the house that leans on it."""
    f = Face(m, (-13.75, -32.1), (13.95, -32.1))
    f.plate("stone:honey", s.box(0, DEPTH, f.size, 12.2))
    for a, b in ((-13.75, -4.9), (4.9, 13.95)):
        g = Face(m, (a, -31.9), (b, -31.9))
        g.plate("stone:honey", s.box(0, 12, g.size, AISLE + .5))
        g.box("stone", 0, g.size, AISLE + .5, AISLE + 1.1, -.4, .1)
    for q in (1, -1):
        fin(m, "stone", (q * 6.05, -32.1), (0, -1), 1.95, [(0, DEPTH), (3.5, DEPTH), (3.5, 20.6), (2.3, 22.6), (2.3, 27.6), (1.3, 29.5), (1.3, 33.0), (.6, 34.5), (0, 34.5)])
        flier(m, "stone", (q * 7.3, -31.2), (q, 0), .9, 5.7, 36.5, 31.5, 34.4, 28.6)
    h = Face(m, (-4.9, -32.15), (4.9, -32.15))
    for k in range(6):                      # a row of windows under the rose
        p = pointed(1.1 + k * 1.52, .5, 18.5, 22.0, .95, 3)
        h.relief("stone", p.buffer(.16, join_style="mitre", mitre_limit=2).difference(p), 0, .15)
        h.plate("leaded", p, .03)
    block(m, "stone:honey", (-14.5, -31.9), (-1, 0), 5.0, 4.6, DEPTH, 21.5, (0, 1))
    flat(m, "lead", s.box(-16.8, -34.4, -12.2, -29.4), 21.5)


def crossing(m):
    r = 6.65
    line = [(r, -r), (r, r), (-r, r), (-r, -r)]
    for a, b in zip(line, line[1:] + line[:1]):
        f = Face(m, a, b)
        holes = []
        for c in (3.6, 9.7):
            p = pointed(c, .5, 45.2, 47.2, .9, 3)
            holes.append(p)
            window(f, "stone", p, [], .35, "dark", hood=47.2)
        f.plate("stone", s.box(0, 36, f.size, 49).difference(s.union_all(holes)))
    band(m, "stone", line, [(0, 48.4), (.35, 48.8), (.35, 49.2), (.1, 49.4)], True)
    for x, y in line:
        turned(m, "stone", x, y, [(.75, 37), (.75, 48.9)], 8)
    rim = [(r + .35, -r - .35), (r + .35, r + .35), (-r - .35, r + .35), (-r - .35, -r - .35)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        m.add("lead", [at(*a, 49.3), at(*b, 49.3), at(0, 0, 53.2)])
        a, b = np.array(a), np.array(b)
        for k in range(1, 9):               # the seams of the lead
            p = a + (b - a) * k / 9
            t = abs(2 * k / 9 - 1)
            q = p * t
            up = at(0, 0, LEVEL + .08)
            w = (b - a) / np.linalg.norm(b - a) * .06
            end = 53.2 - 3.9 * t
            for e in (-1, 1):
                quad(m, "lead", at(*(p + e * w), 49.3), at(*p, 49.3) + up, at(*q, end) + up, at(*(q + e * w), end), [*(e * w), .02])


def roofs(m, far=False):
    roof(m, "lead", (WEST - 9.5, 0), (-6.65, 0), 6.2, 38.3, RIDGE)
    roof(m, "lead", (0, 6.65), (0, 30.3), 6.2, 38.3, RIDGE)
    roof(m, "lead", (0, -6.65), (0, -32.0), 6.2, 38.3, RIDGE)
    if not far:
        rolls(m, "lead", (WEST - 1, 0), (-6.65, 0), 6.2, 38.3, RIDGE, 1.5)
        rolls(m, "lead", (0, 6.65), (0, 30.3), 6.2, 38.3, RIDGE, 1.5)
        rolls(m, "lead", (0, -6.65), (0, -32.0), 6.2, 38.3, RIDGE, 1.5)
    ring_ = [(p[0], p[1]) for p in RING] + [(40.8, 7.0), (41.3, 4.8), (37.9, 4.3), (36.9, 3.5)]
    east = s.Polygon([(6.6, 6.0), (6.6, 13.0), (13.95, 13.0)] + ring_ + [(x, -y) for x, y in ring_[::-1]] + [(13.95, -13.0), (6.6, -13.0), (6.6, -6.0)])
    high = s.union_all([s.Polygon(APSE + [(6.0, -NAVE), (6.0, NAVE)]), s.box(WEST - 9.5, -NAVE, 7, NAVE), s.box(-NAVE, -32, NAVE, 30.4)])
    if far:                                 # the roofs above hide where these three cross
        for part in (s.box(WEST, -OUTER, 7, OUTER), s.box(-13.75, -31.9, 13.95, 30.6), east.convex_hull.intersection(s.box(13, -30, 41.5, 30))):
            flat(m, "lead", part, AISLE)
        flat(m, "lead", s.box(-54, -17.28, -13.75, -OUTER), 12.45)
        f = Face(m, (41.5, -11.1), (41.5, 11.1))
        f.plate("stone:honey", s.box(0, DEPTH, f.size, AISLE + .9))
        return
    whole = s.union_all([s.box(WEST, -OUTER, 7, OUTER), s.box(-13.75, -31.9, 13.95, 30.6), east])
    flat(m, "lead", whole.difference(high), AISLE)
    flat(m, "lead", s.box(-54, -17.28, -13.75, -OUTER), 12.45)
    # The east side of the ring, above the vestibule of the Lady Chapel.
    line = [(41.5, -11.1), (40.8, -7.0), (41.3, -4.8), (37.9, -4.3), (36.9, -3.5), (36.9, 3.5), (37.9, 4.3), (41.3, 4.8), (40.8, 7.0), (41.5, 11.1)]
    for a, b in zip(line, line[1:]):
        f = Face(m, a, b)
        f.plate("stone:honey", s.box(0, DEPTH, f.size, AISLE))
        if not far:
            f.box("stone", 0, f.size, AISLE, AISLE + .9, -.35, .06)


def sacristy(m, far=False):
    """The King Charles III Sacristy. It was behind sheets when the photos were taken, so its look is a guess: low walls
    of pale stone on the outline in OSM, with pointed windows and a lead roof under the windows of the nave."""
    x0, x1, y0, y1, top = -41.78, -16.82, 13.05, 31.0, 8.2
    f = Face(m, (x1, y1), (x0, y1))
    g = Face(m, (x0, y1), (x0, y0))
    for a, b in (((-13.75, 30.42), (x1, 30.42)), ((x1, 30.42), (x1, y1))):   # beside the corner of the transept
        k = Face(m, a, b)
        k.plate("stone", s.box(0, DEPTH, k.size, top))
    for h, n in ((f, 7), (g, 5)):
        holes = []
        for q in range(n):
            c = (q + .5) * h.size / n
            p = pointed(c, 1.05, 5.6, 6.2, 1.25, 1 if far else 4)
            if far:
                h.plate("leaded", p, .05)
            else:
                holes.append(p)
                window(h, "stone", p, lights(c, 1.0, 5.7, 6.1, 3, .13, 1.4), .35)
                if q:
                    fin(m, "stone", h.spot(q * h.size / n, 0), h.way, .6, steps((.6, 6.0), (.35, 7.4)))
        h.plate("stone", s.box(0, DEPTH, h.size, top).difference(s.union_all(holes)))
        h.box("stone", 0, h.size, top, top + .55, -.35, .12)
    flat(m, "lead", s.union_all([s.box(x0, y0, x1, y1), s.box(x1 - .1, y0, -13.75, 30.42)]), top + .1)


def full():
    m = Model(MATERIALS)
    nave(m)
    transept_sides(m)
    choir(m)
    transept_end(m, 1)
    transept_end(m, -1)
    north_front(m)
    for x, e in ((13.98, 1), (-13.75, -1)):  # and beside the corners of the north front
        fin(m, "stone:honey", (x, 31.15), (e, 0), 1.42, steps((3.0, 13.5), (2.5, 20.5), (2.1, 32.5)))
    south_front(m)
    crossing(m)
    roofs(m)
    sacristy(m)
    return m


def far():
    """The simple file: closed walls, roofs, buttresses and the porches, with flat windows."""
    m = Model(MATERIALS)

    def rail(f, z0, z1, top=True):
        quad(m, "stone", f.at(0, z0, .06), f.at(f.size, z0, .06), f.at(f.size, z1, .06), f.at(0, z1, .06), [*f.way, 0])
        if top:
            quad(m, "stone", f.at(0, z1, .06), f.at(f.size, z1, .06), f.at(f.size, z1, -.4), f.at(0, z1, -.4), (0, 0, 1))

    def low(a, b, windows, foot=9.6, half=1.3):
        f = Face(m, a, b)
        f.plate("stone:honey", s.box(0, DEPTH, f.size, AISLE))
        rail(f, AISLE, AISLE + .95, False)
        for c in windows:
            f.plate("leaded", s.box(c - half * .85, foot, c + half * .85, 18.0), .06)
            f.plate("leaded", s.Polygon([(c - half - .1, 21.4), (c + half + .1, 21.4), (c, 25.2)]), .06)

    def high(a, b, windows):
        f = Face(m, a, b)
        f.plate("stone:honey", s.box(0, AISLE, f.size, 34.2))
        f.plate("stone", s.box(0, 34.2, f.size, EAVES))
        rail(f, EAVES, NAVE_TOP - .5)
        for c in windows:
            f.plate("leaded", s.box(c - 1.1, 28.2, c + 1.1, 34.7), .06)

    def slab(x, y, way, outline, w=1.4, name="stone", under=True):
        fin(m, name, (x, y), way, w, outline, under=under)

    def tip(x, y, half, z0, z1, z2):
        turned(m, "stone", x, y, [(half * 1.55, z0), (half * 1.55, z1)], 3, np.pi / 6)
        turned(m, "stone:worn", x, y, [(half * 1.55 + .15, z1), (0, z2)], 3, np.pi / 6)

    def across_(wall, way, long):
        way = np.asarray(way, float) / np.linalg.norm(way)
        slab(*wall, way, [(0, 36.3), (0, 34.0), (long, 31.6), (long, 33.2)], .8, under=False)
        tip(*(np.asarray(wall) + way * (long + .65)), .68, AISLE, 34.8, 40.9)
    for q, spots in ((1, NORTH), (-1, SOUTH)):
        line = [WEST, *spots, -13.75]
        c = [(a + b) / 2 for a, b in zip(line, line[1:]) if b - a > 5]
        if q > 0:
            low((-13.75, OUTER), (WEST, OUTER), [-13.75 - x for x in c])
        else:
            low((WEST, -OUTER), (-13.75, -OUTER), [x - WEST for x in c], 13.4)
        for k, x in enumerate(spots):
            across_((x, q * NAVE), (0, q), 5.5)
            if q > 0 or k < 2:
                slab(x, q * OUTER, (0, q), [(0, DEPTH), (3.3, DEPTH), (1.95, 29), (0, 31.2)])
            else:
                slab(x, -17.28, (0, -1), [(0, DEPTH), (4.35, DEPTH), (2.75, 24.6), (0, 24.6)])
                tip(x, -19.25, .66, 24.6, 28.6, 34.4)
        c = [(a + b) / 2 for a, b in zip(spots, spots[1:])] + [-12.7, WEST + 2.2]
        a, b = (WEST - 9.5, q * NAVE), (-6.65, q * NAVE)
        high(*((b, a) if q > 0 else (a, b)), [(-6.65 - x if q > 0 else x - WEST + 9.5) for x in c])
        for e, wall in ((1, 13.98), (-1, 13.75)):
            c = [q * 15.6, q * 21.0, q * 27.3]
            a, b = (e * wall, q * OUTER), (e * wall, q * 30.4 if q > 0 else -31.9)
            low(*((b, a) if q * e < 0 else (a, b)), [abs((b if q * e < 0 else a)[1] - y) for y in (c if e < 0 else c[1:])], 13.4 if q < 0 else 9.6)
            for y in (q * 18.1, q * 23.9):
                across_((e * NAVE, y), (e, 0), 5.75)
                if q > 0 or e < 0 or y < -20:
                    slab(e * wall, y, (e, 0), [(0, DEPTH), (3.2, DEPTH), (1.95, 29), (0, 31.2)], 1.35)
            a, b = (e * NAVE, q * 6.65), (e * NAVE, q * 30.4 if q > 0 else -32)
            c = [q * 9.9, q * 15.4, q * 21, q * 27.2]
            high(*((b, a) if q * e < 0 else (a, b)), [abs((b if q * e < 0 else a)[1] - y) for y in c])
        line = [(x, q * y) for x, y in RING]
        for a, b in zip(line, line[1:]):
            long = np.hypot(*np.subtract(b, a))
            low(*((b, a) if q > 0 else (a, b)), [long / 2] if long > 3.5 else [])
        for k, (x, y) in enumerate(SPURS):
            tip(x, q * y, .55, DEPTH, 28.6, 33.4)
        for a, b in FAN:
            a, b = np.array([a[0], q * a[1]]), np.array([b[0], q * b[1]])
            across_(b, a - b, np.hypot(*(a - b)) - .65)
        a, b = (6.65, q * NAVE), (18.6, q * 6.45)
        high(*((b, a) if q > 0 else (a, b)), [2.6, 8.1] if q > 0 else [3.85, 9.35])
        # The front of a transept.
        y = 30.45 if q > 0 else -32.15
        f = Face(m, (6.6, y), (-6.6, y)) if q > 0 else Face(m, (-6.6, y), (6.6, y))
        f.plate("stone:honey", s.box(0, 12 if q < 0 else 20.9, 13.2, 36))
        f.plate("stone", s.box(0, 36, 13.2, 38.4))
        f.plate("stone:worn", ring(6.6, 30.5, 4.5, 12), .08)
        f.relief("stone", s.Polygon([(1.6, 38.3), (11.6, 38.3), (6.6, 47.8)]), -.5, 0)
        for e in (-1, 1):
            for (x, y, r), z0, z1, z2 in ((((5.95, 31.2, 1.05), 11, 44.6, 52), ((13.25, 31.85, 1.6), DEPTH, 37.4, 45.7)) if q > 0 else
                                          (((6.4, -30.8, 1.45), 12, 44.6, 52), ((14.4, -31.25, 1.6), DEPTH, 37.4, 45.7))):
                turned(m, "stone", e * x, y, [(r, z0), (r, z1)], 5)
                turned(m, "stone:worn", e * x, y, [(r + .1, z1), (0, z2)], 5)
            slab(e * 7.0, 31.2 if q > 0 else -31.2, (e, 0), [(0, 38), (0, 33.6), (4.9, 30.9), (4.9, 34.9)], .8)
    # The stages of the north front.
    f = Face(m, (12.6, 32.45), (-12.4, 32.45))
    f.plate("stone:honey", s.box(0, 10.9, f.size, 24.6))
    for x in (9.55, 2.55, -2.45, -9.45):
        for d in ((-.8, .8) if abs(x) < 5 else (0,)):
            f.plate("leaded", pointed(12.6 - x + d, .52, 14.3, 17.2, .95, 1), .1)
    f.plate("stone:worn", s.box(0, 21.3, f.size, 23.3), .05)
    flat(m, "lead", s.box(-12.4, 30.4, 12.6, 32.45), 24.6)
    for x, top in ((13.2, 33.4), (6.05, 38.2), (-6.0, 38.2), (-13.0, 33.4)):
        slab(x, 30.45, (0, 1), [(0, DEPTH), (3.75, DEPTH), (3.75, 24), (3.05, top), (1.6, top + 1.6), (0, top + 1.6)], 1.75)
    porches(m, True)
    f = Face(m, (-13.75, -32.1), (13.95, -32.1))
    f.plate("stone:honey", s.box(0, DEPTH, f.size, AISLE + 1))
    for e in (1, -1):
        slab(e * 6.05, -32.1, (0, -1), [(0, DEPTH), (3.5, DEPTH), (3.5, 20.6), (2.3, 27.6), (.6, 34.5), (0, 34.5)], 1.95)
    block(m, "stone:honey", (-14.5, -31.9), (-1, 0), 5.0, 4.6, DEPTH, 21.5)
    # Roofs and the crossing.
    for a, b in zip(APSE, APSE[1:]):
        high(b, a, [np.hypot(*np.subtract(b, a)) / 2])
    top = np.array([25.6, 0.])
    roof(m, "lead", (6.65, 0), top, 6.2, 38.3, RIDGE)
    end = [(25.6, 6.2), (28.1, 5.65), (31.45, 2.45), (31.45, -2.45), (28.1, -5.65), (25.6, -6.2)]
    for a, b in zip(end, end[1:]):
        m.add("lead", [at(*b, 38.3), at(*a, 38.3), at(*top, RIDGE)])
    roofs(m, True)
    box(m, "stone", -6.65, 6.65, -6.65, 6.65, 36, 49.3, (0, 1), 0)
    rim = [(7, -7), (7, 7), (-7, 7), (-7, -7)]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        m.add("lead", [at(*a, 49.3), at(*b, 49.3), at(0, 0, 53.2)])
        f = Face(m, (a[0] * .95, a[1] * .95), (b[0] * .95, b[1] * .95))
        for c in (3.6, 9.7):
            f.plate("dark", s.box(c - .5, 45.2, c + .5, 47.8), .06)
    f = Face(m, (-54, -17.28), (-13.75, -17.28))
    f.plate("stone:honey", s.box(0, DEPTH, f.size, 12.5))
    for a, b in zip(SOUTH[2:], SOUTH[3:]):
        f.plate("dark", pointed((a + b) / 2 + 54, 1.8, 5.4, 7.4, 3.0, 1), .05)
    sacristy(m, True)
    return m


if __name__ == "__main__":
    finish(full(), POINT, HERE / "westminster-abbey.glb")
    finish(far(), POINT, HERE / "westminster-abbey-far.glb")
