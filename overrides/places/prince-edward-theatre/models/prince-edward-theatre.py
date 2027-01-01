"""The Prince Edward Theatre on the corner of Old Compton Street and Greek Street, by Edward Stone, 1930: brown brick on a foot of red granite,
with a loggia of square piers, a pale top floor with green shutters, wide eaves and a steep roof.

OSM way/149173474 gives the plan, and the 1 m survey the roofs. Cameras fitted to two photos give the front in Old Compton Street and the south
half of the front in Greek Street, within about .3 m along the fronts and .4 m in height. The people on the photo check the height.
Posters, names and the hanging sign are left out. NOTES.md says what is guessed. The ground is 24.3 m above the sea."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

BRICK, GRANITE, PALE = "brick", "stone", "stucco"
MATERIALS = {BRICK: (0x7C695E, 0, .9), GRANITE: (0x7E5749, 0, .5), PALE: (0xD3C6B3, 0, .85), "glass": (0x343B41, .15, .2), "iron": (0x3A322B, .2, .6),
             "slate": (0x5C5750, 0, .9), "shutter": (0x4B594F, 0, .7), "bronze": (0x8A6B45, .4, .5)}
FOOT = -3
O = np.array([529760-529795, 181040-181070])
at = lambda *q: np.array(q, float)+O
PLAN = [at(*q) for q in ((20.17, 32.95), (22.74, 34.59), (16.96, 47.34), (36.01, 56.26), (45.3, 36.8), (46.35, 37.38), (48.88, 32.26), (47.72, 31.71), (55.68, 15.25), (55.17, 13.48),
                         (35.33, 1.02), (23.01, 26.51), (3.16, 13.99), (.36, 19.83))]
WEST, X, JOG = at(35.33, 1.02), at(56.22, 14.14), at(47.72, 31.71)      # Old Compton Street from the west to the brick corner, and Greek Street to the jog
EAST, NORTH = (X-WEST)/np.linalg.norm(X-WEST), (JOG-X)/np.linalg.norm(JOG-X)
SIZE, LONG = np.linalg.norm(X-WEST), np.linalg.norm(JOG-X)
TALL = .835                                             # one unit of height in the drawings of the fronts, in metres
FOOTING, CORNICE, EAVES = 4.7, 12.8, 14.3               # in these units
RIDGE = 19.2                                            # in metres, like all heights of the roofs
WALL = s.Polygon([*PLAN[:8], X, *PLAN[10:]]).buffer(0)  # the brick has a sharp corner over the cut corner of the granite


def solid(m, name, shape, lo, hi, top=None, under=False):
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon" or part.area < .03:
            continue
        m.prism(name, list(part.exterior.coords)[:-1], lo, hi, top)
        if under:
            for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                c = [(q[0], lo, -q[1]) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                m.add(name, [c[::-1]])


def face(m, name, *q):
    """A flat face through (point, height) pairs that looks up."""
    p = [np.array([a[0], h, -a[1]]) for a, h in q]
    t = np.array([[p[0], p[k], p[k+1]] for k in range(1, len(p)-1)])
    n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])
    m.add(name, np.where((n[:, 1] >= 0)[:, None, None], t, t[:, ::-1]))


def arch(c, r, lo, spring, n=10):
    t = np.linspace(0, np.pi, n+1)
    return s.Polygon([(c-r, lo), (c+r, lo), *zip(c+r*np.cos(t), spring+r*np.sin(t)/TALL)])


class Wall(Front):
    def __init__(self, m, a, b, far):
        super().__init__(m, a, b, at(40, 25))
        self.far, self.holes = far, []

    def at(self, s_, h, d):
        return super().at(s_, h*TALL if h > 0 else h, d)

    def map(self, sh, d):
        sh = np.array(sh, float)
        sh[..., 1] = np.where(sh[..., 1] > 0, sh[..., 1]*TALL, sh[..., 1])
        return super().map(sh, d)

    def light(self, c, half, lo, hi, cols=2, rows=3, name=BRICK):
        q = s.box(c-half, lo, c+half, hi)
        if self.far:
            self.relief("glass", q, .04, .04, "none")
            return
        self.holes.append(q)
        self.reveal(name, q, -.18)
        self.window(q, -.18, cols, rows, .05, .08, wood="iron")
        self.box(name, c-half-.1, c+half+.1, lo-.12, lo, -.1, .1, (4,))

    def door(self, c, r, lo, spring, deep, fan=True):
        q = arch(c, r, lo, spring, 4 if self.far else 10)
        if self.far:
            self.relief("glass", q, .04, .04, "none")
            if not fan:
                self.relief(PALE, arch(c, r, spring, spring, 4), .06, .06, "none")
            return
        self.holes.append(q)
        self.reveal(GRANITE, q, -deep)
        self.relief("glass", q, -deep, -deep, "none")
        if not fan:                                     # a lit vault in the head of the arch
            self.relief(PALE, arch(c, r, spring, spring), -deep+.03, -deep+.03, "none")
        self.box("bronze", c-r, c+r, spring-.12, spring+.03, -deep, -deep+.12, (4,))
        for x in (c-r/3, c+r/3) if r > 1.1 else (c,):
            self.box("bronze", x-.04, x+.04, max(lo, -.1), spring-.12, -deep, -deep+.08, (4,))
        if fan:                                         # iron rays in the round head
            for a in np.pi*np.arange(1, 6)/6:
                line = s.LineString([(c, spring), (c+r*np.cos(a), spring+r*np.sin(a)/TALL)]).buffer(.02, cap_style="flat")
                self.relief("iron", line, -deep+.04, -deep+.04, "none")
            self.relief(GRANITE, arch(c, r+.24, spring, spring).difference(arch(c, r, spring-.1, spring)), 0, .07)

    def finish(self, name, lo, hi, x0=0, x1=None):
        holes = s.union_all(self.holes) if self.holes else s.Polygon()
        self.relief(name, s.box(x0, lo, self.width if x1 is None else x1, hi).difference(holes), 0, 0, "none")

    def shutters(self, c):
        """A window of the pale top floor between two green shutters."""
        self.relief("glass", s.box(c-.55, 13.05, c+.55, 14.0), .02, .02, "none")
        for j in (-1, 1):
            self.box("shutter", c+j*.88-.31, c+j*.88+.31, 13.0, 14.05, 0, .06, (4,))
        if not self.far:
            for x in (-.18, .18):
                self.box("iron", c+x-.02, c+x+.02, 13.05, 14.0, .02, .05, (0, 1, 4))

    def torch(self, x):
        """A lamp like a torch on the wall."""
        if self.far:
            return
        self.lathe("bronze", x, .55, [(.04, 6.2), (.1, 6.3), (.1, 8.5), (.17, 8.6), (.09, 8.75), (.3, 9.05), (.42, 9.35), (.42, 9.45), (.1, 9.45)], 7)
        for h in (7.0, 8.3):
            self.box("iron", x-.03, x+.03, h, h+.06, 0, .5, (4,))


def moulding(f, x0, x1, d=0.):
    """The brick cornice below the top floor."""
    for h0, h1, e in ((11.5, 11.65, .08), (12.0, 12.3, .12), (12.3, 12.55, .22), (12.55, CORNICE, .34)) if not f.far else ((12.1, CORNICE, .3),):
        f.box(BRICK, x0, x1, h0, h1, d-.3, d+e, ())


def compton(m, far):
    f = Wall(m, WEST, X, far)
    a, b = 4.4, 19.5                                    # the loggia between two corner parts
    end = np.linalg.norm(at(55.17, 13.48)-WEST)         # the granite ends where the corner is cut
    for c in (2.35, 22.25):
        f.light(c, .65, 5.95, 8.15, 3, 4)
        f.light(c, .65, 9.15, 11.05, 3, 3)
    for c in (2.0, 22.1):
        f.door(c, 1.0, -.2, 2.75, .45)
    for c in (.55, 3.7, 20.2):                          # narrow openings with iron grilles
        q = s.box(c-.17, 1.0, c+.17, 2.6)
        f.relief("iron", q, .02, .02, "none")
    for k in range(5):                                  # five wide arches below the canopy
        f.door(12+2.9*(k-2), 1.2, -.2, 2.75, .45, False)
    f.finish(GRANITE, FOOT, FOOTING, 0, end)
    f.finish(BRICK, FOOTING, 13, 0, a)
    f.finish(BRICK, FOOTING, 13, b, SIZE)
    f.box(GRANITE, 0, end, FOOTING-.25, FOOTING, 0, .14, (4,))
    moulding(f, 0, a)
    moulding(f, b, SIZE)
    # The loggia: five square piers before a pale wall with brick strips. Each window is at the east side of its bay
    if far:
        for k in range(6):
            c = 12+2.85*(k-2.5)
            f.relief(PALE, s.box(c-.85, 5.2, c+.85, 10.75), .04, .04, "none")
            f.relief("glass", s.box(c+.1, 5.4, c+.8, 10.6), .06, .06, "none")
        f.finish(BRICK, FOOTING, 13, a, b)
        moulding(f, a, b, -.1)
    else:
        loggia(m, f, a, b)
    for x in (.95, 4.05, 19.9, 23.7):
        f.torch(x)
    # The canopy, which is a balcony too
    x0, x1 = 3.2, 21.2
    f.box("iron", x0, x1, 4.35, 5.15, -.02, 2.1, ())
    for x in (x0, x1):                                  # the boxes of the signs at both ends
        f.box("iron", x-.3, x+.3, 4.2, 5.75, .7, 2.3, ())
    if far:
        f.box("iron", x0, x1, 5.15, 6.1, 1.95, 2.05, (0,))
    else:
        f.box("bronze", x0+.4, x1-.4, 4.5, 4.62, 2.1, 2.16, (4,))
        f.row("bronze", x0+.4, x1-.4, .32, .12, 4.65, 5.0, 2.1, 2.15)
        f.box("bronze", 10.3, 13.7, 4.4, 5.55, 1.8, 2.25, ())   # the raised middle, without the name
        f.railing("iron", x0, x1, 5.15, 6.1, 1.98, .3)
        for x in (x0+.05, x1-.05):
            f.box("iron", x-.03, x+.03, 6.0, 6.08, 0, 1.98, (4,))


def loggia(m, f, a, b):
    back = Wall(m, WEST+np.array([-EAST[1], EAST[0]])*.7, X+np.array([-EAST[1], EAST[0]])*.7, False)
    for k in range(6):
        c = 12+2.85*(k-2.5)
        back.relief("glass", s.box(c+.1, 5.4, c+.8, 8.0), .02, .02, "none")
        back.relief("glass", s.box(c+.1, 8.7, c+.8, 10.6), .02, .02, "none")
    back.finish(PALE, FOOTING, 11.2, a, b)
    f.box(GRANITE, a, b, FOOTING-.1, FOOTING+.05, -1, 0, (0,))
    for k in range(5):
        c = 12+2.85*(k-2)
        back.box(BRICK, c-.5, c+.5, FOOTING, 11.05, 0, .06, (0, 1))
        f.box(BRICK, c-.45, c+.45, FOOTING, 10.75, -.6, -.1, (0,))
        f.box(BRICK, c-.55, c+.55, 10.75, 11.05, -.85, 0, ())
        f.bump("bronze", c, 8.3, .16, -.1, .16, 6)
    f.box(BRICK, a, b, 11.05, 13, -1, -.1, ())
    moulding(f, a, b, -.1)
    for x in (a, b):                                    # the sides of the loggia
        f.box(BRICK, x-.02, x+.02, FOOTING, 11.1, -1, -.01, (0,))


def greek(m, far):
    f = Wall(m, X, JOG, far)
    cut = np.linalg.norm(at(55.68, 15.25)-X)            # where the granite starts after the cut corner
    block = 5.95                                        # the length of the granite and of the corner part
    q = arch(3.0, 1.08, .6, 2.8, 4 if far else 10)      # a shop window with a round head
    if far:
        f.relief("glass", q, .04, .04, "none")
    else:
        f.holes.append(q)
        f.reveal(GRANITE, q, -.2)
        f.relief("glass", q, -.2, -.2, "none")
        f.box("bronze", 1.92, 4.08, 2.7, 2.82, -.2, -.05, (4,))
        f.relief(GRANITE, arch(3.0, 1.32, 2.8, 2.8).difference(arch(3.0, 1.08, 2.7, 2.8)), 0, .07)
    f.finish(GRANITE, FOOT, FOOTING, cut, block)
    f.finish(BRICK, FOOTING, 13, 0, block)
    f.finish(BRICK, FOOT, 13, block, LONG)
    f.box(GRANITE, cut, block, FOOTING-.25, FOOTING, 0, .14, (4,))
    f.box(BRICK, block, LONG, FOOTING-.15, FOOTING, 0, .12, (4,))
    moulding(f, 0, block)
    moulding(f, block, LONG, -.12)
    if not far:                                         # flat pilasters with sunk fields between them
        step = (LONG-block)/3
        for k in range(4):
            c = min(block+.5+step*k, LONG-.5)
            f.box(BRICK, c-.45, c+.45, 5.3, 11.5, 0, .12, (4,))
            f.box(BRICK, c-.55, c+.55, 5.3, 5.55, 0, .18, (4,))
            f.box(BRICK, c-.55, c+.55, 11.25, 11.5, 0, .18, (4,))
        for c in (6.4, 11.8, 17.2):
            f.lathe("bronze", c, .3, [(.05, 4.9), (.25, 5.05), (.36, 5.4), (.36, 5.5), (.05, 5.5)], 7)
    # The cut corner of the granite, below the brick
    c = Wall(m, at(55.17, 13.48), at(55.68, 15.25), far)
    c.relief("iron", s.box(c.width/2-.2, 1.0, c.width/2+.2, 2.7), .02, .02, "none")
    c.finish(GRANITE, FOOT, FOOTING)
    tip = s.Polygon([at(55.17, 13.48), X, at(55.68, 15.25)])
    solid(m, BRICK, tip.buffer(.01), (FOOTING-.05)*TALL, (FOOTING+.1)*TALL, None, True)


def top_floor(m, far):
    """The pale floor with its shutters, the wide eaves on brackets and the steep roof."""
    f, g = Wall(m, WEST, X, far), Wall(m, X, JOG, far)
    for c in (2.5, 6.45, 9.3, 12.15, 15.0, 17.9, 22.2):
        f.shutters(c)
    for c in (2.6, 8.2, 13.3, 17.6):
        g.shutters(c)
    f.finish(PALE, 12.75, EAVES)
    g.finish(PALE, 12.75, EAVES)
    out = np.array([EAST[1], -EAST[0]])                 # out over Old Compton Street
    side = np.array([NORTH[1], -NORTH[0]])              # out over Greek Street
    corner = lambda d: np.linalg.solve(np.array([out, side]), np.array([out@X+d, side@X+d]))
    lid = s.Polygon([WEST-out*1.0, WEST+out*1.45, corner(1.45), JOG+side*1.45, JOG-side*1.0, X-out*1.0-side*1.0]).buffer(0)
    solid(m, PALE, lid, EAVES*TALL, EAVES*TALL+.3, "slate", True)
    if not far:                                         # pairs of brackets below the eaves
        for h, stops in ((f, (.7, 4.5, 7.9, 10.75, 13.6, 16.45, 20.0, 24.0)), (g, (.7, 5.4, 10.75, 15.4, 19.0))):
            for x in stops:
                for j in (-.22, .22):
                    h.box(PALE, x+j-.12, x+j+.12, EAVES-.22, EAVES, 0, 1.1, (1, 4))
                    h.box(PALE, x+j-.12, x+j+.12, EAVES-.42, EAVES-.22, 0, .6, (1, 4))
    # The roof: steep over both streets, with a hip on the corner
    lo = EAVES*TALL+.28
    deep, near = 3.6, 2.7
    apex = np.linalg.solve(np.array([out, side]), np.array([out@X-deep, side@X-near]))
    foot = corner(1.3)
    w0, w1 = WEST+out*1.3, WEST-out*deep
    n0, n1 = JOG+side*1.3, JOG-side*near
    face(m, "slate", (w0, lo), (foot, lo), (apex, RIDGE), (w1, RIDGE))
    face(m, "slate", (foot, lo), (n0, lo), (n1, RIDGE), (apex, RIDGE))
    inner = np.linalg.solve(np.array([out, side]), np.array([out@X-deep-3, side@X-near-2]))
    face(m, "slate", (w1, RIDGE), (apex, RIDGE), (inner, 16.9), (WEST-out*(deep+3), 16.9))
    face(m, "slate", (apex, RIDGE), (n1, RIDGE), (JOG-side*(near+2), 16.9), (inner, 16.9))
    for a, b, c, look in ((w0, w1, WEST-out*(deep+3), -EAST), (n0, n1, JOG-side*(near+2), NORTH)):    # the walls at both ends of the roof
        p = [np.array([q[0], h, -q[1]]) for q, h in ((a, lo), (b, RIDGE), (c, 16.8), (c, 14.2*TALL), (a, 14.2*TALL))]
        t = np.array([[p[0], p[k], p[k+1]] for k in range(1, 4)])
        away = np.array([look[0], 0, -look[1]])
        m.add(BRICK, np.where((np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])@away > 0)[:, None, None], t, t[:, ::-1]))
    # A terrace with dormers over the loggia
    for c in (6.0, 9.0, 12.0, 15.0, 18.0):
        f.box(PALE, c-.8, c+.8, lo/TALL, 17.6, -3.2, -.2, (0,))
        f.box(PALE, c-.95, c+.95, 17.6, 17.8, -3.3, 0, ())
        f.relief("glass", s.box(c-.5, 15.4, c+.5, 17.3), -.18, -.18, "none")
    if not far:
        f.railing(PALE, 4.4, 19.6, EAVES+.32, EAVES+1.25, 1.2, .3)


def body(m, far):
    t = .04 if far else 1.1
    skin = s.LineString([WEST-EAST, X, JOG]).buffer(t, cap_style="flat", join_style="mitre")
    zone = lambda *q: s.Polygon([at(*k) for k in q])
    house = WALL.difference(skin)
    solid(m, BRICK, house.intersection(s.LineString([WEST, X, JOG]).buffer(9, cap_style="flat", join_style="mitre")), FOOT, EAVES*TALL)
    parts = ((zone((36, -2), (62, 12), (47, 32), (43, 36), (24, 27.5)), 16.9),       # over the seats
             (zone((24, 27.5), (43, 36), (45.3, 36.8), (52, 40), (36, 62), (10, 50), (18, 30)), 17.8),       # the stage
             (zone((-5, 10), (24, 27.5), (18, 34), (-5, 24)), 16.4))                    # the wing to Frith Street
    eaves = s.LineString([WEST-EAST*3, X, JOG]).buffer(2.7, cap_style="flat", join_style="mitre")
    house = house.difference(eaves)                     # below the slates the walls end at the eaves
    done = s.Polygon()
    for shape, h in parts:
        q = house.intersection(shape).difference(done.buffer(.005))
        solid(m, BRICK, q, FOOT, h, "slate")
        done = done.union(shape)
    solid(m, BRICK, house.difference(done.buffer(.005)), FOOT, 16.4, "slate")
    for shape, h in ((zone((31.5, 27), (42.5, 33), (40, 38), (29, 32.5)), 21.2), (zone((19.5, 43), (33.5, 49.5), (31, 55), (17.5, 48.5)), 20.3), (zone((7, 17.5), (17.5, 24), (15.5, 28), (5, 21)), 20.6)):
        solid(m, BRICK, shape.intersection(house), 16, h, "slate")
    # The plain rest of the front in Greek Street, and the front of the wing in Frith Street
    for a, b in ((JOG, at(48.88, 32.26)), (at(48.88, 32.26), at(46.35, 37.38)), (at(45.3, 36.8), at(36.01, 56.26))):
        f = Front(m, a, b, at(40, 25))
        f.relief(BRICK, s.box(0, FOOT, f.width, 17.6 if f.width > 6 else 16.8), 0, .02, "none")
        if f.width > 6:
            f.box(BRICK, 0, f.width, 12.4, 12.7, 0, .2, (4,))
            for c, h, half in ((3.5, 3.4, 1.6), (9.5, 2.5, .8), (17, 2.5, .8)):
                f.relief("iron", s.box(c-half, 0, c+half, h), .04, .04, "none")
    a, b = at(3.16, 13.99), at(.36, 19.83)
    f = Front(m, a, b, at(12, 22))
    w = f.width
    for lo, hi in ((4.6, 6.6), (7.9, 9.8), (11, 12.7)):
        for k in range(3):
            c = w*(k+.5)/3
            q = s.box(c-.5, lo, c+.5, hi)
            if far:
                f.relief("glass", q, .04, .04, "none")
            else:
                f.window(q, .02, 2, 4, .04, .07, wood="stucco")
    f.relief("iron", s.box(.6, 0, 2.2, 2.8), .04, .04, "none")
    f.relief("glass", s.box(2.8, .8, w-.5, 2.9), .04, .04, "none")
    f.box(PALE, 0, w, 3.4, 3.65, 0, .15, (4,))
    # The ends of the front in Old Compton Street
    f = Front(m, WEST, WEST+np.array([-EAST[1], EAST[0]])*1.15, X)
    f.relief(BRICK, s.box(0, FOOT, 1.15, EAVES*TALL), 0, 0, "none")
    f = Front(m, JOG, JOG+np.array([-NORTH[1], NORTH[0]])*1.15, X)
    f.relief(BRICK, s.box(0, FOOT, 1.15, EAVES*TALL), 0, 0, "none")


def build(far=False):
    m = Model(MATERIALS)
    compton(m, far)
    greek(m, far)
    top_floor(m, far)
    body(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "prince-edward-theatre.glb")
    build(True).save(here / "prince-edward-theatre-far.glb")
