"""Senate House of the University of London, by Charles Holden, 1932 to 1937: a stepped tower of Portland stone between two long
blocks with courts.
OSM relation/11948662 and its parts give the plan, which is square to one line. x runs along the south front from the middle to
the east, y goes north from it, and the middle of the tower is at x = 0, y = 68.2. Heights count from the pavement, 26.1 m above
the sea. The 1 m survey gives the roofs: 43.8 m above the sea for the low blocks, 51 m for the wings, 54 m, 57 m and 60 m for the
steps, 76 m, 85 m and 89 m for the tower. It has black holes and ends before the north-west corner, where the low block goes on
at the same height. A camera fitted to the photo of January 2024 agrees with these heights within .6 m, and the tower and a wing
were straightened with it. All windows, bands and steps of the two wide sides and of the wings come from there.
Two passages lead through the foot of the tower, 2.2 m wide and 3.1 m high. In the photo from Malet Street the street behind can
be seen through one of them.
Not in any photo, so guessed and kept plain: the narrow sides of the tower, the south front, the north end and the courts. The
east ends of the wings are blank, as one of them is in a photo."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

MATERIALS = {"stone": (0xC8C3B7, 0, .85), "granite": (0x97948D, 0, .8), "glass": (0x4B575E, .3, .12), "white": (0xB4B7B7, .1, .6),
             "iron": (0x3A4046, .2, .6), "bronze": (0x62563F, .3, .5), "roof": (0x8E8C86, 0, .95)}
E0, N0, LIFT = 529922, 181897, .7
SOUTH, EAST = np.array([529931.0-E0, 181820.0-N0]), np.array([.81121, .58476])
NORTH = np.array([-EAST[1], EAST[0]])
FOOT = -5
CENTRE = 68.2
LOW, WING, SPINE, EIGHT, NINE = 17.8, 24.9, 28.0, 30.9, 34.1     # The tops of the parts under the tower
WIDE, DEEP = 13.9, 6.5                                           # Half the tower
GAP = .3                                                         # From a wall to the panes
PASS, HALF, DOOR = 9.6, 1.1, 3.1                                 # The passages: from the middle, half their width, their height
ROWS = [(1.4, 2.9), (4.7, 7.4), (8.9, 11.6), (13.1, 15.7)]       # The windows of the low floors, from the straightened wing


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


at = lambda x, y: tuple(SOUTH + EAST*(x+37.5) + NORTH*y)


def box(m, name, x0, x1, y0, y1, h0, h1, top=None, under=False):
    ring = [at(x0, y0), at(x1, y0), at(x1, y1), at(x0, y1)]
    m.prism(name, ring, h0, h1, top)
    if under:
        flat(m, name, s.Polygon(ring), h0, True)


def side(m, way, x0, x1, y0, y1):
    """The wall of a block that looks one way, and a function that turns x or y into a place on it."""
    a, b, to = {"W": ((x0, y1), (x0, y0), lambda q: y1-q), "E": ((x1, y0), (x1, y1), lambda q: q-y0),
                "N": ((x1, y1), (x0, y1), lambda q: x1-q), "S": ((x0, y0), (x1, y0), lambda q: q-x0)}[way]
    a, b = np.array(at(*a)), np.array(at(*b))
    t = b-a
    return Front(m, a, b, a + t/2 + np.array([-t[1], t[0]])), to


def panes(w, windows, far, bars=True):
    """Glass behind the openings, with light metal bars. windows has (middle, width, bottom, top)."""
    for c, wide, lo, hi in windows:
        if far:
            w.relief("glass", s.box(c-wide/2, lo, c+wide/2, hi), 0, .04, "none")
            continue
        w.relief("glass", s.box(c-wide/2, lo, c+wide/2, hi), -GAP, -GAP+.03, "none")
        if bars:
            for f in (1/3, 2/3) if wide < 2 else (.2, .4, .6, .8):
                w.relief("white", s.box(c-wide/2+wide*f-.03, lo, c-wide/2+wide*f+.03, hi), -GAP+.03, -GAP+.07, "none")
            n = max(2, round((hi-lo)/.95))
            for k in range(1, n):
                h = lo+(hi-lo)*k/n
                w.relief("white", s.box(c-wide/2, h-.025, c+wide/2, h+.025), -GAP+.03, -GAP+.06, "none")


def face(m, way, block, h0, h1, windows, far, plinth=None, bars=True, extra=()):
    """One wall of a block with openings. windows has the x or y of the middle. extra are openings without panes."""
    w, to = side(m, way, *block)
    spots = [(to(c), wide, lo, hi) for c, wide, lo, hi in windows if lo >= h0-.01]
    if not far:
        holes = [s.box(c-wide/2, lo, c+wide/2, hi) for c, wide, lo, hi in spots] + [
            s.box(min(to(a), to(b)), lo, max(to(a), to(b)), hi) for a, b, lo, hi in extra]
        shape = s.box(0, h0, w.width, h1).difference(s.union_all(holes))
        if plinth and plinth > h0:
            w.relief("granite", shape.intersection(s.box(0, h0, w.width, plinth)), -GAP, 0)
            shape = shape.intersection(s.box(0, plinth, w.width, h1))
        w.relief("stone", shape, -GAP, 0)
    elif plinth and plinth > h0:
        w.relief("granite", s.box(0, h0, w.width, plinth), 0, .02, "none")
    panes(w, spots, far, bars)
    return w, to


def block(m, x0, x1, y0, y1, top, far, h0=FOOT, court="", **sides):
    """A block with a flat roof. sides names the walls that have openings: W, E, N or S. Those in court have no bars."""
    gap = {k: 0 if far or k not in sides else GAP for k in "WENS"}
    box(m, "stone", x0+gap["W"], x1-gap["E"], y0+gap["S"], y1-gap["N"], h0, top, "roof")
    for way, windows in sides.items():
        if far and way in court:
            continue
        face(m, way, (x0, x1, y0, y1), h0, top, windows, far, 3.3, way not in court)


def band(m, x0, x1, y0, y1, h0, h1, out, name="stone"):
    """A ledge round a block."""
    box(m, name, x0-out, x1+out, y0-out, y1+out, h0, h1, under=True)


def even(a, b, pitch):
    """Places of windows between a and b, about pitch apart."""
    n = max(1, round((b-a)/pitch))
    return [a+(b-a)*(k+.5)/n for k in range(n)]


def grid(spots, rows=ROWS, wide=1.25):
    return [(c, wide, lo, hi) for c in spots for lo, hi in rows]


def balcony(m, way, plan, c, half, h, far, out=.95):
    """A slab with a railing."""
    if far:
        return
    w, to = side(m, way, *plan)
    c = to(c)
    w.box("stone", c-half, c+half, h-.3, h, -.05, out, (4,))
    for lo in (h+.05, h+.95):
        w.box("iron", c-half, c+half, lo, lo+.06, out-.1, out-.04)
        for x in (c-half+.03, c+half-.03):
            w.box("iron", x-.03, x+.03, lo, lo+.06, 0, out-.1, (4,))
    for x in np.linspace(c-half, c+half, round(half*2/.65)+1):
        w.box("iron", x-.025, x+.025, h, h+.95, out-.1, out-.05, (0, 1))


def wing(m, x0, x1, y0, y1, inner, outer, far):
    """A wing with nine tall bays towards the tower, and three bays to the street."""
    west = x0 < 0
    bays = [6.5+d for d in (4.4, 7.3, 10.15, 12.9, 15.6, 18.4, 21.2, 24.0)]
    if far:                                                 # Two windows are one pane
        bays = [(a+b)/2 for a, b in zip(bays[::2], bays[1::2])]
    sign = -1 if west else 1
    tall = [(17.7, 20.6), (21.05, 23.2)]
    floors = [(1.4, 7.4), (8.9, 11.6), (13.1, 15.7), (17.7, 23.2)] if far else ROWS + tall
    inside = grid([sign*c for c in bays], floors, 2.4 if far else 1.2) + grid([sign*34.0], ROWS[1:] + ([] if far else [(17.7, 18.9)]), 1.5)
    middle = (y0+y1)/2
    street = grid([middle-3.4, middle+3.4]) + grid([middle], ROWS + [(17.7, 19.6)], 1.6)
    # The other long side stands over a low block or a court, or is free
    sides = {inner: inside}
    if west:
        sides["W"] = street
    if outer:
        sides[outer] = grid([sign*c for c in bays + [34.0]], floors, 2.4 if far else 1.2)
    block(m, x0, x1, y0, y1, WING, far, **sides)
    plan = (x0, x1, y0, y1)
    if not far:
        w, to = side(m, inner, *plan)
        for c in bays:                                      # Stone panels between the two tall floors
            c = to(sign*c)
            w.box("granite", c-.6, c+.6, 20.6, 21.05, -GAP, -.1, (0, 1, 4))
        for h in (4.6, 8.8, 13.0, 17.4):
            balcony(m, inner, plan, sign*34.0, 1.4, h, far)
            if west:
                balcony(m, "W", plan, middle, 1.4, h, far)
    for h0, h1, d in ((3.3, 3.6, .12), (4.2, 4.4, .1), (16.3, 16.6, .1), (16.95, 17.25, .18), (23.4, 23.65, .1)):
        if not far or d == .18:
            band(m, *plan, h0, h1, d)


def tower_side(m, way, far):
    """One of the two wide sides of the tower, from the pavement to the first step, with the shoulders beside it."""
    end = WIDE+4.5                                          # The shoulders reach the wings
    plan = (-DEEP, DEEP, CENTRE-end, CENTRE+end)
    narrow = [2.95, 4.3, 5.7, 8.4, 9.8, 11.2]
    small = [(14.5, 15.8), (18.1, 20.3), (21.9, 23.3), (25.2, 26.4), (27.9, 29.0), (30.5, 31.5), (32.5, 33.6)]
    windows = [(CENTRE+k*c, .52, lo, hi) for k in (-1, 1) for c in narrow for lo, hi in small]
    big = [(CENTRE+k*c, 2.2, lo, hi) for k in (-1, 1) for c in (4.35, PASS) for lo, hi in ((6.25, 10.35), (11.1, 12.85))]
    shoulder = [(CENTRE+k*16.4, 2.2, lo, hi) for k in (-1, 1) for lo, hi in ((5.0, 7.4), (8.9, 11.7), (13.1, 15.7), (17.4, 20.7), (21.4, 23.2))]
    shoulder += [(CENTRE+k*c, .52, 31.0, 31.9) for k in (-1, 1) for c in (15.0, 16.4, 17.8)]
    doors = [(CENTRE+k*4.35-1.1, CENTRE+k*4.35+1.1, FOOT, DOOR) for k in (-1, 1)]
    ways = [(CENTRE+k*PASS-HALF, CENTRE+k*PASS+HALF, FOOT, DOOR) for k in (-1, 1)]
    if far:
        merged = [(CENTRE+k*c, 3.3, lo, hi) for k in (-1, 1) for c in (4.3, 9.8) for lo, hi in small]
        w, to = side(m, way, *plan)
        for c, wide, lo, hi in merged:                      # Three narrow windows make one grey pane with the stone between
            w.relief("glass", s.box(to(c)-.8, lo, to(c)+.8, hi), 0, .04, "none")
        panes(w, [(to(c), wide, lo, hi) for c, wide, lo, hi in big + shoulder if wide > 1], far)
    else:
        w, to = face(m, way, plan, FOOT, NINE-.1, [], far, 5.4, extra=[(c-wide/2, c+wide/2, lo, hi) for c, wide, lo, hi in windows + big + shoulder] + doors + ways)
        panes(w, [(to(c), wide, lo, hi) for c, wide, lo, hi in windows + [q for q in shoulder if q[1] < 1]], far, False)
        panes(w, [(to(c), wide, lo, hi) for c, wide, lo, hi in big + [q for q in shoulder if q[1] > 1]], far)
        for k in (-1, 1):
            for c in (4.35, PASS):
                q = to(CENTRE+k*c)
                w.relief("bronze", s.box(q-1.1, 10.35, q+1.1, 11.1), 0, .03, "none")
                frame = s.box(q-1.4, 5.95, q+1.4, 13.2)
                w.relief("stone", frame.difference(s.box(q-1.1, 6.25, q+1.1, 12.85)), 0, .1)
                w.box("stone", q-1.55, q+1.55, 5.85, 6.1, 0, .3, (4,))
                w.relief("bronze", s.box(q-1.1, 4.0, q+1.1, 4.7), 0, .03, "none")
            q = to(CENTRE+k*16.4)                           # The half-round window
            w.relief("glass", w.opening(q, 1.4, 25.4, 26.8, True), 0, .03, "none")
            ring = w.opening(q, 1.55, 25.25, 26.95, True).difference(w.opening(q, 1.4, 25.4, 26.8, True))
            w.relief("white", ring, 0, .1)
            for x in (-.8, 0, .8):
                w.relief("white", s.box(q+x-.03, 25.4, q+x+.03, 26.5), .03, .06, "none")
            for h in (8.6, 12.8, 17.1):
                balcony(m, way, plan, CENTRE+k*16.4, 1.95, h, far, 1.1)
    # The doors to the hall, dark bronze with glass, between the two passages
    for k in (-1, 1):
        q = to(CENTRE+k*4.35)
        w.relief("bronze", s.box(q-1.1, FOOT, q+1.1, DOOR), 0 if far else -GAP, .03 if far else -GAP+.03, "none")
        if not far:
            for x in (-.55, .55):
                w.relief("glass", s.box(q+x-.4, .2, q+x+.4, 2.6), -GAP+.03, -GAP+.06, "none")
        a, b = sorted((to(CENTRE+k*2.6), to(CENTRE+k*12.6)))
        w.box("bronze", a, b, 3.25, 3.8, 0, 1.6, (4,))
    # The bands, on both sides of the pier in the middle
    for k in (-1, 1):
        a, b = sorted((to(CENTRE+k*2.6), to(CENTRE+k*end)))
        for h0, h1, out in ((5.25, 5.45, .06), (16.3, 16.65, .12), (16.95, 17.6, .24), (23.55, 23.8, .12), (24.2, 25.05, .28), (29.3, 29.5, .1), (29.7, 30.15, .26)):
            if not far or out > .2:
                w.box("stone", a, b, h0, h1, 0, out, (4,))


def tower(m, far):
    y0, y1 = CENTRE-WIDE, CENTRE+WIDE
    end = WIDE+4.5
    gap = 0 if far else GAP
    # The foot, cut by the two passages, and the part over them
    cuts = [CENTRE-end, CENTRE-PASS-HALF, CENTRE-PASS+HALF, CENTRE+PASS-HALF, CENTRE+PASS+HALF, CENTRE+end]
    for a, b in zip(cuts[::2], cuts[1::2]):
        box(m, "stone", -DEEP+gap, DEEP-gap, a, b, FOOT, DOOR)
    box(m, "stone", -DEEP+gap, DEEP-gap, CENTRE-end, CENTRE+end, DOOR, NINE-.1, "roof", True)
    for way in "WE":
        tower_side(m, way, far)
    # The two lowest steps, beside the tower
    for k in (-1, 1):
        a, b = sorted((CENTRE+k*WIDE, CENTRE+k*(WIDE+5.7)))
        box(m, "stone", -DEEP, DEEP, a, b, 30.1, NINE, "roof")
        band(m, -DEEP, DEEP, a, b, 33.1, 33.4, .1)
        a, b = sorted((CENTRE+k*WIDE, CENTRE+k*(WIDE+8.0)))
        box(m, "stone", -5.3, 5.3, a, b, 30.1, NINE-.4, "roof")
        a, b = sorted((CENTRE+k*(WIDE+4.5), CENTRE+k*29.2))
        block(m, -9.4, 9.4, a, b, EIGHT, far)
        band(m, -9.4, 9.4, a, b, 24.2, 25.0, .2)
        if not far:
            band(m, -9.4, 9.4, a, b, 23.55, 23.8, .1)
            band(m, -9.4, 9.4, a, b, 29.4, 29.8, .15)
    # The tower over its shoulders: a block of eight floors, two low steps, a tall one and the crown
    narrow = [2.95, 4.3, 5.7, 8.4, 9.8, 11.2]
    seven = [2.95, 4.3, 5.7, 7.05, 8.4, 9.8, 11.2]
    five = [3.05, 4.4, 5.75, 7.15, 8.5]
    ends = [-3.4, -2.0, 2.0, 3.4]
    steps = [(DEEP, WIDE, NINE-.2, 45.1, narrow, [(35.3, 36.7), (37.5, 38.9), (39.7, 41.2), (42.8, 44.0)], .5, ends),
             (DEEP-.4, WIDE-.5, 45.1, 47.9, seven, [(45.6, 46.6)], .5, ends),
             (DEEP-.9, WIDE-1.7, 47.9, 49.7, [], [], .5, []),
             (5.15, 10.9, 49.7, 58.9, five, [(51.1, 52.6), (53.7, 55.1), (56.0, 57.5)], .5, [-2.4, -.8, .8, 2.4]),
             (5.1, 8.05, 58.9, 62.8, [], [], .5, [])]
    for deep, wide, h0, h1, spots, rows, half, others in steps:
        plan = (-deep, deep, CENTRE-wide, CENTRE+wide)
        inset = gap if spots else 0
        box(m, "stone", -deep+inset, deep-inset, plan[2]+inset, plan[3]-inset, h0, h1, "roof")
        for way in "WENS" if spots else "":
            places = [CENTRE+k*c for k in (-1, 1) for c in spots] if way in "WE" else others
            if far:
                w, to = side(m, way, *plan)
                groups = {6: (4.3, 9.8), 7: (4.3, 9.8), 5: (4.4, 7.8)}[len(spots)] if way in "WE" else (0,)
                for k in (-1, 1) if way in "WE" else (1,):
                    for c in groups:
                        for lo, hi in rows:
                            q = to((CENTRE if way in "WE" else 0)+k*c)
                            w.relief("glass", s.box(q-.85, lo, q+.85, hi), 0, .04, "none")
            else:
                face(m, way, plan, h0, h1, [(c, .52, lo, hi) for c in places for lo, hi in rows], far, bars=False)
        band(m, *plan, h1-.3, h1+.02, .14)
        if h1 > 58 and not far:
            band(m, *plan, h1-1.25, h1-.95, .1)
    # The pier up the middle of the wide sides
    for k in (-1, 1):
        for out, half, h0, h1 in ((8.7, 2.65, FOOT, 37), (8.5, 2.6, 37, 47.3), (8.2, 2.5, 47.3, 50), (7.5, 2.3, 50, 58.8), (6.2, 2.1, 58.8, 63.3)):
            a, b = sorted((k*4, k*out))
            box(m, "stone", a, b, CENTRE-half, CENTRE+half, h0, h1, "roof")
            if h1 < 63 and (not far or h1 > 47):
                band(m, a, b, CENTRE-half, CENTRE+half, h1-.35, h1+.02, .12)
        a, b = sorted((k*6, k*8.7))
        box(m, "granite", *sorted((k*6, k*8.76)), CENTRE-2.71, CENTRE+2.71, FOOT, 5.4)
        band(m, a, b, CENTRE-2.65, CENTRE+2.65, 24.3, 25.05, .22)
        if not far:
            band(m, a, b, CENTRE-2.65, CENTRE+2.65, 29.8, 30.2, .2)
            box(m, "granite", *sorted((k*8.7, k*9.35)), CENTRE-.45, CENTRE+.45, 5.6, 6.8, under=True)
    # The flagpole
    n = 4 if far else 8
    middle = np.array(at(0, CENTRE))
    m.prism("white", [tuple(middle + .09*np.array([np.cos(t), np.sin(t)])) for t in np.arange(n)*2*np.pi/n], 62.7, 71)


def low_blocks(m, far):
    """The south block with its two courts and the low block in the north-west."""
    rows = ROWS if not far else ROWS[1:]
    pitch = 5.6 if far else 2.8                             # From far away two windows are one pane
    street = lambda a, b: grid(even(a, b, pitch), rows, 2.3 if far else 1.25)
    block(m, -37.5, 37.5, 0, 10, LOW, far, S=street(-36.5, 36.5), W=street(.5, 9.5), E=street(.5, 9.5))
    block(m, -37.5, -27.2, 9.9, 39, LOW, far, W=street(10.5, 38.5), **({} if far else {"E": grid(even(14, 35, 4.6)), "court": "E"}))
    block(m, 27.3, 37.5, 9.9, 39, LOW, far, E=street(10.5, 38.5), **({} if far else {"W": grid(even(11, 38, 4.6)), "court": "W"}))
    block(m, -22.3, -10.7, 9.9, 13.9, 19.7, far, **({} if far else {"N": grid(even(-21.8, -11.2, 3)), "court": "N"}))
    block(m, 10.9, 22.5, 9.9, 14.6, 19.7, far, **({} if far else {"N": grid(even(11.4, 22, 3)), "court": "N"}))
    rise = [(19.4, 21.6), (23.2, 25.6)]
    block(m, -5.7, 6.0, 6.7, 39, SPINE, far, court="SWE", S=[], W=grid(even(15, 32, 4.5), (rows if not far else []) + rise), E=grid(even(12, 32, 4.5), (rows if not far else []) + rise))
    box(m, "stone", -6.9, -5.6, 33, 39, FOOT, 19.7, "roof")
    box(m, "stone", 5.9, 7.4, 32.3, 39, FOOT, 19.7, "roof")
    # North of the tower
    block(m, -37.4, -26.9, 97.3, 137, LOW, far, W=street(98, 136.4), N=street(-37, -27.2), **({} if far else {"E": grid(even(98, 125, 4.6)), "court": "E"}))
    block(m, -27.0, -9.3, 125.6, 137, LOW, far, N=street(-26.6, -9.8), **({} if far else {"S": grid(even(-26.4, -10, 4.6)), "court": "S"}))
    block(m, -9.4, -5.4, 125.6, 136.9, WING, far, N=[])
    block(m, 5.8, 10.2, 125.7, 137, WING, far, E=street(126.2, 136.5))
    block(m, -5.6, 5.9, 97.3, 142.4, SPINE, far, N=grid([-3.2, 0, 3.2], rows + rise), E=grid(even(101.5, 125, pitch), rows + rise, 2.3 if far else 1.25),
          W=grid(even(99, 125, 4.5), (rows if not far else []) + rise), court="W")
    block(m, 30.4, 36.5, 97.3, 101.2, 16.0, far, N=grid([33.4], ROWS, 1.4))
    for plan in ((-37.5, 37.5, 0, 39), (-37.4, -9.3, 97.3, 137)):
        x0, x1, y0, y1 = plan
        for way in ("S", "W", "E") if y0 == 0 else ("W", "N"):
            w, to = side(m, way, *plan)
            for h0, h1, d in ((3.3, 3.6, .12), (4.2, 4.4, .1), (16.3, 16.6, .12), (17.45, LOW+.1, .16)):
                if not far or h1 > 16.8 or h1 == 3.6:
                    w.box("stone", 0, w.width, h0, h1, -.1, d, (4,))
    for x0, x1, y0, y1 in ((-5.7, 6.0, 6.7, 39), (-5.6, 5.9, 97.3, 142.4)):
        band(m, x0, x1, y0, y1, 26.7, 27.0, .12)


def build(far=False):
    m = Model(MATERIALS)
    low_blocks(m, far)
    wing(m, -37.6, -9.3, 38.9, 49.75, "N", None, far)
    wing(m, 9.3, 37.5, 38.9, 49.75, "N", None, far)
    wing(m, -37.3, -9.3, 86.25, 97.4, "S", None, far)
    wing(m, 9.3, 37.7, 86.25, 97.4, "S", "N", far)
    box(m, "stone", 37.4, 41.1, 38.8, 46.9, FOOT, LOW, "roof")       # The link to the next house
    tower(m, far)
    for parts in m.tris.values():
        for part in parts:
            part[..., 1] += LIFT
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "senate-house.glb")
    build(True).save(here / "senate-house-far.glb")
