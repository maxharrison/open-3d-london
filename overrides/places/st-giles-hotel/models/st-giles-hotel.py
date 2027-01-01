"""The St Giles Hotel of 1977 between Tottenham Court Road and Bedford Avenue: four folded towers of ribbed concrete that hang out over a low block.

OSM way/83393825 and its parts give the plan, with every fold of the towers. The 1 m survey gives the height of each tower. The photos give the
floors, the windows in the narrow side of each fold, the brackets below the towers and the bands of the low block. NOTES.md says what is
guessed. The ground is 26.5 m above the sea."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

PANEL, PALE, SHADE = "stucco", "stucco:pale", "shade"
MATERIALS = {PANEL: (0x9A8E82, 0, .95), PALE: (0xBBB3A7, 0, .9), SHADE: (0x5F5850, 0, .95), "glass": (0x39434B, .15, .2), "metal": (0x9CA2A7, .3, .5),
             "iron": (0x2B2D30, .1, .6), "lead": (0x6F7173, 0, .9)}
FOOT = -3
O = np.array([529770-529815, 181460-181493])
at = lambda q: np.array(q, float)+O
BASE, STOREY = 13.4, 2.45                               # the underside of the towers and the height of a floor
# Each tower as (floors, outline). The outlines run round the folds.
T1 = [(8.3, 32.6), (12.9, 35.4), (14.4, 33.4), (16.6, 35), (17.6, 31.9), (21.6, 25.1), (25.9, 27.3), (26.4, 26.7), (33.4, 14.6), (31.6, 13.4), (32.7, 9.1), (34, 8.5), (34.2, 6),
      (35.9, 4.9), (34.8, 4.5), (35.3, 3.5), (29.4, .9), (26.4, 6.2), (25.3, 5.9), (23.8, 9.1), (22.7, 8.5), (21.7, 11), (20.7, 10.2), (19.3, 13.2), (18, 12.5), (16.7, 15.7),
      (14.9, 18.8), (12.4, 21.1), (13.3, 22.2), (11.1, 23.9), (11.9, 24.8), (9.6, 27), (10.6, 27.7), (8.6, 29.8), (9.7, 31)]
T2 = [(23, 39), (22.6, 41.1), (27.5, 44.1), (28.7, 43), (29.7, 43.8), (30.8, 41.1), (32, 41.9), (33.4, 38.7), (34.6, 39.6), (35.8, 36.5), (36.9, 37.3), (37.9, 33.5), (45.4, 22.2),
      (47.6, 20.5), (46.8, 19.1), (48.3, 17.9), (48, 16.1), (50.2, 14.2), (49.2, 13.2), (50.7, 11.9), (50.1, 10.8), (50.5, 9.4), (43.6, 6.1), (42.3, 8.8), (40.7, 8.7), (40, 11.4),
      (38.5, 11.1), (37.2, 14.6), (35.8, 14.1), (35.3, 15.9), (33.4, 14.6), (26.4, 26.7), (27.4, 27.2), (24.5, 29.6), (26, 30.8), (24.3, 32.3), (25.5, 33.1), (23.5, 34.9),
      (24.5, 35.7), (22, 38)]
LINK = [(37.9, 33.5), (42.8, 38.3), (47.5, 41), (55.7, 28.5), (50, 25.3), (45.4, 22.2)]
T3 = [(35.7, 48.4), (36.4, 49.2), (35.7, 50), (42.4, 53.8), (42.9, 52.7), (44.1, 54), (44.1, 52.2), (45.3, 50.7), (46.1, 51.5), (46.4, 50), (47.5, 48.4), (48.5, 49.2), (48.9, 47.5),
      (50, 46.1), (50.9, 47), (51.1, 45.1), (52.4, 43.7), (53.4, 44.6), (53.5, 43.1), (54.5, 41.4), (55.7, 42.1), (55.7, 40.9), (59.8, 34.5), (61.2, 33.8), (60, 32.9), (62.2, 30.1),
      (61, 29.5), (61.6, 27.8), (63.2, 27.5), (62.5, 26.3), (63.2, 24.6), (64.2, 24.2), (63.7, 23), (64.1, 21.6), (65.7, 21.5), (65, 19.6), (65.4, 18.6), (66.5, 18.4), (65.6, 17.4),
      (66.2, 16.2), (61.2, 13.6), (60.8, 14.4), (59.3, 13.6), (58.6, 16.1), (57.1, 15.5), (57, 17), (55.8, 18.8), (54.5, 17.8), (54.7, 19.1), (53.7, 20.8), (52.1, 20.1), (52.3, 22.2),
      (50.2, 23.1), (50, 25.3), (55.7, 28.5), (47.5, 41), (42.8, 38.3), (41.3, 41.2), (39.2, 41.7), (38.9, 44.4), (37, 45.6), (37.1, 47.9)]
T4 = [(52, 57.8), (53.5, 58.2), (52.2, 59.7), (58.5, 63.4), (60.7, 61), (62.3, 61.4), (62.9, 58.9), (64.8, 59), (65.5, 55.9), (67.3, 56.5), (68.1, 53.5), (69.3, 54.2), (70.2, 51.4),
      (71.6, 52.3), (72.5, 48.6), (73.9, 49.3), (74.3, 46.2), (75.9, 46.2), (76.1, 44), (77.4, 43.8), (77.7, 41.4), (78.6, 41.2), (78.6, 39.3), (80, 37.3), (79.1, 36.6), (81, 34.2),
      (79.8, 33.4), (81.5, 30.8), (82.1, 31.3), (82.2, 28.2), (83.4, 28.4), (83.1, 25.9), (84.2, 23.9), (78.2, 20.9), (77.1, 23.2), (75, 22.8), (75.1, 24.8), (72.9, 25), (72, 27.6),
      (70.1, 27), (69.5, 30.1), (67.8, 29.4), (67.4, 33.4), (65.6, 32.5), (65, 34), (60.8, 31.9), (60, 32.9), (61.2, 33.8), (59.8, 34.5), (55.7, 40.9), (55.7, 42.1), (54.5, 41.4),
      (53.5, 43.1), (60.7, 47), (59.6, 49.1), (57.3, 48.4), (55.6, 49.9), (56.4, 50.4), (54.1, 52.1), (55.2, 52.8), (52.6, 54.9), (54.1, 55.6), (52.6, 57.3)]
TOWERS = [(7, T1), (12, T2), (11, LINK), (9, T3), (6, T4)]      # the floors are counted on the photos
# The end walls over Bedford Avenue and Great Russell Street
ENDS = [((8.3, 32.6), (12.9, 35.4)), ((22.6, 41.1), (27.5, 44.1)), ((35.7, 50), (42.4, 53.8)), ((52.2, 59.7), (58.5, 63.4)),
        ((35.3, 3.5), (29.4, .9)), ((50.5, 9.4), (43.6, 6.1)), ((66.2, 16.2), (61.2, 13.6)), ((84.2, 23.9), (78.2, 20.9))]
WIDE = [((14.9, 18.8), (16.7, 15.7))]                   # the open column of wide windows over Tottenham Court Road
LOW = [(5.6, 30.2), (8.8, 32), (22.8, 40), (36.7, 48), (52.6, 57.3), (67.3, 65.8), (76.8, 47.6), (87.2, 27.7), (83.1, 25.9), (66.4, 17.3), (59.1, 14.9), (50.1, 10.8), (42.8, 7.8), (34.8, 4.5),
       (25.7, .7), (25, 1.8), (18, 12), (13.2, 19)]     # the low block
SHAPES = [s.Polygon([at(q) for q in ring]).buffer(0) for _, ring in TOWERS]
PODIUM = s.Polygon([at(q) for q in LOW]).buffer(0)
top_of = lambda n: BASE+STOREY*n+(.25 if n else 0)


def solid(m, name, shape, lo, hi, top=None, under=False):
    """An upright solid with a lid, also for a ring with a hole. under draws its underside too, and can name a material for it."""
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon" or part.area < .03:
            continue
        part = s.geometry.polygon.orient(part)
        for ring in (part.exterior, *part.interiors):
            c = np.asarray(ring.coords)
            for a, b in zip(c, c[1:]):
                A, B, C, D = (a[0], lo, -a[1]), (b[0], lo, -b[1]), (b[0], hi, -b[1]), (a[0], hi, -a[1])
                m.add(name, [[A, B, C], [A, C, D]])
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
            m.add(top or name, [[(q[0], hi, -q[1]) for q in c]])
            if under:
                m.add(name if under is True else under, [[(q[0], lo, -q[1]) for q in c[::-1]]])


def windows(f, c, half, lo, floors, far, wide=False):
    """A column of windows between two pale fins, with a sloping sill at each floor."""
    hi = lo+STOREY*floors
    if far:
        f.relief("glass", s.box(c-half, lo+.3, c+half, hi-.1), .05, .05, "none")
        return
    f.relief(SHADE, s.box(c-half, lo, c+half, hi), .02, .02, "none")
    for x in (c-half-.1, c+half-.02):
        f.box(PALE, x, x+.12, lo, hi+.1, 0, .3, (0, 4))
    for k in range(floors):
        h = lo+STOREY*k
        f.box(PALE, c-half, c+half, h, h+.32, 0, .24, (3, 4, 5))
        f.relief("glass", s.box(c-half+.05, h+.85, c+half-.05, h+STOREY-.06), .05, .05, "none")
        if wide:
            f.box("iron", c-.04, c+.04, h+.85, h+STOREY-.06, .05, .09, (0, 1, 4))


def tower(m, k, far):
    floors, ring = TOWERS[k]
    shape, top = SHAPES[k], top_of(floors)
    ring = ring if s.Polygon(ring).exterior.is_ccw else ring[::-1]
    size = [np.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(ring, ring[1:]+ring[:1])]
    solid(m, PANEL, shape, BASE, top, "lead", SHADE)
    n = len(ring)
    for i, (a, b) in enumerate(zip(ring, ring[1:]+ring[:1])):
        w = size[i]
        t = (at(b)-at(a))/w
        f = Front(m, at(a), at(b), at(a)+t*w/2+np.array([-t[1], t[0]]))
        out = s.Point(at(a)+t*w/2+np.array([t[1], -t[0]])*.6)
        near = [q for j, (q, _) in enumerate(TOWERS) if j != k and SHAPES[j].contains(out)]
        start = max(near) if near else 0
        if start >= floors:
            continue
        lo, count = top_of(start), floors-start
        pair = lambda q: (a, b) == q or (b, a) == q
        if any(pair(q) for q in ENDS):                  # an end wall with one column of wide windows
            half = 1.0
            f.relief(PALE, s.box(w/2-half, lo, w/2+half, top), .03, .03, "none")
            for j in range(1 if far else count):
                h = lo+STOREY*j
                f.relief("glass", s.box(w/2-half+.08, h+.9, w/2+half-.08, h+STOREY-.15 if not far else top-.3), .06, .06, "none")
            for x in (w/2-half-.25, w/2+half):
                f.box(PANEL, x, x+.25, lo, top, 0, .35, (0, 4))
        elif any(pair(q) for q in WIDE):
            windows(f, w/2, 1.15, lo, count, far, True)
        elif w > 4.4:                                   # a straight stretch in the plan gets a window for each room
            r = round(w/3.4)
            for j in range(r):
                windows(f, w*(j+.5)/r, .5, lo, count, far)
        elif .85 < w < 2.4 and w <= size[i-1] and w <= size[(i+1) % n]:     # the narrow side of a fold
            windows(f, w/2, min(.55, w/2-.12), lo, count, far)
        elif not far and w > 1.2:
            for j in range(1, count):                   # the joints between the panels
                f.relief(SHADE, s.box(0, lo+STOREY*j-.02, w, lo+STOREY*j+.02), .01, .01, "none")


def roofs(m, far):
    """The floors of metal and glass behind the edges of the towers."""
    ring = lambda *q: s.Polygon([at(k) for k in q]).buffer(-.2, join_style="mitre")
    inner = [(ring((17.6, 31.9), (21.6, 25.1), (25.9, 27.3), (33.4, 14.6), (29.8, 12.2), (32.8, 7.3), (28.3, 5), (20.3, 13.3), (16.9, 18.6), (15, 23.4), (12.9, 28.9)), 7, 35.7),
             (ring((29.7, 41.3), (37.9, 33.5), (45.4, 22.2), (44.4, 21.6), (48.7, 11.6), (44.1, 8.9), (35.7, 17.4), (28.4, 27.1), (24.9, 38.3)), 12, 45.8),
             (SHAPES[3].buffer(-2.2, join_style="mitre"), 9, 38.3),
             (ring((60.7, 47), (54.7, 56.6), (59.6, 59.9), (65.1, 55.4), (70.8, 47.9), (75.4, 40.5), (78.4, 34.8), (81.2, 26.1), (77.1, 24.2), (67.4, 35), (60.8, 31.9), (55.7, 40.9), (53.5, 43.1)), 6, 30.2)]
    for shape, floors, hi in inner:
        lo = top_of(floors)
        for part in s.get_parts(s.simplify(shape, 1.6 if far else .9)):
            if part.area < 12:
                continue
            solid(m, "metal", part, lo-.1, hi, "metal")
            c = np.asarray(s.geometry.polygon.orient(part).exterior.coords)
            for a, b in zip(c, c[1:]):
                w = np.hypot(*(b-a))
                if w < 1:
                    continue
                t = (b-a)/w
                f = Front(m, a, b, a+t*w/2+np.array([-t[1], t[0]]))
                f.relief("glass", s.box(.15, lo+.2, w-.15, min(lo+2.2, hi-.5)), .03, .03, "none")
                if not far:
                    for j in range(1, max(1, round(w/1.6))):
                        x = w*j/max(1, round(w/1.6))
                        f.box("metal", x-.04, x+.04, lo+.2, min(lo+2.2, hi-.5), .03, .07, (0, 1, 4))


def low(m, far):
    """The low block: shops, two bands of ribbed concrete with dark glass between them, and sloping glass on the roof."""
    gaps = []
    frames = []
    for a, b in ENDS:                                   # below each end of a tower the front opens between two piers
        a, b = at(a), at(b)
        w = np.hypot(*(b-a))
        t = (b-a)/w
        out = np.array([-t[1], t[0]])
        mid = (a+b)/2
        out = out if s.Point(mid+out*2).distance(PODIUM) > .1 else -out
        foot = mid
        while not PODIUM.contains(s.Point(foot)):       # step back to the edge of the low block
            foot = foot-out*.1
        gaps.append(s.Polygon([foot+t*x+out*y for x, y in ((-2.1, -1.3), (2.1, -1.3), (2.1, 3), (-2.1, 3))]))
        frames.append((mid, foot, t, out))
    gaps = s.union_all(gaps)
    if far:                                             # no openings below the towers in the simple file
        gaps = s.Polygon()
    core = PODIUM.buffer(-.45, join_style="mitre").difference(gaps)
    solid(m, SHADE, core, FOOT, 9.3, "lead")
    edge = PODIUM.difference(gaps)
    for lo, hi in ((3.85, 6.0), (8.05, 9.8)):
        ring = edge if far else edge.difference(PODIUM.buffer(-.75, join_style="mitre"))
        solid(m, PANEL, ring, lo, hi, "lead" if far else PALE, not far)
    c = np.asarray(s.geometry.polygon.orient(PODIUM).exterior.coords)
    for a, b in zip(c, c[1:]):
        w = np.hypot(*(b-a))
        t = (b-a)/w
        n = np.array([-t[1], t[0]])
        f = Front(m, a, b, a+t*w/2+n)
        line = s.LineString([a, b])
        free = s.box(.2, 0, w-.2, 99)
        for q in s.get_parts(line.intersection(gaps.buffer(.05))):
            if q.length > 0:
                k = [t@(np.array(z)-a) for z in q.coords]
                free = free.difference(s.box(min(k), -9, max(k), 99))
        for lo, hi in ((.45, 3.7), (6.05, 8.0)):
            f.relief("glass", free.intersection(s.box(0, lo, w, hi)), -.42, -.42, "none")
        if far:
            continue
        for part in s.get_parts(free):
            x0, _, x1, _ = part.bounds
            for k in range(1, max(1, round((x1-x0)/1.5))):
                x = x0+(x1-x0)*k/max(1, round((x1-x0)/1.5))
                f.box("iron", x-.03, x+.03, 6.05, 8.0, -.42, -.36, (0, 1, 4))
            n = max(1, round((x1-x0)/5))
            for k in range(n+1):
                x = min(max(x0+(x1-x0)*k/n, x0+.25), x1-.25)
                f.box(PALE, x-.25, x+.25, FOOT, 3.9, -.5, -.05, (0, 1, 4))
            for h in np.arange(4.15, 5.9, .35).tolist()+np.arange(8.3, 9.7, .35).tolist():      # some of the ribs in the bands
                f.relief(SHADE, s.box(x0, h, x1, h+.05), .012, .012, "none")
    for mid, foot, t, out in frames:
        for j in (-1, 1) if not far else ():                               # the piers with their round tops
            p = foot+t*j*2.55
            shape = s.Polygon([p+t*x+out*y for x, y in ((-.45, -1.4), (.45, -1.4), (.45, .15), (.2, .35), (-.2, .35), (-.45, .15))])
            solid(m, PALE, shape, FOOT, 10.3, PALE)
        reach = (mid-foot)@out                          # the bracket that carries the end of the tower
        side = [(reach-.05, BASE+.02), (reach-.05, BASE-1.45), (reach-1.3, BASE-1.55), (reach-4.6, 9.2), (reach-7.5, 9.2), (reach-7.5, BASE+.02)]
        v = lambda x, q: np.array([*(foot+t*x+out*q[0]), q[1]])[[0, 2, 1]]*(1, 1, -1)
        for x in (-1.15, 1.15):
            tri = [np.asarray(s.geometry.polygon.orient(z).exterior.coords)[:3] for z in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(side)))]
            q = np.array([[v(x, p) for p in z] for z in tri])
            look = np.array([t[0], 0, -t[1]])*np.sign(x)
            m.add(SHADE, np.where((np.cross(q[:, 1]-q[:, 0], q[:, 2]-q[:, 0])@look > 0)[:, None, None], q, q[:, ::-1]))
        middle = np.mean([v(0, p) for p in side], 0)
        for p, q in zip(side[:4], side[1:4]):
            z = np.array([[v(-1.15, p), v(1.15, p), v(1.15, q)], [v(-1.15, p), v(1.15, q), v(-1.15, q)]])
            away = np.mean([v(0, p), v(0, q)], 0)-middle
            m.add(PALE if p is side[0] else SHADE, z if np.cross(z[0][1]-z[0][0], z[0][2]-z[0][0])@away > 0 else z[:, ::-1])
    for shape in SHAPES:                                # the cores that carry the towers
        solid(m, SHADE, s.simplify(shape.buffer(-3.2, join_style="mitre"), 2.5 if far else .8), 9.2, BASE+.1)
    for a, b in (((25, 1.8), (5.6, 30.2)), ((87.2, 27.7), (67.3, 65.8))):  # sloping glass along both long sides
        f = Front(m, at(a), at(b), at((45, 30)))
        w = f.width
        slope = [(-1.7, 9.25), (-3.6, 11.9), (-6, 12)]
        f.sweep("glass", slope, 3.5, w-3.5, False)
        for x, k in ((3.5, -1), (w-3.5, 1)):            # its two ends
            q = [f.at(x, h, d) for d, h in (*slope, (-6, 9.25))]
            z = np.array([[q[0], q[1], q[2]], [q[0], q[2], q[3]]])
            look = f.at(k, 0, 0)-f.at(0, 0, 0)
            m.add("glass", z if np.cross(z[0][1]-z[0][0], z[0][2]-z[0][0])@look > 0 else z[:, ::-1])
        if not far:
            for x in np.arange(3.5, w-3.4, .9):
                m.beam("metal", f.at(x, 9.3, -1.72), f.at(x, 11.9, -3.58), .06, .06, f.normal)


def build(far=False):
    m = Model(MATERIALS)
    for k in range(len(TOWERS)):
        tower(m, k, far)
    roofs(m, far)
    low(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "st-giles-hotel.glb")
    build(True).save(here / "st-giles-hotel-far.glb")
