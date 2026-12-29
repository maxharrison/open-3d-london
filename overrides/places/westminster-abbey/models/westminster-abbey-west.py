"""The west front of Westminster Abbey: the two towers of 1745 with the clock, and between them the great window, the ten
statues and the west door."""

from pathlib import Path

import numpy as np
import shapely as s

from abbey import *
from abbey import DEPTH, Model

HERE = Path(__file__).resolve().parent
POINT = np.array([530006, 179496])
COLOURS = MATERIALS | {"gold": (0xA88640, .4, .5)}
del COLOURS["wood"]

# Heights from three photos of the west front. The camera of the main one was fitted to OSM and to the known 68.7 m.
PLINTH, BASE = 8.3, 15.1                    # the plain foot of the buttresses
LOW = (15.1, 18.9, 25.0, 29.2, 35.4)        # the mouldings of the medieval part
CORNICE, LEDGE = 36.8, 38.6                 # the great cornice, and the top of the panels on it
HIGH = (44.9, 48.1, 55.7, 62.2)             # the mouldings of the part of 1745
PARAPET, TEETH, PIER = 63.0, 64.6, 65.5
TIP = 73.3

# The plan of the north tower from OSM: its middle part and its four corners, low down and high up. The south one is alike.
CORE = s.box(-81.36, 5.0, -71.0, 15.15)
CORNERS = [(-82.55, 12.07, -78.1, 16.45), (-82.55, 3.75, -78.1, 8.07), (-74.2, 12.2, -69.76, 16.5), (-74.2, 3.75, -69.76, 8.1)]
UPPER = [(-82.17, 12.5, -78.45, 16.08), (-82.17, 4.12, -78.45, 7.6), (-73.8, 12.58, -70.23, 16.17), (-73.8, 4.12, -70.23, 7.6)]


def statue(m, x, y, z, high, way, name="stone"):
    """A robed statue with folded arms, for the places that people see from close by."""
    a = np.arctan2(way[1], way[0])
    turned(m, name, x, y, [(r * high, z + h * high) for r, h in ((.17, 0), (.14, .3), (.125, .52), (.155, .66), (.165, .76), (.06, .83), (.075, .87), (.08, .93), (0, 1))], 7, a)
    side = np.array([-way[1], way[0]])
    for q in (-1, 1):                       # the arms meet in front
        elbow, hand = np.array([x, y]) + side * q * .19 * high, np.array([x, y]) + side * q * .03 * high + way * .19 * high
        m.beam(name, at(*(np.array([x, y]) + side * q * .15 * high), z + .77 * high), at(*elbow, z + .56 * high), .075 * high, .08 * high, at(*way, LEVEL))
        m.beam(name, at(*elbow, z + .57 * high), at(*hand, z + .62 * high), .07 * high, .07 * high, (0, 1, 0))
    fin(m, name, (x, y), way, .05 * high, [(.1 * high, z), (.19 * high, z), (.15 * high, z + .4 * high), (.1 * high, z + .5 * high)], name)


def plan(corners, more=0.):
    shape = s.union_all([CORE, *[s.box(a - more, b - more, c + more, d + more) for a, b, c, d in corners]])
    return s.simplify(shape, .02)


def turn_y(shape, q):
    """The same shape for the north tower, or mirrored for the south one."""
    return shape if q > 0 else s.affinity.scale(shape, 1, -1, origin=(0, 0))


def recesses(line):
    """The numbers of the stretches between two buttresses, which have openings of their own."""
    d = np.roll(line, -1, axis=0) - line
    long, mid = np.hypot(*d.T), line + d / 2
    return np.flatnonzero((long > 3) & (long < 5.2) & ((np.abs(mid[:, 0] - CORE.bounds[0]) < .2) | (np.abs(np.abs(mid[:, 1]) - CORE.bounds[3]) < .2)))


def moulding(m, line, z, out=.35, high=.45, gaps=()):
    band(m, "stone", line, [(0, z - high), (out, z - .1), (out, z), (0, z + .2)], True, gaps)


def pillar(f, storeys, ribs=3, d=.16):
    """Upright mouldings on the front of a buttress, with little gables on top of every second row of panels."""
    w = f.size / ribs
    for k in range(ribs + 1):
        c = min(max(k * w, .13), f.size - .13)
        for z0, z1 in storeys:
            rib(f, "stone", c, .24, z0, z1, 0, d)
    for z0, z1 in storeys[1::2]:
        for k in range(ribs):
            c = (k + .5) * w
            f.relief("stone", s.Polygon([(c - w * .4, z1 - 2.3), (c - w * .22, z1 - 2.3), (c, z1 - 1.5), (c + w * .22, z1 - 2.3), (c + w * .4, z1 - 2.3), (c + w * .12, z1 - 1.1),
                                         (c, z1 - .1), (c - w * .12, z1 - 1.1)]), 0, d + .1)
    for z0, z1 in storeys[::2]:             # plain round heads
        for k in range(ribs):
            c = (k + .5) * w
            f.plate("stone", s.box(c - w / 2, z1 - .7, c + w / 2, z1).difference(pointed(c, w / 2 - .12, z1 - 2, z1 - .65, .5, 2)), d - .02)


def louvres(f, p, c, half, foot, top, count, d):
    """Sloping boards behind the mullions of a bell window."""
    n = int((top - foot) / .55)
    for k in range(n):
        z = foot + (k + .5) * (top - foot) / n
        q = p.intersection(s.box(c - half, z, c + half, z + .02))
        if q.is_empty:
            continue
        x0, _, x1, _ = q.bounds
        quad(f.m, "stone:worn", f.at(x0, z - .2, d + .22), f.at(x1, z - .2, d + .22), f.at(x1, z + .12, d), f.at(x0, z + .12, d), [*f.way, .6])


def low_bay(m, f, wall, front):
    """The recess between two buttresses in the medieval part: a niche, blind tracery and a bell window. front is the west."""
    c, holes = f.size / 2, []
    h = 1.6
    p = pointed(c, h, 9.9, 15.6, 3.0, 5)
    holes.append(p)
    f.reveal("stone", p, -.7)
    slit = pointed(c + .62, .45, 10.6, 15.0, .8)
    f.plate("stone", p.difference(slit), -.7)
    f.plate("leaded", slit, -.75)
    f.relief("stone", s.box(c - .1, 9.9, c + .1, 15.2), -.7, -.45, "all")
    f.relief("stone", ring(c, 16.6, .85, 8).difference(foils(c, 16.6, .68, 4)), -.7, -.5)
    p = pointed(c, h, 20.1, 22.3, 2.1, 5)   # three round panels over a row of small lights
    holes.append(p)
    f.reveal("stone", p, -.5)
    f.plate("stone:worn", p, -.5)
    cut = [foils(c, 23.35, .68, 4), foils(c - .76, 21.95, .68, 4), foils(c + .76, 21.95, .68, 4), *lights(c, h - .05, 20.2, 20.75, 6, .12, 1.)]
    f.relief("stone", p.difference(s.union_all(cut)), -.5, -.3, "none")
    p = pointed(c, 1.65, 29.6, 32.2, 2.0, 5)
    holes.append(p)
    f.reveal("stone", p, -.8)
    f.plate("dark", p, -.8)
    louvres(f, p, c, 1.65, 29.6, 33.4, 3, -.75)
    f.relief("stone", p.difference(s.union_all([*lights(c, 1.62, 29.6, 31.6, 3, .2, 1.5), *[pointed(c + x, .3, 32.7, 33.0, .5, 2) for x in (-.42, .42)]])), -.5, -.3, "none")
    for q in holes:
        f.plate("stone", q.buffer(.25, join_style="mitre", mitre_limit=2).difference(q).intersection(s.box(-9, q.bounds[1], 99, 99)), .07)
    f.plate("stone", wall.difference(s.union_all(holes)))
    for k in range(4):                      # panels under the bell window
        rib(f, "stone", c - 1.6 + k * 1.067, .14, 25.3, 28.9, 0, .1)


def dial(f, c, z, r, clock):
    """The clock on the north tower, or the white ring on the south one. Both have a small rose in the middle."""
    n = 24
    out, mid = ring(c, z, r, n), ring(c, z, r * .62, n)
    if clock:
        f.relief("gold", out.difference(ring(c, z, r * .93, n)), .0, .3)
        f.plate("dark", ring(c, z, r * .93, n), .2)
        f.relief("gold", ring(c, z, r * .64, n).difference(ring(c, z, r * .58, n)), .2, .24, "none")
        for k in range(12):                 # the hours, as plain strokes
            a = np.radians(30 * k)
            e, g = np.array([np.sin(a), np.cos(a)]), np.array([np.cos(a), -np.sin(a)])
            wide = .11 if k % 3 else .17
            p = [np.array([c, z]) + e * r * u + g * v for u, v in ((.68, -wide * .7), (.9, -wide), (.9, wide), (.68, wide * .7))]
            f.plate("gold", s.Polygon(p), .25)
        for a, long, wide in ((np.radians(-28), r * .5, .13), (np.radians(152), r * .85, .09)):
            e, g = np.array([np.sin(a), np.cos(a)]), np.array([np.cos(a), -np.sin(a)])
            f.plate("gold", s.Polygon([np.array([c, z]) - e * .4 + g * wide, np.array([c, z]) - e * .4 - g * wide, np.array([c, z]) + e * long]), .34)
    else:
        f.relief("stone", out.difference(mid), 0, .4)
        f.plate("dark", mid, .05)
    for k in range(12):                     # the petals
        a = np.radians(30 * k + 15)
        e, g = np.array([np.sin(a), np.cos(a)]), np.array([np.cos(a), -np.sin(a)])
        p = [np.array([c, z]) + e * r * u + g * v for u, v in ((.14, -.02), (.52, -.06), (.52, .06), (.14, .02))]
        f.plate("gold" if clock else "stone", s.Polygon(p), .27 if clock else .1)
    f.plate("gold" if clock else "stone", ring(c, z, r * .16, 8), .28)


def high_bay(m, f, front, clock):
    """The recess between two corners in the part of 1745: a dial under a carved pediment, and a tall bell window."""
    c, h = f.size / 2, 1.72
    p = pointed(c, h, 48.5, 54.5, 3.7, 5)
    f.reveal("stone", p, -.8)
    f.plate("dark", p, -.8)
    louvres(f, p, c, h, 48.5, 57.0, 3, -.75)
    cut = [*lights(c, h - .02, 48.5, 50.9, 3, .22, 1.), *lights(c, h - .02, 51.7, 54.3, 3, .22, 1.),
           pointed(c - .72, .4, 55.0, 55.7, .8, 2), pointed(c + .72, .4, 55.0, 55.7, .8, 2), ring(c, 57.2, .3, 6)]
    f.relief("stone", p.difference(s.union_all(cut)), -.5, -.25, "none")
    hood = s.Polygon([(c - 2.3, 54.3), (c + 2.3, 54.3), (c + 2.2, 55.6), (c + 1.6, 57.4), (c + .8, 58.9), (c + .3, 59.7), (c, 60.7),
                      (c - .3, 59.7), (c - .8, 58.9), (c - 1.6, 57.4), (c - 2.2, 55.6)])
    f.relief("stone", hood.difference(p.buffer(.12, join_style="mitre", mitre_limit=2)), 0, .4)
    f.plate("stone", s.box(0, LEDGE - 2, f.size, PARAPET).difference(p))
    turned(m, "stone", *f.spot(c, .3), [(.12, 60), (.45, 60.5), (.15, 60.9), (.38, 61.3), (0, 61.8)], 5)
    for k in (-3, -2, -1, 1, 2, 3):         # hanging tracery beside the point of the hood
        x = c + k * .62
        z = 59.0 + (.5 if abs(k) == 1 else 0 if abs(k) == 2 else -.8)
        rib(f, "stone", x, .13, z, 61.9, 0, .12)
        f.relief("stone", s.Polygon([(x - .3, z + .35), (x, z - .35), (x + .3, z + .35), (x, z + .75)]), 0, .14)
    dial(f, c, 41.35, 2.3, clock)
    # The pediment over the dial: two curled ends on brackets, with a mask and leaves between them.
    for q in (-1, 1):
        f.box("stone", *sorted((c + q * 1.75, c + q * 2.3)), 43.0, 44.4, 0, .5)
        curl = s.Polygon([(c + q * a, z) for a, z in ((2.45, 44.4), (2.45, 44.75), (1.8, 45.0), (1.15, 45.6), (.62, 46.45), (.35, 46.2), (.7, 45.35), (1.35, 44.6), (1.9, 44.4))])
        f.relief("stone", curl.buffer(0), 0, .75)
        for a, z, r in ((1.0, 46.9, .33), (1.6, 46.6, .36), (2.15, 46.2, .33), (1.75, 47.3, .3), (2.2, 47.1, .28), (1.2, 44.6, .35)):
            f.bump("stone:worn" if a > 2 else "stone", c + q * a, z, r, 0, .28, 5)
    for z, r in ((44.6, .5), (45.3, .42), (46.5, .5), (47.2, .34)):
        f.bump("stone", c, z, r, 0, .75, 6)


def tower(m, q):
    fix = lambda shape: turn_y(shape, q)
    low, high = fix(plan(CORNERS)), fix(plan(UPPER))
    foot, base = path(fix(plan(CORNERS, .28))), path(fix(plan(CORNERS, .14)))
    ring_ = path(low)

    def sides(line):
        return [(line[k], line[(k + 1) % len(line)]) for k in range(len(line))]
    band(m, "stone", foot, [(0, DEPTH), (0, PLINTH - .3)], True)
    band(m, "stone", foot, [(0, PLINTH - .3), (-.14, PLINTH)], True)
    band(m, "stone", base, [(0, PLINTH), (0, BASE - .4), (.12, BASE - .2), (-.14, BASE)], True, recesses(base))
    storeys = [(LOW[k] + .2, LOW[k + 1] - .45) for k in range(4)]
    for a, b in sides(ring_):
        f = Face(m, a, b)
        x, y = (a + b) / 2
        west, north, east = f.way[0] < -.5, f.way[1] * q > .5, f.way[0] > .5
        recess = 3.7 < f.size < 4.2 and (abs(x + 81.36) < .1 or abs(abs(y) - 15.15) < .1)
        wall = s.box(0, DEPTH, f.size, CORNICE)
        if recess and (west or north):
            low_bay(m, f, wall, west)
            continue
        f.plate("stone", wall)
        if f.size > 4.2 and (west or north) or f.size > 4.2 and east and abs(x + 69.76) < .1:
            pillar(f, storeys if not east else storeys[2:])
            if not east:                    # the round heads on top of the plain foot
                w = f.size / 3
                f.plate("stone", s.box(.1, 13.4, f.size - .1, 14.7).difference(s.union_all([pointed((j + .5) * w, w / 2 - .12, 12, 13.6, .75, 3) for j in range(3)])), .2)
        elif 1.0 < f.size < 1.4 and not east:
            for z0, z1 in storeys:
                rib(f, "stone", f.size / 2, .16, z0, z1, 0, .08)
    for z in LOW[1:4]:
        moulding(m, ring_, z, .22, .35)
    band(m, "stone", ring_, [(0, 34.9), (.2, 35.1), (.2, 35.4), (.1, 35.5), (.1, 36.0), (.75, 36.5), (.75, CORNICE), (.3, CORNICE + .25), (.3, LEDGE - .3), (.42, LEDGE - .2), (.42, LEDGE), (-.4, LEDGE + .15)], True)
    # A row of small dark openings in the panels on the cornice.
    for a, b in sides(ring_):
        f = Face(m, a, b)
        x, _ = (a + b) / 2
        if f.size > 3 and f.way[0] < .5:
            n = int(f.size / .62)
            for k in range(n):
                f.plate("stone:worn", s.box(f.size / 2 + (k - (n - 1) / 2) * .62 - .18, CORNICE + .65, f.size / 2 + (k - (n - 1) / 2) * .62 + .18, LEDGE - .55), .32)
    # The part of 1745.
    ring_ = path(high)
    storeys = [(LEDGE + .2, HIGH[0] - .4), (HIGH[0] + .2, HIGH[1] - .4), (HIGH[1] + .2, HIGH[2] - .4), (HIGH[2] + .2, HIGH[3] - .3)]
    for a, b in sides(ring_):
        f = Face(m, a, b)
        x, y = (a + b) / 2
        if f.size > 4.4:
            high_bay(m, f, f.way[0] < -.5, q > 0 and f.way[0] < -.5)
            continue
        f.plate("stone", s.box(0, LEDGE - .3, f.size, PARAPET))
        if f.size > 3:
            for z0, z1 in storeys:          # a sunk panel with a small flower in its top
                for c in (.3, f.size - .3):
                    rib(f, "stone", c, .6, z0, z1, 0, .2)
                rib(f, "stone", f.size / 2, f.size - 1.2, z1 - .35, z1, 0, .2)
                if z1 - z0 > 4:
                    f.relief("stone", s.Polygon([(f.size / 2 - .42, z1 - 1.0), (f.size / 2, z1 - 1.75), (f.size / 2 + .42, z1 - 1.0), (f.size / 2, z1 - .45)]), 0, .14)
    for z in HIGH[:3]:
        moulding(m, ring_, z, .42, .55, recesses(ring_) if z == HIGH[2] else ())
    band(m, "stone", ring_, [(0, 62.0), (.2, 62.2), (.55, 62.6), (.55, 62.9), (.1, PARAPET)], True)
    flat(m, "lead", s.box(*fix(CORE).bounds), 63.4)
    # The open parapet with its small houses, and the four corners with their spires.
    x0, y0, x1, y1 = fix(CORE).bounds
    line = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for a, b in zip(line, line[1:] + line[:1]):
        f = Face(m, a, b)
        g = s.box(2.7, PARAPET, f.size - 2.7, TEETH)
        n, w = 8, (f.size - 5.4) / 8
        holes = [s.box(2.7 + (k + .5) * w - .2, PARAPET + .45, 2.7 + (k + .5) * w + .2, TEETH - .4) for k in range(n)]
        for k in range(3):
            c = f.size / 2 + (k - 1) * 1.65
            g = g.union(s.Polygon([(c - .5, TEETH - .1), (c + .5, TEETH - .1), (c + .5, TEETH + .65), (c, TEETH + 1.35), (c - .5, TEETH + .65)]))
            holes.append(s.Polygon([(c - .2, TEETH + .25), (c + .2, TEETH + .25), (c + .2, TEETH + .6), (c, TEETH + .85), (c - .2, TEETH + .6)]))
        g = g.difference(s.union_all(holes))
        f.relief("stone", g, -.25, .15)
        h = Face(m, f.spot(f.size, -.25), f.spot(0, -.25))
        h.plate("stone", s.affinity.scale(g, -1, 1, origin=(f.size / 2, 0)))
    for a, b, c, d in UPPER:
        x, y = (a + c) / 2, q * (b + d) / 2
        r = 1.42
        block(m, "stone", (x, y), (1, 0), 2 * r + .15, 2 * r + .15, PARAPET, PIER, (0, 1))
        block(m, "stone", (x, y), (1, 0), 2 * r + .4, 2 * r + .4, PIER, PIER + .25, ())
        turned(m, "stone", x, y, [(1.42, PIER + .2), (1.05, 66.3), (.92, 67.0), (.82, 67.8), (1.0, 68.0), (.72, 68.2)], 8)
        for k in range(4):                  # scrolls against the foot of the spire
            g = np.radians(45 + 90 * k)
            fin(m, "stone", (x, y), (np.cos(g), np.sin(g)), .3, [(.6, PIER + .2), (1.75, PIER + .2), (1.7, PIER + .9), (1.25, 66.9), (1.1, 67.5), (.6, 67.6)], "stone")
        turned(m, "stone", x, y, [(.72, 68.2), (.1, 72.7), (.26, 72.9), (.06, 73.1), (0, TIP + .3)], 8)
        for k in range(4):                  # crockets up the spire
            g = np.radians(45 * 2 * k)
            for z in (69.0, 69.9, 70.8, 71.7):
                r = .72 - .62 * (z - 68.2) / 4.5
                e = np.array([np.cos(g), np.sin(g)])
                fin(m, "stone", (x + e[0] * r * .8, y + e[1] * r * .8), e, .14, [(0, z), (.26, z + .1), (.2, z + .32), (0, z + .3)], "stone")
    if q > 0:                               # the flagpole
        turned(m, "stone", -76.2, 10.1, [(.09, 63.4), (.06, 81.5), (0, 81.6)], 5)


def middle(m):
    """The front of the nave between the towers."""
    x = -80.5
    f = Face(m, (x, 3.85), (x, -3.85))
    c, h = 3.85, 3.62
    p = pointed(c, h, 18.8, 29.3, 5.2, 7)
    f.reveal("stone", p, -.7)
    f.plate("leaded", p, -.7)
    # Seven lights in three rows, and a net of small openings in the head.
    cut, w = [], 2 * h / 7
    for z0, z1 in ((18.95, 21.2), (22.0, 24.6), (25.4, 28.3)):
        cut += lights(c, h, z0, z1, 7, .2, 1.25, 2)
    for k in range(7):
        cut.append(foils(c - h + (k + .5) * w, 29.35, .33, 4))
    for row, z in ((6, 30.4), (5, 31.45), (4, 32.45), (2, 33.4)):
        for k in range(row):
            u = c + (k - (row - 1) / 2) * w
            d = pointed(u, .36, z - .3, z + .15, .55, 2)
            if p.buffer(-.1).contains(d):
                cut.append(d)
    f.relief("stone", p.difference(s.union_all(cut)), -.7, -.45, "none")
    for k in range(1, 7):
        rib(f, "stone", c - h + k * w, .32 if k in (2, 5) else .16, 18.8, 31.5 if k in (2, 5) else 29.3, -.7, -.1 if k in (2, 5) else -.35)
    f.relief("stone", p.buffer(.55, join_style="mitre", mitre_limit=2).difference(p.buffer(.2, join_style="mitre", mitre_limit=2)).intersection(s.box(0, 29, 7.7, 99)), 0, .3)
    f.plate("stone", s.box(0, 12, 7.7, 36.2).difference(p))
    f.sweep("stone", [(0, 34.9), (.2, 35.1), (.2, 35.4), (.1, 35.5), (.1, 36.0), (.75, 36.5), (.75, CORNICE), (.3, CORNICE + .25), (.3, LEDGE - .3), (.42, LEDGE - .2), (.42, LEDGE), (-.3, LEDGE + .1)], 0, 7.7, False)
    f.relief("stone", s.box(0, LEDGE, 7.7, 40.3).difference(s.union_all([s.box(.25 + k * .56, LEDGE + .5, .55 + k * .56, 39.9) for k in range(13)])), -.05, .15)
    f.plate("stone:worn", s.box(0, LEDGE + .3, 7.7, 40.1), -.1)
    g = Face(m, (-79.5, 4.6), (-79.5, -4.6))
    gable = s.Polygon([(0, 38.4), (9.2, 38.4), (4.6, 47.9)])
    small = pointed(4.6, .85, 41.5, 43.2, 1.3, 4)
    g.reveal("stone", small, -.3)
    g.plate("leaded", small, -.3)
    g.relief("stone", small.difference(s.union_all([*lights(4.6, .8, 41.6, 42.7, 3, .14, 1.4)])), -.3, -.15, "none")
    g.relief("stone", gable.difference(small), -.9, 0)
    for k in (-1, 1):
        a, b = (4.6 + k * 4.7, 38.4), (4.6, 48.1)
        m.hexa("stone", [g.at(a[0], a[1], d) for d in (.15, -1.)] + [g.at(a[0] - k * .5, a[1], d) for d in (-1., .15)] +
               [g.at(b[0], b[1], d) for d in (.15, -1.)] + [g.at(b[0], b[1] - .9, d) for d in (-1., .15)])
    turned(m, "stone", *g.spot(4.6, -.4), [(.3, 47.6), (.2, 48.4), (.32, 48.7), (.12, 49.0), (.1, 50.9), (0, 51)], 6)
    m.hexa("stone", [g.at(a, z, d) for z in (49.85, 50.15) for a, d in ((4.05, -.3), (5.15, -.3), (5.15, -.5), (4.05, -.5))])

    # The buttresses with statues beside the window.
    for q in (1, -1):
        y = q * 5.55
        for x0, w, z0, top in ((-85.0, 1.7, 0, 21.2), (-84.0, 1.55, 20.4, 31.4)):
            z0 = z0 or DEPTH
            deep = -82.4 - x0
            fin(m, "stone", (-82.4, y + q * .3), (-1, 0), w, [(0, z0), (deep, z0), (deep, top - 1.2), (deep - .6, top), (0, top)])
            k = Face(m, (x0, y + q * .3 + w / 2), (x0, y + q * .3 - w / 2))
            for z in ((16.4, 19.0) if x0 < -84.5 else (22.4, 27.0)):
                figure_in_niche(k, w / 2, z, 1.65, 0, half=.5)
                spot = k.spot(w / 2, .25)
                turned(m, "stone", *spot, [(.3, z + 2.5), (.04, z + 4.1)], 4)
                k.plate("stone:worn", s.box(w / 2 - .4, z, w / 2 + .4, z + 1.7), .02)
    porch(m)


def porch(m, far=False):
    """The west porch. People can walk into it up to the door."""
    x0, back, half = -84.95, 4.75, 2.55
    f = Face(m, (x0, 5.15), (x0, -5.15))
    c = 5.15
    n = 1 if far else 5
    arch = lambda t: pointed(c, half + (1.45 - half) * t, 4.3, 7.9, 3.2 - 1.25 * t, 1 if far else 5)
    shapes = [arch(t) for t in np.linspace(0, 1, n + 1)]
    depth = np.linspace(0, back, n + 1)
    if far:                                 # one smooth funnel
        a, b = np.asarray(shapes[0].exterior.coords)[:-1], np.asarray(shapes[1].exterior.coords)[:-1]
        for k in range(1, len(a)):
            i = (k + 1) % len(a)
            middle_ = np.array([c, 6.5])
            look = middle_ - (a[k] + a[i]) / 2
            quad(m, "stone:honey", f.at(*a[k], 0), f.at(*a[i], 0), f.at(*b[i], -back), f.at(*b[k], -back), [*(f.step * look[0]), look[1]])
    else:
        for k in range(n):
            f.reveal("stone:honey" if k % 2 else "stone", shapes[k], -depth[k + 1], -depth[k])
            f.plate("stone:honey", shapes[k].difference(shapes[k + 1]), -depth[k + 1])
    f.plate("dark", shapes[-1], -back)
    # The floor lies .06 m above the ground of the map.
    quad(m, "stone", at(x0 - .1, half + .03, 4.61), at(x0 - .1, -half - .03, 4.61), at(x0 + back, -1.8, 4.69), at(x0 + back, 1.8, 4.69), (0, 0, 1))
    f.plate("stone", s.box(0, DEPTH, 10.3, 18.15).difference(shapes[0]))
    for a, b in (((-81.0, 5.15), (x0, 5.15)), ((x0, -5.15), (-81.0, -5.15))):
        Face(m, a, b).plate("stone", s.box(0, DEPTH, 3.95, 18.15))
    flat(m, "lead", s.box(x0, -5.15, -80.5, 5.15), 18.15)
    if far:
        return
    f.relief("stone", shapes[0].buffer(.35, join_style="mitre", mitre_limit=2).difference(shapes[0]).intersection(s.box(0, 7.7, 11, 99)), 0, .2)
    f.sweep("stone", [(.25, DEPTH), (.25, 5.6), (0, 5.9)], 0, c - half, True)
    f.sweep("stone", [(.25, DEPTH), (.25, 5.6), (0, 5.9)], c + half, 10.3, True)
    # The ten martyrs of the twentieth century under their canopies, and the frieze of shields above them.
    f.sweep("stone", [(0, 11.5), (.3, 11.7), (.3, 11.95), (0, 12.0)], 0, 10.3)
    f.plate("stone:worn", s.box(.45, 12.1, 9.85, 14.4), .02)
    w = 9.4 / 10
    for k in range(11):
        f.box("stone", .45 + k * w - .07, .45 + k * w + .07, 12.0, 15.9, 0, .3, (0, 1, 4))
    for k in range(10):
        u = .45 + (k + .5) * w
        f.box("stone", u - .27, u + .27, 11.95, 12.25, 0, .4, (0, 4))
        statue(m, *f.spot(u, .2), 12.25, 1.85, f.way, "stone:honey")
        gablet(f, "stone", u, .46, 14.35, 1.1, 0, .42, "stone")
        f.plate("stone:worn", s.box(u - .2, 15.0, u + .2, 15.9), .03)
    f.sweep("stone", [(0, 16.1), (.35, 16.4), (.35, 16.6), (.12, 16.7), (.12, 17.6), (.4, 17.8), (.4, 18.1), (0, 18.2)], 0, 10.3)
    for k in range(9):
        f.bump("gold" if k in (3, 4, 5) else "stone:worn", .9 + k * 1.06, 17.15, .3, .12, .14, 4 if k != 4 else 6)
    for u in (.75, 1.75, 8.55, 9.55):       # four larger statues beside the door
        f.plate("stone:worn", s.box(u - .36, 7.9, u + .36, 10.4), .02)
        f.box("stone", u - .3, u + .3, 7.5, 7.9, 0, .42, (4,))
        statue(m, *f.spot(u, .2), 7.9, 2.0, f.way)
        gablet(f, "stone", u, .44, 10.1, 1.0, 0, .42, "stone")
    for q in (1, -1):                       # and the ends of the porch
        for z in (12.0, 16.4):
            moulding_ = Face(m, *(((-82.5, 5.15), (x0, 5.15)) if q > 0 else ((x0, -5.15), (-82.5, -5.15))))
            moulding_.sweep("stone", [(0, z - .3), (.25, z - .1), (.25, z + .1), (0, z + .2)], 0, moulding_.size, False)


def full():
    m = Model(COLOURS)
    tower(m, 1)
    tower(m, -1)
    middle(m)
    return m


def far():
    m = Model(COLOURS)
    for q in (1, -1):
        for corners, z0, z1 in ((CORNERS, DEPTH, CORNICE), (UPPER, LEDGE - .1, PARAPET)):
            line = path(turn_y(plan(corners), q))
            band(m, "stone", line, [(0, z0), (0, z1)], True)
            for a, b in zip(line, np.roll(line, -1, axis=0)):
                f = Face(m, a, b)
                c = f.size / 2
                if z0 == DEPTH and 3.7 < f.size < 4.2 and f.way[0] < .5:
                    f.plate("stone:worn", s.box(c - 1.5, 20.2, c + 1.5, 23.8), .05)
                    f.plate("dark", pointed(c, 1.5, 29.6, 32.2, 1.9, 1), .05)
                    f.plate("leaded", s.box(c + .2, 10.6, c + 1.0, 15.6), .05)
                elif z0 > 9 and f.size > 4.4:
                    f.plate("stone:worn", pointed(c, 1.45, 48.5, 54.6, 2.9, 1), .05)
                    f.plate("dark" if q > 0 and f.way[0] < -.5 else "stone:worn", ring(c, 41.35, 1.75, 6), .1)
        line = path(turn_y(plan(CORNERS), q))
        band(m, "stone", line, [(0, 36.0), (.75, 36.6), (.35, LEDGE), (-.4, LEDGE)], True)
        line = path(turn_y(plan(UPPER), q))
        band(m, "stone", line, [(0, 62.1), (.5, 62.8), (0, PARAPET)], True)
        for z in HIGH[:3]:
            band(m, "stone", line, [(.4, z - .1), (0, z + .2)], True)
        flat(m, "lead", s.box(*turn_y(CORE, q).bounds), 63.4)
        x0, y0, x1, y1 = turn_y(CORE, q).bounds
        box(m, "stone", x0, x1, y0, y1, PARAPET - .1, 65.0, (0, 1))
        for a, b, c, d in UPPER:
            x, y = (a + c) / 2, q * (b + d) / 2
            block(m, "stone", (x, y), (1, 0), 3.0, 3.0, PARAPET, PIER, (0,))
            turned(m, "stone", x, y, [(1.3, PIER), (.85, 68), (0, TIP + .3)], 5)
    turned(m, "stone", -76.2, 10.1, [(.25, 63.4), (.2, 81.5)], 3)
    f = Face(m, (-80.5, 3.85), (-80.5, -3.85))
    f.plate("stone", s.box(0, 12, 7.7, 40.2))
    f.plate("leaded", pointed(3.85, 3.4, 18.8, 29.3, 5.0, 2), .06)
    g = Face(m, (-79.5, 4.6), (-79.5, -4.6))
    g.relief("stone", s.Polygon([(0, 38.4), (9.2, 38.4), (4.6, 48)]), -.9, 0)
    for q in (1, -1):
        for x0, w, z0, top in ((-85.0, 1.7, DEPTH, 21.2), (-84.0, 1.55, 20.4, 31.4)):
            deep = -82.4 - x0
            fin(m, "stone", (-82.4, q * 5.85), (-1, 0), w, [(0, z0), (deep, z0), (deep, top - 1.2), (0, top)])
    f = Face(m, (-84.95, 5.15), (-84.95, -5.15))
    f.plate("stone:worn", s.box(.45, 12.1, 9.85, 15.9), .05)
    porch(m, True)
    return m


if __name__ == "__main__":
    finish(full(), POINT, HERE / "westminster-abbey-west.glb")
    finish(far(), POINT, HERE / "westminster-abbey-west-far.glb")
