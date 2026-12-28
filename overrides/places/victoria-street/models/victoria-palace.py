"""The Victoria Palace Theatre of 1911: the white front with its loggia, the open turret with the golden dancer, the low foyer
with three arches, and the plain halls behind.

u runs along the front to the east and v to the north, in metres from E529041 N179185, turned by 6 degrees clockwise like OSM
way/107160897, whose walls it keeps because the neighbours touch them. The 1 m survey gives the halls: 17.8 m for the
auditorium, 25.6 m for the stage and 14 to 18 m for the strip in the east. It does not show the turret. Two photos of 2018 were
solved together for the front, with the width of 17.6 m as their scale, and give every height of it and of the turret."""

from pathlib import Path

import numpy as np
import shapely as s
from shapely.affinity import scale

from kit import Front, Model
from shapes import block, cover, frame, p3, poly, sheet, sides, tube

MATERIALS = {"stone": (0xC6C3BA, 0, .85), "white": (0xCECCC5, 0, .75), "glass": (0x4C5A60, 0, .08), "timber": (0x5C3F2A, 0, .55),
             "dark": (0x2F2B2B, .1, .6), "gold": (0xC9962B, .55, .35), "brick": (0x7B6C5C, 0, .9), "roof": (0x74746F, 0, .95)}
BASE = -2.6
WEST, EAST, SOUTH = -6.85, 10.75, -27.6                     # The front block
W = EAST - WEST
C = W / 2
STRING, LOW, HIGH, TOP = 10.7, 14.2, 15.3, 17               # Ledge below the loggia, the main cornice, and the parapet
SPRING, CROWN, WIDE = 7.2, 9.7, 2.5                         # The great arch
BAY = 4.05                                                  # Half of the middle bay, which stands forward
TURRET = (C, -3.3)                                          # Its place along the front, and behind it


def en(u, v):
    q = p3((u, v), 0)
    return q[0], -q[2]


def front(m, a, b, inside):
    return Front(m, en(*a), en(*b), en(*inside))


def oval(x, z, rx, rz, n=5):
    return scale(s.Point(x, z).buffer(1, quad_segs=n), rx, rz, origin=(x, z))


def pane(f, shape, d, far, cols=2, rows=3, wood="white"):
    if far:
        f.relief("glass", shape, .02, .02, "none")
    else:
        f.reveal("stone", shape, d, 0)
        f.window(shape, d, cols, rows, .06, .09, "glass", wood)


def main_front(m, far):
    f = front(m, (WEST, SOUTH), (EAST, SOUTH), (0, 0))
    middle = s.box(C - BAY, BASE, C + BAY, LOW)
    porch = s.box(C - 3.5, BASE, C + 3.5, 3.5)
    arch = f.opening(C, WIDE, 4.6, CROWN, True, 6 if far else 14)
    loggia = s.box(C - 2.7, STRING + .35, C + 2.7, LOW - .1)
    fwd = .35

    # The wall on both sides of the middle, with a sunk field between two columns, an oval window and small ones below.
    fields = [s.box(C + q * 5.75 - 1.5, STRING + .35, C + q * 5.75 + 1.5, LOW - .1) for q in (-1, 1)]
    small = [s.box(C + q * 5.75 + x - .27, z0, C + q * 5.75 + x + .27, z1) for q in (-1, 1) for x in (-.55, .55) for z0, z1 in ((9.5, 10.3), (6.5, 7.8))]
    rounds = [oval(C + q * 5.9, 4.5, .62, .68) for q in (-1, 1)]
    doors = [s.box(C + q * 5.9 - .65, BASE, C + q * 5.9 + .65, 2.7) for q in (-1, 1)]
    wall = s.box(0, BASE, W, LOW).difference(middle)
    if far:
        f.relief("stone", s.box(0, BASE, W, LOW), 0, 0, "none")
        f.relief("stone", middle.difference(s.union_all([arch, loggia])), 0, fwd)
        f.relief("timber", arch, .06, .06, "none")
        f.relief("glass", loggia, .06, .06, "none")
        f.relief("timber", s.box(C - 3.5, 0, C + 3.5, 3.4), fwd + .02, fwd + .02, "none")
        for x in (C - .8, C + .8):
            f.box("stone", x - .2, x + .2, STRING, LOW, .05, fwd, (0, 1, 4))
    else:
        f.relief("stone", wall.difference(s.union_all([*fields, *small, *rounds, *doors])), 0, 0, "none")
        f.relief("stone", middle.difference(s.union_all([porch, arch, loggia])), 0, fwd, "none")
        for x in (C - BAY, C + BAY):
            f.box("stone", *sorted((x, x + (.02 if x < C else -.02))), BASE, LOW, 0, fwd, (0, 1, 4))
    for shape in fields:
        x = shape.centroid.x
        window = oval(x, 12.5, .42, .8)
        if far:
            f.relief("glass", window, .03, .03, "none")
            continue
        f.reveal("stone", shape, -.45, 0)
        f.relief("stone", shape.difference(window), -.45, -.45, "none")
        f.relief("glass", window, -.5, -.5, "none")
        for z in (12, 12.33, 12.66, 13):
            f.relief("white", window.intersection(s.box(x - 1, z - .03, x + 1, z + .03)), -.46, -.46, "none")
        f.relief("white", window.intersection(s.box(x - .03, 0, x + .03, 20)), -.45, -.45, "none")
        f.surround("white", window, .16, -.45, -.3, False)
        f.garland("white", x - .85, x + .85, 13.75, .35, -.42, .13, 7)
        f.bump("white", x, 13.6, .26, -.45, .3, 6)
        for q in (-1.25, 1.25):
            f.column("white", x + q, STRING + .35, LOW - .1, .2, -.18, "ionic", sides=8)
    for shape in small:
        pane(f, shape, -.25, far)
        if not far:
            f.box("white", shape.bounds[0] - .1, shape.bounds[2] + .1, shape.bounds[1] - .14, shape.bounds[1], 0, .1)
    for shape in rounds:
        pane(f, shape, -.3, far, 2, 3)
        if not far:
            f.surround("white", shape, .2, 0, .1, False)
    for shape in doors:
        d = 0 if far else -.35
        if not far:
            f.reveal("stone", shape, d, 0)
        f.relief("timber", shape, d + .02, d + .02, "none")
        if not far:
            f.relief("glass", s.box(shape.bounds[0] + .2, 1, shape.bounds[2] - .2, 2.3), d + .05, d + .05, "none")

    if not far:
        # The loggia: a deep recess with glass doors, four columns and an iron rail.
        f.reveal("stone", loggia, -1.5, fwd)
        gaps = [s.box(C + x - .4, STRING + .5, C + x + .4, 13.4) for x in (-1.55, 0, 1.55)]
        f.relief("stone", loggia.difference(s.union_all(gaps)), -1.5, -1.5, "none")
        for gap in gaps:
            f.window(gap, -1.55, 2, 4, .06, .1, "glass", "white")
        for x in (-2.35, -.78, .78, 2.35):
            f.column("white", C + x, STRING + .35, LOW - .1, .23, 0, "ionic", sides=10)
        for x in (-1.56, 0, 1.56):
            f.box("dark", C + x - .55, C + x + .55, STRING + 1.25, STRING + 1.35, .05, .15)
            for q in (-1, 1):
                f.beam("dark", (C + x - .5 * q, STRING + .4), (C + x + .5 * q, STRING + 1.3), .06, .06, .1)
        # The great arch, with dark timber, windows and a round light in its head.
        f.reveal("stone", arch, -1.2, fwd)
        f.relief("timber", arch, -1.2, -1.2, "none")
        f.relief("glass", oval(C, 8.2, .85, .85), -1.12, -1.12, "none")
        f.surround("timber", oval(C, 8.2, .85, .85), .2, -1.2, -1.02, False)
        f.gable("timber", C - 1.9, C + 1.9, 6.75, .6, -1.2, -.85)
        for x in (-1.45, 0, 1.45):
            f.window(s.box(C + x - .52, 4.9, C + x + .52, 6.5), -1.1, 2, 4, .06, .1, "glass", "timber")
        # The wedge stones round the arch, and the carved mask at its crown.
        ring = f.opening(C, WIDE + .75, SPRING, CROWN + .75, True, 14).difference(f.opening(C, WIDE, SPRING - 1, CROWN, True, 14))
        f.relief("white", ring.intersection(s.box(0, SPRING, W, 99)), fwd, fwd + .1)
        f.box("white", C - .55, C + .55, 9.6, 10.75, fwd, fwd + .35)
        f.bump("white", C, 10.2, .5, fwd + .3, .35, 7)
        for q in (-1, 1):                                   # Shields beside the loggia
            f.bump("white", C + q * 3.4, 13.3, .5, fwd, .28, 7)
            f.garland("white", C + q * 3.4 - .5, C + q * 3.4 + .5, 13.7, .5, fwd, .13, 5)
        # The porch below the canopy, with four pairs of doors.
        f.reveal("stone", porch, -1.4, fwd)
        f.relief("timber", porch, -1.4, -1.4, "none")
        for k in range(6):
            x = C - 2.9 + k * 1.16
            f.window(s.box(x - .42, .9, x + .42, 2.3), -1.36, 2, 3, .06, .08, "glass", "timber")
        for x in (C - 2.1, C + 2.1):
            f.box("stone", x - .35, x + .35, BASE, 3.5, -.5, fwd, (0, 1))
    # The canopy, without its sign.
    f.box("dark", C - 4.5, C + 4.5, 3.55, 4.4, fwd, 2.5)
    if not far:
        f.gable("dark", C - 2, C + 2, 4.4, .35, 2, 2.5, True)
        f.box("gold", C - 4.4, C + 4.4, 3.6, 3.7, 2.5, 2.56)
        f.box("gold", C - 4.4, C + 4.4, 4.24, 4.34, 2.5, 2.56)
    crown(f, far, W)
    # The gable over the middle, whose roof runs back to the turret.
    f.gable("stone", C - BAY - .35, C + BAY + .35, HIGH, 2.6, -2, fwd + .3)
    if not far:
        f.relief("white", s.Polygon([(C - 4.4, HIGH), (C + 4.4, HIGH), (C, HIGH + 2.6)]).difference(
            s.Polygon([(C - 3.3, HIGH + .22), (C + 3.3, HIGH + .22), (C, HIGH + 2.15)])), fwd + .3, fwd + .6)
        f.surround("white", oval(C, 16.15, .35, .45), .2, fwd + .3, fwd + .5, False)
        for q in (-1, 1):                                   # Plain fields where the name stands
            f.relief("white", s.box(C + q * 6.4 - 1.6, 15.75, C + q * 6.4 + 1.6, 16.7), 0, .08)
        for q in (-1, 1):
            statue(f, C + q * 2.9, TOP, -.9)
    return f


def crown(f, far, length, depth=.8):
    """The ledge, the main cornice and the parapet, which run round the front block."""
    if far:
        f.box("stone", 0, length, LOW, HIGH, -.4, depth * .7)
        f.box("stone", 0, length, HIGH, TOP, -.4, 0)
        return
    f.cornice("white", 0, length, STRING - .1, STRING + .35, .3)
    f.box("stone", 0, length, LOW - .1, LOW + .5, -.3, .08)
    f.cornice("white", 0, length, LOW + .45, HIGH, depth)
    f.row("white", 0, length, .62, .26, LOW + .5, LOW + .75, .08, .45)
    f.box("stone", 0, length, HIGH, TOP - .2, -.45, 0)
    f.box("white", 0, length, TOP - .2, TOP, -.55, .15)


def statue(f, x, z, d):
    """A seated figure in a long robe."""
    f.lathe("white", x, d, [(.62, z), (.6, z + .5), (.45, z + .95), (.3, z + 1.05)], 7)
    f.lathe("white", x, d - .12, [(.3, z + .9), (.36, z + 1.5), (.13, z + 1.75), (.2, z + 1.95), (.17, z + 2.15), (.02, z + 2.25)], 7)
    f.beam("white", (x - .3, z + 1.5), (x - .55, z + .95), .16, .16, d)
    f.beam("white", (x + .3, z + 1.5), (x + .6, z + 1.0), .16, .16, d + .1)


def turret(m, f, far):
    x, d = TURRET
    # Eight columns stand on the corners. The faces that look to the street and along it are open, the others are closed.
    at = lambda angle, r: (x + r * np.sin(np.radians(angle)), d + r * np.cos(np.radians(angle)))
    n = 8
    f.lathe("stone", x, d, [(3, 14.8), (3, 19), (2.95, 19.35), (0, 19.35)], n)
    f.lathe("white", x, d, [(0, 22.4), (2.8, 22.4), (2.85, 22.9), (3.15, 23.05), (3.15, 23.3), (2, 23.3), (2, 23.75)], n)
    f.lathe("white", x, d, [(1.85, 23.75), *[(1.8 * np.cos(a), 23.8 + 1.95 * np.sin(a)) for a in np.linspace(.1, 1.36, 3 if far else 6)], (.4, 25.8),
                            (.32, 26.2), (.46, 26.35), (.46, 26.55), (.3, 26.7), (.22, 26.9), (0, 26.9)], 8 if far else 16)
    for k in range(8):
        a = 22.5 + 45 * k
        s_, q = at(a, 2.55)
        f.lathe("white", s_, q, [(.36, 19.35), (.36, 19.6), (.27, 19.65), (.24, 21.95), (.4, 22.4)] if not far else [(.25, 19.35), (.25, 22.4)], 4 if far else 9)
        if not far:                                         # A scroll over each column
            s_, q = at(a, 2.6)
            f.lathe("white", s_, q, [(.34, 23.3), (.3, 23.6), (.12, 23.75), (0, 23.78)], 6)
    for k in range(4):
        a = 45 + 90 * k
        (s0, d0), (s1, d1) = at(a - 16, 1.95), at(a + 16, 1.95)
        (s2, d2), (s3, d3) = at(a + 16, 1.6), at(a - 16, 1.6)
        m.hexa("stone", [f.at(p, z, q) for z in (19.35, 22.4) for p, q in ((s0, d0), (s1, d1), (s2, d2), (s3, d3))])
        if not far:                                         # A lamp in front of each closed face
            s_, q = at(a, 2.45)
            f.lathe("dark", s_, q, [(.05, 19.35), (.08, 20.3), (.16, 20.7), (.05, 20.8)], 5)
            f.lathe("gold", s_, q, [(.12, 20.8), (.13, 21), (0, 21.3)], 5)
    dancer(m, f, far, x, d, 26.9)


def dancer(m, f, far, x, d, z):
    """The golden dancer on one toe: a leg, the other one stretched out behind, a wide skirt, and raised arms."""
    p = lambda a, b, c=0: f.at(x + a, z + b, d + c)
    n = 4 if far else 6
    tube(m, "gold", p(0, 0), p(.04, .95), .17 if not far else .3, n)
    f.lathe("gold", x + .05, d, [(.12, z + .8), (.72, z + .86), (.62, z + 1), (.17, z + 1.24), (.2, z + 1.55), (.07, z + 1.68), (.13, z + 1.8), (.11, z + 1.95), (0, z + 2.02)], 6 if far else 12)
    if far:
        return
    tube(m, "gold", p(.05, .95), p(-1.05, .82, -.25), .14, n)
    tube(m, "gold", p(.18, 1.5), p(.62, 1.75, .1), .11, n)
    tube(m, "gold", p(.62, 1.75, .1), p(.85, 2.2, .1), .1, n)
    tube(m, "gold", p(-.1, 1.5), p(-.6, 1.62, .15), .11, n)
    tube(m, "gold", p(-.6, 1.62, .15), p(-.95, 1.85, .2), .1, n)


def foyer(m, far):
    """The low building in the east with three arches, a balustrade and urns."""
    a, b = (EAST, -26.6), (17.3, -23.8)
    plan = poly([a, b, (16.3, -17.2), (EAST, -17.2)])
    f = front(m, a, b, (12, -20))
    step = f.length / 3
    holes = [f.opening(step * (k + .5), .78, BASE, 4.1, True, 4 if far else 8) for k in range(3)]
    wall = s.box(0, BASE, f.length, 5)
    f.relief("stone", wall if far else wall.difference(s.union_all(holes)), 0, 0, "none")
    for shape in holes:
        x = shape.centroid.x
        if far:
            f.relief("timber", shape.intersection(s.box(0, 0, 99, 99)), .04, .04, "none")
            continue
        f.reveal("stone", shape, -.45, 0)
        f.relief("timber", shape, -.45, -.45, "none")
        for q in (-.36, .36):
            f.window(s.box(x + q - .27, .7, x + q + .27, 2.6), -.41, 2, 4, .06, .07, "glass", "timber")
        f.window(f.opening(x, .62, 2.95, 3.9, True, 6), -.41, 3, 1, .06, .07, "glass", "timber")
        f.box("white", x - .2, x + .2, 3.95, 4.6, 0, .2)
    others = [(p, q) for p, q, n in sides(plan) if n[0] > .5 or n[1] > .5]
    for g in [front(m, p, q, (12, -20)) for p, q in others]:
        g.relief("stone", s.box(0, BASE, g.length, 5), 0, 0, "none")
    for g in [f, *[front(m, p, q, (12, -20)) for p, q in others if q[1] - p[1] > 1]]:
        if far:
            g.box("stone", 0, g.length, 4.8, 6, -.35, .1)
            continue
        g.cornice("white", 0, g.length, 4.65, 5, .3)
        g.balustrade("white", 0, g.length, 5, 6, -.2, .34, .11)
        for x in np.linspace(.25, g.length - .25, 4 if g is f else 3):
            g.box("white", x - .25, x + .25, 5, 6.1, -.42, .02)
            g.lathe("white", x, -.2, [(.12, 6.1), (.08, 6.25), (.27, 6.5), (.24, 6.65), (.08, 6.75), (.1, 6.95), (0, 7.15)], 7)
    cover(m, "roof", plan, 5.05)


def halls(m, far):
    """The auditorium, the stage and the strip in the east. Only their size is known, so they stay plain."""
    def lift(shape, name, top):
        block(m, name, shape, BASE, top, "roof")
        for a, b, n in sides(shape):
            sheet(m, "white", a, b, n, top - .5, top + .02, .08)

    lift(poly([(WEST, -12), (WEST, -17), (EAST, -17), (15.9, -17), (16.6, -13), (14.4, 1.2), (14.4, 5.1), (8.7, 5.1), (8.7, -12)]), "stone", 14.1)
    lift(s.box(-17.8, -12, 8.7, 8.5), "brick", 17.8)
    block(m, "roof", s.box(-11, -7.5, -.5, 7), 17.8, 19.2)
    lift(s.box(-17.7, 8.5, 8.7, 24.4), "white", 25.6)
    lift(s.box(8.7, 5.1, 14.4, 24.4), "stone", 18)
    for x, y, h in ((-6, 13, 26.8), (2, 19, 26.4)):
        block(m, "roof", s.box(x - 5, y - 1.5, x + 3, y + 1.5), 25.6, h)
    # Doors at the street in the east, and a stage door in the north.
    f = front(m, (14.4, 5.1), (14.4, 24.4), (0, 10))
    for x in (4, 9.5, 15):
        f.relief("timber", s.box(x - 1, 0, x + 1, 2.6), .04, .04, "none")
        for z in (6, 9.5, 13) if not far else ():
            f.relief("glass", s.box(x - .6, z, x + .6, z + 1.7), .04, .04, "none")
            f.surround("white", s.box(x - .6, z, x + .6, z + 1.7), .15, 0, .1)


def model(far):
    frame(0, 0, -6)
    m = Model(MATERIALS)
    f = main_front(m, far)
    # The sides and the roof of the front block.
    for a, b in (((EAST, SOUTH), (EAST, -17)), ((WEST, -12), (WEST, SOUTH))):
        g = front(m, a, b, (0, -20))
        g.relief("stone", s.box(0, BASE, g.length, LOW), 0, 0, "none")
        crown(g, far, g.length)
        if a[0] == EAST:
            for z0, z1 in ((9.5, 10.3), (6.7, 7.8)):
                g.relief("glass", s.box(3.6, z0, 4.2, z1), .04, .04, "none")
                if not far:
                    g.surround("white", s.box(3.6, z0, 4.2, z1), .13, 0, .1)
            g.relief("white", s.box(3, 11.6, 6.6, 13.9), 0, .1)
    cover(m, "roof", s.box(WEST, SOUTH, EAST, -12), HIGH)
    front(m, (EAST, -17), (WEST, -17), (0, -20)).box("stone", 0, W, 14, TOP, -.45, 0)
    turret(m, f, far)
    foyer(m, far)
    halls(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    model(False).save(here.with_suffix(".glb"))
    model(True).save(here.with_name(here.stem + "-far.glb"))
