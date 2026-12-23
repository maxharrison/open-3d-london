"""Elizabeth Tower. Grid and setbacks from OSM way/123557148 and its parts.
The west view from Methodist Central Hall sets the courses and roof slopes.
The restored clock and ironwork follow the close views by Nate Loper, Ryan
Hodnett and Julian Herzog. All heights are above the base of the tower."""

from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

m = Model({"stone": (0xd1b78e, 0, .8), "ashlar": (0xe8d4b3, 0, .8), "recess": (0xac906c, 0, .85),
           "iron": (0x62656c, .14, .58), "shadow": (0x283442, 0, .8), "opal": (0xfffef8, 0, .4),
           "blue": (0x103f73, .1, .55), "gold": (0xffcc62, .32, .36)})

# Each front starts on the axis, with positive distances to the viewer's right.
centre = np.array([0, -.35])  # relative to 530270, 179641
east = np.array([.9964, -.0845])
north = np.array([.0845, .9964])
faces = [Front(m, centre, centre + a, centre + b)
         for a, b in ((east, north), (north, -east), (-east, -north), (-north, east))]


def course(name, profile):
    """Mitred square courses, including the sloping faces of the two roofs."""
    for f in faces:
        for (r, h), (u, k) in zip(profile, profile[1:]):
            a, b = f.at(-r, h, r), f.at(r, h, r)
            c, d = f.at(u, k, u), f.at(-u, k, u)
            m.add(name, [[a, b, c], [a, c, d]])


def flat(f, name, shape, d):
    f.relief(name, shape, d, d, "none")


def arch(x, r, bottom, top):
    return s.Polygon([(x - r, bottom), (x + r, bottom), (x + r, top - 1.35*r),
                      (x + .81*r, top - .69*r), (x, top), (x - .81*r, top - .69*r), (x - r, top - 1.35*r)])


def diamond(f, name, x, h, r, t, d):
    flat(f, name, s.Polygon([(x - r, h), (x, h - t), (x + r, h), (x, h + t)]), d)


def spike(f, name, x, d, h, r, rise):
    base = [f.at(x + a*r, h, d + b*r) for a, b in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    m.add(name, [[a, b, f.at(x, h + rise, d)] for a, b in zip(base, base[1:] + base[:1])])


def gable(f, name, x, w, h, rise, back, front):
    """One triangular front and two pitched planes."""
    a, b, c = f.at(x - w, h, front), f.at(x + w, h, front), f.at(x, h + rise, front)
    d, e, g = f.at(x - w, h, back), f.at(x + w, h, back), f.at(x, h + rise, back)
    m.add(name, [[a, b, c], [a, c, g], [a, g, d], [c, b, e], [c, e, g]])


def shaft(f):
    # Seven narrow bays. The middle and end bays are blind. The south wall
    # meets the Palace, so its lower two tiers are hidden by the link roof.
    for q in (-1, 1):
        x = q * 5
        f.box("stone", x - .48, x + .48, -2, 6.9, 5.5, 6.65 if f is faces[0] else 6.94, (0, 4))
        f.box("stone", x - .37, x + .37, 6.9, 17.3, 5.6, 6.61, (0, 4))
        gable(f, "stone", x, .42, 17.3, .84, 5.7, 6.62)
        gable(f, "ashlar", x, .49, 17.29, .97, 6.52, 6.72)
        gable(f, "recess", x, .32, 17.32, .68, 6.71, 6.74)
        f.lathe("ashlar", x, 6.61, [(.082, 18), (.08, 18.67), (.15, 18.72), (.025, 19.1)], 5)
        f.box("stone", x - .25, x + .25, 17.4, 48.4, 5.83, 6.36, (0, 1, 4))
        for a in (3.92, 4.47, 5.67):
            f.box("ashlar", q*a - .068, q*a + .068, 2.4, 48, 5.75, 6.08, (0, 1, 4))
        for h in (7, 8.9, 10.8, 16.6, 19.65, 27, 28.8, 36.2, 38, 47.45):
            d = 6.68 if h < 17 else 6.43
            f.box("ashlar", x - .42, x + .42, h - .08, h + .065, 5.95, d, (4,))
    for x in np.arange(-2.5, 3) * 1.11:
        f.box("stone", x - .135, x + .135, 2.6, 47.65, 5.46, 5.78, (0, 1, 4))
        f.box("ashlar", x - .06, x + .06, 2.6, 47.65, 5.77, 5.84, (0, 1, 4))

    for h, k in ((3, 8.9), (10.8, 16.6), (19.65, 27), (28.8, 36.2), (38, 47.3)):
        if f is faces[0] and h < 19:
            continue
        openings = []
        for i in range(-3, 4):
            x = 1.11*i
            top = k - (1.7 if h == 38 else .62 if h > 19 else .3)
            window = abs(i) in (1, 2)
            # Splayed reveals run from the lip straight to the recessed panel.
            shape = arch(x, .278, h + .17, top)
            openings.append(shape)
            inner = arch(x, .134 if window else .212, h + .26, top - .16)
            a = f.map(shape.exterior.coords, 5.625)
            b = f.map(inner.exterior.coords, 5.535)
            m.add("stone", np.stack([a[:-1], a[1:], b[1:]], 1))
            m.add("stone", np.stack([a[:-1], b[1:], b[:-1]], 1))
            if window:
                flat(f, "shadow", inner, 5.535)
                for y in ((top + h) / 2, top - .83 if h < 19 else top - .48):
                    f.box("ashlar", x - .164, x + .164, y - .054, y + .054, 5.53, 5.61, (3, 4, 5))
            else:
                diamond(f, "recess", x, (top + h)/2, .116, .176, 5.55)
            if h > 19:
                diamond(f, "recess", x, top + .2, .19, .23, 5.65)
                diamond(f, "ashlar", x, top + .2, .086, .12, 5.67)
        flat(f, "stone", s.box(-3.855, h, 3.855, k).difference(s.union_all(openings)), 5.625)

    for h, k in ((8.9, 10.8), (16.6, 19.65), (27, 28.8), (36.2, 38)):
        for i in range(-3, 4):
            x = i*1.11
            panel = arch(x, .295, h + .18, k - .12)
            flat(f, "recess", panel, 5.54)
            flat(f, "stone", arch(x, .235, h + .25, k - .26), 5.58)
            for y in np.linspace(h + .53, k - .56, 3 if h == 16.6 else 2):
                diamond(f, "recess", x, y, .156, .298, 5.6)
                diamond(f, "stone", x, y, .102, .19, 5.62)

    # Stepped corbels carry the projecting clock chamber.
    for i in range(-3, 4):
        x = i*1.11
        flat(f, "recess", arch(x, .39, 46.33, 47.28), 5.65)
        flat(f, "stone", arch(x, .3, 46.32, 47.08), 5.68)
    for i in range(-3, 5):
        x = (i - .5)*1.11
        f.sweep("stone", [(5.65, 45.65), (5.92, 46.18), (5.92, 46.4), (6.21, 46.67),
                          (6.21, 46.91), (6.5, 47.1), (6.5, 47.65), (5.52, 47.65)], x - .16, x + .16)
        f.box("ashlar", x - .21, x + .21, 47.29, 47.54, 6.35, 6.59, (4,))
        diamond(f, "recess", x, 47.42, .115, .118, 6.6)


course("stone", [(6.1, -2), (6.1, 2.42), (5.52, 3), (5.52, 47.48), (6.56, 47.94)])
for h in (8.9, 10.8, 16.6, 19.65, 27, 28.8, 36.2, 38):
    course("ashlar", [(5.5, h - .15), (5.93, h - .045), (5.93, h + .06), (5.5, h + .14)])
for f in faces:
    f.box("stone", 3.84, 5.95, 2.4, 47.95, 3.84, 5.95, (0, 1))
    shaft(f)
    if f in faces[1:3]:
        for x in (-2.22, 2.22):
            f.box("ashlar", x - .56, x + .56, -1, 2.3, 6, 6.19, (4,))
            flat(f, "shadow", s.box(x - .38, -1, x + .38, 2.1), 6.21)
            for q in (-.19, .19):
                flat(f, "iron", s.box(x + q - .16, -1, x + q + .16, 2.02), 6.23)

# The western plinth adjoins the low arcade. The short southern link continues
# the two Palace roof planes to the tower wall.
faces[3].box("stone", -6.47, 6.49, -2, 6, 5.3, 6.68)
# The Palace datum is 0.76 m lower. Its two skillion roofs reach the
# boundary at different heights even where they meet on the ridge.
f = faces[0]
f.box("stone", -5.02, 5.27, -2, 19.24, 5.35, 6.94)
for a, b, left, right in ((-5.02, .12, 19.27, 22.48), (.12, 5.27, 23.27, 19.41)):
    m.hexa("iron", [f.at(x, h, d) for l, r in ((19.22, 19.22), (left, right))
                    for x, h, d in ((a, l, 6.94), (b, r, 6.94), (b, r, 5.38), (a, l, 5.38))], (0, 4))


def strip(f, name, p, q, width, d):
    """A flat strip in the plane of a dial or grille."""
    a, b = np.array(p), np.array(q)
    v = b - a
    n = np.array([-v[1], v[0]]) * (.5 * width / np.linalg.norm(v))
    l, r, u, w = f.map([a - n, b - n, b + n, a + n], d)
    m.add(name, [[l, r, u], [l, u, w]])


def dial(f):
    h = 56
    f.box("ashlar", -4.12, 4.12, 51.88, 60.12, 6.54, 6.767, (4,))
    for r, name, d in ((4.07, "gold", 6.78), (3.98, "ashlar", 6.8), (3.9, "gold", 6.82), (3.82, "recess", 6.84)):
        flat(f, name, s.box(-r, h - r, r, h + r), d)

    # Work clockwise from the twelve. The radial bars and hands sit in
    # front of the glass, which is recessed inside a bevelled gold bezel.
    def polar(r, angle):
        a = np.radians(angle)
        return np.array([r*np.sin(a), h + r*np.cos(a)])

    def ring(name, r, u, depth, front, count=60):
        t = np.arange(count + 1) * (360 / count)
        a, b = f.map(polar(r, t).T, depth), f.map(polar(u, t).T, front)
        m.add(name, np.stack([a[:-1], a[1:], b[1:]], 1))
        m.add(name, np.stack([a[:-1], b[1:], b[:-1]], 1))

    ring("gold", 3.68, 3.81, 7.01, 6.84)
    ring("ashlar", 3.56, 3.68, 7.025, 7.01)
    ring("gold", 3.51, 3.56, 6.875, 7.025)
    flat(f, "opal", s.Polygon(polar(3.53, np.arange(0, 360, 6)).T), 6.87)
    for r, width in ((3.38, .082), (3.02, .074), (2.87, .055), (2.13, .062), (2, .056)):
        ring("blue", r - width/2, r + width/2, 6.9, 6.9, 48 if r < 3 else 60)
    for a in range(0, 360, 6):
        strip(f, "blue", polar(2.94, a), polar(3.47, a), .101 if a % 30 == 0 else .046, 6.915)
        if a % 30 == 0:
            diamond(f, "blue", *polar(3.18, a), .125, .15, 6.93)

    # Roman hour marks and the leaded star in the middle of the opal glass.
    for i, digits in enumerate(("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
        for j, digit in enumerate(digits):
            a = 30*i + (j - (len(digits) - 1)/2)*4.7
            if digit == "I":
                strip(f, "blue", polar(2.14, a), polar(2.86, a), .094, 6.92)
            else:
                for sign in (-1, 1):
                    strip(f, "blue", polar(2.14, a - sign*(2 if digit == "X" else 0)), polar(2.86, a + sign*2), .069, 6.925)
        for q in (-1, 1):
            a = i*30
            strip(f, "gold", polar(.23, a), polar(1.06, a + q*15), .024, 6.901)
            strip(f, "gold", polar(1.06, a + q*15), polar(2, a), .027, 6.901)
            strip(f, "gold", polar(.64, a + q*15), polar(1.5, a), .024, 6.904)
            strip(f, "gold", polar(1.5, a), polar(2, a + q*15), .024, 6.904)

    for q in (-1, 1):
        for t in (-1, 1):
            x, y = q*3.15, h + t*3.15
            flat(f, "gold", s.Point(x, y).buffer(.565, 4), 6.86)
            flat(f, "blue", s.Point(x, y).buffer(.49, 4), 6.88)
            for angle in np.arange(8)*np.pi/4:
                v, n = np.array([np.cos(angle), np.sin(angle)]), np.array([-np.sin(angle), np.cos(angle)])
                c = np.array([x, y])
                flat(f, "gold", s.Polygon([c, c + .31*v + .114*n, c + .55*v, c + .31*v - .114*n]), 6.905)
            f.bump("gold", x, y, .21, 6.91, .14, 8)
            for a, b in ((2.17, 3.51), (3.51, 2.17)):
                delta = np.array([q*.52, 0]) if a < b else np.array([0, t*.52])
                mid = np.array([a*q, h + t*b])
                for sign in (-1, 1):
                    tip = mid + sign*delta
                    for side in (-1, 1):
                        strip(f, "gold", tip, mid + side*delta[::-1]*.38, .045, 6.874)
                diamond(f, "gold", *mid, .125, .125, 6.89)

    # Ten past ten. The short hand has advanced five degrees past ten.
    for angle, d, contour in (
        (305, 6.99, [(-.55, 0), (-.36, .17), (.5, .1), (1.14, .185), (1.32, .1),
                     (1.52, .245), (1.73, .18), (2.06, 0)]),
        (60, 7.08, [(-.49, 0), (-.27, .16), (.43, .105), (2.99, .058), (3.43, 0)])):
        v = polar(1, angle + 90) - [0, h]
        shape = s.Polygon([polar(r, angle) + w*v for r, w in contour] +
                          [polar(r, angle) - w*v for r, w in contour[-2:0:-1]])
        f.relief("blue", shape, d - .06, d)
    f.bump("blue", 0, h, .24, 7.04, .18, 10)
    f.bump("gold", 0, h, .095, 7.19, .05, 8)


def clock_stage(f):
    # Paired lancets below the dial sit in seven deeply cut arches.
    holes = []
    for i in range(-3, 4):
        x = 1.16*i
        opening = arch(x, .466, 48.88, 51.02)
        holes.append(opening)
        flat(f, "recess", opening, 6.245)
        for q in (-1, 1):
            flat(f, "shadow" if i % 2 else "stone", arch(x + .19*q, .151, 49.07, 50.45), 6.27)
            flat(f, "ashlar", s.Polygon([(x + q*.465, 50.3), (x + q*.23, 50.53),
                                         (x + q*.22, 50.82), (x + q*.45, 50.67)]), 6.654)
        flat(f, "ashlar", opening.buffer(.055, join_style="mitre").difference(opening), 6.651)
        f.box("ashlar", x - .5, x + .5, 48.78, 48.94, 6.42, 6.72, (4,))
        diamond(f, "ashlar", x, 48.59, .18, .15, 6.69)
    f.relief("stone", s.box(-4.25, 48.31, 4.25, 51.24).difference(s.union_all(holes)), 6.22, 6.63, "holes")
    for i in range(-3, 5):
        x = (i - .5)*1.16
        f.box("ashlar", x - .063, x + .063, 48.36, 50.51, 6.61, 6.72, (0, 4))
        f.box("stone", x - .122, x + .122, 50.33, 50.54, 6.63, 6.77, (4,))
    for q in (-1, 1):
        # Corner tracery, gilded standards and the projecting waterspout.
        for i in range(4):
            x = q*(4.65 + .501*i)
            f.box("ashlar", x - .056, x + .056, 48.33, 60.4, 6.59, 6.715, (0, 1, 4))
            if i < 3:
                for h in (54.57, 57.46):
                    diamond(f, "recess", x + q*.25, h, .31, .69, 6.652)
                    diamond(f, "ashlar", x + q*.25, h, .245, .48, 6.677)
                    diamond(f, "recess", x + q*.25, h, .114, .19, 6.694)
                flat(f, "recess", arch(x + q*.25, .192, 48.99, 50.88), 6.654)
        x = q*4.2
        f.lathe("ashlar", x, 6.72, [(.175, 51.24), (.178, 60.5), (.135, 61.7), (.253, 61.82)], 8)
        for h in (51.55, 55.93, 60.2, 61.76):
            f.lathe("gold", x, 6.72, [(.147, h - .14), (.245, h), (.135, h + .14)], 6)
        for h in np.arange(52, 60, .42):
            diamond(f, "gold", x, h, .12, .15, 6.904)
        spike(f, "gold", x, 6.72, 61.82, .24, .64)
    f.beam("stone", (6.24, 59.6), (7.23, 60.28), .255, .37, 6.46)
    f.box("ashlar", 6.49, 7.36, 60.2, 60.41, 6.23, 6.69)
    dial(f)


course("stone", [(6.56, 47.94), (6.75, 48.12), (6.75, 48.34), (6.63, 48.36)])
course("ashlar", [(6.64, 47.97), (6.82, 48.08), (6.82, 48.18), (6.7, 48.21)])
course("stone", [(6.63, 51.24), (6.63, 60.5)])
for h in (51.26, 51.78, 60.27):
    course("ashlar", [(6.62, h - .1), (6.78, h - .03), (6.78, h + .08), (6.62, h + .14)])
for f in faces:
    for q in (-1, 1):
        x = q*5.44
        f.box("stone", x - 1.19, x + 1.19, 48.34, 51.24, 6.19, 6.63, (0, 1, 4))
    f.box("recess", -4.14, 4.14, 51.39, 51.66, 6.6, 6.68, (4,))
    f.box("gold", -4.08, 4.08, 51.46, 51.54, 6.65, 6.707, (4,))
    clock_stage(f)


def gallery(f, lantern):
    # Full through-openings. A second face on the inner wall closes the
    # reveals when seen through the adjoining side.
    if lantern:
        n, pitch, r, floor, top, depth = 5, .97, 2.78, 73.05, 77.08, .26
        wall, trim = "iron", "gold"
    else:
        n, pitch, r, floor, top, depth = 7, 1.125, 5.36, 60.6, 65.16, .48
        wall, trim = "stone", "ashlar"
    holes = []
    for i in range(n):
        x = (i - n//2)*pitch
        hole = arch(x, .408*pitch, floor + .22, top - (.96 if lantern else .23))
        holes.append(hole)
        lip = hole.buffer(.064, join_style="mitre").difference(hole)
        flat(f, trim, lip, r + .04)
        peak = hole.bounds[3]
        for q in (-1, 1):
            # Cusps project into the arch, leaving a trefoil at its head.
            flat(f, trim, s.Polygon([(x + q*.39*pitch, peak - .81), (x + q*.29*pitch, peak - .52),
                                     (x + q*.15*pitch, peak - .47), (x + q*.215*pitch, peak - .22),
                                     (x + q*.4*pitch, peak - .3)]), r + .056)
        if lantern:
            diamond(f, "gold", x, top - .53, .285, .45, r + .03)
            diamond(f, "shadow", x, top - .53, .14, .29, r + .06)
    panel = s.box(-r, floor, r, top).difference(s.union_all(holes))
    f.relief(wall, panel, r - depth, r, "holes")
    inside = panel.intersection(s.box(depth - r, floor, r - depth, top))
    back = Front(m, f.a, f.b, f.a + f.out)
    flat(back, "shadow", inside, depth - r)
    for i in range(n + 1):
        x = (i - n/2)*pitch
        f.box(trim, x - .066, x + .066, floor, top, r - .02, r + .125, (0, 1, 4))
        f.box(trim, x - .12, x + .12, top - 1.17, top - 1.04, r, r + .17, (4,))
    if not lantern:
        for q in (-1, 1):
            for x in (4.33, 4.79, 5.24):
                f.box("ashlar", x*q - .081, x*q + .081, floor, top, 5.31, 5.47, (0, 1, 4))
        diagonal = (f.normal - (f.at(1, 0, 0) - f.at(0, 0, 0))) / np.sqrt(2)
        m.beam("stone", f.at(5.26, 63.2, 5.26), f.at(6.34, 61.95, 6.34), .19, .25, diagonal)
        # Pointed parapet along the outer ledge, in front of the bell openings.
        f.box("stone", -6.51, 6.51, 60.46, 61.29, 6.16, 6.51, (0,))
        for i in range(-3, 4):
            x = i*1.14
            gable(f, "ashlar", x, .55, 61.29, .33, 6.16, 6.52)
            m.add("stone", [[f.at(x + .55, 61.29, 6.16), f.at(x - .55, 61.29, 6.16), f.at(x, 61.62, 6.16)]])
            diamond(f, "recess", x, 61.04, .49, .51, 6.54)
            diamond(f, "gold", x, 61.04, .28, .33, 6.56)
            diamond(f, "shadow", x, 61.04, .177, .208, 6.58)
            spike(f, "gold", x, 6.35, 61.54, .091, .42)
        for q in (-1, 1):
            for x in (4.51, 4.9, 5.29, 5.68, 6.07):
                flat(f, "recess", arch(q*x, .14, 60.63, 61.23), 6.534)
        f.lathe("stone", 6.34, 6.34, [(.18, 61.25), (.12, 62.73), (.19, 62.81), (.04, 63.78)], 6)
        spike(f, "ashlar", 6.34, 6.34, 63.53, .064, .43)


def railing(f, r, h, n):
    for y in (.13, .58):
        f.box("iron", -r, r, h + y, h + y + .05, r - .04, r + .04, (3, 5))
    for x in np.linspace(-r, r, n, endpoint=False):
        f.box("iron", x - .026, x + .026, h, h + .76, r - .033, r + .033, (0, 1))
        spike(f, "gold", x, r, h + .71, .092, .225)


def standard(f, x, h, r, height):
    f.box("gold", x - .037, x + .037, h, h + height, r - .037, r + .037)
    y = h + height - .48
    for q in (-1, 1):
        f.beam("gold", (x, y), (x + q*.305, y + .18), .062, .056, r)
        spike(f, "gold", x + q*.285, r, y + .108, .086, .2)
    spike(f, "gold", x, r, h + height, .103, .32)


def dormer(f, x, h, d, scale):
    w, y = .337*scale, h + .91*scale
    f.box("iron", x - w, x + w, h, y, d - .92*scale, d, (1, 4))
    gable(f, "iron", x, w, y, .486*scale, d - .92*scale, d)
    flat(f, "shadow", s.box(x - .24*scale, h + .07*scale, x + .24*scale, y), d + .012)
    for q in (-1, 1):
        strip(f, "gold", (x + q*w, h), (x + q*w, y), .065*scale, d + .022)
        strip(f, "gold", (x + q*1.2*w, y - .04), (x, y + .52*scale), .098*scale, d + .021)
    diamond(f, "gold", x, y + .155*scale, .083*scale, .111*scale, d + .018)
    spike(f, "gold", x, d, y + .45*scale, .09*scale, .32*scale)


lower = [(5.54, 65.72), (4.37, 68.31), (3.44, 70.75), (2.94, 72.7)]
upper = [(3.07, 77.74), (2.02, 81.58), (1.14, 85.45), (.54, 88.8), (.32, 91.26)]


def roof(f, profile, n):
    # Standing seams and gilded crockets follow the changing roof pitch.
    for (r, h), (u, k) in zip(profile, profile[1:]):
        for t in np.linspace(-1, 1, n + 1)[1:-1]:
            a, b = f.at(t*r, h, r + .064), f.at(t*u, k, u + .064)
            for q in (-1, 1):
                c, d = f.at(t*r + q*.047, h, r), f.at(t*u + q*.047, k, u)
                m.add("iron", [[a, c, d][::q], [a, d, b][::q]])
        for y in np.arange(h + .44, k, .89):
            x = r + (u-r)*(y-h)/(k-h)
            spike(f, "gold", x, x, y, .124, .245)


faces[0].box("ashlar", -6.72, 6.72, 60.4, 60.6, -6.72, 6.72)
faces[0].box("shadow", -5.36, 5.36, 65.16, 65.37, -5.36, 5.36)
faces[0].box("iron", -3.14, 3.14, 72.64, 73.05, -3.14, 3.14)
faces[0].box("shadow", -2.78, 2.78, 77.08, 77.28, -2.78, 2.78)

# A bell and its hanging beam, silhouetted behind the open arches.
faces[0].box("iron", -4.95, 4.95, 64.43, 64.85, -.25, .25)
faces[0].lathe("shadow", 0, 0, [(1.36, 62), (1.39, 62.14), (1.07, 62.53), (.8, 63.98),
                                (.63, 64.23), (.245, 64.32), (.245, 64.6)], 16)
faces[0].lathe("iron", 0, 0, [(1.39, 62.072), (1.42, 62.19), (1.26, 62.31)], 16)
faces[0].box("iron", -1.27, 1.27, 73, 77.1, -1.27, 1.27)
course("ashlar", [(5.36, 65.09), (5.58, 65.2), (5.58, 65.38)])
course("iron", [(5.58, 65.38), (5.68, 65.65), (5.54, 65.72)])
course("gold", [(5.58, 65.36), (5.62, 65.44)])
course("iron", lower)
course("gold", [(3.13, 72.74), (3.18, 72.85), (3.13, 72.92)])
course("iron", [(2.78, 77.08), (3.09, 77.27), (3.13, 77.64), (3.07, 77.74)])
course("gold", [(3.087, 77.25), (3.13, 77.32)])
course("iron", upper)
for f in faces:
    gallery(f, False)
    gallery(f, True)
    for r, h, n in ((5.68, 65.54, 22), (3.13, 77.47, 12)):
        for x in np.linspace(-r, r, n, endpoint=False) + r/n:
            diamond(f, "gold", x, h, .156, .127, r + .015)
            diamond(f, "iron", x, h, .075, .068, r + .025)
    for r, h, n in ((5.58, 65.7, 22), (3.06, 73.05, 12), (3, 77.72, 12)):
        railing(f, r, h, n)
        standard(f, r, h, r, 2.57 if r > 5 else 1.97)
    roof(f, lower, 12)
    roof(f, upper, 8)
    for n, pitch, h, d, scale in ((4, 2.11, 66.42, 5.26, 1.04), (3, 2.1, 68.83, 4.21, 1.04),
                                  (3, 1.39, 79.52, 2.62, .64), (2, 1.27, 82.21, 1.94, .6), (1, 0, 85.06, 1.29, .54)):
        for i in range(n):
            dormer(f, (i - (n-1)/2)*pitch, h, d, scale)

# The finial has a flared foot, an orb, and a cross visible from all four sides.
f = faces[0]
f.lathe("gold", 0, 0, [(.36, 90.84), (.5, 91.24), (.64, 91.57), (.66, 91.74), (.16, 91.85),
                       (.095, 93.95), (.28, 94.2), (.32, 94.44), (.22, 94.71), (.095, 94.79), (.074, 95.57)], 10)
for f in faces[:2]:
    f.box("gold", -.46, .46, 95.14, 95.27, -.064, .064)
    for q in (-1, 1):
        f.beam("gold", (0, 93.62), (q*.8, 93.23), .1, .105, 0)
        f.beam("gold", (q*.8, 93.23), (q*.66, 92.96), .108, .102, 0)
        spike(f, "gold", q*.82, 0, 93.11, .162, .47)
spike(f, "gold", 0, 0, 95.54, .146, .46)
m.save(Path(__file__).with_suffix(".glb"))
