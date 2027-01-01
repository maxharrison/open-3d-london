"""The Wilkins Building of University College London, from 1826 to 1829: the portico of ten columns at the top of its steps, the dome, the two long
fronts beside it and the wing with the library behind. quad.py has the frame and the walls."""

from pathlib import Path

import numpy as np
import shapely as s

from quad import CAPITAL, CORNICE, DARK, FOOT, GLASS, GREEN, LEAD, LOW, MAIN, SASH, SHADE, STONE, STRING, WALL, Quad

STEP, FRONT = 2.5, -15.0                     # the distance between two columns, and the line of the first row
FLOOR, BEAM = 33.1, 42.12                    # the floor of the portico, and the top of the columns
TERRACE, LANDING, GROUND = 30.4, 29.0, 27.1  # the three levels of the steps
FACE, REAR = -8.75, 7.9                      # the long fronts on the quad and at the back


def column(m, u, v):
    """A Corinthian column with flutes."""
    if not m.near:
        m.lathe(STONE, u, v, [(.6, FLOOR), (.46, FLOOR + .5), (.42, 41.1), (.62, BEAM)], 6)
        return
    m.box(STONE, u - .68, v - .68, u + .68, v + .68, FLOOR - .05, FLOOR + .16)
    m.lathe(STONE, u, v, [(.66, FLOOR + .16), (.67, FLOOR + .3), (.55, FLOOR + .4), (.6, FLOOR + .52), (.49, FLOOR + .6)], 14)
    t = np.arange(40) * np.pi / 20
    k = np.where(np.arange(40) % 2, .9, 1)
    rows = [np.stack([u + r * k * np.cos(t), np.full(40, z), -v - r * k * np.sin(t)], -1) for r, z in ((.48, FLOOR + .6), (.47, 36.2), (.41, 41.02))]
    for low, high in zip(rows, rows[1:]):
        a, b, c, d = low, np.roll(low, -1, 0), np.roll(high, -1, 0), high
        m.add(STONE, np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)]))
    m.lathe(STONE, u, v, [(.46, 41.0), (.48, 41.08), (.4, 41.12), (.42, 41.9)], 12)
    for n, r0, r1, z0, z1, shift in ((8, .42, .56, 41.1, 41.45, 0), (8, .42, .62, 41.35, 41.72, .5), (4, .44, .8, 41.6, 41.98, .5)):
        for i in range(n):                   # the leaves, each a small wedge that leans out
            a = (i + shift) * 2 * np.pi / n
            out, side = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)]) * (.13 if n == 8 else .1)
            p = np.array([u, v])
            low = [(*(p + out * r0 - side), z0), (*(p + out * r0 + side), z0)]
            top = [(*(p + out * r1 + side * .8), z1 - .06), (*(p + out * r1 - side * .8), z1 - .06)]
            back = [(*(p + out * r0 + side * .8), z1), (*(p + out * r0 - side * .8), z1)]
            m.face(STONE, [*low, *top], (*out, -.3))
            m.face(STONE, [top[1], top[0], back[0], back[1]], (*out, 1))
            for q, x, y, z in ((1, low[1], top[0], back[0]), (-1, low[0], top[1], back[1])):
                m.face(SHADE, [x, y, z], (*(side * q), 0))
    m.box(STONE, u - .66, v - .66, u + .66, v + .66, 41.95, BEAM, (1,))


def portico(m):
    half = 4.5 * STEP
    for k in range(10):
        column(m, (k - 4.5) * STEP, FRONT)
    for q in (-1, 1):
        column(m, q * half, FRONT + STEP)
        m.box(STONE, q * half - .5, FACE - .5, q * half + .5, FACE + .3, FLOOR, BEAM, (0, 1))
    # The wall behind the columns, with the door.
    w = m.front((-12, FACE - .15), (12, FACE - .15), (0, 5))
    m.wall(w, -.2, 24.2, FOOT, BEAM + .3)
    m.box(SASH if m.near else SHADE, -1.05, FACE - .4, 1.05, FACE, FLOOR, 37.7, (0,))
    door = m.front((0, FACE - .41), (1, FACE - .41), (0, 5))
    door.relief(DARK, s.box(-.95, FLOOR, .95, 37.55), .02, .02, "none")
    if m.near:
        door.relief(STONE, s.box(-1.5, FLOOR, 1.5, 38.2).difference(s.box(-1.05, FLOOR - 1, 1.05, 37.7)), -.2, .1)
        m.box(STONE, -1.75, FACE - .95, 1.75, FACE, 38.35, 38.65)
        door.relief(SASH, s.box(-.95, 36.2, .95, 36.3), .04, .04, "none")
        door.relief(SASH, s.box(-.03, FLOOR, .03, 36.2), .04, .04, "none")
        for u in (-9.6, -7, -4.4, 4.4, 7, 9.6):
            w.box(STONE, 12 + u - .4, 12 + u + .4, FLOOR, BEAM, 0, .1, (0, 1, 4))
    m.flat(STONE, s.box(-13.6, -16.5, 13.6, FACE), FLOOR)
    # The beam on the columns, the dentils and the pediment.
    a, b = half + .52, FRONT - .52
    path = [(-a, FACE), (-a, b), (a, b), (a, FACE)]
    m.flat(STONE, s.box(-a, b, a, FACE).difference(s.box(-a + 1.04, b + 1.04, a - 1.04, FACE)), BEAM, False)
    m.flat(WALL, s.box(-a + 1, b + 1, a - 1, FACE), BEAM + .35, False)
    m.sweep(STONE, [(-a + 1.04, FACE), (-a + 1.04, b + 1.04), (a - 1.04, b + 1.04), (a - 1.04, FACE)][::-1], [(0, BEAM), (0, BEAM + .36)])
    m.sweep(STONE, path, [(0, BEAM), (0, BEAM + .55), (.08, BEAM + .6), (.12, 43.05), (.02, 43.1), (.02, 43.4), (.16, 43.45), (.16, 43.8), (.62, 43.88), (.7, 44.1), (0, 44.12)] if m.near
            else [(0, BEAM), (0, 43.5), (.7, 43.8), (.7, 44.1), (0, 44.12)])
    front = m.front((0, b), (1, b), (0, 5))
    if m.near:
        for x in np.arange(-a + .2, a, .46):
            front.box(STONE, x, x + .24, 43.48, 43.78, .14, .36, (1, 4))
        for x in np.arange(-a + .4, a, .84):  # small round ornaments
            front.relief(SHADE, s.Point(x + .1, BEAM + .72).buffer(.1, quad_segs=2), .13, .13, "none")
        for q in (-1, 1):
            side = m.front((q * a, 0), (q * a, 1), (0, 0))
            for v in np.arange(b + .2, FACE, .46):
                side.box(STONE, v, v + .24, 43.48, 43.78, .14, .36, (1, 4))
    wide, apex, slope = a + .74, 46.9, 2.45
    m.face(WALL, [(-a, b, 44.1), (a, b, 44.1), (0, b, 44.1 + slope * a / wide)], (0, -1, 0))
    for q in (-1, 1):                        # the raking cornices
        for d0, d1, z0, z1 in ((.62, -.4, 0, .26), (.36, -.4, -.24, 0)) if m.near else ((.62, -.4, -.1, .26),):
            low = lambda z: (q * wide, 44.12 + z)
            top = lambda z: (0, 44.12 + slope + z)
            f = lambda p, d: (p[0], b - d, p[1])
            l0, l1, t0, t1 = low(z0), low(z1), top(z0), top(z1)
            m.face(STONE, [f(l0, d0), f(t0, d0), f(t1, d0), f(l1, d0)], (0, -1, 0))
            m.face(STONE, [f(l1, d0), f(t1, d0), f(t1, d1), f(l1, d1)], (0, 0, 1))
            m.face(STONE, [f(l0, d0), f(t0, d0), f(t0, d1), f(l0, d1)], (0, 0, -1))
            m.face(STONE, [f(l0, d0), f(l1, d0), f(l1, d1), f(l0, d1)], (q, 0, 0))
        if m.near:
            n = 34
            for k in range(n):
                x = q * a * (k + .5) / n
                z = 44.1 + slope * (1 - abs(x) / wide) - .36
                if z > 44.15:
                    front.box(STONE, x - .08, x + .08, z - .04, z + .16, .12, .3, (1, 4))
        # The green roof runs back to the dome.
        m.face(GREEN, [(q * wide, b, 44.3), (0, b, 44.3 + slope), (0, 0, 46.2), (q * 12.4, 0, 44.05)], (q, 0, 4))
        m.face(GREEN, [(q * 12.4, 0, 44.05), (0, 0, 46.2), (0, -6, 46.2), (q * 12.4, -6, 44.05)], (q, 0, 4))
    if m.near:
        m.box(STONE, -1.3, b - .3, 1.3, b + .7, 46.4, 47.0, (0,))


def steps(m):
    """The steps, as in the plan of OSM: two stairs beside the front wall, a landing at each side, and the wide steps in the middle."""
    def flight(u0, v0, u1, v1, z0, z1, along):
        """A stair that rises along u or v, from its first to its last place. In the simple file it is a ramp."""
        n = max(1, round(abs(z1 - z0) / .165))
        a, b = (min(u0, u1), max(u0, u1)), (min(v0, v1), max(v0, v1))
        if not m.near:
            f = (lambda u, v: z0 + (z1 - z0) * (u - u0) / (u1 - u0)) if along == "u" else (lambda u, v: z0 + (z1 - z0) * (v - v0) / (v1 - v0))
            m.face(STONE, [(u, v, f(u, v)) for u, v in ((a[0], b[0]), (a[1], b[0]), (a[1], b[1]), (a[0], b[1]))], (0, 0, 1))
            return
        for k in range(n):
            z = z0 + (k + 1) * (z1 - z0) / n
            if along == "v":
                p = v0 + k * (v1 - v0) / n
                m.face(STONE, [(a[0], p, z - (z1 - z0) / n), (a[1], p, z - (z1 - z0) / n), (a[1], p, z), (a[0], p, z)], (0, v0 - v1, 0))
                m.flat(STONE, s.box(a[0], min(p, p + (v1 - v0) / n), a[1], max(p, p + (v1 - v0) / n)), z)
            else:
                p = u0 + k * (u1 - u0) / n
                m.face(STONE, [(p, b[0], z - (z1 - z0) / n), (p, b[1], z - (z1 - z0) / n), (p, b[1], z), (p, b[0], z)], (u0 - u1, 0, 0))
                m.flat(STONE, s.box(min(p, p + (u1 - u0) / n), b[0], max(p, p + (u1 - u0) / n), b[1]), z)

    out, inner = 13.9, 5.3
    # The stone under the portico, and the wide steps up to it.
    m.sides(WALL, s.box(-out, -16.6, out, FACE), FOOT, FLOOR - .02)
    m.sweep(STONE, [(-out, FACE), (-out, -16.6), (out, -16.6), (out, FACE)], [(0, FLOOR - .3), (.12, FLOOR - .25), (.12, FLOOR), (0, FLOOR)] if m.near else [(0, FLOOR - .3), (0, FLOOR)])
    m.flat(STONE, s.box(-out - .12, -16.72, out + .12, FACE), FLOOR)
    flight(-inner, -21.0, inner, -16.6, TERRACE, FLOOR, "v")
    m.flat(STONE, s.box(-inner, -23.6, inner, -21.0), TERRACE)
    # The wall in the middle of the front.
    front = m.front((0, -24.5), (1, -24.5), (0, 5))
    m.box(WALL, -5.6, -24.5, 5.6, -23.6, FOOT, 30.9, (0, 1))
    m.box(STONE, -5.6, -24.62, 5.6, -23.52, 30.66, 30.95)
    if m.near:
        front.box(STONE, -5.6, 5.6, 30.05, 30.3, 0, .16, (4,))
        front.box(STONE, -5.6, 5.6, FOOT, 27.9, 0, .2, (0, 4))
        m.grooves(front, -5.6, 5.6, (28.6, 29.35), 0)
    for q in (-1, 1):
        go = lambda a, b: sorted((q * a, q * b))
        # The block with a statue beside the wide steps, the inner and the outer pier.
        for u0, u1, v0, v1, top in ((inner, out, -20.1, -16.6, 32.0), (5.5, 8.5, -25.45, -22.7, 30.9), (11.8, 14.2, -25.45, -22.7, 30.9), (13.5, out, -22.7, -20.1, 30.2)):
            a, b = go(u0, u1)
            m.box(WALL, a, v0, b, v1, FOOT, top, (0,))
            if m.near and top > 30.5:
                m.box(STONE, a - .16, v0 - .16, b + .16, v1 + .1, top - .22, top + .06)
                m.box(STONE, a - .1, v0 - .1, b + .1, v1, FOOT, 27.95, (0,))
        a, b = go(8.5, 11.8)
        flight(a, -25.4, b, -22.7, GROUND, LANDING, "v")
        a, b = go(7.8, 13.5)
        m.flat(STONE, s.box(a, -22.7, b, -20.1), LANDING)
        flight(q * 7.8, -22.7, q * inner, -20.1, LANDING, TERRACE, "u")
        m.face(WALL, [(q * inner, -21.0, TERRACE), (q * inner, -16.6, TERRACE), (q * inner, -16.6, 32), (q * inner, -21, 32)], (-q, 0, 0))
        m.box(WALL, *([go(5.5, 7.8)[0], -23.6, go(5.5, 7.8)[1], -22.7]), FOOT, 30.9, (0,))
        if m.near:
            u = q * 7.1                      # a bronze figure and two lamps
            m.box(STONE, u - .4, -19.6, u + .4, -18.8, 32, 32.3)
            m.lathe(DARK, u, -19.2, [(.16, 32.3), (.2, 32.8), (.17, 33.3), (.3, 33.7), (.12, 33.9), (.15, 34.1), (0, 34.35)], 6)
            for u, v, z in ((q * 7, -24.1, 30.95), (q * 5.9, -20.6, 30.95)):
                m.lathe(DARK, u, v, [(.16, z), (.06, z + .3), (.05, z + 1.5), (.1, z + 1.6)], 6)
                m.lathe(SASH, u, v, [(.1, z + 1.6), (.18, z + 1.75), (.12, z + 1.95), (0, z + 2.05)], 6)
    if m.near:                               # a rail along the terrace
        for u in np.linspace(-4.8, 4.8, 9):
            m.box(DARK, u - .05, -23.25, u + .05, -23.15, TERRACE, 31.4, (0,))
        m.box(DARK, -4.8, -23.25, 4.8, -23.15, 31.35, 31.45)


def dome(m):
    n = 48 if m.near else 12
    m.lathe(STONE, 0, 0, [(5.85, 43.5), (5.85, 47.5)], n // 2 if m.near else n)
    if m.near:
        m.lathe(STONE, 0, 0, [(5.85, 47.2), (6.1, 47.45), (6.1, 47.7), (5.75, 47.75), (5.75, 48.0), (5.55, 48.1), (5.55, 48.5), (5.4, 48.55)], 32)
        m.lathe(STONE, 0, 0, [(6.0, 45.9), (6.0, 46.3), (5.85, 46.4)], 32)
    else:
        m.lathe(STONE, 0, 0, [(5.85, 47.2), (6.05, 47.6), (5.4, 48.55)], n)
    t = np.linspace(0, np.arccos(2.4 / 5.36), 7 if m.near else 4)
    shell = [(5.36 * np.cos(a), 48.55 + 5.5 * np.sin(a)) for a in t]
    m.lathe(LEAD, 0, 0, shell, n)
    if m.near:
        for k in range(24):                  # the ribs and the small windows between them
            a = 2 * np.pi * (k + .5) / 24
            out, side = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)])
            for (r0, z0), (r1, z1) in zip(shell, shell[1:]):
                p = [(*(out * (r + .07) + side * x * r / 5.4), z + .03) for r, z in ((r0, z0), (r1, z1)) for x in (-.16, .16)]
                m.face(SHADE, [p[0], p[1], p[3], p[2]], (*out, .4))
            if k % 2:
                b = a + np.pi / 24
                out, side = np.array([np.cos(b), np.sin(b)]), np.array([-np.sin(b), np.cos(b)])
                p = [(*(out * r + side * x), z) for r, z in ((5.47, 48.75), (5.22, 49.95)) for x in (-.24, .24)]
                m.face(GLASS, [p[0], p[1], p[3], p[2]], (*out, .2))
    top = [(2.4, 53.4), (2.6, 53.45), (2.55, 53.7), (1.7, 54.4), (1.75, 54.8), (1.1, 55.0), (.92, 55.2), (.88, 57.0), (1.15, 57.2), (1.1, 57.4), (.7, 57.9), (.25, 58.25), (.12, 58.45), (.24, 58.75), (0, 59.2)]
    if m.near:
        for a, b in ((0, 6), (6, 8), (8, 15)):
            m.lathe(LEAD if a in (0, 8) else STONE, 0, 0, top[a:b] if a == 8 else top[a:b + 1] if a else top[:7], 24 if a == 0 else 16)
    else:
        m.lathe(LEAD, 0, 0, [(2.5, 53.4), (1.4, 55.0)], 8)
        m.lathe(STONE, 0, 0, [(.95, 54.9), (.95, 57.2)], 8)
        m.lathe(LEAD, 0, 0, [(1.1, 57.2), (0, 59)], 8)
    if m.near:
        for k in range(8):                   # openings of the lantern
            a = 2 * np.pi * (k + .5) / 8
            out, side = np.array([np.cos(a), np.sin(a)]), np.array([-np.sin(a), np.cos(a)]) * .15
            p = [(*(out * .91 + side * x), z) for z in (55.4, 56.8) for x in (-1, 1)]
            m.face(SHADE, [p[0], p[1], p[3], p[2]], (*out, 0))


def long_front(m, q):
    """The part between the portico and a wing. q is -1 for the north and 1 for the south."""
    near, far = q * 12, q * 48.9
    a, b = sorted((near, far))
    w = m.front((0, FACE), (1, FACE), (0, 20))
    m.wall(w, a, b, FOOT, CORNICE - .3)
    path = [(a, FACE), (b, FACE)]
    m.string(path)
    m.cornice(path)
    if m.near:
        w.box(STONE, a, b, FOOT, 27.9, 0, .12, (0, 3, 4, 5))
        w.box(STONE, a, b, 33.0, 33.35, 0, .1, (3, 4, 5))
        w.relief(SHADE, s.box(a, 32.3, b, 32.5), .015, .015, "none")
    m.grooves(w, a, b, (28.4, 28.95, 29.5, 30.05, 30.6, 31.15, 31.7))
    pitch = 3.55
    for k in range(9 if m.near else 0):
        c = q * (16.15 + k * pitch)
        m.window(w, c, .55, MAIN, hood="shelf")
        if k == 4:                           # a door on the ground floor
            w.box(STONE, c - .95, c + .95, 27, 31.6, 0, .12, (0, 4))
            w.relief(DARK, s.box(c - .65, 27.1, c + .65, 30.3), .13, .13, "none")
            w.relief(GLASS, s.box(c - .65, 30.4, c + .65, 31.3), .14, .14, "none")
        else:
            m.window(w, c, .55, LOW)
        m.pilaster(w, c + q * pitch / 2)
    if not m.near:
        for k in range(9):
            c = q * (16.15 + k * pitch)
            m.window(w, c, .6, MAIN)
            if k % 2 == 0:
                m.window(w, c, .6, LOW)
    # The back is plain.
    r = m.front((0, REAR), (1, REAR), (0, -20))
    a, b = sorted((q * 12.4, far))
    m.wall(r, a, b, FOOT, CORNICE)
    for k in range(9):
        c = q * (16 + k * pitch)
        for z in ((25.6, 27.8), LOW, MAIN) if m.near else ((29, 37),)[: k % 2]:
            m.window(r, c, .55 if m.near else .3, z, frame=False)
    m.flat(LEAD, s.box(a, FACE, b, REAR), CORNICE - .05)
    # Two long roof lights of copper stand on the flat roof.
    for v0, v1 in ((-7.2, -2.9), (1.6, 6.4)):
        x0, x1 = sorted((q * 13.6, q * 48.4))
        m.block(GREEN if not m.near else SASH, s.box(x0, v0, x1, v1), CORNICE - .1, 41.55, GREEN)
        middle = (v0 + v1) / 2
        m.ridge(GREEN, x0 - .1, v0 - .35, x1 + .1, v1 + .35, 41.5, 42.45)
        if m.near:
            for v, look in ((v0, -10), (v1, 10)):
                f = m.front((0, v), (1, v), (0, middle))
                n = 40
                for k in range(n):
                    c = x0 + (k + .5) * (x1 - x0) / n
                    if k % 5 == 4:
                        f.box(GREEN, c - .3, c + .3, CORNICE, 41.6, 0, .3, (0, 4))
                    else:
                        f.relief(GLASS, s.box(c - .36, 41.0, c + .36, 41.45), .02, .02, "none")


def library(m):
    """The wing behind the dome, with a pitched copper roof and a low aisle on each side. No photo shows its walls well."""
    m.block(STONE, s.box(-12, FACE, 12.4, 8.5), 40, 43.9, LEAD)
    m.cornice([(12.4, FACE), (12.4, 8.5), (-12, 8.5), (-12, FACE)], 44.05)
    body = s.box(-6.4, 8, 7.5, 40)
    m.sides(WALL, body, FOOT, 41.7)
    m.ridge(GREEN, -6.7, 6, 7.8, 40.3, 41.6, 46.1, WALL)
    for u0, u1 in ((-11.5, -6.4), (7.5, 12.5)):
        m.block(WALL, s.box(u0, 8, u1, 40), FOOT, 34.7, LEAD)
    for u, inside in ((-6.4, 0), (7.5, 0), (-11.5, 0), (12.5, 0)):
        f = m.front((u, 0), (u, 1), (0, 20))
        for v in np.arange(11, 39, 3.6) if m.near else ():
            if abs(u) < 9:
                hole = f.opening(v, .8, 36.2, 39.6, True, 6)
                f.relief(GLASS, hole, .03, .03, "none")
                f.relief(STONE, f.opening(v, 1.0, 36.0, 39.8, True, 6).difference(hole), 0, .08)
            else:
                m.window(f, v, .6, (25.8, 28), frame=False)
                m.window(f, v, .6, (30.4, 32.8), frame=False)
    f = m.front((0, 40), (1, 40), (0, 20))
    for u in (-3.6, .5, 4.6) if m.near else ():
        for z in ((25.8, 28), (30.4, 32.8), (36, 39)):
            m.window(f, u, .7, z, frame=False)


HERE, POINT = Path(__file__).parent, (529581, 182298)
for near, end in ((True, ""), (False, "-far")):
    m = Quad(near)
    portico(m)
    steps(m)
    dome(m)
    long_front(m, -1)
    long_front(m, 1)
    library(m)
    m.finish(HERE / f"ucl-wilkins{end}.glb", POINT)
    if near:
        print({k: sum(len(t) for t in v) for k, v in m.tris.items()})
