"""123 Victoria Street, the granite and glass offices of 1975: long low wings of square bays that step in and out, and a tower
that gets narrower in the same steps.

u runs along Victoria Street to the east and v to the north, in metres from E529322 N179189, turned by 14.7 degrees. OSM
way/118705197 and its parts give the plan and the number of floors. The 1 m survey fits them with 5.3 m for the ground floor and
3.5 m for the others, and gives the floors of the east wing, which has no parts. A photo of 2025 shows the west end and the
tower: bands of dark glass between granite, sloping granite edges, and open columns along the street. The south is not in any
photo without scaffolding and follows the north. Thirleby Road runs through the building and stays open."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model
from shapes import UP, band, block, cover, frame, lobby, p3, poly, post, quad, sheet, sides, split, way

MATERIALS = {"glass": (0x53646C, 0, .08), "glass:pale": (0xA9B5B6, 0, .08), "clear": (0x9FB6B3, 0, .08), "dark": (0x2B2E30, .1, .6),
             "granite": (0x827E77, 0, .85), "edge": (0xA39E94, 0, .85), "roof": (0x77766F, 0, .95)}
GROUND, FLOOR, BAY = 5.3, 3.5, 5.6
OUTLINE = [(-109, 17.4), (-109, 11.7), (-107.1, 11.7), (-107.1, 6.4), (-105.3, 6.4), (-105.3, .6), (-103.5, .6), (-103.5, -8.9), (-91.8, -8.9),
           (-91.8, -5.6), (-85.7, -5.6), (-85.7, -1.6), (-80.6, -1.6), (-80.6, 2), (-75.5, 2), (-75.5, 4.5), (-38.3, 4.5), (-38.3, 2.3), (-33.2, 2.3),
           (-33.2, .6), (-28.1, .6), (-28.1, -1.8), (-22.1, -1.8), (-22.1, -3.3), (-16.5, -3.3), (-16.5, -5.2), (-11, -5.2), (-11, -7.2), (-5, -7.2),
           (-5, -8.8), (0, -8.8), (0, -10.9), (5.2, -10.9), (5.2, -11.8), (23.1, -11.8), (23.1, -14.3), (27.4, -16.5), (33, -16.5), (33, -20.2),
           (38.6, -20.2), (38.6, -22), (44.2, -22), (44.2, -23.8), (49.9, -23.8), (49.9, -25.7), (55, -25.7), (55, -27.5), (60.7, -27.5), (60.7, -29.1),
           (80.5, -29.1), (80.5, .8), (77.7, .8), (77.7, 6.6), (34.1, 6.6), (34.1, 11.9), (28.6, 11.9), (28.6, 17.4)]
# Corners of boxes, and up to which floor each of them goes. The first ones are in the west, the last ones make the tower.
BOXES = [(-99.6, 4.9, -82.2, 10.7, 5), (-94.3, -4.6, -88.6, 10.7, 6), (-88.6, -.7, -82.2, 10.7, 6), (-87.9, 4, -82.2, 10.6, 7), (-46.1, 4.5, -40.8, 10.1, 5),
         (-22.8, 7.4, -1, 13.5, 5), (-11.8, 4.4, -1, 17.3, 5), (-7.1, -.6, -1, 17.3, 5),
         (34, -5.7, 77.7, 6.6, 6), (34, -5.7, 61, 6.6, 7), (65.5, -29.1, 80.5, .8, 6), (68, -24, 77.7, -13, 7), (33.1, -6.4, 38.5, 3.7, 9),
         (-1.1, 10.9, 5.2, 17.2, 7), (-1.1, 5.2, 5.2, 10.9, 9), (5.2, 10.9, 11.5, 17.2, 9),
         (-1.1, -.9, 33.1, 5.2, 12), (6.1, -6.4, 32.1, 9.1, 12), (11.1, -11.8, 27, 9.1, 12), (5.2, 5.2, 21.6, 14.7, 12), (23.1, -14.3, 27, -11, 12),
         (9.9, -4, 30.8, 6.2, 13), (16.3, -8.9, 30.8, 5.2, 13), (15.2, 5.2, 19.5, 11.6, 13), (16.3, -8.9, 30.8, 5.2, 14)]
ROAD = (-60.8, -52)                                         # Thirleby Road, along u
SHOPS = 14.2                                                # The shop fronts behind the columns, along v
SLOPE = .95                                                 # Width and height of the sloping edges


def floor_shape(k):
    """The plan of floor k, with the ground floor as number 1."""
    if k <= 4:
        return poly(OUTLINE)
    shape = s.union_all([s.box(*box[:4]) for box in BOXES if box[4] >= k])
    return shape.buffer(.25, join_style="mitre").buffer(-.25, join_style="mitre").intersection(poly(OUTLINE)).simplify(.05)


def corners(shape):
    """Each side with its ends, the way it looks, and the same ends moved in by the width of the slope."""
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon" or part.area < 1:
            continue
        for ring in [s.geometry.polygon.orient(part).exterior, *s.geometry.polygon.orient(part).interiors]:
            c = np.asarray(ring.coords)[:-1]
            t = np.roll(c, -1, axis=0) - c
            n = np.c_[t[:, 1], -t[:, 0]] / np.linalg.norm(t, axis=1)[:, None]
            last = np.roll(n, 1, axis=0)
            moved = c - (n + last) / (1 + (n * last).sum(1))[:, None] * SLOPE
            for i in range(len(c)):
                j = (i + 1) % len(c)
                yield c[i], c[j], n[i], moved[i], moved[j]


def storey(m, far, shape, above, z, top, rng, new):
    for a, b, n, p, q in corners(shape):
        middle, length = (a + b) / 2, np.linalg.norm(b - a)
        if far:
            if new:                                         # Equal floors above each other share one wall
                sheet(m, "glass", a, b, n, z, new)
            if length > 5:
                sheet(m, "granite", a, b, n, z - .45, z + 1.2, .06)
        else:
            sheet(m, "glass", a, b, n, z, top, -.35)
            band(m, "granite", a, b, n, z - .45, z + .75, -.35, 0)
            posts = split(a, b, BAY)
            for x in posts:
                post(m, "granite", x, n, z, top, .7, -.35, 0)
            for x, y in zip(posts, posts[1:]):
                for w in split(x, y, 1.4)[1:-1]:
                    post(m, "dark", w, n, z, top, .1, -.3, -.3)
                if rng.random() < .22:
                    sheet(m, "glass:pale", x, y, n, top - rng.choice([.9, 1.6]), top, -.32)
        if not above.is_empty and above.distance(s.Point(middle)) < .3:
            continue
        # The sloping edge of the roof, with the wall below it.
        if length > 5 or not far:
            sheet(m, "granite", a, b, n, top - .45, top, .06 if far else 0)
        if length > (1.5 if far else .3):
            quad(m, "edge", p3(a, top), p3(b, top), p3(q, top + SLOPE), p3(p, top + SLOPE), way(n) + 3 * UP)
        if not far:
            sheet(m, "edge", p, q, -n, top, top + SLOPE)


def model(far):
    frame(0, 0, 14.7)
    m, rng = Model(MATERIALS), np.random.default_rng(11)
    shapes = {k: floor_shape(k) for k in range(2, 16)}
    height = lambda k: GROUND + FLOOR * (k - 1)             # The top of floor k
    for k in range(2, 15):
        shape, above = shapes[k], shapes.get(k + 1, s.Polygon())
        last = k
        while last < 14 and shapes[last + 1].equals_exact(shape, .01):
            last += 1
        first = k == 2 or not shapes[k - 1].equals_exact(shape, .01)
        storey(m, far, shape, above, height(k - 1), height(k), rng, height(last) if first else 0)
        cover(m, "roof", shape.difference(above.buffer(.05, join_style="mitre")), height(k) + .1)
    block(m, "edge", s.box(19, -5, 28, 2), height(14), height(14) + 1.8, "roof")

    # The ground floor: shops behind columns on Victoria Street, and the road between the two halves.
    whole = poly(OUTLINE)
    ground = whole.difference(s.box(-120, SHOPS, 28.7, 30)).difference(s.box(ROAD[0], -20, ROAD[1], 30))
    lobby(m, far, ground, GROUND, 2.8, doors=6)
    cover(m, "granite", whole.difference(ground if far else ground.buffer(-.05)), GROUND - .4, False)
    for a, b, n in sides(whole):
        if not far or np.linalg.norm(b - a) > 6:
            sheet(m, "granite", a, b, n, GROUND - .45, GROUND, .05)
        for x in split(a, b, BAY)[:-1] if n[1] < .5 and not far else ():
            post(m, "granite", x, n, -3, GROUND, .8, 0, .06)
    for x in split(np.array([-109, 0]), np.array([28.6, 0]), BAY):
        if ROAD[0] - .5 < x[0] < ROAD[1] + .5:
            continue
        x = np.clip(x[0], -108.5, 28.1)
        shape = poly([(x - .45, 17.35), (x, 16.4), (x + .45, 17.35)]) if far else s.box(x - .4, 16.4, x + .4, 17.35)
        for a, b, n in sides(shape):
            sheet(m, "granite", a, b, n, -3, GROUND - .4)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    model(False).save(here.with_suffix(".glb"))
    model(True).save(here.with_name(here.stem + "-far.glb"))
