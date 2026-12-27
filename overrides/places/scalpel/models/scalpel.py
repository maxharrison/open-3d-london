"""The Scalpel, 52 Lime Street. Flat glass planes that meet in one point, with a steel line along every fold.
OSM way/498820075 and its parts, from E533254 N181113, give the plan and the slope of every plane. A camera fitted to
photos 00, 02, 03 and 05 finds the tip, the folds and the roof within 3 pixels, so the 190 m of OSM is right.
The same cameras give the floors (3.935 m), the bays (1.5 m), the width of the steel and the canopy at 8.5 m.
The 1 m survey shows the unfinished frame, and the low block in the east at 47 m. No photo shows the south and east."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model

MATERIALS = {"glass": (0x7DB2E2, .7, .08), "glass:dark": (0x689DCE, .7, .08), "glass:pale": (0xA3CBE8, .6, .1),
             "glass:lobby": (0x4A443C, .3, .12), "joint": (0x1B2630, .3, .5), "steel": (0xF1F4F5, .2, .34),
             "light": (0xFFF3D6, 0, .6), "roof": (0x7C868E, .4, .45)}
FLOOR, FIRST, BAY = 3.935, 8.6, 1.5
FOOT, CANOPY = -3, 8.5

# Corners as (east, north, height). A is the foot of the leaning edge and TIP is the point.
A, TIP, WEST = (-37.2, 18.9), (-20.15, -5.88), (-7.06, -24.89)
NOTCH, SOUTH, STEP, EAST, NORTH = (-4.32, -22.91), (21.94, -23.96), (21.12, -16.35), (19.8, -4.22), (17.26, 19.39)
FOLD, SHOULDER, BACK = 47, 164, 150            # Heights of the fold at NORTH, and the roof at EAST and at the south
INSIDE = np.array([2, -8, 60])


def up(p, h):
    return (*p, h)


def on_plane(a, b, c, p):
    """The height of the plane through three points above p."""
    n = np.cross(np.subtract(b, a), np.subtract(c, a))
    return a[2] - (n[0]*(p[0]-a[0]) + n[1]*(p[1]-a[1])) / n[2]


STEP_TOP = on_plane(up(NOTCH, BACK), up(SOUTH, BACK), up(EAST, SHOULDER), STEP)


def flip(points):
    p = np.asarray(points, float)
    return np.stack([p[..., 0], p[..., 2], -p[..., 1]], -1)


class Face:
    """One flat polygon. u runs level along it, v runs up its slope, and d goes out from it."""
    def __init__(self, m, corners, steel, inside=INSIDE):
        p = np.asarray(corners, float)
        n = sum(np.cross(a - p[0], b - p[0]) for a, b in zip(p[1:], p[2:]))
        if n @ (p.mean(0) - inside) < 0:
            p, n = p[::-1], -n
            steel = [*steel[-2::-1], steel[-1]]
        self.m, self.n = m, n / np.linalg.norm(n)
        self.u = np.cross([0, 0, 1], self.n)
        self.u /= np.linalg.norm(self.u)
        self.v = np.cross(self.n, self.u)
        self.o = p[0] - self.u*(self.u @ p[0])
        self.ring = np.stack([(p - self.o) @ self.u, (p - self.o) @ self.v], -1)
        self.edge(steel)

    def at(self, uv, d):
        uv = np.asarray(uv, float)
        return flip(self.o + uv[..., :1]*self.u + uv[..., 1:]*self.v + d*self.n)

    def flat(self, name, shape, d):
        for p in s.get_parts(shape):
            if p.geom_type != "Polygon" or p.area < .02:
                continue
            c = np.asarray(s.geometry.polygon.orient(p.simplify(.001)).exterior.coords)[:-1]
            if len(p.interiors) == 0 and s.Polygon(c).convex_hull.area < p.area + 1e-6:
                t = [[c[0], c[k], c[k+1]] for k in range(1, len(c)-1)]
            else:
                t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3]
                     for q in s.get_parts(s.constrained_delaunay_triangles(p))]
            self.m.add(name, self.at(np.array(t), d))

    def edge(self, steel):
        """A steel band of its own width along every edge, flush with the plane. The glass lies .1 m behind it."""
        p = self.ring
        along = np.roll(p, -1, 0) - p
        along /= np.linalg.norm(along, axis=1)[:, None]
        left = np.stack([-along[:, 1], along[:, 0]], -1)
        foot = p + left*np.asarray(steel, float)[:, None]
        q = []
        for k in range(len(p)):
            j = k - 1
            t = np.linalg.solve(np.stack([along[j], -along[k]], 1), foot[k] - foot[j])
            q.append(foot[j] + t[0]*along[j])
        self.inner = s.Polygon(q)
        for k, w in enumerate(steel):
            j = (k+1) % len(p)
            if w:
                self.flat("steel", s.Polygon([p[k], p[j], q[j], q[k]]), 0)
                self.reveal(q[k], q[j], 0)

    def reveal(self, a, b, d, deep=-.15):
        c = self.at([a, b], d), self.at([a, b], deep)
        self.m.add("joint", [[c[0][1], c[0][0], c[1][0]], [c[0][1], c[1][0], c[1][1]]])

    def height(self, v):
        return self.o[2] + v*self.v[2]

    def level(self, h):
        return (h - self.o[2]) / self.v[2]

    def panes(self, rng, zero=0, far=False, lights=.5):
        """Glass panes with a dark joint between them. Some are darker or have a blind, and some show a lamp inside.
        From afar only the floors are left, with lines as wide as all the joints together."""
        self.flat("glass" if far else "joint", self.inner, -.15)
        x0, y0, x1, y1 = self.inner.bounds
        gap, core, rise = .06, self.inner.buffer(-.02), FLOOR / self.v[2]
        for k in range(int(np.floor((self.height(y0) - FIRST) / FLOOR)), 60):
            lo = self.level(FIRST + FLOOR*k)
            hi = lo + rise
            if lo > y1 - .05:
                break
            if far:
                self.flat("line", s.box(x0, lo-.35, x1, lo+.35).intersection(core), -.1)
                continue
            lit = rng.random() < lights
            for j in range(int(np.floor((x0-zero)/BAY)), int(np.ceil((x1-zero)/BAY))):
                a = zero + BAY*j
                pane = s.box(a+gap, lo+gap, a+BAY-gap, hi-gap)
                if not core.contains(pane):
                    pane = pane.intersection(core)
                    if pane.area < .1:
                        continue
                r = rng.random()
                self.flat("glass:dark" if r < .17 else "glass:pale" if r < .27 else "glass", pane, -.1)
                if rng.random() < .08:
                    lit = not lit
                bar = s.box(a+.2, hi-1.05, a+BAY-.2, hi-.94)
                if lit and core.contains(bar):
                    self.flat("light", bar, -.08)


def tower(far):
    # From afar one colour stands for the slats, and a soft line for the joints of a floor.
    m = Model({**MATERIALS, "roof": (0x616A71, .3, .5), "line": (0x3F5F7D, .5, .2)} if far else MATERIALS)
    rng = np.random.default_rng(52)
    wide = 1.3 if far else 1                    # A thin line would vanish from afar
    a, tip, west = up(A, 0), up(TIP, 190), up(WEST, BACK)
    fold, shoulder = up(NORTH, FOLD), up(EAST, SHOULDER)
    # The two planes that lean back from Leadenhall Street, and the upright front under the long slanting fold.
    Face(m, [a, fold, tip], [.35*wide, .16*wide, .85]).panes(rng, -25.91, far)
    Face(m, [fold, shoulder, tip], [.22*wide, .3*wide, .16*wide]).panes(rng, 0, far)
    # The front stops at the canopy. Below it the lobby glass stands back.
    t = CANOPY / FOLD
    end = (A[0] + t*(NORTH[0]-A[0]), A[1] + t*(NORTH[1]-A[1]))
    Face(m, [up(end, CANOPY), up(NORTH, CANOPY), fold], [.0, .25*wide, .35*wide]).panes(rng, -19.12, far)
    street(m, far, end)
    # The upright west side, a blade with a steel edge all the way round.
    Face(m, [up(A, 0), up(WEST, 0), west, tip], [0, .5*wide, .55*wide, .85]).panes(rng, 0, far)
    # The south and the east are upright. The two roofs fall to the south from the tip.
    Face(m, [up(NOTCH, 0), up(SOUTH, 0), up(SOUTH, BACK), up(NOTCH, BACK)], [0, .4*wide, .4*wide, 0]).panes(rng, .1, far)
    Face(m, [up(WEST, 0), up(NOTCH, 0), up(NOTCH, BACK), up(WEST, BACK)], [0, 0, .4*wide, .5*wide], (2, -20, 60)).panes(rng, 0, far)
    Face(m, [up(SOUTH, 0), up(STEP, 0), up(STEP, STEP_TOP), up(SOUTH, BACK)], [0, 0, .4*wide, .4*wide]).panes(rng, 0, far)
    Face(m, [up(STEP, 40), up(EAST, 40), shoulder, up(STEP, STEP_TOP)], [0, 0, .4*wide, 0]).panes(rng, 0, far)
    Face(m, [up(EAST, 44), fold, shoulder], [0, .22*wide, 0]).panes(rng, 0, far)
    roof(m, [tip, west, up(NOTCH, BACK)], [.4, .4, 0], far)
    roof(m, [tip, up(NOTCH, BACK), shoulder], [0, .1, .4], far)
    roof(m, [shoulder, up(NOTCH, BACK), up(SOUTH, BACK), up(STEP, STEP_TOP)], [.1, .4, .4, .4], far)
    # The foot below the ground.
    skirt = [A, WEST, NOTCH, SOUTH, STEP, (22.03, -16.31), (22.12, -9.73), (22.97, -2.9), (24.44, 8.24), (25.7, 18.56), NORTH]
    walls(m, "joint", skirt, FOOT, 0)
    block(m, far)
    return m


def walls(m, name, ring, lo, hi):
    ring = np.asarray(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)
    for a, b in zip(ring, ring[1:]):
        top = (hi, hi) if np.isscalar(hi) else (hi(a), hi(b))
        q = flip([(*a, lo), (*b, lo), (*b, top[1]), (*a, top[0])])
        m.add(name, [q[[0, 1, 2]], q[[0, 2, 3]]])


def roof(m, ring, steel, far):
    """No photo shows it. Level metal slats between the steel edges."""
    f = Face(m, ring, steel)
    f.flat("roof", f.inner, -.15)
    x0, y0, x1, y1 = f.inner.bounds
    if far:
        return
    for v in np.arange(y0, y1, 1.6):
        f.flat("joint", s.box(x0, v, x1, v+.5).intersection(f.inner), -.1)


def street(m, far, end):
    """The lobby on Leadenhall Street: panes 3 m wide in front of pale columns, under a white canopy."""
    a, b = np.array(A), np.array(NORTH)
    t = (b-a) / np.linalg.norm(b-a)
    back = np.array([t[1], -t[0]])*.9
    lead, last = np.array(end), b + [-.02, 0]
    toe = a + t*2.2                            # The glass starts where the leaning edge leaves room for it
    deep = [toe + back, last + back]
    face = Face(m, [up(deep[0], -.2), up(deep[1], -.2), up(deep[1], CANOPY), up(lead+back, CANOPY)], [0, 0, 0, 0])
    if far:
        face.flat("glass:lobby", face.inner, 0)
    else:
        face.flat("joint", face.inner, -.15)
        x0, _, x1, _ = face.inner.bounds
        core = face.inner.buffer(-.02)
        for j in range(20):
            x = x0 + 3*j
            for lo, hi in ((.1, 2.75), (2.85, 8.4)):
                face.flat("glass:lobby", s.box(x+.06, face.level(lo), x+2.94, face.level(hi)).intersection(core), -.1)
            if j % 2:
                face.flat("roof", s.box(x+.3, face.level(.1), x+1.25, face.level(8.4)).intersection(core), -.07)
    # The face over the recess, its end and the canopy.
    front = 1.0
    ring = [lead - t*.3, last, last - back/.9*front, lead - back/.9*front + t*.9]
    n = [tuple(p) for p in ring]
    walls(m, "steel", n, CANOPY-.35, CANOPY+.05)
    lid(m, "steel", n, CANOPY+.05)
    lid(m, "steel", [tuple(lead-t*.3), tuple(last), tuple(last+back), tuple(lead+back)], CANOPY, True)
    lid(m, "steel", n, CANOPY-.35, True)
    # The leaning plane ends at the slanting fold, so close the gap behind it down to the street.
    q = flip([up(a, 0), up(lead, CANOPY), up(lead+back, CANOPY), up(toe+back, -.2)])
    m.add("steel", [q[[0, 2, 1]], q[[0, 3, 2]]])
    m.add("steel", [q[[0, 1, 2]], q[[0, 2, 3]]])


def lid(m, name, ring, h, down=False):
    c = np.asarray(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)[:-1]
    t = [flip([up(c[0], h), up(c[k], h), up(c[k+1], h)]) for k in range(1, len(c)-1)]
    m.add(name, [q[::-1] if down else q for q in t])


def block(m, far):
    """The low block in the east, 47 m at the tower and 44 m at its outer side. No photo shows it."""
    ring = [NORTH, EAST, STEP, (22.03, -16.31), (22.12, -9.73), (22.97, -2.9), (24.44, 8.24), (25.7, 18.56)]
    d = np.array([np.sin(np.radians(85)), np.cos(np.radians(85))])
    lo, hi = min(d @ p for p in ring), max(d @ p for p in ring)
    top = lambda p: 47 - 3*(d @ np.asarray(p) - lo)/(hi-lo)
    inside = (21.5, 2, 30)
    rng = np.random.default_rng(1)
    outer = [NORTH, ring[7], ring[6], ring[5], ring[4], ring[3], STEP]
    for a, b in zip(outer, outer[1:]):
        f = Face(m, [up(a, 0), up(b, 0), up(b, top(b)), up(a, top(a))], [0, 0, .3, 0], inside)
        f.panes(rng, f.inner.bounds[0], far, .2)
    for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(ring))):
        c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
        m.add("roof", [flip([up(p, top(p)) for p in c])])


for far in (False, True):
    tower(far).save(Path(__file__).with_name("scalpel-far.glb" if far else "scalpel.glb"))
