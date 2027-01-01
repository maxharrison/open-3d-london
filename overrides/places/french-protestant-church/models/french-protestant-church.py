"""The French Protestant Church in Soho Square, by Aston Webb, 1893: a front of red terracotta and dark brick with two towers, a bay and a gable,
and the long roof of the church behind it.

OSM way/58645388 gives the plan and the 1 m survey the roofs. A camera fitted to a photo from the pavement gives the parts of the front, within
about .4 m. The name on the front is left out. NOTES.md says what is guessed. The ground is 25.7 m above the sea."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

TERRA, BRICK, PALE = "stone", "brick", "stone:pale"
MATERIALS = {TERRA: (0xA3664F, 0, .8), BRICK: (0x5A4B46, 0, .9), PALE: (0xBDB4A2, 0, .85), "glass": (0x39434A, .15, .2), "sash": (0xCFC8B4, 0, .6),
             "slate": (0x5F615E, 0, .9), "iron": (0x25282A, .1, .6), "lead": (0x707274, .1, .8)}
FOOT = -3
O = np.array([529620-529645, 181270-181295])
at = lambda *q: np.array(q, float)+O
OUTLINE = s.Polygon([at(*q) for q in ((15.16, 40.12), (22.24, 43.29), (28.59, 29.26), (34.9, 15.96), (21.54, 9.58), (17.66, 18.21), (9.04, 37.39))])
A, B = at(21.54, 9.58), at(34.9, 15.96)                 # the front from west to east
ALONG = (B-A)/np.linalg.norm(B-A)                       # u counts along the front from the west, d goes into the building
IN = np.array([-ALONG[1], ALONG[0]])
SIZE = 14.81
MID = 7.6                                               # the middle of the front
TOWERS, HALF, OUT = (2.9, 12.3), 1.25, .45              # the towers: their middles, half their width, and how far they stand out
BAND = 5.7                                              # where the terracotta of the ground floor ends


def place(*q):
    return s.Polygon([A+ALONG*u+IN*d for u, d in q])


def point(u, d, h):
    e = A+ALONG*u+IN*d
    return np.array([e[0], h, -e[1]])


def face(m, name, *q):
    """A flat face through (u, d, height) points that looks up."""
    p = [point(*k) for k in q]
    t = np.array([[p[0], p[k], p[k+1]] for k in range(1, len(p)-1)])
    n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])
    m.add(name, np.where((n[:, 1] >= 0)[:, None, None], t, t[:, ::-1]))


def solid(m, name, shape, lo, hi, top="lead"):
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > .02:
            m.prism(name, list(part.exterior.coords)[:-1], lo, hi, top)


def arch(c, r, lo, spring, n=8):
    t = np.linspace(0, np.pi, n+1)
    return s.Polygon([(c-r, lo), (c+r, lo), *zip(c+r*np.cos(t), spring+r*np.sin(t))])


def flat_arch(c, half, lo, hi):
    """A window with a low curved head."""
    t = np.linspace(-1, 1, 7)
    return s.Polygon([(c-half, lo), (c+half, lo), *[(c-q*half, hi-.22*q*q) for q in t]])


class Wall(Front):
    """A piece of wall that collects its openings."""
    def __init__(self, m, a, b, inside, far):
        super().__init__(m, a, b, inside)
        self.far, self.holes = far, []

    def light(self, shape, cols=3, rows=4, deep=.2, frame=True):
        if self.far:
            self.relief("glass", s.simplify(shape, .1), .04, .04, "none")
            return
        self.holes.append(shape)
        self.reveal(TERRA, shape, -deep)
        self.window(shape, -deep, cols, rows, .035, .06, wood="sash")
        if frame:
            x0, y0, x1, y1 = shape.bounds
            self.relief(TERRA, s.box(x0-.17, y0-.14, x1+.17, y1+.3).difference(shape), 0, .07)
            self.box(TERRA, x0-.22, x1+.22, y1+.3, y1+.42, 0, .14, (4,))

    def finish(self, name, shape):
        holes = s.union_all(self.holes) if self.holes else s.Polygon()
        self.relief(name, shape.difference(holes), 0, 0, "none")


def ground(m, f, far):
    """The five round arches of the ground floor, with the deep portal in the middle."""
    w = f.width
    arches = ((.98, .92, 3.15), (3.45, 1.12, 3.15), (11.0, 1.22, 3.15), (13.62, 1.08, 3.3))
    portal = arch(7.45, 1.9, 0, 3.1, 6 if far else 14)
    wall = s.box(0, FOOT, w, BAND)
    if far:
        f.relief(TERRA, wall, 0, 0, "none")
        for c, r, h in arches:
            f.relief("glass", arch(c, r*.75, 1.4 if c < 13 else 0, h, 4), .04, .04, "none")
        f.relief("iron", arch(7.45, .85, 0, 3, 4), .04, .04, "none")
        return
    cut = [arch(c, r*.86, 1.35 if c < 13 else 0, h) for c, r, h in arches]
    f.relief(TERRA, wall.difference(s.union_all([*cut, portal])), 0, 0, "none")
    for (c, r, h), q in zip(arches, cut):
        f.reveal(TERRA, q, -.38)
        ring = arch(c, r+.12, h, h, 12).difference(arch(c, r*.86, h-.1, h, 12))
        f.relief(TERRA, ring, 0, .12)
        if c < 13:                                      # two tall lights and the small ones above them
            lights = [arch(c+j*r*.42, r*.33, 1.45, h-.05, 6) for j in (-1, 1)]
            small = arch(c, r*.72, h, h, 8).difference(s.union_all([q.buffer(.09) for q in lights])).difference(s.box(c-.07, 0, c+.07, 9))
            f.relief(TERRA, q.difference(s.union_all([*lights, small])), -.38, -.3, "holes")
            for z in lights:
                f.window(z, -.38, 3, 6, .03, .06, wood="sash")
            f.relief("glass", small, -.38, -.38, "none")
            f.box(TERRA, c-.06, c+.06, 1.4, h+.1, -.35, -.18, (4,))
            f.box(TERRA, c-r*.86, c+r*.86, 1.25, 1.4, -.38, .1, (4,))
        else:                                           # a door with small lights above
            f.relief("iron", s.box(c-r*.86, 0, c+r*.86, 2.55), -.38, -.38, "none")
            for j in (-1, 1):
                for y in (.3, 1.05, 1.8):
                    f.box("iron", c+j*.42-.28, c+j*.42+.28, y, y+.55, -.38, -.34, (4,))
            f.box(TERRA, c-r*.86, c+r*.86, 2.55, 2.85, -.38, -.2, (4,))
            lights = [arch(c+j*.44, .34, 2.95, 3.0, 6) for j in (-1, 1)]
            f.relief(TERRA, q.intersection(s.box(0, 2.85, w, 9)).difference(s.union_all(lights)), -.38, -.32, "holes")
            for z in lights:
                f.relief("glass", z, -.38, -.38, "none")
    for a, b in ((0, .12), (1.85, 2.4), (4.5, 5.5), (9.4, 9.85), (12.18, 12.6), (14.6, w)):     # dark bands and small shafts between them
        for h in (1.6, 2.2, 2.8):
            f.box(BRICK, a, b, h, h+.22, 0, .015, (4,))
    for c in (2.12, 5.0, 9.62, 12.38):
        f.lathe(TERRA, c, .1, [(.16, 1.3), (.09, 1.5), (.09, 2.85), (.17, 3.1), (.17, 3.2)], 6)
    f.box(TERRA, 0, w, .9, 1.05, 0, .14, (4,))
    # The portal: three rings, each deeper than the last, and the carved panel over the door
    radii, deep = (1.9, 1.56, 1.22, .86), (0, -.32, -.64, -1.0)
    for k in range(3):
        outer, inner = (arch(7.45, r, 0, 3.1, 14) for r in radii[k:k+2])
        f.reveal(TERRA, outer, deep[k+1], deep[k])
        f.relief(TERRA, outer.difference(inner), deep[k+1], deep[k+1], "none")
        for j in (-1, 1):                               # shafts in the corners
            f.lathe(TERRA, 7.45+j*(radii[k+1]+.17), deep[k+1]+.12, [(.13, .3), (.08, .5), (.08, 2.85), (.14, 3.1)], 6)
    f.relief(TERRA, arch(7.45, 2.02, 3.1, 3.1, 14).difference(arch(7.45, 1.8, 3, 3.1, 14)), 0, .12)
    for k in range(13):                                 # leaves along the first ring
        t = np.pi*(k+.5)/13
        f.bump(TERRA, 7.45+1.72*np.cos(t), 3.1+1.72*np.sin(t), .11, -.32, .12)
    inner = arch(7.45, .86, 0, 3.1, 14)
    f.reveal(TERRA, inner, -1.2, -1.0)
    f.relief("iron", s.box(6.59, 0, 8.31, 2.62), -1.2, -1.2, "none")
    f.relief(PALE, inner.intersection(s.box(6, 2.62, 9, 5)), -1.2, -1.12)
    for x, y, r in ((7.45, 3.6, .2), (7.0, 3.15, .16), (7.3, 3.1, .15), (7.6, 3.12, .15), (7.92, 3.15, .16), (7.12, 3.52, .1), (7.8, 3.52, .1)):
        f.bump(PALE, x, y, r, -1.12, .07)
    for j in range(4):
        for y in (.35, 1.1, 1.85):
            f.box("iron", 6.72+.4*j, 6.72+.4*j+.28, y, y+.55, -1.2, -1.16, (4,))
    f.box(PALE, 6.59, 8.31, FOOT, .06, -1.2, 0, (0, 4))


def upper(m, f, far):
    """The wall over the ground floor, between and beside the towers."""
    w = f.width
    shape = s.box(0, BAND, w, 13.3)
    for c in (4.8, 5.9, 9.35, 10.45):
        f.light(flat_arch(c, .38, 5.95, 7.25))
        f.light(s.box(c-.38, 8.95, c+.38, 10.3))
    for c in (.55, 14.2):                               # pairs of small lattice windows in the narrow bays
        for lo in (6.3, 9.8):
            for j in (-1, 1):
                f.light(s.box(c+j*.24-.17, lo, c+j*.24+.17, lo+.6), 1, 1, .15, False)
            if not far:
                f.relief(TERRA, s.box(c-.55, lo-.15, c+.55, lo+.85).difference(s.union_all([s.box(c+j*.24-.17, lo, c+j*.24+.17, lo+.6) for j in (-1, 1)])), 0, .06)
    f.finish(BRICK, shape)
    f.box(TERRA, 0, w, BAND-.12, BAND+.1, 0, .16, (4,))
    a, b = TOWERS[0]+HALF, TOWERS[1]-HALF
    f.box(TERRA, a, b, 11.75, 12.15, 0, .12, (4,))
    f.box(TERRA, a, b, 12.15, 12.5, 0, .3, (4,))
    if not far:
        f.row(TERRA, a, b, .32, .16, 11.85, 12.15, .1, .26)
        f.box(TERRA, a, b, 8.7, 8.85, 0, .08, (4,))
    for x0, x1 in ((0, TOWERS[0]-HALF), (TOWERS[1]+HALF, w)):
        f.box(TERRA, x0, x1, 11.7, 13.85, -.35, .03, (0, 4))
        f.box(TERRA, x0, x1, 13.65, 13.9, -.4, .16)
        f.box("iron", x0+.1, x1-.1, 12.55, 12.9, 0, .42)            # the small iron balconies
        f.relief("glass", s.box(x0+.2, 12.95, x1-.2, 13.5), .05, .05, "none")


def bay(m, far):
    """The bay in the middle with its slanting sides, up to the gable."""
    q = [(6.5, 0), (7.08, -.7), (8.14, -.7), (8.72, 0)]
    p = [A+ALONG*u+IN*d for u, d in q]
    for k in range(3):
        f = Wall(m, p[k], p[k+1], A+ALONG*MID+IN*5, far)
        w = f.width
        half = .36 if k == 1 else .2
        f.light(flat_arch(w/2, half, 5.95, 7.2), 3 if k == 1 else 2, 4, .12)
        f.light(s.box(w/2-half, 8.95, w/2+half, 10.25), 3 if k == 1 else 2, 4, .12)
        f.light(s.box(w/2-half, 12.0, w/2+half, 13.05), 3 if k == 1 else 2, 3, .12)
        f.finish(BRICK, s.box(0, BAND, w, 13.7))
        for lo, hi, d in ((BAND-.1, BAND+.12, .14), (8.65, 8.82, .1), (11.6, 11.85, .14), (13.45, 13.75, .16)):
            f.box(TERRA, 0, w, lo, hi, 0, d, (4,))
        if not far:
            for x0, x1 in ((0, .1), (w-.1, w)):
                f.box(TERRA, x0, x1, BAND, 13.5, 0, .07, (0, 1, 4))
    face(m, "lead", *[(u, d, 13.72) for u, d in q])
    p = [(u, d) for u, d in ((6.3, 0), (7.0, -.85), (8.22, -.85), (8.92, 0))]
    solid(m, TERRA, place(*p), BAND-.45, BAND-.1, TERRA)
    t = [point(u, d, BAND-.45) for u, d in p]           # its underside
    v = np.array([[t[0], t[1], t[2]], [t[0], t[2], t[3]]])
    m.add(TERRA, v if np.cross(v[0][1]-v[0][0], v[0][2]-v[0][0])[1] < 0 else v[:, ::-1])


def gable(m, far):
    """The terracotta gable over the middle, with a cross on its tip and shell niches."""
    a, b, base, tip = TOWERS[0]+HALF+.15, TOWERS[1]-HALF-.15, 12.5, 16.7
    f = Front(m, A, B, A+IN*5)
    shape = s.Polygon([(a, base), (b, base), (MID, tip)])
    f.relief(TERRA, shape, -.4, .05)
    back = Front(m, A+IN*.4, B+IN*.4, A-IN*5)
    back.relief(TERRA, shape, 0, 0, "none")
    for x in (a, b):
        k = -1 if x == a else 1
        slope = s.Polygon([(x+k*.1, base), (MID, tip+.1), (MID, tip-.16), (x-k*.16, base)])
        f.relief(TERRA, slope, -.4, .2)
        face(m, "slate", (x, .3, base+.1), (MID, .3, tip-.05), (MID, 4.6, tip-.05), (x, 4.6, base+.1))
    f.box(TERRA, MID-.07, MID+.07, tip, tip+1.05, -.2, -.05)
    f.box(TERRA, MID-.33, MID+.33, tip+.58, tip+.74, -.2, -.05)
    if far:
        return
    for x, y in ((5.4, 12.75), (6.0, 12.75), (9.2, 12.75), (9.8, 12.75), (6.9, 14.1), (7.6, 14.1), (8.3, 14.1)):
        q = arch(x, .22, y, y+.45, 6)
        f.relief(TERRA, arch(x, .3, y-.06, y+.45, 6).difference(q), .05, .16)
        f.relief(BRICK, q, .06, .06, "none")
    f.box(TERRA, 6.3, 8.9, 13.85, 14.0, .05, .18, (4,))
    f.garland(TERRA, 7.15, 8.05, 15.55, .2, .05, .13, 7)


def tower(m, c, far):
    """A square tower with a steep slate top."""
    a, b, top = c-HALF, c+HALF, 14.15
    deep = 2.2
    f = Wall(m, A+ALONG*a-IN*OUT, A+ALONG*b-IN*OUT, A+ALONG*c+IN*3, far)
    w = f.width
    f.light(flat_arch(w/2, .46, 5.95, 7.35), 3, 5)
    f.light(s.box(w/2-.46, 9.3, w/2+.46, 10.65), 3, 4)
    for j in (-1, 1):
        f.light(s.box(w/2+j*.3-.2, 12.45, w/2+j*.3+.2, 13.35), 1, 2, .2, False)
    f.finish(BRICK, s.box(0, BAND, w, 11.7))
    f.finish(TERRA, s.box(0, 11.7, w, top))
    walls = [f]
    for u in (a, b):                                    # the sides
        g = Front(m, A+ALONG*u-IN*OUT, A+ALONG*u+IN*deep, A+ALONG*c+IN)
        g.relief(BRICK, s.box(0, BAND, g.width, 11.7), 0, 0, "none")
        g.relief(TERRA, s.box(0, 11.7, g.width, top), 0, 0, "none")
        walls.append(g)
    g = Front(m, A+ALONG*a+IN*deep, A+ALONG*b+IN*deep, A+ALONG*c)
    g.relief(TERRA, s.box(0, 11, w, top), 0, 0, "none")
    for g in walls:
        g.box(TERRA, 0, g.width, 8.95, 9.1, 0, .1, (4,))
        if not far:
            for h in (12.2, 12.75, 13.3):
                g.box(BRICK, 0, .28, h, h+.2, 0, .015, (4,))
                g.box(BRICK, g.width-.28, g.width, h, h+.2, 0, .015, (4,))
    if not far:                                         # the two thin shafts beside the windows
        for x in (w/2-.78, w/2+.78):
            f.lathe(TERRA, x, .06, [(.03, 5.75), (.13, 5.95), (.13, 6.2), (.07, 6.35), (.07, 13.9)], 6)
        f.garland(TERRA, w/2-.5, w/2+.5, 12.15, .18, 0, .1, 6)
    # The foot on a cornice, which hangs over the ground floor
    q = [(a-.14, -OUT-.2), (b+.14, -OUT-.2), (b+.14, .1), (a-.14, .1)]
    solid(m, TERRA, place(*q), BAND-.55, BAND+.05, TERRA)
    t = [point(u, d, BAND-.55) for u, d in q]
    v = np.array([[t[0], t[1], t[2]], [t[0], t[2], t[3]]])
    m.add(TERRA, v if np.cross(v[0][1]-v[0][0], v[0][2]-v[0][0])[1] < 0 else v[:, ::-1])
    # The roof with its wide eaves
    e = .3
    q = [(a-e, -OUT-e), (b+e, -OUT-e), (b+e, deep+e), (a-e, deep+e)]
    solid(m, TERRA, place(*q), top-.2, top, "iron")
    t = [point(u, d, top-.2) for u, d in q]
    v = np.array([[t[0], t[1], t[2]], [t[0], t[2], t[3]]])
    m.add(TERRA, v if np.cross(v[0][1]-v[0][0], v[0][2]-v[0][0])[1] < 0 else v[:, ::-1])
    mid = (deep-OUT)/2
    ring = [(c+x*.95, mid+y*.95, 15.3) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for k in range(4):
        j = (k+1) % 4
        face(m, "slate", (*q[k], top), (*q[j], top), ring[j], ring[k])
        face(m, "slate", ring[k], ring[j], (c, mid, 18.3))
    f = Front(m, A+IN*mid, B+IN*mid, A+IN*9)
    f.lathe("iron", c, 0, [(.1, 18.1), (.17, 18.45), (.05, 18.65), (.05, 19.7)], 5)


def forecourt(m, far):
    """The low wall 1.4 m before the front, with its dips, piers and iron gates."""
    f = Front(m, A-IN*1.55, B-IN*1.55, A+IN*5)
    w, t = f.width, -.32
    piers = ((5.24, 6.0, 1.75, True), (9.32, 9.95, 1.75, True), (12.2, 12.75, 1.6, False), (2.45, 2.85, 1.5, False))
    dips = ((1.2, .95), (4.05, .95), (11.08, .95))
    for x0, x1, dip in ((0, 2.45, dips[0]), (2.85, 5.24, dips[1]), (9.95, 12.2, dips[2])):
        shape = s.box(x0, FOOT, x1, 1.35)
        if not far:
            c, r = dip
            hole = s.Polygon([(c+r*np.cos(k), 1.36-r*np.sin(k)) for k in np.linspace(0, np.pi, 11)])
            f.relief(TERRA, shape.intersection(hole.buffer(.14)).difference(hole), t-.05, .05)
            f.railing("iron", c-r+.03, c+r-.03, .45, 1.3, -.16, .13)
            shape = shape.difference(hole)
        for name, part in ((BRICK, shape.intersection(s.box(0, FOOT, w, .95))), (TERRA, shape.intersection(s.box(0, .95, w, 2)))):
            f.relief(name, part, t, 0)
            g = Front(m, A-IN*(1.55+t), B-IN*(1.55+t), A-IN*9)
            g.relief(name, part, 0, 0, "none")
        f.box(PALE, x0, x1, FOOT, .16, t, .04, (0,))
    for x0, x1, h, dome in piers:
        f.box(TERRA, x0, x1, FOOT, h, t-.12, .1, (0,))
        f.box(TERRA, x0-.05, x1+.05, h-.3, h-.12, t-.17, .15)
        if not far:
            for y in (.35, .85):
                f.box(BRICK, x0, x1, y, y+.22, t-.13, .115, (0, 1))
        c = (x0+x1)/2
        if dome:
            f.lathe(TERRA, c, t/2, [(.33, h), (.31, h+.14), (.2, h+.27), (.01, h+.33)], 8)
        else:
            f.box(TERRA, x0+.08, x1-.08, h, h+.1, t, 0, (0,))
    for x0, x1 in ((6.0, 9.32), (12.75, w)):            # the gates
        if far:
            f.box("iron", x0, x1, .1, 1.5, -.2, -.12)
        else:
            f.railing("iron", x0, x1, .08, 1.6, -.16, .14)
            f.box("iron", x0, x1, .75, .8, -.18, -.14)
    for x in (.03, w-.03):                              # its ends run back to the front
        g = Front(m, A+ALONG*x-IN*1.4, A+ALONG*x, A+ALONG*MID)
        for q in (g, Front(m, A+ALONG*(x+(.1 if x < 1 else -.1))-IN*1.4, A+ALONG*(x+(.1 if x < 1 else -.1)), A+ALONG*(-9 if x < 1 else 30))):
            q.relief(BRICK, s.box(0, FOOT, 1.4, 1.35), 0, 0, "none")
        face(m, BRICK, (x-.1 if x > 1 else x, -1.4, 1.35), (x if x > 1 else x+.1, -1.4, 1.35), (x if x > 1 else x+.1, 0, 1.35), (x-.1 if x > 1 else x, 0, 1.35))


def body(m, far):
    """The front range with its roof, the church behind it, and the low parts beside the church."""
    t = .04 if far else 1.25
    house = place((-1, t), (16, t), (16, 8.4), (-1, 8.4)).intersection(OUTLINE)
    solid(m, BRICK, house, FOOT, BAND-.7)
    t = .04 if far else .42
    solid(m, BRICK, place((-1, t), (16, t), (16, 8.4), (-1, 8.4)).intersection(OUTLINE), BAND-.8, 13.2)
    for u in (0, SIZE):                                 # the ends of the front
        f = Front(m, A+ALONG*u, A+ALONG*u+IN, A+ALONG*MID)
        f.relief(TERRA, s.box(0, FOOT, 1.4, BAND), 0, 0, "none")
        f.relief(BRICK, s.box(0, BAND, 1.4, 13.3), 0, 0, "none")
    w = SIZE-.02
    ridge, back = 18.0, 14.4
    face(m, "slate", (.02, .35, 13.2), (w, .35, 13.2), (w, 4.7, ridge), (.02, 4.7, ridge))
    face(m, "slate", (.02, 8.4, back), (w, 8.4, back), (w, 4.7, ridge), (.02, 4.7, ridge))
    f = Front(m, A+IN*8.4, B+IN*8.4, A)
    f.relief(BRICK, s.box(0, 12.9, SIZE, back), 0, 0, "none")
    # The end walls with steps, and the tall striped chimney on the east one
    steps = [(0, 14.2), (1.0, 15.2), (1.9, 16.2), (2.8, 17.4), (3.6, 18.4), (5.6, 18.4), (6.4, 17.2), (7.4, 16.0), (8.4, 14.9)]
    for u0, u1 in ((.02, .3), (SIZE-.3, SIZE-.02)):
        for (d0, h), (d1, _) in zip(steps, steps[1:]):
            solid(m, BRICK, place((u0, d0+.02), (u1, d0+.02), (u1, d1+.02), (u0, d1+.02)), 13, h, TERRA)
    u0, u1, d0, d1 = SIZE-1.1, SIZE-.02, 3.3, 5.2
    ring = lambda e: place((u0-e, d0-e), (u1+e*.2, d0-e), (u1+e*.2, d1+e), (u0-e, d1+e))
    solid(m, BRICK, ring(0), 14, 21.0, TERRA)
    for h in ((17.2, 18.6, 20.0) if not far else ()):
        solid(m, TERRA, ring(.02), h, h+.35, TERRA)
    solid(m, TERRA, ring(.12), 20.7, 21.1, TERRA)
    solid(m, TERRA, ring(.26), 21.1, 21.5, TERRA)
    # The lantern on the ridge
    f = Front(m, A+IN*4.6, B+IN*4.6, A+IN*9)
    n = 6 if far else 8
    f.lathe("slate", 7.2, 0, [(1.0, 17.5), (.62, 18.6), (.5, 19.6)], n)
    f.lathe("iron", 7.2, 0, [(.62, 19.6), (.62, 19.8), (.42, 19.8), (.42, 21.1), (.72, 21.1), (.72, 21.25), (.45, 21.7), (.08, 22.1), (.04, 22.4), (.04, 23.8)], n)
    if not far:
        for k in range(8):
            a = (k+.5)*np.pi/4
            c = A+ALONG*(7.2+.52*np.cos(a))+IN*(4.6+.52*np.sin(a))
            m.prism("iron", [tuple(c+np.array(q)*.06) for q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 19.75, 21.15)
        f.box("iron", 7.2-.22, 7.2+.22, 23.25, 23.3, -.02, .02)
    # The church: a long roof between two low flat parts
    a, b, c, end = 3.85, 10.85, 7.35, 30.5
    nave = place((a, 8.4), (b, 8.4), (b, end), (a, end)).intersection(OUTLINE.buffer(-.02))
    solid(m, BRICK, nave, FOOT, 10.2)
    solid(m, BRICK, OUTLINE.difference(nave.buffer(.005)).intersection(place((-9, 8.42), (20, 8.42), (20, 40), (-9, 40))), FOOT, 6.35)
    face(m, "slate", (a-.2, 8.4, 10.0), (c, 8.4, 13.75), (c, 27, 13.75), (a-.2, end+.1, 10.0))
    face(m, "slate", (b+.2, 8.4, 10.0), (c, 8.4, 13.75), (c, 27, 13.75), (b+.2, end+.1, 10.0))
    face(m, "slate", (a-.2, end+.1, 10.0), (b+.2, end+.1, 10.0), (c, 27, 13.75))
    if not far:
        for u, look in ((a, 30), (b, -30)):             # round windows high in the side walls
            f = Front(m, A+ALONG*u+IN*9, A+ALONG*u+IN*30, A+ALONG*(u+look)+IN*20)
            for k in range(6):
                q = arch(1.8+3.4*k, .5, 7.2, 8.9, 6)
                f.relief(TERRA, q.buffer(.15).difference(q), 0, .05)
                f.relief("glass", q, .02, .02, "none")


def build(far=False):
    m = Model(MATERIALS)
    f = Wall(m, A, B, A+IN*5, far)
    ground(m, f, far)
    upper(m, Wall(m, A, B, A+IN*5, far), far)
    bay(m, far)
    gable(m, far)
    for c in TOWERS:
        tower(m, c, far)
    forecourt(m, far)
    body(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "french-protestant-church.glb")
    build(True).save(here / "french-protestant-church-far.glb")
