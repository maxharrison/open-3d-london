"""Stonework shared by the keep, gatehouses and curtain walls."""
import numpy as np
import shapely as s
from kit import Front


def faces(model, ring):
    """Outward fronts, including the returns at re-entrant corners."""
    points = np.array(s.geometry.polygon.orient(s.Polygon(ring)).exterior.coords)
    for a, b in zip(points, points[1:]):
        yield Front(model, a, b, a + [a[1] - b[1], b[0] - a[0]])


def rubble(f, low, top, density, holes=(), shades=("stone:light", "stone:dark")):
    """Scattered irregular courses of flint and dressed stone, clear of the openings."""
    rng = np.random.default_rng(abs(round(1000 * (f.a[0] + f.a[1]))))
    n = round(f.width * (top - low) * density)
    if not n:
        return
    x = rng.uniform(0, f.width, n)
    y = low + np.floor(rng.uniform(0, top - low, n) / .27) * .27
    w = np.minimum(f.width - x, rng.uniform(.18, .57, n))
    h = rng.uniform(.12, .25, n)
    keep = (w > .08) & (y + h < top)
    for hole in holes:
        a, b, c, d = hole.bounds
        keep &= (x + w < a) | (x > c) | (y + h < b) | (y > d)
    for k, shade in enumerate(shades):
        take = keep & (np.arange(n) % len(shades) == k)
        if take.any():
            q = np.stack([np.stack([x + dx * w, y + dy * h], 1)
                          for dx, dy in ((0, .08), (.95, 0), (1, .87), (.09, 1))], 1)
            v = f.map(q[take], .012 + .005 * k)
            f.m.add(shade, v[:, [0, 2, 1, 0, 3, 2] if f.flip else [0, 1, 2, 0, 2, 3]])


def merlons(f, level, pitch=2.6, height=1, depth=.65, stone="stone", cap="stone:light"):
    n = max(1, round(f.width / pitch))
    step = f.width / n
    for i in range(n):
        a, b = (i + .18) * step, (i + .82) * step
        f.box(stone, a, b, level - .03, level + height - .12, -depth, 0, (0, 1))
        f.box(cap, a - .05, b + .05, level + height - .12, level + height, -depth - .05, .05)
