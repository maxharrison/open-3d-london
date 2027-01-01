"""What the offices and the flats of Central Saint Giles share. Renzo Piano designed them, and they opened in 2010.

OSM has every part of the plan with its floors and its colour. The 1 m survey gives the height of the roofs, and a floor is 4 m high
in the offices and 3 m in the flats. The coloured fronts are screens of glazed terracotta before walls of glass. The photos give
their windows, the pairs of upright fins between them and the bars over them. The windows were counted, so their pitch is right
within a few centimetres. The colours come from the photos."""

import numpy as np
import shapely as s
from kit import Front, Model

MATERIALS = {"red": (0x98362A, 0, .5), "orange": (0xAF5632, 0, .5), "yellow": (0xBD912F, 0, .5), "green": (0x73893D, 0, .5), "grey": (0x86898D, 0, .55),
             "glass": (0x46525E, .3, .1), "frame": (0x5A6066, .3, .5), "roof": (0x7A776B, 0, .95)}
FOOT = -4
FIRST = 5.0                                             # the top of the ground floor
THICK = .45                                             # a screen, from its front to the wall of glass behind it


class Block:
    def __init__(self, far, lift):
        self.m, self.far, self.lift = Model(MATERIALS), far, lift

    def flat(self, name, shape, h, down=False):
        for part in s.get_parts(shape):
            if part.geom_type == "Polygon" and part.area > .02:
                for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                    c = [(q[0], h, -q[1]) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                    self.m.add(name, [c[::-1] if down else c])

    def walls(self, name, shape, h0, h1):
        for part in s.get_parts(shape):
            if part.geom_type != "Polygon":
                continue
            part = s.geometry.polygon.orient(part)
            for r in (part.exterior, *part.interiors):
                c = np.asarray(r.coords)
                for a, b in zip(c, c[1:]):
                    a0, b0, b1, a1 = ((q[0], h, -q[1]) for q, h in ((a, h0), (b, h0), (b, h1), (a, h1)))
                    self.m.add(name, [[a0, b0, b1], [a0, b1, a1]])

    def stack(self, parts, storey, screens, base=FIRST):
        """Pile up parts, each with its outline, its bottom and its top, without walls inside. Floors and posts show where no screen
        covers the glass."""
        tidy = lambda q, by: s.simplify(q.buffer(.03, join_style="mitre").buffer(-.03, join_style="mitre"), by)
        cuts = sorted({h for _, lo, hi in parts for h in (lo, hi)})
        bands = [(a, b, tidy(s.union_all([s.Polygon(r) for r, lo, hi in parts if lo <= a and hi >= b]), .9 if self.far else .02)) for a, b in zip(cuts, cuts[1:])]
        cover = lambda h: s.union_all([s.LineString([a, b]).buffer(.75, cap_style="square") for _, a, b, lo, hi in screens if hi > h+1] or [s.Point(0, 1e4)])
        before = s.Polygon()
        for k, (a, b, shape) in enumerate(bands):
            above = bands[k+1][2] if k+1 < len(bands) else s.Polygon()
            self.walls("glass", shape, a, b)
            self.flat("roof", shape.difference(above), b)
            self.flat("grey", shape.difference(before), a, True)
            before = shape
            free = s.union_all([p.exterior for p in s.get_parts(shape)]).difference(cover(a))
            lines = [q for q in s.get_parts(s.line_merge(free)) if q.length > .6]
            floors = [base+storey*j for j in range(30) if a-.1 < base+storey*j < b-.5] + [b]
            for line in lines:
                c = np.asarray(line.coords)
                for p, q in zip(c, c[1:]):
                    size = np.linalg.norm(q-p)
                    if size < .3:
                        continue
                    t = (q-p)/size
                    if not shape.contains(s.Point((p+q)/2 + np.array([-t[1], t[0]])*.05)):
                        p, q, t = q, p, -t
                    f = Front(self.m, p, q, (p+q)/2 + np.array([-t[1], t[0]]))
                    for h in floors:
                        if self.far:
                            if h == b or round((h-base)/storey) % 4 == 0:
                                f.relief("frame", s.box(0, h-.5, size, h), .04, .04, "none")
                        else:
                            f.box("frame", 0, size, h-.4, h, -.02, .07, (4,))
                    if not self.far:
                        n = max(1, round(size/1.45))
                        for j in range(n+1):
                            f.box("frame", max(j*size/n-.04, 0), min(j*size/n+.04, size), a, b, -.02, .06, (0, 1, 4))

    def ground(self, shape, posts):
        """The ground floor: glass a step behind the fronts, and round posts under them."""
        self.walls("glass", shape, FOOT, FIRST)
        for part in s.get_parts(shape):
            c = np.asarray(s.geometry.polygon.orient(part).exterior.coords)
            for a, b in zip(c, c[1:]):
                size = np.linalg.norm(b-a)
                if size < .8:
                    continue
                f = Front(self.m, a, b, a + (b-a)/2 + np.array([a[1]-b[1], b[0]-a[0]]))
                f.relief("frame", s.box(0, FIRST-.9, size, FIRST), .04, .04, "none")
                if not self.far:
                    n = max(1, round(size/2.6))
                    for k in range(n+1):
                        f.box("frame", max(k*size/n-.05, 0), min(k*size/n+.05, size), FOOT, FIRST-.9, 0, .08, (0, 1, 4))
                    f.box("frame", 0, size, FOOT, .25, 0, .1, (0, 4))
        if self.far:
            return
        for x, y, h in posts:
            t = np.arange(8)*np.pi/4
            c = [(x+.28*np.cos(q), y+.28*np.sin(q)) for q in t]
            self.walls("grey", s.Polygon(c), FOOT, h)

    def screen(self, name, a, b, lo, hi, rows, columns, first, storey, tall=2.45, sill=.75):
        """One coloured front from a to b, with rows and columns of windows. first is the height of the lowest floor."""
        a, b = np.array(a, float), np.array(b, float)
        t = (b-a)/np.linalg.norm(b-a)
        inside = np.array([-t[1], t[0]])
        f = Front(self.m, a, b, a+inside)
        size, pitch = f.width, f.width/columns
        gap = min(.62*pitch, 1.3)
        # The screen is a box, with its glass a little behind its face
        top = [a, b, b+inside*THICK, a+inside*THICK]
        ring = s.Polygon(top)
        self.flat(name, ring, hi)
        self.flat(name, ring, lo, True)
        for p, q in zip(top[1:], top[2:]+top[:1]):
            w = Front(self.m, p, q, ring.centroid.coords[0])
            w.relief(name, s.box(0, lo, w.width, hi), 0, 0, "none")
        spots = [(k+.5)*pitch for k in range(columns)]
        floors = [first+storey*k for k in range(rows)]
        if self.far:
            f.relief(name, s.box(0, lo, size, hi), 0, 0, "none")
            for h in floors:                            # each row of windows is one pane, as large as all of them together
                f.relief("glass", s.box(pitch*.3, h+sill+tall*.2, size-pitch*.3, h+sill+tall*.82), .03, .03, "none")
            return
        deep = -.28
        f.relief("glass", s.box(0, lo, size, hi), deep, deep, "none")
        edges = [0, *(q for x in spots for q in (x-gap/2, x+gap/2)), size]
        for x0, x1 in zip(edges[::2], edges[1::2]):     # the piers, from the bottom to the top
            f.box(name, x0, x1, lo, hi, deep, 0, (0, 1, 4))
            if x0 == 0 or x1 == size:
                continue
            c, w = (x0+x1)/2, min(.2, (x1-x0)*.3)
            for k in (-1, 1):
                f.box(name, c+k*w-.045, c+k*w+.045, lo+.35, hi-.4, 0, .13, (0, 4))
        marks = [lo, *(q for h in floors for q in (h+sill, h+sill+tall)), hi]
        for h0, h1 in zip(marks[::2], marks[1::2]):     # the bands between the windows, with laps like boards
            f.box(name, 0, size, h0, h1, deep, 0, (3, 4, 5))
            n = max(1, round((h1-h0)/.36))
            for k in range(n):
                h = h0+(k+.5)*(h1-h0)/n
                f.relief(name, s.box(0, h-.05, size, h+.05), .045, .045, "none")
        for h in floors:                                # bars across the upper part of the windows, and a rail below
            for q in (h+sill+tall-.22, h+sill+tall-.5, h+sill+.45):
                f.box(name, 0, size, q-.045, q+.045, .02, .1, (4, 3, 5))

    def save(self, path):
        for parts in self.m.tris.values():
            for part in parts:
                part[..., 1] += self.lift
        self.m.save(path)
