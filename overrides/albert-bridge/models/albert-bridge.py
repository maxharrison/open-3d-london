"""Albert Bridge, from Battersea to Chelsea. x runs across, y towards Chelsea.
Origin E527398 N177515, bearing arctan(-1/3). Heights in metres OD."""

import sys
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tower-bridge/models"))
from bridge import SIDES, drum, front, solid
from suspension import girder

PAINT = {"ivory": (0xF4F1E6, .09, .57), "pink": (0xE5BCB2, .06, .65),
         "blue": (0xA1B8C9, .12, .6), "green": (0xC3C593, .08, .62),
         "iron": (0x54595B, .18, .68), "stone": (0x999384, 0, .88),
         "gold": (0xE6B950, .35, .4), "lead": (0x757775, .14, .67)}

# From a distance the pale ribs blend with the pink and the column
# clusters read as blue-green. Keep the white collar lines separate.
DISTANT = PAINT | {"pink": (0xEACEC3, .06, .65), "blue": (0xAEBDAF, .11, .61)}

# Generated edges of way/378295023 v13, in bridge axes. Keep the widenings
# around the drums and the returns at the four booths. Third ordinate is road.
WEST = [
    (-7.668, -110.426, 7.345), (-8.76, -109.22, 7.41), (-8.9, -108.79, 7.43),
    (-8.75, -107.37, 7.49), (-7.9, -106.49, 7.53), (-7.4, -105.76, 7.56),
    (-7.15, -104.6, 7.61), (-8.3, -64.57, 9.42), (-8.55, -63.55, 9.46),
    (-9.04, -62.82, 9.49), (-9.98, -61.86, 9.52), (-10.2, -61.53, 9.53), (-10.26, -61.15, 9.55),
    (-10.24, -59.94, 9.59), (-10.15, -59.54, 9.6), (-8.72, -57.85, 9.66),
    (-8.45, -56.71, 9.69), (-8.52, -32.89, 10.29), (-8.61, -4.3, 10.57),
    (-8.97, -3.01, 10.57), (-10.31, -1.73, 10.57), (-11.44, -.45, 10.57), (-11.58, 1.3, 10.57),
    (-11.51, 1.73, 10.57), (-11.26, 2.09, 10.57), (-10.18, 3.05, 10.57), (-9.13, 3.85, 10.57),
    (-8.64, 4.68, 10.57), (-8.11, 11.29, 10.55), (-7.68, 15.02, 10.53), (-7.15, 16.22, 10.52),
    (-7.03, 17.02, 10.51), (-7.81, 37.35, 10.25), (-8.68, 57.09, 9.74),
    (-9.03, 58.27, 9.71), (-9.62, 58.97, 9.68), (-10.35, 59.55, 9.66),
    (-10.63, 59.89, 9.65), (-10.74, 60.32, 9.64), (-10.69, 62.15, 9.57),
    (-9.12, 63.97, 9.5), (-8.84, 65.04, 9.46), (-7.92, 89, 8.37),
    (-7.5, 106.42, 7.58), (-7.79, 107.57, 7.53), (-8.39, 108.33, 7.5),
    (-8.997, 108.852, 7.482)]
EAST = [
    (9.77, -109.88, 7.378), (9.86, -109.15, 7.4), (9.81, -108.79, 7.41),
    (9.12, -107.54, 7.46), (8.47, -106.84, 7.49), (8.16, -106.27, 7.52),
    (7.97, -105.34, 7.56), (7.89, -93.63, 8.1), (8.91, -64.63, 9.4),
    (9.24, -63.46, 9.44), (10.85, -61.66, 9.51), (11.08, -61, 9.53),
    (11, -59.44, 9.59), (9.18, -57.34, 9.67), (8.83, -56.14, 9.71),
    (8.35, -42.2, 10.1), (7.72, -23.62, 10.43), (7.8, -4.55, 10.57),
    (7.98, -3.62, 10.57), (8.5, -2.79, 10.57), (9.31, -2.22, 10.57),
    (10.57, -1.87, 10.57), (11.71, -.5, 10.57), (11.93, .15, 10.57),
    (11.88, 1.61, 10.57), (11.6, 2.27, 10.57), (10.6, 3.21, 10.57),
    (9.23, 3.48, 10.57), (8.44, 3.96, 10.57), (7.81, 4.87, 10.57),
    (7.61, 5.74, 10.57), (7.37, 9.33, 10.56), (7.01, 12.83, 10.54), (7.49, 33.9, 10.31),
    (8.48, 57.65, 9.72), (8.88, 58.91, 9.68), (10.36, 60.62, 9.62),
    (10.45, 60.99, 9.61), (10.45, 62.31, 9.56), (10.36, 62.75, 9.54),
    (10.08, 63.1, 9.53), (9.31, 63.71, 9.51), (8.66, 64.49, 9.48), (8.32, 65.66, 9.43),
    (6.74, 105.19, 7.63), (6.89, 106.13, 7.59), (7.28, 106.86, 7.56),
    (9.02, 108.28, 7.5), (9.067, 108.673, 7.482)]

# The mapped drums are about 4.4 m across. Centre the shafts just outside
# the deck flares so that neither the columns nor the bases cut the footway.
PORTALS = [(-60.4, -11.9, 12.72), (61.35, -12.38, 12.09)]


def edge(q, y):
    x, station, h = np.transpose(EAST if q > 0 else WEST)
    return np.interp(y, station, x), np.interp(y, station, h)


def deck(m, bank, far):
    # Sweep from the soffit up the outside, over the handrail and back
    # down to the road. Each mitre is shared by its two neighbouring faces.
    rims = []
    for q, points in zip(SIDES, (WEST, EAST)):
        points = [p for p in points if bank*p[1] > 0]
        joint = (q*(11.58 if q < 0 else 11.93), 0, 10.57)
        points = points+[joint] if bank < 0 else [joint]+points
        if far:
            line = s.LineString(points)
            keep = set(line.simplify(.15).coords) | {p for p in points if 20 < abs(p[1]) < 45}
            points = [p for p in points if p in keep]
        xy = np.array(points)[:, :2]
        normal = np.diff(xy, axis=0)[:, ::-1] * [q, -q]
        normal /= np.linalg.norm(normal, axis=1)[:, None]
        bisect = normal[1:] + normal[:-1]
        offsets = np.vstack((normal[0], 2 * bisect / (bisect**2).sum(axis=1)[:, None], normal[-1]))
        offsets[-1 if bank < 0 else 0] = (q, 0)
        if bank < 0 and q < 0:
            # Splay the end face along footway 841701796 at the stair head.
            offsets[0] = (-2.53, 1.27)
        if not far:
            rails(m, points, offsets)
        rows = []
        d = .51 if far else .23
        for (x, y, h), (dx, dy) in zip(points, offsets):
            rows.append([(x+w*dx, h+z, -y-w*dy) for w, z in
                         ((d, -1.62 if far else -1.18), (d, 1.32), (0, 1.32), (0, -.23))])
        for a, b in zip(rows, rows[1:]):
            for i, name in enumerate(("pink", "ivory", "pink")):
                m.add(name, np.array([[a[i], b[i], b[i+1]], [a[i], b[i+1], a[i+1]]])[:, ::q])
        rims.append(np.array(rows))
    west, east = rims
    for i, sign in ((0, 1), (-1, -1)):
        a, b = west[i], east[i]
        faces = [[a[0], b[0], b[3]], [a[0], b[3], a[3]],
                 [a[0], a[3], a[2]], [a[0], a[2], a[1]],
                 [b[0], b[1], b[2]], [b[0], b[2], b[3]]]
        m.add("iron", np.array(faces)[:, ::sign])
    for i, sign in ((0, 1), (3, -1)):
        rim = np.vstack((west[:, i], east[::-1, i]))
        heights = {(x, z): h for x, h, z in rim}
        for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(rim[:, [0, 2]]))):
            ring = s.geometry.polygon.orient(t).exterior.coords[:3]
            m.add("iron", [(x, heights[x, z], z) for x, z in ring[::sign]])


def tower(m, x, y, far):
    if far:
        drum(m, "stone", x, y, [(2.3, -6.2), (2.3, 6.28)], 8)
        drum(m, "ivory", x, y, [(2.32, 6.25), (2.32, 8.32)], 8)
        drum(m, "blue", x, y, [(1.47, 8.28), (1.47, 11.5), (1.17, 11.6), (1.17, 29.4)], 6)
        for h, r in ((11.45, 1.77), (16.15, 1.42), (20.54, 1.42), (25.04, 1.55)):
            drum(m, "ivory", x, y, [(r, h-.25), (r, h+.25)], 5)
        drum(m, "blue", x, y, [(1.14, 29.39), (1.14, 31.88)], 5)
        drum(m, "ivory", x, y, [(1.43, 31.72), (.36, 34.05), (.36, 36.4)], 4)
        return
    # Dark waterline, jointed cylinder and two white courses below the bell.
    drum(m, "iron", x, y, [(2.2, -6.2), (2.2, 2.93)], 24)
    drum(m, "stone", x, y, [(2.18, 2.93), (2.18, 4.52), (2.23, 4.55), (2.18, 4.64), (2.18, 6.27)], 24)
    drum(m, "ivory", x, y, [(2.27, 6.27), (2.21, 6.4), (2.21, 6.97), (2.29, 7),
                            (2.23, 7.09), (2.23, 7.7), (2.33, 7.77), (1.85, 8.06), (1.7, 8.45)], 20)
    drum(m, "green", x, y, [(1.28, 8.33), (1.28, 11.58), (.91, 11.74), (.91, 29.3)], 16)
    # The collars, entablature and open lantern are picked out in white.
    for r, h in ((1.64, 8.49), (1.69, 11.42), (1.21, 16.15), (1.21, 20.54),
                 (1.39, 25.04), (1.38, 29.21), (1.23, 31.87)):
        drum(m, "ivory", x, y, [(r-.16, h-.31), (r, h-.08), (r, h+.09), (r-.19, h+.29)], 12)
    f = front(m, x, y, 1, 0)
    for a in (np.arange(8)+.5)*np.pi/4:
        c, u = np.cos(a), np.sin(a)
        for r, w, lo, hi in ((1.29, .218, 8.51, 11.32), (.97, .17, 11.58, 25),
                             (.99, .16, 25.17, 29.2), (.92, .133, 29.35, 31.79)):
            f.lathe("blue", r*c, r*u, [(w, lo), (w, hi)], 7)
            f.lathe("ivory", r*c, r*u, [(w*1.38, lo-.05), (w*1.38, lo+.17), (w, lo+.39)], 6)
            f.lathe("ivory", r*c, r*u, [(w, hi-.32), (w*1.45, hi-.1), (w*1.45, hi+.03)], 6)
        f.lathe("ivory", 1.38*c, 1.38*u, [(.16, 11.5), (.12, 12.12), (.03, 12.42)], 5)
        m.beam("ivory", (x+.87*c, 31.98, -y-.87*u), (x, 34.02, -y), .105, .105, (u, 0, c))
    drum(m, "ivory", x, y, [(.42, 31.99), (.13, 33.81), (.19, 34.13),
                             (.07, 34.25), (.065, 36.17), (.15, 36.25), (.025, 36.48)], 8)


def portal(m, y, left, right, far):
    f = front(m, (left+right)/2, y, 1, 0)
    r = (right-left)/2
    arc = [(r*t, 28.36-3.15*t*t) for t in np.linspace(-1, 1, 5 if far else 29)]
    if far:
        solid(f, "ivory", s.Polygon([*arc, (r, 29.14), (-r, 29.14)]), -.35, .35)
        return
    for width, depth, h in ((.39, .46, .12), (.13, .62, 0)):
        band = s.Polygon([(x, z+h) for x, z in arc]+[(x, z+h+width) for x, z in reversed(arc)])
        solid(f, "ivory", band, -depth/2, depth/2)
    for w, lo, hi in ((.39, 28.7, 28.84), (.28, 28.84, 29.14), (.42, 29.14, 29.28)):
        f.box("ivory", -r, r, lo, hi, -w, w)
    # The webs of the two spandrels form diminishing stars (photos 24 and 42).
    for q in SIDES:
        for a, b in ((.37, .51), (.51, .69), (.69, .93)):
            middle = (r*q*(a+b)/2, 28.7-1.54*((a+b)/2)**2)
            for t in np.linspace(a, b, 5):
                for h in (28.74, 28.78-3.15*t*t):
                    f.beam("ivory", middle, (q*r*t, h), .102, .13, 0)
            f.beam("ivory", (q*r*a, middle[1]), (q*r*b, middle[1]), .105, .12, 0)
            f.beam("ivory", (q*r*b, 28.75), (q*r*b, 28.79-3.15*b*b), .105, .14, 0)
    for x in np.linspace(-r+1.3, r-1.3, 41):
        f.lathe("ivory", x, 0, [(.12, 29.27), (.055, 29.67), (.012, 29.78)], 4)
    f.box("ivory", -r, r, 29.45, 29.55, -.065, .065)
    drum(m, "ivory", (left+right)/2, y, [(.54, 29.07), (.34, 29.45), (.09, 30.38)], 8)


def cables(m, q, bank, far):
    chain = []
    y, left, right = PORTALS[bank > 0]
    x = right if q > 0 else left
    # Four shore stays and five river stays. The curved upper chain
    # hangs from the lantern above their common saddle.
    for direction, count, spacing in ((bank, 4, 11.2), (-bank, 5, 11.0)):
        for i in range(1, count+1):
            if far and i == 3 and count == 5:
                continue
            end = y + direction*i*spacing
            a, h = edge(q, end)
            pin = (a+q*.36, h-.55, -end)
            m.beam("ivory", (x, 27.74, -y), pin, .51 if far else .28, .51 if far else .25, (1, 0, 0))
            if not far:
                f = front(m, a, end, 0, -q)
                f.lathe("ivory", 0, .32, [(.12, h-.86), (.12, h-.23)], 6)
                f.relief("ivory", s.Point(0, h-.55).buffer(.445, quad_segs=4), .17, .32)
                f.relief("lead", s.Point(0, h-.55).buffer(.16, quad_segs=2), .31, .51)
    for outside, n in ((True, 4), (False, 5)):
        for i in range(0 if outside else 1, n*(1 if far else 2)+1):
            t = i/n if far else i/(2*n)
            if outside:
                end = y + bank*44.5*t
                a, h = edge(q, end)
                cx = x*(1-t)+(a+q*.35)*t
                high = 30.72*(1-t)+(h+1.36)*t-5*t*(1-t)
            else:
                end = y*(1-t)
                cx = x*(1-t)+q*12.28*t
                high = 13.1+17.62*(1-t)**2
            chain.append((end, cx, high))
            if not far and 0 < t < 1:
                a, h = edge(q, end)
                m.beam("ivory", (cx, high, -end), (a+q*.18, h+1.25, -end), .105, .105, (0, 0, 1))
                front(m, cx, end, 1, 0).box("ivory", -.21, .21, high-.26, high+.15, -.27, .27)
    w = .28 if far else .125
    girder(m, "ivory", [(x-w, x+w, y, h-w, h+w) for y, x, h in sorted(set(chain))])


def castings(m, a, b, first):
    # The upper course is the handrail from the pavement. Both faces
    # have the same raised gilt flowers. The lower course is plain.
    f = Front(m, a[:2], b[:2], (0, a[1]))
    slope = (b[2]-a[2])/f.length
    n = max(1, round(f.length/1.29))
    step = f.length/n
    for i in range(0 if first else 1, n+1):
        x = i*step
        h = a[2]+slope*x
        f.box("ivory", x-.055, x+.055, h-1.15, h+1.23, -.052, .285, (0, 1))
    if step < .68:
        return
    # Eight raised petals on a round backing. The same casting is
    # mirrored on the river face, including the bevel on its rim.
    angles = np.arange(16)*np.pi/8
    radii = np.where(np.arange(16) % 2, .206, .118)
    circle = np.column_stack((np.cos(angles), np.sin(angles)))
    for i in range(n):
        x = (i+.5)*step
        centre = [x, a[2]+slope*x+.675]
        for sign, d in ((-1, 0), (1, .23)):
            outer = f.map(centre+circle*.261, d-sign*.001)
            inner = f.map(centre+circle*radii[:, None], d+sign*.028)
            inner[1::2] += f.normal*sign*.047
            boss = np.tile(f.at(*centre, d+sign*.082), (16, 1))
            u, v = np.roll(outer, -1, 0), np.roll(inner, -1, 0)
            tris = np.concatenate([np.stack(t, 1) for t in
                                   ((outer, u, inner), (inner, u, v), (inner, v, boss))])
            m.add("gold", tris[:, ::-1] if f.flip == (sign > 0) else tris)


def rails(m, points, offsets):
    for i, (a, b) in enumerate(zip(points, points[1:])):
        castings(m, a, b, i == 0 and a != WEST[0])
    for lo, hi, d, t in ((1.19, 1.37, -.084, .316), (.055, .16, -.072, .302),
                         (-1.22, -1.1, .18, .302)):
        rows = [[(x+w*dx, h+z, -y-w*dy) for w, z in ((d, lo), (t, lo), (t, hi), (d, hi))]
                for (x, y, h), (dx, dy) in zip(points, offsets)]
        for i, (a, b) in enumerate(zip(rows, rows[1:])):
            m.hexa("ivory", a+b, ([0] if i else []) + ([1] if i < len(rows)-2 else []))


def booth(m, x, y, h, far):
    # Octagonal plan and overhanging ribbed roof from photos 28 and 42.
    drum(m, "stone", x, y, [(1.59, -6.1), (1.59, h)], 8)
    if far:
        drum(m, "green", x, y, [(1.52, h), (1.52, h+3.08)], 8)
        drum(m, "lead", x, y, [(2.12, h+3.08), (.36, h+3.88)], 8)
        return
    drum(m, "iron", x, y, [(1.6, h), (1.6, h+.31)], 8)
    drum(m, "green", x, y, [(1.52, h+.29), (1.52, h+3.08)], 8)
    drum(m, "ivory", x, y, [(1.65, h+1.12), (1.65, h+1.23)], 8)
    drum(m, "lead", x, y, [(2.15, h+3), (2.15, h+3.12), (.13, h+3.91)], 8)
    drum(m, "ivory", x, y, [(.16, h+3.88), (.07, h+4.03)], 8)
    for i in range(8):
        t = i*np.pi/4
        f = front(m, x, y, np.sin(t), -np.cos(t))
        f.box("blue", .49, .61, h+.29, h+3.06, 1.34, 1.48)
        for w, lo, hi in ((.29, .44, 1.02), (.36, 1.38, 2.59), (.32, 2.78, 2.99)):
            f.box("ivory", -w, w, h+lo, h+hi, 1.398, 1.433, (4,))
        f.box("lead", -.445, .445, h+2.64, h+2.71, 1.39, 1.485)
        f.beam("ivory", (.57, h+2.64), (.57, h+3.03), .106, .16, 1.53)
        f.m.beam("iron", f.at(.82, h+3.1, 1.98), f.at(0, h+3.94, 0), .103, .104, f.normal)


def lamp(m, q, y):
    x, h = edge(q, y)
    x += q*.14
    f = front(m, x, y, 1, 0)
    f.lathe("blue", 0, 0, [(.2, h+1.32), (.19, h+1.7), (.095, h+1.88), (.075, h+3.66)], 8)
    f.lathe("ivory", 0, 0, [(.105, h+3.56), (.19, h+3.75), (.15, h+3.84), (.29, h+4.44)], 6)
    drum(m, "lead", x, y, [(.34, h+4.43), (.34, h+4.53), (.09, h+4.74), (.045, h+4.9)], 6)


def supports(m, far):
    f = front(m, 0, .6, 1, 0)
    for q in SIDES:
        x = q*9.43
        if far:
            drum(m, "stone", x, .6, [(2.53, -6.2), (2.53, 5.4)], 8)
            drum(m, "ivory", x, .6, [(2.67, 5.39), (2.67, 7.78)], 8)
        else:
            drum(m, "stone", x, .6, [(2.48, -6.2), (2.48, 5.4)], 24)
            drum(m, "ivory", x, .6, [(2.48, 5.4), (2.48, 6.2), (2.62, 6.24),
                                     (2.62, 6.96), (2.76, 7), (2.76, 7.76)], 24)
            for a in SIDES:
                f.box("iron", x-.21, x+.21, -3, 5.6, a*2.43, a*2.73)
    f.box("ivory", -12, 12, 7.75, 9.54, -2.1, 2.1)
    if not far:
        for q in SIDES:
            f.box("stone", -11.96, 11.96, 7.87, 9.33, q*2.09, q*2.13)
            for x in range(-11, 12, 2):
                f.box("ivory", x-.08, x+.08, 7.83, 9.38, q*2.12, q*2.26)


def underframe(m, bank):
    # Cross girders and diagonal ties under the walking surface, photos 13 and 26.
    for y in bank*np.arange(3.8, 106, 3.6):
        a, h = edge(-1, y)
        b, _ = edge(1, y)
        f = front(m, 0, y, 1, 0)
        f.box("iron", a, b, h-1.56, h-.92, -.1, .1, (1,))
        f.box("lead", a, b, h-1.62, h-1.51, -.18, .18)
        for q in SIDES:
            v = y - bank*3.6
            z = edge(q, v)[1]
            m.beam("lead", (q*6.8, h-1.47, -y), (0, z-1.47, -v), .145, .13, (0, 1, 0))


def build(m, bank, far):
    # Split at mid-river. The Battersea half carries the centre bearings.
    # Each booth stands beside its return in the generated parapet line.
    deck(m, bank, far)
    y, left, right = PORTALS[bank > 0]
    for x in (left, right):
        tower(m, x, y, far)
    portal(m, y, left, right, far)
    for q in SIDES:
        cables(m, q, bank, far)
        if not far:
            for station in (16, 39, 55, 69, 87, 102):
                lamp(m, q, bank*station)
    if not far:
        underframe(m, bank)
    if bank < 0:
        supports(m, far)
        booth(m, -10.36, -107.55, 7.32, far)
        booth(m, 11.36, -109.38, 7.33, far)
    else:
        booth(m, -10.64, 108.02, 7.45, far)
        booth(m, 10.62, 109.08, 7.45, far)


for bank, name in ((-1, "albert-bridge"), (1, "albert-bridge-north")):
    for far in (False, True):
        model = Model(DISTANT if far else PAINT)
        build(model, bank, far)
        for paint, parts in model.tris.items():
            if parts:
                model.tris[paint] = [np.concatenate(parts) @ np.array([[3, 0, -1], [0, np.sqrt(10), 0],
                                                                       [1, 0, 3]]) / np.sqrt(10)]
        model.save(Path(__file__).with_name(name + ("-far" if far else "") + ".glb"))
