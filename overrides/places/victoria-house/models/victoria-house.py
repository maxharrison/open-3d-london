"""Victoria House on Bloomsbury Square, by Charles William Long, 1926 to 1932: a whole block of pale stone with giant Ionic columns, a pediment
over the middle of its long front, two storeys in a slate roof and a stepped tower on top.

u goes along Bloomsbury Square from north to south, v goes into the building towards the east and z is above sea level, all in metres. The
survey shows the walls about 3 m to the east of the outline of OSM, which was drawn from a picture taken at a slant. The model stands
between the two, about 1.5 m from the survey. Three photos, measured together, give the front on the square and most of the south side. The
north side follows the south side, and the front on Southampton Row, which no photo shows, follows the one on the square without its pediment."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 24.89, 22.6
STONE, JOINT, GLASS, BRONZE, SLATE, LEAD, ROOF = "stone", "joint", "glass", "bronze", "slate", "lead", "roof"
LOOKS = {STONE: (0xD6D1C5, 0, .9), JOINT: (0x9D988C, 0, .95), GLASS: (0x47545C, .1, .2), BRONZE: (0x37302C, .2, .6), SLATE: (0x85827A, 0, .85),
         LEAD: (0x454A4E, .1, .7), ROOF: (0x8B8C8A, 0, .9)}
MID, HALF, WEST, EAST = 56.5, 54.76, 2.4, 43.78
GROUND, STRING, PEDESTAL, SHAFT, HEAD, CORNICE = 31.5, 32.9, 34.1, 45.0, 45.7, 49.46
PORTICO, PAVILION, BACK = 10.33, 42.6, 1.55  # half the middle part, the start of the end parts, and how far the walls between stand back
FIRST, PITCH, INNER = 14.74, 5.8, 5.82       # the first bay beside the middle, and the distance between bays
BAY = 2.0                                    # half a window
TIERS = (33.0, 36.4), (38.0, 40.7), (42.4, 44.75)


class House(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (530341.05, 181742.18), (530406.82, 181652.83), LEVEL)
        self.near = near

    def lights(self, w, c, d, z0, z1, rows, half=BAY):
        """A window of three lights in a dark frame."""
        for a, b in ((-half + .12, -.86), (-.7, .7), (.86, half - .12)):
            w.relief(GLASS, s.box(c + a, z0, c + b, z1), d, d, "none")
            n = 4 if a == -.7 else 2
            for k in range(1, n):
                x = c + a + (b - a) * k / n
                w.relief(BRONZE, s.box(x - .03, z0, x + .03, z1), d + .02, d + .02, "none")
            for k in range(1, rows):
                z = z0 + (z1 - z0) * k / rows
                w.relief(BRONZE, s.box(c + a, z - .03, c + b, z + .03), d + .025, d + .025, "none")

    def tall(self, w, c, d):
        """The three upper storeys of one bay: glass between dark panels."""
        if not self.near:
            for z0, z1 in TIERS:
                w.relief(GLASS, s.box(c - BAY + .1, z0, c + BAY - .1, z1), d + .05, d + .05, "none")
            return
        for (z0, z1), rows in zip(TIERS, (5, 4, 4)):
            self.lights(w, c, d + .03, z0, z1, rows)
        for x in (-.78, .78):
            w.box(BRONZE, c + x - .08, c + x + .08, STRING, HEAD, d, d + .14, (0, 1, 4))
        for z0, z1 in ((36.5, 37.9), (40.85, 42.3)):
            w.box(BRONZE, c - BAY, c + BAY, z0, z0 + .25, d, d + .22, (4,))
            w.box(BRONZE, c - BAY, c + BAY, z1 - .25, z1, d, d + .18, (4,))
        w.gable(BRONZE, c - .9, c + .9, 41.3, .55, d, d + .16)

    def column(self, w, c, d):
        """A fluted column with an Ionic capital, on a square block."""
        if not self.near:
            w.box(STONE, c - .65, c + .65, STRING - .05, HEAD, d - .5, d + .65, (0, 1, 4))
            return
        w.box(STONE, c - .95, c + .95, STRING - .05, PEDESTAL, d - .7, d + .85, (0, 4))
        w.lathe(STONE, c, d, [(.86, PEDESTAL), (.86, PEDESTAL + .15), (.76, PEDESTAL + .25), (.8, PEDESTAL + .38), (.7, PEDESTAL + .5)], 12)
        w.lathe(STONE, c, d, [(.7, PEDESTAL + .5), (.7, 39), (.62, SHAFT)], 12, True)
        w.box(STONE, c - .8, c + .8, HEAD - .2, HEAD, d - .7, d + .72, (1, 4))
        w.box(STONE, c - .62, c + .62, SHAFT, HEAD - .2, d - .5, d + .6, (1, 4))
        for q in (-.7, .7):
            w.relief(STONE, s.Point(c + q, SHAFT + .22).buffer(.34, 3), d + .1, d + .68)
            w.relief(JOINT, s.Point(c + q, SHAFT + .22).buffer(.17, 2), d + .69, d + .69, "none")


def frieze(m, w, centres):
    """The entablature over the bays: three small windows each, a row of dentils and the cornice."""
    small = [s.box(c + e - .48, 46.85, c + e + .48, 48.2) for c in centres for e in (-1.52, 0, 1.52)]
    shape = s.box(0, HEAD, w.length, 48.6)
    if not m.near:
        w.relief(STONE, shape, 0, 0, "none")
        for c in centres:
            w.relief(GLASS, s.box(c - 2, 46.95, c + 2, 48.1), .05, .05, "none")
        return
    w.relief(STONE, shape.difference(s.union_all(small)), 0, 0, "none")
    for hole in small:
        w.reveal(STONE, hole, -.3)
        w.relief(GLASS, hole, -.3, -.3, "none")
        x0, z0, x1, z1 = hole.bounds
        w.relief(BRONZE, s.box((x0 + x1) / 2 - .03, z0, (x0 + x1) / 2 + .03, z1), -.28, -.28, "none")
        w.relief(BRONZE, s.box(x0, (z0 + z1) / 2 - .03, x1, (z0 + z1) / 2 + .03), -.28, -.28, "none")
    w.row(STONE, 0, w.length, .55, .28, 48.62, 48.9, 0, .22)


def ground(m, w, centres, doors=()):
    """The rusticated ground storey with its wide openings."""
    centres = sorted(centres)
    holes = [s.box(c - BAY - .05, 24.85 if k in doors else 26.0, c + BAY + .05, GROUND) for k, c in enumerate(centres)]
    wall = s.box(0, FOOT, w.length, STRING - .6)
    w.relief(STONE, wall.difference(s.union_all(holes)), 0, 0, "none")
    for k, (hole, c) in enumerate(zip(holes, centres)):
        deep = -.7
        if not m.near:
            w.relief(BRONZE if k in doors else GLASS, hole, 0, 0, "none")
            continue
        w.reveal(STONE, hole, deep)
        w.relief(BRONZE, hole, deep, deep, "none")
        if k in doors:
            m.lights(w, c, deep + .03, 29.6, 31.3, 3)
            w.box(BRONZE, c - BAY, c + BAY, 29.1, 29.45, deep, deep + .25, (4,))
            for x in (-.75, .75):
                w.box(BRONZE, c + x - .5, c + x + .5, 25.2, 28.8, deep, deep + .1, (4,))
        else:
            m.lights(w, c, deep + .03, 29.3, 31.3, 4)
            m.lights(w, c, deep + .03, 26.9, 29.0, 3)
    if m.near:
        spans = [0, *[x for c in centres for x in (c - BAY - .05, c + BAY + .05)], w.length]
        for a, b in zip(spans[::2], spans[1::2]):
            for z in np.arange(26.5, 31.6, .56):
                w.relief(JOINT, s.box(a, z - .035, b, z + .035), .012, .012, "none")
        w.box(JOINT, 0, w.length, FOOT, 25.98, 0, .06, (0, 4)) if not doors else None


def zone(m, w, centres, columns, a, b, doors=()):
    """A part with columns in front of its windows, between a and b."""
    ground(m, w, centres, doors)
    frieze(m, w, centres)
    gap, deep = s.box(a, STRING - .6, b, HEAD), 1.25
    w.relief(STONE, s.box(0, STRING - .6, w.length, HEAD).difference(gap), 0, 0, "none")
    w.reveal(STONE, gap, -deep)
    w.relief(BRONZE, gap, -deep, -deep, "none")
    for c in centres:
        m.tall(w, c, -deep)
    for c in columns:
        if m.near:
            w.box(STONE, max(a, c - PITCH / 2 + BAY), min(b, c + PITCH / 2 - BAY), STRING - .3, HEAD, -deep, -.85, (0, 1, 4))
        m.column(w, c, -.72)


def pavilion(m, w, c, blocks):
    """An end part: one bay between flat pilasters."""
    ground(m, w, [c])
    frieze(m, w, [c])
    hole = s.box(c - BAY, STRING, c + BAY, HEAD)
    w.relief(STONE, s.box(0, STRING - .6, w.length, HEAD).difference(hole), 0, 0, "none")
    w.reveal(STONE, hole, -.9)
    w.relief(BRONZE, hole, -.9, -.9, "none")
    m.tall(w, c, -.9)
    for a, b in blocks:
        if m.near:
            w.box(STONE, a - .15, b + .15, STRING - .05, PEDESTAL, 0, .3, (0, 4))
        w.box(STONE, a, b, PEDESTAL, HEAD, 0, .16, (0, 1, 4))
        if m.near:
            w.box(STONE, a - .06, b + .06, PEDESTAL, PEDESTAL + .3, 0, .24, (0, 4))
            w.box(STONE, a - .05, b + .05, 44.95, 45.05, 0, .22, (4,))
            for x in np.arange(a + .25, b - .1, .42):
                w.relief(JOINT, s.box(x - .1, 45.15, x + .1, 45.55), .17, .17, "none")


def outline(shift=0):
    """The plan at the height of the cornice, anticlockwise. shift moves it in."""
    p, q, b, d = PORTICO, PAVILION, BACK, shift
    half = [(-HALF + d, WEST + d), (-q - d, WEST + d), (-q - d, WEST + b + d), (-p + d, WEST + b + d), (-p + d, WEST + d)]
    front = [(MID + u, v) for u, v in [*half, *[(-u, v) for u, v in half[::-1]]]]
    return front + [(2 * MID - u, WEST + EAST - v) for u, v in front]


def fronts(m):
    """The four sides up to the cornice."""
    west, south, side = HALF, (EAST - WEST) / 2, 7.69
    bays = [FIRST + k * PITCH for k in range(5)]
    between = [FIRST - PITCH / 2 + k * PITCH for k in range(6)]
    for a, b, inside, portico in (((MID - HALF, WEST), (MID + HALF, WEST), (MID, 20), True), ((MID + HALF, EAST), (MID - HALF, EAST), (MID, 20), False)):
        way = np.sign(b[0] - a[0])
        part = lambda x0, x1, back: m.front((MID + way * x0, a[1] + back * (1 if portico else -1)), (MID + way * x1, a[1] + back * (1 if portico else -1)), inside)
        w = part(-PORTICO, PORTICO, 0)
        zone(m, w, [PORTICO + k * INNER for k in (-1, 0, 1)], [PORTICO + k * INNER / 2 for k in (-1, 1)], PORTICO - INNER - BAY, PORTICO + INNER + BAY, (0, 1, 2))
        for q in (-1, 1):
            c = PORTICO + q * 9.1
            w.box(STONE, c - 1.2, c + 1.2, STRING - .05, PEDESTAL, 0, .25, (0, 4))
            w.box(STONE, c - 1.05, c + 1.05, PEDESTAL, HEAD, 0, .14, (0, 1, 4))
            if m.near:
                for x in np.arange(c - .85, c + .9, .42):
                    w.relief(JOINT, s.box(x - .1, 45.15, x + .1, 45.55), .15, .15, "none")
        x0 = -PAVILION
        zone(m, part(-PAVILION, -PORTICO, BACK), [-c - x0 for c in bays], [-c - x0 for c in between], .55, PAVILION - PORTICO - .25)
        zone(m, part(PORTICO, PAVILION, BACK), [c - PORTICO for c in bays], [c - PORTICO for c in between], .25, PAVILION - PORTICO - .55)
        long = HALF - PAVILION
        pavilion(m, part(-HALF, -PAVILION, 0), HALF - 48.9, ((.35, 3.3), (8.3, long - .3)))
        pavilion(m, part(PAVILION, HALF, 0), 48.9 - PAVILION, ((.3, long - 8.3), (long - 3.3, long - .35)))
        for q in (-1, 1):                    # the returns where the walls between stand back
            for x, look in ((PORTICO, 1), (PAVILION, -1)):
                v0, v1 = a[1], a[1] + BACK * (1 if portico else -1)
                m.face(STONE, [(MID + q * x, v0, FOOT), (MID + q * x, v1, FOOT), (MID + q * x, v1, 48.6), (MID + q * x, v0, 48.6)], (q * look, 0, 0))
    for u, look in ((MID + HALF, 1), (MID - HALF, -1)):
        a, b = ((u, WEST), (u, EAST))[::look]
        w = m.front(a, b, (MID, 20))
        length = w.length
        part = lambda x0, x1: m.front(np.array(a) + (np.array(b) - a) * x0 / length, np.array(a) + (np.array(b) - a) * x1 / length, (MID, 20))
        pavilion(m, part(0, 12.4), 6.55, ((.35, 4.0), (9.1, 12.1)))
        pavilion(m, part(length - 12.4, length), 5.85, ((.3, 3.3), (8.4, 12.05)))
        zone(m, part(12.4, length - 12.4), [south - 12.4 + k * PITCH for k in (-1, 0, 1)], [south - 12.4 + k * PITCH / 2 for k in (-1, 1)], south - 12.4 - PITCH - BAY, south - 12.4 + PITCH + BAY)
    ring = outline()
    if m.near:
        m.sweep(STONE, ring, [(0, 32.2), (.12, 32.25), (.12, 32.45), (.36, 32.6), (.36, 32.8), (0, 32.95)], True)
        m.sweep(STONE, ring, [(0, 46.3), (.1, 46.35), (.1, 46.55), (.18, 46.6), (.18, 46.7), (0, 46.75)], True)
        m.sweep(STONE, ring, [(0, 48.55), (0, 48.9), (.3, 48.95), (.3, 49.02), (.72, 49.05), (.72, 49.25), (.85, CORNICE), (-.4, CORNICE + .06)], True)
    else:
        m.sweep(STONE, ring, [(0, 48.6), (.8, 49.1), (.8, CORNICE), (-.4, CORNICE + .06)], True)


def pediment(m):
    """The pediment on the square, with a plain relief for its carved figures, and the block behind it."""
    w = m.front((MID - PORTICO, WEST), (MID + PORTICO, WEST), (MID, 20))
    c, wide, base, top = PORTICO, PORTICO + .85, CORNICE, 53.4
    w.relief(STONE, s.Polygon([(c - wide, base), (c + wide, base), (c, top)]), -1.2, .05)
    rise = (top - base) / wide
    if not m.near:
        w.relief(STONE, s.Polygon([(c - wide, base), (c + wide, base), (c, top)]), .05, .6)
    else:
        outer = s.Polygon([(c - wide, base), (c + wide, base), (c, top)])
        w.relief(STONE, outer.difference(s.Polygon([(c - wide + 1.9, base), (c + wide - 1.9, base), (c, top - 1.9 * rise)])), .05, .8)
        figures = [(-7.2, .55), (-6.2, .95), (-5.6, .6), (-4.3, 1.1), (-3.2, 2.0), (-2.7, 1.5), (-2.0, 1.9), (-1.5, 1.1), (-1.35, 2.35), (-.35, 2.5), (-.2, 3.0),
                   (.2, 3.0), (.35, 2.5), (1.35, 2.35), (1.5, 1.1), (2.0, 1.9), (2.7, 1.5), (3.2, 2.0), (4.3, 1.1), (5.6, .6), (6.2, .95), (7.2, .55)]
        w.relief(STONE, s.Polygon([(c - 7.6, base), *[(c + x, base + h * .95) for x, h in figures], (c + 7.6, base)]), .05, .35)
    m.block(STONE, s.box(MID - 10.2, WEST + 1.1, MID + 10.2, WEST + 5), CORNICE, 56.2)
    if m.near:
        m.sweep(STONE, [(MID - 10.2, WEST + 1.1), (MID + 10.2, WEST + 1.1)], [(0, 55.3), (.12, 55.35), (.12, 55.6), (0, 55.7)], ends=True)


def roof(m):
    """The parapet with its grilles, the storey behind it, the slate roof with dormers, and the tower."""
    box = lambda d: [(MID - HALF + d, WEST + d), (MID + HALF - d, WEST + d), (MID + HALF - d, EAST - d), (MID - HALF + d, EAST - d)]
    ring = outline(.3)
    m.sweep(STONE, ring, [(0, CORNICE), (0, 51.2), (-.45, 51.2), (-.45, CORNICE)] if m.near else [(0, CORNICE), (0, 51.2)], True)
    if not m.near:
        m.flat(ROOF, s.Polygon(ring), 51.2)
    m.flat(ROOF, s.Polygon(outline(.4)), CORNICE + .06)
    for q in (-1, 1):                        # the solid blocks over the end parts
        a, b = sorted((MID + q * (PAVILION + .3), MID + q * (HALF - .35)))
        m.block(STONE, s.box(a, WEST + .35, b, EAST - .35), CORNICE, 51.9)
    m.sweep(STONE, box(2.3), [(0, CORNICE), (0, 54.1), (-.2, 54.2)], True)
    m.sweep(SLATE, box(2.5), [(0, 54.2), (-1.4, 59.0)], True)
    m.sweep(LEAD, box(3.9), [(0, 58.95), (.2, 59.1), (.3, 59.8), (.3, 59.96), (-.5, 59.96)], True)
    m.flat(ROOF, s.Polygon(box(4.2)), 59.93)
    bays = [q * (FIRST + k * PITCH) for q in (-1, 1) for k in range(5)]
    south = (EAST - WEST) / 2
    sides = [((MID - HALF, WEST), (MID + HALF, WEST), [HALF + x for x in bays], [HALF - 48.0, HALF + 48.0]),
             ((MID + HALF, EAST), (MID - HALF, EAST), [HALF + x for x in [*bays, -INNER, 0, INNER]], [HALF - 48.0, HALF + 48.0]),
             ((MID + HALF, WEST), (MID + HALF, EAST), [], [7.5, south - PITCH, south, south + PITCH, 2 * south - 7.5]),
             ((MID - HALF, EAST), (MID - HALF, WEST), [], [7.5, south - PITCH, south, south + PITCH, 2 * south - 7.5])]
    for a, b, full, only in sides:
        w = m.front(a, b, (MID, 20))
        if not m.near:
            for c in [*full, *only]:
                w.box(LEAD, c - 1.9, c + 1.9, 54.5, 56.0, -3.4, -2.35, (0, 4))
            continue
        for c in full:
            for e in (-1.5, 0, 1.5):
                w.relief(GLASS, s.box(c + e - .5, 50.9, c + e + .5, 52.1), -2.28, -2.28, "none")
                w.relief(BRONZE, s.box(c + e - .5, 50.2, c + e + .5, 50.85), -BACK - .28 if abs(c - HALF) > PORTICO else -.28, -BACK - .28 if abs(c - HALF) > PORTICO else -.28, "none")
            w.relief(GLASS, s.box(c - 1.7, 57.7, c + 1.7, 58.35), -3.45, -3.4)
        for c in [*full, *only]:             # dormers with three lights
            w.box(LEAD, c - 1.9, c + 1.9, 54.4, 55.9, -3.4, -2.45, (0, 4))
            w.box(LEAD, c - 2.1, c + 2.1, 55.9, 56.1, -3.4, -2.25, (4,))
            for e in (-1.2, 0, 1.2):
                w.relief(GLASS, s.box(c + e - .5, 54.6, c + e + .5, 55.7), -2.42, -2.42, "none")
                w.relief(BRONZE, s.box(c + e - .03, 54.6, c + e + .03, 55.7), -2.4, -2.4, "none")
    # Newer plant rooms behind glass on both sides of the tower.
    for a, b in ((9.0, 46.2), (66.8, 104.5)):
        m.block(LEAD if m.near else ROOF, s.box(a, 13.7, b, 33.7), 59.9, 62.6, ROOF)
        m.block(ROOF, s.box(a + 1.2, 14.9, b - 1.2, 32.5), 62.5, 63.8)
    for half, v0, v1, z0, z1, windows in ((9.5, 14.0, 33.4, 59.9, 65.9, (-4.0, 0, 4.0)), (6.35, 17.0, 30.4, 65.8, 69.94, (-3.9, -1.65, 0, 1.65, 3.9))):
        path = [(MID - half, v0), (MID + half, v0), (MID + half, v1), (MID - half, v1)]
        m.sweep(STONE, path, [(0, z0), (0, z1 - .9), (.25, z1 - .75), (.25, z1), (-.4, z1)] if m.near else [(0, z0), (0, z1)], True)
        m.flat(ROOF, s.Polygon(path), z1 - .02)
        for a, b in zip(path, np.roll(path, -1, 0)):
            w = m.front(a, b, (MID, 24))
            if not m.near:
                w.relief(GLASS, s.box(2, z1 - (3.6 if half > 9 else 2.5), w.length - 2, z1 - 1.5), .05, .05, "none")
                continue
            for x in windows:
                e, high = (.95, 2.6) if half > 9 else (.68 if abs(x) > 3 else .5, 1.35)
                w.relief(GLASS, s.box(w.length / 2 + x - e, z1 - 1.3 - high, w.length / 2 + x + e, z1 - 1.3), .03, .03, "none")
                w.relief(BRONZE, s.box(w.length / 2 + x - .04, z1 - 1.3 - high, w.length / 2 + x + .04, z1 - 1.3), .05, .05, "none")


HERE, POINT = Path(__file__).parent, (530392, 181710)
for near, end in ((True, ""), (False, "-far")):
    m = House(near)
    fronts(m)
    pediment(m)
    roof(m)
    m.finish(HERE / f"victoria-house{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
