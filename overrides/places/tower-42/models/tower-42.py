"""Tower 42. Three leaves of the same plan, each turned by 120 degrees, hang on a core with three lobes.
OSM way/166431059 and its parts, from E533050 N181328, give the plan. The leaf and the lobe here are the mean of the
three of each, which lie within 0.5 m. The 1 m survey gives all roofs, and puts the tower 1.4 m further east than OSM.
The map puts the ground at 14.6 m above the sea here. The roofs of the leaves are 6.7 m apart, two floors. Photo 07 gives
the plant floors and the foot of the south leaf by counting floors. Photos 03 and 07 give the ribs: 11, 5 and 7 bays of
1.47 m, and 2 in every round corner. Photo 05 gives the roof with its three fans. The feet of the other two leaves and
the glass hall are partly guessed."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model

MATERIALS = {"glass": (0x46525E, .5, .12), "glass:blind": (0x776F62, .3, .2), "spandrel": (0x4B4744, .4, .35),
             "steel": (0xB4BABE, .55, .3), "dark": (0x22262A, .2, .55), "olive": (0x63644C, .3, .5),
             "stone": (0x9C968A, .05, .7), "roof": (0x5A4F4B, .05, .85)}
CENTRE = np.array([9.6, -4.1])
FLOOR, SLAB = 3.3, 155.6                       # The floors count down from the roof of the south leaf
FOOT, TOP = -3, 185.6
# Turn from the west leaf, roof, and soffit.
LEAVES = [(0, SLAB + 4*FLOOR, 20), (120, SLAB, SLAB - 39*FLOOR), (240, SLAB + 2*FLOOR, 24)]
PLANT = (8, 18, 28)                            # Floors with dark louvres, counted from the roof of the south leaf
DEEP, WIDE = .6, .38                           # A rib
# The west leaf from the middle of the core, along the tips of the ribs: the start, three round corners and the end.
QS, S0, P1, P2, P3, P4 = (1.35, 12.13), (2.49, 16.64), (.36, 19.87), (-18.52, 15.70), (-22.98, 6.24), (-17.37, -3.87)
LOBE = [(-13.19, 4.84), (-9.85, -.09), (-11.18, -4.90), (-2.44, -14.30)]


def turn(points, angle):
    a = np.radians(angle)
    return np.asarray(points, float) @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])


CORE = np.concatenate([turn(LOBE, a) for a in (0, 120, 240)])


def unit(v):
    return v / np.linalg.norm(v)


def normals(p, closed=False):
    """Which way is out at every point of a line that runs anticlockwise, so that all its sides move equally far."""
    d = np.diff(np.vstack([p, p[:1]]) if closed else p, axis=0)
    n = np.stack([d[:, 1], -d[:, 0]], -1) / np.linalg.norm(d, axis=1)[:, None]
    a = np.roll(n, 1, 0) if closed else np.vstack([n[:1], n])
    b = n if closed else np.vstack([n, n[-1:]])
    m = a + b
    return m / (1 + (a*b).sum(1))[:, None]


def wall(m, name, p, lo, hi, d=0, closed=False, back=False):
    """An upright band along a line, d out from it."""
    p = np.asarray(p, float)
    q = p + normals(p, closed)*d
    if closed:
        q = np.vstack([q, q[:1]])
    for a, b in zip(q, q[1:]):
        c = np.array([(a[0], lo, -a[1]), (b[0], lo, -b[1]), (b[0], hi, -b[1]), (a[0], hi, -a[1])])
        c = c[::-1] if back else c
        m.add(name, [c[[0, 1, 2]], c[[0, 2, 3]]])


def lid(m, name, ring, h, down=False):
    for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(ring).buffer(0))):
        c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
        c = c[::-1] if down else c
        m.add(name, [[(x, h, -y) for x, y in c]])


def rib(m, p, n, lo, hi, far):
    """One steel rib with a groove down its face. p is on the glass and n points out."""
    t = np.array([-n[1], n[0]])*WIDE/2
    a, b, c, d = p - t, p + t, p + t + n*DEEP, p - t + n*DEEP
    v = lambda q, h: (q[0], h, -q[1])
    faces = [[v(d, lo), v(c, lo), v(c, hi), v(d, hi)], [v(a, lo), v(d, lo), v(d, hi), v(a, hi)], [v(c, lo), v(b, lo), v(b, hi), v(c, hi)]]
    faces += [[v(a, hi), v(d, hi), v(c, hi), v(b, hi)], [v(b, lo), v(c, lo), v(d, lo), v(a, lo)]] if not far else []
    for f in faces:
        m.add("steel", [[f[0], f[1], f[2]], [f[0], f[2], f[3]]])
    if not far:
        g, h = p + n*(DEEP+.015) - t*.25, p + n*(DEEP+.015) + t*.25
        m.add("spandrel", [[v(g, lo), v(h, lo), v(h, hi)], [v(g, lo), v(h, hi), v(g, hi)]])


def leaf_line():
    """The glass of the west leaf. Gives its points, and every rib as (point, way out, bay)."""
    raw = np.array([S0, P1, P2, P3, P4])
    p = raw - normals(raw)*DEEP
    steps, line, ribs = 4, [p[0]], []
    corners = [(1, 1.9), (2, 2.5), (3, 2.5)]
    bays = {0: 1, 1: 11, 2: 5, 3: 7}
    arcs = []
    for k, r in corners:
        a, b = unit(p[k-1]-p[k]), unit(p[k+1]-p[k])
        half = np.arccos(np.clip(a @ b, -1, 1))/2
        cut = r/np.tan(half)
        mid = p[k] + unit(a+b)*r/np.sin(half)
        u, v = p[k]+a*cut, p[k]+b*cut
        t0, t1 = [np.arctan2(*(q-mid)[::-1]) for q in (u, v)]
        t1 = t1 + 2*np.pi if t1 < t0 else t1
        arc = [mid + r*np.array([np.cos(t), np.sin(t)]) for t in np.linspace(t0, t1, steps+1)]
        arcs.append(arc)
        line += arc
    line.append(p[4])
    starts = [p[0]] + [arc[-1] for arc in arcs]
    stops = [arc[0] for arc in arcs] + [p[4]]
    for k in range(4):
        a, b = starts[k], stops[k]
        n = np.array([unit(b-a)[1], -unit(b-a)[0]])
        for j in range(bays[k]+1):
            ribs.append((a + (b-a)*j/bays[k], n))
        if k < 3:                              # One rib in the middle of the round corner
            mid = arcs[k][steps//2]
            ribs.append((mid, unit(mid - (arcs[k][0]+arcs[k][-1])/2)))
    return np.array(line), ribs


LINE, RIBS = leaf_line()


def bands(lo, hi):
    """The floors between two heights: the height of the slab and whether it is a plant floor."""
    return [(SLAB - FLOOR*j, j in PLANT) for j in range(-6, 60) if lo < SLAB - FLOOR*j <= hi + .1]


def skin(m, line, ribs, lo, roof, rng, far):
    """Glass, spandrels and ribs of one leaf, or of a part of it."""
    top = roof + 1
    wall(m, "glass", line, lo, top)
    for z, plant in bands(lo, roof):
        if plant:
            wall(m, "dark", line, z-FLOOR-.3, z+.3, .05)
        if far:
            continue
        wall(m, "spandrel", line, max(lo, z-.6), min(top, z+.75), .03)
        if not plant:
            for (p, n), (q, w) in zip(ribs, ribs[1:]):
                if rng.random() < .16 and n @ w > .99:
                    h = z-.6 - rng.uniform(.5, 1.9)
                    if h > lo:
                        wall(m, "glass:blind", [p, q], h, z-.6, .04)
    if far:                                    # A pale line stands for the cap
        wall(m, "steel", line, top-.4, top, .05)
    else:
        wall(m, "spandrel", line, top-.4, top, .06)
    for p, n in ribs:
        rib(m, p, n, lo - (0 if far else .15), top+.3, far)


def leaf(m, k, rng, far):
    angle, roof, lo = LEAVES[k]
    before, after = LEAVES[k-1], LEAVES[(k+1) % 3]
    spin = lambda ribs: [(turn(p, angle), turn(n, angle)) for p, n in ribs]
    line = turn(LINE, angle)
    skin(m, line, spin(RIBS), lo, roof, rng, far)
    # Where the next leaf ends lower, the inner sides show above its roof.
    first, last = line[0], line[-1]
    qs, qe = turn(QS, angle), turn(LOBE[2], angle)
    for a, b, other in ((qs, first, before), (last, qe, after)):
        if other[1] < roof:
            n = np.array([unit(b-a)[1], -unit(b-a)[0]])
            skin(m, np.array([a, b]), [(a + (b-a)*j/3, n) for j in ((0, 1, 2) if other is before else (1, 2))], other[1]-.2, roof, rng, far)
    # The roof with its low wall, and the brown soffit.
    ring = np.vstack([line, turn([LOBE[2], LOBE[1], LOBE[0]], angle), turn(LOBE[3], angle+240)[None], qs[None]])
    lid(m, "roof", ring, roof)
    if not far:
        wall(m, "spandrel", line, roof, roof+1, -.3, back=True)
        for a, b in zip(line, line[1:]):
            n = np.array([unit(b-a)[1], -unit(b-a)[0]])
            c = [a, b, b-n*.3, a-n*.3]
            v = [(q[0], roof+1, -q[1]) for q in c]
            m.add("steel", [[v[0], v[1], v[2]], [v[0], v[2], v[3]]])
        wall(m, "dark", line, lo-.35, lo, -.25)
        lid(m, "roof", ring, lo-.35, True)
    else:
        lid(m, "roof", ring, lo, True)
    # The smooth stone strip between this leaf and the next.
    start = turn(LINE[0], angle+120)
    low, high = min(lo, after[2]), min(roof, after[1]) + .4
    strip = np.array([last, start])
    wall(m, "stone", strip, low, high, -.1)
    if not far:
        for z, _ in bands(low, high):
            wall(m, "spandrel", strip, z-.05, z+.05, -.07)
    c = np.array([last, start, qe])
    lid(m, "stone", c, high)
    lid(m, "roof", c, low, True)


def core(m, far):
    """Stone at the foot. The top is olive panels behind dark rods, with dark rings, louvres and three fans."""
    wall(m, "stone", CORE, FOOT, 60, closed=True)
    wall(m, "olive", CORE, SLAB-.5, TOP, closed=True)
    ring = np.vstack([CORE, CORE[:1]])
    if far:
        lid(m, "stone", CORE, TOP)
        for z in (161.6, 166.5, 171.4, 176.3, 181.2, 185.8):
            wall(m, "dark", CORE, z-.5, z+.5, .1, closed=True)
        return
    rng = np.random.default_rng(3)
    for z in (161.6, 166.5, 171.4, 176.3, 181.2, 185.6):
        wall(m, "dark", CORE, z-.15, z+.15, .3, closed=True)
    for a, b in zip(ring, ring[1:]):
        along, n = unit(b-a), np.array([unit(b-a)[1], -unit(b-a)[0]])
        w = np.linalg.norm(b-a)
        count = max(3, round(w/.78))
        for j in range(count):                 # The rods
            p = a + along*w*(j+.5)/count
            t = along*.09
            for q, r in ((p-t, p-t+n*.32), (p-t+n*.32, p+t+n*.32), (p+t+n*.32, p+t)):
                wall(m, "dark", [q, r], SLAB, TOP+.35)
        for z in (182.2, 177.3, 172.4, 162.6):  # Louvres of several sizes
            if w > 5 and rng.random() < .75:
                j = rng.integers(1, count-4)
                size = 5 if z > 182 else rng.integers(2, 4)
                p, q = a + along*w*j/count, a + along*w*min(j+size, count-.6)/count
                wall(m, "dark", [p, q], z, z+2.6, .05)
    # The rail and two hatches of the window cradle, in the bay between the south and the east lobe.
    a, b, c = turn(LOBE[:3], 120)
    p, q = b + unit(a-b)*4.6, b + unit(c-b)*3.6
    wall(m, "olive", [p, b, q], 172.6, 175.6, .55)
    for u, v in ((p, b), (b, q)):
        for f in ((.1, .42), (.58, .9)) if u is p else ((.2, .8),):
            wall(m, "dark", [u + (v-u)*f[0], u + (v-u)*f[1]], 173.2, 175, .6)
    lid(m, "stone", CORE, TOP-.05)
    wall(m, "stone", CORE, TOP-.6, TOP, .02, closed=True)
    wall(m, "dark", CORE*.9, TOP, TOP+1.1, closed=True)
    wall(m, "dark", CORE*.9, TOP, TOP+1.1, -.1, closed=True, back=True)
    for angle in (0, 120, 240):                # A fan in every lobe
        x = turn((.2, -10.2), angle)
        t = np.arange(16)*np.pi/8
        circle = np.stack([np.cos(t), np.sin(t)], -1)
        wall(m, "steel", x + circle*2.9, TOP, TOP+1.4, closed=True)
        wall(m, "steel", x + circle*2.5, TOP+.3, TOP+1.4, closed=True, back=True)
        for a, b in zip(circle, np.roll(circle, -1, 0)):
            v = [(q[0], TOP+1.4, -q[1]) for q in (x + a*2.9, x + b*2.9, x + b*2.5, x + a*2.5)]
            m.add("steel", [[v[0], v[1], v[2]], [v[0], v[2], v[3]]])
        lid(m, "dark", x + circle*2.52, TOP+.35)
        for j in range(6):
            g = np.radians(60*j + 20)
            u, w = np.array([np.cos(g), np.sin(g)]), np.array([-np.sin(g), np.cos(g)])
            lid(m, "steel", [x + u*.5 - w*.18, x + u*2.4 - w*.42, x + u*2.4 + w*.42, x + u*.5 + w*.18], TOP+.8)
        lid(m, "steel", x + circle*.6, TOP+.95)
    m.prism("stone", [(-2.6, -2), (2.6, -2), (2.6, 2), (-2.6, 2)], TOP-.1, TOP+1.2, "roof")
    for x, y, h in ((3.8, 1, 3.2), (-3.6, 2.5, 4), (-1, -4.8, 2.6)):
        m.prism("steel", [(x-.09, y-.09), (x+.09, y-.09), (x+.09, y+.09), (x-.09, y+.09)], TOP, TOP+h)


def hall(m, far):
    """The glass hall in the west. Its roof falls away from the tower, as photo 05 shows. OSM gives 12 m."""
    ring = np.array([(-33.67, 5.82), (-21.66, -3.8), (-8.19, -11.75), (2, -8), (3, 10), (1.39, 14.48), (-14.2, 20.99),
                     (-24.34, 24.3), (-27.73, 20.76), (-32.36, 12.06)]) - CENTRE
    away = np.array([.894, -.447])
    first = min(ring @ away)
    top = lambda p: 10.2 + .17*(p @ away - first)
    v = lambda p, h: (p[0], h, -p[1])
    outer = [ring[k] for k in (5, 6, 7, 8, 9, 0, 1, 2)]
    for a, b in zip(outer, outer[1:]):
        along, w = unit(b-a), np.linalg.norm(b-a)
        n = np.array([along[1], -along[0]])
        m.add("glass", [[v(a, FOOT), v(b, FOOT), v(b, top(b))], [v(a, FOOT), v(b, top(b)), v(a, top(a))]])
        up = np.array([0, 1., 0])
        m.beam("steel", v(a, top(a)-.2), v(b, top(b)-.2), .6, .5, unit(np.cross(np.subtract(v(b, top(b)), v(a, top(a))), up)))
        if far:
            continue
        count = max(1, round(w/2.4))
        for j in range(count+1):
            p = a + along*w*j/count
            if 0 < j < count:
                wall(m, "steel", [p - along*.06, p + along*.06], 0, top(p)-.3, .06)
            if j % 2 == 0 and w > 8:           # Round posts in front of the glass carry the roof
                t = np.arange(8)*np.pi/4
                wall(m, "steel", p - n*.35 + np.stack([np.cos(t), np.sin(t)], -1)*.22, FOOT, top(p)-.3, closed=True)
        for z in (3.2, 6.4):
            wall(m, "steel", [a, b], z-.08, z+.08, .05)
    for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(ring))):
        c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
        m.add("glass", [[v(p, top(p)) for p in c]])
    if not far:                                # Glazing bars down the slope
        shape, side = s.Polygon(ring), np.array([.447, .894])
        for x in np.arange(-40, 40, 2.4):
            cut = shape.intersection(s.LineString([side*x - away*60, side*x + away*60]))
            for part in s.get_parts(cut):
                if part.length > 1:
                    a, b = np.asarray(part.coords)[[0, -1]]
                    m.beam("steel", v(a, top(a)+.05), v(b, top(b)+.05), .14, .12, np.array([0, 1., 0]))


def tower(far):
    # From afar one colour stands for the windows and the spandrels.
    m = Model({**MATERIALS, "glass": (0x3E444A, .45, .24), "olive": (0x4F503D, .25, .55)} if far else MATERIALS)
    rng = np.random.default_rng(42)
    for k in range(3):
        leaf(m, k, rng, far)
    core(m, far)
    hall(m, far)
    for parts in m.tris.values():
        for k, part in enumerate(parts):
            parts[k] = part + [CENTRE[0], 0, -CENTRE[1]]
    return m


for far in (False, True):
    tower(far).save(Path(__file__).with_name("tower-42-far.glb" if far else "tower-42.glb"))
