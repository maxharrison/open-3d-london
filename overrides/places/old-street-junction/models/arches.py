"""The two leaning steel arches over Old Street and the box of screens that hangs between them. The plan of the box is
from OSM ways 868091830 to 868091833. The arches and the heights are computed from three photos whose cameras were
solved against the outlines of OSM. They agree within about 0.3 m. The screens are blank."""

from pathlib import Path

import numpy as np

from kit import Model

# Metres to the east and north of E532757 N182472.
FEET = np.array([(-11.4, 10.3), (11.7, -9.5)])
SCREENS = np.array([(-5.3, 5.7), (6.0, 6.7), (7.1, -5.2), (-4.5, -6.2)])
FOOT, RISE, LEAN, POWER = 1.8, 13.9, 7.9, .8
LOW, HIGH, TUBE = 7.2, 10.9, .3

m = Model({"steel": (0xc9cccd, .5, .45), "screen": (0x23263a, .1, .25), "box": (0x1b1c1e, .3, .6),
           "foot": (0xcfcdc6, 0, .9)})
axis = FEET[1] - FEET[0]
length = np.linalg.norm(axis)
axis /= length
side = np.array([-axis[1], axis[0]])


def arch(sign, steps):
    turn = np.linspace(0, np.pi, steps + 1)
    up = np.sin(turn).clip(0) ** POWER
    plan = FEET[0] + np.outer((1 - np.cos(turn)) / 2 * length, axis) + np.outer(up * LEAN * sign, side)
    return np.column_stack([plan[:, 0], FOOT + up * RISE, -plan[:, 1]])


def tube(name, path, radius, sides):
    """A round bar along a curve."""
    ahead = np.gradient(path, axis=0)
    ahead /= np.linalg.norm(ahead, axis=1)[:, None]
    # All points of an arch lie in one plane.
    flat = np.cross(path[len(path) // 2] - path[0], path[-1] - path[0])
    flat = np.tile(flat / np.linalg.norm(flat), (len(path), 1))
    turn = np.arange(sides) * 2 * np.pi / sides
    rings = path[:, None] + radius * (np.cos(turn)[None, :, None] * flat[:, None]
                                     + np.sin(turn)[None, :, None] * np.cross(ahead, flat)[:, None])
    a, b = rings[:-1], rings[1:]
    c, d = np.roll(a, -1, axis=1), np.roll(b, -1, axis=1)
    tris = np.concatenate([np.stack([a, c, d], 2).reshape(-1, 3, 3), np.stack([a, d, b], 2).reshape(-1, 3, 3)])
    normal, middle = np.cross(tris[0, 1] - tris[0, 0], tris[0, 2] - tris[0, 0]), tris[0].mean(0)
    m.add(name, tris if normal @ (middle - path[0]) > 0 else tris[:, ::-1])


arches = [arch(sign, 40) for sign in (1, -1)]
for path in arches:
    tube("steel", path, TUBE, 10)
# The feet stand on blocks.
for foot in FEET:
    ring = [foot + axis * a + side * b for a, b in ((-1.4, -1), (1.4, -1), (1.4, 1), (-1.4, 1))]
    m.prism("foot", ring, -1.5, FOOT)
# Four walls with a screen on each, open in the middle.
middle = SCREENS.mean(0)
inner = middle + (SCREENS - middle) * .84
for k in range(4):
    n = (k + 1) % 4
    ring = [SCREENS[k], SCREENS[n], inner[n], inner[k]]
    m.hexa("box", [(x, y, -z) for y in (LOW, HIGH) for x, z in ring])
    a, b = SCREENS[k], SCREENS[n]
    along = (b - a) / np.linalg.norm(b - a)
    out = np.array([along[1], -along[0]])
    out *= np.sign(out @ ((a + b) / 2 - middle))
    ring = [a + along * .25, b - along * .25, b - along * .25 + out * .06, a + along * .25 + out * .06]
    m.hexa("screen", [(x, y, -z) for y in (LOW + .3, HIGH - .25) for x, z in ring])
# Cables from the arches to the corners of the box. Where they hold it is a guess.
for path, corners in zip(arches, ((0, 1, 2), (0, 3, 2))):
    for corner in corners:
        end = np.array([inner[corner][0], HIGH, -inner[corner][1]])
        high = path[path[:, 1] > HIGH + 1.5]
        start = high[np.linalg.norm(high - end, axis=1).argmin()]
        m.beam("steel", start, end, .06, .06, (axis[0], 0, -axis[1]))
m.save(Path(__file__).with_suffix(".glb"))
