"""Heron Tower, 110 Bishopsgate. Blocks that step up by 12.5 m, or three floors, towards the south west.
OSM way/96937598 and its parts, from E533254 N181448, give the plan and the tops of the screens from 152.5 to 202.5 m.
The 1 m survey finds every roof 3.7 m below its screen. A camera fitted to photo 08 finds the steps within 3 pixels and
gives the steel of the north side. Photos 06 and 07 give the west side, 04 the east side, 03 and 07 the lines of
the south side, three to a floor. x runs along the north side and y along the west side, 26.15 degrees off the grid."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

MATERIALS = {"glass": (0x7B93A8, .5, .1), "glass:dark": (0x33424F, .5, .1), "glass:solar": (0xC3CBD0, .7, .12),
             "glass:green": (0x86A6A7, .5, .1), "steel": (0xE4E7E9, .25, .36), "panel": (0xA9AFB5, .3, .4),
             "line": (0x434A51, .3, .5), "roof": (0x7B7F83, .1, .7)}
MODULE, FLOOR, LINE = 12.5, 12.5/3, 12.5/9
BASE, FOOT, DROP = 2.5, -3, 3.7                # Where the count of the beams starts, the foot, and roof to screen
LOBBY = BASE + MODULE                          # The lowest beam. No photo shows the lobby, so its tall glass is a guess.
NW, MAIN, EAST, MID, SOUTH, LIFTS, CORNER = 152.5, 165, 177.5, 190, 180, 202.5, 205.5


class Side(Front):
    """A wall from a to b, with the building on the left hand."""
    def __init__(self, m, a, b, far, deep=0):
        a, b = np.array(a, float), np.array(b, float)
        left = np.array([a[1]-b[1], b[0]-a[0]]) / np.linalg.norm(b-a)
        super().__init__(m, a + left*deep, b + left*deep, (a+b)/2 + left*(deep+1))
        self.far = far

    def flat(self, name, x0, x1, lo, hi, d):
        if x1-x0 > .01 and hi-lo > .01:
            self.relief(name, s.box(x0, lo, x1, hi), d, d, "none")

    def bar(self, name, x0, x1, lo, hi, d0, d1, upright=False):
        """A bar without its back and its ends, or only its face from afar."""
        if self.far:
            self.flat(name, x0, x1, lo, hi, d1)
        else:
            self.box(name, x0, x1, lo, hi, d0, d1, (0, 1, 4) if upright else (3, 4, 5))

    def screen(self, top, trim="steel"):
        """The back and the edge of the screen above the roof."""
        w = self.length
        t = .3
        self.flat("line" if trim == "line" else "panel", 0, w, top-.01, top, 0)
        v = np.array([self.at(0, top-DROP, -t), self.at(w, top-DROP, -t), self.at(w, top, -t), self.at(0, top, -t)])
        v = v if self.flip else v[::-1]
        self.m.add("panel", [v[[0, 1, 2]], v[[0, 2, 3]]])
        c = np.array([self.at(0, top, 0), self.at(w, top, 0), self.at(w, top, -t), self.at(0, top, -t)])
        up = np.cross(c[1]-c[0], c[2]-c[0])[1] > 0
        c = c if up else c[::-1]
        self.m.add(trim, [c[[0, 1, 2]], c[[0, 2, 3]]])


def beams(lo, hi):
    """The tops of the beams between two heights."""
    return [BASE + MODULE*k for k in range(1, 20) if lo + .1 < BASE + MODULE*k < hi + .1]


def levels(lo, hi, step, start=BASE):
    k = np.arange(-9, 200)*step + start
    return k[(k > lo + .05) & (k < hi - .05)]


def curtain(f, lo, hi, rng, column):
    """The west and the east side: bays of 3 m, a pale band every third floor and one tall steel column."""
    w = f.length
    c0, c1 = column
    f.flat("glass", 0, w, FOOT, hi, -.12)
    edges = [.35, c0, c1, w-.35]
    for a, b in ((edges[0], edges[1]), (edges[2], edges[3])):
        n = max(1, round((b-a)/3))
        if b-a < .5:
            continue
        if not f.far:
            for z in [LOBBY, *levels(LOBBY, hi, FLOOR)]:
                # Windows below the ceiling, in pairs. Some are darker.
                f.flat("panel", a, b, z, z+.16, -.09)
                for k in range(n):
                    x, y = a + (b-a)*k/n, a + (b-a)*(k+1)/n
                    for p, q in ((x+.3, (x+y)/2-.08), ((x+y)/2+.08, y-.3)):
                        if rng.random() < .55:
                            f.flat("glass:dark", p, q, z+1.25, min(z+3.75, hi-.3), -.09)
        for k in range(1, n):
            x = a + (b-a)*k/n
            f.bar("panel", x-.07, x+.07, FOOT, hi, -.12, .0, True) if not f.far else None
        if not f.far:
            f.flat("line", a, b, 4.5, 4.75, -.06)
    for z in beams(FOOT, hi):
        f.bar("steel", .35, w-.35, z-.95, z, -.12, .03)
        if not f.far:
            f.flat("line", .35, w-.35, z-1.25, z-.95, -.08)
    for a, b in ((0, .35), (w-.35, w)):
        f.bar("steel", a, b, FOOT, hi, -.12, .05, True)
    f.bar("steel", c0, c1, FOOT, hi, -.12, .4 if not f.far else .05, True)
    if not f.far and c1-c0 > 2:                # A dark groove runs down the wide column
        x = (c0+c1)/2 + .35
        for z in beams(FOOT, hi):
            f.flat("line", x-.13, x+.13, max(1, z-MODULE+.7), z-.7, .42)
    f.screen(hi)


def lined(f, name, lo, hi, bay=3.4):
    """The south side and the lifts: smooth panels with a thin dark ledge three times on every floor."""
    w = f.length
    f.flat(name, 0, w, lo, hi, 0)
    if not f.far:
        n = max(1, round(w/bay))
        for z in levels(lo, hi, LINE):
            if w > 2.2:
                f.box("line", -.1, w+.1, z-.05, z+.05, 0, .14, (3, 4, 5))
            else:
                f.flat("line", 0, w, z-.05, z+.05, .03)
        for k in range(1, n):
            f.flat("line", w*k/n-.05, w*k/n+.05, lo, hi, .03)
    f.screen(hi, "line")


def braced(f, lo, hi, rise, rng, back):
    """A steel frame in front of the glass: two columns, a beam every third floor, and one diagonal in each field.
    rise is 1 when the diagonals go up along the wall and -1 when they go down."""
    w, col, deep = f.length, 1.65, -.95
    tops = beams(lo, hi)
    inner = (col, w-col)
    # The glass, a pale panel at every floor and thin bars. It lies behind the frame.
    f.flat("glass:dark", 0, w, lo, hi, back)
    if back < -1:
        for z in tops[lo < 0:]:
            for k in range(3):
                h = z - MODULE + FLOOR*(k+1)
                if h-1.55 > lo:
                    f.flat("panel", *inner, h-1.4-.15, h, back+.05)
        if lo < 0:
            f.flat("glass", *inner, FOOT, LOBBY-1.4, back+.05)
            f.flat("line", *inner, 4.5, 4.75, back+.1)
        bars, name, wide = 9, "line", .05
    else:
        bars, name, wide = 8, "panel", .06
        for z in tops:
            f.flat("panel", *inner, z-MODULE/2-.1, z-MODULE/2+.1, back+.05)
    if not f.far:
        for k in range(1, bars):
            x = inner[0] + (inner[1]-inner[0])*k/bars
            f.flat(name, x-wide, x+wide, lo, hi, back+.09)
    parts = [s.box(0, lo, col, hi), s.box(w-col, lo, w, hi)]
    for z in tops:
        parts.append(s.box(0, z-1.4, w, z))
        if z - MODULE > max(lo, 5) - 3:
            a, b = (col*.5, z-MODULE-.5), (w-col*.5, z-.9)
            if rise < 0:
                a, b = (a[0], b[1]), (b[0], a[1])
            parts.append(s.LineString([a, b]).buffer(.72, cap_style="flat").intersection(s.box(0, lo, w, hi)))
    shape = s.union_all(parts).simplify(.02)
    if f.far:
        f.relief("steel", shape, 0, 0, "none")
    else:
        f.relief("steel", shape, max(deep, back), 0)
    if not f.far:                              # Open joints between the steel plates
        for z in levels(max(lo, 0), hi, FLOOR, BASE-.7+FLOOR):
            for a, b in ((0, col), (w-col, w)):
                f.flat("line", a, b, z-.05, z+.05, .02)
    f.screen(hi)


def strip(f, lo, hi):
    """The dark glass between the two frames, with a double pale line at every beam."""
    w = f.length
    f.flat("glass:dark", 0, w, lo, hi, 0)
    for z in beams(lo, hi):
        f.flat("panel", 0, w, z-.35, z, .04)
        f.flat("panel", 0, w, z-1.3, z-1.0, .04)
    if not f.far:
        for z in levels(lo, hi, LINE):
            f.flat("line", 0, w, z-.05, z+.05, .03)
        for x in np.linspace(0, w, 7)[1:-1]:
            f.flat("line", x-.06, x+.06, lo, hi, .06)
        f.bar("line", w/2-.15, w/2+.15, lo, hi, 0, .3, True)
    f.screen(hi)


def corner(f, hi, first):
    """The narrow bay at each end of the north side, with a steel column on the corner. first is where that is."""
    w, col = f.length, 1.15
    f.flat("glass", 0, w, FOOT, hi, -.12)
    a, b = (0, col) if first else (w-col, w)
    p, q = (col, w) if first else (0, w-col)
    for z in beams(FOOT, hi):
        f.bar("steel", p, q, z-.9, z, -.12, .0)
    if not f.far:
        for z in levels(LOBBY-1, hi, FLOOR):
            f.flat("panel", p, q, z-.1, z+.1, -.08)
            f.flat("glass:dark", p+.15, q-.15, z+1.2, min(z+3.6, hi), -.09)
        for x in np.linspace(p, q, 3 if w < 4 else 4)[1:-1]:
            f.flat("line", x-.05, x+.05, FOOT, hi, -.05)
    f.bar("steel", a, b, FOOT, hi, -.12, .05, True)
    f.screen(hi)


def box(f, lo, hi, rows=True):
    """The glass boxes that stand back above the frames."""
    w = f.length
    f.flat("glass:dark", 0, w, lo, hi, 0)
    for z in (hi - FLOOR, hi - 2*FLOOR) if rows else (hi - MODULE/2,):
        f.flat("panel", 0, w, z-.35, z+.35, .04)
    n = max(1, round(w/1.6))
    if not f.far:
        for k in range(n+1):
            x = min(max(w*k/n, .06), w-.06)
            f.flat("panel", x-.06, x+.06, lo, hi, .06)
    for a, b in ((0, .4), (w-.4, w)):
        f.flat("steel", a, b, lo, hi, .08)
    f.bar("steel", 0, w, hi-.5, hi, 0, .12)
    f.screen(hi)


def plain(f, name, lo, hi, step=0):
    f.flat(name, 0, f.length, lo, hi, 0)
    if step and not f.far:
        for z in levels(lo, hi, step):
            f.flat("line", 0, f.length, z-.06, z+.06, .03)
    f.screen(hi)


def roof(m, ring, top, far, plant=()):
    h = top - DROP
    for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(ring))):
        c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
        m.add("roof", [[(x, h, -y) for x, y in c]])
    if not far:                                # Machines behind the screens, as the survey shows them
        for x0, y0, x1, y1, rise in plant:
            m.prism("panel", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], h, h+rise, "roof")


def mast(m, far):
    """The mast stands at the north west corner of the lift block."""
    n, x, y = (5 if far else 12), -19.7, -9.8
    t = np.arange(n+1)*2*np.pi/n
    rings = [(.75, 198), (.75, 204.6), (.42, 205), (.36, 215), (.12, 230.1)]
    if far:
        rings = [(.6, 198), (.45, 212), (.25, 230.1)]
    for (r, h), (q, g) in zip(rings, rings[1:]):
        for a, b in zip(t, t[1:]):
            c = [(x+k*np.cos(v), z, -(y+k*np.sin(v))) for k, z, v in ((r, h, a), (r, h, b), (q, g, b), (q, g, a))]
            m.add("steel", [[c[0], c[1], c[2]], [c[0], c[2], c[3]]])


def tower(far):
    # From afar the ledges only darken the panels.
    m = Model({**MATERIALS, "glass:solar": (0xA0A8AE, .7, .14), "glass:green": (0x7A9798, .5, .12)} if far else MATERIALS)
    rng = np.random.default_rng(110)

    def side(a, b, deep=0):
        return Side(m, a, b, far, deep)

    # The north side, from the east. Each frame stands 1.2 m in front of its glass.
    corner(side((27.22, 15.05), (23.48, 15.05)), MAIN, True)
    plain(side((23.48, 15.05), (23.48, 16.7)), "steel", FOOT, MAIN)
    braced(side((23.48, 16.7), (5.28, 16.7)), FOOT, MAIN, -1, rng, -1.2)
    plain(side((5.28, 16.7), (5.28, 15.32)), "steel", FOOT, MAIN)
    strip(side((5.28, 15.32), (-4.97, 15.32)), FOOT, MAIN)
    plain(side((-4.97, 15.32), (-4.97, 18.32)), "steel", FOOT, NW)
    braced(side((-4.97, 18.32), (-19.91, 18.32)), FOOT, NW, 1, rng, -1.2)
    plain(side((-19.91, 18.32), (-19.91, 16.6)), "steel", FOOT, NW)
    corner(side((-19.91, 16.6), (-25.6, 16.6)), NW, False)
    # The west side, the slot beside it, and the lifts.
    f = side((-25.6, 16.6), (-25.6, -8.35))
    curtain(f, FOOT, NW, rng, (f.length-2.7, f.length-.35))
    slot = side((-25.6, -8.35), (-20.6, -8.35))
    plain(slot, "glass", FOOT, NW, LINE)
    for z in beams(FOOT, NW):
        slot.bar("panel", 0, slot.length, z-.9, z, 0, .06)
    plain(side((-20.6, -8.35), (-20.6, -10.7)), "steel", FOOT, LIFTS, MODULE)
    plain(side((-20.6, -10.7), (-21.4, -10.7)), "panel", FOOT, LIFTS)
    lined(side((-21.4, -10.7), (-21.4, -16.86)), "glass", FOOT, LIFTS, 3)
    plain(side((-21.4, -16.86), (-22.32, -16.86)), "panel", FOOT, CORNER)
    # The south side. Every step has a narrow glass side to the east.
    lined(side((-22.32, -16.86), (-22.32, -21.9)), "glass:green", FOOT, CORNER, 1.7)
    lined(side((-22.32, -21.9), (-16.04, -21.9)), "glass:green", FOOT, CORNER, 3.1)
    lined(side((-16.04, -21.9), (-16.04, -20.32)), "glass:green", FOOT, CORNER)
    lined(side((-16.04, -20.32), (-5.85, -20.32)), "glass:solar", FOOT, LIFTS, 3.4)
    lined(side((-5.85, -20.32), (-5.85, -18.71)), "glass:green", FOOT, LIFTS)
    lined(side((-5.85, -18.71), (6.49, -18.71)), "glass:solar", FOOT, MID, 3.1)
    lined(side((6.49, -18.71), (6.49, -17.36)), "glass:green", FOOT, MID)
    lined(side((6.49, -17.36), (18.5, -17.36)), "glass:solar", FOOT, EAST, 3)
    lined(side((18.5, -17.36), (18.5, -16.22)), "glass:green", FOOT, EAST)
    lined(side((18.5, -16.22), (24.1, -16.22)), "glass:solar", FOOT, SOUTH, 2.8)
    end = side((24.1, -16.22), (24.1, -8.42))
    lined(end, "glass:solar", FOOT, SOUTH, 2)
    end.bar("steel", 6.9, 7.8, MAIN-DROP, EAST, 0, .2, True)
    end.flat("glass:green", 0, end.length, SOUTH-2.6, SOUTH-.1, .05)
    # The east side.
    plain(side((24.1, -8.42), (25.9, -8.42)), "panel", FOOT, MAIN, LINE)
    plain(side((25.9, -8.42), (25.9, -4.92)), "glass:dark", FOOT, MAIN, FLOOR)
    plain(side((25.9, -4.92), (27.22, -4.92)), "steel", FOOT, MAIN)
    curtain(side((27.22, -4.92), (27.22, 15.05)), FOOT, MAIN, rng, (2.7, 3.9))
    # The walls above the lower roofs.
    low, mid, high = NW-DROP, MAIN-DROP, EAST-DROP
    box(side((-4.97, 15.92), (-19.93, 15.92)), low, MAIN)
    box(side((-19.93, 15.92), (-19.93, -8.35)), low, MAIN)
    box(side((21.49, 13.62), (7.76, 13.62)), mid, EAST)
    box(side((7.76, 13.62), (7.76, -8.39)), mid, EAST)
    box(side((21.49, -8.41), (21.49, 13.62)), mid, EAST)
    plain(side((24.1, -8.42), (18.5, -8.42)), "panel", mid, SOUTH, LINE)
    plain(side((18.5, -8.42), (18.5, -16.22)), "panel", high, SOUTH)
    box(side((6.49, -8.37), (-5.8, -8.37)), mid, MID, False)
    plain(side((6.49, -17.36), (6.49, -8.37)), "panel", high, MID, LINE)
    braced(side((-5.8, -8.35), (-20.6, -8.35)), low, LIFTS, 1, rng, -.3)
    plain(side((-5.85, -18.71), (-5.85, -8.35)), "panel", MID-DROP, LIFTS, LINE)
    plain(side((-16.04, -20.32), (-16.04, -16.86)), "glass:green", LIFTS-DROP, CORNER, LINE)
    plain(side((-16.04, -16.86), (-21.4, -16.86)), "glass:green", LIFTS-DROP, CORNER, LINE)
    roof(m, [(-25.6, -8.35), (-19.9, -8.35), (-19.9, 15.9), (-4.97, 15.9), (-4.97, 18.32), (-19.91, 18.32), (-19.91, 16.6), (-25.6, 16.6)], NW, far)
    roof(m, [(-19.9, -8.35), (7.76, -8.35), (7.76, 13.62), (21.49, 13.62), (21.49, -8.42), (25.9, -8.42), (25.9, -4.92), (27.22, -4.92),
             (27.22, 15.05), (23.48, 15.05), (23.48, 16.7), (5.28, 16.7), (5.28, 15.32), (-4.97, 15.32), (-4.97, 15.92), (-19.9, 15.92)], MAIN, far,
         [(-2, -6.5, 5.5, 1.5, 3.4), (-14, 4.5, -7, 8, 2.2), (-15, -5, -6, 1, 1.4)])
    roof(m, [(6.49, -17.36), (18.5, -17.36), (18.5, -8.42), (21.49, -8.42), (21.49, 13.62), (7.76, 13.62), (7.76, -8.37), (6.49, -8.37)], EAST, far,
         [(12, -14, 19, -1, 2.6), (12, 2, 17, 8, 1.2)])
    roof(m, [(18.5, -16.22), (24.1, -16.22), (24.1, -8.42), (18.5, -8.42)], SOUTH, far)
    roof(m, [(-5.85, -18.71), (6.49, -18.71), (6.49, -8.37), (-5.85, -8.37)], MID, far, [(-3, -15.5, 4, -10.5, 1.5)])
    roof(m, [(-21.4, -20.32), (-5.85, -20.32), (-5.85, -8.35), (-20.6, -8.35), (-20.6, -10.7), (-21.4, -10.7)], LIFTS, far, [(-15, -17.5, -7.5, -11.5, 3.2)])
    roof(m, [(-22.32, -21.9), (-16.04, -21.9), (-16.04, -16.86), (-22.32, -16.86)], CORNER, far)
    mast(m, far)
    turn = np.radians(-26.15)                  # From the tower's axes to the grid
    c, z = np.cos(turn), np.sin(turn)
    for parts in m.tris.values():
        for k, part in enumerate(parts):
            x, y = part[..., 0], -part[..., 2]
            parts[k] = np.stack([c*x - z*y, part[..., 1], -(z*x + c*y)], -1)
    return m


for far in (False, True):
    tower(far).save(Path(__file__).with_name("heron-tower-far.glb" if far else "heron-tower.glb"))
