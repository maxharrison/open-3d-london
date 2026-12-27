"""40 Leadenhall Street. A bundle of slim blocks that step up towards the middle, each with a white frame at both ends.
OSM way/1247252815 and its parts, from E533336 N181065, give the plan and the heights. A camera fitted to photo 00 finds
the top corners of eight blocks within a metre of them. The survey is older than the building.
Photos 00 and 03 give the glass fronts in the north: bays of 1.5 m, floors of 3.9 m and frames 0.9 m wide.
Photo 01 gives the louvres in the south, photos 01 to 03 the ribs on the long sides, and photo 04 the piers at the street.
No photo shows the low blocks in the south, so they are made like the high ones."""
from pathlib import Path

import numpy as np
import shapely as s

from kit import Model

MATERIALS = {"glass": (0x6B9CB0, .3, .08), "glass:deep": (0x3E5D73, .3, .1), "glass:pale": (0x9CC3CC, .1, .12),
             "glass:lobby": (0x3A4F58, .2, .12), "steel": (0xDCDBD6, .3, .4), "black": (0x15191C, .2, .6),
             "joint": (0x20303A, .3, .4), "roof": (0x74797C, .1, .8)}
FLOOR, BAY, BASE, DEEP = 3.9, 1.5, 9.9, -14
POST, BEAM, RECESS = .9, 1.0, .35             # The white frame, and how far the glass stands behind it
RIB, OUT = .45, .3
PLANT = 141                                    # Black louvres and dark glass above this

# Every block as (height, corners), and the two halves of the base below them.
BLOCKS = [
    (156, [(-21.06, 50.16), (-14.37, 8.4), (-11.29, -10.86), (3.87, -8.44), (-5.91, 52.58)]),
    (152.1, [(-28.1, 36.22), (-25, 16.93), (-15.97, 18.37), (-19.06, 37.67)]),
    (148.2, [(-31.94, 34.1), (-27.49, 6.31), (-14.37, 8.4), (-15.97, 18.37), (-25, 16.93), (-27.86, 34.75)]),
    (140.1, [(-29.55, 45.32), (-28.1, 36.22), (-19.06, 37.67), (-20.52, 46.76)]),
    (140.1, [(-5.29, 48.67), (3.26, -4.67), (15.11, -2.78), (6.57, 50.56)]),
    (128.7, [(7.15, 46.94), (14.65, .13), (20.66, 1.09), (13.15, 47.9)]),
    (113.1, [(-22.12, 56.72), (-21.06, 50.16), (-5.91, 52.58), (-6.97, 59.14)]),
    (105.3, [(-30.67, 52.3), (-29.55, 45.32), (-20.52, 46.76), (-21.63, 53.74)]),
    (105.3, [(-6.24, 54.6), (-5.29, 48.67), (6.57, 50.56), (5.62, 56.49)]),
    (97.5, [(6.1, 53.49), (7.15, 46.94), (13.15, 47.9), (15.26, 34.74), (18.21, 35.2), (15.06, 54.92)]),
    (74.1, [(-9.92, -24.98), (-5.72, -51.14), (10.35, -48.59), (6.16, -22.41)]),
    (70.2, [(-21.83, -30.09), (-17.44, -57.48), (-5.03, -55.5), (-9.42, -28.11)]),
    (66.3, [(6.16, -22.41), (9.65, -44.19), (21.65, -42.28), (17.72, -17.76), (6.8, -19.5), (7.24, -22.24)]),
    (58.5, [(17.72, -17.76), (20.94, -37.89), (29.88, -36.47), (26.65, -16.33)]),
    (58.5, [(-5.72, -51.14), (-5.03, -55.5), (11.05, -52.94), (10.35, -48.59)]),
    (50.7, [(9.65, -44.19), (10.35, -48.59), (22.35, -46.67), (21.65, -42.28)]),
    (50.7, [(-19.5, -53.89), (-18.18, -62.14), (-4.31, -59.93), (-5.03, -55.5), (-17.44, -57.48), (-18.05, -53.65)]),
    (50.7, [(26.65, -16.33), (29.04, -31.24), (34.85, -30.32), (32.46, -15.41)]),
    (50.7, [(3.26, -4.67), (3.87, -8.44), (5, -8.27), (6.8, -19.5), (17.52, -17.8), (15.11, -2.78)]),
    (42.9, [(20.94, -37.89), (21.65, -42.28), (30.58, -40.85), (29.88, -36.47)]),
    (42.9, [(14.65, .13), (17.52, -17.8), (23.52, -16.84), (20.66, 1.09)]),
    (39, [(29.04, -31.24), (29.88, -36.47), (37.17, -35.3), (34.91, -21.16), (33.42, -21.4), (34.85, -30.32)]),
    (35.1, [(20.66, 1.09), (23.52, -16.84), (26.65, -16.33), (23.78, 1.59)]),
]
BASES = [[(-22.15, -28.04), (-17.02, -60.08), (-4.61, -58.1), (-5.34, -53.53), (10.73, -50.96), (10.04, -46.62),
          (22.03, -44.71), (21.34, -40.36), (30.27, -38.94), (29.56, -34.48), (33.79, -33.82), (32.78, -27.55),
          (28.56, -28.23), (24.41, -2.37), (21.29, -2.87), (20.66, 1.09), (-14.4, -4.5), (-10.92, -26.24)],
         [(-31.94, 34.1), (-27.29, 5.06), (-16.22, 6.82), (-14.4, -4.5), (20.66, 1.09), (18.79, 12.73), (15.56, 12.22),
          (12.6, 30.71), (15.83, 31.23), (14.08, 42.12), (17.03, 42.59), (15.06, 54.92), (6.1, 53.49), (5.62, 56.49),
          (-6.24, 54.6), (-6.72, 57.59), (-21.87, 55.17), (-21.63, 53.74), (-30.67, 52.3), (-27.86, 34.75)]]
SHAPES = [(z, s.geometry.polygon.orient(s.Polygon(p))) for z, p in BLOCKS]
FOOT = s.unary_union([s.Polygon(p).buffer(.02, join_style="mitre") for p in BASES]).simplify(.05)
NORTH = np.array([-.158, .987])


def flip(p, h):
    return [p[0], h, -p[1]]


class Face:
    """An upright face from p to q with outside on the right. x runs along it, d goes out."""
    def __init__(self, m, p, q):
        self.m, self.p = m, np.asarray(p, float)
        along = np.asarray(q, float) - self.p
        self.w = np.linalg.norm(along)
        self.t = along / self.w
        self.n = np.array([self.t[1], -self.t[0]])

    def at(self, x, h, d):
        return flip(self.p + self.t*x + self.n*d, h)

    def flat(self, name, x0, x1, z0, z1, d=0):
        if x1 - x0 > .01 and z1 - z0 > .01:
            a, b, c, e = self.at(x0, z0, d), self.at(x1, z0, d), self.at(x1, z1, d), self.at(x0, z1, d)
            self.m.add(name, [[a, b, c], [a, c, e]])

    def box(self, name, x0, x1, z0, z1, d0, d1, skip=()):
        """Faces that can be left out: 0 bottom, 1 top, 2 front, 3 end, 4 back, 5 start."""
        c = [self.at(x, z, d) for z in (z0, z1) for x, d in ((x0, d1), (x1, d1), (x1, d0), (x0, d0))]
        self.m.hexa(name, c, (4, *skip))


def sheet(m, name, shape, z, down=False):
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon" or part.area < .1:
            continue
        for t in s.get_parts(s.constrained_delaunay_triangles(part)):
            c = [flip(p, z) for p in list(s.geometry.polygon.orient(t).exterior.coords)[:3]]
            m.add(name, [c[::-1] if down else c])


def beside(point, own):
    """The highest roof that covers a point next to a block."""
    p = s.Point(point)
    return max([z for k, (z, shape) in enumerate(SHAPES) if k != own and shape.covers(p)], default=BASE)


def pieces(k, a, b):
    """Cut one side of a block where the roofs beside it change, as (from, to, lowest visible height)."""
    a, b = np.array(a), np.array(b)
    w = np.linalg.norm(b-a)
    t = (b-a)/w
    n = np.array([t[1], -t[0]])
    cuts = {0, w}
    for j, (_, shape) in enumerate(SHAPES):
        for v in np.asarray(shape.exterior.coords) if j != k else ():
            x = (v-a) @ t
            if abs((v-a) @ n) < 4 and .3 < x < w-.3:
                cuts.add(x)
    cuts = sorted(cuts)
    cuts = [x for i, x in enumerate(cuts) if i == 0 or x - cuts[i-1] > .3 or x == w]
    result = []
    for x0, x1 in zip(cuts, cuts[1:]):
        z = beside(a + t*(x0+x1)/2 + n*.25, k)
        if result and result[-1][2] == z:
            result[-1][1] = x1
        else:
            result.append([x0, x1, z])
    return result


def levels(z0, z1):
    return [z for z in BASE + FLOOR*np.arange(40) if z0 + .5 < z < z1 - 1.5]


def front(m, f, z1, cuts, south, rng, far):
    """A glass end in a white frame. In the south dark louvres hang in front of the glass."""
    w = f.w
    low = lambda x: next(z for a, b, z in cuts if a - .01 <= x <= b + .01)
    if far:
        f.flat("steel", 0, POST, low(.1), z1)
        f.flat("steel", w-POST, w, low(w-.1), z1)
        f.flat("steel", POST, w-POST, z1-BEAM, z1)
        for x0, x1, z0 in cuts:
            a, b, top = max(x0, POST), min(x1, w-POST), z1-BEAM
            split = min(top, max(z0, PLANT))
            f.flat("glass:south" if south else "glass", a, b, z0, split)
            f.flat("glass:south" if south else "glass:deep", a, b, split, top)
        return
    f.box("steel", 0, POST, low(.1), z1, -.6, 0, (0, 1))
    f.box("steel", w-POST, w, low(w-.1), z1, -.6, 0, (0, 1))
    f.box("steel", POST, w-POST, z1-BEAM, z1, -.6, 0, (1, 3, 5))
    n = max(1, round((w - 2*POST)/BAY))
    bars = np.linspace(POST, w-POST, n+1)
    for x0, x1, z0 in cuts:
        if z0 > z1 - 1:
            continue
        a, b, top = max(x0, POST), min(x1, w-POST), z1-BEAM
        split = min(top, max(z0, PLANT))
        f.flat("glass", a, b, z0, split, -RECESS)
        f.flat("glass:deep", a, b, split, top, -RECESS)
        f.flat("black", a, b, top-.4, top, -RECESS+.03)
        rows = levels(z0, z1)
        for z in rows:
            if z > PLANT and round((z-BASE)/FLOOR) % 2:
                continue                       # The plant floors at the top are higher
            f.flat("joint", a, b, z-.3, z-.18, -RECESS+.05)
            f.flat("joint", a, b, z+.1, z+.22, -RECESS+.05)
        for x in bars[1:-1]:
            if a + .2 < x < b - .2:
                f.flat("joint", x-.05, x+.05, z0, top, -RECESS+.06)
        for z, z2 in zip([z0, *rows], [*rows, top]):
            for x in bars[:-1]:
                r = rng.random()
                if r < .22 and a - .1 < x < b - 1 and z2 < split + .1:
                    f.flat("glass:pale" if r < .1 else "glass:deep", x, x+(w-2*POST)/n, z+.22, z2-.3, -RECESS+.02)
        if south:
            for z in np.arange(z0 + .9, top - .3, FLOOR/3):
                f.box("black", a, b, z-.07, z+.07, -RECESS+.1, -.05, (3, 5))
        for x in (0, w-POST):                  # The joints of the frame
            for z in rows:
                if z > low(x+.1):
                    f.flat("joint", x, x+POST, z-.04, z+.04, .02)


def side(m, f, z1, cuts, k, far):
    """A long side with white ribs. Some bays are black louvres, and so are all of them in the plant floors."""
    w = f.w
    n = max(1, round((w-.8)/BAY))
    ribs = np.linspace(.4, w-.4, n+1)
    if far:
        ribs = ribs[::2] if n > 3 else ribs[[0, -1]]
    wide = RIB*(1.7 if far else 1)
    black = {1, n-2} | {j for j in range(3, n-3) if (j*5 + k*3) % 17 in (0, 7)}
    for x0, x1, z0 in cuts:
        if z0 > z1 - 1:
            continue
        split = min(z1, max(z0, PLANT))
        f.flat("glass:deep" if far else "glass", x0, x1, z0, split, -.05)
        f.flat("black", x0, x1, split, z1, -.05)
        rows = levels(z0, min(z1, PLANT))
        for z in () if far else rows:
            f.flat("joint", x0, x1, z-.3, z-.18, 0)
            f.flat("joint", x0, x1, z+.1, z+.22, 0)
        for j, x in enumerate(ribs):
            if x0 - .5 < x < x1 + .5 and (x < x1 or x1 == w):
                a, b = max(0, x-wide/2), min(w, x+wide/2)
                if far:
                    f.flat("steel", a, b, z0, z1, .1)
                else:
                    f.box("steel", a, b, z0, z1, -.05, OUT*.99, (0, 1))
        if not far and n > 4:
            step = (w-.8)/n
            for j in black:
                x = .4 + step*j
                if x0 - .1 < x and x + step < x1 + .1:
                    f.flat("black", x, x+step, z0, split, .05)
    if far:
        f.flat("steel", 0, w, z1-.7, z1, .15)
    else:
        f.box("steel", 0, w, z1-.7, z1, -.4, OUT, (3, 5))


def blocks(m, far):
    rng = np.random.default_rng(40)
    for k, (z1, shape) in enumerate(SHAPES):
        ring = np.asarray(shape.exterior.coords)
        for a, b in zip(ring, ring[1:]):
            f = Face(m, a, b)
            # Corners that turn in need no frame, and a sliver between two blocks needs nothing.
            cuts = pieces(k, a, b)
            if all(z > z1 - 1 for _, _, z in cuts):
                continue
            facing = f.n @ NORTH
            if abs(facing) > .7 and f.w > 3:
                front(m, f, z1, cuts, facing < 0, rng, far)
            elif f.w > .8:
                side(m, f, z1, cuts, k, far)
            else:
                for x0, x1, z0 in cuts:
                    f.flat("steel", x0, x1, z0, z1)
        core = shape.buffer(-.4, join_style="mitre")
        sheet(m, "roof", core, z1 if far else z1 - .9)
        inner = np.asarray(s.geometry.polygon.orient(core).exterior.coords)
        for a, b in () if far else zip(inner, inner[1:]):   # The parapet, seen from the roof
            Face(m, b, a).flat("steel", 0, np.linalg.norm(b-a), z1-.9, z1)
        sheet(m, "steel", shape.difference(core), z1)


def street(m, far):
    """The two lowest floors: high glass between steel piers, which run on from the ribs above. Where the blocks reach
    further out, they stand on posts."""
    for part in s.get_parts(FOOT):
        ring = np.asarray(s.geometry.polygon.orient(part).exterior.coords)
        for a, b in zip(ring, ring[1:]):
            f = Face(m, a, b)
            if f.w < .3:
                continue
            f.flat("glass:lobby" if abs(f.n @ NORTH) > .7 else "glass:deep", 0, f.w, DEEP, BASE, -.2)
            end = abs(f.n @ NORTH) > .7
            n = max(1, round((f.w-.8)/(4.5 if far else 3 if end else BAY)))
            wide = POST/2 if end or far else RIB/2
            for x in np.linspace(.4, f.w-.4, n+1) if f.w > 1.5 else ():
                a, b = max(0, x-wide), min(f.w, x+wide)
                if far:
                    f.flat("steel", a, b, DEEP, BASE)
                else:
                    f.box("steel", a, b, DEEP, BASE, -.2, .1, (0, 1))
            if far:
                continue
            f.flat("joint", 0, f.w, BASE-.5, BASE, -.1)
            f.flat("joint", 0, f.w, 5.0, 5.3, -.12)
            f.flat("black", 0, f.w, DEEP, .3, -.1)
            if end and f.w > 6:
                step = (f.w-.8)/n
                for x in .4 + step*(np.arange(n) + .5):
                    f.flat("joint", x-.05, x+.05, .3, BASE-.5, -.14)
                x = .4 + step*(n//2)           # Doors under a slim steel canopy. A guess.
                f.box("steel", x, x+step, 3.1, 3.3, -.1, 1.4, (3, 5))
                for y in x+.55, x+step/2-.05, x+step-.65:
                    f.flat("steel", y, y+.1, .1, 3.1, -.08)
    top = s.unary_union([shape for _, shape in SHAPES])
    # Slivers between the outlines of the blocks and of the base are left out.
    tidy = lambda shape: shape.buffer(-.15, join_style="mitre").buffer(.15, join_style="mitre").simplify(.05)
    sheet(m, "roof", tidy(FOOT.difference(top)), BASE)
    over = tidy(top.difference(FOOT))
    sheet(m, "steel", over, BASE, True)
    for part in s.get_parts(over):
        if part.area < 6:
            continue
        ring = np.asarray(s.geometry.polygon.orient(part.minimum_rotated_rectangle).exterior.coords)
        for a, b in zip(ring, ring[1:]):
            f = Face(m, a, b)
            mid = f.p + f.t*f.w/2 + f.n*.5
            if f.w < 5 or top.covers(s.Point(mid)):
                continue
            for x in np.linspace(.45, f.w-.45, max(2, round(f.w/6)+1)):
                p = f.p + f.t*x - f.n*.45
                g = Face(m, p - f.t*.45, p + f.t*.45)
                g.m.hexa("steel", [g.at(x1, z, d) for z in (DEEP, BASE) for x1, d in ((0, .45), (.9, .45), (.9, -.45), (0, -.45))], (0, 1))


for far in (False, True):
    # From afar one colour stands for the panes and the joints, and one for the louvres in the south.
    model = Model({**{k: v for k, v in MATERIALS.items() if k != "glass:pale"}, "glass": (0x5F8B9F, .3, .08),
                   "glass:south": (0x2A444F, .2, .2)} if far else MATERIALS)
    blocks(model, far)
    street(model, far)
    model.save(Path(__file__).with_name("40-leadenhall-far.glb" if far else "40-leadenhall.glb"))
