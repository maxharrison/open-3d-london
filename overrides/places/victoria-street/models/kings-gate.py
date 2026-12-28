"""Kings Gate, the flats of 2015 beside City Hall: a deep grid of pale stone whose uprights change places from floor to floor.

OSM way/385880915 gives the shape of the plan. The 1 m survey shows the building 1.9 m further west and 2.8 m further north, with
its roof at 52 m. x runs to the east and y to the north, in metres from E529360 N179260. Two photos of the south and west side
give the rest: a colonnade two storeys high, 14 rows of frames, close uprights at the foot that stand further and further apart
towards the top, and an open row at the top."""

from pathlib import Path

import numpy as np

from kit import Model
from shapes import band, block, cover, frame, lobby, p3, poly, post, quad, sheet, sides, split, way

MATERIALS = {"glass": (0x5C6B6B, 0, .08), "glass:pale": (0xB2BAB4, 0, .08), "clear": (0x9FB6B3, 0, .08), "dark": (0x2C2D2C, .1, .6),
             "stone": (0xB3AA9C, 0, .85), "edge": (0x9C958A, 0, .85), "roof": (0x86847D, 0, .95)}
OUTLINE = [(-16.48, 12.5), (-12.79, -4.04), (-5.82, -23.7), (17.74, -13.79), (5.95, 26.26)]
PLAN = [(-18.4, 15.3), (-14.7, -1.2), (-7.7, -20.9), (15.8, -11), (4.05, 29)]
FOOT, TOP, ROWS = 8.1, 52.2, 14                             # Top of the band over the colonnade, the roof, and the frames between
FLOOR = (TOP - FOOT) / ROWS
DEEP = .95                                                  # How far the frames stand in front of the glass
PITCH = [1.5, 1.5, 1.5, 1.6, 1.75, 1.9, 2.05, 2.2, 2.4, 2.6, 2.8, 3, 3.1, 3.2]     # From upright to upright in each row


def uprights(a, b, row):
    """The places of the uprights in one row. Every second row is moved by half a step."""
    lines = split(a, b, PITCH[row])
    if row % 2:
        lines = [lines[0], *((p + q) / 2 for p, q in zip(lines, lines[1:])), lines[-1]]
    return lines


def model(far):
    frame(0, 0, 0)
    m, rng = Model(MATERIALS), np.random.default_rng(12)
    plan = poly(PLAN)
    inner = plan.buffer(-DEEP, join_style="mitre")
    levels = [FOOT + FLOOR * k for k in range(ROWS + 1)]
    # The glass behind. In the open row at the top it stands far back.
    for a, b, n in sides(plan if far else inner):
        sheet(m, "glass", a, b, n, FOOT, levels[-2])
        if far:
            continue
        for k, z in enumerate(levels[:-2]):
            lines = split(a, b, 3.2)
            for p in lines:
                post(m, "dark", p, n, z, z + FLOOR, .12, .05, .05)
            sheet(m, "dark", a, b, n, z + FLOOR - .45, z + FLOOR, .06)
            for p, q in zip(lines, lines[1:]):
                if rng.random() < .2:
                    sheet(m, "glass:pale", p, q, n, z, z + FLOOR - .45, .03)
    attic = plan.buffer(-3, join_style="mitre")
    for a, b, n in sides(attic):
        sheet(m, "glass", a, b, n, levels[-2], TOP)
    cover(m, "roof", plan.difference(attic.buffer(-.1)), levels[-2] + .05)
    cover(m, "roof", plan, TOP + .1)
    cover(m, "stone", plan.difference(attic), TOP - .35, False)

    for a, b, n in sides(plan):
        for z in levels:
            if far:
                sheet(m, "stone", a, b, n, z - .5, z + .35, .06)
            else:
                band(m, "stone", a, b, n, z - .3, z + .05, -DEEP, 0)
        band(m, "stone", a, b, n, TOP, TOP + .5, -.6, .06 if far else 0)
        sheet(m, "stone", a, b, -n, TOP + .1, TOP + .5, .6)
        for row, z in enumerate(levels[:-1]):
            lines = uprights(a, b, row)
            for p in lines[::2 if row < 6 else 1] if far else lines:
                post(m, "stone", p, n, z + .05, z + FLOOR - .3, 1.9 if far and row < 6 else 1.15 if far else .3, .05 if far else -DEEP, .05 if far else 0)
        if not far:                                         # Rails of glass behind the uprights
            for z in levels[2:-1]:
                for sign in (1, -1):
                    quad(m, "clear", *(p3(p - n * .5, h) for p, h in ((a, z + .05), (b, z + .05), (b, z + 1.1), (a, z + 1.1))), way(n) * sign)
    block(m, "edge", plan.buffer(-7, join_style="mitre"), TOP, TOP + 1.6, "roof")

    # The colonnade: square columns under the edge, and the shops 2.9 m behind. A service road runs under the north side, so the
    # wall there keeps to the outline of OSM and no column stands.
    ground = plan.buffer(-2.9, join_style="mitre").intersection(poly(OUTLINE).buffer(-.6, join_style="mitre"))
    lobby(m, far, ground, FOOT - .9, 2.2, doors=3)
    if not far:
        for a, b, n in sides(ground):
            band(m, "edge", a, b, n, 3.9, 4.6, 0, .2)
    cover(m, "edge", plan.difference(ground.buffer(-.1)), FOOT - .9, False)
    for a, b, n in sides(plan):
        sheet(m, "stone", a, b, n, FOOT - .9, FOOT)
        along = (b - a) / np.linalg.norm(b - a)
        for p in split(a, b, 4.4)[1 if n[0] < -.6 else 0:-1] if n[1] < .6 else ():
            c = p + along * .4 - n * .4
            shape = poly([c + along * i * .38 + n * j * .38 for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            for q, r, w in sides(shape):
                sheet(m, "stone", q, r, w, -3, FOOT - .9)
    return m


if __name__ == "__main__":
    here = Path(__file__)
    model(False).save(here.with_suffix(".glb"))
    model(True).save(here.with_name(here.stem + "-far.glb"))
