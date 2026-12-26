"""Buckingham Palace, OSM relation 5208404. Work in the palace axes, x towards the Mall.
The EA surface profiles put the forecourt at 6.4 m OD, the terrace at 8.1 m and
the highest roof parapets at 34 m. Bay spacing and storeys follow the photographs.
"""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

m = Model({"portland": (0xded8cd, 0, .8), "stone:bath": (0x9b8f79, 0, .8), "trim": (0xf2efe7, 0, .78),
           "stone:court": (0xc8b090, 0, .8), "glass": (0xa3b5c1, .6, .1), "iron": (0x252933, .4, .5),
           "lead": (0x777c80, .15, .72), "copper": (0x8fb6a0, .25, .55)})
# Recesses. They join other materials at the end, because a model has at most 8.
m.tris["shadow"] = []
DEEP = -3.5
P, B, T = "portland", "stone:bath", "trim"

# The west range, four low galleries lining the quadrangle, service ranges, north
# pavilion, north screen, north wing, state rooms, Ballroom and south wing.
# Shared edges follow the parts of the OSM outline, including the two small courts.
parts = [
    [(-9.68, 16.95), (-9.49, 4.18), (-16.21, 4.4), (-30.62, 4.45), (-30.38, 18.59), (-30.44, 25.85),
     (-30.15, 46.64), (-21.05, 46.59), (-21.75, 17.1)],
    [(-13.26, 53.0), (-13.41, 66.02), (14.3, 65.59), (14.38, 61.32), (-6.12, 61.53), (-6.12, 53.06)],
    [(36.7, 61.43), (36.73, 65.45), (63.61, 65.39), (63.44, 61.45)],
    [(36.69, -12.13), (63.41, -12.44), (63.38, -15.24), (55.25, -15.2), (36.72, -14.77)],
    [(-6.07, -1.93), (-6.11, -12.29), (14.45, -12.18), (14.46, -14.56), (-12.27, -14.76), (-12.18, -1.67)],
    [(-49.06, -91.0), (-48.97, -98.25), (-64.88, -98.19), (-64.77, -67.2), (-62.67, -67.25), (-62.93, -46.77),
     (-58.49, -46.64), (-58.5, -40.27), (-44.74, -40.58), (-44.82, -27.59), (-37.72, -27.54), (-37.73, -39.01),
     (-44.23, -38.87), (-44.68, -59.36), (-38.01, -59.66), (-37.77, -75.98), (-43.13, -75.98), (-43.05, -77.94),
     (-55.59, -77.89), (-56.07, -90.91)],
    [(-7.82, -77.12), (-8.09, -70.47), (-26.59, -70.57), (-26.43, -66.79), (-11.56, -66.95), (-11.48, -59.77),
     (-7.7, -59.7), (-7.65, -58.11), (6.4, -58.12), (6.44, -77.07)],
    [(6.87, -28.18), (22.6, -28.22), (22.51, -23.24), (27.54, -23.21), (27.49, -27.94), (43.28, -27.96),
     (43.49, -26.58), (55.13, -26.69), (55.1, -29.24), (56.68, -29.19), (56.69, -43.17), (57.79, -43.17),
     (57.8, -51.16), (56.7, -51.15), (56.69, -68.3), (52.14, -68.29), (52.14, -69.86), (46.75, -69.85),
     (46.75, -68.26), (44.31, -68.27), (44.3, -58.68), (43.0, -58.68), (43.0, -45.55), (44.31, -45.55),
     (44.31, -36.55), (29.94, -36.52), (29.8, -41.3), (20.94, -41.0), (21.06, -36.47), (6.47, -36.43)],
    [(-43.21, -83.84), (-43.05, -77.94), (-43.13, -75.98), (-37.77, -75.98), (-38.01, -59.66), (-11.48, -59.77),
     (-11.56, -66.95), (-26.43, -66.79), (-26.59, -70.57), (-8.09, -70.47), (-7.82, -77.12), (-7.85, -84.28)],
    [(-32.95, 79.24), (-63.36, 79.24), (-63.14, 92.59), (-32.97, 92.66)],
    [(49.01, 117.39), (56.78, 117.35), (57.03, 101.04), (57.89, 101.04), (57.91, 93.6), (56.82, 93.61),
     (56.82, 78.55), (55.47, 78.54), (55.44, 76.85), (13.83, 76.74), (13.82, 79.82), (39.86, 79.82),
     (39.87, 79.31), (44.2, 79.32), (44.19, 79.84), (52.97, 79.88), (52.86, 93.99), (51.88, 93.98),
     (51.86, 95.6), (52.87, 95.61), (52.85, 98.29), (51.88, 98.29), (51.88, 100.1), (52.84, 100.1),
     (52.79, 111.75), (48.98, 111.74)],
    [(-39.81, 53.34), (-39.44, 72.39), (-42.53, 72.48), (-42.54, 79.21), (9.15, 79.22), (9.16, 76.74),
     (55.44, 76.85), (55.13, 65.4), (36.73, 65.45), (36.7, 61.43), (28.33, 61.38), (28.35, 59.82),
     (21.22, 59.8), (21.21, 61.35), (14.38, 61.32), (14.3, 65.59), (-13.41, 66.02), (-13.26, 53.0),
     (-20.92, 52.91)],
    [(-30.15, 46.64), (-30.44, 25.85), (-30.38, 18.59), (-30.62, 4.45), (-16.21, 4.4), (-9.49, 4.18),
     (-9.68, 16.95), (-8.39, 16.94), (-8.36, 4.17), (-5.39, 4.04), (-5.44, -1.86), (-6.07, -1.93),
     (-12.18, -1.67), (-16.07, -1.68), (-21.87, -1.86), (-30.68, -1.73), (-42.46, -1.83), (-42.42, 5.07),
     (-40.61, 5.0), (-40.53, 18.57), (-40.89, 32.68), (-41.08, 46.78), (-42.34, 46.65), (-42.35, 53.37),
     (-20.92, 52.91), (-5.48, 53.09), (-5.46, 46.22), (-8.56, 46.33), (-8.36, 33.06), (-17.85, 33.19),
     (-21.42, 33.02), (-21.05, 46.59)],
    [(-7.87, -39.15), (-7.7, -59.7), (-11.48, -59.77), (-38.01, -59.66), (-44.68, -59.36), (-44.23, -38.87),
     (-37.73, -39.01)],
    [(55.13, -26.69), (43.49, -26.58), (43.44, -23.4), (6.88, -23.04), (6.87, -28.18), (6.47, -36.43),
     (6.46, -46.15), (7.55, -46.16), (7.54, -58.13), (-7.65, -58.11), (-7.87, -39.15), (-37.73, -39.01),
     (-37.72, -27.54), (-42.84, -27.62), (-43.22, -21.22), (-39.35, -21.33), (-39.19, -1.76), (-30.68, -1.73),
     (-21.87, -1.86), (-16.07, -1.68), (-12.18, -1.67), (-12.27, -14.76), (14.46, -14.56), (14.52, -10.78),
     (36.74, -11.04), (36.72, -14.77), (55.25, -15.2)],
]
heights = [19.55, 7.1, 7.1, 7.1, 7.1, 7.35, 7.25, 7.32, 12.1, 7.7, 7.35, 18.45, 22.75, 22.3, 18.55]
for i, (ring, h) in enumerate(zip(parts, heights)):
    shape = s.Polygon(ring)
    if i == 5:  # King's Gallery porch
        shape = shape.difference(s.box(-65, -100, -48, -91.02))
    if i in (7, 10):  # The fronts of the screens sit behind the columns.
        shape = shape.difference(s.box(55.1, -67, 60, -29) if i == 7 else s.box(55.2, 78.55, 60, 116.5))
    m.prism(B, shape.exterior.coords[:-1], DEEP, h, "lead")


def front(a, b, inside):
    return Front(m, a, b, inside)


def block(x0, x1, y0, y1, h0, h1, wall=B, roof="lead"):
    m.prism(wall, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], h0, h1, roof)


def panel(f, mat, a, b, lo, hi, d):
    v = f.map([(a, lo), (b, lo), (b, hi), (a, hi)], d)
    m.add(mat, v[[[0, 1, 2], [0, 2, 3]]][:, ::-1 if f.flip else 1])


def strip(f, mat, a, b, lo, hi, d, back=0):
    f.box(mat, a, b, lo, hi, back, d, (4,))


def flat(f, mat, shape, d):
    f.relief(mat, shape, d, d, "none")


def sash(f, c, lo, hi, r, d, detail=False):
    panel(f, "glass", c-r, c+r, lo, hi, d)
    panel(f, T, c-.042, c+.042, lo, hi, d+.028)
    h = (lo+hi)/2
    panel(f, T, c-r, c+r, h-.046, h+.046, d+.034)
    if detail:
        for x in (c-r/2, c+r/2):
            panel(f, T, x-.023, x+.023, lo, hi, d+.022)
        for h in (lo+.24*(hi-lo), lo+.76*(hi-lo)):
            panel(f, T, c-r, c+r, h-.025, h+.025, d+.024)


def window(f, c, lo, hi, r=.84, d=0, mat=B):
    panel(f, "shadow", c-r-.13, c+r+.13, lo-.14, hi+.14, d+.025)
    sash(f, c, lo, hi, r, d+.055, True)
    strip(f, mat, c-r-.23, c+r+.23, lo-.19, lo-.04, d+(.09 if lo < 6 else .26), d)


def shaft(f, c, lo, hi, r, d, mat, fine=False):
    """Tapered shafts, with a spreading basket and a square abacus."""
    w = 1.33*r
    f.box(mat, c-w, c+w, lo, lo+.38*r, d-w, d+w, (0,))
    h = hi-2*r
    f.lathe(mat, c, d, [(1.23*r, lo+.38*r), (1.23*r, lo+.65*r), (.92*r, lo+.92*r)], 8)
    f.lathe(mat, c, d, [(r, lo+.79*r), (.84*r, h)], 14 if fine else 7, flutes=fine)
    f.lathe(mat, c, d, [(.84*r, h), (1.36*r, hi-.28*r)], 7)
    if fine:
        # Two staggered tiers of folded leaves curling out from the bell.
        def leaf(a, height, radius):
            return f.at(c+r*radius*np.cos(a), h+r*height, d+r*radius*np.sin(a))

        for tier in (0, 1):
            for t in (np.arange(8)+tier*.5)*np.pi/4:
                root = leaf(t, .48*tier, .81+.17*tier)
                tip = leaf(t, .97+.64*tier, 1.42+.1*tier)
                left, right = [leaf(t+q, .84+.64*tier, 1.13+.2*tier) for q in (-.36, .36)]
                v = np.array([[root, left, tip], [root, tip, right]])
                m.add(mat, v[:, ::-1] if f.flip else v)
    f.box(mat, c-w, c+w, hi-.28*r, hi, d-w, d+w, (1,))


def rail(f, a, b, lo, hi, d, mat, pitch=.32):
    """Open stone balustrade, with narrower waists on the principal elevations."""
    strip(f, mat, a, b, hi-.14, hi, d+.15, d-.16)
    strip(f, mat, a, b, lo, lo+.13, d+.14, d-.14)
    n = round((b-a)/pitch)
    for c in np.linspace(a, b, 2*n+1)[1::2]:
        if pitch > .36:
            panel(f, mat, c-.095, c+.095, lo+.12, hi-.13, d+.075)
            continue
        r = .36*pitch
        mid = lo+.62*(hi-lo)
        v = f.map([(c-r, lo+.12), (c+r, lo+.12), (c+.45*r, mid), (c+r, hi-.13),
                   (c-r, hi-.13), (c-.45*r, mid)], d+.075)
        m.add(mat, v[[[0, 1, 2], [0, 2, 5], [5, 2, 3], [5, 3, 4]]][:, ::-1 if f.flip else 1])


def pediment(f, a, b, h, rise, d, mat):
    c = (a+b)/2
    f.gable(mat, a, b, h, rise, -.1, d)
    flat(f, "lead" if mat == P else "shadow", s.Polygon([(a+.8, h+.14), (b-.8, h+.14), (c, h+rise-.18)]), d+.012)
    flat(f, mat,
         s.Polygon([(a+1.8, h+.26), (b-1.8, h+.26), (c, h+rise-.4)]), d+.03)
    for x in (a, b):
        f.beam(mat, (x, h), (c, h+rise), .26, .48, d+.15)
    strip(f, mat, a, b, h-.17, h+.05, d+.31)


def crest(f, c, h, d, scale, screen=False):
    """Plain crowned shield and two inward-facing supporters, without insignia."""
    def carve(points, depth, side=1):
        outline = s.Polygon([(c+side*x*scale, h+y*scale) for x, y in points])
        back = d-depth*scale if screen else d
        f.relief(P, outline, back, d+depth*scale)
        if screen:
            # The gate sculptures also silhouette against the sky from behind.
            triangles = [s.geometry.polygon.orient(q).exterior.coords[:3]
                         for q in s.get_parts(s.constrained_delaunay_triangles(outline))]
            v = f.map(triangles, back)
            m.add(P, v if f.flip else v[:, ::-1])

    shield = [(-.62, 1.65), (-.57, .81), (-.38, .49), (0, .28), (.38, .49), (.57, .81), (.62, 1.65)]
    carve(shield, .32)
    # A raised rim and a gently convex face.
    inner = [(x*.8, 1+(y-1)*.8) for x, y in shield]
    ring = f.map([(c+x*scale, h+y*scale) for x, y in inner], d+.33*scale)
    centre = f.at(c, h+scale, d+.53*scale)
    v = np.array([[a, b, centre] for a, b in zip(ring, np.roll(ring, -1, axis=0))])
    m.add(P, v[:, ::-1] if f.flip else v)
    carve([(-.37, 1.62), (-.49, 2.03), (-.24, 1.91), (0, 2.24), (.24, 1.91),
           (.49, 2.03), (.37, 1.62)], .41)
    strip(f, P, c-.45*scale, c+.45*scale, h+1.6*scale, h+1.73*scale, d+.48*scale, d)
    for sign in (-1, 1):
        carve([(.28, .22), (1.19, .16), (1.04, .34), (.79, .42), (.96, 1.43),
               (.65, 1.27), (.58, .61)], .21, sign)
        x = 1.72 if screen else 1.12
        if screen:
            strip(f, P, c+sign*2.88-.9, c+sign*2.88+.9, h+.1, h+.36, d+.49, d-.53)
        def animal(points, depth):
            carve([(x+u, .33+y*(.77 if screen else 1)) for u, y in points], depth, sign)
        # Forepaws, upright chest and head above the rounded hindquarters.
        animal([(-.26, 0), (-.19, .12), (.07, .18), (.04, .58), (.1, .78),
                (-.13, .73), (-.26, .88), (-.07, 1.1), (.07, 1.14), (.16, 1.32),
                (.23, 1.15), (.39, 1.09), (.55, .78), (.56, .51), (1.05, .55),
                (1.31, .41), (1.42, .14), (1.34, .01)], .29)
        if sign < 0:
            animal([(.05, .75), (.11, 1.16), (.4, 1.2), (.56, .96), (.61, .52), (.28, .3)], .36)
        else:
            animal([(.16, 1.05), (-.49, 1.31), (.04, .95)], .34)
        for u, y, r in [(.31, .67 if screen else .84, .29), (1.02, .21, .24)]:
            f.bump(P, c+sign*(x+u)*scale, h+(.33+y)*scale, r*scale, d+.28*scale, .19*scale, 5)
        animal([(-.03, .07), (.24, .19), (.29, .57), (.45, .51), (.4, .09)], .42)


def roundel(f, c, h, d, r, mat):
    flat(f, "shadow", s.Point(c, h).buffer(r, 3), d+.025)
    f.bump(mat, c, h, r*.88, d+.033, .16, 9)


# East wing. The back steps twice into the court. The front is built separately
# to give the three gates, the doors and every window their own deep reveals.
east = [(55.1, -29.23), (76.1, -29.23), (76.1, 78.46), (55.47, 78.54), (55.13, 65.4),
        (63.61, 65.39), (63.57, 34.82), (61.97, 34.81), (61.99, 30.9), (60.61, 30.9),
        (60.67, 18.93), (61.77, 18.93), (61.78, 15.75), (63.32, 15.74), (63.38, -15.24), (55.25, -15.2)]
m.prism(P, east, DEEP, 23.3, "lead")


def east_base(f, bays, gates, doors):
    holes = []
    for i, c in enumerate(bays):
        if i in gates:
            arch = f.opening(c, 1.89, -.5, 5.98, True, 12)
            holes.append(arch)
            flat(f, "iron", arch, -.83)
            f.reveal("shadow", arch, -.84)
            f.relief(P, f.opening(c, 2.05, -.55, 6.14, True, 12).difference(arch), -.07, .06, "none")
            for a in np.linspace(.15, np.pi-.15, 11):
                x, y = np.cos(a), np.sin(a)
                shape = [(c+r*x-k*y, 4.09+r*y+k*x) for r, k in ((2, -.025), (2.84, -.052), (2.84, .052), (2, .025))]
                flat(f, "shadow", s.Polygon(shape), .075)
            for q in (-1, 1):
                x = c+q*.91
                panel(f, "shadow", x-.81, x+.81, .27, 4.1, -.8)
                panel(f, "iron", x-.75, x+.75, .34, 4.04, -.78)
                f.bump(B, x, 2.3, .24, -.77)
        else:
            if i in doors:
                opening = s.box(c-.89, -.55, c+.89, 3.76)
                holes.append(opening)
                f.reveal("shadow", opening, -.68)
                flat(f, "iron", opening, -.67)
                strip(f, T, c-1.18, c+1.18, 3.76, 4, .11)
            else:
                holes.append(s.box(c-.74, 1.43, c+.74, 4.07))
                sash(f, c, 1.43, 4.07, .74, -.18, True)
                strip(f, P, c-.95, c+.95, 1.29, 1.43, .11)
            if len(doors) == 2:
                continue
            holes.append(s.box(c-.65, 5.48, c+.65, 6.27))
            sash(f, c, 5.48, 6.27, .65, -.18)
    cuts = s.union_all(holes)
    flat(f, P, s.box(0, DEEP, f.width, 7.75).difference(cuts), 0)
    for hole in holes:
        if hole.area < 5:
            f.reveal("shadow", hole, -.19)
    # Horizontal rustication stops at the voussoirs and window jambs.
    mask = cuts.buffer(.13, join_style="mitre")
    for i in gates:
        mask = mask.union(f.opening(bays[i], 2.7, 3.9, 6.79, True))
    for y in np.arange(.57, 7.25, .49):
        flat(f, "shadow", s.box(0, y, f.width, y+.055).difference(mask), .016)
    for p in s.get_parts(s.box(0, DEEP, f.width, .68).difference(cuts)):
        if p.area > 1:
            flat(f, "shadow", p, .035)
    for p in s.get_parts(s.box(0, .51, f.width, .68).difference(cuts)):
        a, _, b, _ = p.bounds
        strip(f, P, a, b, .51, .68, .12)
    f.sweep(P, [(0, 7), (.18, 7), (.18, 7.27), (.43, 7.47), (.43, 7.78), (-.1, 7.78)], 0, f.width)


def state_window(f, c, lo, hi, r, d, hood):
    """Stone architrave, pale sash, projecting sill and hood."""
    sash(f, c, lo, hi, r, d-.18, True)
    panel(f, "shadow", c-r-.24, c+r+.24, hi+.03, hi+.14, d+.014)
    strip(f, T, c-r-.23, c+r+.23, lo-.14, lo, d+.17, d)
    for q in (-1, 1):
        x = c+q*(r+.1)
        strip(f, P, x-.1, x+.1, lo, hi+.19, d+.105, d)
    strip(f, P, c-r-.28, c+r+.28, hi+.14, hi+.29, d+.24, d)
    if hood:
        for x in (c-.84, c+.84):
            strip(f, T, x-.16, x+.16, hi+.3, hi+.65, d+.26, d)
        f.pediment(T, c-1.46, c+1.46, hi+.74, .62, d, d+.42, inner=P)


def east_front(x, y0, y1, kind):
    f = front((x, y0), (x, y1), (60, 25))
    w, mid = f.width, f.width/2
    centre, end = kind == "centre", kind == "end"
    bays = mid + (np.arange(-1, 2)*3.61 if kind else np.arange(-3, 4)*w/7)
    east_base(f, bays if not centre else [mid-4.18, mid, mid+4.18], [] if end else [1 if centre else 3],
              [0, 2] if centre else [1] if end else [])
    d = -1.83 if centre else -.89 if end else -.34
    for edge in (0, w):
        # Close the returns of each break in the facade.
        f.box(P, edge-.012, edge+.012, DEEP, 7.75, 76.05-x, 0, (0, 4))
        f.box(P, edge-.012, edge+.012, 7.75, 23.3, 76.05-x, d, (0, 4))
    holes = []
    for c in bays:
        for lo, hi, r in [(8.47, 11.99, .85), (14.82, 17.82, .78), (19.93, 20.81, .83)]:
            if lo < 19:
                holes.append(s.box(c-r, lo, c+r, hi))
                state_window(f, c, lo, hi, r, d, lo < 10 and (not end or c == mid))
            else:
                sash(f, c, lo, hi, r, d+.025)
                panel(f, T, c-1, c+1, lo-.12, lo, d+.08)
    f.relief(P, s.box(0, 7.74, w, 23.3).difference(s.union_all(holes)), d-.2, d, "holes")
    f.box(P, 0, w, 23.1, 23.32, 76.04-x, d, (0, 2, 4))
    if kind:
        f.box(P, 0, w, 23.28, 23.35, d-.1, .25)
    strip(f, P, 0, w, 7.77, 7.92, .33, d-.05)
    if centre:
        rail(f, .02, mid-5.43, 7.89, 8.71, .11, T, .29)
        rail(f, mid+5.43, w-.02, 7.89, 8.71, .11, T, .29)
    else:
        rail(f, .02, w-.02, 7.89, 8.71, .11, T, .29)
    posts = [mid-5.43, mid-1.8, mid+1.8, mid+5.43] if kind else np.arange(1, 7)*w/7
    for c in posts:
        if kind and abs(c-mid) < 2:
            shaft(f, c, 7.89, 21.23, .67, -.38 if centre else -.16, P, True)
        else:
            depth = .13 if kind else .035
            strip(f, P, c-.63, c+.63, 8.05, 19.88, depth, d)
            strip(f, T, c-.75, c+.75, 20.97, 21.22, depth+.21, d)
            f.relief(P, s.Polygon([(c-.63, 19.83), (c+.63, 19.83), (c+.77, 20.98), (c-.77, 20.98)]), d, depth+.12)
            for q in (-.52, 0, .52):
                f.bump(T, c+q, 20.67, .21, depth+.12, .17, 4)
            for j in range(-2, 3):
                x0 = c+j*.225
                panel(f, "shadow", x0-.016, x0+.016, 8.31, 19.84, .14 if kind else .047)
            strip(f, P, c-.72, c+.72, 7.88, 8.2, .29, d)
        strip(f, P, c-.29, c+.29, 7.83, 8.76, .31, -.15)
    if kind:
        for q in (-1, 1):
            a, b = (0, mid-5.1) if q < 0 else (mid+5.1, w)
            strip(f, P, a, b, 7.9, 21.22, -.04, d-.01)
            if centre:
                c = mid+q*8.35
                f.pilaster(P, c-.62, c+.62, 7.9, 21.24, .14, T, "corinthian")
                f.medallion("shadow", mid+q*7.03, 17.93, .66, -.02)
        f.pediment(T, mid-1.35, mid+1.35, 18.38, .52, d, d+.36, True, P)
    # Projecting corona over a recessed dentil course and a deep soffit.
    f.sweep(P, [(d-.04, 21.2), (.52, 21.2), (.52, 21.46), (.31, 21.54), (.31, 22.23),
                (.66, 22.31), (.66, 22.67), (1.29, 22.67), (1.29, 22.91), (1.51, 23),
                (1.51, 23.23), (1.31, 23.35), (d-.18, 23.35)], 0, w)
    panel(f, "shadow", 0, w, 22.32, 22.67, .68)
    for c in np.arange(.23, w, .49):
        panel(f, P, c-.14, c+.14, 22.36, 22.63, .72)
    if kind:
        pediment(f, -.25, w+.25, 23.34, 3.83 if centre else 2.73, .6, P)
        if centre:
            crest(f, mid, 23.62, .65, 1.26)
        else:
            roundel(f, mid, 24.46, .65, .82, P)
        h = 27.48 if centre else 25.99
        block(64 if centre else 56, x-.75, y0+.18, y1-.18, 23.28, h, P)
        strip(f, P, .08, w-.08, h-.38, h+.01, -.5, -1.2)
    else:
        rail(f, 0, w, 23.34, 24.64, .38, P, .36)
        for c in posts:
            f.box(P, c-.48, c+.48, 23.34, 24.65, .01, .73, (0,))
    if centre:
        # The balcony spans all three openings and projects on five stepped consoles.
        f.box(P, mid-5.5, mid+5.5, 7.47, 7.91, -.25, 2.25)
        rail(f, mid-5.47, mid+5.47, 7.9, 8.91, 2.11, T, .24)
        for c in np.linspace(mid-5.24, mid+5.24, 5):
            f.sweep(P, [(0, 6.41), (.48, 6.41), (.74, 6.81), (1.59, 7.03), (1.94, 7.03),
                        (2.05, 7.41), (2.17, 7.48), (0, 7.48)], c-.3, c+.3)
            f.box(T, c-.2, c+.2, 7.9, 8.95, 1.9, 2.31)
        for q in (-1, 1):
            for c in (mid+q*2.48, mid+q*5.83):
                strip(f, T, c-.4, c+.4, 6.42, 6.71, .48)
                strip(f, P, c-.3, c+.3, 5.81, 6.42, .135)
            f.medallion(P, mid+q*4.19, 5.65, .85, .02, .11)
            c = mid+q*5.39
            f.box(P, c-.09, c+.09, 7.88, 8.87, .08, 2.1)


for args in [(78.74, -29.23, -15.66, "end"), (77.36, -15.66, 15.85, ""), (79.82, 15.85, 34.64, "centre"),
             (77.48, 34.64, 65.16, ""), (79.06, 65.16, 78.46, "end")]:
    east_front(*args)
pole = front((71, 25.24), (71, 26.24), (0, 0))
pole.lathe(T, 0, 0, [(.21, 27.45), (.21, 28.2), (.12, 28.4), (.065, 37.7), (.15, 37.8), (.03, 38)], 8)


block(-21.7, 1.31, 16.94, 33.1, DEEP, 18.3)
block(-62.89, -44.8, -40.27, -27.56, DEEP, 7.72)


def relief(f, a, b, lo, hi, d):
    """Broken ridges of drapery across the shallow carved stone frieze."""
    panel(f, "shadow", a-.11, b+.11, lo-.11, hi+.11, d+.025)
    panel(f, B, a, b, lo, hi, d+.052)
    rng = np.random.default_rng(round(10*b))
    for c in np.linspace(a+.48, b-.48, round((b-a)/.36)):
        lean, span, height = rng.uniform([-.29, .21, .57], [.29, .41, .96])
        k = lo+(hi-lo)*height
        top = f.at(c+lean, k, d+.056)
        base = f.at(c-lean, lo+.07, d+.056)
        ridge = f.at(c, (k+lo)*.5, d+.16)
        left = f.at(c-span, k-.21, d+.06)
        right = f.at(c+span, lo+.25, d+.06)
        v = np.array([[base, right, ridge], [right, top, ridge], [top, left, ridge], [left, base, ridge]])
        m.add(B, v[:, ::-1] if f.flip else v)
        if rng.random() < .66:
            tip = f.at(c+span, k-.08, d+.059)
            edge = f.at(c+lean, k-.14, d+.21)
            v = np.array([[left, ridge, edge], [ridge, tip, edge], [tip, top, edge], [top, left, edge]])
            m.add(B, v[:, ::-1] if f.flip else v)


def west_bay(f, c, d=0):
    window(f, c, 2.15, 5.64, .88, d, P)
    window(f, c, 8.76, 12.94, 1.02, d)
    for q in (-1, 1):
        x = c+q*1.19
        strip(f, B, x-.11, x+.11, 8.64, 13.29, d+.22, d)
    strip(f, B, c-1.5, c+1.5, 13.1, 13.41, d+.41, d)


# Garden front. The two inner ranges rise a storey above the outer ranges.
for a, b, tall in [((-39.35, -21.33), (-39.19, -1.76), False), ((-40.61, 5), (-40.53, 18.57), True),
                   ((-40.89, 32.68), (-41.08, 46.78), True), ((-39.81, 53.34), (-39.44, 72.39), False)]:
    f = front(a, b, (0, 25))
    w = f.width
    for c in np.arange(.5, 3)*w/3:
        west_bay(f, c, .022)
        window(f, c, 19.56 if tall else 15, 21.51 if tall else 16.61, 1.01)
    if tall:
        relief(f, .64, w-.64, 14.64, 16.37, 0)
        strip(f, B, 0, w, 22.41, 22.84, .38)
    f.cornice(B, 0, w, 6.88, 7.72, .81, ends=False)
    rail(f, 0, w, 7.7, 8.54, .55, B, .39)
    strip(f, B, 0, w, 17.34, 17.98, .19)
    strip(f, B, 0, w, 17.81, 17.96, .4)
    f.cornice(B, 0, w, 17.97, 18.62, .66, ends=False)
    rail(f, 0, w, 18.59, 19.36, .13, B, .42)

for x, y, end, inner in [(-42.84, -27.58, -21.25, False), (-42.44, -1.8, 5.06, True),
                          (-42.34, 46.66, 53.36, True), (-42.54, 72.45, 79.22, False)]:
    f = front((x, y), (-43.22 if y < -20 else x, end), (0, 25))
    w = f.width
    window(f, w/2, 2.26, 5.43, .81)
    strip(f, B, -.17, w+.17, 7.38, 7.91, 2.14)
    for c in (.47, 1.62, w-1.62, w-.47):
        shaft(f, c, 7.91, 17.57, .466, 1.48, B, True)
    window(f, w/2, 8.72, 13.01, .97, .04)
    roundel(f, w/2, 15.67, .05, .78, B)
    strip(f, B, -.18, w+.18, 17.51, 18.41, 2.14)
    f.cornice(B, -.25, w+.25, 18.41, 18.92, .64, 1.92)
    strip(f, B, 0, w, 18.88, 19.68, 2.06, -.21)
    if inner:
        window(f, w/2, 20.1, 21.45, .94)
        strip(f, B, -.1, w+.1, 22.43, 22.86, .32)

# Five lights around the bow. Polygon chords carry the sashes, while the
# projecting base, entablature and copper cap follow the full curve.
bow = front((-41.12, 25.62), (-41.12, 26.62), (0, 25))


def arc(radius, count):
    return [bow.at(radius*np.cos(t), 0, radius*np.sin(t))[[0, 2]]*[1, -1] for t in np.linspace(0, np.pi, count+1)]


for radius, lo, hi in [(6.94, DEEP, 7.77), (5.71, 7.72, 18.1)]:
    ring = arc(radius, 15)
    m.prism(B, [*ring, (-40, ring[-1][1]), (-40, ring[0][1])], lo, hi)
    for j in range(1, 15, 3):
        f = front(ring[j], ring[j+1], (-41.12, 25.62))
        c = f.width/2
        if lo < 0:
            window(f, c, 1.78, 5.78, .87, 0, P)
        else:
            window(f, c, 8.53, 12.94, 1.04)
            strip(f, B, c-1.36, c+1.36, 13.03, 13.33, .35)
            roundel(f, c, 15.76, .02, .84, B)
bow.lathe(B, 0, 0, [(6.91, 7.1), (7.37, 7.38), (7.37, 7.83), (7.06, 7.88)], 20, half=True)
for a, b in zip(arc(7.06, 10), arc(7.06, 10)[1:]):
    f = front(a, b, (-41, 25))
    rail(f, 0, f.width, 7.77, 8.56, 0, B)
for x, y in arc(6.72, 5):
    shaft(bow, y-25.62, 7.82, 17.64, .51, -41.12-x, B, True)
bow.lathe(B, 0, 0, [(5.6, 17.56), (7.43, 17.56), (7.56, 17.83), (7.56, 18.61), (7.9, 18.89),
                    (7.9, 19.22), (7.31, 19.3), (7.31, 19.97), (6.95, 20.06), (.01, 20.06)], 24, half=True)
bow.lathe(B, 0, 0, [(7.55, 17.84), (7.72, 17.86), (7.72, 18.01), (7.55, 18.02)], 20, half=True)
for c in (-7.48, 7.48):
    strip(bow, B, c-.42, c+.42, 7.73, 17.56, .32, -.66)
    strip(bow, B, c-.52, c+.52, 7.71, 8.19, .45, -.66)
    strip(bow, B, c-.54, c+.54, 16.91, 17.64, .54, -.66)
dome = [(6.75, 20), (5.86, 21.33), (4.29, 22.46), (2.48, 23.13), (.03, 23.39)]
bow.lathe("copper", 0, 0, dome, 24, half=True)
for t in np.linspace(0, np.pi, 9):
    points = [bow.at((r+.03)*np.cos(t), h+.03, (r+.03)*np.sin(t)) for r, h in dome]
    for a, b in zip(points, points[1:]):
        offset = np.array([-np.cos(t), 0, np.sin(t)])*.046
        m.add("lead", [[a-offset, a+offset, b+offset], [a-offset, b+offset, b-offset]])
block(-41.12, -30.6, 18.55, 32.71, 19.3, 25.81)
relief(bow, -6.2, 6.2, 23.31, 24.99, 0)
strip(bow, B, -7.26, 7.26, 25.5, 25.97, .33)

# Garden retaining wall, stair and urns on the piers. The terrace is solid
# down to the smoothed terrain. Its collision line follows the outer edge.
# A slight fall towards the steps clears the hummock in the smoothed ground.
terrace = [(-61.8, -27.57, 2.11), (-39.18, -27.57, 2.67), (-39.18, 79.23, 2.67), (-61.8, 79.23, 2.11)]
m.hexa(B, [(x, DEEP, -y) for x, y, h in terrace] + [(x, h, -y) for x, y, h in terrace], (0,))
block(-64.9, -61.8, 17.1, 33.1, DEEP, 2.11, B, P)
for k in range(10):
    block(-67.7+.28*k, -67.41+.28*k, 17.1, 33.1, -.4, .48+.163*k, B, P)
for y0, y1 in ((-27.57, 17.1), (33.1, 79.23)):
    f = front((-61.8, y0), (-61.8, y1), (0, 0))
    rail(f, 0, f.width, 2.11, 3.19, 0, B, .4)
    for c in np.linspace(.31, f.width-.31, 6):
        f.box(B, c-.33, c+.33, 2.11, 3.22, -.34, .34)
        f.lathe(B, c, 0, [(.17, 3.22), (.43, 3.61), (.48, 3.88), (.06, 3.81)], 6)


def doric(f, c, lo, hi, d, r, mat, fluted=False):
    f.lathe(mat, c, d, [(r, lo), (.8*r, hi-.75*r), (1.19*r, hi-.27*r)], 9 if fluted else 6, flutes=fluted)
    f.box(mat, c-1.25*r, c+1.25*r, hi-.27*r, hi, d-1.25*r, d+1.25*r, (1,))


def roof(x0, x1, y0, y1, eave, ridge, hip, mat="lead", across=False):
    """A hipped or gabled roof with a narrow flat ridge."""
    dx, dy = (hip, (y1-y0)/2-.06) if not across else ((x1-x0)/2-.06, hip)
    def corners(x, y, h):
        return [(x0+x, h, -y0-y), (x1-x, h, -y0-y), (x1-x, h, -y1+y), (x0+x, h, -y1+y)]
    m.hexa(mat, corners(0, 0, eave)+corners(dx, dy, ridge), (0,))


def bays(f, n, rows, mat=B, offset=0):
    """Secondary elevations, with a continuous lintel at each floor."""
    for lo, hi in rows:
        strip(f, mat, 0, f.width, hi+.12, hi+.3, offset+(.075 if hi < 6 else .22), offset)
        for c in (np.arange(n)+.5)*f.width/n:
            r = min(.86, .23*f.width/n)
            sash(f, c, lo, hi, r, offset+.047)
    strip(f, mat, 0, f.width, rows[-1][1]+.61, rows[-1][1]+.92, offset+(.1 if rows[-1][1] < 5.4 else .43), offset)


# The Grand Entrance. A double order below the shallow copper gable.
portico = front((1.31, 16.94), (1.31, 33.1), (-10, 25))
w = portico.width
roof(-21.7, 2.48, 16.94, 33.1, 18.28, 21.5, 0, "copper")
pediment(portico, -.15, w+.15, 18.44, 3.1, 1.31, B)
roundel(portico, w/2, 19.77, 1.36, .97, B)
for lo, hi in [(DEEP, 6.47), (7.47, 17.35)]:
    panel(portico, "shadow", 0, w, lo, hi, .02)
    for c in np.linspace(.64, w-.64, 4):
        for x in (c-.53, c+.53):
            doric(portico, x, lo, hi, .53, .435, B)
    for c in np.linspace(3.1, w-3.1, 3):
        window(portico, c, max(lo+.23, -.55), hi-1.07, 1.15, .04)
    strip(portico, B, -.16, w+.16, hi, hi+.75, 1.2)
    portico.cornice(B, -.22, w+.22, hi+.75, hi+1.07, .54, .96)
for y, x in ((16.94, 1.31), (33.1, 1.31)):
    f = front((-8.36, y), (x, y), (-8, 25))
    bays(f, 3, [(.64, 5.87), (8.3, 16.23)])
    for c in (1, 4.84, 8.95):
        strip(f, B, c-.41, c+.41, 7.17, 17.4, .3)
    strip(f, B, 0, f.width, 17.29, 18.34, .49)

# Quadrangle. Low glazed lean-tos run along the foot of the side ranges.
for a, b in [((-6.11, -12.29), (14.45, -12.18)), ((36.69, -12.13), (63.41, -12.44)),
             ((-6.12, 61.53), (14.38, 61.32)), ((36.7, 61.43), (63.44, 61.45))]:
    f = front(a, b, (0, -25 if a[1] < 0 else 80))
    bays(f, 6 if f.width < 23 else 8, [(.39, 5.59)])
    f.sweep("glass", [(.16, 7.11), (-3.6, 8.34)], 0, f.width, False)
    for c in np.linspace(0, f.width, 15):
        f.sweep(P, [(.16, 7.15), (-3.6, 8.38)], c-.04, c+.04, False)
for a, b, n in [((-12.27, -14.76), (14.46, -14.56), 6), ((36.72, -14.77), (55.25, -15.2), 5),
                ((-13.41, 66.02), (14.3, 65.59), 7), ((36.73, 65.45), (55.13, 65.4), 5),
                ((14.52, -10.78), (36.74, -11.04), 5), ((14.38, 61.32), (36.7, 61.43), 5)]:
    f = front(a, b, (0, -25 if a[1] < 0 else 80))
    rows = [(8.04, 12.73), (14.68, 16.72)]
    bays(f, n, ([(.7, 5.76)]+rows if n == 5 and 14 < a[0] < 15 else rows))
    f.cornice(B, 0, f.width, 17.88, 18.58, .63)
for a, b in [((-8.36, 4.17), (-8.39, 16.94)), ((-8.36, 33.06), (-8.56, 46.33))]:
    f = front(a, b, (-20, 25))
    bays(f, 3, [(.82, 5.49), (8.21, 12.96), (15.68, 17.67)])
    relief(f, .71, f.width-.71, 19.72, 21.44, 0)
    f.cornice(B, 0, f.width, 21.91, 22.76, .61)
for y in (-1.81, 46.28):
    f = front((-5.46, y), (-5.46, y+(5.85 if y < 0 else 6.42)), (-10, y))
    bays(f, 1, [(1, 5.51), (8.2, 13.1), (19.71, 21.37)], offset=.049)
    for c in (.7, 5.73):
        shaft(f, c, 7.68, 17.83, .47, .5, B)
    strip(f, B, 0, f.width, 17.81, 18.59, 1.14)
    strip(f, B, 0, f.width, 7.19, 7.69, 1.1)

for a, b, n in [((63.38, -15.24), (63.32, 15.74), 7), ((63.57, 34.82), (63.61, 65.39), 7),
                ((60.67, 18.93), (60.61, 30.9), 3)]:
    f = front(a, b, (70, 25))
    bays(f, n, [(8.13, 12.76), (15, 18.31), (20, 21.64)], P)
    strip(f, P, 0, f.width, 7.29, 7.96, .49)
    for c in (np.arange(n)+.5)*f.width/n:
        flat(f, "iron" if n == 3 else "glass", f.opening(c, 1.38, -.61 if n == 3 else .8, 5.86, True, 8), .058)
        strip(f, P, c-1.66, c+1.66, 4.29, 4.45, .077)


# Low garden pavilions. Six columns across the gable and glazed returns.
for x, y, length, width, side in [(-62.89, -40.27, 18.1, 12.71, 1), (-63.36, 79.24, 30.4, 13.35, -1)]:
    f = front((x, y), (x, y+width), (0, 25))
    roof(x-.3, x+length, y-.14, y+width+.14, 7.68, 10.46, 0)
    strip(f, B, -.22, width+.22, 7.1, 7.84, .88)
    pediment(f, -.5, width+.5, 7.83, 2.55, .69, B)
    roundel(f, width/2, 8.91, .74, .76, B)
    for c in np.linspace(.61, width-.61, 6):
        doric(f, c, 1.61, 7.21, .4, .35, B)
    strip(f, B, 0, width, DEEP, 1.78, .79)
    for c in np.linspace(1.82, width-1.82, 5):
        sash(f, c, 1.73, 6.94, .93, .06, True)
    y1 = y+width if side == 1 else y
    g = front((x, y1), (x+length, y1), (x, y+width/2))
    n = round(length/3.07)
    for c in (np.arange(n)+.5)*length/n:
        sash(g, c, 1.9, 6.87, 1.21, .08, True)
        strip(g, B, c-1.57, c-1.2, 1.8, 7.07, .11)
    strip(g, B, 0, length, 7.06, 7.79, .44)
    h = front((x, y1-side*width), (x+length, y1-side*width), (x, y+width/2))
    for c in (np.arange(n)+.5)*length/n:
        flat(h, "glass", h.opening(c, .92, 2.05, 6.81, True, 6), .1)


# The two screens in the forecourt. The inner pairs are crowded round the gate.
for x, y, gate in [(55.1, -67, -47.16), (55.2, 78.55, 97.27)]:
    f = front((x, y), (x, y+38), (0, 25))
    c = gate-y
    flat(f, "iron", f.opening(c, 1.8, -1.6, 5.52, True), .04)
    for q in (-1, 1):
        for j in (2.29, 3.44, 7.18, 10.97, 14.72, 18.4):
            doric(f, c+q*j, DEEP, 6.19, 1.06, .46, P)
    strip(f, P, 0, 38, 6.14, 7.24, 1.76)
    strip(f, P, 0, 38, 7.2, 7.48, 1.92)
    rail(f, 0, c-3.9, 7.45, 8.38, 1.42, P, .36)
    rail(f, c+3.9, 38, 7.45, 8.38, 1.42, P, .36)
    strip(f, P, c-3.93, c+3.93, 6.04, 8.57, 2.66)
    strip(f, "shadow", c-4.11, c+4.11, 7.06, 7.36, 2.86)
    strip(f, P, c-4.16, c+4.16, 7.31, 7.49, 2.97)
    strip(f, P, c-4, c+4, 8.47, 8.69, 2.77)
    strip(f, P, c-1.26, c+1.26, 8.66, 9.11, 2.41)
    crest(f, c, 8.56, 2.16, 1.18, True)
    for u in (c-.84, c+.84):
        panel(f, "lead", u-.79, u+.79, .08, 4.56, .068)
        for h in (.18, 1.66, 3.14):
            panel(f, "iron", u-.73, u+.73, h, h+1.34, .092)

# King's Gallery. The front row of fluted columns and the two returns stand
# within the small projection on Buckingham Gate.
gallery = front((-64.6, -92), (-57.5, -92), (-60, -80))
for x in (.58, 1.96, 5.14, 6.52):
    doric(gallery, x, DEEP, 4.28, 5.69, .45, P, True)
for d in (.55, 2.23, 3.97):
    for x in (.58, 6.52):
        doric(gallery, x, DEEP, 4.28, d, .45, P, True)
panel(gallery, "iron", 1.92, 5.18, -1.2, 3.97, .06)
gallery.box(P, -.06, 7.16, 4.27, 4.81, -.21, 6.28)
gallery.box("iron", -.04, 7.14, 4.81, 5.45, -.16, 6.22)
gallery.gable(P, -.05, 7.15, 5.45, 1.43, -.13, 6.35)
flat(gallery, "iron", s.Polygon([(2, 5.45), (5.1, 5.45), (5.1, 6.23), (3.55, 6.86), (2, 6.23)]), 6.39)
for x in (0, 7.1):
    gallery.beam("iron", (x, 5.42), (3.55, 6.88), .27, .44, 6.37)
roof(-64.77, -57.33, -98.23, -90.71, 5.44, 6.93, 0, "copper", True)
block(-64.65, -57.48, -92, -90.92, DEEP, 5.44, P)
block(-57.5, -49.04, -98.22, -90.9, DEEP, 5.25, P)
roof(-57.51, -49.04, -98.22, -90.9, 5.24, 6.17, 2.6, "copper")
g = front((-57.5, -98.22), (-49.04, -98.22), (-50, -80))
strip(g, P, 0, g.width, 4.86, 5.28, .13)
for h in np.arange(0, 5, .54):
    panel(g, "shadow", 0, g.width, h, h+.036, .016)
for c in (1.82, 5.91):
    panel(g, "shadow", c-.74, c+.74, 1.2, 4.27, .04)
    for h in np.arange(1.4, 4.1, .61):
        for k in (-1, 1):
            flat(g, P, s.Polygon([(c-.67, h), (c+.67, h+.58*k), (c+.67, h+.58*k+.09), (c-.67, h+.09)]), .075)
for c in (.21, 2.07, 5.03, 6.89):
    panel(gallery, "lead", c-.15, c+.15, 4.84, 5.44, 6.25)
gallery.lathe("copper", 3.55, 6.19, [(.18, 6.84), (.24, 7.01), (.04, 7.22)], 6)


# The pale returns have four bays and the same giant order as the main elevation.
for y in (-29.23, 78.5):
    f = front((55.6, y+.038 if y > 0 else y), (77.76, y-.038 if y > 0 else y), (70, 0))
    bays(f, 4, [(1.48, 4.1), (8.49, 11.99), (14.81, 17.81), (19.91, 20.78)], P, .02)
    for h in np.arange(.5, 7, .5):
        panel(f, "shadow", 0, 22.16, h, h+.045, .06)
    for c in (1, 5.84, 11.08, 16.32, 21.16):
        strip(f, P, c-.55, c+.55, 7.8, 20.5, .34)
        strip(f, T, c-.73, c+.73, 20.5, 21.28, .51)
    for c in (np.arange(4)+.5)*5.54:
        f.gable(T, c-1.49, c+1.49, 12.64, .72, 0, .45)
    f.cornice(P, 0, 22.16, 7.14, 7.87, .66)
    f.cornice(P, 0, 22.16, 21.4, 23.35, .82)
    rail(f, 0, 22.16, 7.88, 8.69, .37, P, .41)

for a, b, n in [((-33, 79.22), (9.15, 79.22), 10), ((9.16, 76.74), (55.44, 76.85), 11),
                ((6.47, -36.43), (6.42, -58.1), 5), ((6.88, -23.04), (43.44, -23.4), 9),
                ((-43.21, -83.84), (-7.85, -84.28), 9), ((-44.68, -59.71), (-7.7, -59.79), 8)]:
    f = front(a, b, (0, 0))
    if -24 < a[1] < -23:
        bays(f, n, [(14.85, 16.71)])
    elif a[1] < -80:
        bays(f, n, [(1.03, 4.67), (6.16, 10.45)])
    elif a[1] < -59:
        bays(f, n, [(14.22, 18.61)])
        for c in (np.arange(n)+.5)*f.width/n:
            f.gable(B, c-1.52, c+1.52, 18.92, .59, -.22, .43)
        f.cornice(B, 0, f.width, 21.1, 22.4, .72)
    else:
        bays(f, n, [(1.32, 5.22), (8.42, 12.61), (14.85, 16.71)])
        f.cornice(B, 0, f.width, 17.76, 18.54, .65)

for a, b, n in [((44.31, -36.55), (56.68, -36.55), 3), ((6.47, -36.43), (44.31, -36.55), 10),
                ((-7.82, -77.12), (6.44, -77.07), 3), ((-64.85, -91.02), (-64.78, -67.2), 6)]:
    bays(front(a, b, (0, 0)), n, [(1.12, 5.68)])


# Returns above the lower roofs and across the end of the Ballroom.
for a, b, n, lo, hi in [((-44.68, -59.36), (-44.23, -38.87), 5, 11.97, 19.02),
                         ((-38.2, 53.3), (-13.6, 53.05), 5, 19.83, 21.52),
                         ((-33.01, 79.23), (-42.54, 79.21), 2, 9.12, 15.43),
                         ((13.82, 79.82), (39.86, 79.82), 6, 1.74, 5.56),
                         ((-62.67, -67.25), (-62.93, -46.77), 5, 2.2, 5.37),
                         ((-58.49, -46.64), (-58.5, -40.27), 2, 2.15, 5.22)]:
    f = front(a, b, (0, 0))
    bays(f, n, [(lo, hi)])
    if hi > 18:
        f.cornice(B, 0, f.width, 21.83, 22.58, .6)

# The Ballroom has a broad hipped slate roof with a shallow crown and finials.
roof(-44.58, -7.77, -59.58, -39.05, 22.26, 25.95, 6.46)
block(-38.81, -13.35, -50.09, -48.19, 25.49, 26.05, "lead")
for y in (-58.93, -39.65):
    f = front((-44.09, y), (-8.21, y), (-20, -49))
    strip(f, B, 0, f.width, 22.28, 22.8, .36, -.31)
    for c in np.linspace(.23, f.width-.23, 10):
        f.lathe(P, c, .1, [(.18, 22.79), (.24, 23.15), (.035, 23.52)], 5)
roof(-43.12, -7.87, -83.99, -70.61, 12.08, 15.36, 5.3)
roof(-37.81, -11.57, -66.85, -59.76, 12.08, 14.36, 3.48)
roof(-62.66, -45.19, -77.8, -46.72, 7.34, 9.88, 5.7, across=True)
roof(-7.62, 6.42, -58.1, -25.1, 18.53, 20.23, 4, across=True)
roof(7, 43.21, -36.43, -28.2, 7.3, 9.39, 2.51)
roof(44.46, 55.15, -68.2, -36.38, 7.29, 8.76, 2.3, across=True)


def lantern(x, y, length, width, h, rise, across=False):
    block(x, x+length, y, y+width, h-.1, h+.29, P)
    roof(x, x+length, y, y+width, h+.28, h+rise, .37, "glass", across)
    f = front((x, y), (x, y+width), (x-1, y)) if across else front((x, y), (x+length, y), (x, y-1))
    half = (length if across else width)/2
    for c in np.arange(.65, f.width-.4, 1.56):
        f.sweep(P, [(half*2, h+.34), (half, h+rise+.04), (0, h+.34)], c-.044, c+.044, False)


for x, y, a, b, h in [(-29, 2, 6.3, 40, 19.55), (-38.4, 6, 4.2, 11, 22.75), (-38.4, 34, 4.2, 11, 22.75),
                       (68.5, -14, 4.6, 28, 23.3), (68.5, 36, 4.6, 27, 23.3), (-38, 20, 4.4, 10.3, 25.81)]:
    lantern(x, y, a, b, h, 1.34, True)
for x, y, a, b, h in [(-13, 69, 49, 3.1, 18.45), (-5, -21, 52, 3.44, 18.55), (-30, -27, 11, 6.1, 18.55),
                       (-27.8, 47.62, 6.1, 3.62, 22.75), (-27.8, -.88, 6.1, 3.62, 22.75)]:
    lantern(x, y, a, b, h, 1.62)

# Chimney stacks run in pairs either side of the long roof lights.
for y, h in [(66.82, 18.45), (74.51, 18.45), (-22.06, 18.55), (-16.51, 18.55)]:
    for x in (-6, 6, 16, 27, 36, 48):
        block(x, x+1.62, y, y+.93, h-.04, h+2.04)
        block(x-.13, x+1.75, y-.13, y+1.06, h+2.04, h+2.26, P)
for y in (-14.1, 14.44, 35.04, 61.48):
    block(63.96, 68.3, y, y+2.66, 23.29, 27.43, P)
    block(63.73, 68.54, y-.24, y+2.9, 27.41, 27.79, P)
for y in (16.41, 31.3):
    block(64.4, 76.74, y, y+2.77, 27.44, 27.82, P)
for y in (-28.44, 65.99):
    roof(56.4, 77.4, y, y+11.98, 25.94, 26.49, 2.5)

# The walls round the quadrangle, on the outer wings and behind the screens are mostly in shade, where this stone looks
# too dark. Give them a lighter tone of it. The garden front is west of x = -30, and the main front east of 62.
v = np.concatenate(m.tris[B])
east = v[..., 0].max(axis=1)
court = (east > -30) & (east < 62)
recess = np.concatenate(m.tris.pop("shadow"))
front_recess = recess[..., 0].max(axis=1) > 55
m.tris["lead"].append(recess[front_recess])
m.tris[B], m.tris["stone:court"] = [v[~court], recess[~front_recess]], [v[court]]

# Turn the finished model 35 degrees anticlockwise in British National Grid.
angle = np.deg2rad(35)
co, si = np.cos(angle), np.sin(angle)
for name, chunks in m.tris.items():
    if chunks:
        v = np.concatenate(chunks)
        # The pointed ends of the kit gables collapse to a single vertex.
        v = v[np.linalg.norm(np.cross(v[:, 1]-v[:, 0], v[:, 2]-v[:, 0]), axis=1) > 1e-7]
        v[..., [0, 2]] = v[..., [0, 2]] @ np.array([[co, -si], [si, co]])
        m.tris[name] = [v]
m.save(Path(__file__).with_suffix(".glb"))
