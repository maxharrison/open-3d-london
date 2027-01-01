"""The west side of Fitzroy Square, nos 20 to 32, 1832 to 1835: twelve stuccoed houses with one long front, and Ionic columns in the
middle. terrace.py draws the parts. All floors are a little lower than on the other sides, as the survey shows."""
from pathlib import Path

from terrace import RIDGES, TOP, Side, rear, six

ORIGIN = 529133, 182087                                 # the point of the entry
GROUND = [(0.0, -0.09), (3.0, -0.05), (6.0, 0.07), (9.0, 0.16), (12.0, 0.16), (15.0, 0.14), (18.0, 0.14), (21.0, 0.16), (24.0, 0.15), (27.0, 0.12), (30.0, -0.02), (33.0, -0.2), (36.0, -0.1), (39.0, 0.05), (42.0, 0.1), (45.0, 0.11), (48.0, 0.06), (51.0, -0.17), (54.0, -0.12), (57.0, 0.02), (60.0, 0.0), (63.0, -0.17), (66.0, -0.46), (69.0, -0.48), (72.0, -0.4), (75.0, -0.11), (78.0, 0.06), (81.0, 0.08)]
BLOCKS = [      # the low parts behind the houses
    ([(-0.24, 11.6), (-0.35, 18.12), (7.38, 18.21), (7.35, 11.6)], 5.0),
    ([(7.38, 18.21), (14.26, 18.04), (14.2, 11.6), (7.35, 11.6)], 6.4),
    ([(14.26, 18.04), (20.9, 17.89), (20.73, 11.6), (14.2, 11.6)], 6.6),
    ([(20.9, 17.89), (27.76, 17.86), (27.66, 11.6), (20.73, 11.6)], 7.0),
    ([(27.76, 17.86), (33.88, 17.86), (33.8, 11.6), (27.66, 11.6)], 3.2),
    ([(33.88, 17.86), (40.63, 17.81), (40.56, 11.6), (33.8, 11.6)], 3.3),
    ([(40.63, 17.81), (47.33, 17.78), (47.28, 11.6), (40.56, 11.6)], 4.5),
    ([(47.33, 17.78), (53.54, 17.73), (53.49, 11.6), (47.28, 11.6)], 4.6),
    ([(59.88, 11.6), (53.49, 11.6), (53.54, 17.73), (60.11, 17.63)], 3.6),
    ([(59.99, 16.49), (61.46, 16.54), (61.52, 17.59), (66.71, 17.62), (66.65, 11.6), (59.88, 11.6)], 3.0),
    ([(66.71, 17.62), (73.08, 17.65), (73.0, 11.6), (66.65, 11.6)], 5.0),
    ([(73.08, 17.65), (79.91, 17.99), (79.83, 11.6), (73.0, 11.6)], 5.0),
]


LOW = .945                                              # the parapet stands 14.5 m high in place of 15.3 m


def house(side, u0, u1, colour, out=0.):
    """A house with three bays and its door in the first one."""
    q, w = side.panel(u0, u1, out), (u1-u0)/3
    for k in range(3):
        c = u0+(k+.5)*w
        if k == 0:
            q.door(c, colour, .68)
        else:
            q.low(c, .52)
        q.tall(c, .5)
        q.upper(c, .5)
        q.attic(c, .5)
    q.balcony(u0+(0 if not out else .15), u1-(0 if not out else .15))
    q.finish()
    return [u0+w/2]


def middle(side, u0, u1):
    """Five bays between four columns, and a bay with windows in threes on both sides."""
    wide, doors = 3.35, []
    for a, b, first in ((u0, u0+wide, True), (u1-wide, u1, False)):
        q, c = side.panel(a, b, .3), (a+b)/2
        q.low(c, .8)
        for lo, hi, n in ((5.0, 8.12, 6), (9.95, 11.25, 4), (13.42, 14.3, 2)):
            for x, half, cols in ((-1, .24, 1), (0, .5, 3), (1, .24, 1)):
                q.rect(c+x*.92, half, lo, hi, cols, n)
        if not side.far:
            for x in (a+.3, b-.3):
                q.pilaster(q.name, x-.26, x+.26, 4.95*LOW, 11.9*LOW, .1, order="ionic")
        q.balcony(a+.1, b-.1, .5)
        q.finish(TOP+.2)
    a, b = u0+wide, u1-wide
    q, w = side.panel(a, b), (b-a)/5
    for k in range(5):
        c = a+(k+.5)*w
        if k in (0, 3):
            q.door(c, "iron", .68)
            doors.append(c)
        else:
            q.low(c, .52)
        q.tall(c, .5)
        q.upper(c, .5)
        q.attic(c, .5)
    for k in range(1, 5):
        c = a+k*w
        q.box(q.name, c-.36, c+.36, 4.93*LOW, 5.6*LOW, 0, .5, (4,))
        if side.far:
            q.box(q.name, c-.28, c+.28, 5.6*LOW, 11.9*LOW, 0, .38, (0, 1, 4))
        else:
            q.column(q.name, c, 5.6*LOW, 11.9*LOW, .3, .16, "ionic", sides=12)
    q.box(q.name, a, b, 11.9*LOW, 12.9*LOW, 0, .45, (3, 4, 5))
    q.balcony(a+.1, b-.1, .75)
    q.finish(cornice=.8)
    return doors


def build(far):
    side = Side((529116.5-ORIGIN[0], 182030.4-ORIGIN[1]), (-.57481, .81829), (-.81829, -.57481), far, (0xCDBFA6, True, 0xA2967F), 0x2E4636, GROUND, LOW)
    edges = [7.3, 14.1, 20.42, 27.48, 33.64]
    doors = house(side, 0, 7.3, "door", .15)
    for k, (a, b) in enumerate(zip(edges, edges[1:])):
        doors += house(side, a, b, "door" if k == 2 else "iron")
    doors += middle(side, 33.64, 53.4)
    for a, b in zip([53.4, 59.62, 66.54], [59.62, 66.54, 72.87]):
        doors += house(side, a, b, "iron")
    doors += house(side, 72.87, 79.67, "iron", .15)
    side.street(0, 79.67, doors)
    side.roof(0, 79.67, [(.4, 14.1), (3.2, 15.5), (5.4, 14.3), (8, 15.5), (11.6, 14.2)])
    for u in (.45, 7.3, 14.1, 20.42, 27.48, 33.64, 40.42, 47.18, 53.4, 59.62, 66.54, 72.87, 79.2):
        for v in (3.4, 8):
            side.stack(u, v, 16.9 if v < 5 else 16.6, 2)
    rear(side, BLOCKS)
    return side


if __name__ == "__main__":
    here = Path(__file__)
    build(False).save(here.with_suffix(".glb"))
    build(True).save(here.with_name(here.stem + "-far.glb"))
