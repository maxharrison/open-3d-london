"""1 Churchill Place, the Barclays tower. A broad slab in bands of white panels and glass. A clear glass wall stands
back between two wings on the south and the north side, and the northern corners step back twice.
OSM way/5986929, from E537907 N180335, gives the plan. The 1 m survey gives the top at 161.2 m above sea level, the
lower edges at 159 m and the canopy at 22 m. Photos 02, 04 and 08 give 28 floors of 4.15 m over three of 5.5 m, the
bays and the crown. Photos 00, 05 and 06 give the south side with its portal, the canopy and the lobby. The street
to the south is 8 m higher than the ground that the model stands on. The northern foot is a guess."""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

MATERIALS = {"glass": (0x3B5563, 0, .08), "glass:blind": (0x8FAFA6, 0, .08), "glass:clear": (0x4A7484, 0, .08),
             "pale": (0x93A9A4, 0, .18), "white": (0xAEBEBA, 0, .2), "steel": (0xC4C7C7, .4, .35),
             "dark": (0x3A3735, .3, .45), "roof": (0x6C7174, 0, .7)}
# The axes of the tower: x runs along the south side from its west end, and y to the north.
CORNER, SOUTH_EAST = np.array([-40.43, -31.0]), np.array([28.45, -41.68])
U = (SOUTH_EAST - CORNER) / np.linalg.norm(SOUTH_EAST - CORNER)
V = np.array([-U[1], U[0]])
W, L = 69.8, 67.3                              # Width, and length of the two long sides
BACK = 3.2                                     # How far the glass wall to the south stands back
# The walls, anticlockwise from the south west corner: where each one ends, and what it is.
WALLS = [((0, 0), "start"), ((22.7, 0), "wing"), ((22.7, BACK), "side"), ((48.3, BACK), "south"), ((48.3, 0), "side"),
         ((W, 0), "wing"), ((W, L), "long"), ((67.6, L), "side"), ((67.6, 70.1), "side"), ((63.7, 70.1), "side"),
         ((63.7, 73.9), "side"), ((46.2, 73.9), "wing"), ((46.2, 71.3), "side"), ((23.2, 71.3), "north"),
         ((23.2, 73.9), "side"), ((7, 73.9), "wing"), ((7, 70.1), "side"), ((3.4, 70.1), "side"),
         ((3.4, L), "side"), ((0, L), "side"), ((0, 0), "long")]
FLOOR, TALL, BAND = 4.15, 5.5, .42             # The white band takes 42% of a floor
CROWN, EDGE, TOP, CLEAR = 149.9, 154.8, 157, 153.5            # Foot of the pale panels, and the three heights of the top
LINES = [CROWN - FLOOR*k for k in range(30)] + [CROWN - 29*FLOOR - TALL*k for k in (1, 2, 3)]
FOOT = LINES[-1]                               # 13.05 m. The open storey below it stands on the street to the south.
STREET, DEEP = 8, -4
PORTAL, CANOPY = 36.4, 17.5
BAYS = 22


def at(x, y):
    return CORNER + U*x + V*y


def front(m, p, q):
    """A wall from p to q along the axes of the tower, with the outside on the right."""
    a, b = at(*p), at(*q)
    n = np.array([a[1]-b[1], b[0]-a[0]])
    return Front(m, a, b, (a+b)/2 + n)


def flat(f, name, a, b, lo, hi, d):
    if b-a > .01 and hi-lo > .01:
        f.relief(name, s.box(a, lo, b, hi), d, d, "none")


def sheet(m, name, pts, z, down=False):
    """A flat floor, or a ceiling that faces down."""
    for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon([at(*p) for p in pts]))):
        c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
        t = np.array([(x, z, -n) for x, n in c])
        m.add(name, [t[::-1] if down else t])


def block(m, name, x0, x1, y0, y1, lo, hi, top=None):
    m.prism(name, [at(x0, y0), at(x1, y0), at(x1, y1), at(x0, y1)], lo, hi, top)


def bands(f, panes, first, far, rng, down=.35):
    """A strip of windows under a white band on each floor. Blinds are down in groups of windows."""
    w = f.length
    for k, (hi, lo) in enumerate(zip(LINES, LINES[1:])):
        if k < first:
            continue
        head = hi - BAND*(hi-lo)
        if far:
            flat(f, "glass", 0, w, lo, head, .3)
            continue
        flat(f, "glass", 0, w, lo, head, .03)
        f.box("steel", 0, w, lo-.05, lo+.05, 0, .09, (0, 3, 4, 5))
        busy, drawn = rng.uniform(0, 2*down), False
        for c in range(panes):
            drawn = rng.random() < busy if rng.random() < .5 else drawn
            if drawn:
                part = 1 if rng.random() < .5 else rng.uniform(.25, .6)
                flat(f, "glass:blind", (c+.05)*w/panes, (c+.95)*w/panes, head - part*(head-lo), head, .05)


def fins(f, n, lo, hi, out, wide, far):
    """Upright steel blades on the lines between the bays."""
    w = f.length
    for k in range(1, n):
        x = w*k/n
        if far:
            if k % 2 == 0 or n > 18:
                flat(f, "steel", x-.17, x+.17, lo, hi, .5)
        else:
            f.box("steel", x-wide/2, x+wide/2, lo, hi, 0, out, (0, 1, 4))


def long_side(f, far, rng, west):
    """The long sides have 22 bays of three windows. Rails cross the blades on the three floors under the crown."""
    w = f.length
    flat(f, "white", 0, w, FOOT, CROWN, 0)
    flat(f, "pale", 0, w, CROWN, EDGE, 0)
    bands(f, BAYS*3, 1, far, rng)
    top = LINES[1]
    flat(f, "pale", 0, w, top, CROWN, .02)
    # One band low on both long sides holds louvres.
    flat(f, "dark", 0, w, LINES[28]-BAND*FLOOR+.1, LINES[28]-.1, .35 if far else .06)
    fins(f, BAYS, FOOT, EDGE, .3 if west else .2, .2, far)
    if far:
        for z in (CROWN-.2, CROWN-2.2, LINES[1], LINES[2]-.8):
            flat(f, "roof", 0, w, z-.35, z+.35, .4)
    else:
        for k in range(BAYS*3):
            if k % 3:
                flat(f, "roof", w*k/BAYS/3-.05, w*k/BAYS/3+.05, FOOT, EDGE, .07)
        for z in (CROWN, CROWN-1.05, CROWN-2.1, CROWN-3.15, LINES[1], LINES[1]-BAND*FLOOR, LINES[2], LINES[2]-BAND*FLOOR):
            f.box("roof", 0, w, z-.13, z+.13, 0, .42, (3, 5))
        f.box("steel", 0, w, EDGE-.15, EDGE+.1, -.3, .12, (3, 5))
        if west:                               # A bank of louvres two floors high, near the south end
            a, b = w*17/BAYS, w*20/BAYS
            flat(f, "dark", a+.1, b-.1, LINES[29], LINES[27]-BAND*FLOOR, .09)
            for z in np.arange(LINES[29]+.4, LINES[27]-BAND*FLOOR, .8):
                f.box("roof", a+.1, b-.1, z, z+.14, .09, .25, (3, 5))
    foot(f, BAYS//2, far)


def foot(f, n, far):
    """The open storey: dark glass behind square stone piers. Below the street to the south it goes on to the ground."""
    w = f.length
    flat(f, "glass", 0, w, DEEP, FOOT, -.4)
    f.box("white", 0, w, FOOT-.9, FOOT, -.4, .12, (3, 5))
    f.box("white", 0, w, STREET-1.1, STREET-.2, -.4, .1, (3, 5))
    for k in range(n+1):
        x = min(max(w*k/n, .45), w-.45)
        if far:
            flat(f, "roof", x-.45, x+.45, DEEP, FOOT-.9, .1)
            continue
        f.box("roof", x-.45, x+.45, DEEP, FOOT-.9, -.4, .1, (0, 1, 4))
        if k < n:
            for q in (1/3, 2/3):
                flat(f, "dark", w*(k+q)/n-.06, w*(k+q)/n+.06, DEEP, FOOT-.9, -.34)


def wing(f, far, rng, end):
    """A wing has one blade for each window, and pale panels on its top two storeys. end is the side with the lower
    corner: 0 for the start of the wall and 1 for its end, or none."""
    w, n = f.length, round(f.length/1.62)
    low = STREET-.4 if end is not None else 0
    a, b = (2 if end == 0 else 0), (w-2 if end == 1 else w)
    flat(f, "white", 0, w, FOOT, LINES[1], 0)
    flat(f, "pale", 0, w, LINES[1], EDGE, 0)
    flat(f, "pale", a, b, EDGE, TOP, 0)
    bands(f, n, 1, far, rng, .4)
    flat(f, "glass", 0, w, low, FOOT-1.2, .03)
    flat(f, "white", 0, w, FOOT-1.2, FOOT, .02)
    f.box("roof", 0, w, DEEP, low+.3, -.2, .1, (0, 3, 5))
    fins(f, n, low, LINES[1], .38, .13, far)
    if far:
        return
    f.box("steel", 0, w, STREET+2.7, STREET+2.85, 0, .12, (3, 5))
    for k in range(n+1):
        x = min(max(w*k/n, .05), w-.05)
        if a <= x <= b:
            flat(f, "roof", x-.05, x+.05, LINES[1], TOP, .05)
    f.box("steel", a, b, TOP-.2, TOP+.1, -.3, .1, (3, 5))
    if end is not None:                        # The rails of the long side turn the corner
        a, b = ((0, 2) if end == 0 else (w-2, w))
        for z in np.arange(LINES[1], CROWN+.1, 1.05):
            f.box("roof", a, b, z-.13, z+.13, 0, .35, (3 if end == 1 else 5,))


def side(f, far, rng, top=TOP):
    """The short walls in the corners and beside the glass walls."""
    w, n = f.length, max(1, round(f.length/1.3))
    flat(f, "white", 0, w, DEEP, LINES[1], 0)
    flat(f, "pale", 0, w, LINES[1], top, 0)
    bands(f, n, 1, far, rng, .15)
    flat(f, "glass", 0, w, DEEP, FOOT-1.2, .03)
    if not far:
        for k in range(n+1):
            x = min(max(w*k/n, .06), w-.06)
            flat(f, "steel", x-.06, x+.06, DEEP, top, .08)


def clear_wall(f, low, far):
    """The glass wall between the wings: clear panes in ten columns, and a white line at every fifth floor."""
    w, n = f.length, 14
    flat(f, "glass:clear", 0, w, low, CLEAR, 0)
    lines = [PORTAL + 5*FLOOR*k for k in range(6)]
    for z in lines:
        if z > low + .5:
            if far:
                flat(f, "white", 0, w, z-.45, z+.45, .3)
            else:
                f.box("white", 0, w, z-.4, z+.4, 0, .16, (3, 5))
                flat(f, "glass:blind", 0, w, z-1.9, z-.4, .03)
    # Two columns stand behind the glass.
    for x in (w/3, w*2/3):
        flat(f, "glass:blind", x-.35, x+.35, low, CLEAR, .25 if far else .05)
    if far:
        for z in np.arange(low+FLOOR, CLEAR-1, FLOOR):
            flat(f, "glass", 0, w, z-.35, z+.35, .28)
        return
    for k in range(n+1):
        x = min(max(w*k/n, .05), w-.05)
        flat(f, "steel", x-.05, x+.05, low, CLEAR, .09)
    for z in np.arange(low+FLOOR/2, CLEAR, FLOOR/2):
        flat(f, "roof", 0, w, z-.05, z+.05, .08)
    f.box("steel", 0, w, CLEAR-.2, CLEAR+.1, -.3, .12, (3, 5))


def round_post(m, x, y, lo, hi, r, sides, name="steel"):
    t = np.arange(sides)*2*np.pi/sides
    e, n = at(x, y)
    m.prism(name, [(e + r*np.cos(q), n + r*np.sin(q)) for q in t], lo, hi)


def entrance(m, f, far, rng):
    """The portal in dark stone on the south side, with louvres over three floors of glass, and the lobby below."""
    w = f.length
    inner = s.box(2, CANOPY-1, w-2, 34.4)
    if far:
        flat(f, "dark", 0, w, CANOPY, PORTAL, .9)
        flat(f, "glass", 2, w-2, CANOPY, 28, 1.2)
        f.box("dark", 0, w, PORTAL-.2, PORTAL, -.2, .9)
    else:
        f.relief("dark", s.box(0, CANOPY-1, w, PORTAL-.4).difference(inner), 0, .9)
        f.box("steel", 0, w, PORTAL-.4, PORTAL, -.1, 1.1, (3, 5))
        flat(f, "dark", 2, w-2, 28, 34.4, .1)
        for k in range(44):                    # Upright blades
            x = 2.25 + (w-4.5)*k/43
            f.box("steel", x-.06, x+.06, 28.1, 34.4, .1, .35, (0, 1, 4))
        for lo, hi in ((LINES[-2]+.1, LINES[-3]), (LINES[-3], 28)):
            flat(f, "white", 2, w-2, lo, hi, .06)
            flat(f, "glass", 2, w-2, lo, hi-1.3, .1)
            for c in range(13):
                if rng.random() < .3:
                    flat(f, "glass:blind", 2+(w-4)*(c+.05)/13, 2+(w-4)*(c+.95)/13, hi-1.3-rng.uniform(1, 3), hi-1.3, .12)
        flat(f, "glass", 2, w-2, CANOPY-1, LINES[-2]+.1, .1)
        for k in range(14):
            x = 2 + (w-4)*k/13
            f.box("steel", x-.05, x+.05, CANOPY-1, 28, .1, .2, (0, 1, 4))
    x0 = 22.7
    for k in (1, 2):
        round_post(m, x0 + w*k/3, BACK-1.1, DEEP, 34.4, .5, 6 if far else 14)
    # The lobby is one tall glass wall, set in dark stone.
    flat(f, "dark", 0, w, DEEP, CANOPY, 0)
    flat(f, "glass:clear", 2, w-2, STREET-.3, CANOPY-.9, .3 if far else .08)
    f.box("roof", 0, w, DEEP, STREET-.1, -.2, BACK+.2)
    if not far:
        for k in range(14):
            x = 2 + (w-4)*k/13
            f.box("dark", x-.07, x+.07, STREET-.3, CANOPY-.9, .08, .3, (0, 1, 4))
        f.box("steel", 2, w-2, STREET+3.1, STREET+3.35, .08, .4, (3, 5))
        for c in (w/2-5.4, w/2, w/2+5.4):      # Doors in steel frames that stand out
            f.box("steel", c-1.9, c+1.9, STREET+2.75, STREET+3.1, .08, 1.5)
            for q in (-1.9, 1.72):
                f.box("steel", c+q, c+q+.18, STREET-.3, STREET+2.75, .08, 1.5, (0, 1))
            flat(f, "glass:clear", c-1.72, c+1.72, STREET-.3, STREET+2.75, .9)
            f.box("dark", c-.06, c+.06, STREET-.3, STREET+2.75, .9, 1, (0, 1, 4))
    # The canopy, with a round edge to the street. The survey has its top at 22 m and its size.
    lo, hi, a, b = CANOPY-1, CANOPY, 24.4, 46.6
    edge = [(BACK, lo+.25), (-6.4, lo), (-7.2, lo+.12), (-7.6, lo+.5), (-7.2, lo+.88), (-6.4, hi), (BACK, hi+.1)]
    p = lambda x, q: np.array([at(x, q[0])[0], q[1], -at(x, q[0])[1]])
    for q, r in zip(edge, edge[1:]):
        name = "roof" if q[0] < -6.3 and r[0] < -6.3 else "dark"
        m.add(name, [[p(a, q), p(b, r), p(a, r)], [p(a, q), p(b, q), p(b, r)]])
    mid = (-3, (lo+hi)/2)
    for q, r in zip(edge, edge[1:]+edge[:1]):
        m.add("dark", [[p(a, mid), p(a, r), p(a, q)], [p(b, mid), p(b, q), p(b, r)]])


def top(m, ring, far):
    """The main roof lies below the edge, with plant in its northern half and two cranes for the window cleaners."""
    deck = CLEAR + .6
    sheet(m, "roof", ring, deck)
    for x0, x1, name in ((0, 2, "west"), (W-2, W, "east")):
        sheet(m, "roof", [(x0, 0), (x1, 0), (x1, L), (x0, L)], EDGE)
    # The inner edges: a dark grille behind the long sides, and the parapets.
    for p, q in (((W-2, 0), (W-2, L)), ((2, L), (2, 0))):
        f = front(m, p, q)
        flat(f, "dark", 0, f.length, EDGE-1, TOP, 0)
        if not far:
            for k in range(0, 68, 2):
                flat(f, "roof", k*f.length/67, (k+.8)*f.length/67, EDGE+.2, TOP-.2, .05)
    parapet = [((2, .4), (22.7, .4)), ((48.3, .4), (W-2, .4)), ((63.7, 73.5), (46.2, 73.5)), ((23.2, 73.5), (7, 73.5)),
               ((W-2.4, 0), (W-2.4, L)), ((2.4, L), (2.4, 0))]
    for p, q in parapet:                       # Seen from inside
        f = front(m, q, p)
        flat(f, "roof", 0, f.length, deck, TOP, 0)
    for (x0, x1), (y0, y1) in (((2, 2.4), (0, L)), ((W-2.4, W-2), (0, L)), ((2, 22.7), (0, .4)), ((48.3, W-2), (0, .4)),
                               ((46.2, 63.7), (73.5, 73.9)), ((7, 23.2), (73.5, 73.9))):
        sheet(m, "steel", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], TOP)
    block(m, "dark", 8, 62, 43, 62, deck, TOP-.2, "roof")
    for x0, x1, y0, y1 in ((9, 21, 25, 32), (9, 21, 10, 15), (49, 62, 12, 30), (26, 46, 30, 37)):
        block(m, "roof", x0, x1, y0, y1, deck, TOP-1)
    for y, turn in ((33, 1), (55, 1)):         # Photos 02 and 04 show the cranes at the eastern edge
        x = W-5
        block(m, "steel", x-1.2, x+1.2, y-1.2, y+1.2, deck, TOP+1.6)
        block(m, "roof", x-.9, x+.9, y+.4, y+2.8, TOP+1.2, TOP+4)
        block(m, "steel", x-.5, x+.5, y-8.5, y+.4, TOP+1.8, TOP+2.8)
        # The underside of the arm
        sheet(m, "steel", [(x-.5, y-8.5), (x+.5, y-8.5), (x+.5, y+.4), (x-.5, y+.4)], TOP+1.8, True)


def build(far):
    colours = {**MATERIALS, "glass": (0x4C6A73, 0, .08), "glass:clear": (0x4D7584, 0, .08)} if far else MATERIALS
    m, rng = Model(colours), np.random.default_rng(1)
    wings = iter((0, 1, None, None))
    for (p, _), (q, kind) in zip(WALLS, WALLS[1:]):
        f = front(m, p, q)
        if kind == "long":
            long_side(f, far, rng, p[0] == 0)
        elif kind == "wing":
            wing(f, far, rng, next(wings))
        elif kind == "side":
            side(f, far, rng, EDGE if p[1] == q[1] == L else TOP)
        elif kind == "south":
            clear_wall(f, PORTAL, far)
            entrance(m, f, far, rng)
        else:
            clear_wall(f, DEEP, far)
    top(m, [p for p, _ in WALLS[:-1]], far)
    m.save(Path(__file__).with_name("1-churchill-place-far.glb" if far else "1-churchill-place.glb"))


build(False)
build(True)
