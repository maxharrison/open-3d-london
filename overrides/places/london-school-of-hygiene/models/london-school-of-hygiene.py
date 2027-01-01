"""The London School of Hygiene and Tropical Medicine, by Morley Horder and Verner Rees from 1926 to 1929: Portland stone, with gilded insects
on the balconies and a carved panel over the door on Keppel Street.

u goes along Keppel Street from Gower Street to Malet Street, v goes into the building and z is above sea level, all in metres. OSM gives the
plan, the survey the roofs. Three photos, measured together with the plan, give the storeys and the windows on Keppel Street and on Gower
Street. The right half of Keppel Street mirrors the left one. The side on Malet Street is on no photo and repeats Gower Street."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 26.36, 22.0
STONE, GLASS, SASH, STEEL, GOLD, DARK, ROOF = "stone", "glass", "sash", "steel", "gold", "dark", "roof"
LOOKS = {STONE: (0xC6C0B3, 0, .85), GLASS: (0x3B464C, .1, .2), SASH: (0xDEDCD6, 0, .7), STEEL: (0x7F8B94, .1, .6), GOLD: (0xC09A3E, .4, .45),
         DARK: (0x26302C, 0, .5), ROOF: (0x6C6E6E, 0, .85)}
LONG, DEEP = 52.35, 15.2                     # the block on Keppel Street
STEP, END = .7, 5.1                          # its outer bays stand back by this much, and their width
MID = LONG / 2
BAYS = [MID + q * x for q in (-1, 1) for x in (4.55, 8.7, 12.85, 17.0)]
OUTER = 3.75                                 # the window of an outer bay, from the corner
SIDE = (4.5, 8.12, 11.74)                    # the windows on the short sides
STOREYS = ((28.1, 30.45), (31.95, 35.15), (37.65, 39.7))   # sill and head: ground floor, first floor, third floor
ATTIC = (41.75, 43.75)
FRIEZE, CORNICE, TOP = 39.95, 41.7, 46.2
WEST, EAST, NORTH = 1.2, 50.95, 82.7         # the long wings behind


class School(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (529814.15, 181831.96), (529856.73, 181862.42), LEVEL)
        self.near = near

    def window(self, w, c, half, z0, z1, d=0, cols=3, rows=3, sill=True, frame=0):
        """A window with white bars and a stone sill. frame is the width of a raised band round it."""
        if not self.near:
            w.relief(GLASS, s.box(c - half, z0, c + half, z1), d + .04, d + .04, "none")
            return
        w.relief(SASH, s.box(c - half, z0, c + half, z1), d + .015, d + .015, "none")
        x, z = np.linspace(c - half + .05, c + half - .05, cols + 1), np.linspace(z0 + .05, z1 - .05, rows + 1)
        for a, b in zip(x, x[1:]):
            for e, f in zip(z, z[1:]):
                w.relief(GLASS, s.box(a + .03, e + .03, b - .03, f - .03), d + .03, d + .03, "none")
        if sill:
            w.box(STONE, c - half - .16, c + half + .16, z0 - .16, z0, d, d + .2)
        if frame:
            hole, out = s.box(c - half - .02, z0, c + half + .02, z1 + .02), s.box(c - half - frame, z0, c + half + frame, z1 + frame)
            w.relief(STONE, out.difference(hole), d, d + .1)
            w.relief(STONE, s.box(c - half - frame - .16, z0, c + half + frame + .16, z1 + frame + .16).difference(out), d, d + .05)

    def insect(self, w, x, z, d, kind):
        """A gilded insect in a square frame, only as a body, a head, legs and sometimes wings."""
        frame = s.box(x - .24, z - .24, x + .24, z + .24)
        w.relief(STEEL, frame.difference(frame.buffer(-.06, join_style="mitre")), d, d + .03)
        t = np.linspace(0, 2 * np.pi, 9)[:-1]
        w.relief(GOLD, s.Polygon(np.stack([x + .1 * np.cos(t), z - .06 + .17 * np.sin(t)], -1)), d + .03, d + .11)
        w.relief(GOLD, s.Point(x, z + .15).buffer(.055, 1), d + .03, d + .1)
        for q in (-1, 1):
            legs = ((.04, .08, .24, .2), (.06, -.02, .25, -.04), (.05, -.12, .22, -.24))
            for a, b, e, f in legs[::2] if kind else legs:
                w.relief(GOLD, s.LineString([(x + q * a, z + b), (x + q * e, z + f)]).buffer(.022, cap_style="flat"), d + .06, d + .06, "none")
            if kind:
                w.relief(GOLD, s.Polygon([(x + q * .05, z + .08), (x + q * .27, z + .06), (x + q * .25, z - .07), (x + q * .07, z - .02)]), d + .07, d + .07, "none")

    def balcony(self, w, c, half, z, d, kind, deep=.62):
        """A slab on two brackets with a steel railing, and a gilded insect near each end."""
        w.box(STONE, c - half - .08, c + half + .08, z - .3, z, d, d + deep + .06)
        if not self.near:
            return
        for q in (-1, 1):
            w.box(STONE, c + q * (half - .2) - .15, c + q * (half - .2) + .15, z - .55, z - .3, d, d + deep - .1, (1,))
        e = d + deep
        for y in (z + .1, z + .62, z + .8):
            w.box(STEEL, c - half, c + half, y, y + .07, e - .06, e)
        for x in (c - half + .05, c - half + .66, c + half - .66, c + half - .05):
            w.box(STEEL, x - .05, x + .05, z, z + .87, e - .07, e + .01, (0,))
        for q in (-1, 1):
            x = c + q * (half - .05)
            for y in (z + .1, z + .8):
                w.box(STEEL, x - .04, x + .04, y, y + .07, d, e - .06, ())
            self.insect(w, c + q * (half - .355), z + .39, e, kind)


def wreath(m, w, x, z, d, r=.5):
    if m.near:
        ring = s.Point(x, z).buffer(r, quad_segs=3).difference(s.Point(x, z).buffer(r * .5, quad_segs=2))
        w.relief(STONE, ring, d, d + .16)


def panel(m, w, x, half, z0, z1, d):
    """The frame of a name, without its letters."""
    if m.near:
        out = s.box(x - half, z0, x + half, z1)
        w.relief(STONE, out.difference(out.buffer(-.07, join_style="mitre")), d, d + .05)


def keppel(m):
    """The front on Keppel Street: a long middle with a cornice between two outer bays that stand a little back."""
    f = m.front((0, 0), (LONG, 0), (20, 9))
    b = m.front((0, STEP), (LONG, STEP), (20, 9))
    for q, c, a, e in ((1, OUTER, 0, END), (-1, LONG - OUTER, LONG - END, LONG)):
        b.relief(STONE, s.box(a, FOOT, e, TOP), 0, 0, "none")
        for n, (z0, z1) in enumerate((*STOREYS, ATTIC)):
            m.window(b, c, .64, z0, z1, 0, 3, 4 if n == 1 else 3, True, .24 if n < 2 else 0)
        if m.near:                           # a sill like a small balcony, with a low rail
            b.box(STONE, c - 1.1, c + 1.1, 31.65, 31.95, 0, .45)
            b.box(STEEL, c - .62, c + .62, 32.35, 32.42, .05, .12)
            b.box(STEEL, c - .62, c + .62, 32.15, 32.22, .05, .12)
            panel(m, b, c - q * 2.2, 1.0, 40.35, 41.1, 0)
            wreath(m, b, c, 40.65, 0, .42)
            for z in (FRIEZE, 41.35):
                b.box(STONE, a, e, z, z + .1, 0, .07, (4,))
    lo, hi = END, LONG - END
    hole = s.box(MID - 1.9, FOOT - 1, MID + 1.9, 29.85)
    f.relief(STONE, s.box(lo, FOOT, hi, TOP + .3).difference(hole), 0, 0, "none")
    for u, q in ((lo, -1), (hi, 1)):         # the sides of the middle
        m.face(STONE, [(u, 0, FOOT), (u, STEP, FOOT), (u, STEP, TOP + .3), (u, 0, TOP + .3)], (q, 0, 0))
    for k, c in enumerate(BAYS):
        for n, (z0, z1) in enumerate(STOREYS):
            m.window(f, c, .64, z0, z1, 0, 3, 4 if n == 1 else 3, n != 1, .24 if n < 2 else 0)
        m.balcony(f, c, 1.15, 31.8, 0, k % 2)
        panel(m, f, c, .95, 40.35, 41.05, 0)
    for q in (-1, 1):
        for x in (6.63, 10.78, 14.93):
            wreath(m, f, MID + q * x, 40.65, 0)
        for x in (18.95, 19.45):
            wreath(m, f, MID + q * x, 40.65, .02 * (x > 19))
    path = [(lo, STEP), (lo, 0), (hi, 0), (hi, STEP)]
    if m.near:
        m.sweep(STONE, path, [(0, FRIEZE - .06), (.07, FRIEZE), (.07, FRIEZE + .1), (0, FRIEZE + .14)])
        m.sweep(STONE, path, [(0, 41.12), (.14, 41.2), (.14, 41.34), (.55, 41.42), (.55, 41.62), (.66, CORNICE), (0, CORNICE + .1)])
        f.row(STONE, lo, hi, .62, .3, 41.2, 41.42, .12, .5)
    else:
        m.sweep(STONE, path, [(0, 41.12), (.6, 41.45), (.6, CORNICE), (0, CORNICE + .1)])
    # The window over the door, and the door.
    m.window(f, MID, .95, *STOREYS[1], 0, 4, 4, False, .24)
    m.window(f, MID, .75, *STOREYS[2], 0, 3, 3)
    m.balcony(f, MID, 2.1, 31.8, 0, 1, .7)
    f.box(STONE, MID - 1.35, MID + 1.35, 29.85, 31.45, 0, .42)
    d = m.front((MID - 1.9, 1.0), (MID + 1.9, 1.0), (MID, 9))
    d.relief(DARK, s.box(0, FOOT, 3.8, 29.85), 0, 0, "none")
    for u, q in ((MID - 1.9, 1), (MID + 1.9, -1)):
        m.face(STONE, [(u, 0, FOOT), (u, 1.0, FOOT), (u, 1.0, 29.85), (u, 0, 29.85)], (q, 0, 0))
    m.flat(STONE, s.box(MID - 1.9, 0, MID + 1.9, 1.0), 29.85, False)
    if m.near:
        # The panel: a horse with a chariot and two gods, and the scaly bodies of two beasts, as simple shapes.
        edge = s.Polygon([(MID - 1.12, 30.02), (MID + 1.12, 30.02), (MID + 1.25, 30.15), (MID + 1.25, 31.2), (MID + 1.12, 31.35), (MID - 1.12, 31.35), (MID - 1.25, 31.2), (MID - 1.25, 30.15)])
        f.relief(STONE, edge.difference(edge.buffer(-.13, join_style="mitre")), .42, .5)
        at = lambda pts: s.Polygon([(MID + x, 30.7 + z) for x, z in pts])
        horse = at([(-.9, .22), (-.72, .42), (-.55, .3), (-.42, .1), (0, .1), (.12, .0), (.12, -.45), (.03, -.45), (0, -.15), (-.2, -.18), (-.28, -.45), (-.37, -.45), (-.38, -.15), (-.55, -.12), (-.68, -.45), (-.78, -.45), (-.7, 0), (-.72, .1), (-.86, .08)])
        f.relief(STONE, horse, .42, .47)
        f.relief(STONE, s.Point(MID + .55, 30.33).buffer(.15, 3), .42, .47)
        f.relief(STONE, at([(.3, -.28), (.95, -.28), (.95, -.18), (.42, -.12), (.34, .15), (.26, .15)]), .42, .46)
        for x in (.52, .74):
            f.relief(STONE, at([(x - .07, -.2), (x + .09, -.2), (x + .06, .28), (x - .05, .28)]), .42, .47)
            f.relief(STONE, s.Point(MID + x, 31.06).buffer(.06, 2), .42, .47)
        for q in (-1, 1):
            c = (MID + q * 1.85, 30.62)
            f.relief(STONE, s.Point(c).buffer(.68, quad_segs=4).difference(s.Point(MID + q * 1.68, 30.5).buffer(.2, quad_segs=2)), 0, .3)
            f.relief(STONE, s.Point(MID + q * 1.62, 30.5).buffer(.42, quad_segs=3).difference(s.Point(MID + q * 1.5, 30.45).buffer(.13, quad_segs=2)), .3, .4)
            f.relief(STONE, s.Polygon([(MID + q * 1.36, 31.0), (MID + q * 2.0, 31.15), (MID + q * 2.45, 31.3), (MID + q * 2.3, 31.45), (MID + q * 1.36, 31.45)]), 0, .36)
        for x in (.65, 1.35, 2.45, 3.15):    # two pairs of doors
            d.relief(GLASS, s.box(x - .27, 26.7, x + .27, 28.75), .03, .03, "none")
        for x in (.3, 1.0, 1.7, 2.1, 2.8, 3.5):
            d.box(STEEL, x - .05, x + .05, FOOT, 28.95, 0, .08, (0, 1))
        d.box(STEEL, .3, 3.5, 28.85, 28.95, 0, .1)


def short(m, u, q):
    """One of the short sides of the front block, with three bays."""
    w = m.front((u, DEEP), (u, STEP), (20, 8)) if q < 0 else m.front((u, STEP), (u, DEEP), (20, 8))
    at = (lambda v: DEEP - v) if q < 0 else (lambda v: v - STEP)
    long = w.length
    w.relief(STONE, s.box(0, FOOT, long, TOP), 0, 0, "none")
    for k, v in enumerate(SIDE):
        for n, (z0, z1) in enumerate(STOREYS):
            m.window(w, at(v), .6, z0, z1, 0, 3, 4 if n == 1 else 3, n != 1, .24 if n < 2 else 0)
        m.balcony(w, at(v), 1.05, 31.8, 0, (k + 1) % 2)
        panel(m, w, at(v), .95, 40.35, 41.05, 0)
    a, b = sorted((at(1.6), at(DEEP - .3)))
    if m.near:
        w.sweep(STONE, [(0, 41.12), (.14, 41.2), (.14, 41.34), (.5, 41.42), (.55, 41.62), (.6, CORNICE), (0, CORNICE + .1)], a, b)
        w.box(STONE, 0, long, FRIEZE, FRIEZE + .1, 0, .07, (4,))
        for v in (2.69, 6.31, 9.93, 13.55):  # heads between the names
            x = at(v)
            w.box(STONE, x - .42, x + .42, 40.0, 41.2, 0, .12)
            w.lathe(STONE, x, .14, [(.12, 40.05), (.3, 40.25), (.3, 40.6), (.22, 40.85), (0, 40.98)], 8)
    else:
        w.sweep(STONE, [(0, 41.12), (.55, 41.45), (.55, CORNICE), (0, CORNICE + .1)], a, b)


def flank(m, u, q, doors, middle):
    """A long wing. doors lists the places of its portals, the first with three wide bays over it when middle is set."""
    a, b = DEEP, NORTH
    w = m.front((u, b), (u, a), (26, 40)) if q < 0 else m.front((u, a), (u, b), (26, 40))
    at = (lambda v: b - v) if q < 0 else (lambda v: v - a)
    long, top = w.length, 45.0
    w.relief(STONE, s.box(0, FOOT, long, top), 0, 0, "none")
    rows = ((29.35, 31.5), (32.9, 35.4), (36.78, 39.25), (41.0, 43.0))
    first = 48.6
    grid = [first + e * (10.12 + 3.04 * k) for e in (-1, 1) for k in range(8)]
    if not middle:
        grid += [first + 3.04 * k for k in range(-2, 3)]
    skip = lambda v, n: n == 0 and any(abs(v - d) < 3.0 for d in doors)
    if m.near:
        for v in grid:
            for n, (z0, z1) in enumerate(rows):
                if not skip(v, n):
                    m.window(w, at(v), .74, z0, z1, 0, 3, 3)
    else:
        for z0, z1 in rows:
            for lo, hi in (((a + 1.2, 39.4), (57.8, b - 1.9)) if middle else ((a + 1.2, b - 1.9),)):
                e, f = sorted((at(lo), at(hi)))
                w.relief(GLASS, s.box(e, z0 + .4, f, z1 - .3), .04, .04, "none")
    if middle:                               # the middle over the door, with wide bays and narrow windows beside them
        for e in (-1, 1):
            for n, (z0, z1) in enumerate(rows):
                half = .35 if n else .7
                m.window(w, at(first + e * 6.7), half, z0 + .3 * (n > 0), z1 - .2 * (n > 0), 0, 2 if n else 3, 3, n == 0)
            m.window(w, at(first + e * 3.2), .5, *rows[0], 0, 2, 3)
        for k in (-1, 0, 1):
            x = at(first + k * 3.04)
            for z0, z1 in ((32.9, 35.3), (36.7, 39.1)):
                m.window(w, x, .82, z0, z1, 0, 4, 3)
            m.window(w, x, .7, *rows[3])
            if m.near:
                w.box(STONE, x - .95, x + .95, 35.75, 36.45, 0, .1)
                w.box(STONE, x - 1.05, x + 1.05, 35.62, 35.76, 0, .18)
                w.box(STONE, x - 1.05, x + 1.05, 32.62, 32.76, 0, .24)
    if m.near:
        w.sweep(STONE, [(0, 40.2), (.1, 40.28), (.1, 40.4), (.4, 40.5), (.45, 40.8), (0, 40.9)], 0, long)
        w.box(STONE, 0, long, 39.55, 39.68, 0, .06, (4,))
        w.box(STONE, 0, long, FOOT, 28.35, 0, .3, (0,))
        w.box(STONE, 0, long, 28.35, 28.7, 0, .18, (0,))
        w.box(STONE, 0, long, 44.3, 44.42, 0, .1)
        w.box(STONE, 0, long, 44.75, top + .02, -.3, .14, ())
        if middle:
            lo, hi = sorted((at(first - 7.6), at(first + 7.6)))
            w.sweep(STONE, [(0, 40.3), (.45, 40.45), (.6, 40.9), (.6, 41.0), (0, 41.05)], lo + 1.2, hi - 1.2)
            for x in (lo + .6, lo + 2.2, hi - 2.2, hi - .6):
                w.box(STONE, x - .55, x + .55, 40.0, 40.85, 0, .5)
    else:
        w.sweep(STONE, [(0, 40.2), (.42, 40.5), (.42, 40.8), (0, 40.9)], 0, long)
    for k, v in enumerate(doors):            # the portals
        x, half, head = at(v), 1.95, 32.05
        hole = s.box(x - .85, FOOT - 1, x + .85, 31.0)
        w.relief(STONE, s.box(x - half, FOOT, x + half, head).difference(hole), 0, .7)
        w.relief(DARK, s.box(x - .85, FOOT, x + .85, 31.0), .05, .05, "none")
        if m.near:
            w.box(STONE, x - half - .15, x + half + .15, head - .28, head, .0, .9)
            panel(m, w, x, 1.1, 31.15, 31.7, .7)
            w.relief(GLASS, s.box(x - .7, 29.95, x + .7, 30.9), .08, .08, "none")
            for e in (-.38, .38):
                w.relief(GLASS, s.box(x + e - .26, 27.6, x + e + .26, 29.7), .08, .08, "none")
            for z in (29.75, 30.95):
                w.box(STEEL, x - .85, x + .85, z - .05, z + .08, .05, .16)


def roofs(m):
    block = [(0, STEP), (END, STEP), (END, 0), (LONG - END, 0), (LONG - END, STEP), (LONG, STEP), (LONG, DEEP), (0, DEEP)]
    m.flat(ROOF, s.Polygon(block), 45.6 if m.near else TOP)
    m.sweep(STONE, [(LONG, DEEP), (EAST, DEEP)], [(0, FOOT), (0, TOP)])
    m.sweep(STONE, [(WEST, DEEP), (0, DEEP)], [(0, FOOT), (0, TOP)])
    if m.near:                               # the parapet with its row of small blocks
        m.sweep(STONE, block, [(0, 45.35), (.08, 45.4), (.08, 45.55), (0, 45.55)], True)
        m.sweep(STONE, block, [(0, 45.75), (.12, 45.8), (.12, TOP + .1), (-.45, TOP + .1), (-.45, 45.6)], True)
        for a, b in ((.3, END - .2), (LONG - END + .2, LONG - .3)):
            m.front((0, STEP), (LONG, STEP), (20, 9)).row(STONE, a, b, .3, .15, 45.55, 45.76, 0, .09)
        m.front((0, 0), (LONG, 0), (20, 9)).row(STONE, END + .2, LONG - END - .2, .3, .15, 45.8, 46.05, 0, .09)
        m.box(STONE, END, 0, LONG - END, .5, 45.6, TOP + .3, (0,))
    # What stands back behind the parapets, from the survey.
    m.block(STONE, s.box(4.8, 3.2, 47.8, DEEP + .5), 45.5, 48.4, ROOF)
    wings = s.Polygon([(WEST, DEEP), (EAST, DEEP), (EAST, NORTH - .1), (38.2, NORTH - .1), (38.2, 56.2), (14.25, 56.2), (14.25, NORTH), (WEST, NORTH)])
    m.flat(ROOF, wings, 44.85)
    m.block(STONE, s.Polygon([(4.4, DEEP + .5), (49.9, DEEP + .5), (49.9, NORTH - .6), (38.3, NORTH - .6), (38.3, 56.1), (14.15, 56.1), (14.15, NORTH - .6), (4.4, NORTH - .6)]), 44.8, 48.2, ROOF)
    m.block(ROOF, s.box(5.5, 39.5, 48.2, 56), 48.1, 52.4)
    m.block(ROOF, s.box(28, 40.5, 45, 53.5), 52.3, 55.2)
    m.block(ROOF, s.box(16, 40.5, 28, 48.5), 52.3, 55.6)
    m.block(ROOF, s.box(6.5, 57, 11.2, 71), 48.1, 50.2)
    m.block(ROOF, s.box(39.5, 57, 47.5, 81), 48.1, 50.1)
    if m.near:
        m.box(STONE, 8.6, 80.6, 12.0, 82.3, 48, 53.0, (0,))
    # The long roof with lights over the laboratories behind Keppel Street.
    ridge = [(9.5, 48.1), (9.5, 49.6), (15, 51.2), (24, 52.0), (33, 51.9), (40, 50.6), (43.5, 49.5), (43.5, 48.1)]
    a, b = 21.5, 38.4
    for (u0, z0), (u1, z1) in zip(ridge, ridge[1:]):
        m.face(ROOF, [(u0, a, z0), (u1, a, z1), (u1, b, z1), (u0, b, z0)], (-(z1 - z0), 0, u1 - u0))
    shape = s.Polygon(ridge)
    w = m.front((0, a), (60, a), (30, 30))
    w.relief(ROOF, shape, 0, 0, "none")
    w = m.front((60, b), (0, b), (30, 30))
    w.relief(ROOF, s.transform(shape, lambda p: np.stack([60 - p[:, 0], p[:, 1]], -1)), 0, 0, "none")


def court(m):
    """The walls of the court to the north, and the newer building that fills most of it under a curved roof."""
    for a, b, inside in (((14.25, NORTH), (14.25, 72.9), (8, 78)), ((38.2, 72.9), (38.2, NORTH - .1), (45, 78)), ((WEST, NORTH), (14.25, NORTH), (8, 70)), ((38.2, NORTH - .1), (EAST, NORTH - .1), (45, 70))):
        if a[1] == b[1]:
            a, b = b, a
        w = m.front(a, b, inside)
        w.relief(STONE, s.box(0, FOOT, w.length, 48.2), 0, 0, "none")
        n = max(2, round(w.length / 3.1))
        for z0, z1 in ((27.6, 29.7), (30.9, 33.0), (34.2, 36.3), (37.5, 39.6), (41.0, 43.0), (45.3, 47.2)):
            if m.near:
                for k in range(n):
                    m.window(w, (k + .5) * w.length / n, .7, z0, z1, 0, 3, 3)
            else:
                w.relief(GLASS, s.box(.8, z0 + .4, w.length - .8, z1 - .3), .04, .04, "none")
    a, b = 56.2, 72.9
    w = m.front((38.2, b), (14.25, b), (26, 60))
    w.relief(STONE, s.box(0, FOOT, w.length, 48.2), 0, 0, "none")
    profile = [(14.25, 48.2), (17, 49.2), (21, 50.3), (26, 50.8), (31, 50.4), (35, 49.3), (38.2, 48.2)]
    for (u0, z0), (u1, z1) in zip(profile, profile[1:]):
        m.face(ROOF, [(u0, a, z0), (u1, a, z1), (u1, b, z1), (u0, b, z0)], (-(z1 - z0), 0, u1 - u0))
    w.relief(GLASS, s.Polygon([(38.2 - u, z) for u, z in profile]), 0, 0, "none")
    m.block(STEEL, s.box(20.6, 57, 24.4, 67.5), 49.5, 58.0, ROOF)
    m.block(STEEL, s.box(24.4, 57, 28.2, 66), 49.5, 55.1, ROOF)
    m.block(STEEL, s.box(29.5, 57, 33, 68.5), 49.5, 52.2, ROOF)
    m.block(STONE, s.box(17.95, b - .1, 33.95, 76.0), FOOT, 44.7, ROOF)
    m.block(STONE, s.box(17.95, 75.9, 33.95, 78.2), FOOT, 31.0, ROOF)
    w = m.front((33.95, 76.0), (17.95, 76.0), (26, 60))
    for z0, z1 in ((32.0, 34.2), (35.2, 37.4), (38.4, 40.6), (41.4, 43.4)):
        if m.near:
            for k in range(5):
                m.window(w, 1.6 + k * 3.2, 1.1, z0, z1, 0, 4, 2)
        else:
            w.relief(GLASS, s.box(.8, z0, w.length - .8, z1), .04, .04, "none")


def low_walls(m):
    """The low walls and railings on the pavement, on the lines of OSM. The one on Malet Street is on no photo, so it is left out."""
    def wall(path, top, wide=.42):
        line = s.LineString(path)
        shape = lambda w: s.geometry.polygon.orient(line.buffer(w / 2, cap_style="flat", join_style="mitre"))
        m.block(STONE, shape(wide), FOOT, top)
        if m.near:                           # a coping, and a foot that stands out a little
            m.flat(STONE, shape(wide + .16), top - .26, False)
            m.block(STONE, shape(wide + .16), top - .26, top + .02)
            m.block(STONE, shape(wide + .1), FOOT, top - .72)

    def railing(a, b, top):
        w = m.front(a, b, (20, 40))
        if not m.near:
            w.box(STEEL, 0, w.length, FOOT, top, -.1, .1, (0,))
            return
        w.box(STONE, 0, w.length, FOOT, 27.32, -.2, .2, (0,))
        for z in (27.4, top - .3, top - .1):
            w.box(STEEL, 0, w.length, z, z + .1, -.05, .05)
        n = round(w.length / .9)
        for k in range(n + 1):
            x = .06 + k * (w.length - .12) / n
            w.box(STEEL, x - .06, x + .06, 27.3, top, -.06, .06, (0,))
            if k < n and k % 4 == 2:         # some fields have closer bars
                for q in (.3, .6):
                    w.box(STEEL, x + q - .05, x + q + .05, 27.45, top - .25, -.05, .05, (0, 1))

    # Keppel Street, from the corner: a wall, a higher block that reaches back to the building, a bench, and the opening of the ramp.
    wall([(-1.7, 2.6), (-1.7, -.35), (.55, -3.4), (2.5, -3.4)], 27.95)
    m.box(STONE, 2.4, -3.75, 4.55, STEP, FOOT, 28.35, (0,))
    if m.near:
        m.box(STONE, 2.32, -3.83, 4.63, STEP, 28.1, 28.37, ())
    m.box(STONE, 4.55, -3.7, 6.0, -2.9, FOOT, 27.55, (0,))
    wall([(7.35, -3.4), (10.5, -3.4)], 27.75)
    wall([(10.5, -3.4), (20.9, -3.4)], 28.05)
    if m.near:                               # the rail of the ramp
        z = lambda u: 27.7 + (u - 6.9) * .075
        m.beam(DARK, (6.9, z(6.9), 2.85), (20.5, z(20.5), 2.85), .1, .1, (0, 0, 1))
        for u in np.linspace(6.95, 20.45, 8):
            m.box(DARK, u - .05, -2.9, u + .05, -2.8, FOOT, z(u), (0, 1))
    wall([(31.2, -3.4), (51.0, -3.4), (53.1, -.5), (53.1, 1.1), (52.3, 1.1)], 27.85)
    # Gower Street: railings, with walls beside the two doors.
    railing((-1.7, 42.7), (-1.7, 2.6), 28.15)
    wall([(1.3, 46.7), (-1.5, 45.0), (-1.5, 42.6)], 28.2)
    wall([(-1.4, 54.1), (-1.4, 51.8), (1.3, 50.35)], 28.2)
    railing((-1.4, 72.1), (-1.4, 54.1), 28.2)
    wall([(1.3, 75.7), (-1.4, 74.3), (-1.4, 72.0)], 28.2)


HERE, POINT = Path(__file__).parent, (529810, 181895)
for near, end in ((True, ""), (False, "-far")):
    m = School(near)
    keppel(m)
    short(m, 0, -1)
    short(m, LONG, 1)
    flank(m, WEST, -1, (48.6, 77.9), True)
    flank(m, EAST, 1, (21.9, 76.7), False)
    roofs(m)
    court(m)
    low_walls(m)
    m.finish(HERE / f"london-school-of-hygiene{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
