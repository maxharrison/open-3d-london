"""The Sanderson Hotel in Berners Street, built in 1958 as the showroom of the Sanderson wallpaper firm by Slater and Uren: five floors of a
curtain wall in aluminium with grey and blue panels, which hang over a ground floor of glass between dark piers.

OSM way/651645079 gives the plan and the 1 m survey all roofs. s runs along the front from its south end, d goes into the building. A photo from
the north end gives the floors, the count of 51 bays and the stone pier. Two frontal photos give the panels, the canopy and the entrance.
NOTES.md says what is guessed. The ground is 27.6 m above the sea."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

METAL, WHITE = "metal", "white"
MATERIALS = {METAL: (0xB4B9BC, .4, .45), "glass": (0x4B5A64, .15, .15), "teal": (0x2C8496, .05, .3), "panel": (0x73808A, .05, .4), "iron": (0x2B2E31, .1, .5),
             "stone": (0xB9B1A4, 0, .9), WHITE: (0xD8D8D3, 0, .6), "hedge": (0x5A6B45, 0, 1)}
FOOT = -3
O = np.array([529300-529340, 181440-181490])
at = lambda *q: np.array(q, float)+O
OUTLINE = s.Polygon([at(*q) for q in ((19.8, 72), (21.7, 67.3), (33.8, 72.3), (31.6, 77.5), (44.1, 82.7), (71.3, 18.1), (58.3, 12.7), (52.3, 10.2), (45.2, 7.2), (43.2, 12), (41, 11.1),
                                      (35.2, 24.7), (33.1, 23.8), (25.7, 41.5), (20.8, 53), (11.2, 48.9), (4.2, 65.5))])
SOUTH, NORTH = at(71.33, 18.12), at(44.14, 82.74)
SIZE = np.linalg.norm(NORTH-SOUTH)
ALONG = (NORTH-SOUTH)/SIZE
IN = np.array([-ALONG[1], ALONG[0]])
PIER, BAYS = 1.9, 51                                    # the stone pier at the north end, and the bays beside it
BAY = (SIZE-PIER)/BAYS
LOW, BAND, STOREY, TOP = 3.1, 3.95, 3.55, 22.9          # the white band over the ground floor, a floor, and the edge of the roof
ENTRANCE = 25.5                                         # the middle of the entrance and its canopy


def place(s0, s1, d0, d1):
    return s.Polygon([SOUTH+ALONG*u+IN*d for u, d in ((s0, d0), (s1, d0), (s1, d1), (s0, d1))])


def solid(m, name, shape, lo, hi, top=None, under=False):
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon" or part.area < .03:
            continue
        m.prism(name, list(part.exterior.coords)[:-1], lo, hi, top)
        if under:
            for t in s.get_parts(s.constrained_delaunay_triangles(part)):
                c = [(q[0], lo, -q[1]) for q in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
                m.add(name, [c[::-1]])


def curtain(m, f, far):
    """The curtain wall: a row of panels and a row of windows on each floor, between upright fins of aluminium."""
    w = SIZE-PIER
    for k in range(5):
        lo = BAND+STOREY*k
        hi = lo+STOREY if k < 4 else TOP-.5
        f.relief(("teal", "iron", "panel", "panel", "panel")[k], s.box(0, lo, w, lo+1.1), 0, 0, "none")
        f.relief("glass", s.box(0, lo+1.1, w, hi), 0, 0, "none")
        if far:
            f.box(METAL, 0, w, lo+1.05, lo+1.2, 0, .06, (3, 4, 5))
            continue
        for h, t in ((lo, .05), (lo+1.1, .06), (lo+2.35, .045), (hi-.06, .05)):
            f.box(METAL, 0, w, h, h+t, 0, .07, (3, 4, 5))
    for k in range(0, BAYS+1, 3 if far else 1):
        x = BAY*k
        f.box(METAL, max(x-.07, 0), x+.07, BAND, TOP-.5, 0, .24, (0, 1, 4))
    f.box("stone", w, SIZE, LOW, TOP, -.4, .2, (0, 4))       # the pier, with one thin slot on each floor
    if not far:
        for k in range(5):
            f.relief("iron", s.box(w+.55, BAND+STOREY*k+2.75, w+1.35, BAND+STOREY*k+2.87), .21, .21, "none")
    f.box(WHITE, 0, SIZE, LOW, BAND, -.3, .55, ())
    f.box(METAL, 0, SIZE, TOP-.5, TOP, -.4, .42, ())


def ground(m, f, far):
    """Glass 1.6 m behind the front, dark piers before it, and the entrance under its canopy."""
    f.relief("glass", s.box(0, FOOT, SIZE-1.9, LOW), -1.6, -1.6, "none")
    f.relief("stone", s.box(SIZE-1.9, FOOT, SIZE, LOW), -1.6, -1.6, "none")
    for k in range(9):
        c = 64.3-7.1*k
        f.box("iron", c-.5, c+.5, FOOT, LOW, -1.6, -.6, (0, 1, 4))
    for x0, x1 in ((0, .35), (SIZE-.35, SIZE)):         # the walls at both ends
        f.box("stone", x0, x1, FOOT, LOW, -1.6, 0, (0, 1, 4))
    if not far:
        f.box("iron", 0, SIZE-1.9, FOOT, .12, -1.6, -1.52, (0, 4))
        for k in range(9):
            for j in (1, 2):
                x = 64.3-7.1*k+7.1*j/3
                if x < SIZE-2 and abs(x-ENTRANCE) > 3:
                    f.box("iron", x-.025, x+.025, .12, LOW, -1.6, -1.52, (0, 1, 4))
        a, b = ENTRANCE-2.9, ENTRANCE+2.9               # the glass doors in a frame
        for x in np.linspace(a, b, 7):
            f.box(METAL, x-.03, x+.03, .3, 2.6, -1.6, -1.5, (0, 1, 4))
        for h in (2.55, 2.95):
            f.box(METAL, a, b, h, h+.07, -1.6, -1.5, (3, 4, 5))
        f.relief("iron", s.box(SIZE-1.2, -.2, SIZE-.45, 2.2), -1.58, -1.58, "none")
    for lo, hi, d, e in ((FOOT, .15, 1.0, 4.9), (.15, .3, .55, 4.5)):       # two low steps
        f.box("stone", ENTRANCE-e, ENTRANCE+e, lo, hi, -1.6, d, (0, 4))
    f.box(METAL, ENTRANCE-4, ENTRANCE+4, 2.95, 3.5, .3, 3.6, ())
    if not far:
        f.box(WHITE, ENTRANCE-3.9, ENTRANCE+3.9, 2.9, 2.96, .3, 3.5, (1,))


def roof(m, f, far):
    """The roof terrace: a rail of glass, a white frame and plants, before a set back floor."""
    f.box("glass", 0, SIZE, TOP, TOP+1.05, -.32, -.28, (0,))
    f.box(METAL, 0, SIZE, TOP+1.05, TOP+1.1, -.34, -.26, (0,))
    f.box(WHITE, 0, SIZE, 25.3, 25.55, -.7, -.45, ())
    n = 10
    for k in range(n+1):
        x = min(max(SIZE*k/n, .12), SIZE-.12)
        f.box(WHITE, x-.09, x+.09, 23.3, 25.3, -.66, -.49, (0, 1))
        if not far:
            f.box(WHITE, x-.07, x+.07, 25.35, 25.5, -7.5, -.7, (2, 4))
    if not far:
        for k in range(17):                             # shrubs in boxes along the rail
            x = 2+3.55*k
            h = .5+.35*((k*7) % 5)/4
            f.box("hedge", x, x+2.1, 23.3, TOP+1.1+h, -1.2, -.42, (0,))


def body(m, far):
    slab = place(-1, SIZE+1, .03, 14.4).intersection(OUTLINE)
    solid(m, "stone", slab.difference(place(-1, SIZE+1, 0, 1.65)), FOOT, LOW+.1)
    solid(m, "stone", slab, LOW, 23.35, "panel", True)
    solid(m, "stone", place(.5, SIZE-.5, 7.5, 14.2).intersection(OUTLINE), 23, 25.0, "panel")
    solid(m, "stone", place(65.5, 72, 8, 14.4).intersection(OUTLINE), 23, 26.9, "panel")
    solid(m, "stone", place(-1, 4, 9.5, 14.4).intersection(OUTLINE), 23, 26.9, "panel")
    rest = OUTLINE.difference(slab.buffer(.005, join_style="mitre"))
    parts = ((place(20.3, 34.6, 14.4, 36), 33.2), (place(53.6, 75, 14.4, 60), 17.3), (place(-5, 20.3, 14.4, 40), 11.5), (place(37, 53.6, 17.2, 27.5), 3.2), (place(34.6, 53.6, 14.4, 60), 11.2))
    done = s.Polygon()
    for q, h in parts:
        q = rest.intersection(q).difference(done.buffer(.005, join_style="mitre"))
        solid(m, "stone", q, FOOT, h, "panel")
        done = done.union(q)
    solid(m, "stone", rest.difference(done.buffer(.005, join_style="mitre")), FOOT, 11, "panel")
    # Rows of windows in the high block at the back
    for a, b in ((SOUTH+ALONG*20.3+IN*14.4, SOUTH+ALONG*20.3+IN*35), (SOUTH+ALONG*34.6+IN*14.4, SOUTH+ALONG*34.6+IN*35)):
        f = Front(m, a, b, SOUTH+ALONG*27+IN*24)
        for h in np.arange(13, 32, 3.4):
            f.relief("glass", s.box(2, h, 18, h+1.5), .03, .03, "none")
    f = Front(m, SOUTH+IN*0, SOUTH+IN*14.4, SOUTH+ALONG*30+IN*6)
    f.relief("stone", s.box(0, LOW, 14.4, 23.3), 0, .01, "none")


def build(far=False):
    m = Model(MATERIALS)
    f = Front(m, SOUTH, NORTH, SOUTH+ALONG*30+IN*10)
    curtain(m, f, far)
    ground(m, f, far)
    roof(m, f, far)
    body(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "sanderson-hotel.glb")
    build(True).save(here / "sanderson-hotel-far.glb")
