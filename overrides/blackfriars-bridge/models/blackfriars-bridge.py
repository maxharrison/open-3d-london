"""Blackfriars road bridge. Across is east of E531646, along is north of N180700.
Heights are metres OD. The four pointed cutwaters on way/123464163 fix the
pier centres. The last arch now crosses the embankment and its underpass.
"""
import sys
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tower-bridge/models"))
from bridge import block, drum, loft

MATERIALS = {"red": (0x923A46, .18, .55), "iron": (0x702832, .16, .56),
             "white": (0xF1E9DC, .1, .64), "gold": (0xE7B958, .35, .4),
             "stone": (0xA79E90, 0, .84), "granite": (0x916F68, .08, .4),
             "base": (0x686555, 0, .9), "rib": (0x938F86, .1, .72)}
SIDES = (-1, 1)
PIERS = (-90, -30.8, 32.5, 91.8)
BEARINGS = (-147.5, *PIERS, 136)
# Generated rim in plan, from the south abutment through the four refuges
# to the north abutment. The detached corner leaves the slip road open.
CORNER = [(-21.241, 134.544), (-21.37, 133.29), (-21.94, 132.36), (-23.31, 130.92),
          (-27.24, 127.88), (-27.61, 127.28), (-27.531, 126.69)]
WEST = [
    [(-17.282, -156.598), (-17.71, -154.564), (-18.73, -153.551), (-19.377, -151.62),
     (-20.629, -150.281), (-20.81, -145.149), (-19.741, -143.418), (-19.406, -141.863),
     (-18.519, -141.058), (-17.61, -139.2)],
    [(-18.09, -95.68), (-18.996, -93.885), (-22.943, -91.838), (-23.791, -90.808),
     (-23.978, -89.929), (-22.846, -88.457), (-18.931, -86.39), (-18.07, -84.69)],
    [(-18.23, -37.07), (-19.137, -35.254), (-21.472, -34.371), (-23.755, -33.003),
     (-25.038, -31.29), (-24.397, -29.766), (-21.66, -27.853), (-19.018, -26.917),
     (-18.15, -25.22)],
    [(-18.25, 26.43), (-19.119, 28.207), (-23.269, 29.969), (-24.68, 31.279),
     (-24.955, 32.412), (-23.476, 34.169), (-18.969, 35.902), (-18.13, 37.6)],
    [(-18.63, 85.91), (-19.54, 87.699), (-23.221, 89.294), (-24.499, 91.073),
     (-23.754, 92.617), (-18.98, 94.941), (-18.18, 96.38)],
    [(-18.18, 96.38), (-18.298, 101.052), (-20.907, 113.024), (-23.288, 119.139)],
]
EAST = [
    [(17.064, -152.253), (18.987, -150.495), (18.99, -145.146), (17.524, -143.077),
     (17.17, -141.387), (16.27, -140.43), (15.68, -138.95)],
    [(15.86, -95.56), (16.712, -93.89), (20.969, -91.937), (21.952, -90.918),
     (22.082, -89.842), (20.957, -88.638), (18.811, -87.379), (16.487, -86.496),
     (15.61, -84.8)],
    [(15.3, -36.7), (15.622, -35.659), (16.939, -34.412), (18.467, -34.188),
     (21.461, -32.696), (22.651, -31.418), (22.781, -30.289), (21.514, -29.09),
     (16.488, -27.187), (15.61, -25.43)],
    [(15.48, 26.88), (15.821, 27.828), (17.159, 29.054), (18.63, 29.252),
     (21.444, 30.913), (22.253, 31.954), (22.407, 32.822), (21.515, 34.146),
     (19.228, 35.812), (17.851, 36.019), (16.258, 36.654), (15.36, 38.46)],
    [(15.46, 86.59), (15.772, 87.51), (17.041, 88.739), (18.751, 89.012),
     (20.902, 90.291), (21.656, 91.531), (20.956, 93.075), (18.987, 94.482),
     (17.802, 94.689), (16.217, 95.304), (15.32, 96.99)],
    [(15.32, 96.99), (15.258, 109.087), (15.495, 128.449), (15.436, 137.088),
     (14.094, 137.374), (12.729, 138.471)],
]
# Carry the two outside girders straight across the mouths of the refuges.
GIRDERS = {q: side[0] + [p for bay in side[1:5] for p in (bay[0], bay[-1])] + side[5][1:]
           for q, side in zip(SIDES, (WEST, EAST))}
GIRDERS[-1] += CORNER[::-1]
LEVELS = [(-155, 9.1), (-148, 9.29), (-125, 9.99), (-95, 10.83), (-55, 11.8),
          (-35, 12.32), (-20, 12.64), (-10, 12.75), (0, 12.79), (10, 12.75),
          (20, 12.64), (35, 12.38), (55, 11.88), (92, 10.94), (115, 10.33),
          (130, 9.88), (139, 9.59)]


def road(n):
    return np.interp(n, *zip(*LEVELS))


def edge(q, n):
    x, y = zip(*GIRDERS[q])
    return np.interp(n, y, x)


def strip(m, name, rows):
    """Join successive four-corner cross sections, closing only the two ends."""
    rows = np.array(rows)
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        skip = ([0] if i else []) + ([1] if i < len(rows)-2 else [])
        m.hexa(name, [*a, *b], skip)


def wall(m, points, width, bottom, top, name):
    line = s.LineString(points[::-1])
    shape = line.buffer(width, single_sided=True, join_style="mitre").simplify(.035).segmentize(30)
    start = len(m.tris[name])
    block(m, name, shape.exterior.coords[:-1], bottom, top)
    for v in m.tris[name][start:]:
        v[..., 1] += road(-v[..., 2])


def face(m, q):
    return Front(m, (0, 0), (0, 1), (-q, 0))


def lamp(f, n, h, d):
    """Twin pendant lanterns with a finial and diagonal stays."""
    f.lathe("iron", n, d, [(.19, h+.24), (.19, h+1.44), (.12, h+1.64),
                           (.084, h+6.33), (.13, h+6.47), (.055, h+6.76)], 6)
    f.box("red", n-.91, n+.91, h+6.07, h+6.19, d-.065, d+.065)
    for q in SIDES:
        t = n+q*.82
        f.beam("red", (n, h+5.59), (t, h+6.12), .1, .12, d)
        f.lathe("iron", t, d, [(.31, h+5.69), (.17, h+5.88), (.11, h+6.21)], 6)
        f.lathe("white", t, d, [(.055, h+5.42), (.245, h+5.64), (.245, h+5.7)], 6)


def gallery(m, q, a, b):
    """Small cast arches between a red sill and a projecting handrail."""
    f = face(m, q)
    ns = [a] + [t for t, h in LEVELS if a < t < b] + [b]
    for name, low, high, back, front in (("red", -.88, .32, -.015, .42),
                                        ("white", -1.03, -.81, -.04, .51),
                                        ("red", .13, .29, -.06, .76),
                                        ("white", 1.1, 1.24, .04, .34),
                                        ("red", 1.22, 1.38, -.035, .41)):
        strip(m, name, [[f.at(t, road(t)+h, q*edge(q, t)+d)
                         for h, d in ((low, back), (low, front), (high, front), (high, back))]
                        for t in ns])
    # The paired faces share a raking head. The stems have square returns.
    step = (b-a)/round((b-a)/.57)
    for n in np.arange(a+step/2, b, step):
        h, d = road(n), q*edge(q, n)
        f.box("white", n-.074, n+.074, h+.31, h+.94, d+.105, d+.245, (0, 1))
        r = step/2
        shape = s.Polygon([(n-r, h+1.12), (n-.137, h+1.052), (n-.074, h+.89),
                           (n+.074, h+.89), (n+.137, h+1.052), (n+r, h+1.12)])
        f.relief("red", shape, d+.27, d+.27, "none")
        p = f.m.tris["red"][-1]
        m.add("red", p[:, ::-1]-f.normal*.19)
    for n in (-115, -62, 1, 64):
        if a < n+q*6 < b:
            lamp(f, n+q*6, road(n+q*6), q*edge(q, n+q*6)+.22)
    # Scroll brackets below the projecting cornice.
    for t in np.arange(a+.36, b, .79):
        h, d = road(t), q*edge(q, t)
        a0, a1, b0, b1, c0, c1 = [f.at(t+k, h+y, d+z) for y, z in
                                  ((-.41, .41), (.14, .41), (.14, .74)) for k in (-.105, .105)]
        v = np.array([[a0, a1, c1], [a0, c1, c0], [a0, c0, b0], [a1, b1, c1]])
        m.add("white", v[:, ::-1] if f.flip else v)


def ironwork(m, i, a, b):
    # Longitudinal ribs spring from a common bearing. The spandrels are open.
    ns = np.linspace(a, b, 17)
    if i == 4:
        ns = [a, 96, 98, 100, 102, 104, 106, 108, 111, 115, 120, 126, 131, b]

    # The bearing lines stay straight behind the projecting cutwaters.
    def web(q, t):
        return np.interp(t, (a, b), (edge(q, max(a, -139)), edge(q, min(b, 97))))

    ribs = ns if i == 4 else np.linspace(a, b, 13)
    for x in np.linspace(-16, 13.6, 9):
        strip(m, "rib", [[(x+dx, soffit(i, t)+z, -t) for dx, z in
                           ((-.18, 0), (.18, 0), (.18, 1.16), (-.18, 1.16))] for t in ribs])
    f = face(m, 1)
    for t in ns[1:-1:2]:
        h = soffit(i, t)
        f.box("rib", t-.11, t+.11, h+.42, h+.8, web(-1, t)+.32, web(1, t)-.32)
        if h+1.12 < road(t)-.85:
            for x in (-16, -1.2, 13.6):
                f.box("rib", t-.13, t+.13, h+.82, road(t)-.77, x-.12, x+.12, (0, 1))
    for q in SIDES:
        f = face(m, q)
        # Rolled flanges project past the web of each outside arch.
        for name, low, high, back, front in (("red", 0, 1.42, -.46, .48),
                                            ("iron", -.015, .12, -.52, .59),
                                            ("white", 1.37, 1.58, -.33, .53)):
            strip(m, name, [[f.at(t, soffit(i, t)+z, q*web(q, t)+d)
                             for z, d in ((low, back), (low, front), (high, front), (high, back))]
                            for t in ns])
        for t in np.linspace(a+1.6, b-1.6, 15 if i != 4 else 10):
            h, d = soffit(i, t)+.73, q*web(q, t)+.475
            # Domed brass bosses on the red web.
            p = f.map([(t+.285*np.cos(u), h+.285*np.sin(u)) for u in np.arange(8)*np.pi/4], d)
            cap = f.at(t, h, d+.16)
            tris = np.array([[p[j-1], p[j], cap] for j in range(8)])
            m.add("gold", tris[:, ::-1] if f.flip else tris)
            # A small pale centre picks up the light on each rosette.
            f.relief("white", s.Point(t, h).buffer(.105, quad_segs=1), d+.165, d+.165, "none")
        # Clip both families of diagonal castings to the curved lower chord.
        panel = s.Polygon([(t, road(t)-.79) for t in ns] + [(t, soffit(i, t)+1.46) for t in ns[::-1]]).buffer(0)
        for slope in SIDES:
            for t in np.arange(a-3, b+3, 1.22):
                k = s.LineString([(t, road(t)-.63), (t+3*slope, road(t)-6.63)]).intersection(panel)
                if k.length < .14:
                    continue
                u, v = k.coords
                p0, p1 = (f.at(x, y, q*web(q, x)+.19+slope*.07) for x, y in (u, v))
                side = np.cross(p1-p0, f.normal)
                side *= .126/np.linalg.norm(side)
                panel_face = np.array([[p0-side, p1-side, p1+side], [p0-side, p1+side, p0+side]])
                m.add("white", panel_face[:, ::-1]+f.normal*.06)
                m.add("white", panel_face-f.normal*.06)
                if slope > 0 and k.length > 1.55:
                    x = t+.61
                    z = road(t)-1.85
                    f.relief("stone", s.Point(x, z).buffer(.21, quad_segs=2),
                             0, q*web(q, x)+.34, "none")


def pulpit(m, q, n, h, c, bay):
    # The shaft is about 2/3 as wide as it is high in the upstream close-ups.
    drum(m, "stone", c, n, [(1.84, 3.86), (1.84, 4.42), (1.48, 4.69), (1.48, 4.88),
                            (1.53, 4.96), (1.44, 5.09)], 16)
    drum(m, "granite", c, n, [(1.32, 5.03), (1.3, h-1.99)], 20)
    drum(m, "stone", c, n, [(1.34, h-2.06), (1.43, h-1.94), (1.38, h-1.79),
                            (1.61, h-1.13), (2.08, h-.68)], 16)
    f = face(m, q)
    # Splayed leaves with folded ridges below the projecting coping.
    for angle in np.linspace(-1.76, 1.76, 11):
        def leaf(z, r, offset):
            return f.at(n+r*np.sin(angle+offset), h+z, q*c+r*np.cos(angle+offset))
        base = leaf(-1.86, 1.43, 0)
        left, right = [leaf(-.78, 2.13, k) for k in (-.164, .164)]
        ridge = leaf(-1.12, 2.02, 0)
        tip = leaf(-.64, 2.18, 0)
        tris = np.array([[base, ridge, left], [base, right, ridge], [ridge, tip, left], [ridge, right, tip]])
        m.add("white", tris[:, ::-1] if f.flip else tris)
    wall(m, bay, .69, 1.37, 1.55, "stone")
    rim = list(s.LineString(bay).offset_curve(-.55, join_style="mitre").coords)
    for a, b in zip(rim, rim[1:]):
        side = Front(m, a, b, (0, n))
        count = round(side.length/1.05)
        h = road((a[1]+b[1])/2)
        # Raised diamond points along the lower course.
        for j in range(2*count):
            t = (j+.5)*side.length/(2*count)
            a0, a1, b0, b1 = [side.at(t+x, h+y, .015) for y in (-.415, -.16) for x in (-.19, .19)]
            tip = side.at(t, h-.29, .15)
            tris = np.array([[a0, a1, tip], [a1, b1, tip], [b1, b0, tip], [b0, a0, tip]])
            m.add("stone", tris[:, ::-1] if side.flip else tris)
        for j in range(count):
            t = (j+.5)*side.length/count
            hole = s.Polygon([(t+u, h+z) for u, z in ((-.31, 1.11), (-.33, .72), (-.24, .44),
                                                       (0, .29), (.24, .44), (.33, .72), (.31, 1.11))])
            side.relief("base", hole, .01, .01, "none")
            side.relief("stone", hole.buffer(-.085), .012, .1, "none")


def band(m, q, ns, depth, low, high, inside=False):
    """Upright colour panels on the simple solid, 1 cm proud of the wall."""
    f = face(m, q)
    offset = depth + (-.01 if inside else .01)
    rows = [[f.at(t, y, q*edge(q, t)+offset) for y in (min(low(t), high(t)), high(t))] for t in ns]
    for (a, b), (c, d) in zip(rows, rows[1:]):
        for v in ([a, c, d], [d, b, a]):
            if v[1][1] != v[2][1]:
                m.add("white", [v[::-1] if f.flip != inside else v])


def parapets(m, far):
    for q, side in zip(SIDES, (WEST, EAST)):
        # Keep the land returns separate from the bays. West stairs join at
        # N180546, N180798 and N180803. The current deck is closed here.
        for line in side:
            if far:
                line = list(s.LineString(line).simplify(.16).coords)
            wall(m, line[::q], .55, -.92, 1.42, "stone")
        for lower, upper in zip(side, side[1:5]):
            a, b = lower[-1][1], upper[0][1]
            if far:
                ns = [a, (a+b)/2, b]
                wall(m, [(edge(q, t), t) for t in ns][::q], .54, -.88, 1.38, "red")
                for inside, depth in ((True, 0), (False, .54)):
                    band(m, q, ns, depth, lambda t: road(t)+.28, lambda t: road(t)+1.2, inside)
            else:
                gallery(m, q, a, b)
    wall(m, CORNER, .55, -.92, 1.42, "stone")


def pier(m, n, far):
    h = road(n)
    left, right = (edge(q, n) for q in SIDES)
    bays = [side[PIERS.index(n)+1] for side in (WEST, EAST)]
    west, east = [q*max(q*x for x, t in bay) for q, bay in zip(SIDES, bays)]

    def cutwater(r):
        return [(left, n-r), (right, n-r), (east-1.95, n-r*.72), (east+.46, n),
                (east-1.95, n+r*.72), (right, n+r), (left, n+r), (west+1.95, n+r*.72),
                (west-.46, n), (west+1.95, n-r*.72)]

    if far:
        block(m, "base", cutwater(3.45), -6, 4.12)
    else:
        loft(m, "base", [(-6, cutwater(3.45)), (3.2, cutwater(3.45)), (4.12, cutwater(2.85))])
    f = Front(m, (0, 0), (0, 1), (-1, 0))
    f.box("stone", n-2.75, n+2.75, 4, h-.35, west+3.45, east-3.45)
    for q, tip, bay in zip(SIDES, (west, east), bays):
        c = tip-q*2.52
        # The pavement inside the parapet is part of the generated deck.
        x = edge(q, n)-q*.35
        ledge = [(x, bay[0][1]), *bay, (x, bay[-1][1])]
        if far:
            ledge = s.Polygon(ledge).simplify(.7).exterior.coords[:-1]
        block(m, "stone", ledge, h-.86, h-.31)
        if far:
            drum(m, "granite", c, n, [(1.44, 4), (1.44, h-.8)], 6)
        else:
            pulpit(m, q, n, h, c, bay[::q])


def soffit(i, t):
    # Crown depth and the spring above the cutwater from photos 08, 10 and 33.
    a, b = BEARINGS[i:i+2]
    if i == 4:
        return np.interp(t, [94, 98, 102, 106, 111, 120, 131, 133.5],
                         [4.55, 6.12, 7.41, 8.32, 8.42, 8.16, 7.85, 7.65])
    u = (2*t-a-b)/(b-a-5)
    return 4.45 + (road((a+b)/2)-6.61)*(1-u*u)


def section(t, low, high):
    return [(edge(q, t)+q*.12, y, -t) for q, y in ((-1, low), (1, low), (1, high), (-1, high))]


def build(m, far):
    parapets(m, far)
    for n in PIERS:
        pier(m, n, far)
    # The abutments stop short of the south tunnel and the northern cycleway.
    for n in (BEARINGS[0], BEARINGS[-1]):
        strip(m, "stone", [section(t, -6, road(t)-.3) for t in (n-2.6, n+2.6)])
    for i, (a, b) in enumerate(zip(BEARINGS, BEARINGS[1:])):
        ns = np.linspace(a+2.5, b-2.5, 7 if far else 9)
        if i == 4:
            ns = [94.3, 98, 102, 106, 111, 119.139, 126.69, 131, 133.5]
        if far:
            strip(m, "red", [section(t, soffit(i, t), road(t)-.27) for t in ns])
            for q in SIDES:
                band(m, q, ns, .12, lambda t: soffit(i, t)+1.4, lambda t: road(t)-.82)
        else:
            strip(m, "rib", [section(t, road(t)-.87, road(t)-.27) for t in ns])
            ironwork(m, i, a+2.5, b-2.5)
    for a, b in [(-157.4, -149.9)] + [(n-2.65, n+2.65) for n in PIERS]:
        strip(m, "stone", [section(t, road(t)-1, road(t)-.26) for t in (a, b)])


for far in (True, False):
    # The lattice reads slightly darker at a distance through the open ironwork.
    model = Model(MATERIALS | {"white": (0xCFC4B6, .1, .64)} if far else MATERIALS)
    build(model, far)
    path = Path(__file__)
    model.save(path.with_name(path.stem + ("-far" if far else "") + ".glb"))
