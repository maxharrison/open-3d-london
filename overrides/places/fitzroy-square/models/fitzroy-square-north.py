"""The north side of Fitzroy Square, 1827 to 1835: stuccoed houses, three of them with a steep roof, and a taller front of grey stone
from the 20th century that belongs to a hospital. terrace.py draws the parts."""
from pathlib import Path

from terrace import RIDGES, TOP, Side, rear, six

ORIGIN = 529133, 182087                                 # the point of the entry
GROUND = [(0.0, 0.0), (3.0, 0.06), (6.0, 0.05), (9.0, 0.06), (12.0, 0.0), (15.0, -0.14), (18.0, -0.17), (21.0, -0.05), (24.0, -0.06), (27.0, -0.07), (30.0, -0.03), (33.0, -0.1), (36.0, -0.12), (39.0, -0.11), (42.0, 0.03), (45.0, 0.02), (48.0, -0.01), (51.0, -0.02), (54.0, 0.04), (57.0, 0.05), (60.0, 0.05), (63.0, 0.02)]
BLOCKS = [      # the low parts behind the houses
    ([(8.36, 23.78), (7.93, 14.2), (0.62, 14.2), (0.95, 24.06)], 3.8),
    ([(11.25, 14.2), (7.93, 14.2), (8.24, 20.31), (11.22, 20.33)], 3.6),
    ([(17.6, 14.2), (17.51, 28.09), (21.37, 28.1), (21.46, 14.2)], 11.7),
    ([(26.29, 23.04), (28.61, 23.03), (28.66, 14.2), (21.46, 14.2), (21.37, 28.57), (26.26, 28.57)], 7.6),
    ([(35.87, 24.18), (35.93, 14.2), (28.66, 14.2), (28.61, 24.14)], 7.8),
    ([(44.19, 28.7), (50.4, 28.57), (50.31, 26.23), (48.35, 26.31), (48.45, 18.35), (47.7, 17.72), (46.95, 17.67), (46.88, 14.7), (48.24, 14.67), (48.23, 14.2), (35.93, 14.2), (35.9, 18.95), (38.85, 19.18), (38.51, 27.29), (35.76, 27.34), (35.49, 36.3), (44.28, 35.85)], 12.6),
    ([(54.04, 18.53), (57.42, 18.61), (57.51, 14.2), (54.06, 14.2)], 8.4),
    ([(52.51, 14.2), (50.31, 14.2), (50.29, 16.38), (52.49, 16.39)], 4.6),
    ([(64.51, 14.2), (60.29, 14.2), (60.26, 18.57), (64.46, 18.51)], 9.5),
]


def house(side, u0, u1, colour, out=0., pillars=False):
    """A house with three bays. Its door is in the first bay, or it has none in the square."""
    q, w = side.panel(u0, u1, out), (u1-u0)/3
    for k in range(3):
        c = u0+(k+.5)*w
        if k == 0 and colour:
            q.door(c, colour)
        else:
            q.low(c)
        q.tall(c)
        q.upper(c)
        q.attic(c)
    if pillars and not side.far:                        # two flat Ionic columns between the bays
        for k in (1, 2):
            c = u0+k*w
            q.pilaster(q.name, c-.3, c+.3, 4.95, 11.9, .1, order="ionic")
    q.flutes(u0+.3, u1-.3, 12.2, 12.75, .62)
    q.balcony(u0+.12, u1-.12)
    q.finish()
    return [u0+w/2] if colour else []


def hospital(side, u0, a, b, u1):
    """The stone front: two parts that stand out, with windows in threes, and a narrow middle."""
    doors = []
    for x0, x1, out in ((u0, a, .7), (a, b, 0), (b, u1, .7)):
        q, c = side.panel(x0, x1, out), (x0+x1)/2
        q.name = "shade"
        for k in (-1, 0, 1):
            x = c+k*1.35
            if out == 0 and k == 0:
                q.door(x)
                doors.append(x)
            else:
                q.low(x, .45)
            for lo, hi in ((5.2, 7.2), (8.0, 9.9), (10.7, 12.3), (13.8, 15.6)):
                q.rect(x, .5 if out == 0 or k == 0 else .34, lo, hi, 2 if k else 3, 4)
        q.finish(17, cornice=.6, attic=16.3, string=7.5)
    return doors


def build(far):
    side = Side((529080-ORIGIN[0], 182107.9-ORIGIN[1]), (.82011, .57221), (-.57221, .82011), far, (0xCFC9BB, True, 0xA39D91), 0x7E2A2A, GROUND)
    doors = house(side, .03, 7.22, None, .18)
    doors += house(side, 7.22, 14.11, "iron")
    doors += house(side, 14.11, 21.54, "iron")
    doors += house(side, 21.54, 28.75, "door", pillars=True)
    doors += house(side, 28.75, 36.02, "iron", pillars=True)
    doors += hospital(side, 36.02, 40.66, 45.23, 50.39)
    doors += house(side, 50.39, 57.62, "iron") + house(side, 57.62, 64.12, "iron", .12)
    side.street(.03, 36.02, [q for q in doors if q < 36])
    side.street(50.39, 64.12, [q for q in doors if q > 50.4])
    steep = [(.4, 15), (1.5, 17.9), (3.4, 18.6), (9, 19.5), (13, 18.8), (14.2, 15.5)]
    side.roof(.03, 14.11, RIDGES + [(14.2, 15.6)], (True, False))
    side.roof(14.11, 36.02, steep)
    side.roof(36.02, 50.39, [(.4, 16.9), (1.9, 20.2), (4, 21.2), (9, 22.4), (13, 21.6), (14.2, 17)])
    side.roof(50.39, 64.12, RIDGES + [(14.2, 15.6)], (False, True))
    for a, b in ((14.11, 21.54), (21.54, 28.75), (28.75, 36.02)):
        side.dormers(a, b, 3, 15.8, 17.1)
    side.dormers(36.02, 50.39, 6, 17.6, 19.2, .95)
    for u, top in ((.5, 17.8), (7.22, 17.8), (14.11, 20.6), (21.54, 21), (28.75, 21), (36.02, 22.6), (50.39, 22.8), (57.62, 17.8), (63.7, 17.8)):
        for v in (4.2, 10):
            side.stack(u, v, top, 2.8 if top > 20 else 2.2)
    side.ring("brick", [(-1.3, 5.3), (.1, 5.3), (.1, 10.1), (-1.2, 10.1)], -3.4, 5.4, "slate")
    rear(side, BLOCKS)
    return side


if __name__ == "__main__":
    here = Path(__file__)
    build(False).save(here.with_suffix(".glb"))
    build(True).save(here.with_name(here.stem + "-far.glb"))
