"""The London Edition on the corner of Berners Street and Eastcastle Street, built as the Berners Hotel in 1908: a white stone ground floor with
round arches and a portico, red brick with white windows above it, and a steep slate roof with dormers and broad chimneys.

OSM way/44521980 and way/430876296 give the plan, and the 1 m survey the roofs. One front runs over both outlines. A camera fitted to a photo
of the corner, with its horizon read from the joints of the stone, gives the front in Berners Street within about .3 m. The front in Eastcastle
Street is placed between the corner, the passage to Berners Place and the east end. NOTES.md says what is guessed. The ground is 26.75 m above
the sea."""
from pathlib import Path

import numpy as np
import shapely as s
import shapely.affinity
from kit import Front, Model

STONE, JOINT, BRICK = "stone", "stone:dark", "brick"
MATERIALS = {STONE: (0xCDC7B8, 0, .85), JOINT: (0x8F897C, 0, .9), BRICK: (0xA06354, 0, .9), "glass": (0x3A444A, .15, .2), "sash": (0xD9D7CF, 0, .6),
             "slate": (0x62665F, 0, .85), "iron": (0x26282A, .1, .6), "lead": (0x7D8084, .1, .7)}
FOOT = -3
O = np.array([529400-529430, 181380-181410])
at = lambda *q: np.array(q, float)+O
HOTEL = s.Polygon([at(*q) for q in ((60.9, 53.2), (62.9, 48.7), (60, 47.2), (61.1, 44.4), (75.7, 50.9), (80.7, 39.5), (65, 32.6), (59.1, 30.1), (54.3, 28), (51.6, 34.1), (49.1, 33),
                                    (45.9, 31.4), (43.8, 30.6), (48.8, 19.5), (51.2, 14), (42.2, 10), (41.6, 11.3), (31.9, 7), (21.4, 2.4), (6.7, 36.7))])
SOUTH = s.Polygon([at(*q) for q in ((31.9, 7), (41.6, 11.3), (42.2, 10), (51.2, 14), (54.3, 7.2), (45.5, 3.4), (24.9, -5.7), (21.4, 2.4))])
K, B, E = at(6.7, 36.7), at(24.9, -5.7), at(60.9, 53.2)     # the corner, the south end of Berners Street and the east end of Eastcastle Street
LONG, WIDE = np.linalg.norm(B-K), np.linalg.norm(E-K)
IN = at(35, 20)
GROUND, RAIL, EAVES, PARAPET, ROOF = 8.05, 9.0, 20.4, 21.3, 24.3        # heights of the cornices and of the flat roof
LOWER, MIDDLE, UPPER = (9.15, 11.9), (12.8, 15.0), (16.2, 18.2)       # the three rows of windows in the brick
PASS = (33.9, 37.5, 3.9)                                # the passage to Berners Place: its sides along Eastcastle Street, and its height


def solid(m, name, shape, lo, hi, top=None, under=False):
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon" or part.area < .03:
            continue
        part = s.geometry.polygon.orient(part)
        for ring in (part.exterior, *part.interiors):
            c = np.asarray(ring.coords)
            for a, b in zip(c, c[1:]):
                p, q, r, t = (a[0], lo, -a[1]), (b[0], lo, -b[1]), (b[0], hi, -b[1]), (a[0], hi, -a[1])
                m.add(name, [[p, q, r], [p, r, t]])
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
            m.add(top or name, [[(q[0], hi, -q[1]) for q in c]])
            if under:
                m.add(name, [[(q[0], lo, -q[1]) for q in c[::-1]]])


def arch(c, r, lo, spring, n=10):
    t = np.linspace(0, np.pi, n+1)
    return s.Polygon([(c-r, lo), (c+r, lo), *zip(c+r*np.cos(t), spring+r*np.sin(t))])


class Wall(Front):
    def cornice(self, name, s0, s1, h0, h1, depth, d0=0, ends=True):
        if self.far:                                    # a plain step in the simple file
            self.box(name, s0, s1, h0+.4*(h1-h0), h1, d0, d0+depth*.9, (4,))
        else:
            super().cornice(name, s0, s1, h0, h1, depth, d0, ends)

    def __init__(self, m, a, b, far):
        super().__init__(m, a, b, IN)
        self.far, self.holes, self.frames = far, [], []

    def sash(self, c, half, lo, hi, style="plain"):
        """A white sash window in a stone frame. A hooded one has a small cornice, one with ears stands on two brackets."""
        q = s.box(c-half, lo, c+half, hi)
        if self.far:
            self.relief("glass", q, .05, .05, "none")
            return
        self.holes.append(q)
        self.reveal(STONE, q, -.16)
        self.relief("glass", q, -.16, -.16, "none")
        mid = (lo+hi)/2
        self.relief("sash", q.difference(q.buffer(-.07, join_style="mitre")), -.12, -.12, "none")
        self.box("sash", c-half, c+half, mid-.04, mid+.04, -.16, -.09, (3, 4, 5))
        self.relief(STONE, s.box(c-half-.22, lo-.05, c+half+.22, hi+.22).difference(q), 0, .1)
        self.box(STONE, c-half-.27, c+half+.27, lo-.17, lo-.04, 0, .17, (4,))
        if style == "hood":
            self.box(STONE, c-half-.2, c+half+.2, hi+.22, hi+.4, 0, .12, (4,))
            self.box(STONE, c-half-.36, c+half+.36, hi+.4, hi+.55, 0, .3, (4,))
        if style == "ears":
            for x in (c-half-.1, c+half+.1):
                self.box(STONE, x-.11, x+.11, lo-.42, lo-.17, 0, .15, (4,))

    def tall_arch(self, c, r):
        """A window of the ground floor: a round head of glass, a carved band, and a tall sash below."""
        q = arch(c, r, 1.3, 4.9, 4 if self.far else 10)
        if self.far:
            self.relief("glass", q, .04, .04, "none")
            return
        self.holes.append(q)
        self.reveal(STONE, q, -.3)
        self.relief("glass", q, -.3, -.3, "none")
        self.box(STONE, c-r, c+r, 4.5, 4.85, -.3, -.08, (3, 4, 5))
        for x in (c-r+.05, c+r-.05):
            self.box("sash", x-.05, x+.05, 1.3, 4.5, -.3, -.22, (0, 1, 4))
        self.box("sash", c-r, c+r, 2.75, 2.85, -.3, -.2, (3, 4, 5))
        self.box(STONE, c-r-.08, c+r+.08, 1.12, 1.3, -.1, .14, (4,))
        self.box(STONE, c-.17, c+.17, 4.9+r-.1, 6.35, 0, .16, (4,))     # the keystone with a head
        self.bump(STONE, c, 6.0, .22, .16, .2, 6)

    def rustic(self, x0, x1, hi, skip=()):
        """Deep joints in the stone."""
        if self.far:
            return
        free = s.union_all([q.buffer(.05) for q in (*self.holes, *skip)]) if self.holes or skip else s.Polygon()
        for h in np.arange(1.35, hi, .56):
            self.relief(JOINT, s.box(x0, h-.03, x1, h+.03).difference(free), .006, .006, "none")

    def finish(self, name, x0, lo, x1, hi):
        self.relief(name, s.box(x0, lo, x1, hi).difference(s.union_all(self.holes) if self.holes else s.Polygon()), 0, 0, "none")

    def top(self, x0, x1):
        """The cornice below the roof with its balustrade."""
        self.box(STONE, x0, x1, 18.75, 19.0, 0, .12, (4,))
        self.cornice(STONE, x0, x1, 19.4, EAVES, .7)
        self.box(STONE, x0, x1, 19.0, 19.4, -.3, .03, (0, 4))
        self.box(STONE, x0, x1, EAVES-.1, EAVES+.25, -.4, .2, (0,))
        self.box(STONE, x0, x1, PARAPET-.15, PARAPET, -.3, .1, ())
        if self.far:
            self.box(STONE, x0, x1, EAVES+.25, PARAPET-.15, -.2, 0, (0, 1))
            return
        self.row(STONE, x0, x1, .55, .22, 19.55, 19.8, .1, .45)
        n = max(1, round((x1-x0)/3))
        for k in range(n):
            a, b = x0+(x1-x0)*k/n, x0+(x1-x0)*(k+1)/n
            self.box(STONE, a, a+.45, EAVES+.25, PARAPET-.15, -.28, .08, (0, 1))
            for j in range(int((b-a-.5)/.3)):
                self.box(STONE, a+.58+.3*j, a+.7+.3*j, EAVES+.25, PARAPET-.15, -.16, -.04, (0, 1, 4))

    def dormers(self, c, half):
        """Two windows one above the other in the roof."""
        for lo, hi, d in ((21.0, 22.15, -.62), (22.45, 24.35, -1.05)):
            self.box("sash", c-half, c+half, lo, hi, -2.6, d, (0, 4))
            self.box("lead" if lo < 22 else "sash", c-half-.14, c+half+.14, hi, hi+.14, -2.6, d+.16, ())
            n = max(1, round(half/.65))
            for k in range(n):
                x = c-half+2*half*(k+.5)/n
                self.relief("glass", s.box(x-half/n+.1, lo+.35 if lo < 22 else lo+.2, x+half/n-.1, hi-.12), d+.02, d+.02, "none")

    def chimney(self, c, half, d0=-2.3, d1=-.45, top=27.0):
        self.box(BRICK, c-half, c+half, 20.3, top-.7, d0, d1, (0,))
        self.box(STONE, c-half-.1, c+half+.1, top-.75, top-.4, d0-.1, d1+.1, ())
        self.box(STONE, c-half-.24, c+half+.24, top-.4, top-.2, d0-.22, d1+.22, ())
        self.box(STONE, c-half-.05, c+half+.05, top-.2, top, d0-.05, d1+.05, (0,))


def railings(f, stops, far):
    """Iron railings on a stone kerb before the sunk areas. stops lists the pieces."""
    for a, b in stops:
        f.box(STONE, a, b, FOOT, .22, 1.0, 1.25, (0,))
        if far:
            continue
        f.railing("iron", a, b, .22, 1.5, 1.12, .17)


def berners(m, far):
    f = Wall(m, K, B, far)
    w = f.width
    port = (9.5, 19.4)                                  # the portico and its middle
    mid = 14.5
    for c in (2.8, 5.55, 8.35, 20.5, 23.1, 26.6, 29.55, 32.35, 35.2, 37.9, 41.55, 44.0):
        f.tall_arch(c, .72)
    door = s.box(mid-1.7, 0, mid+1.7, 3.5)
    if not far:
        f.holes.append(door)
        f.reveal(STONE, door, -.35)
        f.relief("glass", door, -.35, -.35, "none")
        for x in (-1.65, -.85, 0, .85, 1.65):
            f.box("iron", mid+x-.04, mid+x+.04, 0, 3.5, -.35, -.27, (0, 1, 4))
        f.box("iron", mid-1.7, mid+1.7, 2.5, 2.6, -.35, -.26, (3, 4, 5))
    else:
        f.relief("glass", door, .04, .04, "none")
    f.finish(STONE, 0, FOOT, w, GROUND)
    f.rustic(0, port[0]-.3, 6.4)
    f.rustic(port[1]+.3, w, 6.4)
    # The brick with a white pier on the corner and stone blocks at the south end
    doubles = (2.95, 4.6)
    singles = (7.45, 10.3, 13.2, 17.15, 20.1, 22.85, 27.1, 29.95, 33.0, 37.75, 41.1, 44.35)
    for c in (*doubles, *singles):
        f.sash(c, .58, *LOWER, "hood")
        f.sash(c, .58, *MIDDLE, "ears")
        f.sash(c, .55, *UPPER)
    f.finish(BRICK, 1.95, GROUND, w, 19.1)
    f.finish(STONE, 0, GROUND, 1.95, 19.1)
    if not far:
        for h in np.arange(GROUND+1.2, 18.7, .56):
            f.relief(JOINT, s.box(0, h-.03, 1.95, h+.03), .006, .006, "none")
        for k, h in enumerate(np.arange(GROUND+.95, 18.6, .6)):
            f.box(STONE, w-(.75 if k % 2 else .45), w, h, h+.6, 0, .05, (0, 1, 4))
    f.box(STONE, 0, w, 15.38, 15.6, 0, .13, (4,))
    f.top(0, w)
    # The cornice of the ground floor. South of the portico its balcony bends out over five arches.
    line = [(0, 0), (port[0], 0)], [(port[1], 0), (24.4, 0), (28, .95), (38.5, .95), (42, 0), (w, 0)]
    for piece in line:
        for (a, d0), (b, d1) in zip(piece, piece[1:]):
            p = [f.a+f.along*a+f.out*d0, f.a+f.along*b+f.out*d1]
            g = Wall(m, *p, far)
            if far:
                g.box(STONE, 0, g.width, 7.4, RAIL, 0, .55, ())
                continue
            g.cornice(STONE, 0, g.width, 6.9, GROUND, .75, 0, True)
            g.box(STONE, 0, g.width, GROUND-.1, GROUND+.12, -.95 if d0 or d1 else 0, .55, (0,))
            if d0 or d1:
                q = s.Polygon([p[0], p[1], f.a+f.along*b, f.a+f.along*a]).buffer(0)
                solid(m, STONE, q, 6.9, GROUND, None, True)
            g.box(STONE, 0, g.width, RAIL-.16, RAIL, .2, .52, ())
            g.row(STONE, 0, g.width, .34, .16, 7.25, 7.42, .05, .24)
            for x in np.arange(.2, g.width-.1, .27):
                g.box(STONE, x-.06, x+.06, GROUND+.12, RAIL-.16, .3, .42, (0, 1, 4))
            for x in (0, g.width-.5):
                g.box(STONE, x, x+.5, GROUND+.1, RAIL-.1, .18, .54, (0, 1))
    if not far:
        for c in (28.1, 30.95, 33.8, 36.6, 39.4):       # carved brackets under the bend
            f.box(STONE, c-.2, c+.2, 6.1, 6.9, 0, .75, (1, 4))
    # The portico: two pairs of columns on pedestals, a pediment and a glass canopy
    out = 1.65
    for c in (mid-3.05, mid+3.05):
        f.box(STONE, c-1.3, c+1.3, FOOT, 1.6, 0, out+.35, (0, 4))
        f.box(STONE, c-1.38, c+1.38, 1.48, 1.62, 0, out+.43, (4,))
        for x in (c-.8, c+.8):
            if far:
                f.box(STONE, x-.33, x+.33, 1.6, 6.3, out-.6, out+.06, (0, 1))
            else:
                f.column(STONE, x, 1.6, 6.3, .36, out-.27, "ionic", sides=12)
            f.box(STONE, x-.3, x+.3, 1.6, 6.3, 0, .16, (0, 1, 4))
    a, b = mid-4.4, mid+4.4
    f.box(STONE, a, b, 6.3, 7.0, 0, out+.12, (4,))
    f.cornice(STONE, a, b, 7.0, GROUND, .65, out+.1)
    f.box(STONE, a, b, 7.0, GROUND, 0, out+.12, (0, 4))
    f.pediment(STONE, a-.55, b+.55, GROUND+.02, 1.9, out-.3, out+.7)
    for j in (-1, 1):                                   # its roof back to the wall
        p = [f.at(mid+j*(b-a+1.1)/2, GROUND+.02, d) for d in (0, out)]+[f.at(mid, GROUND+1.92, d) for d in (out, 0)]
        t = np.array([[p[0], p[1], p[2]], [p[0], p[2], p[3]]])
        m.add("lead", t if np.cross(t[0][1]-t[0][0], t[0][2]-t[0][0])[1] > 0 else t[:, ::-1])
    f.box("iron", mid-2.35, mid+2.35, 3.55, 4.05, .0, 3.4, (4,))
    if not far:
        f.row("iron", mid-2.3, mid+2.3, .4, .12, 4.05, 4.2, 3.2, 3.35)
        half = arch(mid, 1.75, 4.3, 4.3)                # the carved panel over the canopy, as a few lumps
        f.relief(JOINT, half, .02, .02, "none")
        for x, y, r in ((0, 5.0, .42), (-.85, 4.75, .36), (.85, 4.75, .36), (-.6, 5.25, .2), (.6, 5.25, .2), (0, 5.65, .2), (-1.25, 4.5, .22), (1.25, 4.5, .22)):
            f.bump(STONE, mid+x, y, r, .02, .22, 6)
    railings(f, ((0, port[0]), (port[1], 31.0), (33.6, w)), far)
    if not far:
        for c, half in ((5.4, 1.3), (11.9, 1.2), (17.1, .62), (20.0, 1.25), (26.3, 1.2), (30.6, 1.2), (40.0, 1.2)):
            f.dormers(c, half)
        for c in (15.0, 35.4):
            f.chimney(c, 1.15)
    else:
        for c in (5.4, 11.9, 19, 26.3, 30.6, 40.0):
            f.box("sash", c-1.2, c+1.2, 22.4, 24.4, -2.6, -.9, (0, 4))
            f.relief("glass", s.box(c-1.0, 22.6, c+1.0, 24.2), -.88, -.88, "none")
        for c in (15.0, 35.4):
            f.box(BRICK, c-1.15, c+1.15, 20.3, 27, -2.3, -.45, (0,))


def eastcastle(m, far):
    f = Wall(m, K, E, far)
    w = f.width
    a, b, c0, d0, e0 = 1.6, 11.3, 24.7, 32.2, 50.4       # pier, the corner part, a long part, a gable part, a long part and the last gable part
    way = s.box(PASS[0], FOOT, PASS[1], PASS[2])
    f.holes.append(way)
    for c in (2.3, 4.0, 7.6, 9.4):
        f.tall_arch(c, .62)
    for c in (2.3, 4.6, 7.4, 9.6):
        f.sash(c, .55, *LOWER, "hood")
        f.sash(c, .55, *MIDDLE, "ears")
        f.sash(c, .52, *UPPER)
    long = [12.6, 13.75, 15.7, 17.0, 18.3, 19.6, 20.9, 22.2, 23.5]
    last = [33.6+1.32*k for k in range(13)]
    ends = [27.1, 29.8, 52.3, 54.6]
    if far:                                             # one tall pane for each pair of windows in the simple file
        for c in (12.9, 15.4, 18, 20.6, 23.2, 27.1, 29.8, 34, 36.7, 39.3, 42, 44.6, 47.3, 49.4, 52.3, 54.6):
            for lo, hi in ((5.7, 8.4), (9.3, 11.9), (12.9, 15.0), UPPER):
                f.relief("glass", s.box(c-.65, lo, c+.65, hi), .05, .05, "none")
    for c in (*long, *last, *ends) if not far else ():
        f.sash(c, .4, 5.7, 8.4)
        f.sash(c, .4, 9.3, 11.9, "ears" if c not in ends and not far else "plain")
        f.sash(c, .4, 12.9, 15.0)
        f.sash(c, .38, *UPPER)
        if not PASS[0]-.7 < c < PASS[1]+.7:
            f.sash(c, .42, 1.3, 4.0)
    f.finish(STONE, 0, FOOT, w, 5.2)
    f.finish(STONE, 0, 5.2, b, GROUND)
    f.finish(STONE, 0, GROUND, a-.35, 19.1)
    f.finish(BRICK, a-.35, GROUND, b, 19.1)
    f.finish(BRICK, b, 5.2, c0, 19.1)
    f.finish(STONE, c0, 5.2, d0, 19.1)
    f.finish(BRICK, d0, 5.2, e0, 19.1)
    f.finish(STONE, e0, 5.2, w, 19.1)
    f.rustic(0, b, 6.4)
    if not far:
        for x0, x1 in ((b, c0), (c0, d0), (d0, e0), (e0, w)):
            for h in np.arange(1.35, 5, .56):
                f.relief(JOINT, s.box(x0, h-.03, x1, h+.03).difference(s.union_all([q.buffer(.05) for q in f.holes])), .006, .006, "none")
        for x0 in (0, b-1.1, c0, d0-1.2, e0, w-1.2):    # white blocks at the edges of the parts
            f.box(STONE, x0, x0+(1.25 if x0 == 0 else 1.1), 8.1 if x0 < b else 5.4, 19, 0, .07, (0, 1, 4))
            for h in np.arange(GROUND+1.2 if x0 < b else 5.9, 18.7, .56):
                f.relief(JOINT, s.box(x0, h-.03, x0+1.1, h+.03), .076, .076, "none")
    f.box(STONE, b, w, 4.95, 5.25, 0, .25, (4,))
    f.box(STONE, b, w, 8.75, 8.95, 0, .13, (4,))
    f.box(STONE, 0, w, 15.38, 15.6, 0, .13, (4,))
    f.top(0, w)
    f.cornice(STONE, 0, b, 6.9, GROUND, .75)
    f.box(STONE, 0, b, GROUND-.1, GROUND+.12, 0, .55, (0,))
    f.box(STONE, 0, b, RAIL-.16, RAIL, .2, .52, ())
    if far:
        f.box(STONE, 0, b, GROUND, RAIL, .3, .42, (0, 1))
    else:
        for x in np.arange(.2, b-.1, .27):
            f.box(STONE, x-.06, x+.06, GROUND+.12, RAIL-.16, .3, .42, (0, 1, 4))
        for x in (0, 5.4, b-.5):
            f.box(STONE, x, x+.5, GROUND+.1, RAIL-.1, .18, .54, (0, 1))
        f.row(STONE, 0, b, .34, .16, 7.25, 7.42, .05, .24)
    for x0, x1 in ((c0, d0), (e0, w)):                  # the curved gables with a round lead roof
        c, r = (x0+x1)/2, (x1-x0)/2-.6
        q = s.Polygon([(c-r, PARAPET-.6), (c+r, PARAPET-.6), (c+r, 22.0), (c+r*.72, 22.4), (c+r*.6, 23.4), *[(c+r*.6*np.cos(t), 23.4+1.1*np.sin(t)) for t in np.linspace(.3, np.pi-.3, 5)],
                       (c-r*.6, 23.4), (c-r*.72, 22.4), (c-r, 22.0)])
        f.relief(STONE, q, -.35, .06)
        f.relief("glass", s.box(c-.5, 21.7, c+.5, 23.4), .08, .08, "none")
        g = Front(m, K+f.along*x0-f.out*.35, K+f.along*x1-f.out*.35, K+f.out*50)
        g.relief("lead", s.affinity.translate(q, -x0), 0, 0, "none")
        f.box("lead", c-r*.62, c+r*.62, 21, 24.1, -3.2, -.34, (0, 4))
    railings(f, ((0, 25.0), (39.0, w)), far)
    marks = ((1.0, .55), (3.6, .6), (6.4, .6), (10.6, .6), (14.6, .6), (19.4, .6), (23.2, .6), (38.4, .6), (43.2, .6), (48.6, .6))
    if far:
        for c, half in marks:
            f.box(BRICK, c-half, c+half, 20.3, 26.8, -2.3, -.4, (0,))
        return
    for c, half in marks:
        f.chimney(c, half, top=26.8)
    for c in (5.0, 8.5, 12.6, 17.0, 21.3, 35.4, 40.8, 46.0):
        f.dormers(c, .62)


def body(m, far):
    t = .04 if far else .36
    skin = s.LineString([E, K, B]).buffer(t, cap_style="flat", join_style="mitre")
    al = (E-K)/WIDE
    inn = np.array([al[1], -al[0]])
    way = s.Polygon([K+al*PASS[0]+inn*-1, K+al*PASS[1]+inn*-1, at(49.25, 33.05), at(49.8, 31.9), at(46.2, 30.3), at(45.65, 31.45)])
    house = s.simplify(HOTEL.union(SOUTH).buffer(.01, join_style="mitre"), .04).difference(skin)
    zone = lambda *q: s.Polygon([at(*k) for k in q])
    low = zone((48.8, 19.5), (51.2, 14), (42.2, 10), (41.6, 11.3), (31.9, 7), (30.1, 11.1))
    rear = zone((42.2, 10), (51.2, 14), (54.3, 7.2), (45.5, 3.4), (37, -.4), (34.2, 8.2), (41.6, 11.3))
    east = zone((71.5, 60), (77, 60), (90, 40), (80.7, 39.5), (74.6, 36.8), (68, 52))
    step = zone((66.5, 60), (71.5, 60), (74.6, 36.8), (59.1, 30.1), (54.3, 28), (61, 38))
    parts = [(low, 8.4), (rear, 13), (east, 18.7), (step, 21.6)]
    done = s.Polygon()
    for q, h in parts:
        q = q.intersection(house).difference(done.buffer(.005, join_style="mitre"))
        solid(m, BRICK, q, FOOT, h, "lead")
        done = done.union(q)
    main = house.difference(done.buffer(.005, join_style="mitre"))
    solid(m, BRICK, main.difference(way), FOOT, PASS[2])
    solid(m, BRICK, main, PASS[2], 20.0, "lead", True)
    # The steep roof along both streets, with a flat roof and a set back floor behind it
    foot = main.difference(s.LineString([E, K, B]).buffer(.75, cap_style="flat", join_style="mitre"))
    top = main.difference(s.LineString([E, K, B]).buffer(2.1, cap_style="flat", join_style="mitre"))
    solid(m, "slate", top, 19.9, ROOF, "lead")
    un, vn = (B-K)/LONG, al
    corner = lambda d: K+d*(un+vn)/np.sqrt(1-(un@vn)**2)
    v = lambda q, h: (q[0], h, -q[1])
    back = np.array([-un[1], un[0]])*np.sign(np.array([-un[1], un[0]])@(IN-K))
    for a, n in ((B, back), (E, inn)):
        p = np.array([v(corner(.75), 20.2), v(a+n*.75, 20.2), v(a+n*2.1, ROOF), v(corner(2.1), ROOF)])
        z = np.array([p[[0, 1, 2]], p[[0, 2, 3]]])
        m.add("slate", z if np.cross(z[0][1]-z[0][0], z[0][2]-z[0][0])[1] > 0 else z[:, ::-1])
        q = np.array([v(a+n*.75, 20.2), v(a+n*2.1, ROOF), v(a+n*2.1, 20.2)])   # the end of the slope
        away = (a-K)/np.linalg.norm(a-K)
        m.add("slate", q[None] if np.cross(q[1]-q[0], q[2]-q[0])@np.array([away[0], 0, -away[1]]) > 0 else q[None, ::-1])
    solid(m, "lead", foot.intersection(zone((14, 32.5), (35, 40), (58, 47.5), (66.3, 49), (61, 38), (53, 34.5), (46.5, 30), (42.5, 30), (48.5, 19), (31, 10.5), (24, 10.5))), ROOF-.1, 29.1)
    if not far:                                         # the railing on the edge of the roof
        for a, n in ((B, back), (E, inn)):
            p, q = corner(2.2), a+n*2.2
            f = Front(m, p, q, IN)
            f.railing("iron", 0, f.width, ROOF, ROOF+1.1, 0, .33)
    # The ends of both fronts, and the short front in Newman Street
    for a, n, name in ((B, back, BRICK), (E, inn, STONE)):
        f = Front(m, a, a+n*.5, K)
        f.relief(name, s.box(0, FOOT, .5, 20.2), 0, 0, "none")
    f = Front(m, at(75.7, 50.9), at(80.7, 39.5), IN)
    w = f.width
    for lo, hi in ((5.2, 7.2), (8.6, 10.6), (12, 13.8), (15, 16.6)):
        for k in range(4):
            c = w*(k+.5)/4
            f.relief("sash", s.box(c-.65, lo-.1, c+.65, hi+.1), .02, .02, "none")
            f.relief("glass", s.box(c-.55, lo, c+.55, hi), .04, .04, "none")
    f.relief("glass", s.box(.5, .5, w-.5, 3.4), .03, .03, "none")
    f.box(STONE, 0, w, 3.7, 4.2, 0, .2, (4,))


def build(far=False):
    m = Model(MATERIALS)
    berners(m, far)
    eastcastle(m, far)
    body(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "london-edition.glb")
    build(True).save(here / "london-edition-far.glb")
