"""The Imperial Hotel on Russell Square, by C. Lovett Gill and Partners, from the 1960s: a long front of concrete with small bays in zigzag.

u goes along Russell Square from left to right, v goes into the building and z is above sea level, all in metres. u = v = 0 is the corner of
the President Hotel next door. OSM gives the plan, the survey the roofs. A photo of the front, measured together with the plan, gives the
bays and the storeys. The back and the wing behind are not in any photo, so their windows are guessed."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 24.79, 21.3
WHITE, CONCRETE, BRICK, SASH, GLASS, YELLOW, DARK, ROOF = "concrete:white", "concrete", "brick", "sash", "glass", "yellow", "dark", "roof"
LOOKS = {WHITE: (0xC6C3BB, 0, .85), CONCRETE: (0x9A9488, 0, .9), BRICK: (0x4E4A46, 0, .9), SASH: (0xCFCDC6, 0, .7), GLASS: (0x3B464C, .1, .2),
         YELLOW: (0xA08645, 0, .8), DARK: (0x2A2B2D, 0, .7), ROOF: (0x66686A, 0, .85)}
WEST, EAST = 33.45, 95.6
WALL, TIP = 1.65, .85                        # the notches between the bays, and their tips
FIRST, PITCH, COUNT = 37.3, 3.265, 17        # where the bays begin, and their width
STRAIGHT = (7, 15)                           # the bays with a straight balcony in front, on the lower storeys
# The parapets of the eight storeys, from bottom to top. The highest one runs over the whole front.
RAILS = ((34.2, 35.25), (36.95, 38.0), (39.8, 40.85), (42.55, 43.6), (45.35, 46.4), (48.05, 49.1), (50.75, 51.8), (53.6, 54.75))
PASSAGE = (77.8, 86.0, 28.3)                 # the way to the yard for cars: its sides and its ceiling
BACK = 16.2


class Hotel(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (530195.6, 182025.8), (530247.07, 181962.9), LEVEL)
        self.near = near

    def pane(self, w, x0, x1, z0, z1, d=0, parts=2):
        """A window with a light frame."""
        if not self.near:
            w.relief(GLASS, s.box(x0, z0, x1, z1), d + .05, d + .05, "none")
            return
        w.relief(SASH, s.box(x0, z0, x1, z1), d + .03, d + .03, "none")
        step = (x1 - x0) / parts
        for k in range(parts):
            w.relief(GLASS, s.box(x0 + k * step + .05, z0 + .06, x0 + (k + 1) * step - .05, z1 - .06), d + .05, d + .05, "none")

    def rows(self, w, a, b, floors, pitch=3.3, half=.75):
        """Plain windows along a wall. From afar, each row is one low band."""
        for z0, z1 in floors:
            if not self.near:
                w.relief(GLASS, s.box(a + .8, z0 + .35, b - .8, z1 - .25), .05, .05, "none")
                continue
            n = max(1, round((b - a) / pitch))
            for k in range(n):
                c = a + (k + .5) * (b - a) / n
                self.pane(w, c - half, c + half, z0, z1)


def zigzag(m, tip=TIP, wall=WALL, flat=.42):
    """The line of the bays in plan, from left to right."""
    path = [(FIRST, wall)]
    for k in range(COUNT):
        c = FIRST + (k + .5) * PITCH
        path += [(c - flat / 2, tip), (c + flat / 2, tip), (c + PITCH / 2, wall)] if m.near else [(c, tip), (c + PITCH / 2, wall)]
    return path


def strip(m, name, path, back, z0, z1, under=True):
    """A parapet along a line in plan, with its top and its underside."""
    m.sweep(name, path, [(0, z0), (0, z1)])
    if m.near:
        shape = s.Polygon([*path, (path[-1][0], back), (path[0][0], back)]).buffer(0)
        m.flat(name, shape, z1)
        if under:
            m.flat(CONCRETE, shape, z0, False)
        for u, q in ((path[0][0], -1), (path[-1][0], 1)):
            v = path[0][1] if q < 0 else path[-1][1]
            if back - v > .05:
                m.face(name, [(u, v, z0), (u, back, z0), (u, back, z1), (u, v, z1)], (q, 0, 0))


def front(m):
    """The front on the square, above the ground floor."""
    back = WALL + .35
    last = FIRST + COUNT * PITCH
    w = m.front((WEST, WALL), (EAST, WALL), (60, 9))
    w.relief(BRICK, s.box(0, 33.4, FIRST - WEST, 53.7), 0, 0, "none")
    w.relief(BRICK, s.box(last - WEST, 33.4, EAST - WEST, 53.7), 0, 0, "none")
    behind = m.front((FIRST, back), (last, back), (60, 9))
    behind.relief(GLASS if not m.near else DARK, s.box(0, 33.4, last - FIRST, 53.7), 0, 0, "none")
    line = zigzag(m)
    for k, (z0, z1) in enumerate(RAILS):
        if k == 7:
            strip(m, CONCRETE, [(WEST, WALL - .1), *line, (EAST, WALL - .1)], back, z0, z1)
        elif k < 5:                          # a straight balcony in front of eight bays
            a, b = (FIRST + n * PITCH for n in STRAIGHT)
            low, high = (3 * STRAIGHT[0] + 1, 3 * STRAIGHT[1]) if m.near else (2 * STRAIGHT[0] + 1, 2 * STRAIGHT[1])
            path = [*line[:low], (a + 1.2, TIP), (b - 1.2, TIP), *line[high:]]
            strip(m, WHITE, path, back, z0, z1)
        else:
            strip(m, WHITE, line, back, z0, z1)
        if k == 7:
            continue
        top = RAILS[k + 1][0]
        for x in ((WEST + FIRST) / 2 - WEST + .2, (last + EAST) / 2 - WEST + .1):
            m.pane(w, x - .85, x + .85, z1 - .35, top - .4)
        if not m.near:
            continue
        for n in range(COUNT):
            c = FIRST + (n + .5) * PITCH     # two panes that meet in a point, each with a narrow side light
            for q in (-1, 1):
                p, e = (c + q * 1.28, WALL + .12), (c, TIP + .22)
                p, e = (p, e) if q < 0 else (e, p)
                g = m.front(p, e, (c, 5))
                long = g.length
                g.relief(SASH, s.box(0, z1, long, top), 0, 0, "none")
                x = (.08, .36, .42, long - .07) if q < 0 else (.07, long - .42, long - .36, long - .08)
                for a, b in ((x[0], x[1]), (x[2], x[3])):
                    g.relief(GLASS, s.box(a, z1 + .05, b, top - .08), .025, .025, "none")
        for n in range(COUNT + 1):           # the pillars between the windows
            c = FIRST + n * PITCH
            name = BRICK if k == 6 else CONCRETE
            ring = [(c - .36, back), (c - .36, WALL + .1), (c - .17, WALL - .12), (c + .17, WALL - .12), (c + .36, WALL + .1), (c + .36, back)]
            m.sweep(name, ring, [(0, z1), (0, top)])
    # The highest storey stands back a little, below a deep band of ribbed concrete.
    w = m.front((WEST, WALL + .5), (EAST, WALL + .5), (60, 9))
    w.relief(DARK, s.box(0, 54.6, EAST - WEST, 56.1), 0, 0, "none")
    if m.near:
        m.flat(ROOF, s.box(WEST, WALL, EAST, WALL + .5), 54.7)
        for k in range(COUNT + 2):
            c = FIRST - WEST + (k - .5) * PITCH + .1
            m.pane(w, max(.2, c - 1.25), min(EAST - WEST - .2, c + 1.25), 54.75, 55.85, .02, 3)
    else:
        w.relief(GLASS, s.box(.5, 54.9, EAST - WEST - .5, 55.8), .05, .05, "none")
    m.box(CONCRETE, WEST, .95, EAST, WALL + 1.2, 55.9, 57.3)
    f = m.front((WEST, .95), (EAST, .95), (60, 9))
    ribs(m, f, 0, EAST - WEST, 55.95, 57.25, 1.05)


def ribs(m, w, a, b, z0, z1, pitch=.75, name=CONCRETE):
    if m.near:
        n = round((b - a) / pitch)
        for k in range(n):
            c = a + (k + .5) * (b - a) / n
            w.box(name, c - .12, c + .12, z0, z1, 0, .07, (0, 1, 4))


def lower(m):
    """The high first floor with its large windows, the ground floor and the passage to the yard."""
    v, last, back = .95, FIRST + COUNT * PITCH, WALL + .5
    a, b, ceiling = PASSAGE
    m.box(CONCRETE, WEST, v, EAST, back, ceiling, 29.75)
    m.box(CONCRETE, WEST, v, EAST, back, 33.0, 33.55)
    m.box(DARK, WEST, WALL, EAST, back, 33.4, 34.3)
    f = m.front((WEST, v), (EAST, v), (60, 9))
    ribs(m, f, 0, EAST - WEST, ceiling, 29.7)
    ribs(m, f, 0, EAST - WEST, 33.03, 33.52, .8, YELLOW)
    m.box(CONCRETE, last, v, EAST, back, 29.7, 33.05, (0, 1))
    m.box(CONCRETE, WEST, v, FIRST, back, 29.7, 33.05, (0, 1))
    for x in (last + .75, last + 1.35, last + 1.95, WEST + 1.2, WEST + 1.9, WEST + 2.6):
        f.relief(DARK, s.box(x - WEST - .14, 30.5, x - WEST + .14, 32.4), .02, .02, "none")
    w = m.front((FIRST, back), (last, back), (60, 9))
    w.relief(DARK if m.near else GLASS, s.box(0, 29.7, last - FIRST, 33.05), 0, 0, "none")
    for n in range(COUNT if m.near else 0):
        c = FIRST + (n + .5) * PITCH
        for p, e in (((c - 1.42, WALL + .1), (c, v + .12)), ((c, v + .12), (c + 1.42, WALL + .1))):
            g = m.front(p, e, (c, 5))
            long = g.length
            g.relief(SASH, s.box(0, 29.75, long, 33.0), 0, 0, "none")
            for z0, z1 in ((29.85, 30.25), (30.33, 32.25), (32.4, 32.93)):
                g.relief(GLASS, s.box(.08, z0, long / 2 - .04, z1), .025, .025, "none")
                g.relief(GLASS, s.box(long / 2 + .04, z0, long - .08, z1), .025, .025, "none")
    for n in range(COUNT + 1 if m.near else 0):
        c = FIRST + n * PITCH
        m.box(YELLOW, c - .14, WALL + .05, c + .14, back, 29.75, 33.0, (0, 1))
    # The ground floor stands back below. The passage runs through the whole building.
    for u0, u1 in ((WEST, a), (b, EAST)):
        m.sides(DARK, s.box(u0, back, u1, BACK), FOOT, ceiling)
        w = m.front((u0, back), (u1, back), (60, 9))
        n = max(1, round((u1 - u0) / 3.2))
        for k in range(n):
            x = k * (u1 - u0) / n
            if m.near:
                w.relief(GLASS, s.box(x + .15, 25.3, x + (u1 - u0) / n - .15, 28.0), .04, .04, "none")
                w.box(CONCRETE, x - .1 * (k > 0), x + .1, FOOT, ceiling, 0, .12, (0, 1, 4))
        if not m.near:
            w.relief(GLASS, s.box(.4, 25.4, u1 - u0 - .4, 27.9), .05, .05, "none")
    m.flat(CONCRETE, s.box(a, v, b, BACK), ceiling, False)
    if m.near:
        m.flat(CONCRETE, s.box(WEST, v, a, back), ceiling, False)
        m.flat(CONCRETE, s.box(b, v, EAST, back), ceiling, False)


def body(m):
    """The sides, the back, the wing behind and the roofs."""
    front, a, b = WALL + .5, 48.0, 64.5
    high, wing, end = 57.0, 61.0, 57.5
    floors = [(z, z + 1.55) for z in (29.6, 32.4, 35.1, 37.9, 40.6, 43.4, 46.1, 48.9, 51.6, 54.3)]
    floors = floors if m.near else floors[::2]
    m.sides(BRICK, s.box(WEST, front, EAST, BACK), PASSAGE[2], high)
    m.flat(ROOF, s.box(WEST, front, EAST, BACK), high)
    m.sides(CONCRETE, s.box(WEST + 1.5, 7.6, EAST - 1.5, 10.4), high, 59.0)
    m.flat(ROOF, s.box(WEST + 1.5, 7.6, EAST - 1.5, 10.4), 59.0)
    for u0, u1 in ((WEST, a), (b, EAST)):
        w = m.front((u1, BACK), (u0, BACK), (60, 9))
        m.rows(w, .4, u1 - u0 - .4, floors)
    # The wing goes back at a slight angle, with a lower end.
    left = np.array([(a, 10.4), (a, 33.4), (50.0, 49.6)])
    right = np.array([(b, 10.4), (b, 33.3), (65.0, 49.2)])
    tall = s.geometry.polygon.orient(s.Polygon([*left, *right[::-1]]))
    m.sides(BRICK, tall, FOOT, wing)
    m.flat(ROOF, tall, wing)
    low = s.geometry.polygon.orient(s.Polygon([left[-1], (51.9, 57.7), (66.0, 55.6), right[-1]]))
    m.sides(BRICK, low, FOOT, end)
    m.flat(ROOF, low, end)
    m.sweep(CONCRETE, np.asarray(tall.exterior.coords)[:-1], [(0, wing - .5), (.15, wing - .45), (.15, wing + .3), (-.3, wing + .3), (-.3, wing)], True)
    m.sweep(CONCRETE, np.asarray(low.exterior.coords)[:-1], [(0, end - .4), (.12, end - .35), (.12, end + .3), (-.3, end + .3), (-.3, end)], True)
    m.block(CONCRETE, s.Polygon([(46.2, BACK), (a + .1, BACK), (a + .1, 33.4), (49.6, 47), (48.4, 47), (47.0, 33.4)]), FOOT, 33.3, ROOF)
    middle = (56, 35)
    floors = [(26.4, 28.2), *floors]
    for p, q, t in ((right[0] + (0, 5.8), right[1], 0), (right[1], right[2], 0), (left[2], left[1], 0), (left[1], left[0] + (0, 5.8), 0), (right[2], (66.0, 55.6), 1), ((66.0, 55.6), (51.9, 57.7), 1), ((51.9, 57.7), left[2], 1)):
        w = m.front(p, q, middle)
        m.rows(w, .5, w.length - .5, floors if t or not m.near else [*floors, (57.1, 58.7)])


HERE, POINT = Path(__file__).parent, (530250, 181990)
for near, end in ((True, ""), (False, "-far")):
    m = Hotel(near)
    front(m)
    lower(m)
    body(m)
    m.finish(HERE / f"imperial-hotel{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
