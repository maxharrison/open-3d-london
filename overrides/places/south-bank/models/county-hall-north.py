"""County Hall North Block. Survey parapet 30 m OD, roof ridges 39 m.
Pale stone with white windows of small panes and a red tiled roof with dormers, as in the photo from the north-east. The
other sides repeat it."""
import numpy as np
from shapely import Point, Polygon, constrained_delaunay_triangles, get_parts
from shapely.geometry.polygon import orient

from waterloo import build


def north(m):
    plan = [(-33.9, 50.9), (36.3, 28.3), (35.7, 21.3), (17.1, -15.7),
            (9, -34.8), (1.3, -54.4), (-3, -56.3), (-33.4, -49.3),
            (-29.4, -33.5), (-12.4, -37.2), (-7.8, -35.3), (13.7, 10.8),
            (18.3, 9.7), (20.5, 17.2), (-39.1, 36.4)]
    m.tint("stone:pale", 0xDDD6C7)
    m.tint("tile", 0x9C5E48)
    for f in m.walls(plan, "stone:pale", 26.3):
        w = f.length
        for z, d in ((4.9, .35), (18.2, .5), (25.7, .6)):
            f.box("stone:pale", 0, w, z, z + .5, 0, d, (4,))
        if w < 3:
            continue
        m.grid(f, 0, w, 0, 4.9, 1, 3.1, 1.6, 1, 2.7, "stone:pale", cols=3, panes=4, depth=.3)
        m.grid(f, 0, w, 5.4, 18.2, 4, 3.1, 1.45, .7, 1.95, "stone:pale", cols=3, panes=4)
        m.grid(f, 0, w, 18.7, 25.7, 2, 3.1, 1.45, .75, 1.95, "stone:pale", cols=3, panes=4)
        if w > 12 and not m.far:
            for i in range(1, round(w / 6.2)):
                x = i * w / round(w / 6.2)
                f.box("white", x - .8, x + .8, 26.8, 29.2, -2.3, -.75, (0, 4))
                f.box("glass", x - .55, x + .55, 27.2, 28.9, -.75, -.72, (0, 1, 4))
                f.box("tile", x - .95, x + .95, 29.2, 29.4, -2.6, -.6, (0, 4))
    # Join both breaks of the pitched roof with inclined planes.
    plan = Polygon(plan)
    eaves = plan.buffer(-.36, join_style="mitre")
    for inset, lo, hi in [(2.5, 26.3, 31.1), (5.5, 31.1, 35)]:
        ridge = plan.buffer(-inset, join_style="mitre")
        for triangle in get_parts(constrained_delaunay_triangles(eaves.difference(ridge))):
            m.add("tile", [(x, lo if eaves.boundary.distance(Point(x, y)) < .001 else hi, -y)
                           for x, y in list(orient(triangle).exterior.coords)[:-1]])
        eaves = ridge
    for shape in get_parts(eaves):
        m.prism("tile", list(shape.exterior.coords)[:-1], 34.95, 35)


build(__file__, north)
