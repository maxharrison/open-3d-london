"""Portland House, the office slab of 1963 on Bressenden Place, with its new windows and pale concrete as photos of 2024 to 2026
show it. OSM calls it 30High.

v runs along the slab to the north and u across it to the east, in metres from its middle. The 1 m survey gives the place, the
turn and the size of the slab, its parapet at 99.6 m and the machines on the roof. OSM way/25337197 has the same size, but lies
4.7 m further north. The photos give the windows: 8, 12 and 8 on each long side and 8 on each end, 2.2 m apart, in 26 rows.
The crown was still wrapped in the last photo that shows it, so its fins follow the older photos, in the new colour."""

from pathlib import Path

import numpy as np
import shapely as s

from kit import Model
from shapes import DOWN, UP, band, block, cover, frame, p3, poly, post, quad, sheet, sides, tube, way

MATERIALS = {"glass": (0x71878A, 0, .08), "glass:pale": (0xA9B2AE, 0, .08), "dark": (0x25292B, .1, .6), "concrete": (0xA9A8A2, 0, .9),
             "basalt": (0x595C5F, 0, .85), "steel": (0x8B8E8E, .3, .45), "white": (0xC4C6C4, 0, .5), "roof": (0x77746D, 0, .95)}
BASE = -2.6
PITCH, FLOOR = 2.2, 3.08                                    # From window to window, and from floor to floor
FOOT, ROWS = 10.3, 26                                       # Top of the dark base. The canopy of Cardinal Place meets it here
CROWN, FINS, TOP = FOOT + FLOOR * ROWS, 93.1, 99.6
SHOULDER, END, HALF, TIP = 12.9, 8.8, 6 * PITCH, 30.3       # Half the width in the middle and at the ends, and where they are
PLAN = [(-END, -TIP), (END, -TIP), (SHOULDER, -HALF), (SHOULDER, HALF), (END, TIP), (-END, TIP), (-SHOULDER, HALF), (-SHOULDER, -HALF)]


def places(a, b):
    """The middles of the windows on one side."""
    length = np.linalg.norm(b - a)
    count = round(length / PITCH)
    return [a + (b - a) * (k + .5) / count for k in range(count)], length / count


def windows(m, far, a, b, n, rng):
    """The concrete grid of one side with a deep window in each field."""
    middles, step = places(a, b)
    along = (b - a) / np.linalg.norm(b - a)
    wide, low, high = 1.62, .75, 2.75
    sheet(m, "glass", a, b, n, FOOT, CROWN, 0 if far else -.3)
    for k in range(ROWS + 1):
        z = FOOT + FLOOR * k
        bottom, top = z - (FLOOR - high) if k else z, z + low if k < ROWS else z
        if far:
            sheet(m, "concrete", a, b, n, bottom, top, .06)
            continue
        band(m, "concrete", a, b, n, bottom, top, -.3, 0)
        if k < ROWS:                                        # The dark box of the blind at the head
            sheet(m, "dark", a, b, n, z + high - .3, z + high, -.22)
            sheet(m, "dark", a, b, n, z + low, z + low + .1, -.2)
    for k in range(len(middles) + 1):
        p = a + along * step * k
        if far:
            post(m, "concrete", p, n, FOOT, CROWN, step - wide, .06, .06)
            continue
        half = (step - wide) / 2
        for side in (-1, 1):
            if 0 <= k + (side - 1) / 2 < len(middles):
                q = p + along * side * half / 2
                for r in range(ROWS):
                    z0, z1 = FOOT + FLOOR * r + low, FOOT + FLOOR * r + high
                    quad(m, "concrete", *(p3(q + along * t, z) for t, z in ((-half / 2, z0), (half / 2, z0), (half / 2, z1), (-half / 2, z1))), way(n))
                    e = p + along * side * half
                    quad(m, "concrete", p3(e, z0), p3(e - n * .3, z0), p3(e - n * .3, z1), p3(e, z1), way(along * side))
        if k % 2:                                           # The slim rails, one for each pair of windows
            post(m, "steel", p, n, FOOT - .6, TOP - .4, .13, 0, .2)
    for q in () if far else middles:
        for r in range(ROWS):
            if rng.random() < .2:
                z = FOOT + FLOOR * r
                sheet(m, "glass:pale", q - along * wide / 2, q + along * wide / 2, n, z + rng.choice([low, 1.4, 1.9]), z + high - .3, -.26)


def crown(m, far, a, b, n):
    """A row of windows set back, a ledge, and the fins in front of the machines."""
    middles, step = places(a, b)
    along = (b - a) / np.linalg.norm(b - a)
    sheet(m, "glass", a, b, n, CROWN, FINS - .5, -.35)
    band(m, "concrete", a, b, n, FINS - .5, FINS, -.4, 0)
    sheet(m, "basalt" if far else "dark", a, b, n, FINS, TOP - .3, -.3)
    quad(m, "dark", p3(a - n * .3, TOP - .3), p3(b - n * .3, TOP - .3), p3(b - n * .8, TOP - .3), p3(a - n * .8, TOP - .3), UP)
    sheet(m, "concrete", a, b, -n, 94.1, TOP - .3, .8)
    for q in middles:
        for t in (-step / 4, step / 4):
            p = q + along * t
            if far:
                post(m, "concrete", p, n, FINS, TOP, .75, 0, 0)
                continue
            post(m, "concrete", p, n, FINS + .25, TOP, .68, -.35, .12)
            quad(m, "concrete", *(p3(p + along * x + n * d, TOP) for x, d in ((-.34, .12), (.34, .12), (.34, -.8), (-.34, -.8))), UP)
        if far:
            continue
        post(m, "white", q, n, CROWN, FINS - .5, .1, -.3, -.28)
        post(m, "white", q + along * step / 2, n, CROWN, FINS - .5, .14, -.3, -.28)


def ground(m, far, a, b, n):
    """The dark base with flat arches, one below each pair of windows, and glass behind them."""
    length = np.linalg.norm(b - a)
    along = (b - a) / length
    count = round(length / PITCH / 2)
    step = length / count
    if far:
        sheet(m, "basalt", a, b, n, BASE, FOOT)
        for k in range(count):
            q = a + along * step * (k + .5)
            sheet(m, "glass", q - along * 1.6, q + along * 1.6, n, .3, 7.6, .06)
        return
    sheet(m, "glass", a, b, n, .2, 8.4, -.9)
    sheet(m, "basalt", a, b, n, BASE, .3, -.7)
    sheet(m, "dark", a, b, n, 4, 4.6, -.8)
    for k in range(count):
        left = a + along * step * k
        at = lambda x, z, d=0: p3(left + along * x + n * d, z)
        # Half of the opening: straight, then a flat curve.
        side, rise = .5, [(0, 7), (.25, 7.45), (.7, 7.85), (step / 2 - .5, 8.1)]
        arch = [(side + x, z) for x, z in rise] + [(step - side - x, z) for x, z in rise[::-1][1:]]
        for x0, x1 in ((0, side), (step - side, step)):
            quad(m, "basalt", at(x0, BASE), at(x1, BASE), at(x1, FOOT), at(x0, FOOT), way(n))
        for x, sign in ((side, 1), (step - side, -1)):
            quad(m, "basalt", at(x, BASE), at(x, BASE, -1), at(x, 7, -1), at(x, 7), way(along * sign))
        for (x0, z0), (x1, z1) in zip(arch, arch[1:]):
            quad(m, "basalt", at(x0, z0), at(x1, z1), at(x1, FOOT), at(x0, FOOT), way(n))
            quad(m, "basalt", at(x0, z0), at(x1, z1), at(x1, z1, -1), at(x0, z0, -1), DOWN)
        for x in (step / 2 - 1.1, step / 2, step / 2 + 1.1):
            post(m, "steel", left + along * x, n, .3, 8.2, .1, -.9, -.8)
        if k == count // 2:                                 # A pair of doors on every side
            band(m, "steel", left + along * (step / 2 - 1.2), left + along * (step / 2 + 1.2), n, 2.6, 2.8, -.9, -.4)
            for x in (-1.2, 0, 1.2):
                post(m, "steel", left + along * (step / 2 + x), n, 0, 2.6, .12, -.9, -.6)


def colonnade(m, far):
    """The new white frame along Bressenden Place: a flat roof on slim columns, as the photos of 2024 and 2025 show it."""
    line = np.array([(-SHOULDER, HALF), (-SHOULDER, -HALF), (-END - .3, -TIP + 1.5)])
    out = line + [(-3.4, 0), (-3.4, -.4), (-3.3, -.6)]
    block(m, "white", poly([*line, *out[::-1]]), 9.2, 9.9, "roof", "white")
    for (a, b), count in zip(zip(out, out[1:]), (6, 4)):
        for t in np.arange(count + (b[1] < -HALF - 1)) / count:
            p = a + (b - a) * t + [.35, 0]
            tube(m, "white", p3(p, BASE), p3(p, 9.3), .32, 4 if far else 8)


def model(far):
    frame(-1.1, -4.7, 16.2)
    m = Model(MATERIALS)
    rng = np.random.default_rng(3)
    plan = poly(PLAN)
    for a, b, n in sides(plan):
        ground(m, far, a, b, n)
        windows(m, far, a, b, n, rng)
        crown(m, far, a, b, n)
    cover(m, "roof", plan.buffer(-.8, join_style="mitre"), 94.1)
    # The machines and the lift houses, from the survey.
    block(m, "concrete", s.box(-5, -1, 3, 16), 94.1, 101)
    block(m, "steel", s.box(-3.5, -16, 5, -6), 94.1, 99.2)
    if not far:
        block(m, "steel", s.box(-4, 19, 1, 24), 94.1, 97.5)
        tube(m, "white", p3((-1, 8), 101), p3((-1, 8), 107), .15, 5)
    colonnade(m, far)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    model(False).save(here.with_suffix(".glb"))
    model(True).save(here.with_name(here.stem + "-far.glb"))
