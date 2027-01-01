"""The south side of Fitzroy Square, nos 33 to 40, by Robert Adam, finished in 1798: Portland stone, with a wide window between two
columns and round panels at both ends, and one below a fan in the middle. terrace.py draws the parts.
OSM has the whole side as one outline. The survey ends in the west part of it, so that part has the heights of the rest."""
from pathlib import Path

import shapely as s
from kit import Front
from terrace import RIDGES, TOP, Side, rear, six

ORIGIN = 529133, 182087                                 # the point of the entry
GROUND = [(0.0, 0.13), (3.0, -0.13), (6.0, -0.37), (9.0, -0.25), (12.0, -0.05), (15.0, -0.19), (18.0, -0.39), (21.0, -0.28), (24.0, -0.13), (27.0, -0.12), (30.0, -0.32), (33.0, -0.53), (36.0, -0.77), (39.0, -0.9), (42.0, -0.43), (45.0, -0.54), (48.0, -0.61), (51.0, -0.64), (54.0, -0.77), (57.0, -0.87), (60.0, -0.75), (63.0, -0.41)]
BLOCKS = [      # the low parts behind the houses
    ([(7.1, 13.3), (7.1, 14.84), (15.1, 14.84), (15.05, 35.31), (22.92, 35.31), (22.94, 24.14), (26.67, 24.14), (26.68, 20.66), (34.61, 20.66), (34.62, 14.85), (40.11, 14.85), (40.1, 17.39), (47.08, 17.4), (47.09, 13.3)], 7.2),
]


def end(side, u0, u1, door):
    """An end of the side, with its door in the bay that door names."""
    q, w, found = side.panel(u0, u1, .2), (u1-u0)/3, []
    for k in range(3):
        c = u0+(k+.5)*w
        if k == door:
            q.door(c, "iron")
            found.append(c)
        else:
            q.low(c)
        q.upper(c)
        if k == 1:
            q.lunette(c)
            q.venetian(c, 2.75, False, "ionic")
            q.flutes(c-1.4, c+1.4)
            q.balcony(c-1.6, c+1.6, .45)
            continue
        q.attic(c)
        q.roundel(c, 9.0, .5)
        if not side.far:                                # the plain sunk panel below it
            q.relief("shade", s.box(c-.62, 5.7, c+.62, 8.1).difference(s.box(c-.56, 5.76, c+.56, 8.04)), .012, .012, "none")
    q.finish(TOP+.15)
    return found


def middle(side, u0, u1):
    q, c = side.panel(u0, u1, .25), (u0+u1)/2
    for x in (-6.7, -4.15, 4.15, 6.7):
        q.low(c+x)
        q.tall(c+x)
        q.upper(c+x)
    q.venetian(c, 4.6)
    for x, colour in ((-1.35, "door"), (1.35, "door")):
        q.door(c+x, colour)
    for x in (-5.4, -1.45, 0, 1.45, 5.4):               # round windows in place of the top floor
        q.roundel(c+x, 13.9, .4, True)
    q.flutes(u0+.3, u1-.3)
    q.balcony(u0+.2, u1-.2)
    q.finish(TOP+.3)
    return [c-1.35, c+1.35]


def flank(side, u):
    """The brick wall at the west end, with its windows and the blind ones between them, from a photo."""
    f = Front(side.m, side.plan(u, 0), side.plan(u, 1), side.plan(u-9, 0))
    for v, rows in ((1.9, ((1.2, 3.3), (5.4, 8.6), (10.3, 11.9), (13.4, 14.7))), (5.3, ((1.2, 3.3),)), (8.8, ((1.2, 3.3), (5.4, 8.2), (9.9, 11.4))), (11.9, ((1.2, 3.3), (5.4, 8.2), (9.9, 11.4)))):
        for lo, hi in rows:
            q = s.box(v-.55, lo, v+.55, hi)
            if side.far:
                f.relief("glass", q, .04, .04, "none")
                continue
            f.relief("white", q.buffer(.08, join_style="mitre"), .02, .02, "none")
            f.window(q, .03, 3, 4, .04, .06, wood="white")
    if not side.far:
        for lo, hi in ((5.8, 8.0), (10.3, 11.8), (13.3, 14.4)):
            f.relief("shade", s.box(4.75, lo, 5.85, hi), .02, .02, "none")
        f.box("white", 0, 14.8, 4.55, 4.75, 0, .08, (4,))


def build(far):
    side = Side((529187.7-ORIGIN[0], 182064.2-ORIGIN[1]), (-.8171, -.5765), (.5765, -.8171), far, (0xC3BDB1, False, 0x9E988C), 0x7E2A2A, GROUND)
    doors = end(side, 0, 8, 2) + six(side, 8, 24) + middle(side, 24, 40) + six(side, 40, 56) + end(side, 56, 63.97, 0)
    side.street(0, 63.97, sorted(doors))
    side.roof(0, 63.97, RIDGES + [(13.3, 14.9)])
    for u in (.45, 8, 16, 24, 32, 40, 48, 56, 63.5):
        for v in (3.4, 9.6):
            side.stack(u, v, 17.9 if v < 5 else 17.4)
    flank(side, 63.97)
    rear(side, BLOCKS)
    return side


if __name__ == "__main__":
    here = Path(__file__)
    build(False).save(here.with_suffix(".glb"))
    build(True).save(here.with_name(here.stem + "-far.glb"))
