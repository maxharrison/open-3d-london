"""The two river courts of the Old Royal Naval College, near mirror images of each other.
Plans come from OSM, in a frame turned to the river: u runs along the front to the north-east, v towards the water.
Heights up to the main cornice are proportions of photo 24, where the front of Queen Anne Court is 54 m wide in OSM.
Everything above it has the heights of the 1 m LiDAR survey."""
import numpy as np
import shapely as s
from kit import Front

MATERIALS = {"stone": (0xD9D3C5, 0, .82), "stone:wall": (0xC2B8A5, 0, .88), "stone:trim": (0xA79F8F, 0, .86),
             "lead": (0x656B72, 0, .85), "glass": (0x46525C, .5, .15), "sash": (0xE6DFC6, 0, .7),
             "dark": (0x62594C, 0, .9), "door": (0x3E2718, 0, .6)}
FAR = {**MATERIALS, "pane": (0x707476, 0, .6), "recess": (0x5A5349, 0, .9)}
WALL, TRIM = "stone:wall", "stone:trim"      # all three use the map's stone
DEEP = -3
CAP, EAVES, ATTIC, BLOCKING, TOP = 11.35, 13.9, 17.75, 18.65, 19.7
ROOF, RIDGE = 18.75, 20.6                    # the end blocks: gutter and ridge
ATTIC_WINDOW = (15.15, 17.0)
PARAPET, MIDDLE, DEPTH = 15.55, 18.25, 12.2  # the west side of King Charles Court: its balustrade, and the height and depth of its middle block
LOW, HIGH = (1.3, 4.0), (7.0, 9.8)          # the two rows of tall windows
SIDES = {"N": ((1, 0), (0, 1)), "S": ((1, 0), (0, -1)), "E": ((0, 1), (1, 0)), "W": ((0, 1), (-1, 0))}
# Entablature profiles: distance out from the wall and height.
FRIEZE = [(0, CAP), (.06, CAP), (.06, 11.85), (.14, 11.9), (.14, 12.05), (.02, 12.1), (.02, 13.1)]
CORNICE = [(.02, 13.05), (.2, 13.2), (.2, 13.45), (.85, 13.52), (.85, 13.7), (1, 13.9), (0, 13.98)]
SMALL = [(0, 17.23), (.12, 17.32), (.12, 17.43), (.42, 17.54), (.5, 17.73), (.08, 17.76), (.08, BLOCKING), (0, BLOCKING)]


class Site:
    """Turns the plan frame into metres east and north of the entry's point."""
    def __init__(self, m, origin, angle, point):
        a = np.radians(angle)
        self.m, self.r = m, np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        self.shift = np.subtract(origin, point)

    def xy(self, p):
        return np.asarray(p, float) @ self.r.T + self.shift

    def front(self, u, v, side):
        """A facade frame with s = 0 at (u, v). s runs along +u or +v, d out of the building."""
        along, out = (np.array(q, float) for q in SIDES[side])
        p = np.array([u, v], float)
        return Front(self.m, self.xy(p), self.xy(p + along), self.xy(p - 5 * out))

    def deck(self, name, shape, h, down=False):
        for p in s.get_parts(shape):
            for t in s.get_parts(s.constrained_delaunay_triangles(p)):
                q = self.xy(np.array(s.geometry.polygon.orient(t).exterior.coords)[:3])
                f = [(x, h, -y) for x, y in q]
                self.m.add(name, [f[::-1] if down else f])

    def sweep(self, name, ring, profile, keep=lambda a, b: True):
        """Run a moulding round a plan with mitred corners. keep picks the edges that get one."""
        c = np.array(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)[:-1]
        d = np.roll(c, -1, 0) - c
        n = np.stack([d[:, 1], -d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]
        k = n + np.roll(n, 1, 0)
        k /= (k * n).sum(1)[:, None]
        at = lambda i, q: (lambda e: (e[0], q[1], -e[1]))(self.xy(c[i] + q[0] * k[i]))
        for i in range(len(c)):
            j = (i + 1) % len(c)
            if keep(c[i], c[j]):
                for a, b in zip(profile, profile[1:]):
                    A, B, C, D = at(i, a), at(j, a), at(j, b), at(i, b)
                    self.m.add(name, [[A, B, C], [A, C, D]])


def blocks(w, s0, s1, d, h0=13.2, h1=13.5, pitch=1.3, out=.55, name=TRIM):
    """Modillions under a cornice."""
    n = max(1, round((s1 - s0) / pitch))
    for k in range(n):
        c = s0 + (k + .5) * (s1 - s0) / n
        w.box(name, c - .15, c + .15, h0, h1, d, d + out, (1, 4))


def pane(w, c, y0, y1, half, d=-.26, cols=4, rows=6, frame=True):
    """A sash window. Glass, a cream frame and thin bars."""
    flat = lambda name, x0, x1, a, b, z: w.box(name, x0, x1, a, b, z - .01, z, (0, 1, 3, 4, 5))
    flat("glass", c - half, c + half, y0, y1, d)
    f = .11
    for x0, x1, a, b in ((c - half, c - half + f, y0, y1), (c + half - f, c + half, y0, y1),
                         (c - half + f, c + half - f, y0, y0 + f), (c - half + f, c + half - f, y1 - f, y1)) if frame else ():
        flat("sash", x0, x1, a, b, d + .06)
    for k in range(1, cols):
        x = c - half + 2 * half * k / cols
        flat("sash", x - .027, x + .027, y0 + f, y1 - f, d + .04)
    for k in range(1, rows):
        y, t = y0 + (y1 - y0) * k / rows, .05 if 2 * k == rows else .027
        flat("sash", c - half + f, c + half - f, y - t, y + t, d + .045)


def keys(w, c, h, d, half=.65, rise=.95, name="stone"):
    """Three wedge stones over a window head."""
    for x0, x1, a, b, top in ((-.17, .17, -.27, .27, rise), (.24, .52, .36, .86, rise * .9), (-.52, -.24, -.86, -.36, rise * .9)):
        k = half / .65
        w.relief(name, s.Polygon([(c + x0 * k, h), (c + x1 * k, h), (c + b * k, h + top), (c + a * k, h + top)]), d, d + .1)


def hood(w, c, h, d, arc, half=1.05):
    """A small pediment on two brackets, broken by a keystone."""
    for q in (-1, 1):
        w.box(TRIM, c + q * half * .8 - .11, c + q * half * .8 + .11, h - .35, h + .32, d, d + .28, (4,))
    w.box(TRIM, c - half, c + half, h + .32, h + .45, d, d + .42, (4,))
    w.gable("stone", c - half, c + half, h + .45, .5 if arc else .62, d, d + .42, arc)
    w.relief("stone", s.Polygon([(c - .17, h), (c + .17, h), (c + .27, h + .75), (c - .27, h + .75)]), d, d + .5)


def niche(w, c, y0, y1, half, d):
    """A blind round-headed niche. Returns its shape, to be cut from the wall."""
    shape = w.opening(c, half, y0, y1, True, 6)
    w.relief(WALL, shape, d - .28, d - .28, "none")
    return shape


def joints(w, s0, s1, y0, y1, d, holes, step=.54, name="dark"):
    """Courses cut into the stone, kept clear of openings."""
    clear = s.union_all([s.box(q.bounds[0] - .02, q.bounds[1] - .02, q.bounds[2] + .02, q.bounds[3] + .02) for q in holes]) if holes else s.Polygon()
    for y in np.arange(y0, y1, step):
        line = s.LineString([(s0, y), (s1, y)]).difference(clear)
        for p in s.get_parts(line):
            if p.length > .2:
                x0, _, x1, _ = p.bounds
                w.box(name, x0, x1, y - .03, y + .03, d, d + .03, (0, 1, 3, 4, 5))


def wall(w, name, s0, s1, y0, y1, holes, d=0, depth=.3):
    shape = s.box(s0, y0, s1, y1)
    w.relief(name, shape.difference(s.union_all(holes)) if holes else shape, d - depth, d, "holes")


def band(w, s0, s1, d, y0=5.65, y1=6.15, out=.1):
    """The string course between the floors."""
    w.box("stone", s0, s1, y0, y1, d, d + out, (4,))


def giant(w, c, d, r=.55):
    """A Corinthian column on a plinth."""
    neck = CAP - 2.35 * r
    w.box("stone", c - 1.4 * r, c + 1.4 * r, .15, .4, d - 1.4 * r, d + 1.4 * r, (0,))
    w.lathe("stone", c, d, [(1.32 * r, .4), (1.2 * r, .75), (r, .95), (.86 * r, neck)], 10)
    crown = [(.9 * r, neck), (1.25 * r, neck + .75 * r), (1.0 * r, neck + .85 * r), (1.4 * r, neck + 1.45 * r), (1.75 * r, neck + 2 * r)]
    k = np.arange(9) * np.pi / 4 + np.pi / 4        # leaves: an eight-pointed star that opens towards the corners
    star = np.where(np.arange(9) % 2, .7, 1)
    rows = [np.array([w.at(c + q * z * np.cos(a), h, d + q * z * np.sin(a)) for a, z in zip(k, star)]) for q, h in crown]
    for lo, hi in zip(rows, rows[1:]):
        v = np.concatenate([np.stack([lo[1:], lo[:-1], hi[:-1]], 1), np.stack([lo[1:], hi[:-1], hi[1:]], 1)])
        w.m.add(TRIM, v[:, ::-1] if w.flip else v)
    w.box(TRIM, c - 1.35 * r, c + 1.35 * r, neck + 2 * r, CAP, d - 1.35 * r, d + 1.35 * r, (1,))
    w.box("stone", c - 1.4 * r, c + 1.4 * r, DEEP, .15, d - 1.4 * r, d + 1.4 * r, (0,))


def pilaster(w, c, width, y0, y1, d):
    """A flat Corinthian column with two rows of leaves and corner scrolls."""
    h, a = width * 1.12, width / 2
    neck = y1 - h
    w.box("stone", c - 1.12 * a, c + 1.12 * a, y0, y0 + .32, 0, d + .06, (0, 4))
    w.box("stone", c - a, c + a, y0 + .32, neck, 0, d, (0, 1, 4))
    for x0, x1, h0, h1, out in ((.95, 1.12, 0, .4, .08), (.92, 1.25, .36, .8, .14)):
        w.relief(TRIM, s.Polygon([(c - x0 * a, neck + h0 * h), (c + x0 * a, neck + h0 * h), (c + x1 * a, neck + h1 * h), (c - x1 * a, neck + h1 * h)]), 0, d + out)
    for q in (-1, 0, 1):
        w.box(TRIM, c + (q * .85 - .2) * a, c + (q * .85 + .2) * a, neck + .5 * h, neck + .86 * h, d, d + .24, (4,))
    w.box(TRIM, c - 1.3 * a, c + 1.3 * a, neck + .84 * h, y1, 0, d + .18, (1, 4))


def flat_column(w, c, width=1.1, d=.45, y1=CAP):
    w.box("stone", c - .66 * width, c + .66 * width, DEEP, .5, 0, d + .14, (0, 4))
    pilaster(w, c, width, .5, y1, d)


def pediment(w, c, half, h, rise, back, d, sculpture=False, thick=.42, name=TRIM):
    """A large pediment. d is its front edge and back is where its roof ends."""
    slope = rise / half
    outer = s.Polygon([(c - half, h), (c + half, h), (c, h + rise)])
    t = thick * np.hypot(1, slope)
    inner = s.Polygon([(c - half + t / slope, h), (c + half - t / slope, h), (c, h + rise - t)])
    w.relief("stone", inner, d - .8, d - .8, "none")
    w.relief(name, outer.difference(inner), d - .8, d)
    for q in (-1, 1):
        a, b, e, f = w.at(c + q * half, h + .02, d), w.at(c, h + rise + .02, d), w.at(c, h + rise + .02, back), w.at(c + q * half, h + .02, back)
        tri = np.array([[a, b, e], [a, e, f]])
        up = np.cross(tri[0][1] - tri[0][0], tri[0][2] - tri[0][0])[1] > 0
        w.m.add("lead", tri if up else tri[:, ::-1])
        for k in np.linspace(.12, .9, 9):
            x = c + q * half * (1 - k)
            y = h + rise * k - t
            w.box(name, x - .13, x + .13, y - .16, y + .12, d - .8, d - .3, (1, 4))
    if sculpture:
        rng = np.random.default_rng(3)
        w.medallion("stone", c, h + .95, .62, d - .79, .3)
        for q in (-1, 1):
            for x in (1.0, 1.55, 2.1, 2.7, 3.35, 4.0, 4.6):
                top = (half - x) * slope - t
                for y in np.arange(.3, top, .62):
                    k, j = rng.random(2)
                    w.bump("stone", c + q * (x + .3 * k - .15), h + y + .15 * j, .26 + .26 * j, d - .8, .2 + .4 * k, 4)


def chimney(site, u, v, wide, deep, y0, y1, name="stone"):
    box = lambda k: s.box(u - wide / 2 - k, v - deep / 2 - k, u + wide / 2 + k, v + deep / 2 + k)
    ring = lambda k: site.xy(box(k).exterior.coords[:-1])
    site.m.prism(name, ring(0), y0, y1 - .5)
    site.m.prism(TRIM, ring(.22), y1 - .45, y1 - .15)
    site.deck(TRIM, box(.22), y1 - .45, True)
    site.m.prism(TRIM, ring(.05), y1 - .16, y1)


def hip(site, u0, v0, u1, v1, y0, y1, inset=None, name="lead"):
    """A hipped roof, or a gabled one where inset is 0."""
    long_u = u1 - u0 > v1 - v0
    k = min(u1 - u0, v1 - v0) / 2
    i = k if inset is None else inset
    c = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    r = [(u0 + i, (v0 + v1) / 2), (u1 - i, (v0 + v1) / 2)] if long_u else [((u0 + u1) / 2, v0 + i), ((u0 + u1) / 2, v1 - i)]
    p = lambda q, h: (lambda e: (e[0], h, -e[1]))(site.xy(q))
    a, b, c_, d = (p(q, y0) for q in c)
    e, f = (p(q, y1) for q in r)
    faces = ([[a, b, f], [a, f, e], [b, c_, f], [c_, d, e], [c_, e, f], [d, a, e]] if long_u else
             [[a, b, e], [b, c_, f], [b, f, e], [c_, d, f], [d, a, e], [d, e, f]])
    if i == 0:
        faces = [t for t in faces if np.linalg.norm(np.cross(np.subtract(t[1], t[0]), np.subtract(t[2], t[0]))[[1]]) > 1e-6]
    site.m.add(name, faces)


def rail(w, s0, s1, d, piers, h0=BLOCKING, h1=TOP, pitch=.58, plain=False):
    """A balustrade with solid piers. piers lists their centres."""
    for x in piers:
        w.box("stone", x - .42, x + .42, h0, h1 + .04, d - .28, d + .2, (0,))
    edges = [s0, *[q for x in sorted(piers) for q in (x - .42, x + .42)], s1]
    for a, b in zip(edges[::2], edges[1::2]):
        if b - a < .3:
            continue
        t = h1 - h0
        w.box("stone", a, b, h1 - .2, h1, d - .2, d + .14, (3, 5))
        w.box("stone", a, b, h0, h0 + .12, d - .17, d + .12, (0, 3, 5))
        n = max(1, round((b - a) / pitch))
        for k in range(n):
            w.lathe("stone", a + (k + .5) * (b - a) / n, d - .03, [(.12, h0 + .12), (.07, h1 - .2)] if plain else [(.09, h0 + .12), (.125, h0 + .4 * t), (.06, h1 - .2)], 3)


def passage(site, c, sections, side):
    """A way through a block. sections lists (v0, v1, half width, height, arched) from the outside in.
    A section as high as the roof is open to the sky."""
    sign = 1 if side == "N" else -1
    shapes = []
    for v0, v1, half, top, arched in sections:
        w = site.front(c, v0, side)
        shape = w.opening(0, half, DEEP, top, arched, 10)
        if top == ROOF:
            for u, f in ((c - half, "E"), (c + half, "W")):
                site.front(u, (v0 + v1) / 2, f).relief(WALL, s.box(-abs(v1 - v0) / 2, DEEP, abs(v1 - v0) / 2, top), 0, 0, "none")
        else:
            w.reveal("dark" if shapes else WALL, shape, -abs(v1 - v0), 0)
        shapes.append((v0, shape))
    for (_, a), (v, b) in zip(shapes, shapes[1:]):
        w = site.front(c, v, side)
        if a.area > b.area:
            w.relief("dark" if b.bounds[3] > 5 else WALL, a.difference(b), 0, 0, "none")
        else:
            back = site.front(c, v, "S" if side == "N" else "N")
            back.relief("stone", b.difference(a), 0, 0, "none")


class Block:
    """One of the four end blocks: three storeys of rooms behind a giant order, with an attic and a balustrade."""
    def __init__(self, site, c, half, wall_v, back_v, side, group, gate, stacks, court=(), rear_bays=()):
        """gate lists the passage sections, stacks the chimneys. court lists the parts of the rear wall that show
        below the attic, and rear_bays the windows in them."""
        self.gate, self.stacks, self.court, self.rear_bays = gate, stacks, court, rear_bays
        self.site, self.c, self.half, self.v, self.back, self.side, self.g = site, c, half, wall_v, back_v, side, group
        self.sign = 1 if side == "N" else -1
        self.depth = abs(wall_v - back_v)
        self.river = side == "N"

    def ring(self, front, ends=.45, bump=None):
        """The plan, with the front brought out, and further out over the columns."""
        H, f, b = self.half - .45 + ends, self.v + self.sign * front, self.back
        p = [(-H, b), (-H, f)]
        if bump:
            for x in (-self.g, self.g):
                p += [(x - 5.75, f), (x - 5.75, self.v + self.sign * bump), (x + 5.75, self.v + self.sign * bump), (x + 5.75, f)]
        p += [(H, f), (H, b)]
        return [(self.c + x, v) for x, v in p]

    def attic_window(self, w, x, holes, half=.72, y0=ATTIC_WINDOW[0], y1=ATTIC_WINDOW[1]):
        holes.append(s.box(x - half, y0, x + half, y1))
        pane(w, x, y0, y1, half, d=.2 - .24, rows=5 if half > .6 else 3, cols=4 if half > .6 else 3)
        w.surround("stone", holes[-1], .16, .2, .3, False)

    def build(self, sculpture=None):
        site, c, g, H = self.site, self.c, self.g, self.half
        w = site.front(c, self.v, self.side)
        W = H - .45                                # the wall behind the corner pilasters
        opening = s.box(-2.1, DEEP, 2.1, CAP)
        holes = [opening]
        if self.river:
            near, far = g - 7.35, g + 7.15
            for q in (-1, 1):
                for x, arc in ((near, True), (g, False), (far, True)):
                    for (y0, y1), curved in ((LOW, arc), (HIGH, False)):
                        holes.append(s.box(q * x - .68, y0, q * x + .68, y1))
                        pane(w, q * x, y0, y1, .68)
                        hood(w, q * x, y1, 0, curved)
                        w.box("stone", q * x - .95, q * x + .95, y0 - .22, y0, 0, .14, (4,))
                for x in (g - 3.75, g + 3.75):
                    for y0, y1 in ((1.3, 3.75), (7.0, 9.55)):
                        holes.append(niche(w, q * x, y0, y1, .52, 0))
                        keys(w, q * x, y1 - .02, 0, .52, .7)
                for x in (g - 5.05, g - 2.45, g + 2.45, g + 5.05):
                    giant(w, q * x, .5)
                for x in (2.72, 4.75):
                    flat_column(w, q * x, 1.24)
                for x in (H - 2.75, H - .62):
                    flat_column(w, q * x, 1.24)
                for a, b in ((5.3, g - 5.7), (g - 4.5, g - 3), (g - 1.9, g + 1.9), (g + 3, g + 4.5), (g + 5.7, H - 3.4)):
                    band(w, *sorted((q * a, q * b)), 0)
                joints(w, *sorted((q * 5.35, q * (H - 3.35))), .5, CAP - .1, 0, holes)
                w.box("stone", *sorted((q * (g - 2.3), q * (g + 2.3))), 12.12, 12.98, 1.0, 1.12)
                for x in (near, far):
                    disc = s.Point(q * x, 12.6).buffer(.42, quad_segs=2)
                    disc = s.affinity.scale(disc, 1, .5)
                    w.relief("dark", disc, .16, .16, "none")
                    w.relief(TRIM, disc.buffer(.1, quad_segs=1).difference(disc), .24, .24, "none")
            wall(w, WALL, -W, W, DEEP, CAP, holes)
            w.sweep("stone", [(0, DEEP), (.22, DEEP), (.22, .9), (.1, 1.0), (0, 1.0)], -W, -2.1)
            w.sweep("stone", [(0, DEEP), (.22, DEEP), (.22, .9), (.1, 1.0), (0, 1.0)], 2.1, W)
        else:
            self.south(w, W, holes)
        # Entablature. The frieze steps back over the windows, the cornice only at the pediments.
        plan = self.ring(.45 if self.river else .1, bump=1.0 if self.river else None)
        site.sweep("stone", plan, FRIEZE)
        site.sweep(TRIM, plan, CORNICE)
        site.deck(WALL, s.Polygon(plan).difference(s.box(c - 2.1, min(self.v, self.v - 9 * self.sign), c + 2.1, max(self.v, self.v - 9 * self.sign))), CAP, True)
        if self.river:
            for a, b, d in ((-H, -g - 5.75, .65), (-g - 5.75, -g + 5.75, 1.2), (-g + 5.75, g - 5.75, .65), (g - 5.75, g + 5.75, 1.2), (g + 5.75, H, .65)):
                blocks(w, a, b, d)
            for q in (-1, 1):
                pediment(w, q * g, 6.75, EAVES, 2.95, .2, 2.0, sculpture == q)
        else:
            blocks(w, -H, H, .3)
        self.attic(w)
        for q, side in ((-1, "W"), (1, "E")):
            self.end(site.front(c + q * (H - .45), (self.v + self.back) / 2, side))
        self.rear()
        self.roof()
        passage(site, c, self.gate, self.side)

    def south(self, w, W, holes):
        """The landward front has quoins and pedimented windows, and no giant order (photos 09 and 39)."""
        xs = (6.6, 13.0, 19.4)
        for q in (-1, 1):
            for x in xs:
                holes.append(s.box(q * x - .66, LOW[0], q * x + .66, LOW[1]))
                pane(w, q * x, *LOW, .66)
                hood(w, q * x, LOW[1], 0, True)
                holes.append(s.box(q * x - .66, HIGH[0], q * x + .66, HIGH[1] - .3))
                pane(w, q * x, HIGH[0], HIGH[1] - .3, .66)
                hood(w, q * x, HIGH[1] - .3, 0, False)
                if x == 13.0:                       # the middle window of each half has side lights
                    for k in (-1.55, 1.55):
                        holes.append(s.box(q * x + k - .4, HIGH[0], q * x + k + .4, HIGH[1] - .5))
                        pane(w, q * x + k, HIGH[0], HIGH[1] - .5, .4, cols=2)
                    w.box("stone", q * x - 2.1, q * x + 2.1, HIGH[0] - .25, HIGH[0], 0, .2, (4,))
                else:
                    w.box("stone", q * x - .95, q * x + .95, HIGH[0] - .25, HIGH[0], 0, .16, (4,))
            for k, y in enumerate(np.arange(.9, 11.1, .52)):   # quoins at the corner and beside the gate
                a = .95 if k % 2 else .55
                w.box("stone", *sorted((q * (W + .02), q * (W - .35 - a))), y, y + .46, 0, .13, (0, 4))
                w.box("stone", *sorted((q * 2.12, q * (2.4 + a))), y, y + .46, 0, .13, (0, 4))
            x0, x1 = sorted((q * 1.6, q * 2.08))         # one pilaster in each jamb of the gate
            w.box("stone", x0, x1, DEEP, CAP - .6, -.9, -.35, (0, 1, 4))
            w.box(TRIM, *sorted((q * 1.45, q * 2.08)), CAP - 1.6, CAP - .05, -.9, -.25, (1, 4))
            w.box("stone", *sorted((q * 2.1, q * W)), 5.65, 6.15, 0, .12, (4,))
            w.box("stone", *sorted((q * 2.1, q * W)), DEEP, .85, 0, .16, (0, 4))
            joints(w, *sorted((q * 3.5, q * (W - 1.35))), 1.1, CAP - .1, 0, holes)
        wall(w, WALL, -W, W, DEEP, CAP, holes)

    def attic(self, w):
        site, c, g, H = self.site, self.c, self.g, self.half
        d, holes = .2, []
        strips = [2.75, 4.8, g - 5.05, g + 5.05, H - 2.7, H - .75] if self.river else [2.9, 9.8, 16.2, H - 2.2, H - .75]
        xs = [0, g - 7.35, -g + 7.35, g + 7.15, -g - 7.15] if self.river else [0, 6.6, -6.6, 13, -13, 19.4, -19.4]
        for x in xs:
            self.attic_window(w, x, holes)
        for q in (-1, 1):
            if self.river:
                for x in (g - 1.2, g + 1.2):
                    self.attic_window(w, q * x, holes, .5, 16.1, 17.0)
                for x in (g - 3.55, g + 3.55):
                    w.surround("stone", s.box(q * x - .4, 15.7, q * x + .4, 17.0), .12, d, d + .07, False)
            for x in strips:
                w.box("stone", q * x - .52, q * x + .52, 14.8, 17.28, d, d + .22, (0, 1, 4))
        wall(w, "stone", -H + .25, H - .25, EAVES, 17.28, holes, d, .24)
        ring = self.ring(d, ends=.25)
        site.sweep("stone", ring, [(0, EAVES), (.16, EAVES), (.16, 14.6), (.05, 14.8), (0, 14.8)])
        site.sweep(TRIM, ring, SMALL)
        every = [q * x for q in (-1, 1) for x in (*strips, *((g - 1.9, g + 1.9) if self.river else ()))]
        rail(w, -H + .6, H - .6, d - .1, sorted(every))
        back = site.front(c, self.back, "S" if self.river else "N")
        rail(back, -H + .6, H - .6, -.25, [q * x for q in (-1, 1) for x in (3, 9, 15, 21, H - .75)], pitch=.75, plain=True)

    def end(self, w):
        """Three bays between four pilasters (photos 10, 32 and 40)."""
        D = self.depth
        a, b = D / 2 + .45 * (1 if self.river else .2) - .62, D * .148
        bay = (a + b) / 2
        flip = -self.sign                           # the side of the street front
        holes, up = [], []
        for x in (-a, -b, b, a):
            flat_column(w, x, 1.12)
        for x in (-bay, 0, bay):
            for (y0, y1), kind in ((LOW, True), (HIGH, False)):
                holes.append(s.box(x - .66, y0, x + .66, y1))
                pane(w, x, y0, y1, .66)
                w.box("stone", x - .85, x + .85, y0 - .22, y0, 0, .16, (4,))
                if x == 0:
                    hood(w, x, y1, 0, kind, 1.02)
                else:
                    keys(w, x, y1, 0)
            up.append(s.box(x - .7, ATTIC_WINDOW[0], x + .7, ATTIC_WINDOW[1]))
            pane(w, x, *ATTIC_WINDOW, .7, -.44, rows=5)
            w.surround("stone", up[-1], .16, -.2, -.1, False)
            disc = s.affinity.scale(s.Point(x, 12.6).buffer(.42, quad_segs=2), 1, .5)
            w.relief("dark", disc, .49, .49, "none")
            w.relief(TRIM, disc.buffer(.1, quad_segs=1).difference(disc), .54, .54, "none")
        for x0, x1 in ((-a, -b), (-b, b), (b, a)):
            band(w, x0 + .56, x1 - .56, 0)
        joints(w, -a, a, .5, CAP - .1, 0, holes)
        wall(w, WALL, -D / 2, D / 2, DEEP, CAP, holes)
        w.box("stone", -D / 2, D / 2, DEEP, .95, 0, .2, (0, 4))
        wall(w, "stone", -D / 2, D / 2 + 0, EAVES, 17.28, up, -.2, .24)
        for x in (-a, -b, b, a):
            w.box("stone", x - .5, x + .5, 14.8, 17.28, -.2, -.07, (0, 1, 4))
        blocks(w, -D / 2, D / 2, .65)
        rail(w, -D / 2 + .3, D / 2 - .1, -.3, [-b, b])

    def rear(self):
        """The court side, plain with a row of small windows under the cornice (photo 39)."""
        site, c, H = self.site, self.c, self.half
        w = site.front(c, self.back, "S" if self.river else "N")
        holes = [court_arch(w)] if any(a < 0 < b for a, b in self.court) else []
        for x in self.rear_bays:
            for y0, y1, n in ((1.6, 4.0, 4), (6.7, 9.2, 4), (11.0, 11.8, 1)):
                holes.append(s.box(x - .6, y0, x + .6, y1))
                pane(w, x, y0, y1, .6, cols=3, rows=n, frame=False)
        for a, b in self.court:
            wall(w, "stone", a, b, DEEP, EAVES, [h for h in holes if a < h.centroid.x < b])
            for x0, x1 in ((a, -2.1), (2.1, b)) if a < 0 < b else ((a, b),):
                w.box("stone", x0, x1, 5.7, 6.05, 0, .12, (4,))
        up = []
        for x in np.arange(-6, 7) * 3.75:
            up.append(s.box(x - .65, ATTIC_WINDOW[0], x + .65, ATTIC_WINDOW[1]))
            pane(w, x, *ATTIC_WINDOW, .65, -.5, 3, 3, False)
        wall(w, "stone", -H + .25, H - .25, EAVES, 17.28, up, -.25)

    def roof(self):
        site, c, g, H = self.site, self.c, self.g, self.half
        lo, hi = sorted((self.v, self.back))
        wells = [s.box(c - half, min(v0, v1), c + half, max(v0, v1)) for v0, v1, half, top, _ in self.gate if top == ROOF]
        site.deck("lead", s.box(c - H + .3, lo - .1, c + H - .3, hi + .1).difference(s.union_all(wells)), ROOF)
        for q in (-1, 1):
            hip(site, c + q * g - 8.2, lo + 1.3, c + q * g + 8.2, hi - 1.3, ROOF, RIDGE)
        for x, wide, top in self.stacks:
            chimney(site, c + x, (lo + hi) / 2 - .4 * self.sign, wide, 1.3, ROOF - .1, top)


def range_front(site, u, v0, v1, side, order=False, bays=7, sculpture=False):
    """A long side, with a pedimented centre and seven bays to each side.
    order gives it pilasters and a parapet, as on the west side of King Charles Court."""
    w = site.front(u, (v0 + v1) / 2, side)
    L, P = (v1 - v0) / 2, 8.2 if order else 6.6
    pitch = (L - P) / bays
    holes = []
    for q in (-1, 1):
        for k in range(bays):
            x = q * (P + (k + .5) * pitch)
            door = not order and k == bays - 1
            for y0, y1 in (LOW, HIGH):
                if door and y0 == LOW[0]:
                    shape = s.box(x - .7, DEEP, x + .7, 3.9)
                    w.reveal(WALL, shape, -.35, 0)
                    w.box("door", x - .7, x + .7, .1, 2.8, -.36, -.35, (0, 1, 3, 4, 5))
                    pane(w, x, 2.8, 3.9, .7, -.34, rows=2)
                    w.box("stone", x - .9, x + .9, DEEP, .12, -.4, .5, (0,))
                    holes.append(shape)
                    keys(w, x, 3.9, 0)
                    continue
                holes.append(s.box(x - .62, y0, x + .62, y1))
                pane(w, x, y0, y1, .62)
                w.box("stone", x - .8, x + .8, y0 - .2, y0, 0, .14, (4,))
                if order:
                    w.surround("stone", holes[-1], .17, 0, .1, False)
                else:
                    keys(w, x, y1, 0)
            if order:
                pilaster(w, q * (P + (k + 1) * pitch), .9, .5, CAP, .35) if k < bays - 1 else None
        band(w, *sorted((q * P, q * L)), 0)
        w.box("stone", *sorted((q * P, q * L)), DEEP, .85, 0, .16, (0, 4))
        joints(w, *sorted((q * P, q * L)), 1.1, 5.6 if order else 12.9, 0, holes, .54 if order else .6, TRIM)
        blocks(w, *sorted((q * (P + .6), q * (L - 1.2))), .2)
    # The centre.
    front = .35 if order else .75
    d = front + (.45 if not order else .3)
    if order:
        cols, open_, xs = (-7.5, -6.3, -2.3, 2.3, 6.3, 7.5), [], (-4.3, 0, 4.3)
    else:
        cols, open_, xs = (-5.75, -1.95, 1.95, 5.75), [], (-3.85, 0, 3.85)
    for x in cols:
        giant(w, x, d, .52)
    for x in xs:
        open_.append(s.box(x - .66, HIGH[0], x + .66, HIGH[1]))
        pane(w, x, *HIGH, .66, front - .26)
        if x == 0 and not order:
            hood(w, x, HIGH[1], front, False)
        else:
            keys(w, x, HIGH[1], front)
        arch = not order or x == 0
        if arch:                                    # a shallow loggia
            shape = w.opening(x, 1.0, DEEP, 4.75, True, 8)
            back = -.1 if order else -1.9
            w.reveal(WALL, shape, back, front)
            w.relief("door" if order else "dark", shape, back, back, "none")
            w.relief("stone", w.opening(x, 1.18, 3.2, 4.93, True, 8).difference(shape), front, front + .1)
            open_.append(shape)
        else:
            open_.append(s.box(x - .66, LOW[0], x + .66, LOW[1]))
            pane(w, x, *LOW, .66, front - .26)
    wall(w, WALL, -P, P, DEEP, CAP, open_, front)
    band(w, -P, P, front)
    sign = 1 if side == "E" else -1
    m = (v0 + v1) / 2
    ring = lambda a, b: [(u - sign * 3, v0), (u, v0), (u, m - P), (u + sign * b, m - P), (u + sign * b, m + P), (u, m + P), (u, v1), (u - sign * 3, v1)]
    outside = lambda a, b: abs(a[0] - (u - sign * 3)) > .01 or abs(b[0] - (u - sign * 3)) > .01
    street = lambda a, b: outside(a, b) and not (abs(a[1] - b[1]) < .01 and (abs(a[1] - v0) < .01 or abs(a[1] - v1) < .01))
    b = front + .55
    for q in (-1, 1):                               # returns of the projecting centre
        r = site.front(u, m + q * P, "N" if q > 0 else "S")
        r.box(WALL, *sorted((0, sign * front)), DEEP, CAP, -.05, 0, (0, 1, 3, 4, 5))
    wall(w, "stone", -L, -P, DEEP, CAP, [h for h in holes if h.bounds[0] < 0])
    wall(w, "stone", P, L, DEEP, CAP, [h for h in holes if h.bounds[0] > 0])
    site.sweep("stone", ring(0, b), FRIEZE, street)
    site.sweep(TRIM, ring(0, b), CORNICE, street)
    w.box(WALL, -P, P, CAP - .02, CAP, 0, b, (1, 2, 3, 4, 5))
    blocks(w, -P, P, b + .2)
    if order:
        w.box("stone", -4.4, 4.4, 12.15, 13.0, b, b + .1)
        for q in (-1, 1):
            x0, x1 = sorted((q * P, q * L))
            w.box("stone", x0, x1, EAVES, 14.6, -.5, 0, (0,))
            rail(w, x0, x1, -.2, [q * (P + .45 + k * pitch) for k in range(bays)], 14.6, PARAPET, .85)
        w.box("stone", -6.9, 6.9, EAVES, MIDDLE - .35, -DEPTH, front, (0,))      # it runs through to the court
        w.box("stone", -5.3, 5.3, 14.9, 17.3, front, front + .1, (4,))
        for q in (-1, 1):
            w.box("stone", *sorted((q * 5.3, q * 7.0)), EAVES, MIDDLE - .35, -DEPTH + .1, front + .25, (0,))
        w.box(TRIM, -7.2, 7.2, MIDDLE - .35, MIDDLE, -DEPTH - .1, front + .5)
    else:
        pediment(w, 0, P + 1.55, EAVES, 3.0, -6.5, b + 1.05, sculpture)


def court_arch(w):
    shape = w.opening(0, 1.6, DEEP, 7.5, True, 10)
    w.relief("stone", w.opening(0, 1.95, 5.6, 7.85, True, 10).difference(shape), 0, .15)
    return shape


def court_wall(site, a, b, court, arch=False):
    """A plain side of the inner court, from a to b in plan."""
    (u0, v0), (u1, v1) = a, b
    mid = np.array([(u0 + u1) / 2, (v0 + v1) / 2])
    upright = abs(u0 - u1) < .01
    side = next(q for q in ("EW" if upright else "NS") if court.contains(s.Point(mid + .2 * np.array(SIDES[q][1]))))
    w = site.front(*mid, side)
    L = (abs(v1 - v0) if upright else abs(u1 - u0)) / 2
    n = round(2 * L / 4.1) if L > 1.5 else 0
    holes = [court_arch(w)] if arch else []
    for k in range(n):
        x = -L + (k + .5) * 2 * L / n
        if arch and abs(x) < 3:
            x = 3.1 * np.sign(x)
        for y0, y1 in ((1.6, 4.0), (6.7, 9.2)):
            holes.append(s.box(x - .6, y0, x + .6, y1))
            pane(w, x, y0, y1, .6, cols=3, rows=3, frame=False)
        holes.append(s.box(x - .6, 11, x + .6, 11.8))
        pane(w, x, 11, 11.8, .6, cols=3, rows=1, frame=False)
    wall(w, "stone", -L, L, DEEP, EAVES, holes)
    for x0, x1 in ((-L, -2.1), (2.1, L)) if arch else ((-L, L),):
        w.box("stone", x0, x1, 5.7, 6.05, 0, .12, (4,))
    w.cornice(TRIM, -L, L, 13.2, EAVES, .5)


# The simple file: closed solids that face outwards, with the same outline, openings and colours.
def solid(w, name, shape, d0, d1):
    w.relief(name, shape, d0, d1)
    for p in s.get_parts(shape):
        for t in s.get_parts(s.constrained_delaunay_triangles(p)):
            v = w.map(np.array(s.geometry.polygon.orient(t).exterior.coords)[:3], d0)
            w.m.add(name, [v if w.flip else v[::-1]])


def slab(site, name, ring, y0, y1, top=None):
    site.m.prism(name, site.xy(ring), y0, y1, top)
    site.deck(name, s.Polygon(ring), y0, True)


def quads(w, name, xs, rows, half, d):
    for x in xs:
        for y0, y1 in rows:
            w.box(name, x - half, x + half, y0, y1, d, d + .06, (0, 1, 3, 4, 5))


def far_block(b, sculpture=None):
    site, c, g, H = b.site, b.c, b.g, b.half
    w = site.front(c, b.v, b.side)
    body = WALL if b.river else "stone"
    for v0, v1, half, top, arched in b.gate:
        v1 = v1 if abs(v1 - b.v) < b.depth else b.back
        d0, d1 = sorted((-abs(v0 - b.v), -abs(v1 - b.v)))
        if d1 - d0 > .01:
            solid(w, body, s.box(-H + .45, DEEP, H - .45, EAVES - .7).difference(w.opening(0, half, DEEP, top, arched, 4)), d0, d1)
    v, _, half, top, _ = b.gate[-1]                  # the shaded wall over the inner arch
    if b.gate[-2][3] == CAP:
        w = site.front(c, v, b.side)
        w.relief("recess", s.box(-2.1, 0, 2.1, CAP).difference(w.opening(0, half, DEEP, top, True, 4)), .05, .05, "none")
        w = site.front(c, b.v, b.side)
    plan = lambda k, bump=0: b.ring(k, ends=k, bump=bump or None)
    slab(site, "stone", plan(.45, 1.0 if b.river else 0), CAP, EAVES - .7) if b.river else None
    slab(site, TRIM, plan(1.0, 2.0 if b.river else 0), EAVES - .7, EAVES)
    slab(site, "stone", plan(.2), EAVES, 17.4)
    slab(site, TRIM, plan(.65), 17.4, ATTIC)
    slab(site, "stone", plan(.25), ATTIC, TOP - .15, "lead")
    for q in (-1, 1):
        r = site.front(c + q * (H - .45), (b.v + b.back) / 2, "E" if q > 0 else "W")
        D = b.depth
        for x in (-D / 2 + .3, -D * .148, D * .148, D / 2 - .3):
            r.box("stone", x - .56, x + .56, DEEP, CAP, 0, .45, (0, 1, 4))
        for x in (-D * .3, 0, D * .3):
            quads(r, "pane", [x], (LOW, HIGH), .66, 0)
            quads(r, "pane", [x], (ATTIC_WINDOW,), .7, .2 - .45 + .47)
        hip(site, c + q * g - 8.2, min(b.v, b.back) + 1.3, c + q * g + 8.2, max(b.v, b.back) - 1.3, TOP - .4, RIDGE)
        if b.river:
            tri = s.Polygon([(q * g - 6.75, EAVES), (q * g + 6.75, EAVES), (q * g, EAVES + 2.95)])
            solid(w, TRIM, tri, 0, 1.9)
            w.relief("stone", s.Polygon([(q * g - 5.1, EAVES + .1), (q * g + 5.1, EAVES + .1), (q * g, EAVES + 2.35)]), 1.95, 1.95, "none")
            for x in (g - 5.05, g - 2.45, g + 2.45, g + 5.05):
                w.box("stone", q * x - .52, q * x + .52, DEEP, CAP, 0, 1.0, (0, 1, 4))
            for x in (2.72, 4.75, H - 2.75, H - .62):
                w.box("stone", q * x - .62, q * x + .62, DEEP, CAP, 0, .45, (0, 1, 4))
            quads(w, "pane", [q * (g - 7.35), q * g, q * (g + 7.15)], (LOW, HIGH), .68, 0)
            quads(w, "pane", [q * (g - 7.35), q * (g + 7.15)], (ATTIC_WINDOW,), .72, .2)
        else:
            quads(w, "pane", [q * 6.6, q * 13, q * 19.4], (LOW, HIGH, ATTIC_WINDOW), .68, 0)
    quads(w, "pane", [0], (ATTIC_WINDOW,), .72, .2)
    r = site.front(c, b.back, "S" if b.river else "N")
    quads(r, "pane", b.rear_bays, ((1.6, 4.0), (6.7, 9.2)), .6, 0)
    quads(r, "pane", np.arange(-6, 7) * 3.75, (ATTIC_WINDOW,), .65, 0)
    for x, wide, top in b.stacks:
        u, v = c + x, (b.v + b.back) / 2 - .4 * b.sign
        slab(site, "stone", s.box(u - wide / 2 - .1, v - .75, u + wide / 2 + .1, v + .75).exterior.coords[:-1], TOP - .4, top)


def far_range(site, u, v0, v1, side, back, order=False, bays=7):
    """One long side: its body back to the court, the centre, the windows and the roof edge."""
    w = site.front(u, (v0 + v1) / 2, side)
    L, P = (v1 - v0) / 2, 8.2 if order else 6.6
    front = .35 if order else .75
    solid(w, "stone", s.box(-L, DEEP, L, EAVES - .7), -abs(u - back), 0)
    solid(w, WALL, s.box(-P, DEEP, P, CAP), -.1, front)
    solid(w, "stone", s.box(-P, CAP, P, EAVES - .7), -.1, front + .55)
    solid(w, TRIM, s.box(-L, EAVES - .7, L, EAVES), -abs(u - back) - .4, .85)
    solid(w, TRIM, s.box(-P - .8, EAVES - .7, P + .8, EAVES), .8, front + 1.4)
    pitch = (L - P) / bays
    xs = [q * (P + (k + .5) * pitch) for q in (-1, 1) for k in range(bays)]
    quads(w, "pane", xs, (LOW, HIGH), .62, 0)
    for x in (-7, -2.3, 2.3, 7) if order else (-5.75, -1.95, 1.95, 5.75):
        half = 1.1 if order and abs(x) > 5 else .5
        w.box("stone", x - half, x + half, DEEP, CAP, front, front + .9, (0, 1, 4))
    mid = (-4.3, 0, 4.3) if order else (-3.85, 0, 3.85)
    quads(w, "pane", mid, (HIGH,), .66, front)
    quads(w, "recess", mid, ((0, 4.6),), .95, front)
    if order:
        for x0, x1, top in ((-L, -7, PARAPET), (-7, 7, MIDDLE), (7, L, PARAPET)):
            solid(w, "stone", s.box(x0, EAVES, x1, top), -DEPTH if top == MIDDLE else -.6, front if top == MIDDLE else 0)
        for x in [q * (P + k * pitch) for q in (-1, 1) for k in range(1, bays)]:
            w.box("stone", x - .45, x + .45, DEEP, CAP, 0, .35, (0, 1, 4))
    else:
        solid(w, TRIM, s.Polygon([(-P - 1.55, EAVES), (P + 1.55, EAVES), (0, EAVES + 3)]), -6.5, front + 1.5)
        w.relief("stone", s.Polygon([(-P + .2, EAVES + .1), (P - .2, EAVES + .1), (0, EAVES + 2.4)]), front + 1.55, front + 1.55, "none")


def save(m, path):
    """Drop the empty triangles that end the curved hoods, then write the file."""
    for name, parts in m.tris.items():
        if parts:
            t = np.concatenate(parts)
            r = t.round(3)
            m.tris[name] = [t[np.linalg.norm(np.cross(r[:, 1] - r[:, 0], r[:, 2] - r[:, 0]), axis=1) > 1e-6]]
    m.save(path)
