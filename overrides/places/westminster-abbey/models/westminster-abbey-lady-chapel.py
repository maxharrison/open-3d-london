"""The Lady Chapel of Henry VII at the east end of Westminster Abbey, built from 1503 to 1512: bays like folded screens
between octagonal turrets with onion caps, flying buttresses with wheels of stone, and a parapet like lace."""

from pathlib import Path

import numpy as np
import shapely as s

from abbey import *
from abbey import DEPTH, Model

HERE = Path(__file__).resolve().parent
POINT = np.array([530140, 179487])
BATH = "stone:bath"
COLOURS = {k: v for k, v in MATERIALS.items() if k not in ("stone:honey", "wood")} | {BATH: (0x8E7B66, 0, .95), "gold": (0xA88640, .4, .5)}

# Heights, from the survey and two photos whose cameras were fitted to the turrets in OSM.
FOOT, SILLS, HEAD = 7.0, 7.9, 14.1          # the plain foot, and the windows of the aisles
CORNICE, RAIL = 16.1, 17.6                  # the cornice of the aisles, and the top of the parapet on it
NICHE, CANOPY, CAP, TIP = 17.6, 21.0, 22.7, 27.2     # the upper part of the turrets
WALL, TOP, LACE = 25.5, 28.0, 29.4          # the head of the high windows, the high cornice and its parapet
SPIKE = 33.3                                # the tips of the pinnacles beside the high windows

# The middles of the turrets on the north side, from OSM. The south side is alike.
TURRETS = [(44.25, 10.72), (48.4, 10.8), (52.7, 10.85), (56.95, 10.9), (61.3, 10.9), (68.6, 9.5), (74.2, 4.0)]
RADIUS = 1.25
HIGH = [(43.0, 6.2), (66.8, 6.2), (71.0, 2.75), (71.0, -2.75), (66.8, -6.2), (43.0, -6.2)]
SPOTS = [44.35, 48.55, 52.75, 57.0, 61.4]   # the pinnacles of the high wall
# The folded walls between the turrets, from west to east, from OSM.
BAYS = [[(41.5, 11.1), (43.6, 11.13)]] + \
       [[(x + .8, 10.8), (x + 1.35, 11.6), (x1 - 1.35, 11.6), (x1 - .8, 10.8)] for x, x1 in zip([t[0] for t in TURRETS[:4]], [t[0] for t in TURRETS[1:5]])] + \
       [[(62.1, 11.1), (63.0, 11.2), (64.0, 11.25), (65.4, 11.7), (66.25, 11.0), (68.0, 10.0)],
        [(69.2, 9.4), (70.3, 8.6), (71.1, 8.55), (72.6, 7.8), (72.75, 6.85), (73.2, 6.3), (73.7, 4.6)],
        [(74.3, 3.3), (74.6, 2.3), (74.9, 1.6), (75.6, 0), (74.9, -1.6), (74.6, -2.3), (74.3, -3.3)]]


def ribs(f, name, a, b, z0, z1, pitch, d=.07, wide=.09):
    n = max(1, round((b - a) / pitch))
    for k in range(n + 1):
        rib(f, name, min(max(a + (b - a) * k / n, a + wide / 2), b - wide / 2), wide, z0, z1, 0, d)


def screen(f):
    """One face of a folded bay: a wall of glass in a grid of stone, between bands of small panels."""
    w = f.size
    f.sweep("stone", [(.22, DEPTH), (.22, 6.2), (.1, FOOT - .2), (.1, FOOT), (0, FOOT + .1)], 0, w, False)
    holes = []
    if w > .7:
        n = max(1, round((w - .16) / .5))
        q = (w - .16) / n
        for z0, z1 in ((SILLS, 9.35), (9.5, 10.95), (11.1, 12.55), (12.7, HEAD)):
            for k in range(n):
                a = .08 + k * q
                holes.append(s.Polygon([(a + .035, z0), (a + q - .035, z0), (a + q - .035, z1 - .2), (a + q / 2, z1), (a + .035, z1 - .2)]))
        f.plate("leaded", s.box(-.1, SILLS - .05, w + .1, HEAD + .05), -.12)
    f.plate(BATH, s.box(0, FOOT, w, CORNICE).difference(s.union_all(holes)) if holes else s.box(0, FOOT, w, CORNICE))
    ribs(f, BATH, 0, w, FOOT + .15, SILLS - .12, .4)
    ribs(f, BATH, 0, w, HEAD + .55, CORNICE - .55, .3)
    f.sweep(BATH, [(0, HEAD + .15), (.12, HEAD + .3), (0, HEAD + .45)], 0, w, False)
    f.sweep(BATH, [(0, CORNICE - .5), (.24, CORNICE - .2), (.24, CORNICE), (-.1, CORNICE + .05)], 0, w, False)


def lace(f, name, z0, z1, a=None, b=None, pitch=.95, back=True):
    """A pierced parapet: a rail, a foot, and diamonds between them."""
    a, b = a or 0, b or f.size
    n = max(1, round((b - a) / pitch))
    w = (b - a) / n
    mid, high = (z0 + z1) / 2, (z1 - z0) / 2 - .2
    holes = []
    for k in range(n):
        c = a + (k + .5) * w
        for q in (-1, 1):
            holes.append(s.Polygon([(c + q * .07, mid + .05 + high * .8), (c + q * .07, mid - .05 - high * .8), (c + q * (w / 2 - .1), mid)][::q]).buffer(0))
        for q in (-1, 1):
            for e in (-1, 1):
                holes.append(s.Polygon([(c + q * (w / 2 - .07), mid + e * .2), (c + q * (w / 2 - .07), mid + e * high), (c + q * .16, mid + e * high)]).buffer(0))
    g = s.box(a, z0, b, z1).difference(s.union_all(holes))
    f.plate(name, g, .1)
    if back:
        h = Face(f.m, f.spot(f.size, -.05), f.spot(0, -.05))
        h.plate(name, s.affinity.scale(g, -1, 1, origin=(f.size / 2, 0)))
    f.box(name, a, b, z1 - .02, z1 + .12, -.1, .16, (0,))


def turret(m, x, y, far=False):
    r = RADIUS
    away = np.array([x - min(x, 66.), y]) if x > 65 else np.array([0, y])
    away = away / np.linalg.norm(away)
    if far:
        turned(m, BATH, x, y, [(r + .1, DEPTH), (r, FOOT), (r, 21.0), (r + .15, 22.5)], 6)
        turned(m, "stone:worn", x, y, [(r + .1, 22.5), (.85, 25), (0, TIP + .3)], 6)
        return
    turned(m, "stone", x, y, [(r + .2, DEPTH), (r + .2, 6.1), (r + .08, 6.6), (r + .08, FOOT)])
    body = [(r + .08, FOOT), (r, FOOT + .1), (r, 8.2)]
    for z in (8.4, 10.8, 12.3, 14.4):
        body += [(r, z - .2), (r + .13, z), (r, z + .15)]
    body += [(r, CORNICE - .4), (r + .2, CORNICE - .1), (r + .2, CORNICE + .05), (r, CORNICE + .25), (r, NICHE), (r + .08, NICHE + .1), (r - .22, NICHE + .2), (r - .22, CANOPY)]
    turned(m, BATH, x, y, body)
    turned(m, BATH, x, y, [(r - .22, CANOPY - .05), (r + .12, CANOPY + .1), (r + .16, CANOPY + .8), (r, CANOPY + .95), (r, CAP - .35), (r + .2, CAP - .1), (r + .2, CAP + .05)])
    turned(m, "stone:worn", x, y, [(r + .2, CAP + .05), (1.12, CAP + .45), (1.0, 24.0), (.74, 24.9), (.42, 25.7), (.24, 26.4), (.3, 26.6), (.12, TIP - .1), (.1, TIP), (0, TIP + .1)])
    for k in range(8):                      # each side: panels low down, shafts and a pointed canopy at the niches
        a = np.radians(45 * k)
        g = np.array([np.cos(a), np.sin(a)])
        t = np.array([-g[1], g[0]])
        c = np.array([x, y]) + g * r * np.cos(np.pi / 8)
        half = r * np.sin(np.pi / 8)
        f = Face(m, c - t * half, c + t * half)
        corner = np.array([x, y]) + r * np.array([np.cos(a + np.pi / 8), np.sin(a + np.pi / 8)])
        out = g @ away
        block(m, BATH, corner * .97 + np.array([x, y]) * .03, corner - [x, y], .2, .2, NICHE, CANOPY + .1, (0, 1))
        for j, (z, d) in enumerate(((23.4, 1.08), (24.4, .88), (25.5, .5))):
            e = (corner - [x, y]) / r
            fin(m, "stone:worn", np.array([x, y]) + e * (d - .08), e, .16, [(0, z - .2), (.3, z), (.24, z + .28), (0, z + .22)], "stone:worn")
        if out < -.3:
            continue
        for z0, z1 in ((8.6, 10.5), (12.5, 14.1), (14.6, 15.6)):
            for u in (.28, half * 2 - .28):
                rib(f, BATH, u, .1, z0, z1, 0, .07)
        f.relief("stone", s.box(half - .38, CORNICE + .3, half + .38, NICHE - .05).difference(s.Polygon([(half - .26, 16.95), (half, 16.5), (half + .26, 16.95), (half, 17.4)])), 0, .05, "none")
        f.box(BATH, half - .17, half + .17, NICHE + .1, NICHE + 1.7, -.22, -.02, (0, 4))     # a pedestal
        f.box(BATH, half - .25, half + .25, NICHE + 1.65, NICHE + 1.9, -.22, .06, (4,))
        gablet(f, BATH, half, .36, CANOPY + .05, .85, 0, .26, BATH)
    # A gilded vane.
    turned(m, "gold", x, y, [(.05, TIP), (.05, 29.2), (0, 29.35)], 4)
    for q in (1, -1):
        quad(m, "gold", at(x, y, 28.3), at(x + .6, y + .25, 28.3), at(x + .6, y + .25, 28.8), at(x, y, 28.8), (-.3 * q, .75 * q, 0))


def buttress(m, wall, turret_, wheel=True):
    """A flying buttress in two arms with a wheel of stone between them, from the high wall to a turret."""
    wall, end = np.asarray(wall, float), np.asarray(turret_, float)
    way = end - wall
    long = np.linalg.norm(way) - RADIUS * .85
    way /= np.linalg.norm(way)
    curve = [(0, 25.6), (0, 24.5), (.25 * long, 23.0), (.6 * long, 21.8), (long, 21.2), (long, 21.9), (.6 * long, 22.5), (.25 * long, 23.9)]
    fin(m, "stone", wall, way, .5, curve)
    fin(m, BATH, wall, way, .5, [(0, 21.4), (0, 20.5), (.5 * long, 19.0), (long, 17.0), (long, 18.4)])
    fin(m, BATH, wall, way, .5, [(0, RAIL - 1), (.5, RAIL - 1), (.5, 23.6), (0, 24.8)])
    if wheel and long > 2:
        n = np.array([way[1], -way[0]])
        r = min(1.15, long * .33)
        c, z = long * .47, 21.15
        g = ring(c, z, r, 12).difference(s.union_all([ring(c + .56 * r * np.cos(a), z + .56 * r * np.sin(a), .3 * r, 6, a) for a in np.radians(np.arange(6) * 60)] + [ring(c, z, .2 * r, 6)]))
        for q in (1, -1):
            f = Face(m, *((wall + n * .12, wall + n * .12 + way) if q > 0 else (wall - n * .12, wall - n * .12 - way)))
            f.plate(BATH, g if q > 0 else s.affinity.scale(g, -1, 1, origin=(0, 0)))


def spike(m, x, y):
    """A slim pinnacle beside a high window."""
    turned(m, "stone", x, y, [(.5, RAIL - 1), (.5, 24.8), (.58, 24.95), (.45, 25.1), (.45, TOP), (.55, TOP + .15), (.36, TOP + .4), (.36, 30.4), (.48, 30.55), (.3, 30.8)], 6, 0)
    turned(m, "stone:worn", x, y, [(.3, 30.8), (.34, 31.6), (.16, 32.6), (.24, 32.8), (0, SPIKE + .2)], 4)


def high_part(m):
    line = [np.array(p) for p in HIGH[::-1]]
    for k, (a, b) in enumerate(zip(line, line[1:])):
        f = Face(m, a, b)
        straight = k in (0, 4)
        if straight:
            c = [(p + r) / 2 - 43 for p, r in zip(SPOTS, [*SPOTS[1:], 66.8])]
            c = c if k == 0 else [f.size - x for x in c]
            half = 1.4
        else:
            c, half = [f.size / 2], 1.75
        holes = []
        for x in c:
            p = pointed(x, half, 18.4, 22.3, 2.6, 4)
            holes.append(p)
            n = 4 if straight else 5
            cut = []
            for z0, z1 in ((18.5, 20.0), (20.4, 22.2)):
                cut += lights(x, half - .04, z0, z1, n, .13, 1.1, 2)
            for j in range(n - 1):
                cut.append(pointed(x + (j - (n - 2) / 2) * 2 * half / n, half / n - .07, 22.95, 23.2, .55, 2))
            cut = [q for q in cut if p.buffer(-.04).contains(q.centroid)]
            window(f, BATH, p, [q.intersection(p.buffer(-.06)) for q in cut], .45, "leaded", BATH, 22.3)
        f.plate(BATH, s.box(0, RAIL - 1, f.size, TOP).difference(s.union_all(holes)))
        f.sweep(BATH, [(0, WALL - .1), (.14, WALL + .05), (0, WALL + .2)], 0, f.size, False)
        ribs(f, BATH, 0, f.size, WALL + .25, TOP - .55, .46, .09, .11)
        f.sweep(BATH, [(0, WALL + 1.1), (.07, WALL + 1.2), (0, WALL + 1.3)], 0, f.size, False)
        f.sweep("stone", [(0, TOP - .5), (.25, TOP - .15), (.25, TOP), (-.1, TOP + .05)], 0, f.size, False)
        lace(f, "stone", TOP, LACE, pitch=1.15)
    for q in (1, -1):
        for x, t in zip(SPOTS, TURRETS):
            spike(m, x, q * 6.35)
            buttress(m, (x, q * 6.2), (t[0], q * t[1]))
        for w, t in (((66.85, 6.35), TURRETS[5]), ((71.05, 2.8), TURRETS[6])):
            spike(m, w[0], q * w[1])
            buttress(m, (w[0], q * w[1]), (t[0], q * t[1]))


def roofs(m):
    body = s.Polygon([(41.5, 11), (62, 11), (67.5, 10), (73, 5.5), (74.4, 2.5), (75.4, 0), (74.4, -2.5), (73, -5.5), (67.5, -10), (62, -11), (41.5, -11)])
    flat(m, "lead", body.difference(s.Polygon(HIGH)), 16.9)
    # A low roof behind the high parapet.
    e, top = 28.3, 30.0
    for q in (1, -1):
        quad(m, "lead", at(43, q * 6.1, e), at(66.8, q * 6.1, e), at(64.6, 0, top), at(43, 0, top), (0, q * .3, 1))
        t = np.array([at(66.8, q * 6.1, e), at(70.9, q * 2.7, e), at(64.6, 0, top)])
        m.add("lead", t if np.cross(t[1] - t[0], t[2] - t[0])[1] > 0 else t[::-1])
    m.add("lead", [at(70.9, -2.7, e), at(70.9, 2.7, e), at(64.6, 0, top)])


def west_end(m):
    """The end that stands against the choir, with its two stair turrets, and the roof of the vestibule."""
    f = Face(m, (43.0, 6.2), (43.0, -6.2))
    f.plate(BATH, s.Polygon([(0, 14), (12.4, 14), (12.4, 28.5), (6.2, 30.1), (0, 28.5)]))
    flat(m, "lead", s.box(36.9, -5, 43, 5), 17.6)
    for q in (1, -1):
        x, y = 42.5, q * 5.4
        turned(m, BATH, x, y, [(1.25, 14), (1.25, 28.3), (1.4, 28.5), (1.25, 28.7), (1.25, 32.8), (1.45, 33.1), (1.45, 33.4)])
        turned(m, "lead", x, y, [(1.45, 33.4), (1.2, 34.1), (.65, 34.8), (.1, 35.3), (0, 36)])


def full():
    m = Model(COLOURS)
    for q in (1, -1):
        for x, y in TURRETS:
            turret(m, x, q * y)
    for bay in BAYS:
        for q in (1, -1):
            if bay[0][0] > 74 and q < 0:
                continue
            line = [(x, q * y) for x, y in bay]
            line = line[::-1] if q > 0 else line
            for a, b in zip(line, line[1:]):
                f = Face(m, a, b)
                screen(f)
                if f.size > .3:
                    lace(f, "stone", CORNICE + .05, RAIL - .12, back=False)
    high_part(m)
    roofs(m)
    west_end(m)
    return m


def far():
    m = Model(COLOURS)
    for q in (1, -1):
        for x, y in TURRETS:
            turret(m, x, q * y, True)
    north = [(41.5, 11.1), (62.5, 11.4), (65.5, 11.5), (68.6, 9.5), (72.7, 7.5), (74.2, 4), (75.4, 0)]
    line = [(x, -y) for x, y in north] + north[-2::-1]
    for a, b in zip(line, line[1:]):
        f = Face(m, a, b)
        f.plate(BATH, s.box(0, DEPTH, f.size, CORNICE))
        f.box("stone", 0, f.size, CORNICE, RAIL, -.3, .1, (0,))
        n = 5 if f.size > 15 else 1
        for k in range(n):
            w = f.size / n
            c = (k + .5) * w if n == 1 else (0.5 + 4.27 * (k + .5) + (0 if a[1] < 0 else 0))
            c = min(c, f.size - 1)
            h = .95 if n > 1 else max(.4, f.size / 2 - 1.2)
            f.plate("leaded", s.box(c - h, SILLS, c + h, HEAD), .06)
    line = HIGH[::-1]
    for k, (a, b) in enumerate(zip(line, line[1:])):
        f = Face(m, a, b)
        f.plate(BATH, s.box(0, 16, f.size, TOP))
        f.box("stone", 0, f.size, TOP, LACE, -.2, .1, (0,))
        c = [(p + r) / 2 - 43 for p, r in zip(SPOTS, [*SPOTS[1:], 66.8])] if k in (0, 4) else [f.size / 2]
        for x in c:
            x = f.size - x if k == 4 else x
            f.plate("leaded", pointed(x, 1.3 if k in (0, 4) else 1.7, 18.4, 22.3, 2.5, 1), .06)
    for q in (1, -1):
        for w, t in [*(((x, 6.2), t) for x, t in zip(SPOTS, TURRETS)), ((66.85, 6.3), TURRETS[5]), ((71.05, 2.8), TURRETS[6])]:
            w, t = np.array([w[0], q * w[1]]), np.array([t[0], q * t[1]])
            turned(m, "stone", *w, [(.5, 16.5), (.45, 30.6), (0, SPIKE)], 4)
            long = np.linalg.norm(t - w) - 1.1
            fin(m, "stone", w, t - w, .5, [(0, 25.4), (0, 20.8), (long, 17.6), (long, 21.8), (.4 * long, 23.0)])
    roofs(m)
    west_end(m)
    return m


if __name__ == "__main__":
    finish(full(), POINT, HERE / "westminster-abbey-lady-chapel.glb")
    finish(far(), POINT, HERE / "westminster-abbey-lady-chapel-far.glb")
