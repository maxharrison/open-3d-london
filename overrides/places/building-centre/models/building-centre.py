"""The Building Centre in Store Street, a stone front of five bays in a hollow curve, with dark blue metal windows of two floors
between flat columns, a low floor over them and a deep cornice.
OSM way/42155129 gives the plan. A circle with a radius of 26.75 m fits its curved side within .15 m. The 1 m survey gives the
flat roof at 42.3 m above the sea, the two stair heads at 46 m, the highest part of the parapet at 44 m and the low part behind
at 32.3 m, with the pavement at 27.1 m. Four photos give the front: the order and the widths of the bays, the windows, the
columns, the cornice and the round door. Their heights are scaled to the roof in the survey.
Not in any photo, so guessed and kept plain: the front to the north, the back and the stair heads. The banners and the signs
are left out, and so are the awnings, which are rolled up in one of the photos.
s runs along the curve from the north corner to the south corner."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

MATERIALS = {"stone": (0xC3BBAD, 0, .85), "blue": (0x3C4C63, .2, .5), "dark": (0x33363B, .2, .5), "glass": (0x55656C, .3, .12),
             "roof": (0x8F8D88, 0, .95), "brick": (0x9C8E7C, 0, .9)}
E0, N0, LIFT = 529728, 181723, .2
p = lambda e, n: (529000 + e - E0, 181000 + n - N0)
CENTRE, RADIUS, START = np.array(p(691.15, 726.07)), 26.75, np.radians(21.45)
LENGTH = 27.3
FOOT = -4
LEDGE, LOW, HIGH, HEAD = 4.5, 7.6, 8.6, 11.1                # The top of the ground floor, and the dark panel between the windows
FRIEZE, CORNICE, ROOF, YARD = 12.05, 14.9, 15.2, 5.2
WIDE, SMALL, PIER, END = 4.62, 2.72, 1.44, 1.14             # A bay of four lights, one of two, a pier and an end pier
LINE = [p(726.23, 743.39), p(741, 723.95), p(746.5, 716.49), p(726.12, 699.31), p(719.83, 705.88)]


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


def shift(ring, d):
    """The ring with side k moved out by d[k]. It runs anticlockwise."""
    ring = np.array(ring, float)
    d = np.broadcast_to(d, len(ring))
    lines = []
    for k, (a, b) in enumerate(zip(ring, np.roll(ring, -1, axis=0))):
        t = (b-a)/np.linalg.norm(b-a)
        lines.append((a + np.array([t[1], -t[0]])*d[k], t))
    out = []
    for (a, t), (b, u) in zip(lines[-1:] + lines[:-1], lines):
        c = t[0]*u[1] - t[1]*u[0]
        out.append(tuple(b if abs(c) < 1e-3 else a + t*((b-a)[0]*u[1] - (b-a)[1]*u[0])/c))
    return out

def on(x, d=0):
    """A point on the curve, d metres out to the street."""
    t = START - x/RADIUS
    return tuple(CENTRE + (RADIUS-d)*np.array([np.cos(t), np.sin(t)]))


def wall(m, a, b):
    """A wall from a to b with the outside on the right."""
    t = np.array(b)-a
    return Front(m, a, b, np.array(a) + t/2 + np.array([-t[1], t[0]]))


def seg(m, a, b):
    return wall(m, on(a), on(b))


def strip(m, name, a, b, h0, h1, d0, d1, far, skip=()):
    """A band along the curve, in straight pieces."""
    n = max(1, round((b-a)/(4.5 if far else 1.4)))
    x = np.linspace(a, b, n+1)
    for u, w in zip(x, x[1:]):
        q = [on(u, d1), on(w, d1), on(w, d0), on(u, d0)]
        m.hexa(name, [v(k, h0) for k in q] + [v(k, h1) for k in q], skip)


def bays():
    """The openings, as (from, to, lights)."""
    x, out = END, []
    for lights in (2, 4, 4, 4, 2):
        wide = SMALL if lights == 2 else WIDE
        out.append((x, x+wide, lights))
        x += wide + PIER
    k = LENGTH/(x-PIER+END)
    return [(a*k, b*k, n) for a, b, n in out]


def windows(m, a, b, lights, far):
    """Two floors of blue metal windows with a dark panel between them."""
    x = np.linspace(a, b, lights+1)
    for h0, h1, bar in ((LEDGE+.12, LOW, 6.72), (HIGH, HEAD, 10.4)):
        if far:
            strip(m, "glass", a, b, h0, h1, -.6, -.3, far, (0, 1, 3, 4, 5))
            continue
        for u, w in zip(x, x[1:]):
            q = seg(m, u, w)
            q.box("glass", 0, q.width, h0, h1, -.6, -.4, (0, 1, 3, 4, 5))
            for h, thick in ((h0, .1), (bar, .12), (h1-.1, .1)):
                q.box("blue", 0, q.width, h, h+thick, -.4, -.3, (3, 4, 5))
            q.box("stone", .1, q.width-.1, (h0+bar)/2+.35, (h0+bar)/2+.4, -.4, -.37, (3, 4, 5))
        for k, u in enumerate(x):
            c = np.clip(u, a+.07, b-.07)
            strip(m, "blue", c-.07, c+.07, h0, h1, -.42, -.22, far, (0, 1, 4))
    strip(m, "blue", a-.28, b+.28, LOW, HIGH, -.4, .1, far, (4,))
    if not far:
        n = 2 if lights == 2 else 3
        for k in range(n):
            u, w = a-.2 + k*(b-a+.4)/n, a-.2 + (k+1)*(b-a+.4)/n
            q = wall(m, on(u, .1), on(w, .1))
            q.relief("dark", s.box(.05, LOW+.1, q.width-.05, HIGH-.1), 0, .02, "none")


def low_floor(m, a, b, lights, far):
    """The small windows under the cornice, in one opening each, with stone between them."""
    q = wall(m, on(a), on(b))
    parts = [(.09, .37), (.3, .62), (.5, .62), (.7, .62), (.91, .37)] if lights == 4 else [(.14, .34), (.5, .6), (.86, .34)]
    for f, wide in parts:
        c = a + (b-a)*f
        w = seg(m, c-.55, c+.55)
        mid = w.width/2
        hole = s.box(mid-wide/2, FRIEZE+.2, mid+wide/2, 13.42)
        if far:
            w.relief("glass", hole, 0, .04, "none")
            continue
        w.relief("glass", hole, 0, .02, "none")
        w.relief("stone", hole.buffer(.12, join_style="mitre").difference(hole), 0, .12)
        w.box("stone", mid-wide/2-.18, mid+wide/2+.18, FRIEZE+.05, FRIEZE+.2, 0, .18, (0, 4))


def column(m, c, far, half=.36):
    """A flat column over two floors with a curled capital, and carving over it."""
    strip(m, "stone", c-half, c+half, LEDGE, 11.3, -.1, .2, far, (0, 1, 4))
    strip(m, "stone", c-half-.12, c+half+.12, 11.3, 11.75, -.1, .32, far, (1, 4))
    if far:
        return
    strip(m, "stone", c-half-.1, c+half+.1, LEDGE, LEDGE+.3, -.1, .3, far, (0, 4))
    q = wall(m, on(c-1), on(c+1))
    mid = q.width/2
    for k in (-1, 1):
        ring = s.Point(mid+k*.4, 11.32).buffer(.2, quad_segs=2)
        q.relief("stone", ring, .1, .42)
        q.bump("stone", mid+k*.4, 10.98, .1, .2, .12)
    for h, r in ((13.2, .17), (12.88, .24), (12.5, .15), (12.28, .1)):
        q.bump("stone", mid, h, r, .0, .16, 6)


def ground(m, spans, far):
    """Shop windows between stone piers, and the door in the middle."""
    edges = [0] + [x for a, b, _ in spans for x in (a, b)] + [LENGTH]
    for a, b in zip(edges[::2], edges[1::2]):
        strip(m, "stone", a, b, FOOT, LEDGE-.3, -.75, 0, far, (0, 1, 4))
        if not far:
            c = (a+b)/2
            strip(m, "stone", c-.36, c+.36, 2.9, LEDGE-.3, -.1, .12, far, (1, 4))
            strip(m, "stone", a-.03, b+.03, FOOT, .35, -.2, .05, far, (0, 4))
    for k, (a, b, lights) in enumerate(spans):
        strip(m, "stone", a, b, 3.75, LEDGE-.3, -.75, 0, far, (1, 3, 4, 5))
        strip(m, "glass", a, b, FOOT, 3.75, -.75, -.45, far, (0, 1, 3, 4, 5))
        if far and k != 2:
            continue
        for u in np.linspace(a, b, lights+1)[1:-1] if k != 2 else ():
            strip(m, "dark", u-.03, u+.03, FOOT, 3.75, -.5, -.42, far, (0, 1, 4))
        if k != 2:
            strip(m, "dark", a, b, 3.6, 3.75, -.5, -.36, far, (1, 3, 4, 5))
            strip(m, "dark", a, b, FOOT, .18, -.5, -.36, far, (0, 3, 4, 5))
            continue
        # The door: a dark drum between two glass leaves
        c = (a+b)/2
        strip(m, "dark", a, b, 3.0, 3.75, -.7, -.12, far, (3, 5))
        for u in (a+.08, c-1.35, c+1.35, b-.08):
            strip(m, "dark", u-.08, u+.08, FOOT, 3.0, -.7, -.2, far, (0, 1, 4))
        middle = np.array(on(c, -.55))
        n = 10 if far else 20
        for r, h0, h1, name in ((1.25, FOOT, 3.0, "glass"), (1.32, 3.0, 3.68, "dark")):
            ring = [tuple(middle + r*np.array([np.cos(t), np.sin(t)])) for t in np.arange(n)*2*np.pi/n]
            m.prism(name, ring, h0, h1, "dark")
            flat(m, "dark", s.Polygon(ring), h0, True)
        out = np.array(on(c, 1)) - on(c, 0)
        turn = np.arctan2(out[1], out[0])
        for k in (-1, 1):                                   # The closed sides of the drum
            t = np.linspace(turn+k*.62, turn+k*1.5, 3 if far else 6)
            for u, w in zip(t, t[1:]):
                q = [tuple(middle + r*np.array([np.cos(x), np.sin(x)])) for x, r in ((u, 1.29), (w, 1.29), (w, 1.1), (u, 1.1))]
                m.hexa("dark", [v(z, FOOT) for z in q] + [v(z, 3.0) for z in q], (0, 1))
        if not far:
            door = np.array(on(c, .7))
            q = wall(m, on(c-.03, .7), on(c+.03, .7))
            q.box("dark", 0, q.width, FOOT, 3.0, -.2, .02, (0, 1, 4))


def build(far=False):
    m = Model(MATERIALS)
    n = 7 if far else 20
    curve = lambda d, a=0, b=LENGTH: [on(x, d) for x in np.linspace(a, b, n+1)]
    whole = s.Polygon([*curve(0), LINE[4], LINE[3], LINE[2], LINE[1], LINE[0]]).buffer(0)
    back = s.Polygon([p(741.6, 723.0), p(740.2, 718.2), p(732.6, 711.2), p(731.0, 706.4), p(724.4, 705.6), p(723.0, 702.0), p(726, 690), p(760, 700), p(760, 723)])
    tall, low = whole.difference(back), whole.intersection(back)
    core = tall.difference(s.Polygon([*curve(5), *curve(-.75)[::-1]]).buffer(0))
    north = s.LineString([LINE[0], on(0), on(0, 3)]).buffer(.35, single_sided=True).union(s.LineString([LINE[0], on(0)]).buffer(.35, cap_style="flat"))
    core = max(s.get_parts(core.difference(north)), key=lambda q: q.area)
    m.prism("brick", list(core.exterior.coords)[:-1], FOOT, ROOF, "roof")
    m.prism("brick", list(max(s.get_parts(low), key=lambda q: q.area).exterior.coords)[:-1], FOOT, YARD, "roof")
    # The curved front, from the pavement up
    spans = bays()
    ground(m, spans, far)
    strip(m, "stone", 0, LENGTH, LEDGE-.3, LEDGE, -.75, .32, far, (4,))
    edges = [0] + [x for a, b, _ in spans for x in (a, b)] + [LENGTH]
    for a, b in zip(edges[::2], edges[1::2]):
        strip(m, "stone", a, b, LEDGE, HEAD, -.75, 0, far, (0, 1, 4))
    for a, b, lights in spans:
        windows(m, a, b, lights, far)
        low_floor(m, a, b, lights, far)
    strip(m, "stone", 0, LENGTH, HEAD, 14.0, -.75, 0, far, (1, 4))
    strip(m, "stone", 0, LENGTH, 11.75, FRIEZE, -.1, .26, far, (4,))
    for k, (a, b) in enumerate(zip(edges[::2], edges[1::2])):
        column(m, {0: .5, 5: LENGTH-.5}.get(k, (a+b)/2), far)
    # The cornice on its brackets
    strip(m, "stone", 0, LENGTH, 14.0, 14.4, -.75, .8, far, (4,))
    strip(m, "stone", 0, LENGTH, 14.4, 14.62, -.75, .9, far, (4,))
    strip(m, "stone", 0, LENGTH, 14.62, CORNICE, -.75, 1.0, far, (4,))
    if not far:
        strip(m, "stone", 0, LENGTH, 13.62, 13.75, -.1, .14, far, (4,))
        for x in np.arange(.3, LENGTH, .52):
            q = seg(m, x-.12, x+.12)
            q.box("stone", 0, q.width, 13.72, 14.0, 0, .62, (1, 4))
    # The parapet rises in steps to the middle
    a, b, c, d = spans[0][1]+.7, spans[1][1]+.7, spans[3][0]-.7, spans[4][0]-.7
    for x0, x1, h in ((0, a, 15.7), (a, b, 16.3), (b, c, 17.0), (c, d, 16.3), (d, LENGTH, 15.7)):
        strip(m, "stone", x0, x1, CORNICE, h, -.75, -.25, far, (0,))
        if not far:
            strip(m, "stone", x0, x1, h-.12, h+.04, -.8, -.18, far)
    # The north front, plain: stone piers, two wide windows on each floor
    w = wall(m, p(726.23, 743.39), on(0))
    L = w.width
    holes = [s.box(L*f-1.9, h0, L*f+1.9, h1) for f in (.27, .73) for h0, h1 in ((.5, 3.75), (LEDGE+.12, LOW), (HIGH, HEAD), (FRIEZE+.2, 13.42))]
    if far:
        w.relief("stone", s.box(0, FOOT, L, 14.0), -.36, 0)
        for hole in holes:
            w.relief("glass", hole, 0, .04, "none")
    else:
        w.relief("stone", s.box(0, FOOT, L, 14.0).difference(s.union_all(holes)), -.36, 0)
        for hole in holes:
            x0, y0, x1, y1 = hole.bounds
            w.relief("glass", hole, -.36, -.3, "none")
            for x in np.linspace(x0, x1, 5):
                x = np.clip(x, x0+.05, x1-.05)
                w.box("blue", x-.05, x+.05, y0, y1, -.3, -.18, (0, 1, 4))
    for h0, h1, out in ((LEDGE-.3, LEDGE, .32), (11.75, FRIEZE, .26), (14.0, 14.5, .8), (14.5, CORNICE, 1.0)):
        w.box("stone", 0, L, h0, h1, -.4, out, (4,))
    w.box("stone", 0, L, CORNICE, 15.7, -.6, -.1, (0,))
    # The stair heads
    for ring in ([p(724.2, 736.4), p(730.2, 739.6), p(729.2, 741.0), p(726.2, 740.9), p(723.2, 738.6)], [p(723.3, 709.6), p(727.0, 710.8), p(727.8, 716.4), p(724.2, 717.0)]):
        m.prism("brick", ring, ROOF-.1, 18.7, "roof")
    for parts in m.tris.values():
        for part in parts:
            part[..., 1] += LIFT
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "building-centre.glb")
    build(True).save(here / "building-centre-far.glb")
