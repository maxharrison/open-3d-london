"""South Africa House, on the east side of Trafalgar Square. The plan is that of OSM, with the portico on the square
added from the survey: it stands 3.7 m forward and is missing in OSM. The heights of the terrace and the roof come from
the survey, those of the windows from a photo square to the front.

The house east of it, Golden Cross House, is a building of its own in OSM and not in this model."""

import sys
from pathlib import Path

import numpy as np
import shapely as s

sys.path[:0] = [str(Path(__file__).resolve().parents[2] / f"{place}/models") for place in ("admiralty-arch", "trafalgar-square")]
from fronts import Arc, Straight, balusters, cover, face, finish, frame, moulding, window
from kit import Model
from sculpt import limb, melt, statue

HERE = Path(__file__).parent
POINT = np.array([530105, 180465])
ORIGIN, TURN = np.array([530100., 180450]), 16.7
# Heights in this file are above 10.3 m, the pavement at the corner. LEVEL is where the build puts y = 0.
LEVEL = 10.18
DEEP = -3
COLOURS = {"stone": (0xa8a294, 0, .85), "trim": (0xada89b, 0, .85), "glass": (0x4e585d, 0, .1), "sash": (0x35383a, .2, .5),
           "roof": (0x7c7d7a, 0, .85), "dark": (0x2b2a28, 0, .8), "gold": (0xb8892c, .5, .4), "stone:shade": (0x7f7a6e, 0, .9)}
# The corners, anticlockwise from the north end of the front to the square.
NORTH, WEST, SOUTH, EAST, BACK = (2.3, 54.9), (-10.94, 11.16), (-4.3, 5.79), (10.4, 8.3), (21.8, 50.2)
# The rounded corner: its middle, its radius, where it looks and how far it goes round to both sides.
BOW, LOOK, ROUND = ((-6.95, 9.3), 4.4), -129, 76
# The storeys above the terrace stand back.
UPPER = [(3, 53.7), (-7.7, 18.8), (-6.5, 15.2), (-1.8, 8.9), (10.95, 11.1), (21.4, 49.2)]
BASE, COLUMN, TERRACE, RAIL, ROOF, TOP = 8.3, 15.8, 18.7, 19.6, 25.4, 26
# Where the front to the square has its middle, its windows and its portico, from its north end.
MIDDLE, PITCH, PORTICO = 18.8, 2.92, (13, 24.6, 3.7)


def arched(x, half, h0, h1):
    t = np.linspace(0, np.pi, 9)
    return s.Polygon([(x - half, h0), (x + half, h0), *zip(x + half * np.cos(t), h1 - half + half * np.sin(t))])


def rows(x, high, wide=.62):
    """The openings of a bay below the terrace, from the bottom. Where the street is high, the lowest two are one."""
    low = [s.box(x - .7, 3.7, x + .7, 6.9)] if high else [s.box(x - .75, .5, x + .75, 3.4), s.box(x - .62, 4.8, x + .62, 6.9)]
    return low + [ arched(x, wide, 8.95, 12), s.box(x - wide, 13.2, x + wide, 15.3), s.box(x - .62, 16.45, x + .62, 17.55)]


CORNICE = [(0, 15.75), (.1, 15.78), (.1, 16.1), (0, 16.15), (0, 17.7), (.2, 17.75), (.25, 17.95), (.4, 18.05), (.4, 18.25), (.47, 18.45), (0, 18.5), (0, TERRACE)]
STRING = [(0, 7.75), (.1, 7.8), (.1, 8), (.24, 8.08), (.24, BASE), (0, BASE + .04)]


def lower(w, xs, detail=True, high=False, skip=None):
    """A front below the terrace. skip is a stretch behind the portico, where the wall starts above its base."""
    holes = [hole for x in xs for hole in rows(x, high)]
    if skip:
        holes = [hole for hole in holes if hole.bounds[1] > BASE or not skip[0] < (hole.bounds[0] + hole.bounds[2]) / 2 < skip[1]]
    face(w, "stone", 0, w.length, DEEP, TERRACE, holes if detail else [])
    for hole in holes:
        x0, y0, x1, y1 = hole.bounds
        if not detail:
            w.relief("glass", s.box(x0, y0, x1, y1), 0, .12, "none")
            continue
        window(w, hole, .28, 2, max(2, round((y1 - y0) / .7)))
        x = (x0 + x1) / 2
        if 8 < y0 < 10:
            # A keystone with a carving, a sill on brackets and a flat band round the head.
            frame(w, "trim", hole, .16, .06)
            w.box("trim", x - .2, x + .2, y1 - .1, y1 + .55, 0, .22)
            w.bump("trim", x, y1 + .5, .24, .12, .22, 6)
        elif 13 < y0 < 14:
            frame(w, "trim", hole, .16, .06)
    if not detail:
        return
    # The two lowest storeys have deep joints between their courses.
    for h in np.arange(.1, 7.5, .74):
        band = s.box(0, h, w.length, min(h + .62, 7.7)).difference(s.union_all(holes))
        if skip:
            band = band.difference(s.box(skip[0], -9, skip[1], 9))
        w.relief("trim", band, 0, .07)


def quoins(w, places, h0, h1, d=0):
    for x0, x1 in places:
        for h in np.arange(h0, h1 - .4, .74):
            w.box("trim", x0, x1, h, h + .62, d, d + .07, (4,))


def bow(m, detail=True):
    """The rounded corner: a drum with a door, six Corinthian columns, and a wall that stands back behind them."""
    w = Arc(m, *BOW, LOOK, hollow=False, step=.9 if detail else 2.2)
    end = np.radians(ROUND) * BOW[1]
    drum = [s.box(x - .55, 4.7, x + .55, 6.4) for x in (-4, -1.35, 1.35, 4)] + [s.box(x - .6, .3, x + .6, 3) for x in (-3.4, 3.4)] + [s.box(-.8, .1, .8, 3.4)]
    face(w, "stone", -end, end, DEEP, BASE, drum if detail else [])
    for k, hole in enumerate(drum):
        if detail:
            window(w, hole, .28, 2, 3, glass="dark" if k == 6 else "glass")
        else:
            w.relief("glass", hole, 0, .1, "none")
    inner = [arched(0, .8, 8.5, 12.3), s.box(-2.5, 8.7, -1.6, 10.6), s.box(1.6, 8.7, 2.5, 10.6), s.box(-2.5, 12.3, -1.6, 14.8), s.box(1.6, 12.3, 2.5, 14.8)]
    back = Arc(m, BOW[0], 3, LOOK, hollow=False, step=.9 if detail else 1.6)
    if detail:
        for h in np.arange(.1, 7.5, .74):
            w.relief("trim", s.box(-end, h, end, min(h + .62, 7.7)).difference(s.union_all(drum)), 0, .07)
        face(back, "stone:shade", -4, 4, BASE, COLUMN, inner)
        for hole in inner:
            window(back, hole, .2, 2, 3, wall="stone:shade")
        w.sweep("trim", STRING, -end, end, False)
    else:
        face(back, "stone:shade", -4, 4, BASE, COLUMN)
        w.sweep("trim", [(0, 7.8), (.2, BASE), (0, BASE + .04)], -end, end, False)
    # The floor and the ceiling behind the columns, and the two walls beside them.
    ring = s.Polygon([*w.plan(np.linspace(-end, end, 13)), *back.plan(np.linspace(4, -4, 9))])
    cover(m, "stone", ring, BASE + .04)
    cover(m, "stone:shade", ring, COLUMN, down=True)
    for q in (-1, 1):
        a, b = w.plan(q * end), back.plan(q * 4)
        face(Straight(m, *((a, b) if q < 0 else (b, a))), "stone", 0, np.linalg.norm(a - b), BASE, COLUMN)
    for k in range(6):
        near = w.local(BOW[1] * np.radians(25 * (k - 2.5)))
        if detail:
            near.column("trim", 0, BASE + .05, COLUMN, .43, -.5, "corinthian", sides=14)
        else:
            near.box("trim", -.4, .4, BASE, COLUMN, -.9, -.1, (0, 1))
    w.sweep("trim", CORNICE if detail else [(0, COLUMN), (0, 17.6), (.5, 18.2), (.5, 18.45), (0, 18.5), (0, TERRACE)], -end, end, False)
    cover(m, "roof", s.Polygon(w.plan(np.linspace(-end, end, 25 if detail else 9))), TERRACE)
    if detail:
        balusters(w, "trim", -end, end, TERRACE, RAIL, -.1, .45, .6, 2)
    else:
        w.sweep("stone", [(0, TERRACE), (0, RAIL), (-.3, RAIL)], -end, end, False)
    mast = Straight(m, BOW[0], (BOW[0][0] + 1, BOW[0][1]))
    mast.lathe("stone", 0, 0, [(.12, TERRACE), (.1, 26), (.05, 30.5), (.01, 30.6)], 6 if detail else 3)
    # The golden springbok leaps from the drum towards the square.
    if detail:
        beast = melt(.04, limb((0, .3, 0, .06), (.12, 1.15, 0, .15), (.25, 1.85, 0, .17), (.3, 2.3, 0, .1), (.45, 2.7, 0, .09), (.68, 2.68, 0, .05)),
                     *(limb((.2, 1.8, .08 * z, .08), (.55, 1.7, .1 * z, .05), (.6, 1.4, .1 * z, .035)) for z in (1, -1)),
                     *(limb((.1, 1.1, .08 * z, .12), (.4, .8, .1 * z, .07), (.12, .45, .1 * z, .05), (.3, .05, .1 * z, .05)) for z in (1, -1)),
                     *(limb((.42, 2.75, .05 * z, .03), (.28, 3, .1 * z, .03), (.36, 3.2, .06 * z, .02)) for z in (1, -1)), limb((-.1, .1, 0, .12), (.35, .05, 0, .1)))
        tris = statue(beast, (-.3, -.1, -.3), (.85, 3.3, .3), .035, 500)
        near = w.local(-2.65)
        x, y, z = np.moveaxis(tris, -1, 0)
        spot = near.a + near.along * z[..., None] + near.out * (x[..., None] + .15)
        solid = np.stack([spot[..., 0], y + 4.3, -spot[..., 1]], -1)
        # Faces look outwards when the volume that they hold is positive.
        volume = (solid[:, 0] * np.cross(solid[:, 1], solid[:, 2])).sum()
        m.add("gold", solid if volume > 0 else solid[:, ::-1])
        near.box("trim", -.35, .35, 4, 4.35, 0, .7)


def portico(m, w, detail=True):
    """Four columns on a base with three arches, in the middle of the front to the square."""
    a, b, out = PORTICO
    p, q = w.a + w.along * a, w.a + w.along * b
    corners = [p, p + w.out * out, q + w.out * out, q]
    front = Straight(m, corners[1], corners[2])
    ends = [Straight(m, corners[0], corners[1]), Straight(m, corners[2], corners[3])]
    c = front.length / 2
    doors = [arched(c + k * 3.5, 1, -.6, 4.6) for k in (-1, 0, 1)]
    face(front, "stone", 0, front.length, DEEP, BASE, doors if detail else [])
    for end in ends:
        face(end, "stone", 0, out, DEEP, BASE)
    line = [tuple(x) for x in corners]
    if detail:
        for door in doors:
            window(front, door, .7, 2, 5, sash=None, glass="dark")
            x = (door.bounds[0] + door.bounds[2]) / 2
            front.box("trim", x - .22, x + .22, 4.45, 5.3, 0, .22)
        for h in np.arange(-1.4, 7.5, .74):
            front.relief("trim", s.box(0, h, front.length, min(h + .62, 7.7)).difference(s.union_all(doors)), 0, .07)
            for end in ends:
                end.box("trim", 0, out, h, min(h + .62, 7.7), 0, .07, (4,))
        moulding(m, "trim", line, STRING)
    else:
        for door in doors:
            front.relief("dark", door.envelope, 0, .12, "none")
    slab = s.Polygon(corners)
    cover(m, "stone", slab, BASE + .04)
    for k in range(4):
        x = c + (k - 1.5) * 3.5
        if detail:
            front.column("trim", x, BASE + .05, COLUMN, .46, -.62, "corinthian", sides=14)
            w.pilaster("trim", a + x - .42, a + x + .42, BASE, COLUMN, .16, order="corinthian")
        else:
            front.box("trim", x - .42, x + .42, BASE, COLUMN, -1.04, -.2, (0, 1))
    # The entablature, with its underside and the ceiling behind it.
    cover(m, "stone:shade", slab, COLUMN, down=True)
    moulding(m, "trim", line, CORNICE if detail else [(0, COLUMN), (0, 17.6), (.5, 18.2), (.5, 18.45), (0, 18.5), (0, TERRACE)])
    cover(m, "roof", slab, TERRACE)
    for part in (front, *ends):
        if detail:
            balusters(part, "trim", 0, part.length, TERRACE, RAIL, -.2, .45, .6, 2.3)
        else:
            face(part, "stone", 0, part.length, TERRACE, RAIL)


def upper(m, detail=True):
    """The two storeys above the terrace, with a loggia under a pediment in the middle of the front."""
    ring = UPPER + UPPER[:1]
    west = Straight(m, NORTH, WEST)
    for k, (a, b) in enumerate(zip(ring, ring[1:])):
        w = Straight(m, a, b)
        if k == 4:
            face(w, "stone", 0, w.length, TERRACE, TOP)
            continue
        if k == 0:
            # Where the lines of the windows below meet this wall.
            c = MIDDLE - np.dot(np.subtract(a, NORTH), west.along)
            xs = [c + q * (6.5 + PITCH * j) for q in (-1, 1) for j in range(4)]
        else:
            count = max(1, round(w.length / 3.2))
            xs = [(j + .5) * w.length / count for j in range(count)]
        holes = [s.box(x - .6, h0, x + .6, h1) for x in xs for h0, h1 in ((TERRACE + .3, 21.4), (22.7, 24.3))]
        gap = [s.box(c - 3.7, TERRACE, c + 3.7, 24.35)] if k == 0 else []
        face(w, "stone", 0, w.length, TERRACE, TOP - .9, holes + gap if detail else gap)
        for hole in holes:
            if detail:
                window(w, hole, .2, 2, 3)
            else:
                w.relief("glass", hole, 0, .12, "none")
        if gap:
            loggia(m, w, c, detail)
        if detail:
            quoins(w, [(0, .8), (w.length - .8, w.length)], TERRACE, 24.4)
            balusters(w, "trim", 0, w.length, TOP - .9, TOP, -.15, .5, 1, 3.2)
    if detail:
        moulding(m, "trim", ring[:5], [(0, 24.45), (.1, 24.5), (.14, 24.7), (.36, 24.8), (.36, 25), (.42, 25.1), (0, 25.12)])
    else:
        moulding(m, "stone", ring[:5], [(0, TOP - .9), (.3, TOP - .8), (0, TOP - .7), (0, TOP), (-.3, TOP)])
    cover(m, "roof", s.Polygon(UPPER), ROOF)
    # Houses for plant and lifts, placed from the survey.
    for shape, h in (([(1.6, 24.6), (8.6, 24.4), (10.2, 30.6), (9.6, 40.6), (4.6, 40.6)], 28.9), ([(2.8, 14.6), (12.4, 14), (13.4, 21.6), (4, 22.6)], 26.8), ([(12.6, 40), (17.6, 38.8), (18.8, 44.6), (14.2, 45.6)], 26.9)):
        p = s.geometry.polygon.orient(s.Polygon(shape))
        moulding(m, "stone", list(p.exterior.coords), [(0, ROOF - .1), (0, h)])
        cover(m, "roof", p, h)


def loggia(m, w, c, detail):
    """Two columns in an opening, and a pediment."""
    deep = 1.7
    back = [s.box(c + x - .6, h0, c + x + .6, h1) for x in (-2.4, 0, 2.4) for h0, h1 in ((TERRACE + .3, 21.4), (22.4, 24))]
    face(w, "stone:shade", c - 3.7, c + 3.7, TERRACE, 24.35, back if detail else [], -deep)
    w.reveal("stone", s.box(c - 3.7, TERRACE, c + 3.7, 24.35), -deep, 0)
    for hole in back:
        w.relief("glass", hole, -deep - .1 if detail else -deep + .1, -deep - .1 if detail else -deep + .1, "none")
    for x in (c - 1.25, c + 1.25):
        if detail:
            w.column("trim", x, TERRACE, 24.35, .32, -.35, "ionic", sides=12)
        else:
            w.box("trim", x - .28, x + .28, TERRACE, 24.35, -.65, -.1, (0, 1))
    if detail:
        for x in (c - 4.3, c + 3.75):
            w.box("trim", x, x + .55, TERRACE, 24.4, 0, .12, (4,))
        w.pediment("trim", c - 4.8, c + 4.8, 25.1, 1.75, -.6, .45, inner="stone")
        w.bump("trim", c, 25.6, .45, .1, .2, 7)
    else:
        w.gable("stone", c - 4.8, c + 4.8, 25, 1.8, -.6, .3)


def house(m, detail=True):
    west, north, south = Straight(m, NORTH, WEST), Straight(m, BACK, NORTH), Straight(m, SOUTH, EAST)
    side = [MIDDLE + q * (6.5 + PITCH * k) for q in (-1, 1) for k in range(4)] + [MIDDLE + 6.5 + PITCH * k for k in (4, 5)]
    middle = [MIDDLE + k * 3.5 for k in (-1, 0, 1)]
    lower(west, side + middle, detail, skip=(PORTICO[0], PORTICO[1]))
    lower(north, [(k + .5) * north.length / 6 for k in range(6)], detail, True)
    lower(south, [2.4 + 3.35 * k for k in range(4)], detail)
    portico(m, west, detail)
    bow(m, detail)
    # The wall to Golden Cross House.
    face(Straight(m, EAST, BACK), "stone", 0, np.hypot(*np.subtract(BACK, EAST)), DEEP, TERRACE)
    if detail:
        quoins(west, [(0, .9), (west.length - 1.1, west.length)], 8.5, 15.6)
        quoins(north, [(0, .9), (north.length - .9, north.length)], 8.5, 15.6)
        quoins(south, [(0, 1.1)], 8.5, 15.6)
        # A niche with a figure beside the rounded corner.
        x = west.length - 2.6
        frame(west, "trim", arched(x, .6, 9, 11.9), .2, .1)
        west.relief("stone:shade", arched(x, .6, 9, 11.9), .02, .02, "none")
        west.bump("trim", x, 10, .5, .02, .35, 6)
        west.bump("trim", x, 11, .28, .02, .3, 6)
    # The cornices stop at the portico, which has its own.
    a, b, _ = PORTICO
    for w, s0, s1 in ((west, 0, a), (west, b, west.length), (north, 0, north.length), (south, 0, south.length)):
        if detail:
            w.sweep("trim", CORNICE, s0, s1, False)
            w.sweep("trim", STRING, s0, s1, False)
            balusters(w, "trim", s0, s1, TERRACE, RAIL, -.15, .5, .8, 2.9)
        else:
            w.sweep("trim", [(0, 17.6), (.45, 18.2), (.45, 18.45), (0, 18.5)], s0, s1, False)
            w.sweep("stone", [(0, TERRACE), (0, RAIL), (-.3, RAIL)], s0, s1, False)
    cover(m, "roof", s.Polygon([NORTH, WEST, SOUTH, EAST, BACK]), TERRACE)
    upper(m, detail)


def build(detail):
    m = Model(COLOURS)
    house(m, detail)
    return m


if __name__ == "__main__":
    finish(build(True), ORIGIN, TURN, POINT, 10.3 - LEVEL, HERE / "south-africa-house.glb")
    finish(build(False), ORIGIN, TURN, POINT, 10.3 - LEVEL, HERE / "south-africa-house-far.glb")
