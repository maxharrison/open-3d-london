"""The Bloomsbury hotel in Great Russell Street, built in 1930 to 1932 by Edwin Lutyens as a club of the YWCA: seven bays of
dark red brick with white windows, a stone doorway of two floors and steps on both sides of it.
OSM way/83393820 and its part of one floor, way/424507412, give the plan. The 1 m survey gives the roofs: the eaves at 48 m
above the sea, the flat roof at 51.7 m and the upper block at 54.1 m, with the ground at 26.2 m. The front was measured in two
straightened photos, one of all seven bays from the side and one of the doorway. OSM gives the length of the steps.
Not in any photo, so guessed and kept plain: the west side, the south front and the walls of the upper block."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

MATERIALS = {"brick": (0x8B6456, 0, .9), "white": (0xD9D7D0, 0, .7), "stone": (0xBBB3A2, 0, .85), "glass": (0x4C5A62, .3, .12),
             "tile": (0x5E5650, 0, .9), "roof": (0x928F88, 0, .95), "iron": (0x25272A, .2, .6)}
E0, N0 = 529918, 181465
p = lambda e, n: (529000 + e - E0, 181000 + n - N0)
NW, NE = np.array(p(896.54, 483.23)), np.array(p(921.28, 492.69))
FOOT, EAVES, ROOF, TOP, SHED = -3.5, 21.8, 25.5, 27.95, 4.8
BAY = 3.7
# Bottom and top of the rows of windows, and their width with the frame
ROWS = [(1.95, 6.05, 1.42), (9.2, 13.0, 1.36), (16.1, 18.1, 1.34), (19.0, 20.5, 1.34)]
LANDING, STEPS = 1.4, 12
LIFT = .25                                          # The pavement at the front over the level of the map


def v(q, h):
    return np.array([q[0], h, -q[1]])


def flat(m, name, shape, h, down=False):
    """A level face."""
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > .01:
            for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                c = [v(q, h) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                m.add(name, [c[::-1] if down else c])


def loft(m, name, low, y0, high, y1, top=None):
    """Slopes between two rings with the same number of corners, anticlockwise, with a flat top."""
    n = len(low)
    for k in range(n):
        a, b, c, d = v(low[k], y0), v(low[(k+1) % n], y0), v(high[(k+1) % n], y1), v(high[k], y1)
        m.add(name, [t for t in ([a, b, c], [a, c, d]) if np.linalg.norm(np.cross(t[1]-t[0], t[2]-t[0])) > 1e-6])
    if top:
        flat(m, top, s.Polygon(high), y1)


def shift(ring, d):
    """The ring with side k moved out by d[k]. It runs anticlockwise."""
    ring = np.array(ring, float)
    d = np.broadcast_to(d, len(ring))
    lines = []
    for k, (a, b) in enumerate(zip(ring, np.roll(ring, -1, axis=0))):
        t = (b-a)/np.linalg.norm(b-a)
        lines.append((a + np.array([t[1], -t[0]])*d[k], t))
    out = []
    for (a, t), (b, u) in zip(lines[-1:] + lines[:-1], lines):
        c = t[0]*u[1] - t[1]*u[0]
        out.append(tuple(b if abs(c) < 1e-3 else a + t*((b-a)[0]*u[1] - (b-a)[1]*u[0])/c))
    return out

X = (NE-NW)/np.linalg.norm(NE-NW)
Y = np.array([X[1], -X[0]])
at = lambda x, y: tuple(NW + X*x + Y*y)             # x runs east along the front, y runs south from it
# The tall part, anticlockwise from the west end of the front, and the part of one floor in its west side
TALL = [at(0, 0), at(0, 11.55), at(4.42, 11.5), at(4.42, 37), at(-.36, 37.1), at(-.36, 49.46), at(26.56, 49.46), at(26.49, 0)]
LOW = [at(.94, 11.55), at(.98, 37.1), at(4.4, 37), at(4.42, 11.5)]


def wall(m, a, b):
    """A wall between two corners of the outline, which runs anticlockwise."""
    t = np.array(b) - a
    return Front(m, a, b, np.array(a) + t/2 + np.array([-t[1], t[0]]))


def windows(w, name, h0, h1, spots, far, trim=True):
    """A brick wall from h0 to h1 with windows. spots has (middle, bottom, top, width)."""
    L = w.width
    if far:
        for c, lo, hi, wide in spots:
            if trim:
                w.relief("white", s.box(c-wide/2, lo, c+wide/2, hi), 0, .03, "none")
            w.relief("glass", s.box(c-wide/2+.16, lo+.16, c+wide/2-.16, hi-.16), 0, .05, "none")
        return
    holes = s.union_all([s.box(c-k/2, lo, c+k/2, hi) for c, lo, hi, k in spots])
    w.relief(name, s.box(0, h0, L, h1).difference(holes), -.25, 0, "holes")
    for c, lo, hi, k in spots:
        hole = s.box(c-k/2, lo, c+k/2, hi)
        w.window(hole, -.12 if trim else -.2, 3, max(2, round((hi-lo)/.52)), .05, .13 if trim else .08, wood="white", split=(lo+hi)/2)
        if trim:
            w.box("white", c-k/2-.1, c+k/2+.1, lo-.14, lo, -.1, .12, (4,))
            w.relief("white", s.Polygon([(c-.13, hi), (c+.13, hi), (c+.19, hi+.42), (c-.19, hi+.42)]), 0, .06)


def doorway(w, c, far):
    """The stone doorway, with a curved pediment, and the stone window above it. Sizes from the straightened photo."""
    q = lambda *xy: s.Polygon([(c+x, h) for x, h in xy])
    b = lambda x0, h0, x1, h1: s.box(c+x0, h0, c+x1, h1)
    arc = lambda half, h, rise: [(half*np.cos(t), h + rise*np.sin(t)) for t in np.linspace(0, np.pi, 4 if far else 11)]
    # The two piers and the carved band over the door.
    w.relief("stone", b(-1.9, FOOT, 1.9, 7.1).difference(b(-.85, LANDING, .85, 6.0)), 0, .35)
    w.relief("iron", b(-.85, LANDING, .85, 6.0), 0, .06, "none")
    w.relief("stone", q(*[(x, h) for x, h in arc(2.0, 7.9, 1.0)], (-2.0, 7.1), (2.0, 7.1)), 0, .3)
    # The stone window: a frame with a pediment between two posts.
    w.relief("stone", b(-1.55, 8.5, 1.55, 9.35), 0, .3)
    w.relief("stone", b(-1.1, 9.35, 1.1, 14.0).difference(b(-.62, 9.45, .62, 13.1)), 0, .22)
    w.relief("glass", b(-.62, 9.45, .62, 13.1), 0, .05, "none")
    w.relief("stone", q((-1.3, 14.0), (1.3, 14.0), (0, 14.75)), 0, .42)
    for k in (-1, 1):
        w.relief("stone", b(k*1.4-.14, 9.35, k*1.4+.14, 12.2), 0, .28)
    if far:
        return
    w.window(b(-.62, 9.45, .62, 13.1), .06, 3, 7, .05, .1, wood="white", split=11.3)
    # The rim of the curved pediment, the capitals and the carving.
    rim = q(*arc(2.12, 7.85, 1.2), (-2.12, 7.75), (2.12, 7.75)).difference(q(*arc(1.72, 7.85, .92), (-1.72, 7.6), (1.72, 7.6)))
    w.relief("stone", rim, .3, .62)
    for k in (-1, 1):
        w.box("stone", c+k*1.42-.58, c+k*1.42+.58, 7.0, 7.85, .3, .55)
        w.box("stone", c+k*1.42-.52, c+k*1.42+.52, 6.1, 6.45, .3, .45)
        w.relief("stone", b(k*1.38-.36, LANDING, k*1.38+.36, 6.1), .35, .42)
        w.bump("stone", c+k*1.4, 12.34, .15, .1, .15, 6)
        for j in range(3):
            w.bump("stone", c+k*(.35+.32*j), 7.75-.1*j, .2, .3, .16)
            w.bump("stone", c+k*(.3+.36*j), 6.62, .19, .35, .12)
    w.bump("stone", c, 8.1, .34, .3, .25, 6)
    w.bump("stone", c, 6.6, .3, .35, .16, 6)
    # The door: dark wood with a window over it.
    w.relief("glass", b(-.62, 4.35, .62, 5.75), .06, .08, "none")
    for x in (-.21, .21):
        w.relief("white", b(x-.025, 4.35, x+.025, 5.75), .08, .1, "none")
    w.relief("white", b(-.62, 5.03, .62, 5.08), .08, .1, "none")
    for k in (-1, 1):
        w.relief("glass", b(k*.38-.22, 2.3, k*.38+.22, 3.9), .06, .08, "none")


def steps(w, c, far):
    """The landing with a flight on each side, each of 12 steps. They stand on the pavement."""
    half, foot, deep = 2.05, 5.05, 2.25
    if far:
        w.relief("stone", s.Polygon([(c-foot, FOOT), (c+foot, FOOT), (c+foot, 0), (c+half, LANDING), (c-half, LANDING), (c-foot, 0)]), .02, deep)
    else:
        rise, tread = LANDING/STEPS, (foot-half)/STEPS
        ring = [(c-foot, FOOT), (c+foot, FOOT)]
        ring += [q for k in range(STEPS) for q in ((c+foot-k*tread, k*rise), (c+foot-k*tread, (k+1)*rise))]
        ring += [q for k in range(STEPS)[::-1] for q in ((c-foot+k*tread, (k+1)*rise), (c-foot+k*tread, k*rise))]
        w.relief("stone", s.Polygon(ring), .02, deep)
        w.relief("iron", s.Polygon([(c-1.1, FOOT), (c+1.1, FOOT), (c+1.1, .3), *[(c+1.1*np.cos(t), .3+.55*np.sin(t)) for t in np.linspace(0, np.pi, 9)], (c-1.1, .3)]), deep, deep+.01, "none")
    # The railing on the street side of the steps, and the ones before the basement.
    line = [(c-foot, .95), (c-half, LANDING+1.05), (c+half, LANDING+1.05), (c+foot, .95)]
    d = deep-.08
    for a, b in zip(line, line[1:]):
        if far:
            t = np.array([w.at(a[0], a[1]-.95, d), w.at(b[0], b[1]-.95, d), w.at(b[0], b[1], d), w.at(a[0], a[1], d)])
            m = [[t[0], t[1], t[2]], [t[0], t[2], t[3]]]
            w.m.add("iron", m)
            w.m.add("iron", [q[::-1] for q in m])
            continue
        for drop in (.03, .8):
            w.beam("iron", (a[0], a[1]-drop), (b[0], b[1]-drop), .07, .07, d)
        n = round((b[0]-a[0])/.52)
        for k in range(n+1):
            f = k/n
            x, h = a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f
            w.box("iron", x-.035, x+.035, h-1.0, h, d-.035, d+.035, (0, 1))
            if k < n:                                       # Rings in place of the curls
                e = (b[0]-a[0])/n
                u = [(x+e/2+.2*np.cos(t), h+(b[1]-a[1])/n/2-.42+.3*np.sin(t)) for t in np.linspace(0, 2*np.pi, 9)[:-1]]
                r = s.Polygon(u)
                w.relief("iron", r.difference(s.Polygon([(x+e/2+.13*np.cos(t), h+(b[1]-a[1])/n/2-.42+.22*np.sin(t)) for t in np.linspace(0, 2*np.pi, 9)[:-1]])), d, d+.02, "none")
    for a, b in ((0, 6.1), (w.width-6.1, w.width)):             # People reach the steps between these and the flights
        if far:
            w.box("iron", a, b, FOOT, 1.1, deep-.1, deep)
            continue
        w.box("stone", a, b, FOOT, .2, deep-.2, deep+.05)
        for h in (.35, 1.05):
            w.box("iron", a, b, h, h+.06, deep-.1, deep-.04)
        n = round((b-a)/.3)
        for k in range(n+1):
            x = a + (b-a)*k/n
            w.box("iron", x-.025, x+.025, .2, 1.25, deep-.095, deep-.045, (0, 1))
    for x in (0, 6.1, w.width-6.1, w.width):                                  # Their ends, back to the wall
        w.box("iron" if far else "stone", x-.06, x+.06, FOOT, 1.1 if far else .2, .02, deep-.1)
        if not far:
            for h in (.35, 1.05):
                w.box("iron", x-.03, x+.03, h, h+.06, .02, deep-.1)
            for k in range(1, 5):
                w.box("iron", x-.025, x+.025, .2, 1.25, .45*k-.025, .45*k+.025, (0, 1))


def roofs(m, far):
    """A steep tiled roof round a flat one, with the upper block on it and four dormers to the street."""
    loft(m, "tile", TALL, EAVES, shift(TALL, -3.4), ROOF, "roof")
    block = [at(14.4, 7.0), at(14.4, 43.0), at(26.5, 43.0), at(26.45, 7.0)]
    m.prism("brick", [at(22, 7.0), at(22, 43.0), at(26.5, 43.0), at(26.45, 7.0)], EAVES, ROOF)
    loft(m, "tile", block, ROOF-.1, shift(block, [-.7, -.7, 0, -.7]), TOP, "roof")
    m.prism("brick", [at(15.4, 21), at(15.4, 28.2), at(17, 28.2), at(17, 21)], TOP-.1, 29.6, "roof")
    front = wall(m, NE, NW)
    for x in (-9.2, -3.6, 3.6, 9.2):
        c = front.width/2 + x
        front.box("white", c-.85, c+.85, EAVES-.2, 24.0, -3.2, -.95, (0, 3))
        front.box("roof", c-1.0, c+1.0, 24.0, 24.15, -3.4, -.75, () if not far else (0,))
        if far:
            front.relief("glass", s.box(c-.5, 22.3, c+.5, 23.7), -.95, -.92, "none")
        else:
            front.window(s.box(c-.6, 22.2, c+.6, 23.8), -.94, 3, 3, .05, .1, wood="white")


def build(far=False):
    m = Model(MATERIALS)
    body = shift(TALL, 0 if far else -.24)
    m.prism("brick", body, FOOT, EAVES, "roof")
    m.prism("brick", LOW if far else shift(LOW, [-.24, 0, 0, 0]), FOOT, SHED, "roof")
    front = wall(m, NE, NW)
    mid = front.width/2
    spots = [(mid+k*BAY, lo, hi, wide) for lo, hi, wide in ROWS for k in range(-3, 4) if k or lo > 15]
    windows(front, "brick", FOOT, EAVES, spots, far)
    doorway(front, mid, far)
    steps(front, mid, far)
    if far:
        front.box("white", -.3, front.width+.3, 20.8, EAVES+.1, -.3, .5)
    else:
        front.cornice("white", -.25, front.width+.25, 20.75, EAVES+.1, .6)
        front.row("white", 0, front.width, .62, .26, 21.2, 21.42, .1, .42)
    # The other sides, plain: small windows in the rows of the front.
    n = len(TALL)
    for k in range(n):
        a, b = TALL[k], TALL[(k+1) % n]
        if k in (n-2, n-1):                                 # The front is done, and the east side stands against the next house
            if k == n-2 and not far:
                wall(m, a, b).relief("brick", s.box(0, FOOT, np.linalg.norm(np.subtract(a, b)), EAVES), 0, 0, "none")
            continue
        w = wall(m, a, b)
        c = max(0, round((w.width-1)/BAY))
        shed = k == 2
        spots = [(w.width*(i+.5)/c, lo, hi, 1.2) for lo, hi in ((2.4, 4.6), (6.2, 8.4), (9.8, 12.2), (13.4, 15.2), (16.3, 18.1), (19.0, 20.5))
                 for i in range(c) if not (shed and lo < SHED)]
        windows(w, "brick", FOOT, EAVES, spots, far, False)
        w.box("white", 0, w.width, EAVES-.3, EAVES+.1, -.05, .3, (0,) if far else ())
    w = wall(m, LOW[0], LOW[1])
    c = 6
    windows(w, "brick", FOOT, SHED, [(w.width*(i+.5)/c, .6, 3.9, 2.4) for i in range(c)], far, False)
    w.box("white", 0, w.width, SHED-.25, SHED+.15, -.2, .15)
    roofs(m, far)
    for parts in m.tris.values():
        for part in parts:
            part[..., 1] += LIFT
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "bloomsbury-hotel.glb")
    build(True).save(here / "bloomsbury-hotel-far.glb")
