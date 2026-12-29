"""Old Vic. A cream front with five tall windows, five arched ones and a broken pediment with the arms as a plain shape,
dark brick sides with blind arches, and a canopy on white columns. The front and the sides follow photos, the canopy
OSM, and the roofs the survey. All boards are blank."""
import numpy as np
from shapely import LineString, Point, Polygon, box, union_all

from kit import Front
from waterloo import build


def theatre(m):
    m.tint("stucco:cream", 0xEEE8DA)
    m.tint("brick:dark", 0x5C5550)
    m.tint("stucco:blue", 0x47687C)
    ring = [(-26.4, 15.3), (-26.2, 16.6), (-13.6, 25.2), (-12.4, 25.1), (27.1, -8.4), (8.9, -29.9)]
    road = LineString([(-26.4, 15.3), (8.9, -29.9)])
    for f in m.walls(ring, "brick:dark", 14.4):
        w = f.length
        if w < 9:
            f.box("stucco:cream", 0, w, -1, 14.4, 0, .3, (4,))
            continue
        if abs(w - 15.26) < .1:
            continue
        # Waterloo Road has a low band of cream render, the other sides a white ledge.
        cream = road.distance(Point((f.a + f.b) / 2)) < .1
        f.box("stucco:cream" if cream else "white", 0, w, *((-1, 4.3) if cream else (3.9, 4.2)), 0, .45, (4,))
        f.box("brick:dark", 0, w, 13.9, 14.6, 0, .4, (4,))
        n = round(w / 4.4)
        c = (np.arange(n) + .5) * w / n
        if m.far:
            continue
        arches = union_all([f.opening(x, 1.45, 4.9, 13.2, True) for x in c])
        f.relief("brick:dark", box(0, 4.3, w, 13.9).difference(arches), 0, .3)
        for x in c:
            f.relief("brick:dark", Point(x, 11.7).buffer(.95, quad_segs=4).difference(Point(x, 11.7).buffer(.7, quad_segs=4)), 0, .12)
            if cream:
                f.relief("stucco:cream", box(x - 1.9, .1, x + 1.9, 4.2).difference(f.opening(x, 1.5, .1, 3.7, True, 6)), .45, .6)
            f.box("iron", x - .45, x + .45, 6.2, 8, 0, .05, (4,))
    f = Front(m, (-26.2, 16.6), (-13.6, 25.2), (0, 0))
    w = f.length
    f.box("stucco:cream", 0, w, -1, 14.4, 0, .1, (4,))
    c = np.linspace(2.3, w - 2.3, 5)
    tall = [f.opening(x, .72, 5.3, 9.7) for x in c]
    small = [f.opening(x, .42, 11.6, 13.2, True, 6) for x in c]
    if m.far:
        for o in tall + small:
            x0, y0, x1, y1 = o.bounds
            f.box("glass", x0, x1, y0, y1, .1, .46, (4,))
        f.box("stucco:cream", 0, w, -1, 14.4, .1, .4, (4,))
    else:
        f.relief("stucco:cream", box(0, 4.6, w, 14.4).difference(union_all(tall + small)), .1, .45)
        f.box("stucco:cream", 0, w, -1, 4.6, .1, .45, (4,))
        for o in tall:
            f.window(o, .14, 2, 4, .06, .1, wood="white")
            f.surround("white", o, .16, .45, .55)
        for o in small:
            f.window(o, .14, 2, 2, .04, .06, wood="white")
            f.surround("white", o, .1, .45, .52)
        f.box("white", 1.2, w - 1.2, 10.1, 11.1, .45, .53, (4,))
        for a, b in ((1.7, 4.6), (w - 4.6, w - 1.7)):
            f.box("stucco:cream", a, b, 10.35, 10.85, .53, .57, (4,))
    f.box("stucco:cream", -.2, w + .2, 4.4, 4.85, .4, .8, (4,))
    f.box("stucco:cream", -.2, w + .2, 14, 14.5, .4, 1, (4,))
    # A pediment with a gap for the arms.
    pediment = Polygon([(0, 14.5), (w, 14.5), (w / 2 + 1.5, 17), (w / 2 - 1.5, 17)])
    pediment = pediment.difference(union_all([Point(w / 2 + x, 17).buffer(.95, quad_segs=4) for x in (-.6, .6)]))
    f.relief("stucco:cream", pediment, -.2, .5)
    f.relief("stucco:cream", pediment.difference(pediment.buffer(-.35, join_style="mitre")), .5, .8)
    f.box("iron", w / 2 - .6, w / 2 + .6, 15.9, 17.3, .1, .5)
    # The canopy and the doors below it.
    f.box("iron", 1.4, w - 1.4, 4.02, 4.2, .4, 3.1)
    f.box("stucco:blue", 1.2, w - 1.2, 3.4, 4.02, 2.9, 3.12)
    for x in (1.2, w - 1.42):
        f.box("stucco:blue", x, x + .22, 3.4, 4.02, .45, 2.9)
    f.box("white", 1.1, w - 1.1, 3.98, 4.12, .45, 3.24)
    f.box("white", 1.1, w - 1.1, 3.28, 3.42, .45, 3.2)
    for x in np.linspace(1.5, w - 1.5, 6):
        if m.far:
            f.box("white", x - .13, x + .13, -1, 3.3, 2.85, 3.11, (0, 1))
        else:
            f.box("white", x - .2, x + .2, -1, .45, 2.78, 3.18)
            f.lathe("white", x, 2.98, [(.17, .45), (.12, .7), (.11, 2.9), (.2, 3.28)], 8)
    for x in np.linspace(2.6, w - 2.6, 5):
        f.box("iron", x - .85, x + .85, -.3, 2.9, .45, .52, (4,))
    m.prism("roof", [(-19, 13), (-12, 19), (17, -6), (8, -17)], 14.4, 17.1)
    m.prism("brick:dark", [(-3, -10), (9, -25), (23, -9), (10, 1)], 14.4, 19.5, "roof")
    m.prism("roof", [(-8, 1), (-1, -6), (6, 0), (-2, 7)], 17, 20.2)


build(__file__, theatre)
