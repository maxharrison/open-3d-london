"""Lambeth Bridge. Local x follows the road east, y runs downriver.
Origin E530396 N178960. All levels are metres above Ordnance Datum."""

import sys
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tower-bridge/models"))
from bridge import SIDES, block, drum, flat, loft, solid

MATERIALS = {
    "iron": (0x404A58, .24, .6), "steel": (0x969DA7, .18, .65),
    "rose": (0xD1838A, .14, .57), "red": (0x9F525B, .18, .55),
    "stone": (0xB9AF9E, 0, .84), "granite": (0x76726C, 0, .87),
    "tidal": (0x514E40, 0, .9), "cream": (0xF1E7CB, .1, .55),
}
# Piers from OSM ways 256594814, 256594818, 256594816 and 256594817.
# Match the OSTN15 projection of the deck and buildings. In this frame the
# supplied support survey is 1.69 m east and .41 m north of the built extract.
SUPPORTS = (-115.1, -78.04, -27.79, 26.96, 77.16, 115.7)
# Generated deck edges, west to east. Only the returns curve in plan.
EDGES = {
    -1: [(-118.455, 10.777), (-117.528, 10.223), (-116.232, 9.913), (-91.358, 9.417),
         (114.654, 9.582), (117.037, 9.924), (117.943, 10.254), (118.694, 10.927),
         (119.078, 11.59), (119.955, 11.614), (120.046, 11.567)],
    1: [(-118.791, 9.871), (-118.471, 9.627), (-117.727, 9.372), (-117.198, 9.325),
        (-93.63, 9.605), (115.77, 9.814), (117.086, 9.861), (118.176, 10.185),
        (118.848, 10.737), (119.328, 11.529)],
}
LEVELS = [(-119, 7.69), (-96, 8.71), (-81, 9.41), (-67, 9.95), (-42, 10.74),
          (-28, 11.14), (-18, 11.37), (-8, 11.51), (1, 11.54), (12, 11.44),
          (22, 11.25), (36, 10.89), (65, 9.96), (80, 9.41), (110, 8.12), (120, 7.66)]


def level(x):
    return np.interp(x, *zip(*LEVELS))


def edge(x, side):
    return np.interp(x, *zip(*EDGES[side]))


def face(m, side):
    return Front(m, (0, 0), (1, 0), (0, -side))


def square(m, name, x, y, profile):
    loft(m, name, [(z, [(x-r, y-r), (x+r, y-r), (x+r, y+r), (x-r, y+r)]) for z, r in profile])


def strip(f, name, xs, hs, lo, hi, back, front, skip=()):
    """Sweep the same section along a girder or sloping rail."""
    for i in range(len(xs)-1):
        f.m.hexa(name, [f.at(xs[j], hs[j]+z, d) for z in (lo, hi)
                        for j, d in ((i, back), (i+1, back), (i+1, front), (i, front))],
                 (*skip, 3, 5))


def arch(m, a, b, far):
    # The plate across the spandrel and the flange below it are visible in 13 and 22.
    # Springing is just above the cutwater cap. The crown sits one rib below the deck.
    xs = np.linspace(a, b, 9 if far else 21)
    u = (xs-a)/(b-a)
    low = 2.7 + (level((a+b)/2)-4.25)*4*u*(1-u)
    top = [(x, level(x)-.23) for x in np.linspace(a, b, 5)]
    roof = low if far else low+.65
    solid(face(m, 1), "steel", s.Polygon([*zip(xs, roof), *top[::-1]]), -9.57, 9.79)
    for q, d in ((-1, 9.57), (1, 9.79)):
        f = face(m, q)
        if far:
            flat(f, "rose", s.Polygon([*zip(xs, low), *zip(xs[::-1], low[::-1]+.91)]), d+.012)
            continue
        strip(f, "rose", xs, low, .05, .9, d-.48, d+.17, (0, 1))
        for h in (0, .85):
            strip(f, "cream", xs, low, h, h+.1, d-.55, d+.25, (1 if not h else 0,))
        # Paired vertical stiffeners continue up the grey plate behind the arch.
        for x in np.linspace(a+1.25, b-1.25, round((b-a)/2.85)):
            for j in SIDES:
                c = x+j*.26
                z = np.interp(c, xs, low)
                f.box("red", c-.052, c+.052, z+.05, z+.9, d+.155, d+.29, (0, 1, 4))
                if z+1 < level(c)-.45:
                    f.box("granite", c-.052, c+.052, z+.9, level(c)-.43, d-.02, d+.16, (0, 1, 4))
        for z in (5.54, 7.7):
            for start, end in ((a, a+(b-a)/2), (b, a+(b-a)/2)):
                run = np.linspace(start, end, 100)
                cut = run[(np.interp(run, xs, low)+.91 < z) & (level(run)-.55 > z)]
                if len(cut) > 1:
                    f.box("granite", cut.min(), cut.max(), z-.05, z+.05, d-.01, d+.12, (4, 3, 5))
    if far:
        return
    # The curved ribs, transverse beams and alternating braces seen from a boat (07).
    f = face(m, 1)
    ribs = np.linspace(-9.25, 9.47, 8)
    for d in ribs[1:-1]:
        strip(f, "steel", xs, low, 0, .69, d-.16, d+.16, (1,))
    for x, z in zip(xs[1:-1], low[1:-1]):
        f.box("steel", x-.09, x+.09, z+.13, z+.43, ribs[0], ribs[-1], (1, 2, 4))
    for i in (*range(5), *range(15, 20)):
        for j in (0, 3, 6):
            p, r = ribs[j:j+2]
            if (i+j//2) % 2:
                p, r = r, p
            m.beam("steel", f.at(xs[i], low[i]+.21, p), f.at(xs[i+1], low[i+1]+.21, r),
                   .16, .18, (0, 1, 0))


def pier(m, x, far):
    f = face(m, 1)
    h = level(x)
    axis = s.LineString([(x-.2, -13.39), (x+.2, 12.09)])
    base = axis.buffer(2.34, quad_segs=1 if far else 4)
    block(m, "tidal", base.exterior.coords[:-1], -6.3, 2.14)
    f.box("granite", x-1.94, x+1.94, 2.12, h-.31, -11.38, 11.38)
    if not far:
        cap = axis.buffer(2.33, quad_segs=4)
        loft(m, "granite", [(2.13, list(cap.exterior.coords)[-2::-1]),
                            (2.57, list(cap.buffer(-1.34).exterior.coords)[-2::-1])])
    for q in SIDES:
        d = edge(x, q)
        outside = face(m, q)
        outside.box("stone", x-2, x+2, h-.65, h+1.56, d-.01, d+1.88)
        if far:
            continue
        # Twin granite brackets sweep from each cutwater up to a square cap (20).
        end = Front(m, (x, 0), (x, q), (x-1, 0))
        profile = [(11.24, 2.3), (13.48, 2.3), (13.48, 3.21)]
        for t in np.linspace(0, np.pi/2, 6)[1:]:
            profile.append((13.48-2.02*np.sin(t), 3.21+(h-5.16)*(1-np.cos(t))))
        profile.extend([(11.46, h-.6), (11.24, h-.6)])
        for j in SIDES:
            solid(end, "granite", s.Polygon(profile), j*1.19-.62, j*1.19+.62)
        outside.box("stone", x-1.96, x+1.96, h-1.95, h-.64, 11.31, 11.53)
        outside.box("granite", x-2.09, x+2.09, h-.71, h-.48, d, d+1.99)
        outside.box("stone", x-2.08, x+2.08, h+1.49, h+1.64, d-.03, d+1.96)
        shield = s.Polygon([(x-.47, h+1.36), (x+.47, h+1.36), (x+.39, h+.67),
                            (x, h+.37), (x-.39, h+.67)])
        outside.relief("granite", shield, d+1.86, d+2)
        outside.relief("stone", shield.buffer(-.09), d+1.99, d+2.08)
        for j in SIDES:
            leaf = s.Polygon([(x+j*u, h+v) for u, v in
                              ((.41, .45), (.77, 1.23), (1.23, 1.4), (.99, 1.12),
                               (1.71, .8), (1.47, .49), (.85, .71))])
            outside.relief("stone", leaf, d+1.86, d+2.04)


def lantern(m, x, y, z):
    f = face(m, 1)
    f.box("iron", x-.21, x+.21, z, z+.1, y-.21, y+.21, (1,))
    m.hexa("cream", [(x+i*r, z+h, -y+j*r) for h, r in ((.09, .21), (.48, .26))
                     for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 1))
    square(m, "iron", x, y, [(z+.46, .31), (z+.55, .3), (z+.7, .09), (z+.84, .045)])


def standard(m, x, y, h):
    # The open black standards have three tiers of crosses under a single lamp.
    for q in SIDES:
        for j in SIDES:
            u, v = x+q*.19, y+j*.19
            face(m, 1).box("iron", u-.05, u+.05, h+1.26, h+4.55, v-.05, v+.05, (0, 1))
    for z in (2.52, 3.5, 4.48):
        square(m, "iron", x, y, [(h+z, .25), (h+z+.1, .25)])
    for q in SIDES:
        for i in range(3):
            z = h+1.6+i*.98
            for j in SIDES:
                # Cast diagonal webs face outward on each of the four sides.
                for dx, dy in ((q, 0), (0, q)):
                    f = Front(m, (x, y), (x-dy, y+dx), (x-dx, y-dy))
                    p = s.Polygon([(u*j, z+v) for u, v in
                                   ((-.23, 0), (-.12, 0), (.23, .93), (.12, .93))])
                    flat(f, "iron", p, .212+j*.007)
                    flat(Front(m, (x, y), (x-dy, y+dx), (x+dx, y+dy)), "iron", p, -.13+j*.007)
    lantern(m, x, y, h+4.57)


def casting(f, a, b, side):
    """A diamond lattice with a recessed red cheek at each end, as in photo 13."""
    x, h = (a+b)/2, level((a+b)/2)
    d = edge(x, side)+.21
    slope = (level(b)-level(a))/(b-a)
    for q in SIDES:
        u, v = sorted((q*.51, q*.76))
        f.box("rose", x+u, x+v, h+.29, h+1.26, d-.105, d+.105, (0, 1, 3 if q > 0 else 5))
        u, v = sorted((q*.76, q*((b-a)*.5)))
        f.box("iron", x+u, x+v, h+.29, h+1.26, d-.17, d+.17, (0, 1, 3 if q > 0 else 5))
    # Different setbacks let the two families of diagonals cross without coplanar faces.
    for j in SIDES:
        for t in (-.5, 0, .5):
            left, right = max(-.56, t-.51), min(.56, t+.51)
            def point(u):
                return f.at(x+u, h+.804+slope*u+j*.86*(u-t), d)
            p, r = point(left), point(right)
            w = np.array([.078, 0, 0])
            v = np.array([0, 0, .07+j*.012])
            f.m.hexa("rose", [c+i*w+k*v for c in (p, r) for i, k in
                              ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 1))


def parapet(m, side, far):
    f = face(m, side)
    # The two curved ends are short stone returns into the generator's approach walls.
    for west, end in ((True, -114), (False, 114)):
        points = [(x, side*d) for x, d in EDGES[side] if (x < end if west else x > end)]
        joint = (end, side*edge(end, side))
        line = s.LineString(points+[joint] if west else [joint]+points)
        wall = line.buffer(.54*side, single_sided=True, join_style="mitre")
        block(m, "stone", wall.exterior.coords[:-1], 7, 9.18)
    stations = [-114, -91.36, -67, -42, -18, 1, 22, 42, 80, 114] if far else [-114, *np.array(LEVELS)[1:-1, 0], 114]
    for i, (a, b) in enumerate(zip(stations, stations[1:])):
        def rail(lo, hi, back, front):
            m.hexa("iron", [f.at(x, level(x)+z, edge(x, side)+d) for z in (lo, hi)
                            for x, d in ((a, back), (b, back), (b, front), (a, front))],
                   ([5] if i else []) + ([3] if b < 114 else []))
        if far:
            rail(-.52, 1.4, -.04, .47)
        else:
            rail(-.56, .39, -.035, .43)
            rail(-.47, -.31, -.05, .54)
            rail(1.19, 1.35, -.015, .435)
            rail(1.33, 1.43, -.055, .47)
    for a, b in zip(SUPPORTS, SUPPORTS[1:]):
        left = -114 if a == SUPPORTS[0] else a+1.97
        right = 114 if b == SUPPORTS[-1] else b-1.97
        count = round((right-left)/2.32)
        bounds = np.linspace(left, right, count+1)
        for i, (u, v) in enumerate(zip(bounds, bounds[1:])):
            x = (u+v)/2
            h = level(x)
            if far:
                flat(f, "rose", s.box(x-.76, h+.39, x+.76, h+1.19), edge(x, side)+.49)
            else:
                casting(f, u, v, side)
                if i:
                    f.box("iron", u-.08, u+.08, level(u)+.31, level(u)+1.39,
                          edge(u, side)-.025, edge(u, side)+.46, (0, 1))
        for x in (bounds[round(count/3)], bounds[round(count*2/3)]):
            h = level(x)
            y = side*(edge(x, side)+.24)
            if far:
                square(m, "iron", x, y, [(h+1.31, .25), (h+5.4, .25)])
            else:
                standard(m, x, y, h)
    for x in SUPPORTS:
        h = level(x)
        d = edge(x, side)+.82
        if x in (SUPPORTS[0], SUPPORTS[-1]):
            f.box("stone", x-.88, x+.88, 6.89, h+1.53, d-.72, d+.69)
        if far:
            square(m, "stone", x, side*d, [(h+1.33, .4), (h+4.85, .29)])
        else:
            square(m, "stone", x, side*d, [(h+1.51, .48), (h+1.78, .48), (h+1.9, .36),
                                         (h+4.58, .245), (h+4.76, .32), (h+4.99, .045)])
            f.box("iron", x-.84, x+.84, h+4.38, h+4.53, d-.11, d+.11)
            for j in SIDES:
                lantern(m, x+.61*j, side*d, h+4.14)


def obelisk(m, x, y, far):
    # OSM footprints are 1.85 m square. LiDAR picks up the pedestals only.
    # In photo 35 the shaft and cone together are about six base widths high.
    square(m, "stone", x, y, [(5.5, .925), (11.65, .925), (11.65, .71), (21.1, .39)])
    if far:
        square(m, "granite", x, y, [(21.09, .38), (22.65, .26)])
        return
    for z, w in ((7.91, .99), (8.22, .96), (10.12, 1.06), (11.42, .96), (11.67, .81)):
        square(m, "granite", x, y, [(z-.13, w-.07), (z-.04, w), (z+.07, w)])
    for z in (13.85, 16.24, 18.66):
        w = .71-(z-11.65)*.32/9.45+.007
        square(m, "granite", x, y, [(z, w), (z+.04, w)])
    for q in SIDES:
        for dx, dy in ((q, 0), (0, q)):
            f = Front(m, (x, y), (x-dy, y+dx), (x-dx, y-dy))
            f.box("granite", -.68, .68, 8.46, 9.91, .91, .95, (4,))
            f.box("stone", -.58, .58, 8.54, 9.83, .94, .98, (4,))
            flat(f, "granite", s.Point(0, 10.86).buffer(.31, quad_segs=5), .94)
    drum(m, "granite", x, y, [(.53, 21.06), (.45, 21.22), (.19, 21.31),
                              (.19, 21.5), (.38, 21.6)], 8)
    # Stagger the scales of the carved stone pine cone in successive rings.
    rings = []
    for i, (z, r) in enumerate(((21.58, .31), (21.77, .46), (22.05, .43), (22.35, .32), (22.66, .06))):
        angle = (np.arange(16)+i)*np.pi/8
        radius = r*np.where(np.arange(16)%2, .79, 1)
        rings.append((z, list(zip(x+radius*np.cos(angle), y+radius*np.sin(angle)))))
    loft(m, "granite", rings)


def build(far):
    m = Model(MATERIALS)
    for a, b in zip(SUPPORTS, SUPPORTS[1:]):
        arch(m, a+1.8, b-1.8, far)
    for x in SUPPORTS[1:-1]:
        pier(m, x, far)
    f = face(m, 1)
    f.box("granite", -118.5, -113.25, -6.3, 7.43, -10.01, 9.66)
    f.box("granite", 113.85, 121.71, -6.3, 7.23, -10.1, 10.15)
    # Way 8118681 crosses at x=123.20 to 123.49. The riverside path meets
    # the tunnel at about 4.5 m on the DTM. Keep 2.24 m clear below the slab.
    f.box("granite", 125, 126.65, -6.3, 7.04, -14.02, 13.28)
    f.box("stone", 121.69, 125.02, 6.69, 7.19, -14.02, 13.28)
    f.box("granite", 121.69, 125.02, 3.83, 4.45, -14.02, 13.28)
    f.box("granite", 120.77, 121.72, -6.3, 7.15, -14.02, 13.28)
    for q in SIDES:
        parapet(m, q, far)
    for x, y in ((-127.87, 20.15), (-126.1, -20.55), (125.85, 11.97), (126.21, -12.6)):
        obelisk(m, x, y, far)
    c, t = .990012755, .140977816
    for name, parts in m.tris.items():
        if parts:
            m.tris[name] = [np.concatenate(parts) @ [[c, 0, t], [0, 1, 0], [-t, 0, c]]]
    m.save(Path(__file__).with_name("lambeth-bridge-far.glb" if far else "lambeth-bridge.glb"))


for far in (False, True):
    build(far)
