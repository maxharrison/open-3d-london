"""The Zig Zag Building of 2015: offices with bronze fins on folded fronts that step back towards the top, over an open arcade.

u runs along Victoria Street to the east and v to the north, in metres from E529302 N179239, turned by 12 degrees. The 1 m survey
gives the outline of the upper floors, which is folded on both long sides, and every terrace: 28.6, 36.3, 40.2, 44 and 47.9 m,
and the roof at 51.7 m. So a floor is 3.85 m high. OSM way/385880916 is smaller and folded in the same way. It is the ground
floor, and the space between the two is the arcade. The photos show the south and west side from the street: the fins, the
arcade with its round columns, and the shrubs on the lower terrace. The other sides follow them."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model
from shapes import band, block, cover, frame, lobby, p3, poly, post, quad, sheet, sides, split, tube, way

MATERIALS = {"glass": (0x59676A, 0, .08), "glass:pale": (0xA9B3B0, 0, .08), "clear": (0x9FB6B3, 0, .08), "dark": (0x2A2C2C, .1, .6),
             "bronze": (0x7C7466, .25, .5), "stone": (0xAFACA3, 0, .85), "roof": (0x7E7D78, 0, .95), "green": (0x55683A, 0, .95)}
FOOT, FLOOR = 9.4, 3.85                                     # The underside of the offices, and a floor
UPPER = [(-44, -14.6), (-16.9, -18.7), (-14, -14.8), (7.2, -17.7), (10.2, -14), (31.8, -16.8), (35, -13.4), (40.3, -12.4), (39.4, 20.3), (29, 22.5),
         (22.5, 20.4), (15.8, 21.7), (.5, 16.9), (-9.3, 18.4), (-23.2, 13.9), (-42.7, 14.1)]
GROUND = [(-41, 9.7), (-39.2, -16.9), (-17.2, -15.3), (-14, -11.2), (2.6, -11.5), (6, -8.5), (22.9, -11.4), (23.3, -8.4), (43.1, -9), (42.3, 11.8),
          (30.7, 12.2), (22.9, 15.9), (8.5, 10.7), (-5.4, 14.6), (-19.9, 8.7)]
PLANT = [(-27, 1), (6.2, -3.6), (6.2, 14.4), (-9, 15), (-20, 12), (-27, 8.5)]


def outline(z):
    """The outline of the floor that starts at the height z."""
    shape = poly(UPPER)
    cut = lambda points: shape.intersection(poly(points))
    if z > 28:
        shape = cut([(-38.4, -99), (99, -99), (99, 99), (-38.4, 99)])
    if z > 36:                                              # The terrace with the shrubs lies above the street
        shape = cut([(-99, 4.5), (5.8, -10.4), (5.8, -99), (99, -99), (99, 99), (-99, 99)])
    if z > 40:
        shape = cut([(6.2, -99), (99, -99), (99, 99), (6.2, 99)])
    if z > 43:
        shape = cut([(-99, -99), (37.4, -99), (37.4, 18), (-99, 18)])
    if z > 47:
        shape = cut([(-99, -11.4), (34.8, -11.4), (34.8, 17), (-99, 17)])
    return shape


def storey(m, far, shape, z, k, rng):
    """A floor: a bronze edge, dark glass, and fins in front of it. The fins move by half a step from floor to floor."""
    top = z + FLOOR
    for a, b, n in sides(shape):
        length = np.linalg.norm(b - a)
        along = (b - a) / length
        ends = abs(n[0]) > .85                              # The short sides have wide panes and few fins
        sheet(m, "glass", a, b, n, z, top)
        if far:
            sheet(m, "bronze", a, b, n, z - .3, z + .45, .2)
            step = 7 if ends else 4.4
            for p in split(a, b, step)[:-1] if length > 4 else ():
                post(m, "bronze", p + along * step * (.25 + .5 * (k % 2)), n, z + .45, top - .3, 1.45, .2, .2)
            continue
        band(m, "bronze", a, b, n, z - .3, z + .45, 0, .5)
        pitch = 3 if ends else 1.45
        for p, q in zip(split(a, b, pitch), split(a, b, pitch)[1:]):
            step = np.linalg.norm(q - p)
            c = p + along * step * (.3 + .4 * (k % 2))
            post(m, "bronze", c, n, z + .45, top - .3, .42, 0, .48)
            post(m, "dark", p, n, z + .45, top - .3, .1, .05, .05)
            if rng.random() < .15:
                sheet(m, "glass:pale", p, q, n, top - rng.choice([1.2, 2.2]), top - .3, .03)


def model(far):
    frame(0, 0, 12)
    m, rng = Model(MATERIALS), np.random.default_rng(8)
    floors = [FOOT + FLOOR * k for k in range(11)]
    shapes = [outline(z) for z in floors]
    for k, (z, shape) in enumerate(zip(floors, shapes)):
        storey(m, far, shape.simplify(.3) if far else shape, z, k, rng)
        above = shapes[k + 1] if k + 1 < len(shapes) else s.Polygon()
        left = shape.difference(above.buffer(.05, join_style="mitre"))
        cover(m, "roof", left, z + FLOOR + .1)
        for a, b, n in sides(shape):                        # The edge of each terrace and of the roof
            if above.distance(s.Point((a + b) / 2)) < .3 and not above.is_empty:
                continue
            band(m, "bronze", a, b, n, z + FLOOR - .3, z + FLOOR + .5, 0, .2 if far else .5)
            if far:
                continue
            sheet(m, "bronze", a, b, -n, z + FLOOR + .1, z + FLOOR + .5)
            for sign in (1, -1):
                quad(m, "clear", *(p3(p - n * .3, h) for p, h in ((a, z + FLOOR + .1), (b, z + FLOOR + .1), (b, z + FLOOR + 1.3), (a, z + FLOOR + 1.3))), way(n) * sign)
    # The machines on the lower roof, and the shrubs on the terrace above the street.
    block(m, "bronze", poly(PLANT), FOOT + FLOOR * 8, 43.4, "roof")
    level = FOOT + FLOOR * 7
    if far:
        block(m, "green", s.LineString([(-35, -13.6), (-18, -16)]).buffer(.9, cap_style="flat"), level, level + 1.3, "green")
        block(m, "green", s.LineString([(-12, -13.2), (4, -15.2)]).buffer(.9, cap_style="flat"), level, level + 1.3, "green")
    else:
        for line in ([(-37, -13.4), (-18, -16.2)], [(-12.5, -13), (4.5, -15.3)]):
            line = s.LineString(line)
            for t in np.arange(.6, line.length, 1.7):
                q = line.interpolate(t)
                block(m, "green", s.Point(q.x, q.y + rng.uniform(-.4, .5)).buffer(rng.uniform(.6, 1.2), quad_segs=1), level, level + rng.uniform(.9, 2.2), "green")

    # The arcade: the shops stand back under the offices, on round columns.
    whole = shapes[0]
    ground = poly(GROUND).intersection(whole.buffer(-1.3, join_style="mitre"))
    ground = max(s.get_parts(ground), key=lambda p: p.area).simplify(.2)
    lobby(m, far, ground, FOOT, 2.4, doors=4)
    if not far:
        for a, b, n in sides(ground):                       # The floor between the shops and the first offices
            band(m, "bronze", a, b, n, 5, 5.6, 0, .25)
    cover(m, "stone", whole.difference(ground.buffer(-.1)), FOOT - .3, False)
    for a, b, n in sides(whole):
        sheet(m, "stone", a, b, n, FOOT - .3, FOOT)
    line = whole.buffer(-1, join_style="mitre").simplify(1.2).exterior
    count = round(line.length / 8.6)
    for k in range(count):
        q = line.interpolate((k + .4) * line.length / count)
        # None in the shops or close to them, and none in the north, where a service road runs under the offices.
        if ground.distance(q) > 1 and q.y < 9:
            tube(m, "stone", p3((q.x, q.y), -3), p3((q.x, q.y), FOOT - .3), .9, 4 if far else 12)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    model(False).save(here.with_suffix(".glb"))
    model(True).save(here.with_name(here.stem + "-far.glb"))
