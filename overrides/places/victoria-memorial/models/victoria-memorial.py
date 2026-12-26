"""Victoria Memorial. Work in metres across, up and towards the Mall, then turn into grid axes.
The platform is at about 8 m OD. OSM gives the basin arcs and the two flights on each side.
The pedestal follows the proportions of the frontal views against the 4 m seated Queen.
"""

from contextlib import contextmanager
from pathlib import Path

import numpy as np
import shapely as s
from kit import Front, Model

m = Model({"marble": (0xdad7cd, 0, .77), "carving": (0xeeeae0, 0, .7), "granite": (0xb4aaa0, 0, .83),
           "recess": (0xaca99f, 0, .86), "gold": (0xffc54b, .59, .32), "bronze": (0x514c47, .43, .48),
           "patina": (0x5f665d, .4, .59), "pool": (0x3c6064, .15, .31)})
stone, white, grey, shade = "marble", "carving", "granite", "recess"
gold, bronze, green = "gold", "bronze", "patina"
sides = (-1, 1)
front = Front(m, (0, 0), (1, 0), inside=(0, 1))
deep = -4
barriers = []


@contextmanager
def place(x=0, h=0, d=0, angle=0, scale=1, mirror=1):
    """Place a carving in a new frame, with optional reflection about its centre."""
    start = {k: len(v) for k, v in m.tris.items()}
    yield
    a = np.radians(angle)
    c, t = np.cos(a), np.sin(a)
    matrix = np.array([[c * mirror, 0, -t * mirror], [0, 1, 0], [t, 0, c]]) * scale
    for k, parts in m.tris.items():
        if len(parts) > start[k]:
            v = np.concatenate(parts[start[k]:])[:, ::mirror]
            parts[start[k]:] = [v @ matrix + [x, h, d]]


def surface(mat, rows):
    """Join successive sections. The first ring faces down the path."""
    v = np.array(rows)
    a, b = v[:-1], v[1:]
    c, e = np.roll(b, -1, 1), np.roll(a, -1, 1)
    m.add(mat, np.stack([a, b, c], 2))
    m.add(mat, np.stack([a, c, e], 2))
    for ring in (v[0], v[-1, ::-1]):
        m.add(mat, [[ring[0], p, q] for p, q in zip(ring[1:-1], ring[2:])])


def body(mat, rows, n=8, folds=0):
    """Elliptical sections given as x, height, depth, half width and half thickness."""
    a = np.arange(n) * 2 * np.pi / n
    r = 1 - folds * (np.arange(n) % 2)
    surface(mat, [np.column_stack([x + w*r*np.cos(a), np.full(n, h), d + z*r*np.sin(a)])
                  for x, h, d, w, z in rows])


def oval(mat, x, h, d, w, y, z, n=6):
    body(mat, [(x, h + y*k, d, w*r, z*r) for k, r in ((-.96, .3), (-.34, .96), (.36, 1), (.96, .31))], n)


def limb(mat, *path, n=5):
    """Tapered volumes along a bent line of x, height, depth and radius."""
    points = np.array(path)[:, :3]
    axis = points[-1] - points[0]
    axis /= np.linalg.norm(axis)
    u = np.cross(axis, (0, 0, 1) if abs(axis[2]) < .88 else (0, 1, 0))
    u /= np.linalg.norm(u)
    a = np.arange(n)[:, None] * 2 * np.pi / n
    ring = u*np.cos(a) + np.cross(u, axis)*np.sin(a)
    surface(mat, [p + row[3]*ring for p, row in zip(points, path)])


def course(mat, plan, rows):
    """Mitred courses around a plan, from the bottom up."""
    surface(mat, [[(x*r, h, z*r) for x, z in plan] for r, h in rows])


def block(mat, w, h0, h1, z0, z1):
    front.box(mat, -w, w, h0, h1, z0, z1)


def arc(r, angles):
    a = np.radians(angles)
    return np.column_stack([r*np.sin(a), r*np.cos(a)])


def curve(mat, angles, profile):
    """Sweep a section round the memorial, in order from the outer foot up and over."""
    rings = [np.column_stack([p[:, 0], np.full(len(p), h), p[:, 1]]) for r, h in profile for p in [arc(r, angles)]]
    for a, b in zip(rings, rings[1:]):
        m.add(mat, np.stack([a[:-1], a[1:], b[1:]], 1))
        m.add(mat, np.stack([a[:-1], b[1:], b[:-1]], 1))


def barrier(plan, top):
    barriers.append((np.array([*plan, plan[0]]), top))


# The apron follows the smoothed terrain around the foot.
curve(grey, np.linspace(0, 360, 73), [(15.1, deep), (15.1, -.25), (11, -.07), (8, .22), (5, .34)])
for q in sides:
    with place(angle=90 - 90*q):
        # Splay the stairs towards the roadway. Rise follows the smoothed DTM along each centreline.
        edges = [13.6, *np.linspace(15.5, 22.7, 11), 23.6, 24.4, 25.2, 26, 26.8]
        if q == -1:
            levels = [-.24, -.3, -.38, -.46, -.54, -.66, -.79, -.92, -1.05, -1.18, -1.29, -1.41, -1.5, -1.59, -1.68, -1.77]
        else:
            levels = [-.28, -.36, -.45, -.55, -.66, -.79, -.92, -1.05, -1.18, -1.3, -1.4, -1.49, -1.58, -1.67, -1.76, -1.85]
        for z, end, top in zip(edges, edges[1:], levels):
            w, v = .45*z, .45*end
            m.hexa(grey, [(x, y, d) for y in (deep, top) for x, d in ((-w, z), (w, z), (v, end), (-v, end))], (0, 2))
            front.box(shade, -v, v, top - .05, top - .018, end, end + .012, (0, 1, 3, 4, 5))

    angles = np.linspace(24, 156, 31)
    with place(angle=90*q-90):
        curve("pool", angles, [(26, -2.04), (15.4, -2.04)])
        curve(stone, angles, [(26.48, deep), (26.48, -2.1), (26.6, -2.02), (26.6, -1.85),
                              (26.46, -1.79), (25.88, -1.79), (25.8, -1.87), (25.8, -2.22)])
        curve(stone, angles, [(16.27, deep), (16.27, -1.72), (16, -1.58), (15.94, .23),
                              (16.12, .35), (16.12, .54), (14.36, .54), (14.36, .31), (14.54, .2), (14.54, deep)])
        curve(white, angles, [(16.03, .04), (16.03, .16), (15.92, .18)])
        curve(grey, angles, [(16.38, -2.15), (16.38, -1.93), (16.25, -1.84)])
        for end in (24, 156):
            with place(angle=end):
                block(stone, .56, deep, .29, 14.35, 24.4)
                block(white, .64, .24, .42, 14.32, 24.48)
                block(stone, .52, deep, -1.77, 24, 26.62)
                block(white, .6, .29, .56, 14.35, 16.13)

    outer, inner = arc(26.6, angles), arc(14.36, angles[::-1])
    outer[[0, -1]] += [(-.48, .21), (-.48, -.21)]
    inner[[0, -1]] += [(-.58, -.26), (-.58, .26)]
    barrier(q*np.vstack([outer, inner]), .61)

# The four apses grow out of a square base. Each quadrant includes a square corner spur.
def lobes(radius, corner, neck):
    segment = [(x, corner + (radius-corner)*(1-(x/neck)**2)) for x in np.linspace(-neck, neck, 9)]
    return [(x*np.cos(a)+z*np.sin(a), z*np.cos(a)-x*np.sin(a))
            for a in np.arange(4)*np.pi/2 for x, z in [*segment, (corner, corner)]][::-1]


foot = lobes(7.5, 6.07, 3.1)
barrier(foot, 2.4)
course(grey, foot, [(1, deep), (1, .36), (.957, .36), (.957, .54), (.91, .54), (.91, .72), (.83, .72)])
base = lobes(6.25, 4.83, 2.72)
course(stone, base, [(1, .69), (1, 1.36), (.971, 1.48), (.935, 2.1), (.951, 2.15), (.951, 2.27),
                     (.86, 2.27), (.86, 2.68), (.84, 2.73), (.84, 2.87), (.815, 2.94), (.814, 4.44),
                     (.85, 4.53), (.87, 4.67), (.91, 4.71), (.91, 4.88), (.842, 5.06), (.83, 5.26)])
square = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
course(stone, square, [(3.44, 5.24), (3.44, 5.95), (3.55, 6.06), (3.55, 6.22), (3.1, 6.33),
                       (3.1, 7.16), (3.22, 7.29), (3.22, 7.44), (2.17, 7.44), (2.06, 12.58),
                       (2.13, 12.62), (2.13, 12.77), (2.05, 12.82), (2.05, 13.48), (2.24, 13.62),
                       (2.32, 13.82), (2.52, 13.92), (2.52, 14.08), (2.66, 14.15), (2.66, 14.28),
                       (1.9, 14.28), (1.89, 14.95), (1.35, 15.4), (1.35, 16.03), (1.46, 16.12), (1.46, 16.24)])

for a in range(0, 360, 90):
    with place(angle=a):
        for q in sides:
            x = q*1.83
            front.box(stone, x-.33, x+.33, 7.4, 13.56, 1.85, 2.22)
            front.box(white, x-.39, x+.39, 12.55, 12.75, 2, 2.3)
            front.bump(white, x, 13.12, .25, 2.22, .11, 7)
        front.row(white, -2.22, 2.22, .22, .112, 13.54, 13.74, 2.17, 2.31)
        for x in (-1.1, 0, 1.1):
            front.bump(white, x, 13.12, .18, 2.05, .09, 8)
        if a % 180 == 0:
            # Shell niche, radiating flutes and concentric archivolts behind the throne.
            niche = front.opening(0, 1.21, 7.3, 11.65, True, 18)
            front.relief(shade, niche, 2.06, 2.19)
            front.surround(stone, niche, .19, 2.1, 2.39, False)
            front.surround(white, niche.buffer(.19, join_style="mitre"), .078, 2.18, 2.46, False)
            for t in np.linspace(.07, np.pi-.07, 15):
                limb(stone, (0, 10.44, 2.21, .018), (1.06*np.cos(t), 10.44+1.06*np.sin(t), 2.22, .115), n=5)
            for q in sides:
                front.pilaster(white, q*1.3-.12, q*1.3+.12, 7.15, 10.46, 2.49)
            front.pediment(stone, -.9, .9, 16.23, .52, 1, 1.47, arc=True)
            front.bump(white, 0, 16.37, .19, 1.46)
            # Eagle below the globe, with wings spread along the cornice.
            oval(white, 0, 14.86, 1.88, .27, .47, .23)
            for j in sides:
                for k in range(6):
                    limb(white, (j*.11, 14.84, 1.97, .091), (j*(.38+.14*k), 15.19-.05*k, 1.9, .154),
                         (j*(.8+.22*k), 14.32, 1.96, .06), n=4)
        else:
            front.surround(white, s.box(-1.18, 8.6, 1.18, 12.24), .09, 2.06, 2.2)
            front.medallion(stone, 0, 11.22, .69, 2.08)
            front.garland(white, -1.04, 1.04, 11.61, 1.42, 2.075, .14, 11)

    with place(angle=a+45):
        # S-curved ships' prows and swags below the figures.
        body(white, [(0, 2.25, 5.61, .68, .68), (0, 2.54, 5.82, .75, .67), (0, 3, 5.98, .61, .56),
                     (0, 3.67, 6.1, .35, .31), (0, 4.21, 5.8, .18, .2), (0, 4.41, 5.68, .32, .28)], 10)
        for q in sides:
            limb(white, (q*.16, 2.5, 6.39, .13), (q*.35, 3.14, 6.32, .14), (q*.12, 4.16, 5.97, .06))
            limb(white, (q*.24, 3.66, 5.96, .13), (q*.81, 3.21, 5.39, .17),
                 (q*1.25, 3.24, 4.92, .18), (q*1.62, 3.68, 4.35, .12))
            for k in range(4):
                front.bump(white, q*(.43+.32*k), 3.21+.11*(k-1.5)**2, .18, 5.7-.32*k, .21)


# Sculpture. The small figures share the same head and shoulder sections, posed in local frames.
def head(mat, x, h, d, r, turn=0, detail=False):
    with place(x, h, d, turn, r):
        body(mat, [(0, -1.66, -.14, .62, .57), (0, -.78, -.05, .6, .59), (0, -.9, .39, .48, .54),
                   (0, -.29, .05, .94, 1.02), (0, .43, 0, .96, 1.04), (0, .95, -.11, .76, .76),
                   (0, 1.12, -.16, .29, .36)], 8 if detail else 6)
        limb(mat, (0, -.32, 1.17, .165), (0, -.22, 1.34, .135), (0, .26, .94, .088), n=5)
        oval(mat, 0, .51, -.36, 1.06, .79, .97)
        if detail:
            for q in sides:
                limb(mat, (q*.04, .19, 1.05, .068), (q*.37, .23, 1, .116), (q*.77, .14, .66, .052))
                limb(mat, (q*.75, -.63, -.48, .19), (q*.94, .29, -.14, .29), (q*.61, .89, .35, .28))
            limb(mat, (-.34, -.51, .94, .035), (0, -.48, 1.04, .068), (.34, -.51, .94, .035))


def torso(mat, x, h, d, lean=0):
    body(mat, [(x, h, d, .31, .25), (x, h+.19, d, .44, .31), (x+lean*.3, h+.48, d, .34, .24),
               (x+lean*.7, h+.8, d+.04, .46, .31), (x+lean, h+1.04, d, .53, .26),
               (x+lean, h+1.16, d, .26, .19), (x+lean, h+1.21, d, .15, .14)], 8)


def arm(mat, shoulder, elbow, wrist, r=.15):
    a, b, c = np.array([shoulder, elbow, wrist])
    limb(mat, (*a, r), (*(.65*a+.35*b), r*1.1), (*b, r*.78))
    limb(mat, (*b, r*.83), (*(.71*b+.29*c), r*.86), (*c, r*.5))
    oval(mat, *c, r*.7, r*.94, r*.74, 5)


def wings(mat, span, rise, sweep, count):
    # Overlapping rows of primaries. The quills sweep back in plan as the wing rises.
    for q in sides:
        with place(mirror=q):
            limb(mat, (.12, -.26, 0, .16), (.52, .28, -.2, .27), (span*.55, rise*.62, -sweep*.53, .18),
                 (span*.9, rise*.9, -sweep*.92, .034), n=7)
            for k in range(count):
                t = k / (count-1)
                x, y, z = span*(1-.56*t**1.55), rise*(1-1.43*t+.14*t*t), -sweep*(1-.35*t)
                r = .158 + .06*(1-t)
                limb(mat, (.22, -.29+.55*(1-t), 0, .11), (x*.58, y*.47-.05, z*.48, r),
                     (x*.84, y*.75, z*.82, r*.81), (x, y, z, .031), n=4)
                if k % 2 == 0:
                    limb(mat, (.29, -.26, .02, .12), (.53*x, y*.43-.08, z*.38+.07, .18),
                         (.72*x, y*.61, z*.58+.08, .028), n=4)


# Victory balances on the globe, her right arm raised and a palm frond in her left.
body(gold, [(0, 16.19, 0, .88, .88), (0, 16.48, 0, .57, .57), (0, 16.9, 0, .42, .42)], 14)
body(gold, [(0, 17.21+.66*np.sin(t), 0, .66*np.cos(t), .66*np.cos(t)) for t in np.linspace(-1.4, 1.4, 9)], 16)
with place(h=17.68):
    with place(h=3.56, d=-.12):
        wings(gold, 2.34, 2.32, 1.57, 13)
    # Wind catches the trailing folds. One knee and a bare foot push through the robe.
    body(gold, [(0, .06, -.03, .36, .33), (.03, .39, -.09, .58, .52), (.14, .96, -.23, .85, .77),
                (.02, 1.49, -.13, .86, .83), (-.07, 2.18, .05, .62, .58), (-.1, 2.67, .12, .48, .43),
                (.02, 3.13, .04, .57, .43), (0, 3.54, 0, .73, .36), (0, 3.69, 0, .26, .24)], 22, .14)
    for q in sides:
        limb(gold, (q*.35, .31, -.12, .18), (q*.81, .72, -.49, .25), (q*.85, 1.48, -.71, .32),
             (q*.43, 2.45, -.16, .11), n=7)
        for k in range(3):
            x = q*(.19+.18*k)
            limb(gold, (x+.21, .35, .33-.09*k, .04), (x, 1.16, .52-.1*k, .112),
                 (x-.14, 1.91, .64-.07*k, .14), (x*.56, 2.72, .54-.063*k, .047), n=5)
    limb(gold, (-.18, .05, .29, .13), (-.26, .85, .48, .2), (-.27, 1.77, .6, .31), (-.12, 2.5, .19, .29), n=9)
    oval(gold, -.2, .12, .36, .16, .15, .32)
    limb(gold, (-.44, 2.61, -.08, .17), (-1.01, 1.88, -.22, .28), (-1.39, 1.49, -.53, .2), (-1.64, 1.34, -.8, .03))
    head(gold, 0, 4.05, .12, .32, -12, True)
    for x in np.linspace(-.28, .28, 5):
        limb(gold, (x, 4.29, .22, .074), (x*1.15, 4.55-.26*abs(x), .26, .014), n=5)
    arm(gold, (-.51, 3.5, 0), (-1.15, 4.14, .31), (-1.29, 5.15, .63), .19)
    for k in range(3):
        limb(gold, (-1.32+.055*k, 5.2, .63, .042), (-1.29+.083*k, 5.45-.06*k, .67, .022), n=4)
    arm(gold, (.54, 3.49, 0), (.92, 3.04, .44), (.54, 3.55, .82), .2)
    limb(gold, (.52, 3, .84, .048), (.53, 4.1, .83, .036), (.85, 4.62, .7, .012))
    for k in range(6):
        y = 3.7+.13*k
        limb(gold, (.53+max(0, y-4.1)*.61, y, .83, .031), (.84, y+.23, .79, .052), (1.42-.07*k, y+.15, .68, .012), n=4)

# Courage with a club and Constancy with a compass, seated on opposite ledges.
for q in sides:
    with place(1.36*q, 14.4, .25, 58*q, 1.32):
        body(gold, [(0, .11, .48, .61, .32), (0, .56, .42, .7, .45), (0, .9, .18, .61, .63),
                    (0, 1.25, 0, .41, .32)], 12, .16)
        torso(gold, 0, .81, 0, -.16*q)
        head(gold, -.15*q, 2.24, .13, .24, -q*26, True)
        for j in sides:
            x = j*.39
            limb(gold, (x*.54, .95, .11, .24), (x, .83+j*.11, .73, .23), (x, .66, .78, .19))
            limb(gold, (x, .79, .75, .18), (x, .49, .73, .2), (x*1.28, .05, .6, .12))
            oval(gold, x*1.28, .06, .72, .14, .11, .23)
        arm(gold, (-.42, 1.82, .03), (-.62, 1.39, .35), (-.33, 1.1, .73))
        arm(gold, (.39, 1.78, .06), (.56, 1.42, .39), (.22, 1.54, .7))
        if q == 1:
            limb(gold, (.37, .79, .8, .05), (.16, 1.59, .71, .072), (-.16, 2.43, .83, .125))
        else:
            wheel = s.Point(0, 1.28).buffer(.36, quad_segs=4)
            front.relief(gold, wheel.difference(wheel.buffer(-.06)), .68, .8)
            for j in range(4):
                x, y = .35*np.cos(j*np.pi/4), .35*np.sin(j*np.pi/4)
                front.beam(gold, (-x, 1.28-y), (x, 1.28+y), .038, .052, .76)

# The seated Queen and Motherhood. Drapery fans out from the knees over the round socles.
for q in sides:
    with place(angle=90-90*q):
        body(stone, [(0, 5.24, 3.29, 2.19, 1.83), (0, 6.15, 3.29, 2.13, 1.8),
                     (0, 6.24, 3.29, 2.19, 1.86), (0, 6.37, 3.29, 2.19, 1.86)], 16)
        block(stone, 1.37, 6.3, 8.01, 2.18, 3.73)
        for j in sides:
            x = j*1.25
            front.box(stone, x-.14, x+.14, 6.32, 8.19, 2.49, 4.04)
            front.bump(white, x, 7.98, .21, 4.04, .22)
            front.box(white, x-.24, x+.24, 8.12, 8.24, 2.65, 4.24)
            limb(white, (j*1.68, 5.44, 4.61, .11), (j*1.39, 6.1, 4.75, .32),
                 (j*1.18, 7.67, 4.12, .35), (j*.57, 9.16, 3, .23), n=8)
        body(white, [(0, 6.32, 4.02, 1.43, 1.13), (.16, 6.74, 4.1, 1.34, .96),
                     (-.11, 7.81, 3.89, 1.05, .99), (0, 8.12, 3.54, 1.09, 1.22), (0, 8.36, 3.09, .64, .62),
                     (.05, 8.96, 3, .91, .66), (0, 9.26, 2.92, 1, .55), (0, 9.53, 2.95, .36, .33)], 20, .09)
        for j in sides:
            for k in range(3):
                x = j*(.28+k*.32)
                limb(white, (x+.21, 6.33-.18*k, 5.09-.11*k, .075), (x, 6.99, 4.95-.1*k, .14),
                     (x-.24, 7.95, 4.63-.1*k, .22), (x*.55, 8.25, 3.76, .08))
        if q == 1:
            head(white, 0, 9.94, 3.12, .418, -9, True)
            for j in sides:
                limb(white, (j*1.38, 7.68, 3.17, .21), (j*.85, 9.12, 2.97, .41),
                     (j*.44, 9.58, 2.94, .25), (j*.27, 10.25, 3.04, .13))
                arm(white, (j*.78, 9.13, 3.13), (j*1.11, 8.35, 3.69), (j*.55, 8.33, 4.31), .29)
            body(white, [(0, 10.37, 3, .28, .28), (0, 10.57, 3, .32, .32), (0, 10.69, 3, .12, .12)])
            oval(white, 0, 10.73, 3, .075, .1, .075)
            oval(white, .53, 8.65, 4.27, .32, .34, .32, 10)
            limb(white, (.53, 8.89, 4.27, .09), (.53, 9.29, 4.27, .047))
            front.beam(white, (.39, 9.18), (.67, 9.18), .065, .07, 4.27)
            limb(white, (-.11, 8.1, 4.51, .066), (-1.3, 8.89, 4.27, .061))
            oval(white, -1.31, 8.91, 4.26, .094, .13, .09)
            limb(white, (-.91, 8.08, 4.05, .17), (.11, 8.62, 3.72, .19), (.73, 9.35, 3.33, .13))
        else:
            head(white, .04, 9.87, 3.48, .4, 31, True)
            for j in sides:
                arm(white, (j*.8, 9.18, 3.08), (j*1.09, 8.51, 3.77), (j*.37, 8.57, 4.23), .32)
            oval(white, 0, 8.74, 4.03, .67, .36, .36)
            head(white, .45, 9.16, 4.01, .24, -36)



# Justice and Truth, each with a kneeling petitioner and a child.
for q in sides:
    with place(h=5.24, angle=90*q):
        with place(d=4.12, scale=1.38):
            body(white, [(0, 0, 0, .64, .58), (.04, .29, -.05, .59, .52), (-.07, 1.06, .03, .46, .41),
                         (0, 1.56, 0, .47, .35), (0, 1.95, 0, .35, .31)], 14, .14)
            torso(white, 0, 1.51, 0, -.09)
            head(white, -.09, 2.94, .07, .238, -28*q, True)
            with place(h=2.45, d=-.14):
                wings(white, 1.54, 1.64, 1.1, 8)
            for j in sides:
                limb(white, (j*.44, .08, .29, .056), (j*.21-.1, .78, .42, .126),
                     (j*.29, 1.64, .24, .063), n=5)
            arm(white, (-.5, 2.49, 0), (-.64, 1.96, .18), (-.83, 1.61, .44))
            arm(white, (.35, 2.5, 0), (.56, 2.08, .23), (.38, 2.03, .61))
            if q > 0:
                oval(white, -.1, 3.05, .11, .31, .17, .37)
                limb(white, (.4, .47, .75, .022), (.38, 2.24, .61, .062))
                front.beam(white, (.14, 1.91), (.67, 1.91), .076, .08, .64)
            else:
                front.medallion(white, .36, 2.25, .26, .6)
                limb(white, (.38, 1.84, .58, .06), (.36, 2.1, .67, .05))
            with place(-.94, -.04, .05, 67, .74):
                limb(white, (-.18, .17, -.68, .13), (-.17, .21, .49, .22), (.02, .6, -.11, .31))
                limb(white, (.17, .14, -.55, .11), (.15, .19, .4, .18), (.09, .61, -.07, .27))
                oval(white, 0, .57, 0, .38, .39, .36)
                torso(white, 0, .41, 0, .15)
                head(white, .12, 1.76, .24, .25, 26)
                arm(white, (.52, 1.41, .07), (.57, 1.06, .28), (.39, 1.52, .51))
                arm(white, (-.28, 1.4, 0), (-.46, 1, .23), (-.24, .63, .45))
            with place(.87, 0, .11, -32, .52):
                torso(white, 0, 1.05, 0)
                head(white, 0, 2.5, .09, .33)
                for j in sides:
                    limb(white, (j*.29, 0, .11, .14), (j*.23, .61, 0, .18), (j*.19, 1.31, 0, .26))
                    arm(white, (j*.4, 2.06, 0), (j*.52, 1.49, .16), (-.3, 1.72, .48))

# Lion groups stand on the radial walls between the two stairs and the water.
def lion():
    # Barrel, withers and haunches. A distinct stride on the near and far sides.
    limb(bronze, (0, 1.42, -1.48, .25), (0, 1.39, -1.02, .52), (0, 1.46, -.52, .41),
         (0, 1.43, .06, .52), (0, 1.44, .78, .62), (0, 1.62, 1.12, .42), n=10)
    for j in sides:
        x = .31*j
        limb(bronze, (x, 1.52, -.97, .29), (x, 1.15, -1.02, .31), (x, .89, -.84+j*.27, .22),
             (x, .51, -1.25+j*.44, .12), (x, .13, -1.15+j*.67, .11))
        limb(bronze, (x, 1.5, .83, .25), (x, .94, .75, .19), (x, .68, .84+j*.25, .15),
             (x, .13, 1.05+j*.49, .11))
        for z in (-1.05+j*.67, 1.15+j*.49):
            oval(bronze, x, .093, z, .16, .116, .24, 5)
    oval(bronze, 0, 1.73, 1.08, .67, .91, .66, 9)
    for k in range(12):
        a = k*np.pi/6
        x, y = .56*np.sin(a), .72*np.cos(a)
        limb(bronze, (x*.8, 1.92+y*.8, 1.39, .15), (x, 1.79+y, 1.14, .205),
             (x*1.15, 1.44+y, .73, .04), n=5)
    with place(0, 2.06, 1.46, 13):
        oval(bronze, 0, 0, 0, .46, .52, .49, 8)
        for j in sides:
            oval(bronze, j*.34, .36, -.16, .137, .16, .12, 5)
            limb(bronze, (j*.05, .15, .42, .092), (j*.34, .19, .33, .074), n=5)
        oval(bronze, 0, -.12, .42, .32, .193, .32, 6)
        oval(bronze, 0, -.37, .31, .25, .106, .31, 6)
        limb(bronze, (0, .09, .34, .14), (0, -.02, .71, .124))
    limb(bronze, (0, 1.63, -1.11, .084), (.13, 1.5, -1.81, .061), (.38, 1.23, -2.09, .052))
    limb(bronze, (.38, 1.23, -2.09, .052), (.61, .98, -1.93, .058), (.64, .87, -1.61, .11), n=5)


def companion(kind):
    # Peace raises olive, Progress a torch. Agriculture carries a sickle, Manufacture a hammer.
    for j in sides:
        limb(bronze, (j*.29, .12, j*.24, .128), (j*.2, .86, j*.19, .18), (j*.21, 1.65, 0, .27))
        oval(bronze, j*.29, .1, j*.24+.08, .15, .13, .27, 5)
    if kind != "Progress":
        body(bronze, [(.04, .21, .02, .62, .47), (-.07, .78, .1, .56, .38),
                      (0, 1.57, .03, .48, .38), (0, 1.98, 0, .39, .29)], 12, .16)
    torso(bronze, 0, 1.46, 0, -.1)
    head(bronze, -.11, 2.92, .09, .245, -18, True)
    arm(bronze, (-.54, 2.46, 0), (-.86, 2.08, .08), (-.98, 1.96, .53))
    if kind in ("Peace", "Progress"):
        arm(bronze, (.35, 2.49, 0), (.93, 2.72, .12), (1.23, 3.22, .28))
        limb(bronze, (1.54, 2.5, .29, .04), (1, 3.71, .28, .07))
        if kind == "Peace":
            for j in range(5):
                limb(bronze, (1.2-.05*j, 3.28+.1*j, .28, .06), (1.2-.05*j+.23*(-1)**j, 3.51+.1*j, .27, .012), n=4)
        else:
            body(bronze, [(1.05, 3.57, .28, .07, .07), (.98, 3.75, .28, .15, .15), (.92, 4, .29, .017, .017)])
    else:
        arm(bronze, (.35, 2.48, 0), (.61, 1.99, .03), (.74, 1.65, .33))
        if kind == "Agriculture":
            limb(bronze, (.75, 1.68, .31, .058), (.79, 1, .52, .035))
            limb(bronze, (.79, 1, .52, .052), (.74, .87, .74, .072), (.74, .93, 1.06, .014))
        else:
            limb(bronze, (.39, .1, .7, .067), (.84, 1.83, .31, .065))
            limb(bronze, (.24, .12, .43, .16), (.44, .13, 1.07, .14))


for angle, kind in zip((24, -24, 156, -156), ("Peace", "Progress", "Manufacture", "Agriculture")):
    plan = [(-1.46, 18.1), (1.46, 18.1), (1.46, 23.4), (-1.46, 23.4)]
    a = np.radians(angle)
    barrier(np.array(plan) @ [[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]], 4.8)
    with place(angle=angle):
        block(stone, 1.38, deep, .54, 18.13, 23.36)
        block(white, 1.47, .34, .48, 18.05, 23.46)
        block(stone, 1.51, .53, .7, 18.02, 23.48)
        block(green, 1.34, .7, .79, 18.23, 23.29)
        block(bronze, 1.28, .79, .98, 18.3, 23.22)
        with place(0, .98, 20.8, mirror=1 if angle in (-24, 156) else -1):
            with place(-.51):
                lion()
            with place(.54, 0, .17, 35):
                companion(kind)


# Two segmental heads above the fountains. A stepped apron fans into each pool.
for q in sides:
    with place(angle=90*q):
        for k in range(4):
            w, z = 4.8-.32*k, 20.42-.53*k
            edge = [(x, z-1.04*(x/w)**2) for x in np.linspace(-w, w, 17)]
            m.prism(stone, [(x, -d) for x, d in [(-w, 15), *edge, (w, 15)]], deep, -1.89+.155*k)
        block(stone, 4.34, -1.46, .27, 14.59, 17.87)
        block(bronze, 2.6, -1.41, .23, 17.86, 17.98)
        for j in sides:
            x = j*3.41
            front.box(stone, x-.84, x+.84, -1.44, .32, 17.75, 18.18)
            front.box(white, x-.92, x+.92, .23, .47, 17.62, 18.34)
            # Paired sea creatures in low relief, tails curving back over their heads.
            with place(mirror=j):
                limb(green, (.03, -1.27, 18, .075), (1.48, -.98, 18, .29), (2.15, -.49, 18, .22),
                     (1.81, -.2, 18, .16), (1.11, -.39, 18, .05))
                oval(green, .62, -.47, 18.04, .43, .31, .17, 6)
                limb(green, (.71, -.66, 18, .23), (1.16, -1.06, 18.03, .28), (1.8, -1.18, 18, .08))
        for k, (y, w, d) in enumerate(((.09, 4.14, 18.14), (.24, 4.31, 18.26), (.4, 4.43, 18.4))):
            arch = [(x, y+.85*(1-(x/w)**2)) for x in np.linspace(-w, w, 19)]
            bottom = [(w, y-.17), (-w, y-.17)] if k == 0 else [(x, z-.19) for x, z in reversed(arch)]
            front.relief((stone, shade, white)[k], s.Polygon(arch + bottom), 14.61, d)
        # Close the rear of the arch, which faces the upper terrace.
        back = Front(m, (0, -14.61), (-1, -14.61), inside=(0, -16))
        back.relief(stone, s.Polygon([*arch, (w, .22), (-w, .22)]), 0, 0, "none")
        for j in sides:
            with place(0, 0, 16.93, mirror=j):
                body(bronze, [(1.24, .85, 0, .85, .64), (1.08, 1.29, 0, 1.12, .72),
                              (.91, 1.56, 0, .74, .52), (.86, 1.69, 0, .31, .41)])
                with place(.89, 1.22, 0, 25, 1.2):
                    torso(bronze, 0, 0, 0, .4)
                    head(bronze, .46, 1.46, .1, .238, 26, True)
                    oval(bronze, -.022, .99, 0, .2, .19, .21)
                    arm(bronze, (-.03, 1, .04), (-.47, .51, .46), (.18, .31, .61))
                    arm(bronze, (.78, 1, .03), (1.03, .67, .22), (1.29, .39, .48))
                for k in sides:
                    z = k*.36
                    limb(bronze, (1.06, 1.49, z, .32), (1.74, 1.4, z, .31), (2.49, 1.39-.34*k, z, .21))
                    limb(bronze, (2.47, 1.4-.34*k, z, .21), (2.91, 1.17-.28*k, z, .235),
                         (3.8, .6, z, .126), (4.13, .51, z+.12, .1))
                if q == 1 and j == 1:
                    oval(bronze, 1.91, 1.88, .71, .51, .52, .082, 9)
                elif q == -1:
                    oval(bronze, 1.33, 3.13, -.09, .37, .19, .38)
                    limb(bronze, (1.01, 1.47, .76, .068), (2.91, 2.36, .41, .046))
                else:
                    front.beam(bronze, (1.61, 1.56), (2.55, 2.21), .51, .12, .64)

    for angle in (34, 146):
        with place(angle=angle+90*q-90):
            block(stone, 1.47, -2.15, .53, 15.49, 16.35)
            block(bronze, 1.14, -1.67, .13, 16.34, 16.41)
            block(white, 1.55, .38, .61, 15.47, 16.47)
            oval(green, 0, -.81, 16.47, .43, .43, .2)
            oval(bronze, 0, -1.02, 16.65, .19, .135, .067, 5)
            for j in sides:
                limb(green, (j*.04, -.66, 16.63, .08), (j*.25, -.54, 16.62, .108), (j*.44, -.68, 16.55, .044), n=5)
                limb(green, (j*.15, -1.15, 16.42, .06), (j*.78, -1.19, 16.44, .14),
                     (j*.94, -.62, 16.44, .18), (j*.69, -.22, 16.44, .1), (j*.25, -.06, 16.42, .034), n=5)
    for angle in (52, 64, 116, 128):
        with place(angle=angle+90*q-90):
            # Low marble swags on the curved wall.
            for j in sides:
                limb(white, (0, -.59, 15.96, .12), (j*.65, -.99, 15.96, .14),
                     (j*1.14, -.91, 15.96, .1), (j*1.61, -.44, 15.88, .046), n=5)


# Rotate the Mall axis 34.5 degrees north of east and shift to the centre of the OSM plinth.
a = np.radians(34.5)
grid = np.array([[-np.sin(a), np.cos(a)], [np.cos(a), np.sin(a)]])
for parts in m.tris.values():
    for v in parts:
        v[..., [0, 2]] = (v[..., [0, 2]] @ grid + [.4, 0]) * [1, -1]
m.save(Path(__file__).with_suffix(".glb"))
