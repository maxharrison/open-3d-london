"""Tate Modern from the outside, in two models: the old Bankside Power Station with its chimney, and the Blavatnik
Building of 2016 behind it.

Everything is drawn in the axes of the power station. x runs along the river to the east, y to the north, and heights
are metres above sea level. save() turns the finished triangles by 2.96 degrees onto the National Grid. Plan from OSM
way/24642569 and its parts, heights of roofs and slopes from the survey. The bands of the fronts are measured in the
photo from the north bank of October 2025 and in the one of the west front of 2017."""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

FOLDER = Path(__file__).parent
MIDDLE, TURN = np.array([532000., 180460.]), np.radians(-2.9553917)
ALONG = np.array([[np.cos(TURN), np.sin(TURN)], [-np.sin(TURN), np.cos(TURN)]])
COLOURS = {"brick": (0x74695e, 0, .9), "brick:red": (0x685049, 0, .9), "brick:lattice": (0x736b63, 0, .9),
           "brick:hole": (0x57504a, 0, .95), "glass": (0x4a555c, 0, .25),
           "panel": (0xa4b9b2, 0, .35), "ledge": (0xa9a397, 0, .8), "iron": (0x2b2c2e, 0, .6), "paving": (0x4d5055, 0, .9), "roof": (0x626264, 0, .9)}
FOOT = 0                            # 3 m below the lowest ground, which is the foot of the ramp

# The power station.
WEST, EAST, NORTH, SOUTH, STEP = -82.35, 82.1, 28.6, -45.0, -27.1
TOP, ROOF = 33.1, 32.3              # the crest of the brick walls, and the roof behind them
RED = 11.2                          # the red brick ends here
SILL, HEAD = 12.6, 27.4             # the tall windows
BAND = 27.3, 29.4                   # the ribbed band that crowns the plain parts
BEAM = (-82.4, 74.1, 3.0, 20.8)     # the glass storeys on the roof
BEAM_TOP, BEAM_MID = 41.8, 36.9
RIVER_GROUPS = (-66.8, -52.4, -38.0, 38.0, 52.4, 66.8)
WEST_GROUPS = (16.7, .95, -14.8)
CHIMNEY = (-6.3, 5.4, 20.8, 32.4)
CHIMNEY_TOP = 98.1                  # from the survey, and the photo agrees. That is 92 m above the ground.

# The Blavatnik Building. A square top stands over a base that is turned against it, so each side folds into two triangles.
BASE = [(-23.3, -44.9), (-44.0, -90.4), (-82.9, -72.3), (-75.5, -29.0)]
HIGH = [(-44.8, -45.0), (-44.8, -72.0), (-75.6, -72.0), (-75.5, -45.0)]
CROWN, GROUND = 70.4, 5.6
TERRACE = 61.0, 64.2                # the open gallery under the crown


class Tate(Model):
    def __init__(self):
        super().__init__(dict(COLOURS))  # a model draws only those that it uses, and each uses 8 at most

    def save(self, path, origin):
        for parts in self.tris.values():
            for k, t in enumerate(parts):
                grid = np.stack([t[..., 0], -t[..., 2]], -1) @ ALONG + MIDDLE - origin
                parts[k] = np.stack([grid[..., 0], t[..., 1], -grid[..., 1]], -1)
        super().save(path)

    def block(self, name, box, h0, h1, top=None):
        x0, x1, y0, y1 = box
        self.prism(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], h0, h1, top)

    def slab(self, name, ring, tops, thick=0., side=None):
        """A sloping floor with a height for each corner, going round anticlockwise. thick adds the sides and the underside."""
        p = [np.array([x, h, -y]) for (x, y), h in zip(ring, tops)]
        self.add(name, [[p[0], p[1], p[2]], [p[0], p[2], p[3]]])
        if thick:
            q = [c - [0, thick, 0] for c in p]
            self.add(side or name, [[q[0], q[2], q[1]], [q[0], q[3], q[2]]])
            for i in range(4):
                j = (i + 1) % 4
                self.add(side or name, [[q[i], q[j], p[j]], [q[i], p[j], p[i]]])


class Flat(Front):
    """A piece of a wall. The way from a to b has the outside on its right. Windows cut it, close() draws it."""
    def __init__(self, model, a, b, h0, h1, wall="brick", d=0.):
        a, b = np.asarray(a, float), np.asarray(b, float)
        w = b - a
        super().__init__(model, a, b, a + np.array([-w[1], w[0]]))
        self.h0, self.h1, self.wall, self.d, self.holes = h0, h1, wall, d, []

    def close(self):
        shape = s.box(0, self.h0, self.length, self.h1)
        self.relief(self.wall, shape.difference(s.union_all(self.holes)) if self.holes else shape, self.d, self.d, "none")

    def flat(self, name, x0, x1, h0, h1, d=.03):
        self.relief(name, s.box(x0, h0, x1, h1), self.d + d, self.d + d, "none")

    def window(self, x0, x1, h0, h1, deep=.4, bars=0, rows=0, bar=.07, glass="glass", side=None):
        """A hole with glass, upright bars and rails."""
        d = self.d - deep
        self.holes.append(s.box(x0, h0, x1, h1))
        self.relief(glass, s.box(x0, h0, x1, h1), d, d, "none")
        side = side or self.wall
        t = []
        for (p, q) in (((x0, h0), (x1, h0)), ((x1, h0), (x1, h1)), ((x1, h1), (x0, h1)), ((x0, h1), (x0, h0))):
            a, b, c, e = self.at(*q, d), self.at(*p, d), self.at(*p, self.d), self.at(*q, self.d)
            t += [[a, b, c], [a, c, e]]
        self.m.add(side, np.array(t)[:, ::-1] if self.flip else t)
        for k in range(1, bars + 1):
            c = x0 + (x1 - x0) * k / (bars + 1)
            self.box("iron", c - bar / 2, c + bar / 2, h0, h1, d, d + .06, (0, 1, 4))
        for k in range(1, rows + 1):
            c = h0 + (h1 - h0) * k / (rows + 1)
            self.flat("iron", x0, x1, c - bar / 2, c + bar / 2, .02 - deep)


def crest(f, x0, x1, h, pitch=1.3, far=False):
    """The coping of the walls with its small brick teeth."""
    f.box("ledge", x0, x1, h - .22, h, f.d - .5, f.d + .08, (0,))
    if far:
        return
    n = max(1, round((x1 - x0) / pitch))
    for k in range(n):
        c = x0 + (k + .5) * (x1 - x0) / n
        f.box("brick", c - .17, c + .17, h - .62, h + .2, f.d - .1, f.d + .3, (4,))


def tall_windows(f, c, far=False):
    """Five narrow windows between four brick fins that run up past them."""
    half = 3.15
    if far:
        for k in range(5):
            x = c - half + .1 + k * 1.31
            f.flat("glass", x, x + .86, SILL, HEAD, .06)
        return
    for k in range(5):
        x = c - half + k * 1.35
        f.window(x, x + .9, SILL, HEAD, .55, 0, 7)
    for k in range(4):
        x = c - half + 1.125 + k * 1.35
        f.box("brick", x - .2, x + .2, SILL - .5, HEAD + .9, 0, .42, (4,))
        f.box("brick", x - .13, x + .13, SILL - 1.0, SILL - .5, 0, .24, (1, 4))
        f.box("brick", x - .13, x + .13, HEAD + .9, HEAD + 1.25, 0, .25, (0, 4))


def plain_part(f, x0, x1, far=False):
    """The plain brick between the windows stands forward and ends in a ribbed band."""
    d = .36
    f.box("brick", x0, x1, RED, BAND[0], 0, d, (0, 1, 4))
    f.box("brick:red", x0, x1, FOOT, RED, 0, d + .05, (0, 4))
    f.box("ledge", x0 - .1, x1 + .1, BAND[1], BAND[1] + .16, 0, d + .3, (0, 4))
    f.box("brick", x0 - .05, x1 + .05, *BAND, 0, d + .12, (1, 4))
    if far:
        return
    n = max(3, round((x1 - x0) / .62))
    for k in range(n):
        c = x0 + (k + .5) * (x1 - x0) / n
        f.box("brick", c - .16, c + .16, BAND[0] + .1, BAND[1], d + .1, d + .28, (1, 4))


def big_front(m, a, b, groups, far=False, extra=()):
    """A front of the power station: groups are the middles of the tall windows, in metres from a."""
    f = Flat(m, a, b, FOOT, TOP)
    edges = [0, *(q for c in groups for q in (c - 3.4, c + 3.4)), f.length]
    for c in groups:
        tall_windows(f, c, far)
    for x0, x1 in zip(edges[::2], edges[1::2]):
        if x1 - x0 > .5:
            plain_part(f, x0, x1, far)
    for c in groups:
        f.box("brick:red", c - 3.4, c + 3.4, RED - .02, RED + .02, 0, .05, (0, 1, 3, 4, 5))
        f.flat("brick:red", c - 3.4, c + 3.4, FOOT, RED, .02)
    for x0, x1, h0, h1 in extra:
        f.flat("glass", x0, x1, h0, h1, .1)
        if not far:
            for k in range(6):
                x = x0 + (x1 - x0) * k / 5
                f.box("iron", x - .05, x + .05, h0, h1, .1, .16, (0, 4))
            f.box("iron", x0 - .1, x1 + .1, h1, h1 + .2, 0, .25, (4,))
    if not far:
        f.box("brick:red", 0, f.length, RED - .55, RED, 0, .46, (0, 4))
    crest(f, 0, f.length, TOP, far=far)
    f.close()
    return f


def beam(m, far=False):
    """The light beam: two storeys of pale glass on the roof, with some clear windows."""
    x0, x1, y0, y1 = BEAM
    m.block("panel", BEAM, ROOF - .3, BEAM_TOP, "roof")
    c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    clear = {2: [(4, 24, 37.4, 39.6), (32, 40, 37.4, 39.6), (92, 128, 38.2, 40.4), (100, 122, 33.6, 35.6), (58, 66, 33.6, 35.8)],
             0: [(20, 50, 37.6, 40.0), (90, 130, 37.6, 40.0)]}
    for i in range(4):
        f = Flat(m, c[i], c[(i + 1) % 4], ROOF, BEAM_TOP)
        for a, b, h0, h1 in clear.get(i, ()):
            f.flat("glass", a, b, h0, h1, .05)
        if far:
            f.flat("roof", 0, f.length, BEAM_MID - .1, BEAM_MID + .1, .07)
            continue
        n = round(f.length / 1.6)
        for k in range(n + 1):
            x = f.length * k / n
            f.box("roof", x - .05, x + .05, ROOF, BEAM_TOP, 0, .1, (0, 1, 4))
        f.box("roof", 0, f.length, BEAM_MID - .09, BEAM_MID + .09, 0, .12, (4,))
        f.box("ledge", -.1, f.length + .1, BEAM_TOP, BEAM_TOP + .25, -.4, .12, (0,))
        f.box("iron", 0, f.length, ROOF, ROOF + .75, 0, .06, (4,))


def chimney(m, far=False):
    """The square chimney. Slots run up the middle of each side, and its corners step back."""
    x0, x1, y0, y1 = CHIMNEY
    shaft = 91.4
    for q, e in ((x0, -1), (x1, 1)):
        # The shoulders that lean on it beside the glass storeys.
        a, b = sorted((q, q + e * 1.7))
        m.block("brick", (a, b, y0, 27.0), FOOT, 41.2)
        if not far:
            m.block("ledge", (a - .1 * (e < 0), b + .1 * (e > 0), y0, 27.1), 41.2, 41.45)
            f = Flat(m, *(((q + e * 1.7, y0), (q + e * 1.7, 27.0)) if e > 0 else ((q + e * 1.7, 27.0), (q + e * 1.7, y0))), 0, 1)
            for k in range(8):
                f.box("brick", .3 + k * .75, .6 + k * .75, 39.6, 41.2, 0, .18, (1, 4))
    ring = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if far:
        m.prism("brick", ring, FOOT, shaft)
        m.block("brick", (x0 + .35, x1 - .35, y0 + .35, y1 - .35), shaft, CHIMNEY_TOP, "iron")
        for i in range(4):
            f = Flat(m, ring[i], ring[(i + 1) % 4], 0, 1)
            f.flat("iron", f.length / 2 - .28, f.length / 2 + .28, 14, 95 if 0 else shaft, .06)
        f = Flat(m, ring[2], ring[3], 0, 1)
        f.flat("brick:red", 0, f.length, 4, RED, .08)
        return
    t = .32
    for i in range(4):
        a, b = np.array(ring[i]), np.array(ring[(i + 1) % 4])
        f = Flat(m, a, b, FOOT, shaft)
        c = f.length / 2
        # Three deep slots between brick ribs.
        for k in (-1, 0, 1):
            f.window(c + k * .95 - .27, c + k * .95 + .27, 13.2, shaft - .01, .45, glass="iron")
        for k in (-1.5, -.5, .5, 1.5):
            f.box("brick", c + k * .95 - .12, c + k * .95 + .12, 12.4, 94.0, 0, .2, (0, 4))
        # The corners stand back in two steps.
        for q0, q1 in ((0, 1.1), (f.length - 1.1, f.length)):
            f.relief("brick", s.box(q0, RED, q1, shaft), 0, 0, "none")
        for q0, q1, d in ((1.1, c - 1.9, .14), (c + 1.9, f.length - 1.1, .14)):
            f.box("brick", q0, q1, RED, shaft - 2.4, 0, d, (0, 4))
        f.close()
        g = Flat(m, a, b, FOOT, RED, "brick:red", .12)
        g.box("brick:red", 0, f.length, FOOT, RED, 0, .2, (0, 4))
        g.box("brick:red", -.1, f.length + .1, RED - .7, RED, 0, .32, (4,))
        # The cap, a little narrower, with a coping.
        u = (b - a) / np.linalg.norm(b - a)
        n = np.array([-u[1], u[0]])
        h = Flat(m, a + (u + n) * t, b - (u - n) * t, shaft, CHIMNEY_TOP)
        h.close()
        f.box("ledge", 0, f.length, shaft - .15, shaft, -t, .05, (0,))
        for k in (-1.5, -.5, .5, 1.5):
            h.box("brick", h.length / 2 + k * .95 - .12, h.length / 2 + k * .95 + .12, shaft, 94.6, 0, .3, (0, 4))
        for k in range(13):
            f.box("brick", .5 + k * .87, .85 + k * .87, shaft - 2.2, shaft - .15, 0, .22, (1, 4))
        h.box("ledge", -.12, h.length + .12, CHIMNEY_TOP - .3, CHIMNEY_TOP, -.6, .14, (0,))
    m.block("iron", (x0 + t, x1 - t, y0 + t, y1 - t), CHIMNEY_TOP - 1.6, CHIMNEY_TOP - 1.2)
    # The inside of the open top.
    for i in range(4):
        a, b = np.array(ring[i]), np.array(ring[(i + 1) % 4])
        u = (b - a) / np.linalg.norm(b - a)
        n = np.array([-u[1], u[0]])
        Flat(m, b - (u - n) * .9, a + (u + n) * .9, CHIMNEY_TOP - 1.3, CHIMNEY_TOP, "iron").close()


def entrances(m, far=False):
    """The two entrances beside the chimney: low doors under a wall, and bands of windows in the brick set back above."""
    for x0, x1 in ((-19.65, -6.3), (5.4, 18.4)):
        back = Flat(m, (x1, 24.5), (x0, 24.5), FOOT, ROOF - .1)
        g = Flat(m, (x1, 28.0), (x0, 28.0), 10.0, 18.4)
        for h0, h1 in ((19.0, 21.3), (26.3, 28.6)):
            if far:
                back.flat("glass", 1.8, back.length - .3, h0, h1, .06)
            else:
                back.window(1.8, back.length - .3, h0, h1, .5, 7, 0)
                back.box("ledge", 1.7, back.length - .2, h0 - .12, h0, 0, .12, (4,))
        if far:
            back.flat("glass", .3, back.length - .3, 6, 9.6, .06)
            m.block("brick", (x0, x1, 24.5, 28.0), 9.9, 18.4, "roof")
        else:
            back.window(.3, back.length - .3, 6.0, 9.7, .3, 8, 1, glass="glass")
            m.block("brick", (x0, x1, 24.5, 28.0), 9.9, 18.4, "roof")
            m.add("iron", [[[x0, 9.89, -24.5], [x1, 9.89, -28.0], [x1, 9.89, -24.5]], [[x0, 9.89, -24.5], [x0, 9.89, -28.0], [x1, 9.89, -28.0]]])
            g.box("iron", 0, g.length, 9.9, 11.6, 0, .25, (4,))
            g.box("ledge", 0, g.length, 18.4, 18.6, -.3, .06, (0,))
            for k in range(12):
                g.box("iron", k * g.length / 11 - .04, k * g.length / 11 + .04, 18.6, 19.6, -.15, -.07, (0, 1))
            g.box("iron", 0, g.length, 19.55, 19.65, -.16, -.06)
        back.close()
        # The survey rounds the ground off along the walls. This floor carries the paving on to the doors.
        m.slab("paving", [(x0, 24.4), (x1, 24.4), (x1, 30.4), (x0, 30.4)], [5.97] * 4, .5)


def ramp(m, far=False):
    """The ramp to the Turbine Hall lies in the ground of the map already. This adds its side walls and rails, the
    ground beside them, which the map rounds off, and the walkway that crosses it along the west front."""
    # Along the ramp, the height at its wall and at the outer edge of the strip, from the map a little farther away.
    north = [(-114.6, 4.62, 4.97), (-108, 5.05, 5.22), (-100, 5.6, 5.66), (-93, 5.92, 5.93), (-86.0, 6.03, 6.02)]
    south = [(-114.6, 4.62, 4.8), (-108, 4.98, 5.0), (-100, 5.36, 5.44), (-93, 5.7, 5.8), (-86.0, 5.95, 6.0)]
    for path, wall, edge, q in ((north, -5.75, .4, 1), (south, -24.95, -31.0, -1)):
        for (a, h, g), (b, k, l) in zip(path, path[1:]):
            c = [((a, wall), h), ((b, wall), k), ((b, edge), l), ((a, edge), g)][::q]
            m.slab("paving", [p for p, _z in c], [z for _p, z in c])
            f = Flat(m, *(((a, wall), (b, wall)) if q > 0 else ((b, wall), (a, wall))), 0, 1)
            x, y = (h, k) if q > 0 else (k, h)
            f.relief("ledge", s.Polygon([(0, FOOT), (f.length, FOOT), (f.length, y), (0, x)]), 0, 0, "none")
            rail(m, (a, wall), (b, wall), h, k, far)
        # Its west end and its outer side, where they stand a little out of the ground.
        a, h, g = path[0]
        c = [[a, FOOT, -wall], [a, FOOT, -edge], [a, g, -edge], [a, h, -wall]][::-q]
        m.add("paving", [[c[0], c[1], c[2]], [c[0], c[2], c[3]]])
        f = Flat(m, *(((path[-1][0], edge), (a, edge)) if q > 0 else ((a, edge), (path[-1][0], edge))), 0, 1)
        top = [(abs(p[0] - (path[-1][0] if q > 0 else a)), p[2]) for p in path]
        f.relief("paving", s.Polygon([(0, FOOT), (f.length, FOOT), *sorted(top, reverse=True)]), 0, 0, "none")
    m.slab("paving", [(-86.0, -31.0), (-82.3, -31.0), (-82.3, .4), (-86.0, .4)], [6.0, 6.0, 6.03, 6.03], .24, "ledge")
    rail(m, (-86.0, -24.95), (-86.0, -5.75), 6.0, 6.02, far)
    f = Flat(m, (-86.05, -5.75), (-86.05, -24.95), 0, 1)
    if not far:
        f.box("iron", 0, f.length, 5.45, 5.95, 0, .1, (4,))
    # The closed doors of the Turbine Hall under it.
    g = Flat(m, (WEST - .4, -6.2), (WEST - .4, -24.6), 0, 1)
    g.flat("glass", .3, g.length - .3, 2.9, 5.45, .08)
    if not far:
        for k in range(11):
            x = .3 + k * (g.length - .6) / 10
            g.box("iron", x - .06, x + .06, 2.9, 5.45, .08, .18, (0, 1, 4))


def rail(m, a, b, h, k, far):
    a, b = np.array(a, float), np.array(b, float)
    way = (b - a) / np.linalg.norm(b - a)
    n = np.array([-way[1], way[0]]) * .06
    if far:
        c = [(*(a - n), h), (*(b - n), k), (*(b + n), k), (*(a + n), h)]
        m.hexa("iron", [(x, z - .4, -y) for x, y, z in c] + [(x, z + 1.1, -y) for x, y, z in c])
        return
    length = np.linalg.norm(b - a)
    for up in (.12, 1.05):
        m.beam("iron", [a[0], h + up, -a[1]], [b[0], k + up, -b[1]], .1, .08, [n[0] / .06, 0, -n[1] / .06])
    count = round(length / .55)
    for i in range(count + 1):
        p, z = a + way * length * i / count, h + (k - h) * i / count
        m.block("iron", (p[0] - .05, p[0] + .05, p[1] - .05, p[1] + .05), z, z + 1.05)


def station(far=False):
    m = Tate()
    cafe = 29.0 - WEST_GROUPS[1]
    big_front(m, (WEST, 28.9), (WEST, STEP), [28.9 - y for y in WEST_GROUPS], far, [(28.9 - 1.0 - 3.1, 28.9 - 1.0 + 3.1, 5.6, 9.4), (28.9 - 16.7 - 3.1, 28.9 - 16.7 + 3.1, 5.6, 9.4)])
    big_front(m, (-19.65, NORTH), (WEST, NORTH), [-19.65 - x for x in reversed(RIVER_GROUPS[:3])], far)
    big_front(m, (EAST, NORTH), (18.4, NORTH), [EAST - x for x in reversed(RIVER_GROUPS[3:])], far)
    for x in (-19.65, 18.4):
        a, b = ((x, 24.5), (x, NORTH + .3)) if x < 0 else ((x, NORTH + .3), (x, 24.5))
        f = Flat(m, a, b, FOOT, TOP)
        f.close()
        crest(f, 0, f.length, TOP, far=far)
        f.box("brick", 0, f.length, *BAND, 0, .15, (4,))
        f.flat("brick:red", 0, f.length, FOOT, RED, .02)
    # The south front of the old building: buff brick with a row of wide windows high up, and doors for deliveries.
    f = Flat(m, (-2.2, SOUTH), (50.3, SOUTH), FOOT, TOP)
    for k in range(8):
        x = 1.6 + k * 6.3
        if far:
            f.flat("glass", x, x + 5.2, 25.4, 27.2, .06)
        else:
            f.window(x, x + 5.2, 25.4, 27.2, .4, 5, 1)
            f.box("ledge", x - .1, x + 5.3, 25.2, 25.4, 0, .15, (4,))
        if k < 5:
            f.flat("iron", x, x + 4.2, 5.4, 10.2, .05)
            if not far:
                f.box("brick", x - .9, x - .3, 4, 11.4, 0, .55, (0, 4))
    f.box("brick", 0, f.length, 28.0, 29.6, 0, .25, (4,))
    if not far:
        for k in range(80):
            f.box("brick", .2 + k * .655, .5 + k * .655, 28.0, 29.6, .24, .42, (1, 4))
    crest(f, 0, f.length, TOP, far=far)
    f.close()
    f = Flat(m, (WEST, STEP), (-75.5, STEP), FOOT, TOP)
    f.flat("brick:red", 0, f.length, FOOT, RED, .02)
    f.close()
    crest(f, 0, f.length, TOP, far=far)
    # The walls over the substation and at the east end, with one group of tall windows for the Turbine Hall.
    for a, b, top in (((50.3, SOUTH), (50.3, STEP), TOP), ((50.3, STEP), (EAST, STEP), 31.0), ((EAST, STEP), (EAST, -19.6), 31.0),
                      ((EAST, -19.6), (74.0, -19.6), 31.0), ((74.0, 20.7), (EAST, 20.7), TOP), ((EAST, 20.7), (EAST, NORTH), TOP)):
        f = Flat(m, a, b, FOOT, top)
        f.flat("brick:red", 0, f.length, FOOT, RED, .02)
        f.close()
        crest(f, 0, f.length, top, far=far)
    f = Flat(m, (74.0, -19.6), (74.0, 20.7), FOOT, TOP)
    tall_windows(f, 7.2, far)
    f.close()
    crest(f, 0, f.length, TOP, far=far)
    f = Flat(m, (EAST, -19.6), (EAST, 20.7), FOOT, 12.6, "brick:red")
    for x in (6, 18, 30):
        f.flat("iron", x, x + 4, 4.6, 8.4, .05)
    f.close()
    crest(f, 0, f.length, 12.6, far=far)
    # The roofs: brown gravel at the level of the survey, and the long glass roof of the Turbine Hall.
    m.block("roof", (WEST + .3, 74.0, STEP, NORTH - .3), 30.6, ROOF)
    m.block("roof", (74.0, EAST - .3, 20.7, NORTH - .3), 30.6, ROOF)
    m.block("roof", (74.0, EAST - .3, STEP + .3, -19.9), 28.0, 30.3)
    m.block("roof", (-75.5, 50.0, SOUTH + .3, STEP), 30.6, ROOF)
    m.block("roof", (73.9, EAST - .3, -19.6, 20.7), 10.0, 12.1)
    m.block("roof", (-75, 66, -19.6, -8.6), ROOF, 33.0)
    for y0, y1, q in ((-19.0, -14.1, 1), (-14.1, -9.2, -1)):
        lo, hi = ((33.0, 34.2) if q > 0 else (34.2, 33.0))
        m.add("glass", [[[-74, lo, -y0], [65, lo, -y0], [65, hi, -y1]], [[-74, lo, -y0], [65, hi, -y1], [-74, hi, -y1]]])
        if not far:
            for x in np.arange(-74, 66, 3.475):
                m.beam("roof", [x, lo + .03, -y0], [x, hi + .03, -y1], .16, .12, [0, 1, 0])
    for x, q in ((-74, 1), (65, -1)):
        m.add("roof", [[[x, 33.0, 9.2], [x, 33.0, 19.0], [x, 34.2, 14.1]][::-q]])
    if not far:
        for x0, x1, y0, y1, h in ((-30, -6, -42, -33, 34.2), (8, 22, -41, -32, 33.8), (28, 44, -40, -34, 33.6)):
            m.block("roof", (x0, x1, y0, y1), ROOF, h)
    beam(m, far)
    chimney(m, far)
    entrances(m, far)
    ramp(m, far)
    return m


class Facet:
    """A folded side of the Blavatnik Building: a triangle in space, seen from outside anticlockwise."""
    def __init__(self, m, a, b, c):
        self.m, self.p = m, [np.array([x, h, -y]) for (x, y), h in (a, b, c)]
        n = np.cross(self.p[1] - self.p[0], self.p[2] - self.p[0])
        self.n = n / np.linalg.norm(n)
        u = np.cross([0, 1., 0], self.n)
        self.u = u / np.linalg.norm(u)
        self.v = np.cross(self.n, self.u)
        self.o = self.p[0]
        self.shape = s.Polygon([((q - self.o) @ self.u, (q - self.o) @ self.v) for q in self.p])

    def up(self, h):
        """How far up the slope a height is."""
        return (h - self.o[1]) / self.v[1]

    def at(self, q, d):
        q = np.asarray(q, float)
        return self.o + q[..., :1] * self.u + q[..., 1:] * self.v + self.n * d

    def draw(self, name, shape, d):
        for p in s.get_parts(shape):
            if p.geom_type == "Polygon" and p.area > 1e-3:
                t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(p))]
                self.m.add(name, self.at(np.array(t), d))

    def band(self, h0, h1, span=(0, 1)):
        """The part of the triangle between two heights. span cuts it down, as shares of its width there."""
        y0, y1 = self.up(h0), self.up(h1)
        part = self.shape.intersection(s.box(-200, y0, 200, y1))
        if part.is_empty or part.geom_type != "Polygon":
            return None
        if span == (0, 1):
            return part
        x0, _, x1, _ = part.bounds
        return part.intersection(s.box(x0 + (x1 - x0) * span[0], y0, x0 + (x1 - x0) * span[1], y1))


# The slits: bottom, top, whether they shine as windows, and for each side and its two triangles where they run.
# Sides go round from the east: 0 east, 1 south, 2 west, 3 north. "low" is the triangle that stands on the ground.
ALL = {(k, part): (0, 1) for k in range(4) for part in ("low", "high")}
RINGS = [(56.6, 57.4, ALL), (33.9, 35.9, ALL), (24.8, 26.2, {(0, "low"): (0, .9), (0, "high"): (0, 1), (1, "low"): (0, 1), (1, "high"): (0, 1), (2, "low"): (.9, 1)}),
         (11.4, 14.4, {(0, "low"): (0, .86), (0, "high"): (0, 1), (1, "low"): (0, 1), (1, "high"): (0, 1)})]
SLITS = [(51.6, 52.3, {(0, "low"): (0, .72), (1, "high"): (.55, 1), (2, "low"): (0, .5), (3, "low"): (0, 1), (3, "high"): (0, 1)}), (47.4, 48.1, {(0, "low"): (0, .86), (2, "high"): (.1, .8), (3, "low"): (0, 1), (3, "high"): (.4, 1)}),
         (42.2, 43.0, {(0, "low"): (0, .75), (0, "high"): (0, 1), (1, "low"): (0, 1), (1, "high"): (.7, 1), (2, "low"): (.1, .7)}),
         (39.0, 39.8, {(1, "high"): (.1, .4), (2, "high"): (.2, 1)}), (29.4, 30.2, {(1, "low"): (.1, .75), (1, "high"): (.3, 1)}),
         (20.0, 21.2, {(1, "low"): (.05, 1), (0, "high"): (0, .5), (2, "low"): (.94, 1)}), (17.0, 17.7, {(1, "low"): (.25, .8)})]


def lattice(m, skin, at, flip=False):
    """The open brickwork: every other brick is left out. Drawn larger than it is, or it would flicker from a distance."""
    x0, y0, x1, y1 = skin.bounds
    skin = skin.buffer(-.45)
    s.prepare(skin)
    row = np.arange(int((y1 - y0) / .66))
    col = np.arange(int((x1 - x0) / 1.15))
    x, y = np.meshgrid(col, row)
    x, y = (x0 + .4 + x * 1.15 + (y % 2) * .575).ravel(), (y0 + .4 + y * .66).ravel()
    keep = s.contains_xy(skin, x, y)
    x, y = x[keep], y[keep]
    a, b, c, d = (np.stack([x + p * .26, y + q * .13], 1) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)))
    a, b, c, d = (at(q, .03) for q in (a, b, c, d))
    v = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    m.add("brick:hole", v[:, ::-1] if flip else v)


def blavatnik(far=False):
    m = Tate()
    facets = {}
    for k in range(4):
        # Side k stands on the ground from base k to base k+1, and comes to a point at the corner of the top over base k.
        a, b = BASE[k], BASE[(k + 1) % 4]
        t, u = HIGH[k], HIGH[(k + 1) % 4]
        facets[k, "low"] = Facet(m, (b, GROUND), (a, GROUND), (t, CROWN))
        facets[k, "high"] = Facet(m, (b, GROUND), (t, CROWN), (u, CROWN))
    for key, f in facets.items():
        holes = []
        gallery = f.band(*TERRACE)
        if gallery is not None:
            if far:
                f.draw("glass", gallery, .06)
                f.draw("ledge", f.band(TERRACE[0] - .4, TERRACE[0]), .06)
                x0, y0, x1, y1 = gallery.bounds
                for x in np.arange(x0 + 2.3, x1, 4.6):
                    f.draw("ledge", s.box(x - .4, y0, x + .4, y1).intersection(gallery), .1)
            else:
                holes.append(gallery)
        for h0, h1, where in RINGS + SLITS:
            if key not in where:
                continue
            part = f.band(h0, h1, where[key])
            if part is None or part.is_empty:
                continue
            if far:
                f.draw("glass", part, .06)
                continue
            holes.append(part)
            f.draw("glass", part.buffer(.5, join_style="mitre").intersection(s.box(-200, part.bounds[1], 200, part.bounds[3])), -.42)
            x0, y0, x1, y1 = part.bounds
            # The pale ledges under and over the slit.
            for y, tall, out in ((y1, .26, .16), (y0 - .12, .12, .1)):
                edge = f.shape.buffer(.12).intersection(s.box(x0 - .1, y, x1 + .1, y + tall))
                f.draw("ledge", edge, out)
                line = np.array([(edge.bounds[0], y), (edge.bounds[2], y)])
                a, b, c, d = f.at(line[0], -.42), f.at(line[1], -.42), f.at(line[1], out), f.at(line[0], out)
                m.add("ledge", [[a, b, c], [a, c, d]] if y > y0 else [[a + (d - a), a, b], [d, b, c]])
                if y < y0:
                    a, b, c, d = (f.at(q + [0, tall], e) for q, e in ((line[0], out), (line[1], out), (line[1], -.42), (line[0], -.42)))
                    m.add("ledge", [[a, b, c], [a, c, d]])
            if h1 - h0 > 1.2:
                for x in np.arange(x0 + 1.6, x1 - .5, 2.4):
                    f.draw("ledge", s.box(x - .07, y0, x + .07, y1).intersection(part), -.36)
        skin = f.shape.difference(s.union_all(holes)) if holes else f.shape
        f.draw("brick:lattice", skin, 0)
        if not far:
            lattice(m, skin, f.at)
    # The ground floor of glass on the plaza, and doors on the other sides.
    e, w = facets[0, "low"], facets[2, "low"]
    x0, x1 = e.shape.bounds[0], e.shape.bounds[2]
    for f, spans in ((e, [(.12, .8)]), (facets[1, "low"], [(.35, .62)]), (w, [(.2, .42), (.62, .75)])):
        x0, x1 = f.shape.bounds[0], f.shape.bounds[2]
        for p, q in spans:
            part = s.box(x0 + (x1 - x0) * p, f.up(5.7), x0 + (x1 - x0) * q, f.up(9.3)).intersection(f.shape)
            f.draw("glass" if f is e else "iron", part, .05)
            if not far:
                f.draw("ledge", s.box(part.bounds[0], part.bounds[3], part.bounds[2], part.bounds[3] + .25), .1)
                for x in np.arange(part.bounds[0], part.bounds[2] + .1, 1.75):
                    f.draw("iron", s.box(x - .06, part.bounds[1], x + .06, part.bounds[3]), .08)
    # The two tall upright windows of the west side.
    f = facets[2, "low"]
    for share, h0, h1 in ((.09, 14, 23.5), (.62, 13, 31.5)):
        x0, x1 = f.shape.bounds[0], f.shape.bounds[2]
        x = x0 + (x1 - x0) * share
        f.draw("glass", s.box(x - .55, f.up(h0), x + .55, f.up(h1)).intersection(f.shape), .05)
        if not far:
            f.draw("ledge", s.box(x - .72, f.up(h0), x - .55, f.up(h1)).intersection(f.shape), .1)
            f.draw("ledge", s.box(x + .55, f.up(h0), x + .72, f.up(h1)).intersection(f.shape), .1)
    # Two walls of the same brick join it to the power station: one on the plaza with a tall slit and the south entrance,
    # and the corner in the west. The building leans away from both as it rises.
    f = Flat(m, (-33.0, SOUTH), (-2.2, SOUTH), FOOT, TOP, "brick:lattice")
    if far:
        f.flat("glass", 14.1, 15.2, 14.0, 31.0, .06)
        f.flat("glass", 10.0, 22.9, 5.4, 9.2, .06)
        f.flat("iron", 23.5, 30.5, 5.4, 10.0, .06)
    else:
        f.window(14.1, 15.2, 14.0, 31.0, .5, 0, 5, side="ledge")
        f.window(10.0, 22.9, 5.0, 9.2, .8, 8, 0, side="ledge")
        f.window(23.5, 30.5, 5.0, 10.0, .4, 11, 0, glass="iron")
    g = Flat(m, (-75.5, STEP), (-75.5, -37.5), FOOT, TOP, "brick:lattice")
    for w in (f, g):
        w.close()
        if not far:
            skin = s.box(0, 5.6, w.length, TOP - .3).difference(s.union_all(w.holes))
            lattice(m, skin, w.map, w.flip)
            w.box("ledge", 0, w.length, TOP - .25, TOP, -.4, .06, (0,))
    # The walls go straight down below the ground.
    ring = BASE[::-1]
    ring = np.asarray(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)
    for a, b in zip(ring, ring[1:]):
        Flat(m, a, b, FOOT, GROUND, "brick:lattice").close()
    m.prism("roof", HIGH, CROWN - .9, CROWN - .5 if not far else CROWN)
    if far:
        return m
    # The rim of the crown, the terrace with its piers, and the glass of the rooms behind it.
    top = np.asarray(s.geometry.polygon.orient(s.Polygon(HIGH)).exterior.coords)
    for a, b in zip(top, top[1:]):
        f = Flat(m, a, b, 0, 1)
        f.box("ledge", 0, f.length, CROWN - .5, CROWN + .02, -.5, 0, (0, 2))
    def section(h):
        """The outline of the building at a height."""
        k = (h - GROUND) / (CROWN - GROUND)
        pts = []
        for i in range(4):
            a, t, before = np.array(BASE[i]), np.array(HIGH[i]), np.array(HIGH[i - 1])
            pts += [a + (before - a) * k, a + (t - a) * k]
        return s.geometry.polygon.orient(s.Polygon(pts))
    floor, ceiling = section(TERRACE[0]), section(TERRACE[1])
    rooms = s.box(-75.6 + 3.2, -72 + 3.2, -44.8 - 3.2, -45 - 3.2)
    m.prism("ledge", np.asarray(floor.buffer(-.35).exterior.coords)[:-1], TERRACE[0] - 1.6, TERRACE[0] - 1.2, "roof")
    c = np.asarray(ceiling.exterior.coords)[:-1]
    for t in s.get_parts(s.constrained_delaunay_triangles(ceiling)):
        q = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
        m.add("ledge", [[[x, TERRACE[1], -y] for x, y in q[::-1]]])
    m.prism("glass", np.asarray(rooms.exterior.coords)[:-1], TERRACE[0] - 1.3, TERRACE[1])
    inner = np.asarray(floor.exterior.coords)
    for a, b in zip(inner, inner[1:]):
        f = Flat(m, b, a, TERRACE[0] - 1.3, TERRACE[0], "brick:lattice", -.4)
        f.d = .0
        n = max(1, round(f.length / 4.6))
        g = Flat(m, a, b, 0, 1)
        for i in range(n):
            x = g.length * (i + .5) / n
            g.box("ledge", x - .32, x + .32, TERRACE[0], TERRACE[1], -.85, -.25, (0, 1))
        g.box("ledge", 0, g.length, TERRACE[0] - .02, TERRACE[0] + .1, -.4, .06, (0,))
        g.box("brick:lattice", 0, g.length, TERRACE[0] - 1.3, TERRACE[0], -.4, -.2, (0, 1, 2, 3, 5))
    return m


station().save(FOLDER / "tate-modern.glb", (532000, 180455))
station(True).save(FOLDER / "tate-modern-far.glb", (532000, 180455))
blavatnik().save(FOLDER / "blavatnik-building.glb", (531940, 180400))
blavatnik(True).save(FOLDER / "blavatnik-building-far.glb", (531940, 180400))
