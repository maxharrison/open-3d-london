"""The low part of Centre Point: the glass wing on legs over the former road, the block of flats in the east, and what stands
on St Giles Square. OSM way/41117906 and its parts, from E529905 N181345, give the plan. The 1 m survey gives the roofs: 38 m
above the sea for the wing and the low floors, 41.2 m for the storey on the wing, 56.3 m and 58.3 m for the flats, with the
ground at 25.5 m. The photo of July 2025 from Oxford Street gives the pale edges of the wing and the glass between them, the
photo through the hall of Outernet the concrete frames with windows that step up and down, and the photo from the air of July
2026 the flats: golden light panels, three by three white frames of two floors, and the plain walls of the south end.
The tower and the two pavilions of the Tube are not part of this model.
Not in any photo, so guessed: the front to Earnshaw Street, the legs in the middle, the shops and the depth of the arcade. The
places of the benches and the planters are known to a few metres. The bronze wedge has its words left out."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model, Wall

MATERIALS = {"concrete": (0xBDB7AB, 0, .8), "glass": (0x4E6A72, .5, .1), "panel": (0xA3A7AB, .1, .7), "dark": (0x36383C, .2, .5),
             "roof": (0x8C7566, 0, .9), "plant": (0x5C7040, 0, 1), "bronze": (0x5E453B, .3, .5), "wood": (0xB08658, 0, .8)}
E0, N0 = 529905, 181345
p = lambda e, n: (529000 + e - E0, 181000 + n - N0)
FOOT = -3
UNDER, EDGE, WING, STOREY = 5.9, 6.5, 12.5, 15.7          # Soffit and top of the lower edge, top of the wing and of the storey on it
FLATS, HIGH, SOUTH = 15.3, 30.8, 32.8                     # Where the flats begin and end
OUT = [p(*q) for q in ((869.45, 374.04), (874.24, 362.18), (877.13, 352.14), (906.77, 360.02), (924.92, 312.66), (927.5, 313.54),
       (930.07, 306.33), (935.15, 303.4), (939.55, 301.41), (948.17, 304.64), (938.45, 331.03), (923.59, 370.52), (919.22, 387.58))]
A, B, C, D = p(909.49, 360.84), p(927.5, 313.54), p(938.66, 317.29), p(919.93, 367.98)      # The slab of flats
END = [p(*q) for q in ((927.5, 313.54), (930.07, 306.33), (935.15, 303.4), (939.55, 301.41), (946.45, 303.98), (942.34, 314.39), (938.66, 317.29))]


def v(q, h):
    return np.array([q[0], h, -q[1]])


def flat(m, name, shape, h, down=False):
    for part in s.get_parts(shape):
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            c = [v(q, h) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
            m.add(name, [c[::-1] if down else c])


def slab(m, name, ring, y0, y1, top=None, under=None):
    shape = ring if isinstance(ring, s.Geometry) else s.Polygon(ring)
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > .05:
            m.prism(name, list(s.geometry.polygon.orient(part).exterior.coords)[:-1], y0, y1, top)
    if under:
        flat(m, under, shape, y0, True)


def wall(m, a, b):
    """A wall with the inside on its left, for a line that runs round the building anticlockwise."""
    t = np.array(b) - a
    return Wall(m, a, b, np.array(a) + t/2 + np.array([-t[1], t[0]]))


def block(m, name, at, size, y0, y1, turn=0):
    c, (x, z) = np.array(p(*at)), size
    t = np.radians(turn)
    a, b = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])
    slab(m, name, [tuple(c + a*i*x/2 + b*j*z/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], y0, y1)


def box(m, name, q, r, h0, h1):
    slab(m, name, [tuple(np.array(q) + r*np.array([np.cos(t), np.sin(t)])) for t in np.linspace(0, 2*np.pi, 7)[:-1]], h0, h1)


def bush(m, q, h, r, g):
    low = [tuple(np.array(q) + r*np.array([np.cos(u), np.sin(u)])) for u in np.linspace(0, 2*np.pi, 7)[:-1]]
    for x, y in zip(low, low[1:] + low[:1]):
        m.add("plant", [[v(x, h), v(y, h), v(y, h+g*.6)], [v(x, h), v(y, h+g*.6), v(x, h+g*.6)], [v(x, h+g*.6), v(y, h+g*.6), v(q, h+g)]])


def frames(w, a, b, far, lo=EDGE, hi=WING-.5):
    """Concrete frames. The bar across each window is high in one bay and low in the next."""
    n = max(1, round((b-a)/3.2))
    w.box("glass", a, b, lo, hi, -.6, -.45, (0, 1, 3, 4, 5))
    for k in range(n+1):
        c = np.clip(a + (b-a)*k/n, a+.2, b-.2)
        if not (far and k % 2):
            w.box("concrete", c-.2, c+.2, lo, hi, -.6, 0, (0, 1, 4))
        if k < n and not far:
            h = lo + (hi-lo)*(.33 if k % 2 else .7)
            w.box("concrete", c+.2, a + (b-a)*(k+1)/n-.2, h-.18, h+.18, -.6, -.1, (3, 4, 5))


def leg(m, q, along, top, foot=.9, head=2.6, thick=.8):
    """A concrete leg that widens towards the top."""
    q, a = np.array(q), np.array(along)/np.linalg.norm(along)
    o = np.array([-a[1], a[0]])
    ring = lambda w, h: [v(q + a*i*w/2 + o*j*thick/2, h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for lo, hi, x, y in ((FOOT, 2.2, foot*1.25, foot), (2.2, top, foot, head)):
        m.hexa("concrete", ring(x, lo) + ring(y, hi), (0, 1))


def wing(m, far):
    """The floor over the former road, and the storey that stands back on it behind plants."""
    whole = s.Polygon(OUT)
    core = whole.buffer(-.55, join_style="mitre")
    west, south, north, end = wall(m, OUT[1], OUT[2]), wall(m, OUT[2], OUT[3]), wall(m, OUT[12], OUT[0]), wall(m, OUT[11], OUT[12])
    inside = wall(m, OUT[3], OUT[4])
    street = wall(m, OUT[9], OUT[11])
    # Outlines of the open ground: the lane beside the tower, the arcades and the lane through the flats.
    t = north.along
    lane = s.Polygon([OUT[0], OUT[1], OUT[2], south.at(8.6, 0, .1)[[0, 2]]*[1, -1], north.at(north.length-7.4, 0, .1)[[0, 2]]*[1, -1]])
    lane = lane.buffer(.05, join_style="mitre")
    cross = s.LineString([p(938.4, 331)+np.array([4, 1.4]), p(920.4, 325)-np.array([4, 1.4])]).buffer(1.6, cap_style="flat")
    ground = whole.buffer(-2.2, join_style="mitre").difference(s.union_all([lane, cross]))
    slab(m, "dark", ground, FOOT, UNDER)
    slab(m, "glass", core, UNDER, WING-.5, None)
    edge = whole.difference(s.Polygon(END).buffer(.02))
    slab(m, "concrete", edge, UNDER, EDGE, "concrete", "concrete")
    slab(m, "concrete", edge.buffer(.1, join_style="mitre").difference(s.Polygon(END)), WING-.5, WING, "concrete", "concrete")
    for w in (south, north, end):
        n = round(w.length/2.2)
        for k in range(1, n):
            if far:
                break
            w.box("dark", w.length*k/n-.04, w.length*k/n+.04, EDGE, WING-.5, -.55, -.47, (0, 1, 4))
        w.box("glass", .3, w.length-.3, WING, WING+1.1, -.35, -.27, () if not far else (4,))
    frames(inside, 0, inside.length, far)
    frames(street, 0, street.length, far)
    # Shop windows on the ground floor, under the edge.
    for part in s.get_parts(ground):
        ring = np.asarray(s.geometry.polygon.orient(part).exterior.coords)
        for a, b in zip(ring, ring[1:]):
            w = wall(m, tuple(a), tuple(b))
            if w.length < 2.5:
                continue
            w.box("glass", .3, w.length-.3, .45, UNDER-.7, -.05, .05, (3, 4, 5))
            n = max(1, round(w.length/2.4))
            for k in range(n+1):
                c = np.clip(w.length*k/n, .1, w.length-.1)
                if not far:
                    w.box("dark", c-.07, c+.07, .1, UNDER, 0, .16, (0, 1, 4))
    # Legs.
    for w, spots in ((south, (9.6, 17.6, 25.6)), (north, (9.5, 18.5, 27.5, 36.5, 43.6)), (inside, (6, 15, 24, 43)), (street, (3, 16, 29, 39))):
        for q in spots:
            c = w.at(q, 0, -.75)
            leg(m, (c[0], -c[2]), w.along, UNDER)
    # The storey on the wing.
    up = s.Polygon([p(873.4, 370.6), p(877.8, 357.2), p(908.2, 365.0), p(921.9, 370), p(917.6, 383.0)])
    slab(m, "glass", up, WING, STOREY-.4)
    slab(m, "concrete", up.buffer(.7, join_style="mitre").difference(s.Polygon([p(860, 330), p(882, 337), p(870.2, 376), p(850, 376)])),
         STOREY-.4, STOREY, "roof", "concrete")
    if not far:
        ring = np.asarray(s.geometry.polygon.orient(up).exterior.coords)
        for a, b in zip(ring, ring[1:]):
            w = wall(m, tuple(a), tuple(b))
            n = max(1, round(w.length/2.4))
            for k in range(n):
                w.box("dark", w.length*k/n-.04, w.length*k/n+.04, WING, STOREY-.4, -.02, .06, (0, 1, 4))
        rnd = np.random.default_rng(5)
        for w, k0, k1, n in ((south, 2, 28, 16), (north, 3, 41, 18)):
            for k in range(n):
                c = w.at(k0 + (k1-k0)*(k+.5)/n + rnd.uniform(-.5, .5), 0, -1.35)
                bush(m, (c[0], -c[2]), WING, rnd.uniform(.5, .85), rnd.uniform(.9, 2.3))


def flats(m, far):
    """Six floors of flats on a dark floor that stands back, and the plain south end."""
    ring = [A, B, C, D]
    slab(m, "dark", s.Polygon(ring).buffer(-1, join_style="mitre"), WING, FLATS)
    slab(m, "panel", s.Polygon(ring).buffer(-.2, join_style="mitre"), FLATS, HIGH, "concrete", "concrete")
    slab(m, "panel", s.Polygon(ring).buffer(.05, join_style="mitre"), HIGH-.25, HIGH+.35, "panel", "panel")
    floor = (HIGH-FLATS)/6
    west, north, east = wall(m, A, B), wall(m, D, A), wall(m, C, D)
    for w, spans in ((west, ((.03, .22), (.37, .56), (.70, .89))), (east, ((.11, .30), (.44, .63), (.78, .97)))):
        L = w.length
        last = 0
        for x0, x1 in (*spans, (1, 1)):
            # Between the frames: two floors of narrow windows, one of them low and one high.
            a, b = last*L+.2, x0*L-.2
            last = x1
            if b - a > 1:
                n = max(1, round((b-a)/1.9))
                for k in range(6):
                    if far:
                        w.box("glass", a, b, FLATS+k*floor+.8, FLATS+(k+1)*floor-.5, -.2, -.12, (0, 1, 3, 4, 5))
                        continue
                    for j in range(n):
                        c = a + (b-a)*(j+.5)/n
                        up = (j+k) % 2
                        w.box("glass", c-.6, c+.6, FLATS+k*floor+(.9 if up else .3), FLATS+(k+1)*floor-.35, -.2, -.12, (4,))
                        w.box("concrete", c-.72, c+.72, FLATS+k*floor+(.72 if up else .12), FLATS+k*floor+(.9 if up else .3), -.2, .02, (4,))
            if x1 == 1 and x0 == 1:
                break
            a, b = x0*L, x1*L
            for r in range(3):
                lo, hi = FLATS + 2*r*floor + .15, FLATS + (2*r+2)*floor - .15
                w.box("glass", a, b, lo, hi, -.3, -.1, (0, 1, 3, 4, 5))
                if far:
                    w.box("concrete", a, b, hi-.45, hi, -.2, .4, (4,))
                    w.box("concrete", a, b, lo, lo+.3, -.2, .4, (4,))
                    continue
                for c in (a+.14, b-.14):
                    w.box("concrete", c-.14, c+.14, lo, hi, -.2, .5, (4,))
                for h, z in ((lo+.12, .5), (hi-.12, .5), (lo+1.3, .1), (hi-.9, .1)):
                    w.box("concrete", a, b, h-.12, h+.12, -.2, z, (3, 4, 5))
                for c in ((a+b)/2,):
                    w.box("concrete", c-.1, c+.1, lo, hi, -.12, .06, (0, 1, 4))
    for w in (north,):
        w.box("glass", w.length/2-.8, w.length/2+.8, FLATS+.5, HIGH-.6, -.2, -.1, (4,))
    # The south end: a glass link, two plain walls with a dark slot between them, and balconies in the east.
    body = s.Polygon(END)
    slab(m, "glass", body.buffer(-.35, join_style="mitre"), WING, SOUTH-.3)
    slab(m, "panel", body.buffer(.05, join_style="mitre"), SOUTH-.3, SOUTH+.2, "panel", "panel")
    link, one, two, face, back = (wall(m, x, y) for x, y in zip(END, END[1:6]))
    link.box("panel", 0, .9, WING, SOUTH, -.5, 0, (4,))
    link.box("dark", 3.2, 3.5, WING, SOUTH, -.5, .05, (4,))
    k = link.length
    link.box("panel", k-2.2, k, UNDER, SOUTH, -.6, 0, (4,))
    one.box("panel", 0, one.length-.9, FOOT, SOUTH, -.6, 0, (0, 4))
    one.box("dark", one.length-.9, one.length, FOOT, SOUTH-.6, -.9, -.4, (0, 4))
    two.box("dark", 0, .7, FOOT, SOUTH-.6, -.9, -.4, (0, 4))
    two.box("panel", .7, two.length, FOOT, SOUTH, -.6, 0, (0, 4))
    face.box("panel", 0, .5, FOOT, SOUTH, -.6, .02, (0, 4))
    face.box("panel", face.length-.5, face.length, FOOT, SOUTH, -.6, .02, (0, 4))
    n = 6
    for w in (face, back):
        for k in range(n+1):
            h = WING + (SOUTH-WING)*k/n
            w.box("panel", .3, w.length-.3, h-.35, h+.05, -.6, .02, (3, 4, 5))
            if k < n and not far:
                w.box("panel", .5, w.length*.55, h+.05, h+1.1, -.3, -.1, (0, 3))
    if not far:
        for h in range(1, 6):
            y = WING + (SOUTH-WING)*h/6
            link.box("dark", .9, link.length-2.2, y-.12, y+.12, -.36, -.28, (4,))
        for a, b, c, d in ((932, 340, 2, 3), (926, 352, 2, 3), (921, 361, 2, 2.4), (937, 325, 2, 2.4)):
            block(m, "dark", (a-2.5, b-3), (c, d), HIGH+.35, HIGH+1.2, 20)
        block(m, "panel", (937, 309.5), (7, 5), SOUTH+.2, SOUTH+1.6, 20)


def square(m, far):
    """What stands on St Giles Square: the bronze wedge at the foot of the tower, a long bench, two turned stones and planters."""
    # The wedge leans away from the square. Its front edge rises towards the east.
    a, b, c, d = p(866.6, 328.4), p(881.0, 332.6), p(880.4, 334.6), p(866.0, 330.4)
    lo, hi = -2.6, (.7, 1.25, 1.75, 1.6)
    ring = [v(q, lo) for q in (a, b, c, d)] + [v(q, h) for q, h in zip((a, b, c, d), hi)]
    m.hexa("bronze", ring, (0,))
    block(m, "concrete", (887.6, 334), (5, 1.1), FOOT, .68, 15)
    for at, turn, name in (((891.9, 341.6), 10, "roof"), ((890.6, 339.2), -20, "panel")):
        if far:
            block(m, name, at, (1.4, 1.2), FOOT, .75, turn+20)
            continue
        block(m, name, at, (1.3, 1.1), FOOT, .3, turn)
        block(m, name, at, (1.4, .9), .3, .75, turn+40)
        q = (at[0]-.25, at[1]+.2)
        block(m, name, q, (.8, .4), .75, 1.05, turn+40)
    for k, at in enumerate(((912.8, 317.6), (909.2, 322), (915.6, 313.4))):
        q = p(*at)
        if far:
            box(m, "concrete", q, 1.1, FOOT, .75)
            continue
        box(m, "concrete", q, .55, FOOT, .35)
        box(m, "concrete", q, 1.15, .35, .75)
        for j in range(3):
            bush(m, (q[0]+.5*np.cos(j*2.1+k), q[1]+.5*np.sin(j*2.1+k)), .75, .5, .6)
        block(m, "wood", (at[0]-2.4, at[1]-.6), (1.8, .6), .4, .5, 35)
        block(m, "wood", (at[0]-2.7, at[1]-.3), (1.8, .1), .5, 1.0, 35)
        block(m, "dark", (at[0]-2.4, at[1]-.6), (1.5, .4), FOOT, .4, 35)


def build(far=False):
    m = Model(MATERIALS)
    wing(m, far)
    flats(m, far)
    square(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "centre-point-base.glb")
    build(True).save(here / "centre-point-base-far.glb")
