"""Shell Centre, the tower. A broad slab of white stone with small windows in bronze frames, a row of tall openings under
the roof, two lower wings and a flat hipped roof of metal.
u goes from the river front to the back and v from the south to the north, in metres from the south-west corner.
OSM way/46250966, from E530800 N179997, gives the plan. The 1 m survey gives the eaves at 106.3 m above the sea, the
wings at 97.6 m and the top of the roof at 111 m, with the ground at 4.3 m. The survey is older than the two
strips that OSM adds at the back, beside the part that stands out. They are drawn as high as the wings, which is a guess.
Photos 00, 02 and 07 give the river front: 7 bays with 2 windows each, every second bay a little deeper, 23 floors
of 3.77 m with the dark grilles in the ninth, and the ground floor. Photos 00, 03 and 09 give the sides. The back is
drawn like the sides."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model

MATERIALS = {"stone": (0xCEC6B8, 0, .85), "glass": (0x55636B, .5, .1), "glass:blind": (0x8C9493, .4, .2),
             "bronze": (0x37322D, .3, .5), "recess": (0x72675B, 0, .9), "metal": (0x85867F, .3, .55),
             "dark": (0x4A4B4B, .2, .6), "roof": (0x77756F, 0, .9)}
CORNER, ALONG = np.array([-21.42, -20.40]), np.array([15.37, 49.14])/51.49
ACROSS = np.array([ALONG[1], -ALONG[0]])
FOOT = -3
FIRST, FLOOR, FLOORS = 8.7, 3.77, 23           # The first floor line, and the floors under the tall openings
SILL, HEAD = .95, 3.1                          # Of a window, above its floor
GRILLE = 8
WINGS, EAVES, TOP = 93.3, 102, 106.8
LONG, BACK, OUT = 51.5, 26, 31                 # The river front, the old back wall, and the part that stands out
WING = 7.1                                     # How far a wing reaches along the front
BAY = (LONG - 2*WING)/7
DEEP = .32                                     # From the stone to the frame


def at(u, v):
    return CORNER + ACROSS*u + ALONG*v


def unit(v):
    return v / np.linalg.norm(v)


def right(v):
    """Out of the building, for a line that runs round it anticlockwise."""
    return np.array([v[1], -v[0]]) / np.linalg.norm(v)


def v3(p, h):
    return np.array([p[0], h, -p[1]])


def face(m, name, *corners):
    """A flat shape. The corners run anticlockwise seen from outside."""
    m.add(name, [[corners[0], corners[k], corners[k+1]] for k in range(1, len(corners)-1)])


def wall(m, name, line, lo, hi, back=False):
    for a, b in zip(line, line[1:]):
        a, b = (b, a) if back else (a, b)
        face(m, name, v3(a, lo), v3(b, lo), v3(b, hi), v3(a, hi))


def lid(m, name, ring, h, down=False):
    for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(ring))):
        c = [v3(p, h) for p in np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]]
        face(m, name, *(c[::-1] if down else c))


def box(m, name, u0, u1, v0, v1, lo, hi, cap=None):
    m.prism(name, [at(u0, v0), at(u1, v0), at(u1, v1), at(u0, v1)], lo, hi, cap)


class Side:
    """An upright stone wall from a to b, with openings in columns and rows. x runs along it and d out of it."""
    def __init__(self, m, a, b, d=0):
        self.m, self.along, self.n = m, unit(b-a), right(b-a)
        self.a, self.w = a + self.n*d, np.linalg.norm(b-a)

    def strip(self, name, x0, x1, lo, hi, d=0):
        p = self.a + self.n*d
        wall(self.m, name, [p + self.along*x0, p + self.along*x1], lo, hi)

    def level(self, name, x0, x1, h, d0, d1, down=False):
        """A flat piece at one height, from the depth d0 to d1."""
        p = [self.a + self.along*x + self.n*d for x, d in ((x0, d1), (x1, d1), (x1, d0), (x0, d0))]
        c = [v3(q, h) for q in p]
        face(self.m, "stone" if name is None else name, *(c[::-1] if down else c))

    def cut(self, columns, rows, lo, hi, deep=DEEP, back="bronze"):
        """The stone with its openings. columns are (middle, half width), rows are (bottom, top)."""
        x = 0
        for c, half in columns:
            self.strip("stone", x, c-half, lo, hi)
            for q, turn in ((c-half, 1), (c+half, -1)):
                pair = [self.a + self.along*q, self.a + self.along*q - self.n*deep][::turn]
                wall(self.m, "stone", pair, rows[0][0], rows[-1][1])
            self.strip(back, c-half, c+half, rows[0][0], rows[-1][1], -deep)
            z = lo
            for z0, z1 in rows:
                self.strip("stone", c-half, c+half, z, z0)
                self.level("stone", c-half, c+half, z0, -deep, 0)
                self.level("stone", c-half, c+half, z1, -deep, 0, True)
                z = z1
            self.strip("stone", c-half, c+half, z, hi)
            x = c + half
        self.strip("stone", x, self.w, lo, hi)

    def flat(self, columns, rows, lo, hi):
        """The same for the far file: stone uprights and stone bands in front of glass."""
        x = 0
        self.strip("glass", 0, self.w, lo, hi, -.3)
        for c, half in [*columns, (self.w, 0)]:
            self.strip("stone", x, c-half, lo, hi)
            x = c + half
        z = lo
        for z0, z1 in [*rows, (hi, hi)]:
            self.strip("stone", 0, self.w, z, z0, .03)
            z = z1

    def windows(self, columns, floors, lo, hi, rng, far):
        """Ordinary floors. Wide columns have two panes. A dark slot sits under each pane."""
        rows = [(FIRST + FLOOR*k + SILL, FIRST + FLOOR*k + HEAD) for k in floors]
        if far:                                # The slots under the windows make the dark part a little taller
            return self.flat(columns, [(z0-.15, z1) for z0, z1 in rows], lo, hi)
        self.cut(columns, rows, lo, hi)
        for c, half in columns:
            for k, (z0, z1) in zip(floors, rows):
                panes = [(c-half+.1, c+half-.1)] if half < 1 else [(c-half+.1, c-.06), (c+.06, c+half-.1)]
                name = "glass:blind" if rng.random() < .3 else "glass"
                for p, q in panes:
                    self.strip(name, p, q, z0+.1, z1-.1, .04-DEEP)
                    if k:
                        self.strip("bronze", (p+q)/2-.42, (p+q)/2+.42, z0-.72, z0-.25, .03)


def even(width, count, half=.64):
    return [(width*(k+.5)/count, half) for k in range(count)]


def river(m, rng, far):
    """The west front, from the north wing to the south wing."""
    wing = [(WING*.53, 1.25)], [(WING*.47, 1.25)]
    ends = (LONG, LONG-WING), (WING, 0)
    for columns, (v0, v1) in zip(wing, ends):
        side = Side(m, at(0, v0), at(0, v1), -.5)
        side.windows(columns, range(FLOORS-1), FIRST, WINGS, rng, far)
        side.cut([(columns[0][0], 1.8)], [(.2, 6.8)], FOOT, FIRST, .8, "glass")
        if not far:
            for z in (2.6, 4.9):
                side.strip("bronze", columns[0][0]-1.8, columns[0][0]+1.8, z-.2, z+.2, -.75)
            side.strip("bronze", columns[0][0]-.1, columns[0][0]+.1, .2, 6.8, -.74)
    lower, upper = range(GRILLE), range(GRILLE+1, FLOORS)
    top, grille = FIRST + FLOOR*FLOORS, FIRST + FLOOR*GRILLE
    low, high = grille + .1, grille + FLOOR + .1
    if far:
        side = Side(m, at(0, LONG-WING), at(0, WING), -.2)
        side.windows(even(side.w, 14), lower, FIRST, low, rng, True)
        side.windows(even(side.w, 14), upper, high, top, rng, True)
    for k in range(7):
        v0, v1 = LONG - WING - BAY*k, LONG - WING - BAY*(k+1)
        side = Side(m, at(0, v0), at(0, v1), 0 if k % 2 == 0 else -.4)
        mid = BAY/2
        if not far:
            side.windows(even(BAY, 2), lower, FIRST, low, rng, False)
            side.windows(even(BAY, 2), upper, high, top, rng, False)
        side = Side(m, at(0, v0), at(0, v1), -.2) if far else side
        side.cut([(mid, 2.25)], [(low+.5, high-.45)], low, high, .4)
        if not far:                            # The grille, with bars across and upright
            for z in np.linspace(low+.5, high-.45, 6)[1:-1]:
                side.strip("dark", mid-2.25, mid+2.25, z-.06, z+.06, -.3)
            for j in range(1, 9):
                x = mid - 2.25 + j*.5
                side.strip("dark", x-.06, x+.06, low+.5, high-.45, -.28)
        # The tall openings under the roof, with a panel below each.
        side.cut([(mid, 2.1)], [(97.5, 101)], top, EAVES-.3, 2.6, "recess")
        if not far:
            side.strip("stone", mid-2.1, mid+2.1, 95.9, 97.6, .15)
            side.level("stone", mid-2.1, mid+2.1, 97.6, -.2, .15)
            side.level("stone", mid-2.1, mid+2.1, 95.9, 0, .15, True)
            side.strip("bronze", mid-.12, mid+.12, 96.9, 97.25, .2)
        # The ground floor: windows, two closed bays with small openings, and three wide entrances.
        half = {0: 1.75, 6: 1.75, 2: 2.25, 3: 2.25, 4: 2.25}.get(k)
        if half:
            entrance = half > 2
            side.cut([(mid, half)], [(.15, 6.8)], FOOT, FIRST, 1.6 if entrance else .8, "glass")
            if not far:
                deep = -1.55 if entrance else -.75
                for z in (3, 4.4) if entrance else (2.6, 4.9):
                    side.strip("bronze", mid-half, mid+half, z-.15, z+.15, deep)
                for x in np.linspace(-half, half, 5 if entrance else 3)[1:-1]:
                    side.strip("bronze", mid+x-.07, mid+x+.07, .15, 6.8, deep+.02)
        else:
            side.strip("stone", 0, BAY, FOOT, FIRST)
            for x in () if far else (-1.3, 0, 1.3):
                for z in (.9, 5.4, 6.3):
                    side.strip("bronze", mid+x-.32, mid+x+.32, z-(.15 if z < 1 else .32), z+(.15 if z < 1 else .32), .02)
        if not far:
            side.strip("stone", 0, BAY, FIRST-.35, FIRST-.05, .12)
            side.level("stone", 0, BAY, FIRST-.05, 0, .12)
            side.level("stone", 0, BAY, FIRST-.35, 0, .12, True)
    # The narrow faces where the bays and the wings step back.
    if far:
        for v0, d in ((LONG-WING, 1), (WING, -1)):
            wall(m, "stone", [at(.5, v0), at(.2, v0)][::d], FOOT, EAVES)
        return
    for k in range(1, 7):
        v0 = LONG - WING - BAY*k
        wall(m, "stone", [at(.4, v0), at(0, v0)][::1 if k % 2 == 0 else -1], FOOT, EAVES-.3)
    for v0, d in ((LONG-WING, 1), (WING, -1)):
        wall(m, "stone", [at(.5, v0), at(0, v0)][::d], FOOT, EAVES-.3)


def rest(m, rng, far):
    """The other sides. The ground floor there is a guess."""
    whole, low = range(FLOORS), range(FLOORS-1)
    high = EAVES - .3
    parts = [((.5, 0), (25.7, 0), 7, low, WINGS), ((25.7, 0), (25.7, 7.2), 2, low, WINGS), ((25.7, 7.2), (OUT, 7.2), 1, whole, high),
             ((OUT, 7.2), (OUT, 26.2), 5, whole, high), ((OUT, 26.2), (28.55, 26.2), 0, whole, high),
             ((28.55, 26.2), (28.55, LONG), 7, low, WINGS), ((28.55, LONG), (.5, LONG), 8, low, WINGS)]
    for a, b, count, floors, hi in parts:
        side = Side(m, at(*a), at(*b))
        if not count:
            side.strip("stone", 0, side.w, FOOT, hi)
            continue
        side.windows(even(side.w, count), floors, FIRST, hi, rng, far)
        doors = max(1, round(side.w/6.5))
        side.cut(even(side.w, doors, min(1.75, side.w/3.4)), [(.15, 6.8)], FOOT, FIRST, .6, "glass")
        if not far:
            for c, half in even(side.w, doors, min(1.75, side.w/3.4)):
                side.strip("bronze", c-.08, c+.08, .15, 6.8, -.55)
                for z in (2.6, 4.9):
                    side.strip("bronze", c-half, c+half, z-.18, z+.18, -.56)
            side.strip("stone", 0, side.w, FIRST-.35, FIRST-.05, .12)
            side.level("stone", 0, side.w, FIRST-.05, 0, .12)
    # The upper walls behind the wings.
    for a, b, count in (((.0, WING), (25.7, WING), 5), ((BACK, 26.2), (BACK, LONG-WING), 5), ((BACK, LONG-WING), (0, LONG-WING), 5)):
        side = Side(m, at(*a), at(*b))
        if far:
            side.strip("stone", 0, side.w, WINGS-1, high)
            for c, half in even(side.w, count, .6):
                side.strip("bronze", c-half, c+half, 97.6, 100, .06)
        else:
            side.cut(even(side.w, count, .6), [(97.6, 100)], WINGS-1, high)
    wall(m, "stone", [at(28.55, 26.2), at(BACK, 26.2)], WINGS-1, high)


def roofs(m, far):
    for ring in ([(.5, 0), (25.7, 0), (25.7, 7.2), (.5, 7.2)], [(.5, 44), (BACK, 44), (BACK, 26.2), (28.55, 26.2), (28.55, LONG), (.5, LONG)]):
        ring = [at(*p) for p in ring]
        lid(m, "roof", ring, WINGS-(0 if far else .4))
        if not far:                            # A low wall round the edge
            ring = np.array(ring + ring[:1])
            for a, b in zip(ring, ring[1:]):
                n, along = right(b-a), unit(b-a)
                c = [a, b, b - n*.35, a - n*.35]
                face(m, "stone", *(v3(p, WINGS) for p in c))
                wall(m, "stone", [c[2], c[3]], WINGS-.4, WINGS)
    # Dark plant rooms on the wings, with a flat roof that hangs over.
    for v0, v1 in ((1.3, WING), (LONG-WING, LONG-1.3)):
        box(m, "dark", 3.4, 24.5, v0+.5, v1-(0 if v0 < 9 else .5), WINGS-.5, WINGS+1.9)
        box(m, "bronze", 2.6, 25, v0-.2, v1+(0 if v0 < 9 else .2), WINGS+1.9, WINGS+2.5)
        if not far:
            v2 = v0+.45 if v0 < 9 else v1-.45
            for u in np.arange(4.2, 24, 1.6):
                box(m, "metal", u, u+.25, v2-.06, v2+.06, WINGS, WINGS+1.9)
    # The eaves, and the metal roof above them.
    ring = [(-.7, WING-.6), (25.6, WING-.6), (25.6, 6.6), (OUT+.5, 6.6), (OUT+.5, 26.8), (BACK+.6, 26.8), (BACK+.6, LONG-WING+.6), (-.7, LONG-WING+.6)]
    ring = [ring[0], *ring[3:]]
    ring = [at(*p) for p in ring]
    lid(m, "stone", ring, EAVES-.3, True)
    wall(m, "bronze", ring + ring[:1], EAVES-.3, EAVES+.1)
    lid(m, "roof", ring, EAVES+.1)
    u0, u1, w0, w1 = .6, BACK-.8, WING+.6, LONG-WING-.6
    low = [at(u0, w0), at(u1, w0), at(u1, w1), at(u0, w1)]
    r0, r1 = at((u0+u1)/2, 20.5), at((u0+u1)/2, 31)
    z = EAVES + .9
    wall(m, "metal", low + low[:1], EAVES, z)
    face(m, "metal", v3(low[0], z), v3(low[1], z), v3(r0, TOP))
    face(m, "metal", v3(low[1], z), v3(low[2], z), v3(r1, TOP), v3(r0, TOP))
    face(m, "metal", v3(low[2], z), v3(low[3], z), v3(r1, TOP))
    face(m, "metal", v3(low[3], z), v3(low[0], z), v3(r0, TOP), v3(r1, TOP))
    box(m, "metal", BACK/2-1.6, BACK/2+1.6, 22, 29.5, TOP-.6, TOP+.35)
    for v0 in (WING-1, LONG-WING+1):           # Two flagpoles beside the front
        box(m, "stone", 1.1-.14, 1.1+.14, v0-.14, v0+.14, WINGS-.5, 113)
    if far:
        return
    up = np.array([0, 1., 0])
    middle = at((u0+u1)/2, 25.75)
    for a, b, p, q in ((low[0], low[3], r0, r1), (low[1], low[2], r0, r1)):    # Seams down the two long slopes
        for f in np.linspace(.03, .97, 28):
            e = a + (b-a)*f
            x = (e-a) @ unit(b-a)
            r = (p-a) @ unit(b-a), (q-a) @ unit(b-a)
            t = min(x/r[0], 1) if x < r[0] else min((np.linalg.norm(b-a)-x)/(np.linalg.norm(b-a)-r[1]), 1) if x > r[1] else 1
            top = e + (np.array(middle)-e) @ right(b-a)*right(b-a)*t
            m.beam("metal", v3(e, z+.04), v3(top, z + (TOP-z)*t + .04), .12, .14, up)


def tower(far):
    m = Model({**MATERIALS, "glass": (0x59615F, .4, .3)} if far else MATERIALS)
    rng = np.random.default_rng(1961)
    river(m, rng, far)
    rest(m, rng, far)
    roofs(m, far)
    return m


for far in (False, True):
    tower(far).save(Path(__file__).with_name("shell-centre-far.glb" if far else "shell-centre.glb"))
