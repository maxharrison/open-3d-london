"""The Cambridge Theatre at Seven Dials, by Wimperis, Simpson and Guthrie, 1930: two long white fronts of Portland stone that meet in a blunt
corner with an open loggia on top, and the brick stage house behind them in Shelton Street.

OSM way/149173456 and way/175157363 give the plan, and the 1 m survey the roofs. Cameras fitted to three photos give the front in Earlham
Street, the corner, and the brick front in Shelton Street, within about .3 m. The large posters are left out, and the wall behind them stays
plain. NOTES.md says what is guessed. Heights count from 22.4 m above the sea. The pavement at the corner lies 1.1 m higher."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

STONE, DARK, BRICK = "stone", "stone:dark", "brick"
MATERIALS = {STONE: (0xCBC7BC, 0, .85), DARK: (0x9D988D, 0, .9), BRICK: (0xA0705B, 0, .9), "glass": (0x353C42, .15, .2), "iron": (0x26282B, .1, .6),
             "sash": (0xB9B4A2, 0, .6), "lead": (0x7A7B7B, 0, .9), "screen": (0xBFC1C1, .2, .6)}
FOOT = -3
O = np.array([530070-530100, 181060-181070])
at = lambda *q: np.array(q, float)+O
EAST, K, M = at(37.42, 29.07), at(9.8, 22.6), at(23.12, 1.16)       # the far end of Earlham Street, the corner, and the end of the white part in Mercer Street
L = at(10.04, 18.16)                                    # the corner is 4.45 m wide on the photos, a little more than in OSM
EW, MW = np.linalg.norm(K-EAST), np.linalg.norm(M-L)
WHITE = 7.4                                             # the white front in Earlham Street starts here, after a piece of brick
STAGE = [at(*q) for q in ((23.12, 1.16), (39.09, -15.29), (41.86, -15.53), (53, -7.38), (41.29, 8.5), (34.03, 2.09), (30.63, 4.42))]
HALL = [EAST, K, L, M, at(30.63, 4.42), at(34.03, 2.09), at(41.29, 8.5), at(43.97, 10.86)]
PARAPET, SILL = 20.55, 6.5
ROWS = {"tall": (6.7, 9.2), "small": (11.5, 12.95), "middle": (14.95, 16.85), "top": (18.3, 19.9)}


def solid(m, name, shape, lo, hi, top="lead", under=False):
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon" or part.area < .03:
            continue
        m.prism(name, list(part.exterior.coords)[:-1], lo, hi, top)
        if under:
            for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                c = [(q[0], lo, -q[1]) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                m.add(name, [c[::-1]])


def arch(c, r, lo, top, n=10):
    t = np.linspace(0, np.pi, n+1)
    return s.Polygon([(c-r, lo), (c+r, lo), *zip(c+r*np.cos(t), top-r+r*np.sin(t))])


class Wall(Front):
    """A front from a to b, with the outside on the right hand side of a walker who looks from b to a."""
    def __init__(self, m, a, b, far, inside=None):
        super().__init__(m, a, b, at(28, 14) if inside is None else inside)
        self.far, self.holes, self.name = far, [], STONE

    def light(self, c, half, lo, hi, cols=2, rows=3, wood="sash", sill=True):
        q = s.box(c-half, lo, c+half, hi)
        if self.far:
            self.relief("glass", q, .04, .04, "none")
            return
        self.holes.append(q)
        self.reveal(self.name, q, -.16)
        self.window(q, -.16, cols, rows, .035, .06, wood=wood)
        if sill:
            self.box(STONE, c-half-.1, c+half+.1, lo-.12, lo, -.1, .08, (4,))

    def door(self, c, r, lo, top, deep=.4):
        """A round arch with a dark door and a fan of glass."""
        q = arch(c, r, lo, top)
        if self.far:
            self.relief("iron", arch(c, r, lo, top, 4), .04, .04, "none")
            return
        self.holes.append(q)
        self.reveal(self.name, q, -deep)
        self.relief("glass", q, -deep, -deep, "none")
        spring = top-r
        self.relief("iron", s.box(c-r, lo, c+r, spring-.1), -deep+.03, -deep+.03, "none")
        self.box("sash", c-r, c+r, spring-.1, spring, -deep, -deep+.1, (4,))
        ring = s.Point(c, spring).buffer(r*.55, quad_segs=5).difference(s.Point(c, spring).buffer(r*.45, quad_segs=5)).intersection(q).intersection(s.box(c-r, spring, c+r, top))
        self.relief("sash", ring, -deep+.04, -deep+.04, "none")

    def hood(self, c):
        """A window with a stone frame and a small cornice."""
        if self.far:
            self.box(STONE, c-1.05, c+1.05, 9.75, 10.1, 0, .25, (4,))
            return
        lo, hi = ROWS["tall"]
        self.relief(STONE, s.box(c-.85, lo, c+.85, 9.6).difference(s.box(c-.58, lo, c+.58, hi)), 0, .1)
        self.cornice(STONE, c-1.05, c+1.05, 9.6, 10.1, .35)

    def finish(self, top, lo=FOOT, name=None, x0=0, x1=None):
        holes = s.union_all(self.holes) if self.holes else s.Polygon()
        self.relief(name or self.name, s.box(x0, lo, self.width if x1 is None else x1, top).difference(holes), 0, 0, "none")


def bands(f, x0, x1, top):
    """The string over the canopy and the edge of the roof."""
    f.box(DARK, x0, x1, SILL-.35, SILL, 0, .14, (4,))
    f.box(STONE, x0, x1, top-.32, top, 0, .06, (4,))
    f.box(STONE, x0, x1, top-.8, top+.03, -.52, -.02, (2,))


def earlham(m, far):
    ground = lambda q: .6+.55*q/EW                      # the pavement rises to the corner
    f = Wall(m, EAST, K, far)
    for k, c in enumerate((9.2, 11.6, 14.0, 16.4, 18.87, 21.4, 23.85)):
        f.light(c, .56, *ROWS["tall"], 3, 5, sill=False)
        if k in (1, 3, 5):
            f.hood(c)
        f.light(c, .28, *ROWS["small"], 2, 4)
        f.light(c, .45, *ROWS["middle"], 2, 4)
        if k in (1, 3, 5) and not far:                  # the thin carved frames of the third floor
            f.relief(STONE, s.box(c-.85, 14.55, c+.85, 17.3).difference(s.box(c-.77, 14.63, c+.77, 17.22)), 0, .05)
    for c in (10.75, 21.25):
        f.light(c, .6, *ROWS["top"], 3, 2)
    for c in (11.9, 14.25, 16.7, 19.1, 21.5):           # round arches below the canopy, two of them doors
        f.door(c, .53, ground(c) if c > 17 else ground(c)+.75, 4.27, .3)
    f.door(9.7, .65, ground(9.7), 3.3, .3)
    f.finish(PARAPET, x0=WHITE, x1=EW-2.35)
    bands(f, WHITE, EW-2.35, PARAPET)
    # The short piece of brick at the east end, on a floor of stone
    g = Wall(m, EAST, EAST+(K-EAST)*WHITE/EW, far)
    g.name = BRICK
    for c in (2.0, 5.4):
        for lo, hi in ((7.2, 8.8), (10.8, 12.3), (14.4, 15.9)):
            g.light(c, .45, lo, hi)
    g.finish(19.2, SILL)
    g.relief(STONE, s.box(0, FOOT, WHITE, SILL), 0, .05)
    g.relief("iron", s.box(1.2, .3, 2.6, 2.7), .07, .07, "none")
    g.box(STONE, 0, WHITE, 18.9, 19.45, -.54, .1)


def mercer(m, far):
    f = Wall(m, L, M, far)
    for c in (8.45, 19.2):
        f.light(c, .56, *ROWS["tall"], 3, 5, sill=False)
        f.hood(c)
    for c in (5.6, 9.4, 18.3, 20.6):
        f.light(c, .45, *ROWS["middle"], 2, 4)
    for c in (8.6, 18.6, 20.8):
        f.light(c, .28, *ROWS["small"], 2, 4)
    niche = arch(14.0, .95, 10.7, 15.6, 4 if far else 10)
    f.relief(DARK, niche, .03, .03, "none")
    if not far:                                         # the tall blind arch in the middle, with a small parapet
        f.relief(STONE, arch(14.0, 1.3, 10.4, 15.95).difference(niche), 0, .1)
        f.balustrade(STONE, 12.95, 15.05, 10.4, 11.35, .3, .28, .08)
        f.box(STONE, 12.85, 15.15, 10.2, 10.4, 0, .45, (4,))
    for c in (5.4, 9.0):
        f.light(c, .3, 2.1, 3.3, 1, 2)
    f.light(4.5, .3, .9, 2.0, 1, 2)
    f.relief("iron", s.box(6.5, 0, 7.6, 2.8), .03, .03, "none")
    f.relief("iron", s.box(11, 0, 12.2, 2.6), .03, .03, "none")
    f.finish(PARAPET, x0=2.35)
    bands(f, 2.35, f.width, PARAPET)


def corner(m, far):
    """The blunt corner. Its three sides have one column of windows each, below an open loggia with square piers."""
    al, me = (EAST-K)/EW, (M-L)/MW
    p = [K+al*2.35, K, L, L+me*2.35]
    out = s.Polygon([*p, at(14.5, 19.8)]).buffer(.13, join_style="mitre")
    ring = list(s.geometry.polygon.orient(out).exterior.coords)
    near = lambda q: np.array(min(ring, key=lambda z: np.hypot(z[0]-q[0], z[1]-q[1])))
    p = [near(q) for q in p]
    core = s.Polygon([*p, at(14.5, 19.8)])
    inner = core.buffer(-.55, join_style="mitre")
    solid(m, STONE, inner, FOOT, 17.3)
    for a, b, c, first in ((p[0], p[1], 1.25, True), (p[1], p[2], None, True), (p[2], p[3], 1.35, False)):
        f = Wall(m, a, b, far, at(16, 19))
        w = f.width
        c = w/2 if c is None else c
        broad = b is p[2]
        f.door(c, .9 if broad else .62, 1.1, 4.15)
        if not broad:                                   # a poster covers these windows on the corner in every photo
            f.light(c, .65, *ROWS["tall"], 4, 5, sill=False)
            f.light(c, .28, *ROWS["small"], 2, 4)
        f.light(c, .52 if broad else .45, 14.95, 16.9, 3, 4)
        if not broad and not far:
            f.box(STONE, .1, w-.1, 14.6, 14.8, 0, .12, (4,))
        f.finish(17.5)
        f.box(DARK, 0, w, SILL-.35, SILL, 0, .14, (4,))
    solid(m, STONE, core.buffer(-.02), 17.2, 17.5, "lead")
    solid(m, STONE, core.buffer(-1.75, join_style="mitre"), 17.4, 20.5)     # the wall at the back of the loggia
    f = Front(m, p[1], p[2], at(16, 19))
    f.relief("glass", s.box(f.width/2-.5, 18.0, f.width/2+.5, 19.3), -1.72, -1.72, "none")
    for q, size in ((p[1], 1.32), (p[2], 1.32), (p[0], .42), (p[3], .42)):  # square piers at the four corners
        solid(m, STONE, core.intersection(s.Point(q).buffer(size, quad_segs=2)), 17.4, 20.55)
    if not far:
        for a, b in zip(p, p[1:]):
            f = Front(m, a, b, at(16, 19))
            for h in (18.1, 18.5):
                f.box("iron", .3, f.width-.3, h, h+.05, -.45, -.4)
    for grow, lo, hi in ((0, 20.5, 21.0), (.12, 21.0, 21.15), (.24, 21.15, 21.45), (.02, 21.45, 22.0), (-.9, 22.0, 22.9)):
        solid(m, STONE, core.buffer(grow, join_style="mitre"), lo, hi, "lead", True)


def canopy(m, far):
    """The canopy round the corner, 3.8 m over the pavement. Its edge is plain here."""
    al, me = (EAST-K)/EW, (M-L)/MW
    line = s.LineString([K+al*13, K, L, L+me*7.2])
    hall = s.Polygon(HALL)
    lid = line.buffer(1.95, cap_style="flat", join_style="mitre").difference(hall)
    solid(m, "iron", lid, 4.95, 5.5, "lead", True)
    if not far:
        solid(m, "sash", line.buffer(2.0, cap_style="flat", join_style="mitre").difference(line.buffer(1.9, cap_style="flat", join_style="mitre")).difference(hall), 5.42, 5.56, "sash", True)


def stage(m, far):
    """The stage house of brick on the corner of Mercer Street and Shelton Street."""
    a, b, c, d = STAGE[:4]
    top = 20.9
    # Shelton Street, with s from the corner
    f = Wall(m, c, d, far, at(38, 0))
    f.name = BRICK
    rows = ((18.7, 19.95), (15.75, 17.2), (12.15, 13.7))
    for x, drop in ((1.75, .55), (3.65, 0), (5.1, 0), (7.15, 0), (9.1, 0), (11.3, 0), (12.8, 0)):
        for lo, hi in rows:
            f.light(x, .27, lo-drop, hi-drop, 2, 3)
        lo, hi = 8.25-drop, 9.9-drop
        f.light(x, .37, lo, hi, 1, 1)
        if not far:                                     # white wire screens before the lower windows
            f.relief("screen", s.box(x-.42, lo-.05, x+.42, hi+.05), .05, .06)
    f.light(3.6, .37, 4.5, 6.3, 1, 1)
    if not far:
        f.relief("screen", s.box(3.18, 4.45, 4.02, 6.35), .05, .06)
    for x0, x1, h in ((.48, 1.85, 3.5), (4.7, 6.3, 3.5), (9.6, 11.8, 3.6)):
        q = s.box(x0, -.35, x1, h)
        if far:
            f.relief("iron", q, .04, .04, "none")
            continue
        f.holes.append(q)
        f.reveal(BRICK, q, -.3)
        f.relief("iron", q, -.3, -.3, "none")
        f.box("iron", (x0+x1)/2-.03, (x0+x1)/2+.03, -.3, h, -.3, -.26, (4,))
    f.finish(top)
    # The cut corner, and Mercer Street with narrow windows and the tall dock door
    g = Wall(m, b, c, far, at(38, 0))
    g.name = BRICK
    g.finish(top)
    h = Wall(m, a, b, far, at(38, 0))
    h.name = BRICK
    for x in (7.5, 10.4, 13.3, 16.2, 19.1, 21.2):
        for lo, hi in rows:
            h.light(x, .25, lo, hi, 1, 3)
    for x, lo in ((16.2, 8.2), (19.1, 4.6)):
        h.light(x, .25, lo, lo+1.5, 1, 3)
    q = s.box(2.6, .1, 4.4, 9.2)
    h.relief("iron", q, .03, .03, "none")
    h.finish(top)
    for e in (f, g, h):
        e.box(STONE, 0, e.width, top, top+.15, -.35, .05)
        e.box(BRICK, 0, e.width, top-.7, top, -.54, -.02, (2,))     # the back of the parapet


def body(m, far):
    t = .04 if far else .5
    al, me = (EAST-K)/EW, (M-L)/MW
    skin = s.LineString([EAST+al, K, L, M]).buffer(t, cap_style="flat", join_style="mitre")
    tower = s.Polygon([K+al*2.2, K, L, L+me*2.2, at(14.5, 19.8)]).buffer(.05)
    hall = s.Polygon(HALL).buffer(0).difference(skin).difference(tower)
    brick = s.Polygon([EAST+al, EAST+(K-EAST)*WHITE/EW, EAST+(K-EAST)*WHITE/EW+np.array([al[1], -al[0]])*8, EAST+np.array([al[1], -al[0]])*8])
    solid(m, STONE, hall.difference(brick.buffer(.005)), FOOT, 19.9)
    solid(m, BRICK, hall.intersection(brick), FOOT, 19.0)
    skin = s.LineString([M, STAGE[1], STAGE[2], STAGE[3]]).buffer(t, cap_style="flat", join_style="mitre")
    house = s.Polygon(STAGE).buffer(0).difference(skin)
    solid(m, BRICK, house, FOOT, 20.4)
    solid(m, BRICK, house.intersection(s.Polygon([at(*q) for q in ((35, -11), (42, -7), (47, 0), (40, 7), (33, 1.5), (37, -4))])), 20.3, 22.2)
    # The ends of the fronts and the wall of the hall over its lower neighbour
    for p, q, name, h in ((EAST, at(43.97, 10.86), BRICK, 19.2), (STAGE[3], STAGE[4], BRICK, 20.9)):
        f = Front(m, p, p+(q-p)/np.linalg.norm(q-p)*.6, at(28, 14) if p is EAST else at(38, 0))
        f.relief(name, s.box(0, FOOT, .6, h), 0, 0, "none")


def build(far=False):
    m = Model(MATERIALS)
    earlham(m, far)
    mercer(m, far)
    corner(m, far)
    canopy(m, far)
    stage(m, far)
    body(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "cambridge-theatre.glb")
    build(True).save(here / "cambridge-theatre-far.glb")
