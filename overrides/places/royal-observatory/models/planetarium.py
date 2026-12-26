"""The Peter Harrison Planetarium, a leaning cone of bronze plates cut off by a sloping mirror.
OSM way/268533449 v6. The foot is the circle of OSM. The north side is upright and the south side leans at the latitude
of the place, 51.5 degrees. The mirror is square to the south side. The height is a proportion of photos 44 and 46."""
from pathlib import Path

import numpy as np
from parts import Site

POINT = (538927, 177252)                               # on the terrace west of the cone
CENTRE = (538935.85, 177248.95)
DEEP = -5                      # bottom of the cone below the terrace
FOOT = 0                       # level of the foot, in the middle of the terrace
FALL = .028                    # how much the terrace falls for each metre to the north, from the 1 m LiDAR survey

R, LEAN, LOW = 7.85, np.radians(51.5), 3.65            # LOW is the height of the rim on the north side
TALL = 2 * R * np.tan(LEAN)                            # where the cone would end
MATERIALS = {"bronze:a": (0x40433D, .3, .55), "bronze:b": (0x444A43, .3, .55), "bronze:c": (0x3F3E38, .3, .55), "glass": (0x5E6C78, .5, .1),
             "dark": (0x1E1F22, .2, .6), "steel": (0xB9BDC0, .4, .4)}
FAR = MATERIALS


def side(a, h, r=0):
    """A point of the cone at the bearing a from north, at a height above the terrace."""
    q = R * (1 - h / TALL) + r
    return np.array([q * np.sin(a), R - R * (1 - h / TALL) + q * np.cos(a), h])


def rim(a, r=0):
    """Where the cone meets the plane of the mirror."""
    lo, hi = 0, TALL
    for _ in range(40):
        h = (lo + hi) / 2
        lo, hi = (h, hi) if h < LOW + (R - side(a, h)[1]) / np.tan(LEAN) else (lo, h)
    return side(a, h, r)


def build(n=128, rows=6, detail=True):
    m = Site(MATERIALS, POINT, CENTRE, 0)
    t = np.arange(n + 1) * 2 * np.pi / n
    p = lambda q: m.p(*q)
    names = ["bronze:a", "bronze:b", "bronze:c"]
    tone = np.random.default_rng(3).integers(0, 3, (n // 8, rows))   # plates that have weathered differently
    for i, (a, b) in enumerate(zip(t, t[1:])):
        A, B = rim(a), rim(b)
        f = np.linspace(0, 1, rows + 1)
        # Courses are level at the foot and follow the mirror at the top.
        up = lambda e, top, k: side(e, FOOT + (top[2] - FOOT) * f[k])
        for k in range(rows):
            name = names[tone[i // 8, k]] if detail else names[0]
            m.face(name, *((up(b, B, k)), up(a, A, k), up(a, A, k + 1), up(b, B, k + 1)))
        a0, b0 = side(a, FOOT), side(b, FOOT)
        m.face(names[0], (*b0[:2], DEEP), (*a0[:2], DEEP), a0, b0)
    drop = np.array([0, np.cos(LEAN), np.sin(LEAN)])   # square to the mirror
    ring = np.array([rim(a) for a in t[:-1]])
    mid = ring.mean(0)
    inner = [mid + (q - mid) * (1 - .28 / np.linalg.norm(q - mid)) for q in ring]
    if not detail:
        for i in range(n):
            m.face("glass", mid, ring[(i + 1) % n], ring[i])
        return m
    low = [q - drop * .22 for q in inner]
    lip = [mid + (q - mid) * (1 - .1 / np.linalg.norm(q - mid)) for q in ring]
    for i in range(n):
        j = (i + 1) % n
        m.face("bronze:b", ring[j], ring[i], lip[i], lip[j])
        m.face("dark", lip[j], lip[i], low[i], low[j])
        m.face("glass", mid - drop * .06, inner[j] - drop * .06, inner[i] - drop * .06)
        m.face("dark", inner[j] - drop * .06, inner[j] - drop * .24, inner[i] - drop * .24, inner[i] - drop * .06)
    # The joints of the mirror: a bright one along the meridian and dark ones across it.
    along = np.array([0, np.sin(LEAN), -np.cos(LEAN)]); east = np.array([1., 0, 0])
    c = np.array(inner) - mid
    s, w = c @ along, c @ east
    def strip(name, q0, q1, wide, high):
        a, b = p(mid + q0), p(mid + q1)
        m.beam(name, a, b, wide, high, np.array([0, drop[2], -drop[1]]))
    strip("steel", along * s.min(), along * s.max(), .1, .06)
    order = np.argsort(s)
    for x in np.linspace(s.min(), s.max(), 9)[1:-1]:
        near = w[np.abs(s - x) < .55]
        half = np.interp(x, s[order][w[order] > 0], w[order][w[order] > 0])
        strip("dark", along * x - east * half, along * x + east * half, .06, .02)
    # The joint down the south side.
    h = np.linspace(FOOT, rim(np.pi)[2] - .02, 6)
    for a, b in zip(h, h[1:]):
        m.beam("dark", p(side(np.pi, a, .0)), p(side(np.pi, b, .0)), .1, .06, np.array([0, np.cos(LEAN), np.sin(LEAN)]))
    # A low steel edge round the foot.
    for a, b in zip(t, t[1:]):
        o = [side(q, FOOT, .22) for q in (a, b)]; k = [side(q, FOOT, -.05) for q in (a, b)]
        z = lambda q, h: (q[0], q[1], FOOT + .08 - FALL * q[1] + h)
        m.face("dark", z(o[1], -.3), z(o[0], -.3), z(o[0], .05), z(o[1], .05))
        m.face("dark", z(o[1], .05), z(o[0], .05), z(k[0], .05), z(k[1], .05))
    return m


if __name__ == "__main__":
    here = Path(__file__).with_suffix("")
    build().save(f"{here}.glb")
    build(24, 1, False).save(f"{here}-far.glb")
