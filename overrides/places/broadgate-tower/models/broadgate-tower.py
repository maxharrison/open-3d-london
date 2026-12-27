"""The Broadgate Tower, 20 Primrose Street: a glass slab in a steel frame, with grey shafts on its north west side and
slanted struts over the passage to 201 Bishopsgate.

OSM way/455277718 and its five parts give the plan. The survey gives the roofs, 153 m for the glass, 160 and 102 m for
the shafts and 162.5 m for the folded one, and the slope of the louvred roof over the passage, from 26 m at the tower to
35 m at 201 Bishopsgate. Photos 00, 05 and 07 give 6 tiers of 6 floors, 3 frames on each long side and 1 on each end, 01 and
04 the panels of the shafts, and 05 the struts, the louvres and the brown mesh on the north side.
u runs along the tower to the north east and v to the north west, 49.85 degrees off the grid."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model, Wall

MATERIALS = {"glass": (0x658A90, .5, .1), "glass:dark": (0x3B545D, .5, .1), "glass:pale": (0xA3BABB, .3, .15),
             "steel": (0xC6C7C2, .45, .38), "joint": (0x4C5254, .3, .5), "panel": (0xA8ADAF, .3, .45),
             "mesh": (0x5D5249, .1, .7), "roof": (0x74777A, 0, .9)}
G, D, P, STEEL, JOINT, PANEL, MESH, ROOF = MATERIALS
FLOOR, TIER, TOP, FOOT = 4.25, 25.5, 153, -3
# The glass slab, anticlockwise: the passage side, the north end, the shaft side and the south end.
SLAB = [(-31.22, -11.11), (38.83, -11.11), (28.97, 5.6), (-45.22, 6.75)]
SHAFT, LOW_SHAFT = [(-16.7, 5), (-6.05, 5), (-6.05, 10.4), (-16.7, 10.45)], [(-6.05, 5), (3.9, 5), (3.9, 10.15), (-6.05, 10.4)]
FIN = [(7.57, -1.6), (32, -1.94), (22.45, 14.24), (17.38, 14.46), (12, 5.7)]
BASE = [(3.9, 5), (30.3, 5), (30.3, 6.9), (22.41, 20.21), (3.93, 10.15)]


def at(p, z):
    return np.array([p[0], z, -p[1]])


def face(m, name, a, b, z0, z1, out=0):
    """An upright face from a to b, with the building on the left hand."""
    a, b = np.array(a, float), np.array(b, float)
    if out:
        w = b - a
        n = np.array([w[1], -w[0]])/np.hypot(*w)*out
        a, b = a+n, b+n
    m.add(name, [[at(a, z0), at(b, z0), at(b, z1)], [at(a, z0), at(b, z1), at(a, z1)]])


def sheet(m, name, corners, below):
    """A sloping face, seen from above and from below."""
    c = [np.array(p, float) for p in corners]
    if np.cross(c[1]-c[0], c[2]-c[0])[1] < 0:
        c = c[::-1]
    m.add(name, [[c[0], c[1], c[2]], [c[0], c[2], c[3]]])
    m.add(below, [[c[2], c[1], c[0]], [c[3], c[2], c[0]]])


class Side(Wall):
    """A side of the slab. s runs along it with the building on the left hand."""
    def __init__(self, m, a, b, modules):
        super().__init__(m, a, b, (0, -2))
        self.modules = modules

    def flat(self, name, s0, s1, z0, z1, d):
        if s1-s0 > .01 and z1-z0 > .01:
            face(self.m, name, self.a+self.along*s0, self.a+self.along*s1, z0, z1, d)

    def diagonals(self, first=0):
        """The ends of every diagonal. They meet at the top of the highest tier, then alternate."""
        for t in range(first, 6):
            low, high = t*TIER, (t+1)*TIER
            foot, tip = (low, high) if (5-t) % 2 == 0 else (high, low)
            for k in range(self.modules):
                left, right = k*self.length/self.modules, (k+1)*self.length/self.modules
                for q in (left, right):
                    inner = min(max(q, .9), self.length-.9)
                    yield (inner, foot), ((left+right)/2, tip)


def glazing(f, rng, hidden=()):
    """The glass, with a pale line at every floor, thin bars, and panes that are darker or have a blind."""
    w, panes = f.length, round(f.length/1.46)
    step = w/panes
    f.flat(G, 0, w, FOOT, TOP, 0)
    covered = lambda x, z: any(a < x < b and z < top for a, b, top in hidden)
    for k in range(36):
        z = k*FLOOR
        f.flat(P, 0, w, z-.14, z+.14, .04)
        i = 0
        while i < panes:
            e = min(i+int(rng.integers(1, 5)), panes)
            kind = rng.random()
            if not covered((i+e)/2*step, z+4):
                if kind < .38:
                    f.flat(D, i*step, e*step, z+.14, z+4.1, .02)
                elif kind < .62:
                    f.flat(P, i*step, e*step, z+4.1-rng.choice([.9, .9, 2.6]), z+4.1, .02)
            i = e
    for i in range(1, panes):
        f.flat(JOINT, i*step-.045, i*step+.045, FOOT, TOP, .06)


def frame(f, first=0, uprights=True, hidden=()):
    """The steel frame, 0.3 to 0.95 m in front of the glass. It starts from the older model of only this frame."""
    w = f.length
    for t in range(first, 7):                  # Belts between the tiers
        z = min(t*TIER, TOP-.1)
        f.box(STEEL, 0, w, z-.35, z+.35, .25, .75)
        f.flat(JOINT, 0, w, z-.07, z+.07, .77)
    for p, q in f.diagonals(first):
        if any(a < (p[0]+q[0])/2 < b and max(p[1], q[1]) < top for a, b, top in hidden):
            continue
        f.beam(STEEL, p, q, .75, .5, .55)
        p, q = np.array(p), np.array(q)
        for r in (.13, .37, .63, .87):         # Dark joints on the diagonals
            c, d = p+(q-p)*r, (q-p)/np.hypot(*(q-p))*.13
            f.beam(JOINT, c-d, c+d, .84, .56, .56)
    for c in (.15, .95, w-.95, w-.15):         # Pairs of columns at the corners
        f.box(STEEL, c-.24, c+.24, FOOT, TOP+.3, .3, .8, (0,))
    for k in range(0, 36, 2):                  # Brackets between them, close together at the belts
        for z in ((k*FLOOR,) if k % 6 else (k*FLOOR-1.1, k*FLOOR+1.1)):
            for c in (-.1, w-1.2):
                if z > 0:
                    f.box(JOINT, c, c+1.3, z-.1, z+.1, .25, .98)
    if uprights:                               # A slimmer column on every sixth of a long side
        for k in range(1, 6):
            c = w*k/6
            low = max([top for a, b, top in hidden if a < c < b], default=0)
            if low < TOP:
                f.box(STEEL, c-.26, c+.26, max(first*TIER, low) or FOOT, TOP, .1, .6, (0,))


def foot(f, brown=True):
    """The lowest four floors of the free sides: brown louvres over tall glass, as on the north end in photo 05."""
    w, n = f.length, round(f.length/1.46)
    f.flat(MESH, 0, w, 8.5, 17, .05)
    f.flat(P, 0, w, 8.2, 8.5, .08)
    f.flat(D, 0, w, FOOT, 8.2, .05)
    for i in range(1, n):
        f.flat(STEEL, w*i/n-.05, w*i/n+.05, FOOT, 17, .09)


def panels(m, a, b, z0, z1, slot=None, far=False):
    """Grey metal panels with a dark joint on every floor and finer ones between. slot is a glazed strip in the middle."""
    a, b = np.array(a, float), np.array(b, float)
    w = np.hypot(*(b-a))
    p = lambda q: a + (b-a)*q/w
    face(m, PANEL, a, b, z0, z1)
    for k in range(1, 40):
        z = k*FLOOR
        if z0+.3 < z < z1-.3:
            face(m, JOINT, a, b, z-(.12 if far else .08), z+(.12 if far else .08), .03)
        if far:
            continue
        for j in (1, 2):
            if z0+.3 < z+FLOOR*j/3 < z1-.3:
                face(m, ROOF, a, b, z+FLOOR*j/3-.03, z+FLOOR*j/3+.03, .02)
    n = round(w/2.4)
    for i in range(1, 0 if far else n):
        face(m, ROOF, p(w*i/n-.03), p(w*i/n+.03), z0, z1, .02)
    if slot:
        c, half, low, high = slot
        face(m, D, p(c-half), p(c+half), low, high, .04)
        for z in np.arange(np.ceil(low/FLOOR)*FLOOR, high, FLOOR):
            face(m, P, p(c-half), p(c+half), z, z+.9, .06)


def roof(m, name, ring, z):
    for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(ring))):
        c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
        m.add(name, [[at(p, z) for p in c]])


def shafts(m, far=False):
    """The two service shafts and the folded one. All stand on the north west side."""
    def ring(points, z0, z1, slots={}, skip=()):
        c = [*points, points[0]]
        for i, (a, b) in enumerate(zip(c, c[1:])):
            if i not in skip:
                panels(m, a, b, z0, z1, slots.get(i), far)
        roof(m, ROOF, points, z1)
    tall = [(-16.7, -2.1), (-6.05, -2.15), (-6.05, 10.4), (-16.7, 10.45)]
    ring(tall, TOP-.5, 160, {} if far else {2: (5.3, 1.1, TOP-.4, 158.5)})
    c = [*SHAFT, SHAFT[0]]
    for i in (1, 2, 3):
        panels(m, c[i], c[i+1], FOOT, TOP-.5, (5.3, 1.1, 74, TOP-.5) if i == 2 else None, far)
    ring(LOW_SHAFT, FOOT, 102, {2: (5, 1.1, 10, 97)}, (0, 3))
    ring(FIN, TOP-.5, 162.5)
    c = [*FIN, FIN[0]]
    for a, b in (((28.2, 5.2), c[2]), (c[2], c[3]), (c[3], c[4])):
        panels(m, a, b, 9, TOP-.5, None, far)
    # The dark base, and a wall of brown mesh in front of the north side of the folded shaft.
    b = [*BASE, BASE[0]]
    for i in (1, 2, 3, 4):
        face(m, MESH, b[i], b[i+1], FOOT, 9)
    roof(m, ROOF, BASE, 9)
    p, q = np.array(BASE[2]), np.array(BASE[3])
    middle = p + (q-p)*.7
    back = np.array([-1.0, -.6])*.25
    for a, e, z in ((p, middle, 50), (middle, q, 22)):
        face(m, MESH, a, e, 9, z)
        face(m, MESH, e+back, a+back, 9, z)
    if far:
        return
    for z in np.arange(FLOOR*3, 51, FLOOR):    # Catwalks and posts, open towards the corner above 22 m
        face(m, JOINT, p, middle, z-.07, z+.07, .05)
        c = [middle, q, q-[1.2, .7], middle-[1.2, .7]]
        m.prism(JOINT, c, z-.12, z+.08)
    for r in (.7, .85, 1):
        a = p + (q-p)*r
        m.prism(STEEL, [a+[-.1, -.1], a+[.1, -.1], a+[.1, .1], a+[-.1, .1]], 9, 50.5)
    for r in np.linspace(.1, .6, 5):
        a = p + (q-p)*r
        w = (q-p)/np.hypot(*(q-p))*.04
        face(m, JOINT, a-w, a+w, FOOT, 50, .04)


def passage(m, far=False):
    """Five struts that stand in the passage and hold the passage side from 25 m up, and the louvred roof over them. The
    slope of the roof is measured in the survey, the foot of the struts in photo 05."""
    length = 70.05
    line = lambda v: 26.2 + (-11.9-v)*.58      # The height of the roof
    ends = lambda u: -24.6 if u > 22 else -27.6
    nodes = [-31.22 + length*k/6 for k in range(1, 6)]
    for u in nodes:
        foot_, top = at((u, -22.5), FOOT), at((u, -11.4), 25.4)
        m.beam(STEEL, foot_, top, 1.35, 1.1, np.cross(top-foot_, [1, 0, 0])/np.linalg.norm(top-foot_))
        if not far:
            a = foot_ + (top-foot_)*.32
            for r in (.32, .66):
                a = foot_ + (top-foot_)*r
                d = (top-foot_)/np.linalg.norm(top-foot_)*.06
                m.beam(JOINT, a-d, a+d, 1.4, 1.15, np.cross(d, [1, 0, 0])/np.linalg.norm(d))
    if far:
        for a, b in ((-32, 22), (22, 37)):
            v = ends((a+b)/2)
            sheet(m, ROOF, [at((a, -11.6), line(-11.6)), at((b, -11.6), line(-11.6)), at((b, v), line(v)), at((a, v), line(v))], JOINT)
        return
    for u in [-31.9, *nodes, 21.9, 36.9, *(np.array(nodes)-length/12), 33]:
        v = ends(u)
        a, b = at((u, -11.4), line(-11.4)-.5), at((u, v), line(v)-.5)
        m.beam(JOINT, a, b, .35, .7, np.array([0, 1, 0]))
    for v in np.arange(-12.1, -27.5, -1.05):   # Louvres, with open gaps between them
        b = 37 if v > -24.6 else 22
        c = [at((-32, v), line(v)), at((b, v), line(v)), at((b, v-.78), line(v)+.3), at((-32, v-.78), line(v)+.3)]
        sheet(m, PANEL, c, JOINT)


def passage_wall(f):
    """The side to the passage below the first belt: dark glass, and a pale frame round the way in. No photo shows the
    way in, so its place is a guess."""
    w, n = f.length, round(f.length/1.46)
    f.flat(D, 0, w, FOOT, TIER-.4, .1)
    for k in range(1, 6):
        f.flat(JOINT, 0, w, k*FLOOR-.1, k*FLOOR+.1, .14)
    for i in range(1, n):
        f.flat(JOINT, w*i/n-.05, w*i/n+.05, FOOT, TIER-.4, .14)
    c = w*.415
    f.box(STEEL, c-3, c+3, 3.4, 4, .1, 1.6)
    for q in (c-3, c+2.7):
        f.box(STEEL, q, q+.3, FOOT, 3.4, .1, 1.6)
    for q in (c-1.35, c, c+1.35):
        f.box(STEEL, q-.06, q+.06, FOOT, 3.4, .1, .22, (0, 1, 4))


def crane(m):
    """The cradle crane at the south end of the roof, as in photo 00."""
    m.prism(JOINT, [(-25, -7.5), (-22.8, -7.5), (-22.8, -5.6), (-25, -5.6)], TOP-.5, TOP+1.4)
    m.prism(JOINT, [(-24.2, -6.9), (-23.6, -6.9), (-23.6, -6.3), (-24.2, -6.3)], TOP+1.4, TOP+4)
    m.beam(JOINT, at((-28, -6.6), TOP+4), at((-15, -6.6), TOP+4.8), .5, .5, (0, 1, 0))
    m.prism(PANEL, [(-28.8, -7.2), (-27.4, -7.2), (-27.4, -6), (-28.8, -6)], TOP+3.4, TOP+4.6)


def sides(m):
    c = [*SLAB, SLAB[0]]
    return [Side(m, a, b, n) for a, b, n in zip(c, c[1:], (3, 1, 3, 1))]


def full():
    m = Model(MATERIALS)
    rng = np.random.default_rng(20)
    east, north, west, south = sides(m)
    # Where the shafts hide the long north west side, as (from, to, height) along it from the north.
    along = lambda u: 28.97 - u
    hidden = [(along(29), along(12.2), 999), (along(3.9), along(-6.05), 102), (along(-6.05), along(-16.7), 999)]
    for f in (east, north, west, south):
        glazing(f, rng, hidden if f is west else ())
    frame(east, 1)
    frame(north, 0, False)
    frame(west, 0, True, hidden)
    frame(south, 0, False)
    foot(north)
    foot(south)
    foot(west)
    passage_wall(east)
    roof(m, ROOF, SLAB, TOP)
    for f in (east, north, west, south):       # The edge of the roof
        f.box(STEEL, 0, f.length, TOP-.2, TOP+.35, -.4, .5)
    shafts(m)
    passage(m)
    crane(m)
    return m


def simple():
    m = Model({**MATERIALS, "glass": (0x526E76, .5, .15)})
    for f in sides(m):
        w, long = f.length, f.modules == 3
        f.flat(G, 0, w, FOOT, TOP, 0)
        for k in range(1, 36):
            f.flat(P, 0, w, k*FLOOR-.3, k*FLOOR+.2, .1)
        first = 1 if f.a[1] < -11 and long else 0
        for t in range(first, 7):
            z = min(t*TIER, TOP-.1)
            f.flat(STEEL, 0, w, z-.4, z+.4, .7)
        for p, q in f.diagonals(first):
            p, q = np.array(p), np.array(q)
            half = .45*np.hypot(*(q-p))/abs(q[1]-p[1])
            low, high = (p, q) if p[1] < q[1] else (q, p)
            v = [f.at(low[0]-half, low[1], .65), f.at(low[0]+half, low[1], .65), f.at(high[0]+half, high[1], .65), f.at(high[0]-half, high[1], .65)]
            m.add(STEEL, [[v[0], v[1], v[2]], [v[0], v[2], v[3]]])
        for c in [.55, w-.55] + ([w*k/6 for k in range(1, 6)] if long else []):
            half = .6 if c < 1 or c > w-1 else .28
            f.flat(STEEL, c-half, c+half, first*TIER if half < .5 and first else FOOT, TOP, .6)
        if first:
            f.flat(D, 0, w, FOOT, TIER-.4, .12)
        else:
            f.flat(MESH, 0, w, 8.5, 17, .12)
            f.flat(D, 0, w, FOOT, 8.2, .12)
    roof(m, ROOF, SLAB, TOP)
    shafts(m, True)
    passage(m, True)
    return m


def turned(m):
    """From the axes of the tower to the grid."""
    t = np.radians(49.85)
    c, z = np.cos(t), np.sin(t)
    for parts in m.tris.values():
        for i, part in enumerate(parts):
            x, y = part[..., 0], -part[..., 2]
            parts[i] = np.stack([c*x - z*y, part[..., 1], -(z*x + c*y)], -1)
    return m


here = Path(__file__)
turned(full()).save(here.with_suffix(".glb"))
turned(simple()).save(here.with_name(here.stem + "-far.glb"))
