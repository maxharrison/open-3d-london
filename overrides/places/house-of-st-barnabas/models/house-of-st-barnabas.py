"""The House of St Barnabas on the corner of Greek Street and Soho Square: a plain town house of dark brick from 1746, with white
windows, a band of red tiles round the corner, a mansard of slate and a white doorway between two obelisks.

OSM way/279171125 gives the plan and the 1 m survey the roofs. A camera fitted to a photo of the corner gives the windows, the bands and the
chimney, within about .4 m. The lettering on the tiles is left out. NOTES.md says what is guessed. The ground is 25.1 m above the sea."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

BRICK, DARK, WHITE = "brick", "brick:dark", "stone"
MATERIALS = {BRICK: (0x7C6E60, 0, .9), DARK: (0x5F5147, 0, .9), WHITE: (0xD6D4CC, 0, .75), "glass": (0x343B42, .15, .2), "tile": (0x84463A, 0, .6),
             "slate": (0x5D6064, 0, .85), "iron": (0x25282A, .1, .6), "door": (0x1E2021, 0, .4)}
FOOT = -3
O = np.array([529750-529760, 181200-181215])
at = lambda *q: np.array(q, float)+O
K, S, N = at(2.93, 18.28), at(10.3, 2.96), at(15.05, 23.81)     # the corner, the south end and the end in Soho Square
OUTLINE = s.Polygon([at(*q) for q in ((15.05, 23.81), (17.75, 18.22), (23.89, 21.11), (25.81, 17.06), (23.52, 15.99), (25.26, 12.31), (29.39, 14.26), (27.63, 17.99),
                                      (37.12, 22.45), (38.59, 19.4), (30.24, 15.73), (35.35, 3.26), (31.84, 1.72), (31.06, 2.77), (25.54, .45), (23.65, 3.95), (21.92, 7.92),
                                      (10.3, 2.96), (2.93, 18.28))])
ALONG = (S-K)/np.linalg.norm(S-K)                       # u counts along Greek Street from the corner, d goes into the house
IN = np.array([-ALONG[1], ALONG[0]])
SIZE = 17.0
TOP = 13.0                                              # the top of the brick
EDGE, RIDGE, VALLEY = 15.6, 17.0, 15.3                  # the heights of the roof
GROUND, FIRST, SECOND = (.85, 2.95), (4.95, 7.2), (9.2, 11.6)


def place(*q):
    """A polygon from (u, d) points."""
    return s.Polygon([K+ALONG*u+IN*d for u, d in q])


def face(m, name, *q):
    """A flat face through (u, d, height) points that looks up."""
    p = [np.array([*(K+ALONG*u+IN*d), h]) for u, d, h in q]
    p = [np.array([x, h, -y]) for x, y, h in p]
    t = np.array([[p[0], p[k], p[k+1]] for k in range(1, len(p)-1)])
    n = np.cross(t[:, 1]-t[:, 0], t[:, 2]-t[:, 0])
    m.add(name, np.where((n[:, 1] >= 0)[:, None, None], t, t[:, ::-1]))


def solid(m, name, shape, lo, hi, top="slate"):
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > .05:
            m.prism(name, list(part.exterior.coords)[:-1], lo, hi, top)


def front(m, a, b, windows, blind, doors, balconies, far):
    """A street front. windows and blind list (middle, bottom, top)."""
    f = Front(m, a, b, (S+N)/2)
    w = f.width
    holes = [s.box(c-.63, lo, c+.63, hi) for c, lo, hi in windows]
    niches = [s.box(c-.6, lo, c+.6, hi) for c, lo, hi in blind]
    doors = [s.box(c-.55, 0, c+.55, 2.95) for c in doors]
    parts = ((DARK, s.box(0, FOOT, w, 4.6)), (BRICK, s.box(0, 4.6, w, TOP)))
    if far:
        for name, shape in parts:
            f.relief(name, shape, 0, 0, "none")
        for q in holes:
            f.relief(WHITE, q.buffer(.05, join_style="mitre"), .03, .03, "none")
            f.relief("glass", q.buffer(-.1, join_style="mitre"), .05, .05, "none")
        for q in doors:
            f.relief(WHITE, s.box(q.bounds[0]-.5, 0, q.bounds[2]+.5, 3.4), .04, .04, "none")
            f.relief("door", q, .06, .06, "none")
        f.relief("tile", s.box(0, 8, w, 8.9), .03, .03, "none")
    else:
        cut = s.union_all([*holes, *niches, *doors])
        for name, shape in parts:
            f.relief(name, shape.difference(cut), 0, 0, "none")
        for q in holes:
            f.reveal(WHITE, q, -.12)
            f.window(q, -.12, 3, 4, .035, .07, wood=WHITE)
            x0, y0, x1, _ = q.bounds
            f.box(WHITE, x0-.1, x1+.1, y0-.14, y0, -.05, .1, (4,))
        for q in niches:
            name = DARK if q.bounds[3] < 4.6 else BRICK
            f.reveal(name, q, -.14)
            f.relief(name, q, -.14, -.14, "none")
            if q.bounds[1] > 9:
                f.box(WHITE, q.bounds[0]-.1, q.bounds[2]+.1, q.bounds[1]-.14, q.bounds[1], -.13, .08, (4,))
        f.box("tile", 0, w, 8.0, 8.9, 0, .05, (0, 1, 4))
        for h in (7.86, 8.9, 3.3, 12.35):               # courses of brick that stand out
            f.box(DARK if h < 4 else BRICK, 0, w, h, h+.14, 0, .09, (4,))
        for c in balconies:                             # low white rails before the tall windows
            f.railing(WHITE, c-.7, c+.7, 9.2, 10.15, .28, .17)
            f.box(WHITE, c-.7, c+.7, 9.08, 9.2, 0, .32, (4,))
            for x in (c-.7, c+.7):
                f.box(WHITE, x-.02, x+.02, 10.05, 10.12, 0, .3, (4,))
    f.box(WHITE, 0, w, 4.5, 4.74, 0, .1, (4,))
    f.box(WHITE, 0, w, TOP-.28, TOP+.05, -.4, .2)
    return f


def doorway(m, f, c):
    """The white doorway in Greek Street with a hood on brackets, two steps and two obelisks."""
    q = s.box(c-.55, 0, c+.55, 2.95)
    f.reveal(WHITE, q, -.3)
    f.relief("door", s.box(c-.55, .3, c+.55, 2.4), -.3, -.3, "none")
    f.relief("glass", s.box(c-.55, 2.4, c+.55, 2.95), -.3, -.3, "none")
    f.box(WHITE, c-.55, c+.55, 2.36, 2.44, -.3, -.2, (4,))
    for y in (.45, 1.1, 1.75):
        for j in (-1, 1):
            f.box("iron", c+j*.27-.18, c+j*.27+.18, y, y+.5, -.3, -.27, (4,))
    for j in (-1, 1):
        f.box(WHITE, c+j*.8-.25, c+j*.8+.25, 0, 3.0, 0, .16, (0, 4))
        f.box(WHITE, c+j*.8-.14, c+j*.8+.14, 2.75, 3.25, .1, .6, (4,))
        # The obelisks stand on the line of the railings
        x = c+j*1.3
        f.box(WHITE, x-.24, x+.24, FOOT, .55, .85, 1.33, (0,))
        lo, hi = [(-.17, .92), (.17, .92), (.17, 1.26), (-.17, 1.26)], [(-.1, .99), (.1, .99), (.1, 1.19), (-.1, 1.19)]
        m.hexa(WHITE, [*(f.at(x+a, .55, d) for a, d in lo), *(f.at(x+a, 2.7, d) for a, d in hi)])
        f.lathe(WHITE, x, 1.09, [(.14, 2.7), (.12, 2.82), (.02, 2.95)], 6)
    f.box(WHITE, c-1.15, c+1.15, 3.0, 3.25, 0, .3, (4,))
    f.cornice(WHITE, c-1.3, c+1.3, 3.25, 3.55, .75)
    f.box(WHITE, c-1.05, c+1.05, FOOT, .15, 0, 1.3, (0, 4))     # two low steps
    f.box(WHITE, c-.8, c+.8, .15, .3, -.3, .75, (0, 4))


def rails(f, gaps):
    """Iron railings on a white kerb, 1.1 m before the wall."""
    cuts = [0, *sorted(q for g in gaps for q in g), f.width]
    for a, b in zip(cuts[::2], cuts[1::2]):
        f.box(WHITE, a, b, FOOT, .28, .98, 1.2, (0,))
        f.railing("iron", a, b, .28, 1.35, 1.09, .16)


def roof(m, far):
    """Two ranges along the streets that meet in a hip on the corner, and a higher one at the back."""
    e = .3
    end = 13.2                                          # the range in Soho Square ends at the next house
    for k in (0, 1):
        q = (lambda a, b, h: (a, b, h)) if k == 0 else (lambda a, b, h: (b, a, h))
        far_end = SIZE if k == 0 else end
        face(m, "slate", q(e, e, TOP), q(far_end, e, TOP), q(far_end, 1.1, EDGE), q(1.1, 1.1, EDGE))
        face(m, "slate", q(1.1, 1.1, EDGE), q(far_end, 1.1, EDGE), q(far_end, 4.5, RIDGE), q(4.5, 4.5, RIDGE))
        face(m, "slate", q(4.5, 4.5, RIDGE), q(far_end, 4.5, RIDGE), q(far_end, 8.5, VALLEY), q(8.5, 8.5, VALLEY))
    for u, v in ((SIZE-.02, 0), (end, 1)):  # the brick walls to the next houses
        pts = [(.1, TOP-.5), (.1, TOP+.3), (1.0, EDGE+.35), (4.5, RIDGE+.35), (8.6, VALLEY+.35), (8.6, TOP-.5)]
        a, b = (K+ALONG*u, K+ALONG*u+IN) if v == 0 else (K+IN*u, K+IN*u+ALONG)
        g = Front(m, a, b, K+ALONG*8+IN*8)
        g.relief(BRICK, s.Polygon(pts), -.3, 0)
        back = Front(m, a-(ALONG if v == 0 else IN)*.3, b-(ALONG if v == 0 else IN)*.3, a+(ALONG if v == 0 else IN)*9)
        back.relief(BRICK, s.Polygon(pts), 0, 0, "none")
    # The range at the back, with its ridge 14.3 m behind Greek Street
    lo, top = 15.3, 17.9
    face(m, "slate", (6, 10.4, lo), (17.4, 10.4, lo), (17.4, 14.3, top), (9, 14.3, top))
    face(m, "slate", (6, 17.5, 16.0), (17.4, 17.5, 16.0), (17.4, 14.3, top), (9, 14.3, top))
    face(m, "slate", (6, 10.4, lo), (6, 17.5, 16.0), (9, 14.3, top))
    g = Front(m, K+ALONG*17.4, K+ALONG*17.4+IN, K+IN*5)
    g.relief(BRICK, s.Polygon([(10.4, 15), (17.5, 15), (17.5, 16), (14.3, top), (10.4, lo)]), 0, 0, "none")
    g = Front(m, K+IN*17.5, K+IN*17.5+ALONG, K)
    g.relief(BRICK, s.box(6, 14, 17.4, 16), 0, 0, "none")
    # The chimneys: the broad one over Greek Street, one between the houses and one at the back
    for u0, u1, d0, d1, h in ((3.2, 6.3, .15, 1.45, 16.3), (15.6, 16.9, 3.2, 5.2, 18.2), (4.2, 6.2, 12.0, 13.1, 18.3)):
        solid(m, BRICK, place((u0, d0), (u1, d0), (u1, d1), (u0, d1)), TOP-.5, h-.25, BRICK)
        solid(m, BRICK, place((u0-.08, d0-.08), (u1+.08, d0-.08), (u1+.08, d1+.08), (u0-.08, d1+.08)), h-.3, h, BRICK)
        if far:
            continue
        long = u1-u0 > d1-d0
        n = 5
        for k in range(n):
            t = (k+.5)/n
            u, d = (u0+(u1-u0)*t, (d0+d1)/2) if long else ((u0+u1)/2, d0+(d1-d0)*t)
            solid(m, WHITE, place((u-.11, d-.11), (u+.11, d-.11), (u+.11, d+.11), (u-.11, d+.11)), h, h+.65, "iron")


def dormers(m, f, middles, far):
    for c in middles:
        f.box("slate", c-.72, c+.72, TOP, 14.45, -1.15, -.4, (0, 4))
        f.box(WHITE, c-.8, c+.8, 14.42, 14.55, -1.2, -.25)
        f.relief(WHITE, s.box(c-.66, TOP+.1, c+.66, 14.42), -.38, -.38, "none")
        if far:
            f.relief("glass", s.box(c-.52, 13.25, c+.52, 14.32), -.35, -.35, "none")
        else:
            f.window(s.box(c-.58, 13.2, c+.58, 14.36), -.36, 4, 2, .035, .06, wood=WHITE)


def back(m, far):
    """The body behind the fronts, and the low wings in the yard."""
    t = .04 if far else .34
    house = OUTLINE.intersection(place((-1, t), (6.35, t), (17.62, t), (17.62, 17.5), (11, 17.5), (11, 20.2), (6, 20.2), (6, 13.4), (-1, 13.4)))
    way = (N-K)/np.linalg.norm(N-K)                     # Soho Square is not quite square to Greek Street
    side = np.array([way[1], -way[0]])
    house = house.intersection(s.Polygon([K+side*t-way, N+side*t+way*16, N+side*30+way*16, K+side*30-way]))
    solid(m, BRICK, house, FOOT, TOP)
    solid(m, BRICK, house.intersection(place((6.2, 8.4), (17.62, 8.4), (17.62, 17.45), (11, 17.45), (11, 20.2), (6.2, 20.2))), TOP-.1, VALLEY-.05)
    rest = OUTLINE.difference(house.buffer(.36)).intersection(place((6, 12.7), (40, 12.7), (40, 40), (6, 40)))
    tall = rest.intersection(place((14.6, 17.4), (30, 17.4), (30, 24), (14.6, 24)))
    solid(m, BRICK, tall, FOOT, 7.95)
    solid(m, BRICK, rest.difference(tall.buffer(.005)), FOOT, 4.0)
    if far:
        return
    f = Front(m, K+ALONG*17.6+IN*17.5, K+ALONG*11+IN*17.5, K)
    for c in (1.7, 4.8):
        for lo, hi in (GROUND, FIRST, SECOND):
            f.relief(WHITE, s.box(c-.72, lo-.1, c+.72, hi+.08), .02, .02, "none")
            f.window(s.box(c-.63, lo, c+.63, hi), .03, 3, 4, .035, .07, wood=WHITE)


def build(far=False):
    m = Model(MATERIALS)
    greek = (1.8, 5.05, 8.4, 11.75, 15.2)
    windows = [(greek[0], *GROUND), (greek[0], *FIRST)] + [(c, *h) for c in greek[2:] for h in (GROUND, FIRST, SECOND) if (c, h) != (greek[3], GROUND)]
    blind = [(greek[0], *SECOND)] + [(greek[1], *h) for h in (GROUND, FIRST, SECOND)]
    f = front(m, K, S, windows, blind, [greek[3]], [], far)
    dormers(m, f, greek[2:], far)
    square = (1.8, 4.7, 7.85, 10.85)
    g = front(m, N, K, [(c, *h) for c in square for h in (GROUND, FIRST, SECOND)], [], [], square, far)
    dormers(m, g, square[1:], far)
    if not far:
        doorway(m, f, greek[3])
        rails(f, [(greek[3]-1.55, greek[3]+1.55)])
        rails(g, [])
        for h, k in ((f, 0), (g, g.width)):             # the corner of the railings
            h.box(WHITE, k-1.2 if k == 0 else k, k if k == 0 else k+1.2, FOOT, .28, .98, 1.2, (0,))
            h.railing("iron", k-1.1 if k == 0 else k, k if k == 0 else k+1.1, .28, 1.35, 1.09, .16)
        for h, k in ((f, f.width-.1), (g, .1)):         # and their ends at the next houses
            h.box("iron", k-.03, k+.03, FOOT, 1.35, 0, 1.1, (0,))
    for a, way in ((S, IN), (N, ALONG)):                # the ends of the fronts
        e = Front(m, a, a+way*.4, K)
        e.relief(BRICK, s.box(0, FOOT, .4, TOP), 0, 0, "none")
    roof(m, far)
    back(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "house-of-st-barnabas.glb")
    build(True).save(here / "house-of-st-barnabas-far.glb")
