"""City of London Club, 19 Old Broad Street. Front from the 2018, 2022 and 2025 photos,
footprint from OSM way/166431071 v4, height 17 m from the entry in buildings.geojson.
Everything lower than the cornice is estimated from the photos. The back and
sides are not visible in any photo, so they are plain walls."""
import math
from pathlib import Path

from kit import Model, Wall

DEEP = -2  # The lowest corner of the outline is 0.6 m below the model's ground.

m = Model({"stucco": (0xebdfba, 0, .85), "shade": (0xd1c4a0, 0, .9), "black": (0x1d1e20, 0, .6), "glass": (0x6f8790, .7, .08),
           "sash": (0xe6e4dc, 0, .6), "roof": (0x767e83, .2, .7), "terracotta": (0xb08468, 0, .85), "step": (0x8d8a83, 0, .9)})
foot = [(-11.64, -10.27), (-18.46, -3.04), (-8.8, 6.18), (-7.11, 7.79), (1.42, 15.94), (3.0, 14.96), (10.79, 8.49),
        (8.37, 5.67), (12.81, 2.11), (11.21, .18), (18.77, -6.9), (4.23, -21.09), (3.0, -19.85), (.06, -22.63)]
w = Wall(m, foot[1], foot[4], inside=(0, 0))
L, F = w.length, .4                             # F is the depth of the modelled front
u = lambda f: w.a + w.along * f - w.out * F
core = [foot[0], tuple(u(0)), tuple(u(L)), *foot[5:]]
m.prism("stucco", core, DEEP, 16.2, "roof")
for a, b in zip(core, core[1:] + core[:1]):     # parapet round the other sides
    if a != tuple(u(0)):
        p = Wall(m, a, b, inside=(0, 0)); p.box("stucco", 0, p.length, 16.2, 17, -.35, 0, (0,))

bay = L / 7
centre = lambda i: bay * (i + .5)
GF, FF = (2.7, 5.1), (7.45, 10.1)               # window sills and heads
half = .62


def window(i, sill, head):
    c = centre(i)
    w.box("glass", c - half, c + half, sill, head, -.32, -.28, (0, 1, 4))
    for s0, s1 in ((-half, -half + .09), (half - .09, half)):
        w.box("sash", c + s0, c + s1, sill, head, -.28, -.2, (0, 1))
    for h in (sill, (sill + head) / 2 - .05, head - .1):
        w.box("sash", c - half, c + half, h, h + .1, -.28, -.2)
    for k in (1, 2):
        s0 = c - half + k * 2 * half / 3
        w.box("sash", s0 - .02, s0 + .02, sill, head, -.28, -.23, (0, 1, 4))
    for k in (1, 2, 4, 5):
        h = sill + k * (head - sill) / 6
        w.box("sash", c - half, c + half, h - .02, h + .02, -.28, -.23, (3, 4, 5))


def row(h0, h1, sill, head, skip=()):
    """Wall with openings cut out of it."""
    w.box("stucco", 0, L, h0, sill, -F, 0); w.box("stucco", 0, L, head, h1, -F, 0)
    edges = [0] + [x for i in range(7) for x in (centre(i) - half, centre(i) + half)] + [L]
    for a, b in zip(edges[::2], edges[1::2]):
        w.box("stucco", a, b, sill, head, -F, 0, (0, 1))


row(DEEP, 5.9, GF[0], GF[1]); row(5.9, 16.2, FF[0], FF[1])
for i in range(7):
    if i == 3:                                  # front door
        c = centre(i)
        w.box("black", c - half, c + half, 1.6, 4.9, -.3, -.2); w.box("stucco", c - half, c + half, 4.9, 5.1, -.3, 0)
    else:
        window(i, *GF)
        w.box("stucco", centre(i) - half - .22, centre(i) + half + .22, 5.15, 5.35, 0, .1); w.box("stucco", centre(i) - half - .3, centre(i) + half + .3, 5.35, 5.5, 0, .28)
    window(i, *FF)
for i in range(8):                              # rusticated piers, then pilasters above
    c = min(max(bay * i, .55), L - .55)
    for k in range(7):
        w.box("stucco", c - .55, c + .55, 1.7 + k * .56, 1.7 + k * .56 + .5, 0, .14)
    w.box("stucco", c - .5, c + .5, 6.9, 7.15, 0, .22); w.box("stucco", c - .42, c + .42, 7.15, 10.95, 0, .14)
    w.box("stucco", c - .48, c + .48, 10.95, 11.1, 0, .2); w.box("stucco", c - .54, c + .54, 11.1, 11.25, 0, .26)
w.box("stucco", 0, L, 5.65, 6.15, 0, .2); w.box("stucco", 0, L, 6.15, 6.3, 0, .32); w.box("stucco", 0, L, 6.3, 6.9, 0, .16)


def baluster(c, h0, h1, d, r):
    """Square baluster with a belly."""
    h = h1 - h0
    for a, b, q in ((0, .15, .8), (.15, .55, 1), (.55, .85, .55), (.85, 1, .8)):
        w.box("stucco", c - r * q, c + r * q, h0 + a * h, h0 + b * h, d - r * q, d + r * q, (0, 1))


for i in range(7):                              # first floor surrounds, balustrades and pediments
    c = centre(i)
    w.box("shade", c - half, c + half, 6.9, 7.35, 0, .02, (0, 1, 4)); w.box("stucco", c - .95, c + .95, 7.35, 7.45, 0, .24)
    for k in range(5):
        baluster(c - .5 + k * .25, 6.9, 7.35, .1, .07)
    for q in (-1, 1):
        w.box("stucco", c + q * .74 - .1, c + q * .74 + .1, 7.45, 10.2, 0, .1); w.box("stucco", c + q * .9 - .08, c + q * .9 + .08, 9.55, 10.2, 0, .24)
    w.box("stucco", c - 1.05, c + 1.05, 10.2, 10.36, 0, .34)
    if i == 3:                                  # wreath
        for k in range(10):
            a, b = k * math.pi / 5, (k + 1) * math.pi / 5
            w.beam("terracotta", (c + .42 * math.cos(a), 10.95 + .5 * math.sin(a)), (c + .42 * math.cos(b), 10.95 + .5 * math.sin(b)), .2, .2, .16)
    else:
        w.gable("stucco", c - 1.05, c + 1.05, 10.36, .5, 0, .34, arc=i in (1, 5)); w.gable("shade", c - .8, c + .8, 10.4, .34, .3, .345, arc=i in (1, 5))
w.box("stucco", 0, L, 11.25, 11.5, 0, .22); w.box("stucco", 0, L, 11.9, 12.05, 0, .2)
n = 46                                          # bracketed cornice
for k in range(n):
    c = (k + .5) * L / n
    w.box("stucco", c - .13, c + .13, 12.35, 12.95, .05, .55); w.box("stucco", c - .13, c + .13, 12.05, 12.35, .05, .3)
w.box("shade", 0, L, 12.05, 12.95, 0, .05); w.box("stucco", 0, L, 12.95, 13.15, 0, .75); w.box("stucco", 0, L, 13.15, 13.4, 0, .9)
w.box("stucco", 0, L, 16.2, 17, -F, .05); w.box("stucco", 0, L, 16.45, 16.65, .05, .16); w.box("stucco", 0, L, 16.65, 16.8, .05, .26)
for i in range(8):                              # blind attic
    c = min(max(bay * i, .42), L - .42); w.box("stucco", c - .42, c + .42, 13.4, 16.45, 0, .13)
for i in range(7):
    c = centre(i); r = bay / 2 - .75
    for a, b, h0, h1 in ((-r, r, 13.95, 14.03), (-r, r, 15.85, 15.93), (-r, -r + .08, 13.95, 15.93), (r - .08, r, 13.95, 15.93)):
        w.box("shade", c + a, c + b, h0, h1, 0, .05)

D = 2.0                                         # area wall, balustrade and steps
door = centre(3)
for a, b in ((0, door - 1.5), (door + 1.5, L)):
    w.box("black", a, b, DEEP, 1.5, D - .35, D); w.box("stucco", a, b, 1.5, 1.68, D - .4, D + .06); w.box("stucco", a, b, 2.38, 2.6, D - .4, D + .06)
    w.box("black", a, b, 2.6, 2.64, D - .4, D + .06)
    n = round((b - a) / 3.6)
    for k in range(n + 1):
        c = a + k * (b - a) / n; w.box("stucco", max(a, c - .4), min(b, c + .4), 1.68, 2.38, D - .32, D)
    for k in range(n):
        for j in range(9):
            baluster(a + (k + .5) * (b - a) / n + (j - 4) * .27, 1.68, 2.38, D - .16, .1)
for q in (-1, 1):                               # returns to the door, piers and lamps
    c = door + q * 1.5
    w.box("black", c - .18, c + .18, DEEP, 1.5, 0, D); w.box("stucco", c - .2, c + .2, 1.5, 2.6, 0, D)
    w.box("stucco", c - .32, c + .32, 2.6, 3.2, D - .6, D + .04); w.box("black", c - .18, c + .18, 3.2, 3.95, D - .46, D - .1); w.box("black", c - .26, c + .26, 3.95, 4.05, D - .54, D - .02)
for k in range(5):
    w.box("step", door - 1.3, door + 1.3, DEEP, 1.6 - k * .3, k * .38, (k + 1) * .38, (0,))
w.box("stucco", door - 1.75, door + 1.75, 5.55, 5.75, 0, 1.45); w.box("stucco", door - 1.9, door + 1.9, 5.75, 5.95, 0, 1.6)  # door hood
for q in (-1, 1):
    w.box("stucco", door + q * 1.15 - .16, door + q * 1.15 + .16, 4.75, 5.55, 0, 1.0); w.box("stucco", door + q * 1.15 - .16, door + q * 1.15 + .16, 4.0, 4.75, 0, .5)
    w.box("terracotta", door + q * 1.15 - .2, door + q * 1.15 + .2, 4.7, 5.1, .95, 1.1)
m.save(Path(__file__).with_suffix(".glb"))
