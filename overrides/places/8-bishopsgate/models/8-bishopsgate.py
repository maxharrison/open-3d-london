"""8 Bishopsgate. OSM way/1136851840 and its parts, from E533085 N181174, give the plan: a stack of offset glass blocks.
It is newer than the survey. OSM gives 8, 24, 36 and 205 m. The heights in between come from photos 02 and 04: a camera was
fitted to the known edges of the Leadenhall Building and of 22 Bishopsgate, and both photos put the two upper steps 4 m below
those of OSM, at 99 and 186 m. All storeys are 3.95 m, and with them the lower steps of OSM fall on a floor again.
Photo 05 gives the braces, photos 01 to 04 the panes, fins and louvres, photo 00 the north side.
No photo shows the foot below about 55 m, so the lobby, the columns and the doors are a guess."""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

MATERIALS = {"glass": (0x9DB9CB, 0, .08), "glass:low": (0x8396A4, 0, .1), "glass:pale": (0xC3D0D6, 0, .1),
             "steel": (0x929EA9, .2, .45), "band": (0x9CAAB3, 0, .5), "dark": (0x2E363D, .1, .6),
             "roof": (0x868C90, 0, .9), "yellow": (0xC9AE1E, 0, .6)}
FLOOR = 3.95
STEP = 99                                      # The terrace, where the upper block begins
TOP = STEP + 22*FLOOR                          # 185.9, the roof of the upper block
CROWN, SKY, ROOF, RAIL = 187.1, 196.4, 202.4, 205      # The box on top: its foot, its glass storey, its roof and its rail
LOBBY, UNDER, SHELF = STEP - 23*FLOOR, STEP - 19*FLOOR, STEP - 16*FLOOR       # 8.15, 23.95 and 35.8
PAVILION = 40.6
DEEP = -5

# Rings from OSM, against the clock. The east end of the crown is 5 m further in than OSM has it, from photo 04.
UPPER = [(-22.56, 7.71), (36.67, 8), (36.76, 29.57), (-16.68, 28.31)]
BOX = [(-21.93, 13.8), (31.3, 14.9), (31.6, 29.45), (-17.81, 28.3)]
MIDDLE = [(-27.23, -11.44), (8.74, -18.52), (9.58, 7.83), (10.66, 28.89), (-13.61, 28.41)]
EAST = [(9.58, 7.83), (36.28, 8.54), (36.76, 29.57), (10.66, 28.89)]
SOUTH = [(-24.37, -39.74), (10.32, -36.88), (8.74, -18.52), (-21.53, -12.57)]
FOOT = [(-20.22, -31.08), (-15.86, -35.81), (10.15, -34.2), (8.74, -18.52), (9.58, 7.83), (10.66, 28.89), (-12.65, 28.45),
        (-18.16, 2.37), (-18.71, -13.12)]
HOUSE = [(-18.52, -33.78), (8.42, -33.2), (7.65, -18.31), (-19.22, -13.02)]
RECESS = 3.3                                   # The storey under the upper block in the east lies this far back
# The map's ground beside the walls, less the 16.85 m where the model stands.
GROUND = [(-29, -13, .3), (-24, 4, .35), (-20, 25, -.1), (-7, 30, 0), (10, 30, -1.1), (36, 31, -1.6), (38, 16, -1.85),
          (31, 6, -1.6), (14, 6, -1.2), (11, -8, -1.1), (11, -25, .2), (8, -39, .4), (-9, -40, .5), (-26, -41, .75),
          (-24, -25, .85)]


def front(m, a, b):
    """A wall with the block on its left, so outside is on the right when going from a to b."""
    a, b = np.array(a, float), np.array(b, float)
    return Front(m, a, b, (a+b)/2 + [a[1]-b[1], b[0]-a[0]])


def sides(ring):
    return list(zip(ring, ring[1:] + ring[:1]))


def ground(p):
    d = [(1/(.5 + np.hypot(p[0]-x, p[1]-y))**2, z) for x, y, z in GROUND]
    return sum(w*z for w, z in d) / sum(w for w, _ in d)


def flat(f, name, a, b, lo, hi, d):
    if b-a > .01 and hi-lo > .01:
        f.relief(name, s.box(a, lo, b, hi), d, d, "none")


def sheet(m, name, shape, y, down=False):
    """A flat floor, or a ceiling that faces down."""
    for t in s.get_parts(s.constrained_delaunay_triangles(shape if hasattr(shape, "area") else s.Polygon(shape))):
        c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
        t = np.array([(x, y, -n) for x, n in c])
        m.add(name, [t[::-1] if down else t])


def strip(f, name, p, q, wide, d):
    """A flat slanting band on the wall from p to q."""
    p, q = np.array(p), np.array(q)
    n = np.array([p[1]-q[1], q[0]-p[0]])
    n = n*wide/2/np.linalg.norm(n)
    f.relief(name, s.Polygon([p-n, q-n, q+n, p+n]), d, d, "none")


def bars(w, pitch):
    n = max(1, round(w/pitch))
    return np.linspace(0, w, n+1)


def floors(lo, hi):
    return [STEP + FLOOR*k for k in range(-25, 23) if lo - .1 < STEP + FLOOR*k < hi + .1]


# (bay, from the left, storey at its foot, storey at its top): the braces behind the south front in photo 05, counted down
# from the terrace. Each climbs four storeys across one bay. Below the ninth storey they are a guess.
BRACES = [(0, 5, 1), (2, 1, 5), (3, 5, 1), (0, 9, 5), (1, 5, 9), (3, 5, 9), (1, 13, 9), (2, 9, 13), (3, 13, 9), (0, 9, 13)]


def low(m, a, b, lo, hi, far, brace=False, pitch=1.5):
    """The lower blocks: upright fins on every pane and a pale band on every storey."""
    f = front(m, a, b)
    w = f.length
    flat(f, "glass:low", 0, w, lo, hi, 0)
    if brace:
        for bay, left, right in BRACES:
            p, q = STEP - left*FLOOR, STEP - right*FLOOR
            if min(p, q) > lo - .1:
                strip(f, "glass:pale", (w*bay/4 + .3, p), (w*(bay+1)/4 - .3, q), .6, .03)
    for z in floors(lo, hi):
        flat(f, "band", 0, w, max(lo, z-.35), min(hi, z+.3), .08)
    if far:
        for x in bars(w, 4.5):
            flat(f, "steel", max(0, x-.22), min(w, x+.22), lo, hi, .14)
    else:
        for x in bars(w, pitch):
            x = min(max(x, .08), w-.08)
            f.box("steel", x-.08, x+.08, lo, hi, 0, .32, (0, 1, 4))
        for z in floors(lo, hi)[1:-1]:
            f.box("steel", 0, w, z-.06, z+.06, .08, .16, (3, 4, 5))
    f.box("steel", 0, w, hi-.3, hi+.05, -.3, .34, () if not far else (0, 3, 5))


def high(m, a, b, rng, far, wide=None):
    """The upper block: large flat panes and pale bands, as in photo 01. wide is where the panes stop."""
    f = front(m, a, b)
    w = f.length
    g = wide or w
    flat(f, "glass", 0, g, STEP, TOP, 0)
    xs = bars(g, 3.15)
    # The top two storeys carry the box above on trusses, which show in photos 03 and 04.
    n = max(2, round(g/6.3))
    for k in range(n):
        x0, x1 = g*k/n, g*(k+1)/n
        if not far:
            for p, q in (((x0, TOP-2*FLOOR), ((x0+x1)/2, TOP-FLOOR)), (((x0+x1)/2, TOP-FLOOR), (x1, TOP-2*FLOOR))):
                strip(f, "glass:pale", p, q, .4, .03)
    for i, z in enumerate(floors(STEP, TOP)):
        if not far and i < 22:
            for x0, x1 in zip(xs, xs[1:]):
                if rng.random() < .09:
                    flat(f, "glass:pale", x0, x1, z+.4, z+FLOOR-rng.choice([1, 1.7, 2.4]), .04)
        flat(f, "band", 0, g, max(STEP, z-(.3 if far else .4)), min(TOP, z+(.35 if far else .45)), .08)
        if not far and 0 < i < 22:
            f.box("steel", 0, g, z-.06, z+.06, .08, .16, (3, 4, 5))
    flat(f, "band", 0, g, TOP-1.4, TOP, .08)
    if not far:
        for x in xs:
            flat(f, "steel", max(0, x-.06), min(g, x+.06), STEP, TOP, .12)
    f.box("steel", 0, w, TOP-.2, TOP+.15, -.4, .2, ())
    f.box("steel", 0, w, STEP-.15, STEP+.3, -.3, .2, ())
    return f


def east(m, rng, far):
    """Photo 04: five panes, then a blind strip with louvres on two of every four storeys."""
    f = high(m, UPPER[1], UPPER[2], rng, far, 13)
    w = f.length
    flat(f, "steel", 13, w, STEP, TOP, .1)
    if not far:
        for z in floors(STEP, TOP)[1:-1]:
            flat(f, "dark", 13, w, z-.05, z+.05, .13)
        flat(f, "dark", 12.95, 13.05, STEP, TOP, .13)
    for k in range(0, 22, 4):
        z = TOP - k*FLOOR
        for n in range(3 if far else 5):
            x = 13.9 + (2.6*n if far else 1.55*n)
            for j in (0,) if far else (0, 1):
                lo = z - 2*FLOOR + .3 if far else z - (j+1)*FLOOR + .2
                flat(f, "dark", x, x + (1.1 if far else .75), lo, z-.35 if far else lo + FLOOR - .45, .16)
                if not far:
                    f.box("steel", x-.12, x, lo, lo+FLOOR-.45, .1, .4, (0, 1, 4))


def north(m, rng, far):
    """Photo 00: panes at the west end, then blind glossy panels with a dark joint and two rows of small windows."""
    f = front(m, UPPER[2], UPPER[3])
    w = f.length
    flat(f, "glass:low", 0, w-9.5, STEP, TOP, 0)
    flat(f, "glass", w-9.5, w, STEP, TOP, 0)
    for i, z in enumerate(floors(STEP, TOP)):
        flat(f, "band", w-9.5, w, max(STEP, z-.4), min(TOP, z+.45), .06)
        if not far and 0 < i < 22:
            flat(f, "dark", 0, w-9.5, z-.05, z+.05, .04)
    flat(f, "dark", 25.4, 26.1, STEP, TOP, .06)
    if not far:
        for x in w - bars(9.5, 3.15):
            flat(f, "steel", max(0, x-.06), min(w, x+.06), STEP, TOP, .1)
        for x in bars(w-9.5, 3.15)[1:-1]:
            flat(f, "dark", x-.03, x+.03, STEP, TOP, .04)
        for x in (w-21, w-14):
            for z in floors(STEP, TOP)[:-1:2]:
                flat(f, "dark", x, x+1.3, z+.9, z+3, .08)
    f.box("steel", 0, w, TOP-.2, TOP+.15, -.4, .2, ())
    f.box("steel", 0, w, STEP-.15, STEP+.3, -.3, .2, ())


def crown(m, far):
    """Two storeys of louvres, a glass storey and a glass rail, from photos 01, 03 and 04."""
    for k, (a, b) in enumerate(sides(BOX)):
        f = front(m, a, b)
        w = f.length
        flat(f, "steel", 0, w, CROWN, SKY, 0)
        flat(f, "glass", 0, w, SKY, ROOF, 0)
        for lo, hi in ((CROWN, CROWN+.8), (SKY-.75, SKY+.6), (ROOF-1.4, ROOF)):
            flat(f, "band", 0, w, lo, hi, .06)
        if k == 1:                             # The east side is blind at its north end
            flat(f, "steel", 5, w, SKY+.6, ROOF-1.4, .05)
            for x in (10.2, 12):
                flat(f, "dark", x, x+.8, SKY+.7, ROOF-1.6, .1)
        pitch = 3.5 if far else 1.75
        n = int((w-1.6)/pitch)
        half = .75 if far else .36
        for i in range(n):
            x = w/2 + (i-(n-1)/2)*pitch
            for lo, hi in ((CROWN+1.2, SKY-1),) if far else ((CROWN+1.2, CROWN+4.6), (CROWN+4.9, SKY-1)):
                flat(f, "dark", x-half, x+half, lo, hi, .05)
        f.box("steel", 0, w, CROWN-.1, CROWN+.15, -.3, .15, ())
        for lo, hi, d in ((ROOF, RAIL, .05), (ROOF, RAIL, -.06)):
            g = f if d > 0 else front(m, b, a)
            flat(g, "glass:pale", 0, w, lo, hi, .05 if d > 0 else .06)
        if not far:
            f.box("steel", 0, w, ROOF-.1, ROOF+.1, 0, .16, ())
            f.box("steel", 0, w, RAIL-.1, RAIL+.05, -.1, .14, ())
            for x in bars(w, 1.75)[1:-1]:
                f.box("steel", x-.05, x+.05, SKY, RAIL-.1, .04, .14, (0, 1, 4))
            f.box("steel", 0, w, CROWN+4.65, CROWN+4.85, 0, .1, (3, 4, 5))
    sheet(m, "roof", BOX, ROOF+.02)
    sheet(m, "dark", BOX, CROWN, True)
    inner = [(-19.5, 14.9), (30.3, 15.9), (30.6, 28.6), (-15.8, 27.4)]
    for a, b in sides(inner):                  # The dark joint between the box and the block
        flat(front(m, a, b), "dark", 0, np.hypot(b[0]-a[0], b[1]-a[1]), TOP, CROWN, 0)
    m.prism("steel", [(-15, 19), (2, 19.4), (2, 26.5), (-13, 26)], ROOF, RAIL-.3, "roof")
    m.prism("steel", [(5, 21.5), (28, 22), (28, 27), (5, 26.5)], ROOF, RAIL-1, "roof")


def cradle(m, x, y, z, way, reach, tall, far):
    """A yellow crane for the window cleaners: a portal with a long arm."""
    way = np.array(way, float)
    way /= np.hypot(*way)
    side = np.array([-way[1], way[0]])
    p = lambda u, v, h: np.array([x + way[0]*u + side[0]*v, z + h, -(y + way[1]*u + side[1]*v)])
    m.beam("yellow", p(-3, 0, tall), p(reach, 0, tall+1), .7, .8, np.array([0, 1, 0]))
    for u in (-2, 1.4):
        m.beam("yellow", p(u, 0, 0), p(u, 0, tall), .7, .6, np.array([way[0], 0, -way[1]]))
    if not far:
        m.beam("yellow", p(-2.6, 0, .4), p(2, 0, .4), 1.6, .6, np.array([0, 1, 0]))
        m.beam("yellow", p(reach-.4, -1.2, tall+.7), p(reach-.4, 1.2, tall+.7), .3, .3, np.array([0, 1, 0]))


def rail(m, a, b, z):
    """A glass rail with a steel top, seen from both sides."""
    f, g = front(m, a, b), front(m, b, a)
    flat(f, "glass:pale", 0, f.length, z, z+1.2, -.25)
    flat(g, "glass:pale", 0, f.length, z, z+1.2, .3)
    f.box("steel", 0, f.length, z+1.15, z+1.27, -.33, -.2, (3, 5))


def foot(m, far):
    """The lobby behind the columns. A guess."""
    for k, (a, b) in enumerate(sides(FOOT)):
        f = front(m, a, b)
        w, base = f.length, max(ground(a), ground(b)) + .1
        top = UNDER if k > 5 else LOBBY
        blind = k in (3, 4, 5)
        flat(f, "steel" if blind else "glass", 0, w, DEEP, LOBBY, 0)
        if far:
            continue
        f.box("dark", 0, w, DEEP, base, -.2, .1, (0, 3, 5))
        f.box("steel", 0, w, LOBBY-.9, LOBBY-.02, 0, .15, (3, 5))
        for x in bars(w, 3):
            x = min(max(x, .08), w-.08)
            f.box("steel", x-.08, x+.08, base, LOBBY-.9, 0, .2, (0, 1, 4))
        if not blind:
            f.box("steel", 0, w, base+3, base+3.2, 0, .14, (3, 5))
        if k in (1, 7):
            doors(f, w/2, min(ground(a), ground(b)))
    posts = [(-22.9, -38.6), (-15.2, -38), (-7.5, -37.4), (.2, -36.8), (8.6, -36), (-22.6, -30.6), (-21.7, -22.2), (-21, -14.6)]
    for x, y in posts:
        t = np.arange(4 if far else 12)*2*np.pi/(4 if far else 12)
        m.prism("steel", [(x + .55*np.cos(q), y + .55*np.sin(q)) for q in t], DEEP, LOBBY)


def doors(f, x, y):
    f.box("steel", x-3, x+3, y+3, y+3.25, 0, 1.4)
    for k in (-3, -.12, 2.75):
        f.box("steel", x+k, x+k+.25, y-.6, y+3, 0, .5, (0, 1, 4))
    for k in (-1.45, 1.45):
        flat(f, "glass:pale", x+k-1.3, x+k+1.3, y-.6, y+3, .22)
        f.box("dark", x+k-.06, x+k+.06, y-.6, y+3, .22, .3, (0, 1, 4))


def lower_north(m, a, b, lo, hi, far):
    """Photo 00: narrow panes at the west corner, then pale panels with small windows in one or two columns."""
    f = front(m, a, b)
    w = f.length
    flat(f, "steel", 0, w-5.6, lo, hi, 0)
    flat(f, "glass:low", w-5.6, w, lo, hi, 0)
    for i, z in enumerate(floors(lo, hi)):
        flat(f, "band" if far else "steel", w-5.6, w, max(lo, z-.12), min(hi, z+.12), .08)
        if not far:
            f.box("steel", 0, w-5.6, max(lo, z-.05), min(hi, z+.1), 0, .1, (3, 5))
            if i % 4 < 2 and z < hi - 1:
                flat(f, "dark", w-9.2, w-7.8, z+.8, z+3.2, .04)
            if i % 2 and z < hi - 1:
                flat(f, "dark", w-17.6, w-16.4, z+.8, z+3.2, .04)
    if not far:
        for x in w - bars(5.6, 1.4):
            x = min(x, w-.08)
            f.box("steel", x-.07, x+.07, lo, hi, 0, .25, (0, 1, 4))


def stack(m, far):
    s0, s1, s2, s3 = SOUTH
    for a, b in ((s0, s1), (s1, s2), (s3, s0)):
        low(m, a, b, LOBBY, SHELF, far)
    sheet(m, "roof", SOUTH, SHELF)
    sheet(m, "steel", s.Polygon(SOUTH).difference(s.Polygon(FOOT)), LOBBY, True)
    for a, b in sides(HOUSE)[:2] + sides(HOUSE)[3:]:
        f = front(m, a, b)
        flat(f, "glass", 0, f.length, SHELF, PAVILION, 0)
        f.box("steel", 0, f.length, PAVILION-.6, PAVILION, -.3, .5, () if not far else (0, 3, 5))
        if not far:
            for x in bars(f.length, 3):
                flat(f, "steel", max(0, x-.06), min(f.length, x+.06), SHELF, PAVILION, .06)
    sheet(m, "roof", HOUSE, PAVILION)

    m0, m1, m2, m3, m4 = MIDDLE
    low(m, m0, m1, UNDER, STEP, far, True)
    low(m, m1, m2, LOBBY, STEP, far)
    low(m, m4, m0, UNDER, STEP, far, True)
    # Between the lobby and the overhang the wall lies further back.
    low(m, FOOT[6], FOOT[7], LOBBY, UNDER, far)
    low(m, FOOT[7], FOOT[8], LOBBY, UNDER, far)
    lower_north(m, m3, m4, LOBBY, STEP, far)
    sheet(m, "roof", MIDDLE, STEP)
    sheet(m, "steel", s.Polygon(MIDDLE).difference(s.Polygon(FOOT)), UNDER, True)

    # The east block. Its top storey is open to the south, under the edge of the upper block.
    e0, e1, e2, e3 = (np.array(p) for p in EAST)
    up = (e2-e1)/np.linalg.norm(e2-e1)*RECESS
    back0, back1 = e0 + up, e1 + up
    low(m, e0, e1, DEEP, STEP-FLOOR, far)
    low(m, back0, back1, STEP-FLOOR, STEP, far)
    low(m, e1, back1, DEEP, STEP-FLOOR, far)
    low(m, back1, e2, DEEP, STEP, far)
    plain(m, e2, e3, far)
    sheet(m, "roof", [tuple(p) for p in (e0, e1, back1, back0)], STEP-FLOOR)
    sheet(m, "steel", [tuple(p) for p in (e0, UPPER[1], UPPER[2], back1, back0)], STEP-.1, True)
    sheet(m, "steel", s.Polygon(UPPER).difference(s.union(s.Polygon(MIDDLE), s.Polygon(EAST))), STEP-.1, True)


def plain(m, a, b, far):
    f = front(m, a, b)
    flat(f, "steel", 0, f.length, DEEP, STEP, 0)
    if not far:
        for z in floors(LOBBY, STEP):
            f.box("steel", 0, f.length, z-.05, z+.1, 0, .1, (3, 5))


def build(name, far):
    m, rng = Model(MATERIALS), np.random.default_rng(8)
    stack(m, far)
    high(m, UPPER[0], UPPER[1], rng, far)
    high(m, UPPER[3], UPPER[0], rng, far)
    east(m, rng, far)
    north(m, rng, far)
    sheet(m, "roof", UPPER, TOP)
    crown(m, far)
    foot(m, far)
    cradle(m, 9, 18, ROOF, (-1, .05), 10.5, 4.6, far)
    cradle(m, 3, -13, STEP, (-1, .5), 5, 2.2, far)
    if not far:
        rail(m, UPPER[0], UPPER[1], TOP)
        rail(m, UPPER[1], UPPER[2], TOP)
        rail(m, MIDDLE[0], MIDDLE[1], STEP)
        rail(m, MIDDLE[1], MIDDLE[2], STEP)
        rail(m, EAST[0], EAST[1], STEP-FLOOR)
        rail(m, SOUTH[0], SOUTH[1], SHELF)
        rail(m, SOUTH[3], SOUTH[0], SHELF)
        m.prism("steel", [(-2, -14.5), (7, -16.2), (7.6, -9), (-1, -7.5)], STEP, STEP+1.6, "roof")
    m.save(Path(__file__).with_name(name))


build("8-bishopsgate.glb", False)
build("8-bishopsgate-far.glb", True)
