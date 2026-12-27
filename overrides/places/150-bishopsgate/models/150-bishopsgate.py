"""150 Bishopsgate, also called One Bishopsgate Plaza. OSM way/556687378 and its parts, from E533299 N181480, give the plan:
three towers side by side, each wrapped in dark panels about 20.5 m wide, with wings of clear glass that end in a sharp edge.
The 1 m survey gives the roofs at 131.2, 106.2 and 81.2 m and the plant room at 137 m. OSM gives the tops of the glass screens
on the panels, 136, 110 and 84 m. The roofs are eight storeys apart, so a storey is 3.125 m.
Photo 04 counts 36 storeys on the west panel, with a plant floor in the middle, so the panels begin at 18.7 m. The lines of
photo 05 agree. Photo 05 gives the columns, the canopy and the windows, photo 06 the south side, photos 02 and 07 the north.
No photo shows the east side or the foot in the north. They follow the other sides. The depth of the canopy is an estimate.
x runs along the south side and v along the west side, 26.9 degrees off the grid."""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Front, Model

MATERIALS = {"glass": (0x6E97AC, 0, .08), "glass:window": (0x96ACBB, 0, .1), "glass:screen": (0xAEBFCB, 0, .08),
             "bronze": (0x2F2926, .3, .5), "brown": (0x5F5042, .25, .5), "steel": (0xB3B8BC, .3, .4),
             "column": (0x8B8C8E, 0, .7), "roof": (0x7C7E80, 0, .9)}
FAR = {**MATERIALS, "glass:window": (0x5F6C76, 0, .1)}         # The windows and the frames between them, seen as one
O, X, V = np.array([-21.22, .36]), np.array([.8916, -.4528]), np.array([.4528, .8916])
STOREY, FOOT, PLANT = 3.125, 18.7, 14          # The fourteenth storey above the lobby is the plant floor
MAIN, MID, LOW = (FOOT + STOREY*n for n in (36, 28, 20))
TOP_MAIN, TOP_MID, TOP_LOW = 136, 110, 84
DEEP = -4
FRAME = .35                                    # How far the fins stand out from the windows

TOWER = [(1.2, -5.3), (6.6, -5.3), (6.6, -7.05), (27.1, -7.05), (27.1, -6.1), (33.2, -6.1), (28.5, -1.1), (29.5, -.2),
         (20.8, 8.9), (15.2, 8.9), (15.2, 14.7), (6.4, 23.7), (5.3, 22.6), (1.4, 26.8), (1.4, 20.85), (0, 20.85), (0, 0),
         (1.2, 0)]
MIDDLE = [(5.3, 22.6), (6.4, 23.7), (15.2, 14.7), (15.2, 8.9), (20.8, 8.9), (29.5, -.2), (28.5, -1.4), (33.2, -1.4),
          (33.2, 19), (26.1, 19), (26.1, 26.8), (5.1, 26.8)]
EAST = [(33.2, -1.4), (41.1, -1.4), (41.1, 17.3), (33.2, 17.3)]


def world(p):
    return O + X*p[0] + V*p[1]


def area(ring):
    return s.Polygon([world(p) for p in ring])


def front(m, a, b, deep=0):
    """A wall with the building on the left hand, from a to b in x and v. deep moves it back."""
    a, b = world(a), world(b)
    n = np.array([b[1]-a[1], a[0]-b[0]]) / np.linalg.norm(b-a)
    a, b = a - n*deep, b - n*deep
    return Front(m, a, b, (a+b)/2 - n)


def flat(f, name, a, b, lo, hi, d):
    if b-a > .01 and hi-lo > .01:
        f.relief(name, s.box(a, lo, b, hi), d, d, "none")


def sheet(m, name, shape, y, down=False):
    for t in s.get_parts(s.constrained_delaunay_triangles(shape)):
        c = np.asarray(s.geometry.polygon.orient(t).exterior.coords)[:3]
        t = np.array([(x, y, -n) for x, n in c])
        m.add(name, [t[::-1] if down else t])


def storeys(lo, hi):
    """(number, foot) of the storeys between two heights."""
    n0, n1 = round((lo-FOOT)/STOREY), round((hi-FOOT)/STOREY)
    return [(n, FOOT + STOREY*n) for n in range(n0, n1)]


def panel(m, a, b, lo, roof, top, bays, rng, far):
    """Bronze fins with a window in every bay, and a glass screen between the same fins above the roof."""
    f = front(m, a, b, FRAME)
    w = f.length
    pitch = w/bays
    flat(f, "bronze", 0, w, lo, roof, 0)
    for n, z in storeys(lo, roof):
        if n == PLANT:
            flat(f, "brown", 0, w, z+.1, z+STOREY-.1, .03)
            continue
        if far:
            flat(f, "glass:window", .5, w-.5, z+.8, z+2.5, .12)
            continue
        flat(f, "brown", 0, w, z+.05, z+.4, .03)
        for k in range(bays):
            pane = "glass:window" if rng.random() < .8 else "glass"
            flat(f, pane, (k+.17)*pitch, (k+.83)*pitch, z+.75, z+2.75, .03)
    for x in np.linspace(0, w, bays//3+1) if far else np.linspace(.06, w-.06, bays+1):
        if far:
            flat(f, "bronze", max(0, x-.18), min(w, x+.18), lo, top, .3)
        else:
            f.box("bronze", x-.06, x+.06, lo, top, 0, FRAME, (0, 4))
    # The screen, from both sides
    flat(f, "glass:screen", 0, w, roof, top, .1)
    g = front(m, b, a, -FRAME)
    flat(g, "glass:screen", 0, w, roof, top, .1)
    f.box("bronze", 0, w, top-.15, top, -.1, FRAME, (3, 5))
    if not far:
        for x in np.linspace(.06, w-.06, bays+1):
            flat(g, "bronze", x-.06, x+.06, roof, top, .13)
    # The ends of the frame, and its lower edge over the lobby
    for x in (0, w):
        f.box("bronze", x-.02, x+.02, lo, top, 0, FRAME, (0, 4))
    if lo == FOOT:
        f.box("brown", 0, w, lo-.35, lo, -1.2, FRAME, (3, 5))


def wing(m, a, b, lo, hi, far, rods=0):
    """Clear glass with a double bronze line on each floor. rods is 1 or -1 where steel rods stand in front, and tells
    at which end the panel is: 1 for the start."""
    f = front(m, a, b)
    w = f.length
    flat(f, "glass", 0, w, lo, hi, 0)
    line = [z for _, z in storeys(FOOT, hi) if z > lo - .1] + [hi-.2]
    if lo < 0:
        line += [z for z in (5, 10.2, 15)]
    for z in line:
        if far:
            flat(f, "bronze", 0, w, z-.25, z+.25, .1)
        else:
            f.box("bronze", 0, w, z-.22, z-.08, 0, .14, (3, 5))
            f.box("bronze", 0, w, z+.08, z+.22, 0, .14, (3, 5))
    if far:
        return
    for x in {round(q, 2) for q in (.06, 1.1, w-1.3, w-.06) if 0 < q < w}:
        f.box("bronze", x-.05, x+.05, lo, hi, 0, .1, (0, 1, 4))
    if rods:
        u = lambda x: x if rods > 0 else w-x
        reach = .72*w
        for z in np.arange(hi-4*STOREY, FOOT-1, -4*STOREY):
            f.beam("steel", (u(0), z), (u(reach), z), .14, .14, 1.05)
            f.beam("steel", (u(0), z+2*STOREY), (u(reach), z), .1, .1, 1.05)
            f.beam("steel", (u(reach), z), (u(reach), z-3.4*STOREY), .1, .1, 1.05)


def metal(m, a, b, lo, hi, far, name="brown"):
    """A plain bronze side with double joints on each floor."""
    f = front(m, a, b)
    flat(f, name, 0, f.length, lo, hi, 0)
    if not far:
        for _, z in storeys(FOOT, hi):
            if z > lo - .1:
                flat(f, "bronze", 0, f.length, z-.2, z-.1, .03)
                flat(f, "bronze", 0, f.length, z+.1, z+.2, .03)


def rooms(m, a, b, lo, hi, far, turned=False):
    """The south side of the lowest tower in photo 06: five windows side by side, a blind strip and one more window."""
    f = front(m, a, b)
    w = f.length
    metal(m, a, b, lo, hi, far)
    u = (lambda x0, x1: (w-x1, w-x0)) if turned else (lambda x0, x1: (x0, x1))
    for n, z in storeys(FOOT, hi):
        if n == PLANT:
            continue
        for x0, x1 in ((.9, 5), (6.7, 7.7)):
            if far:
                flat(f, "glass", *u(x0, x1), z+.55, z+2.75, .1)
                continue
            count = 5 if x0 < 1 else 1
            for k in range(count):
                p = (x1-x0)/count
                flat(f, "glass", *u(x0+p*k+.06, x0+p*(k+1)-.06), z+.4, z+2.85, .04)
    for x0, x1 in ((.9, 5), (6.7, 7.7)):       # Two tall storeys at the foot
        for z0, z1 in ((4.5, 11), (11.6, FOOT-.4)):
            flat(f, "glass", *u(x0, x1), z0, z1, .1)
    if not far:
        f.box("bronze", 0, w, hi-.3, hi, -.3, .1, (3, 5))


def lobby(m, a, b, far, columns, back=2.2):
    """Tall glass behind round columns, under a panel."""
    f = front(m, a, b, back)
    w = f.length
    flat(f, "glass", 0, w, DEEP, FOOT, 0)
    under = s.Polygon([world(a), world(b), *(f.b, f.a)])
    sheet(m, "brown", under, FOOT-.35, True)
    if not far:
        f.box("bronze", 0, w, DEEP, .25, -.1, .12, (0, 3, 5))
        for z in (4.4, 6.2, 12.2, 15.2):
            f.box("bronze", 0, w, z-.09, z+.09, 0, .15, (3, 5))
        for x in np.linspace(.08, w-.08, 9):
            f.box("bronze", x-.07, x+.07, 0, FOOT-.3, 0, .2, (0, 1, 4))
    n = 5 if far else 16
    t = np.arange(n)*2*np.pi/n
    if columns:
        g = front(m, a, b, .8)
        for k in range(4):
            c = g.at(w/2 + (k-1.5)*6.2, 0, 0)
            ring = [(c[0] + .62*np.cos(q), -c[2] + .62*np.sin(q)) for q in t]
            m.prism("column", ring, DEEP, FOOT-.35)
            if not far:
                m.prism("bronze", [(c[0] + .78*np.cos(q), -c[2] + .78*np.sin(q)) for q in t], 14.2, 14.9)
    return f


def doors(f, x):
    f.box("bronze", x-3.4, x+3.4, 3.1, 3.5, 0, 1.2)
    for k in (-3.4, -1.2, 1, 3.2):
        f.box("bronze", x+k, x+k+.2, -.6, 3.1, 0, .6, (0, 1, 4))
    for k in (-2.2, 2.2):
        flat(f, "glass:window", x+k-1, x+k+1, -.6, 3.1, .25)


def canopy(m, far):
    """Glass on slanting steel beams over the west entrance, as in photo 05. The outer edge is higher."""
    v0, v1, deep, z0, z1 = -3.4, 23.6, 7, 15, 16.5
    at = lambda x, v, h: np.array([*world((x, v)), 0])[[0, 2, 1]]*[1, 0, -1] + [0, h, 0]
    q = [at(0, v0, z0), at(0, v1, z0), at(-deep, v1, z1), at(-deep, v0, z1)]
    m.hexa("glass:screen", [*q, *(p + [0, .12, 0] for p in q)])
    up = np.array([0, 1., 0])
    if far:
        for x, h in ((0, z0), (-deep, z1)):
            m.beam("steel", at(x, v0, h), at(x, v1, h), .3, .35, up)
        return
    for v in np.linspace(v0+.1, v1-.1, 13):
        m.beam("bronze", at(0, v, z0-.2), at(-deep, v, z1-.2), .14, .34, up)
    for k in (0, .35, .7, 1):
        m.beam("steel", at(-deep*k, v0, z0+(z1-z0)*k+.2), at(-deep*k, v1, z0+(z1-z0)*k+.2), .14, .14, up)


def tower(m, rng, far):
    t = TOWER
    side = lambda k: (t[k], t[(k+1) % len(t)])
    wing(m, *side(0), DEEP, MAIN, far)                         # The glass corner in the south west
    metal(m, *side(1), DEEP, MAIN, far)
    panel(m, *side(2), FOOT, MAIN, TOP_MAIN, 18, rng, far)     # South
    metal(m, *side(3), DEEP, MAIN, far)
    wing(m, *side(4), DEEP, MAIN, far, 1)                      # The sharp glass edge in the south east
    wing(m, *side(5), DEEP, MAIN, far)
    metal(m, *side(6), MID, MAIN, far)
    panel(m, *side(7), MID, MAIN, TOP_MAIN, 11, rng, far)
    metal(m, *side(8), MID, MAIN, far)
    metal(m, *side(9), MID, MAIN, far)
    panel(m, *side(10), MID, MAIN, TOP_MAIN, 11, rng, far)
    metal(m, *side(11), MID, MAIN, far)
    wing(m, *side(12), DEEP, MAIN, far)                        # The sharp glass edge in the north west
    wing(m, *side(13), DEEP, MAIN, far, -1)
    metal(m, *side(14), DEEP, MAIN, far)
    panel(m, *side(15), FOOT, MAIN, TOP_MAIN, 18, rng, far)    # West, towards Bishopsgate
    metal(m, *side(16), DEEP, MAIN, far)
    wing(m, *side(17), DEEP, MAIN, far, 1)
    f = lobby(m, *side(15), far, True)
    if not far:
        doors(f, f.length/2)
    lobby(m, *side(2), far, True)
    sheet(m, "roof", area(t), MAIN)
    plant = [(4.5, -1.5), (24.5, -1.5), (24, 3.5), (19.5, 8), (16, 8), (14, 13), (12, 15.5), (4.5, 15.5)]
    m.prism("brown", [world(p) for p in plant], MAIN, 136.8, "roof")


def middle(m, rng, far):
    panel(m, MIDDLE[10], MIDDLE[11], FOOT, MID, TOP_MID, 18, rng, far)     # North
    metal(m, MIDDLE[11], MIDDLE[0], DEEP, MID, far, "bronze")
    wing(m, MIDDLE[8], MIDDLE[9], DEEP, MID, far)
    wing(m, MIDDLE[9], MIDDLE[10], DEEP, MID, far)
    panel(m, MIDDLE[7], MIDDLE[8], LOW, MID, TOP_MID, 18, rng, far)        # East, above the lowest tower
    metal(m, (33.2, 17.3), MIDDLE[8], DEEP, LOW, far)
    metal(m, MIDDLE[6], MIDDLE[7], DEEP, MID, far, "bronze")
    lobby(m, MIDDLE[10], MIDDLE[11], far, False, .8)
    sheet(m, "roof", area(MIDDLE), MID)


def lowest(m, rng, far):
    rooms(m, EAST[0], EAST[1], DEEP, LOW, far)
    panel(m, EAST[1], EAST[2], FOOT, LOW, TOP_LOW, 16, rng, far)
    rooms(m, EAST[2], EAST[3], DEEP, LOW, far, True)
    lobby(m, EAST[1], EAST[2], far, False, .8)
    sheet(m, "roof", area(EAST), LOW)
    m.prism("brown", [world(p) for p in ((35, 2), (39, 2), (39, 13), (35, 13))], LOW, LOW+1.6, "roof")


def rails(m):
    """Glass rails on the roofs above the wings, where photo 04 shows them."""
    for a, b, z in ((TOWER[17], TOWER[0], MAIN), (TOWER[0], TOWER[1], MAIN), (TOWER[4], TOWER[5], MAIN),
                    (TOWER[13], TOWER[14], MAIN), (MIDDLE[8], MIDDLE[9], MID), (MIDDLE[9], MIDDLE[10], MID),
                    (EAST[0], EAST[1], LOW)):
        f, g = front(m, a, b, .15), front(m, b, a, -.15)
        flat(f, "glass:screen", 0, f.length, z, z+1.2, .02)
        flat(g, "glass:screen", 0, f.length, z, z+1.2, .02)
        f.box("steel", 0, f.length, z+1.15, z+1.27, -.06, .06, (3, 5))


def build(name, far):
    m, rng = Model(FAR if far else MATERIALS), np.random.default_rng(150)
    tower(m, rng, far)
    middle(m, rng, far)
    lowest(m, rng, far)
    canopy(m, far)
    if not far:
        rails(m)
    m.save(Path(__file__).with_name(name))


build("150-bishopsgate.glb", False)
build("150-bishopsgate-far.glb", True)
