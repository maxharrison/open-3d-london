"""CityPoint, a glass tower with one round end, between two low wings. Steel ribs run up it and lean out to a ring.

OSM way/499964223 and its three parts give the plan, and way/628998296 the glass hood over the way in. The survey gives
the roof of the tower, 124 m at the sides and 126 m in the middle, the ring at 121.5 m, and the curved roofs of the wings.
Photos 03, 06 and 07 give the ribs and the bays, 02 the north end and the open corner of the west wing, 04 the glass slope on
the west side and 07 the arch. The survey and the photos show no blade on the top.
u runs across the tower to the east and v along it to the north, 18.72 degrees off the grid."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model

MATERIALS = {"glass": (0x64948E, .4, .1), "glass:dark": (0x2F4C4E, .4, .1), "glass:pale": (0xA9C0BC, .1, .2),
             "band": (0x8FAAA3, .2, .35), "steel": (0xD2D2D0, .2, .4), "louvre": (0x91857D, .1, .7),
             "roof": (0x837D76, .1, .8), "dark": (0x3A3E40, .2, .6)}
G, D, P, BAND, STEEL, LOUVRE, ROOF, DARK = MATERIALS
FLOOR, FOOT, EDGE = 3.55, -3, 124.25          # 35 floors, and the edge of the roof
WEST, EAST, NORTH, BEND, R = -6.0, 18.0, 46.0, -14.9, 12.0
BAY, RING = 5.2, (4.6, 121.5)                 # The distance of the ribs, and the ring as (out, height)
RIBS = [BEND + BAY*k for k in range(12)]
# The wings: (u, height) of their roofs, from the tower outwards. The first part is a slope of glass.
SLOPE_E = [(18, 46.5), (20, 42), (22, 38.9), (24, 36.5), (27, 33.3), (30, 31)]
ROOF_E = [(30, 31), (34, 29.2), (38, 27.2), (44.2, 25.4)]
SLOPE_W = [(-6, 46.5), (-8, 42.7), (-10.5, 38.7), (-13, 35.2), (-16, 31.6)]
ROOF_W = [(-16, 31.6), (-20, 30.2), (-24, 28), (-27, 25.9), (-32.5, 25.2)]
ROOF_S = [(10.8, 26), (4, 26.2), (-6, 29.4), (-12, 31), (-16, 31.6)]
SOUTH_END, TERRACE = -6, 37                   # Where the west slope starts, and where the low north corner starts
EAST_WING = [(17.82, -13.79), (23.7, -12.16), (30.65, -9.6), (38.01, -6), (42.01, -2.7), (43.99, -2.71), (43.99, 40.77),
             (35.66, 43.19), (26.36, 45.16), (18, 45.19)]
WEST_WING = [(-32.4, -47.98), (-32.28, -54.44), (-31.06, -54.44), (-27.84, -56.26), (-22.86, -58.19), (-15.2, -59.81),
             (9.72, -59.38), (10.42, -32.89), (10.68, -25.76), (-6, -14), (-6, 45.6), (-14.71, 45.56), (-23.9, 43.07), (-29.18, 41.23),
             (-32.14, 41.22)]


def quad(m, name, a, b, c, d):
    m.add(name, [[a, b, c], [a, c, d]])


def at(p, z):
    return np.array([p[0], z, -p[1]])


def face(m, name, a, b, z0, z1, out=0, tops=None):
    """An upright face from a to b, with the building on the left hand. tops gives a height for each end."""
    a, b = np.array(a, float), np.array(b, float)
    if out:
        w = b - a
        n = np.array([w[1], -w[0]])/np.hypot(*w)*out
        a, b = a+n, b+n
    t0, t1 = tops or (z1, z1)
    m.add(name, [[at(a, z0), at(b, z0), at(b, t1)], [at(a, z0), at(b, t1), at(a, t0)]])


def tube(m, name, path, r, n=6):
    """A round bar along (x, up, south) points."""
    path = [np.array(p, float) for p in path]
    rings = []
    for i, p in enumerate(path):
        way = path[min(i+1, len(path)-1)] - path[max(i-1, 0)]
        way /= np.linalg.norm(way)
        side = np.cross(way, [0, 1, 0] if abs(way[1]) < .9 else [way[2], 0, -way[0]] if np.hypot(way[0], way[2]) > .02 else [1, 0, 0])
        side /= np.linalg.norm(side)
        up = np.cross(side, way)
        rings.append([p + r*(np.cos(t)*side + np.sin(t)*up) for t in np.arange(n)*2*np.pi/n])
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i+1) % n
            tri = np.array([[a[i], a[j], b[j]], [a[i], b[j], b[i]]])
            middle = (sum(a)+sum(b))/(2*n)
            out = np.cross(tri[0][1]-tri[0][0], tri[0][2]-tri[0][0])
            m.add(name, tri if np.dot(out, tri[0].mean(0)-middle) > 0 else tri[:, ::-1])


def flare(p, out, z0):
    """The way of a rib from z0 up the wall and out to the ring."""
    return [at(np.array(p) + np.array(out)*d, z) for d, z in ((.4, z0), (.4, 106), (.6, 110), (1.2, 113.5), (2.3, 117), (3.4, 119.4), RING)]


def round_end(n):
    """Points on the round south end, from west to east."""
    t = np.radians(np.linspace(180, 360, n+1))
    return [((WEST+EAST)/2 + R*np.cos(q), BEND + R*np.sin(q)) for q in t]


def ribs():
    """Every rib as (point on the wall, direction out, side)."""
    middle = np.array([(WEST+EAST)/2, BEND])
    result = [((WEST, v), (-1, 0), "west") for v in RIBS[::-1]]
    result += [(p, tuple((np.array(p)-middle)/R), "south") for p in round_end(8)[1:-1]]
    return result + [((EAST, v), (1, 0), "east") for v in RIBS]


def low(p, side):
    """The height where the wall of the tower comes out of the wings."""
    if side == "east":
        return FOOT if p[1] < -13 else 30
    if side == "west":
        return 28
    return FOOT if p[0] > 10.7 else 25.5


def bays():
    """The bays of the tower between the ribs, each as a list of points on the wall, with its lowest height."""
    result = []
    for v0, v1 in zip([NORTH-1.6, *RIBS[:0:-1]], RIBS[::-1]):
        result.append(([(WEST, v0), (WEST, v1)], 28 if v0 < TERRACE else 19, "west"))
    p = round_end(24)
    for k in range(8):
        part = p[3*k:3*k+4]
        result.append((part, FOOT if part[1][0] > 10.7 else 25.5, "south"))
    for v0, v1 in zip(RIBS, [*RIBS[1:], NORTH-1.6]):
        result.append(([(EAST, v0), (EAST, v1)], 30 if v0 > -10 else FOOT, "east"))
    return result


def split(points, n):
    """Points at equal distances along a line of points."""
    line = s.LineString(points)
    return [line.interpolate(k/n, normalized=True).coords[0] for k in range(n+1)]


def tower(m, rng):
    levels = [FLOOR*k for k in range(36)]
    for number, (points, start, side) in enumerate(bays()):
        width = s.LineString(points).length
        count = 5 if width > 4 else 3
        panes = split(points, count)
        pieces = list(zip(points, points[1:]))
        # Four rows of taupe louvres: at the top between the 3rd and the 11th rib, and over each glass slope.
        middle = np.mean([q[1] for q in points])
        shut = side != "south" and RIBS[2] < middle < RIBS[10]
        for a, b in pieces:
            face(m, G, a, b, max(start, FOOT), EDGE)
        for z0, z1 in zip(levels, levels[1:]):
            if z1 < start+1:
                continue
            for a, b in pieces:
                face(m, BAND, a, b, max(z1-.62, start), min(z1+.1, EDGE), .03)
            # Dark panes without a blind, and pale panes with one.
            k = 0
            while k < count:
                run = int(rng.integers(1, 4))
                kind = rng.random()
                e = min(k+run, count)
                if kind < .62:
                    name, z = (D, z0+.1) if kind < .42 else (P, z1-.62-rng.choice([1.1, 2.2]))
                    for i in range(k, e) if side == "south" else (k,):
                        face(m, name, panes[i], panes[i+1] if side == "south" else panes[e], max(z, start), z1-.62, .02)
                k = e
        if shut:
            for a, b in pieces:
                face(m, LOUVRE, a, b, EDGE-3.5, EDGE, .06)
        slope = (side == "east" and middle > -5) or (side == "west" and SOUTH_END < middle < TERRACE+3)
        if slope:
            face(m, LOUVRE, points[0], points[-1], 46, 49.3, .06)
        for i in range(1, count):
            p = np.array(panes[i])
            w = np.array(panes[i+1 if i < count else i]) - np.array(panes[i-1])
            w /= np.hypot(*w)
            face(m, STEEL, p-w*.06, p+w*.06, max(start, FOOT), EDGE, .09)
    north(m, rng, levels)
    for p, out, side in ribs():
        z0 = low(p, side)
        if side == "east" and p[1] > -5 or side == "west" and SOUTH_END < p[1] < TERRACE+1:
            z0 = 47.5
        tube(m, STEEL, flare(p, out, z0), .34)
        bracket(m, p, out)
        tube(m, STEEL, [at(np.array(p)+np.array(out)*d, z) for d, z in ((1.4, 114.3), (.1, 117.2))], .14, 4)
    ring = ring_line()
    tube(m, STEEL, [at(p, RING[1]+.1) for p in ring], .24, 5)
    # A thin rail goes round the north end.
    rail = [(WEST-RING[0], RIBS[-1]), (WEST-1.6, NORTH-.6), (WEST+.6, NORTH+.7), (EAST-.6, NORTH+.7), (EAST+1.6, NORTH-.6), (EAST+RING[0], RIBS[-1])]
    tube(m, DARK, [at(p, z) for p, z in zip(rail, (121.6, 123.6, 124.6, 124.6, 123.6, 121.6))], .12, 4)
    top(m)


def ring_line(n=24):
    r = R + RING[0]
    t = np.radians(np.linspace(180, 360, n+1))
    c = (WEST+EAST)/2
    return [(WEST-RING[0], RIBS[-1]+1.2), *((c+r*np.cos(q), BEND+r*np.sin(q)) for q in t), (EAST+RING[0], RIBS[-1]+1.2)]


def bracket(m, p, out, far=False):
    """The wedge between the ring and the edge of the roof: narrow outside, pale on top and dark below."""
    p, out = np.array(p, float), np.array(out, float)
    along = np.array([-out[1], out[0]])
    tip, root = p + out*RING[0], p - out*.3
    a, b, c = at(tip, RING[1]+.25), at(root + along*1.25, EDGE+.15), at(root - along*1.25, EDGE+.15)
    d = at(root, EDGE-1.5)
    for name, tri in ((STEEL, [a, b, c]), (DARK, [a, c, b])) if far else ((STEEL, [a, b, c]), (DARK, [a, c, d]), (DARK, [a, d, b])):
        want = np.array([0, 1, 0]) if name == STEEL else np.array([0, -1, 0])
        n = np.cross(tri[1]-tri[0], tri[2]-tri[0])
        m.add(name, [tri if np.dot(n, want) > 0 else tri[::-1]])


def north(m, rng, levels, far=False):
    """The flat north end: round corners of glass, and an open slot with the landings of a stair in it."""
    c = 1.6
    def corner(x, y, start):
        t = np.radians(np.linspace(start, start+90, 2 if far else 4))
        return [(x+c*np.cos(q), y+c*np.sin(q)) for q in t]
    east, west = corner(EAST-c, NORTH-c, 0), corner(WEST+c, NORTH-c, 90)
    slot = (12.4, 9.9)
    line = [*east, (slot[0], NORTH), (slot[0], NORTH-2.2), (slot[1], NORTH-2.2), (slot[1], NORTH), *west]
    for i, (a, b) in enumerate(zip(line, line[1:])):
        flat, deep = abs(a[1]-b[1]) < .01, min(a[1], b[1]) < NORTH-2 and abs(a[0]) < 13
        start = FOOT
        face(m, D if deep else G, a, b, start, EDGE)
        if deep:
            if not far and flat:
                for z in levels[1:]:
                    face(m, BAND, a, b, z-.3, z, .05)
            continue
        for z in levels[1:]:
            face(m, BAND, a, b, z-.62, min(z+.1, EDGE), .03)
        if far or not flat:
            continue
        n = round(abs(a[0]-b[0])/1.75)
        for k in range(1, n):
            x = a[0] + (b[0]-a[0])*k/n
            face(m, STEEL, (x+.05, NORTH), (x-.05, NORTH), start, EDGE, .06)
        for z in levels[:-1]:
            for k in range(0, n, 2):
                if rng.random() < .4:
                    x, y = (a[0] + (b[0]-a[0])*q/n for q in (k, min(k+2, n)))
                    face(m, D, (x, NORTH), (y, NORTH), z+.1, z+2.93, .02)


def top(m, far=False):
    """The roof is a little higher along its middle, as the survey shows. A pale rim goes round it."""
    end = round_end(5 if far else 24)
    ring = s.Polygon([*end, (EAST, NORTH-1), (EAST-1, NORTH), (WEST+1, NORTH), (WEST, NORTH-1)])
    height = lambda u: EDGE + .1 + 2.1*(1-((u-6)/12)**2)
    cuts = np.linspace(WEST, EAST, 3 if far else 9)
    for a, b in zip(cuts, cuts[1:]):
        for t in s.get_parts(s.constrained_delaunay_triangles(ring.intersection(s.box(a, -99, b, 99)))):
            c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
            m.add(ROOF, [[at(p, height(p[0])) for p in c]])
    c = np.array(s.geometry.polygon.orient(ring).exterior.coords)
    for a, b in zip(c, c[1:]):
        face(m, STEEL, a, b, EDGE-.35, 0, .12, (height(a[0])+.05, height(b[0])+.05))


def profile(u, line):
    line = sorted(line)
    return float(np.interp(u, [p[0] for p in line], [p[1] for p in line]))


def cover(m, name, shape, line):
    """A roof over a shape. Its height depends on u only."""
    line = sorted(line)
    for (a, _), (b, _) in zip(line, line[1:]):
        for part in s.get_parts(shape.intersection(s.box(a, -99, b, 99))):
            if part.geom_type != "Polygon" or part.area < .02:
                continue
            for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
                m.add(name, [[at(p, profile(p[0], line)) for p in c]])


def wing_wall(m, a, b, line, rng, far=False, arcade=True):
    """A wall of a wing: glass with a pale band on every floor. The ground floor stands back behind columns."""
    a, b = np.array(a, float), np.array(b, float)
    cuts = [0, 1] + [float((u-a[0])/(b[0]-a[0])) for u, _ in line if abs(b[0]-a[0]) > .1 and 0 < (u-a[0])/(b[0]-a[0]) < 1]
    cuts = sorted(cuts)
    length = np.hypot(*(b-a))
    base = 4.05 if arcade and not far else FOOT
    for t0, t1 in zip(cuts, cuts[1:]):
        p, q = a+(b-a)*t0, a+(b-a)*t1
        tops = profile(p[0], line), profile(q[0], line)
        face(m, G, p, q, base, 0, 0, tops)
        for k in range(2, 13):
            z = FLOOR*k + .3
            if z > min(tops) - .2:
                break
            face(m, BAND, p, q, z-.6, z, .03)
        if not far:                           # A rim along the roof
            r0, r1 = (at(x, z) for x, z in zip((p, q), tops))
            w = (q-p)/np.hypot(*(q-p))
            n = np.array([w[1], -w[0]])*.25
            up = np.array([0, .25, 0])
            o0, o1 = at(p+n, tops[0]), at(q+n, tops[1])
            quad(m, STEEL, o0-up*2, o1-up*2, o1+up, o0+up)
            quad(m, STEEL, o0+up, o1+up, r1+up, r0+up)
            quad(m, STEEL, r0-up*2, r1-up*2, o1-up*2, o0-up*2)
    if far:
        return
    low_top = min(profile(p[0], line) for p in (a, b))
    n = max(1, round(length/1.3))
    for k in range(1, n):
        p, w = a+(b-a)*k/n, (b-a)/length
        z = profile(p[0], line)
        face(m, STEEL, p-w*.05, p+w*.05, base, z, .07)
    for k in range(1, 7):
        z0 = FLOOR*k + .3
        i = 0
        while i < n:
            e = min(i + int(rng.integers(1, 4)), n)
            if rng.random() < .45 and z0+2.9 < low_top:
                face(m, D, a+(b-a)*i/n, a+(b-a)*e/n, max(z0, base), z0+2.95, .02)
            i = e
    if arcade:                                # The ground floor
        w = (b-a)/length
        n = np.array([w[1], -w[0]])*-1.3
        p, q = a+n, b+n
        face(m, D, p, q, FOOT, 4.05)
        face(m, STEEL, p, q, 2.9, 3.1, .05)
        face(m, BAND, a, b, 3.75, 4.25, .06)
        quad(m, STEEL, at(p, 4.05), at(q, 4.05), at(b, 4.05), at(a, 4.05))
        for k in range(1, max(2, round(length/2.6))):
            c = p + (q-p)*k/round(max(2, length/2.6))
            face(m, STEEL, c-w*.07, c+w*.07, FOOT, 4.05, .07)


def wings(m, rng, far=False):
    grow = lambda ring: s.Polygon(ring).simplify(1 if far else 0)
    east, west = grow(EAST_WING), grow(WEST_WING)
    south = west.intersection(s.box(-99, -99, 99, SOUTH_END))
    middle = west.intersection(s.box(-99, SOUTH_END, WEST+.01, TERRACE))
    corner = west.intersection(s.box(-99, TERRACE, WEST+.01, 99))
    hole = s.Polygon([*round_end(8), (EAST, NORTH), (WEST, NORTH)])
    line_e, line_w, line_s = SLOPE_E+ROOF_E[1:], SLOPE_W+ROOF_W[1:], ROOF_S+ROOF_W[1:]
    cover(m, P, east.difference(hole), SLOPE_E)
    cover(m, ROOF, east, ROOF_E)
    cover(m, P, middle, SLOPE_W)
    cover(m, ROOF, middle, ROOF_W)
    cover(m, ROOF, south.difference(hole), line_s)
    # The outer walls. Walls on a line between two parts are left out.
    def walls(ring, line, skip):
        c = np.array(s.geometry.polygon.orient(ring).exterior.coords)
        for a, b in zip(c, c[1:]):
            if np.hypot(*(b-a)) > .3 and not skip((a+b)/2):
                wing_wall(m, a, b, line, rng, far)
    walls(east, line_e, lambda p: p[0] < 18.2)
    walls(middle, line_w, lambda p: p[0] > -30)
    walls(south, line_s, lambda p: p[1] > -14 and p[0] > -30 or (p[0] > -7 and p[1] > -26.5))
    # The end of the west slope, over the roof of the south part.
    for (u0, z0), (u1, z1) in zip(SLOPE_W[::-1], SLOPE_W[-2::-1]):
        base = lambda u: profile(u, line_s)
        a, b = (u0, SOUTH_END), (u1, SOUTH_END)
        m.add(G, [[at(a, base(u0)-.1), at(b, base(u1)-.1), at(b, z1)], [at(a, base(u0)-.1), at(b, z1), at(a, z0)]])
        if not far:
            for z in np.arange(np.ceil(base(u0)), z1, 1.2):
                if z < z0:
                    face(m, STEEL, a, b, z-.08, z+.08, .15)
    # The low corner in the north, a terrace at 19.2 m under an open frame, as photo 02 shows it.
    flat = [(-40, 19.2), (0, 19.2)]
    cover(m, ROOF, corner, flat)
    walls(corner, flat, lambda p: p[1] < TERRACE+.1 or p[0] > WEST-.1)
    for (u0, z0), (u1, z1) in zip(line_w, line_w[1:]):
        face(m, G, (u0, TERRACE), (u1, TERRACE), 19, 0, 0, (z0, z1))
        if not far:
            for k in range(1, 4):
                if FLOOR*k+19.2 < min(z0, z1):
                    face(m, BAND, (u0, TERRACE), (u1, TERRACE), FLOOR*k+18.6, FLOOR*k+19.2, .03)
    if not far:
        n = 14
        for k in range(1, n):
            u = -7 - 24.5*k/n
            face(m, STEEL, (u+.05, TERRACE), (u-.05, TERRACE), 19, profile(u, line_w), .07)
        rail = [(-31.9, TERRACE), (-31.9, 40.9), (-29.2, 40.9), (-23.9, 42.7), (-14.7, 45.2), (-6.3, 45.3)]
        for z in (19.8, 20.3):
            tube(m, STEEL, [at(p, z) for p in rail], .06, 3)
    frame(m, far)


def slope_grid(m):
    """The dark joints of the glass slopes, two panes to a bay and a row for every 1.9 m."""
    for line, sign, v0, v1 in ((SLOPE_E, 1, -4.2, 44.6), (SLOPE_W, -1, SOUTH_END+.1, TERRACE)):
        d = .07
        def strip(p, q, side):
            c = [p-side, p+side, q+side, q-side]
            n = np.cross(c[1]-c[0], c[2]-c[0])
            quad(m, DARK, *(c if n[1] > 0 else c[::-1]))
        for v in np.arange(BEND+BAY*2, v1, BAY/2):
            if v > v0:
                for (a, z), (b, y) in zip(line, line[1:]):
                    strip(at((a, v), z+.06), at((b, v), y+.06), np.array([0, 0, d]))
        way = s.LineString(line)
        for k in range(1, 11):
            u, z = way.interpolate(k/11, normalized=True).coords[0]
            w, y = way.interpolate(k/11+.01, normalized=True).coords[0]
            side = np.array([w-u, y-z, 0])/np.hypot(w-u, y-z)*d
            strip(at((u, v0), z+.06), at((u, v1), z+.06), side)


def frame(m, far):
    """The pale frame of the open corner: a bar along the eaves and across, and an arm with a leg up to the tower."""
    n = 4 if far else 6
    r = .45
    tube(m, STEEL, [at((-31.9, TERRACE-.5), 25.1), at((-31.9, 40.6), 25.1)], r, n)
    tube(m, STEEL, [at((-31.9, 40.4), 25.1), at((-21, 41.6), 25.7), at((-16.5, 42), 27.3), at((-13.2, 42.3), 31), at((-9, 42.4), 38.5), at((-6.2, RIBS[-1]), 45.2)], r, n)
    tube(m, STEEL, [at((-16.3, 42), 19), at((-16.3, 42), 24), at((-15.2, 42.1), 28)], r*1.1, n)
    tube(m, STEEL, [at((-31.9, 40.4), 19), at((-31.9, 40.4), 25.2)], r, n)


def wing_ribs(m, far=False):
    """The ribs run on over the slopes and the roofs of the wings to columns at the eaves."""
    def run(line, v, side, lift=.4):
        return [at((u, v), z+lift) for u, z in line]
    for v in [BEND + BAY*k for k in range(-7, 12)]:
        if v > -5 and v < 41.5:
            path = [at((18.45, v), 49.5), *run(SLOPE_E[1:]+ROOF_E[1:], v, 1)]
            tube(m, STEEL, path, .3)
            tube(m, STEEL, [path[1], path[-4]], .1, 3)
        if SOUTH_END < v < TERRACE:
            path = [at((-6.45, v), 49.5), *run(SLOPE_W[1:]+ROOF_W[1:], v, -1)]
            tube(m, STEEL, path, .3)
            tube(m, STEEL, [path[1], path[-4]], .1, 3)
        elif v < SOUTH_END:
            tube(m, STEEL, run(ROOF_W, v, -1), .3)
        for u, start, end, out in ((44.35, -3, 40.8, 1), (-32.75, -48.5, 41, -1)):
            if start < v < end:
                tube(m, STEEL, [at((u, v), arch(v) if u > 0 else FOOT), at((u, v), 25.3)], .32)
                # A flat bracket on each column, with louvres between them under the eaves
                b = out*.9
                for q in (-.75, .75):
                    c = [(u-b*.3, v+q-.4), (u+b, v+q-.4), (u+b, v+q+.4), (u-b*.3, v+q+.4)]
                    m.prism(DARK, c, 25.0, 25.25, STEEL)
    for u, v0, v1 in ((44.7, -2.5, 40.6), (-33.1, -48, 40.8)):
        m.prism(STEEL, [(u-.45, v0), (u+.45, v0), (u+.45, v1), (u-.45, v1)], 25.05, 25.2)
        m.add(DARK, [[at((u-.45, v1), 25.05), at((u+.45, v1), 25.05), at((u+.45, v0), 25.05)], [at((u-.45, v1), 25.05), at((u+.45, v0), 25.05), at((u-.45, v0), 25.05)]])


def arch(v):
    """Where a column of the east wall ends: on the arch over the way in, or in the ground."""
    x = abs(v-19.5)/12.64
    return 3.2 + 13.4*(1-x*x)**.5 - .4 if x < 1 else FOOT


def hood(m, far=False):
    """The way in: a pale arch on the east wall and a shell of glass from it down to a lip that stands out 5.8 m.
    OSM gives the plan, 23 m wide. The heights are measured in photo 07 against the wing."""
    n = 8 if far else 18
    c, half, wall = 19.5, 11.6, 44.05
    t = np.linspace(0, np.pi, n+1)
    outer = [(c + half*1.09*np.cos(q), 3.2 + 13.4*np.sin(q)) for q in t]
    inner = [(c + half*.95*np.cos(q), 3.2 + 10.9*np.sin(q)) for q in t]
    lip = [(wall + .5 + 5.6*np.sin(q)**.8, c + half*.95*np.cos(q), 3.2 + 4.6*np.sin(q)) for q in t]
    A = [at((wall+.15, v), z) for v, z in outer]
    B = [at((wall+1.0, v), z) for v, z in inner]
    C = [at((u, v), z) for u, v, z in lip]
    mid = [b*.5 + k*.5 + np.array([.9, .8, 0])*np.sin(q) for b, k, q in zip(B, C, t)]
    low_ = [k - [0, .7, 0] for k in C]
    back = [at((wall+.1, v), z-.6) for (u, v, z) in lip]
    rows = [(STEEL, A, B), (P, B, mid), (P, mid, C), (STEEL, C, low_), (STEEL, low_, back)]
    for name, a, b in rows:
        for i in range(n):
            quad(m, name, a[i], a[i+1], b[i+1], b[i])
    if not far:
        for i in range(2, n-1, 2):
            for a, b in ((B, mid), (mid, C)):
                tube(m, STEEL, [a[i]+[.05, .05, 0], b[i]+[.05, .05, 0]], .07, 3)
        for i in range(n):
            tube(m, STEEL, [mid[i]+[.05, .05, 0], mid[i+1]+[.05, .05, 0]], .06, 3)
    for v in (c-half-.6, c+half+.6):           # The stone feet of the arch
        s0 = 1 if v > c else -1
        ring = [(wall, v-2.2), (wall+5.4, v-2.6), (wall+5.4, v+2.6), (wall, v+2.6)]
        up = [(wall, v-1.4), (wall+2.6, v-1.5), (wall+2.6, v+1.5), (wall, v+1.4)]
        m.hexa(STEEL, [*(at(p, FOOT if i < 4 else 4) for i, p in enumerate(ring)), *(at(p, 4) for p in up)], (0,))
    if not far:                                # The hall behind the arch, and doors
        for v in np.arange(c-7.5, c+8, 3):
            tube(m, STEEL, [at((wall-.9, v), FOOT), at((wall-.9, v), 4.05)], .12, 4)
        for v in (c-4.2, c+4.2):
            tube(m, STEEL, [at((wall+3, v), FOOT), at((wall+3, v), 6.4)], .3, 6)


def simple():
    m = Model({**MATERIALS, "glass": (0x557A78, .4, .15), "glass:pale": (0x9DB4B1, .1, .25)})
    levels = [FLOOR*k for k in range(36)]
    p = round_end(5)
    sides = [((WEST, NORTH-1.6), (WEST, BEND), 19), *((a, b, FOOT if a[0] > 4 else 24) for a, b in zip(p, p[1:])), ((EAST, BEND), (EAST, NORTH-1.6), FOOT)]
    for a, b, start in sides:
        face(m, G, a, b, start, EDGE)
        long = a[0] == b[0]
        for z in levels[7 if start > 0 or long else 1:]:
            face(m, BAND, a, b, z-.7, min(z+.15, EDGE), .04)
        if long:
            u = a[0]
            for v0, v1, z0, z1 in ((RIBS[2], RIBS[10], EDGE-3.5, EDGE), (-4, 42, 46, 49.3)):
                q = [(u, v1), (u, v0)] if u < 0 else [(u, v0), (u, v1)]
                face(m, LOUVRE, *q, z0, z1, .06)
    north(m, None, levels[::2], True)
    for p, out, side in ribs():
        p, out = np.array(p), np.array(out)
        w = np.array([-out[1], out[0]])*.38
        z0 = low(p, side)
        if side != "south" and SOUTH_END < p[1]:
            z0 = 46
        face(m, STEEL, p-w, p+w, z0, 112, .3)
        a, b, c = (p + out*d for d in (.3, 1.9, RING[0]))
        for (q, z), (r, y) in (((a, 112), (b, 116.5)), ((b, 116.5), (c, RING[1]))):
            v = [at(q-w, z), at(q+w, z), at(r+w, y), at(r-w, y)]
            quad(m, STEEL, *v)
        bracket(m, p, out, True)
    line = ring_line(8)
    for a, b in zip(line, line[1:]):
        face(m, STEEL, a, b, RING[1]-.3, RING[1]+.4)
        face(m, STEEL, b, a, RING[1]-.3, RING[1]+.4)
    top(m, True)
    wings(m, None, True)
    for v in RIBS[2:11]:
        for line, sign in (([SLOPE_E[0], SLOPE_E[2], SLOPE_E[4], ROOF_E[1], ROOF_E[3]], 1), ([SLOPE_W[0], SLOPE_W[2], SLOPE_W[4], ROOF_W[4]], -1)):
            if sign < 0 and v > TERRACE:
                continue
            for (u0, z0), (u1, z1) in zip(line, line[1:]):
                c = [at((u0, v-.35), z0+.45), at((u1, v-.35), z1+.45), at((u1, v+.35), z1+.45), at((u0, v+.35), z0+.45)]
                quad(m, STEEL, *(c if sign > 0 else c[::-1]))
    for u, v0, v1 in ((44.7, -2.5, 40.6), (-33.1, -48, 40.8)):
        m.prism(STEEL, [(u-.45, v0), (u+.45, v0), (u+.45, v1), (u-.45, v1)], 24.8, 25.6)
    for v in [BEND + BAY*k for k in range(-6, 11)]:
        if -3 < v:
            face(m, STEEL, (44.05, v-.35), (44.05, v+.35), arch(v), 25, .3)
        face(m, STEEL, (-32.45, v+.35), (-32.45, v-.35), FOOT, 25, .3)
    hood(m, True)
    return m


def full():
    m = Model(MATERIALS)
    rng = np.random.default_rng(35)
    tower(m, rng)
    wings(m, rng)
    wing_ribs(m)
    slope_grid(m)
    hood(m)
    return m


def turned(m):
    """From the axes of the tower to the grid."""
    t = np.radians(-18.72)
    c, z = np.cos(t), np.sin(t)
    for parts in m.tris.values():
        for i, part in enumerate(parts):
            x, y = part[..., 0], -part[..., 2]
            parts[i] = np.stack([c*x - z*y, part[..., 1], -(z*x + c*y)], -1)
    return m


here = Path(__file__)
turned(full()).save(here.with_suffix(".glb"))
turned(simple()).save(here.with_name(here.stem + "-far.glb"))
