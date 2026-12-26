"""King William Court, the western domed court, with the Painted Hall. The parts that it shares with Queen Mary Court are in courts.py.
u counts from the middle of the walk towards the west here."""
import sys
from pathlib import Path

import numpy as np
import shapely as s

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from courts import AGED, BALUSTRADE, DEEP, PARAPET, SILL, TOP, Court, rail, simple

SIGN, POINT = -1, (538602, 177865)
NORTH = [35.9 + 4.2 * k for k in range(11)]         # windows of the Painted Hall
SOUTH = [37.5 + 4.07 * k for k in range(9)]         # windows of the south wing
BAYS = (7.3, 11.2, 32.4, 36.3)                      # windows of the west range, along its front
LINK = 10.6                                         # roof of the low links beside the west range
STACKS = [(u, v) for u in (47.2, 59.3) for v in (-84.6, -69.4)]
WEST_STACKS = [(82.3, -52.2), (82.3, -25.4), (73.2, -52), (73.2, -41.2), (73.2, -36.7), (73.2, -25.1), (73.2, -19.4)]


def west_end(m, a, b, inside):
    """The brick ends on the lawn: three great windows, stone corners and a curved gable with a carved panel."""
    F = m.front(a, b, inside)
    n = F.length
    c = [n / 2 - 6.5, n / 2, n / 2 + 6.5]
    holes = []
    for q in c:
        holes.append(m.window(F, q, 2.2, 3.72, 9.4, 1, (4, 6), "lead", .42, .4))
        holes.append(m.window(F, q, 2.2, SILL, 13.85, .28, (4, 4), "lead", .34, .4))
        holes.append(m.window(F, q, 2.1, -.6, 2.35, .5, (3, 4), "dark", 0, .4) if q != c[1] else m.window(F, q, 1.9, -2.2, 2.35, .5, (1, 1), "dark", 0, .4, fill="dark"))
        F.relief("stone", m.head(q, 3.6, 13.6, 14.6, .5).difference(m.head(q, 3.1, 12, 14.32, .4)), 0, .4)
    F.box("stone", c[1] - 1.3, c[1] + 1.3, .05, .5, -.2, .12, (4,))
    m.wall(F, "brick", 1.6, n - 1.6, -.2, TOP, holes)
    m.wall(F, "stone", 0, n, DEEP, -.2, holes)
    for p, q in ((0, 1.6), (n - 1.6, n)):
        m.wall(F, "stone", p, q, -.2, TOP)
        m.quoins(F, p, q, -.2, 10.4, .14, 1.13)
        F.box("stone", p, q, SILL, 15.35, 0, .1, (4,))
    for p, q in ((1.6, c[0] - 1.05), (c[0] + 1.05, c[1] - 1.05), (c[1] + 1.05, c[2] - 1.05), (c[2] + 1.05, n - 1.6)):
        F.box("stone", p, q, 1.55, 1.8, 0, .16, (4,))
    F.box("stone", 0, n, 3.3, 3.7, 0, .24, (4,))
    F.sweep("stone", [(0, 10.45), (.15, 10.5), (.5, 10.75), (.5, SILL), (0, SILL)], -.5, n + .5)
    F.sweep("stone", [(0, 15.35), (.1, 15.35), (.2, 15.6), (.52, 15.64), (.62, 15.9), (.62, TOP), (-.7, TOP)], -.62, n + .62)
    # The carved panel is a plain sunk field with one low step
    oval = s.Polygon([(n / 2 + 3.9 * np.cos(t), TOP + .05 + 2.35 * np.sin(t)) for t in np.linspace(0, np.pi, 11)])
    light = s.Polygon([(n / 2 + .85 * np.cos(t), 17.2 + .5 * np.sin(t)) for t in np.arange(10) * np.pi / 5])
    m.pediment(F, n / 2, 9.0, rise=3.5, hole=oval, back=8, arc=True)
    F.reveal("stone", oval, -.25)
    F.relief(AGED, oval.difference(light), -.25, -.25, "none")
    F.relief("glass", light, -.3, -.3, "none")
    F.relief("stone", light.buffer(.22, join_style="mitre").difference(light), -.25, .05)
    carved = s.Polygon([(n / 2 + 3.3 * np.cos(t), TOP + .2 + 1.95 * np.sin(t)) for t in np.linspace(0, np.pi, 9)])
    F.relief("stone", carved.difference(light.buffer(.4, join_style="mitre")), -.25, -.08)
    for p in (0, n - 2.6):
        F.box("stone", p, p + 2.6, TOP, 17.55, -1.4, -.02)
        F.box("stone", p, p + 2.6, 17.55, 17.8, -1.4, .15)
    m.hexa("stone", [F.at(n / 2 + x, y, d) for y in (19, 20.6) for x, d in ((-.7, -.1), (.7, -.1), (.7, -1.4), (-.7, -1.4))])


def west_front(m):
    """The range between the ends: brick with stone corners, and a stone centre with four giant columns."""
    F = m.front((84.5, -16.7), (84.5, -60.3), (70, -38))
    n = F.length
    holes = []
    for c in BAYS:
        holes += [m.window(F, c, 1.3, -.9, 1.7, 0, (3, 4), trim=.0), m.window(F, c, 1.3, 3.9, 7.2, 0, (3, 6), trim=.2),
                  m.window(F, c, 1.3, 8.6, 9.8, 0, (3, 3), trim=.2), m.window(F, c, 1.3, 11.7, 13.1, 0, (3, 3), trim=.2)]
    for p, q in ((5.2, 13.8), (29.9, n - 5.2)):
        m.wall(F, "brick", p, q, -.9, 13.7, holes)
        for x, tooth in ((p, .4), (q - .8, -.4)):
            m.quoins(F, x, x + .8, 2.1, 13.7, .06, 1.17, tooth=tooth)
    m.wall(F, "stone", 5.2, n - 5.2, DEEP, -.9)
    for p, q in ((0, 5.2), (n - 5.2, n)):
        m.wall(F, "stone", p, q, DEEP, 13.7)
        F.box("stone", p, q, -1, 1.5, 0, .35, (4,))
        for x in (p + .35, p + 3.15):
            m.order(F, [(x, x + 1.7)], 1.5, 13.7, .3)
    for p, q in ((5.2, 13.8), (29.9, n - 5.2)):
        F.box("stone", p, q, 1.8, 2.1, 0, .14, (4,))
    m.wall(F, "stone", 0, n, 13.7, TOP)
    F.box("stone", 0, n, 13.7, 14.3, 0, .32, (4,))
    m.eaves((84.5, -16.7), (84.5, -60.3), (70, -38), past=(.62, .62))
    for a, b in ((-17.1, -16.7), (-60.3, -59.9)):       # the ends of the range, above the lower links
        m.box("stone", 69.9, 84.5, a, b, LINK - .2, PARAPET - .1)
    # Giant stone centre
    G = m.front((85.0, -30.5), (85.0, -46.6), (70, -38))
    holes = []
    for c in (3.75, 8.05, 12.35):
        holes += [m.window(G, c, 1.5, 3.9, 7.4, 0, (3, 6), trim=.25), m.window(G, c, 1.4, 9.4, 12.2, 0, (3, 5), trim=.25)]
        holes.append(m.window(G, c, 1.5, -1, 1.4, 0, (3, 4)) if c != 8.05 else m.window(G, c, 1.8, -2.2, 1.5, 0, (1, 1), fill="dark", trim=.3))
    m.wall(G, "stone", 0, 16.1, DEEP, TOP, holes)
    for a in (30.5, 46.6):
        m.wall(m.front((84.4, -a), (85.9, -a), (84.9, -38)), "stone", 0, 1.5, DEEP, TOP)
    for c in (1.35, 5.9, 10.2, 14.75):
        G.box("stone", c - 1.05, c + 1.05, DEEP, 1.6, 0, 1.25, (0, 4))
        G.lathe("stone", c, .3, [(.98, 1.6), (.8, 2.1), (.66, 12.75), (.95, 13.3)], 8)
        G.box("stone", c - 1, c + 1, 13.3, 13.7, 0, 1.25, (4,))
    G.box("stone", 0, 16.1, 13.7, 15.4, 0, 1.0, (1, 4))
    for k in range(5):
        G.box("stone", .95 + k * 3.4, 1.65 + k * 3.4, 14.4, 15.4, 1.0, 1.12, (0, 1, 4))
    G.sweep("stone", [(1.0, 15.35), (1.2, 15.4), (1.35, 15.6), (1.75, 15.65), (1.9, 15.95), (1.9, 16.1), (0, 16.1)], 0, 16.1)
    G.box("stone", 2.6, 13.5, 16.1, 19.2, -2.5, .75, (0,))
    G.box("stone", 2.3, 13.8, 19.2, 19.65, -2.8, 1.05)
    # The brick links on both sides, and the walls of the wings above them
    for a, b in ((-10.4, -16.7), (-60.3, -66.7)):
        F = m.front((82, a), (82, b), (70, (a + b) / 2))
        c = F.length / 2
        m.wall(F, "brick", 0, F.length, DEEP, LINK, [m.window(F, c, 2, 3.9, 9, 1, (4, 7), "lead", .35), m.window(F, c, 1.8, -.6, 2, .3, (3, 3), "lead")])
        F.box("stone", 0, F.length, 3.3, 3.6, 0, .16, (4,)); F.box("stone", 0, F.length, LINK, 11.0, -.4, .3)
        v = b if a > -30 else a
        H = m.front((82, v), (84.5, v), (83, v - (1 if a > -30 else -1)))
        m.wall(H, "stone", 0, H.length, DEEP, TOP)
        G = m.front((82, a if a > -30 else b), (83.8, a if a > -30 else b), (83, a + 3 if a > -30 else b - 3))
        m.wall(G, "stone", 0, G.length, DEEP, TOP)
        m.box("lead", 72, 82.1, b, a, LINK - .2, LINK)
        w, k = (a, 5) if a > -30 else (b, -5)
        m.wall(m.front((72.2, w), (82, w), (75, w + k)), "brick", 0, 9.8, LINK - .2, TOP)
        m.eaves((72.2, w), (83.8, w), (75, w + k))


def wings(m):
    F = m.front((34.3, 10), (83.8, 10), (50, 0))
    c = [u - 34.3 for u in NORTH]
    m.great_bays(F, c, 0, 49.5, skip=1, door=c[10])
    m.quoins(F, 47.9, 49.5, -1.6, 10.4, .12, 1.2)
    m.eaves((34.3, 10), (83.8, 10), (50, 0), rail=rail(c[:10], 46.6), pitch=1, past=(0, .62))
    west_end(m, (83.8, 10), (83.8, -10.4), (70, 0))
    west_end(m, (83.6, -66.7), (83.6, -87.1), (70, -77))
    west_front(m)
    # The road front
    F = m.front((34.9, -86.9), (83.6, -86.9), (50, -70))
    c = [u - 34.9 for u in SOUTH]
    m.plain_bays(F, c, 0, 36.2, door=c[4])
    m.eaves((34.9, -86.9), (71.1, -86.9), (50, -70))
    m.corner_bay(F, 36.2, 48.7)
    # The courtyard: brick with stone trimmings
    F = m.front((34.3, -10.2), (72.2, -10.2), (50, 0))
    c = [u - 34.3 for u in NORTH[:9]]
    m.great_bays(F, c, 0, 37.9, "brick", detail=False)
    m.eaves((34.3, -10.2), (72.2, -10.2), (50, 0), rail=rail(c, 37.9), pitch=1.1)
    F = m.front((34.9, -67.1), (72.2, -67.1), (50, -80))
    m.plain_bays(F, [u - 34.9 for u in SOUTH], 0, 37.3, "brick", False)
    m.eaves((34.9, -67.1), (72.2, -67.1), (50, -80))
    F = m.front((69.9, -16.8), (69.9, -60.4), (75, -38))
    m.plain_bays(F, [3.2, 7.4, 14.6, 18.2, 21.8, 25.4, 29, 36.2, 40.4], 0, F.length, "brick", False, door=21.8)
    m.eaves((69.9, -16.8), (69.9, -60.4), (75, -38))
    G = m.front((69.9, -27.1), (69.9, -50), (75, -38))
    for p, q in ((0, 2.2), (4.5, 6.2), (16.7, 18.4), (20.7, 22.9)):
        G.box("stone", p, q, DEEP, 13.7, 0, 1.2, (0, 1, 4))
    G.box("stone", 0, 22.9, 13.7, 15.4, 0, 1.4, (4,))
    G.box("stone", -.3, 23.2, 15.4, 16.1, 0, 1.9, (4,))
    for a, b in ((-10.2, -16.8), (-60.4, -67.1)):
        F = m.front((72.2, a), (72.2, b), (75, a))
        m.wall(F, "brick", 0, F.length, DEEP, LINK); F.box("stone", 0, F.length, LINK, 11.0, -.4, .2)
        for v in (a, b):
            if abs(v + 38) < 25:
                H = m.front((72.2, v), (69.9, v), (71, -38))
                m.wall(H, "stone", 0, H.length, DEEP, TOP)
    # Roofs and chimneys
    m.roof(34.2, 82.6, -9.8, 9.7, 16.05, 19.2, 6.6, (False, False))
    m.roof(25.5, 82.4, -86.5, -67.4, 16.1, 19.25, 6.6, (False, False))
    m.roof(70.4, 84.0, -56.8, -20.2, 16.2, 19.05, 6.4)
    m.flat("lead", s.box(70, -60.1, 84.4, -16.9), 16.5)
    for u, v in STACKS + WEST_STACKS:
        m.chimney(u, v, 19.8)


def far(m):
    for a in ((34.3, 83.8, -10.2, 10.1), (34.9, 83.6, -87.1, -66.8)):
        m.box("stone", *a, DEEP, 16.9, "lead", True)
        m.hip(a[0] - .2, a[1] - .2, a[2] + .3, a[3] - .3, 16.4, 19.2, 6.4)
        F = m.front((a[1] + .06, a[3]), (a[1] + .06, a[2]), (60, a[2] + 5))
        m.wall(F, "brick", 1.6, F.length - 1.6, .2, 10.5); m.wall(F, "brick", 1.6, F.length - 1.6, SILL, 15.4)
        n = F.length / 2
        for h, k, w in ((3.72, 9.2, 2.1), (SILL, 13.8, 2.2), (-.6, 2.2, 2.1)):
            m.lights(F, (n - 6.5, n, n + 6.5), w, h, k)
        m.arch(a[1] + .5, n * 2 - 2.6, (a[2] + a[3]) / 2, TOP - .1, 3.5)
    m.box("brick", 70, 84.5, -60.4, -16.7, DEEP, PARAPET, "lead", True)
    m.hip(70.4, 84, -56.8, -20.2, PARAPET, 19.05, 5.5)
    m.box("brick", 72.2, 82, -67, -10, DEEP, 10.9, "lead", True)
    m.box("stone", 68.5, 86.1, -46.6, -30.5, 13.7, 16.1, under=True)
    m.box("stone", 82.5, 85.9, -44, -33, 16, 19.65, under=True)
    m.box("stone", 80, 85, -46.6, -30.5, DEEP, 13.8)
    for v in (-31.85, -36.4, -40.7, -45.25):
        m.box("stone", 84.8, 85.9, v - .75, v + .75, DEEP, 13.8)
    for v in (-19.3, -57.7):
        m.box("stone", 80, 84.85, v - 2.6, v + 2.6, DEEP, PARAPET)
    F = m.front((84.5, -16.7), (84.5, -60.3), (70, -38))
    for a, b in ((-.9, 1.7), (3.9, 7.2), (8.6, 9.8), (11.7, 13.1)):
        m.lights(F, BAYS, 1.4, a, b)
    m.box("stone", 34.3, 81, 9.5, 10.12, 16.6, BALUSTRADE, under=True)
    m.gable((71, -87.4), (83.7, -87.4), (0, 6), TOP, 3.3)
    F = m.front((34.3, 10.1), (84, 10.1), (50, 0))
    c = [u - 34.3 for u in NORTH]
    m.lights(F, c[1:], 1.9, 3.95, 9); m.lights(F, c, 2, 11.5, 14.1)
    F = m.front((34.9, -87.1), (83.6, -87.1), (50, -70))
    c = [u - 34.9 for u in SOUTH] + [42.4]
    m.lights(F, c, 1.45, 12.1, 14.4); m.lights(F, c[1:], 1.4, 4, 7)
    F = m.front((34.3, -10.25), (72, -10.25), (50, 0))
    m.wall(F, "brick", 0, 37.7, 3.5, 15.3)
    m.lights(F, [u - 34.3 for u in NORTH[:9]], 2, 11.5, 14.1)
    for u, v in STACKS + WEST_STACKS:
        m.box("stone", u - .8, u + .8, v - .8, v + .8, 16.4, 19.8)


if __name__ == "__main__":
    m = Court(SIGN, POINT)
    m.court_window = "arch"
    m.shared("brick")
    wings(m)
    m.save(HERE / "king-william-court.glb")
    simple(SIGN, POINT, far).save(HERE / "king-william-court-far.glb")
