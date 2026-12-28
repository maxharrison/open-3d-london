"""What the models along Victoria Street share: walls, bars, slabs and tubes in the frame of one building. Most of it comes
from the script of the same name of Cardinal Place.

A place is (u, v) in metres. frame() says where it starts and how it is turned. z is the height above the model's ground."""

import numpy as np
import shapely as s

UP, DOWN = np.array([0., 1, 0]), np.array([0., -1, 0])
FRAME = [0, 0, 1, 0]


def frame(x, y, degrees):
    """(0, 0) lies at x, y from the origin of the model, and u runs this far anticlockwise from east."""
    FRAME[:] = x, y, np.cos(np.radians(degrees)), np.sin(np.radians(degrees))


def p3(p, z):
    x, y, c, k = FRAME
    return np.array([x + p[0] * c - p[1] * k, z, -(y + p[0] * k + p[1] * c)])


def uv(x, y):
    """The other way round: a place from the origin of the model, as (u, v)."""
    x, y, c, k = x - FRAME[0], y - FRAME[1], *FRAME[2:]
    return np.array([x * c + y * k, -x * k + y * c])


def way(n):
    return p3(n, 0) - p3((0, 0), 0)


def quad(m, name, a, b, c, d, out):
    """A face with four corners that looks the given way."""
    f = np.array([[a, b, c], [a, c, d]])
    m.add(name, f if np.dot(np.cross(c - a, d - b), out) > 0 else f[:, ::-1])


def cover(m, name, shape, z, up=True):
    """A flat shape in (u, v), at one height or at a height that depends on the place."""
    z = z if callable(z) else (lambda p, z=z: z)
    for part in s.get_parts(shape):
        if part.geom_type == "Polygon" and part.area > .01:
            t = [np.asarray(s.geometry.polygon.orient(q).exterior.coords)[:3] for q in s.get_parts(s.constrained_delaunay_triangles(part))]
            t = np.array([[p3(p, z(p)) for p in q] for q in t])
            m.add(name, t if up else t[:, ::-1])


def sides(shape):
    """The straight pieces of an outline, each with its ends and the way it looks. The inside is on the left."""
    for part in s.get_parts(shape):
        if part.geom_type != "Polygon":
            continue
        part = s.geometry.polygon.orient(part)
        for ring in [part.exterior, *part.interiors]:
            c = np.asarray(ring.coords)
            for a, b in zip(c, c[1:]):
                length = np.linalg.norm(b - a)
                if length > .02:
                    yield a, b, np.array([b[1] - a[1], a[0] - b[0]]) / length


def sheet(m, name, a, b, n, z0, z1, d=0, roof=None, piece=3):
    """An upright face from a to b, d in front of the wall. It stops at the roof."""
    a, b = a + n * d, b + n * d
    k = 1 if roof is None else max(1, int(np.ceil(np.linalg.norm(b - a) / piece)))
    for t0, t1 in zip(np.arange(k) / k, np.arange(1, k + 1) / k):
        p, q = a + (b - a) * t0, a + (b - a) * t1
        h, j = (z1, z1) if roof is None else (min(z1, roof(p)), min(z1, roof(q)))
        if max(h, j) - z0 < .05:
            continue
        if min(h, j) < z0:                                  # The roof cuts the floor line here
            cut = p + (q - p) * (z0 - h) / (j - h)
            p, q, h, j = (cut, q, z0, j) if h < j else (p, cut, h, z0)
        quad(m, name, p3(p, z0), p3(q, z0), p3(q, j), p3(p, h), way(n))


def band(m, name, a, b, n, z0, z1, d0, d1, roof=None):
    """A bar along a wall, with its top and its underside."""
    if roof and min(roof(a), roof(b)) < z1:
        return
    sheet(m, name, a, b, n, z0, z1, d1)
    for z, out in ((z1, UP), (z0, DOWN)):
        quad(m, name, p3(a + n * d0, z), p3(b + n * d0, z), p3(b + n * d1, z), p3(a + n * d1, z), out)


def post(m, name, p, n, z0, z1, width, d0, d1):
    """An upright bar on a wall. Without a depth it is only its face."""
    t = np.array([-n[1], n[0]]) * width / 2
    quad(m, name, p3(p - t + n * d1, z0), p3(p + t + n * d1, z0), p3(p + t + n * d1, z1), p3(p - t + n * d1, z1), way(n))
    if d1 - d0 > .05:
        for sign in (-1, 1):
            quad(m, name, p3(p + sign * t + n * d0, z0), p3(p + sign * t + n * d1, z0), p3(p + sign * t + n * d1, z1), p3(p + sign * t + n * d0, z1), way(sign * t))


def block(m, name, shape, z0, z1, top=None, under=None):
    for a, b, n in sides(shape):
        sheet(m, name, a, b, n, z0, z1)
    cover(m, top or name, shape, z1)
    if under:
        cover(m, under, shape, z0, False)


def tube(m, name, a, b, thick, n=6):
    a, b = np.asarray(a, float), np.asarray(b, float)
    along = (b - a) / np.linalg.norm(b - a)
    side = np.cross(along, UP if abs(along[1]) < .9 else [1, 0, 0])
    side /= np.linalg.norm(side)
    up = np.cross(side, along)
    turn = np.arange(n) * 2 * np.pi / n
    ring = thick / 2 * (np.cos(turn)[:, None] * side + np.sin(turn)[:, None] * up)
    r = np.roll(ring, -1, axis=0)
    m.add(name, np.concatenate([np.stack([a + ring, a + r, b + r], 1), np.stack([a + ring, b + r, b + ring], 1)])[:, ::-1])


def poly(points):
    return s.Polygon(points).buffer(0)


def split(a, b, pitch, ends=0):
    """The lines between the bays of a side, as places. ends is the plain wall at both corners."""
    length = np.linalg.norm(b - a)
    along = (b - a) / length
    count = max(1, round((length - 2 * ends) / pitch))
    return [a + along * (ends + (length - 2 * ends) * k / count) for k in range(count + 1)]


def grid(m, far, a, b, n, levels, posts, wide, beam, deep, name, glass="glass", ends=0):
    """A flat grid of posts and beams in front of glass. levels are the heights of the beams' middles, and beam is how far
    they reach down and up. The glass lies deep behind."""
    low, high = beam
    sheet(m, glass, a, b, n, levels[0], levels[-1], 0 if far else -deep)
    for z in levels:
        if far:
            sheet(m, name, a, b, n, z - low, z + high, .05)
        else:
            band(m, name, a, b, n, z - low, z + high, -deep, 0)
    for p in posts:
        post(m, name, p, n, levels[0], levels[-1], wide, .05 if far else -deep, .05 if far else 0)
    along = (b - a) / np.linalg.norm(b - a)
    for p, q in ((a, a + along * ends), (b - along * ends, b)) if ends else ():
        sheet(m, name, p, q, n, levels[0], levels[-1], .05 if far else 0)
        if not far:
            inner, side = (q, along) if p is a else (p, -along)
            quad(m, name, p3(inner, levels[0]), p3(inner - n * deep, levels[0]), p3(inner - n * deep, levels[-1]), p3(inner, levels[-1]), way(side))


def blinds(m, name, posts, n, levels, rng, share, deep, reach=(.3, .6, .9)):
    """Some windows have their blinds partly down."""
    for p, q in zip(posts, posts[1:]):
        for z0, z1 in zip(levels, levels[1:]):
            if rng.random() < share:
                sheet(m, name, p, q, n, z1 - (z1 - z0) * rng.choice(reach), z1, .04 - deep)


def lobby(m, far, shape, top, pitch=1.6, glass="glass", frame_name="dark", base=-3, doors=2, floor=lambda p: 0, back="roof"):
    """The glass walls of a ground floor, closed down into the ground, with doors in the middle of its longest sides. floor gives
    the height of the ground at a place. Behind the clear glass lies a shallow room with a few pale panels."""
    if not far:
        inner = shape.buffer(-2.5, join_style="mitre")
        cover(m, back, shape.difference(inner), top - .95, False)
        for k, (a, b, n) in enumerate(sides(inner)):
            sheet(m, back, a, b, n, base, top)
            for j, (p, q) in enumerate(zip(split(a, b, 2.6), split(a, b, 2.6)[1:])):
                low, high = ((.1, 2.3), (.9, 2.1), (1.2, 3.1))[(j * 2 + k) % 3]
                z = floor(p)
                sheet(m, "glass:pale", p + (q - p) * .15, p + (q - p) * (.55 + .1 * (j % 3)), n, z + low, z + high, .05)
    longest = sorted((np.linalg.norm(b - a) for a, b, _ in sides(shape)), reverse=True)[:doors]
    for a, b, n in sides(shape):
        sheet(m, glass if far else "clear", a, b, n, base, top)
        length = np.linalg.norm(b - a)
        if far:
            continue
        z0 = floor((a + b) / 2)
        for low, high in ((base, z0 + .25), (z0 + 2.7, z0 + 2.85), (top - .9, top)):
            sheet(m, frame_name, a, b, n, low, high, .06)
        for p in split(a, b, pitch):
            post(m, frame_name, p, n, z0, top, .1, 0, .08)
        if length >= longest[-1] - .01 and length > 5:
            c, along = (a + b) / 2, (b - a) / length
            sheet(m, "glass:pale", c - along * 1.1, c + along * 1.1, n, z0 + .02, z0 + 2.6, .1)
            band(m, frame_name, c - along * 1.3, c + along * 1.3, n, z0 + 2.6, z0 + 2.8, 0, .5)
            for x in (-1.2, 0, 1.2):
                post(m, frame_name, c + along * x, n, z0, z0 + 2.6, .12, 0, .2)
