"""The Bezier Apartments at 91 City Road: two towers with a round front of white balconies that swells and then gets
narrower towards the top, a pale metal crown on each, a lower link between them and a wing behind.

The plan is from OSM way/155362940, where both fronts are arcs of a circle. The number of floors and bays, the outline of
the fronts and the crowns are from the photos. Heights rest on a photo from the plaza whose camera was solved against
OSM: the terrace of the tall tower lies at about 47 m, which fits 14 floors of 3 m on a ground floor of 4.6 m. The LiDAR
confirms both towers within about 2 m. It gives the height of the two wings, and the place where the small tower ends in
the south. The walls to the east and the look of the link and the wings are guesses, because no photo shows them well."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

ORIGIN = np.array([804, 416])       # with E532000 N182000
LOBBY, FLOOR, FOOT = 4.6, 3.0, -4
WHITE, FIN, GLASS, GREEN, DARK, GREY, CROWN, SOFFIT = "white", "fin", "glass", "glass:green", "dark", "grey", "crown", "soffit"
MATERIALS = {WHITE: (0xDCDFE0, .1, .5), FIN: (0xC3C8C9, .2, .5), GLASS: (0x5C6E74, .5, .12), GREEN: (0x86A8A2, .4, .12),
             DARK: (0x34383A, .2, .6), GREY: (0x8E9395, .1, .7), CROWN: (0xB2B6BB, .3, .5), SOFFIT: (0x6E7375, 0, .8)}
# How wide a front is at a height below its terrace, as a share of the widest place. Read from the photo of 2017.
SHAPE = [(-42, .95), (-34, .985), (-24, 1), (-18.5, .99), (-13.6, .965), (-9.6, .93), (-6, .88), (-3, .82), (0, .74), (4.5, .61)]
UP, DOWN = np.array([0, 1., 0]), np.array([0, -1., 0])
# Centre and radius of the arc, the angles of its ends from east to north, bays, floors, the corners of the walls behind
# the front from the start of the arc to its end, and how much of the front has the crown behind it.
TALL = (818.7, 420.65), 24.08, 95.7, 183.2, 5, 14, [(818.7, 420.65)], 1
SMALL = (797.08, 397.14), 22.64, 102.6, 182.4, 5, 12, [(797.08, 397.14)], .92
OUTLINE = [(816.3, 444.6), (816.7, 441.6), (832.4, 443.1), (833.6, 425.6), (829.5, 425.2), (830.1, 420.4), (812.1, 418.5),
           (813.9, 401.7), (799.7, 400.2), (795.9, 399.9), (794.6, 398.1), (786.3, 397.2), (787.4, 385.1), (776.2, 383.8),
           (775.5, 384.5), (774.3, 397.4), (776.7, 406.3), (781.1, 413.2), (786.5, 417.6), (792.2, 419), (794.7, 419.3),
           (795.1, 425.8), (797.9, 432.8), (802.9, 438.7), (809.1, 442.8)]


def point(xy, z):
    return np.array([xy[0] - ORIGIN[0], z, ORIGIN[1] - xy[1]])


def quad(m, name, a, b, c, d, look):
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), look) > 0 else f[:, ::-1])


def strip(m, name, low, high, looks):
    """A ribbon between two rows of points. looks has one direction for all or one for each face."""
    for k in range(len(low) - 1):
        look = looks if isinstance(looks, np.ndarray) and looks.ndim == 1 else looks[k]
        quad(m, name, low[k], low[k + 1], high[k + 1], high[k], look)


class Tower:
    def __init__(self, m, centre, radius, start, end, bays, floors, back, crowned, fine):
        self.m, self.c, self.r, self.bays, self.floors, self.fine = m, np.array(centre), radius, bays, floors, fine
        self.back, self.crowned = back, crowned
        self.ends = np.radians([start, end])
        self.top = LOBBY + floors * FLOOR
        self.arc = np.linspace(0, 1, bays * (3 if fine else 1) + 1)

    def way(self, t):
        a = self.ends[0] + t * (self.ends[1] - self.ends[0])
        return np.array([np.cos(a), np.sin(a)])

    def reach(self, z):
        return self.r * np.interp(z - self.top, *zip(*SHAPE))

    def at(self, t, z, deep=0, rim=None):
        """A point t of the way along the front, deep metres behind its edge at a height. rim takes the edge of another height."""
        return point(self.c + self.way(t) * (self.reach(z if rim is None else rim) - deep), z)

    def out(self, t):
        x, y = self.way(t)
        return np.array([x, 0, -y])

    def row(self, z, deep=0, rim=None):
        return [self.at(t, z, deep, rim) for t in self.arc]

    def build(self):
        outs = [self.out((a + b) / 2) for a, b in zip(self.arc, self.arc[1:])]
        self.ground(outs)
        for k in range(self.floors + 1):
            z = LOBBY + k * FLOOR
            self.balcony(z, outs, k == self.floors)
        self.fins()
        self.sides()
        self.crown(outs)

    def ground(self, outs):
        m, back = self.m, 1.2
        strip(m, DARK, self.row(FOOT, back, LOBBY), self.row(.5, back, LOBBY), outs)
        strip(m, GLASS, self.row(.5, back, LOBBY), self.row(LOBBY - .1, back, LOBBY), outs)

    def balcony(self, z, outs, last):
        """The white edge of a floor, its glass rail, and the windows that stand back behind it."""
        m, deep = self.m, 1.5
        low, high = z - .32, z + .22
        strip(m, WHITE, self.row(low, 0, z), self.row(high, 0, z), outs)
        if not self.fine:
            if not last:
                strip(m, GLASS, self.row(high, .15, z), self.row(z + FLOOR - .32, .15, z + FLOOR), outs)
            else:
                self.roof(z)
            return
        strip(m, SOFFIT, self.row(low, 0, z), self.row(low, deep + .4, z), DOWN)
        if not last:
            strip(m, SOFFIT, self.row(high, 0, z), self.row(high, deep + .4, z), UP)
        strip(m, GREEN, self.row(high, .06, z), self.row(z + 1.15, .06, z), outs)
        if last:
            strip(m, GREEN, self.row(high, .1, z), self.row(z + 1.15, .1, z), [-o for o in outs])
            self.roof(z)
            return
        ceiling = z + FLOOR - .32
        strip(m, GLASS, self.row(high, deep, z), self.row(ceiling, deep, z), outs)
        # Dark frames, four lights to a bay.
        for k in range(self.bays * 4):
            if k % 4 == 0:
                continue
            t, half = k / self.bays / 4, .05 / self.r
            # The glass between two corners is flat, so the bar stands a little in front of it.
            a, b = ([self.at(t + q * half, h, deep - .06, z) for q in (-1, 1)] for h in (high, ceiling))
            quad(m, DARK, a[0], a[1], b[1], b[0], self.out(t))

    def fins(self):
        """Upright blades between the bays. They follow the edge and lean in over the terrace."""
        m = self.m
        heights = [LOBBY + k * FLOOR for k in range(0, self.floors + 1, 1 if self.fine else 3)]
        heights = [FOOT] + heights + ([self.top] if heights[-1] != self.top else [])
        for k in range(self.bays + 1):
            t = k / self.bays
            half = (.1 if self.fine else .16) / self.r
            left, right = ([self.at(t + q * half, z, -.14, max(z, LOBBY)) for z in heights] for q in (-1, 1))
            strip(m, FIN, left, right, self.out(t))
            along = point(self.c + self.way(t + .01), 0) - point(self.c + self.way(t), 0)
            if self.fine:
                inner = [[self.at(t + q * half, z, 1.55, max(z, LOBBY)) for z in heights] for q in (-1, 1)]
                strip(m, FIN, left, inner[0], -along)
                strip(m, FIN, right, inner[1], along)
            # A blade on the terrace, and a thin rod in front of it.
            z = self.top
            foot = [self.at(t, z + .2, d, z) for d in (.5, 3.4)]
            tip = self.at(t, z + 3.9, .5)
            for look in (along, -along):
                tri = np.array([[foot[0], foot[1], tip]])
                n = np.cross(tri[0, 1] - tri[0, 0], tri[0, 2] - tri[0, 0])
                m.add(WHITE, tri if n @ look > 0 else tri[:, ::-1])
            if self.fine:
                m.beam(FIN, self.at(t, z, -.05), self.at(t, z + 4.5, -.05), .09, .09, self.out(t))

    def corners(self, z):
        """The corners of the back walls. The one beside the south end moves with the front, or it would stick out."""
        back = [np.array(p) for p in self.back]
        if len(back) > 1:
            back[-1] = back[-1] + (back[-2] - back[-1]) * (self.r - self.reach(z)) * -self.way(1)[1] / (back[-2] - back[-1])[1]
        return back

    def roof(self, z):
        ring = [self.c + self.way(t) * (self.reach(z) - .02) for t in self.arc] + self.corners(z)[::-1]
        self.m.prism(SOFFIT, np.array(ring) - ORIGIN, z - .3, z + .21)

    def sides(self):
        """The walls behind the front. The first and the last get narrower with it."""
        m = self.m
        z = [FOOT, LOBBY] + [LOBBY + k * FLOOR for k in range(2, self.floors + 1, 2)]
        z = z if z[-1] == self.top else z + [self.top]
        front = lambda t, h: self.c + self.way(t) * self.reach(max(h, LOBBY))
        chain = lambda h: [front(0, h), *self.corners(max(h, LOBBY)), front(1, h)]
        for k in range(len(self.back) + 1):
            a, b = chain(LOBBY)[k:k + 2]
            along = (b - a) / np.linalg.norm(b - a)
            # The front runs anticlockwise and the walls clockwise, so their outside lies to the left.
            look = np.array([-along[1], 0, -along[0]])
            strip(m, GREY, [point(chain(h)[k], h) for h in z], [point(chain(h)[k + 1], h) for h in z], look)
            if not self.fine:
                continue
            for floor in range(self.floors):
                h = LOBBY + floor * FLOOR
                a, b = chain(h + FLOOR)[k:k + 2]
                size = np.linalg.norm(b - a)
                count = int((size - 1) // 4)
                for i in range(count):
                    mid = a + (b - a) * (i + .5) / count
                    rows = [[point(mid + q * along, y) + look * .05 for q in (-.9, .9)] for y in (h + .8, h + 2.4)]
                    quad(m, GLASS, *rows[0], *rows[1][::-1], look)

    def crown(self, outs):
        """A pale metal hood with flat faces, and a mast."""
        m, z = self.m, self.top
        arc = self.arc * self.crowned
        line = lambda share, h: [point(self.c + self.way(t) * self.r * share, h) for t in arc]
        middle = self.out(self.crowned / 2)
        steps = [(.54, z + .2), (.515, z + 3.2), (.45, z + 6), (.35, z + 7.9)]
        steps = steps if self.fine else steps[::3]
        for (a, h), (b, k) in zip(steps, steps[1:]):
            strip(m, CROWN, line(a, h), line(b, k), outs)
            for t, end in ((0, 0), (self.crowned, -1)):
                side = self.way(t)
                look = np.array([side[1], 0, side[0]])
                look = look if look @ middle < 0 else -look
                quad(m, CROWN, point(self.c, h), line(a, h)[end], line(b, k)[end], point(self.c, k), look)
        last = line(*steps[-1])
        for a, b in zip(last, last[1:]):
            tri = np.array([[point(self.c, steps[-1][1]), a, b]])
            m.add(CROWN, tri if np.cross(a - tri[0, 0], b - tri[0, 0])[1] > 0 else tri[:, ::-1])
        if self.fine:
            foot = self.c + self.way(self.crowned / 2) * self.r * .2
            m.beam(FIN, point(foot, z + 7.8), point(foot, z + 12.5), .1, .1, (1, 0, 0))


def block(m, shape, top, fine):
    """A plain block with rows of windows on its outside."""
    ring = np.array(s.geometry.polygon.orient(shape).exterior.coords[:-1]) - ORIGIN
    m.prism(GREY, ring, FOOT, top, SOFFIT)
    if not fine:
        return
    for a, b in zip(ring, np.roll(ring, -1, axis=0)):
        size = np.linalg.norm(b - a)
        # A wall against a tower needs no windows.
        if size < 2 or s.Polygon(OUTLINE).buffer(-.3).contains(s.Point((a + b) / 2 + ORIGIN)):
            continue
        along = (b - a) / size
        look = np.array([along[1], 0, along[0]])
        count = max(1, int(size // 3.6))
        for k in range(count):
            mid = a + (b - a) * (k + .5) / count
            for z in np.arange(LOBBY, top - 2, FLOOR):
                rows = [[np.array([p[0], h, -p[1]]) + look * .05 for p in (mid - along * .8, mid + along * .8)] for h in (z + .5, z + 2.4)]
                quad(m, GLASS, *rows[0], *rows[1][::-1], look)


def model(fine):
    m = Model(MATERIALS)
    rest = s.Polygon(OUTLINE)
    for shape in (TALL, SMALL):
        tower = Tower(m, *shape, fine)
        tower.build()
        # The blocks reach a little way into the towers, which get narrower above them.
        front = [tower.c + tower.way(t) * (tower.r - 6) for t in np.linspace(0, 1, 9)]
        full = [tower.c + tower.way(t) * (tower.r + 1) for t in np.linspace(0, 1, 9)]
        rest = rest - (s.Polygon([*full, *tower.back[::-1]]) - s.Polygon([*front, *tower.back[::-1]]).buffer(-.5)).buffer(.01)
        rest = rest - s.Polygon([*front, *tower.back[::-1]]).buffer(-.4)
    parts = [p for p in s.get_parts(rest.buffer(-.3, join_style="mitre").buffer(.3, join_style="mitre").simplify(.05)) if p.area > 50]
    for part in parts:
        # The link lies west of the eastern wing. A cut at its east wall parts them where they touch. The southern wing goes
        # on where the front of the small tower ends.
        link, south = s.box(700, 300, 814, 421), s.box(700, 300, 791, 396.6)
        for piece, top in ((part & link - south, LOBBY + 12 * FLOOR + 1), (part & south, LOBBY + 6 * FLOOR), (part - link, LOBBY + 5 * FLOOR)):
            for p in s.get_parts(piece):
                if p.area > 50:
                    block(m, s.Polygon(p.exterior), top, fine)
    return m


here = Path(__file__)
model(True).save(here.with_suffix(".glb"))
model(False).save(here.with_name(here.stem + "-far.glb"))
