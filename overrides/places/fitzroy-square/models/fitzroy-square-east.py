"""The east side of Fitzroy Square, nos 1 to 8, by Robert Adam, 1792 to 1798: houses of Portland stone that look like one palace.
Two ends with a wide window below a fan, a middle with Ionic columns, and plain houses between them. terrace.py draws the parts."""
from pathlib import Path

from terrace import RIDGES, TOP, Side, rear, six

ORIGIN = 529133, 182087                                 # the point of the entry
GROUND = [(-9.0, -0.03), (-6.0, -0.04), (-3.0, 0.03), (0.0, -0.01), (3.0, -0.17), (6.0, -0.56), (9.0, -0.19), (12.0, -0.13), (15.0, -0.03), (18.0, -0.07), (21.0, -0.14), (24.0, -0.27), (27.0, -0.51), (30.0, -0.28), (33.0, -0.43), (36.0, -0.36), (39.0, -0.59), (42.0, -0.89), (45.0, -0.81), (48.0, -0.25), (51.0, -0.01), (54.0, 0.08), (57.0, 0.02), (60.0, -0.01), (63.0, 0.2), (66.0, -0.02), (69.0, -0.3), (72.0, -0.29), (75.0, 0.07)]
BLOCKS = [      # the low parts behind the houses
    ([(-7.83, 14.38), (-4.62, 15.43), (-3.33, 15.03), (-3.28, 17.32), (0.23, 17.29), (0.18, 13.9), (-7.83, 13.9)], 5.2),
    ([(3.75, 17.25), (3.86, 25.65), (7.74, 25.61), (7.58, 13.9), (0.18, 13.9), (0.23, 17.29)], 3.0),
    ([(7.42, 13.9), (9.6, 14.72), (10.99, 14.63), (12.22, 14.04), (12.34, 16.49), (15.51, 16.46), (15.58, 13.9)], 9.5),
    ([(16.05, 13.9), (16.02, 14.11), (18.04, 14.59), (19.81, 14.59), (21.06, 14.1), (20.91, 16.82), (15.51, 16.46), (15.63, 25.64), (21.12, 25.57), (21.45, 21.5), (23.82, 21.38), (23.72, 13.9)], 6.6),
    ([(23.88, 25.54), (27.72, 25.5), (27.59, 15.48), (32.22, 15.42), (32.2, 13.9), (23.72, 13.9)], 6.2),
    ([(32.2, 13.9), (32.22, 16.03), (35.91, 15.98), (36.0, 22.16), (41.7, 22.1), (41.59, 13.9)], 16.3),
    ([(45.7, 22.05), (45.62, 15.89), (49.95, 15.85), (49.92, 13.9), (41.59, 13.9), (41.7, 22.1)], 15.6),
    ([(49.92, 13.9), (50.23, 36.49), (57.15, 36.41), (56.85, 14.89), (58.83, 14.86), (58.65, 13.9)], 6.1),
    ([(63.11, 13.9), (62.72, 40.27), (73.51, 40.49), (73.95, 13.9)], 17.5),
]


def end(side, u0, u1, door, shop):
    """An end of the side: two bays with sunk arches, and a wide window between them. door says which of them have one."""
    doors, inner = [], (u0+3.95, u1-3.95)
    for k, (a, b) in enumerate(((u0, inner[0]), (inner[1], u1))):
        q, c = side.panel(a, b, .28), (a+b)/2
        if door[k]:
            q.door(c, door[k])
            doors.append(c)
        else:
            q.low(c)
        q.tall(c, blind=True)
        q.upper(c)
        q.attic(c, .4)
        q.flutes(a+.2, b-.2)
        q.balcony(c-.9, c+.9, .4)
        q.finish(TOP+.25)
    q, c = side.panel(*inner), sum(inner)/2
    if shop:                                            # a modern shop front
        q.rect(c, 2.6, .75, 3.7, 4, 2)
    else:
        q.low(c-1.75)
        q.low(c+1.75)
    q.venetian(c, 4.9)
    for x in (-1.75, 1.75):
        q.attic(c+x)
    q.roundel(c, 13.9, .3, True)
    q.balcony(inner[0]+.4, inner[1]-.4, .45)
    q.finish()
    return doors


def middle(side, u0, u1):
    """The two houses in the middle, with four columns' width between two bays that stand out."""
    w = (u1-u0)/6
    for c in (u0+w/2, u1-w/2):
        q = side.panel(c-w/2, c+w/2, .4)
        q.low(c)
        q.tall(c, blind=True)
        q.upper(c)
        q.roundel(c, 13.9, .42, True)
        q.flutes(c-w/2+.2, c+w/2-.2)
        q.balcony(c-.85, c+.85, .4)
        q.finish(TOP+.25)
    a, b = u0+w, u1-w
    q = side.panel(a, b)
    doors = []
    for k in range(4):
        c = a+(k+.5)*w
        if k in (1, 2):
            q.door(c, ("door", "iron")[k-1])
            doors.append(c)
        else:
            q.low(c)
        q.tall(c, blind=True)
        q.upper(c)
        q.attic(c)
        q.balcony(c-w/2+.4, c+w/2-.4, .4)
    for k in (1, 2, 3):
        c = a+k*w
        q.box("stone:wall", c-.42, c+.42, 4.93, 5.85, 0, .55, (4,))
        if side.far:
            q.box("stone:wall", c-.33, c+.33, 5.85, 11.9, 0, .4, (0, 1, 4))
        else:
            q.column("stone:wall", c, 5.85, 11.9, .36, .14, "ionic", sides=12)
    q.box("stone:wall", a, b, 11.9, 12.9, 0, .5, (3, 4, 5))
    q.finish(cornice=.85)
    return doors


def build(far):
    side = Side((529150.9-ORIGIN[0], 182148.8-ORIGIN[1]), (.57355, -.81917), (.81917, .57355), far, (0xBFB9AC, False, 0x9C968A), 0x2F4C80, GROUND)
    doors = end(side, -7.83, 7.39, ("door", "iron"), True)
    doors += six(side, 7.39, 23.53)
    doors += middle(side, 23.53, 41.39)
    doors += six(side, 41.39, 58.85)
    doors += end(side, 58.85, 74.14, ("iron", None), False)
    side.street(-7.83, 74.14, doors)
    side.roof(-7.83, 74.14, RIDGES + [(13.9, 15)])
    for u in (-7.4, 0, 7.39, 15.67, 23.53, 32, 41.39, 49.73, 58.85, 66.5, 73.7):
        for v in (3.6, 10):
            side.stack(u, v, 18 if v < 5 else 17.6)
    rear(side, BLOCKS)
    return side


if __name__ == "__main__":
    here = Path(__file__)
    build(False).save(here.with_suffix(".glb"))
    build(True).save(here.with_name(here.stem + "-far.glb"))
