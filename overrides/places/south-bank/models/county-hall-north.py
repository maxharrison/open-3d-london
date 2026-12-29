"""County Hall North Block. Survey parapet 30 m OD, roof ridges 39 m.
The window spacing and masonry courses are estimated."""
import numpy as np
from shapely import Point, Polygon, constrained_delaunay_triangles, get_parts
from shapely.geometry.polygon import orient

from waterloo import build


def north(m):
    plan = [(-33.9, 50.9), (36.3, 28.3), (35.7, 21.3), (17.1, -15.7),
            (9, -34.8), (1.3, -54.4), (-3, -56.3), (-33.4, -49.3),
            (-29.4, -33.5), (-12.4, -37.2), (-7.8, -35.3), (13.7, 10.8),
            (18.3, 9.7), (20.5, 17.2), (-39.1, 36.4)]
    for f in m.walls(plan, "stone", 26.3):
        w = f.length
        f.box("stone", 0, w, 24.8, 25.45, 0, .52)
        if w < 5:
            continue
        m.windows(f, 5.4, 24.5, 6, 3.05, "stone")
        f.box("stock", 0, w, -.1, 4.9, 0, .18)
        if not m.far:
            for x in np.linspace(1.55, w - 1.55, max(1, round(w / 3.1))):
                f.box("glass", x - .88, x + .88, .64, 3.94, .18, .25)
            for h in (4.7, 5, 21.04, 25.6):
                f.box("stone", 0, w, h, h + .16, .15, .42)
    # Join both breaks of the pitched roof with inclined planes.
    plan = Polygon(plan)
    eaves = plan.buffer(-.36, join_style="mitre")
    for inset, lo, hi in [(2.5, 26.3, 31.1), (5.5, 31.1, 35)]:
        ridge = plan.buffer(-inset, join_style="mitre")
        for triangle in get_parts(constrained_delaunay_triangles(eaves.difference(ridge))):
            m.add("roof", [(x, lo if eaves.boundary.distance(Point(x, y)) < .001 else hi, -y)
                           for x, y in list(orient(triangle).exterior.coords)[:-1]])
        eaves = ridge
    for shape in get_parts(eaves):
        m.prism("roof", list(shape.exterior.coords)[:-1], 34.95, 35)


build(__file__, north)
