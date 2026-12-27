"""8 Canada Square, the HSBC tower. A square tower with round corners, in bands of white and clear glass.
OSM way/5986805 and its parts, from E537691 N180363, give the plan. The 1 m survey gives the roof, the edge at
210.2 m above sea level and the plant on it. Photo 04 gives the floors: 35 of 4.15 m from the top, then three taller
ones over a clear glass base. Photos 00, 01, 05 and 09 give the crown, the panes and the louvres. Photo 04 shows the
open ground floor to the south only in the dark, so its columns, doors and canopy are a guess."""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

MATERIALS = {"white": (0xCFDCD9, 0, .15), "glass": (0x34474F, 0, .08), "glass:blind": (0x7F9688, 0, .08),
             "glass:base": (0x33434B, 0, .08), "dark": (0x262D32, .2, .55), "cap": (0xA3A19D, .3, .45),
             "roof": (0x64686B, 0, .85), "joint": (0x5C676D, .2, .5)}
# The four sides of the outline of OSM, without the round corners: south west, south east, north east, north west.
SIDES = [((-33.61, -21.8), (-25.69, 31.57)), ((-30.53, -25.61), (23.1, -33.41)), ((26.32, -30.72), (33.95, 21.26)),
         ((31.54, 25.65), (-22.84, 33.67))]
RADIUS, PANES = 4, 32                          # The corner has four panes, and each side 32 between the corners
DEEP = -8                                      # The street to the north is 6 m lower
FLOOR, CROWN, CAP, TOP = 4.15, 188, 198, 200.1
FOOT = 5.8                                     # Ceiling of the open ground floor
# The joints between the floors, from the crown down. The lowest three floors are taller.
JOINTS = [CROWN - FLOOR*k for k in range(36)] + [37.4, 32.1, 26.9]
BASE = 25.3                                    # The white bands end here, and the clear glass begins
DECK = 194.6
PLANT = (10, 26)                               # The big louvres at the top of the east and west side, in panes


def meet(p, q):
    """Where the lines of two sides cross."""
    (a, b), (c, d) = np.array(p), np.array(q)
    t = np.linalg.solve(np.stack([b-a, c-d], 1), c-a)[0]
    return a + t*(b-a)


CORNERS = [meet(SIDES[k-1], SIDES[k]) for k in range(1, 4)] + [meet(SIDES[3], SIDES[0])]


def ring(out=0, steps=4):
    """The plan, moved out by some metres. It runs anticlockwise."""
    r = s.geometry.polygon.orient(s.Polygon(CORNERS).buffer(-RADIUS).buffer(RADIUS+out, quad_segs=steps))
    return np.array(r.exterior.coords)[:-1]


def facets(m, steps=4):
    """The walls round the tower, and which side each one is: south, east, north, west, or none for a corner."""
    pts = ring(0, steps)
    for a, b in zip(pts, np.roll(pts, -1, axis=0)):
        f = Front(m, a, b, (0, 0))
        side = None if f.length < 9 else "west south east north".split()[
            int(np.argmax([f.out @ v for v in ((-1, 0), (0, -1), (1, 0), (0, 1))]))]
        yield f, side


def flat(f, name, a, b, lo, hi, d):
    f.relief(name, s.box(a, lo, b, hi), d, d, "none")


def sheet(m, name, pts, y, down=False):
    """A flat floor, or a ceiling that faces down."""
    for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(pts))):
        c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
        t = np.array([(x, y, -n) for x, n in c])
        m.add(name, [t[::-1] if down else t])


def windows():
    """The clear band of each floor. White glass covers the upper third and the sill."""
    return [(lo + .2*(hi-lo), lo + .64*(hi-lo)) for hi, lo in zip(JOINTS, JOINTS[1:])]


def spans(side, k):
    """The parts of a floor that have windows, in panes. The louvres take the rest."""
    if not side:
        return [(0, 1)]
    a, b = PLANT if side == "east" else (PANES-PLANT[1], PANES-PLANT[0])
    if side in ("east", "west") and k < 2:
        return [(0, a), (b, PANES)]
    if side == "west" and k in (33, 34):
        return [(0, 2)]
    return [(0, PANES)]


def shaft(f, side, rng):
    w = f.length
    n = PANES if side else 1
    pane = w/n
    flat(f, "white", 0, w, BASE, CAP, 0)
    for k, (lo, hi) in enumerate(windows()):
        for a, b in spans(side, k):
            flat(f, "glass", a*pane, b*pane, lo, hi, .04)
            # Blinds are down in groups of windows, in some storeys nearly all of them.
            busy, down = rng.uniform(.15, .65), False
            for c in range(a, b):
                down = rng.random() < busy if rng.random() < .45 else down
                if down:
                    flat(f, "glass:blind", c*pane+.08, (c+1)*pane-.08, lo, hi - (0 if rng.random() < .8 else .6), .07)
    for z in JOINTS:
        flat(f, "joint", 0, w, z-.05, z+.05, .11)
    for c in range(n):
        flat(f, "joint", c*pane-.05, c*pane+.05, BASE, CROWN, .1)
    # The crown has panels of two panes, in five rows.
    for z in np.linspace(CROWN, CAP, 6)[1:-1]:
        flat(f, "joint", 0, w, z-.05, z+.05, .06)
    for c in range(0, n, 2) if side else ():
        flat(f, "joint", c*pane-.05, c*pane+.05, CROWN, CAP, .05)
    if side in ("east", "west"):
        louvres(f, side, pane)


def louvres(f, side, pane):
    """The plant floors break the bands: behind dark glass at the top, and behind blades low on the west side."""
    a, b = PLANT if side == "east" else (PANES-PLANT[1], PANES-PLANT[0])
    lo, hi = windows()[1][0], windows()[0][1]
    flat(f, "glass", a*pane, b*pane, lo, hi, .04)
    flat(f, "dark", (a+2)*pane, (b-2)*pane, lo+.3, hi+.5, .06)
    for c in range(a+2, b-1):                  # Fins in front of the opening
        f.box("cap", c*pane-.08, c*pane+.08, (lo+hi)/2-.6, hi+.5, .06, .22, (0, 1, 4))
    if side == "west":
        lo, hi = JOINTS[35], JOINTS[33] - .3
        flat(f, "dark", 2*pane, f.length, lo, hi, .05)
        for z in np.arange(lo+.3, hi-.2, .75):
            flat(f, "cap", 2*pane, f.length, z, z+.3, .12)


def base(f, side):
    """Clear glass in panes of double width, with a joint every 1.85 m. The south side is open at the foot."""
    w, low = f.length, FOOT if side == "south" else DEEP
    n = PANES//2 if side else 1
    flat(f, "glass:base", 0, w, low, BASE, 0)
    rows = np.linspace(BASE, FOOT, 12)
    for z in [*rows, *([3.9, 2] if side != "south" else [])]:
        flat(f, "cap" if z == BASE else "joint", 0, w, z-.05, z+.05, .11)
    for k in range(n):
        flat(f, "joint", w*k/n-.05, w*k/n+.05, low, BASE, .1)
    for z in rows[[4, 8]]:                     # Paler glass in front of the floors, near the corners only
        for a, b in ((0, 2), (n-2, n)) if side else ((0, 1),):
            flat(f, "glass", w*a/n+.05, w*b/n-.05, z, z + (rows[0]-rows[1])*.75, .04)
    if side != "south":
        f.box("dark", 0, w, DEEP, .35, -.2, .13, (0, 3, 5))


def round_post(m, x, y, lo, hi, r, sides):
    t = np.arange(sides)*2*np.pi/sides
    m.prism("cap", [(x + r*np.cos(q), y + r*np.sin(q)) for q in t], lo, hi)


def lobby(m, f, far):
    """The open ground floor to the south: a glass wall 3.5 m back, columns at the edge and a canopy. A guess."""
    w, back = f.length, 3.5
    flat(f, "glass:base", 0, w, DEEP, FOOT, -back)
    for x, turn in ((0, 1), (w, -1)):          # The ends of the recess
        p, q = (f.a + f.along*x + f.out*d for d in (0, -back))
        g = Front(m, p, q, p - f.along*turn)
        flat(g, "glass:base", 0, g.length, DEEP, FOOT, 0)
    c = [f.a, f.b, f.b - f.out*back, f.a - f.out*back]
    sheet(m, "cap", c, FOOT, True)
    f.box("cap", 0, w, FOOT-.1, FOOT+.35, -.3, .16, (3, 5))
    for k in range(9):
        x, y = f.a + f.along*(.6 + (w-1.2)*k/8) - f.out*.75
        round_post(m, x, y, DEEP, FOOT, .5, 4 if far else 12)
    # A flat canopy of glass and steel over the doors.
    mid = w/2
    f.box("cap", mid-7, mid+7, 4.3, 4.6, -back, 3.4)
    if far:
        return
    f.box("cap", mid-7.1, mid+7.1, 4.25, 4.7, 3.4, 3.55)
    for z in (-.35, 3.2):
        f.box("dark", 0, w, z-.08, z+.08, -back, -back+.12, (3, 5))
    for x in np.linspace(.05, w-.05, PANES//2+1):
        f.box("dark", x-.06, x+.06, DEEP, FOOT, -back, -back+.14, (0, 1, 4))
    for k in (-1, 0, 1):                       # Three revolving doors
        x, y = f.a + f.along*(mid + 4.2*k) - f.out*(back-.4)
        t = np.arange(12)*np.pi/6
        r = [(x + 1.3*np.cos(q), y + 1.3*np.sin(q)) for q in t]
        m.prism("glass", r, DEEP, 2.3)
        m.prism("cap", [(x + 1.4*np.cos(q), y + 1.4*np.sin(q)) for q in t], 2.3, 2.65)
        for q in t[::2]:
            round_post(m, x + 1.32*np.cos(q), y + 1.32*np.sin(q), DEEP, 2.3, .06, 4)


def crown(m, steps, far):
    """The cap leans out to a thin bright edge. Behind it the roof lies 5 m lower, with the plant on it."""
    low, high, inner = ring(0, steps), ring(.45, steps), ring(-1.2, steps)
    p = lambda q, y: np.array([q[0], y, -q[1]])
    n = len(low)
    if len(inner) != n:                        # The inner line has the same corners, only smaller
        raise SystemExit("The rings do not match")
    for k in range(n):
        j = (k+1) % n
        for name, a, b, y0, y1 in (("cap", low, high, CAP, TOP-.25), ("cap", high, high, TOP-.25, TOP),
                                   ("cap", high, inner, TOP, TOP), ("roof", inner, inner, TOP, DECK)):
            v = [p(a[k], y0), p(a[j], y0), p(b[j], y1), p(b[k], y1)]
            m.add(name, [[v[0], v[1], v[2]], [v[0], v[2], v[3]]])
    sheet(m, "roof", inner, DECK)
    # Blocks of plant along the axes of the tower: (from, to) east, (from, to) north, top. From the survey.
    along = np.array(SIDES[1][1]) - SIDES[1][0]
    along /= np.linalg.norm(along)
    up = np.array([-along[1], along[0]])
    box = lambda x0, x1, y0, y1: [along*x + up*y for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    for x0, x1, y0, y1, top, name in ((-4.5, 7.5, -18, 18, TOP+.5, "dark"), (-17, -5, 7, 20, 198.8, "cap"),
                                      (8, 22, 4, 18, 198.8, "cap"), (8, 22, -14, -6, 198.4, "cap"),
                                      (-20, -15.5, -20, -7, 199.6, "cap")):
        m.prism(name, box(x0, x1, y0, y1), DECK, top, "roof")


def full():
    m, rng = Model(MATERIALS), np.random.default_rng(8)
    for f, side in facets(m):
        shaft(f, side, rng)
        base(f, side)
        if side == "south":
            lobby(m, f, False)
    crown(m, 4, False)
    m.save(Path(__file__).with_name("8-canada-square.glb"))


def simple():
    """The same bands without the panes. The windows have the mean colour of glass and blinds."""
    m = Model({**MATERIALS, "glass": (0x4E635F, 0, .08), "white": (0xC6D2D0, 0, .15)})
    rows = windows()
    for f, side in facets(m, 2):
        w = f.length
        flat(f, "white", 0, w, BASE, CAP, 0)
        for lo, hi in rows:
            flat(f, "glass", 0, w, lo, hi, .3)
        flat(f, "glass:base", 0, w, FOOT if side == "south" else DEEP, BASE, 0)
        if side in ("east", "west"):
            a, b = PLANT if side == "east" else (PANES-PLANT[1], PANES-PLANT[0])
            flat(f, "dark", a*w/PANES, b*w/PANES, rows[1][0], rows[0][1], .5)
        if side == "south":
            lobby(m, f, True)
    crown(m, 2, True)
    m.save(Path(__file__).with_name("8-canada-square-far.glb"))


full()
simple()
