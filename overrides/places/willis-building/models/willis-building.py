"""The Willis Building, 51 Lime Street. Three curved shells that overlap like scales, each higher than the one in front.
OSM way/150335048 and its parts, from E533222 N181066, give the plan. The survey gives the roofs at 123.6, 96.2 and 65.8 m.
Cameras fitted to photos 04, 05 and 07 give the tops of the screens, the floors (4.17 m), the bays (1.5 m), the width of
the pale bands and the plant floors above 104 m. Photo 02 gives the pleats and the soffit over the entrance.
The foot in the south is a guess, made like the one in the north."""
from pathlib import Path

import numpy as np
import shapely as s
from scipy.interpolate import CubicSpline

from kit import Model

MATERIALS = {"glass": (0x5C7180, .2, .08), "glass:dark": (0x27323A, .2, .15), "glass:pleat": (0x7E97A2, .1, .1),
             "glass:green": (0x8DBDB4, 0, .2), "panel": (0x6B7178, .4, .5), "steel": (0xDDDFDD, .2, .4),
             "roof": (0x70767B, .1, .8), "joint": (0x1E252A, .2, .6)}
FLOOR, ZERO, BAY = 4.17, 3.9, 1.5
DEEP, SOFFIT = -4, 6.5
TOPS, ROOFS = (125.6, 97.8, 67.6), (123.6, 96.2, 65.8)  # The highest shell first
PLANT, FRAME = ZERO + 24*FLOOR, ZERO + 27*FLOOR         # Louvres begin here, and the open frame above them
PLEAT, TIP, BAND = .65, .78, 1.7                        # Depth of a pleat, where its edge lies in the bay, pale end

# The outline goes round anticlockwise, so outside is on the right. Lists are for the highest shell first.
WEST = [[(13.97, 20.66), (12.02, 11.23), (9.88, 3.45), (6.86, -5.06), (2.26, -14.87), (-2.88, -24.23)],
        [(-1.73, 30.19), (-2.18, 21.86), (-3.81, 14.4), (-5.38, 7.87), (-8.35, .14), (-11.67, -6.75), (-15.19, -12.99),
         (-21.51, -20.85)],
        [(-14.74, 34.15), (-14.13, 24.89), (-14.63, 20.7), (-15.29, 15.9), (-16.6, 10.86), (-18.51, 5.51),
         (-21.52, -.47), (-24.96, -5.9), (-28.69, -10.66), (-33.65, -15.31)]]
SOUTH = [[(-2.88, -24.23), (5.62, -23.16), (11.49, -22.04), (17.2, -20.54), (20.9, -18.37)],
         [(-21.51, -20.85), (-15.15, -21.76), (-9.49, -22.47), (-2.08, -22.57)],
         [(-33.65, -15.31), (-29.42, -17.18), (-24.8, -18.48), (-20.23, -19.43)]]
NORTH = [[(26.9, 4.6), (23.96, 9.43), (19.77, 14.87), (13.97, 20.66)],
         [(13.66, 19.54), (10.11, 22.86), (4.64, 26.84), (-1.73, 30.19)],
         [(-1.56, 28.72), (-5.67, 30.78), (-9.84, 32.45), (-14.74, 34.15)]]
EAST = [(20.9, -18.37), (23.17, -16.52), (25.52, -13.11), (27.23, -9.28), (27.98, -4.23), (27.83, 1.69), (26.9, 4.6)]


class Curve:
    """A smooth line through points, measured in metres from its start."""
    def __init__(self, points):
        p = np.asarray(points, float)
        t = np.append(0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1)))
        self.line = CubicSpline(t, p)
        q = self.line(np.linspace(0, t[-1], 400))
        self.far = np.append(0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1)))
        self.t, self.length = np.linspace(0, t[-1], 400), self.far[-1]

    def at(self, x, d=0):
        """Points x metres along, and d metres out."""
        t = np.interp(x, self.far, self.t)
        g = self.line(t, 1)
        g = g / np.linalg.norm(g, axis=-1, keepdims=True)
        return self.line(t) + np.stack([g[..., 1], -g[..., 0]], -1)*d

    def split(self, a, b, step):
        return np.linspace(a, b, max(1, round((b-a)/step)) + 1)


def flip(p, h):
    return [p[0], h, -p[1]]


class Tower(Model):
    def __init__(self, far):
        # From afar one colour stands for the panes, the joints and the blinds.
        super().__init__({**MATERIALS, "glass": (0x4F6270, .2, .08), "glass:pleat": (0x789493, .1, .1)} if far else MATERIALS)
        self.far = far

    def wall(self, name, p, q, z0, z1, d=0, a=0, b=1):
        """An upright face from p to q with outside on the right, pushed out by d. a and b cut it, as shares."""
        p, q = np.asarray(p, float), np.asarray(q, float)
        along = q - p
        out = np.array([along[1], -along[0]]) / np.linalg.norm(along)*d
        p, q = p + along*a + out, p + along*b + out
        c = [flip(p, z0), flip(q, z0), flip(q, z1), flip(p, z1)]
        self.add(name, [[c[0], c[1], c[2]], [c[0], c[2], c[3]]])

    def sheet(self, name, ring, z, down=False):
        for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(ring))):
            c = [flip(p, z) for p in list(s.geometry.polygon.orient(t).exterior.coords)[:3]]
            self.add(name, [c[::-1] if down else c])

    def strip(self, name, inner, outer, z, down=False):
        """A flat ribbon between two lines."""
        for a, b, c, d in zip(inner, outer, outer[1:], inner[1:]):
            q = [flip(p, z) for p in (a, b, c, d)]
            t = [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]
            self.add(name, [x[::-1] for x in t] if down else t)


def floors(lo, hi):
    return [z for z in ZERO + FLOOR*np.arange(1, 32) if lo + .3 < z < hi - .3]


def smooth(m, curve, a, b, lo, hi, rng, dark=None):
    """A smooth curved front: flush panes with a thin dark line at every floor and every bay."""
    xs = curve.split(a, b, 5 if m.far else BAY)
    p = curve.at(xs)
    for k, (q, r) in enumerate(zip(p, p[1:])):
        m.wall("glass", q, r, lo, hi)
        if dark:
            m.wall("glass:dark", q, r, dark, hi, .03)
        if m.far:
            continue
        w = np.linalg.norm(r - q)
        m.wall("joint", q, r, lo, hi, .06, 0, .1/w)
        rows = [lo, *floors(lo, hi), hi]
        for z, top in zip(rows, rows[1:]):
            if z > lo:
                m.wall("joint", q, r, z-.06, z+.06, .06)
            tint = rng.random()
            if tint < .2 and not (dark and top > dark):
                m.wall("glass:dark" if tint < .12 else "glass:pleat", q, r, z+.06, top-.06, .03, .1/w)


def screen(m, line, z0, z1, depth=.3):
    """The back and the top of a parapet."""
    outer, inner = line
    for p, q in zip(inner, inner[1:]):
        m.wall("panel", q, p, z0, z1)
    m.strip("steel", inner, outer, z1)


def pleats(m, curve, a, b, lo, hi, roof, north, rng, plant=False):
    """Sawtooth bays. A grey metal side looks east, glass looks west, and a pale strip covers the sharp edge."""
    xs = curve.split(a, b, BAY)
    root, line = curve.at(xs, -PLEAT), curve.at(xs)
    share = 1-TIP if north else TIP
    offices = min(hi, PLANT if plant else hi)
    rows = [lo, *floors(lo, offices), offices]
    for k in range(len(xs) - 1):
        p, q = root[k], root[k+1]
        tip = curve.at(xs[k] + (xs[k+1]-xs[k])*share)
        glass, metal = ((tip, q), (p, tip)) if north else ((p, tip), (tip, q))
        m.wall("panel", *metal, lo, hi)
        m.wall("glass:pleat", *glass, lo, offices)
        # The pale strip on the edge.
        t = (line[k+1]-line[k]) / np.linalg.norm(line[k+1]-line[k])
        out = np.array([t[1], -t[0]])
        c = [tip - t*.08 - out*.1, tip - t*.08 + out*.12, tip + t*.08 + out*.12, tip + t*.08 - out*.1]
        for x, y in ([(c[1], c[2])] if m.far else zip(c, c[1:])):
            m.wall("steel", x, y, lo, hi + .1)
        if plant:
            m.wall("panel" if not m.far else "glass:dark", *glass, PLANT, FRAME if not m.far else hi)
        if m.far:
            continue
        m.sheet("steel", c, hi + .1)
        for z in rows[1:-1]:
            m.wall("joint", *metal, z-.05, z+.05, .03)
        for z, top in zip(rows, rows[1:]):
            # The lower lights show green glass at the floor. Blinds hang at many heights.
            if z > lo:
                m.wall("joint", *glass, z-.06, z+.06, .05)
                m.wall("glass:green", *glass, z+.06, z+.5, .03)
                m.wall("joint", *glass, z+.5, z+.6, .05)
            r = rng.random()
            if r < .3:
                m.wall("glass:green", *glass, max(z+.6, top - rng.choice([1, 1.6, 2.4, 3.5])), top-.06, .03)
            elif r < .62:
                m.wall("glass:dark", *glass, z+.6, top-.06, .03)
        if plant:
            for z in PLANT, PLANT+FLOOR, PLANT+2*FLOOR:
                m.wall("joint", *glass, z-.06, z+.06, .05)
                if rng.random() < .75:
                    m.wall("joint", *glass, z+.7, z+FLOOR-.5, .05, .3, .75)
            for z in FRAME, FRAME+2.6, FRAME+5.2, hi-.35:
                m.wall("panel", *glass, z, z+.35)
                m.wall("panel", *reversed(glass), z, z+.35, .1)
            m.wall("panel", *reversed(metal), FRAME, hi, -.02)
        else:
            m.wall("panel", *reversed(glass), roof, hi, .05)
            m.wall("panel", *reversed(metal), roof, hi, .05)
    if plant and not m.far:                    # The plant room behind the open frame
        back = curve.at(xs, -PLEAT-1)
        for p, q in zip(back, back[1:]):
            m.wall("joint", p, q, FRAME-1, ROOFS[0])
        m.strip("roof", back, curve.at(xs, -.1), FRAME)
    # The underside.
    m.strip("panel", curve.at(xs, -3), line, lo, True)


def lobby(m, curve, a, b, doors=False):
    """The street floor: dark glass set back behind round columns."""
    xs = curve.split(a, b, 3)
    p = curve.at(xs, -2.4)
    for q, r in zip(p, p[1:]):
        w = np.linalg.norm(r-q)
        m.wall("glass:dark", q, r, DEEP, SOFFIT)
        if m.far:
            continue
        m.wall("joint", q, r, DEEP, 1.3, .06)
        m.wall("panel", q, r, DEEP, SOFFIT, .1, 0, .12/w)
        m.wall("panel", q, r, 3.7, 3.85, .1)
        if doors and b - a > 14 and np.linalg.norm(curve.at((a+b)/2 + 2, -2.4) - q) < 3:
            for x in .06, .46, .54, .94:       # Glass doors with tall steel handles, as in photo 02
                m.wall("steel" if .4 < x < .6 else "panel", q, r, .2, 3.7 if x in (.06, .94) else 2.8, .14, x-.02, x+.02)
    for x in a, b:                             # The ends of the recess
        m.wall("panel", curve.at(x, -2.4), curve.at(x, -.1), DEEP, SOFFIT)
        m.wall("panel", curve.at(x, -.1), curve.at(x, -2.4), DEEP, SOFFIT)
    if not m.far:
        for x in xs[1:-1:2]:
            c, n = curve.at(x, -.9), 10
            turn = [c + .42*np.array([np.cos(t), -np.sin(t)]) for t in np.arange(n+1)*2*np.pi/n]
            for q, r in zip(turn, turn[1:]):
                m.wall("joint", r, q, DEEP, SOFFIT)


def pier(m, curve, a, b, top, roof, wide=1.2):
    """A flat pale band at the end of a shell, down to the ground."""
    p, q, r, t = curve.at(a), curve.at(b), curve.at(b, -wide), curve.at(a, -wide)
    m.wall("steel", p, q, DEEP, top)
    m.wall("steel", q, r, DEEP, top)
    m.wall("steel", t, p, DEEP, top)
    m.wall("steel", r, t, DEEP if not m.far else roof, top)
    m.sheet("steel", [p, q, r, t], top)
    if not m.far:
        for z in floors(SOFFIT, top):
            m.wall("joint", p, q, z-.04, z+.04, .03)


def tower(far):
    m, rng = Tower(far), np.random.default_rng(51)
    west, south, north = ([Curve(p) for p in side] for side in (WEST, SOUTH, NORTH))
    east = Curve(EAST)
    for k in range(3):
        top, roof = TOPS[k], ROOFS[k]
        w, u, n = west[k], south[k], north[k]
        foot = ROOFS[k+1] - .5 if k < 2 else DEEP
        # The smooth front, with a slim metal edge at both ends.
        smooth(m, w, .35, w.length-.35, foot, top, rng)
        for a, b in ((0, .35), (w.length-.35, w.length)):
            m.wall("steel", w.at(a), w.at(b), DEEP, top)
        xs = w.split(0, w.length, 5 if far else BAY)
        screen(m, (w.at(xs), w.at(xs, -.3)), roof, top)
        # The blade that stands out beside the lower shell.
        for a, b in ((.35, 2.4), (w.length-2.4, w.length-.35)) if k < 2 else ():
            m.wall("panel", w.at(a), w.at(b), DEEP, foot)
        # The pleated ends. A dark gap separates each from the shell behind it.
        gap = 1.2
        pier(m, u, 0, BAND, top, roof)
        pier(m, n, n.length-BAND, n.length, top, roof)
        a, b = (BAND, u.length - (1.4 if k == 0 else gap)), (.1 if k == 0 else gap, n.length-BAND)
        pleats(m, u, *a, SOFFIT, top, roof, False, rng, k == 0)
        pleats(m, n, *b, SOFFIT, top, roof, True, rng, k == 0)
        lobby(m, u, *a)
        lobby(m, n, *b, k == 0)
        if k:
            m.wall("glass:dark", u.at(u.length-gap, -1), u.at(u.length, -1), DEEP, top)
            m.wall("glass:dark", n.at(0, -1), n.at(gap, -1), DEEP, top)
        else:
            pier(m, u, u.length-1.4, u.length, top, roof)
        edge = [*u.at(u.split(.3, u.length, 3), -.6 if far else -.8)]
        edge += [*east.at(east.split(0, east.length, 3), -.2)] if k == 0 else [*west[k-1].at(west[k-1].split(1.5, west[k-1].length-2, 4))[::-1]]
        edge += [*n.at(n.split(0, n.length-.3, 3), -.6 if far else -.8), *w.at(w.split(.8, w.length-.8, 3), -.1)]
        m.sheet("roof", s.Polygon(edge).buffer(0).exterior.coords[:-1], roof)
    smooth(m, east, 0, east.length, DEEP, 122.4, rng, PLANT + 1.5)
    xs = east.split(0, east.length, 5 if far else BAY)
    m.strip("roof", east.at(xs, -.4), east.at(xs), 122.4)
    for p, q in zip(east.at(xs, -.4), east.at(xs, -.4)[1:]):
        m.wall("panel", p, q, 122.4, ROOFS[0] + .8)
    return m


for far in (False, True):
    tower(far).save(Path(__file__).with_name("willis-building-far.glb" if far else "willis-building.glb"))
