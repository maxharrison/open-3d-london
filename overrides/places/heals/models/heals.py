"""Heal's in Tottenham Court Road, the old part of the shop with eleven bays, by Smith and Brewer, 1916, and Edward Maufe, 1937:
a front of Portland stone with blue ceramic panels under its windows, an arcade at the pavement, a round corner to Alfred Mews
and steep roofs of red tiles.
OSM way/40770458 gives the plan, with the round corner. The newer part in the north is another building in OSM and is not here.
Two cameras fitted to photos of the whole front agree with each other and with the plan within .1 m. They give the piers, the
columns, the windows and all heights, counted from the pavement at 27.8 m above the sea. The 1 m survey gives the roofs: 48.5 m
above the sea for the ridge, 52.4 m for the tall roof at the corner and 47.2 m for the flat part behind. A photo from the
corner gives Alfred Mews, whose sizes are read by eye.
Not in any photo, so guessed: the depth of the arcade, about as wide as in the photo inside it, and the back.
All letters, flags and the pictures on the panels are left out.
u runs along the front from the north end, round the corner and into the mews, d is the way out to the street."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

MATERIALS = {"stone": (0xC6BFB3, 0, .85), "tile": (0x8A4B38, 0, .85), "brick": (0x8A7560, 0, .9), "glass": (0x4A5860, .3, .12),
             "white": (0xD6D6D0, 0, .7), "blue": (0x3E7FA6, .1, .4), "gold": (0xB08C45, .4, .4), "dark": (0x4A4844, 0, .8)}
E0, N0, LIFT = 529520, 181890, .13
NORTH, SOUTH = np.array([529504.9-E0, 181903.4-N0]), np.array([529526.4-E0, 181870.9-N0])
S = (SOUTH-NORTH)/np.linalg.norm(SOUTH-NORTH)
D = np.array([S[1], -S[0]])
FOOT = -4
TURN, ROUND = 38.3, 1.6                                     # Where the round corner begins, and its radius
MEWS = TURN + ROUND*np.pi/2                                 # Where the front goes on in the mews
END = MEWS + 2.45
PIERS = [.5, 5.35, 7.95, 12.8, 15.4, 20.3, 22.9, 27.8, 30.35, 35.3]
COLUMNS = [5.02, 7.75, 12.67, 15.35, 20.31, 22.99, 27.95, 30.6]
ARCADE = (.75, 34.9)                                        # The arcade, from wall to wall
SHOP, LINTEL, LEDGE = -2.7, 3.75, 5.35                      # The shop windows stand back. The top of the openings and of the ledge.
BACK, GAP = -.35, .28                                       # The wall between the piers, and the depth of a window
LOWER, PANEL, UPPER, TOP = (5.45, 7.55), (7.7, 8.65), (8.85, 10.95), (12.6, 14.0)


def v(q, h):
    return np.array([q[0], h, -q[1]])


def flat(m, name, shape, h, down=False):
    """A level face."""
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > .01:
            for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                c = [v(q, h) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                m.add(name, [c[::-1] if down else c])


def loft(m, name, low, y0, high, y1, top=None):
    """Slopes between two rings with the same number of corners, anticlockwise, with a flat top."""
    n = len(low)
    for k in range(n):
        a, b, c, d = v(low[k], y0), v(low[(k+1) % n], y0), v(high[(k+1) % n], y1), v(high[k], y1)
        m.add(name, [t for t in ([a, b, c], [a, c, d]) if np.linalg.norm(np.cross(t[1]-t[0], t[2]-t[0])) > 1e-6])
    if top:
        flat(m, top, s.Polygon(high), y1)


def ccw(ring):
    return list(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)[:-1]


at = lambda x, d: tuple(NORTH + S*x + D*d)


OUTLINE = s.Polygon([(q[0]-E0, q[1]-N0) for q in ((529504.9, 181904.1), (529516.1, 181910.9), (529521.1, 181902.4), (529527.4, 181892.3), (529526.8, 181892.0),
                     (529534.7, 181880.7), (529535.4, 181881.2), (529536.2, 181880.1), (529536.7, 181880.5), (529538.7, 181877.3), (529530.8, 181871.6), (529530.2, 181872.4),
                     (529526.4, 181870.9), (529504.9, 181903.4))])


def on(u, d=0):
    """A point on the line of the front, d metres out."""
    if u <= TURN:
        return at(u, d)
    if u <= MEWS:
        t = (u-TURN)/ROUND
        return at(TURN + (ROUND+d)*np.sin(t), -ROUND + (ROUND+d)*np.cos(t))
    return at(TURN+ROUND+d, -ROUND-(u-MEWS))


def wall(m, a, b):
    """A wall from a to b with the outside on the right."""
    t = np.array(b)-a
    return Front(m, a, b, np.array(a) + t/2 + np.array([-t[1], t[0]]))


def strip(m, name, a, b, h0, h1, d0, d1, far, skip=()):
    """A band along the front, in one piece where it is straight."""
    n = 2 if far else 6
    cuts = [a] + [q for q in np.linspace(TURN, MEWS, n+1) if a+.01 < q < b-.01] + [b]
    for u, w in zip(cuts, cuts[1:]):
        q = [on(u, d1), on(w, d1), on(w, d0), on(u, d0)]
        m.hexa(name, [v(k, h0) for k in q] + [v(k, h1) for k in q], skip)


def block(m, name, x0, x1, d0, d1, h0, h1, top=None, under=False):
    ring = [at(x0, d0), at(x1, d0), at(x1, d1), at(x0, d1)]
    m.prism(name, ring, h0, h1, top)
    if under:
        flat(m, name, s.Polygon(ring), h0, True)


def window(w, c, wide, lo, hi, d, far, cols, rows, ring=False):
    """White steel bars before dark glass. The upper windows have a ring in the middle."""
    hole = s.box(c-wide/2, lo, c+wide/2, hi)
    if far:
        w.relief("glass", hole, d+GAP, d+GAP+.03, "none")
        return
    w.relief("glass", hole, d, d+.02, "none")
    w.relief("white", hole.difference(hole.buffer(-.06, join_style="mitre")), d+.02, d+.07, "none")
    for k in range(1, cols):
        x = c-wide/2+wide*k/cols
        w.relief("white", s.box(x-.018, lo, x+.018, hi), d+.02, d+.05, "none")
    for k in range(1, rows):
        h = lo+(hi-lo)*k/rows
        w.relief("white", s.box(c-wide/2, h-.018, c+wide/2, h+.018), d+.02, d+.05, "none")
    if ring:
        disc = s.Point(c, hi-.42).buffer(.21, quad_segs=3)
        w.relief("white", disc.difference(disc.buffer(-.05)), d+.05, d+.07, "none")


def column_of_windows(w, c, wide, d, far):
    """Two tall windows with a ceramic panel between them. d is the wall round them."""
    cols = 2 if wide < .8 else 4
    for (lo, hi), ring in ((LOWER, False), (UPPER, True)):
        window(w, c, wide, lo, hi, d-GAP, far, cols, 5, ring)
    lo, hi = PANEL
    if far:
        w.relief("blue", s.box(c-wide/2, lo, c+wide/2, hi), d, d+.03, "none")
        return
    w.relief("white", s.box(c-wide/2, LOWER[1], c+wide/2, UPPER[0]), d-GAP, d-.1, "none")
    w.relief("gold", s.box(c-wide/2+.08, lo+.05, c+wide/2-.08, hi-.05), d-.1, d-.09, "none")
    w.relief("blue", s.box(c-wide/2+.13, lo+.1, c+wide/2-.13, hi-.1), d-.09, d-.08, "none")


def bays():
    """The bays between the piers, as (from, to, middles and widths of the tall windows)."""
    out = []
    for a, b in zip(PIERS, PIERS[1:]):
        a, b = a+.42, b-.42
        c = (a+b)/2
        out.append((a, b, [(c-1.4, .62), (c, 1.25), (c+1.4, .62)] if b-a > 3 else [(c, 1.25)]))
    return out


def upper_front(m, far):
    """The front over the ledge."""
    w = wall(m, on(0), on(TURN))
    for a, b, tall in bays():
        holes = [s.box(c-wide/2, LOWER[0], c+wide/2, UPPER[1]) for c, wide in tall] + [s.box(a+.35, TOP[0], b-.35, TOP[1])]
        w.relief("stone", s.box(a, LEDGE-.1, b, 14.45).difference(s.union_all([] if far else holes)), BACK-GAP, BACK, "holes")
        for c, wide in tall:
            column_of_windows(w, c, wide, BACK, far)
        window(w, (a+b)/2, b-a-.7, *TOP, BACK-GAP, far, max(4, round((b-a-.7)/.32)), 4)
        if far:
            continue
        w.box("stone", a, b, 11.42, 11.58, BACK-.02, BACK+.16, (3, 5))
        w.box("stone", a, b, 12.42, 12.58, BACK-.02, BACK+.12, (3, 5))
        for x in [(p+q)/2 for (p, _), (q, _) in zip(tall, tall[1:])]:
            w.box("stone", x-.1, x+.1, LEDGE, 11.42, BACK-.02, BACK+.1, (0, 1, 4))
    for c in PIERS[:-1]:
        a, b = max(0, c-.42), c+.42
        w.box("stone", a, b, LEDGE-.1, 14.45, BACK-GAP, .08, (0, 1, 4))
        if not far:
            w.box("stone", a-.03, b+.03, 14.1, 14.45, BACK, .16, (1, 4))
            w.box("stone", a-.03, b+.03, LEDGE, 5.8, BACK, .13, (0, 4))
    # The corner: a wall with one column of windows on each side of the round part
    a, b = PIERS[-1]-.42, 36.35
    strip(m, "stone", a, b, LEDGE-.1, 14.45, BACK-GAP, .08, far, (0, 1, 4))
    for u0, u1, c, wide in ((b, TURN, 37.0, 1.25), (MEWS, END, MEWS+1.25, 1.0)):
        q = wall(m, on(u0), on(u1))
        x = c-u0
        holes = [s.box(x-wide/2, LOWER[0], x+wide/2, UPPER[1]), s.box(x-wide*.62, *TOP[:1], x+wide*.62, TOP[1])]
        q.relief("stone", s.box(0, LEDGE-.1, u1-u0, 14.45).difference(s.union_all([] if far else holes)), -GAP, 0)
        column_of_windows(q, x, wide, 0, far)
        window(q, x, wide*1.24, *TOP, -GAP, far, 4, 4)
        if not far:
            q.box("stone", x-.85, x+.85, 11.42, 11.58, -.02, .1, (4,))
            q.box("stone", x-.85, x+.85, 12.42, 12.58, -.02, .1, (4,))
    strip(m, "stone", TURN, MEWS, LEDGE-.1, 14.45, -GAP, 0, far, (0, 1, 4))
    if not far:                                             # The raised frame that holds the name in reality
        for h0, h1 in ((5.75, 5.9), (13.9, 14.05)):
            strip(m, "stone", TURN+.35, MEWS-.35, h0, h1, -.05, .06, far, (4,))
        for u in (TURN+.35, MEWS-.5):
            strip(m, "stone", u, u+.15, 5.75, 14.05, -.05, .06, far, (0, 1, 4))
    # The frieze and the cornice
    strip(m, "stone", 0, END, 14.45, 16.45, BACK-GAP, .1, far, (1, 4))
    strip(m, "stone", 0, END, 16.45, 16.62, BACK-GAP, .24, far, (4,))
    strip(m, "stone", 0, END, 16.62, 16.8, -.7, .38, far, (4,))
    if far:
        return
    strip(m, "stone", 0, END, 14.95, 15.07, 0, .16, far, (4,))
    strip(m, "stone", 0, END, 15.35, 15.47, 0, .18, far, (4,))
    for u in np.arange(.2, END, .4):
        strip(m, "stone", u-.09, u+.09, 15.24, 15.36, .09, .16, far, (1, 4))
    for c in (.5, 5.3, 15.45, 20.45, 30.45, 35.3):          # The gilded rods, in pairs
        for x in (c-.12, c+.12):
            w.box("gold", x-.075, x+.075, 15.5, 16.4, .1, .22, (4,))


def ground(m, far):
    """The arcade with its columns, and the shop windows of the corner."""
    a, b = ARCADE
    strip(m, "stone", 0, END, LINTEL, LEDGE-.3, -.75, .14, far, (4,))
    strip(m, "stone", 0, END, LEDGE-.3, LEDGE, -.75, .38, far, (4,))
    if not far:
        strip(m, "dark", 0, END, LINTEL, LINTEL+.1, 0, .17, far, (4,))
    flat(m, "white", s.Polygon([at(a-.1, SHOP-.05), at(b+.1, SHOP-.05), at(b+.1, -.7), at(a-.1, -.7)]), LINTEL, True)
    block(m, "stone", 0, a, SHOP-.1, 0, FOOT, LINTEL)
    for c in COLUMNS:
        if far:
            block(m, "stone", c-.38, c+.38, -.8, -.02, FOOT, LINTEL)
            continue
        x = np.array(at(c, -.42))
        for r, h0, h1, name in ((.43, FOOT, .22, "dark"), (.38, .22, 3.5, "stone"), (.45, 3.5, LINTEL, "dark")):
            t = np.arange(12)*np.pi/6
            ring = [tuple(x + S*r*np.cos(k) + D*r*np.sin(k)) for k in t]
            m.prism(name, ring, h0, h1)
            if name == "dark" and h0 > 0:
                flat(m, name, s.Polygon(ring), h0, True)
    # The shop windows at the back of the arcade
    w = wall(m, at(a, SHOP), at(b, SHOP))
    L = w.width
    w.box("glass", 0, L, FOOT, LINTEL, -.2, 0, (0, 1, 4))
    w.box("dark", 0, L, 3.0, LINTEL, -.1, .1, (1, 4))
    w.box("dark", 0, L, FOOT, .35, -.1, .08, (0, 4))
    if not far:
        for x in np.linspace(0, L, 15):
            x = np.clip(x, .04, L-.04)
            w.box("dark", x-.04, x+.04, .35, 3.0, -.02, .06, (0, 1, 4))
    # The corner: stone piers with glass between them, and the door in the mews
    block(m, "stone", b, b+.02, SHOP-.1, -.6, FOOT, LINTEL)
    for u0, u1, name, d in ((34.9, 36.35, "stone", 0), (36.35, 38.0, "glass", -.2), (38.0, 38.75, "stone", 0), (38.75, MEWS-.1, "glass", -.2),
                            (MEWS-.1, MEWS+.5, "stone", 0), (MEWS+.5, END-.3, "dark", -.5), (END-.3, END, "stone", 0)):
        strip(m, name, u0, u1, FOOT, LINTEL, -.75, d, far, (0, 1, 4))
        if name == "glass" and not far:
            strip(m, "dark", u0, u1, 3.35, LINTEL, -.3, -.12, far, (1, 3, 4, 5))
            strip(m, "dark", u0, u1, FOOT, .3, -.3, -.12, far, (0, 3, 4, 5))
        elif name == "stone" and not far:
            strip(m, "dark", u0-.03, u1+.03, FOOT, .22, -.1, .05, far, (0, 4))


def body(m, far):
    """What stands behind the front, up to the roofs."""
    rect = lambda x0, x1, d0, d1: s.Polygon([at(x0, d0), at(x1, d0), at(x1, d1), at(x0, d1)])
    low = OUTLINE.intersection(rect(-1, 39.15, -30, SHOP-.15))
    over = OUTLINE.intersection(rect(-1, 39.4, -30, BACK-GAP))
    # The round corner is cut off a little behind its shell
    over = over.difference(rect(TURN-.1, 42, -ROUND, 3)).union(rect(TURN-.6, TURN+ROUND-GAP, -4.2, -ROUND+.2))
    low = low.union(rect(34.9, TURN+ROUND-.75, -4.2, -.75).difference(rect(TURN, 42, -ROUND, 3)))
    corner = s.Polygon([on(u, -.2) for u in np.linspace(TURN-2, END, 16)] + [at(TURN-2, -4)]).buffer(0)
    flat(m, "dark", corner, 16.64)
    solid = lambda q: ccw(max(s.get_parts(q.buffer(.01, join_style="mitre").buffer(-.01, join_style="mitre")), key=lambda k: k.area).simplify(.02).exterior.coords[:-1])
    m.prism("brick", solid(low), FOOT, LINTEL+.05)
    m.prism("brick", solid(over), LINTEL+.02, 16.6, "dark")
    behind = OUTLINE.intersection(rect(-1, 31.7, -30, -6))
    m.prism("brick", solid(behind), 16.5, 19.4, "dark")
    # The long roof of tiles, with a stone gable at its north end
    side = [(-.45, 16.7), (-3.3, 20.1), (-5.6, 20.8), (-7.0, 20.8), (-7.6, 19.3)]
    x0, x1 = .5, 38.6
    for (d0, h0), (d1, h1) in zip(side, side[1:]):
        hip = lambda h: x1-(min(h, 20.1)-16.7)*.55
        q = [v(at(x0, d0), h0), v(at(hip(h0), d0), h0), v(at(hip(h1), d1), h1), v(at(x0, d1), h1)]
        t = np.array([[q[0], q[1], q[2]], [q[0], q[2], q[3]]])
        m.add("tile", t if np.cross(t[0][1]-t[0][0], t[0][2]-t[0][0])[1] > 0 else t[:, ::-1])
    end = [v(at(x1-(min(h, 20.1)-16.7)*.55, d), h) for d, h in side] + [v(at(x1, -7.6), 16.7)]
    t = np.array([[end[0], end[k], end[k+1]] for k in range(1, len(end)-1)])
    out = np.array([S[0], .3, -S[1]])
    m.add("tile", [q if np.cross(q[1]-q[0], q[2]-q[0]) @ out > 0 else q[::-1] for q in t])
    gable = [(-.5, 16.6), (-3.2, 20.5), (-7.6, 21.1), (-7.6, 16.6)]
    ring = [v(at(x, d), h) for x in (0, .55) for d, h in gable]
    m.hexa("stone", ring)
    # The flat dormers low in the tiles
    for a, b in ((2.4, 5.6), (9.6, 12.6), (16.8, 19.7), (24.3, 33.4), (35.9, 37.1)):
        block(m, "dark", a, b, -2.6, -.95, 16.7, 17.75, under=False)
        block(m, "white", a-.12, b+.12, -2.7, -.75, 17.75, 17.9, under=True)
        if not far:
            q = wall(m, at(a, -.95), at(b, -.95))
            q.relief("glass", s.box(.08, 16.95, q.width-.08, 17.7), 0, .02, "none")


def mews(m, far):
    """The brick side in Alfred Mews with its tall white window, and the tall roof over it."""
    ring = [at(40.4, -13.75), at(40.78, -4.1), at(31.5, -4.1), at(31.5, -13.75)]
    k = 0 if far else .3
    inner = s.Polygon(ring).intersection(OUTLINE.buffer(.02, join_style="mitre"))
    if not far:
        inner = inner.difference(s.LineString([at(40.78, -4), at(40.4, -13.9)]).buffer(.3))
    m.prism("brick", ccw(max(s.get_parts(inner), key=lambda q: q.area).exterior.coords[:-1]), FOOT, 17.2, "dark")
    w = wall(m, at(40.78, -4.1), at(40.4, -13.75))
    L = w.width
    tall, over = s.box(2.9, 2.3, 7.2, 14.2), s.box(4.4, 14.9, 5.7, 16.1)
    low = [s.box(x, .5, x+.9, 1.3) for x in (3.1, 4.6, 6.1)]
    if far:
        w.relief("glass", tall, 0, .03, "none")
        w.relief("white", tall.buffer(.25, join_style="mitre").difference(tall), 0, .1)
        for x in (3.95, 5.05, 6.15):
            w.box("white", x-.13, x+.13, 2.3, 14.2, 0, .12, (0, 1, 4))
    else:
        w.relief("brick", s.box(0, FOOT, L, 17.2).difference(s.union_all([tall, over, *low])), -k, 0)
        for hole in (tall, over, *low):
            w.relief("glass", hole, -k, -k+.03, "none")
        for hole in (tall, over):
            w.relief("white", hole.buffer(.22, join_style="mitre").difference(hole), -.05, .12)
        for x in (3.95, 5.05, 6.15):
            w.box("white", x-.1, x+.1, 2.3, 14.2, -k, .06, (0, 1, 4))
        for x in (4.83, 5.27):
            w.relief("white", s.box(x-.025, 14.9, x+.025, 16.1), -k+.03, -k+.06, "none")
        for h in (.55, 1.0, 1.45):
            w.box("brick", 0, L, h+.6, h+.75, 0, .05, (3, 4, 5))
    front = wall(m, at(39.6, -4.1), at(40.78, -4.1))
    front.relief("brick", s.box(0, FOOT, front.width, 17.2), -.05, .02, "none")
    w.box("white", -.35, L+.1, 17.0, 17.4, -.4, .5)
    w.box("white", 4.0, 6.1, 17.4, 18.7, -1.6, -.1)
    w.relief("glass", s.box(4.15, 17.6, 5.95, 18.55), -.1, -.07, "none")
    # The tall roof of tiles
    base = ccw([at(40.35, -11.7), at(40.6, -4.4), at(30.4, -4.6), at(30.4, -11.7)])
    top = ccw([at(37.6, -11.7), at(37.6, -7.6), at(31.9, -7.6), at(31.9, -11.7)])
    # Both rings start at the corner in the north-east
    def first(ring):
        k = min(range(4), key=lambda i: np.dot(np.array(ring[i])-NORTH, S) + np.dot(np.array(ring[i])-NORTH, D))
        return ring[k:] + ring[:k]
    loft(m, "tile", first(base), 17.2, first(top), 24.7, "dark")


def build(far=False):
    m = Model(MATERIALS)
    ground(m, far)
    upper_front(m, far)
    body(m, far)
    mews(m, far)
    for parts in m.tris.values():
        for part in parts:
            part[..., 1] += LIFT
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "heals.glb")
    build(True).save(here / "heals-far.glb")
