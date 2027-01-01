"""The Shaftesbury Theatre, by Bertie Crewe, 1911: a corner of buff terracotta that carries a turret with columns and a copper top.

OSM way/81459092 gives the plan. The 1 m survey gives the roofs, and it lost the turret. A camera fitted to a photo from 2025 gives
the turret, the cornices and the bays of both fronts, within about .3 m. The pavement is 23.5 m above the sea.
The red cladding of the stage tower is newer than the survey. Its place is that of the tower in the survey, and its height comes
from the same photo. Large posters cover three bays in all photos. They stay plain here, and so do the walls at the back."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

STONE, DARK = "stone", "stone:dark"
MATERIALS = {STONE: (0xAE9B7B, 0, .85), DARK: (0x897C67, 0, .9), "glass": (0x3A4247, .15, .2), "door": (0x742A26, 0, .6), "iron": (0x2D3032, .2, .6),
             "lead": (0x807E79, 0, .9), "copper": (0x769F8C, .1, .7), "rust": (0x7C463A, .1, .8)}
FOOT = -3
O = np.array([530110-530138, 181330-181353])
# The outline from the corner along the south-east front, round the back and down the west front
SE0, SE1, NE, NW, W1, W0 = (np.array(q)+O for q in ((20.92, 6.4), (48.88, 17.4), (37.82, 41.28), (14.39, 36.9), (4.63, 32.45), (16.65, 7.78)))
BACK = [np.array(q)+O for q in ((37.82, 41.28), (25.82, 36.13), (23.99, 41.28), (14.39, 36.9))]
ALONG = (SE1-SE0)/np.linalg.norm(SE1-SE0)
IN = np.array([-ALONG[1], ALONG[0]])
UP = (W1-W0)/np.linalg.norm(W1-W0)
BOW = [np.array(q)+O for q in ((16.25, 8.6), (16.9, 7.4), (18.1, 6.45), (19.5, 6.1), (20.95, 6.3), (22.7, 6.95), (24.39, 7.77))]    # the round corner
AXIS = np.array((19.9, 10.2))+O                         # the middle of the turret
CORNICE, TOP = 13.6, 14.6


def ring(c, a, n=8, turn=0.):
    t = turn + (np.arange(n)+.5)*2*np.pi/n
    return [tuple(np.asarray(c) + a/np.cos(np.pi/n)*np.array([np.cos(q), np.sin(q)])) for q in t]


TURN = np.arctan2(-1, -.12)                             # one side of the turret looks over the corner


def drum(m, name, c, rows, top=True, under=False, turn=TURN, n=8):
    """A shape with n sides through rows of (half its width, height)."""
    v = lambda q, h: np.array([q[0], h, -q[1]])
    for (a, h), (b, g) in zip(rows, rows[1:]):
        p, q = ring(c, a, n, turn), ring(c, max(b, .001), n, turn)
        for k in range(n):
            j = (k+1) % n
            m.add(name, [t for t in ([v(p[k], h), v(p[j], h), v(q[j], g)], [v(p[k], h), v(q[j], g), v(q[k], g)]) if np.linalg.norm(np.cross(t[1]-t[0], t[2]-t[0])) > 1e-6])
    for on, (a, h), flip in ((top, rows[-1], 1), (under, rows[0], -1)):
        if on:
            p = ring(c, a, n, turn)
            for k in range(1, n-1):
                m.add(name, [[v(p[0], h), v(p[k], h), v(p[k+1], h)][::flip]])


class Wall(Front):
    """A piece of a front from a to b, with the outside on the right hand. s counts from a."""
    def __init__(self, m, a, b, far):
        t = np.asarray(b)-np.asarray(a)
        super().__init__(m, a, b, np.asarray(a) + t/2 + np.array([-t[1], t[0]]))
        self.far, self.holes = far, []

    def light(self, shape, cols=2, rows=2, name="glass", deep=.25, frame=STONE):
        if self.far:
            self.relief(name, s.simplify(shape, .1), .04, .04, "none")
            return
        self.holes.append(shape)
        self.relief(name, shape, -deep, -deep, "none")
        x0, y0, x1, y1 = shape.bounds
        for k in range(1, cols):
            self.relief(frame, s.box(x0+(x1-x0)*k/cols-.03, y0, x0+(x1-x0)*k/cols+.03, y1).intersection(shape), -deep+.04, -deep+.04, "none")
        for k in range(1, rows):
            self.relief(frame, s.box(x0, y0+(y1-y0)*k/rows-.03, x1, y0+(y1-y0)*k/rows+.03).intersection(shape), -deep+.04, -deep+.04, "none")

    def rect(self, c, half, lo, hi, cols=2, rows=2, frame=True, name="glass"):
        self.light(s.box(c-half, lo, c+half, hi), cols, rows, name)
        if frame and not self.far:
            self.relief(STONE, s.box(c-half-.14, lo-.14, c+half+.14, hi+.2).difference(s.box(c-half, lo, c+half, hi)), 0, .09)

    def lunette(self, c, half=1.25, lo=11.75):
        t = np.linspace(0, np.pi, 11)
        shape = s.Polygon([(c+half*np.cos(q), lo+1.05*np.sin(q)) for q in t])
        self.light(shape, 4, 2, frame="door")
        if not self.far:
            self.relief(STONE, s.Polygon([(c+(half+.3)*np.cos(q), lo+1.35*np.sin(q)) for q in t]).difference(shape), 0, .16)
            self.box(STONE, c-.2, c+.2, lo+1, CORNICE, 0, .3, (4,))

    def oculus(self, c, h=12.3, r=.42):
        disc = s.Point(c, h).buffer(r, quad_segs=2 if self.far else 5)
        self.light(disc, 2, 2)
        if not self.far:
            self.relief(STONE, s.Point(c, h).buffer(r+.24, quad_segs=5).difference(disc), 0, .16)
            self.box(STONE, c-.12, c+.12, h+r, h+r+.5, 0, .25, (4,))

    def bracket(self, c):
        """A carved bracket below the cornice."""
        if not self.far:
            self.box(STONE, c-.2, c+.2, 11.9, 12.5, 0, .22, (4,))
            self.box(STONE, c-.24, c+.24, 12.5, CORNICE, 0, .45, (4,))

    def pier(self, a, b, hi=10.75):
        """A broad flat pier with deep joints."""
        self.box(STONE, a, b, 4.4, hi, 0, .22, (4,))
        self.box(STONE, a-.1, b+.1, hi-.45, hi, 0, .34, (4,))
        if not self.far:
            for h in np.arange(4.9, hi-.6, .5):
                self.box(DARK, a, b, h, h+.07, .2, .228, (1, 0, 3, 4, 5))

    def panel(self, a, b, lo=4.95, hi=10.4):
        """A plain sunk field where the posters hang."""
        if self.far:
            self.relief(DARK, s.box(a, lo, b, hi), .03, .03, "none")
            return
        shape = s.box(a, lo, b, hi)
        self.holes.append(shape)
        self.relief(DARK, shape, -.12, -.12, "none")

    def finish(self, top=TOP, cornice=CORNICE, joints=True):
        shape = s.box(0, FOOT, self.width, top)
        if self.far:
            self.relief(STONE, shape, 0, 0, "none")
            self.relief(DARK, s.box(0, cornice+.3, self.width, cornice+.8), .05, .05, "none")
            self.box(STONE, 0, self.width, 12.3, top, -.45, 0, (2,))
            return
        holes = s.union_all(self.holes) if self.holes else s.Polygon()
        self.relief(STONE, shape.difference(holes), 0, 0, "none")
        for q in self.holes:
            self.reveal(STONE, q, -.3)
        w = self.width
        if joints:
            free = holes.buffer(.1)
            for h in np.arange(.5, 3.5, .45):
                self.relief(DARK, s.box(0, h-.03, w, h+.03).difference(free), .008, .008, "none")
        self.box(DARK, 0, w, FOOT, .35, 0, .1, (0, 4))
        self.box(STONE, 0, w, 10.75, 11.1, 0, .25, (4,)) if cornice > 13 else None
        self.cornice(STONE, 0, w, cornice, cornice+.75, .75)
        self.box(DARK, 0, w, cornice+.75, cornice+.86, -.1, .78, (0,))
        self.row(STONE, 0, w, .5, .2, cornice+.12, cornice+.36, 0, .42)
        self.box(STONE, 0, w, top-.18, top+.02, -.45, .08, ())
        self.box(STONE, 0, w, 12.3, top-.1, -.45, -.32)     # the back of the parapet


def parapet_block(m, f, a, b, top=17.2, deep=1.1):
    """The heavy blocks on the parapet over the wide bays."""
    f.box(STONE, a, b, TOP-.1, top-.9, -deep, .05)
    f.box(STONE, a+.5, b-.5, top-.9, top, -deep, 0)
    f.box(DARK, a-.12, b+.12, top-1.0, top-.86, -deep-.05, .15)
    if not f.far:
        for x in (a+.2, b-.2):
            f.lathe(STONE, x, -.5, [(.3, top-.9), (.34, top-.6), (.2, top-.3), (.02, top-.2)], 6)


def fronts(m, far):
    # The south-east front, from the round corner to its end
    p = lambda q: SE0+ALONG*q
    f = Wall(m, p(3.73), p(23.4), far)
    at = lambda q: q-3.73
    f.pier(at(3.75), at(5.13))
    f.panel(at(5.4), at(9.7))
    f.pier(at(10), at(10.95))
    f.lunette(at(7.45))
    for q in (5.3, 9.6, 10.95, 17.7, 18.9, 21.7):
        f.bracket(at(q))
    for q in (12.23, 14.25, 16.24):
        f.oculus(at(q))
    f.rect(at(11.95), .33, 6.9, 9.2)
    f.rect(at(17.6), .33, 6.9, 9.2)
    for q in (13.4, 14.45, 15.5):
        f.rect(at(q), .36, 6.75, 9.35)
        f.rect(at(q), .36, 4.85, 5.9, 2, 1)
    f.lunette(at(20.3), 1.0)
    f.rect(at(20.3), .55, 6.9, 9.2)
    f.rect(at(20.3), .55, 4.85, 5.9, 2, 1)
    f.pier(at(22.1), at(23.35))
    f.light(s.box(at(11.2), 0, at(17), 2.6), 1, 1, "door")          # the wide door of the stage
    f.light(s.box(at(6.2), 0, at(7.6), 2.5), 1, 1, "door")
    f.rect(at(9.2), .4, 1.2, 2.6)
    f.rect(at(19.6), .4, 1.2, 2.6)
    f.finish()
    parapet_block(m, f, at(5.3), at(9.4))
    parapet_block(m, f, at(18.9), at(21.9), 16.2)
    # Its lower end with four floors
    f = Wall(m, p(23.4), SE1, far)
    for lo, hi in ((10.9, 12), (8, 9.6), (5.2, 6.9)):
        for q in (1.1, 2.4, 3.7, 5.0, 6.1)[:3 if far else 5]:
            f.rect(q*(1.7 if far else 1), .42 if not far else .7, lo, hi)
    f.rect(1.6, .5, 1.1, 2.6)
    f.light(s.box(3.6, 0, 5, 2.5), 1, 1, "door")
    f.finish(13.9, 12.45)
    if not far:
        for h in (4.5, 7.4, 10.3):
            f.box(STONE, 0, f.width, h, h+.22, 0, .14, (4,))
    # The west front. s counts from its far end
    size = np.linalg.norm(W1-W0)
    f = Wall(m, W1, W0+UP*.92, far)
    at = lambda q: size-q
    f.pier(at(2.36), at(.95))
    f.panel(at(11), at(2.7))
    f.lunette(at(5.4))
    for q in (3.4, 7.4, 10.0, 16.5, 21.2, 24.4):
        f.bracket(at(q))
    for q in (11.1, 13.25, 15.3, 25.9):
        f.oculus(at(q))
    f.box(STONE, at(16.1), at(11.4), 4.9, 9.9, 0, .7, (4,))         # a part with windows that stands out
    f.box(DARK, at(16.25), at(11.25), 9.9, 10.05, 0, .85, (4,))
    if not far:
        g = Wall(m, W1+(W0-W1)/size*at(16.1)-np.array([UP[1], -UP[0]])*.7, W1+(W0-W1)/size*at(11.4)-np.array([UP[1], -UP[0]])*.7, far)
        for q in (1.2, 3.5):
            g.relief("glass", s.box(q-.45, 7.1, q+.45, 9.1), .02, .02, "none")
            g.relief("glass", s.box(q-.45, 5.3, q+.45, 6.2), .02, .02, "none")
            g.relief(DARK, s.box(q-.6, 6.95, q+.6, 9.3).difference(s.box(q-.45, 7.1, q+.45, 9.1)), 0, .08)
    f.lunette(at(22.8), 1.0)
    for q in (18.6, 20.2, 22.8, 25.9):
        f.rect(at(q), .42, 7.0, 9.1)
        f.rect(at(q), .42, 5.0, 6.1, 2, 1)
    f.pier(at(18.0), at(17.0))
    f.pier(at(27.4), at(26.9))
    for q in (4, 6, 8, 10, 18.8, 20.4):
        f.rect(at(q), .42, 1.3, 2.7)
    f.light(s.box(at(16.1), 0, at(14.9), 2.5), 1, 1, "door")
    f.light(s.box(at(25.8), 0, at(23.9), 2.6), 1, 1, "door")
    f.finish()
    parapet_block(m, f, at(7.6), at(3.4))
    parapet_block(m, f, at(24.3), at(21.3), 16.2)
    # The round corner: five plain faces with small windows above, and the doors below
    for k, (a, b) in enumerate(zip(BOW, BOW[1:])):
        f = Wall(m, a, b, far)
        w = f.width
        f.panel(0, w, 4.95, 10.4)
        if k in (1, 2, 3, 4):
            f.rect(w/2, .32, 11.5, 12.8)
            f.bracket(.12)
        if k in (1, 2, 4):
            f.light(s.box(.12, 0, w-.12, 2.9), 2, 3, "door", .5)
        f.finish()
    m.prism(STONE, [*BOW, AXIS], TOP-.3, TOP, "lead")


def canopy(m, far):
    """The iron canopy round the corner, 3.6 m over the pavement."""
    out = lambda q, n, d: tuple(np.asarray(q)+np.asarray(n)*d)
    west, south = np.array([UP[1], -UP[0]])*-1, -IN
    wall = [W0+UP*26.9, *BOW, SE0+ALONG*28.5]
    edge = [W0+UP*26.9+west*1.7]
    for q in BOW:
        n = q-AXIS
        edge.append(q+n/np.linalg.norm(n)*(1.7 if far else 1.7))
    edge.append(SE0+ALONG*28.5+south*1.7)
    shape = s.Polygon([*(out(q, (0, 0), 0) for q in wall), *(tuple(q) for q in edge[::-1])]).buffer(0)
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > 1:
            m.prism("iron", list(part.exterior.coords)[:-1], 3.65, 4.25, "lead")
            for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                c = [np.array([q[0], 3.65, -q[1]]) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                m.add("iron", [c[::-1]])


def turret(m, far):
    c = AXIS
    drum(m, STONE, c, [(3.55, TOP-.4), (3.55, 15.2), (3.2, 15.6), (3.0, 16.3), (2.85, 16.8)], True)
    drum(m, STONE, c, [(2.72, 16.8), (2.72, 20.3)], False)
    drum(m, DARK, c, [(2.72, 20.25), (3.0, 20.35), (3.0, 20.6)], True, True)
    drum(m, STONE, c, [(2.65, 20.6), (2.5, 21.2), (2.3, 21.25), (2.15, 22.4), (2.15, 22.8)], True)
    drum(m, DARK, c, [(1.15, 22.8), (1.15, 26)], False)
    drum(m, STONE, c, [(1.95, 26), (1.95, 26.45)], False, True)
    drum(m, DARK, c, [(2.0, 26.45), (2.6, 26.75), (2.6, 27)], True, True)
    drum(m, STONE, c, [(1.95, 27), (1.75, 27.3), (1.6, 28)], False)
    drum(m, DARK, c, [(1.75, 28), (1.75, 28.15)], True, True)
    drum(m, "copper", c, [(1.2, 28.15), (1.0, 28.5), (1.0, 28.8), (1.25, 28.95), (1.25, 29.1), (.75, 29.5), (.62, 29.75), (.38, 29.95), (.45, 30.6), (.3, 30.7)] if not far else [(1.2, 28.15), (1.1, 29.1), (.45, 29.9), (.4, 30.7)], False)
    drum(m, "copper", c, [(.2, 30.65), (.48, 30.9), (.56, 31.25), (.48, 31.6), (.05, 31.8)] if not far else [(.3, 30.7), (.55, 31.25), (.05, 31.8)], False)
    corners = ring(c, 1.85, 8, TURN)
    for k in range(8):
        p, q = np.array(corners[k-1]), np.array(corners[k])
        f = Front(m, *(np.array(x) for x in (ring(c, 2.72, 8, TURN)[k-1], ring(c, 2.72, 8, TURN)[k])), c)
        w = f.width
        f.relief("glass", s.Point(w/2, 19.2).buffer(.5, quad_segs=2 if far else 4), .03, .03, "none")
        if far:                                         # one thick column at each corner in place of two
            t = c + (q-c)*.98
            m.prism(STONE, [tuple(t+.34*np.array(z)) for z in ((1, 0), (0, 1), (-1, 0), (0, -1))], 22.8, 26)
            continue
        f.relief(STONE, s.Point(w/2, 19.2).buffer(.75, quad_segs=5).difference(s.Point(w/2, 19.2).buffer(.5, quad_segs=4)), 0, .16)
        for h in np.arange(17.2, 20.2, .42):
            for a, b in ((0, .45), (w-.45, w)):
                f.box(STONE, a, b, h, h+.3, 0, .09, (4,))
        for j in (.17, .83):                            # two columns near each corner
            t = p+(q-p)*j
            drum(m, STONE, t, [(.24, 22.8), (.24, 22.95), (.19, 23.0), (.16, 25.7), (.24, 25.85), (.24, 26)], False, n=8)
        # The heavy blocks with small domes round the foot
        n = (p+q)/2-c
        n /= np.linalg.norm(n)
        t = np.array([-n[1], n[0]])
        b = c+n*3.15
        m.prism(STONE, [tuple(b+t*x+n*y) for x, y in ((-.55, -.6), (.55, -.6), (.55, .55), (-.55, .55))][::1], TOP, 16.9)
        m.prism(DARK, [tuple(b+t*x+n*y) for x, y in ((-.68, -.6), (.68, -.6), (.68, .68), (-.68, .68))], 16.9, 17.05)
        drum(m, STONE, b, [(.5, 17.05), (.47, 17.35), (.32, 17.6), (.02, 17.7)], False, n=8)
    if far:
        drum(m, STONE, c, [(3.6, TOP), (3.6, 17.2)], True)


def back(m, far):
    """The roofs, the seats, the stage tower with its red cladding, and plain walls at the back."""
    whole = s.Polygon([*BOW, SE1, *BACK, W1]).buffer(0)
    core = whole.buffer(-.32 if not far else -.04, join_style="mitre")
    core = core.difference(s.Polygon([AXIS+np.array(q) for q in ((-6, -6), (6, -6), (4.4, -1.4), (-3.2, .3))]))
    place = lambda a, b, c, d: s.Polygon([SE0+ALONG*x+IN*y for x, y in ((a, c), (b, c), (b, d), (a, d))])
    stage = core.intersection(place(16.6, 29.2, 5.5, 26))
    strip = core.intersection(place(-9, 40, -9, 8)).difference(stage)
    rest = core.difference(s.union_all([stage, strip]))
    for shape, h, name in ((strip, 14.2, STONE), (rest, 12.6, STONE), (stage, 20.3, "rust")):
        for part in s.get_parts(shape):
            if part.geom_type == "Polygon" and part.area > .5:
                m.prism(name, list(part.exterior.coords)[:-1], FOOT, h, "lead")
    seats = place(1, 13, 9, 24).intersection(core).buffer(-.8)
    m.prism("lead", list(s.simplify(seats, .3).exterior.coords)[:-1], 12.5, 15.2)
    # The folds of red steel over the stage, which fall towards the east
    n = 5
    for k in range(n):
        a, b = 16.4+12.9*k/n, 16.4+12.9*(k+1)/n
        q = [SE0+ALONG*x+IN*y for x, y in ((a, 5.45), (a+.35, 4.5), (b, 5.45), (b, 25.8), (a, 25.8))]
        m.prism("rust", q, 14.5, 24-.42*k, "rust")
    # The walls at the back
    line = [SE1, *BACK, W1]
    for a, b in zip(line, line[1:]):
        f = Wall(m, a, b, far)
        n = max(1, round(f.width/3.2))
        for k in range(n):
            if f.width > 6:
                for lo, hi in ((5, 6.5), (8.6, 10.1)):
                    f.light(s.box((k+.5)*f.width/n-.45, lo, (k+.5)*f.width/n+.45, hi))
        f.relief(DARK, s.box(0, FOOT, f.width, 12.8).difference(s.union_all(f.holes) if f.holes else s.Polygon()), 0, 0, "none")
        for q in f.holes:
            f.reveal(DARK, q, -.3)


def build(far=False):
    m = Model(MATERIALS)
    fronts(m, far)
    canopy(m, far)
    turret(m, far)
    back(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "shaftesbury-theatre.glb")
    build(True).save(here / "shaftesbury-theatre-far.glb")
