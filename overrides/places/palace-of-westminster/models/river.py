"""The river front of the Palace of Westminster, with its terrace, from the Speaker's House in the north to the
Lord Chancellor's end in the south.

The outline, the buttresses and the turrets stand where OSM has them. The heights of the roofs are those of the survey.
The north end was behind scaffolding when it was flown, so its middle takes the heights of the south end. Courses and
windows are measured in the photo of Lambeth Embankment, the bays are counted there."""

import numpy as np
import shapely as s
from palace import DEEP, Flat, front, octagon, palette, pinnacle, plain_front, plain_turret, turret

FACE, TERRACE = 47.2, 5.25          # the wall of the wings, and the floor of the terrace
QUAY, ENDS = 59.35, 104.4           # the face of the river wall, and where the terrace stops at both towers
WINGS = {1: [45.2, 50.1, 55.8, 61.3, 66.6, 71.9, 77.3, 82.6, 88.1, 93.4, 98.9],
         -1: [45.6, 51.0, 56.4, 61.7, 66.9, 72.3, 77.7, 82.9, 88.2, 93.8, 99.0]}
MIDDLE_BAYS = [-25.3, -19.8, -14.2, -8.4, -2.7, 3.1, 8.6, 14.2, 20.1, 25.5]
# The two tall storeys that run along the whole front: centres, width, bottom, top, lights, tiers.
STOREYS = [((0,), 1.95, 10.1, 14.5, 3, 2), ((0,), 1.95, 16.95, 22.0, 3, 2)]
GROUND = [((-.55, .55), .6, 6.0, 7.6, 1, 1)]
COURSES = [9.0, 14.95, 16.55]
BANDS = [(15.05, 16.45, 3)]
# Towers as x0, x1, y0, y1: the pairs at both ends and the two in the middle.
END_TOWERS = [(46.9, 57.8, 124.95, 132.95), (46.9, 57.8, 104.4, 112.55), (46.9, 57.75, -112.5, -104.45), (46.9, 57.75, -132.75, -124.7)]
MID_TOWERS = [(37.35, 47.4, 31.55, 39.35), (37.35, 47.4, -39.4, -31.65)]


def tower(m, box, cornice, top, ridge, tip, river, faces):
    """A square tower with four octagonal turrets and a steep iron roof. faces says what each side shows from."""
    x0, x1, y0, y1 = box
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    r = 1.05
    for i, (a, b) in enumerate(zip(corners, corners[1:] + corners[:1])):
        a, b = np.array(a), np.array(b)
        way = (b - a) / np.linalg.norm(b - a)
        a, b, start = a + way * .8, b - way * .8, faces[i]
        f = Flat(m, a, b, start, cornice)
        c = f.length / 2
        path = [a, b]
        if i == 1:
            # Towards the river: a wide window on each floor, and a pointed one with a balcony at the top.
            for h0, h1 in ((10.1, 14.5), (16.95, 22.0)):
                f.window(c, 3.3, h0, h1, 5, 2, .4)
            f.carved(c - 1.9, c + 1.9, 15.05, 16.45, 4)
            f.carved(c - 2.4, c + 2.4, 22.9, 24.3, 6)
            for x in (-1, 1):
                f.window(c + x * 1.1, .62, 6.1, 7.7, 1, 1, .25)
            f.relief("ashlar", s.Polygon([(c - 1.3, 8.0), (c + 1.3, 8.0), (c + 2.0, 9.1), (c - 2.0, 9.1)]), 0, .4)
        elif start < 20:
            for q in (-1.55, 1.55):
                for h0, h1 in ((10.1, 14.5), (16.95, 22.0)):
                    f.window(c + q, 1.5, h0, h1, 2, 2)
                f.window(c + q, .6, 6.1, 7.7, 1, 1, .25)
                f.carved(c + q - .8, c + q + .8, 15.05, 16.45, 2)
            f.carved(c - 2.6, c + 2.6, 22.9, 24.3, 6)
        sill, head = cornice - 6.3, cornice - 2.5
        for x in ((0,) if i % 2 else (-1.6, 1.6)):
            f.window(c + x, 1.75 if i % 2 else 1.15, sill, head, 3 if i % 2 else 2, 2, .3, head=.9)
            if i == 1:
                f.box("ashlar", c - 1.35, c + 1.35, sill - .75, sill - .1, 0, .35, (4,))
        for x in (-2.45, 2.45) if i % 2 else (-2.9, 0, 2.9):
            f.panel(c + x, .55, cornice - 6.4, cornice - 1.2)
        for q in (-1, 1):
            for x in (2.05, 2.85) if i % 2 else (2.35,):
                f.rib("ashlar", c + q * x, .13, max(start, 9), cornice - .5, .11)
        f.parapet(cornice + .3, top, 4, .7)
        f.close()
        for h in [*COURSES, 22.75, 24.55, cornice - 1.0]:
            if h > start:
                m.course("ashlar", path, h)
        m.course("ashlar", path, cornice, .4, .75)
        # A thin pinnacle in the middle of each side.
        x, y = (a + b) / 2 + np.array([-way[1], way[0]]) * .2
        pinnacle(m, x, y, top - .4, tip - 3.4, .3, crown=.55)
    for i, (x, y) in enumerate(corners):
        low = min(faces[i], faces[i - 1])
        rings = [h for h in [*COURSES, 22.75, top + .2] if h > low]
        turret(m, x, y, r, low, top + .5, tip, courses=rings, face=(5, 7, 1, 3)[i])
        m.band("ashlar", octagon(x, y, r), [(0, cornice - .35), (.32, cornice), (0, cornice + .25)], True)
    inner, t = (x0 + .7, x1 - .7, y0 + .7, y1 - .7), .3
    m.frustum("roof", inner, (x0 + 2.1, x1 - 2.1, y0 + 2.6, y1 - 2.6), top - 1.2, ridge)
    c = [(x0 + 2.1, y0 + 2.6), (x1 - 2.1, y0 + 2.6), (x1 - 2.1, y1 - 2.6), (x0 + 2.1, y1 - 2.6)]
    for a, b in zip(c, c[1:] + c[:1]):
        m.crest("roof", a, b, ridge, .7)
    for x in np.linspace(x0 + 3, x1 - 3, 4):
        for y, q in ((y0 + 1.6, -1), (y1 - 1.6, 1)):
            m.spike("glass", x, y, (top + ridge) / 2 - .9, .22, .9, 4)


def roof_vents(m, x, ys, h):
    """The small iron ventilators that stand in rows on the slope of the roof."""
    for y in ys:
        for d in (-1.35, 0, 1.35):
            m.spike("glass" if d else "roof", x - (0 if d else 1.1), y + d, h + (0 if d else .9), .2, .85)


def full():
    m = palette("stone", "ashlar", "recess", "glass", "roof", "gold", "pink", "green")
    # The wings and the middle. The middle has a low storey more, and roofs that are 3.7 m higher.
    ribs, panels = (-1.75, -1.2, 1.2, 1.75), ((-1.48, .36), (1.48, .36))
    for q in (1, -1):
        a, b = sorted((q * 40.2, q * 103.6))
        front(m, (FACE, a), (FACE, b), sorted(q * u - a for u in WINGS[q]), DEEP, 22.6, 24.2, 29.85, STOREYS, BANDS, COURSES, GROUND,
              ribs=ribs, panels=panels)
        roof_vents(m, FACE - 1.2, [(p + r) / 2 for p, r in zip(WINGS[q], WINGS[q][1:])] if q > 0 else
                   [-(p + r) / 2 for p, r in zip(WINGS[q], WINGS[q][1:])], 25.0)
        # The roof: a steep slope to the river, and nearly flat behind.
        section = [(47.0, 24.0), (42.0, 28.3), (38.0, 28.9), (32.4, 28.1)]
        for (x, h), (z, k) in zip(section, section[1:]):
            m.add("roof", [[[x, h, -a], [x, h, -b], [z, k, -b]], [[x, h, -a], [z, k, -b], [z, k, -a]]])
        m.band("stone", [(32.4, b), (32.4, a)], [(0, 0), (0, 28.1)])
        m.crest("roof", (42.0, a), (42.0, b), 28.3)
    front(m, (FACE, -30.7), (FACE, 30.7), [u + 30.7 for u in MIDDLE_BAYS], DEEP, 26.8, 28.4, 33.9,
          STOREYS + [((0,), 1.95, 24.0, 25.75, 3, 1)], BANDS, COURSES + [23.0], GROUND, ribs=ribs, panels=panels)
    m.pitched("roof", (42.2, -31.3), (42.2, 31.3), 4.9, 28.3, 32.1)
    m.band("stone", [(37.3, 31.3), (37.3, -31.3)], [(0, 0), (0, 28.3)])
    m.crest("roof", (42.2, -31.3), (42.2, 31.3), 32.1)
    roof_vents(m, FACE - 1.4, [(p + r) / 2 for p, r in zip(MIDDLE_BAYS, MIDDLE_BAYS[1:])], 29.2)

    # The towers, and the piece between each pair at the ends.
    for x0, x1, y0, y1 in END_TOWERS:
        north = y0 > 0
        outer = abs(y1 if north else y0) > 120
        out, inn = DEEP, 22.0
        side = (out if outer != north else inn), (out if outer == north else inn)
        if not outer:
            side = (out if north else inn), (inn if north else out)
        tower(m, (x0, x1, y0, y1), 32.7, 34.3, 37.2, 40.6, True, (side[0], DEEP, side[1], 20.0))
    for box in MID_TOWERS:
        tower(m, box, 34.4, 36.0, 40.0, 43.6, True, (22.0, DEEP, 22.0, 20.0))
    for a, b in ((112.9, 124.6), (-124.4, -112.9)):
        at = [117.0 - a, 120.8 - a] if a > 0 else [-120.6 - a, -117.2 - a]
        front(m, (57.35, a), (57.35, b), at, DEEP, 24.6, 26.2, 30.8, [((0,), 1.25, 10.1, 14.5, 2, 2), ((0,), 1.25, 16.95, 22.0, 2, 2)],
              [(15.05, 16.45, 2), (22.95, 24.2, 3)], [*COURSES, 22.75], [((0,), .6, 6.1, 7.7, 1, 1)], half=.42, out=.4, n=3)
        m.pitched("roof", (53.2, a - 1), (53.2, b + 1), 4.0, 25.6, 30.2)
        m.band("stone", [(49.2, b + 1), (49.2, a - 1)], [(0, 12), (0, 25.6)])
        m.crest("roof", (53.2, a), (53.2, b), 30.2)
        m.block("stone", (52.6, 54.0, (a + b) / 2 - .8, (a + b) / 2 + .8), 28.5, 31.6)

    # The roofs behind the towers, and the two iron ventilators on them.
    for box, h in (((32.3, 47.0, 103.6, 112.7), 29.2), ((40.1, 49.3, 112.6, 124.4), 28.6), ((32.3, 40.1, 112.6, 124.4), 27.4),
                   ((32.3, 47.0, -109.5, -103.6), 28.6), ((35.4, 43.8, -124.5, -109.5), 26.6), ((43.8, 48.8, -113.5, -109.5), 26.6),
                   ((43.8, 48.8, -124.5, -121.7), 26.6)):
        m.block("stone", box, 0, h, "roof")
    m.pitched("roof", (32.3, -127.4), (32.3, -109.5), 3.1, 24.4, 27.2, wall="stone", foot=0)
    for x, y, north in ((34.75, 107.0, True), (34.75, -106.3, False)):
        ventilator(m, x, y)

    # The terrace, its wall on the river, the lamps, and the awnings of the terrace that both Houses use.
    path = [(QUAY, -ENDS), (QUAY, ENDS)]
    m.block("ashlar", (FACE, QUAY - .3, -ENDS, ENDS), 3.0, TERRACE)
    m.band("recess", path, [(.35, DEEP), (0, 4.6)])
    m.band("stone", path, [(0, 4.6), (.12, 4.75), (0, 4.9), (0, 6.15), (.1, 6.2), (.1, 6.4), (-.45, 6.4), (-.45, TERRACE)])
    for u in np.linspace(-ENDS + 2, ENDS - 2, 26):
        m.post("stone", QUAY - .15, u, 4.4, 6.75, .8, tip=.35)
        m.post("roof", QUAY - .15, u, 6.75, 8.6, .11)
        m.turned("glass", QUAY - .15, u, [(0, 8.55), (.24, 8.85), (0, 9.25)], 5)
    # The low plinth of the end towers in the river.
    for a, b in ((103.9, 133.6), (-133.4, -103.9)):
        m.band("recess", [(58.3, a), (58.3, b)], [(1.0, DEEP), (.75, 4.2), (0, 5.4)])
    for a, b, name in ((-100.5, -22.0, "pink"), (-22.0, 14.0, "green"), (14.0, 50.0, "green")):
        awning(m, a, b, name)
    return m


def ventilator(m, x, y):
    """An iron ventilator: a stone foot, a louvred box with corner pinnacles, and a steep cap."""
    m.block("stone", (x - 2.5, x + 2.5, y - 3, y + 3), 24, 29.6, "roof")
    m.frustum("roof", (x - 2, x + 2, y - 2, y + 2), (x - 1.65, x + 1.65, y - 1.65, y + 1.65), 29.6, 30.4)
    m.post("roof", x, y, 30.4, 35.2, 3.3)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        m.post("roof", x + a * 1.65, y + b * 1.65, 30.4, 36.2, .34, tip=1.3)
    for t in range(4):
        c, d = np.cos(t * np.pi / 2), np.sin(t * np.pi / 2)
        f = Flat(m, (x + 1.66 * (c + d), y + 1.66 * (d - c)), (x + 1.66 * (c - d), y + 1.66 * (d + c)), 31, 35)
        for q in (.75, 1.66, 2.57):
            f.panel(q, .62, 31.0, 34.7, "glass")
    m.frustum("roof", (x - 1.75, x + 1.75, y - 1.75, y + 1.75), (x - .5, x + .5, y - .5, y + .5), 35.2, 38.6)
    m.turned("roof", x, y, [(.75, 38.6), (.6, 39.3), (0, 41.3)], 4)


def awning(m, a, b, name):
    """The marquees on the terrace: a pale roof in short lengths over glass."""
    n = max(1, round((b - a) / 6))
    for k in range(n):
        p, q = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
        t = [(48.4, 8.9), (50.2, 8.95), (52.6, 8.55), (54.2, 7.75)]
        for (x, h), (z, j) in zip(t, t[1:]):
            m.add(name, [[[x, h, -p], [z, j, -q], [x, h, -q]], [[x, h, -p], [z, j, -p], [z, j, -q]]])
        f = Flat(m, (54.1, p), (54.1, q), TERRACE, 7.75, "glass")
        f.close()
        for x in (0, f.length / 2):
            f.rib("ashlar", x + .08, .13, TERRACE, 7.75, .06)
        f.box(name, 0, f.length, 7.3, 7.78, 0, .1, (4,))
    for u, turn in ((a, 1), (b, -1)):
        c = [(54.1, TERRACE), (54.1, 7.75), (52.6, 8.55), (50.2, 8.95), (48.4, 8.9), (48.4, TERRACE)]
        m.add(name, [[[x, h, -u] for x, h in (c[0], c[k], c[k + 1])][::-turn] for k in range(1, 5)])


def far():
    m = palette("stone", "glass", "roof", "recess", "pink", "green")
    for q in (1, -1):
        a, b = sorted((q * 39.6, q * 104.4))
        edge = sorted([40.2, 103.6, *WINGS[q]])
        bays = sorted(q * (p + r) / 2 - a for p, r in zip(edge, edge[1:]))
        plain_front(m, (FACE + .25, a), (FACE + .25, b), 22.6, 24.0, DEEP, [(bays, 1.9, 10.1, 14.5), (bays, 1.9, 16.95, 22.0)],
                    [q * u - a for u in WINGS[q]], 29.9)
        m.pitched("roof", (42.0, a), (42.0, b), 5.2, 24.0, 28.4)
        m.block("stone", (32.4, 42.0, a, b), 0, 28.5, "roof")
    bays = [(p + r) / 2 + 31.6 for p, r in zip([-30.7, *MIDDLE_BAYS], [*MIDDLE_BAYS, 30.7])]
    plain_front(m, (FACE + .25, -31.6), (FACE + .25, 31.6), 26.8, 28.4, DEEP,
                [(bays, 1.9, 10.1, 14.5), (bays, 1.9, 16.95, 22.0), (bays, 1.9, 24, 25.75)], [u + 31.6 for u in MIDDLE_BAYS], 33.9)
    m.pitched("roof", (42.35, -31.6), (42.35, 31.6), 5.1, 28.4, 32.1, wall="stone", foot=0)
    for boxes, cornice, top, ridge, tip in ((END_TOWERS, 32.7, 34.0, 37.4, 41.4), (MID_TOWERS, 34.4, 35.7, 40.2, 44.4)):
        for x0, x1, y0, y1 in boxes:
            m.block("stone", (x0 - .1, x1 + .1, y0 - .1, y1 + .1), DEEP, top, "roof")
            m.frustum("roof", (x0 + .8, x1 - .8, y0 + .8, y1 - .8), (x0 + 2.1, x1 - 2.1, y0 + 2.6, y1 - 2.6), top, ridge)
            for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                plain_turret(m, x, y, 1.12, DEEP if x == x1 else 0, top, tip, 5)
            f = Flat(m, (x1 + .1, y0), (x1 + .1, y1), 0, 1)
            for w, h0, h1 in ((3.3, 10.1, 14.5), (3.3, 16.95, 22.0), (1.7, cornice - 6.3, cornice - 2.6)):
                f.flat("glass", s.box(f.length / 2 - w / 2, h0, f.length / 2 + w / 2, h1), .06)
            for p, q in ((-1, y0), (1, y1)):
                m.turned("stone", (x0 + x1) / 2, q - p * .3, [(.4, top), (.35, top + 1.6), (0, tip - 3.6)], 4)
                if abs(q) > 130:
                    g = Flat(m, (x0, q - .1) if p < 0 else (x1, q + .1), (x1, q - .1) if p < 0 else (x0, q + .1), 0, 1)
                    for x in (-1.55, 1.55):
                        for h0, h1 in ((10.1, 14.5), (16.95, 22.0), (cornice - 6.3, cornice - 2.6)):
                            g.flat("glass", s.box(g.length / 2 + x - .7, h0, g.length / 2 + x + .7, h1), .06)
    for a, b in ((112.5, 125.0), (-124.7, -112.5)):
        at = [117.0 - a, 120.8 - a] if a > 0 else [-120.6 - a, -117.2 - a]
        plain_front(m, (57.5, a), (57.5, b), 24.6, 26.0, DEEP, [((2.4, 6.2, 10.0), 1.25, 10.1, 14.5), ((2.4, 6.2, 10.0), 1.25, 16.95, 22.0)], at, 30.8)
        m.pitched("roof", (53.3, a), (53.3, b), 4.2, 26.0, 30.2)
    for box, h in (((32.3, 47.0, 103.6, 112.7), 29.2), ((32.3, 49.3, 112.6, 124.95), 28.2), ((32.3, 47.0, -109.5, -103.6), 28.6),
                   ((29.4, 48.8, -124.7, -109.5), 26.6)):
        m.block("stone", box, 0, h, "roof")
    for x, y in ((34.75, 107.0), (34.75, -106.3)):
        m.block("stone", (x - 2.5, x + 2.5, y - 3, y + 3), 24, 29.6, "roof")
        m.turned("roof", x, y, [(2.3, 29.6), (2.3, 35.6), (.8, 38.4), (0, 41.3)], 4)
    # The terrace. Its wall is closed, so nobody reaches it from the shore.
    m.block("stone", (47, QUAY, -ENDS, ENDS), 3.0, TERRACE)
    m.band("recess", [(QUAY, -ENDS), (QUAY, ENDS)], [(.3, DEEP), (0, 4.6)])
    m.band("stone", [(QUAY, -ENDS), (QUAY, ENDS)], [(0, 4.6), (0, 6.4), (-.45, 6.4), (-.45, TERRACE)])
    for a, b in ((103.9, 133.6), (-133.4, -103.9)):
        m.band("recess", [(58.3, a), (58.3, b)], [(1.0, DEEP), (.7, 4.8), (0, 5.4)])
    for a, b, name in ((-100.5, -22.0, "pink"), (-22.0, 50.0, "green")):
        m.prism(name, [(48.4, a), (52, a), (52, b), (48.4, b)], TERRACE, 8.9)
        m.add(name, [[[52, 8.9, -a], [54.1, 7.6, -a], [54.1, 7.6, -b]], [[52, 8.9, -a], [54.1, 7.6, -b], [52, 8.9, -b]]])
        m.band("glass", [(54.1, a), (54.1, b)], [(0, TERRACE), (0, 7.6)])
        for u, turn in ((a, 1), (b, -1)):
            m.add(name, [[[52, 5.2, -u], [54.1, 5.2, -u], [54.1, 7.6, -u]][::turn], [[52, 5.2, -u], [54.1, 7.6, -u], [52, 8.9, -u]][::turn]])
    return m
