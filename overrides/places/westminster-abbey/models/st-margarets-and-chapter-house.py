"""St Margaret's Church north of Westminster Abbey, and what stands south of the abbey: the octagonal Chapter House with its
flying buttresses, the Weston Tower, which is a lift in glass and lead, and the walks round the cloister."""

from pathlib import Path

import numpy as np
import shapely as s

from abbey import *
from abbey import DEPTH, Model

HERE = Path(__file__).resolve().parent
POINT = np.array([530105, 179500])
GROUND = 4.72                               # the level that the map gives to St Margaret's, the largest of the four
COLOURS = {k: v for k, v in MATERIALS.items() if k not in ("wood", "leaded")} | {"stone:white": (0xB2AEA3, 0, .9), "blue": (0x2F7088, 0, .6), "dark": (0x2F363D, 0, .5),
                                                                        "glass": (0x46525C, 0, .2)}
WHITE, HONEY = "stone:white", "stone:honey"

# St Margaret's has axes of its own: u along it to the east, v to the north, from the middle of its west wall.
START, LEAN = np.array([16.3, 55.2]), np.radians(6.2)
# Heights, from the survey and a photo from Parliament Square, with the tower in OSM as its scale.
LOW, HIGH, TOWER = 14.0, 19.4, 35.7         # the roofs of the aisles and of the nave, and the wall of the tower
BAY = 4.95                                  # from window to window
# The corners of the Chapter House, and its buttresses: the corner that each one holds, the middle of its pier, and how
# long that is. From OSM.
OCTAGON = [(12.75, -44.1), (17.5, -49.24), (25.0, -49.24), (30.4, -44.2), (30.4, -36.6), (25.5, -31.45), (18.0, -31.35), (12.9, -36.3)]
PIERS = [((25.5, -31.45), (29.25, -23.45), 3.15), ((30.4, -36.6), (37.6, -33.6), 2.8), ((30.4, -44.2), (36.7, -47.1), 3.5),
         ((25.0, -49.24), (27.9, -57.1), 3.5), ((17.5, -49.24), (14.75, -55.4), 3.5), ((12.75, -44.1), (9.45, -45.3), 3.6)]
EAVE, APEX = 24.4, 42.0
LIFT = np.array([21.35, -24.75])            # the middle of the Weston Tower


def uv(u, v):
    c, t = np.cos(LEAN), np.sin(LEAN)
    return START + [u * c - v * t, u * t + v * c]


def side(m, a, b):
    """A wall between two points of St Margaret's."""
    return Face(m, uv(*a), uv(*b))


def low_arch(c, half, foot, spring, rise, steps=6):
    """An opening with a flat Tudor head."""
    t = np.linspace(0, np.pi, steps + 1)
    return s.Polygon([(c - half, foot), (c + half, foot), *zip(c + half * np.cos(t), spring + rise * np.sin(t) ** .8)])


def aisle(m, f, spots, far):
    holes = []
    for c in spots:
        p = low_arch(c, 1.45, 6.7, 10.6, 1.65, 3 if far else 6)
        if far:
            f.plate("dark", p, .06)
            continue
        holes.append(p)
        cut = [*lights(c, 1.42, 6.8, 10.0, 3, .14, 1.3), *[pointed(c + x, .2, 10.75, 11.0, .45, 2) for x in (-.72, -.24, .24, .72)]]
        window(f, WHITE, p, cut, .4, "dark", WHITE, 10.6)
    f.plate(WHITE, s.box(0, DEPTH, f.size, LOW).difference(s.union_all(holes)))
    if far:
        f.box(WHITE, 0, f.size, LOW, LOW + .6, -.3, .06)
        return
    f.sweep(WHITE, [(.25, DEPTH), (.25, 5.7), (0, 6.0)], 0, f.size, False)
    f.sweep(WHITE, [(0, 6.35), (.12, 6.5), (0, 6.65)], 0, f.size, False)
    f.sweep(WHITE, [(0, LOW - .7), (.2, LOW - .4), (.2, LOW - .3), (.05, LOW - .2)], 0, f.size, False)


def st_margarets(m, far=False):
    end, w = 41.6, 10.62
    spots = [(k + .5) * BAY for k in range(7)]
    north, south = side(m, (end, w), (6.3, w)), side(m, (0, -w), (end, -w))
    aisle(m, north, [c + .3 for c in spots], far)
    aisle(m, south, [c for c in [2.6 + k * BAY for k in range(8)] if not 28 < c < 38.5], far)
    if not far:
        for f in (north, south):
            battlements(m, WHITE, f.spot(0, 0), f.spot(f.size, 0), LOW, LOW + .45, LOW + 1.1, .3, 2.1)
        for k in range(1, 7):               # the black rain pipes
            c = k * BAY + .3
            turned(m, "dark", *north.spot(c, .12), [(.09, 5), (.09, 12.9)], 4)
            north.box("dark", c - .22, c + .22, 12.9, 13.4, 0, .35, (4,))
    # The nave with its small windows in pairs.
    for a, b in (((44.6, 4.15), (0, 4.15)), ((0, -4.15), (44.6, -4.15))):
        f = side(m, a, b)
        holes = []
        first = 3.4 if a[0] else .4
        for k in range(17):
            c = first + (k + .5) * BAY / 2
            if c > f.size - 1:
                break
            p = low_arch(c, .85, 15.0, 16.9, .75, 2 if far else 4)
            if far:
                f.plate("dark", p, .05)
                continue
            holes.append(p)
            window(f, WHITE, p, lights(c, .83, 15.05, 16.7, 2, .13, 1.4), .3, "dark", WHITE)
        f.plate(WHITE, s.box(0, LOW - .3, f.size, HIGH).difference(s.union_all(holes)))
        f.box(WHITE, 0, f.size, HIGH, HIGH + .45, -.3, .15)
    for q in (1, -1):                       # the lead roofs
        a, b, c, d = uv(-.1, q * 4.4), uv(44.6, q * 4.4), uv(44.6, 0), uv(-.1, 0)
        quad(m, "lead", at(*a, HIGH + .1), at(*b, HIGH + .1), at(*c, 20.6), at(*d, 20.6), (0, q * .3, 1))
        flat(m, "lead", s.Polygon([uv(0, q * 4), uv(end, q * 4), uv(end, q * w), uv(0, q * w)]), LOW + .1)
    # The west and the east end.
    ends = [side(m, (0, w), (0, -w)), side(m, (end, -w), (end, w)), side(m, (44.6, -4.15), (44.6, 4.15))]
    for k, f in enumerate(ends):
        mid = f.size / 2
        shape = s.box(0, DEPTH, f.size, LOW + .5)
        if k != 1:
            shape = shape.union(s.Polygon([(mid - 4.45, 12), (mid + 4.45, 12), (mid + 4.45, HIGH + .5), (mid + 2.5, 20.9), (mid, 21.7), (mid - 2.5, 20.9), (mid - 4.45, HIGH + .5)]))
        holes = []
        big = [] if k == 1 else [(mid, 2.35, 11.0 if k == 0 else 8.2, 16.2, 2.3, 5)]
        small = [] if k == 2 else [(3.2, 1.4, 6.9, 10.6, 1.6, 3), (f.size - 3.2, 1.4, 6.9, 10.6, 1.6, 3)]
        for c, h, z0, z1, r, n in big + (small[1:] if k == 0 else small):
            p = low_arch(c, h, z0, z1, r, 3 if far else 6)
            if far:
                f.plate("dark", p, .06)
                continue
            holes.append(p)
            cut = [*lights(c, h - .03, z0 + .1, z1 - .5, n, .14, 1.3), *[pointed(c + (j - (n - 2) / 2) * 2 * h / n, .22, z1 + .35, z1 + .7, .5, 2) for j in range(n - 1)]]
            if n > 3:
                cut = [q.difference(s.box(-9, (z0 + z1) / 2 - .1, 99, (z0 + z1) / 2 + .1)) for q in cut]
            window(f, WHITE, p, [g for q in cut for g in s.get_parts(q)], .45, "dark", WHITE, z1)
        f.plate(WHITE, shape.difference(s.union_all(holes)))
        if k == 2:                          # the sides of the chancel, which stands out from the aisles
            for a, b in (((end, -4.15), (44.6, -4.15)), ((44.6, 4.15), (end, 4.15))):
                side(m, a, b).plate(WHITE, s.box(0, DEPTH, 3.0, LOW))
    st_tower(m, far)
    # The low west porch with its pinnacles, and the vestry in the south.
    for u0, u1, v0, v1, top, n in ((-3.9, 0, -4.2, 4.2, 9.3, 3), (29.3, 38.2, -16.2, -w, 9.6, 3)):
        c = [uv(u0, v0), uv(u1, v0), uv(u1, v1), uv(u0, v1)]
        for k, (a, b) in enumerate(zip(c, c[1:] + c[:1])):
            if k == (1 if u0 < 0 else 2):
                continue
            f = Face(m, a, b)
            count = max(1, round(f.size / 2.9))
            holes = []
            for j in range(count):
                p = pointed((j + .5) * f.size / count, .85, 5.9, 7.3, 1.1, 1 if far else 3)
                if far:
                    f.plate("dark", p, .06)
                else:
                    holes.append(p)
                    window(f, WHITE, p, lights((j + .5) * f.size / count, .82, 5.95, 6.9, 2, .14, 1.4), .3, "dark", WHITE, 7.3)
            f.plate(WHITE, s.box(0, DEPTH, f.size, top).difference(s.union_all(holes)))
            f.box(WHITE, 0, f.size, top, top + .7, -.25, .1)
            if not far:
                for j in range(count + 1):
                    x, y = f.spot(min(max(j * f.size / count, .25), f.size - .25), .3)
                    fin(m, WHITE, f.spot(j * f.size / count, 0), f.way, .45, steps((.6, 6.2), (.4, 8.6)))
                    pinnacle(m, x, y, .2, 8.4, top + 1.2, top + 2.9, LEAN, WHITE)
        flat(m, "lead", s.Polygon(c), top + .1)


def st_tower(m, far):
    u0, u1, v0, v1 = -1.85, 6.3, 10.1, 18.3
    corner = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    for k, (a, b) in enumerate(zip(corner, corner[1:] + corner[:1])):
        f = side(m, a, b)
        c = f.size / 2
        bell = low_arch(c, 1.8, 25.9, 33.2, 1.4, 3 if far else 6)
        holes = []
        dial = k in (1, 2)
        if far:
            f.plate("stone:worn", bell, .06)
        else:
            holes.append(bell)
            f.reveal(WHITE, bell, -.5)
            f.plate("stone:worn", bell, -.5)
            for z in np.arange(26.3, 33.3, .55):
                f.box("dark", c - 1.75, c + 1.75, z, z + .2, -.5, -.42, (0, 1, 3, 4, 5))
            cut = [*lights(c, 1.77, 26, 29.1, 5, .16, 1.2), *lights(c, 1.77, 29.7, 32.4, 5, .16, 1.2), *[pointed(c + x, .22, 33.1, 33.5, .5, 2) for x in (-1.06, -.35, .35, 1.06)]]
            f.relief(WHITE, bell.difference(s.union_all(cut)), -.42, -.2, "none")
            f.relief(WHITE, s.box(c - 2.15, 25.6, c + 2.15, 35.0).difference(s.box(c - 1.95, 25.9, c + 1.95, 34.8)), 0, .16)
        if dial:
            f.plate("blue", ring(c, 21.2, 1.25, 8 if far else 20), .12 if far else .1)
            if not far:
                f.relief(WHITE, ring(c, 21.2, 1.42, 20).difference(ring(c, 21.2, 1.25, 20)), 0, .16)
                for j in range(12):
                    g = np.radians(30 * j)
                    e, t = np.array([np.sin(g), np.cos(g)]), np.array([np.cos(g), -np.sin(g)])
                    f.plate("stone", s.Polygon([np.array([c, 21.2]) + e * p + t * q for p, q in ((.88, -.05), (1.13, -.07), (1.13, .07), (.88, .05))]), .13)
                for g, long in ((np.radians(80), .65), (np.radians(-88), 1.0)):
                    e, t = np.array([np.sin(g), np.cos(g)]), np.array([np.cos(g), -np.sin(g)])
                    f.plate("stone", s.Polygon([np.array([c, 21.2]) + e * p + t * q for p, q in ((-.2, -.06), (long, -.03), (long, .03), (-.2, .06))]), .15)
        if k != 0:
            p = low_arch(c, 1.2, 12.0, 15.6, 1.5, 3 if far else 6)
            if far:
                f.plate("dark", p, .06)
            else:
                holes.append(p)
                window(f, WHITE, p, [*lights(c, 1.17, 12.1, 14.9, 3, .14, 1.3), *[pointed(c + x, .2, 15.6, 15.9, .5, 2) for x in (-.4, .4)]], .45, "dark", WHITE, 15.6)
        if k == 2:                          # the blue door to Parliament Square
            p = low_arch(c, .8, DEPTH, 7.2, .6, 3 if far else 6)
            f.plate("blue", p, .05)
            if not far:
                f.relief(WHITE, s.box(c - 1.5, 5, c + 1.5, 8.6).difference(p.buffer(.05)), 0, .25)
                f.sweep(WHITE, [(0, 8.6), (.45, 8.75), (.45, 8.95), (0, 9.05)], c - 1.7, c + 1.7)
        f.plate(WHITE, s.box(0, DEPTH, f.size, TOWER).difference(s.union_all(holes)))
        if not far:
            f.sweep(WHITE, [(.3, DEPTH), (.3, 5.6), (0, 6.0)], 0, f.size, False)
            for z in (11.3, 18.4, 19.5, 24.3, 35.2):
                f.sweep(WHITE, [(0, z - .3), (.2, z - .08), (.2, z + .05), (0, z + .25)], 0, f.size, False)
            for j in range(12):             # the carved band
                f.relief(WHITE, s.Polygon([(.9 + j * .58, 18.95), (1.13 + j * .58, 18.7), (1.36 + j * .58, 18.95), (1.13 + j * .58, 19.2)]), 0, .08, "none")
            battlements(m, WHITE, f.spot(0, 0), f.spot(f.size, 0), TOWER, TOWER + .7, TOWER + 1.5, .35, 1.6)
        else:
            f.box(WHITE, 0, f.size, TOWER, TOWER + 1.1, -.35, .06)
    flat(m, "lead", s.Polygon([uv(*c) for c in corner]), TOWER + .2)
    for a, b in corner:
        x, y = uv(a, b)
        turned(m, WHITE, x, y, [(.85, DEPTH), (.85, 38.3), (1.0, 38.5), (.62, 38.7)] if far else
               [(1.0, DEPTH), (1.0, 5.7), (.85, 6.0), (.85, 18.3), (.97, 18.45), (.85, 18.7), (.85, 24.1), (.97, 24.3), (.85, 24.55), (.85, 34.9), (.98, 35.2), (.8, 35.5),
                (.8, 38.3), (.98, 38.5), (.62, 38.7)], 6 if far else 8, np.pi / 8 + LEAN)
        turned(m, WHITE, x, y, [(.62, 38.7), (.08, 41.9), (.2, 42.1), (0, 42.5)], 6 if far else 8)
        if not far:
            for j in range(4):
                g = np.radians(90 * j)
                e = np.array([np.cos(g), np.sin(g)])
                for z in (39.4, 40.2, 41.0):
                    r = .62 - .54 * (z - 38.7) / 3.2
                    fin(m, WHITE, np.array([x, y]) + e * r * .8, e, .12, [(0, z), (.2, z + .1), (.15, z + .3), (0, z + .28)], WHITE)
    # The lead lantern, and the flagpole.
    x, y = uv((u0 + u1) / 2, (v0 + v1) / 2)
    turned(m, "lead", x, y, [(1.5, TOWER), (1.5, 37.2), (1.25, 37.4)], 6 if far else 8)
    if far:
        turned(m, "lead", x, y, [(1.2, 37.4), (1.35, 40.4), (.9, 41.5), (0, 43)], 6)
    else:
        for j in range(8):
            g = np.radians(45 * j + 22.5)
            block(m, "lead", (x + 1.15 * np.cos(g), y + 1.15 * np.sin(g)), (np.cos(g), np.sin(g)), .28, .28, 37.3, 40.2, (0, 1))
        turned(m, "dark", x, y, [(.95, 37.3), (.95, 40.2)], 8)
        turned(m, "lead", x, y, [(1.0, 39.7), (1.45, 40.1), (1.45, 40.35), (1.25, 40.5), (1.05, 41.2), (.55, 41.9), (.2, 42.2), (.25, 42.5), (0, 43.2)], 8)
    turned(m, "stone", x, y, [(.08, 43), (.06, 51.5), (0, 51.6)], 4)


def chapter_house(m, far=False):
    mid = np.mean(OCTAGON, axis=0)
    for k, (a, b) in enumerate(zip(OCTAGON, OCTAGON[1:] + OCTAGON[:1])):
        f = Face(m, a, b)
        c, h = f.size / 2, 2.55
        blind = k == 7 or k == 5            # the sides against the house and the abbey
        foot = 16.5 if blind else 10.2
        p = pointed(c, h, foot, 18.0, 4.7, 2 if far else 6)
        holes = []
        if far:
            f.plate("dark", p, .06)
        else:
            holes.append(p)
            cut = [*lights(c, h - .05, foot + .1, 16.8, 4, .14, 1.35, 3), foils(c, 20.55, 1.3, 6, np.pi / 6), foils(c - 1.3, 18.65, .85, 4, np.pi / 4), foils(c + 1.3, 18.65, .85, 4, np.pi / 4)]
            cut = [q.intersection(p.buffer(-.08)) for q in cut]
            window(f, "stone", p, [q for q in cut if q.area > .05], .6, "dark", HONEY, 18.0, True)
            f.plate(HONEY, p.buffer(.5, join_style="mitre", mitre_limit=2).difference(p.buffer(.34, join_style="mitre", mitre_limit=2)).intersection(s.box(0, 18, 99, 99)), .1)
        f.plate("stone", s.box(0, DEPTH, f.size, EAVE).difference(s.union_all(holes)))
        if far:
            f.box("stone", 0, f.size, EAVE, 26.1, -.3, .15)
            continue
        f.sweep("stone", [(.35, DEPTH), (.35, 6.0), (.2, 6.3), (.2, 9.2), (0, 9.8)], 0, f.size, False)
        f.sweep("stone", [(0, EAVE - .7), (.3, EAVE - .2), (.3, EAVE), (.1, EAVE + .1)], 0, f.size, False)
        n = int(f.size / .5)
        holes = [s.Polygon([(q - .16, 25.2), (q, 24.85), (q + .16, 25.2), (q, 25.55)]) for q in (np.arange(n) + .5) * f.size / n]
        f.relief("stone", s.box(0, EAVE, f.size, 25.9).difference(s.union_all(holes)), -.05, .1, "none")
        f.box("stone", 0, f.size, 25.9, 26.15, -.2, .2, (0, 4))
        g = Face(m, f.spot(f.size, -.05), f.spot(0, -.05))
        g.plate("stone", s.box(0, EAVE, f.size, 25.9))
    rim = [mid + (np.array(p) - mid) * .95 for p in OCTAGON]
    for a, b in zip(rim, rim[1:] + rim[:1]):
        m.add("lead", [at(*a, EAVE + .5), at(*b, EAVE + .5), at(*mid, APEX)])
        if not far:
            for k in range(8):              # the seams
                p, share = a + (b - a) * k / 8, abs(k - 4) / 4
                q = mid + (p - mid) * (.02 if k == 0 else 1 - share)
                top = APEX if k == 0 else EAVE + .5 + (APEX - EAVE - .5) * share
                w = (b - a) / np.linalg.norm(b - a)
                out = (p - mid) / np.linalg.norm(p - mid)
                up = at(*(out * .09), LEVEL + .05)
                for e in (-1, 1):
                    quad(m, "lead", at(*(p + e * w * .06), EAVE + .5), at(*p, EAVE + .5) + up, at(*q, top) + up, at(*(q + e * w * .02), top), [*(e * w), .2])
    turned(m, "stone", *mid, [(.14, APEX - .3), (.1, 43.6), (.3, 43.8), (.08, 44.0), (.07, 45.9), (0, 46)], 5)
    for k, p in enumerate(OCTAGON):         # the pinnacles at the corners
        p = np.array(p)
        out = (p - mid) / np.linalg.norm(p - mid)
        x, y = p + out * .15
        a = np.arctan2(out[1], out[0])
        if far:
            turned(m, "stone", x, y, [(.7, DEPTH), (.6, 28.2), (0, 31.6)], 4, a)
            continue
        fin(m, "stone", p - out * .5, out, 1.3, steps((1.2, 9.0), (1.0, 16.0), (.85, 23.6)))
        turned(m, "stone", x, y, [(.6, 23.5), (.6, 27.4), (.75, 27.6), (.55, 27.8)], 8, a)
        for j in range(4):
            e = a + np.pi / 2 * j + np.pi / 4
            f = Face(m, np.array([x, y]) + .55 * np.array([np.cos(e - .55), np.sin(e - .55)]), np.array([x, y]) + .55 * np.array([np.cos(e + .55), np.sin(e + .55)]))
            gablet(f, "stone", f.size / 2, .33, 27.0, 1.3, -.2, .16, "stone")
        turned(m, "stone:worn", x, y, [(.52, 27.8), (.09, 31.2), (.24, 31.4), (0, 31.8)], 8, a)
    for corner, pier, long in PIERS:
        corner, pier = np.array(corner), np.array(pier)
        way = (pier - corner) / np.linalg.norm(pier - corner)
        gap = np.linalg.norm(pier - corner) - long / 2
        fin(m, "stone", corner + way * gap, way, 1.62, [(0, DEPTH), (long + (0 if far else .15), DEPTH), (long, 11.8), (long - .7, 13.4), (long - .7, 16.0), (long / 2 - .3, 20.4), (0, 16.6)], back=True)
        if gap > .6:
            fin(m, "stone", corner, way, 1.0, [(0, 19.6), (0, 17.0)] + [(gap * np.sin(t), 11.0 + 6.0 * np.cos(t)) for t in np.radians((30, 60) if far else (18, 36, 54, 72))] + [(gap, 11.0), (gap, 14.9)])
        if not far:
            f = Face(m, corner + way * (gap + long + .16) + np.array([way[1], -way[0]]) * .95, corner + way * (gap + long + .16) - np.array([way[1], -way[0]]) * .95)
            if f.way @ way < 0:
                f = Face(m, f.spot(1.9, 0), f.spot(0, 0))
            f.box("stone", 0, 1.9, DEPTH, 6.0, -.4, .1, (0,))


def lift(m, far=False):
    """The Weston Tower of 2018: a star of eight glass sides between columns of lead, with battlements of lead."""
    r, turn = 3.75, np.radians(9)
    if far:
        turned(m, "glass", *LIFT, [(r, DEPTH), (r, 24.6)], 8, turn)
        turned(m, "lead", *LIFT, [(r, 24.6), (r + .5, 24.9), (r + .3, 27.6), (r - .3, 27.6), (r - .3, 25.5)], 8, turn)
        turned(m, "lead", *LIFT, [(1.6, 25.4), (.1, 30.2), (0, 31.5)], 8, turn)
        flat(m, "lead", ring(*LIFT, r, 8, turn), 25.5)
        return
    p = [LIFT + r * np.array([np.cos(turn + k * np.pi / 4), np.sin(turn + k * np.pi / 4)]) for k in range(8)]
    for a, b in zip(p, p[1:] + p[:1]):
        mid = (a + b) / 2
        out = (mid - LIFT) / np.linalg.norm(mid - LIFT)
        tip = mid + out * .45               # each side is folded outwards
        for c, d in ((a, tip), (tip, b)):
            f = Face(m, c, d)
            f.plate("glass", s.box(0, DEPTH, f.size, 24.6), -.02)
            for z in np.arange(5.5, 24.6, 1.75):
                f.box("dark", 0, f.size, z, z + .14, -.02, .08, (1, 4))
            f.box("dark", 0, f.size, DEPTH, 5.4, -.1, .12, (0, 1, 4))
            for u in (.08, f.size / 2, f.size - .08):
                rib(f, "dark", u, .12, 5.3, 24.6, -.02, .1)
            f.sweep("lead", [(0, 24.3), (.45, 24.75), (.45, 24.95), (.1, 25.1), (.1, 26.4), (-.2, 26.4)], 0, f.size, False)
            f.box("lead", f.size * .2, f.size * .8, 26.4, 27.5, -.2, .1, (0,))
        out = (a - LIFT) / r                # the columns
        block(m, "dark", a + out * .2, out, .5, .5, DEPTH, 27.9, (0, 1))
        block(m, "lead", a + out * .15, out, .6, .6, 27.9, 28.15, ())
    flat(m, "lead", ring(*LIFT, r + .1, 8, turn), 25.4)
    turned(m, "glass", *LIFT, [(1.7, 25.4), (1.6, 26.2), (.12, 30.0)], 8, turn)
    turned(m, "lead", *LIFT, [(.12, 29.9), (.1, 31.3), (.2, 31.5), (0, 32)], 5)


def cloister(m, far=False):
    """The walks west, south and east of the lawn. The north walk stands under the buttresses of the nave."""
    x0, x1, y0, y1 = -47.3, -13.4, -49.85, -21.5       # the lawn
    walks = [((x0, -17.35), (x0, y0), 11.2, 6), ((x0, y0), (x1, y0), 10.4, 6), ((x1, y0), (x1, -34.5), 15.0, 3)]
    for a, b, top, n in walks:
        f = Face(m, b, a)
        inner = np.array([(x0 + x1) / 2, (y0 + y1) / 2])
        if (inner - f.start) @ f.way < 0:
            f = Face(m, a, b)
        holes = []
        w = f.size / n
        for k in range(n):
            c = (k + .5) * w
            p = pointed(c, 1.9, 5.5, 7.1, 2.3, 1 if far else 5)
            if far:
                f.plate("dark", p, .06)
            else:
                holes.append(p)
                cut = [*lights(c, 1.85, 5.5, 6.7, 4, .15, 1.2), foils(c - .85, 7.95, .5, 4), foils(c + .85, 7.95, .5, 4), foils(c, 8.65, .45, 4)]
                window(f, HONEY, p, cut, .5, "dark", HONEY, 7.1)
                if top > 12:                # the windows of the library upstairs
                    q = s.box(c - .8, 11.6, c + .8, 13.3)
                    holes.append(q)
                    window(f, HONEY, q, [s.box(c - .72, 11.7, c - .06, 13.2), s.box(c + .06, 11.7, c + .72, 13.2)], .3, "dark", "stone")
                if k:
                    fin(m, HONEY, f.spot(k * w, 0), f.way, .8, steps((1.0, 6.6), (.6, 9.3)))
        f.plate(HONEY, s.box(0, DEPTH, f.size, top).difference(s.union_all(holes)))
        f.box("stone", 0, f.size, top, top + .7, -.35, .15)
    # The outer walls, which mostly stand against other houses, and the roofs.
    ring_ = [(-54.0, -17.36), (-54.05, -55.8), (-8.0, -56.2), (-7.4, -55.1), (-7.05, -35.5), (-7.1, -32.2), (-11.85, -32.2), (-11.85, -34.5), (x1, -34.5)]
    tops = [11.2, 10.4, 15., 15., 15., 15., 15., 15.]
    for a, b, top in zip(ring_, ring_[1:], tops):
        f = Face(m, a, b)
        f.plate(HONEY, s.box(0, DEPTH, f.size, top + .6))
    west, south = s.box(-54, -56, x0, -17.36), s.Polygon([(x0, y0), (x0, -55.85), (-13.4, -56.15), (-13.4, y0)])
    east = s.Polygon([(-13.4, -56.15), (-8, -56.2), (-7.4, -55.1), (-7.05, -35.5), (-7.1, -32.2), (-11.85, -32.2), (-11.85, -34.5), (-13.4, -34.5)])
    flat(m, "lead", west, 11.3)
    flat(m, "lead", south, 10.5)
    flat(m, "lead", east, 15.1)
    g = Face(m, (-13.4, y0), (-13.4, -56.1))
    g.plate(HONEY, s.box(0, 10, g.size, 15.6))
    if not far:                             # the seams of the lead
        for y in np.arange(-54, -18, 2.4):
            box(m, "lead", -53.7, x0 - .4, y - .06, y + .06, 11.3, 11.4)
        for x in np.arange(-46, -14, 2.4):
            box(m, "lead", x - .06, x + .06, -55.6, y0 - .4, 10.5, 10.6)


def build(far):
    m = Model(COLOURS)
    st_margarets(m, far)
    chapter_house(m, far)
    lift(m, far)
    cloister(m, far)
    m.tris = {k: [p for p in v if len(p)] for k, v in m.tris.items()}
    return m


def full():
    return build(False)


def far():
    return build(True)


if __name__ == "__main__":
    finish(full(), POINT, HERE / "st-margarets-and-chapter-house.glb", GROUND)
    finish(far(), POINT, HERE / "st-margarets-and-chapter-house-far.glb", GROUND)
