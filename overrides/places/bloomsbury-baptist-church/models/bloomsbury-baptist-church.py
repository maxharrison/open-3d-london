"""Bloomsbury Central Baptist Church in Shaftesbury Avenue, built in 1848: yellow stock brick with pale stone, a wheel window
and two equal towers, which lost their spires.
OSM way/96237061 gives the plan. Two things fix the size: the outline, and the roof of the south tower at 48.5 m above the sea
in the 1 m survey, with the ground at 25.5 m. The survey also gives the flat roof at 40.7 m, the ridge at 43 m and the roof
behind the front at 41.2 m. It has no north tower, a fault of the survey, because all photos show it as high as the other one.
A camera was fitted to the photo of January 2024, and both street sides were straightened with it. All sizes of the front, of
the towers and of the side in Bucknall Street come from there. The photo from Bucknall Street gives the west end.
Not in any photo, so guessed and kept plain: the south side, most of the west end, and the inner sides of the towers.
s runs along the front from the south corner to the north corner, d is the way out to the street."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

MATERIALS = {"brick": (0x998E79, 0, .9), "stone": (0xC2B9AA, 0, .85), "ledge": (0x625C52, 0, .9), "slate": (0x5B5E61, 0, .8),
             "glass": (0x3F4A52, .3, .12), "dark": (0x23211F, 0, .9), "wood": (0x6E4C34, 0, .8), "white": (0xCFD0CE, 0, .7)}
E0, N0 = 530067, 181389
SOUTH, NORTH = np.array([530083.08-E0, 181383.09-N0]), np.array([530071.71-E0, 181404.18-N0])
S = (NORTH-SOUTH)/np.linalg.norm(NORTH-SOUTH)
D = np.array([S[1], -S[0]])
LIFT = .53                                                  # The pavement at the front over the level of the map
FOOT = -4.5
WIDTH, BACK = 23.96, -22.05
T0, T1, T2, DEEP = 2.64, 7.1, 19.5, 4.55                    # The towers, from T0 to T1 and from T2 to WIDTH
MID, NAVE, SIDE = 13.3, -.42, 23.84                         # The middle, the front between the towers, and the north wall
EAVE, FLAT = 12.95, 15.2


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

at = lambda x, d: tuple(SOUTH + S*x + D*d)


def wall(m, a, b):
    """A wall from a to b, both (s, d). The outside is on the right as seen from above."""
    a, b = np.array(at(*a)), np.array(at(*b))
    t = b-a
    w = Front(m, a, b, a + t/2 + np.array([-t[1], t[0]]))
    w.far = m.far
    return w


def block(m, name, x0, x1, d0, d1, y0, y1, top=None):
    m.prism(name, [at(x0, d0), at(x1, d0), at(x1, d1), at(x0, d1)], y0, y1, top)


def rim(m, name, x0, x1, h0, h1, out):
    """A band round a tower."""
    block(m, name, x0-out, x1+out, -DEEP-out, out, h0, h1)
    if h0 > 0:
        flat(m, name, s.Polygon([at(x0-out, -DEEP-out), at(x1+out, -DEEP-out), at(x1+out, out), at(x0-out, out)]), h0, True)


def blocks(w, name, a, b, pitch, wide, h0, h1, d0, d1):
    """A row of small blocks under a band, without the faces that nobody sees."""
    n = max(1, round((b-a)/pitch))
    for k in range(n):
        c = a + (k+.5)*(b-a)/n
        w.box(name, c-wide/2, c+wide/2, h0, h1, d0, d1, (1, 4))


def arch(w, c, half, h0, h1, steps=8):
    return w.opening(c, half, h0, h1, True, 4 if w.far else steps)


def face(w, name, shape, holes, far, deep=.4, d=0):
    """A wall with real openings, or a flat one with dark panes from far away."""
    if far:
        w.relief(name, shape, d-.1, d, "none")
        for hole in holes:
            w.relief("glass", hole, d, d+.03, "none")
        return
    w.relief(name, shape.difference(s.union_all(holes)) if holes else shape, d-deep, d, "holes")


def hood(w, c, half, h0, h1, wide, d=0, out=.08, legs=True, name="stone"):
    """A stone arch round an opening, with legs or without."""
    spring = h1-half
    ring = arch(w, c, half+wide, h0, h1+wide).difference(arch(w, c, half, h0-1, h1))
    w.relief(name, ring if legs else ring.intersection(s.box(c-9, spring-.15, c+9, 99)), d, d+out)


def corbels(w, a, b, h, d=0, name="stone", pitch=.34, high=.22, out=.09):
    blocks(w, name, a, b, pitch, pitch*.45, h-high, h, d-.02, d+out)


def tower(m, x0, x1, far):
    """One tower with four sides. Only the sides to the streets have windows low down."""
    block(m, "brick", x0+.35, x1-.35, -DEEP+.35, -.35, FOOT, 22.9)
    for name, h0, h1, out in (("stone", FOOT, 1.25, .1), ("stone", 6.9, 7.2, .1), ("ledge", 7.2, 7.42, .28), ("ledge", 13.0, 13.2, .16),
                              ("stone", 17.85, 18.2, .1), ("ledge", 18.2, 18.36, .2), ("stone", 22.2, 22.62, .12), ("ledge", 22.62, 22.8, .25),
                              ("ledge", 22.8, 23.0, .42)):
        rim(m, name, x0, x1, h0, h1, out)
    front, north, back, south = (wall(m, *q) for q in (((x0, 0), (x1, 0)), ((x1, 0), (x1, -DEEP)), ((x1, -DEEP), (x0, -DEEP)), ((x0, -DEEP), (x0, 0))))
    for w, street in ((front, True), (north, x1 > 20), (back, False), (south, False)):
        L = w.width
        c = L/2
        low = FOOT if street else 11
        blind = [arch(w, c+k*1.17, .27, 18.65, 21.35, 6) for k in (-1, 1)]
        bell = arch(w, c, .78, 18.5, 21.95, 10)
        pair = [s.box(c+k*.29-.21, 14, c+k*.29+.21, 14.9) for k in (-1, 1)] if street or w is south else []
        tall = []
        if street and w is north:
            tall = [arch(w, c, .38, 2.4, 5.3), arch(w, c, .38, 7.55, 10.7)]
        elif street and x0 < 9:
            tall = [arch(w, c, .36, 2.3, 4.85)]
            pair += [s.box(c+k*.29-.21, 10.1, c+k*.29+.21, 11.1) for k in (-1, 1)]
        elif street:
            tall = [s.box(c-.09, 9.9, c+.09, 11.05)]
        face(w, "brick", s.box(0, low, L, 22.9), [bell, *blind, *pair, *tall], far, .35)
        spans = ([(1.25, 6.9), (7.42, 13.0)] if street else []) + [(13.2, 17.85)]
        for lo, hi in spans:                                # Pale strips up the wall
            for k in (-1, 1):
                w.box("stone", c+k*.82-.12, c+k*.82+.12, lo, hi, -.02, .06, (0, 1, 3, 4, 5) if far else (0, 1, 4))
        if far:
            continue
        for lo, hi in spans + [(18.36, 22.2)]:              # Raised brick at the corners
            for a, b in ((-.08, .62), (L-.62, L+.08)):
                w.box("brick", a, b, lo, hi, -.05, .08, (0, 1, 4))
        for h, on in ((6.9, street), (17.85, street), (22.2, True)):
            if on:
                corbels(w, .62, L-.62, h)
        if street:
            blocks(w, "ledge", 0, L, .3, .15, 22.5, 22.62, .1, .22)
        # The bell openings: two lights behind a wide arch, and a panel of pierced tiles on each side
        w.relief("dark", bell, -.35, -.32, "none")
        lights = s.union_all([arch(w, c+k*.36, .3, 18.4, 20.95, 6) for k in (-1, 1)])
        w.relief("stone", bell.difference(lights).difference(s.box(c-.06, 18, c+.06, 20.5)).intersection(s.box(0, 20.3, L, 23)), -.32, -.16)
        w.lathe("stone", c, -.2, [(.1, 18.5), (.07, 18.7), (.07, 20.45), (.13, 20.65)], 6)
        hood(w, c, .78, 18.5, 21.95, .17)
        for k, hole in zip((-1, 1), blind):
            w.relief("dark", hole, -.35, -.2, "none")
            for i in range(9):
                w.relief("brick", s.box(c+k*1.17-(.27 if i % 2 else .13), 18.75+i*.28, c+k*1.17+(.27 if i % 2 else .13), 18.89+i*.28), -.2, -.18, "none")
            hood(w, c+k*1.17, .27, 18.65, 21.35, .1, legs=False)
        for hole in pair + tall:
            w.relief("glass", hole, -.35, -.28, "none")
        for lo in {p.bounds[1] for p in pair}:
            w.relief("stone", s.box(c-.6, lo-.12, c+.6, lo+1.02).difference(s.union_all(pair)), 0, .05)
            for k in (-1, 1):
                w.relief("stone", arch(w, c+k*.29, .29, lo+1.02, lo+1.34, 6), 0, .04)
                w.box("white", c+k*.29-.02, c+k*.29+.02, lo, lo+.9, -.28, -.25, (0, 1, 4))
        for p in tall:
            if p.bounds[2]-p.bounds[0] > .5:
                hood(w, c, (p.bounds[2]-p.bounds[0])/2, p.bounds[1], p.bounds[3], .12, legs=w is not front or x0 > 9)
                w.box("stone", c-.55, c+.55, p.bounds[1]-.14, p.bounds[1], -.1, .1, (4,))
    # A low slate roof and four stone stumps
    ring = [at(x0, -DEEP), at(x1, -DEEP), at(x1, 0), at(x0, 0)]
    ring = ring if s.Polygon(ring).exterior.is_ccw else ring[::-1]
    loft(m, "slate", ring, 22.95, shift(ring, -1.5), 23.4, "slate")
    for x in (x0+.2, x1-.2):
        for d in (-.2, -DEEP+.2):
            block(m, "stone", x-.31, x+.31, d-.31, d+.31, 22.9, 23.85)
            cap = [at(x+a*.4, d+b*.4) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            cap = cap if s.Polygon(cap).exterior.is_ccw else cap[::-1]
            m.prism("stone", cap, 23.85, 23.95)
            if not far:
                loft(m, "stone", cap, 23.95, shift(cap, -.38), 24.12, "stone")


def wheel(w, c, h, far):
    """The wheel window: a wide studded ring, a deep step and a stone disc with sixteen lights round a hub."""
    d = NAVE
    disc = lambda r, q=8: s.Point(c, h).buffer(r, quad_segs=q)
    if far:
        w.relief("stone", disc(2.87, 4).difference(disc(1.8, 4)), d, d+.12, "none")
        w.relief("glass", disc(1.8, 4), d, d+.05, "none")
        w.relief("stone", disc(.6, 2), d, d+.1, "none")
        for k in range(8):
            t = k*np.pi/4
            w.beam("stone", (c+.5*np.cos(t), h+.5*np.sin(t)), (c+1.85*np.cos(t), h+1.85*np.sin(t)), .22, .04, d+.08)
        return
    petals = []
    for k in range(16):
        t = (k+.5)*np.pi/8
        u, n = np.array([np.cos(t), np.sin(t)]), np.array([-np.sin(t), np.cos(t)])
        r = np.array([(.68, -.055), (1.5, -.2), (1.66, -.17), (1.75, 0), (1.66, .17), (1.5, .2), (.68, .055)])
        petals.append(s.Polygon([(c, h) + u*a + n*b for a, b in r]))
    w.relief("stone", disc(2.87).difference(disc(2.3)), d, d+.16)
    w.relief("stone", disc(2.32).difference(disc(2.12)), d-.02, d+.05, "holes")
    w.relief("stone", disc(2.14).difference(disc(2.0)), d-.25, d-.12, "holes")
    w.relief("stone", disc(2.14).difference(s.union_all(petals)), d-.38, d-.22, "holes")
    w.relief("glass", disc(1.8, 4), d-.4, d-.36, "none")
    w.relief("stone", disc(.62, 5).difference(disc(.42, 5)), d-.24, d-.1)
    w.relief("stone", disc(.42, 5), d-.24, d-.18, "none")
    for x, y in ((0, .22), (0, -.22), (.22, 0), (-.22, 0)):
        w.relief("dark", s.Point(c+x, h+y).buffer(.1, quad_segs=2), d-.18, d-.17, "none")
    for k in range(16):
        t = k*np.pi/8
        w.beam("stone", (c+.6*np.cos(t), h+.6*np.sin(t)), (c+1.72*np.cos(t), h+1.72*np.sin(t)), .11, .1, d-.18)
    for k in range(32):
        t = (k+.5)*np.pi/16
        w.bump("ledge", c+2.6*np.cos(t), h+2.6*np.sin(t), .13, d+.16, .05, 4)


def front(m, far):
    """The front between the towers, from the steps to the parapet."""
    w = wall(m, (0, 0), (WIDTH, 0))
    d, disc = NAVE, s.Point(MID, 10.05).buffer(2.3)
    doors = [(MID+k*4.42, 1.05 if k else 1.25, 5.2 if k else 5.5, .66 if k else .82) for k in (-1, 0, 1)]
    tall = [MID+k*4.36 for k in (-1, 1)]
    row = [MID+x for x in (-5.05, -3.25, -1.33, 0, 1.33, 3.25, 5.05)]
    holes = [arch(w, c, r, -.05, top, 10) for c, r, top, _ in doors] + [arch(w, c, .62, 7.6, 11.15, 8) for c in tall]
    holes += [arch(w, c, .4, 14.25, 15.85, 6) for c in row]
    if not far:
        holes.append(disc)
    face(w, "brick", s.box(T1-.05, FOOT, T2+.05, 16.6), holes, far, .45, d)
    wheel(w, MID, 10.05, far)
    for c, r, top, door in doors:
        if far:
            hood(w, c, r, .4, top, .3, d, .12)
            continue
        hood(w, c, r, .4, top, .3, d, .12)
        hood(w, c, r-.12, .4, top-.12, .12, d-.45, .3)
        hood(w, c, r-.24, .4, top-.24, .12, d-.45, .15)
        inner = arch(w, c, r-.24, .4, top-.24)
        leaf = s.box(c-door, .4, c+door, 3.85)
        w.relief("stone", inner.difference(leaf), d-.45, d-.4, "none")
        w.relief("dark", leaf, d-.45, d-.42, "none")
        frame = "wood" if c != MID else "white"
        for x in (-door, -.04, door-.08):
            w.box(frame, c+x, c+x+.08, .4, 3.0, d-.45, d-.36, (0, 1, 4))
        w.box(frame, c-door, c+door, 3.0, 3.12, d-.45, d-.34, (4,))
        if c != MID:
            for k in (-1, 1):
                w.box("wood", c+k*door/2-door/2+.12, c+k*door/2+door/2-.12, .4, 1.55, d-.45, d-.39, (1, 4))
                for x in (-.18, 0, .18):
                    w.box("wood", c+k*door/2+x-.04, c+k*door/2+x+.04, 1.5, 3.0, d-.45, d-.38, (0, 1, 4))
    for c in tall:
        hood(w, c, .62, 7.35, 11.15, .3, d, .1)
        if not far:
            hood(w, c, .44, 7.6, 10.97, .2, d-.45, .2)
            w.relief("glass", arch(w, c, .46, 7.6, 11.0), d-.45, d-.42, "none")
            for h in (8.2, 8.8, 9.4, 10.0, 10.5):
                w.box("dark", c-.44, c+.44, h-.02, h+.02, d-.42, d-.4, (0, 1, 4))
    for c in row:
        hood(w, c, .4, 14.15, 15.85, .22, d, .1)
        if not far:
            w.relief("glass", arch(w, c, .42, 14.2, 15.87, 6), d-.45, d-.36, "none")
            w.box("white", c-.03, c+.03, 14.2, 15.8, d-.36, d-.33, (0, 1, 4))
    # Pale strips, cut where a window is in the way
    strips = [(k*2.45, .4, 6.6) for k in (-1, 1)] + [(k*4.42, 5.5, 6.6) for k in (-1, 1)] + [(0, 5.8, 6.6)]
    strips += [(k*2.45, 7.2, 13) for k in (-1, 1)] + [(k*4.36, 11.45, 13) for k in (-1, 1)] + [(k*x, 14.1, 16.55) for k in (-1, 1) for x in (2.36, 4.2)]
    for x, lo, hi in strips:
        w.relief("stone", s.box(MID+x-.13, lo, MID+x+.13, hi).difference(disc.buffer(.55)), d, d+.07, "none" if far else "all")
    a, b = T1, T2
    for x in (a, MID-2.45, MID+2.45, b):                     # The stone foot between the doors
        x0, x1 = {a: (a, MID-4.42-1.35), b: (MID+4.42+1.35, b)}.get(x, (min(x, MID)+(1.55 if x > MID else -.52), max(x, MID)-(1.55 if x < MID else -.52)))
        w.box("stone", x0, x1, FOOT, 1.25, d-.1, d+.1, (0, 4))
    band = lambda name, lo, hi, out: w.box(name, a-.05, b+.05, lo, hi, d-.2, d+out, (4,))
    band("stone", 6.6, 6.9, .1)
    band("ledge", 6.9, 7.2, .34)
    band("ledge", 13.0, 13.14, .2)
    band("ledge", 13.92, 14.1, .3)
    band("ledge", 16.55, 16.75, .26)
    band("stone", 16.75, 17.25, .02)
    band("ledge", 17.25, 17.4, .2)
    if far:
        band("stone", 13.14, 13.92, .1)
    else:
        band("stone", 13.68, 13.92, .16)
        blocks(w, "stone", a, b, .34, .13, 13.14, 13.7, d-.02, d+.14)
        blocks(w, "dark", a, b, .68, .2, 16.85, 17.15, d+.0, d+.04)
        blocks(w, "stone", a, b, 1.36, .22, 16.75, 17.25, d, d+.12)
        corbels(w, a, b, 6.6, d)
        blocks(w, "ledge", a, b, .34, .16, 6.8, 6.92, d, d+.24)
    # Steps. The pavement falls to the south, so two more of them come out of the ground there.
    x0, x1 = T1+.02, T2-.02
    if far:
        w.sweep("stone", [(d-.1, .4), (1.0, .4), (2.9, -.62), (2.9, -1.5)][::-1], x0, x1)
    else:
        w.box("stone", x0, x1, FOOT, .4, d-.45, 1.0, (0, 4))
        for k in range(1, 6):
            w.box("stone", x0, x1, FOOT, .4-.15*k, .9, 1.0+.36*k, (0, 4))


def north(m, far):
    """The side in Bucknall Street: five bays with two rows of round windows."""
    w = wall(m, (SIDE, -DEEP), (SIDE, BACK))
    L = w.width
    bays = [x-DEEP for x in (5.55, 9.0, 12.45, 15.9, 19.35)]
    bays[0] += .2
    rows = [(2.5, 5.6), (7.35, 10.75)]
    holes = [arch(w, c, .74, lo, hi) for c in bays for lo, hi in rows]
    face(w, "brick", s.box(0, FOOT, L, EAVE), holes, far, .45)
    w.box("brick", 0, L, 6.75, 7.1, -.1, .16, (4,))
    w.box("brick", 0, L, 12.2, EAVE, -.1, .16, (4,))
    w.box("ledge", 0, L+.3, EAVE-.12, EAVE+.06, -.2, .34)
    if far:
        return
    for c in bays:
        for lo, hi in rows:
            w.relief("glass", arch(w, c, .76, lo-.02, hi+.02), -.45, -.42, "none")
            hood(w, c, .55, lo, hi-.19, .24, -.45, .2, name="brick")
            hood(w, c, .74, lo, hi, .14, 0, .09, False)
            w.box("stone", c-.95, c+.95, lo-.16, lo, -.45, .12, (4,))
            for h in np.arange(lo+.5, hi-.3, .5):
                w.box("dark", c-.55, c+.55, h-.015, h+.015, -.42, -.41, (0, 1, 4))
    edges = [0] + [(a+b)/2 for a, b in zip(bays, bays[1:])] + [L]
    for k, x in enumerate(edges):
        a, b = max(0, x-.42), min(L, x+.42)
        for lo, hi in ((FOOT, 6.75), (7.1, 12.2)):
            w.box("brick", a, b, lo, hi, -.05, .1, (0, 1, 4) if k else (0, 1, 4))
        if k < 5:
            for h in (6.3, 12.0):
                blocks(w, "brick", x+.45, edges[k+1]-.45, .3, .15, h-.18, h, 0, .1)
                w.box("brick", x+.42, edges[k+1]-.42, h, h+.45, -.05, .1, (4,))
            w.box("brick", x+.42, edges[k+1]-.42, FOOT, 1.15, -.05, .1, (4,))
            c = bays[k]
            w.relief("white", s.box(c-.42, -.1, c+.42, .62), .1, .12)
            w.relief("glass", s.box(c-.35, -.04, c+.35, .55), .12, .13, "none")


def dormer(w, c, half, far, lights=2):
    """A white window with sides and a roof of lead, in the slope over an eave."""
    w.box("slate", c-half-.12, c+half+.12, EAVE+.3, 15.3, -2.6, -.42, (0, 4))
    w.box("slate", c-half-.22, c+half+.22, 15.3, 15.42, -2.7, -.3)
    pane = s.box(c-half, EAVE+.55, c+half, 15.25)
    w.relief("white", pane, -.42, -.38)
    if far:
        w.relief("glass", pane.buffer(-.12, join_style="mitre"), -.38, -.35, "none")
        return
    for k in range(lights):
        for lo, hi in ((EAVE+.62, 14.3), (14.4, 15.18)):
            a = c-half+.08+k*(2*half-.08)/lights
            w.relief("glass", s.box(a, lo, a+(2*half-.08)/lights-.08, hi), -.38, -.37, "none")


def build(far=False):
    m = Model(MATERIALS)
    m.far = far
    for x0, x1 in ((T0, T1), (T2, WIDTH)):
        tower(m, x0, x1, far)
    front(m, far)
    north(m, far)
    # The body. It is a little smaller than the walls that stand in front of it.
    gap = .02 if far else .45
    block(m, "brick", T0+.4, SIDE-gap, BACK, NAVE-gap, FOOT, EAVE)
    block(m, "brick", T1-.3, T2+.3, -DEEP-1.5, NAVE-gap, EAVE-.1, 15.7, "slate")
    block(m, "brick", T1-.3, T2+.3, NAVE-.62, NAVE-.2, 15.6, 17.4, "ledge")
    ring = [at(SIDE+.25, -DEEP+.3), at(SIDE+.25, BACK-.2), at(T0+.4, BACK-.2), at(T0+.4, -DEEP+.3)]
    loft(m, "slate", ring, EAVE, shift(ring, [-1.15, -1.15, -1.0, 0]), FLAT, "slate")
    lower, upper = [(9.4, FLAT-.1), (18.5, FLAT-.1)], [(17.7, 16.5), (14.3, 17.5), (10.1, 16.5)]
    roof = wall(m, (0, -7), (WIDTH, -7))
    roof.relief("slate", s.Polygon(lower+upper), BACK+1.8+7, 0)
    # The west end, with one tall window near the corner, and the low yard behind it
    west = wall(m, (SIDE, BACK), (T0+.4, BACK))
    hole = arch(west, 3.0, .72, 7.4, 10.9)
    west.relief("glass", hole, 0, .03, "none")
    if not far:
        hood(west, 3.0, .72, 7.4, 10.9, .1, 0, .06, name="white")
    north_wall = wall(m, (SIDE, -DEEP), (SIDE, BACK))
    for x in (5.55, 9.0, 12.45, 15.9, 19.35):
        dormer(north_wall, x-DEEP+(.4 if x < 6 else 0), .68, far)
    dormer(west, 5.2, 1.3, far, 3)
    block(m, "brick", 8, SIDE-.3, BACK-.85, BACK+.1, FOOT, 5.4)
    # The strip beside the next house: pale slabs to the street, a yard and a stair behind it
    outline = s.Polygon([(e-E0, n-N0) for e, n in ((530071.71, 181404.18), (530083.08, 181383.09), (530063.04, 181373.73), (530051.42, 181393.61))])
    for name, d0, d1, y0, y1 in (("stone", -10, -.35, FOOT, 12.7), ("ledge", -9.5, -.9, 12.6, 15.6), ("brick", -18, -9.9, FOOT, 4.2), ("brick", BACK, -17.9, FOOT, 11.9)):
        yard = s.Polygon([at(-2, d0), at(T0+.5, d0), at(T0+.5, d1), at(-2, d1)]).intersection(outline)
        m.prism(name, list(yard.exterior.coords)[:-1], y0, y1, "slate")
    for parts in m.tris.values():
        for part in parts:
            part[..., 1] += LIFT
    return m


if __name__ == "__main__":
    here = Path(__file__).parent
    build().save(here / "bloomsbury-baptist-church.glb")
    build(True).save(here / "bloomsbury-baptist-church-far.glb")
