"""Principal Tower, three slim blocks side by side with round corner balconies and dark bands at every floor.

OSM way/679575406 and its parts give the plan. The survey gives the roofs of the middle and the north block, 163 and
122.4 m. Photo 04 has 40 floors over the hall in the south block, and photo 01 has 5 floors from its roof to the glass top
and 10 from the roof of the north block. That makes 3.3 m for a floor. Photos 03 and 04 give the bronze panels and
windows of the long sides, 01 and 05 the ends. u runs along the south side and v to the north, 13.81 degrees off the grid."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model, Wall

MATERIALS = {"glass": (0x93A5B0, .5, .1), "glass:dark": (0x39444A, .4, .12), "glass:top": (0x9CC6CE, .4, .1),
             "band": (0x443B35, .3, .55), "bronze": (0x866A4B, 0, .7), "soffit": (0x7A7168, 0, .8),
             "rail": (0x9FB0B2, .2, .2), "roof": (0x74726E, 0, .9)}
HALL, FLOOR, FOOT = 6.9, 3.3, -3
NORTH, SOUTH, TOP = 35, 40, 45                # The floors where each block ends
CROWN, WALL = 163.1, .45                      # The top, and how far the walls lie behind the bands
WEST, EAST, V0, V1, V2, V3 = -15.65, 15.6, -12.34, -4.63, 6.17, 12.45
S0, S1, N0, N1 = -12.87, 12.87, -10.34, 11.2  # The ends of the south and the north block
R, DEEP = 2.5, 2.9                            # The round corners of the slabs, and the size of a balcony
C, B, G, D, W = "band", "bronze", "glass", "glass:dark", "window"
level = lambda k: HALL + FLOOR*k


def rounded(x0, y0, x1, y1, r, n):
    """A box with round corners. r names the radius of each corner from the south west, anticlockwise."""
    ring = []
    for (cx, cy, a), q in zip(((x0, y0, 180), (x1, y0, 270), (x1, y1, 0), (x0, y1, 90)), r):
        x, y = cx + (q if cx == x0 else -q), cy + (q if cy == y0 else -q)
        t = np.radians(np.linspace(a, a+90, n+1 if q else 1))
        ring += [(x + q*np.cos(v), y + q*np.sin(v)) for v in t] if q else [(cx, cy)]
    return s.Polygon(ring)


def plan(k, n=4):
    """The edge of the slab, the walls behind it and the balconies in the corners, for the floor k."""
    slabs, walls, open_ = [rounded(WEST, V1, EAST, V2, (R,)*4, n)], [s.box(WEST+WALL, V1+WALL, EAST-WALL, V2-WALL)], []
    for x0, x1 in ((WEST-1, WEST+DEEP), (EAST-DEEP, EAST+1)):
        open_ += [s.box(x0, V1-.1, x1, V1+2.2), s.box(x0, V2-2.2, x1, V2+.1)]
    if k <= SOUTH:
        slabs.append(rounded(S0, V0, S1, 0, (R, R, 0, 0), n))
        walls.append(s.box(S0+WALL, V0+WALL, S1-WALL, 0))
        open_ += [s.box(S0-1, V0-1, S0+DEEP, V0+DEEP), s.box(S1-DEEP, V0-1, S1+1, V0+DEEP)]
    if k <= NORTH:
        slabs.append(rounded(N0, 0, N1, V3, (0, 0, R, R), n))
        walls.append(s.box(N0+WALL, 0, N1-WALL, V3-WALL))
        open_ += [s.box(N0-1, V3-2.7, N0+DEEP, V3+1), s.box(N1-DEEP, V3-2.7, N1+1, V3+1)]
    slab, wall, open_ = s.union_all(slabs), s.union_all(walls), s.union_all(open_)
    core = wall.difference(open_)
    # The blocks beside a corner keep their own walls.
    if k <= SOUTH:
        core = core.union(s.box(S0+WALL, V0+DEEP, S1-WALL, 0))
    if k <= NORTH:
        core = core.union(s.box(N0+WALL, 0, N1-WALL, V3-2.7))
    clean = lambda p: s.geometry.polygon.orient(p.simplify(.01))
    return clean(slab), clean(core), open_


def edges(p):
    c = np.array(p.exterior.coords)
    return list(zip(c, c[1:]))


def flat(m, name, shape, h, up=True):
    """A level face, seen from above or from below."""
    for p in s.get_parts(shape):
        if p.geom_type == "Polygon" and p.area > .01:
            for t in s.get_parts(s.constrained_delaunay_triangles(p)):
                c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
                m.add(name, [[(x, h, -y) for x, y in (c if up else c[::-1])]])


def skirt(m, name, a, b, h0, h1, both=False):
    """An upright face from a to b, with the building on its left hand."""
    p, q, r, t = (a[0], h0, -a[1]), (b[0], h0, -b[1]), (b[0], h1, -b[1]), (a[0], h1, -a[1])
    m.add(name, [[p, q, r], [p, r, t]])
    if both:
        m.add(name, [[p, r, q], [p, t, r]])


def pattern(a, b, k):
    """What stands along a wall, as (kind, width)."""
    length = np.hypot(*(b-a))
    level_, upright = abs(a[1]-b[1]) < .01, abs(a[0]-b[0]) < .01
    y, x = a[1], a[0]
    if level_ and length > 12:
        if abs(y - V0 - WALL) < .01:          # South block, from the west
            row = [(W, 1.4), (B, 2.6), (W, 4.7), (B, 2.6), (W, 4.7), (B, 2.8), (W, 1.14)]
        elif abs(y - V3 + WALL) < .01:        # North block, from the east
            row = [(W, 1.3), (B, 2.2), (W, 4.1), (B, 2.2), (W, 4.1), (B, 1.84)]
        elif y > 0:                           # Middle block over the north one, with a dark part in the top six floors
            row = [(W, 4.65), (B, 2.4), (W, 4.75), (B, 2.5), (C if k >= TOP-6 else W, 4.5), (B, 1.85), (W, 4.8)]
        else:                                 # Middle block over the south one, with wide balconies
            row = [(W, 1.6), (B, 1), (D, 14.6), (B, 3.1), (W, 5.15)]
        share = length / sum(w for _, w in row)
        return [(n, w*share) for n, w in row]
    if upright and abs(abs(x) - 15.2) < .1:   # Ends of the middle block
        return [(G, length)]
    if upright and length > 3 and V0 < min(a[1], b[1]) and abs(x) > 10:
        return [(G, length)]                  # Ends of the two others
    return [(D, length)]


def wall(m, a, b, k, h0, h1, rng):
    """One floor of a wall. Bronze panels stand out from the windows by the depth of a sill."""
    a, b = np.array(a), np.array(b)
    f = Wall(m, a, b, (a+b)/2 + np.array([a[1]-b[1], b[0]-a[0]])*.01)
    at = lambda q: a + (b-a)*q/f.length
    q = 0
    for kind, w in pattern(a, b, k):
        p, r = at(q), at(q+w)
        out = f.out*.1
        if kind == W:
            c = at(q + w*.5)
            skirt(m, B, p+out, r+out, h0, h0+.95)
            for i, j in ((p, c), (c, r)) if w > 3 else ((p, r),):
                skirt(m, G if rng.random() < .7 else D, i, j, h0+.95, h1)
            for x in (0, .5, 1) if w > 3 else (0, 1):
                e = min(max(q + w*x, q+.06), q+w-.06)
                skirt(m, C, at(e-.06)+out*.6, at(e+.06)+out*.6, h0+.95, h1)
            skirt(m, C, p+out*.5, r+out*.5, h1-.72, h1-.6)
        elif kind == B:
            skirt(m, B, p+out, r+out, h0, h1)
        elif kind == C:
            skirt(m, C, p+out, r+out, h0, h1)
        else:
            n = max(1, round(w/3))
            for i in range(n):
                skirt(m, kind if kind == D or rng.random() < .75 else D, at(q+w*i/n), at(q+w*(i+1)/n), h0, h1)
            for i in range(1 if w < 2 else 0, n+(w > 2)):
                e = min(max(q + w*i/n, q+.07), q+w-.07)
                skirt(m, C, at(e-.07)+out*.6, at(e+.07)+out*.6, h0, h1)
            if kind == G:
                skirt(m, C, p+out*.6, r+out*.6, h1-.72, h1-.6)
        q += w


def floor(m, k, rng):
    slab, core, open_ = plan(k)
    h = level(k)
    ring = slab.difference(core.buffer(-.02, join_style="mitre"))
    flat(m, "soffit", ring, h-.5, False)
    flat(m, "roof", ring, h)
    for a, b in edges(slab):
        skirt(m, C, a, b, h-.5, h)
    # A second band runs round everything just above the first.
    thin = slab.buffer(-.04, join_style="mitre")
    for a, b in edges(thin):
        skirt(m, C, a, b, h+.18, h+.42)
    if k < TOP:
        rail = thin.exterior.intersection(open_)
        for line in s.get_parts(s.line_merge(rail) if rail.geom_type != "LineString" else rail):
            c = np.array(line.coords)
            for a, b in zip(c, c[1:]):
                skirt(m, "rail", a, b, h+.42, h+1.1, True)
    if k < TOP:
        walls = plan(k+1)[1]
        for a, b in edges(walls):
            wall(m, a, b, k+1, h, h+FLOOR-.5, rng)


def columns(m):
    """The dark strips between the blocks run down to the ground."""
    for x, side in ((S0, 1), (S1, -1)):
        m.prism(C, [(x, V1-1.15), (x+side*1.2, V1-1.15), (x+side*1.2, V1-.1), (x, V1-.1)], FOOT, level(SOUTH)+.6)
    for x, side in ((N0, 1), (N1, -1)):
        m.prism(C, [(x, V2+.1), (x+side*1.2, V2+.1), (x+side*1.2, V2+1.05), (x, V2+1.05)], FOOT, level(NORTH)+.6)


def terrace(m, k, south, far=False):
    """The roof of a low block: a floor, a glass balustrade, and a thin dark canopy that hangs from the middle block."""
    y, out = (V1, -1) if south else (V2, 1)
    x0, x1, edge = (S0, S1, V0) if south else (N0, N1, V3)
    h = level(k)
    ring = rounded(x0, min(y, edge), x1, max(y, edge), (R, R, 0, 0) if south else (0, 0, R, R), 1 if far else 5)
    flat(m, "roof", ring, h+.02 if not far else h)
    c0, c1, e = x0+.8, x1-.8, y + out*(4.9 if south else 4.2)
    canopy = rounded(c0, min(y, e), c1, max(y, e), (1.6, 1.6, 0, 0) if south else (0, 0, 1.6, 1.6), 1 if far else 4)
    c = np.array(canopy.exterior.coords)
    m.prism(C, c, h+FLOOR-.35, h+FLOOR)
    flat(m, C, canopy, h+FLOOR-.35, False)
    if far:
        return
    for a, b in edges(s.geometry.polygon.orient(ring.buffer(-.1))):
        if abs(a[1]-y) > .3 or abs(b[1]-y) > .3:
            skirt(m, "rail", a, b, h+.42, h+1.15, True)
    for x in np.linspace(c0+1.8, c1-1.8, 6):     # Slats on the canopy
        m.hexa(C, [(x-.1, h+FLOOR, -y), (x+.1, h+FLOOR, -y), (x+.1, h+FLOOR, -e+out*-.6), (x-.1, h+FLOOR, -e+out*-.6),
                   (x-.1, h+FLOOR+.18, -y), (x+.1, h+FLOOR+.18, -y), (x+.1, h+FLOOR+.18, -e+out*-.6), (x-.1, h+FLOOR+.18, -e+out*-.6)], (0,))


def wide_balconies(m, far=False):
    """The deep balconies on the south side of the middle block, over the low block. Photo 01 has four of them."""
    for k in range(SOUTH+2, TOP+1):
        h = level(k)
        p = rounded(-11.4, V1-2.6, 4.2, V1+.3, (2, 2, 0, 0), 1 if far else 4)
        m.prism(C, p.exterior.coords, h-.5, h, "roof")
        flat(m, "soffit", p, h-.5, False)
        if far:
            continue
        for a, b in edges(s.geometry.polygon.orient(p.buffer(-.06))):
            if max(a[1], b[1]) < V1+.1 or abs(a[1]-b[1]) > .5:
                skirt(m, C, a, b, h+.18, h+.42, True)
                skirt(m, "rail", a, b, h+.42, h+1.1, True)


def crown(m, far=False):
    """Two floors behind plain glass, dark panels in the middle of the north side, and a flat roof that stands out."""
    h, top = level(TOP), CROWN-.55
    mid = (h+top)/2
    ring = rounded(WEST+.25, V1+.25, EAST-.25, V2-.25, (1.4,)*4, 1 if far else 4)
    for a, b in edges(s.geometry.polygon.orient(ring)):
        a, b = np.array(a), np.array(b)
        n = max(1, round(np.hypot(*(b-a))/2.35))
        for i in range(n):
            p, q = a + (b-a)*i/n, a + (b-a)*(i+1)/n
            c = (p+q)/2
            north, south = c[1] > V2-.4, c[1] < V1+.4
            shut = (north and -5.5 < c[0] < 5.5) or (south and i in (2, 5, 6, 9))
            if far:
                skirt(m, C if shut else "glass:top", p, q, h, top)
                continue
            skirt(m, C if shut else "glass:top", p, q, h, top)
            along = (q-p)/np.hypot(*(q-p))
            out = np.array([along[1], -along[0]])*.05
            if n > 1:
                skirt(m, C, p+out-along*.05, p+out+along*.05, h, top)
            skirt(m, C, p+out, q+out, mid-.08, mid+.08)
    lid = rounded(WEST-.05, V1-.05, EAST+.05, V2+.05, (1.7,)*4, 1 if far else 4)
    m.prism(C, lid.exterior.coords, top, CROWN, "roof")
    flat(m, "soffit" if not far else C, lid, top, False)
    m.prism(C, s.box(-6, V2-3, 5.8, V2+.05).exterior.coords, CROWN-.1, CROWN+.35)
    # The survey has machines up to 3 m high near the middle of the roof.
    m.prism(C, s.box(-4.4, -.6, -1.2, 1.2).exterior.coords, CROWN-.1, CROWN+2.6)
    if not far:
        m.beam(C, (-2.8, CROWN+2.4, .3), (-9.5, CROWN+3.2, -2.5), .35, .35, (0, 1, 0))


def hall(m, rng):
    """The tall ground floor. Photo 04 shows glass with bronze piers to the south and a dark wall to the east. The
    west and the north side are guessed to be the same."""
    core = plan(0)[1]
    for a, b in edges(core):
        a, b = np.array(a), np.array(b)
        length = np.hypot(*(b-a))
        along = (b-a)/length
        out = np.array([along[1], -along[0]])
        ends = abs(along[0]) < .1 and length > 3
        n = max(1, round(length/2.4))
        skirt(m, C if ends else D if length > 12 else G, a, b, FOOT, HALL-.5)
        if ends:                               # Stone panels with open joints, and a band over them
            for i in range(1, n):
                p = a + (b-a)*i/n + out*.03
                skirt(m, B, p-along*.05, p+along*.05, FOOT, HALL-.5)
            for z in (2.3, 4.6):
                skirt(m, B, a+out*.03, b+out*.03, z-.05, z+.05)
            continue
        if length < 12:
            skirt(m, C, a+out*.05, b+out*.05, 3.1, 3.25)
            continue
        row, q = pattern(a, b, 0), 0
        for kind, w in row:
            p, r = a+along*q, a+along*(q+w)
            if kind == B:                      # Piers of bronze between the windows
                c = [p, r, r+out*.35, p+out*.35]
                m.prism(B, [c[3], c[2], c[1], c[0]], FOOT, HALL-.5)
            else:
                skirt(m, C, p+out*.05, r+out*.05, 3.1, 3.3)
                skirt(m, C, p+out*.05, r+out*.05, FOOT, .35)
                for i in range(1, max(1, round(w/1.5))):
                    e = p + along*w*i/round(w/1.5) + out*.07
                    skirt(m, C, e-along*.06, e+along*.06, 0, HALL-.5)
            q += w
    # A canopy over the way in, on the south side under the first window. No photo shows it, so it is a guess.
    x0, x1 = -5.6, -.2
    m.prism(C, [(x0, V0-1.4), (x1, V0-1.4), (x1, V0+.4), (x0, V0+.4)], 3.3, 3.6)
    flat(m, "soffit", s.box(x0, V0-1.4, x1, V0+.4), 3.3, False)


def far_side(m, a, b, k0, k1, kind):
    """A side of the simple model: upright strips for panels and glass, and one dark band on every floor."""
    a, b = np.array(a), np.array(b)
    length = np.hypot(*(b-a))
    out = np.array([b[1]-a[1], a[0]-b[0]])/length*.06
    # Wider panels stand for the bronze sills that only the full model has.
    row, q = [(n, w*1.5 if n == B else w) for n, w in kind] if isinstance(kind, list) else [(kind, length)], 0
    total = sum(w for _, w in row)
    low = FOOT if k0 == 0 else level(k0)
    for name, w in row:
        p, r = a + (b-a)*q/total, a + (b-a)*(q+w)/total
        skirt(m, D if name == W else name, p, r, low, level(k1))
        q += w
    for k in range(k0, k1+1):
        skirt(m, C, a+out, b+out, level(k)-.5, level(k)+.45)


def simple():
    m = Model({**MATERIALS, "glass": (0x6A7982, .5, .15), "glass:dark": (0x5A656B, .4, .15), "bronze": (0x7A5E40, 0, .7), "soffit": (0x696A67, .1, .6)})
    for top, box, corners in ((TOP, (WEST, V1, EAST, V2), 4), (SOUTH, (S0, V0, S1, V1), 2), (NORTH, (N0, V2, N1, V3), 2)):
        x0, y0, x1, y1 = box
        c = 1.7
        if top == TOP:
            ring = [(x0+c, y0), (x1-c, y0), (x1, y0+c), (x1, y1-c), (x1-c, y1), (x0+c, y1), (x0, y1-c), (x0, y0+c)]
        elif top == SOUTH:
            ring = [(x0+c, y0), (x1-c, y0), (x1, y0+c), (x1, y1), (x0, y1), (x0, y0+c)]
        else:
            ring = [(x0, y0), (x1, y0), (x1, y1-c), (x1-c, y1), (x0+c, y1), (x0, y1-c)]
        for a, b in zip(ring, ring[1:]+ring[:1]):
            a, b = np.array(a), np.array(b)
            length = np.hypot(*(b-a))
            slope = abs(a[0]-b[0]) > .1 and abs(a[1]-b[1]) > .1
            south, north = a[1] == b[1] == y0, a[1] == b[1] == y1
            if (top == SOUTH and north) or (top == NORTH and south):
                continue
            if slope:
                far_side(m, a, b, 0, top, "soffit")
            elif south or north:
                k0 = 0 if top != TOP else SOUTH if south else NORTH
                w = lambda p, q: pattern(np.array([p, q]), np.array([p+20, q]), 9)
                if top == SOUTH:
                    row = [(D, 1.2), *w(0, V0+WALL), (D, 1.2)]
                elif top == NORTH:
                    row = [(D, 1.2), *w(0, V3-WALL), (D, 1.2)]
                else:
                    row = [(D, 1.2), *pattern(np.array([0, y0+WALL if south else y1-WALL]), np.array([20, y0+WALL if south else y1-WALL]), 44), (D, 1.2)]
                far_side(m, a, b, k0, top, row)
                if k0:                         # Behind the low blocks, to close the gap at their ends
                    skirt(m, D, a, b, FOOT, level(k0))
            else:
                far_side(m, a, b, 0, top, "glass")
        if top != TOP:
            terrace(m, top, top == SOUTH, True)
    crown(m, True)
    return m


def turned(m):
    """From the axes of the tower to the grid."""
    t = np.radians(-13.81)
    c, z = np.cos(t), np.sin(t)
    for parts in m.tris.values():
        for i, part in enumerate(parts):
            x, y = part[..., 0], -part[..., 2]
            parts[i] = np.stack([c*x - z*y, part[..., 1], -(z*x + c*y)], -1)
    return m


def full():
    m = Model(MATERIALS)
    rng = np.random.default_rng(50)
    hall(m, rng)
    for k in range(TOP+1):
        floor(m, k, rng)
    columns(m)
    terrace(m, SOUTH, True)
    terrace(m, NORTH, False)
    wide_balconies(m)
    crown(m)
    return m


here = Path(__file__)
turned(full()).save(here.with_suffix(".glb"))
turned(simple()).save(here.with_name(here.stem + "-far.glb"))
