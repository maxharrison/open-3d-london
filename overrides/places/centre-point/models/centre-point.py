"""Centre Point. A slim slab with two bowed long sides, folded like a screen: every upright stands out, the beams between
them bend in at the middle of each window, and the corners are folded windows.
OSM way/41117907, from E529868 N181353, gives the plan: the corners, the bow and the glass strip in both ends. The 1 m
survey gives the roof at 139 m above the sea and the plant at 141 m, with the ground at 25.6 m. Photo 09 gives 15 uprights
on a long side, photos 00 and 01 give 32 floors above the tall one, and photo 09 their height of 3 m. Photos 01, 07 and
08 give the double band at the foot, the screen of fins in the west and the legs at the corners. The legs in the
middle of the long sides are a guess. The sign on the roof is left out."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model

MATERIALS = {"concrete": (0xC6BCAB, 0, .8), "glass": (0x4E5F69, .5, .1), "glass:blind": (0x929C96, .3, .2),
             "frame": (0xB4B8B9, .4, .4), "dark": (0x25282B, .2, .5), "leg": (0x958C7F, 0, .9),
             "roof": (0x55575A, .05, .9), "plant": (0x9CA0A1, .2, .6)}
FOOT = -3
BASE, SILL, FIRST, FLOOR, FLOORS = 6.3, 8.5, 13.3, 3, 32     # Under the bands, the tall floor, the beam above it
TOP = FIRST + FLOOR*FLOORS                                   # The last beam
SLAB, ROOF = TOP + 3.3, 113.4
DEEP, BEND = .75, .35                          # From the uprights in to the glass, and to the bend of a beam
SIDE = 15                                      # Uprights on a long side
EAST = [(5.8, -18.06), (7.14, -19.09), (11.83, -16.31), (1.45, 21.04), (-4.17, 21.11), (-4.34, 19.96)]
WEST = [(-6.53, 19.41), (-7.33, 20.33), (-12.43, 17.53), (-2.23, -20.51), (3.47, -20.18), (3.92, -18.6)]
BOW = 1.15                                     # How far the middle of a long side stands out


def unit(v):
    return v / np.linalg.norm(v)


def right(v):
    """Out of the building, for a line that runs round it anticlockwise."""
    return np.array([v[1], -v[0]]) / np.linalg.norm(v)


def v(p, h):
    return np.array([p[0], h, -p[1]])


def face(m, name, *corners):
    """A flat shape. The corners run anticlockwise seen from outside."""
    m.add(name, [[corners[0], corners[k], corners[k+1]] for k in range(1, len(corners)-1)])


def wall(m, name, line, lo, hi, back=False):
    for a, b in zip(line, line[1:]):
        a, b = (b, a) if back else (a, b)
        face(m, name, v(a, lo), v(b, lo), v(b, hi), v(a, hi))


def lid(m, name, shape, h, down=False):
    for t in s.get_parts(s.constrained_delaunay_triangles(shape)):
        c = [v(p, h) for p in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
        face(m, name, *(c[::-1] if down else c))


def shift(line, d):
    """Move a line out by d, with its corners kept sharp."""
    line = np.asarray(line, float)
    n = np.array([right(b-a) for a, b in zip(line, line[1:])])
    a, b = np.vstack([n[:1], n]), np.vstack([n, n[-1:]])
    return line + d*(a+b)/(1 + (a*b).sum(1))[:, None]


def arc(a, b, n):
    """Points on a bowed side at the uprights, .58 of a bay from both corners."""
    f = np.concatenate([[0], (np.arange(n)+.58)/(n+.16), [1]])
    return a + (b-a)*f[:, None] + right(b-a)*(BOW*4*f*(1-f))[:, None]


def run(corners):
    """One of the two folded fronts, from glass strip to glass strip. Gives the kind and place of every point:
    P an end pier, F a folded corner, M an upright."""
    p = np.array(corners, float)
    along = lambda a, b, f: a + (b-a)*f
    points = [("P", p[0]), ("F", p[1]), ("M", along(p[1], p[2], .27)), ("M", along(p[1], p[2], .73)), ("F", p[2])]
    points += [("M", q) for q in arc(p[2], p[3], SIDE)[1:-1]] + [("F", p[3])]
    points += [("M", along(p[3], p[4], .27)), ("M", along(p[3], p[4], .73)), ("F", p[4]), ("P", p[5])]
    return [k for k, _ in points], np.array([q for _, q in points])


RUNS = [run(EAST), run(WEST)]


def panes(kinds, points):
    """The line of the glass. It comes closer to the front in the folded corners."""
    near, deep = shift(points, -.45), shift(points, -DEEP)
    return np.array([a if k == "F" else b for k, a, b in zip(kinds, near, deep)])


def folded(kinds, points, d=0):
    """The front of a beam and the line of the glass behind it, with the bend in the middle of every bay."""
    out, glass = shift(points, d), panes(kinds, points)
    front, back = [out[0]], [glass[0]]
    for k in range(1, len(points)):
        if kinds[k] == kinds[k-1] == "M":
            a, b = out[k-1], out[k]
            front.append((a+b)/2 - right(b-a)*BEND)
            back.append((glass[k-1]+glass[k])/2)
        front.append(out[k])
        back.append(glass[k])
    return np.array(front), np.array(back)


def beam(m, front, back, h):
    """Square at the front. The top and the underside slope to the window."""
    for a, b, c, d in zip(front, front[1:], back[1:], back):
        face(m, "concrete", v(a, h-.3), v(b, h-.3), v(b, h+.25), v(a, h+.25))
        face(m, "concrete", v(a, h+.25), v(b, h+.25), v(c, h+.38), v(d, h+.38))
        face(m, "concrete", v(d, h-.55), v(c, h-.55), v(b, h-.3), v(a, h-.3))


def upright(m, p, n, lo, hi):
    """Narrow at the front and wide at the glass."""
    t = np.array([-n[1], n[0]])
    line = [p - n*DEEP - t*.37, p + n*.02 - t*.18, p + n*.02 + t*.18, p - n*DEEP + t*.37]
    wall(m, "concrete", line, lo, hi)


def bars(m, a, b, lo, hi, h):
    """One light upright bar in the middle of a window, and bars across at the heights h."""
    n, along = right(b-a), unit(b-a)
    q = (a+b)/2 + n*.05
    wall(m, "frame", [q - along*.05, q + along*.05], lo, hi)
    for z in h:
        wall(m, "frame", [a + n*.04, b + n*.04], z-.05, z+.05)


def front(m, kinds, points, rng):
    glass = panes(kinds, points)
    line, back = folded(kinds, points)
    wall(m, "glass", glass, SILL-.4, TOP)
    for k in range(FLOORS+1):
        beam(m, line, back, FIRST + k*FLOOR)
    for k, kind in enumerate(kinds):
        if kind == "M":
            upright(m, points[k], right(points[k+1]-points[k-1]), SILL-.1, TOP)
    # The end piers beside the glass strips.
    for p, q in ((points[0], points[1]), (points[-1], points[-2])):
        e = unit(q-p)*.55
        n = right(q-p) if p is points[0] else right(p-q)
        ring = [p - n*(DEEP+.4), p, p+e, p + e*1.3 - n*DEEP] if p is points[0] else [p + e*1.3 - n*DEEP, p+e, p, p - n*(DEEP+.4)]
        wall(m, "concrete", ring, SILL-.1, TOP)
    levels = [FIRST + k*FLOOR for k in range(FLOORS)]
    for k in range(len(points)-1):
        a, b = glass[k], glass[k+1]
        whole = kinds[k] == kinds[k+1] == "M"
        n, w = right(b-a), np.linalg.norm(b-a)
        if whole:
            bars(m, a, b, SILL, TOP, ())
        for h in levels:
            if whole or w > 1:
                wall(m, "frame", [a + n*.04, b + n*.04], h+.75, h+.85)
        wall(m, "frame", [a + n*.04, b + n*.04], SILL+.9, SILL+1)
        wall(m, "frame", [a + n*.04, b + n*.04], SILL+3, SILL+3.1)
        for h in levels:                       # Drawn blinds
            if whole and rng.random() < .3:
                wall(m, "glass:blind", [a + n*.025, b + n*.025], h+.38 + rng.choice([0, 0, 1]), h+2.5)
    for k, kind in enumerate(kinds):           # The bar in a folded corner
        if kind == "F":
            c, t = glass[k], unit(unit(points[k+1]-points[k]) - unit(points[k]-points[k-1]))
            side = np.array([-t[1], t[0]])
            q = c - t*.07
            ring = [q - side*.07, q + side*.07]
            wall(m, "frame", ring if right(ring[1]-ring[0]) @ t < 0 else ring[::-1], SILL, TOP)
    # The double band at the foot.
    out, _ = folded(kinds, points, .08)
    deep = folded(kinds, points, -.15)[0]
    _, back = folded(kinds, points)
    for a, b, c, d in zip(out, out[1:], back[1:], back):
        face(m, "concrete", v(a, SILL-.1), v(b, SILL-.1), v(c, SILL+.1), v(d, SILL+.1))
    wall(m, "concrete", out, 7.45, SILL-.1)
    wall(m, "dark", deep, 7.2, 7.5)
    wall(m, "concrete", out, BASE, 7.25)
    for a, b, c, d in zip(out, out[1:], deep[1:], deep):
        face(m, "concrete", v(a, 7.25), v(b, 7.25), v(c, 7.25), v(d, 7.25))
        face(m, "dark", v(d, 7.45), v(c, 7.45), v(b, 7.45), v(a, 7.45))


def screen(m):
    """The fins in front of the tall floor in the west: six-sided, wide at both ends and slim between."""
    kinds, points = RUNS[1]
    line = points[[k for k, kind in enumerate(kinds) if kind == "M"][2:12]]
    count, teeth = 27, []
    for j in range(count+1):
        f = j/count*(len(line)-1)
        k = min(int(f), len(line)-2)
        teeth.append((line[k] + (line[k+1]-line[k])*(f-k), right(line[k+1]-line[k])))
    half = np.linalg.norm(line[1]-line[0])/6
    lo, hi = BASE-.1, FIRST+.35
    for p, n in teeth:
        t = np.array([-n[1], n[0]])
        head = [p - t*half + n*.1, p - t*half*.45 + n*.75, p + t*half*.45 + n*.75, p + t*half + n*.1]
        shaft = [p - t*half*.55 + n*.12, p - t*half*.3 + n*.68, p + t*half*.3 + n*.68, p + t*half*.55 + n*.12]
        for ring, a, b in ((head, lo, lo+.7), (shaft, lo+1.1, hi-1.3), (head, hi-.8, hi)):
            wall(m, "concrete", ring, a, b)
        for low, high, a, b in ((head, shaft, lo+.7, lo+1.1), (shaft, head, hi-1.3, hi-.8)):
            for q in range(3):
                face(m, "concrete", v(low[q], a), v(low[q+1], a), v(high[q+1], b), v(high[q], b))
        face(m, "dark", *(v(q, hi) for q in head))
        face(m, "concrete", *(v(q, lo) for q in head[::-1]))
    for (p, n), turn in ((teeth[0], -1), (teeth[-1], 1)):       # The ends of the top reach back to the beam
        t = np.array([-n[1], n[0]])*half*turn
        pair = [p + t - n*.4, p + t + n*.1]
        wall(m, "concrete", pair if turn < 0 else pair[::-1], hi-.8, hi)
        wall(m, "concrete", pair if turn < 0 else pair[::-1], lo, lo+.8)


def strip(m, far):
    """The glass strip in both ends, with louvres at every floor."""
    for a, b in ((RUNS[1][1][-1], RUNS[0][1][0]), (RUNS[0][1][-1], RUNS[1][1][0])):
        n, along = right(b-a), unit(b-a)
        line = np.array([a, b]) - n*.3
        wall(m, "glass", line, SILL, TOP)
        wall(m, "concrete", line + n*.15, BASE, SILL+.1)
        if far:
            for k in range(FLOORS+1):
                wall(m, "plant", line + n*.03, FIRST + k*FLOOR - .35, FIRST + k*FLOOR + .35)
            continue
        for h in [SILL+2] + [FIRST + k*FLOOR for k in range(FLOORS+1)]:
            wall(m, "plant", line + n*.03, h-.35, h+.35)
            for z in (-.13, .13):
                wall(m, "dark", line + n*.05, h+z-.05, h+z+.05)
            wall(m, "frame", line + n*.05, h+1.45, h+1.55)
        for f in (.06, .5, .94):
            q = line[0] + (line[1]-line[0])*f + n*.07
            wall(m, "frame", [q - along*.06, q + along*.06], SILL, TOP)


def ring(d=0, bend=False):
    lines = []
    for kinds, points in RUNS:
        lines.append(folded(kinds, points, d)[0] if bend else shift(points, d))
    return np.concatenate(lines)


def leg(m, a, b, thick, far):
    """A slab of concrete along the side, from a to b at its head, narrow at 3.4 m. Photo 07 shows its shape."""
    along, n, w = unit(b-a), right(b-a), np.linalg.norm(b-a)
    rows = [(FOOT, .22, .8), (0, .22, .8), (3.4, .36, .66), (BASE+.05, 0, 1)]
    if far:
        rows = rows[:1] + rows[2:]
    for (h, f, g), (i, j, k) in zip(rows, rows[1:]):
        o = [v(a + along*w*x, z) for x, z in ((f, h), (g, h), (k, i), (j, i))]
        q = [p - np.array([n[0], 0, -n[1]])*thick for p in o]
        face(m, "leg", *o)
        face(m, "leg", *q[::-1])
        face(m, "leg", o[0], o[3], q[3], q[0])
        face(m, "leg", o[1], q[1], q[2], o[2])


def foot(m, far):
    lid(m, "leg", s.Polygon(ring(.05 if far else -.1)), BASE + (0 if far else .02), True)
    # The glass hall. It stands back behind the legs on the long sides and comes close to the edge at the ends.
    a, b, c, d = (np.array(p) for p in (EAST[2], EAST[3], WEST[2], WEST[3]))
    inside = []
    for p, q in ((a, b), (c, d)):
        f = np.linspace(.03, .97, 7)
        inside += list(p + (q-p)*f[:, None] + right(q-p)*(BOW*4*f*(1-f) - 2.6)[:, None])
    inside = np.array([*inside, inside[0]])
    wall(m, "glass", inside, FOOT, BASE)
    if not far:
        for p, q in zip(inside, inside[1:]):
            n, w, along = right(q-p), np.linalg.norm(q-p), unit(q-p)
            count = max(1, round(w/1.6))
            for j in range(count):
                x = p + along*w*j/count + n*.06
                wall(m, "dark", [x - along*.07, x + along*.07], 0, BASE)
            for z in (.2, 3):
                wall(m, "dark", [p + n*.05, q + n*.05], z-.12, z+.12)
            wall(m, "dark", [p + n*.05, q + n*.05], 5.4, BASE)
    for p, q in ((a, b), (c, d)):
        side = arc(p, q, SIDE)
        for i, j in ((0, 3), (7, 9), (13, 16)):
            u, w = side[i], side[j]
            n = right(w-u)
            leg(m, u - n*.6, w - n*.6, .9, far)


def top(m, far):
    """A dark glass floor that stands back, under a flat folded roof. Rows of plant stand on it."""
    line = ring(-.9)
    line = np.vstack([line, line[:1]])
    wall(m, "glass", line, TOP, SLAB)
    wall(m, "dark", shift(line, .03), SLAB-1.1 if far else SLAB-.8, SLAB)
    edge = ring(.12, not far)
    edge = np.vstack([edge, edge[:1]])
    wall(m, "concrete", edge, SLAB, ROOF)
    lid(m, "dark", s.Polygon(edge), SLAB, True)
    lid(m, "concrete", s.Polygon(ring(0)), TOP + (.2 if far else .3))
    lid(m, "roof", s.Polygon(edge), ROOF-(.02 if far else .25))
    if not far:
        inner = shift(edge, -.45)
        wall(m, "concrete", inner, ROOF-.25, ROOF, True)
        for a, b, c, d in zip(edge, edge[1:], inner[1:], inner):
            face(m, "concrete", v(a, ROOF), v(b, ROOF), v(c, ROOF), v(d, ROOF))
        for kinds, points in RUNS:
            deep = shift(points, -.84)
            for k, kind in enumerate(kinds):
                if kind == "M":
                    t = unit(points[k+1]-points[k-1])*.1
                    wall(m, "dark", [deep[k]-t, deep[k]+t], TOP, SLAB)
    # The plant, in the lines of the survey: two rows of screens with boxes between and beside them.
    along = unit(np.array(EAST[3]) - EAST[2] - np.array(WEST[3]) + WEST[2])
    across = right(along)
    mid = np.array([-.3, .6])
    def box(name, y0, y1, x0, x1, hi, lid=None):
        m.prism(name, [mid + along*y + across*x for y, x in ((y0, x0), (y0, x1), (y1, x1), (y1, x0))], ROOF-.3, hi, lid)
    box("dark", -10, 12, -4.2, -3.9, ROOF+2.6)
    box("dark", -12, 9, 4.1, 4.4, ROOF+2.6)
    box("plant", -8.5, -1.5, -2.8, 2.8, ROOF+1.6, "roof")
    box("plant", 1, 10.5, -3, 2.4, ROOF+2.2, "roof")
    if far:
        box("frame", -9.5, 11.7, -4.3, -3.8, ROOF+2.2)
        box("frame", -11.5, 8.7, 4, 4.5, ROOF+2.2)
        return
    for y in np.arange(-9.5, 12, 1.5):         # Light panels in the screens
        box("frame", y, y+1.2, -4.3, -3.8, ROOF+2.2)
    for y in np.arange(-11.5, 8.5, 1.5):
        box("frame", y, y+1.2, 4, 4.5, ROOF+2.2)
    for y, x, h in ((-7.5, -1.5, 2.5), (-4.5, .8, 2.3), (2.5, -1.8, 2.9), (5.5, .6, 2.9), (8.5, -1, 2.7)):
        box("frame", y, y+1.6, x, x+1.6, ROOF+h, "dark")
    box("plant", 13.5, 15.5, -2, 1.5, ROOF+1.4)
    box("plant", -15.5, -13.5, -1.5, 2, ROOF+1.2)


def far_front(m, kinds, points):
    """Flat bands stand for the beams and the uprights."""
    keep = [k for k, kind in enumerate(kinds) if kind != "M"]
    ups = [k for k, kind in enumerate(kinds) if kind == "M"]
    long = [k for k in ups if keep[2] < k < keep[3]]
    line = points[sorted(keep + long[2::5])]
    wall(m, "glass", shift(line, -.45), SILL-.2, TOP)
    band = shift(line, -.05)
    for k in range(FLOORS+1):
        h = FIRST + k*FLOOR
        wall(m, "concrete", band[1:-1], h-.55, h+.45)
    wall(m, "concrete", shift(line, .05), BASE, SILL)
    for k in ups:
        t = unit(points[k+1]-points[k-1])
        q = points[k] - right(t)*.02
        wall(m, "concrete", [q - t*.42, q + t*.42], SILL, TOP)
    for p, q in ((points[0], points[1]), (points[-1], points[-2])):
        pair = [p, q] if p is points[0] else [q, p]
        wall(m, "concrete", pair, SILL, TOP)
    return line


def tower(far):
    # From the side the deep uprights hide much of the glass, so the flat windows of the far file are paler.
    m = Model({**MATERIALS, "glass": (0x68737A, .4, .2)} if far else MATERIALS)
    rng = np.random.default_rng(1966)
    for kinds, points in RUNS:
        if far:
            far_front(m, kinds, points)
        else:
            front(m, kinds, points, rng)
    if far:                                    # One solid piece for the screen of fins
        kinds, points = RUNS[1]
        ups = [k for k, kind in enumerate(kinds) if kind == "M"][2:12]
        line = points[[ups[0], ups[4], ups[9]]]
        out = shift(line, .55)
        ends = [line[0], *out, line[-1]]
        wall(m, "concrete", ends, BASE, FIRST)
        lid(m, "concrete", s.Polygon([*ends]), FIRST)
    else:
        screen(m)
    strip(m, far)
    foot(m, far)
    top(m, far)
    return m


for far in (False, True):
    tower(far).save(Path(__file__).with_name("centre-point-far.glb" if far else "centre-point.glb"))
