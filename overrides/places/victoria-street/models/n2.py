"""n2, the office block of 2023 between Nova and Bressenden Place, with a white grid in front of dark glass.

OSM way/1243118521 gives the outline, in metres from E529041 N179255. The survey is older than the building. A photo of 2024
from the south shows it behind Nova South. The camera of that photo follows from four corners of Nova, whose places are known,
and gives the heights above the sea: the roof at 73 m, a ledge at 60.5 m and one at 53.2 m, and floors of 3.65 m. The same photo gives the bays
of 3 m on the south side. The open foot with its slanting columns is seen in a photo of 2025, only at one corner."""

from pathlib import Path

import numpy as np
import shapely as s
from shapely.affinity import translate

from kit import Model
from shapes import UP, blinds, block, cover, frame, grid, lobby, p3, poly, post, quad, sheet, sides, split, tube, way

MATERIALS = {"glass": (0x50646C, 0, .08), "glass:pale": (0xAEBBBC, 0, .08), "clear": (0x9FB6B3, 0, .08), "dark": (0x2B3033, .1, .6),
             "white": (0xBFC2C2, .1, .5), "roof": (0x8C8D8A, 0, .9), "green": (0x4F6236, 0, .95)}
OUTLINE = [(-16.55, -19.09), (22.43, -14.41), (17.66, 3.84), (.48, 19.53), (-9.48, 24.99), (-13.17, 16.94), (-15.09, 4.03)]
FOOT, FLOOR, BAY = 9.2, 3.65, 3                             # The map puts the model at 3.85 m, the lowest ground beside it
LEDGE, SHELF, ROOF = FOOT + 11 * FLOOR, FOOT + 13 * FLOOR, 67.7
TOP = 69.3
# The ground of the map beside the lobby, as x, y and its height: it rises from the north-west to the east.
LEVELS = [(-13, -15, .2), (3, -14, 1.1), (18, -12, 1.5), (17, -5, 1.6), (7, 10, 1.4), (-1, 17, 1.1), (-5, 19, .4), (-9, 18, .3), (-11, 10, 0), (-13, -6, 1.2)]


def section(m, far, shape, levels, rng, wide, loggia=False):
    """Some floors with the same outline. The upper ones have slim posts, and glass rails in front of deep balconies."""
    deep = .9 if loggia else .4
    for a, b, n in sides(shape):
        posts = split(a, b, BAY)
        grid(m, far, a, b, n, levels, posts, wide, (.25, .3) if loggia else (.3, .45), deep, "white")
        if far:
            continue
        for p, q in zip(posts, posts[1:]):                  # Each bay has a wide and a narrow pane
            post(m, "white", p + (q - p) * .36, n, levels[0], levels[-1], .12, -deep, -deep + .08)
        blinds(m, "glass:pale", posts, n, levels, rng, .12, deep)
        for z in levels[:-1] if loggia else ():
            for sign in (1, -1):
                quad(m, "clear", p3(a - n * .15, z + .3), p3(b - n * .15, z + .3), p3(b - n * .15, z + 1.35), p3(a - n * .15, z + 1.35), way(n) * sign)


def model(far):
    frame(0, 0, 0)
    m, rng = Model(MATERIALS), np.random.default_rng(2)
    whole = poly(OUTLINE)
    # The upper floors step back from the street in the east and north. How far is a guess from the photos.
    middle = whole.buffer(-.6, join_style="mitre")
    upper = middle.intersection(translate(middle, -2.6, -1.2))
    section(m, far, whole, [FOOT + FLOOR * k for k in range(12)], rng, .85)
    section(m, far, middle, [LEDGE, LEDGE + FLOOR, SHELF], rng, .22, True)
    section(m, far, upper, [SHELF, SHELF + FLOOR, SHELF + 2 * FLOOR, ROOF], rng, .22, True)
    for low, high, z in ((whole, middle, LEDGE), (middle, upper, SHELF)):
        cover(m, "roof", low.difference(high.buffer(-1.2)), z + .3)
    # The parapet, the roof and the house of the machines.
    for a, b, n in sides(upper):
        sheet(m, "white", a, b, n, ROOF, TOP)
        sheet(m, "white", a, b, -n, ROOF, TOP, .5)
        quad(m, "white", p3(a, TOP), p3(b, TOP), p3(b - n * .5, TOP), p3(a - n * .5, TOP), UP)
    cover(m, "roof", upper, ROOF + .2)
    block(m, "white", upper.buffer(-6, join_style="mitre"), ROOF, TOP + 1.2, "roof")
    if not far:                                             # Shrubs on the ledge above the street
        for a, b, n in sides(middle):
            if n[0] > .5:
                for p in split(a, b, 4.5)[1:-1]:
                    block(m, "green", s.Point(p - n * 1.2).buffer(.6, quad_segs=2), SHELF + .3, SHELF + 1.5)

    # The foot: a lobby of glass set back under the building, and slanting columns in pairs.
    ground = lambda p: min(LEVELS, key=lambda q: np.hypot(q[0] - p[0], q[1] - p[1]))[2]
    lobby(m, far, whole.buffer(-3.2, join_style="mitre"), FOOT, floor=ground)
    cover(m, "white", whole, FOOT - .3, False)
    for a, b, n in sides(whole):
        sheet(m, "white", a, b, n, FOOT - .3, FOOT)
        posts = split(a, b, 9)
        for p, q in zip(posts, posts[1:]):
            c = (p + q) / 2 - n * .7
            for foot in (p, q):
                tube(m, "white", p3(foot * .72 + (p + q) / 2 * .28 - n * .7, FOOT - .2), p3(c + (foot - (p + q) / 2) * .12, -1.6), .7, 4 if far else 8)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    model(False).save(here.with_suffix(".glb"))
    model(True).save(here.with_name(here.stem + "-far.glb"))
