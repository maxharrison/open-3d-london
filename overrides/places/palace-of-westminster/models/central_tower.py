"""The Central Tower over the lobby between the two Houses, with the eight turrets round its foot.

OSM has the plan. The heights are measured in the photo of Lambeth Embankment, where the clock tower beside it gives
the scale. They put the vane at 83 m above sea level, 79 m above the ground, and the survey found stone at 79 m. The
91 m that is often printed does not fit either of them. Stages and windows follow the photo of September 2024."""

import numpy as np
import shapely as s
from palace import Flat, octagon, palette

BASE, FOOT = 10.85, 0             # the lobby, from its middle to a side
BODY, LANTERN = 5.55, 2.75        # the same for the tall stage and for the lantern
EIGHTH = np.cos(np.pi / 8)


def ring(r, turn=0.):
    """An octagon that is r from its middle to its sides, with a side to the east."""
    t = (np.arange(8) - .5 + turn) * np.pi / 4
    return np.stack([np.cos(t), np.sin(t)], 1) * r / EIGHTH


def full():
    m = palette("stone", "ashlar", "recess", "glass", "roof", "gold")
    # The lobby with its low roof, and the eight turrets on its corners.
    base = ring(BASE)
    m.band("stone", base, [(0, FOOT), (0, 28.2), (.2, 28.4), (.2, 28.8), (0, 29.0), (0, 30.2), (-.35, 30.2), (-.35, 29.0)], True)
    m.band("roof", ring(BASE - .3), [(0, 29.2), (-3.6, 33.6), (-4.4, 34.0)], True)
    for a, b in zip(base, np.roll(base, -1, 0)):
        f = Flat(m, a, b, 20, 28)
        c = f.length / 2
        for x in (-1.6, 1.6):
            f.panel(c + x, 1.5, 21, 27.4, "glass")
        f.parapet(30.2, 30.9, 4, .2)
        # The turret on this corner, open at the top, with battlements.
        x, y = a * 1.02
        m.turned("stone", x, y, [(1.45, FOOT), (1.45, 29.6), (1.7, 29.9), (1.7, 30.2), (1.5, 30.4), (1.5, 31.9), (1.72, 32.1), (1.72, 32.5), (0, 32.6)])
        for p, q in octagon(x, y, 1.6):
            m.post("stone", p, q, 32.4, 33.2, .5, .3, np.arctan2(q - y, p - x) + np.pi / 2)
        for k in range(8):
            p, q = octagon(x, y, 1.5)[[k, (k + 1) % 8]]
            g = Flat(m, p, q, 30, 32)
            g.panel(g.length / 2, .7, 30.5, 31.8)

    # The tall stage. Each side has two windows of three tiers between buttresses.
    body = ring(BODY)
    m.band("stone", body, [(.9, 33.0), (.75, 35.2), (.35, 36.6), (.15, 37.0)], True)
    for k, (a, b) in enumerate(zip(body, np.roll(body, -1, 0))):
        f = Flat(m, a, b, 36.0, 51.6)
        c = f.length / 2
        for x in (-1.02, 1.02):
            f.window(c + x, 1.24, 38.2, 50.4, 2, 4, .4, .15, head=.8)
            f.rib("ashlar", c + x - .8, .14, 37.2, 50.8, .16)
            f.rib("ashlar", c + x + .8, .14, 37.2, 50.8, .16)
        f.parapet(52.3, 53.7, 3, .3, .3)
        f.close()
        corner(m, a, 33.6, 52.0, 1.0, 58.0, 6.9, 53.0)
    for h, out, tall in ((37.4, .2, .35), (51.9, .4, .7)):
        m.course("ashlar", body, h, out, tall, True)
    # A stone roof steps in to the lantern, with a small gable on each side.
    m.band("stone", ring(BODY - .3), [(0, 52.4), (0, 53.0), (-2.2, 56.6), (-2.6, 57.4), (-2.6, 57.6)], True)
    for a, b in zip(ring(4.1), np.roll(ring(4.1), -1, 0)):
        p, way = (a + b) / 2, (b - a) / np.linalg.norm(b - a)
        out = np.array([way[1], -way[0]])
        m.pitched("stone", p + out * .5, p - out * 1.6, .52, 56.1, 57.3, ends="stone", wall="stone", foot=54.2)
        g = Flat(m, p + out * .52 - way * .5, p + out * .52 + way * .5, 54, 56)
        g.panel(.5, .5, 54.7, 56.3, "glass")

    # The open lantern: a pier on each corner, and an arch with a bar and a rail in each side.
    lamp = ring(LANTERN)
    for a, b in zip(lamp, np.roll(lamp, -1, 0)):
        for x in (.12, .5, .88):
            p = a + (b - a) * x
            m.post("stone", *p, 57.4, 64.4, .42 if x != .5 else .16, .34, np.arctan2(*(b - a)[::-1]))
        f = Flat(m, a, b, 57.3, 65.6)
        for h, tall in ((57.4, 1.0), (60.8, .28)):
            f.box("ashlar", 0, f.length, h, h + tall, -.2, .06, (3, 5))
        back = Flat(m, b, a, 57.3, 65.6)
        for g, d in ((f, 0), (back, -.2)):
            for x in (.29, .71):
                w = f.length * .17
                g.holes.append(Flat.opening(g, f.length * x, w, 57.0, 64.5, True, 6))
            g.holes.append(s.box(-1, 50, 9, 63.2))
            g.d = d
            g.close()
        corner(m, a, 56.0, 65.0, .62, 68.0, 3.42, 63.4)
    m.turned("stone", 0, 0, [(0, 64.6), (2.5, 64.6)], 8, .5)
    m.course("ashlar", lamp, 65.4, .22, .5, True)
    # The collar and the spire, with knobs up its edges.
    m.band("stone", ring(LANTERN), [(0, 65.4), (-.15, 66.0), (-.8, 66.4), (-.8, 68.2), (-.65, 68.5), (-1.3, 68.7)], True)
    for p, q in ring(2.1):
        m.post("ashlar", p, q, 66.0, 68.6, .3, tip=1.3)
    m.band("stone", ring(1.35), [(0, 68.5), (-.32, 72.4), (-.2, 72.55), (-.36, 72.8), (-.7, 76.4), (-.6, 76.55), (-.74, 76.8), (-1.18, 81.0)], True)
    for h in np.arange(69.4, 80, .95):
        r = 1.38 * (81.6 - h) / 12.9
        for p, q in ring(r):
            m.spike("ashlar", p * 1.04, q * 1.04, h, .15, .42)
    m.turned("gold", 0, 0, [(.17, 80.8), (.45, 81.2), (.2, 81.5), (.1, 82.0), (.26, 82.3), (0, 82.6)], 6)
    m.post("gold", 0, 0, 82.4, 83.3, .1)
    m.post("gold", .15, 0, 82.8, 83.1, .5, .08)
    return m


def corner(m, a, low, high, size, tip, out, arch):
    """A buttress on a corner, a pier that stands free in front of it, and the little arch between them."""
    n = a / np.linalg.norm(a)
    turn = np.arctan2(n[1], n[0])
    p, q = a + n * .1, n * out / EIGHTH
    m.post("stone", *p, low, high + .6, size, size * .62, turn, tip=.9)
    m.turned("stone", *(a - n * .05), [(size * .42, high + .4), (size * .36, high + (tip - high) * .5), (size * .52, high + (tip - high) * .54), (0, tip)], 4)
    k = tip - high
    w = size * .52
    m.post("stone", *q, low, arch - k * .75, w, turn=turn)
    m.turned("stone", *q, [(w * .72, arch - k * .75), (w * .8, arch - k * .7), (w * .5, arch - k * .6), (w * .45, arch - k * .3), (w * .62, arch - k * .26), (0, arch + k * .12)], 4)
    m.post("gold", *q, arch + k * .05, arch + k * .3, .09)
    m.post("gold", *(a - n * .05), tip - .1, tip + .9, .09)
    if np.linalg.norm(q - p) > .8:
        for t0, t1 in ((.78, .9), (.42, .52)):
            h0, h1 = low + (high - low) * t0 - .8, low + (high - low) * t1
            m.beam("stone", [q[0], h0, -q[1]], [p[0], h1, -p[1]], w * .8, .34, _up(q, p, h0, h1))


def _up(q, p, h0, h1):
    """The way up from a sloping bar."""
    v = np.array([p[0] - q[0], h1 - h0, -(p[1] - q[1])])
    v /= np.linalg.norm(v)
    up = np.array([0, 1., 0]) - v * v[1]
    return up / np.linalg.norm(up)


def far():
    m = palette("stone", "glass", "roof", "gold")
    base = ring(BASE)
    m.band("stone", base, [(0, FOOT), (0, 30.3), (-.3, 30.4)], True)
    m.band("roof", ring(BASE - .3), [(0, 30.4), (0, 29.8), (-4.0, 34.0)], True)
    for a in base:
        m.turned("stone", *(a * 1.02), [(1.55, FOOT), (1.6, 33), (0, 33.1)], 6)
    body = ring(BODY + .25)
    m.band("stone", body, [(.9, 32.6), (.0, 37.0), (0, 53.0), (-.5, 53.2), (-2.6, 57.2), (-2.6, 65.6), (-3.6, 66.6), (-3.6, 68.6), (-4.5, 68.8)], True)
    for a, b in zip(body, np.roll(body, -1, 0)):
        f = Flat(m, a, b, 0, 1)
        for x in (-1.0, 1.0):
            f.panel(f.length / 2 + x, 1.15, 38.2, 50.2, "glass")
        n = a / np.linalg.norm(a)
        m.turned("stone", *(n * 6.7 / EIGHTH), [(.42, 33), (.38, 49.5), (0, 54)], 4)
        m.turned("stone", *(n * 5.75), [(.5, 52), (.35, 55.4), (0, 58.3)], 4)
        m.turned("stone", *(n * 3.4), [(.4, 55), (.32, 62.4), (0, 66.0)], 4)
    lamp = ring(LANTERN + .22)
    for a, b in zip(lamp, np.roll(lamp, -1, 0)):
        f = Flat(m, a, b, 0, 1)
        f.panel(f.length / 2, 1.1, 58.5, 64.3, "glass")
    m.band("stone", ring(1.35), [(0, 68.5), (-1.18, 81.2)], True)
    m.turned("gold", 0, 0, [(.42, 81.0), (0, 83.2)], 4)
    return m
