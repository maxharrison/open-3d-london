"""One Leadenhall. Three flat glass blocks of different heights, with dark slots between them, on a white base with columns.
OSM way/143113934 and its parts, from E533066 N181097, give the plan, the heights, the arcade and the place of every column.
A camera fitted to photo 05 finds the roof corners within about 2 m, and the slots and the foot of the strips within 1 m.
The survey still shows the building before this one.
Photos 00, 01 and 05 give the panes, 1.5 m wide and one floor high, and photo 05 the dark strips and the glass rails at
the top. No photo shows the finished base, so the white grid between the columns is a guess from the colours in OSM."""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

MATERIALS = {"glass": (0x7FA6C6, .35, .07), "glass:dark": (0x4E6E87, .3, .08), "glass:clear": (0xB5D3DA, .1, .1),
             "black": (0x1C2329, .2, .5), "joint": (0x24323D, .3, .4), "stone": (0xDDDBD4, 0, .7),
             "roof": (0x7B8083, .1, .8), "leaf": (0x4C5D38, 0, .9)}
FLOOR, BAY, PODIUM, HALL, DEEP = 4.04, 1.5, 24.3, 8.8, -4
LOW, MIDDLE, HIGH = 34.3, 131.3, 158.8       # Underside of the south block, foot of the dark strips, the highest roof
RAIL = 1.3

# The three blocks as (roof, lowest wall, corners), anticlockwise, so outside is on the right.
SOUTH = (127.2, LOW, [(-33.83, -14.2), (11.68, -24.82), (17.54, -26.2), (17.87, -24.56), (21.32, -5.47), (20.57, -5.36),
                      (18.93, -14.26), (-7.97, -7.95), (-26.87, -3.53), (-24.73, .31), (-25.48, .71)])
CORE = (HIGH, PODIUM, [(-26.87, -3.53), (-7.97, -7.95), (18.93, -14.26), (20.57, -5.36), (21.59, .19), (21.69, 2.74),
                       (22.11, 13.1), (-19.69, 9.37), (-21.86, 5.47), (-24.73, .31)])
NORTH = (143.4, PODIUM, [(-22.53, 5.94), (-21.86, 5.47), (-19.69, 9.37), (22.11, 13.1), (21.69, 2.74), (22.44, 2.71),
                         (23.21, 22.23), (-10.31, 19.19), (-15.3, 18.83)])
BLOCKS = [(top, low, s.geometry.polygon.orient(s.Polygon(p))) for top, low, p in (SOUTH, CORE, NORTH)]
WEST_BAY = [(-29.05, -7.45), (-8.91, -12.22), (-7.97, -7.95), (-26.87, -3.53)]      # Closed below the south block
STILTS = [(17.43, -20.08), (7.47, -22.17), (-1.3, -20.13), (-10.06, -18.1), (-18.8, -16.06), (-27.6, -14.02)]
OUTLINE = [(-34.35, -14.07), (11.58, -25.21), (18.17, -24.27), (20, -14.47), (22.7, .03), (22.97, 8.35), (23.81, 26.63),
           (-13.28, 23.38)]
COLUMNS = [(-33.66, -13.7), (-30.76, -8.51), (-27.82, -3.28), (-24.89, 1.92), (-21.95, 7.16), (-19.01, 12.37),
           (-16.08, 17.57), (-13, 22.9), (-6.96, 23.53), (-.99, 24.05), (4.98, 24.57), (10.96, 25.1), (16.94, 25.63),
           (23.36, 26.18), (23.09, 20.63), (22.83, 14.64), (22.57, 8.77)]
# The street floor stands back behind the columns in the west and the north.
STREET = [(-29.69, -15.17), (11.58, -25.21), (18.17, -24.27), (20, -14.47), (22.7, .03), (22.97, 8.35), (21.76, 8.63),
          (22.33, 22.15), (-10.31, 19.19), (-24.01, -4.8), (-25.22, -7.89), (-27.94, -12.06)]


def flip(p, h):
    return [p[0], h, -p[1]]


class Face:
    """An upright face from p to q with outside on the right. x runs along it, d goes out."""
    def __init__(self, m, p, q):
        self.m, self.p, self.q = m, np.asarray(p, float), np.asarray(q, float)
        self.w = np.linalg.norm(self.q - self.p)
        self.t = (self.q - self.p) / self.w
        self.n = np.array([self.t[1], -self.t[0]])

    def at(self, x, h, d):
        return flip(self.p + self.t*x + self.n*d, h)

    def flat(self, name, x0, x1, z0, z1, d=0):
        if x1 - x0 > .01 and z1 - z0 > .01:
            a, b, c, e = self.at(x0, z0, d), self.at(x1, z0, d), self.at(x1, z1, d), self.at(x0, z1, d)
            self.m.add(name, [[a, b, c], [a, c, e]])

    def box(self, name, x0, x1, z0, z1, d0, d1, skip=()):
        """Faces that can be left out: 0 bottom, 1 top, 2 front, 3 end, 4 back, 5 start."""
        self.m.hexa(name, [self.at(x, z, d) for z in (z0, z1) for x, d in ((x0, d1), (x1, d1), (x1, d0), (x0, d0))], skip)


def faces(m, ring):
    ring = np.asarray(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)
    return [Face(m, a, b) for a, b in zip(ring, ring[1:])]


def sheet(m, name, shape, z, down=False):
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon" or part.area < .1:
            continue
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            c = [flip(p, z) for p in list(s.geometry.polygon.orient(t).exterior.coords)[:3]]
            m.add(name, [c[::-1] if down else c])


def cuts(own, f):
    """Cut a side where the roofs beside it change, as (from, to, lowest visible height)."""
    xs = [0, f.w]
    for k, (_, _, shape) in enumerate(BLOCKS):
        for v in np.asarray(shape.exterior.coords) if k != own else ():
            x = (v - f.p) @ f.t
            if abs((v - f.p) @ f.n) < 1.2 and .3 < x < f.w-.3 and all(abs(x-y) > .3 for y in xs):
                xs.append(x)
    result = []
    for a, b in zip(sorted(xs), sorted(xs)[1:]):
        p = s.Point(f.p + f.t*(a+b)/2 + f.n*.2)
        # The roof lies lower than the top of its glass rail.
        z = max([top - RAIL - .1 for k, (top, _, shape) in enumerate(BLOCKS) if k != own and shape.covers(p)],
                default=BLOCKS[own][1])
        result.append((a, b, z))
    return result


def curtain(f, a, b, z0, z1, rng, far, clear=0):
    """Flush panes with thin dark joints. Above MIDDLE every second bay is a dark strip. clear marks a corner that one can
    see through: 1 at the end, -1 at the start."""
    n = max(1, round((b-a)/BAY))
    step = (b-a)/n
    high = z1 > HIGH-1
    top = z1 - RAIL
    f.flat("glass", a, b, z0, top)
    f.flat("glass:clear", a, b, max(z0, top), z1)
    if high:
        for k in range(n % 2 + 1 if n > 3 else 1, n, 2):
            f.flat("black", a+step*k, a+step*(k+1), max(z0, MIDDLE), top, .05)
    rows = [z for z in LOW + FLOOR*np.arange(-3, 40) if z0 + .4 < z < top - .4]
    if far:
        for z in rows[::2]:
            if not high or z < MIDDLE - .5:
                f.flat("glass:dark", a, b, z-.2, z+.2, .06)
        return
    edges = [z0, *rows, top]
    for z, z2 in zip(edges, edges[1:]):
        for k in range(n):
            dark = high and z > MIDDLE - .5
            r = rng.random()
            x = a + step*k
            if clear and k == (n-1 if clear > 0 else 0):
                f.flat("glass:clear", x+.05, x+step-.05, z+.7, z2-.05, .03)
            elif dark and z > 151 and (k % 2 == (n % 2 + 1 if n > 3 else 1) % 2 or r < .6):
                # The open top. The sky shows through the glass, between the steel of the frame.
                f.flat("glass:clear", x+.05, x+step-.05, z+.1, z2-.3, .06 if r < .6 else .04)
                f.flat("joint", x+.05, x+step-.05, z+1.8, z+2, .07)
            elif not dark and r < .1:
                f.flat("glass:dark", x+.05, x+step-.05, z+.05, z2-.05, .03)
            elif not dark and r < .23:         # A row of ceiling lamps behind the glass
                f.flat("stone", x+.3, x+step-.3, z2-.75, z2-.63, .03)
    for z in [*rows, top]:
        f.flat("joint", a, b, z-.06, z+.06, .08)
    for k in range(n+1):
        x = min(b-.1, max(a, a+step*k-.05))
        f.flat("joint", x, x+.1, z0, z1, .09)


def tower(m, far):
    rng = np.random.default_rng(1)
    for k, (top, low, shape) in enumerate(BLOCKS):
        for f in faces(m, shape):
            for a, b, z0 in cuts(k, f):
                if z0 > top - 2:
                    continue
                if f.w < 1:                    # The sides of the dark slots
                    f.flat("black", a, b, z0, top)
                    continue
                north = f.n[1] > .9 and f.w > 10
                east = f.n[0] > .9
                clear = 0 if k == 0 else 1 if east and b > f.w-.1 and k == 2 else -1 if north and a < .1 else 0
                curtain(f, a, b, z0, top, rng, far, clear)
        roof = top - (3.5 if k == 1 else RAIL)
        sheet(m, "roof", shape, roof)
        for f in faces(m, shape):              # The glass rails, seen from the roof
            for a, b, z0 in cuts(k, f):
                if z0 < top - 2:
                    Face(m, f.q, f.p).flat("glass:clear", f.w-b, f.w-a, roof, top, .12)
                    if not far:
                        f.box("joint", a, b, top-.05, top+.06, -.12, .08, (0, 3, 5))
    # The slots on both sides of the middle block: narrow in the south, wide in the north, as in photos 01 and 05.
    f = Face(m, CORE[2][8], CORE[2][9])
    f.flat("black", 0, 1, PODIUM, 143.4, .13)
    f.flat("black", f.w-.35, f.w, PODIUM, 127.2, .13)
    f = Face(m, CORE[2][3], CORE[2][4])
    f.flat("black", 0, .35, PODIUM, 127.2, .13)
    f = Face(m, CORE[2][4], CORE[2][5])
    f.flat("black", f.w-1.1, f.w, PODIUM, 143.4, .13)
    # The lowest floor of the south block has pale panels with louvres, as at the bottom of photo 00.
    for f in faces(m, BLOCKS[0][2]):
        if f.w < 10 or f.n @ (0, 1) > .1 or f.n[0] > .5:
            continue
        f.flat("stone", 0, f.w, LOW, LOW+3.4, .12)
        n = round(f.w/BAY)
        for j in range(0 if not far else n, n):
            x = f.w*j/n
            f.flat("black" if j % 5 == 1 else "joint", x if j % 5 == 1 else x-.05 if j else 0, x+(f.w/n if j % 5 == 1 else .05), LOW+.05, LOW+3.35, .15)


def terrace(m, far):
    """The open floor on top of the base. The south block stands above it on six white columns."""
    foot = s.Polygon(OUTLINE)
    sheet(m, "roof", foot, PODIUM)
    sheet(m, "stone", BLOCKS[0][2].difference(s.Polygon(WEST_BAY)), LOW, True)
    for x, y in STILTS:
        for f in faces(m, s.box(x-.5, y-.72, x+.5, y+.72) if x < 17 else s.box(x-.5, y-.5, x+.5, y+.5)):
            f.flat("stone", 0, f.w, PODIUM, LOW)
    walls = faces(m, WEST_BAY)[:1] + faces(m, WEST_BAY)[3:] + [Face(m, WEST_BAY[1], WEST_BAY[2])]
    walls += [Face(m, WEST_BAY[2], CORE[2][2]), Face(m, CORE[2][2], CORE[2][3])]
    for f in walls:
        f.flat("glass:dark", 0, f.w, PODIUM, LOW)
        for x in () if far else np.linspace(0, f.w-.1, max(2, round(f.w/3)+1)):
            f.flat("joint", x, x+.1, PODIUM, LOW, .06)
        if not far:
            f.flat("joint", 0, f.w, PODIUM+5, PODIUM+5.2, .06)


def base(m, far):
    """A white grid: posts at the columns of OSM, half posts between them and a beam at every floor."""
    storey = (PODIUM - HALL)/4
    for f in faces(m, OUTLINE):
        if f.w < 1:
            continue
        posts = [x for x in ((np.array(c) - f.p) @ f.t for c in COLUMNS if abs((np.array(c) - f.p) @ f.n) < .8) if -.6 < x < f.w+.6]
        arcade = len(posts) > 2
        if not arcade:                         # OSM has no columns in the south and in the south east
            posts = list(np.linspace(.4, f.w-.4, max(2, round(f.w/5.9)+1)))
        posts = sorted(min(f.w-.4, max(.4, x)) for x in posts)
        f.flat("glass:dark", 0, f.w, HALL, PODIUM, 0 if far else -.5)
        out = .02 if far else 0
        for k in range(5):
            z = HALL + storey*k
            lo, hi = (z, z+.9) if k == 0 else (z-.3, z+.3) if k < 4 else (z-.7, z+.5)
            if far:
                f.flat("stone", 0, f.w, lo, hi, out)
            else:
                f.box("stone", 0, f.w, lo, hi, -.5, 0, (3, 5) if k else (3, 5, 0))
        for x in posts:
            low = HALL if arcade else DEEP
            if far:
                f.flat("stone", x-.4, x+.4, low, PODIUM, .05)
            else:
                f.box("stone", x-.4, x+.4, low, PODIUM, -.5, .06, (0, 1, 4))
        for x, y in zip(posts, posts[1:]):     # Two slim posts between the columns, and the window frames
            for j in (1, 2, 3) if y - x > 4 else ():
                q = x + (y-x)*j/4
                if j == 2 and not far:
                    f.box("stone", q-.2, q+.2, HALL+.9, PODIUM-.7, -.5, -.1, (0, 1, 4))
                elif j == 2:
                    f.flat("stone", q-.2, q+.2, HALL+.9, PODIUM-.7, .04)
                elif not far:
                    f.flat("joint", q-.05, q+.05, HALL+.9, PODIUM-.7, -.44)
        # The parapet and the glass rail of the terrace.
        Face(m, f.q, f.p).flat("stone", 0, f.w, PODIUM, PODIUM+.5, .5 if not far else .1)
        if not far:
            f.box("stone", 0, f.w, PODIUM+.4, PODIUM+.5, -.5, 0, (0, 3, 5))
            f.flat("glass:clear", 0, f.w, PODIUM+.5, PODIUM+1.4, -.25)
            Face(m, f.q, f.p).flat("glass:clear", 0, f.w, PODIUM+.5, PODIUM+1.4, .3)
    sheet(m, "stone", s.Polygon(OUTLINE).difference(s.Polygon(STREET)), HALL, True)
    # The columns of the arcade, two floors high.
    side = np.array([.873, .487]) / np.linalg.norm([.873, .487])
    for k, (x, y) in enumerate(COLUMNS):
        t = side if k < 8 else np.array([.996, .087])
        n = np.array([-t[1], t[0]])
        c = np.array([x, y])
        for f in faces(m, [c-.42*t-.42*n, c+.42*t-.42*n, c+.42*t+.42*n, c-.42*t+.42*n]):
            f.flat("stone", 0, f.w, DEEP, HALL)
    for f in faces(m, STREET):
        f.flat("glass:dark", 0, f.w, DEEP, HALL)
        if far or f.w < 2:
            continue
        f.flat("black", 0, f.w, DEEP, .35, .05)
        f.flat("joint", 0, f.w, 4.3, 4.6, .06)
        n = round(f.w/3)
        for x in np.linspace(.06, f.w-.06, n+1):
            f.flat("joint", x-.06, x+.06, .3, HALL, .07)
        if f.n[1] > .9 or f.n[0] < -.8 and f.w > 10:     # Doors in the arcade. A guess.
            for j in (n//2, n//2+1):
                x = .06 + (f.w-.12)/n*j
                f.box("stone", x-1.3, x+1.3, 2.7, 2.95, 0, .5, (4,))
                for y in -1.3, -.06, 1.18:
                    f.box("stone", x+y, x+y+.12, -.5, 2.7, 0, .5, (0, 1, 4))


def garden(m):
    """Shrubs behind the rail of the south terrace, as in photo 05."""
    f = Face(m, SOUTH[2][0], SOUTH[2][1])
    rng = np.random.default_rng(7)
    for x in (8, 11, 20, 28, 31, 40, 43):
        r, high, c = rng.uniform(.7, 1.1), rng.uniform(1.6, 2.8), f.p + f.t*x - f.n*2.2
        rings = [[flip(c + r*k*np.array([np.cos(a), np.sin(a)]), SOUTH[0] - RAIL + high*h) for a in np.arange(7)*np.pi/3]
                 for k, h in ((.6, 0), (1, .4), (.8, .8), (0, 1))]
        for low, up in zip(rings, rings[1:]):
            for a, b, d, e in zip(low, low[1:], up[1:], up):
                m.add("leaf", [[a, b, d]] + ([[a, d, e]] if up is not rings[3] else []))


for far in (False, True):
    # From afar one colour stands for the panes and their joints.
    model = Model({**{k: v for k, v in MATERIALS.items() if k != "leaf"}, "glass": (0x7298B6, .35, .07)} if far else MATERIALS)
    tower(model, far)
    terrace(model, far)
    base(model, far)
    if not far:
        garden(model)
    model.save(Path(__file__).with_name("1-leadenhall-far.glb" if far else "1-leadenhall.glb"))
