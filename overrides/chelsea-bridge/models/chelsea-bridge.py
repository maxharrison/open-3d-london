"""Chelsea Bridge, way/257000703. x is across towards the east, y along
towards Chelsea, h above Ordnance Datum. The frame follows the deck survey
through E528565.18 N177790. The supports are ways 369911507 and 369911506.
"""

from pathlib import Path
import sys

import numpy as np
import shapely as s
from kit import Front, Model

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tower-bridge/models"))
from bridge import block, loft, solid

PAINT = {"white": (0xF1EFE8, .08, .58), "steel": (0xB8C2CC, .12, .59),
         "blue": (0x38345C, .11, .52), "cable": (0xAD3946, .17, .52),
         "stone": (0x776E66, 0, .9), "tide": (0x544F49, 0, .93),
         "gold": (0xE2B351, .32, .4), "iron": (0x555659, .15, .65)}
SIDES = (-1, 1)
SOUTH, NORTH = -47.3, 60.3
# Deck sections, with extra breaks where the edge changes direction.
STATIONS = [-104, -93.58, -80, -64.4, -50.15, -40, -30, -20, -10, 0,
            10, 20, 30, 40, 50, 60, 70, 85, 96.85, 97.41, 107]
LEVELS = [10.55, 10.79, 11.08, 11.43, 11.75, 11.95, 12.10, 12.20, 12.27,
          12.30, 12.30, 12.27, 12.20, 12.11, 11.97, 11.78, 11.57, 11.23,
          10.97, 10.95, 10.72]
# The four returns of the parapet end on the generated approach walls.
ENDS = {
    (-1, -1): [(-12.431, -105.838), (-12.473, -114.24)],
    (1, -1): [(13.067, -114.11)],
    (-1, 1): [(-12.966, 114.425), (-12.877, 114.837), (-11.92, 115.942),
              (-11.75, 116.482), (-11.698, 116.482)],
    (1, 1): [(15.629, 110.167), (15.635, 110.56), (15.485, 110.925),
             (13.297, 114.189), (12.937, 114.989), (12.855, 116.266), (12.804, 116.268)]}


def level(y):
    return np.interp(y, STATIONS, LEVELS)


def edge(q, y):
    if q < 0:
        return np.interp(y, [-105.84, -64.4, 114.42], [-12.436, -12.957, -12.966])
    return np.interp(y, [-114.11, -93.58, -50.15, 96.85, 97.41, 110.17],
                     [13.069, 13.432, 12.981, 12.909, 12.967, 15.632])


def beam(m, name, sections):
    """A closed run of rectangular sections, with upright sides."""
    rows = [[(a, lo, -y), (b, lo, -y), (b, hi, -y), (a, hi, -y)] for a, b, y, lo, hi in sections]
    sweep(m, name, rows)


def sweep(m, name, rows):
    for i, (u, v) in enumerate(zip(rows, rows[1:])):
        m.hexa(name, u+v, ([0] if i else []) + ([1] if i < len(rows)-2 else []))


def abutment(m, q, sign):
    y, h = (-104, 10.31) if sign < 0 else (107, 10.47)
    line = [(edge(q, y), y), *ENDS[q, sign]]
    wall = s.LineString(line).buffer(-q*sign*.53, single_sided=True, join_style="mitre")
    block(m, "stone", wall.exterior.coords[:-1], -6, h+1.49)
    block(m, "stone", [(0, y), *line, (0, 116.38 if sign > 0 else -114.17)], -6, h-.23)


def pier(m, q, y, far):
    # Pointed cutwaters and a dark band at the tide line. The three groups
    # of rockers below each crosshead can be seen particularly well in 37.
    ring = [(0, y-2.8), (q*13, y-2.8), (q*15.8, y), (q*13, y+2.8), (0, y+2.8)]
    block(m, "tide", ring, -6, 3.6)
    block(m, "stone", ring, 3.6, 4.88)
    if not far:
        half = s.box(min(q*17, 0), y-3, max(q*17, 0), y+3)
        course = s.Polygon(ring).buffer(.035, join_style="mitre").intersection(half)
        for h in (3.65, 4.17, 4.68):
            block(m, "tide", course.exterior.coords[:-1], h, h+.045)
    f = Front(m, (0, y), (1, y), (0, y+1))
    if q < 0:
        f.box("tide", -1, 1, 4.88, 7.13, -1, 1)
        if not far:
            f.box("stone", -1.08, 1.08, 7.12, 7.24, -1.08, 1.08)
            for v in SIDES:
                f.box("iron", -.6, .6, 5.92, 6.53, v*.99, v*1.06)
                for u in np.linspace(-3.7, 3.7, 8):
                    f.box("white", u-.05, u+.05, 4.88, 5.85, v*1.93, v*2.03)
                f.box("white", -3.75, 3.75, 5.77, 5.87, v*1.92, v*2.04)
    f.box("steel", q*8-4.15, q*8+4.15, 7.12, level(y)-.44, -1.55, 1.55)
    for x, w in ((4.65, .45), (8, 1.65), (11.35, .45)):
        a = q*x
        if far:
            f.box("white", a-w, a+w, 4.88, 7.12, -.85, .85)
            continue
        for h in (4.89, 7.06):
            f.box("iron", a-w-.08, a+w+.08, h-.07, h+.07, -1.04, 1.04)
        for h, k in ((4.94, 5.99), (7.02, 5.99)):
            f.box("steel", a-w, a+w, min(h, k), max(h, k), -.11, .11)
            for u in np.linspace(a-w, a+w, 6 if w > 1 else 2):
                m.hexa("white", [(u+d, z, -y+v*r) for z, r in ((h, .96), (k, .14))
                                 for d, v in ((-.065, -1), (.065, -1), (.065, 1), (-.065, 1))])
        f.box("iron", a-w-.08, a+w+.08, 5.92, 6.06, -.19, .19)
    if not far:
        for k in SIDES:
            for u in (4.01, 5.29, 6.34, 9.66, 10.71, 11.99):
                f.box("white", q*u-.075, q*u+.075, 7.13, level(y)-.47,
                      k*1.53, k*1.69, (0, 1))
            f.box("white", q*3.81, q*12.19, 7.14, 7.28, k*1.5, k*1.66)


def tower(m, x, y, far):
    base = level(y)
    f = Front(m, (x, y), (1+x, y), (x, y+1))
    f.box("white", -.94, .94, base-1.87, 26.98, -1.14, 1.14)
    if far:
        loft(m, "white", [(h, [(x-w, y-d), (x+w, y-d), (x+w, y+d), (x-w, y+d)])
                          for h, w, d in ((26.98, .94, 1.14), (28.38, .31, .4))])
        return
    # Narrow corner angles, horizontal joints and the fan of ribs under
    # each saddle. The dark lines in 06 and 14 are much finer than the rope.
    f.box("iron", -.99, .99, base-.55, base+.14, -1.19, 1.19)
    f.box("iron", -.96, .96, 26.94, 27.06, -1.16, 1.16)
    for u in SIDES:
        for v in SIDES:
            f.box("iron", .93*u-.052, .93*u+.052, base+.1, 27, 1.13*v-.052, 1.13*v+.052, (0, 1))
    for h in np.linspace(base+2, 25.3, 6):
        f.box("steel", -.955, .955, h, h+.045, -1.155, 1.155, (0, 1))
    g = Front(m, (x, y), (x, y+1), (x+1, y))
    for u in np.linspace(-.78, .78, 5):
        solid(g, "white", s.Polygon([(-1.12, 27), (1.12, 27), (.36, 28.22),
                                     (0, 28.36), (-.36, 28.22)]), u-.073, u+.073)
    g.box("steel", -.38, .38, 27, 28.17, -.73, .73)


def hanger(m, x, y, h, slope):
    foot = level(y)+1.12
    f = Front(m, (x, y), (x, y+1), (0, y))
    f.box("white", -.06, .06, foot+.4, h-.39, -.06, .06, (0, 1))
    f.box("white", -.115, .115, h-1.28, h-.87, -.115, .115)
    for side in SIDES:
        g = Front(m, (x, y), (x, y+side), (x+side, y))
        g.relief("steel", s.Point(0, h-.45).buffer(.115, quad_segs=2), .285, .285, "none")
    f.beam("white", (-.43, h-.43*slope), (.43, h+.43*slope), .59, .63, 0)
    # A forked shoe straddles the pin bolted to the top flange.
    shoe = s.Polygon([(-.24, foot-.04), (.24, foot-.04), (.085, foot+.61), (-.085, foot+.61)],
                     [[(-.1, foot+.06), (.1, foot+.06), (.048, foot+.34), (-.048, foot+.34)]])
    solid(f, "white", shoe, -.112, .112)
    m.hexa("white", [(x+u*d, z, -y+v*d) for z, d in ((h-.91, .085), (h-.19, .39))
                     for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 1))
    if h-foot > 6:
        f.box("steel", -.113, .113, (foot+h)/2-.28, (foot+h)/2+.28, -.113, .113)


def rope(m, x, ys, hs):
    # Six sides, with ridges on the flanks for the bundled ropes in photo 17.
    profile = np.array([(-.13, -.226), (.13, -.226), (.26, 0), (.13, .226),
                        (-.13, .226), (-.26, 0)])
    # Shallow grooves divide each flat into two strands.
    ridge = (profile+np.roll(profile, -1, axis=0))*.447
    profile = np.stack([profile, ridge], 1).reshape(-1, 2)
    rows = [np.array([(x+d, h+v, -y) for d, v in profile]) for y, h in zip(ys, hs)]
    for a, b in zip(rows, rows[1:]):
        c, d = np.roll(a, -1, 0), np.roll(b, -1, 0)
        faces = np.concatenate([np.stack([a, c, d], 1), np.stack([a, d, b], 1)])
        m.add("cable", faces if ys[-1] < ys[0] else faces[:, ::-1])


def lanterns(f, h):
    # Curved steel arms and hanging square lanterns, photos 06 and 17.
    for q in SIDES:
        shape = [(0, h), (.66, h+.1), (1.32, h+.33), (1.97, h+.75), (2.25, h+.75)]
        solid(f, "steel", s.Polygon([(q*x, z) for x, z in shape] +
                                    [(q*x, z+.14) for x, z in reversed(shape)]), -.115, .115)
        a = 2.12*q
        f.box("iron", a-.1, a+.1, h+.52, h+.76, -.085, .085)
        f.box("white", a-.225, a+.225, h+.03, h+.48, -.19, .19)
        for k in SIDES:
            f.box("iron", a+k*.22-.035, a+k*.22+.035, h+.05, h+.45, -.206, .206, (0, 1))
        f.box("steel", a-.22, a+.22, h+.26, h+.305, -.201, .201, (0, 1))
        f.box("iron", a-.255, a+.255, h-.04, h+.06, -.22, .22)
        solid(f, "iron", s.Polygon([(a-.25, h+.44), (a+.25, h+.44), (a+.13, h+.56),
                                    (a-.13, h+.56)]), -.22, .22)


def street_lamp(m, x, y):
    f = Front(m, (x, y), (x+1, y), (x, y+1))
    a = level(y)
    for q in SIDES:
        f.box("steel", -.1, .1, a+1.1, a+6.58, .29*q-.07, .29*q+.07)
    for h in (a+2.32, a+4.71, a+6.45):
        f.box("steel", -.097, .097, h, h+.13, -.25, .25)
    lanterns(f, a+6.44)


def entrance(m, x, y, far):
    a = level(y)
    f = Front(m, (x, y), (x+1, y), (x, y+1))
    f.box("white", -.45, .45, a+1.07, a+6.51, -.45, .45)
    if far:
        f.box("gold", -.51, .51, a+6.51, a+7.35, -.29, .29)
        return
    f.box("steel", -.56, .56, a+1.09, a+1.26, -.56, .56)
    f.box("steel", -.5, .5, a+1.24, a+1.46, -.5, .5)
    lanterns(f, a+6.12)
    for side in SIDES:
        face = Front(m, (x, y), (x+side, y), (x, y+side))
        shield = s.Polygon([(-.48, a+6.33), (.48, a+6.33), (.48, a+5.42),
                            (0, a+5.18), (-.48, a+5.42)])
        face.relief("gold", shield, .44, .55)
        face.relief("blue", shield.buffer(-.055, join_style="mitre"), .55, .585)
        for u in (-.39, .39):
            face.box("steel", u-.05, u+.05, a+1.42, a+5.51, .44, .495, (0, 1, 4))
    h = a+6.48
    solid(f, "gold", s.Polygon([(-.57, h+.34), (-.43, h), (.36, h), (.62, h+.35),
                                (.33, h+.27), (-.27, h+.23)]), -.23, .23)
    for u in (-.43, 0, .43):
        f.box("gold", u-.087, u+.087, h+1.14-.45*abs(u), h+1.21-.45*abs(u), -.085, .085)
        f.box("gold", u-.05, u+.05, h+.16, h+1.31-.45*abs(u), -.065, .065)
    f.box("gold", -.46, .46, h+.09, h+.17, -.255, .255)
    solid(f, "gold", s.Polygon([(-.31, h+.26), (-.31, h+.64), (-.18, h+.95), (.04, h+1.21),
                                (.08, h+.74), (.3, h+.29), (-.07, h+.38)]), -.11, .11)


def rivet(m, p, across, up, out):
    # A low four-sided head, with its back buried in the plate.
    corners = [p+across, p+up, p-across, p-up]
    m.add("steel", [[corners[j-1], corners[j], p+out] for j in range(4)])


def girder(m, q, x, far):
    # The walk side is vertical. The plate facing the road flares at the
    # bottom, as in 36. Finish at the ship posts to leave both ends open.
    ys = [-96.7, *[y for y in STATIONS if -96 < y < 100], 101.7]
    if far:
        beam(m, "steel", [(x-.52, x+.52, y, level(y)-.42, level(y)+1.12) for y in ys])
        return
    beam(m, "steel", [(x-q*.39, x+q*.49, y, level(y)-.46, level(y)+1.07) for y in ys])
    beam(m, "white", [(x-q*.45, x+q*.54, y, level(y)+1.04, level(y)+1.12) for y in ys])
    beam(m, "steel", [(x-q*.56, x+q*.52, y, level(y)+.13, level(y)+.23) for y in ys])

    # Raised cover plates and lines of rivets along the joints and flanges.
    for a, b in zip(ys, ys[1:]):
        f = Front(m, (x, a), (x, b), (0, a))
        m.hexa("steel", [f.at(u, level(a+u)+v, d) for u in (0, b-a)
                         for v, d in ((.2, -.55), (.2, -.35), (.72, -.35), (.72, -.39))])
        n = max(1, round((b-a)/2.22))
        for i in range(n):
            u = (b-a)*i/n
            h = level(a+u)
            f.box("steel", u-.055, u+.055, h+.22, h+1.045, .475, .514, (0, 1, 4))
            f.box("steel", u-.075, u+.075, h+.72, h+1.045, -.414, -.38, (0, 1, 2))
            m.hexa("steel", [f.at(t, h+v, d) for t in (u-.075, u+.075)
                             for v, d in ((.22, -.566), (.22, -.51), (.72, -.37), (.72, -.414))], (3,))
            for v in (.31, .54, .77, .98):
                f.bump("iron", u, h+v, .024, .513, .017, 4)
                d = -.413 - max(0, .72-v)*.304
                rivet(m, f.at(u, h+v, d), [0, .035, 0], [0, 0, -q*.035], [-q*.024, 0, 0])
            for j in range(5):
                t = u+j*(b-a)/(5*n)
                z = level(a+t)
                for d in (-.33, .42):
                    rivet(m, f.at(t, z+1.119, d), [.036, 0, 0], [0, 0, -.036], [0, .025, 0])
                rivet(m, f.at(t, z+.98, .489), [0, .027, 0], [0, 0, q*.027], [q*.017, 0, 0])


def anchorage(m, x, end, far):
    # Cable socket, inclined cover and the tapered tail above the girder.
    a = level(end)
    f = Front(m, (x, end), (x, end+np.sign(end)), (0, end))
    shape = s.Polygon([(-.17, a+1.04), (6.28, a+.98), (6.28, a+1.14),
                       (.42, 13.78), (.16, 13.78)])
    solid(f, "steel", shape, -.39, .39)
    if far:
        return
    f.beam("white", (.26, 13.77), (6.3, a+1.12), .115, .87, 0)
    f.beam("white", (-.17, a+1.1), (.16, 13.77), .12, .87, 0)
    f.beam("steel", (-.09, 13.09), (.02, 13.46), .32, .69, 0)
    for side in SIDES:
        face = Front(m, (x, end), (x, end+np.sign(end)), (x-side*np.sign(x), end))
        for u in (.57, 1.79, 3.01, 4.23, 5.45):
            top = 13.76+(a+1.12-13.76)*(u-.32)/5.98
            f.box("steel", u-.035, u+.035, a+1.09, top, side*.38, side*.409)
            for h in np.arange(a+1.22, top-.05, .2):
                face.bump("iron", u, h, .025, .408, .018, 4)


def cable(m, q, x, far):
    # The DSM picks up the saddles at 28 m, the centre at 16 m and the
    # anchor heads at 13 m. Use a parabola between the two towers.
    for y in (SOUTH, NORTH):
        tower(m, x if q < 0 else 8.91, y, far)
    for start, end, bays in ((SOUTH, NORTH, 24), (SOUTH, -88, 9), (NORTH, 93, 9)):
        ts = np.linspace(0, 1, bays+1)
        ys = start + ts*(end-start)
        if start == SOUTH and end == NORTH:
            hs = 16.15 + 11.94*(2*ts-1)**2
        else:
            hs = 28.09 - 20.4*ts + 5.55*ts**2
            anchorage(m, x, end, far)
        lamps = (5, 19) if bays == 24 else (4,)
        if far:
            beam(m, "cable", [(x-.25, x+.25, y, h-.25, h+.25) for y, h in zip(ys, hs)])
        else:
            rope(m, x, ys, hs)
        for i in range(1, bays):
            y = ys[i]
            if far:
                w = .26 if i in lamps else .13
                f = Front(m, (x, y), (x+1, y), (x, y+1))
                f.box("white", -.13, .13, level(y)+1.08, hs[i], -w, w)
            else:
                if i in lamps:
                    street_lamp(m, x, y)
                hanger(m, x, y, hs[i], (hs[i+1]-hs[i-1])/(ys[i+1]-ys[i-1]))


def parapet(m, q, stations, far):
    def band(name, d, w, lo, hi):
        beam(m, name, [(edge(q, y)+q*d, edge(q, y)+q*w, y, level(y)+lo, level(y)+hi)
                       for y in stations])

    if far:
        band("white", -.02, .56, -.64, .33)
        band("rail", 0, .54, -.22, 1.41)
        return
    # The bracketed fascia carries a pale plinth, square white posts and
    # open blue panels. A second rail forms the row of little square lights.
    band("steel", -.04, .34, -.5, .28)
    band("white", -.08, .37, .22, .36)
    band("white", -.07, .32, 1.28, 1.42)
    band("blue", .035, .21, .995, 1.095)
    band("blue", .025, .225, 1.205, 1.305)
    band("blue", .025, .225, .34, .44)
    band("white", -.04, .37, -.58, -.45)
    for a, b in zip(stations, stations[1:]):
        line = Front(m, (edge(q, a), a), (edge(q, b), b), (0, a))
        if b-a < 1:
            line.box("white", -.06, line.length, level(a)+.31, level(a)+1.32, -.035, .28, (0, 1))
            continue
        count = round((b-a)/2.16)
        step = line.length/count
        for i in range(count):
            y = a+(b-a)*i/count
            h = level(y)
            line.box("white", i*step-.095, i*step+.095, h+.28, h+1.31, -.035, .28, (0, 1))
            for k in range(1, 10):
                d = (i+k/10)*step
                z = level(y+(b-a)*k/(10*count))
                line.box("blue", d-.05, d+.05, z+.395, z+1.25, .061, .18, (0, 1))


def floor(m, q, x):
    # Each footway is cantilevered from the web under the stiffening girder.
    for u in ([x, x/2, 0] if q < 0 else [x, x/2]):
        beam(m, "steel", [(u-.15, u+.15, y, h-1.78, h-.5) for y, h in zip(STATIONS, LEVELS)])
        beam(m, "iron", [(u-.34, u+.34, y, h-1.9, h-1.76) for y, h in zip(STATIONS, LEVELS)])
    for y in np.linspace(-102, 105, 47):
        h = level(y)
        f = Front(m, (0, y), (1, y), (0, y+1))
        f.box("steel", 0, x, h-1.83, h-.48, -.12, .12)
        outer = edge(q, y)+q*.18
        solid(f, "steel", s.Polygon([(x, h-1.85), (outer, h-.79),
                                     (outer, h-.45), (x, h-.45)]), -.105, .105)
        f.beam("white", (x, h-1.84), (outer, h-.78), .12, .32, 0)
        g = Front(m, (outer, y), (outer, y+1), (0, y))
        solid(g, "white", s.Polygon([(-.33, h-.49), (.33, h-.49), (.11, h-.92),
                                     (-.11, h-.92)]), -.13, .13)


def deck(m, q, far):
    # The west suspension line follows the DSM. The east line moves 0.9 m
    # outward to clear the generated cycle track, its tower another 0.21 m.
    x = -7.5 if q < 0 else 8.7
    stations = [y for y in STATIONS if y not in (-80, -40, -20, 0, 20, 40, 60, 85)] if far else STATIONS
    if far:
        beam(m, "steel", [(0, x, y, level(y)-1.91, level(y)-.24) for y in stations])
        # Trace the lower flange of the brackets back to the main web.
        sweep(m, "steel", [[(x, level(y)-1.91, -y), (edge(q, y), level(y)-.84, -y),
                            (edge(q, y), level(y)-.24, -y), (x, level(y)-.24, -y)]
                           for y in stations])
    else:
        beam(m, "steel", [(0, edge(q, y), y, level(y)-.56, level(y)-.24) for y in stations])
        floor(m, q, x)
    parapet(m, q, stations, far)
    girder(m, q, x, far)
    for y in (-95.94, 100.94):
        entrance(m, x, y, far)
    cable(m, q, x, far)
    for sign in SIDES:
        abutment(m, q, sign)
    for y in (SOUTH, NORTH):
        pier(m, q, y, far)


# Match the open railings and the mix of red rope and white clamps at
# the switch distance, where each cable is about one pixel deep.
DISTANT = {"rail": (0x9695A4, .08, .64), "cable": (0xA45359, .17, .52)}
for q, name in ((-1, "chelsea-bridge"), (1, "chelsea-bridge-east")):
    for far in (False, True):
        model = Model(PAINT | DISTANT if far else PAINT)
        deck(model, q, far)
        t = .14215
        c = np.sqrt(1-t*t)
        for material, parts in model.tris.items():
            if parts:
                model.tris[material] = [np.concatenate(parts) @ [[c, 0, -t], [0, 1, 0], [t, 0, c]] + [.18, 0, 0]]
        model.save(Path(__file__).with_name(name + ("-far" if far else "") + ".glb"))
