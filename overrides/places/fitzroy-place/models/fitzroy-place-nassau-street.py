"""The west side of Fitzroy Place on Nassau Street: the kept brick front of the old hospital with its corner house on Mortimer Street, and the
new white flats that rise behind it and look over the garden.

OSM gives the plan and the survey the heights. A photo from Mortimer Street, measured with the plan, gives the corner house, and one from the
garden gives the balconies. The rest of the front on Nassau Street follows the corner and is guessed. block.py tells how u, v and z lie."""

from pathlib import Path

import numpy as np
import shapely as s

from block import BRICK, DARK, FOOT, GLASS, SLATE, STONE, STOREY, WHITE, Block

WALK = 27.5
CORNICE, PARAPET, ROOF = 40.4, 44.4, 46.9
ROWS = (30.4, 32.3), (33.5, 35.7), (37.0, 39.3)
FRONT = [(-53.3, 102.8), (-55.2, 62.5), (-56.7, 32.6), (-57.4, 18.9), (-57.9, 9.1), (-58.3, .6), (-47.4, .6)]
BACK, HIGH = -46.6, 57.4


def sash(m, w, c, half, z0, z1, n=1):
    """White sash windows side by side."""
    if not m.near:
        w.relief(GLASS, s.box(c - half, z0, c + half, z1), .05, .05, "none")
        return
    w.box(WHITE, c - half, c + half, z0, z1, 0, .06, (0, 1, 4))
    w.box(STONE, c - half - .1, c + half + .1, z0 - .16, z0, 0, .16, (4,))
    for k in range(n):
        a, b = c - half + 2 * half * k / n, c - half + 2 * half * (k + 1) / n
        for z, y in ((z0, (z0 + z1) / 2), ((z0 + z1) / 2, z1)):
            for p, q in ((a, (a + b) / 2), ((a + b) / 2, b)):
                w.relief(GLASS, s.box(p + .05, z + .05, q - .05, y - .05), .08, .08, "none")


def stone_bay(m, w, c, half):
    """A bay of stone with windows between stone bars, over three storeys."""
    w.box(STONE, c - half, c + half, FOOT, CORNICE - .3, 0, .35, (0, 1, 4))
    for (z0, z1), rows in zip(((30.2, 32.0), (33.4, 36.1), (37.3, 39.8)), (1, 2, 2)):
        if not m.near:
            w.relief(GLASS, s.box(c - half + .5, z0, c + half - .5, z1), .4, .4, "none")
            continue
        n = 5
        for i in range(n):
            for k in range(rows):
                a, b = c - half + .5 + (2 * half - 1) * i / n, z0 + (z1 - z0) * k / rows
                w.relief(GLASS, s.box(a + .08, b + .06, a + (2 * half - 1) / n - .08, b + (z1 - z0) / rows - .06), .37, .37, "none")


def brick(m, w, bays):
    """The brick front. bays lists (kind, middle): s for sash windows and b for a bay of stone."""
    for kind, c in bays:
        if kind == "b":
            stone_bay(m, w, c, 2.5)
            sash(m, w, c, 1.7, 41.0, 42.4, 4)
        else:
            for z0, z1 in ROWS:
                sash(m, w, c, .65 if kind == "n" else .95, z0, z1)
            sash(m, w, c, .95, 41.0, 42.4, 2)
        w.box(SLATE, c - 1.0, c + 1.0, 44.7, 46.7, -2.0, -.55, (0, 4))
        if m.near:
            w.relief(WHITE, s.box(c - .85, 44.9, c + .85, 46.4), -.52, -.52, "none")
            for q in (-.42, .42):
                w.relief(GLASS, s.box(c + q - .34, 45.0, c + q + .34, 46.3), -.5, -.5, "none")


HERE, POINT = Path(__file__).parent, (529230, 181655)
for near, end in ((True, ""), (False, "-far")):
    m = Block(near, 26.94)
    m.sweep(BRICK, FRONT, [(0, FOOT), (0, PARAPET)])
    for z0, z1, d in ((CORNICE - .3, CORNICE + .1, .3), (42.7, 43.5, .06), (PARAPET - .1, PARAPET + .06, .1)):
        if near:
            m.sweep(STONE, FRONT, [(0, z0), (d, z0 + .1), (d, z1), (-.05, z1 + .02)])
        elif z0 < 41:
            m.sweep(STONE, FRONT, [(.05, z0), (.05, z1)])
    m.sweep(SLATE, FRONT, [(0, PARAPET), (-.4, PARAPET), (-1.5, ROOF)])
    inner = [(-39.3, 104.9), (-53.3 + 1.5, 102.7), (-55.2 + 1.5, 62.5), (-56.7 + 1.5, 32.6), (-57.4 + 1.5, 18.9), (-57.9 + 1.5, 9.1), (-58.3 + 1.4, 2.1), (-47.4, 2.1),
             (-47.5, 18.7), (-45.9, 38.2), (-37.4, 37.7), (-38.2, 85.2), (-38.7, 95.2)]
    m.flat(SLATE, s.Polygon(inner), ROOF - .02)
    m.sweep(BRICK, [(-47.4, .6), (-47.5, 18.8), (-46.0, 38.1)], [(0, FOOT), (0, ROOF)])
    m.sweep(WHITE, [(-46.0, 38.1), (-37.4, 37.7), (-38.2, 85.2), (-38.7, 95.2), (-39.3, 105.0)], [(0, FOOT), (0, ROOF)])
    m.face(WHITE, [(-39.3, 105.0, FOOT), (-53.3, 102.8, FOOT), (-53.3, 102.8, PARAPET), (-39.3, 105.0, PARAPET)], (-.1, 1, 0))
    m.face(WHITE, [(-39.3, 105.0, PARAPET), (-51.8, 103.0, PARAPET), (-51.8, 103.0, ROOF), (-39.3, 105.0, ROOF)], (-.1, 1, 0))
    m.block(WHITE, s.Polygon([(BACK, 38.4), (-37.45, 37.8), (-38.2, 85.2), (-38.9, 98.9), (-45.4, 98.5)]), ROOF - .1, HIGH, SLATE)
    # The corner house, which the photo shows.
    w = m.front(FRONT[-2], FRONT[-1], (-50, 9))
    brick(m, w, [("n", 2.0), ("b", 8.2)])
    if near:
        w.box(STONE, 3.6, 5.6, 28.0, 31.2, 0, .25, (0, 4))
        w.box(DARK, 4.0, 5.2, 28.2, 30.6, .25, .27, (4,))
        w.pediment(STONE, 3.4, 5.8, 31.2, .75, 0, .4, True)
    sides = [m.front(a, b, (-48, (a[1] + b[1]) / 2)) for a, b in zip(FRONT, FRONT[1:-1])]
    for w, kinds in zip(sides[::-1], ("ss", "bs", "ssb", "ssbssbs", "ssbssbssbs")):
        n = len(kinds)
        brick(m, w, [(kind, (k + .5) * w.length / n) for k, kind in enumerate(kinds)])
    # The flats over the garden.
    floors = [31.3 + k * STOREY for k in range(8)]
    w = m.front((-37.4, 37.7), (-38.2, 85.2), (-45, 60))
    m.homes(w, floors)
    w = m.front((-38.2, 85.2), (-38.7, 95.2), (-45, 90))
    m.homes(w, floors)
    w = m.front((-45.4, 98.5), (BACK, 38.4), (-40, 60))
    m.homes(w, floors[5:], 4.5, False, False)
    m.finish(HERE / f"fitzroy-place-nassau-street{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
