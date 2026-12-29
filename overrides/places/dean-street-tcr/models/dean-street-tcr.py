"""The flats over the Dean Street entrance of Tottenham Court Road station, on the corner of Oxford Street: a grid of dark metal
with tall windows and golden panels, a folded parapet and a golden top that stands back.
This model needs the station model in the place tottenham-court-road-tube. Its entrance hall, called dean, fills most of the
ground floor, and the flats stand on its roof at 33.58 m. The hall is a plain rectangle and leaves out a strip of the plan along
Oxford Street and Great Chapel Street. The dark shop front of this model fills that strip, .03 m clear of the hall. The entrance
in Dean Street and the escalators are on the other side of the hall.
All heights are above the sea. OSM way/1208105511 gives the plan. The 1 m survey is older than the flats and shows only the hall
at 34 m, so the heights come from the photo of Dean Street: a camera fitted to the plan gives 51.9 m for the parapet. The
golden top, 54.6 m, is less certain, because it stands back by a depth that is a guess. The shop front to Oxford Street has the
columns and the openings of the photo, with plain dark panels.
The photo shows the front to Oxford Street and the first 15 m in Dean Street, with the first bays of the lower part.
Not in any photo, so guessed: the rest of Dean Street, the other two sides, which repeat the lower part, the shop front in Great Chapel
Street and the roof."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

MATERIALS = {"dark": (0x434851, .2, .5), "gold": (0xB5A673, .3, .5), "glass": (0x55656F, .4, .12), "roof": (0x8A8883, 0, .95), "panel": (0x202226, .2, .35)}
E0, N0, STREET = 529558, 181302, 26.1
p = lambda e, n: (529000 + e - E0, 181000 + n - N0)
NW, SW, SE, BEND2, BEND, NE = p(537.93, 321.02), p(552.74, 277.34), p(579.38, 285.92), p(568.5, 308.29), p(564.72, 316.06), p(561.78, 325.3)
PART = tuple(np.array(NW) + (np.array(SW)-NW)/np.linalg.norm(np.array(SW)-NW)*9.7)     # The tall part ends here in the west
BASE = 33.55
FOOT, LINTEL = 23.9, STREET+5.5                             # The foot of the shop front, and the top of its openings
# The hall of the station model: a corner, the way in from Dean Street, and the way to the south. It is 25 m deep and starts
# 18.12 m north of that corner.
HALL, INTO = np.array(p(570.2, 308.5)), np.array([-.94, -.342])/np.hypot(.94, .342)
ALONG = np.array([-INTO[1], INTO[0]])
CLEAR = .03
GRID, SECOND, THIRD = STREET+8.0, STREET+14.7, STREET+21.5  # The foot of the grid, and the lines over each pair of floors
TOP, CROWN = STREET+25.8, STREET+28.5                       # The parapet of the tall part and its golden top
LOW, STEP = STREET+20.9, STREET+25.6                        # The same for the lower part
BACK = 1.6

# What each opening holds, from left to right as seen from the street: g gold, w window, b balcony, with their widths
OXFORD = [(["g", "w", "w", "g", "w", "w", "w", "g", "w", "w"], THIRD, STREET+24.6), (["g", "wg", "w", "gw", "g", "wg", "w", "w", "wg"], SECOND, THIRD),
          (["Gw", "wG", "wG", "w", "w", "w", "gw", "w"], GRID, SECOND)]
DEAN = [(["w", "wG", "w", "wG", "bG"], THIRD, STREET+24.6), (["gw", "Gw", "wg", "bG"], SECOND, THIRD), (["gwg", "gW", "Bg"], GRID, SECOND)]
SHARE = {"w": 1, "W": 1.8, "g": .45, "G": .9, "b": 1, "B": 1.8}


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

def wall(m, a, b):
    """A wall from a to b with the outside on the right."""
    t = np.array(b)-a
    return Front(m, a, b, np.array(a) + t/2 + np.array([-t[1], t[0]]))


def row(w, cells, h0, h1, far):
    """One row of the grid. A row of two floors has a golden band between them."""
    L, n = w.width, len(cells)
    double = h1-h0 > 5
    foot, head = h0+.25, h1-.3
    holes = []
    for k, cell in enumerate(cells):
        a, b = L*k/n+.28, L*(k+1)/n-.28
        holes.append(s.box(a, foot, b, head))
        x, total = a, sum(SHARE[c] for c in cell)
        for c in cell:
            wide = (b-a)*SHARE[c]/total
            pane = s.box(x, foot, x+wide, head)
            if far:
                w.relief("gold" if c in "gG" else "glass", pane, 0, .02, "none")
            elif c in "gG":
                w.box("gold", x, x+wide, foot, head, -.36, -.12, (0, 1, 4))
                for j in range(1, round(wide/.45)):         # Seams between the panels
                    w.box("dark", x+j*wide/round(wide/.45)-.015, x+j*wide/round(wide/.45)+.015, foot, head, -.13, -.11, (0, 1, 3, 4, 5))
            else:
                w.relief("glass", pane, -.36, -.34 if c in "wW" else -.355, "none")
                for lo, hi in ((foot, (foot+head)/2-.3), ((foot+head)/2+.3, head)) if double else ((foot, head),):
                    if c in "wW":
                        w.box("dark", x, x+wide, lo+1.0, lo+1.08, -.34, -.26, (4,))
                        w.box("dark", x, x+.07, lo, hi, -.34, -.24, (0, 1, 4))
                        w.box("dark", x+wide-.07, x+wide, lo, hi, -.34, -.24, (0, 1, 4))
                    else:                                   # The railing of a balcony
                        w.box("dark", x, x+wide, lo+1.05, lo+1.12, -.2, -.12, (4,))
                        for u in np.arange(x+.12, x+wide, .3):
                            w.box("dark", u-.02, u+.02, lo, lo+1.05, -.18, -.14, (0, 1, 4))
            x += wide
        if double:
            mid = (foot+head)/2
            if far:
                w.relief("gold", s.box(a, mid-.3, b, mid+.3), 0, .04, "none")
            else:
                w.box("gold", a, b, mid-.3, mid+.3, -.36, -.08, (4,))
        if not far:
            w.box("dark", a-.06, b+.06, foot-.1, foot, -.1, .08, (4,))
    return holes


def folds(w, n, h0, h1):
    """The folded parapet: one low pyramid of metal over each window."""
    L = w.width
    for k in range(n):
        a, b = L*k/n, L*(k+1)/n
        q = [w.at(a, h0, 0), w.at(b, h0, 0), w.at(b, h1, 0), w.at(a, h1, 0)]
        tip = w.at((a+b)/2, h0+(h1-h0)*.35, .3)
        for u, v_ in zip(q, q[1:] + q[:1]):
            t = np.array([u, v_, tip])
            m = np.cross(t[1]-t[0], t[2]-t[0])
            w.m.add("dark", [t if m @ w.normal > 0 else t[::-1]])


def side(m, a, b, rows, top, far):
    """One wall: the plain band at its foot, the rows and the parapet."""
    w = wall(m, a, b)
    holes = [hole for cells, h0, h1 in rows for hole in row(w, cells, h0, h1, far)]
    if not far:
        w.relief("dark", s.box(0, BASE, w.width, top).difference(s.union_all(holes)), -.36, 0, "holes")
        folds(w, len(rows[0][0]), top-1.3, top)


def lower(width):
    """The rows of the lower part, about as wide as in the photo."""
    n, few = max(1, round(width/2.3)), max(1, round(width/3.3))
    pick = lambda names, k: [names[i % len(names)] for i in range(k)]
    return [(pick(["w", "gw", "b", "w", "wg"], n), SECOND+.9, STREET+19.4), (pick(["wg", "gw", "gwg", "wg"], few), GRID, SECOND)]


def crown(m, ring, inset, h0, h1, far, wave=.35):
    """The golden top, with an upper edge that goes up and down."""
    ring = shift(ring, inset)
    flat(m, "roof", s.Polygon(ring), h1-wave)
    for a, b in zip(ring, ring[1:] + ring[:1]):
        w = wall(m, a, b)
        n = max(1, round(w.width/2.6))
        x = np.linspace(0, w.width, n+1)
        h = [h1 if k % 2 == 0 else h1-wave for k in range(n+1)]
        shape = s.Polygon([(0, h0), (w.width, h0), *zip(x[::-1], h[::-1])])
        w.relief("gold", shape, -.3, 0)
        if h1-h0 > 3.5:
            for k in range(n):
                hole = s.box(x[k]+.6, h0+1.4, x[k+1]-.6, h1-1.0) if x[k+1]-x[k] > 1.8 and k % 2 == 0 else None
                if hole:
                    w.relief("glass", hole, 0, .03, "none")
        if not far:
            for u in np.arange(.65, w.width-.2, .65):
                w.box("dark", u-.012, u+.012, h0, h1-wave, 0, .012, (0, 1, 3, 4, 5))


def shops(m, far):
    """The strip of ground floor that the hall leaves out, with dark panels between columns."""
    hall = lambda x, y: tuple(HALL + INTO*x + ALONG*y)
    clear = s.Polygon([hall(-30, -18.12-CLEAR), hall(25+CLEAR, -18.12-CLEAR), hall(25+CLEAR, 60), hall(-30, 60)])
    whole = [NW, SW, SE, BEND2, BEND, NE]
    strip = s.Polygon(whole if far else shift(whole, [-.36, 0, 0, 0, 0, -.36])).difference(clear)
    strip = max(s.get_parts(strip), key=lambda q: q.area)
    m.prism("dark", list(strip.exterior.coords)[:-1], FOOT, BASE)
    for a, b in ((NE, NW), (NW, SW)):
        w = wall(m, a, b)
        L, n = w.width, round(w.width/6.1)
        holes = [s.box(L*k/n+1.15, FOOT, L*(k+1)/n-.85, LINTEL) for k in range(n)]
        if far:
            for hole in holes:
                w.relief("panel", hole, 0, .03, "none")
            continue
        w.relief("dark", s.box(0, FOOT, L, BASE).difference(s.union_all(holes)), -.36, 0)
        for hole in holes:
            x0, _, x1, y1 = hole.bounds
            w.relief("panel", hole, -.36, -.3, "none")
            w.box("dark", x0-.12, x0, FOOT, y1+.12, -.05, .12, (0, 4))
            w.box("dark", x1, x1+.12, FOOT, y1+.12, -.05, .12, (0, 4))
            w.box("dark", x0, x1, y1, y1+.12, -.05, .12, (3, 4, 5))
            for x in np.linspace(x0, x1, 4)[1:-1]:
                w.box("dark", x-.025, x+.025, FOOT, y1, -.3, -.27, (0, 1, 4))
        w.box("dark", 0, L, STREET+6.8, STREET+6.92, -.05, .1, (4,))


def build(far=False):
    m = Model(MATERIALS)
    tall, low = [NW, PART, BEND, NE], [PART, SW, SE, BEND2, BEND]
    gap = 0 if far else .36
    m.prism("dark", shift(tall, [-gap, 0, -gap, -gap]), BASE, TOP-.4, "roof")
    m.prism("dark", shift(low, [-gap, -gap, -gap, -gap, 0]), BASE, LOW-.4, "roof")
    flat(m, "dark", s.Polygon(tall), BASE, True)
    flat(m, "dark", s.Polygon(low), BASE, True)
    shops(m, far)
    side(m, NE, NW, OXFORD, TOP, far)
    side(m, BEND, NE, DEAN, TOP, far)
    side(m, NW, PART, [(cells[::-1], h0, h1) for cells, h0, h1 in DEAN], TOP, far)
    for a, b in ((SE, BEND2), (BEND2, BEND), (PART, SW), (SW, SE)):
        side(m, a, b, lower(np.linalg.norm(np.array(b)-a)), LOW, far)
    # A rim behind the parapets
    for a, b, top in ((NE, NW, TOP), (BEND, NE, TOP), (NW, PART, TOP), (SE, BEND2, LOW), (BEND2, BEND, LOW), (PART, SW, LOW), (SW, SE, LOW)):
        w = wall(m, a, b)
        w.box("dark", 0, w.width, top-.5, top, -.4, -.02 if not far else 0, (0,))
    crown(m, tall, [-BACK, -.1, -BACK, -BACK], TOP-.45, CROWN, far)
    crown(m, low, [-BACK, -BACK, -BACK, -BACK, -.1], LOW-.45, STEP, far)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "dean-street-tcr.glb")
    build(True).save(here / "dean-street-tcr-far.glb")
