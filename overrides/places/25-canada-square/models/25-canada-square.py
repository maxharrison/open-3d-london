"""25 Canada Square, the Citi tower. A tall core with a slab on each side, so that the corners step back twice, and
a lower service tower to the west. The outline of OSM way/190714752, from E537658 N180204, gives the size, and the
1 m survey gives the plan inside it and all heights. Photo 07 of 8-canada-square and photo 07 give the bays: 12 on the
long sides of the core and 10 on the short ones. The same photos give 42 floors of 4.12 m, and a heavy line at every
third floor below 67 m. The survey has low roofs at 13.6 m to the north and the east. No photo shows what stands below
them, so the columns, the doors and the canopies are a guess."""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

MATERIALS = {"glass": (0x3C5265, 0, .08), "glass:band": (0x5D7A80, 0, .08), "glass:lit": (0x7E979B, 0, .08),
             "pale": (0x9AABAB, 0, .18), "steel": (0xC2BFBC, .3, .4), "bar": (0x868D90, .3, .45),
             "dark": (0x434B53, .3, .5), "roof": (0x6B6F72, 0, .85)}
# The axes of the tower: x runs along the south side from its west end, and y to the north.
CORNER, SOUTH_EAST = np.array([-41.7, -24.7]), np.array([32.24, -35.23])
U = (SOUTH_EAST - CORNER) / np.linalg.norm(SOUTH_EAST - CORNER)
V = np.array([-U[1], U[0]])
BAY, FLOOR = 4.6, 4.12
# The survey puts the tower 2 m further east than OSM. The model follows OSM.
X0, X1, Y0, Y1 = 25.7, 71.7, 3.1, 58.3
DEPTH = {"west": 3.6, "east": 3.6, "south": 3.3, "north": 3.3}
STEP, SHOULDER, TOP = 157.6, 178.2, 200.2
FLOORS = [SHOULDER - FLOOR*k for k in range(-5, 43)]          # The top of each floor
HEAVY = [SHOULDER - FLOOR*k for k in range(27, 43, 3)]        # Heavy lines, from 67 m down
DEEP, LOW = -2.6, 13.6                         # The low roofs to the north and the east
SERVICE = (0, 13, 0, 61, 105.4)                # The service tower, and the link behind it
LINK = (13, 22.2, 8, 54, 105.1)


def at(x, y):
    return CORNER + U*x + V*y


def front(m, p, q):
    """A wall from p to q along the axes of the tower, with the outside on the right."""
    a, b = at(*p), at(*q)
    n = np.array([a[1]-b[1], b[0]-a[0]])
    return Front(m, a, b, (a+b)/2 + n)


def side(name, out, a=None, b=None):
    """The two ends of a wall on one side of the core, some metres out. a and b count bays from its left end."""
    n = 12 if name in ("east", "west") else 10
    a, b = (0 if a is None else a)*BAY, (n if b is None else b)*BAY
    return {"south": ((X0+a, Y0-out), (X0+b, Y0-out)), "east": ((X1+out, Y0+a), (X1+out, Y0+b)),
            "north": ((X1-a, Y1+out), (X1-b, Y1+out)), "west": ((X0-out, Y1-a), (X0-out, Y1-b))}[name]


def flat(f, name, a, b, lo, hi, d):
    if b-a > .01 and hi-lo > .01:
        f.relief(name, s.box(a, lo, b, hi), d, d, "none")


def sheet(m, name, x0, x1, y0, y1, z, down=False):
    """A flat floor, or a ceiling that faces down."""
    c = [at(x, y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    v = [np.array([e, z, -n]) for e, n in c]
    t = np.array([[v[0], v[1], v[2]], [v[0], v[2], v[3]]])
    m.add(name, t[:, ::-1] if down else t)


def block(m, name, x0, x1, y0, y1, lo, hi, top=None):
    m.prism(name, [at(x0, y0), at(x1, y0), at(x1, y1), at(x0, y1)], lo, hi, top)


def curtain(f, lo, hi, far, rng, panes=4):
    """Dark windows, a green band with rails at each floor, and thin bars between the panes."""
    w = f.length
    flat(f, "glass", 0, w, lo, hi, 0)
    n = max(1, round(w/BAY))*panes if w > 4 else 3
    for z in FLOORS:
        if not lo + .5 < z < hi + .1 or far and w < 4:
            continue
        flat(f, "glass:band", 0, w, max(lo, z-1.25), z, .25 if far else .04)
        if far:
            continue
        for h in (z-.06, z-1.25):
            if h > lo:
                f.box("bar", 0, w, h-.06, h+.06, .04, .14, (0, 3, 4, 5))
        if w > 4 and z - FLOOR > lo - .1:      # Some rooms have their blinds down or the lights on
            for k in range(n//2):
                if rng.random() < .17:
                    flat(f, "glass:lit", (2*k+.06)*w/n, (2*k+1.94)*w/n, z-FLOOR+.06, z-1.31, .03)
    if not far:
        for k in range(1, n) if w < 4 else range(n+1):
            flat(f, "bar", max(0, w*k/n-.05), min(w, w*k/n+.05), lo, hi, .08)
    for z in HEAVY:
        if lo < z < hi - 1:
            if far:
                flat(f, "steel", 0, w, z-.3, z+.3, .4)
            else:
                f.box("steel", 0, w, z-.28, z+.28, 0, .2, (3, 4, 5))


def rib(f, x, lo, hi, far, slim=False):
    """A pair of bright steel blades on a dark strip. They run up the whole wall."""
    if far:
        flat(f, "steel", x-(.28 if slim else .42), x+(.28 if slim else .42), lo, hi, .5)
        return
    out, wide, gap = (.16, .2, .07) if slim else (.34, .28, .13)
    flat(f, "dark", x-gap, x+gap, lo, hi, .15)
    for a, b in ((x-gap-wide, x-gap), (x+gap, x+gap+wide)):
        f.box("steel", a, b, lo, hi, 0, out, (0, 4))


def coping(f, z, far):
    if far:
        flat(f, "bar", 0, f.length, z-.4, z+.3, .5)
    else:
        f.box("bar", 0, f.length, z-.12, z+.3, -.25, .16, (3, 5))


def shaft(m, far, rng):
    for name, out in DEPTH.items():
        n = 12 if name in ("east", "west") else 10
        low = LOW if name in ("east", "north") else DEEP
        # The slab: the end bays stop at the first step, and the others at the second.
        for a, b, hi in ((0, 1, STEP), (1, n-1, SHOULDER), (n-1, n, STEP)):
            f = front(m, *side(name, out, a, b))
            curtain(f, low, hi, far, rng)
            coping(f, hi, far)
        f = front(m, *side(name, out))
        for k in range(1, n):
            rib(f, k*BAY, low, (STEP if k in (1, n-1) else SHOULDER) + .6, far)
        # Its ends. They are glass as well, and the lower ones meet in the corner of the core.
        for k, lo, hi in ((0, DEEP, STEP), (1, STEP, SHOULDER)):
            for c, d, turn in ((k, k, False), (n-k, n-k, True)):
                p, q = side(name, 0, c, d)[0], side(name, out, c, d)[0]
                f = front(m, *((q, p) if turn else (p, q)))
                curtain(f, max(lo, low), hi, far, rng)
                coping(f, hi, far)
        # The core above the slab, and beside its upper part. The crown has pale glass.
        for a, b in ((0, 1), (n-1, n)):
            curtain(front(m, *side(name, 0, a, b)), STEP, SHOULDER, far, rng)
        crown(front(m, *side(name, 0)), n, far)
    d = DEPTH
    sheet(m, "roof", X0-d["west"], X1+d["east"], Y0, Y1, STEP)
    sheet(m, "roof", X0, X1, Y0-d["south"], Y0, STEP)
    sheet(m, "roof", X0, X1, Y1, Y1+d["north"], STEP)
    sheet(m, "roof", X0-d["west"], X1+d["east"], Y0+BAY, Y1-BAY, SHOULDER)
    sheet(m, "roof", X0+BAY, X1-BAY, Y0-d["south"], Y0+1, SHOULDER)
    sheet(m, "roof", X0+BAY, X1-BAY, Y1-1, Y1+d["north"], SHOULDER)


def crown(f, n, far):
    """Pale panels between thin ribs. The lowest rows have clear windows in stripes."""
    w = f.length
    flat(f, "pale", 0, w, SHOULDER, TOP, 0)
    for z in (SHOULDER+FLOOR, SHOULDER+2*FLOOR):
        flat(f, "glass:band", 0, w, z-2.6, z-.5, .25 if far else .04)
    if not far:
        for z in [SHOULDER + FLOOR/2*k for k in range(1, 11)]:
            f.box("bar", 0, w, z-.06, z+.06, .04, .13, (0, 3, 4, 5))
        for k in range(n*3+1):
            flat(f, "bar", max(0, w*k/n/3-.05), min(w, w*k/n/3+.05), SHOULDER, TOP, .07)
    for k in range(1, n):
        rib(f, k*BAY, STEP if k in (1, n-1) else SHOULDER, TOP+.15, far, True)
    coping(f, TOP-.3, far)


def roof(m, far):
    """The deck lies 3 m behind the parapet, round a raised block of plant with rows of coolers."""
    deck = 197.3
    sheet(m, "roof", X0, X1, Y0, Y1, deck)
    if not far:
        for p, q in (((X0+.3, Y0+.3), (X0+.3, Y1-.3)), ((X0+.3, Y1-.3), (X1-.3, Y1-.3)),
                     ((X1-.3, Y1-.3), (X1-.3, Y0+.3)), ((X1-.3, Y0+.3), (X0+.3, Y0+.3))):
            f = front(m, p, q)
            flat(f, "dark", 0, f.length, deck, TOP, 0)
    block(m, "dark", X0+11, X1-2.5, Y0+11, Y1-12, deck, TOP+.1, "roof")
    if far:
        return
    for k in range(6):
        block(m, "bar", X0+12+5.4*k, X0+15.6+5.4*k, Y1-8.5, Y1-4.5, deck, TOP-.4, "dark")
    for k in range(7):
        block(m, "bar", X0+4, X0+8, Y0+12+5.2*k, Y0+15.4+5.2*k, deck, TOP-.4, "dark")


def service(m, far):
    """The tower for lifts and plant: pale glass on its narrow ends, and dark metal with louvres on the long sides."""
    x0, x1, y0, y1, top = SERVICE
    lines = [z for z in HEAVY if z < 60] + [SHOULDER - FLOOR*24, SHOULDER - FLOOR*21, top]
    for p, q, name in (((x0, y0), (x1, y0), "south"), ((x1, y0), (x1, y1), "east"),
                       ((x1, y1), (x0, y1), "north"), ((x0, y1), (x0, y0), "west")):
        f = front(m, p, q)
        w, ends = f.length, name in ("south", "north")
        flat(f, "pale" if ends else "dark", 0, w, DEEP, top, 0)
        if far:
            for z in lines:
                flat(f, "steel" if ends else "bar", 0, w, z-.45, z, .3)
            continue
        for z in lines:
            f.box("steel" if ends or name == "west" else "bar", 0, w, z-.4, z, 0, .16, (3, 4, 5))
        for x in (.35, w-.35):
            f.box("steel", x-.35, x+.35, DEEP, top, 0, .18, (0, 1, 4))
        if ends:
            for k in range(1, 8):
                flat(f, "bar", w*k/8-.05, w*k/8+.05, DEEP, top, .06)
            for k in range(26):
                flat(f, "bar", 0, w, top - FLOOR*k - .06, top - FLOOR*k + .06, .08)
            continue
        for k in range(1, 9):                  # Joints of the metal panels
            flat(f, "bar", w*k/9-.05, w*k/9+.05, DEEP, top, .05)
        for z in np.arange(top-FLOOR, 2, -FLOOR/2):
            flat(f, "bar", 0, w, z-.05, z+.05, .05)
        if name == "west":                     # Louvres, above the roof of the building beside it
            for a, b, lo, hi in ((w*4/9, w-1.2, 94.6, 101.4), (w*4/9, w-1.2, 88.6, 91), (w*4/9, w-1.2, 84.2, 86.6),
                                 (1.2, w*3/9, 94.6, 101.4)):
                flat(f, "roof", a, b, lo, hi, .08)
                for z in np.arange(lo+.2, hi-.2, .7):
                    flat(f, "dark", a+.15, b-.15, z, z+.4, .11)
    sheet(m, "roof", x0, x1, y0, y1, top)
    x0, x1, y0, y1, top = LINK
    block(m, "dark", x0, x1, y0, y1, DEEP, top, "roof")
    if not far:
        f = front(m, (x0, y0), (x1, y0))
        g = front(m, (x1, y1), (x0, y1))
        for h in (f, g):
            for z in FLOORS:
                if 0 < z < top:
                    flat(h, "bar", 0, h.length, z-.12, z, .05)
        block(m, "bar", x0+1, x0+5, y0+13, y0+35, top, top+.9, "dark")


def post(m, x, y, lo, hi, r, sides, name="steel"):
    t = np.arange(sides)*2*np.pi/sides
    e, n = at(x, y)
    m.prism(name, [(e + r*np.cos(q), n + r*np.sin(q)) for q in t], lo, hi)


def foot(m, far):
    """Tall lobbies to the north and the east: glass 2.6 m behind round columns, under a low roof that stands out."""
    for name, reach, a, b in (("north", 1.9, 1.6, 8.4), ("east", 1.9, 2.4, 9.4)):
        out, n = DEPTH[name], 12 if name == "east" else 10
        f = front(m, *side(name, out))
        w = f.length
        flat(f, "glass:lit", 0, w, DEEP, LOW, -2.6)
        # The ceiling, the edge of the floor above and the low roof
        f.box("steel", 0, w, LOW-.5, LOW+.1, -2.6, .3)
        f.box("steel", a*BAY, b*BAY, LOW-.6, LOW, .3, reach)
        for k in range(0, n+1, 2):
            c = f.a + f.along*min(max(k*BAY, .7), w-.7) - f.out*.6
            x, y = (c-CORNER) @ U, (c-CORNER) @ V
            post(m, x, y, DEEP, LOW-.5, .55, 4 if far else 12)
        if far:
            continue
        for z in (.2, 3.4, 6.6, 9.8):
            f.box("steel", 0, w, z-.08, z+.08, -2.6, -2.45, (3, 5))
        for k in range(n*2+1):
            x = min(max(k*BAY/2, .08), w-.08)
            f.box("bar", x-.08, x+.08, DEEP, LOW-.5, -2.6, -2.42, (0, 1, 4))
        mid = w/2
        f.box("steel", mid-6, mid+6, 3.3, 3.65, -2.6, 1.4)
        for k in (-1, 0, 1):                   # Revolving doors
            c = f.a + f.along*(mid + 3.6*k) - f.out*2.3
            x, y = (c-CORNER) @ U, (c-CORNER) @ V
            post(m, x, y, DEEP, 2.6, 1.2, 12, "glass")
            post(m, x, y, 2.6, 3, 1.3, 12)
            for q in range(6):
                post(m, x + 1.22*np.cos(q*np.pi/3), y + 1.22*np.sin(q*np.pi/3), DEEP, 2.6, .06, 4)
    # The south side has no low roof. Its doors stand in a plain portal.
    f = front(m, *side("south", DEPTH["south"]))
    mid = f.length/2
    f.box("steel", mid-4.3, mid+4.3, 3.6, 4.1, 0, 1.8)
    if not far:
        for k in (-4.3, 4):
            f.box("steel", mid+k, mid+k+.3, DEEP, 3.6, 0, 1.6, (0, 1))
        flat(f, "glass:lit", mid-4, mid+4, DEEP, 3.6, .45)
        for k in range(9):
            f.box("dark", mid-4+k-.05, mid-4+k+.05, DEEP, 3.6, .45, .55, (0, 1, 4))


def build(far):
    colours = {**MATERIALS, "glass": (0x4C6274, 0, .08), "steel": (0xB3B2B1, .3, .4)} if far else MATERIALS
    m, rng = Model(colours), np.random.default_rng(25)
    shaft(m, far, rng)
    roof(m, far)
    service(m, far)
    foot(m, far)
    m.save(Path(__file__).with_name("25-canada-square-far.glb" if far else "25-canada-square.glb"))


build(False)
build(True)
