"""The curved concrete vent beside Old Street station and the louvred plant box next to it. The outlines are OSM
way/971020142 and way/971020141. Heights are estimates from photos. The back of the plant box is a guess."""

from pathlib import Path

import numpy as np

from kit import Model, Wall

MATERIALS = {"concrete": (0xd9d8d2, 0, .9), "plinth": (0x5b5d5f, 0, .9), "louvre": (0x17181a, .3, .6),
             "timber": (0x9a7b54, 0, .85), "frame": (0x8a6d48, .2, .6), "box": (0x6d6f70, .2, .7)}
# Metres to the east and north of E532774 N182497.5. The louvres are at the first edge.
VENT = np.array([(.1, 3.5), (-3.2, 1.4), (-.2, -3.4), (3.1, -1.3)])
BOX = [(4.2, -1.1), (3.3, -5.2), (9.4, -6.5), (10.2, -2.4)]
TOP, UNDER, PLINTH, BOX_TOP = 5.2, 2.0, .5, 4.4


def vent(m, steps, close):
    """close adds the parts that only people near by can see."""
    left, right, back = VENT[0], VENT[1], (VENT[2] + VENT[3]) / 2
    front = (left + right) / 2
    length, wide = np.linalg.norm(back - front), np.linalg.norm(right - left)
    along, across = (back - front) / length, (right - left) / wide

    def at(u, v, y):
        x, n = front + along * u + across * v
        return x, y, -n
    m.prism("plinth", VENT, -1.5, PLINTH)
    half = wide / 2 - .1
    # The shell is a quarter of an ellipse, with a smaller one cut out below.
    turn = np.linspace(0, np.pi / 2, steps + 1)
    over = np.stack([.05 + (length - .15) * np.sin(turn), PLINTH + (TOP - PLINTH) * np.cos(turn)], 1)
    below = np.stack([.05 + (length - 1.35) * np.sin(turn), PLINTH + (UNDER - PLINTH) * np.cos(turn)], 1)
    for (a, b), (c, d) in zip(zip(below, below[1:]), zip(over, over[1:])):
        ring = [a, b, d, c]
        m.hexa("concrete", [at(u, -half, y) for u, y in ring] + [at(u, half, y) for u, y in ring])
    if not close:
        return
    # Louvres in a frame on the open end.
    wall = Wall(m, at(.05, -half, 0)[0::2] * np.array([1, -1]), at(.05, half, 0)[0::2] * np.array([1, -1]), back)
    side = 2 * half
    wall.box("louvre", .25, side - .25, UNDER + .22, TOP - .25, 0, .02)
    for k in range(4):
        s_ = .25 + k * (side - .5) / 3
        wall.box("frame", s_ - .04, s_ + .04, UNDER + .22, TOP - .25, .02, .08)
        h = UNDER + .22 + k * (TOP - UNDER - .47) / 3
        wall.box("frame", .25, side - .25, h - .04, h + .04, .02, .08)
    for s0, s1, h0, h1 in ((0, .25, UNDER, TOP), (side - .25, side, UNDER, TOP), (.25, side - .25, UNDER, UNDER + .2),
                           (.25, side - .25, TOP - .23, TOP)):
        wall.box("concrete", s0, s1, h0, h1, 0, .3)
    # The small grille in each side.
    for sign in (-1, 1):
        a, b = (at(u, sign * half, 0) for u in (2.4, 3.1))
        flank = Wall(m, (a[0], -a[2]), (b[0], -b[2]), front + along * 2.7)
        flank.box("louvre", 0, .7, 2.75, 3.15, 0, .02)
    # A bench along both sides, and the studs that keep people off the plinth.
    for sign in (-1, 1):
        a, b = at(.9, sign * (wide / 2 - .3), PLINTH + .05), at(3.9, sign * (wide / 2 - .3), PLINTH + .05)
        m.beam("timber", a, b, .5, .1, (0, 1, 0))
    for u in np.arange(.3, 3.2, .3):
        for v in np.arange(-1.2, 1.25, .3):
            a = np.array(at(u, v, PLINTH))
            m.beam("plinth", a, a + (0, .12, 0), .16, .16, (along[0], 0, -along[1]))


def plant(m, close):
    m.prism("plinth", BOX, -1.5, .5)
    m.prism("box", BOX, .5, BOX_TOP)
    if close:
        middle = np.mean(BOX, axis=0)
        for a, b in zip(BOX, BOX[1:] + BOX[:1]):
            wall = Wall(m, a, b, middle)
            size = np.linalg.norm(np.subtract(b, a))
            for h in np.arange(2.2, BOX_TOP - .2, .2):
                wall.box("louvre", .2, size - .2, h, h + .11, 0, .06)


for name, steps, close in (("vents", 16, True), ("vents-far", 6, False)):
    model = Model(MATERIALS)
    vent(model, steps, close)
    plant(model, close)
    model.save(Path(__file__).with_name(f"{name}.glb"))
