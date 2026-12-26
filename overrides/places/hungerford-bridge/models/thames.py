"""Local plan axes run towards Waterloo and downstream. Heights are metres OD.
The grid origin is 530552 E, 180259 N. Use the OSTN15-projected bridge outlines."""

from pathlib import Path

import numpy as np
from kit import Model

SIDES = (-1, 1)
IRON = (-72.1, -20.65, 30.8, 133.65)
BRICK = (-123.4, 82.25)


def save(script, palette, build, centre=(0, 0)):
    """centre is the model's own origin, in metres east and south of the grid origin."""
    path = Path(script)
    c = 1 / np.hypot(1, .4645)
    t = .4645 * c
    for far in (False, True):
        m = Model(palette)
        build(m, far)
        for name, parts in m.tris.items():
            if parts:
                m.tris[name] = [np.concatenate(parts) @ [[c, 0, t], [t, 0, -c], [0, 1, 0]]
                                - [centre[0], 0, centre[1]]]
        m.save(path.with_name(path.stem + ("-far" if far else "") + ".glb"))


def box(m, mat, x0, x1, y0, y1, lo, hi):
    m.hexa(mat, [(x, y, h) for h in (lo, hi) for y in (y0, y1)
                 for x in ((x0, x1) if y == y0 else (x1, x0))])


def bar(m, mat, a, b, width, depth=None):
    v = np.subtract(b, a)
    out = np.cross(v, [0, 0, 1] if v[0] or v[1] else [1, 0, 0])
    m.beam(mat, a, b, width, depth or width, out / np.linalg.norm(out))


def tube(m, mat, a, b, r, sides=10, end=None):
    """Capped round member with optional taper."""
    axis = np.subtract(b, a, dtype=float)
    axis /= np.linalg.norm(axis)
    u = np.cross(axis, [0, 0, 1] if axis[0] or axis[1] else [1, 0, 0])
    u /= np.linalg.norm(u)
    angle = np.arange(sides)[:, None] * (2*np.pi/sides)
    ring = u*np.cos(angle) + np.cross(axis, u)*np.sin(angle)
    lower, upper = a + ring*r, b + ring*(end or r)
    for i in range(sides):
        j = (i+1) % sides
        m.add(mat, [[lower[i], lower[j], upper[j]], [lower[i], upper[j], upper[i]]])
    for face in (lower[::-1], upper):
        m.add(mat, [[face[0], face[j], face[j+1]] for j in range(1, sides-1)])
