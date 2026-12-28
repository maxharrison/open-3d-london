"""Westminster City Hall, the slab of 1965 on Victoria Street with its new windows.

u runs across the slab to the east and v along it to the north, in metres from E529393 N179273, turned by 14.3 degrees as OSM
way/16409717 is. The 1 m survey gives the parapet at 76 m and the houses on the roof at 81.4 m, and ends the slab 2.5 m short
of the OSM outline in the south. The photos give the windows, 14 on the south side and 28 on the long sides in 17 rows below a
taller one, the plain corners, and the open foot in the south with four square columns in front of the glass entrance."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model
from shapes import band, blinds, block, cover, frame, grid, lobby, p3, poly, sheet, sides, split

MATERIALS = {"glass": (0x6F9A95, 0, .08), "glass:pale": (0xA3BDB6, 0, .08), "dark": (0x2C3132, .1, .6), "clear": (0x9FB6B3, 0, .08), "concrete": (0xB9B1A2, 0, .85),
             "spandrel": (0x96948D, 0, .8), "steel": (0x8D9192, .3, .5), "roof": (0x85847F, 0, .95)}
WEST, EAST, SOUTH, NORTH = -12.6, 12.6, -25.3, 27.3
GLASS, SOFFIT, FOOT, ATTIC, HEAD, TOP = 6.4, 8.2, 10, 69, 74.3, 76      # The foot, the tall row at the top, and the parapet
ROWS = 17
PASSAGE = (16.9, 23.3)                                      # The covered road, along v
ARCADE = -20                                                # The glass of the entrance stands back to here


def model(far):
    frame(0, 0, 14.3)
    m, rng = Model(MATERIALS), np.random.default_rng(1)
    plan = s.box(WEST, SOUTH, EAST, NORTH)
    levels = [*(FOOT + (ATTIC - FOOT) * k / ROWS for k in range(ROWS + 1)), HEAD]
    for a, b, n in sides(plan):
        count = 14 if np.linalg.norm(b - a) < 30 else 28
        posts = split(a, b, (np.linalg.norm(b - a) - 2) / count, 1)
        # Each window stands on a grey panel. The posts run from the foot to the parapet.
        grid(m, far, a, b, n, levels, posts, .5, (0, .05), .3, "concrete", ends=1)
        for z in levels[:-1]:
            sheet(m, "spandrel", posts[0], posts[-1], n, z, z + 1.2, .03 if far else -.12)
        if not far:
            blinds(m, "glass:pale", posts, n, levels, rng, .3, .3, (.25, .4, .55))
            for z in levels[:-1]:
                sheet(m, "dark", posts[0], posts[-1], n, z + 1.2, z + 1.3, -.1)
        band(m, "concrete", a, b, n, SOFFIT, FOOT, 0, .05)
        band(m, "concrete", a, b, n, HEAD, TOP, -.6, .05)
        sheet(m, "concrete", a, b, -n, HEAD, TOP, .6)
    cover(m, "roof", plan, TOP - 1)
    # The houses on the roof, from the survey, and the screen round the machines.
    for x0, y0, x1, y1, z in ((-4, 0, 4, 9.2, 81.4), (-4.6, 15.6, 4.6, 19.6, 80.8), (-9.6, -15.5, 9.6, 22, 78)):
        block(m, "steel", s.box(x0, y0, x1, y1), TOP - 1, z, "roof")

    # The foot: closed in the north, and open round the entrance in the south.
    # A covered service road runs through the building near its north end, OSM way/736359402.
    closed = s.box(WEST + .1, ARCADE + 7, EAST - .1, PASSAGE[0])
    end = s.box(WEST + .1, PASSAGE[1], EAST - .1, NORTH - .1)
    lintel = s.box(WEST + .1, PASSAGE[0], EAST - .1, PASSAGE[1])
    block(m, "concrete", lintel, 5, SOFFIT, None, "concrete")
    block(m, "concrete", end, -3, SOFFIT)
    entrance = s.box(WEST + 4.5, ARCADE, EAST - .1, ARCADE + 7.2)
    lobby(m, far, closed.union(entrance), GLASS, 1.8, doors=1)
    for a, b, n in sides(closed.union(entrance)):
        sheet(m, "concrete", a, b, n, GLASS, SOFFIT, .05)
    if not far:                                             # Plain stone between the windows of the closed part
        for a, b, n in sides(closed):
            for p, q in zip(split(a, b, 5), split(a, b, 5)[1:]):
                sheet(m, "concrete", p, p + (q - p) * .3, n, -3, SOFFIT, .1)
                band(m, "concrete", p, q, n, 6.6, SOFFIT, 0, .12)
    cover(m, "concrete", plan.difference(s.union_all([closed, entrance, lintel, end]).buffer(-.05)), SOFFIT, False)
    for x in (WEST + .75, WEST + 8.6, EAST - 8.6, EAST - .75):
        block(m, "concrete", s.box(x - .7, SOUTH + .05, x + .7, SOUTH + 1.6), -3, SOFFIT)
    for x in (WEST + .75,):
        block(m, "concrete", s.box(x - .7, ARCADE + 2.5, x + .7, ARCADE + 4), -3, SOFFIT)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    model(False).save(here.with_suffix(".glb"))
    model(True).save(here.with_name(here.stem + "-far.glb"))
