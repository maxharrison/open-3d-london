"""Cardinal Place: the two glass buildings of 2005 on Victoria Street under one curved roof, Cathedral Walk between them, and the
glass canopy over the square behind.

u runs along Victoria Street to the east and v to the north, in metres from the sharp point at the corner of Bressenden Place.
The west building is symmetrical about its own axis. There w runs from the point into the building and q across, to the north.
OSM ways 107063631 and 107063630 give the outlines. The 1 m survey gives the roof: its height depends only on w in the west and
only on u in the east. It also gives every terrace, at 25.1, 29, 33 and 37 m, so a floor is 3.96 m high. The photos give the
rest: the steps of the west building, the shops, the fins, the bridges and the tubes of the canopy."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

MATERIALS = {"glass": (0x9CB4B0, 0, .08), "glass:pale": (0xB9CCCC, 0, .08), "clear": (0x9FB6B3, 0, .08), "dark": (0x2D3235, .1, .6),
             "steel": (0x878E92, .25, .45), "white": (0xC9CCCB, 0, .5), "panel": (0x66696B, .1, .5), "terrace": (0x8E8A81, 0, .9)}
TIP = np.array([-52.52, -91.38])                            # The point, from the origin E529165 N179266
STREET, AXIS = np.radians(15), np.radians(25.3)             # Victoria Street, and the axis of the west building from it
BASE = -2.6
SHOPS, OFFICES, FLOOR = 5.3, 13.2, 3.96                     # Top of the shops, start of the offices
FLOORS = [0, SHOPS, 9.25, *[OFFICES + FLOOR * k for k in range(10)]]
RIB = .38                                                   # Half the width of the west roof for each metre from the point
STEPS = [13.5, 18.6, 23.9, 29.5, 35.3]                      # Where the offices of the west building start, floor by floor
BACK = 58.6                                                 # Its wall on Cathedral Walk
GAP = (19.5, 24.6)                                          # The open terrace in the slope above the entrance
# The roof. The first four rows are a fair curve down to the ground, where the survey looks through the glass.
WEST = np.array([(0, 0), (2, 3.7), (4, 7), (8, 13), (12, 17.7), (16, 21.3), (20, 24.4), (24, 27.4), (28, 30.4), (32, 33.3), (36, 35.7), (40, 37.8),
                 (44, 39.8), (48, 41.4), (52, 42.9), (56, 44.1), (60, 45), (66, 46)])
EAST = np.array([(50, 45.2), (60, 46.2), (66, 46.6), (72, 47), (78, 47.2), (87, 47.4), (93, 47.3), (99, 47), (105, 46.3), (111, 45.2),
                 (117, 43.8), (123, 42.1), (126, 41), (129, 39.9), (132, 38.8), (135, 37.5), (138, 35.8), (141.6, 33.2)])
SOUTH = 6                                                   # The south edge of the east roof
NORTH_EDGE = [(54.6, 60.4), (58, 62.8), (66, 66.8), (74, 69.2), (82, 71.6), (90, 74), (98, 75.4), (110, 75.9), (141.6, 75.4)]
# The outline of the east building, from OSM.
OUTLINE = [(53.5, 63.5), (53.2, 60.3), (54.1, 57.3), (67.9, 12.5), (70.1, 5.2), (72.7, 1.3), (74.8, -.1), (90.5, -.4), (109.8, -1.7), (120.1, -2.5),
           (137.5, -4.4), (140.8, -4.2), (140.9, 69.8), (140.9, 79.5), (119.2, 81.4), (91.1, 79.7), (80.2, 77), (58.4, 68.4)]
# Terraces of the east building: from u, to u, and the height, on the south and on the north side.
TERRACES_S = [(60, 82, 33), (82, 111.4, 29.04), (111.4, 150, 25.08)]
TERRACES_N = [(40, 91, 33), (91, 112, 36.96), (112, 150, 29.04)]
SLOTS = [(83, 92.5, -9, 1.2), (111.4, 120.5, -9, -.6), (83, 91, 74, 99)]     # Plain glass between the blocks, set back
CANOPY = 10.15                                              # The glass roof behind, from the survey
# Its edge from the survey, round Portland House and up to the shops north of it.
CANOPY_EDGE = [(15.3, 18.8), (10.5, 24.3), (7.2, 29), (4.5, 33.5), (2.6, 38), (3.5, 102), (5, 106.5), (8.5, 111.5), (13, 115), (21, 114.7),
               (26.6, 115.4), (37, 85), (40, 81.6), (44.4, 80.6), (57.9, 81.6), (69.2, 85), (69.6, 79), (65.5, 72)]
TOWER = [(-14.98, 25.45), (-13.44, 6.19), (-9.9, -13.27), (-2.0, -36.5), (15.42, -31.3), (13.5, -10.95), (7.6, 10.41), (-.6, 28.2)]   # Portland House, from its own origin
COLUMNS = [(14.5, 24.5), (9, 32), (29.5, 44), (30, 57), (30.5, 70), (31, 84), (43.5, 57), (47.5, 71), (60.5, 76.5), (27.5, 101), (8.5, 107.5), (20.5, 109.5)]
UP, DOWN = np.array([0., 1, 0]), np.array([0., -1, 0])
CU, SU, CA, SA = np.cos(STREET), np.sin(STREET), np.cos(AXIS), np.sin(AXIS)


def p3(p, z):
    u, v = p
    return np.array([TIP[0] + u * CU - v * SU, z, -(TIP[1] + u * SU + v * CU)])


def wq(w, q):
    """A place in the west building, as (u, v)."""
    return np.array([w * CA - q * SA, w * SA + q * CA])


def back(p):
    return p[0] * CA + p[1] * SA, -p[0] * SA + p[1] * CA


def west_roof(p):
    return float(np.interp(back(p)[0], *WEST.T))


def east_roof(p):
    return float(np.interp(p[0], *EAST.T))


def way(n):
    return p3(n, 0) - p3((0, 0), 0)


def quad(m, name, a, b, c, d, out):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), out) > 0 else f[:, ::-1])


def cover(m, name, shape, z, up=True):
    """A flat shape in (u, v), at one height or at a height that depends on the place."""
    z = z if callable(z) else (lambda p, z=z: z)
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > .01:
            t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(part))]
            t = np.array([[p3(p, z(p)) for p in q] for q in t])
            m.add(name, t if up else t[:, ::-1])


def sides(shape):
    """The straight pieces of an outline, each with its ends and the way it looks. The inside is on the left."""
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon":
            continue
        part = s.geometry.polygon.orient(part)
        for ring in [part.exterior, *part.interiors]:
            c = np.asarray(ring.coords)
            for a, b in zip(c, c[1:]):
                length = np.linalg.norm(b - a)
                if length > .02:
                    yield a, b, np.array([b[1] - a[1], a[0] - b[0]]) / length


def sheet(m, name, a, b, n, z0, z1, d=0, roof=None, piece=3):
    """An upright face from a to b, d in front of the wall. It stops at the roof."""
    a, b = a + n * d, b + n * d
    k = 1 if roof is None else max(1, int(np.ceil(np.linalg.norm(b - a) / piece)))
    for t0, t1 in zip(np.arange(k) / k, np.arange(1, k + 1) / k):
        p, q = a + (b - a) * t0, a + (b - a) * t1
        h, j = (z1, z1) if roof is None else (min(z1, roof(p)), min(z1, roof(q)))
        if max(h, j) - z0 < .05:
            continue
        if min(h, j) < z0:                                  # The roof cuts the floor line here
            cut = p + (q - p) * (z0 - h) / (j - h)
            p, q, h, j = (cut, q, z0, j) if h < j else (p, cut, h, z0)
        quad(m, name, p3(p, z0), p3(q, z0), p3(q, j), p3(p, h), way(n))


def band(m, name, a, b, n, z0, z1, d0, d1, roof=None):
    """A bar along a wall, with its top and its underside."""
    if roof and min(roof(a), roof(b)) < z1:
        return
    sheet(m, name, a, b, n, z0, z1, d1)
    for z, out in ((z1, UP), (z0, DOWN)):
        quad(m, name, p3(a + n * d0, z), p3(b + n * d0, z), p3(b + n * d1, z), p3(a + n * d1, z), out)


def post(m, name, p, n, z0, z1, width, d0, d1):
    """An upright bar on a wall. Without a depth it is only its face."""
    t = np.array([-n[1], n[0]]) * width / 2
    quad(m, name, p3(p - t + n * d1, z0), p3(p + t + n * d1, z0), p3(p + t + n * d1, z1), p3(p - t + n * d1, z1), way(n))
    if d1 - d0 > .05:
        for sign in (-1, 1):
            quad(m, name, p3(p + sign * t + n * d0, z0), p3(p + sign * t + n * d1, z0), p3(p + sign * t + n * d1, z1), p3(p + sign * t + n * d0, z1), way(sign * t))


def block(m, name, shape, z0, z1, top=None, under=None):
    for a, b, n in sides(shape):
        sheet(m, name, a, b, n, z0, z1)
    cover(m, top or name, shape, z1)
    if under:
        cover(m, under, shape, z0, False)


def tube(m, name, a, b, thick, n=6):
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    side = np.cross(along, UP if abs(along[1]) < .9 else [1, 0, 0])
    side /= np.linalg.norm(side)
    up = np.cross(side, along)
    turn = np.arange(n) * 2 * np.pi / n
    ring = thick / 2 * (np.cos(turn)[:, None] * side + np.sin(turn)[:, None] * up)
    r = np.roll(ring, -1, axis=0)
    m.add(name, np.concatenate([np.stack([a + ring, a + r, b + r], 1), np.stack([a + ring, b + r, b + ring], 1)])[:, ::-1])


def poly(points):
    return s.Polygon(points).buffer(0)


def rounded(shape, r):
    return shape.buffer(-r, join_style="mitre").buffer(r, quad_segs=5)


# The outlines, floor by floor

def west_shape():
    corner = lambda sign: [wq(*p) for p in ((0, 0), (BACK, sign * BACK * (.449 if sign < 0 else .47)))]
    (a, b), (_, c) = corner(-1), corner(1)
    full = poly([a, b, c])
    return rounded(full, 4.5).union(full.intersection(poly([wq(-1, -30), wq(40, -30), wq(40, 30), wq(-1, 30)])))


def west_floor(shape, k):
    """The west building at floor k: the hall under the roof, and the offices from their first step on."""
    hall = poly([wq(.4, 0), wq(BACK - 1.6, -RIB * (BACK - 1.6) + .35), wq(BACK - 1.6, RIB * (BACK - 1.6) - .35)])
    if k >= 8:
        return hall
    start = STEPS[max(0, k - 3)]
    offices = shape.intersection(poly([wq(start, -40), wq(70, -40), wq(70, 40), wq(start, 40)]))
    return hall.union(offices.buffer(-.8, join_style="mitre") if k < 3 else offices)


def east_floor(shape, k, z1, roof):
    open_air = [s.box(u0, -9, u1, SOUTH + 1) for u0, u1, z in TERRACES_S if z < z1 - .1]
    open_air += [s.box(u0, 55, u1, 99).difference(roof.buffer(-.6)) for u0, u1, z in TERRACES_N if z < z1 - .1]
    # Cathedral Walk and the east street have no terraces.
    keep = poly([(69.5, 7), (60, 7), (51, 58.5), (56, 58.5)])
    out = shape.difference(s.union_all(open_air).difference(keep)) if open_air else shape
    if k < 3:
        out = out.buffer(-.8, join_style="mitre")
    return out.difference(s.union_all([s.box(a, c, b, d).difference(roof.buffer(-.7)) if c > 50 else s.box(a, c, b, d) for a, b, c, d in SLOTS]))


# The walls

def facade(m, far, floors, k, roof, rng, kind):
    """The glass of one floor, with its bars."""
    shape, z0, z1, run = floors[k], FLOORS[k], FLOORS[k + 1], 0
    for a, b, n in sides(shape):
        middle, length = (a + b) / 2, np.linalg.norm(b - a)
        look = kind(middle, n, k)
        first = np.ceil(run / 1.5) * 1.5 - run
        run += length
        limit = roof if roof and min(roof(a), roof(b)) < z1 + .2 else None
        if far:
            # Equal floors above each other share one wall. The bars stay where they are long enough to see from afar.
            last = k
            while last + 1 < len(floors) and floors[last + 1].equals_exact(shape, .01):
                last += 1
            z1 = FLOORS[last + 1]
            limit = roof if roof and min(roof(a), roof(b)) < z1 + .2 else None
            if not (k and floors[k - 1].equals_exact(shape, .01)):
                sheet(m, "glass:pale" if look == "pale" else "glass", a, b, n, z0 if k else BASE, z1, 0, limit, 16)
            if look != "hall" and k and length > 6.5 and min(roof(a), roof(b)) > z0 + .3:
                sheet(m, "steel", a, b, n, z0 - .2, z0 + .3, .12)
            elif not k and length > 6.5:
                sheet(m, "dark", a, b, n, 4.1, SHOPS, .12)
            continue
        if look == "hall" and back(middle)[0] < 19:
            sheet(m, "clear", a, b, n, 0, z1, 0, limit)
            if not k:
                sheet(m, "steel", a, b, n, BASE, .2, .05)
        elif k:
            sheet(m, "glass:pale" if look == "pale" else "glass", a, b, n, z0, z1, 0, limit)
        if k == 0:
            shops(m, a, b, n, look, rng)
            continue
        if look in ("office", "walk"):
            band(m, "steel", a, b, n, z0 - .25, z0 + .2, 0, .35 if look == "office" else .5, limit)
            sheet(m, "steel", a, b, n, z0 + .95, z0 + 1.05, .06, limit)
        elif look in ("base", "slot", "pale"):
            band(m, "steel", a, b, n, z0 - .12, z0 + .1, 0, .25, limit)
            for z in (z0 + 1.35, z0 + 2.65):
                sheet(m, "steel", a, b, n, z - .05, z + .05, .08, limit)
        else:
            for z in np.arange(np.ceil(z0 / 2.6) * 2.6, z1, 2.6):
                sheet(m, "steel", a, b, n, z - .05, z + .05, .06, limit)
        step = 3 if look in ("base", "hall", "slot") else 1.5
        for x in np.arange(first, length, 1.5):
            p = a + (b - a) * x / length
            place = round((run - length + x) / 1.5)
            top = min(z1, roof(p) if roof else 99)
            if top - z0 < .4:
                continue
            if look == "walk" and place % 2 == k % 2:
                post(m, "dark", p, n, z0 + .2, top, .3, 0, .4)
            elif place % round(step / 1.5) == 0:
                post(m, "dark" if look in ("base", "slot") else "steel", p, n, z0, top, .1, .07, .07)
            if look in ("office", "walk") and rng.random() < .22 and x + 1.4 < length and top == z1:
                q = p + (b - a) / length * 1.4
                sheet(m, "glass:pale", p + (b - a) / length * .1, q, n, z1 - rng.choice([1.2, 2.2, 3.1]), z1 - .25, .03)


def shops(m, a, b, n, look, rng):
    """The shop fronts: a low sill, tall panes, doors, and louvres under the canopy. A shallow room lies behind the glass."""
    length = np.linalg.norm(b - a)
    along = (b - a) / length
    if look == "hall":
        for z in (2.6, 5.2):
            sheet(m, "steel", a, b, n, z - .05, z + .05, .06)
        for x in np.arange(1.5, length, 3):
            post(m, "steel", a + along * x, n, 0, SHOPS, .1, .06, .06)
        return
    sheet(m, "clear", a, b, n, .25, 4)
    deep = 2.4
    sheet(m, "dark", a, b, n, BASE, 4, -deep)
    quad(m, "white", p3(a, 4), p3(b, 4), p3(b - n * deep, 4), p3(a - n * deep, 4), DOWN)
    for x in np.arange(.2, length - 1.2, 1.5):              # Shelves and pictures on the back wall
        low = rng.choice([.1, .8, 1.4])
        sheet(m, ["terrace", "white", "glass:pale", "steel"][rng.integers(4)], a + along * x, a + along * (x + rng.choice([.9, 1.3])), n, low, low + rng.choice([1.1, 1.9, 2.4]), .06 - deep)
    sheet(m, "steel", a, b, n, BASE, .25, .12)
    band(m, "steel", a, b, n, 3.95, 4.15, 0, .2)
    sheet(m, "dark", a, b, n, 4.15, SHOPS, .06)
    for z in np.arange(4.35, 5.2, .25):
        sheet(m, "steel", a, b, n, z, z + .1, .09)
    count = max(1, round(length / 3))
    for k in range(count + 1) if length > 2 else ():
        p = a + along * length * k / count
        post(m, "steel" if k % 3 == 0 else "dark", p, n, 0, 4.15, .35 if k % 3 == 0 else .1, 0, .2 if k % 3 == 0 else .08)
        if k % 3 == 1 and k < count:                        # A pair of doors in every third bay
            c = p + along * length / count / 2
            sheet(m, "glass:pale", c - along * 1.1, c + along * 1.1, n, .02, 2.5, .15)
            band(m, "steel", c - along * 1.25, c + along * 1.25, n, 2.5, 2.65, 0, .3)
            for x in (-1.2, 0, 1.2):
                post(m, "steel", c + along * x, n, 0, 2.5, .1, .0, .22)
            for x in (-.25, .25):
                post(m, "steel", c + along * x, n, .8, 1.7, .1, .1, .3)


def rail(m, a, b, n, z, back_=.35):
    a, b = a - n * back_, b - n * back_
    for sign in (1, -1):
        quad(m, "clear", p3(a, z), p3(b, z), p3(b, z + 1), p3(a, z + 1), way(n) * sign)
    band(m, "steel", a, b, n, z + 1, z + 1.1, -.05, .05)


def terraces(m, far, low, high, z, outline):
    """The floor that is left where the next storey is smaller, with a glass rail at its outer edge."""
    left = low.difference(high.buffer(.02, join_style="mitre"))
    left = s.union_all([p for p in s.get_parts(left) if p.geom_type == "Polygon" and p.area > 1.5 and p.buffer(-.3).area > .2])
    if left.is_empty:
        return
    cover(m, "terrace", left, z + .12)
    for a, b, n in sides(left):
        middle = (a + b) / 2
        if not far and low.exterior.distance(s.Point(middle)) < .05 and high.distance(s.Point(middle)) > .1 if low.geom_type == "Polygon" else False:
            sheet(m, "steel", a, b, n, z - .25, z + .2, .3)
            quad(m, "steel", p3(a, z + .2), p3(b, z + .2), p3(b + n * .3, z + .2), p3(a + n * .3, z + .2), UP)
            rail(m, a, b, n, z + .12)


def buildings(m, far, west, east, roof):
    rng = np.random.default_rng(4)
    if far:
        west, east = west.simplify(.5), east.simplify(.7)

    def west_kind(p, n, k):
        w, q = back(p)
        if w < STEPS[0] or w < BACK - 1.2 and (abs(abs(q) - RIB * w) < .5 or abs(n @ wq(1, 0)) > .9):
            return "hall" if k < 3 or w < 40 else "pale"
        return "base" if k < 3 else "walk" if w > BACK - 1.2 and k > 2 else "office"

    def east_kind(p, n, k):
        u, v = p
        if any(a - .1 <= u <= b + .1 and (v < 9 if c < 0 else v > 60) for a, b, c, d in SLOTS):
            return "slot"
        if k < 3:
            return "base"
        if east.exterior.distance(s.Point(p)) > .4:
            return "pale" if FLOORS[k] > 40.5 else "office"
        return "walk" if n[0] < -.9 and v < 60 else "office"

    for outline, top, make, kind in ((west, west_roof, west_floor, west_kind), (east, east_roof, lambda o, k: east_floor(o, k, FLOORS[k + 1], roof), east_kind)):
        under = lambda p, top=top: top(p) - .3
        floors = [make(outline, k) for k in range(len(FLOORS) - 1)]
        for k, shape in enumerate(floors):
            facade(m, far, floors, k, under, rng, kind)
            if k + 1 < len(floors) and k > 2:
                terraces(m, far, shape, floors[k + 1], FLOORS[k + 1], outline)
        # The offices stand a little in front of the storeys below them.
        cover(m, "steel", floors[3].difference(floors[2]), FLOORS[3] - .25, False)
        for a, b, n in () if far else sides(floors[3]):
            sheet(m, "steel", a, b, n, FLOORS[3] - .25, FLOORS[3], 0)
        # The canopy over the shops.
        hood = outline.buffer(.7, join_style="round", quad_segs=2).simplify(.05)
        if outline is west:
            hood = hood.intersection(poly([wq(12.5, -40), wq(70, -40), wq(70, 40), wq(12.5, 40)]))
        if far:
            hood = hood.simplify(.7)
            for a, b, n in sides(hood):
                sheet(m, "steel", a, b, n, SHOPS, SHOPS + .4)
        ring = hood.difference(floors[1].buffer(-.3))
        cover(m, "steel", ring, SHOPS + .4)
        cover(m, "steel", ring, SHOPS, False)
        for a, b, n in () if far else sides(ring):
            sheet(m, "steel", a, b, n, SHOPS, SHOPS + .4)


# The roof

def strips(shape, lines, frame):
    """Cuts a shape along lines, because the roof bends there."""
    for a, b in zip(lines, lines[1:]):
        part = shape.intersection(poly([frame(a, -99), frame(b, -99), frame(b, 199), frame(a, 199)]))
        if part.area > .05:
            yield a, b, part


def rim(m, a, b, n, height, wide, up=.35, deep=.55, far=False):
    """The steel edge of the roof, from a to b. It lies inside the edge and stands above the roof."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    za, zb = height(a), height(b)
    i, j = a - n * wide, b - n * wide
    quad(m, "steel", p3(a, za + up), p3(b, zb + up), p3(j, zb + up), p3(i, za + up), UP)
    quad(m, "steel", p3(a, za - deep), p3(b, zb - deep), p3(b, zb + up), p3(a, za + up), way(n))
    if far:
        return
    quad(m, "steel", p3(i, za - deep), p3(j, zb - deep), p3(j, zb + up), p3(i, za + up), -way(n))
    quad(m, "steel", p3(a, za - deep), p3(b, zb - deep), p3(j, zb - deep), p3(i, za - deep), DOWN)


def hall(m):
    """The entrance hall behind the clear glass of the point: the floors at its back and the tall white columns."""
    n = wq(-1, 0)
    for w, z0, z1 in ((STEPS[0] + .1, 0, 17.2), (GAP[0] - .1, 17.2, 21.6)):
        half = RIB * w
        sheet(m, "glass", wq(w, half), wq(w, -half), n, z0, z1)
        for z in FLOORS[1:5]:
            if z0 < z <= z1:
                sheet(m, "white", wq(w, half), wq(w, -half), n, z - .7, z, .15)
        for q in np.linspace(-half, half, 5):
            post(m, "dark", wq(w, q), n, z0, z1, .1, .05, .05)
    cover(m, "terrace", poly([wq(STEPS[0], -5.3), wq(GAP[0], -7.5), wq(GAP[0], 7.5), wq(STEPS[0], 5.3)]), 17.2)
    for w, q in ((7.5, 0), (10.5, -2.9), (10.5, 2.9), (12.4, 0)):
        tube(m, "white", p3(wq(w, q), -.2), p3(wq(w, q), west_roof(wq(w, q)) - .3), .8, 10)


def west_top(m, far):
    lines = [0, 4, 8, 13, *GAP, 31, 37, 44, 51, BACK - .8] if far else \
        [0, 1, 2, 3, 4, 6, 8, 10, 12, 14, 16, 18, *GAP, 26, 28, 30, 32, 34, 36, 38, 40, 42, 44, 46, 48, 50, 52, 54, 56, BACK - .8]
    wide = 1.15
    inner = lambda w: max(0, RIB * w - wide * 1.07)
    z = lambda w: float(np.interp(w, *WEST.T))
    for a, b in zip(lines, lines[1:]):
        for sign in (-1, 1):
            p, q = wq(a, sign * RIB * a), wq(b, sign * RIB * b)
            n = np.array([q[1] - p[1], p[0] - q[0]]) * -sign / np.linalg.norm(q - p)
            rim(m, p, q, n, west_roof, min(wide, RIB * b), .3, .5, far)
            if not far:                                     # The dark grille along the rib
                for t in np.arange(.15, .9, .5 / max(.5, np.hypot(b - a, z(b) - z(a)))):
                    i, j = p + (q - p) * t, p + (q - p) * (t + .25 / max(.5, np.hypot(b - a, z(b) - z(a))))
                    hi, hj = west_roof(i) + .33, west_roof(j) + .33
                    if RIB * a > 1.2:
                        quad(m, "dark", p3(i - n * .12, hi), p3(j - n * .12, hj), p3(j - n * .5, hj), p3(i - n * .5, hi), UP)
        if a == GAP[0] or inner(b) < .05:
            continue
        name = ("glass:pale" if far else "clear") if b <= GAP[0] else "glass" if b <= 34 else "panel"
        c = [wq(a, -inner(a)), wq(b, -inner(b)), wq(b, inner(b)), wq(a, inner(a))]
        quad(m, name, *(p3(p, z(back(p)[0])) for p in c), UP)
        if b > GAP[1]:
            quad(m, "steel", *(p3(p, z(back(p)[0]) - .3) for p in c), DOWN)
        if far or b > BACK - 1:
            continue
        lift = lambda p, up: p3(p, z(back(p)[0]) + up)
        for x in ([0] if b <= GAP[0] else [-.5, 0, .5]):    # The joints of the panes
            f = lambda w, side: wq(w, x * inner(w) + side)
            quad(m, "dark", lift(f(a, -.06), .05), lift(f(b, -.06), .05), lift(f(b, .06), .05), lift(f(a, .06), .05), UP)
        if a >= 34:                                         # Rows of solar cells
            for w in (a + .5, a + 1.5):
                quad(m, "dark", *(lift(wq(q, x * inner(q)), .04) for q, x in ((w - .3, -1), (w + .3, -1), (w + .3, 1), (w - .3, 1))), UP)
        quad(m, "dark" if b <= 34 else "steel", lift(wq(a - .06, -inner(a)), .06), lift(wq(a + .06, -inner(a)), .06), lift(wq(a + .06, inner(a)), .06), lift(wq(a - .06, inner(a)), .06), UP)
    # The open terrace: a floor, a wall of glass behind it, and one leaning column.
    a, b = GAP
    floor = 21.6
    cover(m, "terrace", poly([wq(a, -inner(a)), wq(b, -inner(b)), wq(b, inner(b)), wq(a, inner(a))]), floor)
    n = wq(-1, 0)
    sheet(m, "dark", wq(b, inner(b)), wq(b, -inner(b)), n, floor, z(b) - .1)
    front = lambda sign: (wq(a, sign * inner(a)), wq(b, sign * inner(b)))
    for sign in (-1, 1):
        p, q = front(sign)
        quad(m, "glass", p3(p, floor), p3(q, floor), p3(q, z(b)), p3(p, z(a)), way(wq(0, -sign)))
    sheet(m, "steel", wq(a, inner(a)), wq(a, -inner(a)), n, z(a) - .4, z(a) + .1)
    quad(m, "steel", p3(wq(b, -inner(b)), z(b) - .5), p3(wq(b, inner(b)), z(b) - .5), p3(wq(b, inner(b)), z(b) + .3), p3(wq(b, -inner(b)), z(b) + .3), way(n))
    if not far:
        tube(m, "white", p3(wq(a + .3, 0), floor), p3(wq(b - .6, 0), z(b) - .4), .4)
        for x in np.linspace(-inner(b), inner(b), 9)[1:-1]:
            post(m, "steel", wq(b, x), n, floor, z(b) - .4, .12, 0, .1)
    # The long blades across the slope, which are its shades.
    for w in (GAP[1], 28.6, 32.8, 37.2, 41.8):
        half = RIB * w - .2
        low, high = wq(w - 1.5, 0), wq(w + .3, 0)
        c = [low + wq(0, -half) , low + wq(0, half), high + wq(0, half), high + wq(0, -half)]
        zs = [z(w) + .45, z(w) + .45, z(w) + .95, z(w) + .95]
        for up, out in ((.12, UP), (0, DOWN)):
            quad(m, "steel", *(p3(p, h + up) for p, h in zip(c, zs)), out)
        quad(m, "steel", p3(c[0], zs[0]), p3(c[1], zs[1]), p3(c[1], zs[1] + .12), p3(c[0], zs[0] + .12), way(n))


def east_top(m, far, roof):
    lines = [50, 60, 72, 87, 99, 111, 120.5, 126, 132, 137, 141.6] if far else list(EAST[:, 0])
    for a, b, part in strips(roof, lines, lambda u, v: (u, v)):
        cover(m, "panel", part, east_roof)
        cover(m, "steel", part.difference(roof.buffer(-2.5)), lambda p: east_roof(p) - .5, False)
        if far:
            continue
        # Fields of smooth panels between the rows of solar cells.
        for v0, v1 in ((8, 24), (28, 44), (48, 58)):
            if (round(a) // 6 + v0 // 9) % 3 == 0:
                cover(m, "steel", part.intersection(s.box(a + .3, v0, b - .3, v1)), lambda p: east_roof(p) + .08)
        for u in np.arange(np.ceil(a / 2) * 2, b, 2):
            cover(m, "dark", part.intersection(s.box(u, 0, u + .5, 99)).buffer(0), lambda p: east_roof(p) + .05)
    for a, b, n in sides(roof):
        if n[0] < -.8 and max(a[1], b[1]) < 62:             # The roof runs on over Cathedral Walk
            continue
        cuts = [a, b] if abs(b[0] - a[0]) < 3 else [np.array([u, np.interp(u, *sorted([tuple(a), tuple(b)])) if False else a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0])])
                                                    for u in ([a[0], *[x for x in (lines if b[0] > a[0] else lines[::-1]) if min(a[0], b[0]) < x < max(a[0], b[0])], b[0]])]
        for p, q in zip(cuts, cuts[1:]):
            rim(m, p, q, n, east_roof, .8, .3, .6, far)
    if not far:                                             # The arm for cleaning the windows, which lies on the roof in the survey
        a, b = (108.5, 63.2), (130, 53.5)
        tube(m, "white", p3(a, east_roof(a) + 3), p3(b, east_roof(b) + 1.4), .7, 4)
        for t in (.1, .55):
            p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            tube(m, "white", p3(p, east_roof(p)), p3(p, east_roof(p) + 2.4 - t), .6, 4)


def walk(m, far):
    """Cathedral Walk: the glass roof high above it, the screen of louvres at its north end, and the bridge."""
    west_side = lambda t: wq(BACK - .8, -21.2 + 42.6 * t)
    east_side = lambda t: np.array([69.6, 6.2]) * (1 - t) + np.array([54.2, 58.6]) * t
    ends = lambda t: (p3(west_side(t), west_roof(west_side(t))), p3(east_side(t), east_roof(east_side(t))))
    steps = np.linspace(0, 1, 3 if far else 11)
    for t0, t1 in zip(steps, steps[1:]):
        (a, b), (c, d) = ends(t0), ends(t1)
        quad(m, "glass:pale" if far else "clear", a, b, d, c, UP)
        quad(m, "glass:pale" if far else "clear", *(p - [0, .15, 0] for p in (a, b, d, c)), DOWN)
    for t in () if far else np.linspace(.02, .98, 33):
        a, b = ends(t)
        k = p3((0, .22), 0) - p3((0, 0), 0)
        for up, out in ((.1, UP), (-.3, DOWN)):
            quad(m, "steel", a - k + [0, up, 0], a + k + [0, up, 0], b + k + [0, up, 0], b - k + [0, up, 0], out)
        for sign in (-1, 1):
            quad(m, "steel", a + sign * k - [0, .3, 0], b + sign * k - [0, .3, 0], b + sign * k + [0, .1, 0], a + sign * k + [0, .1, 0], sign * k)
    # The edges of the roof run on over the gap.
    for t, sign in ((0, -1), (1, 1)):
        a, b = west_side(t), east_side(t)
        d = (b - a) / np.linalg.norm(b - a)
        n = np.array([d[1], -d[0]])
        rim(m, a, b, n if n[1] * sign > 0 else -n, lambda p, a=a, b=b: west_roof(a) + (east_roof(b) - west_roof(a)) * np.linalg.norm(p - a) / np.linalg.norm(b - a), 1, .3, .6)
    a, b = west_side(.985), east_side(.985)
    along = (b - a) / np.linalg.norm(b - a)
    n = np.array([-along[1], along[0]])
    if far:
        for out in (n, -n):
            sheet(m, "glass", a, b, out, 14, 44.6)
    else:
        for z in np.arange(14, 44.5, 1.32):
            for out in (n, -n):
                sheet(m, "steel", a, b, out, z, z + .3, .1)
            quad(m, "steel", p3(a - n * .1, z), p3(b - n * .1, z), p3(b + n * .1, z), p3(a + n * .1, z), DOWN)
        for t in (.02, .34, .67, .98):
            tube(m, "white", p3(a + (b - a) * t, CANOPY), p3(a + (b - a) * t, 44.8), .4)
    bridge(m, far, wq(BACK - 1, -12.5), wq(75, -12.5), (0, 1), 1.5)
    bridge(m, far, np.array([60.6, 83.5]), np.array([60.6, 67.8]), (1, 0), 1.4)


def bridge(m, far, a, b, _, half):
    """A bridge with sides of glass, level with the top of the shops."""
    along = (b - a) / np.linalg.norm(b - a)
    n = np.array([along[1], -along[0]])
    deck = poly([a - n * half, b - n * half, b + n * half, a + n * half])
    block(m, "steel", deck, SHOPS, SHOPS + .45, "terrace", "dark")
    for sign in (-1, 1):
        for out in (n, -n):
            sheet(m, "clear" if not far else "glass", a + n * sign * half, b + n * sign * half, out, SHOPS + .45, SHOPS + 2.9)
        if not far:
            for x in np.arange(1.5, np.linalg.norm(b - a), 2):
                tube(m, "white", p3(a + along * x + n * sign * half, SHOPS + .4), p3(a + along * x + n * sign * half, SHOPS + 3), .1, 4)
            band(m, "steel", a + n * sign * half, b + n * sign * half, n * sign, SHOPS + 1.5, SHOPS + 1.6, -.05, .06)
    if not far:
        tube(m, "white", p3(a, SHOPS + 3), p3(b, SHOPS + 3), .12, 4)


# The square behind

def canopy(m, far, west, east):
    """The glass roof over the square, on white tubes."""
    tower = poly([np.array([p3p[0], p3p[1]]) for p3p in (to_uv(529107 + x - 529165, 179249 + y - 179266) for x, y in TOWER)])
    shape = poly(CANOPY_EDGE).union(poly([(15, 18), (60, 66), (65.5, 72), (40, 81), (30, 84), (27, 101), (3, 101), (3, 38)]))
    shape = shape.difference(s.union_all([west.buffer(.05), east.buffer(.05), tower.buffer(.15, join_style="mitre")]))
    shape = max(s.get_parts(shape), key=lambda p: p.area).simplify(.15 if not far else .6)
    glass = "clear" if not far else "glass:pale"
    cover(m, glass, shape, CANOPY)
    cover(m, glass, shape, CANOPY - (.1 if not far else .4), False)
    for a, b, n in sides(shape):
        if min(west.distance(s.Point((a + b) / 2)), east.distance(s.Point((a + b) / 2)), tower.distance(s.Point((a + b) / 2))) > .5:
            for out, d in ((n, 0),) if far else ((n, 0), (-n, -.25)):
                sheet(m, "white", a if d == 0 else a - n * .25, b if d == 0 else b - n * .25, out, CANOPY - .4, CANOPY + .1)
            quad(m, "white", p3(a, CANOPY + .1), p3(b, CANOPY + .1), p3(b - n * .25, CANOPY + .1), p3(a - n * .25, CANOPY + .1), UP)
            quad(m, "white", p3(a, CANOPY - .4), p3(b, CANOPY - .4), p3(b - n * .25, CANOPY - .4), p3(a - n * .25, CANOPY - .4), DOWN)
    for p in COLUMNS:
        tube(m, "white", p3(p, BASE), p3(p, CANOPY - .6), .45 if not far else .5, 10 if not far else 4)
        if not far:                                         # Four arms carry the glass
            for d in ((3, 2), (-3, 2), (3, -2), (-3, -2)):
                q = (p[0] + d[0], p[1] + d[1])
                if shape.contains(s.Point(q)):
                    tube(m, "white", p3(p, CANOPY - 2.4), p3(q, CANOPY - .55), .16, 4)
    if far:
        return
    inside = shape.buffer(-.2)
    for u in np.arange(-3, 70, 4.5):
        for line in s.get_parts(s.LineString([(u, 0), (u, 130)]).intersection(inside)):
            if line.length > 1:
                c = np.asarray(line.coords)
                tube(m, "white", p3(c[0], CANOPY - .4), p3(c[-1], CANOPY - .4), .3, 6)
    for v in np.arange(20, 116, 2.25):
        for line in s.get_parts(s.LineString([(-9, v), (80, v)]).intersection(inside)):
            if line.length > 1:
                c = np.asarray(line.coords)
                tube(m, "white", p3(c[0], CANOPY - .2), p3(c[-1], CANOPY - .2), .12, 4)


def to_uv(x, y):
    x, y = x - TIP[0], y - TIP[1]
    return np.array([x * CU + y * SU, -x * SU + y * CU])


def square(m, far):
    """Boxes for plants and benches where the photos show them. People walk through them, because the far file has no room."""
    for u, v, length, turn in () if far else ((57.5, 33, 5, 107), (54, 45, 4, 107), (47.5, 60, 6, 60), (36.5, 66, 5, 15)):
        c, t = np.array([u, v]), np.radians(turn)
        a, b = np.array([np.cos(t), np.sin(t)]) * length / 2, np.array([-np.sin(t), np.cos(t)]) * .55
        block(m, "terrace", poly([c - a - b, c + a - b, c + a + b, c - a + b]), -.3, .5, "dark")
        block(m, "terrace", poly([c - a - b * 2, c + a - b * 2, c + a - b * 1.05, c - a - b * 1.05]), .35, .45, None, "dark")


def model(far):
    m = Model(MATERIALS)
    west, east = west_shape(), rounded(poly(OUTLINE), 4)
    roof = poly([(70, SOUTH), (141.6, SOUTH), *NORTH_EDGE[::-1], (54, 57)])
    buildings(m, far, west, east, roof)
    west_top(m, far)
    if not far:
        hall(m)
    east_top(m, far, roof)
    walk(m, far)
    canopy(m, far, west, east)
    square(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    model(False).save(here.with_suffix(".glb"))
    model(True).save(here.with_name(here.stem + "-far.glb"))
