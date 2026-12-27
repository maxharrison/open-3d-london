"""Millbank Tower. Two sides bow out and two bow in. Every side is two flat walls that meet in a tight curve. Light steel
ribs run up the whole height, and every fourth is a dark rail for the window cradle.
OSM way/24553530, from E530203 N178698, gives the four corners and where the walls would meet. The 1 m survey gives the
roof at 116.3 m above the sea, the plant on it at 121.2 m and the real podium at 16 m, with the ground at 3.9 m. The
podium is a building of its own and stays as the map draws it, 2 m lower. Photo 03 gives 26 floors of 3.28 m, the tall glass at the
top, the dark bands and the recessed floor over the podium. Photo 05 gives 27 bays on a bowed side and the
parts of a floor, photo 03 gives 24 bays on a hollow side. The dishes and masts on the roof stand roughly where the photos show some."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model

MATERIALS = {"glass": (0x6B7679, .5, .12), "glass:blind": (0x9A9F99, .35, .2), "spandrel": (0x78807B, .3, .3),
             "steel": (0xB9B7B0, .5, .35), "rail": (0x5A5F55, .3, .5), "dark": (0x4F4B4B, .2, .5),
             "pale": (0xD0C9BD, 0, .8), "roof": (0x6A6B6A, .05, .9)}
FOOT = -3
SOFFIT, BOTTOM, FIRST, FLOOR, FLOORS = 14.8, 16.5, 18.8, 3.28, 26    # Heights above the ground. FIRST is a floor line
LAST = FIRST + FLOOR*FLOORS                    # 104.1, under the floor of plain panels
TALL, FASCIA, ROOF, PLANT = 106.4, 110.4, 112.4, 117.3
# Corner, meeting point of the two walls and next corner, with the bays and the rails, anticlockwise from the south.
SW, SE, NE, NW = (-20.48, -9.97), (13.33, -17.64), (19.84, 11.57), (-13.04, 18.15)
SIDES = [(SW, (-4.6, -18.35), SE, 27, (3, 7, 11, 16, 20, 24)), (SE, (12.75, -3.6), NE, 24, (2, 6, 10, 14, 18, 22)),
         (NE, (5.3, 19.2), NW, 27, (3, 7, 11, 16, 20, 24)), (NW, (-13.5, 4.2), SW, 24, (2, 6, 10, 14, 18, 22))]
RADIUS = 15
CENTRE = np.array([-.2, .4])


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


def closed(line):
    return np.vstack([line, line[:1]])


def shift(ring, d):
    """Move a ring out by d, with its corners kept sharp. The ring is not closed."""
    n = np.array([right(b-a) for a, b in zip(ring, np.roll(ring, -1, 0))])
    p = np.roll(n, 1, 0)
    return ring + d*(n+p)/(1 + (n*p).sum(1))[:, None]


def side(a, mid, b, steps):
    """The line of a side, with the curve in the middle."""
    a, mid, b = (np.array(p, float) for p in (a, mid, b))
    u, w = unit(a-mid), unit(b-mid)
    half = np.arccos(u @ w)/2
    centre = mid + unit(u+w)*RADIUS/np.sin(half)
    p, q = mid + u*RADIUS/np.tan(half), mid + w*RADIUS/np.tan(half)
    s0, s1 = p-centre, q-centre
    turn = np.arctan2(s0[0]*s1[1] - s0[1]*s1[0], s0 @ s1)
    arc = [centre + np.array([np.cos(t)*s0[0] - np.sin(t)*s0[1], np.sin(t)*s0[0] + np.cos(t)*s0[1]])
           for t in np.linspace(0, turn, steps+1)]
    return np.array([a, *arc, b])


def spots(line, f):
    """Points and the way out at the fractions f of a line."""
    long = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    out = []
    for x in np.asarray(f)*long[-1]:
        k = min(np.searchsorted(long, x, "right")-1, len(line)-2)
        d = line[k+1]-line[k]
        out.append((line[k] + unit(d)*(x-long[k]), right(d)))
    return out


def rib(m, name, p, n, wide, deep, lo, hi, base=0):
    t = np.array([-n[1], n[0]])*wide/2
    wall(m, name, [p - t + n*base, p - t + n*deep, p + t + n*deep, p + t + n*base], lo, hi)


def fronts(m, lines, far, rng):
    lows = [FIRST + FLOOR*k for k in range(FLOORS+1)]
    for (_, _, _, bays, rails), line in zip(SIDES, lines):
        n = np.array([right(b-a) for a, b in zip(line, line[1:])])
        a, b = np.vstack([n[:1], n]), np.vstack([n, n[-1:]])
        out = lambda d: line + d*(a+b)/(1 + (a*b).sum(1))[:, None]
        wall(m, "glass", line, BOTTOM, FASCIA)
        if far:                                # One band stands for the panels and the steel between them
            for z in lows:
                wall(m, "spandrel", out(.05), z-.1, z+1.2 if z < LAST else TALL)
        else:
            for z in lows:
                wall(m, "spandrel", out(.02), z+.2, z+1.2 if z < LAST else TALL)
                wall(m, "dark", out(.06), z-.2, z+.2)
                wall(m, "steel", out(.08), z-.06, z+.06)
            for z in (TALL, TALL+1.3, TALL+2.65):
                wall(m, "steel", out(.03), z-.06, z+.06)
        wall(m, "dark", out(.12), SOFFIT, BOTTOM)
        wall(m, "dark", out(.12), FASCIA, ROOF-.12)
        wall(m, "pale", out(.16), ROOF-.12, ROOF)
        posts = spots(line, np.arange(bays+1)/bays)
        for k, (p, q) in enumerate(posts):
            if k in rails:
                rib(m, "rail", p, q, .28 if far else .17, .28, BOTTOM, ROOF-.15, .1 if far else 0)
            elif 0 < k < bays and (not far or k % 2):
                rib(m, "steel", p, q, .32 if far else .13, .2, BOTTOM, FASCIA, .19 if far else 0)
        if far:
            continue
        for k, ((p, _), (q, _)) in enumerate(zip(posts, posts[1:])):
            w = right(q-p)
            for j, z in enumerate(lows):
                if j == FLOORS:                # A few odd panels in the plain floor at the top
                    if rng.random() < .15:
                        wall(m, "glass:blind", [p + w*.035, q + w*.035], z+.2, TALL)
                    continue
                if k % 2:                      # Every second window has a flap at its head
                    wall(m, "steel", [p + w*.05, q + w*.05], z+FLOOR-.62, z+FLOOR-.52)
                x = rng.random()
                if x < .5:                    # A blind, all the way or half way down
                    wall(m, "glass:blind", [p + w*.03, q + w*.03], z + (1.2 if x < .36 else 2.1), z+FLOOR-.2)
                if rng.random() < .07:
                    wall(m, "glass:blind", [p + w*.04, q + w*.04], z+.2, z+1.2)


def top(m, ring, far):
    lid(m, "roof", s.Polygon(shift(ring, .16)), ROOF-(0 if far else .4))
    if not far:
        inner = closed(shift(ring, -.3))
        wall(m, "dark", inner, ROOF-.4, ROOF, True)
        for a, b, c, d in zip(closed(shift(ring, .16)), closed(shift(ring, .16))[1:], inner[1:], inner):
            face(m, "pale", v(a, ROOF), v(b, ROOF), v(c, ROOF), v(d, ROOF))
    plant = shift(ring, -2.8)
    wall(m, "pale", closed(plant), ROOF-.5, PLANT)
    lid(m, "roof", s.Polygon(plant), PLANT-(0 if far else .5))
    box = lambda name, x0, x1, y0, y1, hi, cap=None: m.prism(name, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], PLANT-.6, hi, cap)
    box("pale", -3.5, 6.5, -4.6, 2.2, PLANT+1.9, "roof")
    if far:
        return
    wall(m, "pale", closed(shift(plant, -.25)), PLANT-.5, PLANT, True)
    for a, b, c, d in zip(closed(plant), closed(plant)[1:], closed(shift(plant, -.25))[1:], closed(shift(plant, -.25))):
        face(m, "pale", v(a, PLANT), v(b, PLANT), v(c, PLANT), v(d, PLANT))
    line = closed(plant)
    count = round(sum(np.linalg.norm(np.diff(line, axis=0), axis=1))/.95)
    for p, n in spots(line, (np.arange(count)+.5)/count):
        rib(m, "pale", p, n, .16, .28, ROOF-.4, PLANT+.12)
        t = np.array([-n[1], n[0]])*.08
        face(m, "pale", *(v(q, PLANT+.12) for q in (p - t, p - t + n*.28, p + t + n*.28, p + t)))
    box("steel", -10, -6, 5, 9, PLANT+.7, "roof")
    box("steel", 3, 9, 6, 9, PLANT+.8, "roof")
    box("steel", -9, -4, -9, -6.5, PLANT+.6, "roof")
    # Masts, a round cover and dishes along the edge.
    inner = shift(ring, -3.6)
    for k, (p, n) in enumerate(spots(closed(inner), (np.arange(22)+.3)/22)):
        h = (2.6, 1.7, 3.4, 1.5, 2.2)[k % 5]
        m.prism("steel", [p + q for q in ((-.07, -.07), (.07, -.07), (.07, .07), (-.07, .07))], PLANT-.5, PLANT+h)
        if k % 3 == 1:
            t, r = np.array([-n[1], n[0]]), .75
            disc = [p + n*.12 + t*r*np.cos(x) for x in np.arange(8)*np.pi/4]
            high = [PLANT + 1.5 + r*np.sin(x) for x in np.arange(8)*np.pi/4]
            for turn in (1, -1):
                face(m, "pale", *[v(q, h) for q, h in zip(disc, high)][::turn])
    x = np.array([9.6, 6.5])
    for lo, hi, r0, r1 in ((0, 1, .9, 1.1), (1, 1.8, 1.1, .8), (1.8, 2.15, .8, .05)):
        t = np.arange(9)*np.pi/4
        low, high = (x + np.stack([np.cos(t), np.sin(t)], -1)*r for r in (r0, r1))
        for a, b, c, d in zip(low, low[1:], high[1:], high):
            face(m, "pale", v(a, PLANT-.3+lo), v(b, PLANT-.3+lo), v(c, PLANT-.3+hi), v(d, PLANT-.3+hi))


def foot(m, ring, far):
    """The recessed floor over the podium: black columns with windows between them."""
    lid(m, "dark", s.Polygon(shift(ring, .12)), SOFFIT, True)
    core = shift(ring, -2.2)
    wall(m, "glass", closed(core), FOOT, SOFFIT)
    if far:
        return
    for a, b in zip(core, np.roll(core, -1, 0)):
        for z in (10.5, SOFFIT-.25):
            wall(m, "steel", [a + right(b-a)*.04, b + right(b-a)*.04], z-.07, z+.07)
    line = closed(core)
    count = round(sum(np.linalg.norm(np.diff(line, axis=0), axis=1))/1.35)
    for k, (p, n) in enumerate(spots(line, (np.arange(count)+.5)/count)):
        if k % 4 == 0:
            rib(m, "dark", p, n, 1.3, 1.1, FOOT, SOFFIT)
        else:
            rib(m, "steel", p, n, .12, .1, FOOT, SOFFIT)


def tower(far):
    m = Model({**MATERIALS, "glass": (0x7A8486, .45, .2), "spandrel": (0x80847D, .3, .3)} if far else MATERIALS)
    lines = [side(*part[:3], 3 if far else 7) for part in SIDES]
    ring = np.concatenate([line[:-1] for line in lines])
    fronts(m, lines, far, np.random.default_rng(1963))
    for p in (SW, SE, NE, NW):                 # Light posts at the corners
        p = np.array(p)
        n = unit(p-CENTRE)
        t = np.array([-n[1], n[0]])
        wall(m, "steel", [p - t*.26 - n*.08, p + n*.24, p + t*.26 - n*.08], BOTTOM, FASCIA)
    top(m, ring, far)
    foot(m, ring, far)
    return m


for far in (False, True):
    tower(far).save(Path(__file__).with_name("millbank-tower-far.glb" if far else "millbank-tower.glb"))
