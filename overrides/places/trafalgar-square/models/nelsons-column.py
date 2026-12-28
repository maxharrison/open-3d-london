"""Nelson's Column. The base, the steps and the widths follow the OSM parts, the heights the OSM tags (top at 51.6 m),
the survey (base 1.7 m, cornice 13.2 m) and a photo from far down Whitehall, where the lens does not bend them.
The four lions come from one mould: 6.1 m long, measured on a photo square to their side."""

from pathlib import Path

import numpy as np
from kit import Model
from sculpt import (ball, block, box, cut, finish, lathe, limb, loft, melt, quads, simplify, skin, stack, stand, statue)

HERE = Path(__file__).parent
POINT = np.array([530017, 180419])
U, V = -.75, -61.3
DEEP = -3
COLOURS = {"granite": (0x9d9a93, 0, .85), "panel": (0x85827b, 0, .95), "column": (0x928b80, 0, .85),
           "statue": (0x8d8476, 0, .85), "bronze": (0x4d5254, .15, .5), "relief": (0x464b4d, .15, .55)}


def outline(inset, h, tip=16.35, half=1.44, side=8.4):
    """The square of the base with an arm on each corner, anticlockwise from the arm to the south-east."""
    side, half, tip = side - inset, half - inset, tip - inset
    k = half * 2 ** .5
    ring = []
    for turn in range(4):
        a = (tip - half) / 2 ** .5, (tip + half) / 2 ** .5
        corner = [(side - k, -side), (a[0], -a[1]), (a[1], -a[0]), (side, k - side)]
        for u, v in corner:
            for _ in range(turn):
                u, v = -v, u
            ring.append((U + u, h, V + v))
    return ring


def turned(u, v, turn):
    for _ in range(turn):
        u, v = -v, u
    return U + u, V + v


def slab(m, name, p, q, h0, h1, out=.04):
    """A flat raised panel on a wall from p to q, with the outside to the right."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    way = (q - p) / np.linalg.norm(q - p)
    n = np.array([way[1], -way[0]]) * out
    at = lambda c, h, d: (c[0] + d * n[0], h, c[1] + d * n[1])
    front = [at(p, h0, 1), at(q, h0, 1), at(q, h1, 1), at(p, h1, 1)]
    back = [at(p, h0, 0), at(q, h0, 0), at(q, h1, 0), at(p, h1, 0)]
    quads(m, name, [front[0]], [front[1]], [front[2]], [front[3]])
    for i in range(4):
        j = (i + 1) % 4
        quads(m, name, [back[i]], [back[j]], [front[j]], [front[i]])


def lion():
    """Lying, with its paws forward, its head up and its tail along its right side."""
    pair = lambda make: [make(1), make(-1)]
    body = melt(.22, ball((-.9, .72, 0), (1.55, .74, .74)), ball((-2.05, .66, 0), (.78, .74, .78)),
                ball((.45, .8, 0), (1, .95, .85)), *pair(lambda z: ball((.72, .62, .6 * z), (.62, .6, .36))))
    lean = [(.94, -.34, 0), (.34, .94, 0), (0, 0, 1)]
    hind = [part for z in (1, -1) for part in (
        ball((-2.05, .78, .74 * z), (.44, .8, .3), lean),
        limb((-2.35, .3, .84 * z, .24), (-2.55, .2, .88 * z, .2), (-1.35, .15, .9 * z, .16)),
        ball((-1.2, .14, .9 * z), (.27, .16, .2)))]
    fore = [part for z in (1, -1) for part in (
        limb((.6, .36, .74 * z, .36), (1.55, .3, .77 * z, .29), (2.55, .23, .76 * z, .24)),
        ball((2.76, .2, .76 * z), (.4, .25, .34)),
        *(ball((3.03, .15, (.76 + d) * z), (.2, .17, .095)) for d in (-.26, -.09, .09, .26)))]
    mane = melt(.2, limb((.95, 2.22, 0, .58), (.62, 1.55, 0, .82), (.38, 1, 0, .93)), ball((1.13, .98, 0), (.62, .92, .6)),
                *pair(lambda z: ball((.9, 2.05, .34 * z), (.4, .75, .32))), ball((1.12, 2.74, 0), (.27, .15, .28)))

    def hair(p):
        x, y, z = np.moveaxis(p, -1, 0)
        a = np.arctan2(z, x - .35)
        locks = np.sin(15 * a + 1.6 * np.sin(2.3 * y + 1.5 * a)) + .7 * np.sin(6.2 * y + 5 * np.sin(4 * a))
        return mane(p) - .042 * locks
    head = melt(.09, ball((1.14, 2.26, 0), (.47, .47, .43)), limb((1.25, 2.5, 0, .19), (1.72, 2.18, 0, .15)),
                ball((1.55, 2, 0), (.32, .22, .24)), *pair(lambda z: ball((1.66, 1.93, .12 * z), (.21, .17, .15))),
                *pair(lambda z: ball((1.4, 2.47, .2 * z), (.17, .09, .15))), *pair(lambda z: ball((1.22, 2.02, .3 * z), (.27, .32, .15))))
    head = cut(.05, head, *pair(lambda z: ball((1.6, 2.33, .23 * z), (.1, .075, .09))))
    jaw = melt(.06, limb((1.1, 1.72, 0, .22), (1.55, 1.56, 0, .12)), ball((1.62, 1.49, 0), (.14, .16, .13)))
    nose = ball((1.86, 2.13, 0), (.09, .085, .13))
    ears = [cut(.03, ball((.72, 2.45, .5 * z), (.12, .2, .15)), ball((.83, 2.46, .58 * z), (.08, .12, .09))) for z in (1, -1)]
    tail = melt(.05, limb((-2.5, .4, 0, .16), (-2.88, .2, .4, .13), (-2.82, .13, .98, .12), (-2.2, .15, 1.24, .115), (-1.5, .2, 1.22, .1)),
                ball((-1.15, .17, 1.17), (.36, .17, .16)))
    whole = melt(.06, melt(.12, body, *hind), melt(.08, *fore), hair, jaw, nose, *ears, tail, head)
    return cut(.01, whole, block((0, -.52, 0), (5, .5, 3)))


def person(coat, *more):
    """A standing figure of life size: legs, trunk, neck and head. coat has the lumps that hang from the waist."""
    return melt(.05, limb((.02, .08, .11, .075), (.0, .5, .11, .075), (0, .92, .09, .11)),
                limb((.1, .08, -.12, .075), (.08, .5, -.12, .075), (0, .92, -.09, .11)),
                ball((.1, .05, .13), (.16, .065, .065)), ball((.18, .05, -.14), (.16, .065, .065)),
                ball((0, 1, 0), (.15, .2, .2)), ball((.01, 1.25, 0), (.16, .26, .22)), ball((0, 1.4, 0), (.11, .1, .24)),
                limb((0, 1.4, 0, .1), (.02, 1.5, 0, .07)), ball((.03, 1.6, 0), (.115, .135, .098)), ball((.145, 1.58, 0), (.03, .035, .02)), *coat, *more)


def nelson():
    """The hat across, the empty right sleeve on the chest, the left hand on the sword, and a coil of rope behind."""
    hat = cut(.015, ball((.02, 1.66, 0), (.12, .22, .245)), ball((.05, 1.5, 0), (.4, .19, .4)))
    figure = person(
        [block((-.12, .86, 0), (.07, .33, .19), soft=.05), ball((-.15, .75, .1), (.07, .28, .1)), ball((-.15, .75, -.1), (.07, .28, .1))],
        hat, block((.12, 1.87, -.04), (.02, .05, .025)), ball((0, 1.44, 0), (.11, .06, .11)),
        limb((-.01, 1.4, .24, .075), (-.02, 1.13, .31, .07), (.17, 1.12, .12, .055), (.18, 1.14, .02, .045)),
        limb((-.01, 1.4, -.24, .075), (-.02, 1.15, -.33, .065), (.08, .93, -.38, .05)),
        ball((-.0, 1.44, .25), (.1, .05, .09)), ball((-.0, 1.44, -.25), (.1, .05, .09)))
    sword = limb((.06, .99, -.4, .035), (.12, .9, -.39, .03), (.22, .03, -.33, .02))
    rope = [ball((-.24, .05 + .12 * k, .1), (.33 - .015 * k, .085, .35 - .015 * k)) for k in range(6)] + [limb((-.24, 0, .1, .29), (-.24, .45, .1, .24))]
    return melt(.02, figure, sword, melt(.02, *rope), lambda p: np.maximum(np.hypot(p[..., 0], p[..., 2]) - .4, np.abs(p[..., 1]) - .03))


def scene(seed):
    """A bronze relief 4.1 m wide and 4.5 m high: people that stand behind people who sit and lie, under sails."""
    random = np.random.default_rng(seed)
    lumps = []
    for k in range(9):
        z = -1.75 + 3.5 * (k + .5) / 9 + random.uniform(-.08, .08)
        top, lean = random.uniform(2.75, 3.2), random.uniform(-.15, .15)
        lumps += [ball((.17, top, z + lean), (.15, .19, .15)),
                  limb((.12, top - .4, z + lean, .24), (.1, top - 1.2, z, .22), (.05, .9, z - lean, .17)),
                  limb((.2, top - .35, z + lean, .09), (.27, top - .85, z + random.choice([-.3, .3]), .08),
                       (.3, top - random.uniform(.5, 1.2), z + random.uniform(-.1, .1), .07))]
    for k in range(4):
        z, way = -1.5 + k + random.uniform(-.1, .1), random.choice([-1, 1])
        lumps += [ball((.3, 1.35, z - .1 * way), (.15, .18, .15)), limb((.25, 1, z, .24), (.22, .5, z + .1 * way, .26)),
                  limb((.25, .45, z, .19), (.3, .5, z + .5 * way, .15), (.25, .2, z + .75 * way, .12))]
    for k in range(3):
        a, b = random.uniform(3.4, 4.3, 2)
        lumps.append(limb((.02, a, -1.9 + 1.2 * k, .13), (.08, (a + b) / 2 - .25, -1.2 + 1.2 * k, .11), (.02, b, -.5 + 1.2 * k, .13)))
    lumps.append(limb((.02, .6, random.uniform(-1, 1), .1), (.02, 4.4, random.uniform(-1.2, 1.2), .09)))
    return melt(.05, block((-.17, 2.25, 0), (.2, 2.25, 2.05)), *lumps)


def leaf(m, name, a, r0, r1, h0, h1, width, curl):
    """One acanthus leaf on the bell of the capital: it leans out and rolls over at the top."""
    rows = [(r0, h0, .8), (r0 + .06, h0 + .45 * (h1 - h0), 1), (r1, h0 + .85 * (h1 - h0), .9), (r1 + curl * .6, h1, .75), (r1 + curl, h1 - .25 * (h1 - h0), .4)]
    out, side = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
    at = lambda r, h, s: (U + out[0] * r + side[0] * s, h, V + out[1] * r + side[1] * s)
    for (r, h, w), (q, g, x) in zip(rows, rows[1:]):
        w, x = w * width / 2, x * width / 2
        for s in (-1, 1):
            low, high = [at(r - .1, h, s * w), at(r + .12, h, 0)], [at(q - .1, g, s * x), at(q + .12, g, 0)]
            if s > 0:
                low, high = low[::-1], high[::-1]
            quads(m, name, [low[0]], [low[1]], [high[1]], [high[0]])
            quads(m, name, [low[1]], [low[0]], [high[0]], [high[1]])


def abacus(m, name, h0, h1, tip, waist, blunt=.32, steps=5):
    """The slab on the capital: four horns, and sides that curve in."""
    def ring(h, k):
        r = []
        for turn in range(4):
            a, b = np.array([tip * k + blunt / 2, -tip * k + blunt / 2]), np.array([tip * k + blunt / 2, tip * k - blunt / 2])
            for t in np.linspace(0, 1, steps + 1):
                u, v = a + (b - a) * t
                u -= (tip * k - waist * k) * (1 - (2 * t - 1) ** 2)
                r.append(turned(u, v, turn))
        return [(u, h, v) for u, v in r]
    loft(m, name, [ring(h0, .93), ring(h0 + .45 * (h1 - h0), .95), ring(h0 + .5 * (h1 - h0), 1), ring(h1, 1)], low=True)
    c = ring(h1, 1)
    m.add(name, [[(U, h1, V), p, q] for p, q in zip(c, c[1:] + c[:1])])


def full():
    m = Model(COLOURS)
    # The base. Its foot leans in to the wall, which has rough panels under a flat coping.
    rows = [(0, DEEP), (0, .48), (.08, .52), (.24, .66), (.28, .7), (.28, 1.44), (.23, 1.46), (.23, 1.7)]
    loft(m, "granite", [outline(i, h) for i, h in rows])
    m.add("granite", [[outline(.23, 1.7)[i] for i in t] for t in
                      [(a + k * 4, b + k * 4, c + k * 4) for k in range(4) for a, b, c in ((0, 1, 2), (0, 2, 3))]])
    ring = outline(.23, 1.7)
    m.add("granite", [[(U, 1.7, V), p, q] for p, q in zip(ring[3::4] + ring[::4], ring[4::4] + ring[:1] + ring[3::4])])
    face = [(u, v) for u, _, v in outline(.28, 0)]
    for k in range(16):
        p, q = np.array(face[k]), np.array(face[(k + 1) % 16])
        long = np.linalg.norm(q - p)
        spans = {1: [(.3, long - .3)], 3: [(.35, 2.2), (2.6, 4.45), (long - 4.45, long - 2.6), (long - 2.2, long - .35)]}.get(k % 4)
        if spans is None:
            third = (long - .3) / 3
            spans = [(.25 + third * i, third * (i + 1)) for i in range(3)]
        for a, b in spans:
            slab(m, "panel", p + (q - p) * a / long, p + (q - p) * b / long, .8, 1.36)
    # The three high steps, the pedestal and its mouldings.
    stack(m, "granite", U, V, [(5.13, 1.7), (5.13, 2.72)])
    stack(m, "granite", U, V, [(4.38, 2.72), (4.38, 3.62)])
    stack(m, "granite", U, V, [(3.57, 3.62), (3.57, 4.6), (3.6, 4.64), (3.64, 4.78), (3.55, 4.95), (3.4, 5), (3.2, 5.12),
                               (2.95, 5.25), (2.86, 5.42), (2.61, 5.5), (2.61, 11.2), (2.68, 11.3), (2.76, 11.42), (2.76, 11.5),
                               (2.76, 11.86), (2.95, 11.95), (3.3, 12.02), (3.3, 12.5), (3.39, 12.6), (3.39, 12.72),
                               (2.98, 13), (2.9, 13.05), (2.9, 13.2), (2.55, 13.32), (2.5, 13.36), (2.5, 14)])
    for turn in range(4):
        for k in range(17):
            c = -2.72 + 5.44 * (k + .5) / 17
            corners = [turned(a, b, turn) for a, b in ((c - .1, -2.92), (c + .1, -2.92), (c + .1, -2.76), (c - .1, -2.76))]
            loft(m, "granite", [[(u, h, v) for u, v in corners] for h in (11.56, 11.9)], low=True)
    # The base of the column, 24 flutes and a shaft that gets narrower.
    lathe(m, "column", U, V, [(2.15, 14), (2.24, 14.1), (2.26, 14.28), (2.16, 14.48), (1.95, 14.52), (1.86, 14.68), (1.9, 14.8), (1.98, 14.86),
                              (1.98, 15), (1.84, 15.1), (1.72, 15.14), (1.64, 15.35)], 32, high=False)
    flutes = np.tile([1, 1, .935, .935], 24)
    lathe(m, "column", U, V, [(1.64, 15.35), (1.63, 15.6), (1.62, 21.5), (1.56, 29), (1.46, 36), (1.4, 39.9), (1.42, 40.1)], 96, r=flutes, high=False)
    lathe(m, "column", U, V, [(1.42, 40.1), (1.5, 40.16), (1.5, 40.32), (1.42, 40.38)], 24, high=False)
    # The capital: a bell, two rows of leaves, horns that roll up under the corners, and a flower on each side.
    lathe(m, "bronze", U, V, [(1.36, 40.36), (1.34, 41.6), (1.42, 42.5), (1.75, 43.3), (2.05, 43.62)], 16, high=False)
    for k in range(8):
        leaf(m, "bronze", np.pi * k / 4, 1.46, 1.74, 40.38, 41.75, 1.16, .5)
        leaf(m, "bronze", np.pi * (k + .5) / 4, 1.46, 1.88, 40.9, 42.8, 1.12, .6)
    for k in range(4):
        a = np.pi * (k + .5) / 2
        out, side = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
        turn = np.arange(9) * 2 * np.pi / 8
        for s in (-1, 1):
            mid = np.array([U, V]) + out * 2.52 + side * .17 * s
            disc = lambda r, d: [(mid[0] + out[0] * r * np.cos(t) + side[0] * d * s, 43.12 + r * np.sin(t), mid[1] + out[1] * r * np.cos(t) + side[1] * d * s) for t in turn[:8]]
            rings = [disc(.5, -.17), disc(.5, .1), disc(.3, .1), disc(.24, .2)]
            for low, high in zip(rings, rings[1:]):
                n, f = low[1:] + low[:1], high[1:] + high[:1]
                quads(m, "bronze", *((low, high, f, n) if s > 0 else (n, f, high, low)))
            hub = [[(mid[0] + side[0] * .2 * s, 43.12, mid[1] + side[1] * .2 * s), p, q][::s] for p, q in zip(rings[-1], rings[-1][1:] + rings[-1][:1])]
            m.add("bronze", [t[::-1] for t in hub])
        stem = [np.array([U, V]) + out * r for r in (1.5, 1.95, 2.35)]
        for (p, h, w), (q, g, x) in zip(zip(stem, (41.9, 42.9, 43.35), (.22, .2, .16)), zip(stem[1:], (42.9, 43.35), (.2, .16))):
            at = lambda c, h, w, d: (c[0] + side[0] * w + out[0] * d, h, c[1] + side[1] * w + out[1] * d)
            low = [at(p, h, -w, -.1), at(p, h, -w, .12), at(p, h, w, .12), at(p, h, w, -.1)]
            high = [at(q, g, -x, -.1), at(q, g, -x, .12), at(q, g, x, .12), at(q, g, x, -.1)]
            loft(m, "bronze", [low, high])
        b = np.pi * k / 2
        lathe(m, "bronze", U + 1.92 * np.cos(b), V + 1.92 * np.sin(b), [(.12, 43.3), (.34, 43.55), (.4, 43.85), (.26, 44.2), (.05, 44.36)], 7)
    abacus(m, "column", 43.62, 44.35, 2.38, 1.78)
    # The drum that carries the statue.
    lathe(m, "column", U, V, [(1.5, 44.35), (1.5, 44.6), (1.38, 44.72), (1.3, 45), (1.2, 45.3), (1.1, 45.8), (1.08, 46.2), (1.16, 46.26), (1.16, 46.42)], 20)
    stand(m, "statue", statue(nelson(), (-.62, -.04, -.55), (.45, 1.97, .5), .022, 3400), U, 46.42, V, -90, 2.77)
    # The reliefs in frames that stand a little out of the pedestal.
    for turn in range(4):
        p, q = turned(-2.2, -2.61, turn), turned(2.2, -2.61, turn)
        for a, b, h0, h1 in ((0, 1, 5.95, 6.05), (0, 1, 10.45, 10.55), (0, .03, 6.05, 10.45), (.97, 1, 6.05, 10.45)):
            slab(m, "relief", np.array(p) + (np.array(q) - p) * a, np.array(p) + (np.array(q) - p) * b, h0, h1, .16)
        tris = statue(scene(turn + 3), (.0, .02, -2.03), (.6, 4.48, 2.03), .075, 1500)
        c = turned(0, -2.61, turn)
        stand(m, "relief", tris[(tris[..., 0].max(1) > .01)], c[0], 6, c[1], 90 * turn - 90)
    # The lions lie on low blocks and look out along the arms. Their tails are on the side of the pedestal's front.
    mould = statue(lion(), (-3.2, -.1, -1.35), (3.35, 3.05, 1.45), .047, 5000)
    mould = mould[mould[..., 1].max(1) > .03]
    for turn in range(4):
        a = np.pi * (turn + .5) / 2 - np.pi / 2
        out = np.array([np.cos(a), np.sin(a)])
        side = np.array([-out[1], out[0]])
        at = lambda d, w: np.array([U, V]) + out * d + side * w
        loft(m, "granite", [[(*at(d, w)[:1], h, at(d, w)[1]) for d, w in ((9.35, -1.22), (16.12, -1.22), (16.12, 1.22), (9.35, 1.22))] for h in (1.69, 1.84)], high=True)
        c = at(12.75, 0)
        stand(m, "bronze", mould, c[0], 1.83, c[1], np.degrees(a), mirror=turn % 2 == 1)
    return m, mould


def far(mould):
    m = Model(COLOURS)
    loft(m, "granite", [outline(.05, DEEP), outline(.05, .5), outline(.26, .7), outline(.26, 1.7)])
    ring = outline(.26, 1.7)
    m.add("granite", [[ring[a + k * 4], ring[b + k * 4], ring[c + k * 4]] for k in range(4) for a, b, c in ((0, 1, 2), (0, 2, 3))])
    m.add("granite", [[(U, 1.7, V), p, q] for p, q in zip(ring[3::4] + ring[::4], ring[4::4] + ring[:1] + ring[3::4])])
    stack(m, "granite", U, V, [(5.13, 1.7), (5.13, 2.72)])
    stack(m, "granite", U, V, [(4.38, 2.72), (4.38, 3.62)])
    stack(m, "granite", U, V, [(3.57, 3.62), (3.57, 4.9), (2.61, 5.5), (2.61, 11.3), (2.8, 11.9), (3.35, 12), (3.35, 12.7), (2.5, 13.3), (2.5, 14)])
    lathe(m, "column", U, V, [(2.2, 14), (2.2, 14.45), (1.6, 15.3), (1.58, 21.5), (1.36, 39.9), (1.45, 40.36)], 14, high=False)
    lathe(m, "bronze", U, V, [(1.5, 40.36), (1.62, 41.5), (2, 42.6), (2.35, 43.62)], 12, high=False)
    abacus(m, "column", 43.62, 44.35, 2.38, 1.78, steps=2)
    lathe(m, "column", U, V, [(1.5, 44.35), (1.3, 45), (1.1, 45.8), (1.13, 46.42)], 10)
    stand(m, "statue", statue(nelson(), (-.62, -.04, -.55), (.45, 1.97, .5), .035, 330), U, 46.42, V, -90, 2.77)
    for turn in range(4):
        p, q = turned(-2.2, -2.61, turn), turned(2.2, -2.61, turn)
        slab(m, "relief", p, q, 5.95, 10.55, .15)
        a = np.pi * (turn + .5) / 2 - np.pi / 2
        c = np.array([U, V]) + 12.75 * np.array([np.cos(a), np.sin(a)])
        stand(m, "bronze", mould, c[0], 1.7, c[1], np.degrees(a), mirror=turn % 2 == 1)
    return m


if __name__ == "__main__":
    model, _ = full()
    finish(model, POINT, HERE / "nelsons-column.glb")
    low = statue(lion(), (-3.2, -.1, -1.35), (3.35, 3.05, 1.45), .09, 260)
    finish(far(low[low[..., 1].max(1) > .1]), POINT, HERE / "nelsons-column-far.glb")
