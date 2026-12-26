"""Stothert and Pitt dock crane with a riveted lattice portal, the western pair on the south quay of the Royal Victoria Dock.
The sizes come from cameras fitted to photos 04 and 16, with the rails and the other cranes as the scale. Photos 06 and 10
give the shapes. Its jib stands at 81 degrees and points straight at the water."""

from pathlib import Path

import numpy as np
from crane import STEEL, Crane, mix

OUT = Path(__file__).parent
B, G = 2.55, 2.03                          # half the wheelbase along the quay, half the gauge of the rails
F0, F1 = (1.5, 3.72, 19.37), (.3, 6.95, 44.1)      # front chord of the jib, from its foot to its head
B0, B1 = (1.5, 1.75, 19.51), (.3, 6.5, 44.1)      # back chord
HEEL, HUB = (1.5, 3.5, 17.71), (1.5, 1.45, 18.05)  # front end of the jib's foot, and its pivot
CORNERS = [(x, y) for x in (-1, 1) for y in (-1, 1)]
flip = lambda p: (-p[0], *p[1:])
leg = lambda x, y, h: mix((2.45 * x, G * y, 1.3), (2.0 * x, 1.75 * y, 10.4), (h - 1.3) / 9.1)


def body(m, far=False):
    """The parts that both files share: turntable, house, ballast and counterweights."""
    m.tube("steel", (0, 0, 11.2), (0, 0, 12.3), 1.75, n=6 if far else 12)
    m.side("dark", [(3.8, 13.05), (3.5, 12.26), (-3.1, 12.26), (-3.6, 13.05)], -1.45, 1.45)
    m.side("steel", [(3.9, 13.0), (3.9, 15.4), (-2.95, 15.95), (-2.95, 13.0)], -1.75, 1.75)
    curve = [(1.85, -3.85), (-1.85, -3.85)] if far else [(1.85, -3.65), (.95, -3.95), (0, -4.05), (-.95, -3.95), (-1.85, -3.65)]
    m.plan("steel", [(1.85, -2.9), *curve, (-1.85, -2.9)], 12.9, 17.05)
    for x in (-1, 1):
        a, b = sorted((1.95 * x, 2.65 * x))
        m.side("steel", [(-.1, 16.1), (-1.35, 14.1), (.15, 12.95), (1.4, 15.05)], a, b)


def portal(m):
    for x, y in CORNERS:
        e, n = x * B, y * G
        ring = lambda w: [(e + a, n + w, h) for a, h in ((-.95, .2), (-.6, .08), (.6, .08), (.95, .2), (.95, .6), (.3, 1.0), (-.3, 1.0), (-.95, .6))]
        m.solid("steel", ring(-.32), ring(.32))
        for a in (-.55, .55):
            m.box("dark", e + a - .24, e + a + .24, n - .1, n + .1, -.02, .3)
        m.footing(e, n)
        m.tube("steel", leg(x, y, 1.0), leg(x, y, 10.4), .26)
    for y in (-1, 1):
        a, b = sorted((y * (G - .2), y * (G + .2)))
        m.box("steel", -3.35, 3.35, a, b, 1.0, 1.45)
    sides = [((-1, y), (1, y)) for y in (-1, 1)] + [((x, -1), (x, 1)) for x in (-1, 1)]
    for p, q in sides:
        at = lambda u, h: mix(leg(*p, h), leg(*q, h), u)
        m.tube("steel", at(0, 4.45), at(1, 4.45), .2)
        m.tube("steel", at(0, 6.4), at(1, 6.4), .08)
        m.tube("steel", at(0, 8.3), at(.25, 8.3), .06)
        m.tube("steel", at(.75, 8.3), at(1, 8.3), .06)
        for k in (0, 1):
            u = lambda v: abs(k - v)
            m.tube("steel", at(.5, 6.4), at(u(.04), 10.3), .1)
            m.tube("steel", at(.5, 6.4), at(u(.36), 4.6), .07)
            m.tube("steel", at(u(0), 6.4), at(u(.22), 4.6), .07)
            # The curved knee under the beam.
            m.path("steel", [at(u(v), h) for v, h in ((.02, 1.6), (.1, 3.0), (.2, 3.85), (.36, 4.35))], .1)
        # A fence of bent bars that keeps climbers out.
        out = np.array(at(.5, 4.7)) * (1, 1, 0); out /= np.linalg.norm(out)
        for v in (0, .33, .67, 1):
            m.path("steel", [at(v, 4.65), at(v, 4.75) + out * .9, at(v, 4.4) + out * 1.5], .05)
        m.tube("steel", at(-.17, 4.75) + out * .8, at(1.17, 4.75) + out * .8, .05)
    # The deck with its gallery, and the ladder at the back.
    m.box("steel", -2.25, 2.25, -2.0, 2.0, 10.3, 11.2)
    m.box("dark", -2.2, 2.2, -1.95, 1.95, 10.22, 10.32)
    m.box("steel", -3.0, 3.0, -2.75, 2.75, 11.15, 11.27)
    corners = [(-2.95, -2.7), (2.95, -2.7), (2.95, 2.7), (-2.95, 2.7), (-2.95, -2.7)]
    for h in (11.7, 12.15):
        m.path("steel", [(*q, h) for q in corners], .05)
    for a, b in zip(corners, corners[1:]):
        for v in (0, .25, .5, .75):
            m.tube("steel", (*mix(a, b, v), 11.2), (*mix(a, b, v), 12.2), .05)
        for v in (.2, .8):
            q = mix(a, b, v)
            m.tube("steel", (*q, 11.2), (q[0] * .75, q[1] * .75, 10.4), .06)
    m.box("steel", 1.0, 2.2, -3.1, -1.95, 8.0, 8.1)
    m.path("steel", [(1.05, -1.95, 9.0), (1.05, -3.05, 9.0), (2.15, -3.05, 9.0), (2.15, -1.95, 9.0)], .05)
    for x in (1.05, 2.15):
        m.tube("steel", (x, -3.05, 8.0), (x, -3.05, 9.05), .05)
        m.tube("steel", (x, -3.0, 8.0), (x, -1.9, 6.6), .06)
    for x in (1.35, 1.75):
        m.tube("steel", (x, -2.9, 8.0), (x, -2.85, 12.1), .05)
    for h in np.arange(8.5, 11.2, .5):
        m.tube("steel", (1.35, -2.87, h), (1.75, -2.87, h), .05)


def jib(m):
    f, b = (lambda t: mix(F0, F1, t)), (lambda t: mix(B0, B1, t))
    steps = np.cumsum([0, *np.linspace(1.35, .75, 12)]); levels = steps / steps[-1] * .985
    for side in (lambda p: p, flip):
        m.tube("steel", side(f(0)), side(f(1)), .1, .07)
        m.tube("steel", side(b(0)), side(b(1)), .1, .07)
        m.tube("steel", side(F0), side(HEEL), .11)
        m.tube("steel", side(B0), side(HUB), .11)
        for dh in (0, .55):
            m.tube("steel", side((1.5, 3.5, 17.66 + dh)), side((1.5, 1.45, 18 + dh)), .07)
        m.tube("steel", side(f(0)), side(HUB), .06)
        for t, u in zip(levels, levels[1:]):
            m.tube("steel", side(f(u)), side(b(t)), .05)
        for t in levels:
            m.tube("steel", side(f(t)), side(b(t)), .05)
        # Plates at the pivot and the heel, and the two arms of the counterweight.
        x0, x1 = sorted((side((1.38, 0, 0))[0], side((1.66, 0, 0))[0]))
        m.side("steel", [(.95, 17.66), (1.45, 17.37), (1.95, 17.66), (2.1, 18.43), (1.75, 18.99), (1.2, 18.71)], x0, x1)
        m.side("steel", [(3.1, 17.56), (3.6, 17.32), (3.95, 17.66), (3.85, 18.43), (3.2, 18.33)], x0, x1)
        m.tube("steel", side((1.75, 3.5, 17.56)), side((2.05, .85, 13.39)), .12)
        m.tube("steel", side((1.75, 2.9, 17.56)), side((2.05, .3, 16.2)), .1)
    for k, t in enumerate(levels):
        for c in (f, b):
            m.tube("steel", c(t), flip(c(t)), .05)
            if k < len(levels) - 1:
                p, q = c(t), flip(c(levels[k + 1]))
                m.tube("steel", *((p, q) if k % 2 else (flip(p), flip(q))), .05)
    m.tube("steel", HEEL, flip(HEEL), .12)
    m.tube("steel", HUB, flip(HUB), .16, n=8)
    # Two pulleys sit across the head, one in front of the other.
    m.solid("steel", [(x, y, 43.62) for x, y in ((-.32, 6.4), (.32, 6.4), (.32, 6.95), (-.32, 6.95))],
            [(x, y, 44.58) for x, y in ((-.2, 6.4), (.2, 6.4), (.2, 7.3), (-.2, 7.3))])
    m.disc("dark", .1, 7.5, 44.92, .5, .17)
    m.disc("dark", -.1, 6.35, 44.44, .5, .17)


def frame(m):
    """The A-frame on the house, with its pulleys and platform."""
    front = lambda x, h: mix((.95 * x, 1.3, 15.6), (.38 * x, 1.4, 24.4), (h - 15.6) / 8.8)
    back = lambda x, h: mix((.95 * x, -1.2, 17.8), (.38 * x, 1.0, 24.4), (h - 17.8) / 6.6)
    for x in (-1, 1):
        m.tube("steel", front(x, 15.6), front(x, 24.4), .12)
        m.tube("steel", back(x, 17.8), back(x, 24.4), .1)
        m.tube("steel", (1.2 * x, -1.2, 15.8), (.95 * x, -1.2, 17.9), .14)
        m.tube("steel", (.95 * x, -1.2, 17.8), (.95 * x, 1.4, 17.95), .11)
        m.tube("steel", (.95 * x, -1.2, 17.8), (1.1 * x, .2, 15.7), .08)
        m.tube("steel", (1.5 * x, 1.45, 17.85), (1.5 * x, 2.3, 15.4), .1)
        m.tube("steel", (1.5 * x, 1.45, 17.85), (1.5 * x, .5, 15.6), .1)
        for h in (19.5, 21.1, 22.7):
            m.tube("steel", front(x, h), back(x, h), .05)
            m.tube("steel", front(x, h + 1.4), back(x, h), .05)
    for h in (17.9, 19.5, 21.1, 22.7):
        for c in (front, back):
            m.tube("steel", c(-1, h), c(1, h), .06)
    m.box("dark", -.7, .7, -.5, .9, 15.5, 17.3)
    m.box("steel", -.8, .8, -.3, 1.6, 24.35, 24.47)
    m.box("dark", -.3, .3, .5, 1.75, 24.45, 25.45)
    m.disc("dark", .12, 1.55, 25.75, .62, .2, 14)
    m.disc("dark", -.12, .6, 25.6, .34, .16, 10)
    rail = [(-.75, 1.0), (-.75, -.25), (.75, -.25), (.75, 1.0)]
    for h in (24.9, 25.4):
        m.path("steel", [(*q, h) for q in rail], .05)
    for q in rail:
        m.tube("steel", (*q, 24.4), (*q, 25.45), .05)
    for x in (-.2, .2):
        m.tube("dark", (x, .3, 25.4), (x, -.1, 17.2), .05)


def windows(m):
    for x in (-1, 1):
        for f0, f1, h0, h1 in ((2.35, 3.4, 14.07, 15.04), (-2.45, -1.45, 14.65, 15.53)):
            for a, b in ((f0, (f0 + f1) / 2 - .04), ((f0 + f1) / 2 + .04, f1)):
                m.box("glass", *sorted((1.7 * x, 1.78 * x)), a, b, h0, h1)
    for a in (-1.4, -.45, .5):
        m.box("glass", a, a + .9, 3.85, 3.93, 13.97, 15.04)


full = Crane(STEEL)
body(full)
windows(full)
portal(full)
jib(full)
frame(full)
full.save(OUT / "royal-victoria-dock-crane-lattice.glb")

# The simple file: solid parts with the way through the portal open, and the long bars of the jib and the A-frame.
CHORD, CROSS = .11, .18                    # half the width of a square bar, and the radius of a three-sided one
far = Crane({"steel": STEEL["steel"], "dark": STEEL["dark"], "stone": STEEL["stone"]})
body(far, True)
for x, y in CORNERS:
    e, n = x * B, y * G
    far.box("steel", e - .6, e + .6, n - .32, n + .32, 0, 1.0)
    far.footing(e, n)
    square = lambda q: [(q[0] + a * .27, q[1] + b * .27, q[2]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    far.solid("steel", square(leg(x, y, 1.0)), square(leg(x, y, 10.4)))
for y in (-1, 1):
    a, b = sorted((y * 1.65, y * 2.2))
    far.box("steel", -2.2, 2.2, a, b, 4.2, 4.75)
    a, b = sorted((y * 2.0, y * 2.55))
    far.box("steel", a, b, -1.7, 1.7, 4.2, 4.75)
far.box("steel", -2.25, 2.25, -2.0, 2.0, 10.3, 11.2)
far.box("steel", -3.0, 3.0, -2.75, 2.75, 10.9, 11.4)
front, back = (lambda t: mix(F0, F1, t)), (lambda t: mix(B0, B1, t))
for side in (lambda p: p, flip):
    far.tube("steel", side(F0), side(F1), CHORD, CHORD * .7)
    far.tube("steel", side(B0), side(B1), CHORD, CHORD * .7)
    far.tube("steel", side(F0), side((2.05, .85, 13.7)), CHORD)
    far.tube("steel", side(B0), side((1.5, 1.45, 15.4)), CHORD)
    far.tube("steel", side((.95, 1.3, 15.6)), side((.38, 1.4, 24.4)), CHORD)
    far.tube("steel", side((.95, -1.2, 15.6)), side((.38, 1.0, 24.4)), CHORD)
    for t, u in ((0, .18), (.18, .36), (.36, .56), (.56, .78)):
        far.tube("steel", side(back(t)), side(front(u)), CROSS, n=3)
    for y in (-1, 1):
        far.tube("steel", side((2.2, 0, 6.4)), side((2.05, 1.7 * y, 10.4)), CROSS, n=3)
for t in (0, .12, .24, .36, .48, .6, .72, .86):
    far.tube("steel", front(t), flip(back(t)), CROSS, n=3)
far.tube("steel", (.7, 1.35, 20.5), (-.7, 0, 20.5), CROSS, n=3)
far.box("dark", -.3, .3, .5, 1.75, 24.45, 25.45)
far.disc("dark", 0, 1.55, 25.75, .64, .3, 6)
far.box("dark", -.7, .7, -.5, .9, 15.5, 17.3)
for f, h in ((7.5, 44.95), (6.35, 44.45)):
    far.disc("dark", 0, f, h, .52, .25, 6)
far.save(OUT / "royal-victoria-dock-crane-lattice-far.glb")
