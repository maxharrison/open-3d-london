"""What the two halves of the Brunswick Centre share. Patrick Hodgkinson designed it, and it opened in 1972.

x runs across the street of shops from west to east, y runs along it to the north-west, and heights count from its paving, which is
24.4 m above the sea. All are in metres. Both rows of flats have the same section, seen in a mirror at x = 51.
The 1 m survey gives this section: floors every 2.65 m, each 1.35 m further back than the one below, a roof at 37.8 m above the sea
over the outer row and at 45.8 m over the inner row, the stair towers up to 51.8 m and every 53 m, and the shops at 28.8 m. It also
gives the rhythm of the winter gardens: 8.8 m of glass and 8.8 m of open balcony. OSM draws the flats 2 to 4 m shorter and narrower
than the survey does. The photos give the shape of the balconies, the towers, the shop fronts and the canopies."""

import numpy as np
import shapely as s
from kit import Front, Model

CONCRETE, PAVING = "stucco:concrete", "stone:paving"     # the page draws render and stone blocks on these
MATERIALS = {"white": (0xC3C1BA, 0, .85), CONCRETE: (0xAAA59B, 0, .9), "glass": (0x75838A, .2, .15), "roof": (0x84827D, 0, .95),
             "dark": (0x303335, 0, .8), "metal": (0xAFBDBD, .2, .6), PAVING: (0xA3A19C, 0, .95)}
START = np.array([530244.55, 182171.78])                # x = 0, y = 0
NORTH = np.array([np.cos(np.radians(111.95)), np.sin(np.radians(111.95))])
EAST = np.array([NORTH[1], -NORTH[0]])
POINT = np.array([530257, 182272])                      # the point of the entries
FOOT = -4.5
LEVELS = [2.8, 5.45, 8.1, 10.75, 13.4, 16.05, 18.7, 21.4]
OUTER = [-3.4, -2.05, -.7, .65, 2]                      # the edge of each floor on the side of the outer street
INNER = [None, 27.9, 26.55, 25.2, 23.85, 22.5, 21.15, 19.8]      # and on the side of the shops
STEP = 17.55                                            # one winter garden and one balcony
TOWERS = (20.5, 74.2, 126.4, 179)                       # the middle of each stair tower
END = 182.7
TALL = 12.6                                             # the west wall of the inner row, behind its open passages


class Shift:
    """Lets the walls of the kit draw into a court, whose places are turned and may be mirrored."""
    def __init__(self, court):
        self.court = court

    def add(self, name, t):
        t = np.asarray(t, float).reshape(-1, 3, 3)
        self.court.add(name, np.stack([t[..., 0], -t[..., 2], t[..., 1]], -1))


class Court:
    """A half of the building. With mirror set, all is drawn the other way round."""
    def __init__(self, far, mirror=False):
        self.m, self.far, self.mirror = Model(MATERIALS), far, mirror

    def quad(self, name, a, b, c, d, look):
        """A face with four corners (x, y, height) that looks the given way."""
        p = np.array([a, b, c, d], float)
        t = np.array([[p[0], p[1], p[2]], [p[0], p[2], p[3]]])
        n = np.cross(p[2]-p[0], p[3]-p[1])
        if np.dot(n, look) < 0:
            t = t[:, ::-1]
        size = np.linalg.norm(np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]), axis=1)
        self.add(name, t[size > 1e-6])

    def add(self, name, t):
        t = np.array(t, float).reshape(-1, 3, 3)
        if self.mirror:
            t[..., 0] = 102-t[..., 0]
            t = t[:, ::-1]
        e = START - POINT + t[..., :1]*EAST + t[..., 1:2]*NORTH
        self.m.add(name, np.stack([e[..., 0], t[..., 2], -e[..., 1]], -1))

    def box(self, name, x0, x1, y0, y1, h0, h1, top=None, under=False, skip=""):
        """A block. skip names sides to leave out: W, E, S, N or T."""
        self.quad(name, (x0, y0, h0), (x0, y1, h0), (x0, y1, h1), (x0, y0, h1), (-1, 0, 0)) if "W" not in skip else None
        self.quad(name, (x1, y0, h0), (x1, y1, h0), (x1, y1, h1), (x1, y0, h1), (1, 0, 0)) if "E" not in skip else None
        self.quad(name, (x0, y0, h0), (x1, y0, h0), (x1, y0, h1), (x0, y0, h1), (0, -1, 0)) if "S" not in skip else None
        self.quad(name, (x0, y1, h0), (x1, y1, h0), (x1, y1, h1), (x0, y1, h1), (0, 1, 0)) if "N" not in skip else None
        self.quad(top or name, (x0, y0, h1), (x1, y0, h1), (x1, y1, h1), (x0, y1, h1), (0, 0, 1)) if "T" not in skip else None
        if under:
            self.quad(name, (x0, y0, h0), (x1, y0, h0), (x1, y1, h0), (x0, y1, h0), (0, 0, -1))

    def flat(self, name, shape, h, down=False):
        """A level face with any outline. h may be a function of the place."""
        for part in s.get_parts(shape):
            if part.geom_type == "Polygon" and part.area > .01:
                for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                    c = [(*q, h(q) if callable(h) else h) for q in list(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                    self.add(name, [c[::-1] if down else c])

    def solid(self, name, shape, h0, h1, top=None, under=False):
        for part in s.get_parts(shape):
            part = s.geometry.polygon.orient(part)
            for ring in (part.exterior, *part.interiors):
                c = list(ring.coords)
                for a, b in zip(c, c[1:]):
                    self.add(name, [[(*a, h0), (*b, h0), (*b, h1)], [(*a, h0), (*b, h1), (*a, h1)]])
        self.flat(top or name, shape, h1)
        if under:
            self.flat(name, shape, h0, True)

    def section(self, name, ring, y, look):
        """An upright face across the building, as a ring of (x, height)."""
        for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(ring))):
            c = np.array([(x, y, h) for x, h in list(t.exterior.coords)[:3]])
            n = np.cross(c[1]-c[0], c[2]-c[0])
            self.add(name, [c if n[1]*look > 0 else c[::-1]])

    # One floor of a stepped side. edge is its front, back the front of the floor above, and way is 1 or -1, for the side it looks to.
    def garden(self, edge, back, f, y0, y1, way):
        """A winter garden: an upright glass front and a glass roof that leans on the floor above."""
        top, high = f+1.8, f+2.42
        self.quad("white", (edge, y0, f-.35), (edge, y1, f-.35), (edge, y1, f+.35), (edge, y0, f+.35), (way, 0, 0))
        self.quad(CONCRETE, (edge, y0, f-.35), (edge, y1, f-.35), (edge-1.6*way, y1, f-.35), (edge-1.6*way, y0, f-.35), (0, 0, -1))
        g = edge-.06*way
        self.quad("glass", (g, y0, f+.35), (g, y1, f+.35), (g, y1, top), (g, y0, top), (way, 0, 0))
        self.quad("glass", (g, y0, top), (g, y1, top), (back, y1, high), (back, y0, high), (way, 0, 1))
        for y, k in ((y0, -1), (y1, 1)):
            self.quad("glass", (g, y, f), (g, y, top), (back, y, high), (back, y, f), (0, k, 0))
            self.quad("white", (back, y, f), (back, y, f+2.35), (back-2.6*way, y, f+2.35), (back-2.6*way, y, f), (0, k, 0))
            self.quad("white", (g, y+.02*k, top-.05), (g, y+.02*k, top+.05), (back, y+.02*k, high+.05), (back, y+.02*k, high-.05), (0, k, 0))
        n = round((y1-y0)/1.1)
        for k in range(n+1):
            y, half = y0+k*(y1-y0)/n, .11 if 2*k == n else .055
            y = min(max(y, y0+half), y1-half)
            self.quad("white", (edge, y-half, f+.35), (edge, y+half, f+.35), (edge, y+half, top), (edge, y-half, top), (way, 0, 0))
            self.quad("white", (edge, y-half, top+.03), (edge, y+half, top+.03), (back, y+half, high+.04), (back, y-half, high+.04), (way, 0, 1))
        self.quad("white", (edge+.02*way, y0, top-.06), (edge+.02*way, y1, top-.06), (edge+.02*way, y1, top+.06), (edge+.02*way, y0, top+.06), (way, 0, 0))

    def balcony(self, edge, back, f, y0, y1, way, fins=True, wall=True):
        """An open balcony: a trough of concrete that leans out below a white edge, a wall with windows and a fin between two flats."""
        deep = back-way
        self.quad("white", (edge, y0, f+.3), (edge, y1, f+.3), (edge, y1, f+.75), (edge, y0, f+.75), (way, 0, 0))
        self.quad(CONCRETE, (edge, y0, f+.3), (edge, y1, f+.3), (edge-.5*way, y1, f-.35), (edge-.5*way, y0, f-.35), (way, 0, -.5))
        self.quad(CONCRETE, (edge-.5*way, y0, f-.35), (edge-.5*way, y1, f-.35), (edge-1.05*way, y1, f-.35), (edge-1.05*way, y0, f-.35), (0, 0, -1))
        self.quad("white", (edge, y0, f+.75), (edge, y1, f+.75), (edge-.15*way, y1, f+.75), (edge-.15*way, y0, f+.75), (0, 0, 1))
        self.quad("white", (edge-.15*way, y0, f+.05), (edge-.15*way, y1, f+.05), (edge-.15*way, y1, f+.75), (edge-.15*way, y0, f+.75), (-way, 0, 0))
        self.quad("roof", (edge-.15*way, y0, f+.05), (edge-.15*way, y1, f+.05), (deep, y1, f+.05), (deep, y0, f+.05), (0, 0, 1))
        if not wall:
            return
        self.quad("white", (deep, y0, f), (deep, y1, f), (deep, y1, f+2.35), (deep, y0, f+2.35), (way, 0, 0))
        for y, k in ((y0, -1), (y1, 1)):                # the ends of this wall, which show beside the solid flats
            self.quad("white", (deep, y, f-.35), (deep, y, f+2.35), (deep-1.6*way, y, f+2.35), (deep-1.6*way, y, f-.35), (0, k, 0))
        n = max(1, round((y1-y0)/4.4))
        for k in range(n):
            c = y0+(k+.5)*(y1-y0)/n
            self.pane(deep, c, min(1.7, (y1-y0)/n-.5), f+.95, f+2.05, way)
        if fins and n > 1:
            c = (y0+y1)/2
            ring = [(edge-.15*way, f+.75), (deep, f+.75), (deep, f+2.3), (back-.35*way, f+2.3)]
            for k in (-1, 1):
                self.quad("white", *((x, c+.08*k, h) for x, h in ring), (0, k, 0))
            self.quad("white", *((x, c+j*.08, h) for x, h, j in ((*ring[0], -1), (*ring[0], 1), (*ring[3], 1), (*ring[3], -1))), (way, 0, .3))

    def pane(self, x, c, wide, h0, h1, way, name="glass"):
        """A window on a wall that looks along x, with a white frame."""
        if not self.far:
            a = x+.03*way
            self.quad("white", (a, c-wide/2-.08, h0-.08), (a, c+wide/2+.08, h0-.08), (a, c+wide/2+.08, h1+.08), (a, c-wide/2-.08, h1+.08), (way, 0, 0))
        a = x+.06*way
        half = .05 if wide > 1.2 and not self.far else 0
        for y0, y1 in ((c-wide/2, c-half), (c+half, c+wide/2)) if half else ((c-wide/2, c+wide/2),):
            self.quad(name, (a, y0, h0), (a, y1, h0), (a, y1, h1), (a, y0, h1), (way, 0, 0))

    def cells(self, y0, y1):
        """The winter gardens of the inner side between two places, and the balconies between them, as (is it glass, from, to)."""
        out, y = [], y0
        for k in range(-1, 12):
            a, b = k*STEP-.5, k*STEP+8.3
            a, b = max(a, y0), min(b, y1)
            if b-a > 1.5:
                if a-y > .3:
                    out.append((False, y, a))
                else:
                    a = y
                out.append((True, a, b))
                y = b
        if y1-y > .3:
            out.append((False, y, y1))
        return out

    def rows(self, edges, levels, spans, way):
        """All floors of one stepped side. spans gives the cells of a floor."""
        if self.far and way < 0:                        # close both ends of the hollow steps
            ring = [q for e, b, f in zip(edges, edges[1:], levels) for q in ((e, f-.35), (e, f+.6), (b, f+.6))]
            ring += [(edges[-1], levels[-1]+2.3), (edges[-1]+3, levels[-1]+2.3), (edges[-1]+3, levels[0]-.35)]
            cells = spans(0, 0)
            self.section("white", ring, cells[0][1], -1)
            self.section("white", ring, cells[-1][2], 1)
        for k, (edge, back, f) in enumerate(zip(edges, edges[1:], levels)):
            cells = spans(k, f)
            if self.far:
                y0, y1 = cells[0][1], cells[-1][2]
                self.quad("white", (edge, y0, f-.35), (edge, y1, f-.35), (edge, y1, f+.6), (edge, y0, f+.6), (way, 0, 0))
                self.quad(CONCRETE, (edge, y0, f+.6), (edge, y1, f+.6), (back, y1, f+.6), (back, y0, f+.6), (0, 0, 1))
                self.quad("white", (back, y0, f+.6), (back, y1, f+.6), (back, y1, f+2.3), (back, y0, f+2.3), (way, 0, 0))
            for glass, y0, y1 in cells:
                if self.far:
                    if glass:
                        self.quad("glass", (edge, y0, f+.6), (edge, y1, f+.6), (back+.03*way, y1, f+2.4), (back+.03*way, y0, f+2.4), (way, 0, 1))
                elif glass:
                    self.garden(edge, back, f, y0, y1, way)
                else:
                    self.balcony(edge, back, f, y0, y1, way)

    def tower(self, c):
        """Two shafts with louvres on top, and landings with white parapets between them."""
        top, back = 27.4, 9.6
        for k in (-1, 1):
            a, b = sorted((c+1.7*k, c+4.3*k))
            self.box(CONCRETE, 3.6, back, a, b, FOOT, top)
            out = c+4.3*k
            # The louvres and the metal above them, on the three outer sides
            for name, h0, h1 in (("dark", 23.7, 24.9), ("metal", 24.9, 27.3)):
                self.quad(name, (3.5, a+(.3 if k > 0 else -.02), h0), (3.5, b+(.02 if k > 0 else -.3), h0), (3.5, b+(.02 if k > 0 else -.3), h1), (3.5, a+(.3 if k > 0 else -.02), h1), (-1, 0, 0))
                y = out+.06*k
                self.quad(name, (3.5, y, h0), (9.2, y, h0), (9.2, y, h1), (3.5, y, h1), (0, k, 0))
            if not self.far:
                for j in range(4):
                    h = 23.85+j*.3
                    self.quad("metal", (3.46, a, h), (3.46, b, h), (3.46, b, h+.08), (3.46, a, h+.08), (-1, 0, 0))
                    y = out+.09*k
                    self.quad("metal", (3.5, y, h), (9.2, y, h), (9.2, y, h+.08), (3.5, y, h+.08), (0, k, 0))
            # The sloping foot, with four slots
            self.quad(CONCRETE, (-1.2, a, 2.8), (-1.2, b, 2.8), (3.6, b, 9.6), (3.6, a, 9.6), (-1, 0, 1))
            for y, look in ((a, -1), (b, 1)):
                self.quad(CONCRETE, (-1.2, y, 2.8), (3.6, y, 2.8), (3.6, y, 9.6), (3.6, y, 9.6), (0, look, 0))
            if not self.far:
                slope = lambda x: 2.8+(x+1.2)*6.8/4.8+.03
                for j in range(4):
                    y = a+.45+j*.5
                    self.quad("dark", (-.7, y, slope(-.7)), (-.7, y+.22, slope(-.7)), (.7, y+.22, slope(.7)), (.7, y, slope(.7)), (-1, 0, 1))
        self.box(CONCRETE, -1.2, 3.6, c-4.5, c+4.5, FOOT, 2.8)
        self.quad("dark", (-1.25, c-1.6, -.45), (-1.25, c+1.6, -.45), (-1.25, c+1.6, 1.9), (-1.25, c-1.6, 1.9), (-1, 0, 0))
        self.box("metal", -1.9, -1.2, c-2, c+2, 2, 2.7, under=True, skip="E")
        self.quad("glass", (-1.2, c-1.7, 2.85), (-1.2, c+1.7, 2.85), (4, c+1.7, 5.3), (4, c-1.7, 5.3), (-1, 0, 1))
        self.box(CONCRETE, back, 12, c-1.7, c+1.7, 13, 25.2)
        self.box("dark", 6.6, 7, c-1.7, c+1.7, 2.8, 21.4, skip="ESN")
        for f in LEVELS[1:]:
            self.box("white", 4.3, 4.6 if not self.far else 6.6, c-1.7, c+1.7, f-.25, f+1, under=not self.far, skip="SN" if self.far else "ESN")
            if not self.far:
                self.quad("roof", (4.6, c-1.7, f), (4.6, c+1.7, f), (6.6, c+1.7, f), (6.6, c-1.7, f), (0, 0, 1))
                self.quad(CONCRETE, (4.6, c-1.7, f-.25), (4.6, c+1.7, f-.25), (6.6, c+1.7, f-.25), (6.6, c-1.7, f-.25), (0, 0, -1))
                self.quad("white", (4.6, c-1.7, f), (4.6, c+1.7, f), (4.6, c+1.7, f+1), (4.6, c-1.7, f+1), (1, 0, 0))

    def end_block(self, y0, y1):
        """The solid flats beside a tower: a lower block and one further back on it."""
        self.box("white", -.6, 6, y0, y1, 2.4, 8.95, "roof")
        self.box("white", 1.9, 6, y0, y1, 8.1, 13.65, "roof")
        for y, k in ((y0, -1), (y1, 1)):                # the ends show the concrete of the frame
            if not self.far:
                self.quad(CONCRETE, (-.6, y+.02*k, 2.8), (6, y+.02*k, 2.8), (6, y+.02*k, 8.95), (-.6, y+.02*k, 8.95), (0, k, 0))
                self.quad(CONCRETE, (1.9, y+.02*k, 8.95), (6, y+.02*k, 8.95), (6, y+.02*k, 13.65), (1.9, y+.02*k, 13.65), (0, k, 0))
        c = (y0+y1)/2
        for x, h, wide in ((-.6, 3.1, y1-y0-2), (-.6, 6.2, 2.4), (1.9, 9.1, y1-y0-2.4), (1.9, 11.4, 2.4)):
            self.pane(x, c, wide, h, h+(1.25 if wide < 3 else 1.35), -1)
        if not self.far:
            for x, h in ((-.6, 5.45), (-.6, 8.05), (1.9, 10.75)):       # joints between the panels
                self.quad(CONCRETE, (x-.02, y0, h), (x-.02, y1, h), (x-.02, y1, h+.05), (x-.02, y0, h+.05), (-1, 0, 0))
            self.balcony(OUTER[0], .4, LEVELS[0], y0, y1, -1, wall=False)
        else:
            self.box("white", OUTER[0], -.6, y0, y1, 2.45, 3.5, CONCRETE, skip="E")

    def base(self, y0, y1):
        """The flats on the ground below the terraces: columns with deep windows between them, above a sloping foot."""
        if self.far:
            self.box(CONCRETE, -3.3, 3.6, y0, y1, FOOT, 2.5)
            n = round((y1-y0)/8.8)
            for k in range(n):
                self.pane(-3.3, y0+(k+.5)*(y1-y0)/n, 5.6, .6, 2.1, -1, "dark")
            return
        self.box(CONCRETE, -3.3, 3.6, y0, y1, FOOT, .3, skip="T")
        self.quad(CONCRETE, (-3.3, y0, .3), (-3.3, y1, .3), (-1.8, y1, .8), (-1.8, y0, .8), (-1, 0, 1))
        self.quad("white", (-1.8, y0, .8), (-1.8, y1, .8), (-1.8, y1, 2.5), (-1.8, y0, 2.5), (-1, 0, 0))
        n = round((y1-y0)/4.4)
        for y, k in ((y0, -1), (y1, 1)):
            self.box(CONCRETE, -3.3, 3.6, y-.001, y+.001, .3, 2.5, skip="WETS" if k > 0 else "WETN")
        for k in range(n+1):
            y = y0+k*(y1-y0)/n
            a, b = max(y-.3, y0), min(y+.3, y1)
            self.box(CONCRETE, -3.3, -1.8, a, b, .3, 2.5, skip="ET")
        for k in range(n):
            self.pane(-1.8, y0+(k+.5)*(y1-y0)/n, 2.4, .95, 2.2, -1)

    def outer(self, spans, way=None):
        """The stepped side to the outer street, in pieces between the towers. way is a passage through the ground floor."""
        for y0, y1 in spans:
            for a, b in ((y0, way[0]), (way[1], y1)) if way and y0 < way[0] < y1 else ((y0, y1),):
                self.base(a, b)
            ends = (5.9, 6.8) if y1-y0 < 30 else (6.9, 6.9)
            self.end_block(y0, y0+ends[0])
            self.end_block(y1-ends[1], y1)
            a, b = y0+ends[0], y1-ends[1]
            if y1-y0 < 30:
                cells = [(True, a, b)]
            else:
                c = (a+b)/2
                cells = [(False, a, a+2.5), (True, a+2.5, a+11.3), (False, a+11.3, b-11.3), (True, b-11.3, b-2.5), (False, b-2.5, b)]
                assert abs(c-(a+b)/2) < .1
            self.rows(OUTER, LEVELS[:4], lambda k, f: cells, -1)
            self.box("white", 1.95, 2.3, a, b, 13.05, 13.75, skip="SN")
            self.box("roof", 2.3, TALL, y0, y1, 13, 13.4, skip="WE")

    def passages(self, y0, y1, h0=13.4, step=4.4):
        """The open passages to the doors of the inner row, with leaning columns before them."""
        self.quad(CONCRETE, (TALL, y0, h0), (TALL, y1, h0), (TALL, y1, 20.2), (TALL, y0, 20.2), (-1, 0, 0))
        self.box("white", 10.9, TALL, y0, y1, 20.1, 21.4, "roof", under=True, skip="E")
        n = round((y1-y0)/step)
        if self.far:
            for f, x in ((16.05, 10.1), (18.7, 10.55)):
                self.box("white", x, TALL, y0, y1, f-.3, f+.9, CONCRETE, under=True, skip="E")
            return
        for f, x in ((16.05, 10.1), (18.7, 10.55)):
            self.box("white", x, x+.2, y0, y1, f-.3, f+.95, skip="")
            self.box(CONCRETE, x+.2, TALL, y0, y1, f-.25, f, "roof", under=True, skip="WESN")
        for k in range(n+1):
            y = min(max(y0+k*(y1-y0)/n, y0+.25), y1-.25)
            self.column(y, 9.3, h0, 11.2, 20.2)
        for f in (13.4, 16.05, 18.7):
            for k in range(n):
                y = y0+(k+.5)*(y1-y0)/n
                self.quad("dark", (TALL-.03, y-1.2, f), (TALL-.03, y-.3, f), (TALL-.03, y-.3, f+2), (TALL-.03, y-1.2, f+2), (-1, 0, 0))
                self.quad("glass", (TALL-.03, y+.3, f+1), (TALL-.03, y+1.5, f+1), (TALL-.03, y+1.5, f+2), (TALL-.03, y+.3, f+2), (-1, 0, 0))

    def column(self, y, x0, h0, x1, h1, half=.22, deep=.65):
        """A column that leans in as it rises."""
        for k in (-1, 1):
            self.quad(CONCRETE, (x0, y+half*k, h0), (x0+deep, y+half*k, h0), (x1+deep, y+half*k, h1), (x1, y+half*k, h1), (0, k, 0))
        self.quad(CONCRETE, (x0, y-half, h0), (x0, y+half, h0), (x1, y+half, h1), (x1, y-half, h1), (-1, 0, 0))
        self.quad(CONCRETE, (x0+deep, y-half, h0), (x0+deep, y+half, h0), (x1+deep, y+half, h1), (x1+deep, y-half, h1), (1, 0, 0))

    def inner(self):
        """The stepped side to the shops, the roof and both ends. The south end leans back."""
        lean = lambda h: -3.6+(h-4.35)*3.9/17.05
        self.rows(INNER[1:], LEVELS[1:7], lambda k, f: self.cells(lean(f), END), 1)
        self.box("white", 19.45, 19.8, .3, END, 21.05, 21.75, skip="SN")
        self.quad("roof", (TALL-.1, .3, 21.4), (19.5, .3, 21.4), (19.5, END, 21.4), (TALL-.1, END, 21.4), (0, 0, 1))
        low, high = lean(4.35), lean(21.4)
        self.quad(CONCRETE, (10.9, low, 4.35), (28, low, 4.35), (19.8, high, 21.4), (10.9, high, 21.4), (0, -1, .2))
        ring = [(9.8, 4), (28, 4), (28, 5.45), (19.8, 21.75), (10.9, 21.4)]
        self.section(CONCRETE, ring, END, 1)
        for f in LEVELS[2:7]:                           # openings in both ends
            y = lean(f+1)-.05
            self.quad("dark", (11.9, y-.13, f+.5), (13.4, y-.13, f+.5), (13.4, y+.13, f+1.6), (11.9, y+.13, f+1.6), (0, -1, .2))
            self.quad("dark", (13, END+.03, f+.5), (14.5, END+.03, f+.5), (14.5, END+.03, f+1.6), (13, END+.03, f+1.6), (0, 1, 0))

    def vent(self, x0, x1, c):
        self.box(CONCRETE, x0, x1, c-2.6, c+2.6, 4.3, 8.7)

    def shops(self, x, y0, y1, way=1, canopy=3.5):
        """The glass front of a row of shops at x, with a white edge above it and a canopy of white cloth."""
        rows = [(0, 4.25), (1.2, 4), (2.5, 3.55), (canopy, 2.95)]
        self.box("white", x-.35, x, y0, y1, 4.05, 5.05)
        self.quad("glass", (x, y0, 0), (x, y1, 0), (x, y1, 3.3), (x, y0, 3.3), (1, 0, 0))
        self.quad("metal", (x, y0, 3.3), (x, y1, 3.3), (x, y1, 4.05), (x, y0, 4.05), (1, 0, 0))
        self.quad(CONCRETE, (x, y0, FOOT), (x, y1, FOOT), (x, y1, 0), (x, y0, 0), (1, 0, 0))
        for (a, h), (b, g) in [(rows[0], rows[-1])] if self.far else zip(rows, rows[1:]):
            c = [(x+a, y0, h), (x+a, y1, h), (x+b, y1, g), (x+b, y0, g)]
            self.quad("white", *c, (.3, 0, 1))
            self.quad("white", *((p, q, r-.05) for p, q, r in c), (-.3, 0, -1))
        if self.far:
            return
        self.quad("white", (x+canopy, y0, 2.9), (x+canopy, y1, 2.9), (x+canopy, y1, 2.97), (x+canopy, y0, 2.97), (1, 0, 0))
        n = round((y1-y0)/4.4)
        for k in range(n+1):
            y = min(max(y0+k*(y1-y0)/n, y0+.12), y1-.12)
            self.box("metal", x, x+.12, y-.12, y+.12, 0, 4.05, skip="WT")
            for (a, h), (b, g) in zip(rows, rows[1:]) if k % 2 == 0 else ():    # ribs and struts
                for j in (-1, 1):
                    self.quad("metal", (x+a, y+.05*j, h-.05), (x+b, y+.05*j, g-.05), (x+b, y+.05*j, g-.17), (x+a, y+.05*j, h-.3), (0, j, 0))
            if k < n:
                self.box("metal", x, x+.05, y+(y1-y0)/n/2-.04, y+(y1-y0)/n/2+.04, 0, 3.3, skip="WTSN")

    def ramp(self, a, b, c, d, ground, steps=0, name=PAVING):
        """A slope from the edge a b at the top, with its height, to c d below. The full file shows steps on it, and the far file is
        what people walk on. Points are (x, y, height)."""
        a, b, c, d = (np.array(q, float) for q in (a, b, c, d))     # a is over d, and b over c
        for p, q, look in ((a, d, a-b), (b, c, b-a)):
            self.quad(CONCRETE, (*p[:2], ground), (*q[:2], ground), q, p, (*look[:2], 0))
        if self.far or not steps:
            self.quad(name, a, b, c, d, (0, 0, 1))
            return
        for k in range(steps):
            p, q = k/steps, (k+1)/steps
            u, w, x, y = a+(d-a)*p, b+(c-b)*p, b+(c-b)*q, a+(d-a)*q
            h, g = u[2]+(y[2]-u[2])/2, (w[2]+x[2])/2
            self.quad(name, (*u[:2], h), (*w[:2], g), (*x[:2], g), (*y[:2], h), (0, 0, 1))
            low = (y[2]-u[2]), (x[2]-w[2])
            self.quad(CONCRETE, (*y[:2], h), (*x[:2], g), (*x[:2], g+low[1]), (*y[:2], h+low[0]), (*(d-a)[:2], 0))

    def corner(self, ring, windows):
        """The low block at the south end, with large windows. windows are pairs of places along its outline."""
        shape = s.geometry.polygon.orient(s.Polygon(ring))
        self.solid("white", shape, FOOT, 5.05, "roof")
        for a, b in windows:
            a, b = np.array(a, float), np.array(b, float)
            w = Front(Shift(self), a, b, np.array(shape.representative_point().coords[0]))
            n = max(1, round(w.width/4.6))
            for k in range(n):
                q = s.box((k+.08)*w.width/n, .35, (k+.92)*w.width/n, 3.3)
                w.relief("glass", q, .04, .04, "none")
                if not self.far:
                    w.relief("metal", s.box((k+.5)*w.width/n-.05, .35, (k+.5)*w.width/n+.05, 3.3), .07, .07, "none")

    def save(self, path):
        self.m.save(path)
