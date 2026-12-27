"""22 Bishopsgate. OSM way/717332347 and its parts, from E533114 N181241, give the plan: a bundle of tall glass blocks
that end at different heights. The 1 m survey gives the four roofs. Photo 10 gives the floors: 3.9 m each up to 242.8 m,
then taller ones, and two double plant floors. Photos 01, 09 and 10 give the crown, photos 00 and 04 the panes.
No photo shows the foot below about 15 m, so the lobby and the canopies are a guess."""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

MATERIALS = {"glass": (0x86A6C4, 0, .08), "glass:band": (0x6A7892, 0, .08), "glass:pale": (0xB4C9D8, 0, .08),
             "glass:top": (0x86B4C4, 0, .08), "steel": (0x9AA8B6, .3, .4), "panel": (0x9DAEBE, 0, .5),
             "dark": (0x2C3238, .2, .6), "roof": (0x858C93, .1, .8)}
FLOOR, PANE = 3.9, 1.5
LOBBY, OFFICES = 12.7, 242.8                   # The lowest office floor and the highest
TOP_A, TOP_B, TOP_C, TOP_D = 278.7, 257.7, 219.4, 211.6
FLOORS = [LOBBY + FLOOR*k for k in range(60)]
UPPER = [248.8, 253.7, 257.7, 263.5, 269.8]    # Floors of the public gallery and the restaurants, then the crown
PLANT = (110.2, 118.0), (176.5, 184.3)
CROWN, LOUVRE_B = 269.8, 248.8                 # Where the louvres begin on the two tall blocks
DEEP = -4
LIFT = .57                                     # Heights here are above 16.23 m, and the map puts the tower at 15.66 m

# The corners of the four blocks, from OSM. A is the tallest, B wraps round it, C is north west and D south east.
A = [(-38.96, -21.84), (-36.06, -23.42), (-25.05, -25.15), (11.07, -2.62), (21.27, 13.91), (10.68, 20.59),
     (-24.61, -2.31), (-27.56, -4.12)]
B = [(-25.05, -25.15), (-22.7, -26.49), (-10.74, -28.74), (12.58, -14.46), (20.98, -1.41), (30.79, 15.24),
     (37.28, 18.93), (43.68, 29.03), (34.67, 34.76), (32.54, 33.64), (23.88, 38.92), (21.74, 37.63), (-10.6, 17.86),
     (-13.87, 15.87), (-24.61, -2.31), (10.68, 20.59), (21.27, 13.91), (11.07, -2.62)]
C = [(-10.6, 17.86), (21.74, 37.63), (13.08, 43.52), (1.36, 35.93)]
D = [(-10.74, -28.74), (-8.45, -30.48), (1.9, -32.47), (12.68, -26.03), (18.46, -17.01), (19.59, -11.31),
     (20.98, -1.41), (12.58, -14.46)]
ANNEXE = [(-39.77, -37.57), (-11.52, -37.03), (-8.45, -30.48), (-10.74, -28.74), (-22.7, -26.49), (-25.05, -25.15),
          (-36.06, -23.42), (-36.42, -24.05), (-39.75, -29.9)]
TERRACE = [A[0], A[1], A[2], (-19.96, -21.97), A[6], A[7]]      # The open south west corner of the crown
# (from, to, bottom, top, plant floors): win has windows, plain has flat panes and slit has louvres in them.
FACES = [
    (A[0], A[1], DEEP, CROWN, "win"), (A[1], A[2], LOBBY, CROWN, "win"), (A[6], A[7], DEEP, CROWN, "win"),
    (A[7], A[0], DEEP, CROWN, "win"), (A[2], A[3], TOP_B, CROWN, ""), (A[3], A[4], TOP_B, CROWN, ""),
    (A[4], A[5], TOP_B, CROWN, ""),
    (B[0], B[1], LOBBY, TOP_B, "plain"), (B[1], B[2], LOBBY, TOP_B, "slit"), (B[2], B[3], TOP_D, TOP_B, ""),
    (B[3], B[4], TOP_D, TOP_B, ""), (B[4], B[5], DEEP, TOP_B, "plain"), (B[5], B[6], LOBBY, TOP_B, "plain"),
    (B[6], B[7], LOBBY, TOP_B, "plain"), (B[7], B[8], LOBBY, TOP_B, "slit"), (B[8], B[9], LOBBY, TOP_B, "plain"),
    (B[9], B[10], DEEP, TOP_B, "plain"), (B[10], B[11], DEEP, TOP_B, "plain"), (B[12], B[13], DEEP, TOP_B, "plain"),
    (B[13], B[14], DEEP, TOP_B, "plain"),
    (C[1], C[2], DEEP, TOP_C, "plain"), (C[2], C[3], DEEP, TOP_C, "plain"), (C[3], C[0], DEEP, TOP_C, "plain"),
    (D[0], D[1], LOBBY, TOP_D, "plain"), (D[1], D[2], DEEP, TOP_D, "slit"), (D[2], D[3], DEEP, TOP_D, "slit"),
    (D[3], D[4], DEEP, TOP_D, "slit"), (D[4], D[5], DEEP, TOP_D, "plain"), (D[5], D[6], DEEP, TOP_D, "plain"),
    (B[9], B[5], DEEP, LOBBY, ""),             # The lobby under the corner that hangs over in the north east
]
# Louvres round the top: (from, to, bottom, top). The terrace of the crown stays open.
LOUVRES = [((-19.96, -21.97), A[3], CROWN, TOP_A), (A[3], A[4], CROWN, TOP_A), (A[4], A[5], CROWN, TOP_A),
           (A[5], A[6], CROWN, TOP_A), (B[11], B[12], LOUVRE_B, TOP_B), (B[4], B[5], LOUVRE_B, TOP_B),
           (B[5], B[6], LOUVRE_B, TOP_B), (B[6], B[7], LOUVRE_B, TOP_B), (B[3], B[4], LOUVRE_B, TOP_B)]
# The blind walls to the north west, above the roof of the next block.
BLIND = [(A[5], A[6], TOP_B, CROWN), (B[11], B[12], TOP_C, LOUVRE_B)]
DOORS = (A[7], A[0]), (B[13], B[14]), (B[4], B[5])
GROUND = [(-39.8, -37.6, .6), (-11.5, -37, -.9), (12.7, -26, -1.1), (21, -1.4, -.85), (30.8, 15.2, -.8), (43.7, 29, -.8),
          (23.9, 38.9, -.65), (13.1, 43.5, -.4), (1.4, 35.9, -.05), (-10.6, 17.9, .2), (-24.6, -2.3, .55), (-39, -21.8, .73)]


def front(m, a, b):
    """A wall with the block on its left, so outside is on the right when going from a to b."""
    a, b = np.array(a), np.array(b)
    n = np.array([a[1]-b[1], b[0]-a[0]])
    f = Front(m, a, b, (a+b)/2 + n)
    return f


def ground(p):
    """The survey's ground beside the tower, from its nearest corners."""
    d = [(1/(.5 + np.hypot(p[0]-x, p[1]-y))**2, z) for x, y, z in GROUND]
    return sum(w*z for w, z in d) / sum(w for w, _ in d)


def flat(f, name, a, b, lo, hi, d):
    if b-a > .01 and hi-lo > .01:
        f.relief(name, s.box(a, lo, b, hi), d, d, "none")


def sheet(m, name, ring, y, down=False):
    """A flat floor, or a ceiling that faces down."""
    for t in s.get_parts(s.constrained_delaunay_triangles(s.Polygon(ring))):
        c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
        t = np.array([(x, y, -n) for x, n in c])
        m.add(name, [t[::-1] if down else t])


def joints(w):
    """Whole panes in the middle and a narrow one at each end, as in photo 00. A small facet has two panes."""
    if w < 5:
        return [w/2]
    n = int((w-.6)/PANE)
    rest = (w - n*PANE)/2
    return [rest + PANE*k for k in range(n+1)]


def slots(f, lo, hi, pitch=PANE, width=.72):
    """Dark louvres between pale panels."""
    flat(f, "panel", 0, f.length, lo, hi, .1)
    n = max(1, round((f.length-.5)/pitch))
    for k in range(n):
        x = f.length/2 + (k - (n-1)/2)*pitch
        flat(f, "dark", x-width/2, x+width/2, lo+.35, hi-.35, .16)


def facade(m, a, b, lo, hi, plant, rng):
    f = front(m, a, b)
    w, xs = f.length, joints(f.length)
    offices = min(hi, OFFICES)
    flat(f, "glass", 0, w, lo, offices, 0)
    flat(f, "glass:top", 0, w, max(lo, OFFICES), hi, 0)
    low = max(lo, LOBBY)
    if plant in ("plain", "slit"):
        for z0, z1 in PLANT:
            if lo < z0 < hi:
                flat(f, "panel" if plant == "slit" else "glass", 0, w, z0, z1, .1)
                flat(f, "glass:band", 0, w, (z0+z1)/2-.06, (z0+z1)/2+.06, .13)
                if plant == "slit":
                    n = int((w-1.2)/PANE)
                    for k in range(n):
                        x = w/2 + (k-(n-1)/2)*PANE
                        flat(f, "dark", x-.3, x+.3, z0+.05, z1-.05, .13)
    solid = [z for z in PLANT if plant in ("plain", "slit")]
    rows = [z for z in FLOORS if low - .1 < z < offices + .1]
    # The narrow lit strip beside each joint, and the blinds. They give the tower its fine upright lines.
    if w > 5:
        for x in xs[:-1]:
            flat(f, "glass:pale", x+.08, x+.42, low, hi, .04)
        for z in rows[:-1]:
            if any(z0 <= z + .1 and z < z1 - .1 for z0, z1 in solid):
                continue
            for x in xs[:-1]:
                if rng.random() < .07:
                    flat(f, "glass:pale", x+.42, x+PANE-.08, z+.1, z+FLOOR-.7, .04)
    for z in rows:
        if any(z0 + .1 < z < z1 - .1 for z0, z1 in solid):
            continue
        if z > low + .1 and not any(abs(z-z1) < .1 for _, z1 in solid):
            flat(f, "glass:band", 0, w, z-.62, z, .08)
        f.box("steel", 0, w, z-.05, z+.05, 0, .1, (0, 3, 4, 5) if w < 5 else (3, 4, 5))
    for z in UPPER:
        if low + .1 < z < hi - .1:
            f.box("steel", 0, w, z-.1, z+.1, 0, .12, (3, 4, 5))
    f.box("steel", 0, w, hi-.3, hi+.05, -.3, .18, (0, 3, 5))
    for x in xs:
        flat(f, "steel", x-.05, x+.05, low, hi, .11)
    for x in (.05, w-.05):                     # The bright joint where two facets meet
        flat(f, "steel", x-.05, x+.05, low, hi, .12)
    if lo < 0:
        foot(f, a, b, xs)


def foot(f, a, b, xs):
    """The lobby: tall panes between slim posts, on a dark kerb."""
    w, base = f.length, max(ground(a), ground(b)) + .15
    f.box("dark", 0, w, DEEP, base, -.2, .12, (0, 3, 5))
    for x in xs[::2] if w > 5 else xs:
        f.box("steel", x-.07, x+.07, base, LOBBY, 0, .2, (0, 1, 4))
    for z in (base+3, base+7.4):
        f.box("steel", 0, w, z-.08, z+.08, 0, .16, (3, 4, 5))
    flat(f, "glass:band", 0, w, LOBBY-1.1, LOBBY, .05)
    if (a, b) in DOORS:
        doors(f, w/2, base-.15)


def doors(f, x, y):
    """Two pairs of glass doors in a steel portal. A guess."""
    f.box("steel", x-2.6, x+2.6, y+2.6, y+2.9, 0, .5)
    for k in (-2.6, -.1, 2.4):
        f.box("steel", x+k, x+k+.2, y-.5, y+2.6, 0, .5, (0, 1))
    for k in (-1.25, 1.25):
        flat(f, "glass:pale", x+k-1.15, x+k+1.15, y-.5, y+2.6, .25)
        f.box("dark", x+k-.05, x+k+.05, y-.5, y+2.6, .25, .32, (0, 1, 4))


def crown(m):
    """The roof stands on slim posts over an open terrace in the south west corner, as in photos 09 and 10."""
    ring = TERRACE
    sheet(m, "roof", ring, CROWN)
    sheet(m, "panel", ring, TOP_A-.7, True)
    inner = front(m, TERRACE[3], TERRACE[4])
    flat(inner, "panel", 0, inner.length, CROWN, TOP_A, 0)
    flat(inner, "glass:top", 1, inner.length-1, CROWN+.3, CROWN+4.2, .05)
    # This wall looks to the south west, so it runs the other way round.
    back = front(m, TERRACE[4], TERRACE[3])
    flat(back, "panel", 0, back.length, CROWN, TOP_A, .02)
    flat(back, "glass:top", 1, back.length-1, CROWN+.3, CROWN+4.2, .06)
    for a, b in ((A[6], A[7]), (A[7], A[0]), (A[0], A[1]), (A[1], A[2]), (A[2], TERRACE[3])):
        f = front(m, a, b)
        w = f.length
        for x in [.08, *joints(w), w-.08]:
            f.box("steel", x-.08, x+.08, CROWN, TOP_A-.6, -.3, .05, (0, 1))
        for z in (CROWN+.1, CROWN+4.4):
            f.box("steel", 0, w, z-.1, z+.1, -.15, .08, (3, 5))
        f.box("steel", 0, w, TOP_A-.7, TOP_A, -.4, .1, (3, 5))


def rail(f, z):
    f.box("steel", 0, f.length, z+1.1, z+1.2, -.4, -.3, (3, 5))
    for x in np.linspace(.1, f.length-.1, max(2, round(f.length/3)+1)):
        f.box("steel", x-.05, x+.05, z, z+1.1, -.4, -.3, (0, 1))


def roofs(m, far):
    sheet(m, "roof", A, TOP_A-.05)
    sheet(m, "roof", B, TOP_B-.05)
    sheet(m, "roof", C, TOP_C-.05)
    sheet(m, "roof", D, TOP_D-.05)
    sheet(m, "roof", ANNEXE, 12)
    # The cradle for the window cleaners, where the survey has 281.5 m.
    m.prism("panel", [(-14.6, 1), (-12.9, -1.7), (-5.5, 3), (-7.2, 5.7)], TOP_A-.1, 281.4)
    corner = [B[5], B[6], B[7], B[8], B[9]]
    sheet(m, "panel", corner, LOBBY, True)
    for x, y in ((36.6, 20.2), (42, 28.8), (35.2, 33.3)):
        t = np.arange(4 if far else 12) * 2*np.pi/(4 if far else 12)
        m.prism("steel", [(x + .5*np.cos(q), y + .5*np.sin(q)) for q in t], DEEP, LOBBY)


def annexe(m, far):
    for a, b in ((ANNEXE[0], ANNEXE[1]), (ANNEXE[1], ANNEXE[2]), (ANNEXE[7], ANNEXE[8]), (ANNEXE[8], ANNEXE[0]),
                 (ANNEXE[6], ANNEXE[7])):
        f = front(m, a, b)
        w = f.length
        flat(f, "glass", 0, w, DEEP, 12, 0)
        if far:
            continue
        base = max(ground(a), ground(b)) + .15
        f.box("dark", 0, w, DEEP, base, -.2, .1, (0, 3, 5))
        for z in (4.6, 8.4, 11.8):
            f.box("steel", 0, w, z-.2, z+.2, -.3, .12, (3, 5))
        if w > 2:
            for x in np.linspace(.08, w-.08, round(w/PANE)+1):
                f.box("steel", x-.05, x+.05, base, 11.8, 0, .12, (0, 1, 4))


def canopies(m, far):
    """Glass sheets on steel arms over the pavement of Bishopsgate. A guess, because no photo shows them."""
    for a, b in ((A[7], A[0]), (B[13], B[14]), (C[3], C[0])):
        f = front(m, a, b)
        w, out = f.length, 2.2
        p = [f.at(x, h, d) for h in (5.6, 5.75) for x, d in ((1, 0), (1, out), (w-1, out), (w-1, 0))]
        for k in (1, 2, 5, 6):                 # The outer edge is higher than the wall
            p[k] = p[k] + [0, .7, 0]
        m.hexa("glass:pale", p)
        if not far:
            n = round((w-2)/3)
            for k in range(n+1):
                x = 1 + (w-2)*k/n
                m.beam("steel", f.at(x, 5.5, 0), f.at(x, 6.2, out), .12, .16, np.array([0, 1, 0]))


def write(m, name):
    for parts in m.tris.values():
        for part in parts:
            part[..., 1] += LIFT
    m.save(Path(__file__).with_name(name))


def full():
    m, rng = Model(MATERIALS), np.random.default_rng(22)
    for a, b, lo, hi, plant in FACES:
        facade(m, a, b, lo, hi, plant, rng)
    for a, b, lo, hi in BLIND:
        f = front(m, a, b)
        flat(f, "glass:pale", 0, f.length, lo, hi, 0)
        for z in [*FLOORS, *UPPER]:
            if lo + .5 < z < hi - .5:
                flat(f, "panel", 0, f.length, z-.06, z+.06, .04)
        for x in joints(f.length)[::3]:
            flat(f, "panel", x-.05, x+.05, lo, hi, .04)
        if lo == TOP_C:                        # A second bank of louvres at its north end, as in photos 01 and 08
            for k in range(11):
                flat(f, "dark", .8+PANE*k, 1.6+PANE*k, LOUVRE_B-8, LOUVRE_B-.3, .06)
    for a, b, lo, hi in LOUVRES:
        f = front(m, a, b)
        slots(f, lo, hi)
        f.box("steel", 0, f.length, hi-.35, hi+.05, -.3, .18, (0, 3, 5))
    for ring, z, n in ((C, TOP_C, (1, 2, 3)), (D, TOP_D, (0, 1, 2, 3, 4, 5))):
        for k in n:
            rail(front(m, ring[k], ring[(k+1) % len(ring)]), z)
    crown(m)
    roofs(m, False)
    annexe(m, False)
    canopies(m, False)
    write(m, "22-bishopsgate.glb")


def simple():
    """The same blocks. The panes become one colour, with a band for every second floor."""
    m = Model({**MATERIALS, "glass": (0x92ABC2, 0, .08), "glass:top": (0x94B8C5, 0, .08), "glass:band": (0x74839A, 0, .08),
               "dark": (0x5B646D, .2, .5)})
    for a, b, lo, hi, plant in FACES:
        f = front(m, a, b)
        w = f.length
        flat(f, "glass", 0, w, lo, min(hi, OFFICES), 0)
        flat(f, "glass:top", 0, w, max(lo, OFFICES), hi, 0)
        if w > 5:
            for z in FLOORS[1::2]:
                if max(lo, LOBBY) < z < hi and not (plant in ("plain", "slit") and any(z0 < z < z1 for z0, z1 in PLANT)):
                    flat(f, "glass:band", 0, w, z-.9, z+.1, .1)
            for z in UPPER:
                if lo < z < hi:
                    flat(f, "glass:band", 0, w, z-.3, z+.3, .1)
        if plant in ("plain", "slit"):
            for z0, z1 in PLANT:
                flat(f, "dark" if plant == "slit" else "glass", 0, w, z0, z1, .12)
    for a, b, lo, hi in BLIND:
        f = front(m, a, b)
        flat(f, "glass:pale", 0, f.length, lo, hi, 0)
        if lo == TOP_C:
            flat(f, "dark", .8, 17, LOUVRE_B-8, LOUVRE_B, .1)
    for a, b, lo, hi in LOUVRES:
        f = front(m, a, b)
        flat(f, "panel", 0, f.length, lo, hi, .1)
        n = max(1, round(f.length/3))
        for k in range(n):
            x = (k+.5)*f.length/n
            flat(f, "dark", x-.75, x+.75, lo+.3, hi-.3, .2)
    for a, b in ((A[6], A[7]), (A[7], A[0]), (A[0], A[1]), (A[1], A[2]), (A[2], TERRACE[3])):
        f = front(m, a, b)
        w, n = f.length, max(1, round(f.length/3))
        flat(f, "glass:pale", 0, w, CROWN, TOP_A, 0)
        for k in range(n+1):
            x = .3 + (w-.6)*k/n
            flat(f, "panel", x-.3, x+.3, CROWN, TOP_A, .1)
        flat(f, "panel", 0, w, TOP_A-.7, TOP_A, .1)
    roofs(m, True)
    annexe(m, True)
    canopies(m, True)
    write(m, "22-bishopsgate-far.glb")


full()
simple()
