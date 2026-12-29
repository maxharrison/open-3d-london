"""Liverpool Street station. OSM way/4959629, from E533208 N181710, gives the outline and the two towers in Liverpool Street.
All plans here are along the shed: u runs across it to the east and v along it to the north, from the south west corner.
Heights are measured from 12.99 m above sea level.

The 1 m survey gives the roof: two naves with ridges at u 30 and 64.6, two transepts at v 27 and 109.3, all 20.3 m high,
and between them small gables every 9.14 m. It also gives a tower of the Bishopsgate entrance, 30 m high.
Photos 01, 03 and 05 show the open north end with its white boards, 04 to 08 and 15 to 17 the inside, 09 to 14 the front in
Liverpool Street and 02 the one in Bishopsgate. Photo 00 shows the roof from above.
The tracks and the concourse lie about 5 m below the street, at their real depth. The survey gives 10.2 m above sea level for the
floor of the hall and of the platforms, and 8.7 m for the ballast between them at the north end. OSM gives the platforms and tracks.
liverpool-street-inside.py has the walkways at street level, the stairs, the shops, the gates and platforms 11 to 17."""
from pathlib import Path

import numpy as np
import shapely as s
from shapely.affinity import translate

from kit import Front, Model

MATERIALS = {"glass": (0xBFCBD0, 0, .08), "old": (0x766C57, 0, .75), "brick": (0xB59E82, 0, .85), "pale": (0xDCD5C3, 0, .7),
             "iron": (0x262E3A, .3, .5), "lead": (0x8D949A, .2, .6), "floor": (0xC8C4BA, 0, .7), "ballast": (0x57504A, 0, .95)}
DROP = 1.45                                    # The map puts the station at 14.44 m
DEEP, FLOOR = -7, 2.1                          # The foot of all walls, and the floor at street level
HALL = 10.2 - 12.99                            # The floor of the concourse
CEILING = 1.5                                  # The ceilings below the street, and the foot of the walls above them
WIDE, LONG, BAY = 96.7, 228.4, 9.14
NAVES, TRANSEPTS = (30, 64.6), (27, 109.3)
# Height of the roof at some distance from the ridge, from the survey.
NAVE = [(0, 20.3), (6, 17.45), (9.8, 15.7), (12.1, 14.45)]
TRANSEPT = [(0, 20.3), (6, 17.3), (7.6, 16.4), (9.3, 14.9), (13.72, 12.3)]
RIDGE, VALLEY = 14.45, 12.3                    # The small gables
GABLES = [109.3 + BAY*k for k in range(-7, 13) if abs(k) > 1]
SOUTH = 9.5                                    # A last small gable along the south side, at v
EAST = 115.5                                   # The gable in Bishopsgate
ROWS = 18, 42, 52.5, 76.6                      # Lines of columns
FRAMES = [109.3 + BAY*(k+.5) for k in range(-8, 13) if k not in (-1, 0)]
CAPITAL = 8.7
# The platforms from OSM: the west and the east edge at the buffers and at the north end.
PLATFORMS = [((.8, 6.3), (.8, 7)), ((15.7, 22.1), (16.8, 23.2)), ((29.3, 37.1), (30.2, 38.1)), ((46.1, 54.1), (46.1, 54.1)), ((63.1, 73.1), (63.7, 73.7)), ((81.7, 87.6), (83.4, 87.6))]
# The middle of each track at the buffers and at the north end.
TRACKS = [(8.7, 10), (13.3, 15), (24.4, 25.2), (27.4, 28), (39.5, 40), (43.7, 44), (56.1, 56), (61.4, 61.2), (74.9, 75.6), (79.5, 81)]
STOP, LAST, END = 38, 221, 227.4               # The buffers, the end of the platforms, and the wall below Exchange Square
TOWER_W, TOWER_E = (2.1, -2.75), (14.7, -2.9)
TOWER_S, TOWER_N = (115.2, 14.2), (115.2, 39.4)


def platform(v):
    """The height of the platforms. They fall by .6 m to the north, about as the tracks do."""
    return float(np.interp(v, [STOP, LAST], [HALL, HALL-.6]))


def bed(v):
    """The height of the ballast, 1.1 m below the platforms. It reaches 8.5 m above sea level at the north end."""
    return float(np.interp(v, [STOP, LAST, END], [HALL-1.1, HALL-1.67, HALL-1.7]))


# The roof: every plane lies where it is higher than all others.
class Plane:
    def __init__(self, box, along, a, b, zone):
        """A slope over a box in plan. It falls from a to b, each (position, height), across the ridge's direction."""
        self.box, self.along, self.zone, self.a, self.b = s.box(*box), along, zone, a, b
        k = (b[1]-a[1]) / (b[0]-a[0])
        self.k = (0, k) if along == "u" else (k, 0)
        self.c = a[1] - k*a[0]

    def h(self, u, v):
        return self.k[0]*u + self.k[1]*v + self.c

    def above(self, other):
        """Where this plane is higher, as a large polygon."""
        a, b, c = self.k[0]-other.k[0], self.k[1]-other.k[1], self.c-other.c
        n = np.hypot(a, b)
        if n < 1e-9:
            return s.box(-999, -999, 999, 999) if c > 0 else s.Polygon()
        p, d, t = np.array([-a*c, -b*c])/n**2, np.array([a, b])/n, np.array([-b, a])/n
        return s.Polygon([p-999*t, p+999*t, p+999*t+1999*d, p-999*t+1999*d])


def ridge(along, centre, start, stop, profile, zone, sides=(-1, 1)):
    planes = []
    for sign in sides:
        for k, (a, b) in enumerate(zip(profile, profile[1:])):
            lo, hi = sorted((centre + sign*a[0], centre + sign*b[0]))
            box = (start, lo, stop, hi) if along == "u" else (lo, start, hi, stop)
            planes.append(Plane(box, along, (centre+sign*a[0], a[1]), (centre+sign*b[0], b[1]), (zone, k, sign)))
    return planes


def roof_planes():
    middle = TRANSEPTS[1]
    planes = ridge("u", TRANSEPTS[0], 0, EAST, TRANSEPT, "south") + ridge("u", middle, 0, WIDE, TRANSEPT, "north")
    for c in NAVES:
        planes += ridge("v", c, TRANSEPTS[0] if c == 30 else 7.4, middle, NAVE, "south")
        planes += ridge("v", c, middle, LONG, NAVE, "north")
    for c in GABLES:
        planes += ridge("u", c, 0, WIDE, [(0, RIDGE), (min(BAY/2, LONG-c), RIDGE - (RIDGE-VALLEY)*min(1, (LONG-c)/BAY*2))], "gable", (1,))
        planes += ridge("u", c, 0, WIDE, [(0, RIDGE), (BAY/2, VALLEY)], "gable", (-1,))
    last = GABLES[-1] + BAY/2
    planes += [Plane((0, last, WIDE, LONG), "u", (last, VALLEY), (last+BAY/2, RIDGE), ("gable", 0, -1))]
    planes += ridge("u", SOUTH, 0, 113, [(0, 14.3), (4.2, 12.5)], "low")
    return planes


def shape_of(planes):
    """The part of each plane that shows from above."""
    result = []
    for i, p in enumerate(planes):
        shape = p.box
        for j, q in enumerate(planes):
            if i != j and shape.intersects(q.box):
                higher = q.box.intersection(q.above(p))
                if higher.area > 1e-6:
                    shape = shape.difference(higher)
        # The south side stops at the hotel and at the glass front.
        shape = shape.difference(s.box(49, -9, 200, 7.4)).difference(s.box(-9, -9, 49, 5))
        shape = s.set_precision(shape, .01).simplify(.01)
        shape = s.unary_union([x for x in s.get_parts(shape) if x.geom_type == "Polygon" and x.area > .02])
        result.append((p, shape))
    return [x for x in result if not x[1].is_empty]


def lay(m, name, plane, shape, lift=0, down=False):
    """Put a flat shape on a plane of the roof."""
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon" or part.area < .005:
            continue
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            if t.area < .002:
                continue
            c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
            v = np.array([(u, plane.h(u, w) + lift, -w) for u, w in c])
            m.add(name, [v[::-1] if down else v])


def stripes(plane, shape, pitch, width):
    """Bars that run down the slope."""
    u0, v0, u1, v1 = shape.bounds
    along = plane.along == "u"
    lo, hi = (u0, u1) if along else (v0, v1)
    first = np.ceil(lo/pitch)*pitch
    bars = [s.box(x-width/2, v0, x+width/2, v1) if along else s.box(u0, x-width/2, u1, x+width/2) for x in np.arange(first, hi, pitch)]
    return [part for b in bars for part in s.get_parts(b.intersection(shape)) if part.geom_type == "Polygon"]


def edge(plane, shape, at, width):
    """A band along the ridge's direction, at a distance from its upper edge."""
    top = plane.a[0]
    sign = np.sign(plane.b[0]-top)
    lo, hi = sorted((top + sign*at, top + sign*(at+width)))
    return shape.intersection(s.box(-99, lo, 299, hi) if plane.along == "u" else s.box(lo, -99, hi, 299))


def roof(m, far):
    for p, shape in shape_of(roof_planes()):
        zone, k, sign = p.zone
        if far:                                # Fewer corners on straight edges
            shape = shape.simplify(.05)
        name = {"south": "glass", "north": "old", "gable": "glass" if sign > 0 else "pale", "low": "lead"}[zone]
        lay(m, name, p, shape)
        if zone == "gable" and sign < 0:       # A strip of glass under the ridge, on the slope that faces south
            lay(m, "glass", p, edge(p, shape.buffer(-.8, join_style="mitre"), .5, 1.7), .1)
        if far:
            continue
        # Under the roof: bright panes near the ridge and pale sheets below them.
        under = {"south": "glass" if k == 0 else "pale", "north": "old" if k == 0 else "lead", "gable": "pale", "low": "pale"}[zone]
        lay(m, under, p, shape, -.35, True)
        pitch = {"south": 2.285, "north": 3.047, "gable": 4.83, "low": 4.57}[zone]
        for bar in stripes(p, shape, pitch, .12):
            if bar.area > .05:
                lay(m, "lead" if zone != "low" else "iron", p, bar, .06)
                if k == 0:
                    lay(m, "iron", p, bar, -.42, True)
        if zone in ("south", "north") and k in (1, 2):
            for bar in stripes(p, shape, BAY/2 if zone == "south" else BAY, .16):
                lay(m, "iron", p, bar, -.42, True)
        if zone in ("south", "north"):
            lay(m, "lead", p, edge(p, shape, 0, .35), .14)
            if k in (0, 1):                    # A long beam under each break in the slope
                lay(m, "iron", p, edge(p, shape, 0, .3), -.5, True)
    # The upright faces between the edges of the naves and the small gables.
    for c in NAVES:
        for sign in (-1, 1):
            u = c + sign*12.1
            for lo, hi in ((40.7, 95.6), (123, LONG)):
                p, q = ((u, hi), (u, lo)) if sign < 0 else ((u, lo), (u, hi))
                upright(m, "lead", p, q, 12.2, 14.45)


def upright(m, name, a, b, lo, hi):
    """A face from a to b. Its outside is on the right of the way."""
    p = lambda q, y: (q[0], y, -q[1])
    m.add(name, [[p(a, lo), p(b, lo), p(b, hi)], [p(a, lo), p(b, hi), p(a, hi)]])


def front(m, a, b):
    """A wall from a to b. Its outside is on the right of the way."""
    a, b = np.array(a, float), np.array(b, float)
    return Front(m, a, b, (a+b)/2 + np.array([a[1]-b[1], b[0]-a[0]]))


def flat(f, name, shape, d):
    f.relief(name, shape, d, d, "none")


def slab(m, name, ring, lo, hi, side=None):
    m.prism(side or name, ring, lo, hi, name)


def box(u0, v0, u1, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]


def top_line(planes, u, lo, hi):
    """The edge of the roof over a wall that runs along the shed."""
    vs = sorted({lo, hi, *[round(x, 3) for p in planes if p.along == "u" for x in p.box.bounds[1::2] if lo < x < hi]})
    cover = lambda v: max([p.h(u, v) for p in planes if p.box.buffer(.001).contains(s.Point(u, v))], default=12.5)
    return [(v, cover(v)) for v in vs]


# The long wall in the west, and the parts of all brick walls.
def lancets(c, tall=11.2):
    """Three narrow windows in one arch, the middle one taller."""
    return [(c, .95, 2.9, tall), (c-2.45, .85, 2.9, tall-2.2), (c+2.45, .85, 2.9, tall-2.2)]


def pane(f, shape, d, name="pale", step=1.15):
    """Glass with a few bars and a stone rail across the middle."""
    x0, y0, x1, y1 = shape.bounds
    flat(f, "glass", shape, d)
    flat(f, name, s.box((x0+x1)/2-.06, y0, (x0+x1)/2+.06, y1-.1), d+.05)
    for y in np.arange(y0 + step, y1 - .6, step):
        flat(f, name, s.box(x0, y-.05, x1, y+.05), d+.05)


def arched_wall(m, a, b, top, windows, arches=(), doors=(), far=False, thick=.8, foot=DEEP):
    """A brick wall with windows, seen from both sides. top is a list of (s, height)."""
    f, g = front(m, a, b), front(m, b, a)
    w = f.length
    turn = lambda shape: s.transform(shape, lambda c: np.stack([w-c[:, 0], c[:, 1]], 1))
    holes = [f.opening(x, h, y0, y1, True, 4) for x, h, y0, y1 in windows]
    gaps = [s.box(x-h, FLOOR if y0 is None else y0, x+h, y1) for x, h, y0, y1 in doors]
    solid = s.Polygon([(0, foot), (w, foot), *reversed(top)])
    if far:
        wall = solid.difference(s.union_all(gaps)) if gaps else solid
        f.relief("brick", wall, -thick, 0, "holes")
        flat(g, "brick", turn(wall), thick)
        if windows:
            flat(f, "glass", s.union_all(holes), .1)
        return f
    niches = s.union_all([f.opening(x, h, y0, y1, True, 7) for x, h, y0, y1 in arches]) if arches else s.Polygon()
    cut = s.union_all([*holes, *gaps])
    f.relief("brick", solid.difference(niches).difference(cut), -.25, 0, "holes")
    if arches:
        flat(f, "brick", niches.difference(cut), -.25)
        f.reveal("brick", niches, -.25, 0) if niches.geom_type == "Polygon" else [f.reveal("brick", n, -.25, 0) for n in s.get_parts(niches)]
        for n in s.get_parts(niches):          # A pale line round the arch
            x0, y0, x1, y1 = n.bounds
            flat(f, "pale", n.buffer(.18, join_style="mitre").difference(n).intersection(s.box(x0-1, y1-(x1-x0)/2, x1+1, 99)).intersection(solid), .04)
    flat(g, "brick", turn(solid.difference(cut)), thick)
    for hole in [*holes, *gaps]:
        f.reveal("brick", hole, -thick, -.25 if arches else 0)
    for hole in holes:
        pane(f, hole, -.45)
        pane(g, turn(hole), .47, step=2.3)
    return f


def west(m, planes, far):
    top = [(v, h + .35) for v, h in top_line(planes, .5, 5, LONG)]
    centres = [18.0, 27.0, 36.0, *[c for c in GABLES if c < 226], 100.2, 109.3, 118.4]
    windows = [(c, 2.6, 2.9 if c > 28 else 4.9, 10) for c in centres] if far else [x for c in centres for x in lancets(c)]
    # Two doors lead to Broadgate, below shorter windows.
    doors = [(18, 1, None, 4.6), (24.55, 1, None, 4.6)]
    windows = [(c, h, 4.9 if any(abs(c-d[0]) < .1 for d in doors) else y0, y1) for c, h, y0, y1 in windows]
    arches = [(c, 3.9, DEEP, 12.5) for c in centres]
    for c in TRANSEPTS:                        # Five lights under the high gable
        windows += [(c+x, .5, 13.9, y) for x, y in ((0, 18), (-1.7, 17), (1.7, 17), (-3.4, 16), (3.4, 16))]
    # Turned round, because the outside looks west: s runs from the north end to the south.
    w = LONG
    back = lambda x: w - x
    f = arched_wall(m, (0, LONG), (0, 0), [(0, top[-1][1]), *[(back(v), h) for v, h in reversed(top)], (w, 12.8)],
                    [(back(x), h, y0, y1) for x, h, y0, y1 in windows], [(back(x), h, y0, y1) for x, h, y0, y1 in arches], [(back(x), h, y0, y1) for x, h, y0, y1 in doors], far)
    if far:
        return
    line = s.LineString([(back(v), h) for v, h in reversed(top)])
    flat(f, "pale", line.buffer(.17, cap_style="flat", join_style="mitre"), .06)
    f.box("pale", 0, w, 2.2, 2.45, 0, .08, (3, 4, 5))
    for v in [13.5, 22.5, 31.5, *FRAMES, 104.7, 113.9]:
        f.box("brick", back(v)-.45, back(v)+.45, DEEP, 9, 0, .25, (0,))
        f.box("pale", back(v)-.5, back(v)+.5, 9, 9.35, 0, .32)


def east(m, planes, far):
    """The offices stand against this wall, so it only shows from inside. OSM moves out by 4 m north of them."""
    skin = [(WIDE, 40.7), (100.3, 130.1), (101.2, LONG)]
    for a, b in zip(skin, skin[1:]):           # Platforms 11 to 17 lie below
        upright(m, "brick", a, b, CEILING, 13)
    upright(m, "brick", skin[-1], (WIDE, LONG), CEILING, 13)
    m.add("lead", [[(u, 13, -v) for u, v in t] for t in (((WIDE, 40.7), (100.3, 130.1), (WIDE, 130.1)),
                                                      ((WIDE, 130.1), (100.3, 130.1), (101.2, LONG)), ((WIDE, 130.1), (101.2, LONG), (WIDE, LONG)))])
    top = [(v-40.7, h) for v, h in top_line(planes, WIDE-.5, 40.7, LONG)]
    w = LONG - 40.7
    inner = front(m, (WIDE-2.7, LONG), (WIDE-2.7, 40.7))
    flat(inner, "brick", s.Polygon([(0, CEILING), (w, CEILING), *[(w-x, h-.2) for x, h in top]]), 0)
    # Below the street the wall stands further west, between platforms 10 and 11. OSM has it.
    upright(m, "brick", (87.6, END), (87.6, 38.9), DEEP, CEILING)
    slab(m, "pale", box(87.6, 38.9, WIDE-2.7, LONG), CEILING, FLOOR)
    outer = front(m, (WIDE, 40.7), (WIDE, LONG))
    flat(outer, "brick", s.Polygon([(0, 12), (w, 12), *reversed([(x, h+.05) for x, h in top])]), 0)
    if far:
        return
    for v in FRAMES:                           # Piers and blind arches
        inner.box("brick", LONG-v-.5, LONG-v+.5, FLOOR, CAPITAL, 0, .4, (0, 4))
        inner.box("pale", LONG-v-.6, LONG-v+.6, CAPITAL-.4, CAPITAL, 0, .5, (4,))


def hotel(m, planes, far):
    """The back of the hotel, with white windows and a large round panel at the end of the east nave, as in 05 and 16."""
    f = front(m, (113, 7.5), (49.1, 7.5))      # Looks north
    w = f.length
    at = lambda u: 113-u
    c = at(NAVES[1])
    solid = s.union_all([s.box(0, DEEP, w, 13.9), s.Polygon([(c-12.1, 13.8), *[(c+x, y) for d, y in reversed(NAVE) for x in (-d,)],
                                                            *[(c+d, y) for d, y in NAVE[1:]], (c+12.1, 13.8)])])
    flat(f, "brick", solid, 0)
    g = front(m, (49.1, 5), (26, 5))
    flat(g, "brick", s.box(0, DEEP, g.length, 13), 0)
    for p, q in (((26, 5), (49.1, 5)), ((49.1, 5), (49.1, 7.5)), ((49.1, 7.5), (49.1, 5)), ((49.1, 7.5), (113, 7.5))):
        upright(m, "brick", p, q, DEEP, 13.5)
    if far:
        return
    t = np.linspace(.12*np.pi, .88*np.pi, 13)
    arc = s.Polygon([(c + 9.6*np.cos(a), 8.9 + 8.6*np.sin(a)) for a in t])
    flat(f, "pale", arc.buffer(.55, join_style="mitre").difference(arc), .15)
    for x, half, y0, y1 in ((c, 1.3, 13, 16.2), (c-4, .8, 13, 15), (c+4, .8, 13, 15)):
        flat(f, "pale", s.box(x-half-.25, y0-.3, x+half+.25, y1+.3), .1)
        flat(f, "glass", s.box(x-half, y0, x+half, y1), .15)
        flat(f, "pale", s.box(x-.06, y0, x+.06, y1), .2)
    for k in range(11):
        for wall, x0 in ((f, 5.5 + 5.6*k),) + (((g, 3 + 5.6*k),) if k < 4 else ()):
            for y0, y1 in ((7.3, 9.6), (10.3, 11.9)):
                flat(wall, "pale", s.box(x0-.95, y0-.2, x0+.95, y1+.25), .08)
                flat(wall, "glass", s.box(x0-.7, y0, x0+.7, y1), .12)
                flat(wall, "pale", s.box(x0-.05, y0, x0+.05, y1), .16)
            wall.box("iron", x0-1.9, x0+1.9, FLOOR, 5.2, 0, .1, (0, 4))
            flat(wall, "glass", s.box(x0-1.7, FLOOR+.3, x0+1.7, 4.5), .15)


def bishopsgate(m, planes, far):
    """The hall behind the entrance in Bishopsgate: a brick gable between two towers, as in 02."""
    a, b = 16.8, 37
    ridge_v = TRANSEPTS[0]
    under = lambda v: np.interp(abs(v-ridge_v), *zip(*TRANSEPT))
    top = [(v-a, under(v)+.35) for v in (a, 19.4, ridge_v, 34.6, b)]
    mid = ridge_v - a
    windows = [(mid+x, .75, 13.4, y) for x, y in ((0, 16.2), (-2.6, 15.4), (2.6, 15.4))]
    if far:
        windows = []
    windows += [(mid+x+y, .75, 6.6, 10.8) for x in (-6.4, 0, 6.4) for y in (-1.1, 1.1)]
    f = arched_wall(m, (EAST, a), (EAST, b), top, windows, [(mid+x, 2.6, 6.2, 12.4) for x in (-6.4, 0, 6.4)],
                    [(mid+x, 2.3, None, 5.4) for x in (-6.4, 0, 6.4)], far, foot=CEILING)
    flat(f, "lead", s.LineString(top).buffer(.2, cap_style="flat", join_style="mitre"), .06)
    # The sides of the hall. The north half stands outside the outline of OSM, but the survey has it.
    g, inner = front(m, (113, 40.6), (96.7, 40.6)), front(m, (96.7, 40), (113, 40))
    flat(g, "brick", s.box(0, CEILING, g.length, 12.6), 0)
    flat(inner, "brick", s.box(0, CEILING, g.length, 12.4), 0)
    upright(m, "brick", (113, 7.5), (113, 12), CEILING, 13.5)
    upright(m, "brick", (113, 12), (113, 7.5), CEILING, 13.5)
    if far:
        return
    for y in (5.9, 12.7):
        f.box("pale", 0, f.length, y-.12, y+.12, 0, .12, (3, 5) if y > 6 else (0, 3, 5))


def vault(m, far):
    """The white glass porch that stands free in front of the gable. The survey gives its plan and heights, and 02 its parts.
    The glass of its sides and front is not drawn, so that people see through it."""
    u0, u1, mid, low, high, r = 121, 137, 27.3, 1, 6.1, 5.2
    t = np.linspace(0, np.pi, 6 if far else 13)
    arc = [(mid - r*np.cos(x), high + r*np.sin(x)) for x in t]
    p = lambda u, v, y: (u, y, -v)
    for (a, ya), (b, yb) in zip(arc, arc[1:]):
        q = [p(u0, a, ya), p(u1, a, ya), p(u1, b, yb), p(u0, b, yb)]
        m.add("glass", [q[i] for i in (0, 1, 2, 0, 2, 3)] + ([] if far else [np.array(q[i]) - [0, .06, 0] for i in (0, 2, 1, 0, 3, 2)]))
    if far:
        strip(m, "glass", box(u0, mid-7.6, u1, mid+7.6), high)
        return
    # A flat glass roof on both sides, and a point over the steps.
    roof = [(u0, mid-7.6), (u1-1, mid-7.6), (u1+2, mid), (u1-1, mid+7.6), (u0, mid+7.6), (u0, mid+r), (u1-.3, mid+r), (u1-.3, mid-r), (u0, mid-r)]
    m.prism("pale", roof, high-.2, high, "glass")
    for q in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(roof))):  # The underside
        m.add("pale", [[p(*c, high-.2) for c in s.geometry.polygon.orient(q, -1).exterior.coords[:3]]])
    ring = lambda w, size: s.Polygon([(w/2 - size*np.cos(x), high + size*np.sin(x)) for x in t]
                                     + [(w/2 + (size-.35)*np.cos(x), high + (size-.35)*np.sin(x)) for x in t])
    for u, size in ((u1, r+.45), *((u, r) for u in np.linspace(u0, u1-2.6, 6))):
        for turn in (False, True):
            g = front(m, (u, mid-6), (u, mid+6)) if not turn else front(m, (u-.3, mid+6), (u-.3, mid-6))
            g.relief("pale", ring(12, size), -.15 if size > r else -.3, 0, "all" if size > r and not turn else "none")
    out = np.array([1, 0, 0])
    for x in np.radians((45, 90, 135)):
        m.beam("pale", p(u1-.15, mid, high), p(u1-.15, mid - r*np.cos(x), high + r*np.sin(x)), .16, .16, out)
    for side in (-1, 1):
        v = mid + side*r
        m.beam("pale", p(u1+2, mid, high+.12), p(u1-1, mid+side*7.7, high+.12), .3, .3, np.array([0, 1, 0]))
        for u in np.linspace(u0+.1, u1-.2, 7):
            m.prism("pale", box(u-.08, v-.08, u+.08, v+.08), low, high-.2)
        m.beam("pale", p(u0, v, 4.6), p(u1, v, 4.6), .1, .1, np.array([0, 1, 0]))


def dial(f, c, y, r=1.25):
    """A clock face without figures."""
    disc = s.Point(c, y).buffer(r, quad_segs=4)
    ring = s.Point(c, y).buffer(r+.25, quad_segs=4).difference(disc)
    f.relief("pale", ring, .2, .2, "none")
    f.relief("pale", s.Point(c, y).buffer(r+.25, quad_segs=4), 0, .2, "all", False)
    flat(f, "pale", disc, .06)
    for k in range(12):
        t = k*np.pi/6
        n, o = np.array([np.sin(t), np.cos(t)]), np.array([np.cos(t), -np.sin(t)])
        p = np.array([c, y])
        flat(f, "iron", s.Polygon([p+n*.75*r-o*.05, p+n*.75*r+o*.05, p+n*.95*r+o*.05, p+n*.95*r-o*.05]), .1)
    for t, long in ((np.radians(305), .5), (np.radians(55), .85)):
        n, o = np.array([np.sin(t), np.cos(t)]), np.array([np.cos(t), -np.sin(t)])
        p = np.array([c, y])
        flat(f, "iron", s.Polygon([p-o*.07, p+o*.07, p+n*long*r+o*.04, p+n*long*r-o*.04]), .13)


def tower(m, spot, size, clock, far):
    """All four are alike. Photo 02 gives the parts, scaled to the 30 m of the survey."""
    u, v = spot
    half = size/2
    ring = lambda r: box(u-r, v-r, u+r, v+r)
    m.prism("brick", ring(half), DEEP, 23.3)
    if not far:
        m.prism("pale", ring(half+.3), 23.3, 23.7)
    m.prism("pale", ring(half+.6), 23.7, 24.1, "lead")
    if not far:
        for p in (ring(half+.6), ring(half+.3)):
            y = 23.7 if p[0][0] < u-half-.5 else 23.3
            for t in ((0, 2, 1), (0, 3, 2)):   # The undersides
                m.add("pale", [[(p[i][0], y, -p[i][1]) for i in t]])
    pyramid(m, "lead", ring(half+.35), ring(.95), 24.1, 28.2)
    if far:
        m.prism("pale", ring(.8), 28.2, 29.9)
    else:
        m.prism("iron", ring(.55), 28.2, 29.9)
        for a in (-.72, 0, .72):
            for b in (-.72, 0, .72):
                if a or b:
                    m.prism("pale", box(u+a-.13, v+b-.13, u+a+.13, v+b+.13), 28.2, 29.9)
    if far:
        pyramid(m, "lead", ring(1.1), ring(.1), 29.9, 31.5)
        return
    m.prism("pale", ring(1.1), 29.9, 30.15)
    pyramid(m, "lead", ring(1.0), ring(.55), 30.15, 30.9)
    pyramid(m, "lead", ring(.55), ring(.08), 30.9, 31.5)
    m.prism("lead", ring(.07), 31.5, 33)
    corners = ring(half)
    for k in range(4):
        f = front(m, corners[k], corners[(k+1) % 4])
        w = f.length
        for y in (5, 11.4, 13.4, 17.2):
            f.box("pale", 0, w, y-.1, y+.1, 0, .1, (3, 5))
        for lo, hi in ((6.3, 10.2), (13.8, 16.7)):
            f.box("pale", w/2-.95, w/2+.95, lo-.2, hi+.2, 0, .06, (4,))
            flat(f, "iron", s.box(w/2-.75, lo, w/2+.75, hi), .1)
        if clock:
            dial(f, w/2, 20.2)
        else:                                  # A carved shield
            f.relief("pale", s.Point(w/2, 20.2).buffer(.95, quad_segs=2), 0, .2)
            for a, b in ((0, 1.2), (0, -1.2), (1, 0), (-1, 0)):
                f.bump("pale", w/2+a, 20.2+b, .38, .05)


def pyramid(m, name, low, high, y0, y1):
    p = lambda q, y: (q[0], y, -q[1])
    for k in range(4):
        a, b, c, d = low[k], low[(k+1) % 4], high[(k+1) % 4], high[k]
        m.add(name, [[p(a, y0), p(b, y0), p(c, y1)], [p(a, y0), p(c, y1), p(d, y1)]])


def porch(m, far):
    """The glass roof between the towers in Liverpool Street, and the glass front beside it."""
    u0, u1, v0, v1, mid, lo, hi = 2.2, 14.2, -8.8, 5, 8.2, 11.9, 14.25
    p = lambda u, v, y: np.array([u, y, -v])
    a, b, c, d, e, f = p(u0, v0, lo), p(u1, v0, lo), p(u1, v1, lo), p(u0, v1, lo), p(mid, v0+4.6, hi), p(mid, v1, hi)
    slopes = [[a, b, e], [b, c, f], [b, f, e], [d, a, e], [d, e, f]]
    m.add("glass", slopes)
    if not far:
        m.add("glass", [(np.array(t) - [0, .2, 0])[::-1] for t in slopes])
    for q, r in ((a, b), (b, c), (d, a)):
        side = np.cross(r-q, [0, 1, 0])
        side /= np.linalg.norm(side)
        m.beam("lead", q, r, .45, .3, side)
    if not far:
        for t in np.linspace(.08, .92, 9):     # Bars down the slopes
            for q, r in ((a+(b-a)*t, a+(b-a)*t + (e-(a+b)/2)*(1-abs(2*t-1))), (d+(a-d)*t, f+(e-f)*t if t < .7 else e+(a-e)*(t-.7)/.3*.9),
                         (c+(b-c)*t, f+(e-f)*t if t < .7 else e+(b-e)*(t-.7)/.3*.9)):
                m.beam("lead", q, r, .12, .12, np.array([0, 1, 0]))
        for q, r in ((a, e), (b, e), (e, f)):
            m.beam("lead", q, r, .2, .2, np.array([0, 1, 0]))
        # The iron arch on the towers, with filled corners.
        for v in (-8.6, -5.9, -.4):
            for turn in (False, True):
                g = front(m, (4.4, v), (12, v)) if not turn else front(m, (12, v), (4.4, v))
                w = g.length
                t = np.linspace(0, np.pi, 11)
                arch = s.Polygon([(0, 8.2), *[(w/2 - w/2*np.cos(x), 8.2 + 3.1*np.sin(x)) for x in t], (w, 8.2), (w, 11.9), (0, 11.9)])
                flat(g, "iron", arch, .1)
        for u in (4.6, 11.8):                  # Stone brackets on the towers
            m.prism("pale", box(u-.3, -6.3, u+.3, -5.7), 6.6, 8.3)
    # The front between the hall and the street. People walk in under the middle of the arch.
    for turn in (False, True):
        g = front(m, (.2, v1), (26, v1)) if not turn else front(m, (26, v1), (.2, v1))
        w = g.length
        x = lambda u: u-.2 if not turn else 26-u
        span = lambda a, b, y0, y1: s.box(min(x(a), x(b)), y0, max(x(a), x(b)), y1)
        flat(g, "glass", span(.2, 26, 5.4, 12.7), 0)
        flat(g, "glass", span(17.4, 26, FLOOR-1, 5.4), 0)
        if not far:
            for u in np.arange(.4, 26, 1.7):
                flat(g, "iron", span(u-.07, u+.07, 5.4 if u < 17 else FLOOR, 12.7), .06)
            for y in (5.4, 7.8, 10.2, 12.5):
                flat(g, "iron", span(.2, 26, y-.1, y+.1), .08)
            flat(g, "iron", span(17.4, 26, 1.8, 2.4), .08)
    for u in (4.6, 8.2, 11.8, 17.4):
        m.prism("iron", box(u-.12, v1-.12, u+.12, v1+.12), FLOOR, 5.4)


def north(m, far):
    """White boards with a jagged lower edge, over round openings towards Exchange Square."""
    line = [(0, 14.2)]
    for c in NAVES:
        line += [(c+sign*d, y) for d, y, sign in [*[(d, y, -1) for d, y in reversed(NAVE)], *[(d, y, 1) for d, y in NAVE[1:]]]]
    line += [(WIDE, 14.2)]
    spans = [(.8, 17.6, 12.4), (18.4, 41.6, 16.6), (42.4, 52.1, 12.4), (52.9, 76.2, 16.6), (77, 93.4, 12.4)]
    holes = []
    for a, b, top in spans:
        t = np.linspace(0, np.pi, 13 if b-a > 20 else 9)
        c, r = (a+b)/2, (b-a)/2
        arch = [(c + r*np.cos(x), CAPITAL + (top-CAPITAL)*np.sin(x)) for x in t]
        holes.append(s.Polygon([(b, CAPITAL-.7), *arch, (a, CAPITAL-.7)]))
    boards = s.Polygon([(0, CAPITAL-.7), (WIDE, CAPITAL-.7), *reversed([(u, y+.25) for u, y in line])]).difference(s.union_all(holes))
    teeth = []
    if not far:
        for hole, (a, b, top) in zip(holes, spans):
            edge_ = s.LineString(np.asarray(hole.exterior.coords)[1:-2])
            n = int(edge_.length/.9)
            for k in range(n):
                p, q = (np.array(edge_.interpolate((k+x)/n, normalized=True).coords[0]) for x in (.12, .88))
                teeth.append(s.Polygon([p, q, (p+q)/2 - [0, .5]]))
    for turn in (False, True):
        g = front(m, (WIDE, LONG), (0, LONG)) if not turn else front(m, (0, LONG-.2), (WIDE, LONG-.2))
        look = (lambda x: s.transform(x, lambda c: np.stack([WIDE-c[:, 0], c[:, 1]], 1))) if not turn else (lambda x: x)
        flat(g, "pale", look(boards), 0)
        for t in teeth:
            flat(g, "pale", look(t), 0)
        if not far and not turn:               # Joints between the boards
            for u in np.arange(1.5, WIDE, 1.5):
                for part in s.get_parts(s.box(u-.05, 0, u+.05, 30).intersection(boards)):
                    flat(g, "lead", look(part), .03)
    # The square lies above the tracks, so they end at a dark wall below its railing.
    for a, b in ((.8, 93.5),):
        m.prism("brick", box(a, END, b, LONG), DEEP, 3.5, "pale")
        inner = front(m, (a, END), (b, END))
        gaps = [(p[1][1], q[1][0]) for p, q in zip(PLATFORMS, PLATFORMS[1:])]
        for u0, u1 in gaps if not far else ():
            flat(inner, "iron", s.box(max(u0-a, 0)+.2, bed(END), u1-a-.2, 1.4), .05)
        n = round((b-a)/2.8)
        if far:
            m.prism("iron", box(a, LONG-.3, b, LONG-.2), 5.1, 5.3)
            continue
        for y in (3.8, 5.2):
            m.prism("iron", box(a, LONG-.3, b, LONG-.2), y, y+.12)
        for k in range(n+1):
            u = a + (b-a)*k/n
            m.prism("iron", box(u-.09, LONG-.34, u+.09, LONG-.16), 3.5, 5.6)
        for k in range(int((b-a)/.8)):
            u = a + .3 + .8*k
            for q, r in (((u+.05, LONG-.25), (u-.05, LONG-.25)), ((u-.05, LONG-.25), (u+.05, LONG-.25))):
                upright(m, "iron", q, r, 3.5, 5.2)


def ground(m, far):
    """The floors: the pale concourse with grey lines, the platforms, the track beds and rails, and the floor at street level."""
    face = "ballast"
    slab(m, "floor", [(.8, 6.8), (49.1, 6.8), (49.1, 7.5), (115.5, 7.5), (115.5, STOP), (.8, STOP)], DEEP, HALL, "brick")
    # At street level: the floor behind the two entrances in Liverpool Street, which ends above the hall.
    slab(m, "floor", box(.8, 5, 49.1, 6.8), DEEP, FLOOR, "brick")
    slab(m, "floor", box(4.4, -8.7, 12, 5), DEEP, FLOOR, face)
    ramp(m, "floor", [(4.4, -10.6), (12, -10.6), (12, -8.7), (4.4, -8.7)], (1.8, 1.8, FLOOR, FLOOR))
    # The thresholds of the two doors to Broadgate reach .2 m beyond the wall.
    for v in (18, 24.55):
        ramp(m, "floor", [(-.2, v-1), (.85, v-1), (.85, v+1), (-.2, v+1)], (1.8, FLOOR, FLOOR, 1.8), ())
    # The floor in the gable of Bishopsgate, above the concourse, and the way out.
    ramp(m, "floor", [(113, 11), (EAST+.2, 11), (EAST+.2, 40.6), (113, 40.6)], (FLOOR, 2.25, 2.25, FLOOR), (), CEILING)
    ramp(m, "floor", [(EAST+.2, 11), (119.2, 11), (119.2, 40.6), (EAST+.2, 40.6)], (2.25, 2.25, 2.25, 2.25), (), CEILING)
    ramp(m, "floor", [(119.2, 11), (119.4, 11), (119.4, 40.6), (119.2, 40.6)], (2.25, 2.1, 2.1, 2.25), (0, 5), CEILING)
    n = 2 if far else 8
    vs = np.linspace(STOP, LAST, n)
    edge = lambda k, side, v: np.interp(v, [STOP, LAST], [PLATFORMS[k][0][side], PLATFORMS[k][1][side]])
    p = lambda u, v, y: (u, y, -v)
    for k in range(len(PLATFORMS)):
        for a, b in zip(vs, vs[1:]):
            quad = [p(edge(k, 0, a), a, platform(a)), p(edge(k, 1, a), a, platform(a)), p(edge(k, 1, b), b, platform(b)), p(edge(k, 0, b), b, platform(b))]
            m.add("floor", [[quad[i] for i in q] for q in ((0, 1, 2), (0, 2, 3))])
            for side in (0, 1):
                if (k, side) in ((0, 0), (len(PLATFORMS)-1, 1)):
                    continue
                q = [p(edge(k, side, a), a, DEEP), p(edge(k, side, b), b, DEEP), p(edge(k, side, b), b, platform(b)), p(edge(k, side, a), a, platform(a))]
                m.add(face, [[q[i] for i in f] for f in (((0, 1, 2), (0, 2, 3)) if side else ((0, 2, 1), (0, 3, 2)))])
                if not far:                    # A white line, and a yellow one behind it
                    for d0, d1, name in ((0, .3, "pale"),):
                        d0, d1 = (-d0, -d1) if side else (d0, d1)
                        q = [p(edge(k, side, x)+d, x, platform(x)+.02) for x, d in ((a, d0), (b, d0), (b, d1), (a, d1))]
                        up = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[1] > 0
                        m.add(name, [[q[i] for i in (f if up else f[::-1])] for f in ((0, 1, 2), (0, 2, 3))])
        # The slope at the north end, which the public does not use.
        a, b = PLATFORMS[k][1]
        ramp(m, "floor", [(a, LAST), (b, LAST), (b, END), (a, END)], (platform(LAST), platform(LAST), bed(END), bed(END)))
    for k, (q, r) in enumerate(zip(PLATFORMS, PLATFORMS[1:])):
        a, b = [q[0][1], q[1][1]], [r[0][0], r[1][0]]
        ramp(m, "ballast", [(a[0], STOP), (b[0], STOP), (b[1], LAST), (a[1], LAST)], (bed(STOP), bed(STOP), bed(LAST), bed(LAST)))
        ramp(m, "ballast", [(a[1], LAST), (b[1], LAST), (b[1], END), (a[1], END)], (bed(LAST), bed(LAST), bed(END), bed(END)))
    if far:
        return
    for a, b in TRACKS:
        at = lambda v, a=a, b=b: a + (b-a)*(v-STOP)/(END-STOP)
        for x in (-.72, .72):
            m.hexa("lead", [(at(v)+x+d, bed(v)+y, -v) for y in (0, .15) for v, d in ((STOP+2.5, -.06), (STOP+2.5, .06), (END, .06), (END, -.06))], (0, 5))
        for x in (-.9, .9):                    # Buffer stop
            m.prism("iron", box(a+x-.1, STOP+2, a+x+.1, STOP+2.3), bed(STOP), bed(STOP)+1.3)
        m.prism("pale", box(a-1.3, STOP+2.3, a+1.3, STOP+2.6), bed(STOP)+.8, bed(STOP)+1.2)
        for v in np.arange(STOP+3.5, END, 4.2):        # Sleepers
            strip(m, "lead", box(at(v)-1.25, v, at(v)+1.25, v+.4), bed(v)+.03)
    # The grey pattern of the floor: broad lines, with dark and pale squares where they cross.
    rows, lines = (10.5, 17.5, 24.5, 31.5), np.arange(6, 113, 7.6)
    for v in rows:
        strip(m, "lead", box(1.5, v-.45, 113, v+.45), HALL+.02)
    for u in lines:
        strip(m, "lead", box(u-.45, 7.6, u+.45, 37), HALL+.025)
        for v in rows:
            strip(m, "floor", box(u-.45, v-.45, u+.45, v+.45), HALL+.03)


def strip(m, name, ring, y):
    a, b, c, d = [(u, y, -v) for u, v in ring]
    m.add(name, [[a, b, c], [a, c, d]])


def ramp(m, name, ring, tops, skip=(0,), foot=DEEP):
    """A block with a sloping top. ring runs anticlockwise. Sides in skip stay open."""
    m.hexa(name, [(u, foot, -v) for u, v in ring] + [(u, y, -v) for (u, v), y in zip(ring, tops)], skip)


# Columns, brackets and frames.
def turned(m, name, u, v, rings, n=8):
    t = np.arange(n+1)*2*np.pi/n
    rows = [np.stack([u + r*np.cos(t), np.full(n+1, y), -(v + r*np.sin(t))], 1) for r, y in rings]
    for a, b in zip(rows, rows[1:]):
        m.add(name, np.concatenate([np.stack([a[:-1], a[1:], b[1:]], 1), np.stack([a[:-1], b[1:], b[:-1]], 1)]))


def bracket(m, spot, way, reach, top):
    """A curved iron bracket that fills the corner between a column and the roof."""
    u, v = spot
    way = np.array(way, float)
    side = np.array([-way[1], way[0]])*.12
    t = np.linspace(0, np.pi/2, 4)
    curve = [(reach*(1-np.cos(x)), CAPITAL + (top-CAPITAL)*np.sin(x)) for x in t]
    at = lambda x, y, z: (u + way[0]*x + side[0]*z, y, -(v + way[1]*x + side[1]*z))
    fan = [(0, top), *curve]
    for z in (-1, 1):
        for a, b in zip(fan[1:], fan[2:]):
            tri = np.array([at(*fan[0], z), at(*a, z), at(*b, z)])
            m.add("iron", [tri if z < 0 else tri[::-1]])
        # A pale panel in the middle stands for the cast leaves.
        x, y = curve[2]
        tri = np.array([at(.3, top-.45, 1.3*z), at(.3, top-(top-CAPITAL)*.6, 1.3*z), at(x*.85+.1, y+.1*(top-y), 1.3*z), at(reach*.48, top-.45, 1.3*z)])
        m.add("pale", [q if z < 0 else q[::-1] for q in (tri[[0, 1, 2]], tri[[0, 2, 3]])])
    for a, b in zip(curve, curve[1:]):
        p, q, r, o = at(*a, -1), at(*b, -1), at(*b, 1), at(*a, 1)
        m.add("iron", [[p, o, r], [p, r, q]])


def columns(m, far):
    spots = [(u, v) for u in ROWS for v in ((13.4, 40.7) if far else (13.4, *FRAMES))]
    for u, v in spots:
        foot = platform(v) if u != 42 and u != 76.6 or v < STOP else bed(v)
        twins = (u-.75, u+.75) if u == 52.5 and v > 50 else (u,)
        for x in twins:
            if far:
                m.prism("pale", box(x-.3, v-.3, x+.3, v+.3), foot-.5, CAPITAL)
                continue
            turned(m, "iron", x, v, [(.55, foot), (.5, foot+1.9)])
            turned(m, "pale", x, v, [(.38, foot+1.9), (.31, CAPITAL-.8), (.62, CAPITAL-.15)])
            m.prism("iron", box(x-.62, v-.62, x+.62, v+.62), CAPITAL-.15, CAPITAL+.02)
        if far:
            continue
        inward = 1 if u in (18, 52.5) else -1
        m.prism("iron", box(u-.2, v-.2, u+.2, v+.2), CAPITAL, 14 if v > 20 else 12)
        if v > 20:
            bracket(m, (u+inward*.2, v), (inward, 0), 3.6, 14.2)
        bracket(m, (u-inward*.2, v), (-inward, 0), 4.2, 12.2)
        for sign in (-1, 1):
            bracket(m, (u, v+sign*.2), (0, sign), 4.35, 12.2)


def bow(m, points, width=.24, depth=.4):
    """An iron rib through a list of points. Its top is hidden under the roof."""
    for a, b in zip(points, points[1:]):
        a, b = np.array(a, float), np.array(b, float)
        side = np.cross(b-a, [0, 1, 0])
        if np.linalg.norm(side) < .01:
            continue
        up = np.cross(side, b-a)
        up *= np.sign(up[1])/np.linalg.norm(up)
        side, up = side/np.linalg.norm(side)*width/2, up*depth/2
        q = [(a-side-up, a+side-up, b+side-up, b-side-up), (a+side-up, a+side+up, b+side+up, b+side-up), (a-side+up, a-side-up, b-side-up, b-side+up)]
        m.add("iron", [f for i, j, k, l in q for f in ([i, k, j], [i, l, k])])


def frames(m):
    """Ribs under the roof at each line of columns, with the lower bow of photo 05."""
    under = lambda d: np.interp(d, *zip(*NAVE)) - .75
    for v in FRAMES:
        for c in NAVES:
            bow(m, [(c+d, under(abs(d)), -v) for d in (-11.8, -9.8, -6, 0, 6, 9.8, 11.8)])
            bow(m, [(c+8.2*x, 13.9 + 3.9*(1-x*x), -v) for x in (-1, -.6, -.2, .2, .6, 1)], .16, .22)
    low = lambda d: np.interp(d, *zip(*TRANSEPT)) - .75
    for c in TRANSEPTS:
        for u in (9, 47.3, 86.5, *((97, 106) if c < 50 else ())):
            bow(m, [(u, low(abs(d)), -(c+d)) for d in (-12.5, -9.3, -6, 0, 6, 9.3, 12.5)])
            bow(m, [(u, 13.9 + 3.9*(1-x*x), -(c+8.2*x)) for x in (-1, -.6, -.2, .2, .6, 1)], .16, .22)
        for n in NAVES:                        # The crossings. The west nave stops at the south transept.
            for a, b in ((1, 1), (-1, 1), *(((1, -1), (-1, -1)) if c > 50 or n > 50 else ())):
                bow(m, [(n+a*d, min(under(d), low(d)), -(c+b*d)) for d in (0, 6, 9.3, 11.8)], .3, .45)


def station(far):
    m = Model(MATERIALS)
    planes = roof_planes()
    roof(m, far)
    west(m, planes, far)
    east(m, planes, far)
    hotel(m, planes, far)
    bishopsgate(m, planes, far)
    vault(m, far)
    porch(m, far)
    north(m, far)
    ground(m, far)
    columns(m, far)
    if not far:
        frames(m)
    for spot, size, clock in ((TOWER_W, 4.9, True), (TOWER_E, 5.2, False), (TOWER_S, 5.2, False), (TOWER_N, 5.2, True)):
        tower(m, spot, size, clock, far)
    turned_to_grid(m)
    return m


def turned_to_grid(m):
    """Turn from the shed's axes to the grid."""
    turn, corner = np.radians(17.173), np.array([-81.44, -94.66])
    c, z = np.cos(turn), np.sin(turn)
    for parts in m.tris.values():
        for k, part in enumerate(parts):
            u, v = part[..., 0], -part[..., 2]
            parts[k] = np.stack([corner[0] + c*u + z*v, part[..., 1] - DROP, -(corner[1] - z*u + c*v)], -1)


if __name__ == "__main__":
    station(False).save(Path(__file__).with_name("liverpool-street.glb"))
    station(True).save(Path(__file__).with_name("liverpool-street-far.glb"))
