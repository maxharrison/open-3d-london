"""The UCL Student Centre on Gordon Street, by Nicholas Hare Architects, 2019: piers of pale brick, bands of pale stone and dark bronze fins
in front of the windows, over a high glass ground floor. A public passage runs under its left wing to the yard behind.

u goes along Gordon Street from left to right, v goes into the building and z is above sea level, all in metres. OSM gives the plan and the
survey the roofs. A photo of the front, measured with the plan, gives the three bays. The left wing, the plain tower on the right, the
passage and the sides behind are guessed."""

from pathlib import Path

import numpy as np
import shapely as s

from frame import Place

LEVEL, FOOT = 24.04, 21.8
BRICK, STONE, GLASS, BRONZE, MESH, ROOF, PANEL = "brick", "stone", "glass", "bronze", "mesh", "roof", "panel"
LOOKS = {BRICK: (0xC9BDA6, 0, .9), STONE: (0xD9D2C6, 0, .85), GLASS: (0x47586A, .1, .2), BRONZE: (0x6A5647, .2, .5), MESH: (0x3A302B, 0, .7),
         ROOF: (0x8A8A88, 0, .9), PANEL: (0x2C2D33, .1, .4)}
MID, PITCH, HALF = 11.7, 7.0, .36            # the middle of the entrance, the bays and half a pier
STOREYS = (33.1, 35.95), (36.8, 39.65), (40.45, 43.45)
TOP, STREET, HEAD, DEEP = 45.32, 25.31, 32.2, .55
TOWER = 23.3
PASS = -7.0, -2.2, 29.4                      # the passage under the left wing: its two walls and its ceiling
WING = [(-8.9, 1.17), (0, 1.17), (0, 15.97), (-8.9, 15.97)]
MAIN = [(0, 0), (TOWER, 0), (TOWER, 2), (25.24, 2), (25.27, 16.48), (31.4, 16.48), (31.4, 33.2), (-.6, 33.2), (-.65, 15.97), (0, 15.97)]


class Centre(Place):
    def __init__(self, near):
        super().__init__(LOOKS, (529667.92, 182302.44), (529653.11, 182322.88), LEVEL)
        self.near = near

    def panes(self, w, shape, d, cols, rows=(), bar=.04):
        """Glass with thin bronze bars."""
        w.relief(GLASS, shape, d, d, "none")
        x0, z0, x1, z1 = shape.bounds
        if self.near:
            for x in np.linspace(x0, x1, cols + 1)[1:-1]:
                w.box(BRONZE, x - bar, x + bar, z0, z1, d, d + .06, (0, 1, 4))
            for z in rows:
                w.box(BRONZE, x0, x1, z - bar, z + bar, d, d + .06, (3, 4, 5))


def storey(m, w, x0, x1, z0, z1):
    """One bay of an upper storey: four windows behind three slanting fins and one window in a frame that stands out."""
    hole = s.box(x0, z0, x1, z1)
    if not m.near:
        w.relief(GLASS, hole, -.1, -.1, "none")
        w.reveal(BRICK, hole, -.1)
        return
    w.reveal(BRICK, hole, -DEEP)
    w.relief(MESH, hole, -DEEP, -DEEP, "none")
    f = (x1 - x0) / 6.28
    for a, b in ((.1, .95), (1.6, 2.45), (3.1, 3.95)):
        w.relief(GLASS, s.box(x0 + a * f, z0 + .12, x0 + b * f, z1 - .2), -DEEP + .03, -DEEP + .03, "none")
    for a in (.95, 2.45, 3.95):
        plan = [(x0 + a * f, -DEEP), (x0 + (a + .6) * f, .1), (x0 + (a + .68) * f, .1), (x0 + (a + .72) * f, -DEEP)]
        low, high = z0 + .06, z1 - .06
        for (p, d), (q, e) in zip(plan, plan[1:]):
            t = np.array([w.at(p, low, d), w.at(q, low, e), w.at(q, high, e), w.at(p, high, d)])
            m.add(BRONZE, t[[[0, 1, 2], [0, 2, 3]]])
        for h, turn in ((high, 1), (low, -1)):
            t = np.array([w.at(p, h, d) for p, d in plan])
            m.add(BRONZE, t[[[0, 1, 2], [0, 2, 3]]][:, ::turn])
        (p, d), (q, e) = plan[:2]
        at = lambda k, h: w.at(p + (q - p) * k - .012, h, d + (e - d) * k + .012)
        t = np.array([at(.06, low + .08), at(.9, low + .08), at(.9, high - .08), at(.06, high - .08)])
        m.add(MESH, t[[[0, 1, 2], [0, 2, 3]]])
    a, b, low, high = x0 + 4.82 * f, x1 - .05, z0 + .12, z1 - .04
    ring = s.box(a, low, b, high)
    pane = ring.buffer(-.17, join_style="mitre")
    w.relief(BRONZE, ring.difference(pane), -DEEP, .15)
    w.relief(GLASS, pane, .06, .06, "none")


def bands(m, w, x0, x1):
    """The stone over and under each storey of a bay. Its lip stands a little in front of the brick."""
    for low, high in ((HEAD + .36, STOREYS[0][0]), (STOREYS[0][1], STOREYS[1][0]), (STOREYS[1][1], STOREYS[2][0]), (STOREYS[2][1], 44.1)):
        w.relief(STONE, s.box(x0, low, x1, high), .02, .02, "none")
        if m.near:
            z = high - .42
            w.box(STONE, x0 - .05, x1 + .05, z, z + .3, .02, .14, (4,))


def street(m):
    """The front on Gordon Street with its three bays and the entrance in the middle."""
    w = m.front((0, 0), (TOWER, 0), (11, 9))
    bays = [(MID + (k - .5) * PITCH + HALF, MID + (k + .5) * PITCH - HALF) for k in (-1, 0, 1)]
    holes = [s.box(a, z0, b, z1) for a, b in bays for z0, z1 in STOREYS]
    shops = [s.box(a, 25.95, b, HEAD - .1) for a, b in (bays[0], bays[2])]
    door = s.box(bays[1][0], FOOT, bays[1][1], HEAD)
    w.relief(BRICK, s.box(0, HEAD + .36, TOWER, TOP - .2).difference(s.union_all(holes)), 0, 0, "none")
    w.relief(STONE, s.box(0, FOOT, TOWER, HEAD + .36).difference(s.union_all([*shops, door])), 0, 0, "none")
    for a, b in bays:
        for z0, z1 in STOREYS:
            storey(m, w, a, b, z0, z1)
        bands(m, w, a, b)
    for shop in shops:
        w.reveal(STONE, shop, -.25)
        m.panes(w, shop, -.25, 4, (29.55,))
    # The entrance: a deep recess with a canopy, a revolving door and a wide door on each side.
    a, b, deep = *bays[1], 1.5
    w.reveal(STONE, s.box(a, STREET - 1, b, HEAD), -deep)
    m.flat(STONE, s.box(a, 0, b, deep), STREET + .02)
    m.face(STONE, [(a, 0, FOOT), (b, 0, FOOT), (b, 0, STREET + .02), (a, 0, STREET + .02)], (0, -1, 0))
    m.panes(w, s.box(a, STREET, b, HEAD), -deep, 1)
    w.box(BRONZE, a, b, 29.2, 29.6, -deep, .05, (3, 5))
    if m.near:
        for x in np.linspace(a, b, 5)[:-1]:
            for q in (.05, .62):
                w.box(BRONZE, x + q - .05, x + q + .05, 29.6, 31.85, -deep, -deep + .15, (0, 1, 4))
        w.box(BRONZE, a, b, 31.85, HEAD, -deep, -deep + .15, (1, 3, 4, 5))
        w.box(BRONZE, a, b, 27.85, 28.0, -deep, -deep + .12, (3, 4, 5))
        for q in (-1, 1):
            for x, half in ((2.98, .16), (1.62, .3)):
                w.box(BRONZE, MID + q * x - half, MID + q * x + half, STREET, 27.9, -deep, -deep + .12, (0, 1, 4))
            w.box(BRONZE, MID + q * 2.35 - .5, MID + q * 2.35 + .5, STREET, STREET + .2, -deep, -deep + .1, (0, 4))
        w.lathe(GLASS, MID, -deep, [(1.0, STREET), (1.0, 27.5)], 8, half=True)
        w.lathe(BRONZE, MID, -deep, [(1.04, 27.5), (1.04, 27.95), (0, 27.95)], 8, half=True)
        for t in np.linspace(0, np.pi, 5):
            x, d = MID + 1.02 * np.cos(t), -deep + 1.02 * np.sin(t)
            w.box(BRONZE, x - .05, x + .05, STREET, 27.5, d - .05, d + .05, (0, 1))


def wing(m):
    """The set back wing on the left with the open passage below it."""
    a, b, ceiling = PASS
    w = m.front((-8.9, 1.17), (0, 1.17), (-4, 9))
    x0, x1 = 1.2, 7.7
    way = s.box(a + 8.9, FOOT, b + 8.9, ceiling)
    holes = [s.box(x0, z0, x1, z1) for z0, z1 in STOREYS]
    w.relief(BRICK, s.box(0, HEAD + .36, 8.9, TOP - .2).difference(s.union_all(holes)), 0, 0, "none")
    w.relief(STONE, s.box(0, FOOT, 8.9, HEAD + .36).difference(way), 0, 0, "none")
    for z0, z1 in STOREYS:
        storey(m, w, x0, x1, z0, z1)
    bands(m, w, x0, x1)
    back = m.front((-8.9, 15.97), (-.65, 15.97), (-4, 9))
    back.relief(BRICK, s.box(0, FOOT, 8.25, TOP).difference(way), 0, 0, "none")
    for u, q in ((a, 1), (b, -1)):
        m.face(BRICK, [(u, 1.17, FOOT), (u, 15.97, FOOT), (u, 15.97, ceiling), (u, 1.17, ceiling)], (q, 0, 0))
    m.flat(STONE, s.box(a, 1.17, b, 15.97), ceiling, False)
    m.sweep(BRICK, [(-8.9, 15.97), (-8.9, 1.17)], [(0, FOOT), (0, TOP)])
    m.face(BRICK, [(0, 0, FOOT), (0, 1.17, FOOT), (0, 1.17, TOP), (0, 0, TOP)], (-1, 0, 0))
    plain(m, back, .6, 7.6, 2)


def plain(m, w, x0, x1, n, storeys=STOREYS):
    """Guessed windows in plain brick."""
    for z0, z1 in storeys:
        if not m.near:
            w.relief(GLASS, s.box(x0 + .3, z0 + .6, x1 - .3, z1 - .5), .04, .04, "none")
            continue
        for k in range(n):
            c = x0 + (k + .5) * (x1 - x0) / n
            hole = s.box(c - .95, z0 + .1, c + .95, z1 - .3)
            w.relief(BRONZE, hole.difference(hole.buffer(-.09, join_style="mitre")), 0, .07)
            w.relief(GLASS, hole.buffer(-.09, join_style="mitre"), .03, .03, "none")


def rest(m):
    """The walls behind, the tower on the right, the roofs and the solar panels."""
    m.sweep(BRICK, [(25.27, 16.48), (31.4, 16.48)], [(0, FOOT), (0, TOP)])
    m.sweep(BRICK, [(31.4, 33.2), (-.6, 33.2), (-.65, 15.97)], [(0, FOOT), (0, TOP)])
    m.sweep(BRICK, [(31.4, 16.48), (31.4, 33.2)], [(0, 39.0), (0, TOP)])
    m.block(BRICK, s.box(31.4, 16.48, 32.76, 33.2), FOOT, 39.3, ROOF)
    m.block(BRICK, s.box(TOWER, 0, 25.24, 16.48), FOOT, 49.3, ROOF)
    yard = m.front((-.65, 15.97), (-.6, 33.2), (9, 25))
    plain(m, yard, .8, 14.6, 4, ((25.4, 28.4), (29.4, 32.3), *STOREYS))
    behind = m.front((-.6, 33.2), (31.4, 33.2), (9, 25))
    plain(m, behind, .8, 31.2, 8, STOREYS[1:])
    roof = s.union(s.Polygon(MAIN), s.Polygon(WING))
    m.flat(ROOF, roof, 44.95 if m.near else TOP - .02)
    for path in ([(-8.9, 1.17), (0, 1.17), (0, 0), (TOWER, 0)], [(31.4, 16.48), (31.4, 33.2), (-.6, 33.2), (-.65, 15.97), (-8.9, 15.97), (-8.9, 1.17)]):
        if m.near:
            m.sweep(STONE, path, [(0, TOP - .2), (.05, TOP - .2), (.05, TOP), (-.35, TOP), (-.35, 44.9)])
        else:
            m.sweep(STONE, path, [(0, TOP - .2), (.03, TOP - .2), (.03, TOP), (-.1, TOP)])
    # The storey on the roof and the rows of slanting solar panels that the street sees over the parapet.
    m.block(PANEL, s.box(-6.2, 2.5, 22.9, 15.6), 44.9, 48.0, ROOF)
    m.block(PANEL, s.Polygon([(.3, 15.6), (22.9, 15.6), (24.5, 16.5), (24.5, 25.2), (.3, 25.2)]), 44.9, 49.9, ROOF)
    m.block(PANEL, s.box(25.6, 18.6, 31.2, 21.6), 44.9, 48.6, ROOF)
    if not m.near:
        m.block(PANEL, s.box(-5.5, 3, 22.5, 15.4), 47.9, 48.9)
        return
    for k in range(8):
        a, b = -1.75 + k * 3.52, .45 + k * 3.52
        c = b + .45
        for (p, y), (q, z) in (((a, 48.0), (b, 50.1)), ((b, 50.1), (c, 48.0))):
            m.face(PANEL, [(p, 2.8, y), (q, 2.8, z), (q, 15.4, z), (p, 15.4, y)], (y - z, 0, 2))
        for v, q in ((2.8, -1), (15.4, 1)):
            m.face(MESH, [(a, v, 48.0), (c, v, 48.0), (b, v, 50.1)], (0, q, 0))


HERE, POINT = Path(__file__).parent, (529650, 182296)
for near, end in ((True, ""), (False, "-far")):
    m = Centre(near)
    street(m)
    wing(m)
    rest(m)
    m.finish(HERE / f"ucl-student-centre{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
