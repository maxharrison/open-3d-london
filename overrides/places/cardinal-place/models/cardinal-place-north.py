"""The north building of Cardinal Place: a floor of shops with a garden on its roof, a low wing with a green roof round the garden,
and an office block that steps back at the top.

The frame is the one of the main model: u runs along Victoria Street to the east and v to the north, in metres from the sharp
point at Bressenden Place. OSM relation/20172283 gives the outline and the inner edge of the wing, and the ways of the roof
garden give its lawns, hedge and pergola. The 1 m survey gives all levels, and the stairs, which it sees between the shops and
the canopy. No photo shows the office block well, so its glass and bars follow the other buildings."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model
from shapes import DOWN, UP, band, block, cover, frame, p3, poly, post, quad, rail, rounded, sheet, shops, sides, tube, way

MATERIALS = {"glass": (0x9CB4B0, 0, .08), "glass:pale": (0xB9CCCC, 0, .08), "clear": (0x9FB6B3, 0, .08), "dark": (0x2D3235, .1, .6),
             "steel": (0x878E92, .25, .45), "white": (0xC9CCCB, 0, .5), "terrace": (0x8E8A81, 0, .9), "grass": (0x4C5F33, 0, .95)}
BASE = -2.6
OUTLINE = [(17.4, 206.6), (16.7, 201.8), (15.5, 158.7), (15.5, 140.6), (17.2, 131), (19.6, 120.6), (21.3, 114.7), (26.7, 115.6), (37.1, 85), (40, 81.5),
           (44.2, 80.5), (57.7, 81.5), (69.1, 84.9), (69.2, 122.5), (68.6, 143.3), (76.2, 177.2), (25.6, 211.9), (19.4, 209.9)]
GARDEN, WING, TERRACE = 5.85, 10.3, 11.4                    # The levels of the garden and of the roofs behind it
FLOORS = [TERRACE, 15.3, 19.2, 23.2]
# The inner edge of the low wing, from west to east. The garden lies south of it.
WING_EDGE = [(26.7, 115.6), (26, 124.6), (27.1, 131), (31, 135.1), (34.9, 136.6), (39.1, 138.1), (43.9, 139.2), (50, 138.5), (57.5, 135.4),
             (61.9, 131.5), (64.9, 127.6), (69.3, 123.8)]
# The lawns rise in steps to the east.
LAWNS = [(6.2, [(48.9, 120), (51, 119.7), (51.3, 114.3), (49.5, 108.6), (46.9, 104.6), (42.8, 101), (40.7, 106.2), (43.2, 108.1), (46, 110.9), (48.2, 115.2)]),
         (6.6, [(52.9, 118.3), (54.6, 119.5), (56.3, 114.7), (56, 108.4), (54.6, 104.2), (51.6, 99.7), (48.3, 95.8), (44.9, 93.4), (42.5, 98.5), (47.4, 102.2),
                (50.2, 106.7), (52.1, 110), (53.1, 114.8)]),
         (7, [(55.9, 119.3), (58, 119.1), (59.5, 112.5), (60, 109.7), (59.9, 105.5), (57.7, 107), (49.9, 95.4), (48.8, 95.8), (55.4, 104.5), (56.3, 107.6), (56.8, 115)])]
HEDGE = [(61.1, 109.5), (61.9, 103.1), (60.6, 97.6), (57, 92.2), (51, 90.6)]
PERGOLA = [(63.3, 101.2), (60.4, 118.7), (66.4, 101.7)]     # Two corners of a long side, and the width
STAIR = (90.5, 107)                                         # Its foot and its top, along v


def edge(v):
    """The west edge of the shops beside the canopy."""
    return 37.1 - .34 * (v - 85)


def stair_strip(v0, v1, a=-.1, b=4.2):
    return poly([(edge(v0) + a, v0), (edge(v0) + b, v0), (edge(v1) + b, v1), (edge(v1) + a, v1)])


def office(m, far, shape, z0, z1, rng):
    """One floor of offices: glass, a steel band at the floor, and narrow bars."""
    run = 0
    for a, b, n in sides(shape):
        length = np.linalg.norm(b - a)
        first = np.ceil(run / 1.5) * 1.5 - run
        run += length
        sheet(m, "glass", a, b, n, z0, z1)
        if far:
            sheet(m, "steel", a, b, n, z1 - .3, z1 + .15, .1)
            continue
        band(m, "steel", a, b, n, z1 - .25, z1 + .2, 0, .35)
        sheet(m, "steel", a, b, n, z0 + .95, z0 + 1.05, .06)
        for x in np.arange(first, length, 1.5):
            p = a + (b - a) * x / length
            post(m, "steel", p, n, z0, z1, .1, .07, .07)
            if rng.random() < .22 and x + 1.4 < length:
                sheet(m, "glass:pale", p + (b - a) / length * .1, p + (b - a) / length * 1.4, n, z1 - rng.choice([1.2, 2.2, 3.1]), z1 - .25, .03)


def model(far):
    frame(-52.52, -91.38, 15)
    m = Model(MATERIALS)
    rng = np.random.default_rng(7)
    whole = rounded(poly(OUTLINE), 2.5)
    whole = whole.simplify(.4 if far else .05)
    garden = whole.intersection(poly([*WING_EDGE, (80, 123), (80, 60), (20, 60), (20, 115)]))
    slot = stair_strip(86.5, STAIR[1])
    wing = whole.difference(garden)
    main = whole.intersection(s.box(0, 143.8, 99, 300))
    offices = whole.intersection(s.box(0, 156.8, 99, 300))
    top = whole.buffer(-3.2, join_style="mitre").intersection(s.box(0, 159.6, 99, 300))
    plant = whole.buffer(-8.5, join_style="mitre").union(whole.buffer(-4.5).intersection(s.box(0, 0, 30, 185))).intersection(s.box(0, 165.8, 52, 300))

    # The shops, and the band under the garden.
    for a, b, n in sides(whole.difference(slot)):
        middle = (a + b) / 2
        if slot.distance(s.Point(middle)) < .1:
            sheet(m, "terrace", a, b, n, BASE, GARDEN)
        elif far:
            sheet(m, "glass", a, b, n, BASE, GARDEN)
            sheet(m, "dark", a, b, n, 4.1, 5.3, .1)
        else:
            shops(m, a, b, n, rng)
            band(m, "steel", a, b, n, 5.3, GARDEN, 0, .3)

    # The garden.
    cover(m, "terrace", garden.difference(slot), GARDEN)
    for z, lawn in LAWNS:
        block(m, "terrace", poly(lawn).simplify(.5 if far else 0), GARDEN - .1, z, "grass")
    for (a, b), (z0, z1, wide) in [((p, q), h) for p, q in zip(HEDGE, HEDGE[1:]) for h in ((GARDEN, 7.7, .6), (8.3, 12.3, 1))]:
        line = s.LineString([a, b]).buffer(wide, cap_style="flat")
        block(m, "grass", line, z0, z1, None, "grass")
        if not far:                                         # The trees stand in a row and are cut to one long box
            for t in (.15, .6):
                p = np.array(a) + (np.array(b) - np.array(a)) * t
                tube(m, "dark", p3(p, 7), p3(p, 8.4), .2, 5)
    a, b, c = (np.array(p) for p in PERGOLA)
    for t in np.linspace(0, 1, 2 if far else 7):
        p, q = a + (b - a) * t, c + (b - a) * t
        for r in (p, q):
            block(m, "terrace", s.Point(r).buffer(.13, quad_segs=1), GARDEN, 8.3)
        if not far:
            block(m, "terrace", s.LineString([p, q]).buffer(.1, cap_style="flat"), 8.1, 8.35, None, "terrace")
    for p, q in ((a, b), (c, c + b - a)):
        block(m, "terrace", s.LineString([p, q]).buffer(.12, cap_style="flat"), 8.3, 8.5, None, "terrace")
    if not far:
        for a, b, n in sides(garden.difference(slot)):
            if wing.distance(s.Point((a + b) / 2)) > .2 and not (59 < (a[0] + b[0]) / 2 < 62.2 and a[1] < 90) and not abs((a[1] + b[1]) / 2 - STAIR[1]) < .2:
                rail(m, a, b, n, GARDEN, .15)

    # The stairs from the square. From afar, and to walk on, they are a ramp.
    v0, v1 = STAIR
    corner = lambda v, side: (edge(v) + side, v)
    for sign, side in ((-1, -.1), (1, 4.2)):
        out = way((sign, sign * .34))
        quad(m, "terrace", p3(corner(v0, side), BASE), p3(corner(v1, side), BASE), p3(corner(v1, side), GARDEN), p3(corner(v0, side), -.05), out)
    if far:
        quad(m, "terrace", p3(corner(v0, -.1), 0), p3(corner(v0, 4.2), 0), p3(corner(v1, 4.2), GARDEN), p3(corner(v1, -.1), GARDEN), UP)
    else:
        count = 36
        for k in range(count):
            a, b = v0 + (v1 - v0) * k / count, v0 + (v1 - v0) * (k + 1) / count
            z = GARDEN * (k + 1) / count
            quad(m, "terrace", p3(corner(a, -.1), z), p3(corner(a, 4.2), z), p3(corner(b, 4.2), z), p3(corner(b, -.1), z), UP)
            quad(m, "steel", p3(corner(a, -.1), z - GARDEN / count), p3(corner(a, 4.2), z - GARDEN / count), p3(corner(a, 4.2), z), p3(corner(a, -.1), z), way((0, -1)))
        for sign in (-1, 1):
            quad(m, "clear", p3(corner(v0, -.05), 0), p3(corner(v1, -.05), GARDEN), p3(corner(v1, -.05), GARDEN + 1.05), p3(corner(v0, -.05), 1.05), way((sign, 0)))
        for side in (-.05, 1.8, 4.1):
            tube(m, "steel", p3(corner(v0, side), 1.05), p3(corner(v1, side), GARDEN + 1.05), .1, 5)

    # The wing and the block.
    for a, b, n in sides(wing):
        inner = garden.distance(s.Point((a + b) / 2)) < .1
        sheet(m, "glass", a, b, n, GARDEN, WING)
        if not far:
            band(m, "steel", a, b, n, WING - .3, WING + .35, 0, .35)
            sheet(m, "steel", a, b, n, GARDEN + 2.6, GARDEN + 2.72, .06)
            for x in np.arange(.75, np.linalg.norm(b - a), 3 if inner else 1.5):
                post(m, "steel", a + (b - a) / np.linalg.norm(b - a) * x, n, GARDEN, WING, .1, .07, .07)
    cover(m, "grass", wing.difference(main), WING + .1)
    for a, b, n in sides(main):
        sheet(m, "steel", a, b, n, WING, TERRACE + .1)
        if not far and b[1] + a[1] > 290 and a[1] < 157 and b[1] < 157:
            rail(m, a, b, n, TERRACE + .1)
    cover(m, "terrace", main.difference(offices), TERRACE + .1)
    office(m, far, offices, FLOORS[0], FLOORS[1], rng)
    office(m, far, offices, FLOORS[1], FLOORS[2], rng)
    cover(m, "terrace", offices.difference(top), FLOORS[2] + .1)
    office(m, far, top, FLOORS[2], FLOORS[3], rng)
    cover(m, "terrace", top, FLOORS[3] + .1)
    if not far:
        for a, b, n in sides(offices):
            rail(m, a, b, n, FLOORS[2] + .1)
    # Louvres round the machines on the roof.
    block(m, "steel", plant, FLOORS[3], 26.4, "steel")
    for a, b, n in () if far else sides(plant):
        for z in np.arange(FLOORS[3] + .4, 26.2, .5):
            sheet(m, "dark", a, b, n, z, z + .2, .03)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    model(False).save(here.with_suffix(".glb"))
    model(True).save(here.with_name(here.stem + "-far.glb"))
