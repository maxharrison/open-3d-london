"""Tower Bridge. Two granite river piers with cutwaters and control cabins.
The bridge faces are nearly twice as wide as the river faces. LiDAR gives
50.8 m at the walkways, 60 m at the eaves and 70.5 m at the crest."""

import numpy as np
import shapely as s

from bridge import SIDES, arch, block, drum, finial, flat, front, hip, lights, loft, panes, save, solid, wall


def cabin(m, x, y, w, d, top, far):
    f = front(m, x, y, 1, 0)
    if far:
        f.box("stone:granite", -w, w, 12.5, 14, -d, d)
        f.box("lead", -w, w, 14, top-.36, -d, d)
        f.box("slate", -w-.36, w+.36, top-.36, top+.14, -d-.36, d+.36)
        return
    f.box("stone:granite", -w, w, 12.5, top, -d, d)
    f.box("slate", -w-.36, w+.36, top-.14, top+.14, -d-.36, d+.36)
    for q in SIDES:
        for face, r, t in ((front(m, x, y, q, 0), w, d), (front(m, x, y, 0, q), d, w)):
            face.box("blue", -r, r, 13.72, 13.92, t-.03, t+.14)
            face.box("blue", -r, r, top-.3, top-.16, t-.03, t+.14)
            for a, b in zip(np.linspace(-r, r, 6), np.linspace(-r, r, 6)[1:]):
                flat(face, "lead", s.box(a+.06, 14, b-.06, top-.34), t+.025)
                flat(face, "white", s.box(a, 13.9, a+.09, top-.25), t+.08)
    f.lathe("slate", .5, 0, [(.11, top), (.07, top+2.6)], 5)


def pier(m, y, far):
    # The footing comes to a nose. Above the tidal stain it recedes into a
    # semicircle. The wide apron is below the generated pavement at the tower.
    a = np.linspace(-np.pi/2, np.pi/2, 5 if far else 17)

    def end(q, length, depth, point=0):
        return [(q*(15.6 + length*np.cos(t)*(1-point*abs(np.sin(t)))), y + depth*np.sin(t)) for t in a]

    def ring(length, depth, point=0):
        return end(1, length, depth, point) + end(-1, length, depth, point)[::-1]

    base = ring(12.75, 10.62, .32)
    upper = ring(9.75, 10.52)
    if far:
        loft(m, "stone:granite", [(-6, upper), (12.65, upper)])
    else:
        loft(m, "stone:granite", [(-6, base), (3.8, base), (8.6, upper), (12.65, upper)])
        loft(m, "slate", [(-5.9, ring(12.8, 10.68, .32)), (2.4, ring(12.8, 10.68, .32))])
        for h in (10.9, 12.32):
            r = ring(9.84, 10.61)
            loft(m, "stone", [(h, r), (h+.16, r)])
        for q in SIDES:
            line = [(q*11.63, y-10.35), *end(q, 9.55, 10.35), (q*11.63, y+10.35)]
            wall(m, "stone:granite", line, .55, 12.52, 14.12)
            wall(m, "stone", line, .57, 14.08, 14.32)
            for angle in np.linspace(-1.18, 1.18, 7):
                x = q*(15.6+9.76*np.cos(angle))
                f = front(m, x, y+10.53*np.sin(angle), np.sin(angle), -q*np.cos(angle))
                flat(f, "lead", s.box(-.24, 10.18, .24, 10.77), .055)
    # Follow the survey around each flare. At the west entrance to the north
    # tower the pavement cuts back by two metres between the round shafts.
    for q, path in RIMS[1 if y > 0 else -1]:
        edge = s.LineString([(q*x, v) for x, v in path])
        if far:
            # Combine the inaccessible apron and its parapet in one solid.
            inner = list(edge.offset_curve(-q*.055, join_style="mitre").coords)
            outer = end(q, 9.75, 10.52)[::-1]
            block(m, "stone:granite", inner + outer, 11.38, 14.55)
            continue
        line = list(edge.offset_curve(-q*.31, join_style="mitre").coords)
        wall(m, "stone:granite", line, .54, 11.38, 14.55)
        wall(m, "stone", line, .61, 14.51, 14.73)
    # The generator fills the bays outside the road with pavement. Carry
    # the shafts out over these side passages, keeping 2.4 m of headroom.
    f = front(m, 0, y, 1, 0)
    for q in SIDES:
        x = 11.48 if q < 0 else 11.3
        f.box("stone:granite", q*x, q*(x+1.38), 12.42, 17.02, -5.44, 5.44)
        f.box("stone", q*9.68, q*(x+1.4), 15.92, 17.17, -5.5, 5.5)
    cabin(m, 18, 36.8 if y > 0 else -36.55, 2.08, 2.6, 16.65, far)
    if y > 0:
        cabin(m, -13.74, y, 2.22, 4.85, 18.4, far)
    else:
        cabin(m, -19.45, -36.25, 3.89, 2.95, 16.9, far)


# (Distance from the axis, station north of the joint), south to north.
RIMS = {
    1: [(-1, [(9.46, 28.67), (9.79, 30), (11.4, 31.3), (11.48, 35.81), (10.08, 37.11),
              (9.47, 38.55), (9.47, 43.95), (10.07, 45.32), (11.44, 46.52), (11.43, 50.69),
              (10.36, 51.57), (9.78, 52.26), (9.44, 53.55)]),
        (1, [(9.45, 28.67), (9.65, 30.06), (10.1, 30.79), (11.21, 31.73), (11.28, 50.56),
             (9.84, 51.84), (9.43, 52.61), (9.3, 53.55)])],
    -1: [(-1, [(9.22, -53.5), (9.56, -52.02), (10.13, -51.33), (11.27, -50.59),
               (11.4, -41.65), (11.41, -31.4), (9.94, -30.19), (9.54, -29.44), (9.41, -28.52)]),
         (1, [(9.23, -53.72), (9.36, -52.83), (9.76, -52.05), (11.18, -50.88),
              (11.05, -41.75), (11.07, -31.99), (9.95, -31.1), (9.39, -30.4), (9.08, -29.16), (9.08, -28.52)])]}


def turret(m, x, y, far):
    if far:
        drum(m, "stone:granite", x, y, [(2.16, 16), (2.16, 60.4), (.36, 66.4)], 4)
        return
    drum(m, "stone:granite", x, y, [(1.65, 16), (1.65, 16.9), (1.49, 17.3), (1.49, 41),
                               (1.72, 44.1), (1.72, 54.85)], 16)
    for h, r in ((16.7, 1.63), (26.6, 1.5), (28.4, 1.5), (36.7, 1.5), (38.4, 1.5),
                 (44.3, 1.72), (46, 1.72), (54.15, 1.72)):
        front(m, x, y, 1, 0).lathe("stone", 0, 0, [(r-.06, h), (r+.13, h+.12), (r+.13, h+.29), (r-.06, h+.42)], 8)
    drum(m, "stone", x, y, [(1.71, 54.5), (1.99, 55.05), (1.99, 55.35),
                             (1.68, 55.48), (1.68, 59.8), (1.91, 60.23), (1.91, 60.55)], 8)
    drum(m, "stone:granite", x, y, [(1.88, 60.47), (.12, 66.22)], 8)
    for a in np.arange(8)*np.pi/4:
        f = front(m, x, y, np.sin(a), -np.cos(a))
        if np.cos(a)*x > -1 or np.sin(a)*(y-np.sign(y)*41.4) > -1:
            f.relief("stone:granite", s.Polygon([(-.43, 55.76), (.43, 55.76), (.43, 58.89),
                                          (0, 59.56), (-.43, 58.89)]), 1.53, 1.57)
            flat(f, "lead", s.box(-.13, 57.29, .13, 58.3), 1.59)
            f.box("stone", -.24, .24, 57.12, 57.29, 1.55, 1.68, (4,))
        m.beam("stone", f.at(.71, 60.55, 1.74), f.at(.045, 66.2, .12), .115, .13, f.normal)
        f.box("stone", -.21, .21, 54.35, 55.07, 1.65, 1.94, (4,))
    for h in (61.05, 63.55):
        r = 1.92 - (h-60.47)*.306
        drum(m, "stone", x, y, [(r, h), (r, h+.11)], 8)
    f = front(m, x, y, 1, 0)
    finial(f, 0, 0, 65.89, .34, 1.67)
    f.box("stone", -.47, .47, 66.72, 66.89, -.1, .1)


def window_bay(f, w, d, road):
    # Upper projecting bay, with a tiled apron on corbels and a stone gable.
    f.box("stone:granite", -w, w, 47.46, 55.53, d-.2, d+.42, (4,))
    for q in SIDES:
        x = q*(w-.11)
        f.box("stone", x-.14, x+.14, 47.6, 57, d+.2, d+.66, (4,))
        finial(f, x, d+.52, 56.86, .24, 1.2)
    f.box("stone", -w-.18, w+.18, 47.4, 47.76, d, d+.92, (4,))
    f.box("stone:granite", -w, w, 47.74, 48.51, d+.42, d+.78, (4,))
    f.box("stone", -w-.1, w+.1, 48.49, 48.7, d+.41, d+.93, (4,))
    for x in np.linspace(-w+.31, w-.31, 5):
        f.sweep("stone", [(d, 46.58), (d+.44, 46.9), (d+.71, 47.4), (d, 47.46)], x-.17, x+.17)
        flat(f, "stone", s.Polygon([(x-.32, 48.13), (x, 47.8), (x+.32, 48.13), (x, 48.45)]), d+.8)
    lights(f, 0, 2*w-.56, 48.97, 53.05, 4 if road else 3, d+.42)
    f.box("stone", -w-.1, w+.1, 53.3, 53.65, d+.39, d+.73, (4,))
    g = s.Polygon([(-w, 53.5), (w, 53.5), (w, 58.94), (0, 62.35), (-w, 58.94)])
    solid(f, "stone", g, d-3.5, d+.44)
    for q in SIDES:
        f.beam("stone", (q*(w+.15), 58.78), (0, 62.48), .27, .58, d+.54)
        lights(f, q*w*.415, w*.68, 55.1, 58.47, 2, d+.44)
    for x, h, r in ((0, 60.33, .46), (-.87, 59.42, .26), (.87, 59.42, .26)):
        flat(f, "stone:granite", s.Point(x, h).buffer(r, quad_segs=3), d+.46)
        f.bump("stone", x, h, r*.7, d+.47, .17, 6)
    finial(f, 0, d+.52, 62.25, .21, 1.04)


def facade(f, road, outer):
    d, r = (5.1, 9.8) if road else (9.8, 5.1)
    for h in (26.6, 28.4, 36.7, 38.4, 44.3, 46, 54.15):
        f.sweep("stone", [(d-.05, h), (d+.16, h+.09), (d+.19, h+.23),
                          (d+.1, h+.36), (d-.02, h+.42)], -r, r, False)
    f.box("stone", -r, r, 54.59, 55.3, d-.37, d+.12, (4,))
    f.row("stone", -r, r, 1.16, .59, 55.25, 55.94, d-.31, d+.15)
    window_bay(f, 2.95 if road else 2.16, d, road)
    if not road:
        lights(f, 0, 2.1, 16.8, 25.15, 2, d)
        for q in SIDES:
            for lo, hi in ((16.82, 19.7), (20.34, 22.47), (23, 25.18)):
                lights(f, q*2.19, 1.05, lo, hi, 1, d, False)
        for lo, hi in ((29.36, 33.45), (39.04, 42.09)):
            lights(f, 0, 5.43, lo, hi, 4, d)
            finial(f, 0, d+.18, hi, .28, 1.23)
        f.row("stone", -3.18, 3.18, .75, .36, 43.4, 44.48, d, d+.48)
        f.pediment("stone", -1.8, 1.8, 16.13, 1.28, d, d+.37)
        return
    # Five lights over the roadway, with smaller three-light windows and
    # hooded niches to either side. The middle storey has a traceried balcony.
    lights(f, 0, 4.61, 28.99, 33.5, 5, d)
    for q in SIDES:
        lights(f, q*4.13, 2.6, 29, 32.44, 3, d)
        lights(f, q*4.98, 2.28, 39.05, 42.1, 2, d)
        lights(f, q*4.29, 2.21, 49.07, 52.76, 2, d)
        x = q*6.63
        f.sweep("stone", [(d, 27.2), (d+.52, 27.84), (d+.73, 28.6), (d, 28.75)], x-.75, x+.75)
        f.surround("stone", f.opening(x, .71, 28.95, 32.33, True, 6), .17, d, d+.41)
        f.pediment("stone", x-1, x+1, 32.21, 1.06, d, d+.5)
        finial(f, x, d+.27, 33.24, .2, .93)
        for x in (q*2.56, q*5.72):
            f.box("stone", x-.13, x+.13, 27, 33.8, d, d+.31, (4,))
            finial(f, x, d+.16, 33.77, .19, .8)
    for x in np.linspace(-5.65, 5.65, 11):
        flat(f, "stone", s.Polygon([(x-.46, 27.66), (x, 27.14), (x+.46, 27.66), (x, 28.18)]), d+.018)
    lights(f, 0, 4.3, 38.98, 42.81, 4, d)
    f.surround("stone", f.opening(0, 2.37, 38.92, 43.99, True, 10), .23, d+.2, d+.38)
    f.box("stone", -2.78, 2.78, 36.46, 36.91, d-.1, d+1.45)
    f.box("stone", -2.78, 2.78, 38.02, 38.33, d, d+1.46)
    for x in np.linspace(-2.4, 2.4, 7):
        for q in SIDES:
            f.beam("stone", (x-.39, 37.44-q*.58), (x+.39, 37.44+q*.58), .16, .22, d+1.24)
    for x in (-2.45, -1.21, 0, 1.21, 2.45):
        f.sweep("stone", [(d, 34.58), (d+.45, 34.82), (d+.8, 35.95), (d+1.39, 36.47), (d, 36.5)], x-.24, x+.24)
    for h in (26.24, 26.55):
        f.box("stone", -7.8, 7.8, h, h+.17, d, d+.35, (4,))
    f.row("stone", -7.62, 7.62, .63, .35, 25.54, 26.34, d, d+.32)
    for q in SIDES:
        x = q*6.56
        if outer:
            f.pediment("stone", x-1, x+1, 18.44, 1.05, d, d+.6)
            f.box("stone", x-.61, x+.61, 17.11, 18.42, d, d+.4, (4,))
        else:
            f.box("blue", x-.55, x+.55, 23.4, 25.57, d, d+1.04)
            f.pediment("blue", x-.7, x+.7, 25.56, 1.03, d, d+1.1)
            for h in (23.6, 24, 24.4):
                f.box("navy", x-.53, x+.53, h, h+.11, d+.99, d+1.1, (4,))


def distant_faces(m, y, shape, hole):
    # The existing soffit is visible edge-on from the bank. Give the faces
    # inside the opening the colour of the steel ribs without adding a shell.
    f = front(m, 0, y, 1, 0)
    f.relief("stone:granite", shape, -5.1, 5.1, face=False)
    sides = m.tris["stone:granite"].pop()
    inside = np.max(abs(sides[..., 0]), axis=1) <= hole.bounds[2]
    m.add("navy", sides[inside])
    m.add("stone:granite", sides[~inside])
    lining = hole.buffer(.36, join_style="mitre").difference(hole).intersection(s.box(-7, 15.92, 7, 24))
    for q in SIDES:
        road = front(m, 0, y, q, 0)
        river = front(m, 0, y, 0, q)
        flat(road, "stone:granite", shape, 5.1)
        flat(road, "blue", lining, 5.11)
        panes(road, 0, 4.61, 29, 33.3, 5, 5.1)
        panes(road, 0, 4.3, 39, 42.6, 4, 5.1)
        panes(road, 0, 5.34, 49, 52.8, 4, 5.1)
        panes(river, 0, 2.1, 16.8, 25, 2, 9.8)
        panes(river, 0, 5.43, 29.36, 33.2, 4, 9.8)
        panes(river, 0, 5.43, 39.04, 41.9, 4, 9.8)
        panes(river, 0, 3.76, 49, 52.8, 3, 9.8)
        for k in SIDES:
            panes(road, k*4.13, 2.6, 29, 32.3, 3, 5.1)
            panes(road, k*4.98, 2.28, 39, 42, 2, 5.1)
            panes(road, k*4.29, 2.21, 49, 52.6, 2, 5.1)
            if q*y < 0:
                x = k*6.56
                flat(road, "blue", s.box(x-.78, 23.4, x+.78, 26.1), 5.11)
            for lo, hi in ((16.82, 19.7), (20.34, 22.47), (23, 25.18)):
                panes(river, k*2.19, 1.05, lo, hi, 1, 9.8)


def passage(m, y, far):
    f = front(m, 0, y, 1, 0)
    hole = arch(5.95, 18.32, 4.87, 6) if far else arch(6.26, 18.32, 5.18, 14)
    shape = s.box(-9.8, 15.92, 9.8, 55.16).difference(hole)
    if far:
        distant_faces(m, y, shape, hole)
        return
    solid(f, "stone:granite", shape, -5.1, 5.1)
    lining = hole.difference(hole.buffer(-.12)).intersection(s.box(-7, 15.92, 7, 24))
    solid(f, "lead", lining, -5.08, 5.08)
    rib = hole.difference(hole.buffer(-.31)).intersection(s.box(-7, 15.92, 7, 24))
    for u in np.linspace(-4.93, 4.93, 8):
        solid(f, "blue", rib, u-.13, u+.13)
    for q in SIDES:
        f.box("blue", 5.95*q, 6.27*q, 15.92, 16.12, -5.07, 5.07)
        side = front(m, q*5.95, y, 0, q)
        for u in np.linspace(-4.93, 4.93, 8):
            side.box("navy", u-.12, u+.12, 15.92, 16.43, -.1, .11, (4,))
        face = front(m, 0, y, q, 0)
        for i, r in enumerate((.21, .47, .79, 1.02)):
            band = hole.buffer(r, join_style='mitre').difference(hole.buffer(max(0, r-.20), join_style='mitre'))
            face.relief("stone", band.intersection(s.box(-8, 17.9, 8, 25)), 5.09, 5.28+.095*i)
        facade(face, True, q*y > 0)
        facade(front(m, 0, y, 0, q), False, False)


def roof(m, y, far):
    hip(m, 0, y, [(9.79, 5.09, 54.89), (1.71, .79, 68.99)])
    if far:
        for q in SIDES:
            # Both pairs of gable windows need vertical stone behind them.
            for face, w, d in ((front(m, 0, y, q, 0), 3, 5.5), (front(m, 0, y, 0, q), 2.16, 10.24)):
                solid(face, "stone", s.Polygon([(-w, 54), (w, 54), (w, 59),
                                                (0, 62.35), (-w, 59)]), d-3.4, d)
                panes(face, 0, w*1.55, 55.1, 58.3, 4, d)
        return
    f = front(m, 0, y, 1, 0)
    f.box("lead", -1.91, 1.91, 68.78, 69.18, -.92, .92)
    for q in SIDES:
        face = front(m, 0, y, q, 0)
        for x in (-4.46, 4.46):
            face.box("slate", x-.56, x+.56, 56.65, 58.4, 2, 4.69)
            lights(face, x, .85, 56.88, 58.27, 1, 4.69)
            face.pediment("stone", x-.78, x+.78, 58.53, .7, 2.2, 4.86)
        for side in SIDES:
            m.beam("lead", face.at(side*9.75, 55, 5.1), face.at(side*1.7, 69, .8), .14, .14, face.normal)
            face.beam("gold", (0, 70.83), (side*1.68, 69.24), .15, .13, .74)
        face.box("gold", -1.8, 1.8, 69.16, 69.44, .64, .84)
        for x in np.linspace(-1.65, 1.65, 5):
            finial(face, x, .75, 69.32, .14, .77 + (1-abs(x)/1.7)*.49, "gold")
    finial(f, 0, 0, 69.03, .38, 3.12, "gold")


def build(m, far):
    for y in (41.22, -41.46):
        pier(m, y, far)
        passage(m, y, far)
        roof(m, y, far)
        for q in SIDES:
            for t in SIDES:
                turret(m, q*9.73, y+t*5.02, far)


save(__file__, build)
