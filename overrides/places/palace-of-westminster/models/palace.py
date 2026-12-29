"""What the models of the Palace of Westminster share: the axes, the colours, and the Gothic parts.

Everything is drawn in the axes of the palace. x runs across it towards the river, y runs along it to the north, and
heights are metres above sea level. (0, 0) is the middle of the Central Tower. save() turns the finished triangles by
5.6 degrees onto the National Grid. The plan comes from the parts in OSM, the heights from the survey, and the
courses of the fronts from the photo of Lambeth Embankment of July 2024, measured with the known heights in it."""

import numpy as np
import shapely as s
from kit import Front, Model

MIDDLE = np.array([530263.2, 179494.3])
TURN = np.radians(5.6)
ALONG = np.array([[np.cos(TURN), -np.sin(TURN)], [np.sin(TURN), np.cos(TURN)]])

# The stone, the iron and the gold are those of elizabeth-tower.py, so that both look like one building.
COLOURS = {"stone": (0xbda888, 0, .8), "ashlar": (0xd4c5aa, 0, .8), "recess": (0xa08c6d, 0, .85),
           "stone:pale": (0xc3b598, 0, .8),
           "iron": (0x62656c, .14, .58), "glass": (0x3a4650, 0, .25), "gold": (0xffcc62, .32, .36),
           "slate": (0x4b4d50, 0, .85), "shadow": (0x283442, 0, .8), "roof": (0x8b8a86, 0, .75),
           "door": (0x4a3326, 0, .7), "pink": (0xcdaaa0, 0, .8), "green": (0xa6aa98, 0, .8),
           "red": (0xa8202c, 0, .7), "navy": (0x1c2a5c, 0, .7), "water": (0x4a5148, 0, .9)}
DEEP = -6.5  # the feet of the walls on the river


def palette(*names):
    return Palace({name: COLOURS[name] for name in names})


class Palace(Model):
    def save(self, path, origin):
        """Write the model with its origin at a point of the National Grid."""
        for parts in self.tris.values():
            for k, t in enumerate(parts):
                grid = np.stack([t[..., 0], -t[..., 2]], -1) @ ALONG + MIDDLE - origin
                parts[k] = np.stack([grid[..., 0], t[..., 1], -grid[..., 1]], -1)
        super().save(path)

    def quads(self, name, a, b, c, d):
        """Rows of quads, with their corners anticlockwise from outside."""
        self.add(name, np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]))

    def band(self, name, path, profile, closed=False):
        """Run a profile of (out, height) along a path on the ground, with mitred corners. Outside is on the right."""
        rows = [np.column_stack([shift(path, d, closed), np.full(len(path), h)]) for d, h in profile]
        rows = [r[:, [0, 2, 1]] * [1, 1, -1] for r in rows]
        if closed:
            rows = [np.vstack([r, r[:1]]) for r in rows]
        for low, high in zip(rows, rows[1:]):
            self.quads(name, low[:-1], low[1:], high[1:], high[:-1])

    def course(self, name, path, h, out=.16, high=.3, closed=False):
        """A string course: a sloping top over a hollow."""
        self.band(name, path, [(0, h - high * .6), (out, h), (0, h + high * .4)], closed)

    def turned(self, name, x, y, profile, n=8, turn=.5):
        """Turn a profile of (radius, height) about an upright axis. A radius of 0 closes it."""
        t = (np.arange(n + 1) + turn) * 2 * np.pi / n
        rows = [np.stack([x + r * np.cos(t), np.full(n + 1, h), -y - r * np.sin(t)], 1) for r, h in profile]
        for (r, _), (q, _), low, high in zip(profile, profile[1:], rows, rows[1:]):
            if r > 0:
                self.add(name, np.stack([low[:-1], low[1:], high[1:]], 1))
            if q > 0:
                self.add(name, np.stack([low[:-1], high[1:], high[:-1]], 1))

    def post(self, name, x, y, h0, h1, a, b=None, turn=0., tip=0):
        """An upright post, a by b, without its ends. tip adds a point."""
        b = b or a
        c, d = np.cos(turn), np.sin(turn)
        ring = [(x + p * a / 2 * c - q * b / 2 * d, y + p * a / 2 * d + q * b / 2 * c) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        self.band(name, ring, [(0, h0), (0, h1)], True)
        if tip:
            top = [x, h1 + tip, -y]
            c = [[p, h1, -q] for p, q in ring]
            self.add(name, [[c[i], c[(i + 1) % 4], top] for i in range(4)])

    def spike(self, name, x, y, h, r, rise, n=3):
        self.turned(name, x, y, [(r, h), (0, h + rise)], n)

    def block(self, name, box, h0, h1, top=None):
        x0, x1, y0, y1 = box
        self.prism(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], h0, h1, top)

    def frustum(self, name, low, high, h0, h1, skip=(0,)):
        """From one rectangle up to another, such as a steep roof with a flat top. Boxes are x0, x1, y0, y1."""
        c = lambda b, h: [(b[0], h, -b[2]), (b[1], h, -b[2]), (b[1], h, -b[3]), (b[0], h, -b[3])]
        self.hexa(name, c(low, h0) + c(high, h1), skip)

    def pitched(self, name, a, b, half, eave, ridge, flat=0., ends=None, wall=None, foot=None):
        """A roof with its ridge from a to b. ends is the material of the gables. wall draws sides down to foot."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        way = (b - a) / np.linalg.norm(b - a)
        side = np.array([way[1], -way[0]])  # on the right
        def at(p, q, h):
            e = p + side * q
            return np.array([e[0], h, -e[1]])
        section = [(half, eave), (flat, ridge), (-flat, ridge), (-half, eave)] if flat else [(half, eave), (0, ridge), (-half, eave)]
        for (p, h), (q, k) in zip(section, section[1:]):
            A, B, C, D = at(a, p, h), at(b, p, h), at(b, q, k), at(a, q, k)
            self.add(name, [[A, B, C], [A, C, D]])
        if ends:
            for p, turn in ((a, 1), (b, -1)):
                c = [at(p, q, h) for q, h in section]
                self.add(ends, [[c[0], c[k], c[k + 1]][::turn] for k in range(1, len(c) - 1)])
        if wall:
            c = [a + side * half, b + side * half, b - side * half, a - side * half]
            self.band(wall, c, [(0, foot), (0, eave)], True)

    def crest(self, name, a, b, h, high=.55, pitch=2.):
        """The iron cresting on a ridge: a low rail with points."""
        a, b = np.asarray(a, float), np.asarray(b, float)
        n = max(1, round(np.linalg.norm(b - a) / pitch))
        p = [np.array([*(a + (b - a) * k / n), h]) for k in range(n + 1)]
        at = lambda q, up: [q[0], q[2] + up, -q[1]]
        t = []
        for q, r in zip(p, p[1:]):
            mid = (q + r) / 2
            t += [[at(q, 0), at(r, 0), at(r, high * .4)], [at(q, 0), at(r, high * .4), at(q, high * .4)],
                  [at(q, high * .4), at(r, high * .4), at(mid, high)]]
        self.add(name, t + [f[::-1] for f in t])


def shift(path, d, closed=False):
    """Move a path to its right by d, with mitred corners."""
    p = np.asarray(path, float)
    if d == 0:
        return p
    ahead = np.roll(p, -1, 0) - p
    way = ahead / np.maximum(np.linalg.norm(ahead, axis=1), 1e-9)[:, None]
    out = np.stack([way[:, 1], -way[:, 0]], 1)
    before = np.roll(out, 1, 0)
    if not closed:
        out[-1], before[0] = before[-1], out[0]
    both = out + before
    return p + both * (d / np.maximum((both * out).sum(1), .35))[:, None]


def octagon(x, y, r, n=8):
    t = (np.arange(n) + .5) * 2 * np.pi / n
    return np.stack([x + r * np.cos(t), y + r * np.sin(t)], 1)


def buttress(p, way, half, out):
    """The corners of a half octagon that stands on a front at p. way is the direction along the front."""
    p, way = np.asarray(p, float), np.asarray(way, float)
    n = np.array([way[1], -way[0]])
    return [p - way * half, p - way * half * .45 + n * out, p + way * half * .45 + n * out, p + way * half]


def pointed(x, r, h0, h1, rise=1.1):
    """A window or a door with a pointed head. rise is the height of the head, in half widths."""
    k = rise * r
    return s.Polygon([(x - r, h0), (x + r, h0), (x + r, h1 - k), (x + .8 * r, h1 - .5 * k), (x + .42 * r, h1 - .16 * k), (x, h1),
                      (x - .42 * r, h1 - .16 * k), (x - .8 * r, h1 - .5 * k), (x - r, h1 - k)])


class Flat(Front):
    """A flat piece of a front. The way from a to b has the outside on its right. Windows cut it, close() draws it."""
    def __init__(self, model, a, b, h0, h1, wall="stone", d=0.):
        a, b = np.asarray(a, float), np.asarray(b, float)
        w = b - a
        super().__init__(model, a, b, a + np.array([-w[1], w[0]]))
        self.h0, self.h1, self.wall, self.d, self.holes = h0, h1, wall, d, []

    def close(self):
        shape = s.box(0, self.h0, self.length, self.h1)
        self.relief(self.wall, shape.difference(s.union_all(self.holes)) if self.holes else shape, self.d, self.d, "none")

    def flat(self, name, shape, d=.03):
        self.relief(name, shape, self.d + d, self.d + d, "none")

    def rib(self, name, x, w, h0, h1, d=.12):
        self.box(name, x - w / 2, x + w / 2, h0, h1, self.d, self.d + d, (0, 1, 4))

    def window(self, x, w, h0, h1, lights=3, tiers=2, deep=.32, bar=.14, bars="ashlar", glass="glass", head=None):
        """Lights with pointed heads between stone bars. head draws one large pointed head over them all."""
        d, half = self.d - deep, w / 2
        shape = pointed(x, half, h0, h1, head) if head else s.box(x - half, h0, x + half, h1)
        self.holes.append(shape)
        self.relief(glass, shape, d, d, "none")
        ring = np.asarray(s.geometry.polygon.orient(shape).exterior.coords)
        self.quadrow(self.wall, ring[1:], ring[:-1], d, self.d)
        top = h1 - (head or 0) * half
        front = d + deep * .55
        for k in range(1, lights):
            c = x - half + w * k / lights
            high = h1 if not head else top + (h1 - top) * (1 - (abs(c - x) / half) ** 2) ** .5 * .97
            self.box(bars, c - bar / 2, c + bar / 2, h0, high, d, front, (0, 1, 4))
        for k in range(1, tiers):
            h = h0 + (top - h0) * k / tiers
            self.box(bars, x - half, x + half, h - bar / 2, h + bar / 2, d, front, (3, 4, 5))
        # The small pointed heads of the lights.
        v = []
        for t in range(tiers):
            high = h0 + (top - h0) * (t + 1) / tiers
            for k in range(lights):
                a, b = x - half + w * k / lights, x - half + w * (k + 1) / lights
                drop = min((b - a) * .75, (top - h0) / tiers * .3)
                m = (a + b) / 2
                v += [[(a, high - drop), (m, high), (a, high)], [(b, high - drop), (b, high), (m, high)]]
        t = self.map(np.array(v), front - .01)
        self.m.add(bars, t[:, ::-1] if self.flip else t)

    def quadrow(self, name, p, q, d0, d1):
        a, b, c, e = self.map(p, d0), self.map(q, d0), self.map(q, d1), self.map(p, d1)
        v = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, e], 1)])
        self.m.add(name, v[:, ::-1] if self.flip else v)

    def carved(self, x0, x1, h0, h1, n, ground="recess", raised="ashlar"):
        """A band of square carved panels between two courses."""
        self.flat(ground, s.box(x0, h0, x1, h1), .02)
        w = (x1 - x0) / n
        for k in range(n):
            c, h, r = x0 + (k + .5) * w, (h0 + h1) / 2, min(w, h1 - h0) * .36
            self.flat(raised, s.Polygon([(c - r, h), (c, h - r), (c + r, h), (c, h + r)]), .05)

    def panel(self, x, w, h0, h1, name="recess"):
        """A blind panel with a pointed head."""
        self.flat(name, s.Polygon([(x - w / 2, h0), (x + w / 2, h0), (x + w / 2, h1 - .7 * w), (x, h1), (x - w / 2, h1 - .7 * w)]), .025)

    def parapet(self, h0, h1, n=4, mid=.55, thick=.32, name="stone", x0=0., x1=None):
        """Battlements, with a taller carved piece in the middle."""
        x1 = self.length if x1 is None else x1
        w, low = (x1 - x0) / (2 * n + 1), h0 + (h1 - h0) * .58
        pts = [(x0, h0), (x1, h0)]
        for k in reversed(range(2 * n + 1)):
            a, b = x0 + k * w, x0 + (k + 1) * w
            h = (h1 + (mid if k == n else 0)) if (k - n) % 2 == 0 else low
            pts += [(b, h), (a, h)]
        shape = s.Polygon(pts)
        self.relief(name, shape, self.d - thick, self.d, "all")
        t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(shape))]
        v = self.map(np.array(t), self.d - thick)
        self.m.add(name, v if self.flip else v[:, ::-1])
        for k in range(1, 2 * n, 2):
            self.flat("recess", s.box(x0 + (k + .15) * w, h0 + .12, x0 + (k + .85) * w, low - .1), .02)


def pinnacle(m, x, y, h0, h1, r=.32, n=5, vane=True, crown=.42):
    """A small pinnacle: a shaft with a collar, a crocketed spire and a gilded vane."""
    total = h1 - h0
    neck = h0 + total * crown
    m.turned("stone", x, y, [(r, h0), (r * .92, neck - .1), (r * 1.35, neck), (r * .95, neck + .18), (r * .5, h0 + total * .7),
                             (r * .62, h0 + total * .74), (0, h1)], n)
    if vane:
        m.post("gold", x, y, h1 - .2, h1 + .75, .09)
        m.post("gold", x, y, h1 + .35, h1 + .62, .34, .08)


def turret(m, x, y, r, foot, solid, tip, stages=((.42, 1.), (.68, .82)), n=8, courses=(), vane=1.2, bars=.3, tuft=True, face=None):
    """An octagonal turret: a solid shaft, open stages, and a cap like an onion with a finial.
    stages lists where each open stage ends, as a share of the way from solid to tip, and its radius.
    face is the way that a turret on a corner looks, in eighths of a turn. Its courses leave out the hidden sides."""
    ring = octagon(x, y, r, n)
    m.band("stone", ring, [(0, foot), (0, solid)], True)
    seen = ring if face is None else ring[(np.arange(-3, 3) + face) % n]
    for h in courses:
        m.course("ashlar", seen, h, .14, .34, face is None)
    low, rise, last = solid, tip - solid, r
    for share, k in stages:
        q, high = r * k, solid + rise * share
        # The floor of the stage, its posts, and the ledge over it.
        m.turned("stone", x, y, [(last * 1.1, low - .02), (0, low)], n)
        for a, b in octagon(x, y, q * .95, n):
            m.turned("stone", a, b, [(bars * k * .75, low), (bars * k * .75, high)], 3, np.arctan2(b - y, a - x) * 3 / 2 / np.pi)
        m.turned("stone", x, y, [(.0, high - .28), (q * .99, high - .3), (q * 1.1, high), (q * .98, high + .12)], n)
        low, last = high, q
    q, k = last, tip - low
    m.turned("stone", x, y, [(q * .98, low + .1), (q * 1.16, low + k * .1), (q * .86, low + k * .27), (q * .36, low + k * .48),
                             (q * .15, low + k * .76), (q * .28, low + k * .82), (0, tip)], n)
    if tuft:
        for a, b in octagon(x, y, q * 1.12, n):
            m.spike("ashlar", a, b, low, .16 * max(1, r / 1.6), k * .36)
    if vane:
        m.post("gold", x, y, tip - .25, tip + vane, .1)
        m.post("gold", x, y, tip + vane * .5, tip + vane * .85, .5, .09)


def plain_turret(m, x, y, r, foot, solid, tip, n=4, top=None):
    """The same for the simple file."""
    k = tip - solid
    m.turned("stone", x, y, [(r, foot), (r, solid + k * .42), (r * .68, solid + k * .48), (r * .66, solid + k * .72), (0, tip)], n)


def front(m, a, b, at, foot, cornice, top, tip, storeys, bands=(), courses=(), low=(), half=.6, out=.62, pier=.32,
          ribs=(), oriels=(), oriel=(9., 14.9), n=4, vane=True, crown=.42, tips=None, panels=()):
    """A long front from a to b, with its outside on the right. at lists where the buttresses stand, in metres from a.
    storeys has rows of windows as (centres from the middle of the bay, width, bottom, top, lights, tiers).
    low is the same for the plain ground floor. oriels numbers the bays with a canted bay window."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = (b - a) / np.linalg.norm(b - a)
    path = [a]
    for t in at:
        path += buttress(a + way * t, way, half, out)
    path.append(b)
    edges = [0, *(q for t in at for q in (t - half, t + half)), np.linalg.norm(b - a)]
    for k, (p, q) in enumerate(zip(edges[::2], edges[1::2])):
        if q - p < .4:
            continue
        f = Flat(m, a + way * p, a + way * q, foot, cornice)
        # The middle between two buttresses. The last bays run on behind the towers.
        c = f.length / 2
        if k in oriels:
            bay_window(m, f, c, oriel, cornice, storeys, bands)
        for rows, plain in ((() if k in oriels else storeys, 0), (low, 1)):
            for centres, w, h0, h1, lights, tiers in rows:
                for x in centres:
                    if 0 < c + x - w / 2 and c + x + w / 2 < f.length:
                        f.window(c + x, w, h0, h1, lights, tiers, .3 if plain else .34)
        if k not in oriels:
            for h0, h1, count in bands:
                w = max(max(abs(x) for x in centres) + w / 2 for centres, w, *_ in storeys[:1])
                f.carved(c - w, c + w, h0, h1, count)
        for x, w in panels:
            for h0, h1 in {(s_[2], s_[3]) for s_ in storeys}:
                if c + x - w / 2 > 0 and c + x + w / 2 < f.length:
                    f.panel(c + x, w, h0 + .1, h1 - .1)
        for x in ribs:
            if 0 < c + x < f.length:
                f.rib("ashlar", c + x, .13, courses[0] if courses else foot, cornice, .1)
        f.parapet(cornice + .25, top, n)
        f.close()
    for t in at:
        m.band("stone", buttress(a + way * t, way, half, out), [(0, foot), (0, cornice + .2)])
        m.band("ashlar", buttress(a + way * t, way, half * .3, out + .1), [(0, courses[0] if courses else foot), (0, cornice)])
        c = buttress(a + way * t, way, half, out)
        m.add("stone", [[[p[0], cornice + .2, -p[1]] for p in f3] for f3 in ((c[0], c[1], c[2]), (c[0], c[2], c[3]))])
        side = np.array([way[1], -way[0]])
        x, y = a + way * t + side * out * .3
        pinnacle(m, x, y, cornice + .1, tips[at.index(t)] if tips else tip, pier, vane=vane, crown=crown)
    for h in courses:
        m.course("ashlar", path, h)
    m.course("ashlar", path, cornice, .3, .55)


def bay_window(m, f, c, oriel, cornice, storeys, bands, wide=1.35, out=.62):
    """A canted bay window that runs up through the storeys, on a corbel."""
    side = lambda x, d: f.a + f.along * x + f.out * d
    path = [side(c - wide - .4, 0), side(c - wide, out), side(c + wide, out), side(c + wide + .4, 0)]
    m.band("stone", path, [(-.58, oriel[0] - 1.5), (0, oriel[0] - .3), (0, oriel[0])])
    for i in range(3):
        g = Flat(m, path[i], path[i + 1], oriel[0], cornice)
        for _, _, h0, h1, _, tiers in storeys:
            g.window(g.length / 2, 2.3 if i == 1 else .5, h0, h1, 4 if i == 1 else 1, tiers, .25)
        for h0, h1, n in bands:
            if h0 > oriel[0]:
                g.carved(.1, g.length - .1, h0, h1, n if i == 1 else 1)
        g.close()
    for h in sorted({oriel[0], *(h for h0, h1, _ in bands for h in (h0 - .05, h1 + .05))}):
        m.course("ashlar", path, h)
    m.course("ashlar", path, cornice, .25, .5)
    c0, c1, c2, c3 = path
    m.band("stone", path, [(0, cornice), (0, cornice + 1.1), (-.25, cornice + 1.1), (-.25, cornice)])


def plain_front(m, a, b, cornice, top, foot, rows, at=(), tip=0, out=.3):
    """The same front for the simple file: a wall, dark windows on it and pointed pinnacles.
    rows has (distances from a, width, bottom, top)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    f = Flat(m, a, b, foot, top)
    f.close()
    for xs, w, h0, h1 in rows:
        for x in xs:
            # Narrower than they are, because the stone bars are left out.
            f.flat("glass", s.box(x - w * .36, h0, x + w * .36, h1), .06)
    for t in at:
        x, y = a + f.along * t + f.out * out * .3
        m.turned("stone", x, y, [(.42, top - 2), (.36, top + (tip - top) * .45), (0, tip)], 4)


def blocks(m, table, far=False, foot=0.):
    """The plain wings round the courts: (corners, height). Four numbers are a box. Their walls have simple windows."""
    for ring, h in table:
        if len(ring) == 4 and not isinstance(ring[0], tuple):
            x0, x1, y0, y1 = ring
            ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        m.prism("stone", ring, foot, h, "roof")
        if far:
            continue
        ring = np.asarray(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)
        for a, b in zip(ring, ring[1:]):
            wall_windows(m, a, b, h)


def wall_windows(m, a, b, h, low=5.6, w=1.15, tall=2.2, pitch=3.4, floor=4.3):
    """Rows of plain windows on a wall that is seen only from the air."""
    f = Flat(m, a, b, 0, h)
    n = int((f.length - 1) / pitch)
    for k in range(n):
        x = f.length / 2 + (k - (n - 1) / 2) * pitch
        for r in range(int((h - low - tall) / floor) + 1):
            f.flat("glass", s.box(x - w / 2, low + r * floor, x + w / 2, low + r * floor + tall), .04)
    f.box("ashlar", 0, f.length, h - .5, h - .2, 0, .15, (3, 4, 5))


def low_roof(m, a, b, half, eave, ridge, foot=0., far=False):
    """A narrow wing with a low pitched roof."""
    m.pitched("roof", a, b, half, eave, ridge, ends="stone", wall="stone", foot=foot)
    if not far:
        a, b = np.asarray(a, float), np.asarray(b, float)
        way = (b - a) / np.linalg.norm(b - a)
        side = np.array([way[1], -way[0]]) * half
        for p, q in ((a + side, b + side), (b - side, a - side)):
            wall_windows(m, p, q, eave)
