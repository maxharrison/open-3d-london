"""Euston Tower. Four wings turn round a core like the arms of a windmill. Light ribs run up the whole height, with green
glass and brown panels between them. The tower stands on a recessed floor over a podium with canopies on three sides.
OSM way/105552734 and way/746156596, from E529190 N182354, give the plan of the tower and the podium. The 1 m survey gives
the roof at 148.3 m above the sea, the plant on it at 151.5 m and the podium at 36.1 m, with the ground at 27.7 m. The
survey puts the roof 1 to 2 m further north-west than OSM. The model follows OSM. The tower hides the podium in the south and
west from the survey, so photo 05 gives it there. Photo 05 also gives the floors: 32 brown bands, 3.16 m apart, a
taller plant floor after the tenth, and the bands at the top. Photo 03 gives the bays of 1.22 m: 11 on the end of a wing and 20
on its long side. Photo 01, the newest one of the whole tower, gives the canopies without their green
sheets and the glass of the podium. The north side of the podium is a guess."""
from pathlib import Path

import numpy as np
import shapely as s
from kit import Model

MATERIALS = {"glass": (0x769C8A, .45, .12), "glass:curtain": (0x9DB5A5, .3, .25), "brown": (0x453836, .2, .5),
             "rib": (0xC3BDB0, .3, .45), "louvre": (0x737069, .2, .6), "dark": (0x2C2E2E, .2, .5),
             "pale": (0xC9CEC9, .1, .6), "roof": (0x8C8478, 0, .9)}
FOOT = -3
TOWER = [(-23.13, -5.45), (-18.71, -18.33), (4.17, -10.14), (7.78, -20.26), (19.37, -15.85), (10.4, 7.23), (22.37, 11.42),
         (18.15, 24.53), (-5.41, 16.16), (-9.2, 25.54), (-22.66, 20.68), (-14.65, -2.07)]
PODIUM = [(-32.6, 17.1), (-16.11, -29.18), (30.73, -12.34), (14.17, 33.96)]
# Of each canopy: where it starts at the wall, its two outer corners, where it ends, and its height there and outside.
CANOPIES = [((-31.6, 14.34), (-35.79, 12.83), (-20.9, -28.27), (-16.95, -26.84), 9, 9.1),
            ((-13.65, -28.3), (-11.71, -33.65), (29.52, -18.8), (27.59, -13.47), 7.6, 6.9),
            ((29.8, -9.77), (34.02, -8.25), (19.22, 32.63), (15.18, 31.17), 9, 9.1)]
TERRACE, SOFFIT, FLOOR = 8.4, 11.3, 3.16
LOW = [12.2 + FLOOR*k for k in range(10)]      # The middles of the brown bands under the plant floor
HIGH = [LOW[-1] + 4 + FLOOR*k for k in range(22)]
HALF = .6                                      # Of a brown band
LOUVRE, STRIP, CAP, ROOF = 113.6, 117.3, 118.9, 120.6
PLANT = 123.8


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


def shift(ring, d):
    """Move a ring out by d, with its corners kept sharp. The ring is not closed."""
    ring = np.asarray(ring, float)
    n = np.array([right(b-a) for a, b in zip(ring, np.roll(ring, -1, 0))])
    p = np.roll(n, 1, 0)
    return ring + d*(n+p)/(1 + (n*p).sum(1))[:, None]


def closed(ring):
    return np.vstack([ring, ring[:1]])


def rib(m, name, p, n, wide, deep, lo, hi):
    t = np.array([-n[1], n[0]])*wide/2
    wall(m, name, [p - t, p - t + n*deep, p + t + n*deep, p + t], lo, hi)


def edge(m, name, ring, wide, h):
    """The flat top of a low wall along the inside of a ring."""
    a, b = closed(np.asarray(ring, float)), closed(shift(ring, -wide))
    for k in range(len(a)-1):
        face(m, name, v3(a[k], h), v3(a[k+1], h), v3(b[k+1], h), v3(b[k], h))


def fronts(m, far, rng):
    """All twelve sides of the tower."""
    ring = np.array(TOWER)
    around = lambda d: closed(shift(ring, d))
    wall(m, "glass", around(0), SOFFIT, ROOF)
    for z in LOW + HIGH:
        wall(m, "brown", around(.03), z-HALF - (.3 if z == LOW[0] else 0), z+HALF)
    wall(m, "louvre", around(.03), LOW[-1]+HALF+.5, HIGH[0]-HALF)
    wall(m, "louvre", around(.03), LOUVRE, STRIP)
    wall(m, "brown", around(.04), CAP, ROOF-.15)
    wall(m, "rib", around(.28), ROOF-.15, ROOF)
    for k in range(len(ring)):
        a, b, c = ring[k], ring[(k+1) % 12], ring[(k+2) % 12]
        n, along, w = right(b-a), unit(b-a), np.linalg.norm(b-a)
        count = round(w/1.22)
        for j in range(1, count):
            p = a + along*w*j/count
            if far:                            # Only the two sides, which meet in front
                wall(m, "rib", [p - along*.1, p + n*.26, p + along*.1], SOFFIT, ROOF-.15)
            else:
                rib(m, "rib", p, n, .15, .26, SOFFIT, ROOF-.15)
        after = right(c-b)
        if along @ after < 0:                  # Two flat posts meet at an outer corner
            out = b + (n+after)*.28/(1 + n @ after)
            wall(m, "rib", [b - along*.42, b - along*.42 + n*.28, out, b + unit(c-b)*.42 + after*.28, b + unit(c-b)*.42], SOFFIT, ROOF-.15)
        if far:
            continue
        for j in range(count):
            p, q = a + along*w*j/count + n*.02, a + along*w*(j+1)/count + n*.02
            for z in LOW[:-1] + HIGH:
                x = rng.random()
                if x < .4:                     # Drawn curtains, over the whole window or a part of it
                    f = 1 if x < .27 else .5
                    wall(m, "glass:curtain", [p, p + (q-p)*f], z+HALF, z+FLOOR-HALF)
                if (j + k) % 3 == 1:           # Every third window has a flap at its head
                    wall(m, "rib", [p + n*.03, q + n*.03], z+FLOOR-HALF-.75, z+FLOOR-HALF-.65)
    lid(m, "louvre", shift(ring, .28), SOFFIT, True)
    lid(m, "pale", shift(ring, .28 if far else -.2), ROOF-(.02 if far else .5))
    if not far:
        inner = shift(ring, -.2)
        wall(m, "brown", closed(inner), ROOF-.5, ROOF, True)
        edge(m, "rib", shift(ring, .28), .48, ROOF)


def plant(m, far):
    """The pale box on the core, with cut corners. The survey gives its size."""
    u, w, mid = np.array([.943, .34]), np.array([-.34, .943]), np.array([-1, 3])
    def box(name, u0, u1, w0, w1, hi, cut=0, cap=None):
        c = [(u0+cut, w0), (u1-cut, w0), (u1, w0+cut), (u1, w1-cut), (u1-cut, w1), (u0+cut, w1), (u0, w1-cut), (u0, w0+cut)]
        c = c if cut else [(u0, w0), (u1, w0), (u1, w1), (u0, w1)]
        ring = [mid + u*x + w*y for x, y in c]
        m.prism(name, ring, ROOF-.6, hi, cap)
        return ring
    ring = box("pale", -11.5, 11.3, -9.5, 12.3, PLANT, 3, "roof" if far else "louvre")
    if far:
        return
    edge(m, "pale", ring, .4, PLANT+.02)
    for a, b in zip(closed(ring), closed(ring)[1:]):       # Joints between the sheets
        n, along, long = right(b-a), unit(b-a), np.linalg.norm(b-a)
        for x in np.arange(2.4, long-1, 2.4):
            wall(m, "louvre", [a + along*(x-.06) + n*.02, a + along*(x+.06) + n*.02], ROOF-.4, PLANT)
    for u0, w0, a, b, h in ((-7, -5, 5, 4, .8), (1, -4, 6, 3, .6), (-6, 4, 4, 5, 1), (2, 3, 5, 6, .7)):
        box("pale", u0, u0+a, w0, w0+b, PLANT+h, 0, "louvre")
    for u0, w0, a, b in ((-19, -9, 4, 3.5), (14, 4, 3.5, 3), (2.5, -20, 3, 4)):         # Small boxes on the wings
        box("louvre", u0, u0+a, w0, w0+b, ROOF+.4)


def recess(m, far):
    """The floor over the podium: brown columns, with windows and pale panels between them."""
    core = shift(np.array(TOWER), -2.4)
    wall(m, "glass", closed(core), TERRACE-1, SOFFIT)
    if far:
        return
    for a, b in zip(core, np.roll(core, -1, 0)):
        n, along, w = right(b-a), unit(b-a), np.linalg.norm(b-a)
        count = max(1, round(w/5.6))
        for j in range(count+1):
            if 0 < j < count or w > 12:
                rib(m, "brown", a + along*np.clip(w*j/count, .7, w-.7), n, 1.4, .9, TERRACE-1, SOFFIT)
        for j in range(count):
            x = w*(j+.72)/count
            wall(m, "pale", [a + along*(x-.7) + n*.04, a + along*(x+.7) + n*.04], TERRACE, SOFFIT)
            wall(m, "dark", [a + along*(w*(j+.42)/count-.06) + n*.05, a + along*(w*(j+.42)/count+.06) + n*.05], TERRACE, SOFFIT)
        wall(m, "dark", [a + n*.05, b + n*.05], SOFFIT-.35, SOFFIT)


def podium(m, far):
    """Two floors of glass. A double pale band runs between them, and the entrance in the south is glass all the way up."""
    ring = np.array(PODIUM)
    around = lambda d: closed(shift(ring, d))
    wall(m, "louvre", around(0), TERRACE-.5, TERRACE+.3)
    wall(m, "glass", around(-.5), FOOT, TERRACE-.5)
    wall(m, "pale", around(0), 4.2, 5.2)
    wall(m, "pale", around(0), 3.2, 3.95)
    lid(m, "dark", ring, TERRACE-.5, True)
    lid(m, "pale", ring, 5.2)
    lid(m, "dark", ring, 3.2, True)
    if far:
        wall(m, "dark", around(-.05), 3.95, 4.2)
        lid(m, "roof", ring, TERRACE+.3)
    else:
        wall(m, "dark", around(-.12), 3.9, 4.25)
        lid(m, "roof", ring, TERRACE)
        wall(m, "louvre", closed(shift(ring, -.3)), TERRACE, TERRACE+.3, True)
        edge(m, "louvre", ring, .3, TERRACE+.3)
    for k in range(4):
        a, b = ring[k], ring[(k+1) % 4]
        n, along, w = right(b-a), unit(b-a), np.linalg.norm(b-a)
        door = (w*.5, w*.77) if k == 1 else (0, 0)
        if k == 1:
            x0, x1 = door
            line = [a + along*x + n*d for x, d in ((x0, -.5), (x0, .12), (x1, .12), (x1, -.5))]
            wall(m, "glass", line, FOOT, TERRACE-.5)
        if far:
            continue
        count = round(w/1.6)
        for j in range(count+1):
            x = w*j/count
            deep = .12 if door[0] < x < door[1] else -.5
            p = a + along*np.clip(x, .6, w-.6) + n*deep
            rib(m, "dark", p, n, .1, .08, 0, TERRACE-.5)
            if j % 5 == 2 and deep < 0:        # Round columns stand behind the edge
                t = np.arange(9)*np.pi/4
                wall(m, "pale", p + n*.05 + np.stack([np.cos(t), np.sin(t)], -1)*.24, 0, TERRACE-.5)
        if k == 1:
            for z in (2.9, 5.4):
                wall(m, "dark", [a + along*door[0] + n*.2, a + along*door[1] + n*.2], z-.08, z+.08)
            for f in (.08, .36, .64, .92):     # Tall white posts of the entrance
                rib(m, "pale", a + along*(door[0] + (door[1]-door[0])*f) + n*.12, n, .5, .2, 0, TERRACE-.5)


def canopies(m, far):
    """Steel arms with long flat blades between them. The green sheets on top of them are gone."""
    up = np.array([0, 1., 0])
    for start, out0, out1, end, h0, h1 in CANOPIES:
        a, b, c, d = (np.array(p) for p in (start, out0, out1, end))
        at = lambda f, g, z=0: v3((a + (d-a)*f)*(1-g) + (b + (c-b)*f)*g, h0 + (h1-h0)*g + z)
        def plate(name, g0, g1, z0, z1):
            """A flat bar along the canopy, between two distances from the wall."""
            lower, upper = ([at(0, g0, z), at(0, g1, z), at(1, g1, z), at(1, g0, z)] for z in (z0, z1))
            face(m, name, *upper)
            face(m, name, *lower[::-1])
            face(m, name, lower[1], lower[2], upper[2], upper[1])
            face(m, name, lower[3], lower[0], upper[0], upper[3])
        plate("pale", .95, 1, -.2, .12)
        if far:                                # One sheet stands for the blades
            plate("louvre", 0, .95, -.1, .02)
            continue
        deep = np.linalg.norm(b-a)
        blades = round(deep/.72)
        for j in range(blades):
            plate("louvre", (j+.12)/blades*.95, (j+.82)/blades*.95, -.05, .02)
        n = np.array([*(b-a), 0])[[0, 2, 1]]*[1, 0, -1]/deep
        for j in range(9):
            f = .006 + j/8*.988
            m.beam("pale", at(f, 0, -.16), at(f, 1.04, -.16), .2, .22, up)
            if 0 < j < 8 and j % 2:            # Struts lean out from the wall in pairs
                foot = a + (d-a)*f
                for turn in (-1, 1):
                    m.beam("pale", v3(foot, 4.4), at(f + turn*.055, .8, -.25), .16, .16, n)


def tower(far):
    m = Model({**MATERIALS, "glass": (0x7B9A8C, .42, .2), "louvre": (0x706D67, .2, .6)} if far else MATERIALS)
    fronts(m, far, np.random.default_rng(1970))
    plant(m, far)
    recess(m, far)
    podium(m, far)
    canopies(m, far)
    return m


for far in (False, True):
    tower(far).save(Path(__file__).with_name("euston-tower-far.glb" if far else "euston-tower.glb"))
