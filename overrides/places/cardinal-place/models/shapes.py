"""What the glass buildings around Cardinal Place share: walls, bars, slabs and tubes in the frame of one building.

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


def rounded(shape, r):
    return shape.buffer(-r, join_style="mitre").buffer(r, quad_segs=5)


def rail(m, a, b, n, z, back_=.35):
    a, b = a - n * back_, b - n * back_
    for sign in (1, -1):
        quad(m, "clear", p3(a, z), p3(b, z), p3(b, z + 1), p3(a, z + 1), way(n) * sign)
    band(m, "steel", a, b, n, z + 1, z + 1.1, -.05, .05)


def shops(m, a, b, n, rng, top=5.3):
    """The shop fronts: a low sill, tall panes, doors, and louvres under the canopy. A shallow room lies behind the glass."""
    length = np.linalg.norm(b - a)
    along = (b - a) / length
    sheet(m, "clear", a, b, n, .25, 4)
    deep = 2.4
    sheet(m, "dark", a, b, n, -2.6, 4, -deep)
    quad(m, "white", p3(a, 4), p3(b, 4), p3(b - n * deep, 4), p3(a - n * deep, 4), DOWN)
    for x in np.arange(.2, length - 1.2, 1.5):              # Shelves and pictures on the back wall
        low = rng.choice([.1, .8, 1.4])
        sheet(m, ["terrace", "white", "glass:pale", "steel"][rng.integers(4)], a + along * x, a + along * (x + rng.choice([.9, 1.3])), n, low, low + rng.choice([1.1, 1.9, 2.4]), .06 - deep)
    sheet(m, "steel", a, b, n, -2.6, .25, .12)
    band(m, "steel", a, b, n, 3.95, 4.15, 0, .2)
    sheet(m, "dark", a, b, n, 4.15, top, .06)
    for z in np.arange(4.35, top - .1, .25):
        sheet(m, "steel", a, b, n, z, z + .1, .09)
    count = max(1, round(length / 3))
    for k in range(count + 1) if length > 2 else ():
        p = a + along * length * k / count
        post(m, "steel" if k % 3 == 0 else "dark", p, n, 0, 4.15, .35 if k % 3 == 0 else .1, 0, .2 if k % 3 == 0 else .08)
        if k % 3 == 1 and k < count:                        # A pair of doors in every third bay
            c = p + along * length / count / 2
            sheet(m, "glass:pale", c - along * 1.1, c + along * 1.1, n, .02, 2.5, .15)
            band(m, "steel", c - along * 1.25, c + along * 1.25, n, 2.5, 2.65, 0, .3)
            for x in (-1.2, 0, 1.2):
                post(m, "steel", c + along * x, n, 0, 2.5, .1, .0, .22)
            for x in (-.25, .25):
                post(m, "steel", c + along * x, n, .8, 1.7, .1, .1, .3)
