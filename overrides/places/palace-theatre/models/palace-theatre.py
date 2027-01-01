"""The Palace Theatre at Cambridge Circus, by Thomas Collcutt and G. H. Holloway, 1891: red brick with bands of buff terracotta, a
curved front between two turrets with domes, and a gable with a figure that holds a torch.
OSM way/149173471 gives the plan. The 1 m survey gives the roofs: 45 m above the sea for the front block, 48 m for its ridge and the
fly tower, 51 m for the top of that, 43.2 m along Shaftesbury Avenue, 40 m along Greek Street, and a slope from 38 m to 43 m over
the seats. The pavement is 23.8 m above the sea, and heights count from it.
A camera fitted to a photo of the front gives its heights and its windows. The turrets of the survey place the bays of the side in
Shaftesbury Avenue. Its windows come from a second photo.
Not in any photo, so guessed and kept plain: the walls in Romilly Street and Greek Street.
The advertisements, the nest over the entrance and all letters are left out."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

TERRA = "stone:terra"                                   # the page draws blocks on it
MATERIALS = {"brick": (0xA46C53, 0, .9), TERRA: (0xB89880, 0, .85), "glass": (0x39434A, .2, .15), "iron": (0x25282B, .2, .6),
             "tile": (0x5C4C43, 0, .9), "door": (0x5A2A20, 0, .6), "lead": (0x7F7C77, 0, .85), "pale": (0x9C8773, 0, .8)}
E0, N0 = 529872, 181010
FOOT = -3
LIFT = .12                                              # The map puts the ground at 23.68 m
# The outline, from the north corner of the front along Romilly Street, Greek Street and Shaftesbury Avenue, and back along the front
PLAN = [(14.7, 26.66), (-23.05, 2.65), (-23.79, .71), (-12.05, -25.37), (-11.38, -26), (-10.87, -26.17), (-9.17, -24.91), (8.86, -8.75), (10.34, -7.37),
        (12.42, -5.13), (17.01, -.74), (17.9, .23), (24.69, 7.95), (25.29, 8.82), (25.2, 9.55), (23.83, 10.76), (20.93, 13.46), (20.21, 14.42),
        (18.95, 16.24), (17.95, 18.36), (16.69, 21.99), (15.18, 26.44), (14.95, 26.6)]
# Two frames. The front counts from its left end, and d goes out. The side counts x along Shaftesbury Avenue from its west end, and y in.
LEFT, ALONG, OUT = np.array([25.29, 8.82]), np.array([-.5104, .8599]), np.array([.8599, .5104])
WEST, EAST, IN = np.array([-10.87, -26.17]), np.array([.7216, .6923]), np.array([-.6923, .7216])
EDGE = [(0, 0), (2.1, -.27), (26.3, -1.09), (39.04, -.87), (49.28, 0)]      # the wall in Shaftesbury Avenue as (x, y)
GAP = .28                                               # from a wall to its panes


def fr(q, d):
    return LEFT + ALONG*q + OUT*d


def si(x, y):
    return WEST + EAST*x + IN*y


def v(q, h):
    return np.array([q[0], h, -q[1]])


def flat(m, name, shape, h, down=False):
    """A level face, or a sloping one when h is a function of the place."""
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > .01:
            for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                c = [v(q, h(q) if callable(h) else h) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                m.add(name, [c[::-1] if down else c])


def walls(m, name, shape, h0, h1):
    """The upright sides of a shape. h1 may be a function of the place."""
    for part in s.get_parts(shape):
        c = np.asarray(s.geometry.polygon.orient(part).exterior.coords)
        for a, b in zip(c, c[1:]):
            ta, tb = (h1(a), h1(b)) if callable(h1) else (h1, h1)
            m.add(name, [[v(a, h0), v(b, h0), v(b, tb)], [v(a, h0), v(b, tb), v(a, ta)]])


def solid(m, name, shape, h0, h1, top=None, under=False):
    walls(m, name, shape, h0, h1)
    flat(m, top or name, shape, h1)
    if under:
        flat(m, name, shape, h0, True)


TURN = np.arctan2(OUT[1], OUT[0])                       # one side of each turret looks to the circus


def ring(c, a, turn=TURN, n=8):
    """The corners of a turret with sides at the distance a from its middle."""
    t = turn + (np.arange(n)+.5)*2*np.pi/n
    return [tuple(np.asarray(c) + a/np.cos(np.pi/n)*np.array([np.cos(q), np.sin(q)])) for q in t]


def drum(m, name, c, a0, a1, h0, h1, top=False, under=False, turn=TURN, n=8, into=None):
    """One stage of a turret, which may get narrower. into is a direction whose sides are left out."""
    low, high = ring(c, a0, turn, n), ring(c, max(a1, .001), turn, n)
    for k in range(n):
        j = (k+1) % n
        if into is not None and (np.add(low[k], low[j])/2-c) @ into > .6*a0:
            continue
        m.add(name, [[v(low[k], h0), v(low[j], h0), v(high[j], h1)]] + ([[v(low[k], h0), v(high[j], h1), v(high[k], h1)]] if a1 > .01 else []))
    if top:
        flat(m, name, s.Polygon(high), h1)
    if under:
        flat(m, name, s.Polygon(low), h0, True)


# The stages of a turret as (material, bottom, top, how far it stands out). They go on round the building as bands.
STAGES = [(TERRA, 4.5, 5.5, .05), ("brick", 5.5, 6.75, 0), (TERRA, 6.75, 7, 0), ("brick", 7, 7.3, 0), ("tile", 7.3, 7.42, .1), ("brick", 7.42, 7.95, 0),
          (TERRA, 7.95, 8.15, 0), ("brick", 8.15, 8.75, 0), ("tile", 8.75, 8.9, .1), ("brick", 8.9, 9.45, 0), ("tile", 9.45, 9.57, .1), ("brick", 9.57, 10.35, 0),
          (TERRA, 10.35, 10.55, 0), ("brick", 10.55, 11.2, 0), (TERRA, 11.2, 11.4, 0), ("brick", 11.4, 11.8, 0), (TERRA, 11.8, 12.9, .04),
          (TERRA, 12.9, 13.1, .2), ("tile", 13.1, 13.3, .4), (TERRA, 13.3, 13.85, .06), ("brick", 13.85, 14.75, 0), (TERRA, 14.75, 15.7, .03),
          ("tile", 15.7, 15.95, .22)]
# Soot has made the top of every ledge dark, so these have the colour of the tiles
HIGH = [("brick", 15.95, 16.35, 0), (TERRA, 16.35, 16.55, 0), ("brick", 16.55, 17.2, 0), (TERRA, 17.2, 17.35, 0), ("brick", 17.35, 17.6, 0),
        (TERRA, 17.6, 18.25, .04), ("tile", 18.25, 18.5, .22)]
DOME = [(1, 19.85), (.97, 20.35), (.83, 20.8), (.6, 21.12), (.3, 21.32)]    # as parts of the width of the turret


def stages(m, c, a, rows, far, turn=TURN):
    into = np.array([-5., 5]) - c                       # in the far file the sides in the house are left out
    into /= np.linalg.norm(into)
    if far:                                             # few stages: brick, the pale zone at the foot and the friezes
        rows = [r for r in ((TERRA, 4.5, 5.5, 0), ("brick", 5.5, 11.8, 0), (TERRA, 11.8, 13.3, 0), ("brick", 13.3, 14.75, 0),
                            (TERRA, 14.75, 15.95, 0), ("brick", 15.95, 17.6, 0), (TERRA, 17.6, 18.5, 0)) if r[2] <= rows[-1][2] and r[1] >= rows[0][1]]
        if a < 1:                                       # the two thin posts
            rows = [("brick", 4.5, 11.8, 0), (TERRA, 11.8, 13.3, 0), ("brick", 13.3, 16.9, 0)]
    for k, (name, h0, h1, out) in enumerate(rows):
        above = rows[k+1][3] if k+1 < len(rows) else 0
        below = rows[k-1][3] if k else out
        drum(m, name, c, a+out, a+out, h0, h1, not far and out > above+.03, not far and out > below+.03, turn, into=into if far and h1 < 16 else None)


def dome(m, c, a, far, up=0, turn=TURN):
    """The dome with its ring of small gables and the lantern on top."""
    drum(m, TERRA, c, a if far else a-.12, a if far else a-.12, 18.5+up, 19.85+up if far else 19.7+up, turn=turn)
    if not far:
        edge = ring(c, a+.1, turn)
        for k in range(8):                              # a small gable on each side, with a post between two
            p, q = np.array(edge[k]), np.array(edge[(k+1) % 8])
            f = Front(m, p, q, c)
            w = f.width
            f.relief(TERRA, s.Polygon([(.12, 18.5), (w-.12, 18.5), (w/2, 19.3)]).difference(s.Polygon([(.34, 18.6), (w-.34, 18.6), (w/2, 19.07)])), -.25, 0)
            f.relief("brick", s.Polygon([(.34, 18.6), (w-.34, 18.6), (w/2, 19.07)]), -.1, -.1, "none")
            m.prism(TERRA, [tuple(p + (np.asarray(c)-p)*.1 + .09*np.array(z)) for z in ((1, 0), (0, 1), (-1, 0), (0, -1))], 18.5, 19.15)
        drum(m, TERRA, c, a, a, 19.7+up, 19.85+up, under=True, turn=turn)
    rows = [(k*a, h+up) for k, h in (DOME[::2] if far else DOME)]
    for (a0, h0), (a1, h1) in zip(rows, rows[1:]):
        drum(m, "pale", c, a0, a1, h0, h1, turn=turn)
    if far:
        drum(m, "pale", c, .33, .33, 21.2+up, 22.1+up, True, turn=turn, n=4)
        return
    drum(m, "pale", c, .3, .3, 21.3+up, 21.85+up, turn=turn)
    drum(m, "pale", c, .43, .43, 21.85+up, 21.97+up, True, True, turn=turn)
    drum(m, "pale", c, .34, .12, 21.97+up, 22.3+up, turn=turn)
    drum(m, "pale", c, .05, .01, 22.3+up, 22.65+up, turn=turn, n=4)


def corbel(m, c, a, far, h0=3.5, turn=TURN):
    if far:
        drum(m, TERRA, c, a*.6, a, h0, 4.5, under=True, turn=turn)
        return
    rows = [(.6, h0), (.93, 4.35), (1.06, 4.5)]
    for (a0, y0), (a1, y1) in zip(rows, rows[1:]):
        drum(m, TERRA, c, a*a0, a*a1, y0, y1, turn=turn)
    drum(m, TERRA, c, a*.6, a*.6, h0-.4, h0, under=True, turn=turn)


def arch(c, half, lo, hi, steps=8):
    """The outline of an opening with a round head."""
    t = np.linspace(0, np.pi, steps+1)
    return s.Polygon([(c-half, lo), (c+half, lo), *zip(c+half*np.cos(t), hi-half+half*np.sin(t))])


class Bay(Front):
    """A piece of wall between two places. It takes openings, and draws the wall, the reveals and the panes at the end."""
    def __init__(self, m, a, b, far, back=.3):
        a, b = np.asarray(a, float), np.asarray(b, float)
        t = (b-a)/np.linalg.norm(b-a)
        super().__init__(m, a, b, a + np.array([-t[1], t[0]]))      # outside is on the right hand from a to b
        self.far, self.holes, self.back = far, [], back

    def light(self, shape, cols=2, pitch=.5, deep=GAP, name="glass"):
        """A window with thin iron bars."""
        if self.far:
            x0, y0, x1, y1 = shape.bounds
            self.relief(name, s.box(x0, y0, x1, y1), .04, .04, "none")
            return
        self.holes.append(shape)
        self.relief(name, shape, -deep, -deep, "none")
        x0, y0, x1, y1 = shape.bounds
        for k in range(1, cols):
            x = x0+(x1-x0)*k/cols
            self.relief("iron", s.box(x-.025, y0, x+.025, y1).intersection(shape), -deep+.03, -deep+.03, "none")
        n = round((y1-y0)/pitch)
        for k in range(1, n):
            y = y0+(y1-y0)*k/n
            self.relief("iron", s.box(x0, y-.025, x1, y+.025).intersection(shape), -deep+.03, -deep+.03, "none")

    def pair(self, c, half, lo, hi, cross=(), post=.09):
        """Two lights with round heads, with a post between them and bars of terracotta at the heights in cross."""
        if self.far:
            self.light(s.box(c-half, lo, c+half, hi))
            return
        cuts = [lo, *(q for h in cross for q in (h-.07, h+.07)), hi]
        for k in (-1, 1):
            q, r = c+k*(half+post)/2, (half-post)/2
            for a, b in zip(cuts[::2], cuts[1::2]):
                self.light(arch(q, r, a, b) if b == hi else s.box(q-r, a, q+r, b))
            ring_ = arch(q, r+.09, hi-r, hi+.09).difference(arch(q, r, hi-r-1, hi))
            self.relief(TERRA, ring_, 0, .05)

    def blind(self, a, b, n, lo=9.05, hi=9.5):
        """A row of small niches under a window."""
        if not self.far:
            for k in range(n):
                shape = arch(a+(k+.5)*(b-a)/n, (b-a)/n*.34, lo, hi, 4)
                self.holes.append(shape)
                self.relief(TERRA, shape, -.14, -.14, "none")

    def band(self, h0, h1, out, name=TERRA, a=0, b=None):
        if self.far:
            self.relief(name, s.box(a, h0, b or self.width, h1), .05, .05, "none")
            return
        self.box(name, a, self.width if b is None else b, h0, h1, -.02, out, (4,))

    def finish(self, zones, lo, hi):
        """The wall itself. zones is a list of (material, bottom, top), and the rest is brick."""
        if not self.far:
            self.box("lead", 0, self.width, hi-.1, hi, -.5, 0, (0, 2, 3, 4, 5))
        if self.far:
            self.relief("brick", s.box(0, lo, self.width, hi), 0, 0, "none")
            for name, a, b in zones:
                if name != "brick" and b-a > .7:
                    self.relief(name, s.box(0, a, self.width, b), .02, .02, "none")
            return
        holes = s.union_all(self.holes)
        face, pale = s.box(0, lo, self.width, hi), s.union_all([s.box(0, a, self.width, b) for name, a, b in zones])
        for name, part in (("brick", face.difference(pale)), (TERRA, face.intersection(pale))):
            self.relief(name, part.difference(holes), 0, 0, "none")
        for shape in self.holes:
            self.reveal(TERRA, shape, -GAP)
        for x in (0, self.width):                       # the ends, where a wall stands free
            self.box("brick", x-.001, x+.001, lo, hi, -self.back, 0, (0, 1, 2, 4))

    def dentils(self, h0, h1, out, pitch=.34):
        if not self.far:
            self.row(TERRA, 0, self.width, pitch, .15, h0, h1, 0, out)

    def balusters(self, a, b, n, lo=13.42, hi=13.88):
        """The balustrade under the top windows: dark gaps between pale posts."""
        if not self.far:
            hole = s.box(a, lo, b, hi)
            self.holes.append(hole)
            self.relief("iron", hole, -.2, -.2, "none")
            for k in range(n):
                x = a+(k+.5)*(b-a)/n
                self.box(TERRA, x-.055, x+.055, lo, hi, -.12, -.02, (0, 1, 4))


STRINGS = [(TERRA, 6.75, 7), (TERRA, 7.95, 8.15), (TERRA, 10.35, 10.55), (TERRA, 11.2, 11.4), (TERRA, 11.8, 12.9)]


def trim(b, far, eave=True):
    """The cornices that run round the whole building."""
    b.band(12.9, 13.12, .18) if not far else None
    b.band(13.12, 13.3, .42, "tile")
    b.dentils(12.95, 13.1, .32)
    if eave:
        b.band(15.7, 15.95, .24, "tile")
    if not far:
        for h in (4.42, 7.3, 8.75, 9.57):
            b.band(h, h+.13, .1, "tile")
        n = round(b.width/.72)                          # the carved frieze as a row of round leaves on a darker ground
        b.relief("pale", s.box(.05, 11.97, b.width-.05, 12.78), .012, .012, "none")
        for k in range(n):
            c = s.Point((k+.5)*b.width/n, 12.37).buffer(.3, quad_segs=2)
            b.relief(TERRA, c.difference(c.centroid.buffer(.12, quad_segs=1)), .03, .03, "none")


def front(m, far):
    """The curved front, from the left turret in Shaftesbury Avenue to the right one in Romilly Street."""
    turrets, posts = (fr(1.45, -1.25), fr(19.3, -1.25)), (fr(6.4, -1.55), fr(14.35, -1.55))
    for k, c in enumerate(turrets):
        corbel(m, c, 1.5, far)
        stages(m, c, 1.5, STAGES + HIGH, far)
        dome(m, c, 1.5, far)
        edge = ring(c, 1.5)
        for j in range(8):                              # round windows, small windows and curved panels on the sides that are free
            p, q = np.array(edge[j-1]), np.array(edge[j])
            look = (p+q)/2 - np.asarray(c)
            side = look @ (-ALONG if k == 0 else ALONG)
            if look @ OUT < -.6 or side < -.6 or (look @ OUT < .3 and side < .3):
                continue
            f = Front(m, p, q, c)
            w = f.width/2
            if not far:
                f.relief("glass", s.Point(w, 17).buffer(.32, quad_segs=2), .03, .03, "none")
                f.relief(TERRA, s.Point(w, 17).buffer(.48, quad_segs=3).difference(s.Point(w, 17).buffer(.32, quad_segs=3)), 0, .07)
                f.relief(TERRA, s.Point(w, 5.5).buffer(.4, quad_segs=4).intersection(s.box(0, 5.5, 9, 9)), 0, .12)
                f.relief(TERRA, s.box(w-.3, 4.65, w+.3, 5.35), .05, .12)
            if abs(side) > .6 and look @ OUT > .3:      # one side has windows
                for lo, hi in ((7.5, 8.45), (10.4, 11.35), (13.9, 14.75)):
                    f.relief("glass", s.box(w-.22, lo, w+.22, hi), .02, .02, "none")
                    if not far:
                        f.relief(TERRA, s.box(w-.34, lo-.12, w+.34, hi+.12).difference(s.box(w-.22, lo, w+.22, hi)), 0, .05)
    for c in posts:
        drum(m, TERRA, c, .3, .72, 3.7, 4.5, under=True)
        stages(m, c, .68, STAGES, far)
        if not far:
            drum(m, "brick", c, .68, .68, 15.95, 16.9)
        drum(m, TERRA, c, .7, .7, 16.9, 17.5)
        for (a0, h0), (a1, h1) in [((.7, 17.5), (0, 18.3))] if far else zip(((.7, 17.5), (.55, 17.95), (.28, 18.2)), ((.55, 17.95), (.28, 18.2), (0, 18.3))):
            drum(m, TERRA, c, a0, a1, h0, h1)
        if not far:
            drum(m, TERRA, c, .09, .09, 18.25, 18.55, True, n=4)
    # The two outer bays, each with two wide windows and three arches
    for a, b in (((2.75, -.35), (5.85, -1.15)), ((14.9, -1.15), (18, -.35))):
        f = Bay(m, fr(*a), fr(*b), far)
        w = f.width
        for c in (w*.27, w*.73):
            f.pair(c, .6, 9.8, 11.65, (10.85,))
            f.pair(c, .6, 5.65, 8.4, (6.65, 7.5))
            f.blind(c-.66, c+.66, 4)
            if not far:
                f.relief(TERRA, s.box(c-.45, 4.75, c+.45, 5.35), 0, .06)
        if far:
            f.light(s.box(w/2-1.25, 13.95, w/2+1.25, 15.3))
        else:
            for k in (-1, 0, 1):
                f.light(arch(w/2+k*.86, .34, 13.98, 15.3))
                f.balusters(w/2+k*.86-.36, w/2+k*.86+.36, 3)
        f.finish([(TERRA, 4.5, 13.95), (TERRA, 14.75, 15.9)], 3, 15.95)
        trim(f, far)
    # The middle has three flat pieces with four windows on each floor
    for a, b, spots, tops in (((7, -1.42), (8.55, -1.62), (.76,), (.76,)), ((8.55, -1.62), (12.2, -1.62), (1, 2.68), (.98, 1.84, 2.7)), ((12.2, -1.62), (13.75, -1.42), (.78,), (.78,))):
        f = Bay(m, fr(*a), fr(*b), far)
        for c in spots:
            f.pair(c, .63, 9.8, 11.68, (10.85,))
            f.pair(c, .63, 7.5, 8.42)
            f.blind(c-.66, c+.66, 4)
            f.light(s.box(c-.63, 5.7, c+.63, 7.1) if far else s.Polygon([(c-.63, 5.7), (c+.63, 5.7), *((c+.63*np.cos(t), 6.78+.36*np.sin(t)) for t in np.linspace(0, np.pi, 9))]), 3)
            if not far:
                f.relief(TERRA, s.box(c-.45, 4.75, c+.45, 5.4), 0, .08)
        for c in tops:
            f.light(arch(c, .33, 13.98, 15.28))
            f.balusters(c-.36, c+.36, 3)
        f.finish([(TERRA, 2.6, 13.95), (TERRA, 14.75, 15.9)], 2.6, 15.95)
        trim(f, far)
        if not far:
            for x in ([.01, f.width-.01] if len(spots) > 1 else []):   # flat piers between the pieces
                f.box(TERRA, x-.2, x+.2, 4.5, 15.7, -.1, .1, (4,))
            if len(spots) > 1:
                f.box(TERRA, f.width/2-.13, f.width/2+.13, 4.5, 11.8, -.1, .08, (4,))
    # The ground floor stands under the outline: pale blocks above a dark foot, with wooden doors in the middle
    line = [(0, 0), (2.4, -.27), (6.4, -1.42), (8.72, -1.6), (12.18, -1.6), (14.45, -1.2), (18.3, -.1), (20.32, .3)]
    for (a, da), (b, db) in zip(line, line[1:]):
        f = Bay(m, fr(a, da), fr(b, db), far)
        doors = [s.box(p-a, .15, q-a, 2.35) for p, q in ((6.85, 8.2), (8.9, 10.35), (10.55, 12), (12.75, 14.05), (15.9, 16.9)) if a <= p and q <= b]
        for q in doors:
            f.light(q, 2, 1.1, name="door")
        f.finish([(TERRA, .9, 3.2)], FOOT, 3.2)
        f.relief("iron", s.box(0, FOOT, f.width, .8).difference(s.union_all(doors)), .05, .05, "none")
    f = Bay(m, PLAN[12], PLAN[13], far)                 # the narrow corner
    f.finish([(TERRA, .9, 3.2)], FOOT, 3.2)
    f.relief("iron", s.box(0, FOOT, f.width, .8), .05, .05, "none")
    if not far:
        w = [fr(q, d) for q, d in ((6.5, -1.3), (14.3, -1.3), (14.3, -.75), (6.5, -.75))]
        solid(m, "lead", s.Polygon(w), FOOT, .14)


def gable(m, far):
    """The gable behind the front, its round window, the figure on its top and the two groups of children on the eaves."""
    d = -4.3
    shape = [(2.5, 15.9), (18.25, 15.9), (18.25, 19.15), (15.15, 21.35), (10.37, 24.1), (5.6, 21.35), (2.5, 19.15)]
    f = Bay(m, fr(0, d), fr(20.75, d), far)
    c, body = (10.37, 20.6), s.Polygon(shape)
    window = s.Point(c).buffer(.93, quad_segs=2 if far else 5)
    if far:
        f.relief("brick", body, 0, 0, "none")
        f.relief("glass", window, .05, .05, "none")
        f.relief(TERRA, s.Polygon([(5.6, 19.9), (15.15, 19.9), (15.15, 20.8), (5.6, 20.8)]).difference(window), .03, .03, "none")
    else:
        f.light(window, 6, .3)
        bands = s.union_all([s.box(0, a, 21, b) for a, b in ((19.9, 20.8), (21.4, 21.55), (22.35, 22.55), (23.1, 23.25))])
        f.relief("brick", body.difference(bands).difference(window), 0, 0, "none")
        f.relief(TERRA, body.intersection(bands).difference(window), 0, 0, "none")
        f.reveal(TERRA, window, -GAP)
        f.relief(TERRA, s.Point(c).buffer(1.22, quad_segs=5).difference(window), 0, .14)
        for x in (5.75, 7.1, 9.1, 11.65, 13.65, 15):    # upright ribs under the band
            f.box(TERRA, x-.11, x+.11, 16.5, 19.9, 0, .1, (4,))
    for a, b in ((2.5, 5.6), (5.6, 10.37)):             # the coping
        ya, yb = (np.interp(q, (2.5, 5.6, 10.37), (19.15, 21.35, 24.1)) for q in (a, b))
        for k in (0, 1):
            pts = [(a, ya-.1), (b, yb-.1), (b, yb+.22), (a, ya+.22)]
            f.relief(TERRA, s.Polygon([(20.74-x if k else x, y) for x, y in pts]), .05 if far else -.5, .05 if far else .16, "none" if far else "all")
    for x in (5.5, 15.25):
        f.box(TERRA, x-.28, x+.28, 20.9, 22, -.5, .3, (0,))
        if not far:
            drum(m, TERRA, fr(x, d-.1), .17, .17, 22, 22.35, True, n=6)
    # The roof behind it: a ridge, and flat parts with a pale wall on both sides
    ridge = lambda q: 21.2 + 2.75*max(0, 1-abs((np.asarray(q)-LEFT) @ ALONG - 10.37)/4.75)
    for a, b in ((5.62, 10.37), (10.37, 15.12)):
        part = s.Polygon([fr(a, d-.02), fr(b, d-.02), fr(b, -9.9), fr(a, -9.9)])
        flat(m, "lead", part, ridge)
        walls(m, "lead", part, 14, ridge)
    # The posts with children, the tiles on the slope below the gable
    for a, b, da, db in ((2.6, 6.4, -.3, -1.2), (6.4, 14.35, -1.35, -1.35), (14.35, 18.15, -1.2, -.3)):
        low, high = [v(fr(a, da+.2), 15.95), v(fr(b, db+.2), 15.95)], [v(fr(b, d), 17.3), v(fr(a, d), 17.3)]
        m.add("tile", [[low[0], low[1], high[0]], [low[0], high[0], high[1]]])
        if not far:
            n = round((b-a)/.42)
            for k in range(n):                          # rows of round tiles
                q = (k+.5)/n
                p0, p1 = low[0]+(low[1]-low[0])*q, high[1]+(high[0]-high[1])*q
                m.beam("tile", p0+[0, .03, 0], p0+(p1-p0)*.55+[0, .03, 0], .17, .12, [0, 1, 0])
    for x in (8.62, 12.12):
        c = fr(x, -1.55)
        t = [tuple(np.asarray(c)+.33*np.array(z)) for z in ((1, 0), (0, 1), (-1, 0), (0, -1))]
        solid(m, TERRA, s.Polygon(t), 15.9, 17.15)
        if far:
            drum(m, TERRA, c, .22, .22, 17.15, 18.6, True, n=4)
            continue
        rows = [(.2, 17.15), (.25, 17.5), (.17, 17.95), (.24, 18.2), (.13, 18.4), (.3, 18.5), (.3, 18.6)]
        for (a0, h0), (a1, h1) in zip(rows, rows[1:]):
            drum(m, TERRA, c, a0, a1, h0, h1, n=6)
        flat(m, TERRA, s.Polygon(ring(c, .3, n=6)), 18.6)
    # The figure with the torch
    c = fr(10.37, d+.1)
    rows = [(TERRA, .16, .34, 21.9, 22.5), (TERRA, .34, .34, 22.5, 24.3), (TERRA, .4, .4, 24.3, 24.7), (TERRA, .4, .2, 24.7, 25.3), (TERRA, .27, .27, 25.3, 25.45),
            (TERRA, .22, .26, 25.45, 25.9), (TERRA, .26, .17, 25.9, 26.5), (TERRA, .17, .23, 26.5, 26.75), (TERRA, .23, .08, 26.75, 26.9), (TERRA, .12, .1, 26.9, 27.17)]
    if far:
        rows = [(TERRA, .34, .34, 21.9, 24.7), (TERRA, .34, .2, 24.7, 25.45), (TERRA, .24, .15, 25.45, 27.17)]
    for name, a0, a1, h0, h1 in rows:
        drum(m, name, c, a0, a1, h0, h1, True, turn=TURN, n=4 if far else 6)
    a = v(fr(10.55, d+.1), 26.7)
    m.beam(TERRA, a, a+[0, .95, 0], .1, .1, [1, 0, 0])
    if not far:
        drum(m, TERRA, fr(10.55, d+.1), .13, .02, 27.6, 27.95, n=5)


def edge(x):
    return si(x, float(np.interp(x, *zip(*EDGE))))


def side(m, far):
    """The long wall in Shaftesbury Avenue. The turrets divide it into bays."""
    turn = np.arctan2(-IN[1], -IN[0])
    towers = [(42.7, .45, 1.2), (11.3, .25, 1.35), (.75, 1.25, 1.35)]
    c = si(*towers[0][:2])
    corbel(m, c, 1.2, far, turn=turn)
    stages(m, c, 1.2, STAGES + HIGH, far, turn)
    dome(m, c, 1.2, far, -.1, turn)
    for x, y, a in towers[1:]:                          # the two in the west have a plain dome
        c = si(x, y)
        drum(m, TERRA, c, .9, a, 3.4, 4.4, under=True, turn=turn)
        rows = [("brick", 4.4, 18.6, 0)] if far else [
            r for r in STAGES if r[1] < 12] + [("brick", 12.9, 15.7, 0), (TERRA, 15.7, 15.95, .18), ("brick", 15.95, 16.8, 0), (TERRA, 16.8, 17.1, 0), ("brick", 17.1, 18, 0), (TERRA, 18, 18.6, .02)]
        for k, (name, h0, h1, out) in enumerate(rows):
            drum(m, name, c, a+out, a+out, h0, h1, not far and out > .05, not far and out > .05, turn)
        rows = [(a+.12, 18.6), (a+.12, 18.75), (a*.95, 19.3), (a*.7, 20), (a*.3, 20.5), (.1, 20.7)]
        for (a0, h0), (a1, h1) in zip(rows[::3] if far else rows, rows[3::2] if far else rows[1:]):
            drum(m, TERRA, c, a0, a1, h0, h1, turn=turn)
        if not far:
            drum(m, TERRA, c, .1, .02, 20.7, 21.3, turn=turn, n=5)
    for x, half in ((31.75, 1.35), (20.8, 1.5)):        # two flat piers
        p = [edge(x-half) - IN*.02, edge(x+half) - IN*.02, edge(x+half) - IN*.45, edge(x-half) - IN*.45]
        for name, h0, h1, out in ([("brick", 4.5, 11.8, 0), (TERRA, 11.8, 13.3, .08), ("brick", 13.3, 15.95, 0)] if far else STAGES):
            q = [p[0] - EAST*out, p[1] + EAST*out, p[2] + EAST*out - IN*out, p[3] - EAST*out - IN*out]
            solid(m, name, s.Polygon(q), h0, h1, under=h0 == 4.5 or out > .05) if not far else walls(m, name, s.Polygon(q), h0, h1)
    bays = {}

    def bay(x0, x1):
        f = Bay(m, edge(x0), edge(x1), far)
        bays[x0] = f
        return f, lambda x: x-x0

    # Next to the corner: one tall window with an arch over it
    f, at = bay(43.7, 48.2)
    c = at(45.7)
    f.pair(c, .72, 6.85, 10, (8.2, 9.2))
    f.pair(c, .72, 3.2, 5.6, (4.4,))
    for k in (-1, 0, 1):
        f.light(arch(at(45.9)+k*.85, .3, 13.7, 15.25))
    if not far:
        f.relief(TERRA, s.box(c-1, 3.05, c+1, 10.35).difference(s.union_all(f.holes)), 0, .07)
        top = arch(c, .95, 10.35, 11.55)
        f.relief(TERRA, top.difference(arch(c, .75, 10.35, 11.35)), 0, .16)
        f.relief(TERRA, arch(c, .75, 10.35, 11.35), .03, .03, "none")
    f.finish(STRINGS + [(TERRA, 14.9, 15.7)], 3, 18)
    trim(f, far)
    if not far:
        for h in (16.6, 17.3):
            f.relief(TERRA, s.box(0, h, f.width, h+.18), .015, .015, "none")
    f.band(17.95, 18.15, .1)
    # The two bays of the seats
    f, at = bay(33.1, 41.7)
    for g in ((33.9, 35.9), (38.4, 40.4)):
        for c in g:
            f.pair(at(c), .62, 9.45, 11.5, (10.5,))
            f.pair(at(c), .62, 5.2, 8.1, (6.1, 7.1))
        for k in range(4):
            c = at(sum(g)/2) + (k-1.5)*.8
            f.light(arch(c, .27, 13.75, 15.25)) if not far else None
        if far:
            f.light(s.box(at(sum(g)/2)-1.5, 13.8, at(sum(g)/2)+1.5, 15.2))
    f.finish([(TERRA, 9.45, 12.9), (TERRA, 14.7, 15.7), (TERRA, 5.0, 5.2)], 3, 15.95)
    trim(f, far)
    f, at = bay(22.3, 30.4)
    for c in (24.4, 28.3):
        for lo, hi in ((8.5, 10.3), (4.95, 6.35)):
            mullions(f, at(c), .85, lo, hi, 3, 3 if hi > 9 else 2)
        for k in (-1, 0, 1):
            f.light(arch(at(c)+k*.85, .27, 13.75, 15.2))
    f.finish([(TERRA, 10.5, 12.9), (TERRA, 14.7, 15.7)] + STRINGS[:1], 3, 15.95)
    trim(f, far)
    # The stage end has its floors at other heights
    for x0, x1, spots in ((12.6, 19.3, (14.7, 17.6)), (2, 10, (4.3, 7.6))):
        f, at = bay(x0, x1)
        for c in spots:
            mullions(f, at(c), .85, 13.9, 15.45, 3, 2)
            f.pair(at(c), .7, 9.6, 12.1, (10.9,))
            mullions(f, at(c), .8, 6, 8.4, 3, 3)
        f.finish([(TERRA, 13.7, 13.9), (TERRA, 9.2, 9.4), (TERRA, 5.4, 5.6), (TERRA, 7.1, 7.25), (TERRA, 10.8, 11), (TERRA, 12.3, 12.6)], 3, 15.95)
        for h, out in ((15.7, .24), (12.65, .2), (8.85, .15), (5.2, .15)):
            if not far or h > 12:
                f.band(h, h+.22, out, "tile")
    f = Bay(m, edge(0), edge(2), far)
    f.finish([], 3, 15.95)
    f = Bay(m, edge(48.2), edge(49.28), far)
    f.finish([], 3, 15.95)
    # The ground floor: pale blocks, dark doors and openings under the canopy
    for x0, x1, doors in ((0, 2.1, ()), (2.1, 26.3, (4, 7, 14, 17, 21.5, 24)), (26.3, 39.04, (27.5, 30, 32.5, 35, 37.5)), (39.04, 49.28, (40.5,))):
        f = Bay(m, edge(x0), edge(x1), far)
        shapes = [arch(x-x0, .75, .15, 2.45) if x > 20 else s.box(x-x0-.7, .15, x-x0+.7, 2.4) for x in doors]
        for q in shapes:
            f.light(q, 2, 1.1, name="door")
        f.finish([(TERRA, .9, 3)], FOOT, 3)
        f.relief("iron", s.box(0, FOOT, f.width, .8).difference(s.union_all([s.box(*q.bounds) for q in shapes])), .05, .05, "none")
    # The red roof with its dormers, between the turrets
    a0, b0, a1, b1 = edge(12.4), edge(41.6), edge(12.4) + IN*1.5, edge(41.6) + IN*1.5
    m.add("tile", [[v(a0, 15.95), v(b0, 15.95), v(b1, 19.4)], [v(a0, 15.95), v(b1, 19.4), v(a1, 19.4)]])
    w = Front(m, a0 + IN*.45, b0 + IN*.45, a0 + IN*9)
    for x in (16, 21.8, 26.5, 31, 35.4, 38.6, 40.6):
        c = x-12.4
        if far:
            w.box("lead", c-.6, c+.6, 17.1, 18.7, -.9, 0, (0, 2, 4))
            w.relief("glass", s.box(c-.45, 17.3, c+.45, 18.45), .03, .03, "none")
        else:
            w.box("lead", c-.6, c+.6, 16.9, 18.6, -.9, 0, (0, 4))
            w.box("lead", c-.75, c+.75, 18.6, 18.8, -1, .15)
            w.relief("glass", s.box(c-.45, 17.15, c+.45, 18.45), .02, .02, "none")
            w.relief("lead", s.box(c-.03, 17.15, c+.03, 18.45), .05, .05, "none")


def mullions(f, c, half, lo, hi, cols, rows):
    """A square window divided by terracotta bars."""
    if f.far:
        f.light(s.box(c-half, lo, c+half, hi))
        return
    for i in range(cols):
        for j in range(rows):
            x, y = c-half+2*half*i/cols, lo+(hi-lo)*j/rows
            f.light(s.box(x+.05, y+.05, x+2*half/cols-.05, y+(hi-lo)/rows-.05), 1, .5)


def back(m, far):
    """The walls in Romilly Street and Greek Street, kept plain."""
    # Romilly Street from the front to the stage, then Greek Street
    a, b, c, d = np.array((14.7, 26.66)), np.array((-23.05, 2.65)), np.array((-23.79, .71)), np.array((-12.05, -25.37))
    t = (b-a)/np.linalg.norm(b-a)
    f = Bay(m, a, a+t*1.3, far)                         # below the turret at the corner
    f.finish([(TERRA, .9, 3.2)], FOOT, 3.2)
    cut = [(1.3, 7.6, 18.15), (7.6, 28, 14.6), (28, 44.74, 16)]
    for x0, x1, top in cut:
        f = Bay(m, a+t*x0, a+t*x1, far)
        n = max(2, round((x1-x0)/3.4))
        for k in range(n):
            x = (k+.5)*(x1-x0)/n
            if x0+x < 3.4:
                continue
            for lo, hi in ((5.4, 7.2), (9.7, 11.4)):
                f.pair(x, .55, lo, hi, (lo+.95,))
        f.finish([q for q in STRINGS if q[2] < 12 or x0 < 7], FOOT, top)
        f.relief("iron", s.box(0, FOOT, f.width, .8), .04, .04, "none")
        if x0 < 2:
            trim(f, far)
            f.band(17.95, 18.15, .1)
        else:
            f.band(top-.3, top-.02, .18)
            if not far:
                f.band(4.42, 4.55, .1)
                f.band(8.75, 8.88, .1)
        for x in ((10, 21) if x0 == 7.6 else (4, 12) if x0 == 28 else ()):   # doors
            f.relief("door", s.box(x-.7, .1, x+.7, 2.4), .05, .05, "none")
            if not far:
                f.relief(TERRA, s.box(x-.95, .1, x+.95, 2.7).difference(s.box(x-.7, .1, x+.7, 2.4)), 0, .1)
    for p, q in ((b, c), (c, d), (d, np.array(PLAN[4])), (np.array(PLAN[4]), WEST)):
        f = Bay(m, p, q, far)
        for k in range(8 if f.width > 9 else 0):
            for lo, hi in ((5.4, 7.2), (9.2, 11), (12.7, 14.2)):
                mullions(f, (k+.5)*f.width/8, .6, lo, hi, 2, 2)
        f.finish([(TERRA, 4.4, 4.6), (TERRA, 8.3, 8.5), (TERRA, 12, 12.2)], FOOT, 16)
        f.relief("iron", s.box(0, FOOT, f.width, .8), .04, .04, "none")
        f.band(15.7, 15.95, .2)


def bulk(m, far):
    """What stands inside the walls, with the roofs."""
    plan = s.Polygon(PLAN)
    inner = plan.buffer(-.05 if far else -GAP-.15, join_style="mitre")   # room for the panes, and more of it behind the curved front
    inner = inner.difference(s.Polygon([fr(-1, -2.1), fr(21.5, -2.1), fr(21.5, 3), fr(-1, 3)]))
    house = s.Polygon([si(43.5, -5), si(60, -5), si(60, 40), si(43.5, 40)])
    high = lambda x0, x1, y0, y1: s.Polygon([si(x0, y0), si(x1, y0), si(x1, y1), si(x0, y1)])
    tower = s.Polygon([(-23.1, 2.2), (-13.7, 8.3), (-9.2, 3), (-1.2, -9.2), (-12.2, -13.2)]).intersection(inner)
    # The front block below the gable: up to the eaves, then a flat roof behind the front
    block = inner.intersection(house)
    solid(m, "brick", block, FOOT, 15.95, "lead")
    attic = block.intersection(s.Polygon([fr(-9, -4.35), fr(30, -4.35), fr(30, -30), fr(-9, -30)])).buffer(-.35, join_style="mitre")
    solid(m, "pale", attic, 15.9, 21.2, "lead")
    for k in (0, 1):                                    # the windows of the attic beside the gable, and in the side street
        f = Front(m, fr(0, -4.7), fr(20.75, -4.7), fr(10, -9))
        for x in (3.3, 17.4):
            f.relief("glass", s.box(x-.55, 19.9, x+.55, 20.7), .04, .04, "none") if k else None
    f = Front(m, si(44, .66), si(49, .72), si(46, 9))
    f.relief("glass", s.box(1, 18.9, 2.2, 20.4), .3, .3, "none")
    # The strip along Shaftesbury Avenue, the slope over the seats, the strip along Greek Street and the fly tower
    strip = inner.intersection(high(1.8, 43.5, -5, 6.9)).difference(tower)
    roof = strip.intersection(s.Polygon([edge(-1)+IN*1.4, edge(12.4)+IN*1.4, edge(41.6)+IN*1.4, si(44, 1.2), si(44, 30), si(-1, 30)]))
    solid(m, "brick", strip, FOOT, 15.95, "lead")
    solid(m, "brick", roof, 15.9, 19.4, "lead")
    west = inner.intersection(high(-9, 18, -5, 60)).difference(s.union_all([strip, tower]))
    solid(m, "brick", west, FOOT, 16.2, "lead")
    seats = inner.difference(s.union_all([block, strip, west, tower]))
    x = lambda q: (np.asarray(q)-WEST) @ EAST
    slope = lambda q: float(np.interp(x(q), (17.9, 27, 35, 39, 43.5), (14.0, 14.8, 15.7, 17.1, 19.1)))
    for a, b in ((0, 27), (27, 35), (35, 39), (39, 50)):
        part = seats.intersection(high(a, b, -5, 60))
        walls(m, "brick", part, FOOT, slope)
        flat(m, "lead", part, slope)
    solid(m, "brick", tower, FOOT, 24.3, "lead")
    c = s.Polygon([(-18.5, -2), (-14.3, 2.6), (-6.4, -6.6), (-10.6, -10.4)])
    top = c.buffer(-1.7, join_style="mitre")
    low, up = (np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:-1] for q in (c, top))
    up = np.array([min(up, key=lambda z: np.linalg.norm(z-q)) for q in low])
    for k in range(4):
        j = (k+1) % 4
        m.add("lead", [[v(low[k], 24.3), v(low[j], 24.3), v(up[j], 27)], [v(low[k], 24.3), v(up[j], 27), v(up[k], 27)]])
    flat(m, "lead", s.Polygon(up), 27)


def canopy(m, far):
    """The iron canopy round two sides. It is open for people below, 2.45 m high."""
    lo, hi = 2.5, 2.85
    front_ = s.Polygon([fr(-.4, 3.2), fr(21, 3.2), fr(20.6, .1), *(fr(20.75-a, d+.02) for a, d in ((2.4, -.1), (5.03, -.67), (8.8, -1.44), (11.13, -1.66), (13.34, -1.51), (14.53, -1.38), (18.33, -.27))), fr(0, .1)])
    side_ = s.Polygon([edge(x)+IN*.02 for x in (18.5, 26.3, 39.04, 49.28)] + [edge(49.28)-IN*2.2, edge(39)-IN*2.2, edge(26.3)-IN*2.2, edge(18.5)-IN*2.2])
    corner = s.Polygon([edge(49.28)+IN*.02, edge(49.28)-IN*2.2, fr(-1.3, 2.3), fr(-.4, 3.2), fr(0, .1)])
    for shape in (front_, side_, corner):
        solid(m, "iron", shape, lo, hi, "lead", True)
    # Three round roofs over the doors
    for c, r in ((10.45, 1.95), (7.55, .8), (13.35, .8))[:1 if far else 3]:
        n = 4 if far else 10
        t = np.linspace(0, np.pi, n+1)
        arc = [(c-r*np.cos(q), hi-.02+r*.92*np.sin(q)) for q in t]
        for (x0, y0), (x1, y1) in zip(arc, arc[1:]):
            a, b, e, f = v(fr(x0, 3.22), y0), v(fr(x1, 3.22), y1), v(fr(x1, -1.4), y1), v(fr(x0, -1.4), y0)
            m.add("lead", [[a, b, e], [a, e, f]] if np.cross(b-a, e-a)[1] > 0 else [[a, e, b], [a, f, e]])
        g = Front(m, fr(0, 3.2), fr(20.75, 3.2), fr(10, 0))
        shape = s.Polygon([(x, y) for x, y in arc])
        g.relief("iron", shape, 0, .02, "none")
        if not far:
            g.relief("lead", shape.difference(shape.buffer(-.14)), .02, .08, "none")
            for q in np.linspace(0, np.pi, 7)[1:-1]:    # bars like a fan
                p = np.array([c-r*np.cos(q), hi+r*.92*np.sin(q)])
                g.relief("lead", s.LineString([(c, hi), p]).buffer(.035, cap_style="flat").intersection(shape), .05, .05, "none")
    if far:
        return
    for x in (.3, 3.7, 6.6, 8.5, 12.4, 14.3, 17.1, 20.4):
        c = fr(x, 3)
        drum(m, "iron", c, .16, .16, -1.2, .45, True, n=6)
        drum(m, "iron", c, .07, .07, .45, lo, n=6)
    for f, y in ((Front(m, fr(-.4, 3.2), fr(21, 3.2), fr(10, 0)), 0), (Front(m, edge(18.5)-IN*2.2, edge(47)-IN*2.2, edge(30)), 0)):
        f.row(TERRA, .2, f.width-.2, .55, .09, lo+.12, lo+.22, 0, .05)      # the row of lamps on the edge
    for x in (20, 26, 33, 40):                          # rods that hold the canopy
        a, b = edge(x)-IN*2.1, edge(x)-IN*.02
        m.beam("iron", v(a, hi), v(b, 5), .06, .06, v(EAST, 0))


def build(far=False):
    m = Model(MATERIALS)
    bulk(m, far)
    front(m, far)
    gable(m, far)
    side(m, far)
    back(m, far)
    canopy(m, far)
    for parts in m.tris.values():
        for part in parts:
            part[..., 1] += LIFT
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "palace-theatre.glb")
    build(True).save(here / "palace-theatre-far.glb")
